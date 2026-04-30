import json
import logging
from decimal import Decimal
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_http_methods
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from Orders.models import Order
from .models import Payment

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
        # Order status remains PENDING - kitchen will change it to PREPARING
        order.save()
        
        logger.info(f"✅ Payment completed for Order #{order.id} - Rs. {payment.amount}")
        logger.info(f"   Order now ready for kitchen. Order #{order.id} going to PREPARING")
        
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
