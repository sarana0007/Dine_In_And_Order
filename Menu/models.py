from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

class MenuCategory(models.Model):
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=10, default='🍽️')

    def __str__(self):
        return self.name

class MenuItem(models.Model):
    VARIETY_CHOICES = [
        ('veg', 'Vegetarian'),
        ('chicken', 'Chicken'),
        ('cheese', 'Cheese'),
        ('beef', 'Beef'),
        ('seafood', 'Seafood'),
        ('vegan', 'Vegan'),
        ('coke', 'Coke'),
        ('fanta', 'Fanta'),
        ('sprite', 'Sprite'),
        ('cold_coffee', 'Cold Coffee'),
    ]

    category = models.ForeignKey(MenuCategory, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=7, decimal_places=2)
    image = models.ImageField(upload_to='menu_items/', blank=True, null=True)
    variety = models.CharField(max_length=20, choices=VARIETY_CHOICES, default='veg')
    is_featured = models.BooleanField(default=False)

    def __str__(self):
        return self.name

    def avg_rating(self):
        reviews = self.reviews.all()
        if not reviews:
            return 0
        return round(sum(r.rating for r in reviews) / len(reviews), 1)

    def review_count(self):
        return self.reviews.count()


class Review(models.Model):
    item      = models.ForeignKey(MenuItem, on_delete=models.CASCADE, related_name='reviews')
    user      = models.ForeignKey(User, on_delete=models.CASCADE)
    rating    = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment   = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('item', 'user')  # one review per user per item
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} → {self.item.name} ({self.rating}★)"
