from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User


class RegistrationViewTests(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser', password='TestPass123', email='test@test.com'
        )

    # ── Register ──────────────────────────────────────────────────────────────
    def test_register_page_loads(self):
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)

    def test_register_new_user(self):
        response = self.client.post(reverse('register'), {
            'username': 'newuser',
            'email': 'new@test.com',
            'password': 'NewPass123',
            'password_confirm': 'NewPass123',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_register_duplicate_username(self):
        response = self.client.post(reverse('register'), {
            'username': 'testuser',
            'email': 'other@test.com',
            'password': 'Pass123',
            'password_confirm': 'Pass123',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'already exists')

    def test_register_password_mismatch(self):
        response = self.client.post(reverse('register'), {
            'username': 'anotheruser',
            'email': 'a@test.com',
            'password': 'Pass123',
            'password_confirm': 'WrongPass',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'do not match')

    # ── Login ─────────────────────────────────────────────────────────────────
    def test_login_page_loads(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)

    def test_login_valid_credentials(self):
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'TestPass123',
        })
        self.assertRedirects(response, reverse('home'))

    def test_login_invalid_credentials(self):
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'WrongPassword',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid credentials')

    # ── Logout ────────────────────────────────────────────────────────────────
    def test_logout(self):
        self.client.login(username='testuser', password='TestPass123')
        response = self.client.get(reverse('logout'))
        self.assertRedirects(response, reverse('login'))

    # ── Home ──────────────────────────────────────────────────────────────────
    def test_home_page_loads_unauthenticated(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)

    def test_home_page_loads_authenticated(self):
        self.client.login(username='testuser', password='TestPass123')
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)

    # ── QR ────────────────────────────────────────────────────────────────────
    def test_qr_page_loads(self):
        response = self.client.get(reverse('qr'))
        self.assertEqual(response.status_code, 200)

    def test_dinein_entry_sets_session(self):
        response = self.client.get(reverse('qr_redirect'))
        self.assertEqual(self.client.session.get('dinein_guest'), True)
        self.assertRedirects(response, reverse('home'))
