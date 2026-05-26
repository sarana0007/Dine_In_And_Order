"""
Auto-generated migration for eSewa Payment Integration
Adds eSewa-specific fields and updates payment choices
"""

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('Payment', '0002_payment_created_at_payment_paid_at_and_more'),
    ]

    operations = [
        # Add eSewa-specific fields
        migrations.AddField(
            model_name='payment',
            name='esewa_transaction_uuid',
            field=models.CharField(blank=True, help_text='eSewa transaction UUID', max_length=255, null=True, unique=True),
        ),
        migrations.AddField(
            model_name='payment',
            name='esewa_refid',
            field=models.CharField(blank=True, help_text='eSewa Reference ID', max_length=100, null=True),
        ),
        migrations.AddField(
            model_name='payment',
            name='gateway_response',
            field=models.JSONField(blank=True, help_text='Full gateway response from payment provider', null=True),
        ),
        # Update payment_method with ESEWA choice
        migrations.AlterField(
            model_name='payment',
            name='payment_method',
            field=models.CharField(blank=True, choices=[('CREDIT_CARD', 'Credit Card'), ('DEBIT_CARD', 'Debit Card'), ('DIGITAL_WALLET', 'Digital Wallet'), ('BANK_TRANSFER', 'Bank Transfer'), ('ESEWA', 'eSewa')], max_length=20, null=True),
        ),
        # Update payment_gateway with ESEWA choice and choices constraint
        migrations.AlterField(
            model_name='payment',
            name='payment_gateway',
            field=models.CharField(blank=True, choices=[('STRIPE', 'Stripe'), ('PAYPAL', 'PayPal'), ('ESEWA', 'eSewa')], max_length=50, null=True),
        ),
    ]
