from django.shortcuts import redirect, render, get_object_or_404
from django.http import HttpResponse, JsonResponse
from .models import * 
import json
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator
from django.contrib.auth.models import User
from django.contrib import messages  # Để hiển thị thông báo lỗi
def home(request):
    if request.user.is_authenticated:
        customer = request.user
        # Lấy hoặc tạo đơn hàng chưa hoàn tất cho người dùng đã đăng nhập
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        cartItems = order.get_cart_items
        user_not_login = "hidden"
        user_login = "show"
    else:
        # Dữ liệu cho người dùng chưa đăng nhập
        order = {'get_cart_items': 0, 'get_cart_total': 0}
        cartItems = order['get_cart_items']
        user_not_login = "show"
        user_login = "hidden"

    # Lấy danh mục chính (danh mục cha)
    categories = Category.objects.filter(parent__isnull=True)
    
    # Lấy tất cả sản phẩm

    context = {
        'categories': categories,
        'cartItems': cartItems,
        'user_not_login': user_not_login,
        'user_login': user_login,
    }

    return render(request, 'app/home.html', context)

def cart(request):
    if request.user.is_authenticated:
        customer = request.user
        # Lấy đơn hàng chưa hoàn tất
        order = Order.objects.filter(customer=customer, complete=False).first()

        if order:
            items = order.orderitem_set.all()
            cartItems = order.get_cart_items
        else:
            items = []
            cartItems = 0

        user_not_login = "hidden"
        user_login = "show"
    else:
        items = []
        order = {'get_cart_items': 0, 'get_cart_total': 0}
        cartItems = order['get_cart_items']
        user_not_login = "show"
        user_login = "hidden"
    categories = Category.objects.filter(parent__isnull=True)
    previous_url = request.META.get('HTTP_REFERER', '/')

    context = {
        'categories': categories,
        'items': items,
        'order': order,
        'cartItems': cartItems,
        'user_not_login': user_not_login,
        'user_login': user_login,
        'previous_url': previous_url  # Truyền URL trang trước vào context
       
    }
    return render(request, 'app/cart.html', context)


def updateItem(request):
    data = json.loads(request.body)
    productId = data['productId']
    action = data['action']
    customer = request.user
    product = Product.objects.get(id = productId)
    order, created = Order.objects.get_or_create(customer = customer, complete = False)
    orderItem, created = OrderItem.objects.get_or_create(order = order, product = product)
    if action == 'add':
        orderItem.quantity +=1
    elif action == 'remove':
        orderItem.quantity -=1
    orderItem.save()
    if orderItem.quantity<=0:
        orderItem.delete()
    return JsonResponse('added', safe=False)

def register(request):
    if request.user.is_authenticated:
        return redirect('home')  # Redirect to home if already logged in

    form = UserCreationForm()

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        username = request.POST.get('username')
        email = request.POST.get('email')

        # Kiểm tra username và email trùng
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username đã được sử dụng. Vui lòng chọn username khác.")
        elif User.objects.filter(email=email).exists():
            messages.error(request, "Email đã được sử dụng. Vui lòng chọn email khác.")
        else:
            if form.is_valid():
                user = form.save()  # Save the new user
                user.email = email  # Update email
                user.first_name = request.POST.get('first_name')  # Update first name
                user.last_name = request.POST.get('last_name')  # Update last name
                user.save()  # Save the changes
                messages.success(request, "Đăng ký thành công! Bạn có thể đăng nhập ngay bây giờ.")
                return redirect('login')  # After registration, redirect to login page

    # Check for the cart items, similar to other views
    if request.user.is_authenticated:
        customer = request.user
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        cartItems = order.get_cart_items
    else:
        cartItems = 0

    categories = Category.objects.filter(parent__isnull=True)

    # Set the user login and not login visibility control
    user_not_login = "show"
    user_login = "hidden"

    context = {
        'form': form,
        'cartItems': cartItems,  # Add cartItems to context
        'categories': categories,
        'user_not_login': user_not_login,  # Set visibility for not logged-in users
        'user_login': user_login  # Set visibility for logged-in users
    }

    return render(request, 'app/register.html', context)
