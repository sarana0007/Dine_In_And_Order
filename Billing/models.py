from django.db import models
from Orders.models import Order

class BillSplit(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE)
    number_of_people = models.IntegerField()
    
    def __str__(self):
        return f"Bill Split for Order #{self.order.id} - {self.number_of_people} people"

class BillSplitParticipant(models.Model):
    """Stores participant information for bill splitting"""
    bill_split = models.ForeignKey(BillSplit, on_delete=models.CASCADE, related_name='participants')
    name = models.CharField(max_length=100)
    email = models.EmailField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    notified = models.BooleanField(default=False)
    notified_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.name} ({self.email}) - Rs. {self.amount}"