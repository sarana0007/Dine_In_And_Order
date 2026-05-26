import json
import logging
import uuid
from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_http_methods
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from Orders.models import Order
from .models import Payment
from .esewa import ESewaPaymentHandler, ESewaSDKConfig

logger = logging.getLogger(__name__)


@require_http_methods(["GET"])
@login_required
def get_order_for_payment(request, order_id):
    """
    API endpoint: Get order details when customer is ready to pay
    Called right after order is placed (before kitchen starts preparing)
    """
    try:
        order = get_object_or_404(Order, id=order_id, user=request.user)
        
        # Check if order is PENDING (just created, waiting for payment)
        if order.status != 'PENDING':
            return JsonResponse({
                'success': False,
                'error': f'This order cannot be paid. Current status: {order.status}',
                'current_status': order.status
            }, status=400)
        
        # Get or create payment record
        payment, created = Payment.objects.get_or_create(
            order=order,
            defaults={
                'amount': order.total_amount,
                'status': 'PENDING'
            }
        )
        
        # Get order items for display
        order_items = []
        for item in order.orderitem_set.all():
            order_items.append({
                'name': item.item.name,
                'quantity': item.quantity,
                'price': float(item.item.price),
                'total': float(item.item.price * item.quantity)
            })
        
        return JsonResponse({
            'success': True,
            'order_id': order.id,
            'total_amount': float(order.total_amount),
            'payment_status': order.payment_status,
            'order_status': order.status,
            'order_items': order_items,
            'created_at': order.created_at.isoformat(),
            'table_number': order.table_number,
            'payment_id': payment.id
        })
    
    except Order.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Order not found'
        }, status=404)
    except Exception as e:
        logger.error(f"Error in get_order_for_payment: {str(e)}", exc_info=True)
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@csrf_exempt
@require_POST
@login_required
def initiate_payment(request):
    """
    API endpoint: Initiate online payment for newly created order
    Payment happens immediately after order placement, before kitchen starts
    """
    try:
        data = json.loads(request.body)
        order_id = data.get('order_id')
        payment_method = data.get('payment_method')  # CREDIT_CARD, DEBIT_CARD, DIGITAL_WALLET, etc.
        
        if not order_id:
            return JsonResponse({'error': 'Order ID is required'}, status=400)
        
        order = get_object_or_404(Order, id=order_id, user=request.user)
        
        # Verify order is in PENDING state (waiting for payment)
        if order.status != 'PENDING':
            return JsonResponse({
                'error': f'Payment not allowed for this order. Status: {order.status}'
            }, status=400)
        
        # Get or create payment
        payment, created = Payment.objects.get_or_create(
            order=order,
            defaults={
                'amount': order.total_amount,
                'status': 'PENDING',
                'payment_method': payment_method
            }
        )
        
        # If payment already exists, update payment method if provided
        if not created and payment_method:
            payment.payment_method = payment_method
            payment.save()
        
        logger.info(f"Payment initiated for Order #{order.id}: Rs. {payment.amount}")
        
        return JsonResponse({
            'success': True,
            'payment_id': payment.id,
            'order_id': order.id,
            'amount': float(payment.amount),
            'currency': 'NPR',
            'status': 'ready_for_payment',
            'message': 'Payment initiated. Proceed with payment.'
        })
    
    except Order.DoesNotExist:
        return JsonResponse({'error': 'Order not found'}, status=404)
    except Exception as e:
        logger.error(f"Error in initiate_payment: {str(e)}", exc_info=True)
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@require_POST
@login_required
def complete_payment(request):
    """
    API endpoint: Complete payment after successful transaction
    Once payment is complete, order goes to kitchen for preparation
    """
    try:
        data = json.loads(request.body)
        payment_id = data.get('payment_id')
        transaction_id = data.get('transaction_id')
        payment_gateway = data.get('payment_gateway', 'ONLINE')  # e.g., 'Stripe', 'PayPal'
        
        if not payment_id or not transaction_id:
            return JsonResponse({
                'error': 'Payment ID and transaction ID are required'
            }, status=400)
        
        payment = get_object_or_404(Payment, id=payment_id)
        
        # Verify user owns this order
        if payment.order.user != request.user:
            return JsonResponse({'error': 'Unauthorized'}, status=403)
        
        # Check if already paid
        if payment.status == 'COMPLETED':
            return JsonResponse({
                'success': True,
                'message': 'Payment already completed',
                'payment_id': payment.id,
                'order_id': payment.order.id
            })
        
        # Mark payment as completed
        payment.transaction_id = transaction_id
        payment.payment_gateway = payment_gateway
        payment.status = 'COMPLETED'
        payment.paid_at = timezone.now()
        payment.save()
        
        # Update order payment status and timestamp
        order = payment.order
        order.payment_status = 'PAID'
        order.paid_at = timezone.now()
        order.is_confirmed = True
        order.status = 'PREPARING'
        order.save()
        
        logger.info(f"✅ Payment completed for Order #{order.id} - Rs. {payment.amount}")
        logger.info(f"   Order now ready for kitchen. Order #{order.id} going to PREPARING")

        # Invalidate payment history cache for this user
        try:
            from django.core.cache import cache
            cache.delete(f'payment_history_{order.user.id}')
        except Exception:
            pass
        
        return JsonResponse({
            'success': True,
            'payment_id': payment.id,
            'order_id': order.id,
            'transaction_id': transaction_id,
            'payment_status': payment.status,
            'order_status': order.status,
            'message': 'Payment successful! Your order is being prepared.'
        })
    
    except Payment.DoesNotExist:
        return JsonResponse({'error': 'Payment not found'}, status=404)
    except Exception as e:
        logger.error(f"Error in complete_payment: {str(e)}", exc_info=True)
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["GET"])
@login_required
def payment_status(request, payment_id):
    """
    API endpoint: Check payment status at any time
    """
    try:
        payment = get_object_or_404(Payment, id=payment_id)
        
        # Verify user owns this order
        if payment.order.user != request.user:
            return JsonResponse({'error': 'Unauthorized'}, status=403)
        
        return JsonResponse({
            'success': True,
            'payment_id': payment.id,
            'order_id': payment.order.id,
            'amount': float(payment.amount),
            'status': payment.status,
            'payment_method': payment.payment_method,
            'transaction_id': payment.transaction_id,
            'order_status': payment.order.status,
            'order_payment_status': payment.order.payment_status,
            'created_at': payment.created_at.isoformat(),
            'paid_at': payment.paid_at.isoformat() if payment.paid_at else None
        })
    
    except Payment.DoesNotExist:
        return JsonResponse({'error': 'Payment not found'}, status=404)
    except Exception as e:
        logger.error(f"Error in payment_status: {str(e)}", exc_info=True)
        return JsonResponse({'error': str(e)}, status=500)


