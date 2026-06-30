from django.urls import path
from .views import market_news

urlpatterns = [
    path("", market_news, name="news"),
]
