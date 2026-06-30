from decimal import Decimal
from rest_framework import serializers
from .models import Holding, PortfolioSnapshot


class HoldingSerializer(serializers.ModelSerializer):
    symbol = serializers.CharField(source="stock.symbol", read_only=True)
    company = serializers.CharField(source="stock.company", read_only=True)
    current_price = serializers.SerializerMethodField()
    current_value = serializers.SerializerMethodField()
    profit = serializers.SerializerMethodField()
    profit_percent = serializers.SerializerMethodField()

    class Meta:
        model = Holding
        fields = [
            "id", "symbol", "company", "quantity",
            "avg_buy_price", "current_price", "current_value",
            "profit", "profit_percent",
        ]

    def get_current_price(self, obj):
        from services.stock import StockService
        return str(StockService.get_current_price(obj.stock.symbol))

    def get_current_value(self, obj):
        from services.stock import StockService
        price = StockService.get_current_price(obj.stock.symbol)
        return str(price * obj.quantity)

    def get_profit(self, obj):
        from services.stock import StockService
        price = StockService.get_current_price(obj.stock.symbol)
        return str((price - obj.avg_buy_price) * obj.quantity)

    def get_profit_percent(self, obj):
        from services.stock import StockService
        price = StockService.get_current_price(obj.stock.symbol)
        if obj.avg_buy_price > 0:
            pct = ((price - obj.avg_buy_price) / obj.avg_buy_price) * 100
            return str(pct.quantize(Decimal("0.01")))
        return "0"


class PortfolioSnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = PortfolioSnapshot
        fields = ["date", "portfolio_value", "cash_balance", "holdings_value"]