def loginPage(request):
    if request.user.is_authenticated:
        return redirect('home')  # Chuyển hướng về trang home nếu đã đăng nhập
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')  # Sau khi đăng nhập, chuyển về trang chủ
        else:
            messages.info(request, 'Tên đăng nhập hoặc mật khẩu không đúng!')

    # Kiểm tra giỏ hàng
    if request.user.is_authenticated:
        customer = request.user
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        cartItems = order.get_cart_items
    else:
        cartItems = 0

    categories = Category.objects.filter(parent__isnull=True)

    context = {
        'categories': categories,
        'user_not_login': "show",
        'user_login': "hidden",
        'cartItems': cartItems  # Thêm cartItems vào context
    }
    return render(request, 'app/login.html', context)


def logoutPage(request):
    logout(request)
    return redirect('login')
def search(request):
    if request.method == "POST":
        searched = request.POST["searched"]
        keys = Product.objects.filter(name__contains=searched)
    else:
        searched = ''
        keys = []

    if request.user.is_authenticated:
        customer = request.user
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        cartItems = order.get_cart_items
    else:
        cartItems = 0

    categories = Category.objects.filter(parent__isnull=True)
    products = Product.objects.all()

    return render(request, 'app/search.html', {
        "searched": searched, "keys": keys, 'products': products,
        'cartItems': cartItems, 'categories': categories
    })

def category(request):
    parent_categories = Category.objects.filter(parent__isnull=True)
    active_category = request.GET.get('category', '')

    # Khởi tạo danh sách sản phẩm mặc định với tất cả sản phẩm
    products = Product.objects.all()

    # Nếu có danh mục hoạt động (active_category), xử lý slug để lấy danh mục cha và con
    if active_category:
        category_slugs = active_category.split('/')
        parent_category = get_object_or_404(Category, slug=category_slugs[0], parent__isnull=True)
        if len(category_slugs) > 1:
            sub_category = get_object_or_404(Category, slug=category_slugs[1], parent=parent_category)
            products = Product.objects.filter(category=sub_category)
        else:
            products = Product.objects.filter(category=parent_category)

    # Phân trang: 6 sản phẩm mỗi trang
    paginator = Paginator(products, 6)
    page_number = request.GET.get('page')  # Lấy số trang từ query string
    page_obj = paginator.get_page(page_number)

    if request.user.is_authenticated:
        user_not_login = "hidden"
        user_login = "show"
        customer = request.user
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        cartItems = order.get_cart_items
    else:
        user_not_login = "show"
        user_login = "hidden"
        cartItems = 0

    context = {
        'categories': parent_categories,
        'products': page_obj.object_list,  # Sản phẩm trên trang hiện tại
        'active_category': active_category,
        'user_not_login': user_not_login,
        'user_login': user_login,
        'cartItems': cartItems,
        'page_obj': page_obj,  # Đối tượng phân trang để hiển thị nút điều hướng
    }

    return render(request, 'app/category.html', context)


def detail(request, slug):  # Thêm tham số slug vào hàm
    if request.user.is_authenticated:
        customer = request.user
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        cartItems = order.get_cart_items
        user_not_login = "hidden"
        user_login = "show"
    else:
        cartItems = 0
        user_not_login = "show"
        user_login = "hidden"

    # Sử dụng slug để lấy sản phẩm
    product = Product.objects.filter(slug=slug).first()  # Chỉ lấy 1 sản phẩm với slug tương ứng
    categories = Category.objects.filter(parent__isnull=True)

    # Lấy URL trang trước
    previous_url = request.META.get('HTTP_REFERER', '/')

    context = {
        'categories': categories,
        'cartItems': cartItems,
        'product': product,
        'user_not_login': user_not_login,
        'user_login': user_login,
        'previous_url': previous_url
    }

    return render(request, 'app/detail.html', context)




