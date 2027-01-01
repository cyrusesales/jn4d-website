from django.template import loader
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from homepage.forms import HeaderForm
from homepage.models import Header, Carousel, Category, Product, Item, Placeholder, UserProfile, User, ProductSize, SizeTerm, Voucher, Role, Cart, Wishlist, Order, Supply, CourierService, Package, PackageItem
from django.contrib import messages
import os
from decimal import Decimal
from django.contrib.auth.decorators import login_required
from django.db.models import Q, F, Sum, OuterRef, Subquery, Value, Count, TextField
from django.core.paginator import Paginator
from itertools import groupby
from django.db.models.functions import Coalesce
from django.db import transaction
from django.contrib.postgres.aggregates import StringAgg
from django.template.loader import render_to_string
from django.utils import timezone
from django.forms import ImageField
from django.core.exceptions import ValidationError

@login_required
def adminBase(request):
    headers = Header.objects.all()
    # userpro = UserProfile.objects.filter(user_id=request.user.id).first()
    context = {
        'headers': headers,
        # 'userpro': userpro,
    }
    return render(request, 'admin_base.html', context)


def adminHome(request):
    # template = loader.get_template('admin_home.html')
    # return HttpResponse(template.render())
    headers = Header.objects.all()
    carousels = Carousel.objects.all()
    context = {
        'carousels': carousels,
        'headers': headers,
    }
    return render(request, 'admin_home.html', context)


def manageHeader(request):
    headers = Header.objects.all()
    if request.method == 'POST':
        header = Header()
        header.menu_item1 = request.POST.get('menu_item1')
        header.menu_item2 = request.POST.get('menu_item2')
        header.menu_item3 = request.POST.get('menu_item3')
        header.menu_item4 = request.POST.get('menu_item4')

        if len(request.FILES) != 0:
            header.logo = request.FILES['logo']

            header.save()
            messages.success(request, "Header's logo and menu items are added successfully!")
            return redirect('/')
        else:
            messages.success(request, f"No Image Found. Please upload!")
            
    context = {'headers': headers}
    return render(request, 'header_page.html', context)


def editHeader(request, pk):
    headers = Header.objects.all()
    header = Header.objects.get(id=pk)

    if request.method == "POST":
        if len(request.FILES) != 0:
            if len(header.logo) > 0:
                os.remove(header.logo.path)
            header.logo = request.FILES['logo']
        header.menu_item1 = request.POST.get('menu_item1')
        header.menu_item2 = request.POST.get('menu_item2')
        header.menu_item3 = request.POST.get('menu_item3')
        header.menu_item4 = request.POST.get('menu_item4')
        header.save()
        messages.success(request, "Header Updated Successfully")
    context = {'header': header, 'headers': headers}
    return render(request, 'edit_header.html', context)


def deleteHeader(request, pk):
    headers = Header.objects.get(id=pk)
    if len(headers.logo) > 0:
        os.remove(headers.logo.path)
    headers.delete()
    messages.success(request, "Header Deleted Successfully ")


def display_header_logo(request):
    header = Header.objects.all()
    return render(request, 'base.html', {'header_objects': header})


def manageCarousel(request):
    headers = Header.objects.all()
    carousels = Carousel.objects.all().order_by('id')

    paginator = Paginator(carousels, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'carousels': carousels,
        'headers': headers,
        'page_obj': page_obj,
    }
    return render(request, 'manage_carousel.html', context)


def editCarousel(request, pk):
    headers = Header.objects.all()
    carousels = Carousel.objects.get(id=pk)

    if request.method == "POST":
        if len(request.FILES) != 0:
            if len(carousels.image) > 0:
                os.remove(carousels.image.path)
            carousels.image = request.FILES['image']
        carousels.label = request.POST.get('label')
        carousels.caption = request.POST.get('caption')
        carousels.save()
        messages.success(request, "Carousel Updated Successfully")

    context = {
        'carousels': carousels,
        'headers': headers,
    }
    return render(request, 'edit_carousel.html', context)


def addCarousel(request):
    carousels = Carousel.objects.all()
    headers = Header.objects.all()

    if request.method == "POST":
        carousel = Carousel()
        carousel.label = request.POST.get('label')
        carousel.caption = request.POST.get('caption')

        if len(request.FILES) != 0:
            carousel.image = request.FILES['image']

            carousel.save()
            messages.success(request, "New Slide Photo Saved Successfully")
            return redirect('manage-carousel')
    
        else:
            messages.success(request, f"No Image Found. Please upload!")

    context = {
        'carousels': carousels,
        'headers': headers,
    }
    return render(request, 'add_carousel.html', context)


def deleteCarousel(request, pk):
    carousels = Carousel.objects.get(id=pk)
    if len(carousels.image) > 0:
        os.remove(carousels.image.path)
    carousels.delete()
    messages.success(request, "Slide Photo deleted successfully.")
    return redirect('manage-carousel')


def manageCategories(request):
    categories = Category.objects.all().order_by('id')
    headers = Header.objects.all()
    placeholders = Placeholder.objects.all()

    paginator = Paginator(categories, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'categories': categories,
        'headers': headers,
        'placeholders': placeholders,
        'page_obj': page_obj
    }
    return render(request, 'manage_categories.html', context)