# ==================== eSewa Payment Integration ====================

@require_http_methods(["GET"])
@login_required
def esewa_payment_config(request, payment_id):
    """
    API endpoint: Get eSewa payment configuration for frontend
    Returns SDK config and signature for initiating eSewa payment
    """
    try:
        payment = get_object_or_404(Payment, id=payment_id)
        
        # Verify user owns this order
        if payment.order.user != request.user:
            return JsonResponse({'error': 'Unauthorized'}, status=403)
        
        # Check if payment is still pending
        if payment.status != 'PENDING':
            return JsonResponse({
                'error': f'Payment cannot be processed. Current status: {payment.status}'
            }, status=400)
        
        # Generate unique transaction UUID if not already set
        if not payment.esewa_transaction_uuid:
            transaction_uuid = str(uuid.uuid4())
            payment.esewa_transaction_uuid = transaction_uuid
            payment.save()
        else:
            transaction_uuid = payment.esewa_transaction_uuid
        
        # Initiate eSewa payment
        result = ESewaPaymentHandler.initiate_payment(
            order_id=payment.order.id,
            amount=payment.amount,
            transaction_uuid=transaction_uuid,
            success_url=request.build_absolute_uri('/payment/esewa/success/'),
            failure_url=request.build_absolute_uri('/payment/esewa/failure/')
        )
        
        if not result['success']:
            return JsonResponse({
                'success': False,
                'error': result.get('error', 'Failed to generate payment config')
            }, status=500)
        
        logger.info(f"eSewa payment config generated for Order #{payment.order.id}")
        
        return JsonResponse({
            'success': True,
            'payment_id': payment.id,
            'order_id': payment.order.id,
            'amount': float(payment.amount),
            'transaction_uuid': transaction_uuid,
            'gateway_url': result['gateway_url'],
            'payment_data': result['payment_data'],
            'currency': 'NPR',
            'payment_method': 'eSewa'
        })
    
    except Payment.DoesNotExist:
        return JsonResponse({'error': 'Payment not found'}, status=404)
    except Exception as e:
        logger.error(f"Error in esewa_payment_config: {str(e)}", exc_info=True)
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@csrf_exempt
@require_POST
@login_required
def esewa_verify_payment(request):
    """
    API endpoint: Verify eSewa payment after user is redirected back
    This endpoint should be called after eSewa redirects user to success URL
    """
    try:
        data = json.loads(request.body)
        payment_id = data.get('payment_id')
        transaction_uuid = data.get('transaction_uuid')
        
        if not payment_id or not transaction_uuid:
            return JsonResponse({
                'error': 'Payment ID and transaction UUID are required'
            }, status=400)
        
        payment = get_object_or_404(Payment, id=payment_id)
        
        # Verify user owns this order
        if payment.order.user != request.user:
            return JsonResponse({'error': 'Unauthorized'}, status=403)
        
        # Verify the transaction UUID matches
        if payment.esewa_transaction_uuid != transaction_uuid:
            logger.warning(f"UUID mismatch for payment {payment_id}")
            return JsonResponse({
                'error': 'Transaction UUID mismatch'
            }, status=400)
        
        # Verify payment with eSewa
        verification_result = ESewaPaymentHandler.verify_payment(
            transaction_uuid=transaction_uuid,
            amount=payment.amount
        )
        
        if not verification_result['success']:
            logger.error(f"Payment verification failed: {verification_result.get('error')}")
            return JsonResponse({
                'success': False,
                'error': verification_result.get('error', 'Payment verification failed')
            }, status=400)
        
        if not verification_result.get('verified'):
            logger.warning(f"Payment not verified - Status: {verification_result.get('status')}")
            return JsonResponse({
                'success': False,
                'verified': False,
                'status': verification_result.get('status'),
                'message': 'Payment verification pending or failed'
            }, status=400)
        
        # Payment verified successfully, mark as completed
        transaction_data = ESewaPaymentHandler.format_transaction_data(verification_result)
        
        payment.transaction_id = transaction_data['transaction_id']
        payment.payment_gateway = transaction_data['payment_gateway']
        payment.gateway_response = transaction_data['gateway_response']
        payment.status = 'COMPLETED'
        payment.paid_at = timezone.now()
        payment.payment_method = 'ESEWA'
        payment.save()
        
        # Update order status
        order = payment.order
        order.payment_status = 'PAID'
        order.paid_at = timezone.now()
        order.is_confirmed = True
        order.status = 'PREPARING'
        order.save()
        
        logger.info(f"✅ eSewa Payment COMPLETED - Order: {order.id}, Amount: {payment.amount}, Transaction: {transaction_data['transaction_id']}")
        
        return JsonResponse({
            'success': True,
            'verified': True,
            'payment_id': payment.id,
            'order_id': order.id,
            'transaction_id': transaction_data['transaction_id'],
            'payment_status': payment.status,
            'order_status': order.status,
            'message': 'Payment verified successfully! Your order is being prepared.'
        })
    
    except Payment.DoesNotExist:
        return JsonResponse({'error': 'Payment not found'}, status=404)
    except Exception as e:
        logger.error(f"Error in esewa_verify_payment: {str(e)}", exc_info=True)
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@require_http_methods(["GET"])
def esewa_payment_success(request):
    """
    Callback endpoint: eSewa redirects here after successful payment.
    eSewa V2 sends a Base64-encoded JSON in the 'data' query param.
    We trust the callback data directly (status=COMPLETE) and mark payment done.
    """
    import base64, json as _json

    try:
        encoded_data = request.GET.get('data', '')
        if not encoded_data:
            return render(request, 'Payment/esewa_failure.html', {
                'error': 'No payment data received from eSewa'
            })

        # Decode Base64 response
        try:
            decoded = base64.b64decode(encoded_data).decode('utf-8')
            response_data = _json.loads(decoded)
        except Exception as e:
            logger.error(f"Failed to decode eSewa response: {e}")
            return render(request, 'Payment/esewa_failure.html', {
                'error': 'Invalid response from eSewa'
            })

        transaction_uuid = response_data.get('transaction_uuid', '')
        transaction_code = response_data.get('transaction_code', '')
        status           = response_data.get('status', '')

        logger.info(f"eSewa success callback — UUID: {transaction_uuid}, status: {status}, ref: {transaction_code}")

        if status != 'COMPLETE':
            return render(request, 'Payment/esewa_failure.html', {
                'message': f'Payment status: {status}. Please try again.'
            })

        # Find the payment by transaction UUID
        try:
            payment = Payment.objects.get(esewa_transaction_uuid=transaction_uuid)
        except Payment.DoesNotExist:
            logger.error(f"Payment not found for UUID: {transaction_uuid}")
            return render(request, 'Payment/esewa_failure.html', {
                'error': f'Payment record not found. Please contact staff with Reference ID: {transaction_code}'
            })

        # Mark payment as completed directly from callback
        if payment.status != 'COMPLETED':
            payment.status = 'COMPLETED'
            payment.transaction_id = transaction_code or transaction_uuid
            payment.payment_gateway = 'ESEWA'
            payment.payment_method = 'ESEWA'
            payment.paid_at = timezone.now()
            payment.gateway_response = response_data
            payment.save()

            # Update order
            order = payment.order
            order.payment_status = 'PAID'
            order.paid_at = timezone.now()
            order.is_confirmed = True
            order.status = 'PREPARING'
            order.save()

            logger.info(f"✅ eSewa payment completed — Order #{order.id}, Ref: {transaction_code}")

        return render(request, 'Payment/esewa_success.html', {
            'payment_id':       payment.id,
            'reference_id':     transaction_code,
            'transaction_uuid': transaction_uuid,
            'already_verified': True,
            'message':          'Payment verified! Your order is being prepared.',
            'order':            payment.order,
            'order_items':      payment.order.orderitem_set.select_related('item').all(),
            'total_amount':     payment.amount,
        })

    except Exception as e:
        logger.error(f"Error in esewa_payment_success: {e}", exc_info=True)
        return render(request, 'Payment/esewa_failure.html', {'error': str(e)})


