from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from stocks.models import Stock
from .models import Alert
from .serializers import AlertSerializer, CreateAlertSerializer


@api_view(["GET", "POST"])
def alerts_view(request):
    if request.method == "GET":
        alerts = Alert.objects.filter(user=request.user).select_related("stock").order_by("-created_at")
        serializer = AlertSerializer(alerts, many=True)
        return Response(serializer.data)

    if request.method == "POST":
        serializer = CreateAlertSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        symbol = serializer.validated_data["symbol"].upper()
        stock, _ = Stock.objects.get_or_create(symbol=symbol, defaults={"company": symbol})

        alert = Alert.objects.create(
            user=request.user,
            stock=stock,
            condition=serializer.validated_data["condition"],
            target_price=serializer.validated_data["target_price"],
        )
        out = AlertSerializer(alert)
        return Response(out.data, status=status.HTTP_201_CREATED)


@api_view(["DELETE"])
def delete_alert(request, alert_id):
    try:
        alert = Alert.objects.get(id=alert_id, user=request.user)
        alert.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    except Alert.DoesNotExist:
        return Response({"error": "Alert not found"}, status=status.HTTP_404_NOT_FOUND)
