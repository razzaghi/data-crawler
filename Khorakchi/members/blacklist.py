import re
from pathlib import Path
from members.normalization import normalize_text
BLACKLIST_FILE = Path(__file__).parent / "blacklist-keyword.txt"


def get_blacklist():
    if not BLACKLIST_FILE.exists():
        return set()

    with BLACKLIST_FILE.open("r", encoding="utf-8") as file:
        return {line.strip() for line in file if line.strip()}


def is_blacklisted(category_title):
    if not category_title:
        return False

    category_title = normalize_text(category_title)

    for keyword in get_blacklist():
        keyword = normalize_text(keyword)

        pattern = rf"(?<!\w){re.escape(keyword)}(?!\w)"

        if re.search(pattern, category_title):
            return True

    return False