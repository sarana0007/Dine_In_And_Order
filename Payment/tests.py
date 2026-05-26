from django.test import TestCase, Client
from django.contrib.auth.models import User
from Menu.models import MenuCategory, MenuItem
from Orders.models import Order, OrderItem
from .models import Payment
from .esewa import ESewaPaymentHandler
import json


class PaymentModelTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='payuser', password='pass123')
        self.category = MenuCategory.objects.create(name='Burgers', icon='🍔')
        self.item = MenuItem.objects.create(
            name='Chicken Burger', category=self.category, price=300, variety='chicken'
        )
        self.order = Order.objects.create(user=self.user, total_amount=300)

    def test_payment_created(self):
        payment = Payment.objects.create(order=self.order, amount=300)
        self.assertEqual(payment.status, 'PENDING')
        self.assertEqual(str(payment.amount), '300')

    def test_payment_str(self):
        payment = Payment.objects.create(order=self.order, amount=300)
        self.assertIn('Payment', str(payment))
        self.assertIn('300', str(payment))

    def test_mark_as_completed(self):
        payment = Payment.objects.create(order=self.order, amount=300)
        payment.mark_as_completed()
        self.assertEqual(payment.status, 'COMPLETED')
        self.order.refresh_from_db()
        self.assertEqual(self.order.payment_status, 'PAID')


class ESewaSignatureTests(TestCase):

    def test_signature_generated(self):
        sig = ESewaPaymentHandler.generate_signature(
            total_amount=100,
            transaction_uuid='test-uuid-123',
            product_code='EPAYTEST'
        )
        self.assertIsInstance(sig, str)
        self.assertGreater(len(sig), 0)

    def test_signature_is_base64(self):
        import base64
        sig = ESewaPaymentHandler.generate_signature(
            total_amount=500,
            transaction_uuid='abc-123',
            product_code='EPAYTEST'
        )
        # Should be valid base64
        try:
            base64.b64decode(sig)
            valid = True
        except Exception:
            valid = False
        self.assertTrue(valid)

    def test_initiate_payment_returns_success(self):
        result = ESewaPaymentHandler.initiate_payment(
            order_id=1,
            amount=300,
            transaction_uuid='test-uuid-001',
            success_url='http://localhost/success/',
            failure_url='http://localhost/failure/'
        )
        self.assertTrue(result['success'])
        self.assertIn('payment_data', result)
        self.assertIn('gateway_url', result)
        self.assertIn('signature', result['payment_data'])

    def test_initiate_payment_has_required_fields(self):
        result = ESewaPaymentHandler.initiate_payment(
            order_id=2,
            amount=500,
            transaction_uuid='test-uuid-002',
            success_url='http://localhost/success/',
            failure_url='http://localhost/failure/'
        )
        data = result['payment_data']
        required = ['amount', 'total_amount', 'transaction_uuid',
                    'product_code', 'success_url', 'failure_url', 'signature']
        for field in required:
            self.assertIn(field, data, f"Missing field: {field}")


class PaymentAPITests(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='apiuser', password='pass123')
        self.category = MenuCategory.objects.create(name='Pizza', icon='🍕')
        self.item = MenuItem.objects.create(
            name='Margherita', category=self.category, price=350, variety='veg'
        )
        self.order = Order.objects.create(user=self.user, total_amount=350)
        self.payment = Payment.objects.create(order=self.order, amount=350)

    def test_get_order_payment_details_requires_login(self):
        response = self.client.get(f'/payment/api/order/{self.order.id}/payment-details/')
        self.assertEqual(response.status_code, 302)

    def test_get_order_payment_details_authenticated(self):
        self.client.login(username='apiuser', password='pass123')
        response = self.client.get(f'/payment/api/order/{self.order.id}/payment-details/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['order_id'], self.order.id)

    def test_complete_payment(self):
        self.client.login(username='apiuser', password='pass123')
        response = self.client.post(
            '/payment/api/complete/',
            data=json.dumps({
                'payment_id': self.payment.id,
                'transaction_id': 'TXN-TEST-001',
                'payment_gateway': 'TEST'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.payment.refresh_from_db()
        self.assertEqual(self.payment.status, 'COMPLETED')
        self.order.refresh_from_db()
        self.assertEqual(self.order.payment_status, 'PAID')
        self.assertEqual(self.order.status, 'PREPARING')

    def test_esewa_config_requires_login(self):
        response = self.client.get(f'/payment/api/esewa/{self.payment.id}/config/')
        self.assertEqual(response.status_code, 302)

    def test_esewa_config_authenticated(self):
        self.client.login(username='apiuser', password='pass123')
        response = self.client.get(f'/payment/api/esewa/{self.payment.id}/config/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertIn('gateway_url', data)
        self.assertIn('payment_data', data)
