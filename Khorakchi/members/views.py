from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator

from .models import City, MenuItem


def search_view(request):
    city = request.COOKIES.get("city")

    if city and City.objects.filter(code=city).exists():
        return render(request, "search.html")

    cities = City.objects.all().order_by("rank")
    return render(request, "select_city.html", {"cities": cities})


def set_city_view(request):
    if request.method == "POST":
        city_code = request.POST.get("city")

        city = get_object_or_404(City, code=city_code)

        response = redirect("search")
        response.set_cookie(
            "city",
            city.code,
            max_age=60 * 60 * 24 * 30,
            httponly=True,
            samesite="Lax",
        )

        return response
    return redirect("search")


def product_view(request):
    food = request.GET.get("food", "").strip()
    city = request.COOKIES.get("city")

    if not city or not City.objects.filter(code=city).exists():
        return redirect("search")

    filter_by = request.GET.get("filter_by", "")
    sort_order = request.GET.get("sort_order", "")
    category = request.GET.get("category", "")

    if filter_by == "reset":
        filter_by = ""
    filter_type_list = ("price", "rate", "restaurant__rate")
    sort_order_list = ("asc", "desc")
    products = MenuItem.objects.filter(
        is_active=True, restaurant__city__code=city
    ).select_related("restaurant", "restaurant__city")
    categories = (
        MenuItem.objects.filter(is_active=True, restaurant__city__code=city)
        .exclude(category_title="")
        .values_list("category_title", flat=True)
        .distinct()
        .order_by("category_title")
    )

    if category:
        products = products.filter(category_title=category)
    else:
        products = products.filter(title__icontains=food)
    if filter_by in filter_type_list and sort_order in sort_order_list:
        sort_field = filter_by
        if sort_order == "desc":
            sort_field = f"-{sort_field}"

        products = products.order_by(sort_field)
    else:
        products = products.order_by("price", "-rate")

    paginator = Paginator(products, 20)
    page_number = request.GET.get("page")
    products = paginator.get_page(page_number)

    return render(
        request,
        "products.html",
        {
            "products": products,
            "food": food,
            "city": city,
            "filter_by": filter_by,
            "sort_order": sort_order,
            "categories": categories,
            "selected_category": category,
        },
    )


def product_detail_view(request, product_id):
    product = get_object_or_404(
        MenuItem.objects.select_related("restaurant", "restaurant__city"),
        id=product_id,
        is_active=True,
    )
    return render(request, "product_detail.html", {"product": product})
def home_view(request):
    return render(request, "home.html")
def food_search_view(request):
    return render(request, "food_search.html")
def food_detail_view(request):
    return render(request, "food_detail.html")