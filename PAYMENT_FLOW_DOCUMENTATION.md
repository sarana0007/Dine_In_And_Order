# End-of-Meal Payment Flow Implementation

## Overview
The payment system has been redesigned so customers pay **AFTER they finish eating** when the order is marked as `COMPLETED`.

## Changes Made

### 1. **Order Model Updates** (`Orders/models.py`)
Added payment-related fields to the `Order` model:

```python
PAYMENT_STATUS_CHOICES = [
    ('UNPAID', 'Unpaid'),
    ('PENDING_PAYMENT', 'Pending Payment'),
    ('PAID', 'Paid'),
]

# New fields added:
- payment_status: CharField (tracks if order has been paid)
- total_amount: DecimalField (stores order total for payment)
- completed_at: DateTimeField (when order was marked completed)
```

### 2. **Payment Model Enhancements** (`Payment/models.py`)
Completely restructured the `Payment` model:

```python
- order: OneToOneField (unique payment per order)
- amount: DecimalField (payment amount)
- status: CharField (PENDING, PROCESSING, COMPLETED, FAILED, REFUNDED)
- payment_method: CharField (CREDIT_CARD, DEBIT_CARD, DIGITAL_WALLET, BANK_TRANSFER)
- transaction_id: CharField (unique transaction identifier)
- payment_gateway: CharField (Stripe, PayPal, etc.)
- created_at, paid_at, updated_at: DateTimeField (timestamps)
```

Added `mark_as_completed()` method to atomically update payment and order status.

### 3. **Payment API Endpoints** (`Payment/views.py`)

#### GET `/payment/api/order/<order_id>/payment-details/`
**When:** Customer clicks "Pay" after order is completed
**Returns:** Order details and total amount for payment

```json
{
  "success": true,
  "order_id": 123,
  "total_amount": 2500.00,
  "payment_status": "UNPAID",
  "order_items": [
    {
      "name": "Momos",
      "quantity": 2,
      "price": 200.00,
      "total": 400.00
    }
  ],
  "payment_id": 45
}
```

#### POST `/payment/api/initiate/`
**When:** Customer initiates payment (selects payment method)
**Payload:**
```json
{
  "order_id": 123,
  "payment_method": "CREDIT_CARD"
}
```
**Returns:** Payment preparation details
```json
{
  "success": true,
  "payment_id": 45,
  "order_id": 123,
  "amount": 2500.00,
  "currency": "NPR",
  "status": "ready_for_payment"
}
```

#### POST `/payment/api/complete/`
**When:** Payment gateway confirms successful transaction
**Payload:**
```json
{
  "payment_id": 45,
  "transaction_id": "txn_1234567890",
  "payment_gateway": "Stripe"
}
```
**Returns:** Payment confirmation
```json
{
  "success": true,
  "payment_id": 45,
  "order_id": 123,
  "transaction_id": "txn_1234567890",
  "status": "COMPLETED",
  "message": "Payment completed successfully!"
}
```

#### GET `/payment/api/<payment_id>/status/`
**When:** Check payment status at any time
**Returns:** Current payment status

---

## Payment Flow Diagram

```
1. Order is Placed
   ↓
2. Kitchen Prepares Order
   ↓
3. Kitchen Marks Order as READY
   ↓
4. Customer Eats
   ↓
5. Kitchen/Staff Marks Order as COMPLETED
   ↓
6. Payment System Activated
   ↓
7. Customer Requests Payment (Clicks "Pay Now")
   ↓
8. GET /payment/api/order/<order_id>/payment-details/ 
   → Get order total and items
   ↓
9. Customer Selects Payment Method
   ↓
10. POST /payment/api/initiate/
    → Initialize payment with gateway
    ↓
11. Payment Gateway Interface (Stripe/PayPal/etc.)
    → Process credit card, digital wallet, etc.
    ↓
12. Success Callback from Gateway
    ↓
13. POST /payment/api/complete/
    → Record successful transaction
    ↓
14. Update Order: payment_status = 'PAID'
    ↓
15. Show Success Message
```

---

## Integration with Kitchen Portal

The Kitchen app needs to mark orders as COMPLETED. Update your Kitchen views:

```python
from Orders.models import Order
from django.utils import timezone

# When marking order as complete
order = Order.objects.get(id=order_id)
order.status = 'COMPLETED'
order.completed_at = timezone.now()
order.payment_status = 'PENDING_PAYMENT'  # Customer now needs to pay
order.save()
```

---

## Frontend Integration Example (JavaScript/React)

