# eSewa Payment Integration Guide

## Overview
This document provides complete documentation for the eSewa payment gateway integration in the DineIn_And_Order application.

## Test Credentials

### eSewa Account
- **eSewa ID**: 9806800001/2/3/4/5
- **Password**: Nepal@123
- **MPIN**: 1122

### Merchant Configuration
- **Merchant Code**: EPAYTEST
- **Secret Key**: 8gBm/:&EnhH.1/q

### SDK Integration (For Frontend)
- **Client ID**: JB0BBQ4aD0UqIThFJwAKBgAXEUkEGQUBBAwdOgABHD4DChwUAB0R
- **Client Secret**: BhwIWQQADhIYSxILExMcAgFXFhcOBwAKBgAXEQ==

## API Endpoints

### 1. Get eSewa Payment Configuration
**Endpoint**: `GET /payment/api/esewa/{payment_id}/config/`

**Authentication**: Required (User must own the order)

**Response**:
```json
{
  "success": true,
  "payment_id": 1,
  "order_id": 1,
  "amount": 500.00,
  "transaction_uuid": "uuid-string",
  "gateway_url": "https://uat.esewa.com.np/epay/main",
  "payment_data": {
    "amount": 500.0,
    "merchant_code": "EPAYTEST",
    "transaction_uuid": "uuid-string",
    "signature": "generated-signature",
    "product_code": "EPAYTEST",
    "success_url": "http://localhost:8000/payment/esewa/success/",
    "failure_url": "http://localhost:8000/payment/esewa/failure/"
  },
  "currency": "NPR",
  "payment_method": "eSewa"
}
```

### 2. Verify eSewa Payment
**Endpoint**: `POST /payment/api/esewa/verify/`

**Authentication**: Required

**Request Body**:
```json
{
  "payment_id": 1,
  "transaction_uuid": "uuid-string"
}
```

**Response**:
```json
{
  "success": true,
  "verified": true,
  "payment_id": 1,
  "order_id": 1,
  "transaction_id": "esewa-transaction-code",
  "payment_status": "COMPLETED",
  "order_status": "PREPARING",
  "message": "Payment verified successfully! Your order is being prepared."
}
```

### 3. Payment Success Callback
**Endpoint**: `GET /payment/esewa/success/`

**Parameters** (from eSewa):
- `oid`: Order ID (Payment ID in our system)
- `rid`: Reference ID from eSewa

**Response**: HTML page with payment verification status

### 4. Payment Failure Callback
**Endpoint**: `GET /payment/esewa/failure/`

**Parameters** (from eSewa):
- `oid`: Order ID (Payment ID in our system)

**Response**: HTML error page

## Integration Flow

### Backend Flow
```
1. Order Creation (Order Status: PENDING)
   ↓
2. User Initiates Payment (POST /payment/api/initiate/)
   ↓
3. Get eSewa Config (GET /payment/api/esewa/{payment_id}/config/)
   - Generate transaction UUID
   - Create payment signature
   - Return gateway URL and payment data
   ↓
4. User Redirected to eSewa Payment Gateway
   - eSewa processes payment
   - User completes payment at eSewa
   ↓
5. eSewa Redirects to Success URL
   - Frontend receives oid (payment_id) and rid (reference_id)
   ↓
6. Verify Payment (POST /payment/api/esewa/verify/)
   - Call eSewa API to verify transaction
   - Update Payment model with transaction details
   - Update Order status to PREPARING
   - Send to Kitchen
   ↓
7. Order Preparation (Order Status: PREPARING → READY → COMPLETED)
```

### Frontend Implementation (React/Vue Example)

#### Step 1: Initiate Payment
```javascript
// After order is created, get payment config
const response = await fetch(`/payment/api/esewa/${paymentId}/config/`, {
  method: 'GET',
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  }
});

const data = await response.json();
```

