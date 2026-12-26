from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Transaction:
    timestamp: str
    transaction_type: str
    symbol: str | None
    quantity: int | None
    amount: float
    balance_after: float
    notes: str = ""


@dataclass
class AccountState:
    user_name: str
    cash_balance: float
    total_deposits: float
    holdings: dict[str, int] = field(default_factory=dict)
    transactions: list[Transaction] = field(default_factory=list)
