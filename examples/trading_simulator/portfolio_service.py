from __future__ import annotations

from datetime import datetime
from typing import Any, Callable

from models import AccountState, Transaction
from share_price_provider import get_share_price


class PortfolioService:
    def __init__(self, price_fn: Callable[[str], float] = get_share_price):
        self.price_fn = price_fn
        self.account: AccountState | None = None

    def create_account(self, user_name: str, initial_deposit: float) -> None:
        if self.account is not None:
            raise ValueError("Account already exists")
        if not user_name or not user_name.strip():
            raise ValueError("Account name must not be empty")
        self._validate_positive_amount(initial_deposit)
        self.account = AccountState(
            user_name=user_name.strip(),
            cash_balance=initial_deposit,
            total_deposits=initial_deposit,
        )
        self._record_transaction("account_created", None, None, 0.0, "Account created")
        self._record_transaction("deposit", None, None, initial_deposit, "Initial deposit")

    def deposit(self, amount: float) -> None:
        account = self._require_account()
        self._validate_positive_amount(amount)
        account.cash_balance += amount
        account.total_deposits += amount
        self._record_transaction("deposit", None, None, amount, "Deposit")

    def withdraw(self, amount: float) -> None:
        account = self._require_account()
        self._validate_positive_amount(amount)
        if amount > account.cash_balance:
            raise ValueError("Insufficient cash balance")
        account.cash_balance -= amount
        self._record_transaction("withdrawal", None, None, amount, "Withdrawal")

    def buy_shares(self, symbol: str, quantity: int) -> None:
        account = self._require_account()
        self._validate_positive_quantity(quantity)
        price = self._get_price(symbol)
        cost = price * quantity
        if cost > account.cash_balance:
            raise ValueError("Insufficient cash balance")
        account.cash_balance -= cost
        symbol = symbol.strip().upper()
        account.holdings[symbol] = account.holdings.get(symbol, 0) + quantity
        self._record_transaction("buy", symbol, quantity, cost, f"Bought {quantity} shares at {price}")

    def sell_shares(self, symbol: str, quantity: int) -> None:
        account = self._require_account()
        self._validate_positive_quantity(quantity)
        symbol = symbol.strip().upper()
        self._get_price(symbol)
        held = account.holdings.get(symbol, 0)
        if quantity > held:
            raise ValueError("Insufficient shares to sell")
        price = self._get_price(symbol)
        proceeds = price * quantity
        account.cash_balance += proceeds
        remaining = held - quantity
        if remaining:
            account.holdings[symbol] = remaining
        else:
            account.holdings.pop(symbol, None)
        self._record_transaction("sell", symbol, quantity, proceeds, f"Sold {quantity} shares at {price}")

    def get_holdings(self) -> dict[str, int]:
        account = self._require_account()
        return dict(account.holdings)

    def get_transactions(self) -> list[Transaction]:
        account = self._require_account()
        return list(account.transactions)

    def get_portfolio_value(self) -> float:
        account = self._require_account()
        value = account.cash_balance
        for symbol, quantity in account.holdings.items():
            value += self._get_price(symbol) * quantity
        return value

    def get_profit_loss(self) -> float:
        account = self._require_account()
        return self.get_portfolio_value() - account.total_deposits

    def get_account_summary(self) -> dict[str, Any]:
        account = self._require_account()
        return {
            "user_name": account.user_name,
            "cash_balance": account.cash_balance,
            "holdings": dict(account.holdings),
            "portfolio_value": self.get_portfolio_value(),
            "total_deposits": account.total_deposits,
            "profit_loss": self.get_profit_loss(),
            "transaction_count": len(account.transactions),
        }

    def _require_account(self) -> AccountState:
        if self.account is None:
            raise ValueError("Account does not exist")
        return self.account

    def _validate_positive_amount(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Amount must be positive")

    def _validate_positive_quantity(self, quantity: int) -> None:
        if not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Quantity must be a positive integer")

    def _record_transaction(
        self,
        transaction_type: str,
        symbol: str | None,
        quantity: int | None,
        amount: float,
        notes: str = "",
    ) -> None:
        account = self._require_account()
        account.transactions.append(
            Transaction(
                timestamp=self._format_timestamp(),
                transaction_type=transaction_type,
                symbol=symbol,
                quantity=quantity,
                amount=amount,
                balance_after=account.cash_balance,
                notes=notes,
            )
        )

    def _get_price(self, symbol: str) -> float:
        symbol = symbol.strip().upper()
        if not symbol:
            raise ValueError("Unknown share symbol")
        return self.price_fn(symbol)

    def _format_timestamp(self) -> str:
        return datetime.now().isoformat(timespec="seconds")
