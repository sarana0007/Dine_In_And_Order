# Email Backend Configuration Guide

## Current Setup

Your Django project uses **Console Email Backend** for development.

```python
# In DineIn_And_Order/settings.py
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```

### What This Means:
- ✅ No external email service required
- ✅ All emails print to Django server console
- ✅ Safe for development (no accidental emails to real people)
- ❌ Recipients don't actually receive emails
- ❌ Good for testing, not for production

## When Emails are "Sent" (Console Mode)

When a bill split notification is sent:

1. Django creates the email message
2. Email prints to your server console output
3. Database marks participant as `notified=True`
4. User sees success message

You'll see output like:
```
Attempting to send bill split notification email to customer@example.com
Successfully sent notification email to customer@example.com

----- EMAIL CONTENT -----
Subject: Bill Split Notification - Order #1
From: noreply@dineinandorder.com
To: customer@example.com

Hello John,

You have been included in a bill split for Order #1.

Order Details:
  • Ramen (×1) - Rs. 350.00

Total Bill Amount: Rs. 700.00
Your Share: Rs. 350.00

Please settle your portion of the bill.

Thank you for dining with us!

Best regards,
Smart Dine & Order Team
----- END EMAIL -----
```

## How to Switch to Real Email (SMTP)

### Option 1: Gmail (Free, Easy)

#### Step 1: Enable 2-Factor Authentication
1. Go to https://myaccount.google.com/
2. Click "Security" in left sidebar
3. Find "2-Step Verification" and enable it
4. Follow Google's setup process

#### Step 2: Create App Password
1. Go to https://myaccount.google.com/apppasswords
2. Select "Mail" as the app
3. Select "Windows Computer" (or your OS)
4. Google generates a 16-character password
5. Copy it (you'll use this)

#### Step 3: Update Django Settings
Edit `DineIn_And_Order/settings.py` and replace the email section:

```python
# Change this:
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# To this:
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')
```

#### Step 4: Set Environment Variables

**Windows PowerShell** (before running Django):
```powershell
$env:EMAIL_HOST_USER = "your.email@gmail.com"
$env:EMAIL_HOST_PASSWORD = "xxxx xxxx xxxx xxxx"  # 16-char app password
$env:DEFAULT_FROM_EMAIL = "your.email@gmail.com"
```

**Windows Command Prompt** (before running Django):
```cmd
set EMAIL_HOST_USER=your.email@gmail.com
set EMAIL_HOST_PASSWORD=xxxx xxxx xxxx xxxx
set DEFAULT_FROM_EMAIL=your.email@gmail.com
```

**Windows Environment Variables** (permanent):
1. Right-click "This PC" → Properties
2. Click "Advanced system settings"
3. Click "Environment Variables"
4. Add new user variables:
   - `EMAIL_HOST_USER` = your.email@gmail.com
   - `EMAIL_HOST_PASSWORD` = xxxx xxxx xxxx xxxx
   - `DEFAULT_FROM_EMAIL` = your.email@gmail.com
5. Restart Django server

#### Step 5: Test Email

```bash
# In Django shell
python manage.py shell

# Then in Python:
from django.core.mail import send_mail

result = send_mail(
    'Test Subject',
    'This is a test email from Django',
    'your.email@gmail.com',
    ['test.recipient@gmail.com'],
    fail_silently=False,
)
print(f"Email sent: {result}")
```

### Option 2: SendGrid

1. Create free account at https://sendgrid.com/
2. Get API key from dashboard
3. Update settings:

```python
EMAIL_BACKEND = 'sendgrid_backend.SendgridBackend'
SENDGRID_API_KEY = os.getenv('SENDGRID_API_KEY', '')
```

4. Install sendgrid-django:
```bash
pip install sendgrid-django
```

### Option 3: Mailgun

1. Create free account at https://www.mailgun.com/
2. Get SMTP credentials from dashboard
3. Update settings:

```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.mailgun.org'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'postmaster@yourdomain.mailgun.org'
EMAIL_HOST_PASSWORD = os.getenv('MAILGUN_PASSWORD', '')
```

### Option 4: Custom SMTP Server

For any other email provider, use SMTP settings:

```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'your-smtp-host.com'
EMAIL_PORT = 587  # or 465 for SSL
EMAIL_USE_TLS = True  # or EMAIL_USE_SSL = True
EMAIL_HOST_USER = 'your-username'
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_PASSWORD', '')
DEFAULT_FROM_EMAIL = 'noreply@yourapp.com'
```

## Email Backend Comparison

| Feature | Console | SMTP (Gmail) | SendGrid | Mailgun |
|---------|---------|------------|----------|---------|
| Setup Difficulty | ⭐ Easy | ⭐⭐ Medium | ⭐⭐ Medium | ⭐⭐ Medium |
| Cost | Free | Free | Free (100/day) | Free |
| For Development | ✅ Best | ✅ Good | ❌ Overkill | ❌ Overkill |
| For Production | ❌ No | ✅ Good | ✅ Excellent | ✅ Excellent |
| Reliability | N/A | Very High | Excellent | Excellent |
| Tracking | None | None | Yes | Yes |

## Troubleshooting

### "SMTPAuthenticationError" when switching to SMTP
- Check app password is entered correctly (no copy-paste spaces)
- Verify Gmail 2FA is enabled
- Check environment variables are set
- Try again in a fresh terminal (environment changes take effect)

### Emails sent but not received
- Check spam/junk folder
- Verify recipient email address is correct
- Check server logs for errors
- Try test email in Django shell first

### Want to switch back to console?
```python
# Simply change back:
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```

## Logging Email Activity

With current logging config, you'll see:
- `[INFO] Attempting to send bill split notification email to...`
- `[DEBUG] Email content: Subject: ...`
- `[INFO] Successfully sent notification email to...`
- `[ERROR] Error sending email to... (if it fails)`

Emails are always logged, regardless of backend.

## For Production

### Recommendations:
1. ✅ Use SendGrid or Mailgun for reliability
2. ✅ Set up email authentication (SPF, DKIM, DMARC)
3. ✅ Use environment variables for credentials
4. ✅ Test email templates thoroughly
5. ✅ Set up bounce/complaint handling
6. ✅ Monitor email delivery rates

### Security:
- Never commit credentials to git
- Always use environment variables
- Use secure passwords (app passwords, not main account password)
- Regularly rotate credentials
- Use TLS/SSL for SMTP connections

## Current Status

✅ **Development**: Console backend (prints to console)
⚠️ **Not configured**: SMTP (ready to enable)
❌ **Production**: Not suitable with console backend

To enable real email sending, follow the Gmail setup steps above.
