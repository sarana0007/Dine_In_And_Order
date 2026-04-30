from django.core.management.base import BaseCommand
from Menu.models import MenuCategory, MenuItem

class Command(BaseCommand):
    help = 'Restore original menu items'

    def handle(self, *args, **options):
        # Clear existing items
        MenuItem.objects.all().delete()
        MenuCategory.objects.all().delete()
        self.stdout.write(self.style.SUCCESS('Cleared existing menu items'))

        # Create categories
        categories_data = [
            ('🍔 Burgers', '🍔'),
            ('🍣 Sushi', '🍣'),
            ('🍕 Pizza', '🍕'),
            ('🍜 Ramen', '🍜'),
            ('🍰 Desserts', '🍰'),
            ('🥗 Salads', '🥗'),
            ('🌭 Fast Food', '🌭'),
            ('🥟 Dumplings', '🥟'),
        ]

        categories = {}
        for name, icon in categories_data:
            cat, created = MenuCategory.objects.get_or_create(
                name=name,
                defaults={'icon': icon}
            )
            categories[name] = cat
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created category: {name}'))

        # Create the original menu items
        menu_items_data = [
            ('Chicken Burger', categories['🍔 Burgers'], 'Delicious chicken burger', 300.00, 'chicken'),
            ('Chicken Sushi', categories['🍣 Sushi'], 'Fresh chicken sushi rolls', 400.00, 'chicken'),
            ('Margherita Pizza', categories['🍕 Pizza'], 'Classic margherita pizza with fresh tomatoes and basil', 350.00, 'veg'),
            ('Ramen', categories['🍜 Ramen'], 'Delicious ramen noodles with rich broth', 500.00, 'chicken'),
            ('Cheesecake', categories['🍰 Desserts'], 'Rich and creamy cheesecake', 250.00, 'veg'),
            ('Greek Salad', categories['🥗 Salads'], 'Fresh Greek salad with feta cheese', 320.00, 'cheese'),
            ('Hotdog', categories['🌭 Fast Food'], 'Classic hotdog with all the toppings', 200.00, 'beef'),
            ('Kothey', categories['🥟 Dumplings'], 'Traditional kothey dumplings', 280.00, 'chicken'),
            ('Momo', categories['🥟 Dumplings'], 'Steamed momo dumplings', 300.00, 'chicken'),
        ]

        for name, category, description, price, variety in menu_items_data:
            item = MenuItem.objects.create(
                name=name,
                category=category,
                description=description,
                price=price,
                variety=variety,
                is_featured=False,
            )
            self.stdout.write(self.style.SUCCESS(f'Created menu item: {name}'))

        self.stdout.write(self.style.SUCCESS('Successfully restored original menu!'))
