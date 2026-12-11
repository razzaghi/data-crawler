from django.contrib import admin
from .models import City, Restaurant, MenuItem

admin.site.register(City)
admin.site.register(Restaurant)

@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category_title",
        "price",
        "restaurant",
        "is_active",
    )

    search_fields = (
        "category_title",
    )
