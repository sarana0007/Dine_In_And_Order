from django.urls import path
from .views import checkout, google_login, google_callback, order_status

urlpatterns = [
    path('checkout/', checkout, name='checkout'),
    path('google-login/', google_login, name='google_login'),
    path('google-callback/', google_callback, name='google_callback'),
    path('order/<int:order_id>/status/', order_status, name='order_status'),
]




