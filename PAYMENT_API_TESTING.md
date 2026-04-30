# Payment API Testing Guide

## Test Data Setup

Before testing, ensure you have:
1. A user account (already logged in)
2. An order in COMPLETED status with payment_status='UNPAID'

### Create Test Data (Django Shell)

```python
python manage.py shell

# Import models
from Orders.models import Order, OrderItem
from Menu.models import MenuItem
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal

# Get a user
user = User.objects.first()  # or create one

# Create test order with COMPLETED status
order = Order.objects.create(
    user=user,
    status='COMPLETED',
    payment_status='UNPAID',
    total_amount=Decimal('2500.00'),
    completed_at=timezone.now(),
    table_number='5'
)

# Create order items (for reference)
menu_item = MenuItem.objects.first()
if menu_item:
    OrderItem.objects.create(
        order=order,
        item=menu_item,
        quantity=2
    )

print(f"Created Order: #{order.id}")
print(f"Status: {order.status}")
print(f"Payment Status: {order.payment_status}")
print(f"Total: {order.total_amount}")
```

---

## API Endpoint Tests

### 1. GET Order Payment Details

**Endpoint:** `GET /payment/api/order/<order_id>/payment-details/`

**Test with curl:**
```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8000/payment/api/order/1/payment-details/
```

**Test with Python:**
```python
import requests

# Assuming you're logged in via session
session = requests.Session()

# Do login first
response = session.post('http://localhost:8000/accounts/login/', {
    'username': 'testuser',
    'password': 'testpass123'
})

# Get payment details
response = session.get('http://localhost:8000/payment/api/order/1/payment-details/')
print(response.json())
```

**Expected Response (200 OK):**
```json
{
  "success": true,
  "order_id": 1,
  "total_amount": 2500.00,
  "payment_status": "UNPAID",
  "order_items": [
    {
      "name": "Momo",
      "quantity": 2,
      "price": 250.00,
      "total": 500.00
    }
  ],
  "created_at": "2026-04-29T12:00:00Z",
  "completed_at": "2026-04-29T13:00:00Z",
  "payment_id": 1
}
```

**Error Cases:**
- **401 Unauthorized** - User not logged in
- **400 Bad Request** - Order not COMPLETED
- **404 Not Found** - Order doesn't exist or doesn't belong to user

---

### 2. POST Initiate Payment

**Endpoint:** `POST /payment/api/initiate/`

**Test with curl:**
```bash
curl -X POST http://localhost:8000/payment/api/initiate/ \
  -H "Content-Type: application/json" \
  -d '{
    "order_id": 1,
    "payment_method": "CREDIT_CARD"
  }'
```

**Test with Python:**
```python
import requests
import json

session = requests.Session()
# Login first (see above)

response = session.post('http://localhost:8000/payment/api/initiate/', 
  json={
    'order_id': 1,
    'payment_method': 'CREDIT_CARD'
  }
)

print(response.json())
```

**Expected Response (200 OK):**
```json
{
  "success": true,
  "payment_id": 1,
  "order_id": 1,
  "amount": 2500.00,
  "currency": "NPR",
  "status": "ready_for_payment",
  "message": "Payment initiated. Proceed with payment."
}
```

**Test Different Payment Methods:**
```python
payment_methods = [
    'CREDIT_CARD',
    'DEBIT_CARD',
    'DIGITAL_WALLET',
    'BANK_TRANSFER'
]

for method in payment_methods:
    response = session.post('http://localhost:8000/payment/api/initiate/', 
      json={
        'order_id': 1,
        'payment_method': method
      }
    )
    print(f"{method}: {response.status_code}")
```

---

### 3. POST Complete Payment

**Endpoint:** `POST /payment/api/complete/`

**Test with curl:**
```bash
curl -X POST http://localhost:8000/payment/api/complete/ \
  -H "Content-Type: application/json" \
  -d '{
    "payment_id": 1,
    "transaction_id": "txn_1234567890abcdef",
    "payment_gateway": "Stripe"
  }'
```

**Test with Python:**
```python
import uuid

session = requests.Session()
# Login first

response = session.post('http://localhost:8000/payment/api/complete/', 
  json={
    'payment_id': 1,
    'transaction_id': f'txn_{uuid.uuid4().hex[:16]}',
    'payment_gateway': 'Stripe'
  }
)

print(response.json())
```

**Expected Response (200 OK):**
```json
{
  "success": true,
  "payment_id": 1,
  "order_id": 1,
  "transaction_id": "txn_1234567890abcdef",
  "status": "COMPLETED",
  "message": "Payment completed successfully!"
}
```

