from django.db import models
from django.conf import settings


class Transaction(models.Model):
    BUY = "BUY"
    SELL = "SELL"
    TYPES = [(BUY, "Buy"), (SELL, "Sell")]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="transactions"
    )
    stock = models.ForeignKey("stocks.Stock", on_delete=models.CASCADE)
    type = models.CharField(max_length=4, choices=TYPES)
    price = models.DecimalField(max_digits=12, decimal_places=4)
    quantity = models.PositiveIntegerField()
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "transactions"
        indexes = [
            models.Index(fields=["user", "-timestamp"]),
            models.Index(fields=["stock", "-timestamp"]),
        ]

    @property
    def total(self):
        return self.price * self.quantity
