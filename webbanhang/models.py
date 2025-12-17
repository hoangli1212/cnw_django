from django.db import models
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.utils.timezone import now
from django.utils.text import slugify  # Import slugify để tạo slug tự động
import uuid
# Đổi forms đăng ký Django
class CreateUserForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username','email','first_name','last_name','password1','password2']


class Category(models.Model):
    # Quan hệ đệ quy để liên kết danh mục con với danh mục cha
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        related_name='sub_categories',
        null=True,
        blank=True
    )
    name = models.CharField(max_length=200, null=True)
    slug = models.SlugField(max_length=200, unique=True)  # Giữ uniqueness toàn hệ thống
    image_url = models.URLField(max_length=200, null=True, blank=True)

    def __str__(self):
        return self.name

    @property
    def is_sub(self):
        """Xác định xem danh mục này có phải danh mục con không"""
        return self.parent is not None


class Product(models.Model):
    detail = models.TextField(null=True, blank=True)
    category = models.ManyToManyField(Category, related_name='product')
    name = models.CharField(max_length=200, null=True)
    price = models.FloatField()
    image = models.ImageField(null=True, blank=True)
    created_at = models.DateTimeField(default=now)  # Dùng default thay vì auto_now_add
    slug = models.SlugField(max_length=200, unique=True, null=True, blank=True)  # Thêm trường slug

    def __str__(self):
        return self.name

    @property
    def imageURL(self):
        try:
            url = self.image.url
        except:
            url = ''
        return url

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)  # Tạo slug tự động từ tên sản phẩm
        super(Product, self).save(*args, **kwargs)

    class Meta:
        ordering = ['-created_at']


class ShippingAddress(models.Model):
    customer = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True)
    address = models.CharField(max_length=200, null=True)
    city = models.CharField(max_length=200, null=True)
    state = models.CharField(max_length=200, null=True)
    mobile = models.CharField(max_length=200, null=True)
    date_added = models.DateTimeField(auto_now_add=True)
    shipping_code = models.CharField(max_length=100, blank=True, null=True, unique=True)

    def save(self, *args, **kwargs):
        # Tạo shipping_code tự động khi tạo mới ShippingAddress
        if not self.shipping_code:
            self.shipping_code = str(uuid.uuid4())[:8]  # Mã tự động ngắn gọn (8 ký tự UUID)
        super(ShippingAddress, self).save(*args, **kwargs)
    def __str__(self):
        return f"Shipping #{self.id}"


class Order(models.Model):
    customer = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True)
    date_oder = models.DateTimeField(auto_now_add=True)
    complete = models.BooleanField(default=False, null=True, blank=False)
    ship = models.ForeignKey(ShippingAddress, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"Order #{self.id} (Complete: {self.complete})"

    @property
    def get_cart_items(self):
        return sum([item.quantity for item in self.orderitem_set.all()])

    @property
    def get_cart_total(self):
        return sum([item.get_total for item in self.orderitem_set.all()])


class OrderItem(models.Model):
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, blank=True, null=True)
    order = models.ForeignKey(Order, on_delete=models.SET_NULL, blank=True, null=True)
    quantity = models.IntegerField(default=0, null=True, blank=True)
    date_added = models.DateTimeField(auto_now_add=True)

    @property
    def get_total(self):
        return self.product.price * self.quantity