#### Step 2: Redirect to eSewa Gateway
```javascript
// Create form and submit to eSewa
const form = document.createElement('form');
form.method = 'POST';
form.action = data.gateway_url;

Object.keys(data.payment_data).forEach(key => {
  const input = document.createElement('input');
  input.type = 'hidden';
  input.name = key;
  input.value = data.payment_data[key];
  form.appendChild(input);
});

document.body.appendChild(form);
form.submit();
```

#### Step 3: Handle Callback
After eSewa redirects user back:
```javascript
// Extract UUID from localStorage or query params
const queryParams = new URLSearchParams(window.location.search);
const transactionUuid = localStorage.getItem('transactionUuid');

// Verify payment
const verifyResponse = await fetch('/payment/api/esewa/verify/', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json',
    'X-CSRFToken': getCookie('csrftoken')
  },
  body: JSON.stringify({
    payment_id: paymentId,
    transaction_uuid: transactionUuid
  })
});

const verifyData = await verifyResponse.json();

if (verifyData.verified) {
  // Payment successful, redirect to order status
  window.location.href = `/order/${verifyData.order_id}/`;
} else {
  // Payment failed
  window.location.href = '/payment/failed/';
}
```

## Model Changes

### Payment Model Additions
```python
# eSewa-specific fields
esewa_transaction_uuid = models.CharField(
    max_length=255, 
    unique=True, 
    null=True, 
    blank=True,
    help_text="eSewa transaction UUID"
)

esewa_refid = models.CharField(
    max_length=100, 
    null=True, 
    blank=True,
    help_text="eSewa Reference ID"
)

gateway_response = models.JSONField(
    null=True, 
    blank=True,
    help_text="Full gateway response from payment provider"
)

# Updated payment_method choices
PAYMENT_METHOD_CHOICES = [
    ('CREDIT_CARD', 'Credit Card'),
    ('DEBIT_CARD', 'Debit Card'),
    ('DIGITAL_WALLET', 'Digital Wallet'),
    ('BANK_TRANSFER', 'Bank Transfer'),
    ('ESEWA', 'eSewa'),  # NEW
]

# Updated payment_gateway choices
PAYMENT_GATEWAY_CHOICES = [
    ('STRIPE', 'Stripe'),
    ('PAYPAL', 'PayPal'),
    ('ESEWA', 'eSewa'),  # NEW
]
```

## Configuration

### Environment Variables (.env)
```
# eSewa Payment Gateway Credentials (Testing)
ESEWA_MERCHANT_CODE=EPAYTEST
ESEWA_MERCHANT_SECRET=8gBm/:&EnhH.1/q
ESEWA_CLIENT_ID=JB0BBQ4aD0UqIThFJwAKBgAXEUkEGQUBBAwdOgABHD4DChwUAB0R
ESEWA_CLIENT_SECRET=BhwIWQQADhIYSxILExMcAgFXFhcOBwAKBgAXEQ==
ESEWA_TEST_USER_ID=9806800001
ESEWA_TEST_PASSWORD=Nepal@123
ESEWA_TEST_MPIN=1122

# eSewa API Endpoints
ESEWA_API_URL=https://uat.esewa.com.np/api/v2
ESEWA_PAYMENT_GATEWAY_URL=https://uat.esewa.com.np/epay/main
ESEWA_VERIFY_URL=https://uat.esewa.com.np/api/v2/verify
```

### Production Configuration
When moving to production:
1. Get live eSewa merchant credentials
2. Update environment variables with production credentials:
   ```
   ESEWA_MERCHANT_CODE=<live-merchant-code>
   ESEWA_MERCHANT_SECRET=<live-secret>
   ESEWA_API_URL=https://esewa.com.np/api/v2
   ESEWA_PAYMENT_GATEWAY_URL=https://esewa.com.np/epay/main
   ESEWA_VERIFY_URL=https://esewa.com.np/api/v2/verify
   ```

## Security Considerations

1. **Signature Verification**: All payments are signed using SHA256 with merchant secret
2. **UUID Validation**: Each transaction has unique UUID to prevent replay attacks
3. **User Verification**: All API endpoints verify user ownership of orders
4. **HTTPS Only**: Production should use HTTPS only
5. **CSRF Protection**: All state-changing endpoints protected with CSRF tokens

