from __future__ import annotations

from datetime import datetime
from pathlib import Path
import io
import base64

from flask import Flask, jsonify, render_template, request
from openpyxl import Workbook, load_workbook
import qrcode

app = Flask(__name__)

DATA_DIR = Path("data")
ORDERS_FILE = DATA_DIR / "orders.xlsx"
BANK_ACCOUNT = "123-456-789"
ACCOUNT_NAME = "Iced Coffee Shop"

COFFEE_TYPES = [
    "Iced Americano",
    "Iced Latte",
    "Iced Mocha",
    "Iced Caramel Macchiato",
    "Iced Vanilla Cold Brew",
]


def _ensure_orders_file() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if ORDERS_FILE.exists():
        return

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Orders"
    sheet.append(
        [
            "Order Number",
            "Created At",
            "Customer Name",
            "Coffee Type",
            "Milk (%)",
            "Sugar (tsp)",
            "Ice (%)",
            "Quantity",
            "Unit Price",
            "Line Total",
            "Order Total",
        ]
    )
    workbook.save(ORDERS_FILE)


def _next_order_number() -> str:
    _ensure_orders_file()
    workbook = load_workbook(ORDERS_FILE)
    sheet = workbook["Orders"]
    sequence = sheet.max_row
    today = datetime.now().strftime("%Y%m%d")
    return f"IC-{today}-{sequence:04d}"


def _to_int(value: str | int | float, default: int = 0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _build_payment_qr(order_number: str, amount: float) -> str:
    payload = (
        f"BANK:{BANK_ACCOUNT}\n"
        f"ACCOUNT_NAME:{ACCOUNT_NAME}\n"
        f"ORDER:{order_number}\n"
        f"AMOUNT:{amount:.2f}"
    )
    qr = qrcode.QRCode(box_size=6, border=2)
    qr.add_data(payload)
    qr.make(fit=True)

    image = qr.make_image(fill_color="black", back_color="white")
    image_buffer = io.BytesIO()
    image.save(image_buffer, format="PNG")
    return base64.b64encode(image_buffer.getvalue()).decode("utf-8")


def _validate_item(item: dict) -> dict:
    coffee_type = item.get("coffee_type", "")
    if coffee_type not in COFFEE_TYPES:
        raise ValueError(f"Unsupported coffee type: {coffee_type}")

    quantity = max(1, _to_int(item.get("quantity"), 1))
    milk = min(100, max(0, _to_int(item.get("milk"), 30)))
    sugar = min(10, max(0, _to_int(item.get("sugar"), 2)))
    ice = min(100, max(0, _to_int(item.get("ice"), 60)))
    unit_price = float(item.get("unit_price", 4.5))

    return {
        "coffee_type": coffee_type,
        "quantity": quantity,
        "milk": milk,
        "sugar": sugar,
        "ice": ice,
        "unit_price": unit_price,
        "line_total": round(quantity * unit_price, 2),
    }


def _save_order(order_number: str, customer_name: str, items: list[dict], order_total: float) -> None:
    _ensure_orders_file()
    workbook = load_workbook(ORDERS_FILE)
    sheet = workbook["Orders"]

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for item in items:
        sheet.append(
            [
                order_number,
                timestamp,
                customer_name,
                item["coffee_type"],
                item["milk"],
                item["sugar"],
                item["ice"],
                item["quantity"],
                item["unit_price"],
                item["line_total"],
                order_total,
            ]
        )

    workbook.save(ORDERS_FILE)


@app.get("/")
def home():
    return render_template(
        "index.html",
        coffee_types=COFFEE_TYPES,
        bank_account=BANK_ACCOUNT,
        account_name=ACCOUNT_NAME,
    )


@app.post("/api/orders")
def create_order():
    payload = request.get_json(silent=True) or {}

    customer_name = (payload.get("customer_name") or "Walk-in Customer").strip()
    incoming_items = payload.get("items")
    if not isinstance(incoming_items, list) or not incoming_items:
        return jsonify({"error": "Cart is empty. Add at least one drink."}), 400

    try:
        validated_items = [_validate_item(item) for item in incoming_items]
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    order_total = round(sum(item["line_total"] for item in validated_items), 2)
    order_number = _next_order_number()

    _save_order(order_number, customer_name, validated_items, order_total)
    qr_base64 = _build_payment_qr(order_number, order_total)

    return jsonify(
        {
            "order_number": order_number,
            "customer_name": customer_name,
            "items": validated_items,
            "order_total": order_total,
            "bank_account": BANK_ACCOUNT,
            "account_name": ACCOUNT_NAME,
            "qr_base64": qr_base64,
        }
    )


if __name__ == "__main__":
    _ensure_orders_file()
    app.run(host="0.0.0.0", port=5000, debug=True)
