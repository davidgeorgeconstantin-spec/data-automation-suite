import yfinance as yf
import pandas as pd
from datetime import datetime
import os

os.makedirs("reports", exist_ok=True)
os.makedirs("data", exist_ok=True)

def get_data(ticker="GC=F", period="6mo"):
    df = yf.download(ticker, period=period)
    return df.reset_index()

def add_basic_indicators(df):
    df["SMA_20"] = df["Close"].rolling(20).mean()
    delta = df["Close"].diff()
    gain = delta.where(delta > 0, 0).rolling(14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
    rs = gain / loss
    df["RSI"] = 100 - (100 / (1 + rs))
    return df

def generate_report(df, threshold=2100):
    latest = df.iloc[-1]
    report = f"""
RAPORT AUTOMAT - {datetime.now().strftime('%Y-%m-%d %H:%M')}
==========================================
Simbol: XAU/USD (GC=F)
Preț închidere: {latest['Close']:.2f}
SMA 20: {latest['SMA_20']:.2f if pd.notna(latest['SMA_20']) else 'N/A'}
RSI: {latest['RSI']:.2f if pd.notna(latest['RSI']) else 'N/A'}
"""
    if latest["Close"] > threshold:
        report += f"\n⚠️ ALERTĂ: Prețul ({latest['Close']:.2f}) a depășit pragul de {threshold}!"
    
    filename = f"reports/report_{datetime.now().strftime('%Y%m%d')}.txt"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(report)
    
    print(report)
    print(f"\nRaport salvat: {filename}")
    return report

if __name__ == "__main__":
    print("Pornire automatizare...")
    df = get_data()
    df = add_basic_indicators(df)
    df.to_csv("data/latest_data.csv", index=False)
    generate_report(df)
    print("\nAutomatizare finalizată cu succes!")
