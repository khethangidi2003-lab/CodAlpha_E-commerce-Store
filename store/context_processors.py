from .models import Cart

def cart_item_count(request):
    if request.user.is_authenticated:
        try:
            cart = Cart.objects.get(user=request.user)
            count = sum(item.quantity for item in cart.items.all())
        except Cart.DoesNotExist:
            count = 0
    else:
        count = 0

    return {
        'cart_item_count': count
    }
def cart_count(request):
    cart = request.session.get('cart', {})
    return {'cart_count': sum(cart.values())}
