from django.db import models
from django.contrib.auth.models import User

class Chef(models.Model):
    """Chef/Kitchen staff user profile"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='chef_profile')
    employee_id = models.CharField(max_length=50, unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} (Chef)"

    class Meta:
        verbose_name = "Chef"
        verbose_name_plural = "Chefs"
