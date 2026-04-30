from django.contrib import admin
from .models import Chef

@admin.register(Chef)
class ChefAdmin(admin.ModelAdmin):
    list_display = ('user', 'employee_id', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('user__username', 'user__email', 'employee_id')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('Chef Details', {
            'fields': ('employee_id', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
