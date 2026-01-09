# Bill Split Architecture & Flow Diagrams

## 1. Database Schema

```
┌─────────────────────────────────────────────────────────────────┐
│                         ORDER (Orders app)                       │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ id (PK)                                                  │   │
│  │ user_id (FK to User)                                     │   │
│  │ table_number                                             │   │
│  │ created_at                                               │   │
│  └──────────────────────────────────────────────────────────┘   │
│                           ▲                                      │
│                           │ OneToOne                             │
│                           │                                      │
└───────────────────────────┼──────────────────────────────────────┘
                            │
┌───────────────────────────┼──────────────────────────────────────┐
│                           │                                      │
│          ┌────────────────▼──────────────────┐                   │
│          │    BILLSPLIT (Billing app)        │                   │
│          │  ┌──────────────────────────────┐ │                   │
│          │  │ id (PK)                      │ │                   │
│          │  │ order_id (FK - OneToOne)     │ │                   │
│          │  │ number_of_people             │ │                   │
│          │  └──────────────────────────────┘ │                   │
│          │              ▲                    │                   │
│          │              │                    │                   │
│          │              │ Reverse FK         │                   │
│          │              │ related_name:      │                   │
│          │              │ 'participants'     │                   │
│          │              │                    │                   │
│          └──────────────┼────────────────────┘                   │
│                         │                                        │
│          ┌──────────────▼────────────────────┐                   │
│          │  BILLSPLITPARTICIPANT            │                   │
│          │  ┌──────────────────────────────┐ │                   │
│          │  │ id (PK)                      │ │                   │
│          │  │ bill_split_id (FK)           │ │                   │
│          │  │ name (CharField max 100)     │ │                   │
│          │  │ email (EmailField)           │ │                   │
│          │  │ amount (Decimal 10,2)        │ │                   │
│          │  │ notified (Boolean)           │ │                   │
│          │  │ notified_at (DateTime null)  │ │                   │
│          │  └──────────────────────────────┘ │                   │
│          └──────────────────────────────────┘                   │
│                                                                  │
│  Other Models:                                                   │
│  - OrderItem (FK to Order, MenuItem)                            │
│  - Cart, CartItem (from Orders app)                             │
│  - MenuItem (from Menu app)                                     │
└──────────────────────────────────────────────────────────────────┘
```

## 2. Checkout Flow with Bill Split

```
┌─────────────────────────────────────────┐
│  USER INTERFACE (Frontend)              │
│  - Add items to cart                    │
│  - Click "Bill Split" mode              │
│  - Enter number of people               │
│  - Enter each person's name & email     │
│  - Click "Check Out"                    │
└──────────────────┬──────────────────────┘
                   │
                   │ JSON POST Request
                   │ /billing/checkout/
                   │
                   ▼
┌──────────────────────────────────────────────────────────────┐
│  DJANGO BACKEND (@csrf_exempt, @require_POST)               │
│  checkout(request) in Billing/views.py                       │
│                                                              │
│  1. Parse JSON request data                                  │
│     - mode: 'split'                                          │
│     - items: [{id, quantity}, ...]                           │
│     - number_of_people: N                                    │
│     - participants: [{name, email}, ...]                     │
│                                                              │
│  2. Validate authentication                                  │
│     - Check request.user.is_authenticated                    │
│                                                              │
│  3. Create Order & OrderItems                                │
│     - Order(user=request.user, table_number=...)             │
│     - OrderItem(order=order, item=menu_item, qty=...)        │
│     - Calculate total_amount                                 │
│                                                              │
│  4. Check mode == 'split'                                    │
│     YES → Go to Bill Split Logic                             │
│     NO → Go to Regular Order Logic                           │
│                                                              │
│     [BILL SPLIT LOGIC BLOCK]                                 │
│     ┌─────────────────────────────────────────┐              │
│     │ 4.1. Validate number_of_people >= 2     │              │
│     │                                         │              │
│     │ 4.2. Create BillSplit record            │              │
│     │      bill_split = BillSplit.objects     │              │
│     │        .create(order=order, ...)        │              │
│     │                                         │              │
│     │ 4.3. Calculate amount_per_person        │              │
│     │      amount_per_person =                │              │
│     │        total_amount / number_of_people  │              │
│     │                                         │              │
│     │ 4.4. For each participant:              │              │
│     │      ├─ Validate name & email           │              │
│     │      ├─ Create BillSplitParticipant     │              │
│     │      ├─ Call send_bill_split_email()    │              │
│     │      ├─ Mark notified = True            │              │
│     │      └─ Save to database                │              │
│     │                                         │              │
│     │ 4.5. Clear user's cart                  │              │
│     │                                         │              │
│     └─────────────────────────────────────────┘              │
│                                                              │
│  5. Render payment.html with context                         │
│     {order_id, total_amount, order_items, ...}              │
│                                                              │
└──────────────────┬───────────────────────────────────────────┘
                   │
                   │ Email Sending (Parallel)
                   │
        ┌──────────┴──────────┐
        │                     │
        ▼                     ▼
  ┌──────────────┐     ┌──────────────┐
  │  PARTICIPANT 1│     │  PARTICIPANT 2│
  └──────┬───────┘     └───────┬───────┘
         │                     │
         │ send_mail()         │ send_mail()
         │                     │
         ▼                     ▼
  ┌──────────────┐     ┌──────────────┐
  │ EMAIL BACKEND│     │ EMAIL BACKEND│
  │   Console:   │     │   Console:   │
  │   Print to   │     │   Print to   │
  │   console    │     │   console    │
  │   SMTP:      │     │   SMTP:      │
  │   Send via   │     │   Send via   │
  │   Gmail/etc  │     │   Gmail/etc  │
  └──────────────┘     └──────────────┘
         │                     │
         │                     │
         └──────────┬──────────┘
                    │
                    ▼
        ┌────────────────────────┐
        │ DATABASE UPDATED       │
        │ - BillSplit created    │
        │ - Participants created │
        │ - notified = True      │
        │ - notified_at = NOW    │
        └────────────┬───────────┘
                     │
                     │ render() with context
                     │
                     ▼
        ┌────────────────────────┐
        │ PAYMENT PAGE DISPLAYED │
        │ (payment.html)         │
        │ Shows:                 │
        │ - Order ID             │
        │ - Total amount         │
        │ - Item list            │
        └────────────────────────┘
                     │
                     │
                     ▼
        ┌────────────────────────┐
        │ USER PAYMENT           │
        │ - Completes payment    │
        │ - Bill is split among  │
        │   all participants     │
        │ - Notifications sent   │
        └────────────────────────┘
```

