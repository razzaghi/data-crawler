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

    def get_search_results(self, request, queryset, search_term):
        queryset, use_distinct = super().get_search_results(
            request, queryset, search_term
        )

        if search_term:
            queryset = queryset.filter(category_title__iexact=search_term)

        return queryset, use_distinct