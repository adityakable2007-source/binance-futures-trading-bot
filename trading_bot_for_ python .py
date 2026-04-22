import argparse
import logging
import os
from dotenv import load_dotenv
from binance.client import Client
import pandas as pd

# =========================
# SETUP LOGGING
# =========================
logging.basicConfig(
    filename="trading_bot.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

# =========================
# LOAD API KEYS
# =========================
load_dotenv()
API_KEY = os.getenv("API_KEY")
API_SECRET = os.getenv("API_SECRET")

if not API_KEY or not API_SECRET:
    raise RuntimeError(
        "API_KEY / API_SECRET not found. Add them to your .env file."
    )

# Use testnet=True so the python-binance library points to the
# Binance Futures testnet endpoints. Overriding client.FUTURES_URL
# manually does NOT reliably switch all internal endpoints.
client = Client(API_KEY, API_SECRET, testnet=True)

# =========================
# VALIDATORS
# =========================
def validate_side(side):
    if side not in ["BUY", "SELL"]:
        raise ValueError("Side must be BUY or SELL")

def validate_type(order_type):
    if order_type not in ["MARKET", "LIMIT"]:
        raise ValueError("Type must be MARKET or LIMIT")

def validate_quantity(qty):
    try:
        q = float(qty)
    except (TypeError, ValueError):
        raise ValueError("Quantity must be a number")
    if q <= 0:
        raise ValueError("Quantity must be > 0")

def validate_price(price, order_type):
    if order_type == "LIMIT":
        if price is None:
            raise ValueError("Price required for LIMIT order")
        try:
            p = float(price)
        except (TypeError, ValueError):
            raise ValueError("Invalid price")
        if p <= 0:
            raise ValueError("Invalid price")

# =========================
# STRATEGY FUNCTIONS
# =========================
def get_klines(symbol, interval="15m", limit=50):
    data = client.futures_klines(symbol=symbol, interval=interval, limit=limit)
    if not data:
        raise RuntimeError(f"No kline data returned for {symbol} {interval}")
    df = pd.DataFrame(data, columns=[
        'time', 'open', 'high', 'low', 'close', 'volume',
        'ct', 'qav', 'trades', 'tb', 'tq', 'ignore'
    ])
    df[['open', 'high', 'low', 'close', 'volume']] = df[
        ['open', 'high', 'low', 'close', 'volume']
    ].astype(float)
    return df

def get_trend(symbol):
    df = get_klines(symbol, "4h", 3)
    return "BULLISH" if df['close'].iloc[-2] > df['close'].iloc[-3] else "BEARISH"

def calculate_vwap(df):
    return (df['close'] * df['volume']).sum() / df['volume'].sum()

def get_levels(df):
    support = df['low'].min()
    resistance = df['high'].max()
    return support, resistance

def is_bullish(df):
    return df['close'].iloc[-2] > df['open'].iloc[-2]

def is_bearish(df):
    return df['close'].iloc[-2] < df['open'].iloc[-2]

def generate_signal(symbol):
    df = get_klines(symbol, "15m", 50)

    trend = get_trend(symbol)
    vwap = calculate_vwap(df)
    support, resistance = get_levels(df)

    price = df['close'].iloc[-1]

    if trend == "BULLISH" and price > resistance and price > vwap and is_bullish(df):
        return "BUY", price, support, resistance

    if trend == "BEARISH" and price < support and price < vwap and is_bearish(df):
        return "SELL", price, support, resistance

    return None, price, support, resistance

# =========================
# ORDER FUNCTION
# =========================
def place_order(symbol, side, order_type, quantity, price=None):
    try:
        logging.info(
            f"[REQUEST] {symbol} | {side} | {order_type} | qty={quantity} | price={price}"
        )

        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": float(quantity),
        }

        if order_type == "LIMIT":
            params["price"] = float(price)
            params["timeInForce"] = "GTC"

        response = client.futures_create_order(**params)
        logging.info(f"[RESPONSE] {response}")
        return response

    except Exception:
        logging.exception("Order failed")
        raise

# =========================
# MAIN CLI
# =========================
def main():
    parser = argparse.ArgumentParser(description="Binance Futures Testnet Bot")

    parser.add_argument("--symbol", required=True)
    parser.add_argument("--side", required=True)
    parser.add_argument("--type", required=True)
    parser.add_argument("--quantity", required=True)
    parser.add_argument("--price")

    args = parser.parse_args()

    # Normalize inputs so 'buy' / 'market' don't fail validation
    symbol = args.symbol.upper()
    side = args.side.upper()
    order_type = args.type.upper()

    try:
        # Validation
        validate_side(side)
        validate_type(order_type)
        validate_quantity(args.quantity)
        validate_price(args.price, order_type)

        # Strategy output
        signal, market_price, support, resistance = generate_signal(symbol)

        print("\nSTRATEGY ANALYSIS")
        print(f"Signal      : {signal}")
        print(f"Market Price: {market_price}")
        print(f"Support     : {support}")
        print(f"Resistance  : {resistance}")

        # Order Request
        print("\n========== ORDER REQUEST ==========")
        print(f"Symbol     : {symbol}")
        print(f"Side       : {side}")
        print(f"Type       : {order_type}")
        print(f"Quantity   : {args.quantity}")
        print(f"Price      : {args.price}")

        order = place_order(symbol, side, order_type, args.quantity, args.price)

        # Order Response
        avg_price = order.get('avgPrice', 'N/A')
        if avg_price in ('0', '0.00000000'):
            avg_price = 'N/A (not yet filled)'

        print("\n========== ORDER RESPONSE ==========")
        print(f"Order ID   : {order.get('orderId')}")
        print(f"Status     : {order.get('status')}")
        print(f"ExecutedQty: {order.get('executedQty')}")
        print(f"Avg Price  : {avg_price}")

        print("\nSUCCESS")

    except Exception as e:
        print(f"\nERROR: {str(e)}")


if __name__ == "__main__":
    main()
