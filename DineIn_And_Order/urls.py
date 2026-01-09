from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),

    # Redirect root URL '/' to '/home/'
    path('', RedirectView.as_view(url='/home/', permanent=False)),

    # Your Registration app URLs
    path('', include('Registration.urls')),

    # Billing app URLs
    path('billing/', include('Billing.urls')),

    # Allauth URLs for login/signup/social login
    path('accounts/', include('allauth.urls')),
]