def editCategories(request, pk):
    headers = Header.objects.all()
    categories = Category.objects.get(id=pk)

    if request.method == "POST":
        if len(request.FILES) != 0:
            if len(categories.image) > 0:
                os.remove(categories.image.path)
            categories.image = request.FILES['image']
        categories.name = request.POST.get('name')
        categories.description = request.POST.get('description')
        categories.save()
        messages.success(request, "Product Category updated successfully!")
        return redirect('manage-categories')

    context = {
        'categories': categories,
        'headers': headers,
    }
    return render(request, 'edit_categories.html', context)


def addCategories(request):
    categories = Category.objects.all()
    headers = Header.objects.all()

    if request.method == "POST":
        category = Category()
        category.name = request.POST.get('name')
        category.description = request.POST.get('description')

        if len(request.FILES) != 0:
            category.image = request.FILES['image']

            category.save()
            messages.success(request, "Product Category added successfully!")
            return redirect('manage-categories')
    
        else:
            messages.success(request, f"No Image Found. Please upload!")

    context = {
        'categories': categories,
        'headers': headers,
    }
    return render(request, 'add_categories.html', context)


def deleteCategories(request, pk):
    categories = Category.objects.get(id=pk)
    if len(categories.image) > 0:
        os.remove(categories.image.path)
    categories.delete()
    messages.success(request, "Product Category deleted successfully!")
    return redirect('manage-categories')


def addProducts(request, pk):
    headers = Header.objects.all()
    category = Category.objects.get(id=pk)
    products = Product.objects.all()

    yes_no_choices = [
        ('yes', 'Yes'),
        ('no', 'No'),
    ]

    if request.method == 'POST':
        product = Product()
        product.category = category
        product.name = request.POST.get('name')
        product.description = request.POST.get('description')
        # product.original_price = request.POST.get('original_price')
        # product.selling_price = request.POST.get('selling_price')
        # product.quantity = request.POST.get('quantity')
        # product.sold = request.POST.get('sold')
        product.one_size = request.POST.get('yes_no_dropdown')

        if len(request.FILES) != 0:
            product.image = request.FILES['image']

            product.save()
            messages.success(request, f"{product.name} successfully added to {category.name} category {product.category_id}")
            return redirect('manage-products', product.category_id)
    
        else:
            messages.success(request, f"No Image Found. Please upload!")

    context = {
        'headers': headers,
        'category': category,
        'products': products,
        'yes_no_choices': yes_no_choices,
    }

    return render(request, 'add_products.html', context)


def manageProducts(request, pk):
    if (Category.objects.filter(id=pk)):
        headers = Header.objects.all()
        products = Product.objects.filter(category__id=pk).order_by('id')
        category = Category.objects.get(id=pk)

        paginator = Paginator(products, 10)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        context = {
            'headers': headers,
            'products': products,
            'category': category,
            'page_obj': page_obj,
        }
        return render(request, 'manage_products.html', context)
    else:
        messages.warning(request, "No products found.")
        return redirect('manage-categories')

    


def editProducts(request, pk):
    headers = Header.objects.all()
    #category = Category.objects.all()
    product = Product.objects.get(id=pk)

    # yes_no_choices = [
    #     ('yes', 'Yes'),
    #     ('no', 'No'),
    # ]

    if request.method == 'POST':
        if len(request.FILES) != 0:
            if len(product.image) > 0:
                os.remove(product.image.path)
            product.image = request.FILES['image']
        product.name = request.POST.get('name')
        product.description = request.POST.get('description')
        # product.quantity = request.POST.get('quantity')
        # product.sold = request.POST.get('sold')
        # product.original_price = request.POST.get('original_price')
        # product.selling_price = request.POST.get('selling_price')
        # product.one_size = request.POST.get('yes_no_dropdown')
        product.save()
        messages.success(request, f"{product.name} successfully updated {product.category_id}")
        return redirect('manage-products', product.category_id)
    context = {
        'headers': headers,
        #'category': category,
        'product': product,
        # 'yes_no_choices': yes_no_choices,
    }

    return render(request, "edit_products.html", context)


def deleteProducts(request, pk):
    product = Product.objects.get(id=pk)
    if len(product.image) > 0:
        os.remove(product.image.path)
    product.delete()
    messages.success(request, f"{product.name} successfully deleted.")    
    return redirect('manage-categories')



def manageItem(request, pk):
    if (Product.objects.filter(id=pk)):
        headers = Header.objects.all()
        items = Item.objects.filter(product__id=pk).order_by('id')
        product = Product.objects.get(id=pk)

        paginator = Paginator(items, 10)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        context = {
            'headers': headers,
            'items': items,
            'product': product,
            'page_obj': page_obj
        }

        return render(request, "manage_item.html", context)
    else:
        messages.warning(request, "No Color Product Found")
        return render(request, "manage_item.html")
    

def addItem(request, pk):
    headers = Header.objects.all()
    product = Product.objects.get(id=pk)
    category = Category.objects.get(id=product.category.id)
    item = Item.objects.all()
    sizes = ProductSize.objects.all()

    if request.method == 'POST':
        item = Item()
        item.product = product
        item.category = category
        item.itemName = request.POST.get("itemName")
        item.description = request.POST.get("description")
        item.original_price = Decimal(request.POST.get("original_price").replace(',', ''))
        item.selling_price = Decimal(request.POST.get("selling_price").replace(',', ''))
        size_id = request.POST.get("size")
        selected_size = ProductSize.objects.get(id=size_id)
        item.size = selected_size

        if (item.original_price <= item.selling_price and item.original_price > 0):
            messages.warning(request, f"Original Price must be greater than Selling Price!")
            return redirect('add-item', pk)
        else:
            # if len(request.FILES) != 0:
            if 'image' and 'image1' and 'image2' and 'image3' and 'image4' in request.FILES:
                item.image = request.FILES['image']
                item.image1 = request.FILES['image1']
                item.image2 = request.FILES['image2']
                item.image3 = request.FILES['image3']
                item.image4 = request.FILES['image4']
            
                item.save()
                messages.success(request, f"{item.itemName} successfully added to {product.name}")
                return redirect('manage-item', pk)
            else:
                messages.warning(request, f"Image is not uploaded! Please select a file.")
                # return redirect('add-item', pk)
    
    context = {
        'headers': headers,
        'product': product,
        'item': item,
        'sizes': sizes,
    }

    return render(request, "add_item.html", context)


