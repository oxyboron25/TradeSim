from rest_framework import serializers
from .models import Alert


class AlertSerializer(serializers.ModelSerializer):
    symbol = serializers.CharField(source="stock.symbol", read_only=True)

    class Meta:
        model = Alert
        fields = ["id", "symbol", "condition", "target_price", "triggered", "created_at"]
        read_only_fields = ["id", "triggered", "created_at"]


class CreateAlertSerializer(serializers.Serializer):
    symbol = serializers.CharField(max_length=10)
    condition = serializers.ChoiceField(choices=["ABOVE", "BELOW"])
    target_price = serializers.DecimalField(max_digits=12, decimal_places=4)
