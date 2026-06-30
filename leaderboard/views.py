from rest_framework.decorators import api_view
from rest_framework.response import Response
from services.analytics import AnalyticsService


@api_view(["GET"])
def leaderboard_view(request):
    service = AnalyticsService(request.user)
    data = service.get_leaderboard()
    user_rank = next(
        (r for r in data if r["username"] == request.user.username), None
    )

    return Response({
        "leaderboard": data[:100],
        "your_rank": user_rank,
    })
