from django.urls import path
from .views import portfolio_detail, portfolio_history

urlpatterns = [
    path("", portfolio_detail, name="portfolio"),
    path("history/", portfolio_history, name="history"),
]