def editItem(request, pk):
    headers = Header.objects.all()
    item = get_object_or_404(Item, id=pk)
    sizes = ProductSize.objects.all()

    sizeSelect = item.size


    if request.method == 'POST':
        # if len(request.FILES) != 0:
        #     if len(colorProduct.image) > 0:
        #         os.remove(colorProduct.image.path)
        #     colorProduct.image = request.FILES['image']
        #     if len(colorProduct.image1) > 0:
        #         os.remove(colorProduct.image1.path)
        #     colorProduct.image1 = request.FILES['image1']
        #     if len(colorProduct.image2) > 0:
        #         os.remove(colorProduct.image2.path)
        #     colorProduct.image2 = request.FILES['image2']
        #     if len(colorProduct.image3) > 0:
        #         os.remove(colorProduct.image3.path)
        #     colorProduct.image3 = request.FILES['image3']
        #     if len(colorProduct.image4) > 0:
        #         os.remove(colorProduct.image4.path)
        #     colorProduct.image4 = request.FILES['image4'] 

        # list all image fields in your model
        image_fields = ['image', 'image1', 'image2', 'image3', 'image4']

        for field in image_fields:
            new_image = request.FILES.get(field)

            if new_image:
                # delete old file if exist
                old_image = getattr(item, field)
                if old_image and old_image.name:
                    if os.path.exists(old_image.path):
                        os.remove(old_image.path)

                #assign new image
                setattr(item, field, new_image)

        item.itemName = request.POST.get('itemName')
        item.description = request.POST.get('description')
        item.original_price = Decimal(request.POST.get('original_price').replace(',', ''))
        item.selling_price = Decimal(request.POST.get('selling_price').replace(',', ''))

        # HTML sends the ProductSize ID
        size_id = request.POST.get("size")

        if size_id:
            selected_size = get_object_or_404(ProductSize, id=size_id)
            item.size = selected_size
            
        item.save()

        messages.success(request, f"{item} is edited successfully!")
        return redirect('manage-item', item.product_id)
    
    context = {
        'headers': headers,
        'item': item,
        'sizes': sizes,
        'sizeSelect': sizeSelect,
    }
    return render(request, 'edit_item.html', context)

def changeProductSize(request, pk):

    return redirect("change-product-size")

def deleteItem(request, pk):
    item = Item.objects.get(id=pk)
    if len(item.image) > 0:
        os.remove(item.image.path)
    if len(item.image1) > 0:
        os.remove(item.image1.path)
    if len(item.image2) > 0:
        os.remove(item.image2.path)
    if len(item.image3) > 0:
        os.remove(item.image3.path)
    if len(item.image4) > 0:
        os.remove(item.image4.path)
    item.delete()
    messages.warning(request, f"{item.itemName} has been deleted!")
    return redirect('manage-item', item.product_id)


def manageItemImages(request, pk):
    
    if (Item.objects.filter(id=pk)):
        headers = Header.objects.all()
        items = Item.objects.filter(id=pk)
        item = Item.objects.get(id=pk)
        product = Product.objects.get(id=item.product.id)
        placeholders = Placeholder.objects.all()
        
        context = {
            'headers': headers,
            'items': items,
            'product': product,
            'placeholders': placeholders,
        }
        return render(request, 'manage_item_images.html', context)
    else:
        messages.warning(request, "No Image Found")
        return render(request, 'manage_item_images.html')
    

def editPlaceholder(request, pk):
    headers = Header.objects.all()
    placeholders = Placeholder.objects.all()
    placeholder = Placeholder.objects.get(id=pk)

    if request.method == 'POST':
        if len(request.FILES) != 0:
            if len(placeholder.image) > 0:
                os.remove(placeholder.image.path)   
            placeholder.image = request.FILES['image']
        placeholder.label = request.POST.get('label')
        placeholder.save()
        messages.success(request, "Placeholder updated successfully!")

    context = {
        'headers': headers,
        'placeholders': placeholders,
        'placeholder': placeholder,
    }

    return render(request, 'edit_placeholder.html', context)


def addPlaceholder(request):
    # categories = Category.objects.all()
    headers = Header.objects.all()
    # placeholders = Placeholder.objects.all()

    if request.method == "POST":
        placeholder = Placeholder()
        placeholder.label = request.POST.get("label")

        if len(request.FILES) != 0:
            placeholder.image = request.FILES['image']

            placeholder.save()
            messages.success(request, "Placeholder added succesfully!")
            # return redirect('manage-categories')
        
        else:
            messages.success(request, "No image Found. Please upload!")

    context = {
        # 'categories': categories,
        'headers': headers,
        # 'placeholders': placeholders,
    }
    return render(request, 'add_placeholder.html', context)


