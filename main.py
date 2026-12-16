"""
Album Creator Bot - Enhanced Version
Combines images and videos into albums (media groups)
With Premium Access Control, Admin Features, and Broadcast System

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

# Create bot client
app = Client(
    "album_bot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)

# Keyboard buttons
done_button = KeyboardButton("✅ Done")
clear_button = KeyboardButton("🗑️ Clear")
keyboard = ReplyKeyboardMarkup(
    [[done_button], [clear_button]],
    resize_keyboard=True,
    one_time_keyboard=False
)

admin_keyboard = ReplyKeyboardMarkup(
    [["👤 Add Premium User"], ["📢 Broadcast"], ["📊 Stats"]],
    resize_keyboard=True,
    one_time_keyboard=False
)


async def init_user(user_id):
    """Initialize or fetch user from database"""
    user = await users_collection.find_one({"user_id": user_id})
    if not user:
        user_data = {
            "user_id": user_id,
            "usage_count": 0,
            "is_premium": False,
            "premium_expiry": None,
            "joined_at": datetime.utcnow()
        }
        await users_collection.insert_one(user_data)
        return user_data
    return user


async def check_user_access(user_id):
    """Check if user has access (free limit or premium)"""
    user = await init_user(user_id)

    # Check if premium and not expired
    if user.get("is_premium"):
        expiry = user.get("premium_expiry")
        if expiry:
            if expiry > datetime.utcnow():
                return True, "premium"
            else:
                # Premium expired
                await users_collection.update_one(
                    {"user_id": user_id},
                    {"$set": {"is_premium": False, "premium_expiry": None}}
                )

    # Check free user limit
    if user.get("usage_count", 0) < FREE_USER_LIMIT:
        return True, "free"

    return False, "limit_reached"


async def increment_usage(user_id):
    """Increment user usage count"""
    await users_collection.update_one(
        {"user_id": user_id},
        {"$inc": {"usage_count": 1}}
    )


@app.on_message(filters.command("start"))
async def start_command(client: Client, message: Message):
    """Start command handler"""
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name

    await init_user(user_id)

    welcome_text = f"""
Hello {username}! 👋

I'm an Album Creator Bot! 📸

Forward me photos and videos, then tap "✅ Done" to create beautiful albums!

📌 How to use:
1. Forward photos and/or videos to me
2. When ready, tap "✅ Done" button
3. I'll group them into albums automatically!

✨ Features:
• Combine multiple photos and videos
• Automatic grouping into media albums
• Easy-to-use interface
• Clear queue anytime

Send me your media now! 🚀
"""

    # Show admin keyboard if user is admin
    reply_markup = admin_keyboard if user_id in ADMIN_IDS else keyboard
    await message.reply_text(welcome_text, reply_markup=reply_markup)


@app.on_message(filters.command("help"))
async def help_command(client: Client, message: Message):
    """Help command handler"""
    help_text = """
📖 Help - Album Creator Bot

How it works:
1. Forward photos and videos to this bot
2. They get added to a queue
3. Tap "✅ Done" to create albums
4. Or tap "🗑️ Clear" to reset the queue

Commands:
/start - Start the bot
/help - Show this help message
/source - View source code information
/status - Check your account status

Note: Maximum 10 items per album (Telegram limit)
Free users get 20 uses before needing premium access.
"""

    await message.reply_text(help_text)


@app.on_message(filters.command("source"))
async def source_command(client: Client, message: Message):
    """Source command handler"""
    source_text = """
🔗 Source Code Information

Original Concept: JavaScript/Node.js version
Current Version: Python with Pyrogram

Features:
• Media queue management
• Automatic album creation
• Premium access control
• Admin broadcast system
• MongoDB user tracking

Built with:
• Python 3.x
• Pyrogram library
• MongoDB (Motor)
• Telegram Bot API
"""

    await message.reply_text(source_text)


@app.on_message(filters.command("status"))
async def status_command(client: Client, message: Message):
    """Check user status"""
    user_id = message.from_user.id
    user = await init_user(user_id)

    usage_count = user.get("usage_count", 0)
    is_premium = user.get("is_premium", False)

    status_text = f"""
📊 Your Account Status:

Usage: {usage_count}/{FREE_USER_LIMIT} free uses
Premium: {'✅ Active' if is_premium else '❌ Not active'}
"""

    if is_premium:
        expiry = user.get("premium_expiry")
        if expiry:
            status_text += f"Expires: {expiry.strftime('%Y-%m-%d %H:%M UTC')}"

    if not is_premium and usage_count >= FREE_USER_LIMIT:
        status_text += f"""