## 3. Email Sending Process

```
┌──────────────────────────────────────────────────────────────┐
│ send_bill_split_notification(participant, order, items, amt) │
│                                                              │
│ 1. Build email subject                                       │
│    subject = f"Bill Split Notification - Order #{order.id}" │
│                                                              │
│ 2. Build email message                                       │
│    items_text = format each item with quantity & price       │
│    message = multi-line email body                           │
│                                                              │
│ 3. Get from_email from settings                              │
│    from_email = DEFAULT_FROM_EMAIL                           │
│                                                              │
│ 4. Log the attempt                                           │
│    logger.info("Attempting to send...")                      │
│                                                              │
│ 5. Call Django's send_mail()                                 │
│    send_mail(                                                │
│        subject,                                              │
│        message,                                              │
│        from_email,                                           │
│        [participant.email],                                  │
│        fail_silently=False                                   │
│    )                                                         │
│                                                              │
│ 6. Route to configured EMAIL_BACKEND:                        │
│                                                              │
│    If EMAIL_BACKEND = console.EmailBackend:                  │
│    └─→ Print full email to console                           │
│        (Development mode)                                    │
│                                                              │
│    If EMAIL_BACKEND = smtp.EmailBackend:                     │
│    └─→ Connect to SMTP server                                │
│        (Gmail, SendGrid, etc.)                               │
│    └─→ Send email to recipient's mailbox                     │
│        (Production mode)                                     │
│                                                              │
│ 7. Log success                                               │
│    logger.info("Successfully sent...")                       │
│                                                              │
│ 8. Return or raise exception                                 │
│    Success → Return None                                     │
│    Failure → Raise exception (caught & logged)               │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

## 4. Logging Flow

```
┌─────────────────────────────────────────────────────────────┐
│ Django Server Console Output During Bill Split              │
│                                                             │
│ [INFO] Processing bill split for order 42                  │
│ [DEBUG] Number of people: 2, Participants data: [...]      │
│ [DEBUG] Total amount: 350.00, Per person: 175.00          │
│ [INFO] Created BillSplit 15 with 2 people                 │
│ [DEBUG] Processing participant: Alice (alice@ex.com)       │
│ [INFO] Created BillSplitParticipant 24: Alice (...)        │
│ [INFO] Attempting to send notification to alice@ex.com     │
│ [DEBUG] Email content: Subject: Bill Split Notification...  │
│         -----EMAIL CONTENT-----                            │
│         Subject: Bill Split Notification - Order #42        │
│         From: noreply@dineinandorder.com                    │
│         To: alice@example.com                               │
│                                                             │
│         Hello Alice,                                        │
│         ...                                                 │
│         -----END EMAIL-----                                │
│ [INFO] Successfully sent notification to alice@ex.com      │
│ [DEBUG] Processing participant: Bob (bob@ex.com)            │
│ [INFO] Created BillSplitParticipant 25: Bob (...)          │
│ [INFO] Attempting to send notification to bob@ex.com       │
│ [DEBUG] Email content: Subject: Bill Split Notification...  │
│         -----EMAIL CONTENT-----                            │
│         Subject: Bill Split Notification - Order #42        │
│         ...                                                 │
│         -----END EMAIL-----                                │
│ [INFO] Successfully sent notification to bob@ex.com        │
│ [INFO] Bill split order 42 completed successfully          │
│ [INFO] Cleared cart for user john_doe                      │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## 5. Admin Panel Structure

