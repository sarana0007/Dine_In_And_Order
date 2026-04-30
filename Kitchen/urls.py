from django.urls import path
from . import views

app_name = 'kitchen'

urlpatterns = [
    path('login/', views.chef_login, name='chef_login'),
    path('dashboard/', views.kitchen_dashboard, name='kitchen_dashboard'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('order/<int:order_id>/confirm/', views.confirm_order, name='confirm_order'),
    path('order/<int:order_id>/ready/', views.mark_order_ready, name='mark_order_ready'),
    path('logout/', views.chef_logout, name='chef_logout'),
]
