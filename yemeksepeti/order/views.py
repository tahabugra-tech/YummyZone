from django.shortcuts import render, redirect, get_object_or_404
from .models import Order, Restaurant, restaurantMenu, OrderItem
from .models import RestaurantRating
#-------------------------
import openai
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json


#Kullanıcıdan gelen request'leri alır.
def dashboard(request):
    # arama
    search = request.GET.get("search")
    if search:
        all_restaurants = Restaurant.objects.filter(
            restaurant_name__icontains=search
        )
    else:
        all_restaurants = Restaurant.objects.all()

    # kategori filtresi
    selected_category = request.GET.get("category")
    if selected_category:
        all_restaurants = all_restaurants.filter(restaurant_category=selected_category)

    # sipariş oluşturma
    if request.method == "POST" and "order_submit" in request.POST:
        name = request.POST.get("name")
        address = request.POST.get("address")
        meal = request.POST.get("meal")
        size = request.POST.get("size")
        drink = request.POST.get("drink")
        price = request.POST.get("price")

        order = Order(
            name=name,
            address=address,
            meal=meal,
            size=size,
            drink=drink,
            price=price
        )
        order.save()
        return redirect("dashboard")

    return render(request, "order/dashboard.html", {
        "restaurants": all_restaurants,
        "selected_category": selected_category,
        "search": search,
    })


#GET, SAYFA AÇILAN HER NORMAL REQUEST BİR GET'TİR.
# /dashboard?search=pizza&category=fastfood GİBİ BİR URL GÖRÜNTÜLENMEK İSTEDİĞİNDE GET KULLANILIR.

#post, veri göndermek, yeni bir record oluşturmak
# if request.method == "POST" and "order_submit" in request.POST:
#üstteki ifadede sipariş formu gönderildiğinde POST gelir ve order_submit'e basılırsa sipariş kaydedilir.

#sayfa yenilendiğinde aynı form tekrar gönderileceğinden aynı siparişin iki kez gönderilir. (POST tekrar eder.)
#redirect kullanımı bunu engeller.

def restaurant_menu(request, restaurant_id):
    restaurant = get_object_or_404(Restaurant, id=restaurant_id)

    selected_category = request.GET.get("category")

    if selected_category:
        menu_items = restaurantMenu.objects.filter(restaurant=restaurant, category=selected_category)
    else:
        menu_items = restaurantMenu.objects.filter(restaurant=restaurant)

    categories = restaurantMenu.objects.filter(restaurant=restaurant).values_list("category", flat=True).distinct()

    return render(request, 'order/menu.html', {
        'restaurant': restaurant,
        'menu_items': menu_items,
        'categories': categories,
        'selected_category': selected_category,
    })


def order_view(request, item_id):
    meal_item = get_object_or_404(restaurantMenu, id=item_id)

    if request.method == 'POST':
        name = request.POST.get('name')
        address = request.POST.get('address')
        size = request.POST.get('size')
        drink = request.POST.get('drink')
        price = meal_item.price

        order = Order.objects.create(
            name=name,
            address=address,
            meal=meal_item,
            size=size,
            drink=drink,
            price=price
        )

        return render(request, 'order/order_summary.html', {'order': order})

    return render(request, 'order/sepet.html', {
        'meal': meal_item,
        'price': meal_item.price,
        'info_message': "Lütfen sipariş bilgilerinizi doldurun."
    })


def add_to_cart(request, item_id):
    meal_item = get_object_or_404(restaurantMenu, id=item_id)

    # sepeti al
    cart = request.session.get('cart', [])

    # eğer sepette ürün varsa ve farklı restorandan ürün seçildiyse → sepeti sıfırla
    if cart and cart[0]['restaurant_id'] != meal_item.restaurant.id:
        cart = []

    # ürün zaten varsa → quantity artır
    for item in cart:
        if item['id'] == meal_item.id:
            item['quantity'] += 1
            request.session['cart'] = cart
            request.session['total_price'] = sum(i['price'] * i['quantity'] for i in cart)
            return redirect(request.META.get('HTTP_REFERER', '/'))

    # ürün ilk kez sepete ekleniyorsa
    cart.append({
        'id': meal_item.id,
        'name': meal_item.food_name,
        'price': float(meal_item.price),
        'quantity': 1,
        'restaurant_id': meal_item.restaurant.id
    })

    # update
    request.session['cart'] = cart
    request.session['total_price'] = sum(i['price'] * i['quantity'] for i in cart)

    return redirect(request.META.get('HTTP_REFERER', '/'))

