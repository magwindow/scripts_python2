from binance.client import Client
import numpy as np

client = Client()
tickers = client.get_all_tickers()


for ticker in tickers:
    symbol = ticker['symbol']
    if symbol[-4:] == 'USDT':
        klines = client.get_historical_klines(symbol, Client.KLINE_INTERVAL_1HOUR, "24 hours ago UTC")
        closing_prices = np.array([float(kline[4]) for kline in klines])

        if len(closing_prices) >= 20:
            sma5 = np.convolve(closing_prices, np.ones(5) / 5, mode='valid')
            sma20 = np.convolve(closing_prices, np.ones(20) / 20, mode='valid')
            sma20_adjusted = np.pad(sma20, (len(sma5) - len(sma20), 0), 'constant')
            signal = np.where(sma5 > sma20_adjusted, 1, -1)

            if signal[-1] > signal[-2]:
                position = "Buy"
            elif signal[-1] < signal[-2]:
                position = "Sell"
            else:
                position = "Hold"

            print(symbol, position)
