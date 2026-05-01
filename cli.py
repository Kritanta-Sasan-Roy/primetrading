import argparse
import signal
import sys
import time

from bot.client import BinanceClient
from bot.logging_config import setup_logger
from bot.orders import place_order
from bot.validators import COMMON_SYMBOLS, suggest_symbols

logger = setup_logger("cli")


def signal_handler(sig, frame):
    print("\n\nGracefully shutting down...")
    logger.info("Shutdown requested by user (Ctrl+C)")
    sys.exit(0)


signal.signal(signal.SIGINT, signal_handler)


def print_summary(args):
    print("\n" + "=" * 50)
    print("  ORDER SUMMARY")
    print("=" * 50)
    print(f"  Symbol:     {args.symbol.upper()}")
    print(f"  Side:       {args.side.upper()}")
    print(f"  Type:       {args.type.upper()}")
    print(f"  Quantity:   {args.quantity}")
    if args.price:
        print(f"  Price:      {args.price}")
    if args.stop_price:
        print(f"  Stop Price: {args.stop_price}")
    if args.dry_run:
        print("  Mode:       DRY RUN (simulated)")
    print("=" * 50)


def print_response(result):
    success = result.get("status") in ("NEW", "FILLED", "PARTIALLY_FILLED", "SIMULATED")
    print("\n" + ("[OK] ORDER SUCCESS" if success else "[FAIL] ORDER FAILED"))
    print("-" * 40)
    for key, val in result.items():
        print(f"  {key:14s}: {val}")
    print("-" * 40)


def confirm_order():
    try:
        answer = input("\nProceed with this order? (y/n): ").strip().lower()
        return answer in ("y", "yes")
    except EOFError:
        return False


def main():
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
Examples:
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3000
  python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 70000 --stop-price 69500
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --dry-run
  python cli.py --suggest BTC

Common symbols: {', '.join(COMMON_SYMBOLS[:8])}
        """
    )

    parser.add_argument("--symbol", "-s", type=str, help="Trading pair (e.g., BTCUSDT)")
    parser.add_argument("--side", type=str, choices=["BUY", "SELL", "buy", "sell"],
                        help="Order side: BUY or SELL")
    parser.add_argument("--type", "-t", type=str,
                        choices=["MARKET", "LIMIT", "STOP_LIMIT", "market", "limit", "stop_limit"],
                        help="Order type: MARKET, LIMIT, or STOP_LIMIT")
    parser.add_argument("--quantity", "-q", type=float, help="Order quantity (must be > 0)")
    parser.add_argument("--price", "-p", type=float, default=None,
                        help="Order price (required for LIMIT and STOP_LIMIT)")
    parser.add_argument("--stop-price", type=float, default=None,
                        help="Stop price (required for STOP_LIMIT)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Simulate order without sending to exchange")
    parser.add_argument("--no-confirm", action="store_true",
                        help="Skip order confirmation prompt")
    parser.add_argument("--suggest", type=str, default=None,
                        help="Get symbol suggestions (e.g., --suggest BTC)")

    args = parser.parse_args()

    # Symbol suggestions mode
    if args.suggest:
        matches = suggest_symbols(args.suggest)
        if matches:
            print(f"Matching symbols: {', '.join(matches)}")
        else:
            print(f"No symbols matching '{args.suggest}'")
        return

    # Validate required args
    if not all([args.symbol, args.side, args.type, args.quantity]):
        parser.error("--symbol, --side, --type, and --quantity are required")

    # Show summary
    print_summary(args)

    # Confirm before execution
    if not args.no_confirm and not args.dry_run:
        if not confirm_order():
            print("Order cancelled.")
            logger.info("Order cancelled by user")
            return

    # Execute order
    start = time.perf_counter()
    try:
        client = None
        if not args.dry_run:
            client = BinanceClient()
        result = place_order(
            client,
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
            dry_run=args.dry_run,
        )
        elapsed = time.perf_counter() - start
        print_response(result)
        print(f"\n>> Execution time: {elapsed:.3f}s")
        logger.info(f"Total execution time: {elapsed:.3f}s")

    except ValueError as e:
        logger.error(f"Validation error: {e}")
        print(f"\n[FAIL] Validation Error: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Order failed: {e}")
        print(f"\n[FAIL] Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
