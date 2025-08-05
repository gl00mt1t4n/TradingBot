import pandas as pd
import time
from datetime import datetime

from random import randrange
import json
import hashlib
import hmac

import globals

import requests
session=requests.Session()
apiKey = globals.apiKey
apiSecret = globals.apiSecret

TESTNETURL="https://testnet.binancefuture.com"
REALURL = "https://fapi.binance.com"
URL = TESTNETURL
base_url = URL


def discordMessage(msg):
    print(msg)

 
def req(method = "Get", url = "", headers = None):

    res = None
    try:
        response = session.request(method, url, headers=headers)
        if response.status_code != 200:
            discordMessage(response.text)
        res = response.json()
    except requests.exceptions.Timeout as e:
        discordMessage(e)
    except requests.exceptions.RequestException as e:
        discordMessage(e)
    return res


def getCandles(symbol, tf = "1m"):

    endpoint = "/fapi/v1/klines"
    limit = 1500 

    params = {
        "symbol": symbol,
        "interval": tf,
        "limit": limit
    }

    query_string = '&'.join([f"{k}={params[k]}" for k in sorted(params)])


    url = f"{base_url}{endpoint}?{query_string}"
    response = req("Get", url) # requests.get(url, params=params)
    candles = response


    df = pd.DataFrame(candles)
    df.columns = ['Open time', 'Open', 'High', 'Low', 'Close', 'Volume', 'Close time', 'Quote asset volume', 'Number of trades', 'Taker buy base asset volume', 'Taker buy quote asset volume', 'Can be ignored']
    df['Close'] = df['Close'].astype(float)
    df['High'] = df['High'].astype(float)
    df['Low'] = df['Low'].astype(float)
    df['Open'] = df['Open'].astype(float)
    df['Datetime'] = pd.to_datetime(df["Close time"], unit='ms')

    df['hlc3'] = (df['High'] + df['Low'] + df['Close']) / 3
    return df

#candles = getCandles("BTCUSDT")

def minQTY(symbol):

    endpoint = "/fapi/v1/exchangeInfo"

    params = {}

    query_string = '&'.join([f"{k}={params[k]}" for k in sorted(params)])


    url = f"{base_url}{endpoint}?{query_string}"
    response = req("Get", url) # requests.get(url, params=params)
    info = response

    minQty = 0
    for inf in info['symbols']:
        if inf['symbol'] == symbol:
            minQty = float(inf['filters'][2]['minQty'])
            minPres = int(inf['pricePrecision'])
            minVol = int(inf['quantityPrecision'])
            break

    return minQty, minPres, minVol

def reverseSide(side):
    if side.upper() == "BUY":
        return "SELL"
    if side.upper() == "SELL":
        return "BUY"
    
    return ""

def SLTPOrder(symbol, quantity, side, sl = 0, tp = 0):
    endpoint = "/fapi/v1/order"
    timestamp = int(time.time() * 1000)

    if sl != 0:
        price = sl
        marketType = "STOP_MARKET"
    if tp != 0:
        price = tp
        marketType = "TAKE_PROFIT_MARKET"

    params = {
        "symbol": symbol,
        "side": side.upper(),
        "quantity": quantity,
        "stopPrice": price,
        "type": marketType,
        "reduceOnly": True,
        "timestamp": timestamp,
        "recvWindow": 5000
    }

    query_string = '&'.join([f"{k}={params[k]}" for k in sorted(params)])
    signature = hmac.new(apiSecret.encode(), query_string.encode(), hashlib.sha256).hexdigest()
    headers = {
        "Content-Type": "application/json",
        "X-MBX-APIKEY": apiKey
    }
    url = f"{base_url}{endpoint}?{query_string}&signature={signature}"

    res = req("Post", url, headers)
    return res

def binanceOpenOrder(symbol, quantity, side, price = 0, sl = 0, tp = 0, marketType = "MARKET", closeAll = True):
    minQ, pPrec, vPrec = minQTY(symbol)
    if quantity == 0:
        quantity = minQ

    ticker = getTicker(symbol)
    if price == 0:
        price = ticker

    if side == "buy":
        sl = ticker + (ticker * globals.stopLossProzentage / 100)
        slDiff = abs(ticker - sl)
        tp = ticker - (slDiff * globals.tpMulti)

    if side == "sell":
        sl = ticker - (ticker * globals.stopLossProzentage / 100)
        slDiff = abs(ticker - sl)
        tp = ticker + (slDiff * globals.tpMulti)


    price = round(price, pPrec)
    sl = round(sl, pPrec)
    tp = round(tp, pPrec)


    if closeAll:
        closeAllOrders(symbol)

    if sl != 0 and tp != 0 and quantity == 0:
        posS = calcPosSize(price, sl, ticker)
        posS = round(posS, vPrec)
        quantity = posS

    endpoint = "/fapi/v1/order"
    timestamp = int(time.time() * 1000)

    params = {
        "symbol": symbol,
        "side": side.upper(),
        "quantity": quantity,
        "type": marketType,
        "timestamp": timestamp,
        "recvWindow": 5000
    }

    query_string = '&'.join([f"{k}={params[k]}" for k in sorted(params)])

    signature = hmac.new(apiSecret.encode(), query_string.encode(), hashlib.sha256).hexdigest()

    headers = {
        "Content-Type": "application/json",
        "X-MBX-APIKEY": apiKey
    }

    url = f"{base_url}{endpoint}?{query_string}&signature={signature}"


    res = req("Post", url, headers)
    discordMessage(f"Open {symbol}")
    revSide = reverseSide(side)

    if sl != 0:
        SLTPOrder(symbol, quantity, revSide, sl=sl)
    if tp != 0:
        SLTPOrder(symbol, quantity, revSide, tp=tp)

    return res

