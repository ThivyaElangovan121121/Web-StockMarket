import random
import time
from datetime import datetime

class StockDemoFetcher:
    def __init__(self, symbol="CTS"):
        self.symbol = symbol
        # Demo base prices for different stocks
        self.base_prices = {
            "CTS": 45.67,
            "AAPL": 175.43,
            "MSFT": 378.85,
            "GOOGL": 142.56,
            "TSLA": 248.42,
            "AMZN": 146.89,
            "NVDA": 875.28
        }
        self.base_price = self.base_prices.get(symbol, 50.00)
        self.company_names = {
            "CTS": "CTS Corporation",
            "AAPL": "Apple Inc.",
            "MSFT": "Microsoft Corporation",
            "GOOGL": "Alphabet Inc.",
            "TSLA": "Tesla, Inc.",
            "AMZN": "Amazon.com Inc.",
            "NVDA": "NVIDIA Corporation"
        }
    
    def get_live_price(self):
        """Generate a realistic simulated stock price"""
        # Simulate price fluctuation (±2% from base price)
        fluctuation = random.uniform(-0.02, 0.02)
        current_price = self.base_price * (1 + fluctuation)
        return round(current_price, 2)
    
    def get_detailed_info(self):
        """Generate detailed stock information with realistic values"""
        current_price = self.get_live_price()
        previous_close = self.base_price
        
        # Generate realistic daily range
        daily_high = current_price * random.uniform(1.005, 1.025)
        daily_low = current_price * random.uniform(0.975, 0.995)
        open_price = previous_close * random.uniform(0.99, 1.01)
        
        # Generate volume
        volume = random.randint(1000000, 10000000)
        
        # Generate market cap (in billions)
        market_cap = random.randint(10, 500) * 1000000000
        
        # Generate P/E ratio
        pe_ratio = random.uniform(15, 35)
        
        change = current_price - previous_close
        change_percent = (change / previous_close) * 100
        
        stock_info = {
            'symbol': self.symbol,
            'company_name': self.company_names.get(self.symbol, f"{self.symbol} Corporation"),
            'current_price': current_price,
            'previous_close': previous_close,
            'open_price': round(open_price, 2),
            'high': round(daily_high, 2),
            'low': round(daily_low, 2),
            'volume': volume,
            'market_cap': market_cap,
            'pe_ratio': round(pe_ratio, 2),
            'change': round(change, 2),
            'change_percent': round(change_percent, 2),
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        return stock_info
    
    def display_stock_info(self, info):
        """Display stock information in a formatted way"""
        print("\n" + "="*60)
        print(f"📈 STOCK INFORMATION - {info['symbol']}")
        print("="*60)
        print(f"🏢 Company: {info['company_name']}")
        print(f"💰 Current Price: ${info['current_price']:.2f}")
        
        change_icon = "📈" if info['change'] >= 0 else "📉"
        change_color = "+" if info['change'] >= 0 else ""
        print(f"📊 Change: {change_icon} {change_color}${info['change']:.2f} ({change_color}{info['change_percent']:.2f}%)")
        
        print(f"🔒 Previous Close: ${info['previous_close']:.2f}")
        print(f"🌅 Open: ${info['open_price']:.2f}")
        print(f"⬆️  High: ${info['high']:.2f}")
        print(f"⬇️  Low: ${info['low']:.2f}")
        print(f"📦 Volume: {info['volume']:,}")
        print(f"🏭 Market Cap: ${info['market_cap']:,}")
        print(f"📋 P/E Ratio: {info['pe_ratio']:.2f}")
        print(f"⏰ Last Updated: {info['timestamp']}")
        print("="*60)

def main():
    print("🚀 CTS Stock Price Demo Application")
    print("="*50)
    print("📝 Note: This is a DEMO version with simulated data")
    print("   Real stock prices require internet connection")
    print("="*50)
    
    # Initialize the stock fetcher for CTS
    fetcher = StockDemoFetcher("CTS")
    
    while True:
        print(f"\n📊 Current Symbol: {fetcher.symbol}")
        print("\n🎯 Options:")
        print("1. 💵 Get current price")
        print("2. 📈 Get detailed information")
        print("3. 🔄 Start live monitoring")
        print("4. 🔄 Try different stock symbol")
        print("5. 🚪 Exit")
        
        choice = input("\n👉 Enter your choice (1-5): ").strip()
        
        if choice == "1":
            print(f"\n💰 Fetching current price for {fetcher.symbol}...")
            price = fetcher.get_live_price()
            print(f"✅ {fetcher.symbol} Current Price: ${price:.2f}")
        
        elif choice == "2":
            print(f"\n📊 Fetching detailed information for {fetcher.symbol}...")
            info = fetcher.get_detailed_info()
            fetcher.display_stock_info(info)
        
        elif choice == "3":
            print(f"\n🔄 Starting live monitoring for {fetcher.symbol}...")
            print("💡 Prices will update every 5 seconds (Press Ctrl+C to stop)")
            try:
                count = 0
                while True:
                    count += 1
                    print(f"\n⏰ Update #{count}")
                    info = fetcher.get_detailed_info()
                    fetcher.display_stock_info(info)
                    time.sleep(5)  # Update every 5 seconds for demo
            except KeyboardInterrupt:
                print("\n🛑 Live monitoring stopped.")
        
        elif choice == "4":
            print("\n🎯 Available symbols for demo:")
            available_symbols = list(fetcher.base_prices.keys())
            for i, symbol in enumerate(available_symbols, 1):
                company = fetcher.company_names.get(symbol, f"{symbol} Corporation")
                print(f"   {i}. {symbol} - {company}")
            
            new_symbol = input("\n👉 Enter stock symbol: ").strip().upper()
            if new_symbol:
                fetcher = StockDemoFetcher(new_symbol)
                print(f"✅ Switched to {new_symbol}")
            else:
                print("❌ Invalid symbol")
        
        elif choice == "5":
            print("👋 Thanks for using the CTS Stock Demo! Goodbye!")
            break
        
        else:
            print("❌ Invalid choice. Please try again.")

if __name__ == "__main__":
    main() 