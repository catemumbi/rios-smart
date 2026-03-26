# models/alerts.py

def generate_alerts(stock, reorder_level, risk):
    alerts = []
    discount = None

    # 🚨 High spoilage risk → discount
    if risk == "HIGH":
        alerts.append("HIGH RISK: Apply 30% discount immediately")
        discount = "30% OFF"

    elif risk == "MEDIUM":
        alerts.append("MEDIUM RISK: Consider 10-15% discount")
        discount = "10-15% OFF"

    # ⚠️ Low stock → restock alert
    if stock < reorder_level:
        alerts.append("LOW STOCK: Restock soon")

    # 📉 Balanced condition
    if risk == "LOW" and stock >= reorder_level:
        alerts.append("STOCK OK")

    return alerts, discount