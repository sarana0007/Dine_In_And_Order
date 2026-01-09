# Bill Splitting Email Notifications Setup

## Issues Found and Fixed

### Issue 1: Email Notifications Not Being Sent
**Problem**: The email backend was configured to use `console.EmailBackend`, which prints emails to console instead of actually sending them.

**Solution**: 
- Added logging configuration to help debug email issues
- Kept console backend as default for development (emails print to console)
- Added instructions for setting up real SMTP (Gmail or other providers)

### Issue 2: Missing Error Tracking
**Problem**: The bill split functionality was working but there was no logging to help debug if things went wrong.

**Solution**:
- Added comprehensive logging throughout the bill split checkout process
- Added logging to email sending function
- Logs now show:
  - When bill split is initiated
  - Participant creation
  - Email sending attempts
  - Success/failure status

## Current State (Development)

With the current `console.EmailBackend`, emails will **print to your Django server console** but won't be sent to actual recipients.

To see the emails being "sent":
1. Keep your Django development server running
2. When a bill split order is placed, check your server console/terminal
3. You should see the full email content printed there

## How to Set Up Real Email Sending

### Option 1: Gmail (Recommended for Testing)

1. **Enable 2-Factor Authentication** on your Gmail account:
   - Go to https://myaccount.google.com/
   - Select "Security" from the left menu
   - Enable 2-Step Verification

2. **Create an App Password**:
   - Go to https://myaccount.google.com/apppasswords
   - Select "Mail" and "Windows Computer"
   - Google will generate a 16-character password - copy this

3. **Set Environment Variables** (Windows PowerShell):
   ```powershell
   $env:EMAIL_HOST_USER = "your-email@gmail.com"
   $env:EMAIL_HOST_PASSWORD = "your-app-password"
   $env:DEFAULT_FROM_EMAIL = "your-email@gmail.com"
   ```

4. **Update settings.py** - Uncomment the SMTP configuration:
   ```python
   EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
   EMAIL_HOST = 'smtp.gmail.com'
   EMAIL_PORT = 587
   EMAIL_USE_TLS = True
   EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', '')
   EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')
   ```

5. **Restart your Django server** for changes to take effect

### Option 2: Other Email Services (SendGrid, Mailgun, etc.)

Contact your email service provider for SMTP configuration details.

## Testing Bill Split Functionality

### Steps to Test:

1. **Login to the application**
2. **Add items to cart**
3. **Click "Bill Split"** mode button
4. **Enter number of people** (default: 2)
5. **Fill in name and email** for each participant
6. **Click "Check Out"**

### What Should Happen:

1. Bill split record created in database ✓
2. Participant records created for each person ✓
3. Emails attempted to be sent:
   - **Console Backend** (current): Emails print to console
   - **SMTP Backend** (configured): Emails sent to actual recipients
4. Payment page displays ✓

### Verification:

**Database Check**:
```bash
python manage.py shell
>>> from Billing.models import BillSplit, BillSplitParticipant
>>> BillSplit.objects.all()
>>> BillSplitParticipant.objects.all()
```

**Email Log Check**:
- Look at Django server console for email sending logs
- Check database `notified` and `notified_at` fields in BillSplitParticipant

## Files Modified

1. **DineIn_And_Order/settings.py**
   - Added SMTP configuration template
   - Added logging configuration

2. **Billing/views.py**
   - Added logging module and logger
   - Added comprehensive logging to bill split process
   - Added logging to email sending function

## Troubleshooting

### Emails not appearing in console
- Check that Django server is running with output visible
- Make sure you're using `console.EmailBackend`
- Check server logs for errors

### SMTP errors after configuring real emails
- Verify environment variables are set correctly
- Check that Gmail app password is correct (16 characters, with spaces removed)
- Ensure 2FA is enabled on Gmail account
- Try sending test email from Django shell:
  ```python
  from django.core.mail import send_mail
  send_mail('Test', 'This is a test', 'sender@gmail.com', ['recipient@gmail.com'])
  ```

### Participants not being created
- Check database with `python manage.py shell`
- Verify all participant data is being sent from frontend
- Check console logs for validation errors

## Bill Split Database Schema

### BillSplit Model
- `order`: OneToOne relationship to Order
- `number_of_people`: Integer count
- `participants`: Reverse relationship to BillSplitParticipant

### BillSplitParticipant Model
- `bill_split`: ForeignKey to BillSplit
- `name`: CharField (max 100)
- `email`: EmailField
- `amount`: DecimalField (10 digits, 2 decimal places)
- `notified`: BooleanField (default False)
- `notified_at`: DateTimeField (nullable)

## Next Steps

1. Test bill split with console backend first
2. Verify participants are created in admin panel
3. Set up real SMTP when ready for actual email notifications
4. Deploy with appropriate email service for production
