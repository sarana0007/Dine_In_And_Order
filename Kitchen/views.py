from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from django.utils import timezone
from Orders.models import Order, OrderItem, Cart, CartItem
from .models import Chef
import json

def is_chef(user):
    """Check if user is a chef"""
    if not user.is_authenticated:
        return False
    return hasattr(user, 'chef_profile') and user.chef_profile.is_active

@require_http_methods(["GET", "POST"])
def chef_login(request):
    """Chef login view"""
    if request.user.is_authenticated and is_chef(request.user):
        return redirect('kitchen:kitchen_dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()
        
        if not username or not password:
            messages.error(request, 'Please enter both username and password')
            return render(request, 'Kitchen/chef_login.html')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            # Check if user is a chef
            if is_chef(user):
                login(request, user)
                messages.success(request, f'Welcome, Chef {user.get_full_name() or user.username}!')
                return redirect('kitchen:kitchen_dashboard')
            else:
                messages.error(request, 'You do not have chef access. Please contact administration.')
        else:
            messages.error(request, 'Invalid username or password')
    
    return render(request, 'Kitchen/chef_login.html')

@login_required(login_url='kitchen:chef_login')
@user_passes_test(is_chef, login_url='kitchen:chef_login')
def kitchen_dashboard(request):
    """Kitchen dashboard - shows both active carts and pending orders"""
    
    # Get unpaid orders waiting for customer payment
    pending_orders = Order.objects.filter(
        status='PENDING', payment_status='UNPAID'
    ).prefetch_related('orderitem_set__item').order_by('-created_at')
    
    # Get paid orders ready for kitchen preparation
    confirmed_orders = Order.objects.filter(
        payment_status='PAID', status__in=['PENDING', 'PREPARING']
    ).prefetch_related('orderitem_set__item').order_by('-created_at')
    
    # Filter to only include orders with items
    pending_orders = [order for order in pending_orders if order.orderitem_set.exists()]
    confirmed_orders = [order for order in confirmed_orders if order.orderitem_set.exists()]
    
    # Get active carts with items from authenticated users (items being prepared)
    active_carts = Cart.objects.filter(
        user__isnull=False
    ).prefetch_related('items__item').order_by('-updated_at')
    
    # Filter to only carts with items
    active_carts = [cart for cart in active_carts if cart.items.exists()]
    
    # Combine all items being prepared (from both carts and orders)
    all_items = []
    
    # Add items from confirmed orders
    for order in confirmed_orders:
        for order_item in order.orderitem_set.all():
            all_items.append({
                'type': 'order',
                'id': order.id,
                'customer': order.user.get_full_name() or order.user.username,
                'item_name': order_item.item.name,
                'quantity': order_item.quantity,
                'created_at': order.created_at,
                'table': order.table_number,
                'status': order.status
            })
    
    # Add items from carts (in preparation)
    for cart in active_carts:
        for cart_item in cart.items.all():
            all_items.append({
                'type': 'cart',
                'id': cart.id,
                'customer': cart.user.get_full_name() or cart.user.username,
                'item_name': cart_item.item.name,
                'quantity': cart_item.quantity,
                'created_at': cart.updated_at,
                'table': None,
                'status': 'IN_CART'
            })
    
    # Sort by creation time (newest first)
    all_items.sort(key=lambda x: x['created_at'], reverse=True)
    
    context = {
        'pending_orders': pending_orders,
        'confirmed_orders': confirmed_orders,
        'active_carts': active_carts,
        'all_items': all_items,
        'total_pending': len(pending_orders),
        'total_confirmed': len(confirmed_orders),
        'total_carts': len(active_carts),
        'total_orders': len(pending_orders) + len(confirmed_orders) + len(active_carts),
    }
    
    return render(request, 'Kitchen/kitchen_dashboard.html', context)

@login_required(login_url='kitchen:chef_login')
@user_passes_test(is_chef, login_url='kitchen:chef_login')
def order_detail(request, order_id):
    """View detailed order information"""
    order = get_object_or_404(Order, id=order_id)
    order_items = order.orderitem_set.select_related('item').all()
    
    context = {
        'order': order,
        'order_items': order_items,
    }
    
    return render(request, 'Kitchen/order_detail.html', context)

@login_required(login_url='kitchen:chef_login')
@user_passes_test(is_chef, login_url='kitchen:chef_login')
@require_http_methods(["POST"])
def mark_order_ready(request, order_id):
    """Mark an order as ready (AJAX)"""
    if request.headers.get('X-Requested-With') != 'XMLHttpRequest':
        return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)
    
    order = get_object_or_404(Order, id=order_id)
    
    try:
        from django.utils import timezone
        order.status = 'READY'
        order.ready_at = timezone.now()
        order.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Order marked as ready',
            'order_id': order.id,
            'status': order.get_status_display()
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=400)

@login_required(login_url='kitchen:chef_login')
@user_passes_test(is_chef, login_url='kitchen:chef_login')
@require_http_methods(["POST"])
def confirm_order(request, order_id):
    """Chef confirms an order - allows payment to proceed (AJAX)"""
    if request.headers.get('X-Requested-With') != 'XMLHttpRequest':
        return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)
    
    order = get_object_or_404(Order, id=order_id)
    
    try:
        from django.utils import timezone
        order.is_confirmed = True
        order.confirmed_at = timezone.now()
        order.confirmed_by = request.user
        order.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Order confirmed! Customer can now proceed to payment.',
            'order_id': order.id,
            'is_confirmed': order.is_confirmed
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=400)

@login_required(login_url='kitchen:chef_login')
def chef_logout(request):
    """Chef logout view"""
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('kitchen:chef_login')
