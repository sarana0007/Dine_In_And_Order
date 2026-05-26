from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import MenuCategory, MenuItem, Review


class MenuModelTests(TestCase):

    def setUp(self):
        self.category = MenuCategory.objects.create(name='Burgers', icon='🍔')
        self.item = MenuItem.objects.create(
            name='Chicken Burger',
            category=self.category,
            price=300.00,
            variety='chicken',
            description='Delicious chicken burger',
        )
        self.user = User.objects.create_user(username='reviewer', password='pass123')

    # ── MenuCategory ──────────────────────────────────────────────────────────
    def test_category_str(self):
        self.assertEqual(str(self.category), 'Burgers')

    # ── MenuItem ──────────────────────────────────────────────────────────────
    def test_menuitem_str(self):
        self.assertEqual(str(self.item), 'Chicken Burger')

    def test_menuitem_avg_rating_no_reviews(self):
        self.assertEqual(self.item.avg_rating(), 0)

    def test_menuitem_review_count_no_reviews(self):
        self.assertEqual(self.item.review_count(), 0)

    # ── Review ────────────────────────────────────────────────────────────────
    def test_review_created(self):
        review = Review.objects.create(
            item=self.item, user=self.user, rating=5, comment='Great!'
        )
        self.assertEqual(review.rating, 5)
        self.assertEqual(self.item.review_count(), 1)

    def test_avg_rating_calculated(self):
        user2 = User.objects.create_user(username='user2', password='pass')
        Review.objects.create(item=self.item, user=self.user, rating=4)
        Review.objects.create(item=self.item, user=user2, rating=2)
        self.assertEqual(self.item.avg_rating(), 3.0)

    def test_one_review_per_user_per_item(self):
        Review.objects.create(item=self.item, user=self.user, rating=5)
        with self.assertRaises(Exception):
            Review.objects.create(item=self.item, user=self.user, rating=3)


class ReviewAPITests(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='apiuser', password='pass123')
        self.category = MenuCategory.objects.create(name='Pizza', icon='🍕')
        self.item = MenuItem.objects.create(
            name='Margherita', category=self.category, price=350, variety='veg'
        )

    def test_get_reviews_empty(self):
        response = self.client.get(reverse('get_reviews', args=[self.item.id]))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['review_count'], 0)

    def test_submit_review_requires_login(self):
        import json
        response = self.client.post(
            reverse('submit_review', args=[self.item.id]),
            data=json.dumps({'rating': 5, 'comment': 'Good'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 302)  # redirect to login

    def test_submit_review_authenticated(self):
        import json
        self.client.login(username='apiuser', password='pass123')
        response = self.client.post(
            reverse('submit_review', args=[self.item.id]),
            data=json.dumps({'rating': 4, 'comment': 'Nice pizza'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(Review.objects.count(), 1)

    def test_submit_review_invalid_rating(self):
        import json
        self.client.login(username='apiuser', password='pass123')
        response = self.client.post(
            reverse('submit_review', args=[self.item.id]),
            data=json.dumps({'rating': 6}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)

    def test_update_existing_review(self):
        import json
        self.client.login(username='apiuser', password='pass123')
        self.client.post(
            reverse('submit_review', args=[self.item.id]),
            data=json.dumps({'rating': 3, 'comment': 'OK'}),
            content_type='application/json'
        )
        response = self.client.post(
            reverse('submit_review', args=[self.item.id]),
            data=json.dumps({'rating': 5, 'comment': 'Actually great!'}),
            content_type='application/json'
        )
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(Review.objects.count(), 1)
        self.assertEqual(Review.objects.first().rating, 5)
