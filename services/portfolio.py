from decimal import Decimal
from datetime import date, timedelta
from django.db.models import Sum, F
from django.db.models.functions import Coalesce

from accounts.models import User
from portfolio.models import Holding, PortfolioSnapshot
from services.stock import StockService


class PortfolioService:
    def __init__(self, user: User):
        self.user = user

    def holdings_value(self) -> Decimal:
        holdings = Holding.objects.filter(user=self.user).select_related("stock")
        if not holdings:
            return Decimal("0")

        symbols = [h.stock.symbol for h in holdings]
        prices = StockService.get_prices_batch(symbols)

        total = Decimal("0")
        for h in holdings:
            price = prices.get(h.stock.symbol, Decimal("0"))
            total += price * Decimal(str(h.quantity))
        return total

    def total_value(self) -> Decimal:
        return self.user.cash_balance + self.holdings_value()

    def get_holdings_detail(self) -> list[dict]:
        holdings = Holding.objects.filter(user=self.user).select_related("stock")
        symbols = [h.stock.symbol for h in holdings]
        prices = StockService.get_prices_batch(symbols)

        results = []
        for h in holdings:
            current_price = prices.get(h.stock.symbol, Decimal("0"))
            invest = h.avg_buy_price * Decimal(str(h.quantity))
            current = current_price * Decimal(str(h.quantity))
            results.append({
                "symbol": h.stock.symbol,
                "company": h.stock.company,
                "quantity": h.quantity,
                "avg_buy_price": str(h.avg_buy_price),
                "current_price": str(current_price),
                "invested_value": str(invest),
                "current_value": str(current),
                "profit": str(current - invest),
                "profit_percent": str(
                    ((current_price - h.avg_buy_price) / h.avg_buy_price * Decimal("100")).quantize(Decimal("0.01"))
                    if h.avg_buy_price > 0 else "0"
                ),
            })
        return results

    def get_performance(self) -> dict:
        holdings_value = self.holdings_value()
        total = self.user.cash_balance + holdings_value
        initial = Decimal("100000.00")
        total_profit = total - initial
        profit_percent = (total_profit / initial * Decimal("100")).quantize(Decimal("0.01")) if initial > 0 else Decimal("0")

        return {
            "cash_balance": str(self.user.cash_balance),
            "holdings_value": str(holdings_value),
            "total_value": str(total),
            "total_profit": str(total_profit),
            "total_profit_percent": str(profit_percent),
            "initial_balance": str(initial),
        }

    def get_daily_returns(self, days: int = 30) -> list[dict]:
        cutoff = date.today() - timedelta(days=days)
        snapshots = (
            PortfolioSnapshot.objects
            .filter(user=self.user, date__gte=cutoff)
            .order_by("date")
        )
        return [
            {
                "date": s.date.isoformat(),
                "portfolio_value": str(s.portfolio_value),
                "cash_balance": str(s.cash_balance),
                "holdings_value": str(s.holdings_value),
            }
            for s in snapshots
        ]

    def get_sector_allocation(self) -> list[dict]:
        holdings = Holding.objects.filter(user=self.user).select_related("stock")
        if not holdings:
            return []

        symbols = [h.stock.symbol for h in holdings]
        prices = StockService.get_prices_batch(symbols)
        total = sum(
            prices.get(h.stock.symbol, Decimal("0")) * Decimal(str(h.quantity))
            for h in holdings
        )

        sectors: dict[str, Decimal] = {}
        for h in holdings:
            sector = h.stock.sector or "Other"
            val = prices.get(h.stock.symbol, Decimal("0")) * Decimal(str(h.quantity))
            sectors[sector] = sectors.get(sector, Decimal("0")) + val

        return [
            {
                "sector": sector,
                "value": str(val),
                "percent": str((val / total * Decimal("100")).quantize(Decimal("0.01")) if total > 0 else "0"),
            }
            for sector, val in sorted(sectors.items(), key=lambda x: -x[1])
        ]
