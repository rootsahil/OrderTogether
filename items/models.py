import uuid

from django.db import models

# Create your models here.
class Item(models.Model):
    id = models.UUIDField(primary_key = True, default = uuid.uuid4, editable = False)
    item_name = models.CharField(max_length=255)
    supermarket = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2)