def deletePlaceholder(request, pk):
    placeholder = Placeholder.objects.get(id=pk)
    if len(placeholder.image) > 0:
        os.remove(placeholder.image.path)
    placeholder.delete()
    messages.success(request, "Placeholder is deleted successfully!")
    return redirect('manage-categories')

@login_required
def manageUsers(request):
    headers = Header.objects.all()
    userprofile = UserProfile.objects.all().order_by('user_id')
    # user = User.objects.all()
    role_choices = Role.objects.all()

    status_choices = [
        ('active', 'Active'),
        ('inactive', 'Inactive')
    ]

    # role_choices = [
    #     ('admin', 'Admin'),
    #     ('employee', 'Employee'),
    #     ('customer', 'Customer')
    # ]

    paginator = Paginator(userprofile, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'headers': headers,
        'userprofile': userprofile,
        'status_choices': status_choices,
        'role_choices': role_choices,
        # 'user': user,
        'page_obj': page_obj,
    }

    return render(request, 'manage_users.html', context)



@login_required
def changeUserStatus(request, pk):
    if request.method == "POST":
        status = request.POST.get("status_dropdown")
        userprofile = UserProfile.objects.get(user_id=pk)
        userprofile.status = status
        userprofile.save()

        messages.success(request, "Status updated successfully!")
        return redirect("manage-users")
    

@login_required
def changeUserRole(request, pk):
    if request.method == "POST":
        role = request.POST.get("role_dropdown")
        userprofile = UserProfile.objects.get(user_id=pk)
        user = User.objects.get(id=pk)
        userprofile.role = role
        if role == "Admin":
            user.is_staff = "t"
            user.is_superuser = "t"
            user.save()
        elif role == "Employee":
            user.is_staff = "t"
            user.is_superuser = "f"
            user.save()
        else:
            user.is_staff = "f"
            user.save()
        userprofile.save()

        messages.success(request, f"Role of {user.username} has been updated successfully!")
        return redirect("manage-users")

def manageProductSize(request):
    headers = Header.objects.all()
    productSize = ProductSize.objects.all().order_by('id')

    paginator = Paginator(productSize, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'headers': headers,
        'productSize': productSize,
        'page_obj': page_obj,
    }

    return render(request, 'manage_product_size.html', context)

def editProductSize(request, pk):
    headers = Header.objects.all()
    productSize = ProductSize.objects.get(id=pk)

    if request.method == "POST":
        productSize.name = request.POST.get('name')
        productSize.description = request.POST.get('description')
        productSize.save()
        messages.success(request, f"{productSize.name} updated successfully!")
        return redirect('manage-product-size')

    context = {
        'headers': headers,
        'productSize': productSize,
    }

    return render(request, 'edit_product_size.html', context)

def addProductSize(request):
    headers = Header.objects.all()
    productSize = ProductSize.objects.all()

    if request.method == "POST":
        prodSize = ProductSize()
        prodSize.name = request.POST.get("name")
        prodSize.description = request.POST.get("description")
        prodSize.save()
        messages.success(request, f"{prodSize.name} successfully added!")
        return redirect('manage-product-size')

    context = {
        'headers': headers,
        'productSize': productSize,
    }

    return render(request, "add_product_size.html", context)

def deleteProductSize(request, pk):
    productSize = ProductSize.objects.get(id=pk)
    productSize.delete()
    messages.success(request, f"{productSize.name} has been deleted.")
    return redirect('manage-product-size')


def manageSizeTerm(request, pk):
    if(ProductSize.objects.filter(id=pk)):
        headers = Header.objects.all()
        sizeTerm = SizeTerm.objects.filter(productSize__id=pk).order_by('id')
        productSize = ProductSize.objects.get(id=pk)

        paginator = Paginator(sizeTerm, 10)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        
        context = {
            'headers': headers,
            'sizeTerm': sizeTerm,
            'productSize': productSize,
            'page_obj': page_obj,
        }

        return render(request, 'manage_size_term.html', context)
    else:
        messages.warning(request, "No Size Term found")
        return render(request, "manage_size_term.html")
    
def addSizeTerm(request, pk):
    headers = Header.objects.all()
    productSize = ProductSize.objects.get(id=pk)
    sizeTerm = SizeTerm.objects.all()

    if request.method == 'POST':
        sizeTerm = SizeTerm()
        sizeTerm.productSize = productSize
        sizeTerm.name = request.POST.get("name")
        sizeTerm.description = request.POST.get("description")
        sizeTerm.acronym = request.POST.get("acronym")
        sizeTerm.save()
        messages.success(request, f"{sizeTerm.name} has been added.")
        return redirect('manage-size-term', productSize.id)

    context = {
        'headers': headers,
        'productSize': productSize,
        'sizeTerm': sizeTerm,
    }

    return render(request, 'add_size_term.html', context)

def editSizeTerm(request, pk):
    headers = Header.objects.all()
    sizeTerm = SizeTerm.objects.get(id=pk)
    productSize = ProductSize.objects.get(id=sizeTerm.productSize_id)

    if request.method == "POST":
        sizeTerm.acronym = request.POST.get('acronym')
        sizeTerm.name = request.POST.get('name')
        sizeTerm.description = request.POST.get('description')
        sizeTerm.save()
        messages.success(request, f"{sizeTerm.name} has been updated.")
        return redirect('manage-size-term', productSize.id)

    context = {
        'headers': headers,
        'sizeTerm': sizeTerm,
        'productSize': productSize,
    }
    return render(request, 'edit_size_term.html', context)