```
Django Admin
├── Home
├── Administration
│   ├── Users
│   ├── Groups
│   └── ...
└── Billing
    ├── Bill Splits
    │   ├── Add Bill Split
    │   ├── List View
    │   │   ├── ID
    │   │   ├── Order
    │   │   ├── Number of People
    │   │   └── Total Amount (calculated)
    │   └── Detail View
    │       ├── Order info
    │       ├── Number of people
    │       └── Related Participants
    │
    └── Bill Split Participants
        ├── Add Participant
        ├── List View
        │   ├── Name
        │   ├── Email
        │   ├── Amount
        │   ├── Notified (Yes/No)
        │   └── Bill Split (FK link)
        └── Detail View
            ├── Bill Split
            ├── Name
            ├── Email
            ├── Amount
            ├── Notified
            └── Notified At (readonly)
```

## 6. Request/Response Flow

```
REQUEST
└─→ POST /billing/checkout/
    └─→ Headers:
        • Content-Type: application/json
        • X-CSRFToken: [token]
    └─→ Body (JSON):
        {
            "mode": "split",
            "items": [
                {"id": 1, "quantity": 2},
                {"id": 3, "quantity": 1}
            ],
            "number_of_people": 2,
            "participants": [
                {"name": "Alice Smith", "email": "alice@example.com"},
                {"name": "Bob Johnson", "email": "bob@example.com"}
            ]
        }

PROCESSING
└─→ Django receives request
    └─→ Validates CSRF token
    └─→ Checks authentication
    └─→ Creates Order & OrderItems
    └─→ Creates BillSplit & BillSplitParticipants
    └─→ Sends emails
    └─→ Clears cart

RESPONSE
└─→ render(request, 'Billing/payment.html', context)
    └─→ Headers:
        • Content-Type: text/html; charset=utf-8
    └─→ Body:
        HTML page with:
        • Order details
        • Item list
        • Total amount
        • Payment form/button
```

## 7. Email Backend Switching

```
┌─────────────────────────────────────────────────────────────┐
│ EMAIL_BACKEND = 'django.core.mail.backends.console...'      │
│                                                             │
│ Development                                                 │
│ ├─ No external SMTP connection                              │
│ ├─ Emails print to stdout/console                           │
│ ├─ Safe for testing (no accidental sends)                   │
│ ├─ Can see full email content                               │
│ └─ Database still updated correctly                         │
└────────────────────┬────────────────────────────────────────┘
                     │ Change EMAIL_BACKEND in settings
                     │
┌────────────────────▼────────────────────────────────────────┐
│ EMAIL_BACKEND = 'django.core.mail.backends.smtp...'         │
│ EMAIL_HOST = 'smtp.gmail.com'                               │
│ EMAIL_PORT = 587                                            │
│ EMAIL_USE_TLS = True                                        │
│ EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER')              │
│ EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD')      │
│                                                             │
│ Production                                                  │
│ ├─ Connects to real SMTP server                             │
│ ├─ Sends emails to actual recipients                        │
│ ├─ Requires valid credentials                               │
│ ├─ Same code, different backend                             │
│ └─ Database updated correctly                               │
└─────────────────────────────────────────────────────────────┘
```

---

## Legend

```
┌─────┐     = Class/Module/Component
│     │
└─────┘

──→   = Process flow
  ↓
      = Data flow

│     = Relationship
●─→   = Call/Connection
```

---

These diagrams show:
1. **Database Schema**: How models relate to each other
2. **Checkout Flow**: Complete request-response cycle
3. **Email Process**: How emails are created and sent
4. **Logging**: What you'll see in console
5. **Admin Panel**: What's available in Django admin
6. **Request/Response**: HTTP details
7. **Email Backends**: How to switch between console and SMTP