@require_http_methods(["GET"])
def esewa_payment_failure(request):
    """
    Callback endpoint: eSewa redirects here if payment fails or is cancelled.
    eSewa V2 sends a Base64-encoded JSON in the 'data' query param.
    """
    import base64, json as _json

    try:
        encoded_data = request.GET.get('data', '')
        transaction_uuid = ''

        if encoded_data:
            try:
                decoded = base64.b64decode(encoded_data).decode('utf-8')
                response_data = _json.loads(decoded)
                transaction_uuid = response_data.get('transaction_uuid', '')
                status = response_data.get('status', 'FAILED')
            except Exception:
                status = 'FAILED'
        else:
            status = 'FAILED'

        # Mark payment as failed if we can find it
        if transaction_uuid:
            try:
                payment = Payment.objects.get(esewa_transaction_uuid=transaction_uuid)
                payment.status = 'FAILED'
                payment.save()
                logger.warning(f"eSewa payment failed — UUID: {transaction_uuid}, status: {status}")
            except Payment.DoesNotExist:
                pass

        return render(request, 'Payment/esewa_failure.html', {
            'message': 'Payment was not completed. No amount has been deducted.',
        })

    except Exception as e:
        logger.error(f"Error in esewa_payment_failure: {e}", exc_info=True)
        return render(request, 'Payment/esewa_failure.html', {
            'error': 'An error occurred processing your payment.'
        })
