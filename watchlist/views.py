from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from stocks.models import Stock
from .models import WatchlistItem
from .serializers import WatchlistSerializer, AddToWatchlistSerializer


@api_view(["GET", "POST", "DELETE"])
def watchlist_view(request):
    if request.method == "GET":
        items = WatchlistItem.objects.filter(user=request.user).select_related("stock").order_by("-added_at")
        serializer = WatchlistSerializer(items, many=True)
        return Response(serializer.data)

    if request.method == "POST":
        serializer = AddToWatchlistSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        symbol = serializer.validated_data["symbol"].upper()
        stock, _ = Stock.objects.get_or_create(symbol=symbol, defaults={"company": symbol})
        item, created = WatchlistItem.objects.get_or_create(user=request.user, stock=stock)
        if not created:
            return Response({"message": "Already in watchlist"}, status=status.HTTP_200_OK)

        out = WatchlistSerializer(item)
        return Response(out.data, status=status.HTTP_201_CREATED)

    if request.method == "DELETE":
        serializer = AddToWatchlistSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        symbol = serializer.validated_data["symbol"].upper()
        deleted, _ = WatchlistItem.objects.filter(
            user=request.user, stock__symbol=symbol
        ).delete()
        if deleted:
            return Response(status=status.HTTP_204_NO_CONTENT)
        return Response({"error": "Not in watchlist"}, status=status.HTTP_404_NOT_FOUND)
