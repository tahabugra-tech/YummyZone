from django.db import models
from django.db.models import Avg

class Order(models.Model):
    name = models.CharField(max_length=100)
    address = models.TextField()
    items = models.ManyToManyField('restaurantMenu', through='OrderItem')  # Çoklu yemek/icecek
    created_at = models.DateTimeField(auto_now_add=True)
    total_price = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.name} - {self.total_price} TL"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    meal = models.ForeignKey('restaurantMenu', on_delete=models.CASCADE)
    size = models.CharField(max_length=50, blank=True)
    drink = models.CharField(max_length=50, blank=True)
    price = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.meal.food_name} ({self.quantity})"

""" 
f"{self.}" ifadesinde parantezler içine yazılan değişkenlerin string ifadeye dönüşmesini sağlar.
Örneğin f"{self.name} ifadesi modeldeki name değerini alır ve stringe çevirir.

__str__(self) ifadesi sınıftaki nesnenin ekrana nasıl yazdırılacağını tanımlayan
özel bir metot başlığıdır. Eğer bu ifade olmazsa python nesneyi string ifade yerine bellek adresi şeklinde gösterir.

"""

#################################################################################

class Restaurant(models.Model):
    restaurant_name = models.CharField(max_length=100)

    #  Ortalama puan (1–5 arası, örn: 4.3)
    restaurant_point = models.DecimalField(
        max_digits=2,
        decimal_places=1,
        default=5.0
    )

    restaurant_address = models.TextField()
    restaurant_background = models.ImageField(upload_to='restaurant_background/')
    restaurant_category = models.CharField(max_length=100)
    logo = models.ImageField(upload_to='order/img/', null=True, blank=True)

    def __str__(self):
        return f"{self.restaurant_name} ({self.restaurant_address})"

    # ⭐ PUAN ORTALAMASINI GÜNCELLE
    def update_rating(self):
        avg = self.restaurantrating_set.aggregate(
            Avg("score")
        )["score__avg"]

        if avg is not None:
            self.restaurant_point = round(avg, 1)
            self.save()

class restaurantMenu(models.Model):
    restaurant = models.ForeignKey('Restaurant', on_delete=models.CASCADE)
    food_name=models.CharField(max_length=100)
    category=models.CharField(max_length=100)
    ingredients=models.TextField()
    price=models.DecimalField(max_digits=5,decimal_places=1)
    logo=models.ImageField(upload_to='order/img/', null=True, blank=True)

    def __str__(self):
        return f"{self.food_name} - {self.ingredients} ({self.logo})"

class RestaurantRating(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE)
    score = models.IntegerField()

    def __str__(self):
        return f"{self.restaurant.restaurant_name} - {self.score}"
