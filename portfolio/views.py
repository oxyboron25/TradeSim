from rest_framework.decorators import api_view
from rest_framework.response import Response
from services.portfolio import PortfolioService
from services.analytics import AnalyticsService


@api_view(["GET"])
def portfolio_detail(request):
    service = PortfolioService(request.user)
    data = {
        "holdings": service.get_holdings_detail(),
        "performance": service.get_performance(),
        "sector_allocation": service.get_sector_allocation(),
    }
    return Response(data)


@api_view(["GET"])
def portfolio_history(request):
    days = int(request.query_params.get("days", 30))
    ps = PortfolioService(request.user)
    return Response({"daily_returns": ps.get_daily_returns(days)})


@api_view(["GET"])
def dashboard(request):
    service = AnalyticsService(request.user)
    return Response(service.get_dashboard())