```javascript
// Step 1: When customer clicks "Pay" button after order is completed
async function handlePaymentClick(orderId) {
  try {
    // Get payment details
    const response = await fetch(`/payment/api/order/${orderId}/payment-details/`);
    const data = await response.json();
    
    if (!data.success) {
      alert(data.error);
      return;
    }
    
    // Display order items and total
    console.log(`Total Amount: Rs. ${data.total_amount}`);
    console.log('Items:', data.order_items);
    
    // Show payment method selection
    selectPaymentMethod(data);
  } catch (error) {
    console.error('Error:', error);
  }
}

// Step 2: Customer selects payment method and initiates payment
async function initiatePayment(orderId, paymentMethod) {
  try {
    const response = await fetch('/payment/api/initiate/', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        order_id: orderId,
        payment_method: paymentMethod
      })
    });
    
    const data = await response.json();
    
    if (data.success) {
      // Integrate with your payment gateway (Stripe, PayPal, etc.)
      // For Stripe example:
      const stripe = Stripe('YOUR_STRIPE_PUBLIC_KEY');
      
      // Create payment element and handle transaction
      // ...payment gateway specific code...
      
      return data.payment_id;
    }
  } catch (error) {
    console.error('Error:', error);
  }
}

// Step 3: After successful payment from gateway
async function completePayment(paymentId, transactionId, gateway) {
  try {
    const response = await fetch('/payment/api/complete/', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        payment_id: paymentId,
        transaction_id: transactionId,
        payment_gateway: gateway
      })
    });
    
    const data = await response.json();
    
    if (data.success) {
      alert('Payment completed! Thank you for dining with us!');
      // Redirect to receipt/confirmation page
      window.location.href = '/order/receipt/' + data.order_id;
    } else {
      alert('Payment failed: ' + data.error);
    }
  } catch (error) {
    console.error('Error:', error);
  }
}
```

---

## Database Changes

### Orders Table
- ✅ `total_amount` - Stores order total
- ✅ `payment_status` - UNPAID, PENDING_PAYMENT, or PAID
- ✅ `completed_at` - When order was completed

### Payment Table
- ✅ `status` - Enhanced with more detailed statuses
- ✅ `payment_method` - Records how customer paid
- ✅ `transaction_id` - Unique payment gateway transaction ID
- ✅ `payment_gateway` - Which gateway processed (Stripe, PayPal, etc.)
- ✅ `paid_at` - Timestamp of payment completion
- ✅ `created_at`, `updated_at` - Timestamps

---

## Payment Gateway Integration (Next Steps)

To fully integrate an online payment gateway:

### For Stripe:
1. Install: `pip install stripe`
2. Set `STRIPE_PUBLIC_KEY` and `STRIPE_SECRET_KEY` in settings
3. Create checkout session in `initiate_payment` view
4. Handle webhook for payment confirmation

### For PayPal:
1. Install: `pip install paypalrestsdk`
2. Set PayPal API credentials
3. Create payment in `initiate_payment` view
4. Verify IPN (Instant Payment Notification)

### Current Implementation
Currently, the system is **gateway-agnostic** - it accepts `transaction_id` and `payment_gateway` parameters from any payment provider.

---

## Testing the Flow

### Test with Django Shell:
```python
from Orders.models import Order
from Payment.models import Payment
from django.utils import timezone
from decimal import Decimal

# Create test order
order = Order.objects.create(
    user_id=1,
    status='COMPLETED',
    payment_status='UNPAID',
    total_amount=Decimal('2500.00'),
    completed_at=timezone.now()
)

# Create payment
payment = Payment.objects.create(
    order=order,
    amount=Decimal('2500.00'),
    status='PENDING',
    payment_method='CREDIT_CARD'
)

# Simulate successful payment
payment.mark_as_completed()

# Check results
print(f"Order Payment Status: {order.payment_status}")  # Should be PAID
print(f"Payment Status: {payment.status}")  # Should be COMPLETED
```

---

## Admin Interface

The Payment admin has been enhanced with:
- List view showing payment ID, order, amount, status, method, and payment date
- Filters for status, payment method, and date range
- Search by order ID or transaction ID
- Read-only timestamp fields

---

## Important Notes

1. **No payment is taken until order is COMPLETED**
   - Payment can only be initiated for completed orders
   - API will return 400 error if order status != COMPLETED

2. **One payment per order**
   - Payment has OneToOneField relationship with Order
   - Prevents duplicate payments

3. **User authentication required**
   - All payment endpoints require login
   - Users can only view/pay their own orders

4. **Atomic transactions**
   - Payment and Order status updates are atomic
   - Both succeed or both fail together

5. **For Bill Splitting**
   - Each participant still pays their share at the end
   - Same payment system applies to split orders
