import os
import json
import logging
from decimal import Decimal
from django.shortcuts import redirect, get_object_or_404, render
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_http_methods
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from django.db import transaction

from Orders.models import Order, OrderItem, Cart, CartItem
from Menu.models import MenuItem
from Payment.models import Payment
from .models import BillSplit, BillSplitParticipant

logger = logging.getLogger(__name__)


def google_login(request):
    """Google OAuth login - keeping existing functionality"""
    import requests
    CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
    CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
    REDIRECT_URI = "http://127.0.0.1:8000/google-callback/"
    
    google_auth_url = (
        "https://accounts.google.com/o/oauth2/v2/auth"
        "?response_type=code"
        f"&client_id={CLIENT_ID}"
        f"&redirect_uri={REDIRECT_URI}"
        "&scope=email%20profile"
        "&access_type=offline"
        "&prompt=select_account"
    )
    return redirect(google_auth_url)

def google_callback(request):
    """Google OAuth callback - keeping existing functionality"""
    import requests
    CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
    CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
    REDIRECT_URI = "http://127.0.0.1:8000/google-callback/"
    
    code = request.GET.get("code")
    if not code:
        return HttpResponse("No code provided in callback.", status=400)

    token_url = "https://oauth2.googleapis.com/token"
    token_data = {
        "code": code,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "redirect_uri": REDIRECT_URI,
        "grant_type": "authorization_code",
    }

    token_response = requests.post(token_url, data=token_data).json()
    access_token = token_response.get("access_token")
    if not access_token:
        return HttpResponse(f"Failed to get access token: {token_response}", status=400)

    user_info_url = "https://www.googleapis.com/oauth2/v2/userinfo"
    user_info_response = requests.get(
        user_info_url,
        headers={"Authorization": f"Bearer {access_token}"}
    ).json()

    # For now, just display user info
    return HttpResponse(f"Logged in as: {user_info_response.get('email')}<br>Name: {user_info_response.get('name')}")


