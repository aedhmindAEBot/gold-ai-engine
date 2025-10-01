# gold_ai_engine.py — With Telegram Alerts
import pandas as pd
import numpy as np
import requests
import os
from datetime import datetime

def send_telegram(message):
    token = os.getenv("8026715847:AAH_IBBy-5Ml38wqzNADNHVs4Feo7yn7Nd")
    chat_id = os.getenv("7142338497")
    if not token or not chat_id:
        print("⚠️ Telegram not configured")
        return
    
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    try:
        response = requests.post(url, json={
            "chat_id": chat_id,
            "text": message,
            "parse_mode": "Markdown"
        })
        if response.status_code == 200:
            print("✅ Telegram alert sent")
        else:
            print(f"❌ Telegram failed: {response.text}")
    except Exception as e:
        print(f"❌ Telegram error: {e}")

def fetch_gold():
    url = "https://stooq.com/q/d/l/?s=gc.f&i=d"
    try:
        df = pd.read_csv(url, parse_dates=['Date'])
        df = df.set_index('Date').sort_index()
        return df['Close'].rename('Price').dropna()
    except Exception as e:
        print(f"❌ Fetch error: {e}")
        return None

def calculate_rsi(prices, window=14):
    delta = prices.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))

def analyze():
    prices = fetch_gold()
    if prices is None or len(prices) < 50:
        print("❌ Not enough data")
        return
    
    latest_price = prices.iloc[-1]
    date = prices.index[-1]
    rsi = calculate_rsi(prices).iloc[-1]
    ma20 = prices.rolling(20).mean().iloc[-1]
    ma50 = prices.rolling(50).mean().iloc[-1]
    
    trend_ok = ma20 > ma50
    signal = "🟢 BUY" if (trend_ok and rsi < 70) else "🔴 SELL" if rsi > 70 else "⚪ HOLD"
    
    # Save to CSV
    log_line = f"{date.strftime('%Y-%m-%d')},{latest_price:.2f},{signal},{rsi:.1f}\n"
    with open("gold_signals.csv", "a") as f:
        if os.stat("gold_signals.csv").st_size == 0:
            f.write("Date,Price,Signal,RSI\n")
        f.write(log_line)
    
    # Send Telegram alert
    telegram_msg = f"""
🚨 *Gold AI Pro Alert*
📊 Signal: {signal}
💰 Price: ${latest_price:,.2f}
📈 RSI: {rsi:.1f}
📅 {date.strftime('%Y-%m-%d')}
    """
    send_telegram(telegram_msg)
    
    print(f"✅ Signal: {signal} | Price: ${latest_price:,.2f}")

if __name__ == "__main__":
    analyze()
