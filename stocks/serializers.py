from rest_framework import serializers
from .models import Stock


class StockSerializer(serializers.ModelSerializer):
    class Meta:
        model = Stock
        fields = ["id", "symbol", "company", "sector", "exchange"]


class StockPriceSerializer(serializers.Serializer):
    symbol = serializers.CharField()
    price = serializers.DecimalField(max_digits=12, decimal_places=4)


class StockSearchSerializer(serializers.Serializer):
    symbol = serializers.CharField()
    company = serializers.CharField()
    exchange = serializers.CharField()
