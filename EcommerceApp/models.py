from django.db import models

class Product(models.Model):
    name = models.CharField(max_length=255,null=True)
    price = models.FloatField()
    image = models.ImageField(upload_to="products/", null=True, blank=True,)

class User(models.Model):
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=200)

class CartItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey('Product', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def total_price(self):
        return self.product.price * self.quantity


class PurchaseHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey('Product', on_delete=models.CASCADE, null=True, blank=True)
    quantity = models.PositiveIntegerField(default=0)
    total_price = models.FloatField()
    description = models.TextField(null=True, blank=True)   # ⭐ Add this
    date = models.DateTimeField(auto_now_add=True)
