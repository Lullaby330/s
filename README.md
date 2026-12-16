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
- 💎 **Premium Access Control**: Admin can grant premium access with unlimited uses (up to 999,999)
- 🆓 **Free User Limit**: Free users get 10 uses per day (resets daily at midnight UTC)
- 👨‍💼 **Admin Panel**: Dedicated commands for admins to manage users
- 📢 **Broadcast System**: Send messages to all users
- 🗄️ **MongoDB Integration**: Track users, usage counts, and premium status
- 📊 **Statistics**: View bot usage statistics
- 📱 **Dynamic Start Message**: Shows user's premium/free status and remaining uses
- ⚙️ **Settings Management**: Admins can change support username dynamically
- 🔄 **Daily Reset**: Free user limit resets every day automatically

## How It Works

### For Users
1. Start the bot with `/start`
2. The bot shows your current status:
   - **FREE USER**: Shows how many free uses you have remaining today (out of 10)
   - **PREMIUM USER**: Shows how many premium uses you have remaining
   - **LIMIT REACHED**: Tells you your free uses reset tomorrow, or contact admin for premium access
3. Forward photos and/or videos to the bot
4. Each item gets added to a queue
5. Tap "✅ Done" to create albums
6. Or tap "🗑️ Clear" to reset the queue

**Free Users**: Get 10 uses per day. Uses reset daily at midnight UTC. After using all 10, contact admin for premium access.

**Premium Users**: Have unlimited uses (or specific number set by admin) until exhausted. Premium uses don't reset daily.

### For Admins
Admins have access to special buttons:
- **👤 Add Premium User**: Grant premium access with unlimited uses (1 to 999,999)
- **📢 Broadcast**: Send messages to all users
- **📊 Stats**: View bot statistics
- **⚙️ Settings**: Change support username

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

# Support Username (can be changed by admin via bot command)
SUPPORT_USERNAME = "@fybadmins"

# Free User Limit (resets daily)
FREE_USER_LIMIT = 10
```

4. Run the bot:
```bash
python main.py
```

**No environment variables needed!** All configuration is in `config.py`.

## Commands

### User Commands
- `/start` - Start the bot and show keyboard (displays your status and rules)
- `/help` - Show help message with rules
- `/source` - View source code information
- `/status` - Check your account status and remaining uses

### Admin Commands (Buttons)
- **👤 Add Premium User** - Grant premium access with unlimited uses
- **📢 Broadcast** - Send message to all users
- **📊 Stats** - View bot statistics
- **⚙️ Settings** - Change support username

## Premium Access Format

When adding premium access, use this format:
```
<user_id> <number_of_uses>
```

Examples:
- `123456789 50` - 50 uses
- `987654321 100` - 100 uses
- `555555555 999999` - Unlimited access (maximum)

**Number of uses must be between 1 and 999,999.** Use 999999 for unlimited access!

## User Status Messages

The bot now shows different messages based on user status:

### Free User (with remaining uses)
```
🆓 FREE USER
You have X free use(s) remaining out of 10.
Your free uses reset every day!

Need more uses?
Contact @fybadmins to purchase premium access.
```

### Premium User
```
💎 PREMIUM USER
You have X premium use(s) remaining!
Enjoy unlimited album creation until your uses run out.
```

### Free Limit Reached
```
⚠️ FREE LIMIT REACHED
You've used all 10 free accesses for today.
Your free uses will reset tomorrow!

Want more uses right now?
Contact @fybadmins to purchase premium access.
```

## Rules Displayed to Users

On `/start`, users see:
```
✨ Rules:
• Free users get 10 uses per day (resets daily)
• Premium users can buy unlimited uses (1 to ∞)
• Maximum 10 items per album (Telegram limit)
• Contact @fybadmins for premium access
```

## Admin Settings Feature

Admins can change the support username dynamically:

1. Click **⚙️ Settings** button
2. Send command: `/change_support @new_username`
3. Example: `/change_support @myadmin`

This updates the username shown to all users when they need premium access.

## Daily Reset System

- Free user limit resets automatically every day at midnight UTC
- Each user's counter is tracked individually
- Premium uses do NOT reset daily (they're permanent until exhausted)
- Users are notified that their free uses reset tomorrow when they hit the limit

## Configuration

All configuration is done in `config.py`:
- Telegram API credentials
- MongoDB connection string
- Admin user IDs
- Support username (default, can be changed by admin)
- Free user limit (10 per day)

The bot uses MongoDB for persistent storage of:
- User IDs
- Usage counts (for free users, reset daily)
- Last reset date (for daily reset tracking)
- Premium status and remaining uses
- Broadcast history
- Settings (support username)

## Limitations

- Maximum 10 media items per album (Telegram API limitation)
- Albums with more than 10 items will be split into multiple albums
- Only works in private chats (not group chats)
- Free users limited to 10 uses per day (resets daily)
- Premium uses range from 1 to 999,999 (use 999999 for unlimited)

## Technical Details

- Built with Pyrogram library
- Uses Telegram Bot API
- MongoDB for user data persistence
- Motor for async MongoDB operations
- Supports both photos and videos
- Automatic media grouping
- Usage-based premium system (not time-based)
- Daily automatic reset for free users
- Dynamic settings management

## Support

For issues or questions, contact through the support username shown in the bot (default: @fybadmins) or open an issue in the repository.

## License

GPL-3.0 License

## Credits

Original concept by: Lullaby330
Enhanced version: UncensoredGPT (NeuralNet Solutions)

---

Enjoy creating beautiful albums! 🎉
