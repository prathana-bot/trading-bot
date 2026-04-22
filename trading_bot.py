import requests
import time
import hmac
import hashlib
import argparse
import logging

# ====== CONFIG ======
API_KEY = "7vMq5jAgFUCXywWJwPwPP4KE11Uwtnc6slLzfFDd5FvS852VjwLdiXUuNiYQr9oF"
API_SECRET = "RNODbKtbVWl9NbKeyMmSAR45rVlugtHgnFTu04rGgalwKl7CwriII5YdHbmGT4DE"
BASE_URL = "https://testnet.binancefuture.com"


# ====== LOGGING ======
logging.basicConfig(
    filename="bot.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ====== FUNCTION TO SIGN REQUEST ======
def sign(params):
    query_string = "&".join([f"{key}={params[key]}" for key in params])
    signature = hmac.new(API_SECRET.encode(), query_string.encode(), hashlib.sha256).hexdigest()
    return signature

# ====== PLACE ORDER ======
def place_order(symbol, side, order_type, quantity, price=None):
    endpoint = "/fapi/v1/order"
    url = BASE_URL + endpoint

    params = {
        "symbol": symbol.upper(),
        "side": side.upper(),
        "type": order_type.upper(),
        "quantity": quantity,
        "timestamp": int(time.time() * 1000)
    }

    if order_type.upper() == "LIMIT":
        if price is None:
            print("Price is required for LIMIT orders")
            return
        params["price"] = price
        params["timeInForce"] = "GTC"

    # sign request
    params["signature"] = sign(params)

    headers = {
        "X-MBX-APIKEY": API_KEY
    }

    try:
        response = requests.post(url, params=params, headers=headers)
        data = response.json()

        logging.info(f"Request: {params}")
        logging.info(f"Response: {data}")

        print("\n===== ORDER SUMMARY =====")
        print(f"Symbol: {symbol}")
        print(f"Side: {side}")
        print(f"Type: {order_type}")
        print(f"Quantity: {quantity}")
        if price:
            print(f"Price: {price}")

        print("\n===== RESPONSE =====")
        if "orderId" in data:
            print("Order placed successfully!")
            print(f"Order ID: {data.get('orderId')}")
            print(f"Status: {data.get('status')}")
            print(f"Executed Qty: {data.get('executedQty')}")
            print(f"Avg Price: {data.get('avgPrice')}")
        else:
            print("Order failed!")
            print(data)

    except Exception as e:
        logging.error(f"Error: {str(e)}")
        print("Something went wrong:", e)


# ====== CLI ======
def main():
    parser = argparse.ArgumentParser(description="Simple Trading Bot")

    parser.add_argument("--symbol", required=True, help="e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL"])
    parser.add_argument("--type", required=True, choices=["MARKET", "LIMIT"])
    parser.add_argument("--quantity", required=True, type=float)
    parser.add_argument("--price", type=float)

    args = parser.parse_args()

    # basic validation
    if args.type == "LIMIT" and args.price is None:
        print("Error: LIMIT order requires --price")
        return

    place_order(args.symbol, args.side, args.type, args.quantity, args.price)


if __name__ == "__main__":
    main()