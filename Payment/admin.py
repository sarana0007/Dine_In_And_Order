from django.contrib import admin
from .models import Payment  # import from models.py, not inside models.py

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('order', 'amount', 'status')


