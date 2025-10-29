import requests
import time
from typing import Optional

def get_binance_price() -> Optional[float]:
    """Получение цены USDT/RUB с Binance P2P"""
    url = "https://p2p.binance.com/bapi/c2c/v2/friendly/c2c/adv/search"
    
    # Попробуем разные комбинации параметров
    test_configs = [
        {"payTypes": [], "tradeType": "BUY"},
        {"payTypes": ["Tinkoff"], "tradeType": "BUY"},
        {"payTypes": ["RosBank"], "tradeType": "BUY"},
        {"payTypes": ["RaiffeisenBank"], "tradeType": "BUY"},
        {"payTypes": [], "tradeType": "SELL"},  # Инвертируем логику
    ]
    
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json"
    }
    
    for config in test_configs:
        payload = {
            "proMerchantAds": False,
            "page": 1,
            "rows": 10,
            "payTypes": config["payTypes"],
            "countries": [],
            "publisherType": None,
            "asset": "USDT",
            "fiat": "RUB", 
            "tradeType": config["tradeType"]
        }
        
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            data = response.json()
            
            if data.get("data") and len(data["data"]) > 0:
                price = float(data['data'][0]['adv']['price'])
                trade_type = config["tradeType"]
                pay_type = config["payTypes"][0] if config["payTypes"] else "all"
                print(f"✅ Binance ({trade_type}, {pay_type}): {price} RUB")
                return price
                
        except Exception as e:
            continue
    
    # Последняя попытка - используем публичный API курсов
    try:
        url = "https://api.binance.com/api/v3/ticker/price?symbol=USDTRUB"
        response = requests.get(url, timeout=10)
        data = response.json()
        price = float(data['price'])
        print(f"✅ Binance (Spot): {price} RUB")
        return price
    except:
        print("❌ Binance: не найдено подходящих офферов")
        return None


def get_bybit_price() -> Optional[float]:
    """Получение цены USDT/RUB с Bybit"""
    url = "https://api2.bybit.com/fiat/otc/item/online"
    
    payment_ids = [
        ["75"],  # Tinkoff
        ["64"],  # RosBank
        ["185"], # SBP
        ["86"],  # Alfa-Bank
        []       # Все методы
    ]
    
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Origin": "https://www.bybit.com",
        "Referer": "https://www.bybit.com/"
    }
    
    for payment in payment_ids:
        payload = {
            "userId": "",
            "tokenId": "USDT",
            "currencyId": "RUB",
            "payment": payment,
            "side": "1",
            "size": "10",
            "page": "1", 
            "rows": "10",
            "amount": "",
            "authMaker": False,
            "canTrade": False
        }
        
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            data = response.json()
            
            if (data.get('result') and 
                data['result'].get('items') and 
                len(data['result']['items']) > 0):
                
                price = float(data['result']['items'][0]['price'])
                method_name = {
                    "75": "Tinkoff", "64": "RosBank", 
                    "185": "SBP", "86": "Alfa", "": "all"
                }.get(payment[0] if payment else "", "unknown")
                
                print(f"✅ Bybit ({method_name}): {price} RUB")
                return price
                
        except Exception as e:
            continue
    
    print("❌ Bybit: не найдено подходящих офферов")
    return None


def compare_prices():
    """Сравнение цен с разных бирж"""
    print("🔄 Запрашиваю актуальные цены USDT/RUB...")
    print("⏳ Это может занять несколько секунд...")
    
    prices = {}
    
    # Запросы с задержками
    prices["Binance"] = get_binance_price()
    time.sleep(1)

    prices["Bybit"] = get_bybit_price()
    time.sleep(1)
    
    print("\n" + "="*60)
    print("🔥 АКТУАЛЬНЫЕ ЦЕНЫ НА ПОКУПКУ USDT (RUB):")
    print("="*60)
    
    valid_prices = {k: v for k, v in prices.items() if v is not None}
    
    if valid_prices:
        for exchange, price in valid_prices.items():
            print(f"   📍 {exchange:12} → {price:8.2f} RUB")
        
        best_exchange = min(valid_prices, key=valid_prices.get)
        best_price = valid_prices[best_exchange]
        
        print("="*60)
        print(f"🎯 САМАЯ ВЫГОДНАЯ ПОКУПКА:")
        print(f"   💰 {best_exchange} — {best_price:.2f} RUB")
        print("="*60)
        
        # Дополнительная аналитика
        if len(valid_prices) > 1:
            sorted_prices = sorted(valid_prices.items(), key=lambda x: x[1])
            print("\n📊 РЕЙТИНГ БИРЖ:")
            for i, (exchange, price) in enumerate(sorted_prices, 1):
                diff = price - best_price
                if diff > 0:
                    print(f"   {i}. {exchange:12} → {price:7.2f} RUB (+{diff:.2f})")
                else:
                    print(f"   {i}. {exchange:12} → {price:7.2f} RUB (лучшая)")
    else:
        print("\n❌ Не удалось получить цены с бирж")
        print("💡 Попробуйте:")
        print("   - Проверить интернет-соединение")
        print("   - Запустить скрипт позже")
        print("   - Использовать VPN")

if __name__ == "__main__":
    compare_prices()