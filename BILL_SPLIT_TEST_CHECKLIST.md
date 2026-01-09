# Bill Split Testing Checklist

## Before You Start
- [ ] Django server is running: `python manage.py runserver`
- [ ] You are logged in to the app
- [ ] Terminal/console window is visible to see logs

## Step 1: Add Items to Cart
- [ ] Open app at http://localhost:8000/home/
- [ ] Click "Add" button on at least 2 dishes
- [ ] Verify cart badge shows count (e.g., "3")

## Step 2: Open Cart
- [ ] Click cart badge in top right
- [ ] Cart panel opens on right side
- [ ] Items are listed with price and quantity

## Step 3: Select Bill Split Mode
- [ ] Look for "Order #XXXXX" label at top
- [ ] See three mode buttons: "Dine In | To Go | Bill Split"
- [ ] Click "Bill Split" button
- [ ] Button background should turn dark/active

## Step 4: Configure Bill Split
- [ ] See "Split between" input field
- [ ] Default shows 2 people
- [ ] Below that, see two participant input sections:
  - [ ] Person 1: [Name input] [Email input]
  - [ ] Person 2: [Name input] [Email input]
- [ ] Each shows "Amount: Rs. XXX.XX"

## Step 5: Fill Participant Details
- [ ] **Person 1**
  - [ ] Name: `Alice Smith` (or any name)
  - [ ] Email: `alice@example.com` (valid email format)
- [ ] **Person 2**
  - [ ] Name: `Bob Johnson` (or any name)
  - [ ] Email: `bob@example.com` (valid email format)

## Step 6: Review Total
- [ ] "Total: Rs. XXX.XX" shows at top
- [ ] Amount per person = Total ÷ 2
- [ ] Verify math makes sense

## Step 7: Checkout
- [ ] Click "Check Out" button
- [ ] Button shows "Processing..." for a moment
- [ ] **NOW WATCH THE CONSOLE/TERMINAL**

## Step 8: Verify Console Logs
Watch for these log messages in order:

### Expected Logs (Copy-Paste from Console):
```
Processing bill split for order [NUMBER]
Number of people: 2, Participants data: [{'name': 'Alice Smith', 'email': 'alice@example.com'}, {'name': 'Bob Johnson', 'email': 'bob@example.com'}]
Total amount: 350.00, Amount per person: 175.00
Created BillSplit [NUMBER] with 2 people
Processing participant: Alice Smith (alice@example.com)
Created BillSplitParticipant [NUMBER]: Alice Smith (alice@example.com)
Attempting to send bill split notification email to alice@example.com
Successfully sent notification email to alice@example.com
Processing participant: Bob Johnson (bob@example.com)
Created BillSplitParticipant [NUMBER]: Bob Johnson (bob@example.com)
Attempting to send bill split notification email to bob@example.com
Successfully sent notification email to bob@example.com
Bill split order [NUMBER] completed successfully
Cleared cart for user [USERNAME]
```

### Look for Email Content in Console:
```
----- EMAIL CONTENT -----
Content-Type: text/plain; charset="utf-8"
MIME-Version: 1.0
Content-Transfer-Encoding: 7bit
Subject: Bill Split Notification - Order #[NUMBER]
From: noreply@dineinandorder.com
To: alice@example.com

Hello Alice Smith,

You have been included in a bill split for Order #[NUMBER].

Order Details:
  • Ramen (×1) - Rs. 350.00

Total Bill Amount: Rs. 350.00
Your Share: Rs. 175.00

Please settle your portion of the bill.

Thank you for dining with us!

Best regards,
Smart Dine & Order Team
----- END EMAIL -----
```

## Step 9: Verify Payment Page
- [ ] Payment page loads
- [ ] Shows Order ID
- [ ] Shows total amount
- [ ] Shows item list
- [ ] Cart panel closes

## Step 10: Verify in Django Admin
1. [ ] Go to http://localhost:8000/admin/
2. [ ] Login with your admin account
3. [ ] Go to **Billing > Bill Splits**
   - [ ] See your new bill split record
   - [ ] Click it
   - [ ] Verify: Order ID, Number of people (2)
