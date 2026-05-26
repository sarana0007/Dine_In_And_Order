from django.urls import path
from . import views

urlpatterns = [
    # Payment endpoints
    path('api/order/<int:order_id>/payment-details/', views.get_order_for_payment, name='get_order_for_payment'),
    path('api/initiate/', views.initiate_payment, name='initiate_payment'),
    path('api/complete/', views.complete_payment, name='complete_payment'),
    path('api/<int:payment_id>/status/', views.payment_status, name='payment_status'),
    
    # eSewa Payment Integration
    path('api/esewa/<int:payment_id>/config/', views.esewa_payment_config, name='esewa_payment_config'),
    path('api/esewa/verify/', views.esewa_verify_payment, name='esewa_verify_payment'),
    path('esewa/success/', views.esewa_payment_success, name='esewa_payment_success'),
    path('esewa/failure/', views.esewa_payment_failure, name='esewa_payment_failure'),
]
