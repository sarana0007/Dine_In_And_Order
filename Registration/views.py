# Registration/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django import forms
from django.http import JsonResponse
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie, csrf_protect
from django.views.decorators.http import require_POST
from django.db.models import Q
import json
import requests
import base64
import binascii
import io
from PIL import Image, UnidentifiedImageError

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
@csrf_protect
@ensure_csrf_cookie
def register_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        
        # Validate passwords match
        if password != password_confirm:
            return render(request, 'Registration/register.html', {'error': 'Passwords do not match'})
        
        # Check if user exists
        if User.objects.filter(username=username).exists():
            return render(request, 'Registration/register.html', {'error': 'Username already exists'})
        
        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )
        login(request, user, backend='django.contrib.auth.backends.ModelBackend')
        return redirect('home')
    
    return render(request, 'Registration/register.html')

def login_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            return redirect('home')
        else:
            return render(request, 'Registration/login.html', {'error': 'Invalid credentials'})
    return render(request, 'Registration/login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

def qr_view(request):
    """QR code page for Dine In"""
    import socket

    port = request.get_port()
    scheme = request.scheme
    request_host = request.get_host()

    def _get_local_network_ip():
        s = None
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(('8.8.8.8', 80))
            return s.getsockname()[0]
        except Exception:
            try:
                return socket.gethostbyname(socket.gethostname())
            except Exception:
                return None
        finally:
            if s is not None:
                try:
                    s.close()
                except Exception:
                    pass

    # If accessed via a public URL (ngrok, deployment) — use it directly
    is_local = any(h in request_host for h in ['localhost', '127.0.0.1', '0.0.0.0', '::1'])

    if not is_local:
        # Public URL (ngrok or deployed) — encode it as-is so anyone can scan
        home_url = f'{scheme}://{request_host}/dinein/'
    else:
        # Local access — resolve LAN IP so phones on same WiFi can connect
        ip_address = _get_local_network_ip()
        if ip_address and not ip_address.startswith('127.'):
            host = f'{ip_address}:{port}'
        else:
            host = request_host
        home_url = f'http://{host}/dinein/'

    context = {
        'home_url': home_url,
    }
    return render(request, 'Registration/qr.html', context)

def _ensure_dinein_guest_user(request):
    """Create or reuse a guest user for dine-in QR flow and log them in."""
    if request.user.is_authenticated:
        return request.user

    if not request.session.session_key:
        request.session.create()

    guest_username = f"qr_guest_{request.session.session_key}"
    guest_user, created = User.objects.get_or_create(
        username=guest_username,
        defaults={'email': 'guest@dinein.local'}
    )
    if created:
        guest_user.set_unusable_password()
        guest_user.save()

    login(request, guest_user, backend='django.contrib.auth.backends.ModelBackend')
    return guest_user


def qr_scanner_view(request):
    """QR code scanner page with camera access"""
    return render(request, 'Registration/qr_scanner.html')


def qr_redirect_view(request):
    """Redirect the QR landing path to the actual home page."""
    request.session['dinein_guest'] = True
    request.session.modified = True
    _ensure_dinein_guest_user(request)
    return redirect('home')

@csrf_exempt
@require_POST
def scan_qr_code(request):
    """Scan QR code from image and redirect to the URL it contains"""
    image = None
    image_data = None

    try:
        json_data = {}
        body = request.body or b''
        if body:
            try:
                json_data = json.loads(body.decode('utf-8', errors='ignore'))
            except json.JSONDecodeError:
                json_data = {}

        image_data = json_data.get('image') or request.POST.get('image')

        if request.FILES.get('image'):
            try:
                image = Image.open(request.FILES['image'])
            except UnidentifiedImageError:
                return JsonResponse({'error': 'Unable to read uploaded image file'}, status=400)

        if not image and image_data:
            if isinstance(image_data, str) and image_data.startswith('data:image'):
                image_data = image_data.split(',', 1)[1]
            if not isinstance(image_data, str):
                return JsonResponse({'error': 'Invalid image format'}, status=400)

            image_data = image_data.strip().replace(' ', '+')
            padding = len(image_data) % 4
            if padding:
                image_data += '=' * (4 - padding)
            try:
                image_bytes = base64.b64decode(image_data)
            except (binascii.Error, TypeError):
                return JsonResponse({'error': 'Invalid image data'}, status=400)
            try:
                image = Image.open(io.BytesIO(image_bytes))
            except UnidentifiedImageError:
                return JsonResponse({'error': 'Unable to read image data'}, status=400)

        if not image:
            return JsonResponse({'error': 'No image provided'}, status=400)

        if not PYZBAR_AVAILABLE:
            return JsonResponse({
                'error': 'QR code scanning library not available. Please install pyzbar.'
            }, status=500)

        decoded_objects = decode(image)
        if not decoded_objects:
            return JsonResponse({'error': 'No QR code detected in the image'}, status=400)

        qr_data = decoded_objects[0].data.decode('utf-8')
        return JsonResponse({
            'success': True,
            'url': qr_data,
            'message': f'QR code detected: {qr_data}'
        })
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

            # Ensure Greek Salad exists in Healthy category as a real menu item
            if MenuCategory is not None:
                try:
                    healthy_category, _ = MenuCategory.objects.get_or_create(
                        name='Healthy',
                        defaults={'icon': '🥗'}
                    )

                    if not MenuItem.objects.filter(name__iexact='Greek Salad').exists():
                        MenuItem.objects.create(
                            category=healthy_category,
                            name='Greek Salad',
                            description='Fresh Greek salad with feta, olives, crisp vegetables and meat.',
                            price=250.00,
                            variety='chicken',
                            is_featured=False,
                        )
                        queryset = MenuItem.objects.select_related('category').all()
                except Exception:
                    pass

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
        'is_dinein_guest': request.session.get('dinein_guest', False),
    }

    # ── Payment history (cached per user, 5 min) ─────────────────────────────
    payment_history = []
    if request.user.is_authenticated:
        from django.core.cache import cache
        cache_key = f'payment_history_{request.user.id}'
        payment_history = cache.get(cache_key)
        if payment_history is None:
            try:
                from Payment.models import Payment as PaymentModel
                payments = (
                    PaymentModel.objects
                    .filter(order__user=request.user, status='COMPLETED')
                    .select_related('order')
                    .prefetch_related('order__orderitem_set__item')
                    .order_by('-paid_at')[:10]
                )
                payment_history = [
                    {
                        'id':             p.id,
                        'order_id':       p.order.id,
                        'amount':         float(p.amount),
                        'method':         p.get_payment_method_display() or 'eSewa',
                        'transaction_id': p.transaction_id or '—',
                        'paid_at':        p.paid_at.strftime('%d %b %Y, %H:%M') if p.paid_at else '—',
                        'status':         p.status,
                        'table':          p.order.table_number or '—',
                        'items': [
                            f"{oi.item.name} ×{oi.quantity}"
                            for oi in p.order.orderitem_set.all()
                        ],
                    }
                    for p in payments
                ]
                cache.set(cache_key, payment_history, 300)  # cache 5 min
            except Exception:
                payment_history = []
    context['payment_history'] = payment_history
    # ─────────────────────────────────────────────────────────────────────────

    # ── Popular / Recommended items ──────────────────────────────────────────
    try:
        from django.db.models import Count, Avg
        from Orders.models import OrderItem as OI
        from Menu.models import Review

        # Most ordered (top 5 by order count)
        most_ordered_ids = (
            OI.objects.values('item_id')
            .annotate(order_count=Count('id'))
            .order_by('-order_count')
            .values_list('item_id', flat=True)[:5]
        )
        most_ordered = list(MenuItem.objects.filter(id__in=most_ordered_ids))
        # preserve order
        id_order = list(most_ordered_ids)
        most_ordered.sort(key=lambda x: id_order.index(x.id) if x.id in id_order else 99)

        # Highest rated (min 1 review, top 5)
        highest_rated = list(
            MenuItem.objects.annotate(
                avg_r=Avg('reviews__rating'),
                cnt=Count('reviews')
            ).filter(cnt__gte=1).order_by('-avg_r', '-cnt')[:5]
        )

        context['most_ordered'] = most_ordered
        context['highest_rated'] = highest_rated
    except Exception:
        context['most_ordered'] = []
        context['highest_rated'] = []
    # ─────────────────────────────────────────────────────────────────────────

    return render(request, 'Registration/home.html', context)