4. [ ] Go to **Billing > Bill Split Participants**
   - [ ] See 2 participant records
   - [ ] Person 1: Alice Smith, alice@example.com, Amount: 175.00, Notified: ✓
   - [ ] Person 2: Bob Johnson, bob@example.com, Amount: 175.00, Notified: ✓

## Verification Summary

### ✅ All Good If You See:
1. Console logs showing bill split creation
2. Email content printed to console for each participant
3. Payment page displayed
4. Records visible in Django admin
5. Participant records marked as `notified=True`

### ⚠️ Something Wrong If You See:
1. No console logs at all → Django server might not be running
2. "No such table" error → Need to run migration (already done)
3. Validation error in console → Check email format or participant data
4. Only 1 participant created → Check both participants have name and email
5. Records not in admin → Database issue, check migrations

## Troubleshooting

### Problem: "Check Out" button does nothing
- [ ] Check Django server is running
- [ ] Check browser console for JavaScript errors (F12)
- [ ] Try refreshing page
- [ ] Check all participant fields are filled

### Problem: No console logs appear
- [ ] Make sure you're watching the Django server terminal
- [ ] Make sure terminal isn't scrolled up
- [ ] Search for "Processing bill split" in terminal
- [ ] Check that DEBUG = True in settings

### Problem: "Processing..." never completes
- [ ] Check Django server terminal for error
- [ ] Look for red error text in terminal
- [ ] Check browser network tab (F12 → Network)
- [ ] Note error and check troubleshooting guide

### Problem: Email content not in console
- [ ] Emails are being sent but console is too cluttered
- [ ] Search terminal for "Bill Split Notification"
- [ ] The EMAIL is being sent, just look earlier in output
- [ ] Scroll up in terminal to find it

## Quick Command Reference

```bash
# Start Django server
python manage.py runserver

# Check Django shell
python manage.py shell
>>> from Billing.models import BillSplit, BillSplitParticipant
>>> BillSplit.objects.all()
>>> BillSplitParticipant.objects.all()
>>> exit()

# View migrations
python manage.py showmigrations Billing

# Apply migrations
python manage.py migrate Billing

# Check for errors
python manage.py check
```

## Test Success Criteria

Rate your test result:

### Perfect ✅
- [ ] Console shows all expected logs
- [ ] Email content prints for both participants
- [ ] Payment page displays
- [ ] Admin panel shows 2 participant records
- [ ] Both participants marked as notified

### Good ✅ (Minor Issues)
- [ ] Bill split created and participants created
- [ ] Console logs might be hard to find in clutter
- [ ] Emails are being "sent" (appear in console)
- [ ] Admin shows correct data

### Needs Work ⚠️
- [ ] Participants not being created
- [ ] Console shows errors
- [ ] Records not in admin

### Not Working ❌
- [ ] Django server not running
- [ ] Database migration not applied
- [ ] Multiple "no such table" errors

## Next Actions

### If Test ✅ Passes:
- Bill split is working correctly!
- Emails are "sending" (to console in development)
- You're ready for production setup (see EMAIL_CONFIGURATION.md)

### If Test ⚠️ Has Issues:
- Check the troubleshooting steps above
- Review the logs carefully
- Refer to BILL_SPLIT_QUICK_REFERENCE.md

### If Test ❌ Fails Completely:
- Ensure Django is running: `python manage.py runserver`
- Check migrations: `python manage.py showmigrations`
- Run migration if needed: `python manage.py migrate`
- Restart Django server

## Test Date & Results

**Test Date**: _______________
**Tester**: _______________
**Result**: ✅ / ⚠️ / ❌

**Notes**:
```
_________________________________________________________________
_________________________________________________________________
_________________________________________________________________
```

---

*For more details, see BILL_SPLIT_QUICK_REFERENCE.md*
*For email setup, see EMAIL_CONFIGURATION.md*
