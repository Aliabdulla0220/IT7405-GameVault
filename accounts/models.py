from django.db import models
from django_mongodb_backend.fields import ArrayField


class Account(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    games = ArrayField(models.CharField(max_length=80), default=list)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    is_sold = models.BooleanField(default=False)
    buyer_email = models.EmailField(blank=True, default="")
    purchased_at = models.DateTimeField(null=True, blank=True)
    listed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.email})"
