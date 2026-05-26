from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from django.utils import timezone
from django.db.models import Sum, Count
from datetime import timedelta, date
import json

@staff_member_required
def admin_dashboard(request):
    today = timezone.now().date()
    week_ago = today - timedelta(days=6)

    try:
        from Orders.models import Order, OrderItem
        from django.contrib.auth.models import User

        total_orders    = Order.objects.count()
        today_orders    = Order.objects.filter(created_at__date=today).count()
        pending_orders  = Order.objects.filter(status='PENDING').count()
        preparing_orders= Order.objects.filter(status='PREPARING').count()
        ready_orders    = Order.objects.filter(status='READY').count()
        completed_orders= Order.objects.filter(status='COMPLETED').count()

        total_revenue = Order.objects.filter(
            payment_status='PAID'
        ).aggregate(t=Sum('total_amount'))['t'] or 0
        total_revenue = round(total_revenue, 2)

        today_revenue = Order.objects.filter(
            payment_status='PAID', paid_at__date=today
        ).aggregate(t=Sum('total_amount'))['t'] or 0
        today_revenue = round(today_revenue, 2)

        total_customers  = User.objects.filter(is_staff=False).count()
        today_customers  = User.objects.filter(is_staff=False, date_joined__date=today).count()

        # Weekly orders (last 7 days)
        week_labels = []
        week_data   = []
        for i in range(6, -1, -1):
            d = today - timedelta(days=i)
            week_labels.append(d.strftime('%a'))
            week_data.append(Order.objects.filter(created_at__date=d).count())

        # Top selling items
        top_items = (
            OrderItem.objects
            .values('item__name')
            .annotate(total=Count('id'))
            .order_by('-total')[:5]
        )

        recent_orders = Order.objects.order_by('-created_at')[:8]

    except Exception:
        total_orders = today_orders = pending_orders = 0
        preparing_orders = ready_orders = completed_orders = 0
        total_revenue = today_revenue = 0
        total_customers = today_customers = 0
        week_labels = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun']
        week_data   = [0,0,0,0,0,0,0]
        top_items   = []
        recent_orders = []

    context = {
        'title': 'Dashboard',
        'today': today.strftime('%B %d, %Y'),
        'total_orders': total_orders,
        'today_orders': today_orders,
        'pending_orders': pending_orders,
        'preparing_orders': preparing_orders,
        'ready_orders': ready_orders,
        'completed_orders': completed_orders,
        'total_revenue': total_revenue,
        'today_revenue': today_revenue,
        'total_customers': total_customers,
        'today_customers': today_customers,
        'week_labels': json.dumps(week_labels),
        'week_data': json.dumps(week_data),
        'top_items': top_items,
        'recent_orders': recent_orders,
    }
    return render(request, 'admin/index.html', context)
