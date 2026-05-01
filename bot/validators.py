import re

VALID_SIDES = ("BUY", "SELL")
VALID_ORDER_TYPES = ("MARKET", "LIMIT", "STOP_LIMIT")

COMMON_SYMBOLS = [
    "BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", "DOGEUSDT",
    "SOLUSDT", "ADAUSDT", "AVAXUSDT", "DOTUSDT", "MATICUSDT",
    "LINKUSDT", "LTCUSDT", "UNIUSDT", "ATOMUSDT", "NEARUSDT",
]


def validate_symbol(symbol: str) -> str:
    symbol = symbol.upper().strip()
    if not re.match(r"^[A-Z]{2,10}USDT$", symbol):
        raise ValueError(f"Invalid symbol '{symbol}'. Expected format like BTCUSDT")
    return symbol


def validate_side(side: str) -> str:
    side = side.upper().strip()
    if side not in VALID_SIDES:
        raise ValueError(f"Invalid side '{side}'. Must be BUY or SELL")
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.upper().strip().replace("-", "_")
    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. Must be MARKET, LIMIT, or STOP_LIMIT"
        )
    return order_type


def validate_quantity(quantity: float) -> float:
    if quantity is None or quantity <= 0:
        raise ValueError(f"Quantity must be greater than 0, got {quantity}")
    return quantity


def validate_price(price: float, order_type: str) -> float:
    if order_type in ("LIMIT", "STOP_LIMIT") and (price is None or price <= 0):
        raise ValueError(f"Price is required and must be > 0 for {order_type} orders")
    return price


def validate_stop_price(stop_price: float, order_type: str) -> float:
    if order_type == "STOP_LIMIT" and (stop_price is None or stop_price <= 0):
        raise ValueError("Stop price is required and must be > 0 for STOP_LIMIT orders")
    return stop_price


def validate_order_params(symbol, side, order_type, quantity, price=None, stop_price=None):
    """Validate all order parameters. Returns cleaned values."""
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    order_type = validate_order_type(order_type)
    quantity = validate_quantity(quantity)

    if order_type in ("LIMIT", "STOP_LIMIT"):
        validate_price(price, order_type)
    if order_type == "STOP_LIMIT":
        validate_stop_price(stop_price, order_type)

    return symbol, side, order_type, quantity, price, stop_price


def suggest_symbols(partial: str) -> list:
    """Return matching symbols for auto-suggestion."""
    partial = partial.upper().strip()
    return [s for s in COMMON_SYMBOLS if s.startswith(partial)]
