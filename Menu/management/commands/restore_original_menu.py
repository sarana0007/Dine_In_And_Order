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
            ('Healthy', '🥗'),
            ('🥤 Cold Drinks', '🥤'),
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
            ('Cheese Burger', categories['🍔 Burgers'], 'Juicy beef patty loaded with melted cheese', 350.00, 'cheese'),
            ('Veg Burger', categories['🍔 Burgers'], 'Crispy plant-based patty with fresh lettuce and tomato', 280.00, 'veg'),
            ('Chicken Sushi', categories['🍣 Sushi'], 'Fresh chicken sushi rolls', 400.00, 'chicken'),
            ('Veg Sushi', categories['🍣 Sushi'], 'Fresh vegetable sushi rolls with cucumber, avocado and carrot', 350.00, 'veg'),
            ('Margherita Pizza', categories['🍕 Pizza'], 'Classic margherita pizza with fresh tomatoes and basil', 350.00, 'veg'),
            ('Chicken Pizza', categories['🍕 Pizza'], 'Loaded chicken pizza with grilled chicken and mozzarella', 400.00, 'chicken'),
            ('Cheese Pizza', categories['🍕 Pizza'], 'Extra cheesy pizza with four cheese blend', 380.00, 'cheese'),
            ('Ramen', categories['🍜 Ramen'], 'Delicious ramen noodles with rich broth', 500.00, 'chicken'),
            ('Cheesecake', categories['🍰 Desserts'], 'Rich and creamy cheesecake', 250.00, 'veg'),
            ('Greek Salad', categories['🥗 Salads'], 'Fresh Greek salad with feta cheese', 320.00, 'cheese'),
            ('Grilled Chicken Salad', categories['Healthy'], 'Grilled chicken breast on fresh greens with lemon dressing', 350.00, 'chicken'),
            ('Hotdog', categories['🌭 Fast Food'], 'Classic hotdog with all the toppings', 200.00, 'beef'),
            ('Kothey', categories['🥟 Dumplings'], 'Traditional kothey dumplings', 280.00, 'chicken'),
            ('Momo', categories['🥟 Dumplings'], 'Steamed momo dumplings', 300.00, 'chicken'),
            ('Coke', categories['🥤 Cold Drinks'], 'Ice cold Coca-Cola 330ml', 120.00, 'coke'),
            ('Fanta', categories['🥤 Cold Drinks'], 'Refreshing orange Fanta 330ml', 120.00, 'fanta'),
            ('Sprite', categories['🥤 Cold Drinks'], 'Crisp and cool Sprite 330ml', 120.00, 'sprite'),
            ('Cold Coffee', categories['🥤 Cold Drinks'], 'Chilled creamy cold coffee with milk', 180.00, 'cold_coffee'),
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
