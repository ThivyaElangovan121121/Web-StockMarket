from flask import Flask, render_template, jsonify
import json
import requests
import urllib3
from datetime import datetime

# Disable SSL warnings and certificate verification
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)

class GlobalStockFetcher:
    def __init__(self, symbol="CTS"):
        self.symbol = symbol.upper()
        self.usd_to_inr_rate = None
        
        # Market suffixes for different exchanges
        self.market_suffixes = {
            'NSE': '.NS',      # National Stock Exchange (India)
            'BSE': '.BO',      # Bombay Stock Exchange (India)
            'NASDAQ': '',      # NASDAQ (US)
            'NYSE': '',        # New York Stock Exchange (US)
            'LSE': '.L',       # London Stock Exchange (UK)
            'TSE': '.T',       # Tokyo Stock Exchange (Japan)
            'HKSE': '.HK',     # Hong Kong Stock Exchange
            'SSE': '.SS',      # Shanghai Stock Exchange (China)
            'SZSE': '.SZ',     # Shenzhen Stock Exchange (China)
            'EURONEXT': '.PA', # Euronext Paris (France)
            'TSX': '.TO',      # Toronto Stock Exchange (Canada)
            'ASX': '.AX',      # Australian Securities Exchange
        }
        
        # Popular stocks by market
        self.popular_stocks = {
            'Indian (NSE)': ['RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'ICICIBANK.NS', 'INFY.NS', 'ITC.NS', 'SBIN.NS', 'BHARTIARTL.NS'],
            'Indian (BSE)': ['RELIANCE.BO', 'TCS.BO', 'HDFCBANK.BO', 'ICICIBANK.BO', 'INFY.BO', 'ITC.BO', 'SBIN.BO'],
            'US Tech': ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'NFLX'],
            'US Traditional': ['JNJ', 'JPM', 'V', 'PG', 'UNH', 'HD', 'MA', 'DIS'],
            'European': ['ASML.AS', 'SAP', 'LVMH.PA', 'NESN.SW', 'ROG.SW'],
            'Asian': ['TSM', '7203.T', '005930.KS', '2330.TW', '0700.HK']
        }
    
    def detect_market_and_format_symbol(self, symbol):
        """Detect market and format symbol appropriately"""
        symbol = symbol.upper().strip()
        
        # If symbol already has exchange suffix, use as is
        if any(symbol.endswith(suffix) for suffix in self.market_suffixes.values() if suffix):
            return symbol
        
        # Indian stock detection (common Indian stock symbols)
        indian_stocks = [
            'RELIANCE', 'TCS', 'HDFCBANK', 'ICICIBANK', 'INFY', 'ITC', 'SBIN', 
            'BHARTIARTL', 'HINDUNILVR', 'KOTAKBANK', 'LT', 'ASIANPAINT', 
            'MARUTI', 'BAJFINANCE', 'HCLTECH', 'WIPRO', 'ULTRACEMCO',
            'TITAN', 'NESTLEIND', 'POWERGRID', 'NTPC', 'COALINDIA',
            'AXISBANK', 'SUNPHARMA', 'ONGC', 'TECHM', 'BAJAJFINSV'
        ]
        
        if symbol in indian_stocks:
            return f"{symbol}.NS"  # Default to NSE for Indian stocks
        
        # For other symbols, try as-is first (US stocks)
        return symbol
    
    def get_exchange_rate(self):
        """Get USD to INR exchange rate"""
        try:
            url = "https://query1.finance.yahoo.com/v8/finance/chart/USDINR=X"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10, verify=False)
            
            if response.status_code == 200:
                data = response.json()
                if ('chart' in data and 
                    'result' in data['chart'] and 
                    data['chart']['result'] and 
                    len(data['chart']['result']) > 0):
                    
                    result = data['chart']['result'][0]
                    meta = result.get('meta', {})
                    
                    exchange_rate = (meta.get('regularMarketPrice') or 
                                   meta.get('previousClose'))
                    
                    if exchange_rate:
                        self.usd_to_inr_rate = float(exchange_rate)
                        return self.usd_to_inr_rate
            
            # Fallback rate
            self.usd_to_inr_rate = 83.50
            return self.usd_to_inr_rate
            
        except Exception as e:
            print(f"Error getting exchange rate: {e}")
            self.usd_to_inr_rate = 83.50
            return self.usd_to_inr_rate
    
    def convert_to_inr(self, amount, from_currency='USD'):
        """Convert amount to INR from various currencies"""
        if not self.usd_to_inr_rate:
            self.get_exchange_rate()
        
        if from_currency == 'USD':
            return round(amount * self.usd_to_inr_rate, 2)
        elif from_currency == 'INR':
            return round(amount, 2)  # Already in INR
        else:
            # For other currencies, assume USD equivalent for now
            return round(amount * self.usd_to_inr_rate, 2)
    
    def get_yahoo_data(self, symbol):
        """Get stock data from Yahoo Finance"""
        try:
            formatted_symbol = self.detect_market_and_format_symbol(symbol)
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{formatted_symbol}"
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Accept': 'application/json',
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            }
            
            response = requests.get(url, headers=headers, timeout=15, verify=False)
            
            if response.status_code == 200:
                data = response.json()
                if ('chart' in data and 
                    'result' in data['chart'] and 
                    data['chart']['result'] and 
                    len(data['chart']['result']) > 0):
                    
                    result = data['chart']['result'][0]
                    meta = result.get('meta', {})
                    
                    current_price = (meta.get('regularMarketPrice') or 
                                   meta.get('previousClose') or 
                                   meta.get('ask') or 
                                   meta.get('bid'))
                    
                    if current_price:
                        previous_close = meta.get('previousClose', current_price)
                        currency = meta.get('currency', 'USD')
                        exchange_name = meta.get('exchangeName', 'Unknown')
                        
                        # Get exchange rate
                        self.get_exchange_rate()
                        
                        # Determine if we need currency conversion
                        if currency == 'INR':
                            # Indian stocks - prices already in INR
                            current_price_usd = round(float(current_price) / self.usd_to_inr_rate, 2)
                            current_price_inr = round(float(current_price), 2)
                            previous_close_usd = round(float(previous_close) / self.usd_to_inr_rate, 2)
                            previous_close_inr = round(float(previous_close), 2)
                            open_price_usd = round(float(meta.get('regularMarketOpen', current_price)) / self.usd_to_inr_rate, 2)
                            open_price_inr = round(float(meta.get('regularMarketOpen', current_price)), 2)
                            high_usd = round(float(meta.get('regularMarketDayHigh', current_price)) / self.usd_to_inr_rate, 2)
                            high_inr = round(float(meta.get('regularMarketDayHigh', current_price)), 2)
                            low_usd = round(float(meta.get('regularMarketDayLow', current_price)) / self.usd_to_inr_rate, 2)
                            low_inr = round(float(meta.get('regularMarketDayLow', current_price)), 2)
                        else:
                            # Non-Indian stocks - convert USD to INR
                            current_price_usd = round(float(current_price), 2)
                            current_price_inr = self.convert_to_inr(float(current_price))
                            previous_close_usd = round(float(previous_close), 2)
                            previous_close_inr = self.convert_to_inr(float(previous_close))
                            open_price_usd = round(float(meta.get('regularMarketOpen', current_price)), 2)
                            open_price_inr = self.convert_to_inr(float(meta.get('regularMarketOpen', current_price)))
                            high_usd = round(float(meta.get('regularMarketDayHigh', current_price)), 2)
                            high_inr = self.convert_to_inr(float(meta.get('regularMarketDayHigh', current_price)))
                            low_usd = round(float(meta.get('regularMarketDayLow', current_price)), 2)
                            low_inr = self.convert_to_inr(float(meta.get('regularMarketDayLow', current_price)))
                        
                        stock_info = {
                            'symbol': formatted_symbol,
                            'original_symbol': symbol,
                            'company_name': meta.get('longName', meta.get('shortName', f'{symbol} Corporation')),
                            'current_price_usd': current_price_usd,
                            'current_price_inr': current_price_inr,
                            'previous_close_usd': previous_close_usd,
                            'previous_close_inr': previous_close_inr,
                            'open_price_usd': open_price_usd,
                            'open_price_inr': open_price_inr,
                            'high_usd': high_usd,
                            'high_inr': high_inr,
                            'low_usd': low_usd,
                            'low_inr': low_inr,
                            'volume': int(meta.get('regularMarketVolume', 0)),
                            'market_cap': meta.get('marketCap', 'N/A'),
                            'pe_ratio': meta.get('trailingPE', 'N/A'),
                            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            'currency': currency,
                            'exchange_name': exchange_name,
                            'market_state': meta.get('marketState', 'UNKNOWN'),
                            'exchange_rate': self.usd_to_inr_rate,
                            'timezone': meta.get('exchangeTimezoneName', 'Unknown')
                        }
                        
                        # Calculate changes
                        if currency == 'INR':
                            change_inr = current_price_inr - previous_close_inr
                            change_usd = current_price_usd - previous_close_usd
                        else:
                            change_usd = current_price_usd - previous_close_usd
                            change_inr = current_price_inr - previous_close_inr
                        
                        change_percent = (change_usd / previous_close_usd) * 100 if previous_close_usd > 0 else 0
                        
                        stock_info['change_usd'] = round(change_usd, 2)
                        stock_info['change_inr'] = round(change_inr, 2)
                        stock_info['change_percent'] = round(change_percent, 2)
                        
                        # Backward compatibility
                        stock_info['current_price'] = current_price_usd if currency != 'INR' else current_price_inr
                        stock_info['previous_close'] = previous_close_usd if currency != 'INR' else previous_close_inr
                        stock_info['open_price'] = open_price_usd if currency != 'INR' else open_price_inr
                        stock_info['high'] = high_usd if currency != 'INR' else high_inr
                        stock_info['low'] = low_usd if currency != 'INR' else low_inr
                        stock_info['change'] = change_usd if currency != 'INR' else change_inr
                        
                        return stock_info
            return None
        except Exception as e:
            print(f"Error with Yahoo Finance for {symbol}: {e}")
            return None
    
    def try_alternative_symbols(self, original_symbol):
        """Try different symbol formats if the original fails"""
        alternatives = [
            original_symbol,
            f"{original_symbol}.NS",  # NSE
            f"{original_symbol}.BO",  # BSE
            f"{original_symbol}.L",   # London
            f"{original_symbol}.TO",  # Toronto
            f"{original_symbol}.AX",  # Australia
        ]
        
        for symbol in alternatives:
            print(f"Trying symbol: {symbol}")
            data = self.get_yahoo_data(symbol)
            if data:
                return data
        
        return None
    
    def get_detailed_info(self):
        """Get detailed stock information from multiple sources"""
        # Try the symbol as provided first
        data = self.get_yahoo_data(self.symbol)
        if data:
            return data
        
        # Try alternative symbol formats
        data = self.try_alternative_symbols(self.symbol)
        if data:
            return data
        
        return None
    
    def get_live_price(self):
        """Get just the current price"""
        info = self.get_detailed_info()
        return info['current_price'] if info else None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/popular-stocks')