def getAllPositions():
    endpoint = "/fapi/v2/account"

    timestamp = int(time.time() * 1000)

    params = {
        "timestamp": timestamp,
        "recvWindow": 5000
    }

    query_string = '&'.join([f"{k}={params[k]}" for k in sorted(params)])
    signature = hmac.new(apiSecret.encode(), query_string.encode(), hashlib.sha256).hexdigest()

    headers = {
        "Content-Type": "application/json",
        "X-MBX-APIKEY": apiKey
    }

    url = f"{base_url}{endpoint}?{query_string}&signature={signature}"
    res = req("Get", url, headers)['positions']

    return res

def getTicker(symbol):
    
    endpoint = "/fapi/v1/ticker/price"

    timestamp = int(time.time() * 1000)

    params = {
        "symbol": symbol,
        "timestamp": timestamp,
        "recvWindow": 5000
    }

    query_string = '&'.join([f"{k}={params[k]}" for k in sorted(params)])

    signature = hmac.new(apiSecret.encode(), query_string.encode(), hashlib.sha256).hexdigest()

    headers = {
        "Content-Type": "application/json",
        "X-MBX-APIKEY": apiKey
    }

    url = f"{base_url}{endpoint}?{query_string}&signature={signature}"

    res = req("Get", url, headers)
    return float(res['price'])

def getAllOrders():
    endpoint = "/fapi/v1/openOrders"

    timestamp = int(time.time() * 1000)

    params = {
        "timestamp": timestamp,
        "recvWindow": 5000
    }

    query_string = '&'.join([f"{k}={params[k]}" for k in sorted(params)])

    signature = hmac.new(apiSecret.encode(), query_string.encode(), hashlib.sha256).hexdigest()

    headers = {
        "Content-Type": "application/json",
        "X-MBX-APIKEY": apiKey
    }

    url = f"{base_url}{endpoint}?{query_string}&signature={signature}"

    res = req("Get", url, headers)
    return res


def closeAllLimitOrders(symbol):
    endpoint = "/fapi/v1/allOpenOrders"

    timestamp = int(time.time() * 1000)

    params = {
        "symbol": symbol,
        "timestamp": timestamp,
        "recvWindow": 5000
    }

    query_string = '&'.join([f"{k}={params[k]}" for k in sorted(params)])

    signature = hmac.new(apiSecret.encode(), query_string.encode(), hashlib.sha256).hexdigest()

    headers = {
        "Content-Type": "application/json",
        "X-MBX-APIKEY": apiKey
    }

    url = f"{base_url}{endpoint}?{query_string}&signature={signature}"

    res = req("Delete", url, headers)
    return res

def closeAllOrders(symbol):
    discordMessage(f"closeAllOrders {symbol}")
    positions = getAllPositions()
    for pos in positions:
        posAmt = float(pos['positionAmt'])
        posSymbol = pos['symbol']
        if posSymbol == symbol:
            pass
        if posAmt != 0:
            pass
        if pos['symbol'] == symbol and posAmt != 0:
            if posAmt > 0:
                side = "SELL"
            if posAmt < 0:
                side = "BUY"
            discordMessage(f"Closing {posAmt} on {symbol}")

            binanceOpenOrder(pos['symbol'], abs(posAmt), side, closeAll=False)
            break

    closeAllLimitOrders(symbol)


if __name__ == "__main__":
    pos = getAllPositions()
    print(pos)

def getBalance():
    endpoint = "/fapi/v2/balance"

    timestamp = int(time.time() * 1000)

    params = {
        "timestamp": timestamp,
        "recvWindow": 5000
    }

    query_string = '&'.join([f"{k}={params[k]}" for k in sorted(params)])

    signature = hmac.new(apiSecret.encode(), query_string.encode(), hashlib.sha256).hexdigest()

    headers = {
        "Content-Type": "application/json",
        "X-MBX-APIKEY": apiKey
    }

    url = f"{base_url}{endpoint}?{query_string}&signature={signature}"

    res = req("Get", url, headers)
    return res

def calcPosSize(entry, sl, ticker):

    risk = globals.riskProz
    balance = getBalance()
    for bal in balance:
        if bal['asset'] == "USDT":
            balance = float(bal['balance'])

    slDiff = abs(entry - sl) / entry
    posSize = balance * (risk/100) / slDiff
    posSize = posSize / ticker

    return posSize

def halfPosition(symbol):
    positions = getAllPositions()
    for pos in positions:
        posAmt = pos['positionAmt']
        if pos['symbol'] == symbol and posAmt != 0:
            if posAmt > 0:
                side = "BUY"
            if posAmt < 0:
                side = "SELL"
            openOrder(symbol, abs(posAmt / 2), reverseSide(side))

def setBE(symbol):
    halfPosition(symbol)
    pass

def openOrder(symbol, qty, side, sl = 0, tp = 0, marketType = ""):
    try:
        alreadyExist = False
        positions = getAllPositions()
        for pos in positions:
            posAmt = float(pos['positionAmt'])
            if pos['symbol'] == symbol and ((posAmt > 0 and side == "buy") or (posAmt < 0 and side == "sell")):
                alreadyExist = True
                discordMessage(f"Already on that side.. {symbol} : {side}")

        if alreadyExist == False:
            binanceOpenOrder(symbol, qty, side, sl=sl, tp=tp, marketType="MARKET")
    except Exception as err:
        discordMessage(err)

if __name__ == "__main__":
    symbol = "BTCUSDT"
    side = "Sell"
    qty = 0.1
    sl = 27000 if side == "Sell" else 24000
    tp = 24000 if side == "Sell" else 26000    
    openOrder(symbol, 0.01, side, sl, tp, "Market")
    #closeAllOrders(symbol)
