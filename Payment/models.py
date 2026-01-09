from django.db import models
from Orders.models import Order  # this is fine

class Payment(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, default="Pending")

    def __str__(self):
        return f"Payment {self.order.id} - {self.amount}"
