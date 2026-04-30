# 📧 Gmail Setup Guide for Bill Split Email Notifications

Your bill splitting app is now configured to send real emails via Gmail! Follow these steps to get it working.

## Step 1: Enable 2-Factor Authentication on Your Gmail Account

1. Go to [https://myaccount.google.com/](https://myaccount.google.com/)
2. Click **"Security"** in the left sidebar
3. Scroll down to find **"2-Step Verification"**
4. Click **"Get Started"** and follow Google's setup process
5. Verify your phone number and complete the setup

⚠️ **Important**: You MUST enable 2FA before creating an App Password!

## Step 2: Create a Gmail App Password

1. Go to [https://myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
2. You should see a dropdown menu asking "Select the app and device you're using"
3. Select:
   - **App**: "Mail"
   - **Device**: "Windows Computer" (or your OS)
4. Click **"Generate"**
5. Google will show you a **16-character password** (with spaces)
6. **Copy this password** - you'll need it in the next step

Example: `xxxx xxxx xxxx xxxx`

## Step 3: Set Environment Variables on Windows

Before running Django, you need to set the email credentials as environment variables.

### Option A: PowerShell (Recommended)

Open PowerShell and run these commands (replace with your actual credentials):

```powershell
$env:EMAIL_HOST_USER = "your.email@gmail.com"
$env:EMAIL_HOST_PASSWORD = "xxxx xxxx xxxx xxxx"
$env:DEFAULT_FROM_EMAIL = "your.email@gmail.com"
```

Then start your Django server:

```powershell
python manage.py runserver
```

**Note**: These environment variables are only set for the current PowerShell session. When you close it, they disappear. You'll need to set them again next time.

### Option B: Windows Environment Variables (Persistent)

For permanent setup:

1. Press **Windows Key + X** → Select **"System"**
2. Click **"Advanced system settings"**
3. Click **"Environment Variables"** button
4. Under "User variables", click **"New"**
5. Create these variables:
   - **Variable name**: `EMAIL_HOST_USER` | **Value**: `your.email@gmail.com`
   - **Variable name**: `EMAIL_HOST_PASSWORD` | **Value**: `xxxx xxxx xxxx xxxx`
   - **Variable name**: `DEFAULT_FROM_EMAIL` | **Value**: `your.email@gmail.com`
6. Click OK and restart your terminal/Django

### Option C: Create a `.env` File (Alternative)

1. In your project root (`DineIn_And_Order/`), create a file named `.env`
2. Add these lines:

```
EMAIL_HOST_USER=your.email@gmail.com
EMAIL_HOST_PASSWORD=xxxx xxxx xxxx xxxx
DEFAULT_FROM_EMAIL=your.email@gmail.com
```

3. Install python-dotenv if not already installed:

```bash
pip install python-dotenv
```

4. Add to the top of [DineIn_And_Order/settings.py](DineIn_And_Order/settings.py) (after imports):

```python
from dotenv import load_dotenv
load_dotenv()
```

## Step 4: Verify Configuration

Check that your settings are correctly configured:

1. Django settings should have:
   ```python
   EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
   EMAIL_HOST = 'smtp.gmail.com'
   EMAIL_PORT = 587
   EMAIL_USE_TLS = True
   ```

2. Environment variables should be set (you can check in Python):
   ```bash
   python manage.py shell
   >>> import os
   >>> os.getenv('EMAIL_HOST_USER')
   >>> os.getenv('EMAIL_HOST_PASSWORD')
   ```

## Step 5: Test Email Sending

### Quick Test in Django Shell

```bash
python manage.py shell
```

Then run:

```python
from django.core.mail import send_mail
from django.conf import settings

send_mail(
    'Test Email',
    'This is a test email from your DineIn_And_Order app!',
    settings.DEFAULT_FROM_EMAIL,
    ['recipient@gmail.com'],  # Replace with a test email
    fail_silently=False,
)
print("Email sent successfully!")
```

### Test with Bill Split

1. Go to your app
2. Add items to cart
3. Click **"Bill Split"** mode
4. Enter participant details:
   - **Person 1**: "Alice" | `alice@gmail.com`
   - **Person 2**: "Bob" | `bob@gmail.com`
5. Click **"Check Out"**
6. Check the recipient's Gmail inbox (and spam folder)
7. You should see the bill split notification email!

## Troubleshooting

### ❌ Error: "SMTPAuthenticationError: Application-specific password required"

**Solution**: You didn't create an App Password OR you're using your regular Gmail password instead of the App Password.
- Go to [https://myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
- Generate a new 16-character password
- Use THAT password, not your regular Gmail password

### ❌ Error: "SMTPException: SMTP AUTH extension not supported"

**Solution**: Check your email configuration in settings.py:
```python
EMAIL_USE_TLS = True  # Must be True
EMAIL_PORT = 587      # Must be 587 (not 465)
```

### ❌ Error: "Connection refused" or "No route to host"

**Solution**: You might be behind a firewall blocking SMTP. Try:
- Connect to a different network (mobile hotspot)
- Contact your network administrator
- Use Gmail's mobile app instead of SMTP

### ❌ Emails not appearing in inbox (in spam folder)

**Solution**: This is normal for automated emails. Ask recipients to mark as "Not Spam" to improve delivery in the future.

### ❌ "Environment variable not found" or blank email

**Solution**: 
- Make sure you set the environment variables BEFORE starting Django
- Close and reopen your terminal after setting variables
- Verify with: `echo $env:EMAIL_HOST_USER` (PowerShell)

## Security Tips

⚠️ **NEVER** hardcode your Gmail password in the settings file!
- Always use environment variables
- Never commit `.env` files to git (add to `.gitignore`)
- If you accidentally shared your App Password, go to [https://myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords) and delete it

## Using Different Email Services

If you prefer not to use Gmail, you can also use:

### SendGrid
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.sendgrid.net'
EMAIL_PORT = 587
EMAIL_HOST_USER = 'apikey'  # Literal string 'apikey'
EMAIL_HOST_PASSWORD = 'SG.xxxxxxxxxxxxx'  # Your SendGrid API key
```

### Mailgun
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.mailgun.org'
EMAIL_PORT = 587
EMAIL_HOST_USER = 'postmaster@yourdomain.com'
EMAIL_HOST_PASSWORD = 'your-mailgun-password'
```

## Questions?

Check the logs while testing:
```bash
python manage.py runserver
# Look for lines like:
# ✅ Successfully sent notification email to alice@gmail.com
# ❌ Error sending email...
```

For more details on the bill split process, see:
- [BILL_SPLIT_SETUP.md](BILL_SPLIT_SETUP.md)
- [EMAIL_CONFIGURATION.md](EMAIL_CONFIGURATION.md)

---

**Happy bill splitting! 🎉**
