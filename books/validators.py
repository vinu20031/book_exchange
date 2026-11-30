import re
from django.core.exceptions import ValidationError


def normalize_isbn(value):
    return re.sub(r"[\s-]", "", value or "").upper()


def validate_isbn(value):
    s = normalize_isbn(value)
    ok = False
    if re.fullmatch(r"\d{9}[\dX]", s):  # ISBN-10 checksum
        total = sum((10 - i) * (10 if c == "X" else int(c)) for i, c in enumerate(s))
        ok = total % 11 == 0
    elif re.fullmatch(r"\d{13}", s):  # ISBN-13 checksum
        total = sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(s))
        ok = total % 10 == 0
    if not ok:
        raise ValidationError("Enter a valid ISBN-10 or ISBN-13 (hyphens allowed). Check the last digit.")
