# 🚀 Get Emails Working RIGHT NOW - 3 Steps

## Step 1: Get Your Gmail App Password (2 minutes)

1. **Open this link**: https://myaccount.google.com/apppasswords

2. **See "Couldn't find your App passwords"?**
   - Go to https://myaccount.google.com/security
   - Turn on "2-Step Verification"
   - Then come back to app passwords link

3. **Select app and device:**
   - **App**: Mail
   - **Device**: Windows Computer
   - Click **Generate**

4. **Google shows you a password**: `xxxx xxxx xxxx xxxx`
   - **Copy it!** (you need it in step 2)

---

## Step 2: Set Environment Variables (2 minutes)

**Open PowerShell** and copy-paste this (replace with YOUR Gmail and password):

```powershell
$env:EMAIL_HOST_USER = "your.gmail@gmail.com"
$env:EMAIL_HOST_PASSWORD = "xxxx xxxx xxxx xxxx"
$env:DEFAULT_FROM_EMAIL = "your.gmail@gmail.com"
```

**Example (if your email is alice@gmail.com):**
```powershell
$env:EMAIL_HOST_USER = "alice@gmail.com"
$env:EMAIL_HOST_PASSWORD = "abcd efgh ijkl mnop"
$env:DEFAULT_FROM_EMAIL = "alice@gmail.com"
```

⚠️ **Important:**
- The app password has SPACES in it - keep them!
- Don't use your regular Gmail password, use the App Password!
- Close this PowerShell window and these variables disappear (not permanent)

---

## Step 3: Start Django and Test (1 minute)

Still in PowerShell, run:

```powershell
python manage.py runserver
```

You should see Django starting normally. If you see email errors, check Step 2.

---

## Test It Works

Go to your app in browser:

1. **Add items to cart**
2. **Click "Bill Split" mode**
3. **Fill in:**
   - Person 1 Name: Alice
   - Person 1 Email: `alice@gmail.com` (or your test email)
   - Person 2 Name: Bob
   - Person 2 Email: `bob@gmail.com` (or another test email)
4. **Click Checkout**
5. **Check your email inbox** for "Bill Split Notification"

---

## What You Should See

### In Console (PowerShell):
```
Attempting to send bill split notification email to alice@gmail.com
✅ Successfully sent notification email to alice@gmail.com
Attempting to send bill split notification email to bob@gmail.com
✅ Successfully sent notification email to bob@gmail.com
```

### In Email Inbox:
You'll receive emails like:

```
From: noreply@dineinandorder.com
Subject: Bill Split Notification - Order #42

Hello Alice,

You have been included in a bill split for Order #42.

Order Details:
  • Ramen (×1) - Rs. 350.00

Total Bill Amount: Rs. 700.00
Your Share: Rs. 350.00

Please settle your portion of the bill.

Thank you for dining with us!

Best regards,
Smart Dine & Order Team
```

---

## Troubleshooting

### ❌ Error: "Application-specific password required"

**Cause**: You used regular Gmail password instead of App Password

**Fix**:
1. Go to https://myaccount.google.com/apppasswords
2. Create a NEW app password
3. Use THAT password in Step 2

### ❌ Error: "SMTPAuthenticationError"

**Cause**: Email or password wrong

**Fix**:
```powershell
# Check what you set:
$env:EMAIL_HOST_USER
$env:EMAIL_HOST_PASSWORD

# Try again:
$env:EMAIL_HOST_USER = "correct@gmail.com"
$env:EMAIL_HOST_PASSWORD = "xxxx xxxx xxxx xxxx"
```

### ❌ Error: "Connection refused"

**Cause**: Firewall blocking port 587

**Fix**:
- Close this PowerShell
- Open a new PowerShell window
- Set the env variables again
- Try again

If still doesn't work, you might be behind corporate firewall. Try different network.

### ❌ "Couldn't find your App passwords"

**Cause**: 2-Factor Authentication not enabled

**Fix**:
1. Go to https://myaccount.google.com/security
2. Enable "2-Step Verification"
3. Then go to https://myaccount.google.com/apppasswords
4. Create app password

### ✉️ Email went to spam folder

**This is normal!** 

Recipient can:
1. Mark email as "Not Spam"
2. Add you to contacts
3. Future emails will go to inbox

---

## Make It Permanent (Optional)

The environment variables disappear when you close PowerShell. To make them permanent:

1. Press **Windows Key + X**
2. Click **System**
3. Click **Advanced system settings**
4. Click **Environment Variables** (bottom right)
5. Under "User variables", click **New**
6. Add these 3 variables:
   - `EMAIL_HOST_USER` = your email
   - `EMAIL_HOST_PASSWORD` = your app password
   - `DEFAULT_FROM_EMAIL` = your email
7. Click OK, close all terminals, restart Django

Now you only need to do Step 3 next time!

---

## Need More Help?

- **Detailed Guide**: [GMAIL_SETUP_GUIDE.md](GMAIL_SETUP_GUIDE.md)
- **Before/After Comparison**: [EMAIL_FIX_BEFORE_AFTER.md](EMAIL_FIX_BEFORE_AFTER.md)
- **Complete Summary**: [EMAIL_FIX_SUMMARY.md](EMAIL_FIX_SUMMARY.md)

---

**You're all set! 🎉 Your bill split emails are now working!**