## Testing

### Manual Testing Steps

1. **Setup**:
   ```bash
   # Apply migrations
   python manage.py migrate
   ```

2. **Create Order**:
   - Place an order through the application
   - Note the order ID and payment ID

3. **Initiate Payment**:
   - Call `GET /payment/api/esewa/{payment_id}/config/`
   - Receive payment configuration with signature

4. **Test Payment Gateway**:
   - Use test eSewa credentials:
     - ID: 9806800001
     - Password: Nepal@123
     - MPIN: 1122
   - Complete payment at eSewa UAT

5. **Verify Payment**:
   - eSewa redirects to success URL
   - Frontend calls verify endpoint
   - Check payment status updated to COMPLETED
   - Verify order status changed to PREPARING

### Expected Database States

**After Payment Initiated**:
```python
Payment {
  id: 1,
  status: 'PENDING',
  esewa_transaction_uuid: 'uuid-string',
  transaction_id: None,
  payment_gateway: None
}
```

**After Payment Completed**:
```python
Payment {
  id: 1,
  status: 'COMPLETED',
  esewa_transaction_uuid: 'uuid-string',
  transaction_id: 'esewa-transaction-code',
  payment_gateway: 'eSewa',
  paid_at: datetime.now(),
  gateway_response: {...}
}

Order {
  id: 1,
  status: 'PREPARING',
  payment_status: 'PAID',
  paid_at: datetime.now()
}
```

## Troubleshooting

### Issue: Signature Mismatch
**Cause**: Incorrect merchant secret or wrong data in signature
**Solution**: 
- Verify merchant secret in .env matches eSewa settings
- Check that amount, merchant code, UUID are correctly formatted

### Issue: Transaction Not Verified
**Cause**: eSewa API timeout or incorrect UUID
**Solution**:
- Check network connectivity to eSewa UAT
- Verify transaction UUID matches what was sent to eSewa
- Check eSewa API status

### Issue: Order Not Moving to PREPARING
**Cause**: Payment verification failed
**Solution**:
- Check payment status in database
- Review gateway response for error details
- Check order payment_status is set to 'PAID'

### Issue: CSRF Token Error
**Cause**: Missing or invalid CSRF token in POST requests
**Solution**:
- Include `X-CSRFToken` header in AJAX requests
- Get CSRF token from cookie or HTML form

## Logging

All eSewa operations are logged with the following format:

```
✅ eSewa Payment Initiated - Order: 1, Amount: 500.00, UUID: uuid-string
✅ eSewa Payment Verified - UUID: uuid-string, Amount: 500.00
✅ eSewa Signature Valid - UUID: uuid-string
✅ eSewa Payment COMPLETED - Order: 1, Amount: 500, Transaction: esewa-code

❌ eSewa Payment Verification Failed - UUID: uuid-string, Status: FAILED
❌ eSewa Signature Invalid - UUID: uuid-string
❌ eSewa API Request Error: [error message]
```

Check logs with:
```bash
# Django logs
tail -f logs/django.log

# Or in Django shell
from django.contrib.admin.models import LogEntry
LogEntry.objects.all().order_by('-action_time')[:10]
```

## Migration Guide

### From Manual Payment to eSewa

If you have existing orders without eSewa integration:

1. Existing pending payments remain unaffected
2. New orders can use eSewa payment
3. Manually paid orders can be marked as completed:
   ```python
   # In Django shell
   payment = Payment.objects.get(id=1)
   payment.status = 'COMPLETED'
   payment.payment_gateway = 'CASH'  # Mark as cash payment
   payment.save()
   ```

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review eSewa documentation: https://uat.esewa.com.np/
3. Check application logs for detailed error messages
4. Contact eSewa support for API issues

## Additional Resources

- [eSewa API Documentation](https://uat.esewa.com.np/developer)
- [Payment Model](./models.py)
- [eSewa Handler](./esewa.py)
- [Payment Views](./views.py)