@csrf_exempt
@require_POST
def checkout(request):
    """Handle checkout and bill splitting with notifications"""
    # Allow dine-in QR guests to checkout without manual login
    is_dinein_guest = request.session.get('dinein_guest', False)
    if not request.user.is_authenticated and not is_dinein_guest:
        return JsonResponse({
            'error': 'Please login to checkout',
            'login_required': True
        }, status=401)
    
    try:
        data = json.loads(request.body)
        order_mode = data.get('mode', 'dinein')  # 'dinein', 'togo', or 'split'
        items = data.get('items', [])  # List of {id, quantity}
        table_number = data.get('table_number', None)
        
        if not items:
            return JsonResponse({'error': 'No items in cart'}, status=400)
        
        # Get user's cart (optional - for clearing after checkout)
        try:
            cart = Cart.objects.get(user=request.user)
        except Cart.DoesNotExist:
            cart = None
        
        # Create order
        with transaction.atomic():
            # Calculate total amount first
            total_amount = Decimal('0.00')
            order_items_list = []
            
            # We need to calculate total before creating order
            for item_data in items:
                item_id = item_data.get('id')
                quantity = int(item_data.get('quantity', 1))
                
                try:
                    menu_item = MenuItem.objects.get(id=item_id)
                    total_amount += Decimal(str(menu_item.price)) * quantity
                    order_items_list.append({
                        'name': menu_item.name,
                        'quantity': quantity,
                        'price': float(menu_item.price)
                    })
                except MenuItem.DoesNotExist:
                    continue
            
            # Create order with total_amount
            order = Order.objects.create(
                user=request.user,
                table_number=table_number,
                status='PENDING',
                total_amount=total_amount,  # Save total amount for payment later
                payment_status='UNPAID'  # Payment starts as unpaid
            )
            
            # Create a payment record for the order right away
            payment = Payment.objects.create(
                order=order,
                amount=total_amount,
                status='PENDING'
            )
            
            # Create order items
            for item_data in items:
                item_id = item_data.get('id')
                quantity = int(item_data.get('quantity', 1))
                
                try:
                    menu_item = MenuItem.objects.get(id=item_id)
                    OrderItem.objects.create(
                        order=order,
                        item=menu_item,
                        quantity=quantity
                    )
                except MenuItem.DoesNotExist:
                    continue
            
            # Handle bill splitting
            if order_mode == 'split':
                logger.info(f"Processing bill split for order {order.id}")
                number_of_people = int(data.get('number_of_people', 2))
                participants_data = data.get('participants', [])  # List of {name, email}
                
                logger.debug(f"Number of people: {number_of_people}, Participants data: {participants_data}")
                
                if number_of_people < 2:
                    return JsonResponse({'error': 'Bill split requires at least 2 people'}, status=400)
                
                if len(participants_data) != number_of_people:
                    return JsonResponse({'error': f'Please provide information for all {number_of_people} participants'}, status=400)
                
                # Create BillSplit
                bill_split = BillSplit.objects.create(
                    order=order,
                    number_of_people=number_of_people
                )
                logger.info(f"Created BillSplit {bill_split.id} with {number_of_people} people")
                
                # Calculate amount per person
                amount_per_person = total_amount / number_of_people
                logger.debug(f"Total amount: {total_amount}, Amount per person: {amount_per_person}")
                
                # Create participants and send notifications
                notification_errors = []
                for participant_data in participants_data:
                    name = participant_data.get('name', '').strip()
                    email = participant_data.get('email', '').strip()
                    
                    logger.debug(f"Processing participant: {name} ({email})")
                    
                    if not name or not email:
                        logger.warning(f"Skipping participant with missing name or email: name='{name}', email='{email}'")
                        continue
                    
                    # Create participant
                    participant = BillSplitParticipant.objects.create(
                        bill_split=bill_split,
                        name=name,
                        email=email,
                        amount=amount_per_person
                    )
                    logger.info(f"Created BillSplitParticipant {participant.id}: {name} ({email})")
                    
                    # Send notification email
                    try:
                        send_bill_split_notification(participant, order, order_items_list, total_amount)
                        participant.notified = True
                        participant.notified_at = timezone.now()
                        participant.save()
                        logger.info(f"Marked participant {participant.id} as notified")
                    except Exception as e:
                        error_msg = f"Failed to notify {name}: {str(e)}"
                        logger.error(error_msg)
                        notification_errors.append(error_msg)
                
                # Clear cart after successful order
                if cart:
                    cart.items.all().delete()
                    logger.info(f"Cleared cart for user {request.user.username}")
                
                logger.info(f"Bill split order {order.id} completed successfully")
                
                # Fetch the bill split and participants from database
                bill_split = BillSplit.objects.get(order=order)
                participants = bill_split.participants.all()
                
                # Redirect to payment page
                context = {
                    'order_id': order.id,
                    'order': order,
                    'total_amount': total_amount,
                    'order_items': order_items_list,
                    'timestamp': timezone.now(),
                    'user': request.user,
                    'is_bill_split': True,
                    'bill_split': bill_split,
                    'participants': participants,
                    'amount_per_person': total_amount / number_of_people,
                    'is_confirmed': order.is_confirmed,
                    'payment_id': payment.id
                }
                return render(request, 'Billing/payment.html', context)
            
            else:
                # Regular order (dine-in or to-go)
                # Clear cart after successful order
                if cart:
                    cart.items.all().delete()
                
                # Redirect to payment page
                context = {
                    'order_id': order.id,
                    'order': order,
                    'total_amount': total_amount,
                    'order_items': order_items_list,
                    'timestamp': timezone.now(),
                    'user': request.user,
                    'is_confirmed': order.is_confirmed,
                    'payment_id': payment.id
                }
                return render(request, 'Billing/payment.html', context)
    
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def send_bill_split_notification(participant, order, order_items, total_amount):
    """Send email notification to bill split participant"""
    subject = f'Bill Split Notification - Order #{order.id}'
    
    # Build order items list
    items_text = '\n'.join([
        f"  • {item['name']} (×{item['quantity']}) - Rs. {item['price'] * item['quantity']:.2f}"
        for item in order_items
    ])
    
    message = f"""Hello {participant.name},

You have been included in a bill split for Order #{order.id}.

Order Details:
{items_text}

Total Bill Amount: Rs. {total_amount:.2f}
Your Share: Rs. {participant.amount:.2f}

Please settle your portion of the bill.

Thank you for dining with us!

Best regards,
Smart Dine & Order Team
"""
    
    # Get email settings
    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@dineinandorder.com')
    recipient_email = participant.email.strip()
    
    logger.info(f"Attempting to send bill split notification email to {recipient_email}")
    logger.debug(f"Email content:\nSubject: {subject}\nTo: {recipient_email}\nMessage preview: {message[:100]}...")
    
    # Validate email format
    if not recipient_email or '@' not in recipient_email:
        error_msg = f"Invalid email address: {recipient_email}"
        logger.error(error_msg)
        raise ValueError(error_msg)
    
    max_retries = 3
    retry_count = 0
    last_error = None
    
    while retry_count < max_retries:
        try:
            send_mail(
                subject,
                message,
                from_email,
                [recipient_email],
                fail_silently=False,
            )
            logger.info(f"✅ Successfully sent notification email to {recipient_email}")
            return True
        except Exception as e:
            retry_count += 1
            last_error = str(e)
            logger.warning(f"Email send attempt {retry_count}/{max_retries} failed for {recipient_email}: {str(e)}")
            
            if retry_count < max_retries:
                import time
                wait_time = 2 ** retry_count  # Exponential backoff: 2, 4, 8 seconds
                logger.info(f"Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
            else:
                logger.error(f"❌ Failed to send email to {recipient_email} after {max_retries} attempts. Last error: {last_error}", exc_info=True)
                raise Exception(f"Failed to send email to {recipient_email}: {last_error}")


@require_http_methods(["GET"])
def order_status(request, order_id):
    """API endpoint: Check if an order has been confirmed by the chef"""
    try:
        order = Order.objects.get(id=order_id)
        return JsonResponse({
            'success': True,
            'order_id': order.id,
            'is_confirmed': order.is_confirmed,
            'status': order.status,
        })
    except Order.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Order not found'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)
