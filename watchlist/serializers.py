from rest_framework import serializers
from .models import WatchlistItem


class WatchlistSerializer(serializers.ModelSerializer):
    symbol = serializers.CharField(source="stock.symbol", read_only=True)
    company = serializers.CharField(source="stock.company", read_only=True)

    class Meta:
        model = WatchlistItem
        fields = ["id", "symbol", "company", "added_at"]
        read_only_fields = ["id", "added_at"]


class AddToWatchlistSerializer(serializers.Serializer):
    symbol = serializers.CharField(max_length=10)
