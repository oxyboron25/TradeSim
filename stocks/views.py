from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Stock
from .serializers import StockSerializer
from services.stock import StockService


@api_view(["GET"])
def search_stocks(request):
    query = request.query_params.get("q", "")
    if not query or len(query) < 1:
        return Response({"results": []})

    db_results = StockService.search_stocks_db(query)
    if db_results:
        return Response({"results": db_results})

    yahoo_results = StockService.search_stocks(query)
    return Response({"results": yahoo_results})


@api_view(["GET"])
def get_stock_price(request, symbol):
    price = StockService.get_current_price(symbol.upper())
    return Response({"symbol": symbol.upper(), "price": str(price)})


@api_view(["GET"])
def list_stocks(request):
    stocks = Stock.objects.all().order_by("symbol")[:200]
    serializer = StockSerializer(stocks, many=True)
    return Response(serializer.data)