# sepet görüntüleme, kaldırma, ödeme
def view_cart(request, restaurant_id=None):
    cart = request.session.get('cart', [])

    if request.method == 'POST':
        # tek ürünü bir tane kaldırma
        if 'remove_item' in request.POST:
            remove_id = int(request.POST['remove_item'])

            for item in cart:
                if item['id'] == remove_id:
                    item['quantity'] -= 1
                    if item['quantity'] == 0:
                        cart.remove(item)
                    break

            request.session['cart'] = cart
            request.session['total_price'] = sum(i['price'] * i['quantity'] for i in cart)

        # siparişi tamamla
        elif 'name' in request.POST and 'address' in request.POST:
            name = request.POST['name']
            address = request.POST['address']

            total_price = sum(i['price'] * i['quantity'] for i in cart)
            order = Order.objects.create(
                name=name,
                address=address,
                total_price=total_price
            )

            for item in cart:
                meal_item = get_object_or_404(restaurantMenu, id=item['id'])
                OrderItem.objects.create(
                    order=order,
                    meal=meal_item,
                    price=item['price'],
                    quantity=item['quantity']
                )

            request.session['cart'] = []
            request.session['total_price'] = 0

            return redirect('order_summary', order_id=order.id)

    total_price = sum(i['price'] * i['quantity'] for i in cart)

    # ADRES OTOMATİK DOLUM
    address = ""
    if request.user.is_authenticated:
        try:
            address = request.user.userprofile.address
        except:
            address = ""

    return render(request, 'order/sepet.html', {
        'cart': cart,
        'total_price': total_price,
        'restaurant_id': restaurant_id,
        'address': address,   # TEMPLATE'E GÖNDERİLİYOR
    })

def checkout(request, restaurant_id):
    cart = request.session.get('cart', [])
    total_price = sum(i['price'] * i['quantity'] for i in cart)

    if request.method == 'POST':
        name = request.POST.get('name')
        address = request.POST.get('address')

        restaurant = get_object_or_404(Restaurant, id=restaurant_id)

        order = Order.objects.create(
            name=name,
            address=address,
            total_price=total_price
        )

        for item in cart:
            meal_item = get_object_or_404(restaurantMenu, id=item['id'])
            OrderItem.objects.create(
                order=order,
                meal=meal_item,
                price=item['price'],
                quantity=item['quantity']
            )

        request.session['cart'] = []
        request.session['total_price'] = 0

        return redirect('order_summary', order_id=order.id)

    # ADRES OTOMATİK DOLUM
    address = ""
    if request.user.is_authenticated:
        try:
            address = request.user.userprofile.address
        except:
            address = ""

    return render(request, 'order/sepet.html', {
        'cart': cart,
        'total_price': total_price,
        'restaurant_id': restaurant_id,
        'address': address,   # TEMPLATE'E GÖNDERİLİYOR
    })



def order_summary(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'order/order_summary.html', {'order': order})


#uygulamadan çıkınca sepet temizlenmesi
@csrf_exempt
def clear_cart(request):
    request.session['cart'] = []
    request.session['total_price'] = 0
    return HttpResponse("Sepet temizlendi")


def rate_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    if request.method == "POST":
        score = int(request.POST.get("score"))

        # Siparişteki ilk üründen restoranı al
        first_item = order.orderitem_set.first()

        if first_item:
            restaurant = first_item.meal.restaurant

            RestaurantRating.objects.create(
                restaurant=restaurant,
                score=score
            )

            restaurant.update_rating()

    return redirect("dashboard")
