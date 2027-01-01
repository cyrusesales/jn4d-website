from django.db import models
from django.core.validators import RegexValidator, EmailValidator
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from django_countries.fields import CountryField
from django.utils import timezone


class Header(models.Model):
    logo = models.ImageField(upload_to='images/')
    menu_item1 = models.CharField(max_length=100, blank=True, null=True)
    menu_item2 = models.CharField(max_length=100, blank=True, null=True)
    menu_item3 = models.CharField(max_length=100, blank=True, null=True)
    menu_item4 = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.id


class Carousel(models.Model):
    image = models.ImageField(upload_to='images/')
    label = models.CharField(max_length=100, blank=True, null=True)
    caption = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.id


class Category(models.Model):
    image = models.ImageField(upload_to='categories/')
    name = models.CharField(max_length=100, blank=True, null=True)
    description = models.CharField(max_length=300, blank=True, null=True)

    def __str__(self):
        return str(self.name or self.id)

class Placeholder(models.Model):
    image = models.ImageField(upload_to='placeholder/')
    label = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return str(self.label or self.id)

class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    #slug = models.CharField(max_length=150, blank=True, null=True)
    name = models.CharField(max_length=100, blank=True, null=True)
    image = models.ImageField(upload_to='products/')
    description = models.CharField(max_length=300, blank=True, null=True)
    # quantity = models.IntegerField(null=True, blank=True)
    # sold = models.IntegerField(null=True, blank=True)
    # original_price = models.FloatField(null=True, blank=True)
    # selling_price = models.FloatField(null=True, blank=True)
    # one_size = models.CharField(max_length=100, blank=True, null=True)
    #one_size = models.BooleanField(default=False, help_text="0=default, 1=Hidden")
    #trending = models.BooleanField(default=False, help_text="0=default, 1=Trending")
    #tag = models.CharField(max_length=100, null=True, blank=True)
    #created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return str(self.name or self.id)
    
class ProductSize(models.Model):
    name = models.CharField(max_length=100, blank=True, null=True)
    description = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return str(self.name or self.id)

class SizeTerm(models.Model):
    productSize = models.ForeignKey(ProductSize, on_delete=models.CASCADE, blank=True, null=True)
    name=models.CharField(max_length=100, blank=True, null=True)
    description=models.CharField(max_length=100, blank=True, null=True)
    acronym=models.CharField(max_length=5, blank=True, null=True)

    def __str__(self):
        return str(self.name or self.id)
    
class Item(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    size = models.ForeignKey(ProductSize, on_delete=models.CASCADE, blank=True, null=True)
    itemName = models.CharField(max_length=100, blank=True, null=True)
    description = models.CharField(max_length=500, blank=True, null=True)
    image = models.ImageField(upload_to='items/',blank=True, null=True)
    image1 = models.ImageField(upload_to='items/',blank=True, null=True)
    image2 = models.ImageField(upload_to='items/',blank=True, null=True)
    image3 = models.ImageField(upload_to='items/',blank=True, null=True)
    image4 = models.ImageField(upload_to='items/',blank=True, null=True)
    original_price = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    selling_price = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)

    def __str__(self):
        return str(self.itemName or self.id)
    

class UserProfile(models.Model):
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE, blank=True, null=True)
    # username = models.CharField(max_length=100, blank=True, null=True)
    firstName = models.CharField(max_length=100, blank=True, null=True)
    lastName = models.CharField(max_length=100, blank=True, null=True)
    email = models.EmailField(max_length=254, validators=[EmailValidator()], blank=True, null=True)
    # password = models.CharField(max_length=128, blank=True, null=True)
    dateOfBirth = models.DateField(max_length=8, blank=True, null=True)
    phoneNumber = models.CharField(validators=[phone_regex], max_length=20, blank=True, null=True)
    role = models.CharField(max_length=20, default='Customer', blank=True, null=True)
    status = models.CharField(max_length=20, default='active', blank=True, null=True)
    image = models.ImageField(upload_to='profile/', blank=True, null=True)

    def __str__(self):
        return str(self.user.username or self.id)







