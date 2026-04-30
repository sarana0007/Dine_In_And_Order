from django.core.management.base import BaseCommand
from Orders.models import Order

class Command(BaseCommand):
    help = 'Fix orders with missing or invalid status values'

    def handle(self, *args, **options):
        # Update any orders that don't have a status or have empty status
        updated = Order.objects.filter(status__in=['', None]).update(status='PENDING')
        
        if updated:
            self.stdout.write(
                self.style.SUCCESS(f'✓ Updated {updated} order(s) with status=PENDING')
            )
        else:
            self.stdout.write(
                self.style.SUCCESS('✓ All orders have proper status values')
            )
        
        # Show status summary
        status_counts = {
            'PENDING': Order.objects.filter(status='PENDING').count(),
            'PREPARING': Order.objects.filter(status='PREPARING').count(),
            'READY': Order.objects.filter(status='READY').count(),
            'COMPLETED': Order.objects.filter(status='COMPLETED').count(),
        }
        
        self.stdout.write('\nOrder Status Summary:')
        for status, count in status_counts.items():
            self.stdout.write(f'  {status}: {count}')
