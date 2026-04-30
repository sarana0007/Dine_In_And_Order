# ⚡ QUICK START: Get Bill Split Emails Working in 5 Minutes

## What's Changed?

✅ Your app now sends REAL emails via Gmail SMTP (not just console)  
✅ Added automatic retry logic with exponential backoff  
✅ Better error handling and validation  

## Do This NOW to Enable Emails:

### 1️⃣ Go to Gmail App Passwords

Open this link in your browser:  
https://myaccount.google.com/apppasswords

**If you see "Couldn't find your App passwords":**
- You need to enable 2-Factor Authentication first: https://myaccount.google.com/security
- Follow the steps, then come back to app passwords

### 2️⃣ Generate Your App Password

In the dropdown menu:
- **App**: Select "Mail"
- **Device**: Select "Windows Computer" (or your OS)
- Click **"Generate"**

Google will show you a 16-character password like: `xxxx xxxx xxxx xxxx`

**Copy it! (you'll need it in the next step)**

### 3️⃣ Set Environment Variables (Choose ONE option)

#### Option A: PowerShell (Easiest for Quick Test)

Open **PowerShell** and paste these commands (replace with your Gmail & app password):

```powershell
$env:EMAIL_HOST_USER = "your.email@gmail.com"
$env:EMAIL_HOST_PASSWORD = "xxxx xxxx xxxx xxxx"
$env:DEFAULT_FROM_EMAIL = "your.email@gmail.com"
```

Then start Django:
```powershell
python manage.py runserver
```

**Note**: These settings only work in THIS PowerShell window. When you close it, you'll need to set them again next time.

#### Option B: Permanent Setup (Windows Settings)

For a one-time setup that works forever:

1. Press **Windows Key + X** → Click "System"
2. Click "Advanced system settings" on the left
3. Click "Environment Variables" at the bottom
4. Under "User variables", click "New"
5. Add **3 variables** one at a time:

| Variable Name | Value |
|---|---|
| `EMAIL_HOST_USER` | `your.email@gmail.com` |
| `EMAIL_HOST_PASSWORD` | `xxxx xxxx xxxx xxxx` |
| `DEFAULT_FROM_EMAIL` | `your.email@gmail.com` |

6. Click OK, then **close all terminals and restart them**
7. Start Django: `python manage.py runserver`

### 4️⃣ Test It Works

Run a quick test:

```bash
python manage.py shell
```

Then paste this:

```python
from django.core.mail import send_mail
from django.conf import settings

send_mail(
    'Test Email - Bill Split',
    'If you see this, emails are working!',
    settings.DEFAULT_FROM_EMAIL,
    ['test@gmail.com'],  # Your test email
    fail_silently=False,
)
print("✅ Test email sent!")
```

Check your email inbox (and spam folder) for the test message.

### 5️⃣ Test Bill Split with Real Emails

1. Go to your app in browser
2. Add items to cart
3. Click **"Bill Split"** button
4. Fill in participants:
   - Name: "Alice"
   - Email: "your.email@gmail.com" (or test recipient)
   - Click Add Person, fill in another one
5. Click **"Checkout"**
6. **Check the recipient's email inbox** for the bill split notification!

## What to Look For in Console

You should see success messages:

```
Attempting to send bill split notification email to alice@gmail.com
✅ Successfully sent notification email to alice@gmail.com
```

If you see errors:
```
❌ Failed to send email to alice@gmail.com: SMTPAuthenticationError...
```

See **Troubleshooting** section below.

## Common Issues & Fixes

| Problem | Solution |
|---|---|
| "Application-specific password required" | You used regular Gmail password instead of App Password. Go to https://myaccount.google.com/apppasswords and create one |
| "SMTP AUTH extension not supported" | Check settings: `EMAIL_USE_TLS = True` and `EMAIL_PORT = 587` |
| "Environment variable not found" | Close terminal and reopen AFTER setting variables |
| Emails in spam folder | Normal for automated emails. Recipient can mark as "Not Spam" |
| "Couldn't find your App passwords" | Enable 2FA first at https://myaccount.google.com/security |

## Files Changed

- ✅ `DineIn_And_Order/settings.py` - Now uses Gmail SMTP
- ✅ `Billing/views.py` - Better error handling + retry logic
- ✅ `GMAIL_SETUP_GUIDE.md` - Full detailed guide (this file for quick start)

## Detailed Help

For more detailed information, see:
- [GMAIL_SETUP_GUIDE.md](GMAIL_SETUP_GUIDE.md) - Step-by-step with screenshots
- [EMAIL_CONFIGURATION.md](EMAIL_CONFIGURATION.md) - Advanced configuration options

---

**That's it! Your bill split emails should now work. 🎉**

Any issues? Check the console logs for `✅` or `❌` messages.
