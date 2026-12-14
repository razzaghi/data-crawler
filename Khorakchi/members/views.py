from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.utils.http import url_has_allowed_host_and_scheme
from django.db.models import Max

from .models import City, MenuItem


def set_city_view(request):
    if request.method == "POST":
        city_code = request.POST.get("city")
        city = get_object_or_404(City, code=city_code)

        response = redirect("home")

        referer = request.META.get("HTTP_REFERER")
        if referer and url_has_allowed_host_and_scheme(
            referer,
            allowed_hosts={request.get_host()},
        ):
            response = redirect(referer)

        response.set_cookie(
            "city",
            city.code,
            max_age=60 * 60 * 24 * 30,
            httponly=True,
            samesite="Lax",
        )

        return response

    return redirect("home")

def search_results_view(request):
    food = request.GET.get("food", "").strip()
    city_code = request.COOKIES.get("city")

    if not city_code:
        return redirect("home")

    city = get_object_or_404(City, code=city_code)

    category = request.GET.get("category", "")
    price_order = request.GET.get("price_order", "")
    rate_order = request.GET.get("rate_order", "")
    restaurant_rate_order = request.GET.get("restaurant_rate_order", "")

    price_filter = request.GET.get("price_filter") == "1"
    rate_filter = request.GET.get("rate_filter") == "1"
    restaurant_rate_filter = request.GET.get("restaurant_rate_filter") == "1"
    is_open = request.GET.get("is_open") == "true"

    errors = []

    filters = [
        (price_filter, price_order, "قیمت غذا"),
        (rate_filter, rate_order, "امتیاز غذا"),
        (restaurant_rate_filter, restaurant_rate_order, "امتیاز رستوران"),
    ]

    for enabled, order, label in filters:
        if enabled and order not in ("asc", "desc"):
            errors.append(
                f"برای فیلتر {label} باید گزینه بیشترین یا کمترین را انتخاب کنید."
            )

    if price_filter and price_order not in ("asc", "desc"):
        price_filter = False

    if rate_filter and rate_order not in ("asc", "desc"):
        rate_filter = False

    if restaurant_rate_filter and restaurant_rate_order not in ("asc", "desc"):
        restaurant_rate_filter = False

    foods = MenuItem.objects.filter(
        is_active=True,
        restaurant__city__code=city_code,
    ).select_related("restaurant", "restaurant__city")

    categories = (
        MenuItem.objects.filter(is_active=True, restaurant__city__code=city_code)
        .exclude(category_title="")
        .values_list("category_title", flat=True)
        .distinct()
        .order_by("category_title")
    )

    if category:
        foods = foods.filter(category_title=category)
    else:
        foods = foods.filter(title__icontains=food)

    if is_open:
        foods = foods.filter(restaurant__is_open=True)

    sort_fields = []

    if price_filter:
        sort_fields.append("-price" if price_order == "desc" else "price")

    if rate_filter:
        sort_fields.append("-rate" if rate_order == "desc" else "rate")

    if restaurant_rate_filter:
        sort_fields.append(
            "-restaurant__rate"
            if restaurant_rate_order == "desc"
            else "restaurant__rate"
        )

    active_filters = []

    def add_filter(label, *params_to_remove):
        params = request.GET.copy()

        for param in params_to_remove:
            params.pop(param, None)

        params.pop("page", None)

        active_filters.append({
            "label": label,
            "remove_url": f"?{params.urlencode()}",
        })

    if price_filter:
        label = "قیمت: بیشترین" if price_order == "desc" else "قیمت: کمترین"
        add_filter(label, "price_filter", "price_order")

    if rate_filter:
        label = "امتیاز غذا: بیشترین" if rate_order == "desc" else "امتیاز غذا: کمترین"
        add_filter(label, "rate_filter", "rate_order")

    if restaurant_rate_filter:
        label = (
            "امتیاز رستوران: بیشترین"
            if restaurant_rate_order == "desc"
            else "امتیاز رستوران: کمترین"
        )
        add_filter(label, "restaurant_rate_filter", "restaurant_rate_order")

    if is_open:
        add_filter("رستوران‌های باز", "is_open")

    if sort_fields:
        foods = foods.order_by(*sort_fields)
    else:
        foods = foods.order_by("price", "-rate")

    paginator = Paginator(foods, 20)
    page_number = request.GET.get("page")
    foods = paginator.get_page(page_number)

    current_page = foods.number
    total_pages = paginator.num_pages
    start_page = max(current_page - 2, 1)
    end_page = min(current_page + 2, total_pages)
    page_numbers = range(start_page, end_page + 1)

    return render(
        request,
        "search_results.html",
        {
            "foods": foods,
            "food": food,
            "city": city,
            "categories": categories,
            "selected_category": category,
            "cities": City.objects.all().order_by("rank"),
            "selected_city": city,
            "page_numbers": page_numbers,
            "start_page": start_page,
            "end_page": end_page,
            "total_pages": total_pages,
            "active_filters": active_filters,
            "errors": errors,
            "price_filter": price_filter,
            "rate_filter": rate_filter,
            "restaurant_rate_filter": restaurant_rate_filter,
            "is_open": is_open,
        },
    )


