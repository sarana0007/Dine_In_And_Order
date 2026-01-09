# Registration/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django import forms
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.db.models import Q
import json
import requests
import base64
import io
from PIL import Image

# Try importing pyzbar for QR code detection
try:
    from pyzbar.pyzbar import decode
    PYZBAR_AVAILABLE = True
except ImportError:
    PYZBAR_AVAILABLE = False

# Import Menu and Cart models
try:
    from Menu.models import MenuItem, MenuCategory
    from Orders.models import Cart, CartItem
except ImportError:
    MenuItem = None
    MenuCategory = None
    Cart = None
    CartItem = None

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

def qr_view(request):
    """QR code page for Dine In"""
    # Get the host from request
    host = request.get_host()
    
    # If it's localhost/127.0.0.1, try to get the actual machine IP
    if 'localhost' in host or '127.0.0.1' in host:
        import socket
        try:
            # Get the machine's actual IP address
            hostname = socket.gethostname()
            ip_address = socket.gethostbyname(hostname)
            # Replace localhost with actual IP
            host = f'{ip_address}:8000'
        except Exception:
            # If we can't get IP, use the host as is
            pass
    
    # Build the URL with the actual host
    home_url = request.build_absolute_uri(f'http://{host}/home/')
    
    context = {
        'home_url': home_url,
    }
    return render(request, 'Registration/qr.html', context)

def qr_scanner_view(request):
    """QR code scanner page with camera access"""
    return render(request, 'Registration/qr_scanner.html')

@csrf_exempt
@require_POST
def scan_qr_code(request):
    """Scan QR code from image and redirect to the URL it contains"""
    try:
        data = json.loads(request.body)
        image_data = data.get('image')
        
        if not image_data:
            return JsonResponse({'error': 'No image provided'}, status=400)
        
        # Decode base64 image
        if image_data.startswith('data:image'):
            # Remove the data URL prefix
            image_data = image_data.split(',')[1]
        
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes))
        
        # Try to detect QR code using pyzbar
        if PYZBAR_AVAILABLE:
            # pyzbar works directly with PIL images
            decoded_objects = decode(image)
            
            if decoded_objects:
                # Get the first decoded QR code
                qr_data = decoded_objects[0].data.decode('utf-8')
                return JsonResponse({
                    'success': True,
                    'url': qr_data,
                    'message': f'QR code detected: {qr_data}'
                })
            else:
                return JsonResponse({
                    'error': 'No QR code detected in the image'
                }, status=400)
        else:
            return JsonResponse({
                'error': 'QR code scanning library not available. Please install pyzbar.'
            }, status=500)
    
    except Exception as e:
        return JsonResponse({'error': f'Error scanning QR code: {str(e)}'}, status=500)

def home_view(request):
    """Home page with search and filter functionality"""
    # Get all menu items
    dishes = []
    categories = []
    
    if MenuItem:
        try:
            # Get search query
            search_query = request.GET.get('q', '').strip()
            category_filter = request.GET.get('category', '').strip()
            variety_filter = request.GET.get('variety', '').strip()
            
            # Base queryset - only use fields that exist
            queryset = MenuItem.objects.select_related('category').all()
            
            # Apply search filter - check if description field exists
            if search_query:
                try:
                    # Try with description field
                    queryset = queryset.filter(
                        Q(name__icontains=search_query) |
                        Q(description__icontains=search_query) |
                        Q(category__name__icontains=search_query)
                    )
                except Exception:
                    # Fallback without description field
                    queryset = queryset.filter(
                        Q(name__icontains=search_query) |
                        Q(category__name__icontains=search_query)
                    )
            
            # Apply category filter
            if category_filter:
                queryset = queryset.filter(category__name__icontains=category_filter)
            
            # Apply variety filter - only if variety field exists
            if variety_filter:
                try:
                    queryset = queryset.filter(variety=variety_filter)
                except Exception:
                    # Variety field doesn't exist, skip filter
                    pass
            
            dishes = list(queryset[:20])  # Limit to 20 items
            categories = list(MenuCategory.objects.all())
        except Exception as e:
            # Database tables or columns don't exist yet
            dishes = []
            categories = []
    
    # Get cart count for user
    cart_count = 0
    if request.user.is_authenticated and Cart:
        try:
            cart = Cart.objects.get(user=request.user)
            cart_count = cart.items.count()
        except (Cart.DoesNotExist, Exception):
            # Table might not exist yet if migrations haven't been run
            pass
    
    context = {
        'dishes': dishes,
        'categories': categories,
        'cart_count': cart_count,
    }
    return render(request, 'Registration/home.html', context)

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

