"""
Test script to verify Gmail credentials work
"""
import smtplib
from dotenv import load_dotenv
import os

load_dotenv()

EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD')

print("=" * 80)
print("GMAIL CREDENTIALS TEST")
print("=" * 80)
print(f"Email: {EMAIL_HOST_USER}")
print(f"Password length: {len(EMAIL_HOST_PASSWORD) if EMAIL_HOST_PASSWORD else 0}")
print(f"Password: {EMAIL_HOST_PASSWORD}")
print("=" * 80)

try:
    print("\nAttempting to connect to Gmail SMTP...")
    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()
    
    print(f"Connected! Now logging in with {EMAIL_HOST_USER}...")
    server.login(EMAIL_HOST_USER, EMAIL_HOST_PASSWORD)
    
    print("✅ SUCCESS! Your Gmail credentials are correct!")
    server.quit()
    
except Exception as e:
    print(f"❌ FAILED: {str(e)}")
    print("\nPossible issues:")
    print("1. Email address is wrong")
    print("2. App password is wrong (check it at https://myaccount.google.com/apppasswords)")
    print("3. 2-Factor Authentication not enabled (required for app passwords)")
    print("4. App password wasn't created successfully")
