import logging
from decimal import Decimal
from datetime import date
from celery import shared_task
from django.core.cache import cache

logger = logging.getLogger(__name__)


@shared_task
def sync_stock_prices():
    """Fetch and cache prices for all stocks in the database every minute."""
    from stocks.models import Stock
    from services.stock import StockService

    symbols = list(Stock.objects.values_list("symbol", flat=True))
    if not symbols:
        logger.info("No stocks to sync")
        return

    logger.info("Syncing prices for %d stocks", len(symbols))
    prices = StockService.get_prices_batch(symbols)
    logger.info("Synced %d prices", len(prices))

    return {"synced": len(prices)}


@shared_task
def take_portfolio_snapshots():
    """Record daily portfolio snapshots for all users at midnight."""
    from accounts.models import User
    from portfolio.models import PortfolioSnapshot
    from services.portfolio import PortfolioService

    today = date.today()
    count = 0

    for user in User.objects.iterator():
        try:
            ps = PortfolioService(user)
            holdings_val = ps.holdings_value()
            total = user.cash_balance + holdings_val

            PortfolioSnapshot.objects.update_or_create(
                user=user,
                date=today,
                defaults={
                    "portfolio_value": total,
                    "cash_balance": user.cash_balance,
                    "holdings_value": holdings_val,
                },
            )
            count += 1
        except Exception as e:
            logger.error("Snapshot failed for %s: %s", user.username, e)

    logger.info("Created %d portfolio snapshots", count)
    return {"snapshots": count}


@shared_task
def check_price_alerts():
    """Check and trigger price alerts for all users."""
    from alerts.models import Alert
    from services.stock import StockService

    triggered = 0
    alerts = Alert.objects.filter(triggered=False).select_related("stock")

    for alert in alerts:
        try:
            price = StockService.get_current_price(alert.stock.symbol)
            if price == 0:
                continue

            should_trigger = (
                (alert.condition == Alert.ABOVE and price >= alert.target_price)
                or (alert.condition == Alert.BELOW and price <= alert.target_price)
            )

            if should_trigger:
                alert.triggered = True
                alert.save(update_fields=["triggered"])
                triggered += 1
                logger.info(
                    "Alert triggered: %s %s %s (current: %s)",
                    alert.stock.symbol, alert.condition, alert.target_price, price,
                )
        except Exception as e:
            logger.error("Alert check failed for %s: %s", alert.id, e)

    return {"triggered": triggered}
