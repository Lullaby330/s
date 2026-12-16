# Album Creator Bot - Enhanced Version

A Telegram bot that combines images and videos into beautiful albums (media groups) with premium access control, admin features, and broadcast system.

## Features

### Core Features
- 📸 Combine multiple photos and videos
- 🎬 Automatic grouping into media albums
- ✅ Easy-to-use interface with buttons
- 🗑️ Clear queue anytime
- 🔒 Private chat only
- ⚡ Fast and reliable

### New Features
- 💎 **Premium Access Control**: Admin can grant premium access with time limits (24h, 7d, 30d, 90d, 365d, lifetime)
- 🆓 **Free User Limit**: Free users get 20 uses before needing premium access
- 👨‍💼 **Admin Panel**: Dedicated commands for admins to manage users
- 📢 **Broadcast System**: Send messages to all users
- 🗄️ **MongoDB Integration**: Track users, usage counts, and premium status
- 📊 **Statistics**: View bot usage statistics

## How It Works

### For Users
1. Start the bot with `/start`
2. Forward photos and/or videos to the bot
3. Each item gets added to a queue
4. Tap "✅ Done" to create albums
5. Or tap "🗑️ Clear" to reset the queue

**Free Users**: Get 20 uses. After that, contact @fybadmins to purchase premium access.

**Premium Users**: Unlimited access until expiration.

### For Admins
Admins have access to special buttons:
- **👤 Add Premium User**: Grant premium access
- **📢 Broadcast**: Send messages to all users
- **📊 Stats**: View bot statistics

## Installation

### Prerequisites
- Python 3.7 or higher
- Telegram Bot Token (from @BotFather)
- API ID and API Hash (from my.telegram.org)
- MongoDB connection string (from MongoDB Atlas or local instance)

### Setup

1. Clone this repository:
```bash
git clone <your-repo-url>
cd album_bot_enhanced
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Edit `config.py` with your configuration:
```python
# Telegram API Configuration
API_ID = 12345678  # Your API ID from my.telegram.org
API_HASH = "your_api_hash_here"  # Your API hash from my.telegram.org
BOT_TOKEN = "your_bot_token_here"  # Your bot token from @BotFather

# MongoDB Configuration
MONGO_DB_URI = "mongodb+srv://username:password@cluster.mongodb.net/album_bot"

# Admin Configuration
ADMIN_IDS = [123456789, 987654321]  # Admin user IDs

# Support Username
SUPPORT_USERNAME = "@fybadmins"

# Free User Limit
FREE_USER_LIMIT = 20
```

4. Run the bot:
```bash
python main.py
```

**No environment variables needed!** All configuration is in `config.py`.

## Commands

### User Commands
- `/start` - Start the bot and show keyboard
- `/help` - Show help message
- `/source` - View source code information
- `/status` - Check your account status and usage

### Admin Commands (Buttons)
- **👤 Add Premium User** - Grant premium access
- **📢 Broadcast** - Send message to all users
- **📊 Stats** - View bot statistics

## Premium Access Format

When adding premium access, use this format:
```
<user_id> <duration>
```

Examples:
- `123456789 24h` - 24 hours access
- `987654321 7d` - 7 days access
- `555555555 lifetime` - Lifetime access

Supported durations:
- `24h` - 24 hours
- `7d` - 7 days
- `30d` - 30 days
- `90d` - 90 days
- `365d` - 365 days
- `lifetime` - Permanent access

## Configuration

All configuration is done in `config.py`:
- Telegram API credentials
- MongoDB connection string
- Admin user IDs
- Support username
- Free user limit

The bot uses MongoDB for persistent storage of:
- User IDs
- Usage counts
- Premium status and expiration
- Broadcast history

## Limitations

- Maximum 10 media items per album (Telegram API limitation)
- Albums with more than 10 items will be split into multiple albums
- Only works in private chats (not group chats)
- Free users limited to 20 uses

## Technical Details

- Built with Pyrogram library
- Uses Telegram Bot API
- MongoDB for user data persistence
- Motor for async MongoDB operations
- Supports both photos and videos
- Automatic media grouping

## Support

For issues or questions, contact through @fybadmins or open an issue in the repository.

## License

GPL-3.0 License

## Credits

Original concept by: Lullaby330
Enhanced version: UncensoredGPT (NeuralNet Solutions)

---

Enjoy creating beautiful albums! 🎉
