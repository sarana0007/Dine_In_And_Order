from django.contrib import admin
from .models import MenuCategory, MenuItem, Review

@admin.register(MenuCategory)
class MenuCategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('item', 'user', 'rating', 'comment', 'created_at')
    list_filter = ('rating',)
    search_fields = ('item__name', 'user__username')