**Verify Payment Updated Order:**
```python
from Orders.models import Order

order = Order.objects.get(id=1)
print(f"Order Status: {order.status}")           # COMPLETED
print(f"Payment Status: {order.payment_status}") # PAID
print(f"Total Amount: {order.total_amount}")     # 2500.00

# Check Payment record
payment = order.payment
print(f"Payment Status: {payment.status}")       # COMPLETED
print(f"Transaction ID: {payment.transaction_id}")
print(f"Gateway: {payment.payment_gateway}")
print(f"Paid At: {payment.paid_at}")
```

---

### 4. GET Payment Status

**Endpoint:** `GET /payment/api/<payment_id>/status/`

**Test with curl:**
```bash
curl http://localhost:8000/payment/api/1/status/
```

**Test with Python:**
```python
session = requests.Session()
# Login first

response = session.get('http://localhost:8000/payment/api/1/status/')
print(response.json())
```

**Expected Response (200 OK):**
```json
{
  "success": true,
  "payment_id": 1,
  "order_id": 1,
  "amount": 2500.00,
  "status": "COMPLETED",
  "payment_method": "CREDIT_CARD",
  "transaction_id": "txn_1234567890abcdef",
  "created_at": "2026-04-29T13:00:00Z",
  "paid_at": "2026-04-29T13:05:00Z"
}
```

---

## Full Payment Flow Test

```python
# Complete end-to-end test
import requests
import json
import uuid

BASE_URL = 'http://localhost:8000'
session = requests.Session()

# Step 1: Login
login_response = session.post(f'{BASE_URL}/accounts/login/', {
    'username': 'testuser',
    'password': 'testpass'
})
print(f"✅ Login: {login_response.status_code}")

# Step 2: Get payment details
order_id = 1
details = session.get(f'{BASE_URL}/payment/api/order/{order_id}/payment-details/')
print(f"✅ Get Details: {details.status_code}")
print(f"   Amount: {details.json()['total_amount']}")

# Step 3: Initiate payment
initiate = session.post(f'{BASE_URL}/payment/api/initiate/', 
    json={'order_id': order_id, 'payment_method': 'CREDIT_CARD'}
)
print(f"✅ Initiate: {initiate.status_code}")
payment_id = initiate.json()['payment_id']

# Step 4: Complete payment
complete = session.post(f'{BASE_URL}/payment/api/complete/', 
    json={
        'payment_id': payment_id,
        'transaction_id': f'txn_{uuid.uuid4().hex[:16]}',
        'payment_gateway': 'Stripe'
    }
)
print(f"✅ Complete: {complete.status_code}")

# Step 5: Check status
status = session.get(f'{BASE_URL}/payment/api/{payment_id}/status/')
print(f"✅ Status: {status.status_code}")
print(f"   Payment Status: {status.json()['status']}")

print("\n✅ Full payment flow completed successfully!")
```

---

## Error Testing

### Test Incomplete Order (should fail)
```python
# Try to get payment for incomplete order
response = session.get('http://localhost:8000/payment/api/order/2/payment-details/')
# Should return 400: "Order is not ready for payment"
```

### Test Unauthorized Access
```python
# Create another user's order
# Try to access with different user
# Should return 403: "Unauthorized"
```

### Test Duplicate Payment
```python
# Complete payment once
# Try to complete same payment again
# Should succeed with message "Payment already completed"
```

---

## Postman Collection

Import this into Postman for easier testing:

```json
{
  "info": {
    "name": "Payment API",
    "description": "DineIn & Order Payment Endpoints"
  },
  "item": [
    {
      "name": "Get Order Details",
      "request": {
        "method": "GET",
        "url": "{{base_url}}/payment/api/order/{{order_id}}/payment-details/"
      }
    },
    {
      "name": "Initiate Payment",
      "request": {
        "method": "POST",
        "url": "{{base_url}}/payment/api/initiate/",
        "body": {
          "mode": "raw",
          "raw": "{\"order_id\": {{order_id}}, \"payment_method\": \"CREDIT_CARD\"}"
        }
      }
    },
    {
      "name": "Complete Payment",
      "request": {
        "method": "POST",
        "url": "{{base_url}}/payment/api/complete/",
        "body": {
          "mode": "raw",
          "raw": "{\"payment_id\": {{payment_id}}, \"transaction_id\": \"txn_test123\", \"payment_gateway\": \"Stripe\"}"
        }
      }
    },
    {
      "name": "Get Payment Status",
      "request": {
        "method": "GET",
        "url": "{{base_url}}/payment/api/{{payment_id}}/status/"
      }
    }
  ],
  "variable": [
    {"key": "base_url", "value": "http://localhost:8000"},
    {"key": "order_id", "value": "1"},
    {"key": "payment_id", "value": "1"}
  ]
}
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| 404 on endpoints | Ensure Payment URLs are included in main urls.py |
| 401 Unauthorized | Make sure you're logged in first |
| 400 Order not ready | Verify order.status == 'COMPLETED' and order.payment_status == 'UNPAID' |
| Migration errors | Run `python manage.py migrate` |
| Import errors | Check Payment/views.py has all imports |
