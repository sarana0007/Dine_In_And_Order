from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from Kitchen.models import Chef

class Command(BaseCommand):
    help = 'Create a new chef user'

    def add_arguments(self, parser):
        parser.add_argument('username', type=str, help='Chef username')
        parser.add_argument('password', type=str, help='Chef password')
        parser.add_argument('employee_id', type=str, help='Employee ID')
        parser.add_argument('--first-name', type=str, default='', help='First name')
        parser.add_argument('--last-name', type=str, default='', help='Last name')
        parser.add_argument('--email', type=str, default='', help='Email address')

    def handle(self, *args, **options):
        username = options['username']
        password = options['password']
        employee_id = options['employee_id']
        first_name = options.get('first_name', '')
        last_name = options.get('last_name', '')
        email = options.get('email', '')

        # Check if user already exists
        if User.objects.filter(username=username).exists():
            self.stdout.write(self.style.ERROR(f'User "{username}" already exists'))
            return

        # Create user
        user = User.objects.create_user(
            username=username,
            password=password,
            email=email,
            first_name=first_name,
            last_name=last_name
        )

        # Create chef profile
        chef = Chef.objects.create(
            user=user,
            employee_id=employee_id,
            is_active=True
        )

        # Add to Chef group
        try:
            chef_group, _ = Group.objects.get_or_create(name='Chef')
            user.groups.add(chef_group)
        except Exception as e:
            self.stdout.write(self.style.WARNING(f'Warning: Could not add to Chef group: {e}'))

        self.stdout.write(
            self.style.SUCCESS(
                f'✓ Chef user "{username}" created successfully\n'
                f'  - Employee ID: {employee_id}\n'
                f'  - Name: {first_name} {last_name}\n'
                f'  - Email: {email}'
            )
        )