@csrf_exempt
def checkout(request):
    if request.method == "POST" and request.user.is_authenticated:
        customer = request.user
        order, created = Order.objects.get_or_create(customer=customer, complete=False)

        # Xử lý thanh toán (giả lập thành công ở đây)
        payment_success = True  # Bạn có thể thay đổi điều kiện này dựa trên tích hợp cổng thanh toán.

        if payment_success:
            # Đánh dấu thanh toán thành công
            order.complete = True

            # Lấy thông tin giao hàng từ biểu mẫu
            address = request.POST.get('address', '')
            city = request.POST.get('city', '')
            state = request.POST.get('state', '')
            mobile = request.POST.get('mobile', '')

            # Tạo ShippingAddress
            shipping_address = ShippingAddress.objects.create(
                customer=customer,
                order=order,
                address=address,
                city=city,
                state=state,
                mobile=mobile,
            )

            # Gán ShippingAddress cho Order
            order.ship = shipping_address
            order.save()

            # Chuyển hướng về trang xác nhận
            return redirect('order_confirmation')
        else:
            # Xử lý lỗi thanh toán
            messages.error(request, "Thanh toán không thành công!")
            return redirect('checkout')

    # Phần xử lý GET
    elif request.user.is_authenticated:
        customer = request.user
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        items = order.orderitem_set.all()
        cartItems = order.get_cart_items
        user_not_login = "hidden"
        user_login = "show"
    else:
        items = []
        order = {'get_cart_items': 0, 'get_cart_total': 0}
        cartItems = order['get_cart_items']
        user_not_login = "show"
        user_login = "hidden"
    categories = Category.objects.filter(parent__isnull=True)

    context = {
        'items': items,
        'order': order,
        'cartItems': cartItems,
        'user_not_login': user_not_login,
        'user_login': user_login,        
        'categories': categories,
    }
    return render(request, 'app/checkout.html', context)

def order_confirmation(request):
    if request.user.is_authenticated:
        customer = request.user
        user_not_login = "hidden"
        user_login = "show"
        # Lấy đơn hàng hoàn tất gần nhất
        order = Order.objects.filter(customer=customer, complete=True).first()
        
        if order:
            items = order.orderitem_set.all()  # Lấy tất cả sản phẩm trong đơn hàng
            shipping_address = ShippingAddress.objects.get(order=order)  # Lấy địa chỉ giao hàng của đơn hàng này
            cartItems = order.get_cart_items  # Tổng số sản phẩm trong đơn hàng
            
            # Lấy thông tin khách hàng
            shipping_address_info = shipping_address.address + ', ' + shipping_address.state + ', ' + shipping_address.city
            shipping_code = shipping_address.shipping_code  # Lấy mã vận chuyển

            # Tính tổng giá cho mỗi sản phẩm (giá * số lượng)
            for item in items:
                item.total_price = item.product.price * item.quantity  # Thêm giá trị tổng cho mỗi sản phẩm
        else:
            items = []
            shipping_address_info = ""
            shipping_code = ""
            cartItems = 0
            user_not_login = "show"
            user_login = "hidden"
        
        # Lấy danh mục sản phẩm
        categories = Category.objects.filter(parent__isnull=True)
        
        context = {
            'items': items,  # Các sản phẩm trong đơn hàng
            'order': order,  # Thông tin đơn hàng
            'cartItems': cartItems,  # Tổng số sản phẩm
            'shipping_address_info': shipping_address_info,  # Địa chỉ giao hàng
            'shipping_code': shipping_code,  # Mã vận chuyển
            'categories': categories,  # Các danh mục sản phẩm
            'user_not_login': user_not_login,
            'user_login': user_login,   
        }

        return render(request, 'app/order_confirmation.html', context)
    else:
        return redirect('login')  # Nếu người dùng chưa đăng nhập, chuyển hướng đến trang đăng nhập


