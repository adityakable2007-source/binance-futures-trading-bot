# binance-futures-trading-bot
Binance Futures Testnet Trading Bot

Overview

This project is a simple Python-based trading bot built for the Binance Futures Testnet (USDT-M).
It allows users to place Market and Limit orders through a command-line interface.

The main goal of this project is to demonstrate clean code structure, proper validation, logging, and error handling while interacting with a real trading API.

---

Features

- Place MARKET and LIMIT orders
- Supports both BUY and SELL
- Command-line input using argparse
- Input validation for all parameters
- Logging of requests, responses, and errors
- Clear output showing order details and status

---

Project Structure

trading-bot/
│
├── bot/
│   ├── client.py
│   ├── orders.py
│   ├── validators.py
│   └── logging_config.py
│
├── cli.py
├── README.md
├── requirements.txt
└── logs/

---

Setup

1. Clone the repository:

git clone https://github.com/yourusername/binance-futures-trading-bot-testnet.git
cd binance-futures-trading-bot-testnet

2. Install dependencies:

pip install -r requirements.txt

3. Add your API keys in "cli.py":

API_KEY = "YOUR_API_KEY"
API_SECRET = "YOUR_API_SECRET"

Make sure you are using Binance Futures Testnet API keys.

---

How to Run

Market Order

python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

Limit Order

python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 60000

---

Output

The program prints:

- Order summary (symbol, side, type, quantity, price)
- Order response (orderId, status, executedQty, avgPrice)
- Success or error message

---

Logging

All activity is logged in:

logs/trading.log

This includes API requests, responses, and any errors.

---

Notes

- This project is built for testnet use only
- No real money is involved
- API keys should not be shared publicly

---

Author

Aditya Kamble