def deleteSizeTerm(request, pk):
    sizeTerm = SizeTerm.objects.get(id=pk)
    productSize = ProductSize.objects.get(id=sizeTerm.productSize_id)
    sizeTerm.delete()
    messages.success(request, f"{sizeTerm.name} has been deleted.")
    return redirect('manage-size-term', productSize.id)
    
def getSizeTerm(request):
    size_id = request.GET.get('size_id')
    if not size_id:
        return JsonResponse({'terms': []})
    terms = SizeTerm.objects.filter(productSize__id=size_id).values_list("acronym","description")
    return JsonResponse({'terms': list(terms)})


def viewVouchers(request):
    headers = Header.objects.all()
    vouchers = Voucher.objects.all().order_by('-created_at')

    paginator = Paginator(vouchers, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'headers': headers,
        'vouchers': vouchers,
        'page_obj': page_obj,
    }

    return render(request, 'manage_voucher.html', context)


def addVoucher(request):
    headers = Header.objects.all()
    vouchers = Voucher.objects.all()

    if request.method == "POST":
        vouchers = Voucher()
        vouchers.code = request.POST.get("code")
        vouchers.amount = request.POST.get("amount")
        vouchers.expiry_date = request.POST.get("expiry_date")
        vouchers.save()
        messages.success(request, f"{vouchers.code} successfully added!")
        return redirect('view-vouchers')

    context = {
        'headers': headers,
        'vouchers': vouchers,
    }

    return render(request, "add_voucher.html", context)


def editVoucher(request, pk):
    headers = Header.objects.all()
    vouchers = Voucher.objects.get(id=pk)

    status_choices = [
        ('active', 'Active'),
        ('inactive', 'Inactive')
    ]


    if request.method == "POST":
        vouchers.code = request.POST.get('code')
        vouchers.amount = Decimal(request.POST.get('amount').replace(',', ''))
        vouchers.status = request.POST.get('status_dropdown')
        vouchers.expiry_date = request.POST.get('expiry_date')
        vouchers.save()
        messages.success(request, f"{vouchers.code} updated successfully!")
        return redirect('view-vouchers')

    context = {
        'headers': headers,
        'status_choices': status_choices,
        'vouchers': vouchers,
    }

    return render(request, 'edit_voucher.html', context)


def deleteVoucher(request, pk):
    voucher = Voucher.objects.get(id=pk)
    voucher.delete()
    messages.success(request, f"{voucher.code} has been deleted.")
    return redirect('view-vouchers')


def manageRoles(request):
    headers = Header.objects.all()
    roles = Role.objects.all().order_by('id')

    paginator = Paginator(roles, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'headers': headers,
        'roles': roles,
        'page_obj': page_obj,
    }

    return render(request, 'manage_roles.html', context)

def editRoles(request, pk):
    headers = Header.objects.all()
    roles = Role.objects.get(id=pk)

    if request.method == "POST":
        roles.name = request.POST.get("name")
        roles.description = request.POST.get("description")
        if Role.objects.filter(name=roles.name).exists():
            messages.warning(request, "This role already exist!")
            return redirect('edit-roles', roles.id)
        else:
            roles.save()
            messages.success(request, "Role updated successfully!")
            return redirect('manage-roles')

    context = {
        'headers': headers,
        'roles': roles,
    }

    return render(request, 'edit_roles.html', context)

def addRoles(request):
    headers = Header.objects.all()
    roles = Role.objects.all()

    if request.method == "POST":
        role = Role()
        role.name = request.POST.get("name")
        role.description = request.POST.get("description")
        if Role.objects.filter(name=role.name).exists():
            messages.warning(request, "This role already exist!")
            return redirect('add-roles')
        else:
            role.save()
            messages.success(request, "New role has been added!")
            return redirect('manage-roles')

    context = {
        'headers': headers,
        'roles': roles,
    }

    return render(request, 'add_roles.html', context)

def deleteRoles(request, pk):
    roles = Role.objects.get(id=pk)
    roles.delete()
    messages.success(request, f"{roles.name} has been deleted!")
    return redirect('manage-roles')


def manageCart(request):
    headers = Header.objects.all()
    carts = Cart.objects.filter(status='cart').order_by('-id')

    paginator = Paginator(carts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'headers': headers,
        'carts': carts,
        'page_obj': page_obj,
    }
    return render(request, 'manage_cart.html', context)

def manageWishlists(request):
    headers = Header.objects.all()
    wishlists = Wishlist.objects.all().order_by('-id')

    paginator = Paginator(wishlists, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'headers': headers,
        'wishlists': wishlists,
        'page_obj': page_obj,
    }
    return render(request, 'manage_wishlists.html', context)

