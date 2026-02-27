import re


def validate_product_name(name):
    if (
        len(name) <= 2
        or re.search(r"[0-9]", name)
        or re.search(r"[!@#$%^&*(),.?\":{}|<>]", name)
    ):
        return True


def validate_product_price(price):
    try:
        float(price)
    except:
        return True


def validate_quantity(quantity):

    try:
        qty = int(quantity)
    except Exception:
        return True

    if qty < 0:
        return True


def validate_discount(discount):
    if discount == "":
        return False
    try:
        disc = float(discount)
    except Exception:
        return True

    if disc < 0 or disc > 100:
        return True
