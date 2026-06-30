from decimal import Decimal
from datetime import date, timedelta
from django.db.models import Sum, Count, Q
from accounts.models import User
from transactions.models import Transaction
from portfolio.models import PortfolioSnapshot
from services.stock import StockService


class AnalyticsService:
    def __init__(self, user: User):
        self.user = user

    def get_dashboard(self) -> dict:
        from services.portfolio import PortfolioService
        ps = PortfolioService(self.user)

        holdings_count = self.user.holdings.count()
        transactions_today = Transaction.objects.filter(
            user=self.user,
            timestamp__date=date.today(),
        ).count()

        recent_trades = (
            Transaction.objects
            .filter(user=self.user)
            .select_related("stock")
            .order_by("-timestamp")[:10]
        )

        return {
            "portfolio": ps.get_performance(),
            "holdings_count": holdings_count,
            "transactions_today": transactions_today,
            "recent_trades": [
                {
                    "symbol": t.stock.symbol,
                    "type": t.type,
                    "price": str(t.price),
                    "quantity": t.quantity,
                    "total": str(t.total),
                    "timestamp": t.timestamp.isoformat(),
                }
                for t in recent_trades
            ],
        }

    def get_leaderboard(self) -> list[dict]:
        from services.portfolio import PortfolioService

        users = User.objects.filter(is_superuser=False)
        rankings = []
        for u in users:
            ps = PortfolioService(u)
            total = ps.total_value()
            rankings.append({
                "username": u.username,
                "total_value": str(total),
            })

        rankings.sort(key=lambda x: -Decimal(x["total_value"]))
        for i, r in enumerate(rankings, 1):
            r["rank"] = i

        return rankings[:100]

    def get_portfolio_history(self, days: int = 30) -> dict:
        from services.portfolio import PortfolioService
        ps = PortfolioService(self.user)
        return {
            "daily_returns": ps.get_daily_returns(days),
            "holdings": ps.get_holdings_detail(),
            "sector_allocation": ps.get_sector_allocation(),
        }
