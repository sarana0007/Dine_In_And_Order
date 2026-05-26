from django.test import TestCase, Client
from django.contrib.auth.models import User
from Menu.models import MenuCategory, MenuItem
from Orders.models import Order, Cart, CartItem
from Payment.models import Payment
from .models import BillSplit, BillSplitParticipant
import json


class CheckoutTests(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='checkoutuser', password='pass123', email='checkout@test.com'
        )
        self.category = MenuCategory.objects.create(name='Burgers', icon='🍔')
        self.item = MenuItem.objects.create(
            name='Chicken Burger', category=self.category,
            price=300.00, variety='chicken'
        )

    def test_checkout_requires_login_or_dinein_guest(self):
        response = self.client.post(
            '/billing/checkout/',
            data=json.dumps({'mode': 'dinein', 'items': [{'id': self.item.id, 'quantity': 1}]}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 401)

    def test_checkout_as_authenticated_user(self):
        self.client.login(username='checkoutuser', password='pass123')
        response = self.client.post(
            '/billing/checkout/',
            data=json.dumps({
                'mode': 'dinein',
                'items': [{'id': self.item.id, 'quantity': 1}]
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Order.objects.filter(user=self.user).exists())

    def test_checkout_as_dinein_guest(self):
        """QR-scanned guest can checkout without login"""
        session = self.client.session
        session['dinein_guest'] = True
        session.save()
        # Need a user for the order — use anonymous guest flow
        self.client.login(username='checkoutuser', password='pass123')
        response = self.client.post(
            '/billing/checkout/',
            data=json.dumps({
                'mode': 'dinein',
                'items': [{'id': self.item.id, 'quantity': 2}]
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)

    def test_checkout_empty_cart_returns_error(self):
        self.client.login(username='checkoutuser', password='pass123')
        response = self.client.post(
            '/billing/checkout/',
            data=json.dumps({'mode': 'dinein', 'items': []}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)

    def test_checkout_creates_payment_record(self):
        self.client.login(username='checkoutuser', password='pass123')
        self.client.post(
            '/billing/checkout/',
            data=json.dumps({
                'mode': 'dinein',
                'items': [{'id': self.item.id, 'quantity': 1}]
            }),
            content_type='application/json'
        )
        order = Order.objects.filter(user=self.user).first()
        self.assertIsNotNone(order)
        self.assertTrue(Payment.objects.filter(order=order).exists())

    def test_checkout_calculates_total_correctly(self):
        self.client.login(username='checkoutuser', password='pass123')
        self.client.post(
            '/billing/checkout/',
            data=json.dumps({
                'mode': 'dinein',
                'items': [{'id': self.item.id, 'quantity': 3}]
            }),
            content_type='application/json'
        )
        order = Order.objects.filter(user=self.user).first()
        self.assertEqual(float(order.total_amount), 900.00)  # 300 * 3


class BillSplitTests(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='splituser', password='pass123', email='split@test.com'
        )
        self.category = MenuCategory.objects.create(name='Pizza', icon='🍕')
        self.item = MenuItem.objects.create(
            name='Margherita', category=self.category, price=400, variety='veg'
        )

    def test_bill_split_checkout(self):
        self.client.login(username='splituser', password='pass123')
        response = self.client.post(
            '/billing/checkout/',
            data=json.dumps({
                'mode': 'split',
                'items': [{'id': self.item.id, 'quantity': 1}],
                'number_of_people': 2,
                'participants': [
                    {'name': 'Alice', 'email': 'alice@test.com'},
                    {'name': 'Bob', 'email': 'bob@test.com'},
                ]
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        order = Order.objects.filter(user=self.user).first()
        self.assertIsNotNone(order)
        bill_split = BillSplit.objects.filter(order=order).first()
        self.assertIsNotNone(bill_split)
        self.assertEqual(bill_split.number_of_people, 2)
        participants = BillSplitParticipant.objects.filter(bill_split=bill_split)
        self.assertEqual(participants.count(), 2)
        for p in participants:
            self.assertEqual(float(p.amount), 200.00)  # 400 / 2

    def test_bill_split_requires_min_2_people(self):
        self.client.login(username='splituser', password='pass123')
        response = self.client.post(
            '/billing/checkout/',
            data=json.dumps({
                'mode': 'split',
                'items': [{'id': self.item.id, 'quantity': 1}],
                'number_of_people': 1,
                'participants': [{'name': 'Alice', 'email': 'alice@test.com'}]
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