def manageOrders(request):
    headers = Header.objects.all()
    

    #-------------- used in search bar
    keyword = request.GET.get('q', '').strip()
    carts = Cart.objects.filter(Q(status='ordered') | 
                                Q(status='To pay') |
                                Q(status='To ship')).order_by('-order_id', 'status', 'user')
    if keyword:
        carts = carts.filter(
            Q(size__icontains=keyword) |
            Q(item__itemName__icontains=keyword) 
        )
    #Group cart records by order_id
    grouped_orders_search = []

    group_key = lambda x: (x.order_id, x.status, x.user)

    for (order_id, status, user), items in groupby(
        carts,
        key=group_key,
    ):
        grouped_orders_search.append({
            'order_id': order_id,
            'items': list(items),
            'status': status,
            'user': user,
        })

    
    paginator2 = Paginator(grouped_orders_search, 5)
    page_number2 = request.GET.get('page')
    page_obj_search = paginator2.get_page(page_number2)

    orders = Order.objects.all().order_by('-id')
    for order in orders:
        order.cart_status = Cart.objects.filter(
            order_id=order.id
        ).values_list('status', flat=True).first()

    paginator = Paginator(orders, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'headers': headers,
        'keyword': keyword,
        'page_obj': page_obj,
        'page_obj_search': page_obj_search,
        'orders': orders,
    }
    return render(request, 'manage_orders.html', context)

def deleteOrders(request, pk):
    try:
        with transaction.atomic():
            Order.objects.filter(id=pk).delete()
            Cart.objects.filter(order_id=pk).delete()

            messages.success(request, f'Order Number {pk} has been deleted!')
            return redirect('manage-orders')
    except Exception as e:
            messages.warning(request, f'An error occurred, transaction rolled back: {e}')
            return redirect('manage-orders')


def showOrders(request, pk):
    headers = Header.objects.all()
    
    latest_order = Order.objects.get(id=pk)
    cart_items = Cart.objects.filter(order_id=latest_order.id)
    # voucher = Voucher.objects.all()
    applied_codes = request.session.get('applied_vouchers', [])
    active_vouchers = Voucher.objects.filter(code__in=applied_codes, status='active')
    voucher_total_discount = sum(v.amount for v in active_vouchers)
    shippingFee = Decimal('50.00')

    order_value = sum(cart.original_price() for cart in cart_items)
    discount = sum(cart.discount_price()  for cart in cart_items)
    total = sum(cart.total_price()  for cart in cart_items) - voucher_total_discount + shippingFee

    context = {
        'headers': headers,
        # 'userprofile': userprofile,
        'latest_order': latest_order,
        'cart_items': cart_items,
        'order_value': order_value,
        'discount': discount,
        'total': total,
        'shippingFee': shippingFee,
    }
    return render(request, 'show_orders.html', context)

def manageInventory(request):
    headers = Header.objects.all()
    product = Product.objects.all().order_by('id')

    ordered_qty = (
        Cart.objects
        .filter(
            item=OuterRef('pk'),
            size=OuterRef('term_acronym'),
            order__isnull=False,
        )
        .values('item')
        .annotate(total=Sum('quantity'))
        .values('total')
    )

    supply_qty = (
        Supply.objects
        .filter(
            sizeTerm_id=OuterRef('sizeterm_pk'),
            product_id=OuterRef('product_id'),
            sizeTerm__isnull=False,
        )
        .values('sizeTerm_id')
        .annotate(total=Sum('quantity'))
        .values('total')
    )

    supply_status = (
        Supply.objects
        .filter(
            sizeTerm_id=OuterRef('sizeterm_pk'),
            product_id=OuterRef('product_id'),
            sizeTerm__isnull=False,
        )
        .values('status')[:1]
    )

    supply_location = (
        Supply.objects
        .filter(
            sizeTerm_id=OuterRef('sizeterm_pk'),
            product_id=OuterRef('product_id'),
            sizeTerm__isnull=False,
        )
        .order_by()
        .values('product_id', 'sizeTerm_id')
        .annotate(
            locations=StringAgg(
                'location',
                delimiter=' || ',
                distinct=True
            )
        )
        .values('locations')[:1]
    )
    
    item = (
        Item.objects
        .select_related('size', 'product', 'category')
        .annotate(
            sizeterm_pk=F('size__sizeterm__id'),
            term_acronym=F('size__sizeterm__acronym'), 
        )
        .annotate(ordered=Coalesce(Subquery(ordered_qty), Value(0)))
        .annotate(supplied=Coalesce(Subquery(supply_qty), Value(0)))
        .annotate(supplystatus=Coalesce(Subquery(supply_status), Value("Out of Stock")))
        .annotate(supplylocation=Coalesce(
            Subquery(supply_location, output_field=TextField()), 
            Value("N/A", output_field=TextField()),
            output_field=TextField()
            )
        )
        .order_by('id', 'sizeterm_pk')
    )

    paginator = Paginator(item, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'headers': headers,
        'item': item,
        'product': product,
        'page_obj': page_obj,
    }

    return render(request, 'manage_inventory.html', context)


def manageSupplies(request):
    headers = Header.objects.all()
    courier_choices = CourierService.objects.all()
    inspector_choices = UserProfile.objects.filter(role='Inspector')

    supplies = (
        Supply.objects
        .select_related('sizeTerm')
        .annotate(
            sizeterm_pk=F('sizeTerm__id'),
            term_acronym=F('sizeTerm__acronym'),
        )
    ).order_by('-created_at')

    paginator = Paginator(supplies, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'headers': headers,
        'supplies': supplies,
        'page_obj': page_obj,
        'courier_choices': courier_choices,
        'inspector_choices': inspector_choices,
    }

    return render(request, 'manage_supplies.html', context)

@login_required
def changeCourierService(request, pk):
    if request.method == "POST":
        courier = request.POST.get("courier_dropdown")
        supply = Supply.objects.get(id=pk)
        supply.courier = courier
        supply.save()

        messages.success(request, "Courier has been updated successfully!")
        return redirect("manage-supplies")


