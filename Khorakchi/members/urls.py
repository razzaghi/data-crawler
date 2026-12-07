from django.urls import path
from . import views

urlpatterns = [
    path("", views.home_view, name="home"),
    path("food-search/", views.search_results_view, name="food_search"),
    path("food/<int:product_id>/", views.food_detail_view, name="food_detail"),
    path("search-results/", views.search_results_view, name="search_results"),
    path("set-city/", views.set_city_view, name="set_city"),
]
