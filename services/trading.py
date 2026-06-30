from decimal import Decimal
from django.db import transaction as db_transaction
from django.conf import settings

from accounts.models import User
from stocks.models import Stock
from portfolio.models import Holding
from transactions.models import Transaction
from services.stock import StockService


class TradingService:
    INSUFFICIENT_BALANCE = "Insufficient cash balance"
    INSUFFICIENT_HOLDINGS = "Insufficient holdings"
    STOCK_NOT_FOUND = "Stock not found"
    INVALID_QUANTITY = "Quantity must be positive"

    def __init__(self, user: User):
        self.user = user

    def buy_stock(self, symbol: str, quantity: int) -> dict:
        if quantity <= 0:
            raise ValueError(self.INVALID_QUANTITY)

        stock = self._resolve_stock(symbol)
        price = StockService.get_current_price(symbol)
        total_cost = price * Decimal(str(quantity))

        if self.user.cash_balance < total_cost:
            raise ValueError(self.INSUFFICIENT_BALANCE)

        with db_transaction.atomic():
            self.user.cash_balance -= total_cost
            self.user.save(update_fields=["cash_balance"])

            holding, created = Holding.objects.select_for_update().get_or_create(
                user=self.user,
                stock=stock,
                defaults={"quantity": quantity, "avg_buy_price": price},
            )

            if not created:
                total_shares = holding.quantity + quantity
                total_cost_basis = (holding.avg_buy_price * Decimal(str(holding.quantity))) + (price * Decimal(str(quantity)))
                holding.avg_buy_price = total_cost_basis / Decimal(str(total_shares))
                holding.quantity = total_shares
                holding.save(update_fields=["quantity", "avg_buy_price"])

            Transaction.objects.create(
                user=self.user,
                stock=stock,
                type=Transaction.BUY,
                price=price,
                quantity=quantity,
            )

        return {
            "symbol": symbol,
            "quantity": quantity,
            "price": str(price),
            "total": str(total_cost),
            "remaining_balance": str(self.user.cash_balance),
        }

    def sell_stock(self, symbol: str, quantity: int) -> dict:
        if quantity <= 0:
            raise ValueError(self.INVALID_QUANTITY)

        stock = self._resolve_stock(symbol)
        price = StockService.get_current_price(symbol)

        with db_transaction.atomic():
            try:
                holding = Holding.objects.select_for_update().get(
                    user=self.user, stock=stock
                )
            except Holding.DoesNotExist:
                raise ValueError(self.INSUFFICIENT_HOLDINGS)

            if holding.quantity < quantity:
                raise ValueError(self.INSUFFICIENT_HOLDINGS)

            total_revenue = price * Decimal(str(quantity))

            holding.quantity -= quantity
            if holding.quantity == 0:
                holding.delete()
            else:
                holding.save(update_fields=["quantity"])

            self.user.cash_balance += total_revenue
            self.user.save(update_fields=["cash_balance"])

            Transaction.objects.create(
                user=self.user,
                stock=stock,
                type=Transaction.SELL,
                price=price,
                quantity=quantity,
            )

        return {
            "symbol": symbol,
            "quantity": quantity,
            "price": str(price),
            "total": str(total_revenue),
            "remaining_balance": str(self.user.cash_balance),
        }

    def _resolve_stock(self, symbol: str) -> Stock:
        try:
            return Stock.objects.get(symbol=symbol.upper())
        except Stock.DoesNotExist:
            try:
                import yfinance as yf
                info = yf.Ticker(symbol.upper()).info
                name = info.get("longName") or info.get("shortName") or symbol.upper()
                sector = info.get("sector", "")
                exchange = info.get("exchange", "")
                stock = Stock.objects.create(
                    symbol=symbol.upper(),
                    company=name,
                    sector=sector,
                    exchange=exchange,
                )
                return stock
            except Exception:
                raise ValueError(self.STOCK_NOT_FOUND)
