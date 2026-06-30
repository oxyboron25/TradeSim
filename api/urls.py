from django.urls import path, include

urlpatterns = [
    path("auth/", include("accounts.urls")),
    path("stocks/", include("stocks.urls")),
    path("portfolio/", include("portfolio.urls")),
    path("transactions/", include("transactions.urls")),
    path("watchlist/", include("watchlist.urls")),
    path("leaderboard/", include("leaderboard.urls")),
    path("news/", include("news.urls")),
    path("alerts/", include("alerts.urls")),
    path("dashboard/", include("portfolio.urls")),
]
