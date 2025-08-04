# 📱 Telegram Group Alert Setup Guide

## Step 1: Create Your Telegram Bot

1. **Open Telegram** and search for `@BotFather`
2. **Start a conversation** with BotFather
3. **Send the command**: `/newbot`
4. **Choose a name** for your bot (e.g., "Stock Alerts Bot")
5. **Choose a username** for your bot (must end with 'bot', e.g., "stockalerts_bot")
6. **Copy the Bot Token** that BotFather provides (looks like: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

## Step 2: Create and Setup Telegram Group

1. **Create a new group** in Telegram
2. **Give it a name** (e.g., "Stock Market Alerts", "Trading Group")
3. **Add your bot** to the group:
   - Go to group settings → Add members
   - Search for your bot username
   - Add the bot to the group
4. **Make bot admin** (optional but recommended):
   - Go to group settings → Administrators
   - Add your bot as admin
5. **Send a test message** in the group (any message)

## Step 3: Get Your Group Chat ID

### Method 1: Using API (Recommended)
1. **Send any message** in your group after adding the bot
2. **Open your browser** and go to:
   ```
   https://api.telegram.org/bot[YOUR_BOT_TOKEN]/getUpdates
   ```
   Replace `[YOUR_BOT_TOKEN]` with your actual bot token
3. **Find your Group Chat ID** in the JSON response:
   - Look for `"chat":{"id":-1001234567890}`
   - Group IDs are **negative numbers** starting with `-100`
   - Example: `-1001234567890`

### Method 2: Using Group Info Bot
1. Add `@userinfobot` to your group
2. It will show the group Chat ID
3. Remove the bot after getting the ID

## Step 4: Configure the Application

1. **Open** `advanced_web_app.py`
2. **Find these lines** (around line 17-18):
   ```python
   self.telegram_bot_token = "YOUR_BOT_TOKEN_HERE"
   self.telegram_chat_id = "YOUR_GROUP_CHAT_ID_HERE"
   ```
3. **Replace** with your actual values:
   ```python
   self.telegram_bot_token = "123456789:ABCdefGHIjklMNOpqrsTUVwxyz"
   self.telegram_chat_id = "-1001234567890"  # Note: Negative number for groups
   ```

**⚠️ Important:** Group Chat IDs are always **negative numbers** starting with `-100`

## Step 5: Restart the Application

1. **Stop the current app** (Ctrl+C in terminal)
2. **Restart with**: `python advanced_web_app.py`

## Step 6: Test Your Group Setup

1. **Go to** the Alerts page: `http://localhost:5000/alerts`
2. **Click** "🧪 Test Group Alert" button
3. **Check your Telegram group** - you should receive a test message!

## 🚨 Alert Message Format

When alerts trigger, your group will receive messages like:
```
🚨 STOCK ALERT TRIGGERED!

📊 AAPL (🇺🇸 US Stock)
💰 Current Price: $175.50
🎯 Alert Condition: 🔺 ABOVE $175.00
⏰ Time: 2025-08-04 15:30:00

📈 Check your portfolio and consider your next move!
```

## 🔧 Troubleshooting

**❌ "Failed to send test message"**
- Check that your bot token is correct
- Ensure you've started a chat with your bot
- Verify your chat ID is correct

**❌ Bot not responding**
- Make sure you've sent at least one message to your bot
- Check that the bot username is correct
- Try regenerating the bot token via BotFather

**❌ Wrong Chat ID**
- Visit the getUpdates URL again after sending a fresh message
- Look for the most recent message in the JSON response
- Copy the "id" field from the "chat" object

## 📝 Example Configuration

Here's what your configuration should look like:

```python
# In advanced_web_app.py (lines 17-18)
self.telegram_bot_token = "1234567890:ABCdefGHIjklMNOpqrsTUVwxyz123456"
self.telegram_chat_id = "-1001234567890"  # Group ID (negative number)
```

**Important Notes:**
- Individual chat IDs are positive numbers (e.g., `123456789`)
- Group chat IDs are negative numbers starting with `-100` (e.g., `-1001234567890`)
- Use group IDs for alerts to be shared with multiple people

## 🎯 Creating Alerts

Once setup is complete, you can:
- ✅ Add multiple stock symbols
- ✅ Set upper and lower price thresholds
- ✅ Pause/resume alerts
- ✅ View alert history
- ✅ Get instant notifications on your phone!

## 🔄 Background Monitoring

The system automatically:
- Checks prices every 60 seconds
- Compares against your thresholds
- Sends Telegram alerts when triggered
- Logs all activities to the database

## 🆘 Need Help?

If you're still having trouble:
1. Double-check all steps above
2. Ensure your internet connection is working
3. Try creating a new bot if the current one isn't working
4. Check the terminal for any error messages

**Happy Trading! 📈🚀** 