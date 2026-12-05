from django.urls import path
from . import views

urlpatterns = [
    path("home/", views.home_view, name="home"),
    path("food-search/", views.food_search_view, name="food_search"),
    path("food/", views.food_detail_view, name="food_detail"),
]
