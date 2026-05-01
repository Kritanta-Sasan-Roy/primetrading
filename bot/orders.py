import time

from bot.client import BinanceClient
from bot.logging_config import setup_logger
from bot.validators import validate_order_params

logger = setup_logger("orders")

ORDER_ENDPOINT = "/fapi/v1/order"


def _build_order_params(symbol, side, order_type, quantity, price=None, stop_price=None, time_in_force="GTC"):
    params = {
        "symbol": symbol,
        "side": side,
        "type": order_type if order_type != "STOP_LIMIT" else "STOP",
        "quantity": str(quantity),
    }
    if order_type in ("LIMIT", "STOP_LIMIT"):
        params["price"] = str(price)
        params["timeInForce"] = time_in_force
    if order_type == "STOP_LIMIT":
        params["stopPrice"] = str(stop_price)
    return params


def _format_response(resp):
    """Extract key fields from order response."""
    return {
        "orderId": resp.get("orderId"),
        "symbol": resp.get("symbol"),
        "side": resp.get("side"),
        "type": resp.get("type"),
        "status": resp.get("status"),
        "quantity": resp.get("origQty"),
        "executedQty": resp.get("executedQty"),
        "price": resp.get("price"),
        "avgPrice": resp.get("avgPrice", "N/A"),
        "time": resp.get("updateTime"),
    }


def place_order(client: BinanceClient, symbol, side, order_type, quantity,
                price=None, stop_price=None, dry_run=False):
    """Place an order on Binance Futures Testnet."""
    # Validate all params
    symbol, side, order_type, quantity, price, stop_price = validate_order_params(
        symbol, side, order_type, quantity, price, stop_price
    )

    params = _build_order_params(symbol, side, order_type, quantity, price, stop_price)

    logger.info(f"ORDER REQUEST | {side} {order_type} {quantity} {symbol}" +
                (f" @ {price}" if price else "") +
                (f" stop={stop_price}" if stop_price else ""))

    if dry_run:
        logger.info("[DRY RUN] Order simulated, not sent to exchange")
        return {
            "orderId": "DRY_RUN",
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "status": "SIMULATED",
            "quantity": str(quantity),
            "executedQty": "0",
            "price": str(price) if price else "MARKET",
            "avgPrice": "N/A",
            "time": int(time.time() * 1000),
        }

    start = time.perf_counter()
    resp = client.post(ORDER_ENDPOINT, params)
    elapsed = time.perf_counter() - start

    result = _format_response(resp)
    logger.info(f"ORDER RESPONSE | orderId={result['orderId']} status={result['status']} "
                f"execQty={result['executedQty']} | {elapsed:.3f}s")
    return result


def place_market_order(client, symbol, side, quantity, dry_run=False):
    return place_order(client, symbol, side, "MARKET", quantity, dry_run=dry_run)


def place_limit_order(client, symbol, side, quantity, price, dry_run=False):
    return place_order(client, symbol, side, "LIMIT", quantity, price=price, dry_run=dry_run)


def place_stop_limit_order(client, symbol, side, quantity, price, stop_price, dry_run=False):
    return place_order(client, symbol, side, "STOP_LIMIT", quantity,
                       price=price, stop_price=stop_price, dry_run=dry_run)
