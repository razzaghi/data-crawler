# TorobFood — Restaurant and Menu Data Crawler

TorobFood is a Django-based web application for discovering restaurant menus and food items from Snappfood. Users can browse food items by city, search menus, explore food categories, and view restaurant and food details.

The project includes an asynchronous data crawler built with Python, Django, Celery, and PostgreSQL. It collects restaurant and menu information from Snappfood, processes the results, and stores them in a structured database.

## Features

### Website

- Select a city and browse available food items.
- Search for food items across restaurant menus.
- Browse food items by category.
- View popular food items.
- Explore nearby restaurant offerings.
- View individual food details.
- Display restaurant ratings and food ratings.
- Filter and browse food items based on available information.
- Manage cities, restaurants, and menu items through Django Admin.

### Data crawler

- Retrieve city information from Snappfood.
- Collect restaurant information and menu items.
- Process restaurant menus asynchronously using Celery.
- Limit concurrent restaurant processing to reduce request pressure.
- Process menu items in batches.
- Update existing records instead of creating duplicates.
- Preserve previously collected menu data when a menu request fails.
- Mark menu items as inactive when they are no longer present in a successfully retrieved menu.
- Track restaurant crawling status and errors.
- Filter unwanted categories and menu items using configurable keyword lists.

## Technology Stack

| Technology | Purpose |
| --- | --- |
| Python 3.14.7 | Main programming language |
| Django 6.1.2 | Web framework |
| PostgreSQL | Primary database |
| Celery | Asynchronous task processing |
| Memurai | Redis-compatible message broker on Windows |
| aiohttp | Asynchronous HTTP requests |
| Django Templates | Server-rendered website pages |
| Bootstrap RTL | Responsive right-to-left interface |

## Repository Structure

```text
TorobFood/
├── manage.py
├── categories.txt
├── doubt_categories.txt
├── Khorakchi/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
└── members/
    ├── models.py
    ├── views.py
    ├── urls.py
    ├── tasks.py
    ├── crawler.py
    ├── blacklist.txt
    ├── templates/
    └── static/
```

The internal Django project package is still named `Khorakchi`, while the application and repository are presented under the TorobFood name.

## Data Models

### City

Stores city information collected from Snappfood.

Main information includes:

- Source identifier
- City code
- City title
- Latitude and longitude
- Ordering rank

### Restaurant

Stores restaurant information and crawling metadata.

Main information includes:

- Source and vendor identifiers
- Restaurant name and address
- City relationship
- Location coordinates
- Restaurant rating
- Menu URL
- Open status
- Crawling status
- Last successful menu crawl timestamp
- Crawling error information

Restaurant crawling statuses:

- `pending`
- `processing`
- `completed`
- `failed`

### MenuItem

Stores food items collected from restaurant menus.

Main information includes:

- Source alias
- Food title
- Description
- Image URL
- Price
- Active status
- Food rating
- Restaurant relationship
- Category title
- Food URL

Each menu item is uniquely identified by its source alias and restaurant, preventing duplicate records for the same food in the same restaurant.

## Crawler Architecture

The crawler retrieves data from Snappfood and stores it in PostgreSQL.

Its main responsibilities include:

1. Retrieve available city information.
2. Collect restaurant information for the selected cities.
3. Identify restaurants that need menu crawling.
4. Retrieve restaurant menus asynchronously.
5. Process and normalize menu item information.
6. Update existing menu items or create new records.
7. Mark previously stored items as inactive when they are missing from a successfully retrieved menu.
8. Update restaurant crawling status and error information.

### Performance and Data Integrity

The crawler uses several measures to improve performance and protect existing data:

- Maximum concurrent restaurant processing: `5`.
- Menu items are processed in batches of `100`.
- Bulk database operations use conflict-aware updates.
- Unique constraints prevent duplicate menu items.
- Failed menu requests do not cause previously collected menu data to be deleted.
- Missing menu items are marked inactive only after a successful menu retrieval.

### Category and Keyword Filtering

The project uses keyword lists to identify unwanted menu items and categories.

Relevant files include:

- `categories.txt`
- `doubt_categories.txt`
- `members/blacklist.txt`

Category titles are normalized before being stored. The filtering rules are maintained separately from the main crawling logic to make them easier to review and update.

## Installation and Setup

### 1. Prerequisites

Make sure the following services and tools are available:

- Python 3.14.7
- PostgreSQL
- Memurai (Redis-compatible service)
- Git

### 2. Clone the Repository

```bash
git clone https://github.com/razzaghi/data-crawler.git
cd data-crawler/Khorakchi
```

### 3. Create a Virtual Environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the Database

Configure PostgreSQL connection settings in the Django settings file:

```text
Khorakchi/settings.py
```

Make sure PostgreSQL is running and the configured database exists.

Do not expose database credentials or Django secret keys in public repositories.

### 6. Apply Database Migrations

```bash
python manage.py migrate
```

### 7. Create an Administrator

```bash
python manage.py createsuperuser
```

## Running the Application

Start the Django development server:

```bash
python manage.py runserver
```

The website will be available at:

http://127.0.0.1:8000/

Django Admin:

http://127.0.0.1:8000/admin/

## Running the Crawler

The crawler runs asynchronously through Celery.

Make sure PostgreSQL and Memurai are running before starting the worker.

### 1. Start the Celery Worker

On Windows, use the `solo` execution pool:

```bash
python -m celery -A Khorakchi worker --loglevel=info --pool=solo
```

### 2. Dispatch the Crawling Task

The crawling task can be dispatched through Django's shell:

```bash
python manage.py shell
```

Then:

```python
from members.tasks import crawl_snappfood

crawl_snappfood.delay()
```

The task is executed by the running Celery worker.

Task result storage is disabled in the current configuration.

## Main Application Routes

| Route | Purpose |
| --- | --- |
| `/` | Home page |
| `/food-search/` | Food search |
| `/search-results/` | Search results |
| `/food/<product_id>/` | Food details |
| `/set-city/` | Set selected city |
| `/categories/` | Browse food categories |
| `/nearby-foods/` | Nearby food listings |
| `/popular-foods/` | Popular food listings |
| `/admin/` | Django administration |

## City Selection

The selected city is stored in a browser cookie.

The cookie configuration includes:

- HTTP-only enabled
- SameSite set to `Lax`
- Expiration after 30 days

This allows the website to remember the selected city between visits.

## Development Checks

Run Django's system checks:

```bash
python manage.py check
```

Run the test suite:

```bash
python manage.py test
```

## Important Notes

- The internal Django package is named `Khorakchi`; do not rename it without updating all related imports and configuration references.
- Memurai must be available on the configured Redis-compatible address before running Celery.
- The Celery worker must be running to process dispatched crawling tasks.
- The crawler uses external Snappfood endpoints, so endpoint changes or service restrictions may affect data collection.
- Review crawling behavior and applicable data-source terms before running large-scale collection.
- Production deployment requires appropriate secret management, database configuration, allowed hosts, and secure settings.

## Project Goal

TorobFood aims to provide a structured and searchable collection of restaurant menus and food items, making food discovery easier through city-based browsing, category navigation, and reliable menu data collection.
