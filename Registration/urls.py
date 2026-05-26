from django.urls import path
from .views import (
    register_view, login_view, logout_view, home_view, qr_view,
    qr_redirect_view, google_login_callback, add_to_cart, search_dishes,
    scan_qr_code, qr_scanner_view
)

urlpatterns = [
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('home/', home_view, name='home'),
    path('dinein/', qr_redirect_view, name='qr_redirect'),
    path('qr/', qr_view, name='qr'),
    path('qr-scanner/', qr_scanner_view, name='qr_scanner'),
    path('google-login-callback/', google_login_callback, name='google_login_callback'),
    path('api/add-to-cart/', add_to_cart, name='add_to_cart'),
    path('api/scan-qr/', scan_qr_code, name='scan_qr_code'),

    # Add this line to fix NoReverseMatch
    path('api/search-dishes/', search_dishes, name='search_dishes'),
    path('api/filter-dishes/', search_dishes, name='filter_dishes'),  # NEW: name matches template
]
