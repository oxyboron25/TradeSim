from django.db import models
from django.conf import settings


class Holding(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="holdings"
    )
    stock = models.ForeignKey("stocks.Stock", on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=0)
    avg_buy_price = models.DecimalField(max_digits=12, decimal_places=4, default=0)

    class Meta:
        db_table = "holdings"
        unique_together = [("user", "stock")]
        indexes = [
            models.Index(fields=["user", "stock"]),
        ]

    @property
    def current_value(self):
        from services.stock import StockService
        price = StockService.get_current_price(self.stock.symbol)
        return price * self.quantity

    @property
    def profit(self):
        from services.stock import StockService
        price = StockService.get_current_price(self.stock.symbol)
        return (price - self.avg_buy_price) * self.quantity


class PortfolioSnapshot(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="snapshots"
    )
    date = models.DateField(db_index=True)
    portfolio_value = models.DecimalField(max_digits=15, decimal_places=2)
    cash_balance = models.DecimalField(max_digits=15, decimal_places=2)
    holdings_value = models.DecimalField(max_digits=15, decimal_places=2)

    class Meta:
        db_table = "portfolio_snapshots"
        unique_together = [("user", "date")]
        indexes = [
            models.Index(fields=["user", "date"]),
        ]
