from rest_framework import serializers
from .models import Transaction


class TransactionSerializer(serializers.ModelSerializer):
    symbol = serializers.CharField(source="stock.symbol", read_only=True)

    class Meta:
        model = Transaction
        fields = ["id", "symbol", "type", "price", "quantity", "total", "timestamp"]
        read_only_fields = ["id", "total", "timestamp"]


class TradeSerializer(serializers.Serializer):
    symbol = serializers.CharField(max_length=10)
    quantity = serializers.IntegerField(min_value=1)
