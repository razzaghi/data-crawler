from .models import City, Restaurant, MenuItem
from .blacklist import is_blacklisted
import asyncio
import aiohttp
from datetime import timedelta
from django.db.models import Q
from django.utils import timezone
from members.normalization import normalize_category, normalize_product

BATCH_SIZE = 100
MAX_CONCURRENT_RESTAURANTS = 5


headers = {
    "Accept": "application/json, text/plain, */*",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
}


async def get_city(session):
    cities_url = "https://snappfood.ir/mobile/v2/area/cities"

    async with session.get(cities_url, headers=headers) as response:
        response.raise_for_status()
        cities_data = await response.json()

    return cities_data["data"]["cities"]


async def save_city_data(session):
    cities = await get_city(session)

    for city in cities:
        await City.objects.aupdate_or_create(
            source_id=city["id"],
            defaults={
                "code": city["code"],
                "title": city["title"],
                "latitude": city["latitude"],
                "longitude": city["longitude"],
                "rank": city["rank"],
            },
        )

    print(f"Saved {len(cities)} cities")


async def get_restaurants(session, city):
    url = "https://snappfood.ir/search/api/v4/restaurant/vendors-list"

    page = 0
    page_size = 50
    all_restaurants = []

    while True:
        params = {
            "lat": city.latitude,
            "long": city.longitude,
            "city_name": city.code,
            "page": page,
            "page_size": page_size,
        }

        async with session.get(url, headers=headers, params=params) as response:
            response.raise_for_status()
            data = await response.json()

        data = data["data"]
        page_restaurants = data["finalResult"]

        if not page_restaurants:
            break

        for restaurant in page_restaurants:
            if restaurant["type"] == "VENDOR":
                all_restaurants.append(restaurant["data"])

        if len(page_restaurants) < page_size:
            break

        page += 1

    return all_restaurants


async def save_restaurants(session):
    cities = City.objects.all()
    total_restaurants = 0

    async for city in cities:
        restaurants = await get_restaurants(session, city)

        for restaurant in restaurants:
            lat = restaurant.get("lat")
            lon = restaurant.get("lon")

            if lat is None or lon is None:
                continue

            await Restaurant.objects.aupdate_or_create(
                vendor_code=restaurant["vendorCode"],
                defaults={
                    "source_id": restaurant["id"],
                    "title": restaurant["title"],
                    "address": restaurant.get("address", ""),
                    "city": city,
                    "rate": restaurant.get("rate") or 0,
                    "menu_url": (
                        f"https://snappfood.ir/restaurant/menu/"
                        f"{restaurant['vendorCode']}/"
                    ),
                    "is_open": restaurant["isOpen"],
                    "establishment": restaurant["establishment"],
                    "lat": lat,
                    "lon": lon,
                },
            )

            total_restaurants += 1

        print(f"Saved restaurants for city: {city.title}")

    print(f"Total restaurants processed: {total_restaurants}")


async def get_restaurant_menu(session, restaurant):
    menu_url = f"https://apigw.snappfood.ir/menu-read-model/{restaurant.vendor_code}"

    async with session.get(menu_url, headers=headers) as response:
        response.raise_for_status()
        response_data = await response.json()

    menu_data = response_data.get("menu", response_data)

    data = menu_data.get("data") or {}
    menu_categories = data.get("menuCategories") or []

    if not menu_categories:
        return []

    all_foods = []

    for category in menu_categories:
        for product in category.get("products", []):
            images = product.get("images", [])
            image_url = images[0].get("src", "") if images else ""

            variations = product.get("variations", [])

            for variation in variations:
                food_item = {
                    "source_alias": str(variation["id"]),
                    "title": normalize_product(product["title"]),
                    "description": (product.get("description") or "").strip(),
                    "price": variation["price"],
                    "is_active": variation["active"],
                    "rate": variation.get(
                        "rate",
                        product.get("rate"),
                    ),
                    "image_url": image_url,
                    "food_url": (
                        f"https://snappfood.ir/restaurant/menu/"
                        f"{restaurant.vendor_code}/product/"
                        f"{product['title']}-p{product['alias']}/"
                    ),
                    "category_title": normalize_category(
                        product.get("menuCategoryTitle")
                    ),
                }

                all_foods.append(food_item)

    return all_foods


