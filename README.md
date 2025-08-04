# CTS Stock Price Monitor

A Python application to fetch and monitor live stock prices for CTS (or any stock symbol) using Yahoo Finance data.

## Features

- 📈 **Real-time stock prices** - Get current market prices
- 📊 **Detailed information** - View comprehensive stock data including volume, market cap, P/E ratio
- 🖥️ **CLI Interface** - Command-line tool for quick price checks
- 🌐 **Web Interface** - Beautiful web dashboard for monitoring stocks
- 🔄 **Auto-refresh** - Automatic price updates every 30 seconds
- 📱 **Responsive Design** - Works on desktop and mobile devices

## Prerequisites

- Python 3.7 or higher
- Internet connection (for fetching live data)

## Installation

1. **Clone or download this project** to your local machine

2. **Navigate to the project directory:**
   ```bash
   cd CTS-Stock-Monitor
   ```

3. **Install required dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Method 1: Command Line Interface (CLI)

Run the CLI version for quick stock price checks:

```bash
python stock_price_fetcher.py
```

**CLI Features:**
- Get current price only
- View detailed stock information
- Live monitoring with 30-second updates
- Interactive menu system

### Method 2: Web Interface

Launch the web application for a modern dashboard experience:

```bash
python web_app.py
```

Then open your browser and go to: `http://localhost:5000`

**Web Features:**
- Beautiful, responsive interface
- Real-time price updates
- Auto-refresh functionality
- Support for any stock symbol
- Detailed market information display

## API Endpoints

The web application also provides REST API endpoints:

- `GET /api/stock/<symbol>` - Get detailed stock information
- `GET /api/price/<symbol>` - Get current price only

Example:
```
GET http://localhost:5000/api/stock/CTS
GET http://localhost:5000/api/price/AAPL
```

## Stock Information Displayed

- **Current Price** - Real-time stock price
- **Change & Change %** - Daily price movement
- **Previous Close** - Previous trading day's closing price
- **Open** - Today's opening price
- **High/Low** - Daily price range
- **Volume** - Number of shares traded
- **Market Cap** - Company's market capitalization
- **P/E Ratio** - Price-to-earnings ratio

## Customization

### Change Default Stock Symbol

In `stock_price_fetcher.py`, modify the default symbol:

```python
# Change from CTS to any other symbol
fetcher = StockPriceFetcher("AAPL")  # For Apple Inc.
```

### Modify Refresh Interval

In `stock_price_fetcher.py`, change the monitoring interval:

```python
time.sleep(30)  # Change to desired seconds
```

In `templates/index.html`, modify the auto-refresh interval:

```javascript
autoRefreshInterval = setInterval(fetchStockData, 30000);  // 30 seconds
```

## Data Source

This application uses the **yfinance** library to fetch data from Yahoo Finance. The data includes:

- Real-time prices (with ~15-20 minute delay for free tier)
- Historical data
- Company information
- Market statistics

## Troubleshooting

### Common Issues

1. **"No data available" error:**
   - Check your internet connection
   - Verify the stock symbol is correct
   - Some symbols might not be available on Yahoo Finance

2. **Import errors:**
   - Ensure all dependencies are installed: `pip install -r requirements.txt`
   - Check Python version (3.7+ required)

3. **Web app not loading:**
   - Make sure port 5000 is not in use
   - Check firewall settings
   - Try running with: `python web_app.py`

### Rate Limiting

Yahoo Finance may rate limit requests. If you encounter issues:
- Reduce refresh frequency
- Add delays between requests
- Consider using a paid API for high-frequency trading applications

## File Structure

```
CTS-Stock-Monitor/
├── stock_price_fetcher.py   # Main CLI application
├── web_app.py              # Flask web application
├── requirements.txt        # Python dependencies
├── README.md              # This file
└── templates/
    └── index.html         # Web interface template
```

## Dependencies

- **yfinance** - Yahoo Finance data fetcher
- **pandas** - Data manipulation
- **flask** - Web framework
- **requests** - HTTP library

## License

This project is for educational and personal use. Please check Yahoo Finance's terms of service for commercial usage guidelines.

## Contributing

Feel free to fork this project and submit pull requests for improvements!

## Support

If you encounter any issues or have questions, please check the troubleshooting section or create an issue in the project repository.

---

**Happy Trading! 📈** 