class SavedAddress(models.Model):
    PAYMENT_CHOICES = (
        ('card', 'Card'),
        ('cod', 'Cash on Delivery'),
    )
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True)
    email = models.EmailField(max_length=254, validators=[EmailValidator()], blank=True, null=True)
    country = CountryField()
    firstName = models.CharField(max_length=100, blank=True, null=True)
    lastName = models.CharField(max_length=100, blank=True, null=True)
    address = models.CharField(max_length=100, blank=True, null=True)
    district = models.CharField(max_length=100, blank=True, null=True)
    postalcode = models.IntegerField( blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    province = models.CharField(max_length=100, blank=True, null=True)
    phone = models.CharField(validators=[phone_regex], max_length=20, blank=True, null=True)
    payment_method = models.CharField(max_length=10, choices=PAYMENT_CHOICES, blank=True, null=True)


class Order(models.Model):
    PAYMENT_CHOICES = (
        ('card', 'Credit or Debit Card'),
        ('cod', 'Cash on Delivery'),
    )

    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True)
    email = models.EmailField(max_length=254, validators=[EmailValidator()], blank=True, null=True)
    country = CountryField()
    firstName = models.CharField(max_length=100, blank=True, null=True)
    lastName = models.CharField(max_length=100, blank=True, null=True)
    address = models.CharField(max_length=100, blank=True, null=True)
    district = models.CharField(max_length=100, blank=True, null=True)
    postalcode = models.IntegerField( blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    province = models.CharField(max_length=100, blank=True, null=True)
    phone = models.CharField(validators=[phone_regex], max_length=20, blank=True, null=True)
    value = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    discount = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    voucher = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    shippingFee = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    total = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    

    payment_method = models.CharField(
        max_length=100,
        choices=PAYMENT_CHOICES
    )

    created_at = models.DateTimeField(auto_now_add=True)

class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True)
    item = models.ForeignKey(Item, on_delete=models.CASCADE)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, blank=True, null=True)
    size = models.CharField(max_length=20)
    quantity = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default='cart', blank=True, null=True)

    def total_price(self):
        return self.item.selling_price * self.quantity
    
    def original_price(self):
        if self.item.original_price == 0:
            return self.item.selling_price * self.quantity
        else:
            return self.item.original_price * self.quantity
    
    def discount_price(self):
        if self.item.original_price == 0:
            return 0
        else:
            return (self.item.original_price - self.item.selling_price) * self.quantity

    def __str__(self):
        return self.item.itemName

class Wishlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True)
    item = models.ForeignKey(Item, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return self.item.itemName
    


class Voucher(models.Model):
    code = models.CharField(max_length=100, blank=True, null=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    status = models.CharField(max_length=20, default='active', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True)
    expiry_date = models.DateTimeField(blank=True, null=True)

    def is_valid(self):
        return self.status and self.expiry_date > timezone.now()


class Role(models.Model):
    name = models.CharField(max_length=100, blank=True, null=True)
    description = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return str(self.name)

class CourierService(models.Model):
    name = models.CharField(max_length=100, blank=True, null=True)
    description = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=20, default='active', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, blank=True, null=True)

    def __str__(self):
        return str(self.name)

class Supply(models.Model):
    item = models.ForeignKey(Item, on_delete=models.PROTECT, blank=True, null=True)
    product = models.ForeignKey(Product, on_delete=models.PROTECT, blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, blank=True, null=True)
    sizeTerm = models.ForeignKey(SizeTerm, on_delete=models.PROTECT, blank=True, null=True)
    user = models.ForeignKey(User, on_delete=models.PROTECT, blank=True, null=True)
    userprofile = models.ForeignKey(UserProfile, on_delete=models.PROTECT, blank=True, null=True)
    quantity = models.PositiveIntegerField(default=1, blank=True, null=True)
    location = models.CharField(max_length=200, blank=True, null=True)
    status = models.CharField(max_length=20, default='In Stock', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, blank=True, null=True)
    courier = models.CharField(max_length=50, blank=True, null=True)
    delivered_via = models.CharField(max_length=20, default='truck', blank=True, null=True)
    delivered_by = models.CharField(max_length=50, blank=True, null=True)
    remarks = models.CharField(max_length=200, blank=True, null=True)
    inspected_by = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return str(self.item.itemName)

class Package(models.Model):
    user = models.ForeignKey(User, on_delete=models.PROTECT, blank=True, null=True)
    order = models.ForeignKey(Order, on_delete=models.PROTECT, blank=True, null=True)
    firstName = models.CharField(max_length=100, blank=True, null=True)
    lastName = models.CharField(max_length=100, blank=True, null=True)
    address = models.CharField(max_length=100, blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(max_length=254, blank=True, null=True)
    payment_method = models.CharField(max_length=50, blank=True, null=True)    
    value = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    discount = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    voucher = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    shippingFee = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    total = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True) 
    label_image = models.ImageField(upload_to='package_label/', blank=True, null=True)
    left_image = models.ImageField(upload_to='package_left/', blank=True, null=True)
    right_image = models.ImageField(upload_to='package_right/', blank=True, null=True)
    top_image = models.ImageField(upload_to='package_top/', blank=True, null=True)
    back_image = models.ImageField(upload_to='package_back/', blank=True, null=True)
    remarks = models.CharField(max_length=200, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, blank=True, null=True)

    def __str__(self):
        return str(self.cart.item.itemName)

class PackageItem(models.Model):
    package = models.ForeignKey(Package, on_delete=models.CASCADE, related_name="items")
    itemName = models.CharField(max_length=200)
    size = models.CharField(max_length=20)
    quantity = models.PositiveBigIntegerField()