@csrf_exempt
def google_login_callback(request):
    """Handle Google Sign-In token and authenticate user"""
    if request.method == 'POST':
        import logging
        logger = logging.getLogger(__name__)
        
        try:
            data = json.loads(request.body)
            credential = data.get('credential')
            
            if not credential:
                return JsonResponse({'error': 'No credential provided'}, status=400)
            
            # Verify the token with Google
            verify_url = f'https://oauth2.googleapis.com/tokeninfo?id_token={credential}'
            try:
                response = requests.get(verify_url, timeout=10)
                if response.status_code != 200:
                    logger.error(f'Google token verification failed: {response.text}')
                    return JsonResponse({'error': 'Invalid token from Google'}, status=400)
                user_info = response.json()
            except requests.exceptions.Timeout:
                logger.error('Google token verification timed out')
                return JsonResponse({'error': 'Token verification timeout'}, status=408)
            except requests.exceptions.ConnectionError as e:
                logger.error(f'Connection error during token verification: {str(e)}')
                return JsonResponse({'error': 'Unable to reach Google servers. Please check your internet connection.'}, status=503)
            except Exception as e:
                logger.error(f'Unexpected error during token verification: {str(e)}')
                return JsonResponse({'error': 'Token verification failed'}, status=400)
            
            email = user_info.get('email')
            name = user_info.get('name', '')
            
            if not email:
                logger.error('No email in Google response')
                return JsonResponse({'error': 'Email not provided by Google'}, status=400)
            
            # Check if user with this email already exists
            try:
                user = User.objects.get(email=email)
                logger.info(f'Existing user found: {email}')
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
                logger.info(f'New user created: {email}')
            
            # Log the user in
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            logger.info(f'User logged in: {email}')
            
            return JsonResponse({'success': True, 'redirect': '/home/'})
            
        except json.JSONDecodeError as e:
            logger.error(f'Invalid JSON in request: {str(e)}')
            return JsonResponse({'error': 'Invalid JSON in request body'}, status=400)
        except Exception as e:
            logger.error(f'Google login callback error: {str(e)}', exc_info=True)
            return JsonResponse({'error': 'An unexpected error occurred during login'}, status=500)
    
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

