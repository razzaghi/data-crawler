from django.db import models


class City(models.Model):
    id = models.BigAutoField(primary_key=True)
    source_id = models.PositiveIntegerField(unique=True)
    code = models.CharField(max_length=100, unique=True)
    title = models.CharField(max_length=100)
    latitude = models.FloatField()
    longitude = models.FloatField()
    rank = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class Restaurant(models.Model):
    CRAWL_STATUS_CHOICES = [
        ("pending", "در انتظار پردازش"),
        ("processing", "در حال پردازش"),
        ("completed", "تکمیل شده"),
        ("failed", "ناموفق"),
    ]

    id = models.BigAutoField(primary_key=True)
    source_id = models.BigIntegerField(unique=True)
    vendor_code = models.CharField(max_length=50, unique=True)
    title = models.CharField(max_length=255)
    address = models.TextField(blank=True)
    city = models.ForeignKey(City, on_delete=models.PROTECT, related_name="restaurants")
    rate = models.DecimalField(max_digits=3, decimal_places=1, blank=True)
    menu_url = models.URLField(max_length=500)
    is_open = models.BooleanField(default=False)
    establishment = models.CharField(max_length=50)
    lat = models.FloatField()
    lon = models.FloatField()

    crawl_status = models.CharField(
        max_length=20,
        choices=CRAWL_STATUS_CHOICES,
        default="pending",
        db_index=True,
    )
    crawl_error = models.TextField(blank=True)
    last_menu_crawled_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class MenuItem(models.Model):
    id = models.BigAutoField(primary_key=True)
    source_alias = models.CharField(max_length=100)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    image_url = models.URLField(max_length=1000, blank=True)
    price = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    rate = models.DecimalField(max_digits=3, decimal_places=1, blank=True)
    category_title = models.CharField(max_length=100, blank=True)
    food_url = models.URLField(max_length=500, blank=True)
    restaurant = models.ForeignKey(
        Restaurant, on_delete=models.CASCADE, related_name="menu_items"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = (
            "source_alias",
            "restaurant",
        )

    def __str__(self):
        return self.title