def addSupplies(request):
    headers = Header.objects.all()
    categories = Category.objects.all()
    courier_choices = CourierService.objects.all()
    inspector_choices = UserProfile.objects.filter(role='Inspector')

    if request.method == "POST":
        print(request.POST)
        user = get_object_or_404(User, id=request.user.id)
        category_id = request.POST.get("category_id")
        product_id = request.POST.get("product_id")
        item_id = request.POST.get("item_id")
        sizeTerm_id = request.POST.get("sizeTerm_id")
        location = request.POST.get("location", "").strip()
        quantity = int(request.POST.get('quantity',1))
        courier = request.POST.get("courier_dropdown")
        delivered_via = request.POST.get("delivered_via")
        delivered_by = request.POST.get("delivered_by")
        remarks = request.POST.get("remarks")
        inspected_by = request.POST.get("inspector_dropdown")

        errors = []
        if not category_id:
            errors.append("Please select a category.")
        if not product_id:
            errors.append("Please select a product.")
        if not item_id:
            errors.append("Please select a item.")
        if not sizeTerm_id:
            errors.append("Please select a size.")
        if not location:
            errors.append("Location is required.")
        if not courier:
            errors.append("Courier is required.")
        if not delivered_via:
            errors.append("Delivered via is required")
        if not delivered_by:
            errors.append("Delivered by is required")
        if not remarks:
            errors.append("Remarks is required.")
        if not inspected_by:
            errors.append("Inspector is required.")

        # Server-side check of the whole chain: item -> product -> category
        if category_id and product_id and item_id and not Item.objects.filter(
            id=item_id,
            product_id=product_id,
            product__category_id=category_id,
        ).exists():
            errors.append("Selected item/product/category do not match.")
        item = Item.objects.filter(id=item_id).first()
        if item and sizeTerm_id and not SizeTerm.objects.filter(
            id=sizeTerm_id, productSize_id=item.size_id
        ).exists():
            errors.append("Selected size does not match the item.")

        if errors:
            for e in errors:
                messages.error(request, e)
            return render(request, "add_supplies.html", {
                "categories": categories,
                "products": Product.objects.filter(category_id=category_id) if category_id else Product.objects.none(),
                "items": Item.objects.filter(product_id=product_id) if product_id else Item.objects.none(),
                "sizes": SizeTerm.objects.filter(productSize_id=item.size_id) if item_id else SizeTerm.objects.none(),
                "selected_category": category_id,
                "selected_product": product_id,
                "selected_item": item_id,
                "selected_size": sizeTerm_id,
                "location": location,
                "courier": courier,
                "delivered_via": delivered_via,
                "delivered_by": delivered_by,
                "remarks": remarks,
                "inspected_by": inspected_by,
            })


        Supply.objects.create(
            user=user,
            category_id=category_id,
            product_id=product_id,
            item_id=item_id,
            sizeTerm_id=sizeTerm_id,
            quantity=quantity,
            location=location,
            courier=courier,
            delivered_via=delivered_via,
            delivered_by=delivered_by,
            remarks=remarks,
            inspected_by=inspected_by,
        )
        messages.success(request, "Saved successfully.")
        return redirect("manage-supplies")

    context = {
        'headers': headers,
        'categories': categories,
        'products': Product.objects.none(),
        'items': Item.objects.none(),
        'sizes': SizeTerm.objects.none(),
        'courier_choices': courier_choices,
        'inspector_choices': inspector_choices
    }

    return render(request, 'add_supplies.html', context)

def get_products(request):
    category_id = request.GET.get("category_id")
    products = Product.objects.filter(category_id=category_id).values("id", "name")
    return JsonResponse(list(products), safe=False)

def get_items(request):
    product_id = request.GET.get("product_id")
    items = Item.objects.filter(product_id=product_id).values("id", name=F("itemName"))
    return JsonResponse(list(items), safe=False)

def get_size(request):
    item_id = request.GET.get("item_id")
    
    if not item_id:
        return JsonResponse([], safe=False)

    item = Item.objects.filter(id=item_id).first()

    if not item:
        return JsonResponse([], safe=False)

    sizes = SizeTerm.objects.filter(
        productSize_id=item.size_id
    ).values(
        "id", 
        "acronym"
    )

    # Convert acronym into the "name" property expected by JavaScript
    size_data = [
        {
            "id": size["id"],
            "name": size["acronym"]
        }
        for size in sizes
    ]
    
    return JsonResponse(size_data, safe=False)

def viewCourierService(request):
    headers = Header.objects.all()
    couriers = CourierService.objects.all().order_by('-created_at')

    paginator = Paginator(couriers, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'headers': headers,
        'couriers': couriers,
        'page_obj': page_obj,
    }

    return render(request, 'manage_courierservice.html', context)


def editSupplies(request, pk):
    supply = Supply.objects.get(id=pk)
    if request.method == 'POST':
        supply.quantity = request.POST.get("quantity")
        supply.location = request.POST.get("location")
        supply.courier = request.POST.get("courier_dropdown")
        supply.delivered_via = request.POST.get("delivered_via")
        supply.delivered_by = request.POST.get("delivered_by")
        supply.remarks = request.POST.get("remarks")
        supply.inspected_by = request.POST.get("inspector_dropdown")
        supply.save()
        messages.success(request, f"{supply.item.itemName} has been updated.")

    return redirect('manage-supplies')