def get_popular_stocks():
    """API endpoint to get popular stocks by market"""
    try:
        fetcher = GlobalStockFetcher()
        return jsonify({
            'success': True,
            'markets': fetcher.popular_stocks
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Error getting popular stocks: {str(e)}'
        }), 500

@app.route('/api/exchange-rate')
def get_exchange_rate_api():
    """API endpoint to get current USD to INR exchange rate"""
    try:
        fetcher = GlobalStockFetcher()
        rate = fetcher.get_exchange_rate()
        return jsonify({
            'success': True,
            'usd_to_inr': rate,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Error getting exchange rate: {str(e)}'
        }), 500

@app.route('/api/stock/<symbol>')
def get_stock_data(symbol):
    """API endpoint to get stock data from any market"""
    try:
        fetcher = GlobalStockFetcher(symbol.upper())
        info = fetcher.get_detailed_info()
        
        if info:
            return jsonify({
                'success': True,
                'data': info
            })
        else:
            return jsonify({
                'success': False,
                'error': f'Unable to fetch data for "{symbol}". Try: NSE stocks (add .NS), BSE stocks (add .BO), or popular symbols like AAPL, MSFT, RELIANCE.NS, TCS.NS'
            }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500

@app.route('/api/price/<symbol>')
def get_stock_price(symbol):
    """API endpoint to get just the current price"""
    try:
        fetcher = GlobalStockFetcher(symbol.upper())
        price = fetcher.get_live_price()
        
        if price:
            return jsonify({
                'success': True,
                'symbol': symbol.upper(),
                'price': round(price, 2)
            })
        else:
            return jsonify({
                'success': False,
                'error': f'Unable to fetch price for "{symbol}". Try adding exchange suffix (.NS, .BO, etc.)'
            }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500

@app.route('/api/test')
def test_connection():
    """Test endpoint to check if the service is working"""
    try:
        # Test with multiple markets
        test_symbols = ['AAPL', 'RELIANCE.NS', 'TCS.NS']
        results = []
        
        for symbol in test_symbols:
            fetcher = GlobalStockFetcher(symbol)
            info = fetcher.get_detailed_info()
            if info:
                results.append(f"{symbol}: ${info['current_price_usd']:.2f} (₹{info['current_price_inr']:.2f})")
        
        if results:
            return jsonify({
                'success': True,
                'message': 'Multi-market service is working properly',
                'test_data': results
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Service test failed - unable to fetch any data'
            }), 500
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Service test error: {str(e)}'
        }), 500

if __name__ == '__main__':
    print("🚀 Starting Global Stock Price Web App...")
    print("🌐 Access the app at: http://localhost:5000")
    print("🌍 Supports: Indian (NSE/BSE), US, European, Asian markets")
    print("💱 Prices displayed in both USD and INR")
    print("📝 Using alternative data sources to bypass SSL issues")
    print("⚡ It may take a moment to load stock data on first request")
    print("\n📊 Example symbols to try:")
    print("   Indian: RELIANCE.NS, TCS.NS, HDFCBANK.NS, ITC.NS")
    print("   US: AAPL, MSFT, GOOGL, TSLA")
    print("   European: ASML.AS, SAP")
    app.run(debug=True, host='0.0.0.0', port=5000) 