from pathlib import Path

BLACKLIST_FILE = Path(__file__).parent / "blacklist.txt"


def get_blacklist():
    if not BLACKLIST_FILE.exists():
        return set()

    with BLACKLIST_FILE.open("r", encoding="utf-8") as file:
        return {line.strip() for line in file if line.strip()}


def is_blacklisted(category_title):
    if not category_title:
        return False

    return category_title.strip() in get_blacklist()
