# Khorakchi — Restaurant and Menu Data Crawler

Khorakchi is a Django web application for browsing restaurant menus and food items by city. Its data model includes cities, restaurants, and menu items, while a Celery task is configured to run an asynchronous Snappfood crawl once every 24 hours.

> This README documents the repository at [`razzaghi/data-crawler`](https://github.com/razzaghi/data-crawler). The GitHub repository currently has no README of its own. The checked-out workspace where this companion file is being created is a separate project.

## Features

- Choose a city and browse menu items available there.
- Search menu items and browse by category.
- Filter results by food price, food rating, restaurant rating, and restaurant open status.
- View popular foods, nearby/open restaurant offerings, and individual food details.
- Manage city, restaurant, and menu item records through Django Admin.
- Schedule the `members.tasks.crawl_snappfood` task through Celery Beat every 24 hours.

The crawler task calls `run_async_crawler()` from `members.crawler`. Check that module for the crawl implementation, external service requirements, and any applicable usage terms before running it.

## Technology

- Python and Django (the project settings specify Django 6.1.2)
- PostgreSQL
- Celery and Redis (configured as the task broker)
- Django templates for the website pages

Exact dependency pins are in `Khorakchi/requirements.txt`.

## Repository layout

```text
Khorakchi/
├── manage.py
├── requirements.txt
├── categories.txt
├── doubt_categories.txt
├── Khorakchi/          # Django project settings and entry points
└── members/            # Models, views, routes, templates, and crawler task
```

## Setup

The repository does not include a complete installation guide or a documented environment-variable configuration. The steps below describe the services the current settings expect; adjust the database credentials and settings for your environment before running the app.

### 1. Install prerequisites

- A Python version supported by the pinned packages in `Khorakchi/requirements.txt`.
- PostgreSQL, with a database available to the app. The current settings expect a database named `khorakchi_db` on `localhost:5432`.
- Redis reachable at `redis://127.0.0.1:6379/0` for Celery.

### 2. Install Python packages

From the repository root:

```bash
cd Khorakchi
python -m venv .venv
```

Activate the virtual environment, then install dependencies:

```bash
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```bash
# macOS / Linux
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure the database and secrets

Before running the application, configure PostgreSQL access in `Khorakchi/Khorakchi/settings.py` (or refactor the settings to read environment variables). The checked-in settings currently contain a hard-coded Django secret key and PostgreSQL credentials, set `DEBUG = True`, and have an empty `ALLOWED_HOSTS` list. These are development defaults, **not safe production settings**. Use private secrets, disable debug mode, and configure allowed hosts for any deployment. Do not commit real credentials.

### 4. Apply migrations and create an admin account

From the `Khorakchi/` directory:

```bash
python manage.py migrate
python manage.py createsuperuser
```

The repository tree does not show committed migration files. If `migrate` reports that the `members` app has no migrations, inspect the app and create them before applying them:

```bash
python manage.py makemigrations members
python manage.py migrate
```

### 5. Run the web application

```bash
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. Django Admin is available at `/admin/` after creating a superuser.

## Run the scheduled crawler

The project configures a Celery Beat schedule for `members.tasks.crawl_snappfood`, using Redis as its broker. With Redis running and the project dependencies/configuration ready, open separate terminals from `Khorakchi/` and start a worker and Beat scheduler:

```bash
celery -A Khorakchi worker -l info
```

```bash
celery -A Khorakchi beat -l info
```

The scheduled interval is 86,400 seconds (24 hours). Confirm the crawler implementation and its requirements in `members/crawler.py` before enabling it. Avoid running multiple Beat schedulers for the same schedule unless duplicate task dispatch is intended.

## Main application routes

| Route | Purpose |
| --- | --- |
| `/` | Home page |
| `/food-search/` | Search menu items |
| `/search-results/` | Search results page |
| `/food/<product_id>/` | Food item details |
| `/set-city/` | Set the selected city |
| `/categories/` | Browse categories |
| `/nearby-foods/` | Browse nearby/open food listings |
| `/popular-foods/` | Browse popular food listings |
| `/admin/` | Django administration |

## Data model

- **City** — source identifier, city code/title, coordinates, and ordering rank.
- **Restaurant** — source/vendor identifiers, address, city, rating, location, menu URL, open status, and crawl status/error timestamps.
- **MenuItem** — source alias, title, description, image, price, category, rating, active state, food URL, and its restaurant.

## Tests and checks

Run Django's checks and test suite from `Khorakchi/`:

```bash
python manage.py check
python manage.py test
```

These commands require the project's dependencies and may require a working database configuration.

## Notes and limitations

- The repository does not currently document a definitive supported Python version, full deployment procedure, test coverage, or crawler-specific configuration. Confirm these against the code and pinned dependencies.
- Database settings, secret management, allowed hosts, and production security settings should be reviewed before deployment.
- Follow the data source's terms and applicable laws when crawling or storing data.
