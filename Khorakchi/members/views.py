from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator

from .models import City, MenuItem


def search_view(request):
    cities = City.objects.all().order_by("rank")
    return render(request, "search.html", {"cities": cities})

def product_view(request):
    food = request.GET.get("food", "").strip()
    city = request.GET.get("city", "")

    filter_by = request.GET.get("filter_by", "")
    sort_order = request.GET.get("sort_order", "")
    if filter_by == "reset":
          filter_by = ""
    filter_type_list = ("price", "rate", "restaurant__rate")
    sort_order_list = ("asc", "desc")
    products = MenuItem.objects.filter(
        is_active=True, title__icontains=food, restaurant__city__code=city
    ).select_related("restaurant", "restaurant__city")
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
        },
    )
    
def product_detail_view(request, product_id):
    product = get_object_or_404(
        MenuItem.objects.select_related("restaurant", "restaurant__city"),
        id=product_id,
        is_active=True,
    )
    return render(request, "product_detail.html", {"product": product})