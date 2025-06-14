from django.test import TestCase
from django.contrib.auth import get_user_model
from kitchens.models import Kitchen
from .models import Order

User = get_user_model()

class OrderModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        self.kitchen = Kitchen.objects.create(name="Test Kitchen", admin=self.user)

    def test_order_creation(self):
        """Ensure an order can be created successfully."""
        order = Order.objects.create(kitchen=self.kitchen)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(order.kitchen, self.kitchen)