from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    cash_balance = models.DecimalField(
        max_digits=15, decimal_places=2, default=100_000.00
    )

    class Meta:
        db_table = "users"

    @property
    def portfolio_value(self):
        from services.portfolio import PortfolioService
        return PortfolioService(self).total_value()

    @property
    def holdings_value(self):
        from services.portfolio import PortfolioService
        return PortfolioService(self).holdings_value()
