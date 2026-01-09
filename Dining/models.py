from django.db import models

class Table(models.Model):
    number = models.IntegerField()
    seats = models.IntegerField()

    def __str__(self):
        return f"Table {self.number}"

class QRCode(models.Model):
    code = models.CharField(max_length=100)
    table = models.ForeignKey(Table, on_delete=models.CASCADE)

    def __str__(self):
        return f"QR {self.code} for Table {self.table.number}"
