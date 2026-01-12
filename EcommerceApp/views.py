from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth.hashers import make_password, check_password
from django.template.loader import get_template
from xhtml2pdf import pisa
from .models import User, Product, CartItem, PurchaseHistory


# ---------- HOME ----------
def home(request):
    products = Product.objects.all()
    return render(request, 'home.html', {'products': products})


# ---------- REGISTER ----------
def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = make_password(request.POST['password'])

        if User.objects.filter(username=username).exists():
            return render(request, 'register.html', {'error': 'Username already exists'})

        User.objects.create(username=username, email=email, password=password)
        return redirect('login')

    return render(request, 'register.html')


# ---------- LOGIN ----------
def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        try:
            user = User.objects.get(username=username)

            if check_password(password, user.password):
                request.session['user_id'] = user.id
                request.session['username'] = user.username
                return redirect('dashboard')
            else:
                return render(request, 'login.html', {'error': 'Wrong password'})

        except User.DoesNotExist:
            return render(request, 'login.html', {'error': 'User not found'})

    return render(request, 'login.html')


# ---------- LOGOUT ----------
def user_logout(request):
    request.session.flush()
    return redirect('home')


# ---------- DASHBOARD ----------
def dashboard(request):
    if 'user_id' not in request.session:
        return redirect('login')

    user = User.objects.get(id=request.session['user_id'])
    products = Product.objects.all()

    return render(request, 'dashboard.html', {'user': user, 'products': products})


# ---------- ADD TO CART ----------
def add_to_cart(request, product_id):
    if 'user_id' not in request.session:
        return redirect('login')

    user = User.objects.get(id=request.session['user_id'])
    product = Product.objects.get(id=product_id)

    item, created = CartItem.objects.get_or_create(user=user, product=product)
    if not created:
        item.quantity += 1
        item.save()

    return redirect('cart')


# ---------- CART PAGE ----------
def cart_page(request):
    if 'user_id' not in request.session:
        return redirect('login')

    user = User.objects.get(id=request.session['user_id'])
    cart_items = CartItem.objects.filter(user=user)

    total = sum(item.total_price() for item in cart_items)

    # ⭐ Count DIFFERENT products
    unique_products_count = cart_items.count()

    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total': total,
        'unique_products_count': unique_products_count,
    })
# ---------- QUANTITY + ----------
def increase_quantity(request, cart_id):
    item = CartItem.objects.get(id=cart_id)
    item.quantity += 1
    item.save()
    return redirect('cart')


# ---------- QUANTITY - ----------
def decrease_quantity(request, cart_id):
    item = CartItem.objects.get(id=cart_id)
    if item.quantity > 1:
        item.quantity -= 1
        item.save()
    else:
        item.delete()
    return redirect('cart')


# ---------- PAYMENT PAGE ----------
def payment_page(request, cart_id):
    if 'user_id' not in request.session:
        return redirect('login')

    user = User.objects.get(id=request.session['user_id'])
    
    # If cart item deleted after purchase, avoid crash
    try:
        cart_item = CartItem.objects.get(id=cart_id, user=user)
    except CartItem.DoesNotExist:
        cart_item = None

    success = request.GET.get('success')
    purchase_id = request.GET.get('purchase_id')

    return render(request, 'payment.html', {
        'cart_item': cart_item,
        'success': success,
        'purchase_id': purchase_id
    })

# ---------- CONFIRM PAYMENT ----------
def confirm_payment(request, cart_id):
    if 'user_id' not in request.session:
        return redirect('login')

    user = User.objects.get(id=request.session['user_id'])
    cart_item = CartItem.objects.get(id=cart_id)

    # ⭐ Save purchase BEFORE deleting from cart
    purchase = PurchaseHistory.objects.create(
        user=user,
        product=cart_item.product,
        quantity=cart_item.quantity,
        total_price=cart_item.total_price()
    )

    # ⭐ Remove item from cart AFTER saving
    cart_item.delete()

    return redirect('payment_success', purchase_id=purchase.id)


def payment_success(request, purchase_id):
    purchase = PurchaseHistory.objects.get(id=purchase_id)
    return render(request, 'payment_success.html', {'purchase': purchase})



# ---------- HISTORY ----------
def purchase_history(request):
    if 'user_id' not in request.session:
        return redirect('login')

    user = User.objects.get(id=request.session['user_id'])
    history = PurchaseHistory.objects.filter(user=user).order_by('-date')

    return render(request, 'history.html', {'history': history})

def download_invoice(request, purchase_id):
    purchase = PurchaseHistory.objects.get(id=purchase_id)

    template = get_template('invoice.html')
    html = template.render({'purchase': purchase})

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="invoice.pdf"'  # ⭐ open in browser

    pisa_status = pisa.CreatePDF(html, dest=response)

    if pisa_status.err:
        return HttpResponse("Error generating PDF")

    return response

def buy_all(request):
    if 'user_id' not in request.session:
        return redirect('login')

    user = User.objects.get(id=request.session['user_id'])
    items = CartItem.objects.filter(user=user)

    if not items.exists():
        return redirect('cart')

    last_purchase = None

    # ⭐ Save all purchases BEFORE clearing cart
    for item in items:
        last_purchase = PurchaseHistory.objects.create(
            user=user,
            product=item.product,
            quantity=item.quantity,  # correct quantity
            total_price=item.total_price()
        )

    # ⭐ Now safely clear entire cart
    items.delete()

    # Redirect to a payment success page for last purchase
    return redirect('payment_success', purchase_id=last_purchase.id)

def payment_all(request):
    if 'user_id' not in request.session:
        return redirect('login')

    user = User.objects.get(id=request.session['user_id'])
    items = CartItem.objects.filter(user=user)

    if not items.exists():
        return redirect('cart')

    total_amount = sum(item.total_price() for item in items)

    return render(request, 'payment_all.html', {
        'items': items,
        'total_amount': total_amount,
    })

def confirm_all_payment(request):
    if 'user_id' not in request.session:
        return redirect('login')

    user = User.objects.get(id=request.session['user_id'])
    items = CartItem.objects.filter(user=user)

    if not items.exists():
        return redirect('cart')

    last_purchase = None

    # ⭐ Correct: Save quantities BEFORE deleting cart
    for item in items:
        last_purchase = PurchaseHistory.objects.create(
            user=user,
            product=item.product,
            quantity=item.quantity,         # ⭐ correct quantity
            total_price=item.total_price()  # ⭐ correct total
        )

    # ⭐ Delete only AFTER saving purchases (prevents 0 or -1)
    items.delete()

    return redirect('payment_success', purchase_id=last_purchase.id)



