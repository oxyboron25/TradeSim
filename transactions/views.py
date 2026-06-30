from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Transaction
from .serializers import TransactionSerializer, TradeSerializer
from services.trading import TradingService


@api_view(["GET"])
def transaction_history(request):
    txns = Transaction.objects.filter(user=request.user).select_related("stock").order_by("-timestamp")
    page = request.query_params.get("page", 1)
    limit = request.query_params.get("limit", 50)

    start = (int(page) - 1) * int(limit)
    end = start + int(limit)
    txns_page = txns[start:end]

    serializer = TransactionSerializer(txns_page, many=True)
    return Response({
        "count": txns.count(),
        "results": serializer.data,
    })


@api_view(["POST"])
def buy_stock(request):
    serializer = TradeSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    service = TradingService(request.user)
    try:
        result = service.buy_stock(
            symbol=serializer.validated_data["symbol"],
            quantity=serializer.validated_data["quantity"],
        )
        return Response(result, status=status.HTTP_201_CREATED)
    except ValueError as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
def sell_stock(request):
    serializer = TradeSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    service = TradingService(request.user)
    try:
        result = service.sell_stock(
            symbol=serializer.validated_data["symbol"],
            quantity=serializer.validated_data["quantity"],
        )
        return Response(result, status=status.HTTP_200_OK)
    except ValueError as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
