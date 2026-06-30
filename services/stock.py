import json
import logging
import threading
import time
from decimal import Decimal
from django.core.cache import cache
from django.conf import settings

logger = logging.getLogger(__name__)

_lock = threading.Lock()
_last_call_ts = 0.0


class StockService:
    CACHE_PREFIX = "stock_price:"
    SEARCH_CACHE_PREFIX = "stock_search:"

    @classmethod
    def get_current_price(cls, symbol: str) -> Decimal:
        cache_key = f"{cls.CACHE_PREFIX}{symbol}"
        cached = cache.get(cache_key)
        if cached is not None:
            return Decimal(str(cached))

        price = cls._fetch_price(symbol)
        cache.set(cache_key, float(price), settings.STOCK_PRICE_CACHE_TTL)
        return price

    @classmethod
    def get_prices_batch(cls, symbols: list[str]) -> dict[str, Decimal]:
        result = {}
        uncached = []

        for sym in symbols:
            cached = cache.get(f"{cls.CACHE_PREFIX}{sym}")
            if cached is not None:
                result[sym] = Decimal(str(cached))
            else:
                uncached.append(sym)

        if uncached:
            batch = cls._fetch_prices_batch(uncached)
            for sym, price in batch.items():
                cache.set(f"{cls.CACHE_PREFIX}{sym}", float(price), settings.STOCK_PRICE_CACHE_TTL)
            result.update(batch)

        return result

    @classmethod
    def search_stocks(cls, query: str) -> list[dict]:
        cache_key = f"{cls.SEARCH_CACHE_PREFIX}{query}"
        cached = cache.get(cache_key)
        if cached is not None:
            return json.loads(cached)

        results = cls._search_yahoo(query)
        cache.set(cache_key, json.dumps(results), 3600)
        return results

    @classmethod
    def search_stocks_db(cls, query: str) -> list[dict]:
        from stocks.models import Stock
        qs = Stock.objects.filter(symbol__icontains=query) | Stock.objects.filter(company__icontains=query)
        return [{"symbol": s.symbol, "company": s.company, "exchange": s.exchange} for s in qs[:20]]

    @classmethod
    def _rate_limit(cls):
        global _last_call_ts
        with _lock:
            now = time.time()
            elapsed = now - _last_call_ts
            min_interval = settings.YFINANCE_RATE_LIMIT_PERIOD / settings.YFINANCE_RATE_LIMIT_CALLS
            if elapsed < min_interval:
                time.sleep(min_interval - elapsed)
            _last_call_ts = time.time()

    @classmethod
    def _fetch_price(cls, symbol: str) -> Decimal:
        cls._rate_limit()
        try:
            import yfinance as yf
            ticker = yf.Ticker(symbol)
            data = ticker.history(period="1d", interval="1m")
            if not data.empty:
                return Decimal(str(round(float(data["Close"].iloc[-1]), 4)))
            info = ticker.info
            price = info.get("regularMarketPrice") or info.get("currentPrice") or info.get("previousClose")
            if price:
                return Decimal(str(round(float(price), 4)))
        except Exception as e:
            logger.warning("Failed to fetch price for %s: %s", symbol, e)

        return cls._fallback_price(symbol)

    @classmethod
    def _fetch_prices_batch(cls, symbols: list[str]) -> dict[str, Decimal]:
        cls._rate_limit()
        result = {}
        try:
            import yfinance as yf
            batch = yf.download(" ".join(symbols), period="1d", interval="1m", group_by="ticker")
            for sym in symbols:
                try:
                    if len(symbols) == 1:
                        price = Decimal(str(round(float(batch["Close"].iloc[-1]), 4)))
                    else:
                        price = Decimal(str(round(float(batch[sym]["Close"].iloc[-1]), 4)))
                    result[sym] = price
                except Exception:
                    result[sym] = cls._fallback_price(sym)
        except Exception as e:
            logger.warning("Batch fetch failed: %s", e)
            for sym in symbols:
                result[sym] = cls._fallback_price(sym)

        return result

    @classmethod
    def _search_yahoo(cls, query: str) -> list[dict]:
        try:
            import yfinance as yf
            results = yf.Search(query).quotes or []
            return [
                {"symbol": r.get("symbol"), "company": r.get("shortname", r.get("longname", "")), "exchange": r.get("exchange", "")}
                for r in results[:10] if r.get("symbol")
            ]
        except Exception as e:
            logger.warning("Search failed for %s: %s", query, e)
            return []

    @classmethod
    def _fallback_price(cls, symbol: str) -> Decimal:
        try:
            import yfinance as yf
            ticker = yf.Ticker(symbol)
            info = ticker.info
            price = info.get("previousClose") or info.get("regularMarketPreviousClose")
            if price:
                return Decimal(str(round(float(price), 4)))
        except Exception:
            pass
        return Decimal("0")
