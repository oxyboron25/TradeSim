from django.db import models


class Stock(models.Model):
    symbol = models.CharField(max_length=10, unique=True, db_index=True)
    company = models.CharField(max_length=255)
    sector = models.CharField(max_length=100, blank=True, default="")
    exchange = models.CharField(max_length=50, blank=True, default="")

    class Meta:
        db_table = "stocks"

    def __str__(self):
        return self.symbol
