from django.db import models
from django.conf import settings


class WatchlistItem(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="watchlist"
    )
    stock = models.ForeignKey("stocks.Stock", on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "watchlist"
        unique_together = [("user", "stock")]

    def __str__(self):
        return f"{self.user.username} - {self.stock.symbol}"