⚠️ You've used all free accesses!
Contact {SUPPORT_USERNAME} to purchase premium access.
"""

    await message.reply_text(status_text)


@app.on_message(filters.photo & filters.private)
async def handle_photo(client: Client, message: Message):
    """Handle photo messages"""
    user_id = message.from_user.id

    # Check access
    has_access, access_type = await check_user_access(user_id)
    if not has_access:
        await message.reply_text(
            f"❌ You've used all {FREE_USER_LIMIT} free accesses!

"
            f"Contact {SUPPORT_USERNAME} to purchase premium access.
"
            f"Premium users get unlimited access!"
        )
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

    # Increment usage only for free users
    if access_type == "free":
        await increment_usage(user_id)

    queue_length = len(user_media_queues[user_id])
    await message.reply_text(
        f"📸 Photo added to queue!
"
        f"Total items: {queue_length}

"
        f"Send more photos/videos or tap ✅ Done when finished."
    )


@app.on_message(filters.video & filters.private)
async def handle_video(client: Client, message: Message):
    """Handle video messages"""
    user_id = message.from_user.id

    # Check access
    has_access, access_type = await check_user_access(user_id)
    if not has_access:
        await message.reply_text(
            f"❌ You've used all {FREE_USER_LIMIT} free accesses!

"
            f"Contact {SUPPORT_USERNAME} to purchase premium access.
"
            f"Premium users get unlimited access!"
        )
        return

    # Initialize queue if doesn't exist
    if user_id not in user_media_queues:
        user_media_queues[user_id] = []

    # Add to queue
    user_media_queues[user_id].append({
        'type': 'video',
        'file_id': message.video.file_id
    })

    # Increment usage only for free users
    if access_type == "free":
        await increment_usage(user_id)

    queue_length = len(user_media_queues[user_id])
    await message.reply_text(
        f"🎥 Video added to queue!
"
        f"Total items: {queue_length}

"
        f"Send more photos/videos or tap ✅ Done when finished."
    )


@app.on_message(filters.text & filters.private & filters.regex("^✅ Done$"))
async def done_button_handler(client: Client, message: Message):
    """Handle 'Done' button - create albums"""
    user_id = message.from_user.id

    if user_id not in user_media_queues or len(user_media_queues[user_id]) < 1:
        await message.reply_text(
            "❌ No media items in queue!

"
            "Forward some photos or videos first."
        )
        return

    queue = user_media_queues[user_id].copy()
    user_media_queues[user_id] = []

    total_items = len(queue)

    try:
        status_msg = await message.reply_text(
            f"⏳ Creating album with {total_items} item(s)..."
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
            f"✅ Album created successfully!
"
            f"Total items: {total_items}"
        )

    except Exception as e:
        await message.reply_text(
            f"❌ Error creating album: {str(e)}

"
            "Please try again in a minute or contact support."
        )


@app.on_message(filters.text & filters.private & filters.regex("^🗑️ Clear$"))
async def clear_button_handler(client: Client, message: Message):
    """Handle 'Clear' button - clear the queue"""
    user_id = message.from_user.id

    if user_id in user_media_queues:
        user_media_queues[user_id] = []

    await message.reply_text(
        "🗑️ Queue cleared!

"
        "Send new photos or videos to create a new album."
    )


# ==================== ADMIN COMMANDS ====================

@app.on_message(filters.user(ADMIN_IDS) & filters.text & filters.regex("^👤 Add Premium User$"))
async def add_premium_prompt(client: Client, message: Message):
    """Prompt admin for user ID and duration"""
    await message.reply_text(
        "Please send the user ID and duration in format:
"
        "<user_id> <duration>

"
        "Examples:
"
        "123456789 24h
"
        "987654321 7d
"
        "555555555 lifetime

"
        "Durations: 24h, 7d, 30d, 90d, 365d, lifetime"
    )


@app.on_message(filters.user(ADMIN_IDS) & filters.text & filters.regex(r"^\d+\s+(24h|7d|30d|90d|365d|lifetime)$"))
async def add_premium_user(client: Client, message: Message):
    """Add premium user with specified duration"""
    parts = message.text.split()
    user_id = int(parts[0])
    duration = parts[1]

    # Calculate expiry
    if duration == "lifetime":
        expiry = datetime(2099, 12, 31)  # Far future date
    elif duration.endswith("h"):
        hours = int(duration[:-1])
        expiry = datetime.utcnow() + timedelta(hours=hours)
    elif duration.endswith("d"):
        days = int(duration[:-1])
        expiry = datetime.utcnow() + timedelta(days=days)

    # Update user in database
    await users_collection.update_one(
        {"user_id": user_id},
        {
            "$set": {
                "is_premium": True,
                "premium_expiry": expiry
            },
            "$setOnInsert": {
                "user_id": user_id,
                "usage_count": 0,
                "joined_at": datetime.utcnow()
            }
        },
        upsert=True
    )

    await message.reply_text(
        f"✅ Premium access granted!

"
        f"User ID: {user_id}
"
        f"Duration: {duration}
"
        f"Expires: {expiry.strftime('%Y-%m-%d %H:%M UTC')}"
    )


@app.on_message(filters.user(ADMIN_IDS) & filters.text & filters.regex("^📢 Broadcast$"))
async def broadcast_prompt(client: Client, message: Message):
    """Prompt admin for broadcast message"""
    await message.reply_text(
        "Send me the broadcast message you want to send to all users.
"
        "This will be sent to all users who have started the bot."
    )


@app.on_message(filters.user(ADMIN_IDS) & filters.text & ~filters.regex("^(👤|📢|📊)"))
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
        f"✅ Broadcast completed!

"
        f"Successfully sent: {success_count}
"
        f"Failed: {fail_count}"
    )


@app.on_message(filters.user(ADMIN_IDS) & filters.text & filters.regex("^📊 Stats$"))
async def show_stats(client: Client, message: Message):
    """Show bot statistics"""
    total_users = await users_collection.count_documents({})
    premium_users = await users_collection.count_documents({"is_premium": True})
    free_users = total_users - premium_users

    stats_text = f"""
📊 Bot Statistics:

Total Users: {total_users}
Premium Users: {premium_users}
Free Users: {free_users}

Free Limit: {FREE_USER_LIMIT} uses
Support: {SUPPORT_USERNAME}
"""

    await message.reply_text(stats_text)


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
