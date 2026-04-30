from django.core.management.base import BaseCommand
from Menu.models import MenuCategory, MenuItem

class Command(BaseCommand):
    help = 'Populate the database with sample menu items'

    def handle(self, *args, **options):
        # Create categories
        categories_data = [
            ('🍕 Pizza', '🍕'),
            ('🍜 Ramen', '🍜'),
            ('🍱 Sushi', '🍣'),
            ('🍔 Burgers', '🍔'),
            ('🥗 Salads', '🥗'),
            ('🍰 Desserts', '🍰'),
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

        # Create menu items
        menu_items_data = [
            # Pizzas
            ('🍕 Pizza', categories['🍕 Pizza'], 'Delicious cheese pizza with fresh tomato sauce', 350.00, 'veg'),
            ('🍕 Pepperoni Pizza', categories['🍕 Pizza'], 'Classic pepperoni with mozzarella', 450.00, 'chicken'),
            ('🍕 Veggie Supreme', categories['🍕 Pizza'], 'Loaded with fresh vegetables', 400.00, 'veg'),
            
            # Ramen
            ('🍜 Tonkotsu Ramen', categories['🍜 Ramen'], 'Rich pork bone broth with tender noodles', 550.00, 'chicken'),
            ('🍜 Vegetable Ramen', categories['🍜 Ramen'], 'Light vegetable broth with fresh greens', 450.00, 'veg'),
            ('🍜 Spicy Miso Ramen', categories['🍜 Ramen'], 'Spicy miso flavored broth', 500.00, 'chicken'),
            
            # Sushi
            ('🍣 California Roll', categories['🍱 Sushi'], 'Crab, avocado, and cucumber roll', 400.00, 'seafood'),
            ('🍣 Spicy Tuna Roll', categories['🍱 Sushi'], 'Fresh tuna with spicy mayo', 450.00, 'seafood'),
            ('🍣 Vegetable Roll', categories['🍱 Sushi'], 'Cucumber, avocado, and carrot', 300.00, 'veg'),
            
            # Burgers
            ('🍔 Cheese Burger', categories['🍔 Burgers'], 'Juicy beef patty with melted cheese', 350.00, 'beef'),
            ('🍔 Chicken Burger', categories['🍔 Burgers'], 'Crispy chicken breast patty', 300.00, 'chicken'),
            ('🍔 Veggie Burger', categories['🍔 Burgers'], 'Plant-based patty with fresh toppings', 280.00, 'veg'),
            
            # Salads
            ('🥗 Caesar Salad', categories['🥗 Salads'], 'Crisp romaine with parmesan and croutons', 280.00, 'veg'),
            ('🥗 Greek Salad', categories['🥗 Salads'], 'Fresh vegetables with feta cheese', 320.00, 'cheese'),
            ('🥗 Grilled Chicken Salad', categories['🥗 Salads'], 'With grilled chicken breast', 380.00, 'chicken'),
            
            # Desserts
            ('🍰 Cheesecake', categories['🍰 Desserts'], 'Rich and creamy New York style cheesecake', 250.00, 'veg'),
            ('🍰 Chocolate Cake', categories['🍰 Desserts'], 'Decadent dark chocolate cake', 220.00, 'veg'),
            ('🍰 Tiramisu', categories['🍰 Desserts'], 'Italian classic with coffee and mascarpone', 280.00, 'veg'),
        ]

        for name, category, description, price, variety in menu_items_data:
            item, created = MenuItem.objects.get_or_create(
                name=name,
                category=category,
                defaults={
                    'description': description,
                    'price': price,
                    'variety': variety,
                    'is_featured': False,
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created menu item: {name}'))

        self.stdout.write(self.style.SUCCESS('Successfully populated menu database!'))
