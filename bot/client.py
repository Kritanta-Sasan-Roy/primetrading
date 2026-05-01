import hashlib
import hmac
import os
import time
from urllib.parse import urlencode

import requests
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from bot.logging_config import setup_logger

load_dotenv()

logger = setup_logger("client")

DEFAULT_BASE_URL = "https://testnet.binancefuture.com"
RATE_LIMIT_COOLDOWN = 1  # seconds to wait on 429


class BinanceClient:
    def __init__(self, api_key=None, api_secret=None, base_url=None):
        self.api_key = api_key or os.getenv("BINANCE_API_KEY", "")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET", "")
        self.base_url = base_url or os.getenv("BINANCE_BASE_URL", DEFAULT_BASE_URL)

        if not self.api_key or not self.api_secret:
            raise ValueError(
                "API credentials missing. Set BINANCE_API_KEY and BINANCE_API_SECRET "
                "in .env file or environment variables."
            )

        # Session with retry mechanism
        self.session = requests.Session()
        retries = Retry(
            total=3,
            backoff_factor=0.5,
            status_forcelist=[500, 502, 503, 504],
            allowed_methods=["GET", "POST", "DELETE"],
        )
        self.session.mount("https://", HTTPAdapter(max_retries=retries))
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })
        logger.info(f"Client initialized | base_url={self.base_url}")

    def _sign(self, params: dict) -> dict:
        params["timestamp"] = int(time.time() * 1000)
        query = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode(), query.encode(), hashlib.sha256
        ).hexdigest()
        params["signature"] = signature
        return params

    def _request(self, method: str, endpoint: str, params: dict = None, signed=True):
        params = params or {}
        if signed:
            params = self._sign(params)

        url = f"{self.base_url}{endpoint}"
        logger.debug(f"REQUEST {method} {endpoint} | params={params}")

        start = time.perf_counter()
        try:
            resp = self.session.request(method, url, params=params, timeout=10)
            elapsed = time.perf_counter() - start
            logger.debug(f"RESPONSE [{resp.status_code}] in {elapsed:.3f}s | {resp.text[:500]}")

            # Rate limit handling
            if resp.status_code == 429:
                logger.warning(f"Rate limited. Waiting {RATE_LIMIT_COOLDOWN}s...")
                time.sleep(RATE_LIMIT_COOLDOWN)
                return self._request(method, endpoint, params, signed=False)

            resp.raise_for_status()
            return resp.json()

        except requests.exceptions.Timeout:
            logger.error(f"Request timeout for {endpoint}")
            raise
        except requests.exceptions.ConnectionError:
            logger.error(f"Connection failed for {endpoint}")
            raise
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error: {e} | Response: {resp.text}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            raise

    def post(self, endpoint, params=None):
        return self._request("POST", endpoint, params)

    def get(self, endpoint, params=None, signed=True):
        return self._request("GET", endpoint, params, signed=signed)

    def delete(self, endpoint, params=None):
        return self._request("DELETE", endpoint, params)
