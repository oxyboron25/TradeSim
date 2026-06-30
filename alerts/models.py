from django.db import models
from django.conf import settings


class Alert(models.Model):
    ABOVE = "ABOVE"
    BELOW = "BELOW"
    CONDITIONS = [(ABOVE, "Above"), (BELOW, "Below")]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="alerts"
    )
    stock = models.ForeignKey("stocks.Stock", on_delete=models.CASCADE)
    condition = models.CharField(max_length=5, choices=CONDITIONS)
    target_price = models.DecimalField(max_digits=12, decimal_places=4)
    triggered = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "alerts"

    def __str__(self):
        return f"{self.stock.symbol} {self.condition} {self.target_price}"