@csrf_exempt
@require_POST
def add_to_cart(request):
    """Add item to cart via AJAX"""
    if not MenuItem or not Cart or not CartItem:
        return JsonResponse({'error': 'Cart functionality not available'}, status=500)
    
    try:
        data = json.loads(request.body)
        item_id = data.get('item_id')
        quantity = int(data.get('quantity', 1))
        
        if not item_id:
            return JsonResponse({'error': 'Item ID required'}, status=400)
        
        item = get_object_or_404(MenuItem, id=item_id)
        
        # Get or create cart
        try:
            if request.user.is_authenticated:
                cart, created = Cart.objects.get_or_create(user=request.user)
            else:
                # Use session key for anonymous users
                session_key = request.session.session_key
                if not session_key:
                    request.session.create()
                    session_key = request.session.session_key
                cart, created = Cart.objects.get_or_create(session_key=session_key, user=None)
            
            # Add or update cart item
            cart_item, created = CartItem.objects.get_or_create(
                cart=cart,
                item=item,
                defaults={'quantity': quantity}
            )
            
            if not created:
                cart_item.quantity += quantity
                cart_item.save()
            
            # Get updated cart count
            cart_count = cart.items.count()
            
            return JsonResponse({
                'success': True,
                'message': f'{item.name} added to cart',
            'cart_count': cart_count,
            'item': {
                'id': item.id,
                'name': item.name,
                'price': float(item.price),
            }
            })
        except Exception as db_error:
            # Handle case where tables don't exist yet
            return JsonResponse({
                'error': 'Database tables not created. Please run: python manage.py makemigrations && python manage.py migrate'
            }, status=500)
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@csrf_exempt
def search_dishes(request):
    """Search dishes via AJAX"""
    if not MenuItem:
        return JsonResponse({'dishes': []})
    
    try:
        search_query = request.GET.get('q', '').strip()
        
        if not search_query:
            return JsonResponse({'dishes': []})
        
        queryset = MenuItem.objects.select_related('category').all()
        
        # Apply search filter
        try:
            # Try with description field
            queryset = queryset.filter(
                Q(name__icontains=search_query) |
                Q(description__icontains=search_query) |
                Q(category__name__icontains=search_query)
            )
        except Exception:
            # Fallback without description field
            queryset = queryset.filter(
                Q(name__icontains=search_query) |
                Q(category__name__icontains=search_query)
            )
        
        dishes = []
        for dish in queryset[:20]:
            dish_data = {
                'id': dish.id,
                'name': dish.name,
                'price': float(dish.price),
            }
            
            # Try to get description if field exists
            try:
                dish_data['description'] = dish.description or ''
            except Exception:
                dish_data['description'] = f'Delicious {dish.name}'
            
            # Try to get image if field exists
            try:
                dish_data['image'] = dish.image.url if dish.image else ''
            except Exception:
                dish_data['image'] = ''
            
            dishes.append(dish_data)
        
        return JsonResponse({'dishes': dishes, 'query': search_query})
        
    except Exception as e:
        return JsonResponse({'error': str(e), 'dishes': []}, status=500)

@csrf_exempt
def filter_dishes(request):
    """Filter dishes by category and variety"""
    if not MenuItem:
        return JsonResponse({'dishes': []})
    
    try:
        category = request.GET.get('category', '')
        variety = request.GET.get('variety', '')
        
        queryset = MenuItem.objects.select_related('category').all()
        
        if category:
            queryset = queryset.filter(category__name__icontains=category)
        
        if variety:
            try:
                queryset = queryset.filter(variety=variety)
            except Exception:
                # Variety field doesn't exist, skip filter
                pass
        
        dishes = []
        for dish in queryset[:20]:
            dish_data = {
                'id': dish.id,
                'name': dish.name,
                'price': float(dish.price),
            }
            
            # Try to get description if field exists
            try:
                dish_data['description'] = dish.description or ''
            except Exception:
                dish_data['description'] = f'Delicious {dish.name}'
            
            # Try to get image if field exists
            try:
                dish_data['image'] = dish.image.url if dish.image else ''
            except Exception:
                dish_data['image'] = ''
            
            # Try to get variety if field exists
            try:
                dish_data['variety'] = dish.get_variety_display()
            except Exception:
                dish_data['variety'] = ''
            
            dishes.append(dish_data)
        
        return JsonResponse({'dishes': dishes})
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