def food_detail_view(request, product_id):
    product = get_object_or_404(
        MenuItem.objects.select_related("restaurant", "restaurant__city"),
        id=product_id,
        is_active=True,
    )
    return render(request, "food_detail.html", {"product": product})


def home_view(request):
    cities = City.objects.all().order_by("rank")

    city_code = request.COOKIES.get("city")
    selected_city = City.objects.filter(code=city_code).first()

    foods = MenuItem.objects.filter(
        is_active=True,
        restaurant__city=selected_city,
    )

    categories = (
        foods.exclude(category_title__isnull=True)
        .exclude(category_title="")
        .values_list("category_title", flat=True)
        .distinct()
        .order_by("category_title")[:6]
    )

    nearby_foods = (
        foods.filter(restaurant__is_open=True, rate=10)
        .select_related("restaurant")
        .order_by("-restaurant__rate", "-rate")[:4]
    )

    popular_foods = (
        foods.filter(rate=10).select_related("restaurant").order_by("-rate")[:4]
    )

    context = {
        "cities": cities,
        "selected_city": selected_city,
        "categories": categories,
        "nearby_foods": nearby_foods,
        "popular_foods": popular_foods,
    }

    return render(request, "home.html", context)


def more_items_view(request, section):
    city_code = request.COOKIES.get("city")

    if not city_code:
        return redirect("home")

    city = get_object_or_404(City, code=city_code)

    if section == "categories":
        items = (
            MenuItem.objects.filter(
                is_active=True,
                restaurant__city=city,
            )
            .exclude(category_title__isnull=True)
            .exclude(category_title="")
            .values_list("category_title", flat=True)
            .distinct()
            .order_by("category_title")
        )

        title = "دسته‌بندی‌های غذا"
        item_type = "category"

    elif section == "nearby":
        foods = MenuItem.objects.filter(
            is_active=True,
            restaurant__city=city,
        )

        max_restaurant_rate = foods.aggregate(max_rate=Max("restaurant__rate"))[
            "max_rate"
        ]

        items = (
            foods.filter(
                restaurant__is_open=True,
                restaurant__rate=max_restaurant_rate,
            )
            .select_related("restaurant")
            .order_by("-rate")
        )

        title = "اطراف من"
        item_type = "food"

    elif section == "popular":
        items = (
            MenuItem.objects.filter(
                is_active=True,
                restaurant__city=city,
                rate=10,
            )
            .select_related("restaurant")
            .order_by("-rate")
        )

        title = "پرسفارش‌ترین‌ها"
        item_type = "food"

    else:
        return redirect("home")

    paginator = Paginator(items, 24)
    page_obj = paginator.get_page(request.GET.get("page"))

    current_page = page_obj.number
    start_page = max(current_page - 2, 1)
    end_page = min(current_page + 2, paginator.num_pages)

    return render(
        request,
        "more_items.html",
        {
            "cities": City.objects.all().order_by("rank"),
            "selected_city": city,
            "page_obj": page_obj,
            "title": title,
            "item_type": item_type,
            "page_numbers": range(start_page, end_page + 1),
            "start_page": start_page,
            "end_page": end_page,
            "total_pages": paginator.num_pages,
        },
    )


def all_categories_view(request):
    return more_items_view(request, "categories")


def all_nearby_foods_view(request):
    return more_items_view(request, "nearby")


def all_popular_foods_view(request):
    return more_items_view(request, "popular")