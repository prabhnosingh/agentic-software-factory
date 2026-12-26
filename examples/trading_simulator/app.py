from __future__ import annotations

import gradio as gr

from portfolio_service import PortfolioService

service = PortfolioService()


def _summary_text() -> str:
    try:
        summary = service.get_account_summary()
        return (
            f"User: {summary['user_name']}\n"
            f"Cash Balance: {summary['cash_balance']:.2f}\n"
            f"Portfolio Value: {summary['portfolio_value']:.2f}\n"
            f"Total Deposits: {summary['total_deposits']:.2f}\n"
            f"Profit/Loss: {summary['profit_loss']:.2f}\n"
            f"Transaction Count: {summary['transaction_count']}"
        )
    except Exception:
        return "No account created yet."


def _transactions_table() -> list[list[str]]:
    try:
        return [
            [
                t.timestamp,
                t.transaction_type,
                "" if t.symbol is None else t.symbol,
                "" if t.quantity is None else str(t.quantity),
                f"{t.amount:.2f}",
                f"{t.balance_after:.2f}",
                t.notes,
            ]
            for t in service.get_transactions()
        ]
    except Exception:
        return []


def ui_create_account(user_name: str, initial_deposit: float):
    try:
        service.create_account(user_name, float(initial_deposit))
        return "Account created.", _summary_text(), service.get_holdings(), _transactions_table()
    except Exception as e:
        return f"Error: {e}", _summary_text(), service.get_holdings() if service.account else {}, _transactions_table()


def ui_deposit(amount: float):
    try:
        service.deposit(float(amount))
        return "Deposit successful.", _summary_text(), service.get_holdings(), _transactions_table()
    except Exception as e:
        return f"Error: {e}", _summary_text(), service.get_holdings() if service.account else {}, _transactions_table()


def ui_withdraw(amount: float):
    try:
        service.withdraw(float(amount))
        return "Withdrawal successful.", _summary_text(), service.get_holdings(), _transactions_table()
    except Exception as e:
        return f"Error: {e}", _summary_text(), service.get_holdings() if service.account else {}, _transactions_table()


def ui_buy(symbol: str, quantity: float):
    try:
        service.buy_shares(symbol, int(quantity))
        return "Buy successful.", _summary_text(), service.get_holdings(), _transactions_table()
    except Exception as e:
        return f"Error: {e}", _summary_text(), service.get_holdings() if service.account else {}, _transactions_table()


def ui_sell(symbol: str, quantity: float):
    try:
        service.sell_shares(symbol, int(quantity))
        return "Sell successful.", _summary_text(), service.get_holdings(), _transactions_table()
    except Exception as e:
        return f"Error: {e}", _summary_text(), service.get_holdings() if service.account else {}, _transactions_table()


with gr.Blocks() as demo:
    gr.Markdown("# Trading Simulation Account Management")

    status = gr.Markdown()
    summary = gr.Textbox(label="Account Summary", lines=6, value=_summary_text())
    holdings = gr.JSON(label="Holdings", value={})
    transactions = gr.Dataframe(
        headers=["timestamp", "type", "symbol", "quantity", "amount", "balance_after", "notes"],
        datatype=["str", "str", "str", "str", "str", "str", "str"],
        label="Transactions",
        interactive=False,
        value=_transactions_table(),
    )

    with gr.Row():
        user_name = gr.Textbox(label="User Name")
        initial_deposit = gr.Number(label="Initial Deposit", value=0)
        create_btn = gr.Button("Create Account")

    with gr.Row():
        deposit_amount = gr.Number(label="Deposit Amount", value=0)
        deposit_btn = gr.Button("Deposit")
        withdraw_btn = gr.Button("Withdraw")

    with gr.Row():
        symbol = gr.Textbox(label="Symbol")
        quantity = gr.Number(label="Quantity", value=0, precision=0)
        buy_btn = gr.Button("Buy")
        sell_btn = gr.Button("Sell")

    create_btn.click(ui_create_account, inputs=[user_name, initial_deposit], outputs=[status, summary, holdings, transactions])
    deposit_btn.click(ui_deposit, inputs=[deposit_amount], outputs=[status, summary, holdings, transactions])
    withdraw_btn.click(ui_withdraw, inputs=[deposit_amount], outputs=[status, summary, holdings, transactions])
    buy_btn.click(ui_buy, inputs=[symbol, quantity], outputs=[status, summary, holdings, transactions])
    sell_btn.click(ui_sell, inputs=[symbol, quantity], outputs=[status, summary, holdings, transactions])

if __name__ == "__main__":
    demo.launch(theme=gr.themes.Soft())