def deleteSupplies(request, pk):
    supply = Supply.objects.get(id=pk)
    supply.delete()
    messages.success(request, f"{supply.item.itemName} has been deleted!")
    return redirect('manage-supplies')

def addCourierService(request):
    headers = Header.objects.all()
    couriers = CourierService.objects.all()

    if request.method == "POST":
        couriers = CourierService()
        couriers.name = request.POST.get("name")
        couriers.description = request.POST.get("description")
        couriers.save()
        messages.success(request, f"{couriers.name} successfully added!")
        return redirect("view-courierservice")
    
    context = {
        'headers': headers,
        'couriers': couriers
    }

    return render(request, 'add_courierservice.html', context)


def editCourierService(request, pk):
    headers = Header.objects.all()
    couriers = CourierService.objects.get(id=pk)

    status_choices = [
        ('active', 'Active'),
        ('inactive', 'Inactive')
    ]

    if request.method == "POST":
        couriers.name = request.POST.get('name')
        couriers.description = request.POST.get('description')
        couriers.status = request.POST.get('status_dropdown')
        couriers.save()
        messages.success(request, f"{couriers.name} updated successfully!")
        return redirect('view-courierservice')

    context = {
        'headers': headers,
        'status_choices': status_choices,
        'couriers': couriers,
    }

    return render(request, 'edit_courierservice.html', context)


def deleteCourierService(request, pk):
    courier = CourierService.objects.get(id=pk)
    courier.delete()
    messages.success(request, f"{courier.name} has been deleted!")
    return redirect('view-courierservice')


def managePackage(request):
    headers = Header.objects.all()
    packages = Package.objects.all().order_by('-created_at')

    paginator = Paginator(packages, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'headers': headers,
        'packages': packages,
        'page_obj': page_obj,
    } 

    return render(request, 'manage_package.html', context)

def full_address(order):
    parts = [order.address, order.district, order.city, order.province, order.postalcode]
    return ', '.join(str(p) for p in parts if p)

@login_required
def addPackage(request):
    # save button
    if request.method == "POST":
            order_id = request.POST.get("order_id", "")
            order = get_object_or_404(Order, id=order_id if order_id.isdecimal() else None)
            carts = Cart.objects.filter(order_id=order.id).select_related('item')
            IMAGE_FIELDS = ['label_image', 'left_image', 'right_image', 'top_image', 'back_image']

            images = {name: request.FILES[name] for name in IMAGE_FIELDS if name in request.FILES}
            try:
                for f in images.values():
                    ImageField().clean(f) # rejects non-image files
            except ValidationError as e:
                messages.error(request, ' '.join(e.messages))
                return redirect('add-package')

            with transaction.atomic(): #save all rows, or more
                package = Package.objects.create(
                    user = request.user,
                    order_id = order.id,
                    firstName = order.firstName,
                    lastName = order.lastName,
                    address = full_address(order),
                    phone = order.phone,
                    email = order.email,
                    payment_method = order.payment_method,
                    value = order.value,
                    discount = order.discount,
                    shippingFee = order.shippingFee,
                    total = order.total,
                    remarks=request.POST.get('remarks', '')[:200],
                    **images,
                )
    
                PackageItem.objects.bulk_create([
                    PackageItem(
                        package=package,
                        itemName=c.item.itemName,
                        size=c.size,
                        quantity=c.quantity,
                    )
                    for c in carts
                ])

                for c in carts:
                    supplies = Supply.objects.filter(item_id=c.item_id, sizeTerm__acronym=c.size)
                    c.status = "To receive"
                    for s in supplies:
                        s.quantity = s.quantity - c.quantity
                        if s.quantity == 0:
                            s.location = ""
                        s.save()
                    c.save()   
            # return redirect('add-package')
    
            messages.success(request, "New Pacakage has been added")
            return redirect('manage-package')


    # order picked from the dropdown: return JSON
    order_id = request.GET.get('order_id')

    # Request from the dropdown: return the order's details as JSON
    if order_id:
        order = Order.objects.filter(id=order_id).first() if order_id.isdecimal() else None
        # supply = Supply.objects.filter(item_id=cart.item_id)

        if not order:
            return JsonResponse({'error': 'Order not found'}, status=404)

        carts = Cart.objects.filter(order_id=order.id).select_related('item')

        items = []
        for c in carts:
            supplies = Supply.objects.filter(item_id=c.item_id, sizeTerm__acronym=c.size)

            items.append({
                'itemName': c.item.itemName,
                'image': c.item.image.url if c.item.image else '',
                'size': c.size,
                'quantity': c.quantity,
                'status': c.status,
                'supplyQuantity': '\n'.join(str(s.quantity) for s in supplies),
                'location': '\n'.join(str(s.location) for s in supplies),
            })

        return JsonResponse({
            'firstName': order.firstName,
            'lastName': order.lastName,
            'address': full_address(order),
            'phone': order.phone,
            'email': order.email,
            'payment_method': order.payment_method,
            'created_at': timezone.localtime(order.created_at).strftime('%Y-%m-%d %H:%M'),
            'value': order.value,
            'discount': order.discount,
            'shippingFee': order.shippingFee,
            'total': order.total,
            'items': items,
        })

    # Normal page load: show the form
    return render(request, 'add_package.html', {
        'headers': Header.objects.all(),
        'orders': Order.objects.all(),
    })


def deletePackage(request, pk):
    package = Package.objects.get(id=pk)
    package.delete()
    messages.success(request, f'{package.id} has been deleted!')
    return redirect('manage-package')