# Trading Bot - Binance Futures Testnet

A simple Python trading bot that places orders on Binance Futures Testnet. It supports Market, Limit, and Stop-Limit orders with proper logging, validation, and error handling.

Built this as a clean modular project. Its not overly complex but it gets the job done well.

## Features

- **Market Orders** - buy/sell at current market price
- **Limit Orders** - buy/sell at a specific price
- **Stop-Limit Orders** - conditional orders with stop and limit prices (bonus feature)
- **Dry Run Mode** - test your orders without actually sending them
- **Retry Mechanism** - auto retries on server errors (500, 502, 503, 504)
- **Rate Limit Handling** - waits and retries when rate limited
- **.env Support** - keeps your API keys safe and separate
- **Symbol Suggestions** - quick lookup for common trading pairs
- **Order Confirmation** - asks before executing (can skip with --no-confirm)
- **Graceful Shutdown** - handles Ctrl+C cleanly
- **Performance Logging** - tracks execution time for each order

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # package init
│   ├── client.py            # binance API client with signing and retries
│   ├── orders.py            # order placement logic (market/limit/stop-limit)
│   ├── validators.py        # input validation and symbol suggestions
│   └── logging_config.py    # logging setup (file + console)
├── cli.py                   # CLI entry point (argparse)
├── tests.py                 # comprehensive test suite
├── .env.example             # template for API credentials
├── .gitignore
├── requirements.txt
├── README.md
└── logs/                    # auto created, stores daily log files
```

## Setup

### 1. Get Testnet API Keys

Go to [Binance Futures Testnet](https://testnet.binancefuture.com) and create an account. Generate your API key and secret from the API management page.

### 2. Install Dependencies

```bash
cd trading_bot
pip install -r requirements.txt
```

### 3. Configure Environment

Copy the example env file and add your keys:

```bash
cp .env.example .env
```

Then edit `.env`:

```
BINANCE_API_KEY=your_actual_api_key
BINANCE_API_SECRET=your_actual_api_secret
```

Dont commit the .env file, its already in gitignore.

## How to Run

### Market Order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Limit Order

```bash
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3000
```

### Stop-Limit Order

```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 70000 --stop-price 69500
```

### Dry Run (simulate without sending)

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --dry-run
```

### Skip Confirmation

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --no-confirm
```

### Get Symbol Suggestions

```bash
python cli.py --suggest BTC
# Output: Matching symbols: BTCUSDT
```

### Help

```bash
python cli.py --help
```

## Example Output

```
==================================================
  ORDER SUMMARY
==================================================
  Symbol:     BTCUSDT
  Side:       BUY
  Type:       MARKET
  Quantity:   0.001
==================================================

Proceed with this order? (y/n): y

✅ ORDER SUCCESS
----------------------------------------
  orderId       : 123456789
  symbol        : BTCUSDT
  side          : BUY
  type          : MARKET
  status        : FILLED
  quantity      : 0.001
  executedQty   : 0.001
  price         : 0
  avgPrice      : 68543.20
  time          : 1714590000000
----------------------------------------

⏱  Execution time: 0.342s
```

## Running Tests

```bash
python tests.py
```

Tests cover validation, dry-run orders, CLI arguments, and edge cases. They dont need API keys since they test the local logic and use dry-run mode for order flow.

## Assumptions

- Using Binance Futures Testnet (USDT-M) only, not mainnet
- All symbols are assumed to end with USDT
- Default time in force for limit orders is GTC (Good Till Cancel)
- The bot uses direct REST API calls with HMAC-SHA256 signing (not the python-binance library)
- Retry is only for server errors (5xx), not for client errors (4xx)
- Rate limit handling does a simple 1 second wait and retry
- Logs are stored daily in the logs/ folder

## Test Proof

The `logs/` directory contains log files from test runs showing:
- Market order requests and responses
- Limit order requests and responses  
- Validation errors for bad inputs
- Dry run simulations
- Execution timing

You can also run `python tests.py` to see all validations pass locally, and use `--dry-run` flag to test the full flow without needing API keys on first try.

## Tech Stack

- Python 3.x
- requests (HTTP client)
- python-dotenv (env file support)
- argparse (CLI)
- hmac + hashlib (API signing)
- logging (structured logs)
