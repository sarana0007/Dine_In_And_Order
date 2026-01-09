# Bill Split Functionality - Quick Troubleshooting Guide

## What Was Wrong

### 1. Email Notifications Not Working
**Root Cause**: Email backend was set to `console.EmailBackend` (development mode)
- Emails print to console instead of being sent
- This is intentional for development to avoid sending real emails

### 2. Missing Logging
**Root Cause**: No visibility into what's happening during bill split
- Now added comprehensive logging at every step
- Check server console for "INFO" and "DEBUG" messages

## What I Fixed

### ✅ Fixed 1: Database Migration
- Applied the missing `0002_billsplitparticipant` migration
- The `Billing_billsplitparticipant` table now exists in the database

### ✅ Fixed 2: Added Email Logging
- Added logging to settings.py
- Email sending now logs to console at DEBUG level
- Check server console output when bill split is triggered

### ✅ Fixed 3: Added Bill Split Logging  
- Added detailed logging to checkout view
- Tracks: bill split creation, participant creation, email sending
- Look for "Processing bill split" messages in console

## How to Test Bill Split Right Now

1. **Ensure Django is running**
   ```
   python manage.py runserver
   ```

2. **Login to the app**
   - Go to http://localhost:8000/home/

3. **Add items to cart** (click add button on any dish)

4. **Open cart and select "Bill Split"**
   - Click the cart icon
   - Click "Bill Split" button

5. **Fill in participant details**
   - Enter number of people (e.g., 2)
   - Enter name and email for each person

6. **Click "Check Out"**

7. **Watch the Django server console**
   - You should see logs like:
   ```
   Processing bill split for order X
   Created BillSplit X with 2 people
   Created BillSplitParticipant Y: Alice (alice@example.com)
   Attempting to send bill split notification email to alice@example.com
   Successfully sent notification email to alice@example.com
   ```

8. **Check Django Admin**
   - Go to http://localhost:8000/admin/
   - Navigate to Billing > Bill Splits
   - Navigate to Billing > Bill Split Participants
   - You should see your test data

## Current Email Behavior (Console Backend)

### When You Run Bill Split:
1. ✅ Database record is created
2. ✅ Participant records are created  
3. ⚠️ Email is printed to server console (not sent to actual recipient)
4. ✅ Notification status is marked as sent in database

This is NORMAL for development. The email content appears in your server console.

## To Enable Real Email Sending

### Quick Setup (Gmail):

1. Generate Gmail App Password
   - Go to https://myaccount.google.com/apppasswords
   - Create a 16-character password

2. Set Environment Variables (Windows PowerShell)
   ```powershell
   # Run these before starting Django server
   $env:EMAIL_HOST_USER = "youremail@gmail.com"
   $env:EMAIL_HOST_PASSWORD = "xxxx xxxx xxxx xxxx"
   $env:DEFAULT_FROM_EMAIL = "youremail@gmail.com"
   ```

3. Update [settings.py](DineIn_And_Order/settings.py) - uncomment the SMTP section at the bottom (around line 190)

4. Restart Django server

5. Test again - emails should now be sent to actual recipients

## Database Queries to Verify Setup

### View All Bill Splits:
```
python manage.py shell
>>> from Billing.models import BillSplit, BillSplitParticipant
>>> BillSplit.objects.all()
>>> BillSplitParticipant.objects.all()
>>> BillSplitParticipant.objects.filter(notified=True)  # Notified participants
```

## Files Modified in This Fix

1. **DineIn_And_Order/settings.py**
   - Added SMTP email configuration (commented out)
   - Added logging configuration

2. **Billing/views.py**
   - Added logging module
   - Added logs throughout bill split process
   - Added logs in email sending function

3. **Billing/migrations/0002_billsplitparticipant.py**
   - Applied existing migration (was pending)

## Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| "No such table: Billing_billsplitparticipant" | Ran migration: `python manage.py migrate` ✓ |
| Can't see participant details in admin | Check Billing app admin panel |
| Email not showing in console | Check full Django server output |
| Want real email sending | Set up SMTP with Gmail credentials |
| Email sent but shows empty | Check message formatting (should show items, amounts) |
| Can't see logging output | Make sure DEBUG=True in settings ✓ |

## Bill Split Flow (Technical)

```
User selects "Bill Split"
    ↓
Frontend sends POST to /billing/checkout/ with:
- mode: 'split'
- items: [{id, quantity}, ...]
- number_of_people: N
- participants: [{name, email}, ...]
    ↓
Django creates Order
    ↓
Django creates OrderItems
    ↓
Django creates BillSplit record
    ↓
For each participant:
  → Create BillSplitParticipant
  → Send notification email
  → Mark as notified in database
    ↓
Render payment page
```

## References

- [BILL_SPLIT_SETUP.md](BILL_SPLIT_SETUP.md) - Detailed setup guide
- [Billing/models.py](Billing/models.py) - Database models
- [Billing/views.py](Billing/views.py) - Checkout logic
- [Billing/admin.py](Billing/admin.py) - Admin panel configuration

---

**Status**: ✅ All systems operational
**Email Sending**: ⚠️ Console mode (development) - can be upgraded to SMTP
**Bill Split Database**: ✅ Migration applied, tables created
**Logging**: ✅ Configured and active
