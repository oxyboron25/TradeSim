from django.urls import path
from .views import transaction_history, buy_stock, sell_stock

urlpatterns = [
    path("", transaction_history, name="history"),
    path("buy/", buy_stock, name="buy"),
    path("sell/", sell_stock, name="sell"),
]
