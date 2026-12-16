"""
Album Creator Bot - Enhanced Version
Combines images and videos into albums (media groups)
With Usage-Based Access Control, Admin Features, and Broadcast System

Original concept by Lullaby330, enhanced by UncensoredGPT (NeuralNet Solutions)
"""

import asyncio
from datetime import datetime, timedelta
from pyrogram import Client, filters
from pyrogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, InputMediaPhoto, InputMediaVideo
from pyrogram.enums import ParseMode
from motor.motor_asyncio import AsyncIOMotorClient
import logging

# Import configuration from config.py
from config import (
    API_ID,
    API_HASH,
    BOT_TOKEN,
    MONGO_DB_URI,
    ADMIN_IDS,
    SUPPORT_USERNAME,
    FREE_USER_LIMIT
)

# In-memory storage for user media queues
user_media_queues = {}

# MongoDB setup
mongo_client = AsyncIOMotorClient(MONGO_DB_URI)
db = mongo_client.album_bot

users_collection = db.users
broadcast_collection = db.broadcasts
settings_collection = db.settings

# Create bot client
app = Client(
    "album_bot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)

# Keyboard buttons for regular users
done_button = KeyboardButton("✅ Done")
clear_button = KeyboardButton("🗑️ Clear")
keyboard = ReplyKeyboardMarkup(
    [[done_button], [clear_button]],
    resize_keyboard=True,
    one_time_keyboard=False
)

# Keyboard buttons for admins - includes Done and Clear
admin_keyboard = ReplyKeyboardMarkup(
    [["👤 Add Uses"], ["📢 Broadcast"], ["📊 Stats"], ["⚙️ Settings"]],
    [[done_button], [clear_button]],
    resize_keyboard=True,
    one_time_keyboard=False
)


async def get_support_username():
    """Get current support username from database or config"""
    setting = await settings_collection.find_one({"key": "support_username"})
    if setting:
        return setting["value"]
    return SUPPORT_USERNAME


async def init_user(user_id):
    """Initialize or fetch user from database

    IMPORTANT: 
    - usage_count tracks how many uses the user has consumed today
    - extra_uses tracks how many EXTRA uses the user has purchased (these DON'T reset daily)
    - last_reset_date tracks when the daily counter was last reset

    When a new day starts:
    - usage_count is reset to 0 (free daily limit refreshes)
    - extra_uses stays the same (purchased uses don't expire)
    """
    user = await users_collection.find_one({"user_id": user_id})
    if not user:
        # Use datetime.datetime instead of datetime.date for MongoDB compatibility
        today_str = datetime.utcnow().strftime("%Y-%m-%d")
        user_data = {
            "user_id": user_id,
            "usage_count": 0,  # This resets daily
            "extra_uses": 0,   # This does NOT reset daily - stays until used
            "last_reset_date": today_str,
            "joined_at": datetime.utcnow()
        }
        await users_collection.insert_one(user_data)
        return user_data

    # Check if we need to reset daily usage count
    today_str = datetime.utcnow().strftime("%Y-%m-%d")
    last_reset = user.get("last_reset_date")

    if last_reset != today_str:
        # NEW DAY: Reset ONLY the usage_count (daily free limit)
        # DO NOT touch extra_uses - those are permanent until exhausted
        await users_collection.update_one(
            {"user_id": user_id},
            {"$set": {"usage_count": 0, "last_reset_date": today_str}}
            # Note: extra_uses is NOT modified here - it stays the same!
        )
        user["usage_count"] = 0
        user["last_reset_date"] = today_str
        # user["extra_uses"] remains unchanged!

    return user


async def check_user_access(user_id):
    """Check if user has access

    Total available uses = FREE_USER_LIMIT (daily, resets) + extra_uses (bought, doesn't reset)

    Example:
    - User has 100 free uses per day
    - User bought 50 extra uses yesterday
    - Today: total_available = 100 + 50 = 150
    - If user used 80 today: remaining = 150 - 80 = 70
    """
    user = await init_user(user_id)

    # Calculate total available uses
    # FREE_USER_LIMIT is the daily free limit (resets every day)
    # extra_uses is what the user bought (doesn't reset, stays until used)
    total_available = FREE_USER_LIMIT + user.get("extra_uses", 0)
    used = user.get("usage_count", 0)

    if used < total_available:
        return True, "has_access"

    return False, "limit_reached"


async def increment_usage(user_id):
    """Increment user usage count

    This increments the usage_count which is checked against:
    total_available = FREE_USER_LIMIT + extra_uses

    So using a use consumes from the total pool (free + bought)
    """
    await users_collection.update_one(
        {"user_id": user_id},
        {"$inc": {"usage_count": 1}}
    )


@app.on_message(filters.command("start"))
async def start_command(client: Client, message: Message):
    """Start command handler"""
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name

    user = await init_user(user_id)
    support_user = await get_support_username()

    usage_count = user.get("usage_count", 0)
    extra_uses = user.get("extra_uses", 0)
    total_available = FREE_USER_LIMIT + extra_uses
    remaining = total_available - usage_count

    # Determine user status text
    if usage_count >= total_available:
        status_text = "\n⚠️ USE LIMIT REACHED\nYou've used all your accesses for today.\nYour free uses will reset tomorrow!\n\nWant more uses right now?\nContact " + support_user + " to purchase more uses.\nUse /donate to see how!"
    else:
        status_text = "\n✅ You have " + str(remaining) + " use(s) remaining today.\nFree limit: " + str(FREE_USER_LIMIT) + " uses per day (resets daily)\nExtra uses (bought): " + str(extra_uses) + "\n\nNeed more uses?\nContact " + support_user + " or use /donate"

    welcome_text = "Hello " + username + "! 👋\n\nI'm an Album Creator Bot! 📸\n" + status_text + "\n\n📌 How to use:\n1. Forward photos and/or videos to me\n2. When ready, tap \"✅ Done\" button\n3. I'll group them into albums automatically!\n\n✨ Rules:\n• Everyone gets " + str(FREE_USER_LIMIT) + " free uses per day (resets daily)\n• Buy extra uses from admin to get more (they don't expire!)\n• Maximum 10 items per album (Telegram limit)\n• Contact " + support_user + " for more uses (/donate)\n\nSend me your media now! 🚀"

    # Show admin keyboard if user is admin
    reply_markup = admin_keyboard if user_id in ADMIN_IDS else keyboard
    await message.reply_text(welcome_text, reply_markup=reply_markup)


@app.on_message(filters.command("help"))
async def help_command(client: Client, message: Message):
    """Help command handler"""
    support_user = await get_support_username()

    help_text = "\n📖 Help - Album Creator Bot\n\nHow it works:\n1. Forward photos and videos to this bot\n2. They get added to a queue\n3. Tap \"✅ Done\" to create albums\n4. Or tap \"🗑️ Clear\" to reset the queue\n\nCommands:\n/start - Start the bot\n/help - Show this help message\n/source - View source code information\n/status - Check your account status\n/donate - How to buy more uses\n\nRules:\n• Everyone gets " + str(FREE_USER_LIMIT) + " free uses per day (resets daily at midnight UTC)\n• Buy extra uses from admin for more access (they don't expire!)\n• Maximum 10 items per album (Telegram limit)\n• For more uses, contact " + support_user + " or use /donate"

    await message.reply_text(help_text)


@app.on_message(filters.command("source"))
async def source_command(client: Client, message: Message):
    """Source command handler"""
    source_text = "\n🔗 Source Code Information\n\nOriginal Concept: JavaScript/Node.js version\nCurrent Version: Python with Pyrogram\n\nFeatures:\n• Media queue management\n• Automatic album creation\n• Usage-based access control\n• Admin broadcast system\n• MongoDB user tracking\n• Daily free uses reset (bought uses don't reset)\n\nBuilt with:\n• Python 3.x\n• Pyrogram library\n• MongoDB (Motor)\n• Telegram Bot API"

    await message.reply_text(source_text)


@app.on_message(filters.command("status"))
async def status_command(client: Client, message: Message):
    """Check user status"""
    user_id = message.from_user.id
    user = await init_user(user_id)
    support_user = await get_support_username()

    usage_count = user.get("usage_count", 0)
    extra_uses = user.get("extra_uses", 0)
    total_available = FREE_USER_LIMIT + extra_uses
    remaining = total_available - usage_count

    status_text = "\n📊 Your Account Status:\n\nUses Remaining Today: " + str(remaining) + "/" + str(total_available) + "\nTotal Uses Used Today: " + str(usage_count) + "\nFree Limit: " + str(FREE_USER_LIMIT) + " (resets daily)\nExtra Uses (bought): " + str(extra_uses) + " (don't expire)\n\nYour free uses reset every day at midnight UTC.\nBought uses stay until you use them all!"

    if usage_count >= total_available:
        status_text += "\n\n⚠️ You've used all accesses for today!\nContact " + support_user + " to purchase more uses.\nUse /donate to see how!"

    await message.reply_text(status_text)


@app.on_message(filters.command("donate"))
async def donate_command(client: Client, message: Message):
    """Show donation/purchase information"""
    support_user = await get_support_username()

    donate_text = "\n💰 How to Buy More Uses:\n\nTo purchase additional uses beyond your daily free limit:\n\n1. Contact " + support_user + "\n2. Tell them how many uses you need\n3. They will add uses to your account\n\nThe admin can add any number of extra uses to your account!\n\nIMPORTANT: Extra uses don't expire! They stay with your account until you use them all.\n\nFor any questions, contact " + support_user

    await message.reply_text(donate_text)


@app.on_message(filters.photo & filters.private)
async def handle_photo(client: Client, message: Message):
    """Handle photo messages"""
    user_id = message.from_user.id
    support_user = await get_support_username()

    # Check access
    has_access, status = await check_user_access(user_id)
    if not has_access:
        error_msg = "❌ You've used all your accesses for today!\n\nYour free uses will reset tomorrow.\n\nWant more uses right now?\nContact " + support_user + " to purchase more uses.\nUse /donate to see how!"
        await message.reply_text(error_msg)
        return

    # Initialize queue if doesn't exist
    if user_id not in user_media_queues:
        user_media_queues[user_id] = []

    photo = message.photo

    # Add to queue
    user_media_queues[user_id].append({
        'type': 'photo',
        'file_id': photo.file_id
    })

    # Increment usage
    await increment_usage(user_id)

    queue_length = len(user_media_queues[user_id])
    success_msg = "📸 Photo added to queue!\nTotal items: " + str(queue_length) + "\n\nSend more photos/videos or tap ✅ Done when finished."
    await message.reply_text(success_msg)


@app.on_message(filters.video & filters.private)
async def handle_video(client: Client, message: Message):
    """Handle video messages"""
    user_id = message.from_user.id
    support_user = await get_support_username()

    # Check access
    has_access, status = await check_user_access(user_id)
    if not has_access:
        error_msg = "❌ You've used all your accesses for today!\n\nYour free uses will reset tomorrow.\n\nWant more uses right now?\nContact " + support_user + " to purchase more uses.\nUse /donate to see how!"
        await message.reply_text(error_msg)
        return

    # Initialize queue if doesn't exist
    if user_id not in user_media_queues:
        user_media_queues[user_id] = []

    # Add to queue
    user_media_queues[user_id].append({
        'type': 'video',
        'file_id': message.video.file_id
    })

    # Increment usage
    await increment_usage(user_id)

    queue_length = len(user_media_queues[user_id])
    success_msg = "🎥 Video added to queue!\nTotal items: " + str(queue_length) + "\n\nSend more photos/videos or tap ✅ Done when finished."
    await message.reply_text(success_msg)


@app.on_message(filters.text & filters.private & filters.regex("^✅ Done$"))
async def done_button_handler(client: Client, message: Message):
    """Handle 'Done' button - create albums"""
    user_id = message.from_user.id

    if user_id not in user_media_queues or len(user_media_queues[user_id]) < 1:
        await message.reply_text(
            "❌ No media items in queue!\n\nForward some photos or videos first."
        )
        return

    queue = user_media_queues[user_id].copy()
    user_media_queues[user_id] = []

    total_items = len(queue)

    try:
        status_msg = await message.reply_text(
            "⏳ Creating album with " + str(total_items) + " item(s)..."
        )

        max_per_group = 10

        if total_items <= max_per_group:
            media_group = []
            for item in queue:
                if item['type'] == 'photo':
                    media_group.append(InputMediaPhoto(item['file_id']))
                else:
                    media_group.append(InputMediaVideo(item['file_id']))

            await message.reply_media_group(media_group)
        else:
            num_albums = (total_items + max_per_group - 1) // max_per_group

            for i in range(num_albums):
                start_idx = i * max_per_group
                end_idx = min(start_idx + max_per_group, total_items)

                media_group = []
                for item in queue[start_idx:end_idx]:
                    if item['type'] == 'photo':
                        media_group.append(InputMediaPhoto(item['file_id']))
                    else:
                        media_group.append(InputMediaVideo(item['file_id']))

                await message.reply_media_group(media_group)

        await status_msg.delete()

        await message.reply_text(
            "✅ Album created successfully!\nTotal items: " + str(total_items)
        )

    except Exception as e:
        await message.reply_text(
            "❌ Error creating album: " + str(e) + "\n\nPlease try again in a minute or contact support."
        )


@app.on_message(filters.text & filters.private & filters.regex("^🗑️ Clear$"))
async def clear_button_handler(client: Client, message: Message):
    """Handle 'Clear' button - clear the queue"""
    user_id = message.from_user.id

    if user_id in user_media_queues:
        user_media_queues[user_id] = []

    await message.reply_text(
        "🗑️ Queue cleared!\n\nSend new photos or videos to create a new album."
    )


# ==================== ADMIN COMMANDS ====================

@app.on_message(filters.user(ADMIN_IDS) & filters.text & filters.regex("^👤 Add Uses$"))
async def add_uses_prompt(client: Client, message: Message):
    """Prompt admin for user ID and number of uses"""
    await message.reply_text(
        "Please send the user ID and number of uses in format:\n<user_id> <number_of_uses>\n\nExamples:\n123456789 50\n987654321 100\n555555555 999\n\nNumber of uses: Any positive number\nThese are EXTRA uses on top of the daily free limit.\n\nIMPORTANT: These extra uses don't expire! They stay until the user uses them all."
    )


@app.on_message(filters.user(ADMIN_IDS) & filters.text & filters.regex(r"^\d+\s+(\d+)$"))
async def add_uses_to_user(client: Client, message: Message):
    """Add extra uses to user"""
    parts = message.text.split()
    user_id = int(parts[0])
    uses = int(parts[1])

    # Validate uses (must be positive)
    if uses < 1:
        await message.reply_text(
            "❌ Invalid number of uses!\n\nPlease provide a positive number.\nYou entered: " + str(uses)
        )
        return

    # Update user in database - add extra uses (these don't expire)
    today_str = datetime.utcnow().strftime("%Y-%m-%d")
    await users_collection.update_one(
        {"user_id": user_id},
        {
            "$inc": {"extra_uses": uses},
            "$setOnInsert": {
                "user_id": user_id,
                "usage_count": 0,
                "last_reset_date": today_str,
                "joined_at": datetime.utcnow()
            }
        },
        upsert=True
    )

    await message.reply_text(
        "✅ Uses added successfully!\n\nUser ID: " + str(user_id) + "\nExtra Uses Added: " + str(uses) + "\n\nThe user now has " + str(uses) + " extra use(s) that won't expire.\nThese uses stay until the user uses them all!"
    )


@app.on_message(filters.user(ADMIN_IDS) & filters.text & filters.regex("^📢 Broadcast$"))
async def broadcast_prompt(client: Client, message: Message):
    """Prompt admin for broadcast message"""
    await message.reply_text(
        "Send me the broadcast message you want to send to all users.\nThis will be sent to all users who have started the bot."
    )


@app.on_message(filters.user(ADMIN_IDS) & filters.text & ~filters.regex("^(👤|📢|📊|⚙️|✅|🗑️)"))
async def execute_broadcast(client: Client, message: Message):
    """Execute broadcast to all users"""
    broadcast_text = message.text

    # Save broadcast to database
    await broadcast_collection.insert_one({
        "message": broadcast_text,
        "sent_at": datetime.utcnow(),
        "admin_id": message.from_user.id
    })

    status_msg = await message.reply_text("⏳ Sending broadcast...")

    # Get all users
    cursor = users_collection.find({})
    success_count = 0
    fail_count = 0

    async for user in cursor:
        try:
            await client.send_message(user["user_id"], broadcast_text)
            success_count += 1
        except Exception:
            fail_count += 1

        await asyncio.sleep(0.1)  # Rate limiting

    await status_msg.edit_text(
        "✅ Broadcast completed!\n\nSuccessfully sent: " + str(success_count) + "\nFailed: " + str(fail_count)
    )


@app.on_message(filters.user(ADMIN_IDS) & filters.text & filters.regex("^📊 Stats$"))
async def show_stats(client: Client, message: Message):
    """Show bot statistics"""
    total_users = await users_collection.count_documents({})
    users_with_extra = await users_collection.count_documents({"extra_uses": {"$gt": 0}})
    support_user = await get_support_username()

    stats_text = "\n📊 Bot Statistics:\n\nTotal Users: " + str(total_users) + "\nUsers with Extra Uses: " + str(users_with_extra) + "\n\nFree Limit: " + str(FREE_USER_LIMIT) + " uses per day (resets daily)\nSupport Username: " + support_user + "\n\nTo change support username, use ⚙️ Settings button."

    await message.reply_text(stats_text)


@app.on_message(filters.user(ADMIN_IDS) & filters.text & filters.regex("^⚙️ Settings$"))
async def settings_menu(client: Client, message: Message):
    """Show settings menu"""
    support_user = await get_support_username()

    settings_text = "\n⚙️ Bot Settings:\n\nCurrent Support Username: " + support_user + "\n\nTo change the support username, send:\n/change_support @new_username\n\nExample:\n/change_support @myadmin"

    await message.reply_text(settings_text)


@app.on_message(filters.user(ADMIN_IDS) & filters.text & filters.regex("^/change_support\\s+@.+"))
async def change_support_username(client: Client, message: Message):
    """Change support username"""
    new_username = message.text.split()[1]

    # Validate username format
    if not new_username.startswith("@"):
        await message.reply_text(
            "❌ Invalid username format!\n\nUsername must start with @\nExample: /change_support @myadmin"
        )
        return

    # Update in database
    await settings_collection.update_one(
        {"key": "support_username"},
        {"$set": {"value": new_username}},
        upsert=True
    )

    await message.reply_text(
        "✅ Support username updated!\n\nOld username has been replaced with: " + new_username + "\n\nAll users will now see " + new_username + " when they need more uses."
    )


if __name__ == "__main__":
    print("""
╔════════════════════════════════════════════╗
║   Album Creator Bot - Enhanced Version    ║
║   Ready to start!                          ║
╚════════════════════════════════════════════╝

Edit config.py to set your configuration:
- API_ID
- API_HASH
- BOT_TOKEN
- MONGO_DB_URI
- ADMIN_IDS

Starting bot...
""")

    app.run()
