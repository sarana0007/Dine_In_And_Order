from django.urls import path
from .views import checkout, google_login, google_callback

urlpatterns = [
    path('checkout/', checkout, name='checkout'),
    path('google-login/', google_login, name='google_login'),
    path('google-callback/', google_callback, name='google_callback'),
]


