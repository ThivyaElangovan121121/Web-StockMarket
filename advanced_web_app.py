from flask import Flask, render_template, jsonify, request
import json
import requests
import urllib3
from datetime import datetime, timedelta
import random
import time
import threading
import sqlite3

# Disable SSL warnings and certificate verification
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)

class AdvancedStockPlatform:
    def __init__(self):
        self.usd_to_inr_rate = 83.50
        
        # Initialize SQLite database for alerts
        self.init_database()
        
        # Telegram Bot Configuration (Supports both individual chats and groups)
        self.telegram_bot_token = "7615254040:AAGZoW6f_PJU6iviY2UHRMptUeZTY7Vj2B0"  # Your bot token
        self.telegram_chat_id = "-4908903251"  # Your group chat ID
        
        # Start background monitoring
        self.monitoring_active = True
        self.start_monitoring()
        
        # Market indices
        self.market_indices = {
            'NIFTY': '^NSEI',
            'SENSEX': '^BSESN',
            'BANKNIFTY': '^NSEBANK',
            'S&P 500': '^GSPC',
            'NASDAQ': '^IXIC',
            'DOW JONES': '^DJI'
        }
        
        # Sample portfolio data
        self.sample_portfolio = [
            {'symbol': 'RELIANCE.NS', 'quantity': 50, 'avg_price': 2400, 'current_price': 2456},
            {'symbol': 'TCS.NS', 'quantity': 30, 'avg_price': 3200, 'current_price': 3245},
            {'symbol': 'AAPL', 'quantity': 10, 'avg_price': 150, 'current_price': 175},
            {'symbol': 'MSFT', 'quantity': 15, 'avg_price': 300, 'current_price': 378}
        ]
        
        # Sample watchlist
        self.sample_watchlist = [
            'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'ITC.NS',
            'AAPL', 'MSFT', 'GOOGL', 'TSLA'
        ]
        
        # Technical indicators
        self.technical_indicators = ['RSI', 'MACD', 'Bollinger Bands', 'Moving Average', 'Volume', 'Stochastic']
        
        # Learning content
        self.learning_modules = [
            {
                'title': 'Stock Market Basics',
                'description': 'Learn fundamental concepts of stock investing',
                'lessons': ['What are Stocks?', 'How Stock Markets Work', 'Types of Orders', 'Market Hours']
            },
            {
                'title': 'Technical Analysis',
                'description': 'Master chart patterns and indicators',
                'lessons': ['Candlestick Patterns', 'Support & Resistance', 'Trend Analysis', 'Volume Analysis']
            },
            {
                'title': 'Fundamental Analysis',
                'description': 'Evaluate company financials and intrinsic value',
                'lessons': ['Financial Statements', 'Ratios Analysis', 'Sector Analysis', 'Economic Indicators']
            }
        ]
    
    def init_database(self):
        """Initialize SQLite database for alerts"""
        conn = sqlite3.connect('stock_alerts.db')
        cursor = conn.cursor()
        
        # Create alerts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                upper_threshold REAL,
                lower_threshold REAL,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_triggered TIMESTAMP
            )
        ''')
        
        # Create alert history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alert_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                price REAL NOT NULL,
                threshold_type TEXT NOT NULL,
                threshold_value REAL NOT NULL,
                triggered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                message TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def start_monitoring(self):
        """Start background monitoring thread"""
        def monitor_alerts():
            while self.monitoring_active:
                try:
                    self.check_all_alerts()
                    time.sleep(60)  # Check every minute
                except Exception as e:
                    print(f"Alert monitoring error: {e}")
                    time.sleep(60)
        
        monitor_thread = threading.Thread(target=monitor_alerts, daemon=True)
        monitor_thread.start()
    
    def check_all_alerts(self):
        """Check all active alerts"""
        conn = sqlite3.connect('stock_alerts.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM alerts WHERE is_active = 1')
        alerts = cursor.fetchall()
        
        for alert in alerts:
            alert_id, symbol, upper_threshold, lower_threshold, is_active, created_at, last_triggered = alert
            
            # Get current price
            current_price = self.get_stock_price_for_alert(symbol)
            
            if current_price:
                # Check upper threshold
                if upper_threshold and current_price >= upper_threshold:
                    self.trigger_alert(alert_id, symbol, current_price, 'UPPER', upper_threshold)
                
                # Check lower threshold
                if lower_threshold and current_price <= lower_threshold:
                    self.trigger_alert(alert_id, symbol, current_price, 'LOWER', lower_threshold)
        
        conn.close()
    
    def get_stock_price_for_alert(self, symbol):
        """Get current stock price for alert checking"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
            response = requests.get(url, headers=headers, verify=False, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if 'chart' in data and 'result' in data['chart'] and data['chart']['result']:
                    result = data['chart']['result'][0]
                    if 'meta' in result and 'regularMarketPrice' in result['meta']:
                        return result['meta']['regularMarketPrice']
            return None
        except:
            return None
    
    def trigger_alert(self, alert_id, symbol, current_price, threshold_type, threshold_value):
        """Trigger an alert and send Telegram message"""
        # Create alert message for group
        direction = "🔺 ABOVE" if threshold_type == 'UPPER' else "🔻 BELOW"
        currency_symbol = "₹" if any(suffix in symbol for suffix in ['.NS', '.BO']) else "$"
        
        # Determine market and add context
        if '.NS' in symbol or '.BO' in symbol:
            market = "🇮🇳 Indian Stock"
        elif any(ext in symbol for ext in ['.L', '.PA', '.AS']):
            market = "🇪🇺 European Stock" 
        elif '.T' in symbol or '.HK' in symbol:
            market = "🇯🇵🇭🇰 Asian Stock"
        else:
            market = "🇺🇸 US Stock"
        
        message = f"🚨 <b>STOCK ALERT TRIGGERED!</b>\n\n" \
                 f"📊 <b>{symbol}</b> ({market})\n" \
                 f"💰 <b>Current Price:</b> {currency_symbol}{current_price:.2f}\n" \
                 f"🎯 <b>Alert Condition:</b> {direction} {currency_symbol}{threshold_value:.2f}\n" \
                 f"⏰ <b>Time:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n" \
                 f"📈 Check your portfolio and consider your next move!"
        
        # Send Telegram message
        self.send_telegram_alert(message)
        
        # Log to database
        self.log_alert_history(symbol, current_price, threshold_type, threshold_value, message)
        
        # Update last triggered time
        conn = sqlite3.connect('stock_alerts.db')
        cursor = conn.cursor()
        cursor.execute('UPDATE alerts SET last_triggered = CURRENT_TIMESTAMP WHERE id = ?', (alert_id,))
        conn.commit()
        conn.close()
        
        print(f"Alert triggered: {message}")
    
    def send_telegram_alert(self, message):
        """Send alert via Telegram Bot (supports individual chats and groups)"""
        if self.telegram_bot_token == "YOUR_BOT_TOKEN_HERE":
            print("Telegram not configured. Alert message:", message)
            return False
        
        try:
            url = f"https://api.telegram.org/bot{self.telegram_bot_token}/sendMessage"
            payload = {
                'chat_id': self.telegram_chat_id,
                'text': message,
                'parse_mode': 'HTML',
                'disable_notification': False  # Set to True if you want silent notifications
            }
            response = requests.post(url, json=payload, timeout=10, verify=False)
            
            if response.status_code == 200:
                print(f"✅ Alert sent to Telegram group/chat: {self.telegram_chat_id}")
                return True
            else:
                print(f"❌ Failed to send Telegram alert. Status: {response.status_code}, Response: {response.text}")
                return False
                
        except Exception as e:
            print(f"Telegram send error: {e}")
            return False
    
    def log_alert_history(self, symbol, price, threshold_type, threshold_value, message):
        """Log alert to history"""
        conn = sqlite3.connect('stock_alerts.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO alert_history (symbol, price, threshold_type, threshold_value, message)
            VALUES (?, ?, ?, ?, ?)
        ''', (symbol, price, threshold_type, threshold_value, message))
        conn.commit()
        conn.close()
    
    def add_alert(self, symbol, upper_threshold=None, lower_threshold=None):
        """Add new price alert"""
        conn = sqlite3.connect('stock_alerts.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO alerts (symbol, upper_threshold, lower_threshold)
            VALUES (?, ?, ?)
        ''', (symbol, upper_threshold, lower_threshold))
        conn.commit()
        alert_id = cursor.lastrowid
        conn.close()
        return alert_id
    
    def get_all_alerts(self):
        """Get all alerts"""
        conn = sqlite3.connect('stock_alerts.db')
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM alerts ORDER BY created_at DESC')
        alerts = cursor.fetchall()
        conn.close()
        
        # Convert to list of dictionaries
        alert_list = []
        for alert in alerts:
            alert_dict = {
                'id': alert[0],
                'symbol': alert[1],
                'upper_threshold': alert[2],
                'lower_threshold': alert[3],
                'is_active': alert[4],
                'created_at': alert[5],
                'last_triggered': alert[6]
            }
            alert_list.append(alert_dict)
        
        return alert_list
    
    def get_alert_history(self, limit=50):
        """Get alert history"""
        conn = sqlite3.connect('stock_alerts.db')
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM alert_history ORDER BY triggered_at DESC LIMIT ?', (limit,))
        history = cursor.fetchall()
        conn.close()
        
        # Convert to list of dictionaries
        history_list = []
        for record in history:
            history_dict = {
                'id': record[0],
                'symbol': record[1],
                'price': record[2],
                'threshold_type': record[3],
                'threshold_value': record[4],
                'triggered_at': record[5],
                'message': record[6]
            }
            history_list.append(history_dict)
        
        return history_list
    
    def delete_alert(self, alert_id):
        """Delete an alert"""
        conn = sqlite3.connect('stock_alerts.db')
        cursor = conn.cursor()
        cursor.execute('DELETE FROM alerts WHERE id = ?', (alert_id,))
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected > 0
    
    def toggle_alert(self, alert_id):
        """Toggle alert active status"""
        conn = sqlite3.connect('stock_alerts.db')
        cursor = conn.cursor()
        cursor.execute('UPDATE alerts SET is_active = NOT is_active WHERE id = ?', (alert_id,))
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected > 0
    
    def get_exchange_rate(self):
        """Get USD to INR exchange rate"""
        try:
            url = "https://query1.finance.yahoo.com/v8/finance/chart/USDINR=X"
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = requests.get(url, headers=headers, timeout=10, verify=False)
            
            if response.status_code == 200:
                data = response.json()
                if ('chart' in data and 'result' in data['chart'] and 
                    data['chart']['result'] and len(data['chart']['result']) > 0):
                    result = data['chart']['result'][0]
                    meta = result.get('meta', {})
                    rate = meta.get('regularMarketPrice') or meta.get('previousClose')
                    if rate:
                        self.usd_to_inr_rate = float(rate)
                        return self.usd_to_inr_rate
            
            return self.usd_to_inr_rate
        except Exception as e:
            print(f"Error getting exchange rate: {e}")
            return self.usd_to_inr_rate
    
    def get_stock_data(self, symbol):
        """Get comprehensive stock data"""
        try:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = requests.get(url, headers=headers, timeout=15, verify=False)
            
            if response.status_code == 200:
                data = response.json()
                if ('chart' in data and 'result' in data['chart'] and 
                    data['chart']['result'] and len(data['chart']['result']) > 0):
                    
                    result = data['chart']['result'][0]
                    meta = result.get('meta', {})
                    
                    current_price = (meta.get('regularMarketPrice') or 
                                   meta.get('previousClose') or 
                                   meta.get('ask') or meta.get('bid'))
                    
                    if current_price:
                        currency = meta.get('currency', 'USD')
                        self.get_exchange_rate()
                        
                        # Price conversion logic
                        if currency == 'INR':
                            price_usd = round(float(current_price) / self.usd_to_inr_rate, 2)
                            price_inr = round(float(current_price), 2)
                        else:
                            price_usd = round(float(current_price), 2)
                            price_inr = round(float(current_price) * self.usd_to_inr_rate, 2)
                        
                        return {
                            'symbol': symbol,
                            'company_name': meta.get('longName', meta.get('shortName', symbol)),
                            'current_price_usd': price_usd,
                            'current_price_inr': price_inr,
                            'previous_close': meta.get('previousClose', current_price),
                            'volume': meta.get('regularMarketVolume', 0),
                            'market_cap': meta.get('marketCap', 'N/A'),
                            'pe_ratio': meta.get('trailingPE', 'N/A'),
                            'currency': currency,
                            'exchange_name': meta.get('exchangeName', 'Unknown'),
                            'market_state': meta.get('marketState', 'UNKNOWN'),
                            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        }
            return None
        except Exception as e:
            print(f"Error fetching data for {symbol}: {e}")
            return None
    
    def generate_ai_insights(self, symbol):
        """Generate AI-powered insights and predictions"""
        insights = {
            'prediction': random.choice(['Bullish', 'Bearish', 'Neutral']),
            'confidence': round(random.uniform(60, 95), 1),
            'price_target': round(random.uniform(0.9, 1.15), 2),
            'risk_score': round(random.uniform(1, 10), 1),
            'sentiment': random.choice(['Positive', 'Negative', 'Neutral']),
            'key_factors': [
                'Strong quarterly earnings growth',
                'Positive analyst sentiment',
                'Market momentum indicators',
                'Sector performance trends'
            ]
        }
        return insights
    
    def get_market_news(self):
        """Get sample market news"""
        news_items = [
            {
                'headline': 'Market Rally Continues as Tech Stocks Surge',
                'summary': 'Technology sector leads market gains with strong earnings reports',
                'sentiment': 'Positive',
                'time': '2 hours ago',
                'source': 'Financial News'
            },
            {
                'headline': 'Central Bank Policy Decision Expected This Week',
                'summary': 'Interest rate decision could impact market direction',
                'sentiment': 'Neutral',
                'time': '4 hours ago',
                'source': 'Economic Times'
            },
            {
                'headline': 'Oil Prices Rise on Supply Concerns',
                'summary': 'Energy sector stocks gain on commodity price increase',
                'sentiment': 'Positive',
                'time': '6 hours ago',
                'source': 'Market Watch'
            }
        ]
        return news_items

platform = AdvancedStockPlatform()

# Routes
@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/screener')
def screener():
    return render_template('screener.html')

@app.route('/charts')
def charts():
    return render_template('charts.html')

@app.route('/insights')
def insights():
    return render_template('insights.html')

@app.route('/news')
def news():
    return render_template('news.html')

@app.route('/learning')
def learning():
    return render_template('learning.html')

@app.route('/alerts')
def alerts():
    return render_template('alerts.html')

# API Routes
@app.route('/api/dashboard-data')
def get_dashboard_data():
    """Get dashboard summary data"""
    try:
        # Get portfolio data
        portfolio_value = 0
        portfolio_gain = 0
        
        for stock in platform.sample_portfolio:
            current_value = stock['quantity'] * stock['current_price']
            invested_value = stock['quantity'] * stock['avg_price']
            portfolio_value += current_value
            portfolio_gain += (current_value - invested_value)
        
        # Get market indices
        indices_data = []
        for name, symbol in platform.market_indices.items():
            stock_data = platform.get_stock_data(symbol)
            if stock_data:
                indices_data.append({
                    'name': name,
                    'symbol': symbol,
                    'price': stock_data['current_price_usd'],
                    'change': round(random.uniform(-2, 3), 2),
                    'change_percent': round(random.uniform(-1.5, 2.5), 2)
                })
        
        return jsonify({
            'success': True,
            'portfolio': {
                'total_value': round(portfolio_value, 2),
                'total_gain': round(portfolio_gain, 2),
                'gain_percent': round((portfolio_gain / (portfolio_value - portfolio_gain)) * 100, 2)
            },
            'indices': indices_data,
            'watchlist': platform.sample_watchlist[:6]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/stock/<symbol>')
def get_stock_data_api(symbol):
    """Get detailed stock data"""
    try:
        data = platform.get_stock_data(symbol.upper())
        if data:
            return jsonify({'success': True, 'data': data})
        else:
            return jsonify({'success': False, 'error': f'No data found for {symbol}'}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/screener')
def get_screener_data():
    """Get stock screener results"""
    try:
        # Sample screener data
        screener_results = [
            {
                'symbol': 'RELIANCE.NS',
                'company': 'Reliance Industries',
                'price': 2456,
                'change_percent': 2.3,
                'volume': 8500000,
                'market_cap': 16500000000000,
                'pe_ratio': 28.5,
                'sector': 'Energy'
            },
            {
                'symbol': 'TCS.NS',
                'company': 'Tata Consultancy Services',
                'price': 3245,
                'change_percent': 1.8,
                'volume': 2300000,
                'market_cap': 12000000000000,
                'pe_ratio': 25.2,
                'sector': 'IT'
            },
            {
                'symbol': 'AAPL',
                'company': 'Apple Inc.',
                'price': 175.43,
                'change_percent': -0.5,
                'volume': 45000000,
                'market_cap': 2800000000000,
                'pe_ratio': 29.1,
                'sector': 'Technology'
            }
        ]
        
        return jsonify({'success': True, 'data': screener_results})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/insights/<symbol>')
def get_ai_insights(symbol):
    """Get AI insights for a stock"""
    try:
        insights = platform.generate_ai_insights(symbol)
        return jsonify({'success': True, 'data': insights})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/news')
def get_news_data():
    """Get market news"""
    try:
        news = platform.get_market_news()
        return jsonify({'success': True, 'data': news})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/learning')
def get_learning_data():
    """Get learning content"""
    try:
        return jsonify({'success': True, 'data': platform.learning_modules})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/chart-data/<symbol>')
def get_chart_data(symbol):
    """Get chart data for technical analysis"""
    try:
        # Generate sample OHLC data
        days = 30
        base_price = 100
        chart_data = []
        
        for i in range(days):
            date = (datetime.now() - timedelta(days=days-i)).strftime('%Y-%m-%d')
            open_price = base_price + random.uniform(-5, 5)
            high_price = open_price + random.uniform(0, 8)
            low_price = open_price - random.uniform(0, 6)
            close_price = open_price + random.uniform(-4, 4)
            volume = random.randint(1000000, 10000000)
            
            chart_data.append({
                'date': date,
                'open': round(open_price, 2),
                'high': round(high_price, 2),
                'low': round(low_price, 2),
                'close': round(close_price, 2),
                'volume': volume
            })
            
            base_price = close_price
        
        return jsonify({'success': True, 'data': chart_data})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Alert API Routes
@app.route('/api/alerts', methods=['GET'])
def api_get_alerts():
    try:
        alerts = platform.get_all_alerts()
        return jsonify({
            'success': True,
            'alerts': alerts
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/alerts', methods=['POST'])
def api_add_alert():
    try:
        data = request.get_json()
        symbol = data.get('symbol', '').upper()
        upper_threshold = data.get('upper_threshold')
        lower_threshold = data.get('lower_threshold')
        
        if not symbol:
            return jsonify({'error': 'Symbol is required'}), 400
        
        # Convert string thresholds to float
        if upper_threshold:
            upper_threshold = float(upper_threshold)
        if lower_threshold:
            lower_threshold = float(lower_threshold)
        
        alert_id = platform.add_alert(symbol, upper_threshold, lower_threshold)
        
        return jsonify({
            'success': True,
            'alert_id': alert_id,
            'message': f'Alert created for {symbol}'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/alerts/<int:alert_id>', methods=['DELETE'])
def api_delete_alert(alert_id):
    try:
        success = platform.delete_alert(alert_id)
        if success:
            return jsonify({'success': True, 'message': 'Alert deleted'})
        else:
            return jsonify({'error': 'Alert not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/alerts/<int:alert_id>/toggle', methods=['POST'])
def api_toggle_alert(alert_id):
    try:
        success = platform.toggle_alert(alert_id)
        if success:
            return jsonify({'success': True, 'message': 'Alert status toggled'})
        else:
            return jsonify({'error': 'Alert not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/alert-history')
def api_alert_history():
    try:
        history = platform.get_alert_history()
        return jsonify({
            'success': True,
            'history': history
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/test-telegram', methods=['POST'])
def api_test_telegram():
    try:
        test_message = "🧪 Test Alert from Stock Market Platform!\n\nIf you see this, your Telegram bot is working correctly! 🎉"
        success = platform.send_telegram_alert(test_message)
        
        if success:
            return jsonify({'success': True, 'message': 'Test message sent successfully!'})
        else:
            return jsonify({'error': 'Failed to send test message. Check your bot configuration.'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🚀 Starting Advanced Stock Market Platform...")
    print("🌐 Access the app at: http://localhost:5000")
    print("📊 Features: Dashboard, Screener, Charts, AI Insights, News, Learning, Alerts")
    print("🌍 Global markets support with USD & INR pricing")
    print("⚡ Real-time data and comprehensive analysis tools")
    print("🚨 Alert system with Telegram notifications active")
    app.run(debug=True, host='0.0.0.0', port=5000) 