from django.db import models
from django.utils import timezone
from Orders.models import Order

class Payment(models.Model):
    PAYMENT_STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('PROCESSING', 'Processing'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
        ('REFUNDED', 'Refunded'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('CREDIT_CARD', 'Credit Card'),
        ('DEBIT_CARD', 'Debit Card'),
        ('DIGITAL_WALLET', 'Digital Wallet'),
        ('BANK_TRANSFER', 'Bank Transfer'),
        ('ESEWA', 'eSewa'),
    ]
    
    PAYMENT_GATEWAY_CHOICES = [
        ('STRIPE', 'Stripe'),
        ('PAYPAL', 'PayPal'),
        ('ESEWA', 'eSewa'),
    ]
    
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='PENDING')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, null=True, blank=True)
    
    # Transaction details
    transaction_id = models.CharField(max_length=100, unique=True, null=True, blank=True)
    payment_gateway = models.CharField(max_length=50, choices=PAYMENT_GATEWAY_CHOICES, null=True, blank=True)
    
    # eSewa specific fields
    esewa_transaction_uuid = models.CharField(max_length=255, unique=True, null=True, blank=True, 
                                              help_text="eSewa transaction UUID")
    esewa_refid = models.CharField(max_length=100, null=True, blank=True, 
                                    help_text="eSewa Reference ID")
    gateway_response = models.JSONField(null=True, blank=True, 
                                       help_text="Full gateway response from payment provider")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Payment {self.id} - Order #{self.order.id} - Rs. {self.amount} ({self.status})"
    
    def mark_as_completed(self):
        """Mark payment as completed"""
        self.status = 'COMPLETED'
        self.paid_at = timezone.now()
        self.order.payment_status = 'PAID'
        self.order.save()
        self.save()
