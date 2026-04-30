from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from django.views.decorators.cache import cache_page

urlpatterns = [
    path('admin/', admin.site.urls),

    # Redirect root URL '/' to '/home/'
    path('', RedirectView.as_view(url='/home/', permanent=False)),
    
    # Add favicon redirect to eliminate 404 errors
    path('favicon.ico', RedirectView.as_view(url='/static/image/favicon.ico', permanent=True)),

    # Your Registration app URLs
    path('', include('Registration.urls')),

    # Billing app URLs
    path('billing/', include('Billing.urls')),
    
    # Payment app URLs
    path('payment/', include('Payment.urls')),

    # Kitchen app URLs
    path('kitchen/', include('Kitchen.urls')),

    # Allauth URLs for login/signup/social login
    path('accounts/', include('allauth.urls')),
]
