from .models import City


def city_context(request):
    cities = City.objects.all().order_by("rank")
    city_code = request.COOKIES.get("city_code")
    selected_city = cities.filter(code=city_code).first()
    return {"cities": cities, "selected_city": selected_city}
