from flask import Flask, request
app = Flask(__name__)

import os

from binance import *


@app.route('/webhook', methods=['POST', 'GET'])
def webhook():

    try:
        json_data = request.json
        print(json_data)
        symbol = json_data['symbol']
        side = json_data['command']
        qty = float(json_data['qty'])

        binanceOpenOrder(symbol=symbol, quantity=qty, tradeType = side)

    except Exception as err:
        print(err)
        pass
        
    print("Got something")
    return "ok"

if __name__ == "__main__":
    port = 80
    server_port = os.environ.get('PORT', port)
    app.run(debug=False, port=server_port, host='0.0.0.0')