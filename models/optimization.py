# models/optimization.py

def procurement_recommendation(stock, reorder_level, risk, market_price=None):
    """
    Decide how much to order based on stock, risk, and price.
    """

    # If high spoilage risk → don't buy more
    if risk == "HIGH":
        return "DO NOT BUY"

    # If stock is below reorder level
    if stock < reorder_level:
        if market_price is not None:
            return "BUY MORE (Good Price)"
        return "BUY MORE"

    # If stock is okay but risk exists
    if risk == "MEDIUM":
        return "BUY LESS"

    return "HOLD"