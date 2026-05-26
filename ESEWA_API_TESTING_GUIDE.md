# eSewa Payment Integration - API Testing Guide

This guide provides curl commands and API examples for testing the eSewa payment integration.

## Prerequisites

- Application running on `http://localhost:8000`
- User authenticated with valid token
- Order created with ID (e.g., 1)
- CSRF token available (for POST requests)

## 1. Get Order Payment Details

**Endpoint**: `GET /payment/api/order/{order_id}/payment-details/`

**Purpose**: Get order details and create payment record

```bash
curl -H "Authorization: Bearer TOKEN" \
  http://localhost:8000/payment/api/order/1/payment-details/
```

**Expected Response**:
```json
{
  "success": true,
  "order_id": 1,
  "total_amount": 500.00,
  "payment_status": "UNPAID",
  "order_status": "PENDING",
  "table_number": 1,
  "payment_id": 1,
  "order_items": [
    {
      "name": "Pizza",
      "quantity": 2,
      "price": 200.0,
      "total": 400.0
    }
  ]
}
```

## 2. Initiate Payment

**Endpoint**: `POST /payment/api/initiate/`

**Purpose**: Initialize payment for an order

```bash
curl -X POST \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -H "X-CSRFToken: CSRF_TOKEN" \
  -d '{
    "order_id": 1,
    "payment_method": "ESEWA"
  }' \
  http://localhost:8000/payment/api/initiate/
```

**Expected Response**:
```json
{
  "success": true,
  "payment_id": 1,
  "order_id": 1,
  "amount": 500.00,
  "currency": "NPR",
  "status": "ready_for_payment",
  "message": "Payment initiated. Proceed with payment."
}
```

## 3. Get eSewa Payment Configuration

**Endpoint**: `GET /payment/api/esewa/{payment_id}/config/`

**Purpose**: Get payment form data and signature for eSewa gateway

```bash
curl -H "Authorization: Bearer TOKEN" \
  http://localhost:8000/payment/api/esewa/1/config/
```

**Expected Response**:
```json
{
  "success": true,
  "payment_id": 1,
  "order_id": 1,
  "amount": 500.00,
  "transaction_uuid": "550e8400-e29b-41d4-a716-446655440000",
  "gateway_url": "https://uat.esewa.com.np/epay/main",
  "payment_data": {
    "amount": 500.0,
    "merchant_code": "EPAYTEST",
    "transaction_uuid": "550e8400-e29b-41d4-a716-446655440000",
    "signature": "a1b2c3d4e5f6...",
    "product_code": "EPAYTEST",
    "success_url": "http://localhost:8000/payment/esewa/success/",
    "failure_url": "http://localhost:8000/payment/esewa/failure/",
    "total_amount": 500.0,
    "product_delivery_charge": "0",
    "product_service_charge": "0",
    "tax_amount": "0",
    "signed_field_names": "total_amount,transaction_uuid,product_code"
  },
  "currency": "NPR",
  "payment_method": "eSewa"
}
```

## 4. Submit to eSewa Gateway

**Note**: This is done in frontend, typically with an HTML form

```html
<form method="POST" action="https://uat.esewa.com.np/epay/main">
  <input type="hidden" name="amount" value="500.0">
  <input type="hidden" name="merchant_code" value="EPAYTEST">
  <input type="hidden" name="transaction_uuid" value="550e8400-e29b-41d4-a716-446655440000">
  <input type="hidden" name="signature" value="a1b2c3d4e5f6...">
  <input type="hidden" name="product_code" value="EPAYTEST">
  <input type="hidden" name="success_url" value="http://localhost:8000/payment/esewa/success/">
  <input type="hidden" name="failure_url" value="http://localhost:8000/payment/esewa/failure/">
  <input type="hidden" name="total_amount" value="500.0">
  <input type="hidden" name="product_delivery_charge" value="0">
  <input type="hidden" name="product_service_charge" value="0">
  <input type="hidden" name="tax_amount" value="0">
  <input type="hidden" name="signed_field_names" value="total_amount,transaction_uuid,product_code">
  <button type="submit">Proceed to eSewa Payment</button>
</form>
```

**Test with**:
- ID: `9806800001`
- Password: `Nepal@123`
- MPIN: `1122`

## 5. Verify eSewa Payment

**Endpoint**: `POST /payment/api/esewa/verify/`

**Purpose**: Verify payment after redirect from eSewa

```bash
curl -X POST \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -H "X-CSRFToken: CSRF_TOKEN" \
  -d '{
    "payment_id": 1,
    "transaction_uuid": "550e8400-e29b-41d4-a716-446655440000"
  }' \
  http://localhost:8000/payment/api/esewa/verify/
```

**Expected Response (Success)**:
```json
{
  "success": true,
  "verified": true,
  "payment_id": 1,
  "order_id": 1,
  "transaction_id": "10000211127",
  "payment_status": "COMPLETED",
  "order_status": "PREPARING",
  "message": "Payment verified successfully! Your order is being prepared."
}
```

**Expected Response (Failed)**:
```json
{
  "success": false,
  "verified": false,
  "status": "FAILED",
  "message": "Payment verification pending or failed"
}
```

## 6. Check Payment Status

**Endpoint**: `GET /payment/api/{payment_id}/status/`

**Purpose**: Check current payment status

```bash
curl -H "Authorization: Bearer TOKEN" \
  http://localhost:8000/payment/api/1/status/
```

