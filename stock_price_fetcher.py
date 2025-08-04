import yfinance as yf
import pandas as pd
from datetime import datetime
import time
import ssl

# Fix SSL certificate issues on Windows
ssl._create_default_https_context = ssl._create_unverified_context

class StockPriceFetcher:
    def __init__(self, symbol="CTS"):
        self.symbol = symbol
        # Let yfinance handle the session internally - don't pass custom session
        self.ticker = yf.Ticker(symbol)
    
    def get_live_price(self):
        """Fetch the current live price of the stock"""
        try:
            # Try to get current stock info
            info = self.ticker.info
            
            # Check if info is valid
            if info is None or len(info) == 0:
                print(f"No data found for symbol {self.symbol}")
                return None
                
            current_price = info.get('currentPrice') or info.get('regularMarketPrice') or info.get('ask') or info.get('bid')
            
            if current_price is None:
                # Fallback: get latest price from history
                hist = self.ticker.history(period="1d", interval="1m")
                if not hist.empty:
                    current_price = hist['Close'].iloc[-1]
                else:
                    # Try daily history
                    hist = self.ticker.history(period="5d")
                    if not hist.empty:
                        current_price = hist['Close'].iloc[-1]
            
            return current_price
        except Exception as e:
            print(f"Error fetching live price: {e}")
            return None
    
    def get_detailed_info(self):
        """Get detailed stock information"""
        try:
            # Get basic info
            info = self.ticker.info
            
            # Check if we got valid data
            if info is None or len(info) == 0:
                print(f"No data available for symbol {self.symbol}")
                return None
            
            # Get historical data
            hist = self.ticker.history(period="5d")
            
            if hist.empty:
                print(f"No historical data available for {self.symbol}")
                # Try to create basic info from available data
                current_price = self.get_live_price()
                if current_price:
                    stock_info = {
                        'symbol': self.symbol,
                        'company_name': info.get('longName', info.get('shortName', 'N/A')),
                        'current_price': current_price,
                        'previous_close': info.get('previousClose', current_price),
                        'open_price': info.get('open', current_price),
                        'high': info.get('dayHigh', current_price),
                        'low': info.get('dayLow', current_price),
                        'volume': info.get('volume', 0),
                        'market_cap': info.get('marketCap', 'N/A'),
                        'pe_ratio': info.get('trailingPE', 'N/A'),
                        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                    return stock_info
                return None
                
            latest = hist.iloc[-1]
            
            stock_info = {
                'symbol': self.symbol,
                'company_name': info.get('longName', info.get('shortName', 'N/A')),
                'current_price': self.get_live_price() or latest['Close'],
                'previous_close': info.get('previousClose', latest['Close']),
                'open_price': latest['Open'],
                'high': latest['High'],
                'low': latest['Low'],
                'volume': latest['Volume'],
                'market_cap': info.get('marketCap', 'N/A'),
                'pe_ratio': info.get('trailingPE', 'N/A'),
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            # Calculate change and percentage change
            if stock_info['current_price'] and stock_info['previous_close']:
                change = stock_info['current_price'] - stock_info['previous_close']
                change_percent = (change / stock_info['previous_close']) * 100
                stock_info['change'] = change
                stock_info['change_percent'] = change_percent
            
            return stock_info
        except Exception as e:
            print(f"Error fetching detailed info: {e}")
            return None
    
    def display_stock_info(self, info):
        """Display stock information in a formatted way"""
        if not info:
            print("No data available")
            return
        
        print("\n" + "="*50)
        print(f"STOCK INFORMATION - {info['symbol']}")
        print("="*50)
        print(f"Company: {info['company_name']}")
        print(f"Current Price: ${info['current_price']:.2f}")
        
        if 'change' in info and 'change_percent' in info:
            change_color = "↑" if info['change'] >= 0 else "↓"
            print(f"Change: {change_color} ${info['change']:.2f} ({info['change_percent']:.2f}%)")
        
        print(f"Previous Close: ${info['previous_close']:.2f}")
        print(f"Open: ${info['open_price']:.2f}")
        print(f"High: ${info['high']:.2f}")
        print(f"Low: ${info['low']:.2f}")
        print(f"Volume: {info['volume']:,}")
        
        if info['market_cap'] != 'N/A':
            print(f"Market Cap: ${info['market_cap']:,}")
        if info['pe_ratio'] != 'N/A':
            print(f"P/E Ratio: {info['pe_ratio']:.2f}")
        
        print(f"Last Updated: {info['timestamp']}")
        print("="*50)

def test_connection():
    """Test if we can connect to Yahoo Finance"""
    print("Testing connection to Yahoo Finance...")
    try:
        # Test with a popular stock first
        test_ticker = yf.Ticker("AAPL")
        test_info = test_ticker.info
        if test_info and len(test_info) > 0:
            print("✓ Connection successful!")
            return True
        else:
            print("✗ Connection failed - no data received")
            return False
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        return False

def main():
    print("CTS Stock Price Fetcher")
    print("-" * 30)
    
    # Test connection first
    if not test_connection():
        print("\nUnable to connect to Yahoo Finance. Please check your internet connection.")
        print("You may also try running the web application instead.")
        return
    
    # Initialize the stock fetcher for CTS
    fetcher = StockPriceFetcher("CTS")
    
    while True:
        print("\nOptions:")
        print("1. Get current price")
        print("2. Get detailed information")
        print("3. Start live monitoring")
        print("4. Try different stock symbol")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == "1":
            print(f"\nFetching current price for {fetcher.symbol}...")
            price = fetcher.get_live_price()
            if price:
                print(f"\n{fetcher.symbol} Current Price: ${price:.2f}")
            else:
                print("Unable to fetch current price")
        
        elif choice == "2":
            print(f"\nFetching detailed information for {fetcher.symbol}...")
            info = fetcher.get_detailed_info()
            fetcher.display_stock_info(info)
        
        elif choice == "3":
            print(f"\nStarting live monitoring for {fetcher.symbol}... (Press Ctrl+C to stop)")
            try:
                while True:
                    info = fetcher.get_detailed_info()
                    if info:
                        fetcher.display_stock_info(info)
                    time.sleep(30)  # Update every 30 seconds
            except KeyboardInterrupt:
                print("\nLive monitoring stopped.")
        
        elif choice == "4":
            new_symbol = input("Enter stock symbol (e.g., AAPL, MSFT, GOOGL): ").strip().upper()
            if new_symbol:
                fetcher = StockPriceFetcher(new_symbol)
                print(f"Switched to {new_symbol}")
            else:
                print("Invalid symbol")
        
        elif choice == "5":
            print("Goodbye!")
            break
        
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main() 