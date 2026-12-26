from __future__ import annotations

import unittest

from portfolio_service import PortfolioService


def fake_price_fn(symbol: str) -> float:
    prices = {"AAPL": 100.0, "TSLA": 200.0, "GOOGL": 150.0}
    try:
        return prices[symbol]
    except KeyError as exc:
        raise ValueError("Unknown share symbol") from exc


class TestPortfolioService(unittest.TestCase):
    def setUp(self) -> None:
        self.service = PortfolioService(price_fn=fake_price_fn)
        self.service.create_account("alice", 1000.0)

    def test_create_account_initializes_balance_and_transactions(self) -> None:
        service = PortfolioService(price_fn=fake_price_fn)
        service.create_account("bob", 500.0)
        self.assertEqual(service.account.cash_balance, 500.0)
        self.assertEqual(service.account.total_deposits, 500.0)
        self.assertEqual(len(service.get_transactions()), 2)
        self.assertEqual(service.get_transactions()[0].transaction_type, "account_created")
        self.assertEqual(service.get_transactions()[1].transaction_type, "deposit")

    def test_create_account_rejects_invalid_inputs(self) -> None:
        service = PortfolioService(price_fn=fake_price_fn)
        with self.assertRaises(ValueError):
            service.create_account("   ", 500.0)
        with self.assertRaises(ValueError):
            service.create_account("bob", 0)

    def test_deposit_increases_balance(self) -> None:
        self.service.deposit(250.0)
        self.assertEqual(self.service.account.cash_balance, 1250.0)
        self.assertEqual(self.service.account.total_deposits, 1250.0)
        self.assertEqual(self.service.get_transactions()[-1].transaction_type, "deposit")

    def test_withdraw_decreases_balance(self) -> None:
        self.service.withdraw(200.0)
        self.assertEqual(self.service.account.cash_balance, 800.0)
        self.assertEqual(self.service.get_transactions()[-1].transaction_type, "withdrawal")

    def test_withdraw_rejects_insufficient_balance(self) -> None:
        with self.assertRaises(ValueError):
            self.service.withdraw(2000.0)

    def test_buy_shares_reduces_cash_and_increases_holdings(self) -> None:
        self.service.buy_shares("AAPL", 3)
        self.assertEqual(self.service.account.cash_balance, 700.0)
        self.assertEqual(self.service.get_holdings(), {"AAPL": 3})
        self.assertEqual(self.service.get_transactions()[-1].transaction_type, "buy")

    def test_buy_shares_normalizes_symbol(self) -> None:
        self.service.buy_shares(" aapl ", 1)
        self.assertEqual(self.service.get_holdings(), {"AAPL": 1})

    def test_buy_shares_rejects_insufficient_cash(self) -> None:
        with self.assertRaises(ValueError):
            self.service.buy_shares("TSLA", 10)

    def test_buy_shares_rejects_unknown_symbol(self) -> None:
        with self.assertRaises(ValueError):
            self.service.buy_shares("MSFT", 1)

    def test_sell_shares_increases_cash_and_reduces_holdings(self) -> None:
        self.service.buy_shares("AAPL", 2)
        self.service.sell_shares("AAPL", 2)
        self.assertEqual(self.service.account.cash_balance, 1000.0)
        self.assertEqual(self.service.get_holdings(), {})
        self.assertEqual(self.service.get_transactions()[-1].transaction_type, "sell")

    def test_sell_shares_rejects_excess_quantity(self) -> None:
        with self.assertRaises(ValueError):
            self.service.sell_shares("AAPL", 1)

    def test_sell_shares_rejects_unknown_symbol(self) -> None:
        with self.assertRaises(ValueError):
            self.service.sell_shares("MSFT", 1)

    def test_get_holdings_returns_current_holdings(self) -> None:
        self.service.buy_shares("AAPL", 1)
        self.service.buy_shares("TSLA", 2)
        self.assertEqual(self.service.get_holdings(), {"AAPL": 1, "TSLA": 2})

    def test_get_transactions_returns_history_in_order(self) -> None:
        self.service.deposit(100.0)
        self.service.withdraw(50.0)
        types = [t.transaction_type for t in self.service.get_transactions()]
        self.assertEqual(types, ["account_created", "deposit", "deposit", "withdrawal"])

    def test_get_portfolio_value_uses_current_prices(self) -> None:
        self.service.buy_shares("AAPL", 2)
        self.service.buy_shares("GOOGL", 1)
        self.assertEqual(self.service.get_portfolio_value(), 1000.0)

    def test_get_profit_loss_calculates_against_total_deposits(self) -> None:
        self.service.buy_shares("AAPL", 2)
        self.service.deposit(100.0)
        self.assertEqual(self.service.get_profit_loss(), 0.0)

    def test_get_account_summary_contains_expected_fields(self) -> None:
        self.service.buy_shares("AAPL", 1)
        summary = self.service.get_account_summary()
        self.assertEqual(summary["user_name"], "alice")
        self.assertEqual(summary["cash_balance"], 900.0)
        self.assertEqual(summary["holdings"], {"AAPL": 1})
        self.assertEqual(summary["portfolio_value"], 1000.0)
        self.assertEqual(summary["total_deposits"], 1000.0)
        self.assertEqual(summary["profit_loss"], 0.0)
        self.assertEqual(summary["transaction_count"], 3)

    def test_rejects_non_positive_amounts_and_quantities(self) -> None:
        with self.assertRaises(ValueError):
            self.service.deposit(0)
        with self.assertRaises(ValueError):
            self.service.withdraw(-1)
        with self.assertRaises(ValueError):
            self.service.buy_shares("AAPL", 0)
        with self.assertRaises(ValueError):
            self.service.sell_shares("AAPL", -2)

    def test_methods_require_existing_account(self) -> None:
        service = PortfolioService(price_fn=fake_price_fn)
        with self.assertRaises(ValueError):
            service.deposit(1)
        with self.assertRaises(ValueError):
            service.withdraw(1)
        with self.assertRaises(ValueError):
            service.buy_shares("AAPL", 1)
        with self.assertRaises(ValueError):
            service.sell_shares("AAPL", 1)
        with self.assertRaises(ValueError):
            service.get_holdings()
        with self.assertRaises(ValueError):
            service.get_transactions()
        with self.assertRaises(ValueError):
            service.get_portfolio_value()
        with self.assertRaises(ValueError):
            service.get_profit_loss()
        with self.assertRaises(ValueError):
            service.get_account_summary()


if __name__ == "__main__":
    unittest.main()
