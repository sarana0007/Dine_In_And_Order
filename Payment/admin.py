from django.contrib import admin
from .models import Payment

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'amount', 'status', 'payment_method', 'paid_at')
    list_filter = ('status', 'payment_method', 'created_at', 'paid_at')
    search_fields = ('order__id', 'transaction_id')
    readonly_fields = ('created_at', 'updated_at', 'paid_at')
    
    fieldsets = (
        ('Order Information', {
            'fields': ('order', 'amount')
        }),
        ('Payment Details', {
            'fields': ('status', 'payment_method', 'transaction_id', 'payment_gateway')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'paid_at'),
            'classes': ('collapse',)
        }),
    )


