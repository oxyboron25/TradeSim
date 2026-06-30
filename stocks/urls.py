from django.urls import path
from .views import search_stocks, get_stock_price, list_stocks

urlpatterns = [
    path("", list_stocks, name="stocks"),
    path("search/", search_stocks, name="search"),
    path("<str:symbol>/price/", get_stock_price, name="price"),
]
