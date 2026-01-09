from django.db import models

class MenuCategory(models.Model):
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=10, default='🍽️')  # Emoji icon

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
