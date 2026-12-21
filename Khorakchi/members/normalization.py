import re
import unicodedata


PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
ARABIC_DIGITS = "٠١٢٣٤٥٦٧٨٩"
ENGLISH_DIGITS = "0123456789"

DIGIT_TRANSLATION = str.maketrans(
    PERSIAN_DIGITS + ARABIC_DIGITS,
    ENGLISH_DIGITS * 2
)


def normalize_text(value):
    if not value:
        return ""

    value = str(value)

    # Normalize Unicode characters
    value = unicodedata.normalize("NFKC", value)

    # Unify Arabic and Persian characters
    value = value.replace("ي", "ی")
    value = value.replace("ى", "ی")
    value = value.replace("ك", "ک")

    # Unify digits
    value = value.translate(DIGIT_TRANSLATION)

    # Remove diacritics
    value = re.sub(r"[\u064B-\u065F\u0670]", "", value)

    # Unify whitespace and half-spaces
    value = re.sub(r"[\s\u200c]+", " ", value)

    # Remove unnecessary punctuation
    value = re.sub(r"[^\w\s]", " ", value)

    # Remove extra spaces
    value = re.sub(r"\s+", " ", value).strip()

    return value


def normalize_category(category_title):
    return normalize_text(category_title)


def normalize_product(product_title):
    return normalize_text(product_title)
