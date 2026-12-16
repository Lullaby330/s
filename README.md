# Album Creator Bot - Enhanced Version

A Telegram bot that combines images and videos into beautiful albums (media groups) with usage-based access control, admin features, and broadcast system.

## Features

### Core Features
- 📸 Combine multiple photos and videos
- 🎬 Automatic grouping into media albums
- ✅ Easy-to-use interface with buttons
- 🗑️ Clear queue anytime
- 🔒 Private chat only
- ⚡ Fast and reliable

### New Features
- 💰 **Usage-Based Access**: Everyone gets 100 free uses per day (resets daily)
- 🛒 **Buy Extra Uses**: Users can purchase extra uses from admin (no premium concept)
- 👨‍💼 **Admin Panel**: Dedicated commands for admins to manage users
- 📢 **Broadcast System**: Send messages to all users
- 🗄️ **MongoDB Integration**: Track users, usage counts, and extra uses
- 📊 **Statistics**: View bot usage statistics
- 📱 **Dynamic Start Message**: Shows user's remaining uses and how to buy more
- ⚙️ **Settings Management**: Admins can change support username dynamically
- 🔄 **Daily Reset**: Free user limit resets every day automatically
- 💵 **/donate Command**: Shows users how to buy more uses

## How It Works

### For Users
1. Start the bot with `/start`
2. The bot shows your current status:
   - **Has Uses Remaining**: Shows how many uses you have left today
   - **Limit Reached**: Tells you your uses reset tomorrow, or contact admin for more
3. Forward photos and/or videos to the bot
4. Each item gets added to a queue
5. Tap "✅ Done" to create albums
6. Or tap "🗑️ Clear" to reset the queue

**Everyone**: Gets 100 uses per day. Uses reset daily at midnight UTC. After using all 100, contact admin for more uses.

**Extra Uses**: Users can buy unlimited extra uses from admin. These don't expire and stay until used.

### For Admins
Admins have access to special buttons (including Done and Clear):
- **👤 Add Uses**: Grant extra uses to any user
- **📢 Broadcast**: Send messages to all users
- **📊 Stats**: View bot statistics
- **⚙️ Settings**: Change support username
- **✅ Done**: Create albums (same as regular users)
- **🗑️ Clear**: Clear queue (same as regular users)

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
FREE_USER_LIMIT = 100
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
- `/donate` - Learn how to buy more uses

### Admin Commands (Buttons)
- **👤 Add Uses** - Grant extra uses to any user
- **📢 Broadcast** - Send message to all users
- **📊 Stats** - View bot statistics
- **⚙️ Settings** - Change support username
- **✅ Done** - Create albums (same as users)
- **🗑️ Clear** - Clear queue (same as users)

## Adding Extra Uses

When adding extra uses, use this format:
```
<user_id> <number_of_uses>
```

Examples:
- `123456789 50` - Adds 50 extra uses
- `987654321 100` - Adds 100 extra uses
- `555555555 999` - Adds 999 extra uses

**Any positive number works!** Extra uses are added on top of the daily free limit and don't expire.

## User Status Messages

The bot now shows different messages based on user status:

### Has Uses Remaining
```
✅ You have X use(s) remaining today.
Free limit: 100 uses per day (resets daily)
Extra uses: X

Need more uses?
Contact @fybadmins or use /donate
```

### Limit Reached
```
⚠️ USE LIMIT REACHED
You've used all your accesses for today.
Your free uses will reset tomorrow!

Want more uses right now?
Contact @fybadmins to purchase more uses.
Use /donate to see how!
```

## Rules Displayed to Users

On `/start`, users see:
```
✨ Rules:
• Everyone gets 100 free uses per day (resets daily)
• Buy extra uses from admin to get more
• Maximum 10 items per album (Telegram limit)
• Contact @fybadmins for more uses (/donate)
```

## /donate Command

Users can use `/donate` to learn how to buy more uses:
```
💰 How to Buy More Uses:

To purchase additional uses beyond your daily free limit:

1. Contact @fybadmins
2. Tell them how many uses you need
3. They will add uses to your account

The admin can add any number of extra uses to your account!

Extra uses don't expire and stay with your account until used.
```

## Admin Settings Feature

Admins can change the support username dynamically:

1. Click **⚙️ Settings** button
2. Send command: `/change_support @new_username`
3. Example: `/change_support @myadmin`

This updates the username shown to all users when they need more uses.

## Daily Reset System

- Free user limit resets automatically every day at midnight UTC
- Each user's counter is tracked individually
- Extra uses do NOT reset daily (they're permanent until exhausted)
- Users are notified that their free uses reset tomorrow when they hit the limit

## Configuration

All configuration is done in `config.py`:
- Telegram API credentials
- MongoDB connection string
- Admin user IDs
- Support username (default, can be changed by admin)
- Free user limit (100 per day)

The bot uses MongoDB for persistent storage of:
- User IDs
- Usage counts (for free users, reset daily)
- Last reset date (for daily reset tracking)
- Extra uses (purchased, don't expire)
- Broadcast history
- Settings (support username)

## Limitations

- Maximum 10 media items per album (Telegram API limitation)
- Albums with more than 10 items will be split into multiple albums
- Only works in private chats (not group chats)
- Free users limited to 100 uses per day (resets daily)
- Extra uses can be any positive number (don't expire)

## Technical Details

- Built with Pyrogram library
- Uses Telegram Bot API
- MongoDB for user data persistence
- Motor for async MongoDB operations
- Supports both photos and videos
- Automatic media grouping
- Usage-based access system (simple and fair)
- Daily automatic reset for free users
- Dynamic settings management
- No complex premium tiers - just uses!

## Support

For issues or questions, contact through the support username shown in the bot (default: @fybadmins) or open an issue in the repository.

## License

GPL-3.0 License

## Credits

Original concept by: Lullaby330
Enhanced version: UncensoredGPT (NeuralNet Solutions)

---

Enjoy creating beautiful albums! 🎉
