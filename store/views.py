from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from .models import Product, Order, OrderItem
from .models import Cart, CartItem
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm


def product_list(request):
    products = Product.objects.all()
    return render(request, 'store/product_list.html', {'products': products})


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'store/product_detail.html', {'product': product})


def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)

    # USER IS LOGGED IN → DB CART
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)

        item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product
        )

        if not created:
            item.quantity += 1

        item.save()

    # GUEST → SESSION CART
    else:
        cart = request.session.get('cart', {})
        pk = str(pk)

        cart[pk] = cart.get(pk, 0) + 1
        request.session['cart'] = cart
        request.session.modified = True

    return redirect('cart_detail')


def cart_detail(request):
    items = []
    total = 0

    # LOGGED IN → DB CART
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()

        if cart:
            for item in cart.items.select_related('product'):
                subtotal = item.product.price * item.quantity
                total += subtotal
                items.append({
                    'product': item.product,
                    'quantity': item.quantity,
                    'subtotal': subtotal
                })

    # GUEST → SESSION CART
    else:
        cart = request.session.get('cart', {})

        for product_id, quantity in cart.items():
            product = Product.objects.get(id=product_id)
            subtotal = product.price * quantity
            total += subtotal
            items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': subtotal
            })

    return render(request, 'store/cart.html', {
        'items': items,
        'total': total
    })


@login_required
def checkout(request):
    if request.method != 'POST':
        return redirect('cart_detail')

    cart = Cart.objects.filter(user=request.user).first()
    if not cart or not cart.items.exists():
        return redirect('product_list')

    order = Order.objects.create(user=request.user)

    for item in cart.items.all():
        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=item.product.price
        )

    cart.items.all().delete()  # 🔥 clear cart

    return render(request, 'store/order_success.html', {'order': order})

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.first_name = request.POST.get('first_name')
            user.last_name = request.POST.get('last_name')
            user.username = request.POST.get('username')  # email
            user.save()
            login(request, user)
            return redirect('product_list')
    else:
        form = UserCreationForm()

    return render(request, 'registration/register.html', {'form': form})