# models/prediction.py
from datetime import date

def spoilage_risk(expiry_date, stock_quantity):
    """
    Compute spoilage risk based on expiry date and stock quantity.
    Returns: "LOW", "MEDIUM", "HIGH"
    """
    if expiry_date is None:
        return "LOW"  # no expiry set

    days_left = (expiry_date - date.today()).days

    if days_left <= 1 and stock_quantity > 10:
        return "HIGH"
    elif days_left <= 2:
        return "MEDIUM"
    else:
        return "LOW"