"""
Definition of views.
"""

from datetime import datetime
from django.shortcuts import render
from django.http import HttpRequest
from .forms import FeedbackForm
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import render, redirect
from .models import Blog
from .models import Comment
from .forms import CommentForm
from .forms import BlogForm
from .models import Product
from .models import Product, Order, OrderItem

def home(request):
    """Renders the home page."""
    assert isinstance(request, HttpRequest)
    return render(
        request,
        'app/index.html',
        {
            'title':'Главная',
            'year':datetime.now().year,
        }
    )

def contact(request):
    """Renders the contact page."""
    assert isinstance(request, HttpRequest)
    return render(
        request,
        'app/contact.html',
        {
            'title':'Контакты',
            'message':'Страница с нашими контактами.',
            'year':datetime.now().year,
        }
    )

def about(request):
    """Renders the about page."""
    assert isinstance(request, HttpRequest)
    return render(
        request,
        'app/about.html',
        {
            'title':'О нас',
            'message':'Сведения о нас.',
            'year':datetime.now().year,
        }
    )
def pool(request):
    """Renders the feedback page."""
    assert isinstance(request, HttpRequest)
    data = None
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            data = dict()
            data['name'] = form.cleaned_data['name']
            data['email'] = form.cleaned_data['email']
            data['rating'] = form.cleaned_data['rating']
            data['product'] = form.cleaned_data['product']
            data['feedback'] = form.cleaned_data['feedback']
            data['agree'] = form.cleaned_data['agree']
            form = None  # Чтобы показать спасибо
    else:
        form = FeedbackForm()

    return render(
        request,
        'app/pool.html',
        {
            'form': form,
            'data': data,
            'year': datetime.now().year,
        }
    )
def registration(request):
    """Renders the registration page."""
    assert isinstance(request, HttpRequest)
    if request.method == "POST":
        regform = UserCreationForm(request.POST)
        if regform.is_valid():
            reg_f = regform.save(commit=False)
            reg_f.is_staff = False
            reg_f.is_active = True
            reg_f.is_superuser = False
            reg_f.date_joined = datetime.now()
            reg_f.last_login = datetime.now()
            reg_f.save()
            return redirect('home')
    else:
        regform = UserCreationForm()
    return render(
        request,
        'app/registration.html',
        {
            'regform': regform,
            'year': datetime.now().year,
        }
    )
def blog(request):
    """Renders the blog page."""
    assert isinstance(request, HttpRequest)
    posts = Blog.objects.all()
    return render(
        request,
        'app/blog.html',
        {
            'title': 'Блог',
            'posts': posts,
            'year': datetime.now().year,
        }
    )

def blogpost(request, parametr):
    assert isinstance(request, HttpRequest)
    post_1 = Blog.objects.get(id=parametr)
    comments = Comment.objects.filter(post=parametr)
    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment_f = form.save(commit=False)
            comment_f.author = request.user
            comment_f.date = datetime.now()
            comment_f.post = post_1
            comment_f.save()
            return redirect('blogpost', parametr=post_1.id)
    else:
        form = CommentForm()
    return render(
        request,
        'app/blogpost.html',
        {
            'post_1': post_1,
            'comments': comments,
            'form': form,
            'year': datetime.now().year,
        }
    )
def newpost(request):
    """Renders the new post page."""
    assert isinstance(request, HttpRequest)
    if request.method == "POST":
        form = BlogForm(request.POST, request.FILES)
        if form.is_valid():
            post_f = form.save(commit=False)
            post_f.posted = datetime.now()
            post_f.save()
            return redirect('blog')
    else:
        form = BlogForm()
    return render(
        request,
        'app/newpost.html',
        {
            'form': form,
            'year': datetime.now().year,
        }
    )
def videopost(request):
    """Renders the video page."""
    assert isinstance(request, HttpRequest)
    return render(
        request,
        'app/videopost.html',
        {
            'title': 'Видео',
            'year': datetime.now().year,
        }
    )

def catalog(request):
    """Renders the catalog page."""
    assert isinstance(request, HttpRequest)
    products = Product.objects.all()  # Все товары
    return render(
        request,
        'app/catalog.html',
        {
            'title': 'Каталог товаров',
            'products': products,
            'year': datetime.now().year,
        }
    )

def add_to_cart(request, product_id):
    """Add product to cart."""
    product = Product.objects.get(id=product_id)
    cart = request.session.get('cart', {})  # Корзина в сессии (dict: {product_id: quantity})
    if str(product_id) in cart:
        cart[str(product_id)] += 1
    else:
        cart[str(product_id)] = 1
    request.session['cart'] = cart
    return redirect('catalog')  # Вернись в каталог после добавления

def remove_from_cart(request, product_id):
    """Remove product from cart."""
    cart = request.session.get('cart', {})
    if str(product_id) in cart:
        del cart[str(product_id)]
    request.session['cart'] = cart
    return redirect('cart')

def cart(request):
    """Renders the cart page."""
    assert isinstance(request, HttpRequest)
    cart = request.session.get('cart', {})
    products = []
    total = 0
    for prod_id, quantity in cart.items():
        product = Product.objects.get(id=int(prod_id))
        subtotal = product.price * quantity
        total += subtotal
        products.append({'product': product, 'quantity': quantity, 'subtotal': subtotal})
    return render(
        request,
        'app/cart.html',
        {
            'title': 'Корзина',
            'products': products,
            'total': total,
            'year': datetime.now().year,
        }
    )

def checkout(request):
    """Оформление заказа из корзины"""
    if not request.user.is_authenticated:
        return redirect('login')  # или куда у тебя вход

    cart = request.session.get('cart', {})
    if not cart:
        return redirect('cart')

    # Подсчёт общей суммы
    total = 0
    order_items = []
    for prod_id, quantity in cart.items():
        product = Product.objects.get(id=int(prod_id))
        subtotal = product.price * quantity
        total += subtotal
        order_items.append({
            'product': product,
            'quantity': quantity,
            'price': product.price
        })

    # Создаём заказ
    order = Order.objects.create(
        user=request.user,
        total_price=total
    )

    # Создаём элементы заказа
    for item in order_items:
        OrderItem.objects.create(
            order=order,
            product=item['product'],
            quantity=item['quantity'],
            price=item['price']
        )

    # Очищаем корзину
    request.session['cart'] = {}
    request.session.modified = True

    return render(
        request,
        'app/checkout_success.html',
        {
            'title': 'Заказ оформлен',
            'order': order,
            'year': datetime.now().year,
        }
    )