"""
Configuration file for Album Creator Bot
Edit these values directly - no need to set environment variables
"""

# Telegram API Configuration
API_ID = 12345678  # Replace with your API ID from my.telegram.org
API_HASH = "your_api_hash_here"  # Replace with your API hash from my.telegram.org
BOT_TOKEN = "your_bot_token_here"  # Replace with your bot token from @BotFather

# MongoDB Configuration
MONGO_DB_URI = "mongodb+srv://username:password@cluster.mongodb.net/album_bot"  # Replace with your MongoDB connection string

# Admin Configuration
ADMIN_IDS = [123456789, 987654321]  # Replace with admin user IDs (comma-separated list)

# Support Username (can be changed by admin via bot command)
SUPPORT_USERNAME = "@fybadmins"

# Free User Limit (resets daily)
FREE_USER_LIMIT = 100
