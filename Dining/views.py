# Registration/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django import forms
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import requests

# Simple registration form
class RegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    password_confirm = forms.CharField(widget=forms.PasswordInput, label="Confirm Password")

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    # Validate password confirmation
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")
        if password and password_confirm and password != password_confirm:
            self.add_error('password_confirm', "Passwords do not match")

# Views
def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password']
            )
            login(request, user)  # Log the user in after registration
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'Registration/register.html', {'form': form})

def login_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        else:
            return render(request, 'Registration/login.html', {'error': 'Invalid credentials'})
    return render(request, 'Registration/login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

def home_view(request):
    return render(request, 'Registration/home.html')

@csrf_exempt
def google_login_callback(request):
    """Handle Google Sign-In token and authenticate user"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            credential = data.get('credential')
            
            if not credential:
                return JsonResponse({'error': 'No credential provided'}, status=400)
            
            # Verify the token with Google
            verify_url = f'https://oauth2.googleapis.com/tokeninfo?id_token={credential}'
            response = requests.get(verify_url)
            
            if response.status_code != 200:
                return JsonResponse({'error': 'Invalid token'}, status=400)
            
            user_info = response.json()
            email = user_info.get('email')
            name = user_info.get('name', '')
            google_id = user_info.get('sub')
            
            if not email:
                return JsonResponse({'error': 'Email not provided by Google'}, status=400)
            
            # Check if user with this email already exists
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                # Create new user
                username = email.split('@')[0]  # Use email prefix as username
                # Ensure username is unique
                base_username = username
                counter = 1
                while User.objects.filter(username=username).exists():
                    username = f"{base_username}{counter}"
                    counter += 1
                
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    first_name=name.split()[0] if name else '',
                    last_name=' '.join(name.split()[1:]) if len(name.split()) > 1 else '',
                )
            
            # Log the user in
            login(request, user)
            
            return JsonResponse({'success': True, 'redirect': '/home/'})
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Invalid request method'}, status=405)

