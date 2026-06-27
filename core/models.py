from django.db import models
from django.contrib.auth.models import User

class Product(models.Model):

    name = models.CharField(max_length=225)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2) 
    image = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.name
    
class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    checkout_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00) 
    products = models.ManyToManyField(Product)

    def __str__(self):
        return self.user.get_full_name()

class Payment(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    payment_id = models.CharField(max_length=100)
    products = models.ManyToManyField(Product)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00) 
    timestamp = models.DateTimeField(auto_now_add=True)
