import requests
import json
import time
from datetime import datetime
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class AlternativeStockFetcher:
    def __init__(self, symbol="CTS"):
        self.symbol = symbol.upper()
        # Use Alpha Vantage API (free tier available)
        self.api_key = "demo"  # Demo key for testing
        
    def get_yahoo_alternative(self):
        """Try alternative Yahoo Finance approach"""
        try:
            # Alternative Yahoo Finance URL that might work better
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{self.symbol}"
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10, verify=False)
            
            if response.status_code == 200:
                data = response.json()
                if 'chart' in data and 'result' in data['chart'] and data['chart']['result']:
                    result = data['chart']['result'][0]
                    meta = result.get('meta', {})
                    
                    current_price = meta.get('regularMarketPrice', meta.get('previousClose'))
                    
                    if current_price:
                        return {
                            'symbol': self.symbol,
                            'current_price': round(current_price, 2),
                            'previous_close': meta.get('previousClose', current_price),
                            'currency': meta.get('currency', 'USD'),
                            'market_state': meta.get('marketState', 'UNKNOWN'),
                            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        }
            return None
        except Exception as e:
            print(f"Error with Yahoo alternative: {e}")
            return None
    
    def get_finnhub_data(self):
        """Try Finnhub.io API (free tier)"""
        try:
            # Free API key for demo (limited requests)
            api_key = "demo_key"  # Replace with actual key if needed
            url = f"https://finnhub.io/api/v1/quote?symbol={self.symbol}&token={api_key}"
            
            response = requests.get(url, timeout=10, verify=False)
            
            if response.status_code == 200:
                data = response.json()
                if 'c' in data:  # 'c' is current price
                    return {
                        'symbol': self.symbol,
                        'current_price': round(data['c'], 2),
                        'previous_close': round(data.get('pc', data['c']), 2),
                        'high': round(data.get('h', data['c']), 2),
                        'low': round(data.get('l', data['c']), 2),
                        'open': round(data.get('o', data['c']), 2),
                        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
            return None
        except Exception as e:
            print(f"Error with Finnhub: {e}")
            return None
    
    def get_live_price(self):
        """Try multiple sources to get live price"""
        print(f"🔍 Searching for live price of {self.symbol}...")
        
        # Try Yahoo alternative first
        print("📡 Trying Yahoo Finance alternative...")
        data = self.get_yahoo_alternative()
        if data:
            print("✅ Successfully fetched from Yahoo Finance!")
            return data
        
        # Try Finnhub
        print("📡 Trying Finnhub API...")
        data = self.get_finnhub_data()
        if data:
            print("✅ Successfully fetched from Finnhub!")
            return data
        
        print("❌ Unable to fetch live data from any source")
        return None
    
    def display_price_info(self, data):
        """Display price information"""
        if not data:
            print("❌ No data available")
            return
            
        print("\n" + "="*50)
        print(f"📊 LIVE STOCK PRICE - {data['symbol']}")
        print("="*50)
        print(f"💰 Current Price: ${data['current_price']:.2f}")
        
        if 'previous_close' in data:
            change = data['current_price'] - data['previous_close']
            change_percent = (change / data['previous_close']) * 100
            change_icon = "📈" if change >= 0 else "📉"
            change_sign = "+" if change >= 0 else ""
            print(f"📊 Change: {change_icon} {change_sign}${change:.2f} ({change_sign}{change_percent:.2f}%)")
            print(f"🔒 Previous Close: ${data['previous_close']:.2f}")
        
        if 'high' in data:
            print(f"⬆️  High: ${data['high']:.2f}")
        if 'low' in data:
            print(f"⬇️  Low: ${data['low']:.2f}")
        if 'open' in data:
            print(f"🌅 Open: ${data['open']:.2f}")
        
        if 'market_state' in data:
            print(f"🏪 Market State: {data['market_state']}")
        
        print(f"⏰ Last Updated: {data['timestamp']}")
        print("="*50)

def main():
    print("🚀 Alternative Live Stock Price Fetcher")
    print("="*50)
    print("📝 This version tries multiple data sources")
    print("="*50)
    
    fetcher = AlternativeStockFetcher("CTS")
    
    while True:
        print(f"\n📊 Current Symbol: {fetcher.symbol}")
        print("\n🎯 Options:")
        print("1. 💵 Get live price")
        print("2. 🔄 Start live monitoring")
        print("3. 🔄 Change stock symbol")
        print("4. 🚪 Exit")
        
        choice = input("\n👉 Enter your choice (1-4): ").strip()
        
        if choice == "1":
            data = fetcher.get_live_price()
            fetcher.display_price_info(data)
        
        elif choice == "2":
            print(f"\n🔄 Starting live monitoring for {fetcher.symbol}...")
            print("💡 Prices will update every 30 seconds (Press Ctrl+C to stop)")
            try:
                count = 0
                while True:
                    count += 1
                    print(f"\n⏰ Update #{count}")
                    data = fetcher.get_live_price()
                    fetcher.display_price_info(data)
                    print("\n⏳ Waiting 30 seconds for next update...")
                    time.sleep(30)
            except KeyboardInterrupt:
                print("\n🛑 Live monitoring stopped.")
        
        elif choice == "3":
            new_symbol = input("\n👉 Enter stock symbol (e.g., CTS, AAPL, MSFT): ").strip().upper()
            if new_symbol:
                fetcher = AlternativeStockFetcher(new_symbol)
                print(f"✅ Switched to {new_symbol}")
            else:
                print("❌ Invalid symbol")
        
        elif choice == "4":
            print("👋 Goodbye!")
            break
        
        else:
            print("❌ Invalid choice. Please try again.")

if __name__ == "__main__":
    main() 