**Expected Response**:
```json
{
  "success": true,
  "payment_id": 1,
  "order_id": 1,
  "amount": 500.00,
  "status": "COMPLETED",
  "payment_method": "ESEWA",
  "transaction_id": "10000211127",
  "order_status": "PREPARING",
  "order_payment_status": "PAID",
  "created_at": "2026-05-12T10:30:00Z",
  "paid_at": "2026-05-12T10:35:00Z"
}
```

## Full Test Workflow

### Step 1: Create an order
```bash
# Use your application's order creation endpoint
# Note the order_id returned
```

### Step 2: Get payment details
```bash
curl -H "Authorization: Bearer TOKEN" \
  http://localhost:8000/payment/api/order/1/payment-details/
```
Save the `payment_id` from response.

### Step 3: Initiate payment
```bash
curl -X POST \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -H "X-CSRFToken: CSRF_TOKEN" \
  -d '{"order_id": 1, "payment_method": "ESEWA"}' \
  http://localhost:8000/payment/api/initiate/
```

### Step 4: Get eSewa config
```bash
curl -H "Authorization: Bearer TOKEN" \
  http://localhost:8000/payment/api/esewa/1/config/
```
Save the `transaction_uuid` from response.

### Step 5: Submit form to eSewa
Use the `gateway_url` and `payment_data` to create an HTML form and submit it to eSewa.

### Step 6: Log in at eSewa
- Use test credentials:
  - ID: `9806800001`
  - Password: `Nepal@123`
  - MPIN: `1122`

### Step 7: Complete payment
Choose "Complete" in eSewa's test interface.

### Step 8: Verify payment
```bash
curl -X POST \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -H "X-CSRFToken: CSRF_TOKEN" \
  -d '{
    "payment_id": 1,
    "transaction_uuid": "SAVED_UUID_FROM_STEP_4"
  }' \
  http://localhost:8000/payment/api/esewa/verify/
```

### Step 9: Check final status
```bash
curl -H "Authorization: Bearer TOKEN" \
  http://localhost:8000/payment/api/1/status/
```

## Getting CSRF Token

### From Cookie:
```bash
# CSRF token is usually in csrftoken cookie
# Extract from your browser developer tools
```

### From HTML Form:
If you're loading a page with a form, the CSRF token is typically in:
```html
<input type="hidden" name="csrfmiddlewaretoken" value="CSRF_TOKEN">
```

### For AJAX Requests:
```javascript
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

const csrftoken = getCookie('csrftoken');
```

## Error Responses

### 400 Bad Request
```json
{
  "error": "Order ID is required"
}
```

### 403 Forbidden
```json
{
  "error": "Unauthorized"
}
```

### 404 Not Found
```json
{
  "error": "Payment not found"
}
```

### 500 Server Error
```json
{
  "success": false,
  "error": "Error message"
}
```

## Testing Scenarios

### Scenario 1: Successful Payment
1. Follow steps 1-8
2. Choose "Complete" at eSewa
3. Verify payment returns `verified: true`
4. Check order status is `PREPARING`

### Scenario 2: Failed Payment
1. Follow steps 1-7
2. Choose "Decline" at eSewa
3. eSewa redirects to failure URL
4. Payment status remains `PENDING`

### Scenario 3: Timeout
1. Follow steps 1-7
2. Close browser without completing
3. Manually verify later using Step 8
4. System retrieves status from eSewa API

### Scenario 4: Double Verification
1. Verify payment (Step 8) - returns `verified: true`
2. Verify again with same UUID
3. Should return cached result (already completed)

## Database Verification

Check payment details in database:

```python
# Django shell
from Payment.models import Payment

payment = Payment.objects.get(id=1)
print(f"Status: {payment.status}")
print(f"UUID: {payment.esewa_transaction_uuid}")
print(f"Transaction ID: {payment.transaction_id}")
print(f"Payment Gateway: {payment.payment_gateway}")
print(f"Gateway Response: {payment.gateway_response}")

# Check order
order = payment.order
print(f"Order Status: {order.status}")
print(f"Order Payment Status: {order.payment_status}")
print(f"Paid At: {order.paid_at}")
```

## Monitoring

Check application logs:
```bash
# View logs in real-time
tail -f logs/django.log | grep -i esewa

# Or in Django admin
# Navigate to: /admin/
```

## Common Issues

### Issue: UUID Mismatch
**Error**: "Transaction UUID mismatch"
**Solution**: Ensure you're passing the exact same UUID from config response

### Issue: Signature Invalid
**Error**: "Payment rejected by eSewa"
**Solution**: 
- Check `ESEWA_MERCHANT_SECRET` in .env
- Verify signature generation uses correct secret

### Issue: API Timeout
**Error**: "API request failed"
**Solution**:
- Check internet connection
- Verify eSewa UAT is accessible
- Check firewall/proxy settings

### Issue: Payment Already Completed
**Error**: "Payment already completed"
**Solution**: This is expected behavior - payment verified successfully

## Next Steps

1. Test complete payment flow end-to-end
2. Integrate with frontend application
3. Test with multiple orders
4. Verify kitchen receives orders
5. Check payment history in admin panel
6. Prepare for production credentials update

## Support

- Check `ESEWA_INTEGRATION_GUIDE.md` for detailed documentation
- Review `ESEWA_QUICK_REFERENCE.md` for quick answers
- Run `test_esewa_integration.py` for automated testing
