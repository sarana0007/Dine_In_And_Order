# eSewa Integration - Quick Reference

## Test Credentials at a Glance

```
eSewa ID:      9806800001/2/3/4/5
Password:      Nepal@123
MPIN:          1122
Merchant Code: EPAYTEST
Secret Key:    8gBm/:&EnhH.1/q

Client ID:     JB0BBQ4aD0UqIThFJwAKBgAXEUkEGQUBBAwdOgABHD4DChwUAB0R
Client Secret: BhwIWQQADhIYSxILExMcAgFXFhcOBwAKBgAXEQ==
```

## API Endpoints Quick Reference

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/payment/api/esewa/{payment_id}/config/` | GET | Get eSewa payment config & signature |
| `/payment/api/esewa/verify/` | POST | Verify payment after redirect |
| `/payment/esewa/success/` | GET | Success callback from eSewa |
| `/payment/esewa/failure/` | GET | Failure callback from eSewa |

## Payment Status Flow

```
Order Created (PENDING)
    ↓
Payment Initiated (PENDING)
    ↓
Get eSewa Config (Generate UUID & Signature)
    ↓
User Redirected to eSewa
    ↓
eSewa Redirects Back (Success/Failure)
    ↓
Verify Payment (POST to API)
    ↓
Payment Status: COMPLETED ✓
Order Status: PREPARING
```

## Files Modified/Created

### New Files
- `Payment/esewa.py` - eSewa handler and SDK config
- `Payment/migrations/0002_esewa_integration.py` - Database migration
- `Payment/templates/Payment/esewa_success.html` - Success page
- `Payment/templates/Payment/esewa_failure.html` - Failure page
- `.env` - Updated with eSewa credentials

### Modified Files
- `Payment/models.py` - Added eSewa fields
- `Payment/views.py` - Added 4 new eSewa endpoints
- `Payment/urls.py` - Added eSewa routes

## Setup Checklist

- [x] Add eSewa credentials to .env
- [x] Create esewa.py handler
- [x] Update Payment model with eSewa fields
- [x] Create migration for model changes
- [x] Add eSewa views (4 endpoints)
- [x] Update URL routing
- [x] Create success/failure templates
- [ ] Run migrations: `python manage.py migrate`
- [ ] Install requests library (if not already): `pip install requests`
- [ ] Test with eSewa test credentials

## Key Classes & Methods

### ESewaPaymentHandler
```python
# Generate signature for payment
generate_signature(data) → str

# Initiate payment with gateway
initiate_payment(order_id, amount, transaction_uuid, success_url, failure_url) → dict

# Verify payment with eSewa API
verify_payment(transaction_uuid, amount) → dict

# Validate signature from callback
validate_signature(signature, data) → bool

# Format response for Payment model
format_transaction_data(verification_response) → dict
```

### ESewaSDKConfig
```python
# Get SDK configuration for frontend
get_sdk_config(payment_id, amount, transaction_uuid) → dict
```

## Frontend Integration (Simplified)

```javascript
// 1. Get payment config
const config = await fetch(`/payment/api/esewa/${paymentId}/config/`).then(r => r.json());

// 2. Submit form to eSewa
submitFormToEsewa(config.gateway_url, config.payment_data);

// 3. After redirect, verify payment
const result = await fetch('/payment/api/esewa/verify/', {
  method: 'POST',
  body: JSON.stringify({
    payment_id: paymentId,
    transaction_uuid: config.transaction_uuid
  })
}).then(r => r.json());

// 4. Check if verified
if (result.verified) {
  // Order is PREPARING now!
  redirectToOrder(result.order_id);
}
```

## Environment Variables Required

```bash
ESEWA_MERCHANT_CODE=EPAYTEST
ESEWA_MERCHANT_SECRET=8gBm/:&EnhH.1/q
ESEWA_CLIENT_ID=JB0BBQ4aD0UqIThFJwAKBgAXEUkEGQUBBAwdOgABHD4DChwUAB0R
ESEWA_CLIENT_SECRET=BhwIWQQADhIYSxILExMcAgFXFhcOBwAKBgAXEQ==
ESEWA_API_URL=https://uat.esewa.com.np/api/v2
ESEWA_PAYMENT_GATEWAY_URL=https://uat.esewa.com.np/epay/main
ESEWA_VERIFY_URL=https://uat.esewa.com.np/api/v2/verify
```

## Signature Generation

Signature is created with:
```
SHA256(amount + merchant_code + transaction_uuid + SECRET_KEY)
```

Example:
```python
import hashlib

amount = "500.00"
merchant = "EPAYTEST"
uuid = "abc-123-def"
secret = "8gBm/:&EnhH.1/q"

message = amount + merchant + uuid + secret
signature = hashlib.sha256(message.encode()).hexdigest()
# Result: 64-char hex string
```

## Testing Payment Manually

1. Get config:
```bash
curl -H "Authorization: Bearer TOKEN" \
  http://localhost:8000/payment/api/esewa/1/config/
```

2. Use response to create form
3. Submit to https://uat.esewa.com.np/epay/main
4. Log in with: 9806800001 / Nepal@123 / 1122
5. Verify after redirect

## Debugging Tips

**Log all eSewa operations:**
```python
import logging
logger = logging.getLogger(__name__)
logger.info("Your message")
```

**Check payment details:**
```python
from Payment.models import Payment
p = Payment.objects.get(id=1)
print(f"Status: {p.status}")
print(f"UUID: {p.esewa_transaction_uuid}")
print(f"Transaction ID: {p.transaction_id}")
print(f"Gateway Response: {p.gateway_response}")
```

**Clear test data:**
```python
# In Django shell
Payment.objects.filter(status='PENDING').delete()
```

## Common Errors & Fixes

| Error | Fix |
|-------|-----|
| Signature Invalid | Check ESEWA_MERCHANT_SECRET in .env |
| UUID not found | Run `python manage.py migrate` |
| Payment not verified | Check eSewa test account is active |
| CSRF token error | Add X-CSRFToken header to POST |
| 404 on endpoints | Check urls.py routing is correct |

## Next Steps

1. Run migrations
2. Test with eSewa test credentials
3. Monitor logs for any issues
4. Once tested, update to production credentials
5. Remove test payment records from database

## Production Checklist

- [ ] Update ESEWA_MERCHANT_CODE with live code
- [ ] Update ESEWA_MERCHANT_SECRET with live secret
- [ ] Change API URLs to production (remove 'uat.')
- [ ] Update success/failure URLs to production domain
- [ ] Enable HTTPS only
- [ ] Review and test payment flows
- [ ] Set up proper logging/monitoring
- [ ] Create backup of test data
- [ ] Inform users about new payment method
