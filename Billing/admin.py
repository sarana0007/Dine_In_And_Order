from django.contrib import admin
from .models import BillSplit, BillSplitParticipant


@admin.register(BillSplit)
class BillSplitAdmin(admin.ModelAdmin):
    list_display = ['id', 'order', 'number_of_people', 'get_total_amount']
    list_filter = ['number_of_people']
    search_fields = ['order__id']
    
    def get_total_amount(self, obj):
        if hasattr(obj, 'participants') and obj.participants.exists():
            return sum(p.amount for p in obj.participants.all())
        return '0.00'
    get_total_amount.short_description = 'Total Amount'


@admin.register(BillSplitParticipant)
class BillSplitParticipantAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'amount', 'notified', 'notified_at', 'bill_split']
    list_filter = ['notified', 'bill_split']
    search_fields = ['name', 'email']
    readonly_fields = ['notified_at']