async def save_food_batch(batch):
    if not batch:
        return

    await MenuItem.objects.abulk_create(
        batch,
        batch_size=BATCH_SIZE,
        update_conflicts=True,
        unique_fields=["source_alias", "restaurant"],
        update_fields=[
            "title",
            "description",
            "price",
            "is_active",
            "rate",
            "image_url",
            "category_title",
            "food_url",
            "last_updated",
        ],
    )


async def save_restaurant_menu(session, restaurant):
    try:
        restaurant.crawl_status = "processing"
        restaurant.crawl_error = ""

        await restaurant.asave(
            update_fields=[
                "crawl_status",
                "crawl_error",
            ]
        )

        foods = await get_restaurant_menu(session, restaurant)

        if not foods:
            raise ValueError("Restaurant menu is empty")

        batch = []
        saved_count = 0
        skipped_count = 0
        now = timezone.now()

        for food in foods:
            category_title = food["category_title"]

            if is_blacklisted(category_title):
                skipped_count += 1
                continue

            batch.append(
                MenuItem(
                    source_alias=food["source_alias"],
                    restaurant=restaurant,
                    title=food["title"],
                    description=food["description"],
                    price=food["price"],
                    is_active=food["is_active"],
                    rate=food["rate"] or 0,
                    image_url=food["image_url"],
                    category_title=category_title,
                    food_url=food["food_url"],
                    last_updated=now,
                )
            )

            if len(batch) >= BATCH_SIZE:
                current_batch_size = len(batch)

                await save_food_batch(batch)

                saved_count += current_batch_size

                print(f"{restaurant.title}: Saved batch of {current_batch_size} foods")

                batch.clear()

        if batch:
            current_batch_size = len(batch)

            await save_food_batch(batch)

            saved_count += current_batch_size

            print(
                f"{restaurant.title}: Saved final batch of {current_batch_size} foods"
            )

            batch.clear()

        restaurant.crawl_status = "completed"
        restaurant.crawl_error = ""
        restaurant.last_menu_crawled_at = timezone.now()

        await restaurant.asave(
            update_fields=[
                "crawl_status",
                "crawl_error",
                "last_menu_crawled_at",
            ]
        )

        print(
            f"Completed: {restaurant.title} | "
            f"Saved: {saved_count} | "
            f"Blacklisted: {skipped_count}"
        )

    except Exception as e:
        restaurant.crawl_status = "failed"
        restaurant.crawl_error = str(e)

        await restaurant.asave(
            update_fields=[
                "crawl_status",
                "crawl_error",
            ]
        )

        print(f"Failed: {restaurant.title} | Error: {e}")


async def save_all_restaurant_menus(session):
    cutoff = timezone.now() - timedelta(days=7)

    restaurants = Restaurant.objects.filter(
        Q(crawl_status__in=["pending", "failed", "processing"])
        | Q(last_menu_crawled_at__isnull=True)
        | Q(last_menu_crawled_at__lte=cutoff)
    ).order_by("id")

    tasks = []
    total_processed = 0

    async for restaurant in restaurants.aiterator(chunk_size=100):
        tasks.append(save_restaurant_menu(session, restaurant))

        if len(tasks) >= MAX_CONCURRENT_RESTAURANTS:
            await asyncio.gather(*tasks)

            total_processed += len(tasks)
            print(f"Processed restaurants: {total_processed}")

            tasks.clear()

    if tasks:
        await asyncio.gather(*tasks)

        total_processed += len(tasks)

    print(f"Total restaurants processed: {total_processed}")


async def run_async_crawler():
    timeout = aiohttp.ClientTimeout(total=30)

    async with aiohttp.ClientSession(
        headers=headers,
        timeout=timeout,
    ) as session:
        await save_city_data(session)
        await save_restaurants(session)
        await save_all_restaurant_menus(session)
