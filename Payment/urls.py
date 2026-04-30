from django.urls import path
from . import views

urlpatterns = [
    # Payment endpoints
    path('api/order/<int:order_id>/payment-details/', views.get_order_for_payment, name='get_order_for_payment'),
    path('api/initiate/', views.initiate_payment, name='initiate_payment'),
    path('api/complete/', views.complete_payment, name='complete_payment'),
    path('api/<int:payment_id>/status/', views.payment_status, name='payment_status'),
]
