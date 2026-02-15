import re

def detect_barcode_type(code: str):
    if not code:
        return None

    code = code.strip()

    # Remove scanner prefix (very common in Zebra scanners)
    if code.startswith("]C1"):
        code = code[3:]

    # EAN-8
    if re.fullmatch(r"\d{8}", code):
        return "EAN8"

    # EAN-13
    if re.fullmatch(r"\d{13}", code):
        return "EAN13"

    # Internal Code128 (warehouse labels)
    if re.fullmatch(r"[A-Za-z0-9\-]{6,20}", code):
        return "CODE128"

    return None
