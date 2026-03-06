# Iced Coffee Order Placing App

A simple Flask app where customers can:
- Select an iced coffee type.
- Customize milk, sugar, and ice levels.
- Add drinks to cart.
- Place an order and get an auto-generated order number.
- Have order details recorded in an Excel file (`data/orders.xlsx`).
- See a QR code for bank payment.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open `http://localhost:5000`.

## Notes

- Update `BANK_ACCOUNT` and `ACCOUNT_NAME` in `app.py` to your real receiving account details.
- Excel order records are stored in `data/orders.xlsx`.
