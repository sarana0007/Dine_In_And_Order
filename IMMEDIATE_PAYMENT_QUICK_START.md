# Immediate Payment - Quick Reference

## What Changed?

**Payment now happens IMMEDIATELY after customer places order**, not at the end of the meal.

## Order Timeline

```
Step 1: Customer places order → Order created (PENDING)
Step 2: Payment screen shows → Customer pays
Step 3: Payment succeeds → order.payment_status = PAID
Step 4: Kitchen starts preparing → status = PREPARING
Step 5: Food ready → status = READY
Step 6: Customer eats
Step 7: Order complete → status = COMPLETED
```

## Frontend Implementation

```javascript
// After customer clicks "Place Order"

// 1. Get payment details
fetch('/payment/api/order/1/payment-details/')

// 2. Show payment UI to customer

// 3. Customer clicks "Pay Now"
fetch('/payment/api/initiate/', {
  method: 'POST',
  body: {order_id: 1, payment_method: 'CREDIT_CARD'}
})

// 4. Integrate with Stripe/PayPal/etc
// Process payment...

// 5. On success, confirm payment
fetch('/payment/api/complete/', {
  method: 'POST',
  body: {
    payment_id: 45,
    transaction_id: 'txn_abc123',
    payment_gateway: 'Stripe'
  }
})

// ✓ Order now sent to kitchen
// Show: "Order confirmed! Kitchen is preparing..."
```

## API Validation

| Check | Description |
|-------|-------------|
| ✅ `order.status == 'PENDING'` | Can only pay for just-created orders |
| ✅ `order.payment_status == 'UNPAID'` | Order hasn't been paid yet |
| ✅ User owns order | Can't pay for someone else's order |
| ✅ Payment not duplicate | Can't pay twice |

## What's Different from End-of-Meal Payment?

| Aspect | Old | New |
|--------|-----|-----|
| When to pay | After eating | Right after ordering |
| Order status | COMPLETED | PENDING |
| Kitchen sees order when | Always | Only after PAID |
| Time payment needed | At end of meal | Immediately |
| Flow | Order → Prepare → Eat → Pay | Order → Pay → Prepare → Eat |

## Kitchen Portal

**Important:** Only show orders where `payment_status = 'PAID'`

```python
# In Kitchen views
orders = Order.objects.filter(
    payment_status='PAID',
    status__in=['PENDING', 'PREPARING', 'READY']
)
```

## Database Fields

### Order Model
- `payment_status`: UNPAID, PAID, REFUNDED
- `total_amount`: Total to pay
- `paid_at`: When payment completed

### Payment Model
- Same as before (transaction_id, payment_gateway, etc.)

## Testing

```bash
# Create test order
python manage.py shell

order = Order.objects.create(
    user_id=1,
    status='PENDING',
    payment_status='UNPAID',
    total_amount=2500.00
)

# Simulate payment
payment = Payment.objects.create(order=order, amount=2500.00)
payment.status = 'COMPLETED'
payment.transaction_id = 'txn_test'
payment.save()

order.payment_status = 'PAID'
order.paid_at = timezone.now()
order.save()

# Result: Order ready for kitchen ✓
```

## API Endpoints

```
GET  /payment/api/order/1/payment-details/      → Get order info
POST /payment/api/initiate/                      → Start payment
POST /payment/api/complete/                      → Finish payment
GET  /payment/api/1/status/                      → Check status
```

## Next Steps

1. ✅ Backend payment system - **DONE**
2. 🔄 Integrate payment gateway (Stripe, PayPal, etc.)
3. 🔄 Build payment UI on frontend
4. 🔄 Update kitchen portal to filter PAID orders only
5. 🔄 Test end-to-end
6. 🔄 Deploy

## Common Issues

| Problem | Solution |
|---------|----------|
| Order not visible in kitchen | Check `payment_status = 'PAID'` |
| Can't initiate payment | Ensure `order.status = 'PENDING'` |
| Payment API returns 400 | Order might not be PENDING anymore |
| Payment appears twice | Check for duplicate complete calls |

---

**Ready to integrate your payment gateway!**
