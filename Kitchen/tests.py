from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from Orders.models import Order
from .models import Chef


class KitchenAuthTests(TestCase):

    def setUp(self):
        self.client = Client()
        # Regular user (not a chef)
        self.regular_user = User.objects.create_user(
            username='regular', password='pass123'
        )
        # Chef user
        self.chef_user = User.objects.create_user(
            username='chef1', password='chefpass123'
        )
        self.chef = Chef.objects.create(
            user=self.chef_user, employee_id='EMP001', is_active=True
        )

    def test_login_page_loads(self):
        response = self.client.get(reverse('kitchen:chef_login'))
        self.assertEqual(response.status_code, 200)

    def test_chef_login_valid(self):
        response = self.client.post(reverse('kitchen:chef_login'), {
            'username': 'chef1',
            'password': 'chefpass123',
        })
        self.assertRedirects(response, reverse('kitchen:kitchen_dashboard'))

    def test_non_chef_cannot_login(self):
        response = self.client.post(reverse('kitchen:chef_login'), {
            'username': 'regular',
            'password': 'pass123',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'do not have chef access')

    def test_invalid_credentials(self):
        response = self.client.post(reverse('kitchen:chef_login'), {
            'username': 'chef1',
            'password': 'wrongpass',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid username or password')

    def test_dashboard_requires_chef_login(self):
        response = self.client.get(reverse('kitchen:kitchen_dashboard'))
        self.assertEqual(response.status_code, 302)

    def test_dashboard_accessible_to_chef(self):
        self.client.login(username='chef1', password='chefpass123')
        response = self.client.get(reverse('kitchen:kitchen_dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_dashboard_blocked_for_regular_user(self):
        self.client.login(username='regular', password='pass123')
        response = self.client.get(reverse('kitchen:kitchen_dashboard'))
        self.assertEqual(response.status_code, 302)

    def test_chef_logout(self):
        self.client.login(username='chef1', password='chefpass123')
        response = self.client.post(reverse('kitchen:chef_logout'))
        self.assertRedirects(response, reverse('kitchen:chef_login'))


class KitchenOrderTests(TestCase):

    def setUp(self):
        self.client = Client()
        self.chef_user = User.objects.create_user(
            username='chef2', password='chefpass'
        )
        Chef.objects.create(user=self.chef_user, employee_id='EMP002', is_active=True)
        self.order_user = User.objects.create_user(
            username='customer', password='custpass'
        )
        self.order = Order.objects.create(
            user=self.order_user,
            total_amount=300,
            payment_status='PAID',
            status='PREPARING'
        )

    def test_mark_order_ready(self):
        self.client.login(username='chef2', password='chefpass')
        response = self.client.post(
            reverse('kitchen:mark_order_ready', args=[self.order.id]),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, 'READY')

    def test_order_detail_view(self):
        self.client.login(username='chef2', password='chefpass')
        response = self.client.get(
            reverse('kitchen:order_detail', args=[self.order.id])
        )
        self.assertEqual(response.status_code, 200)
