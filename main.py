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
settings_collection = db.settings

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
    [["👤 Add Premium User"], ["📢 Broadcast"], ["📊 Stats"], ["⚙️ Settings"]],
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
    """Initialize or fetch user from database"""
    user = await users_collection.find_one({"user_id": user_id})
    if not user:
        user_data = {
            "user_id": user_id,
            "usage_count": 0,
            "is_premium": False,
            "premium_uses_remaining": 0,
            "last_reset_date": datetime.utcnow().date(),
            "joined_at": datetime.utcnow()
        }
        await users_collection.insert_one(user_data)
        return user_data

    # Check if we need to reset daily usage count
    today = datetime.utcnow().date()
    last_reset = user.get("last_reset_date")

    if last_reset != today:
        # Reset daily usage count
        await users_collection.update_one(
            {"user_id": user_id},
            {"$set": {"usage_count": 0, "last_reset_date": today}}
        )
        user["usage_count"] = 0
        user["last_reset_date"] = today

    return user


async def check_user_access(user_id):
    """Check if user has access (free limit or premium)"""
    user = await init_user(user_id)

    # Check if premium and has remaining uses
    if user.get("is_premium"):
        premium_uses = user.get("premium_uses_remaining", 0)
        if premium_uses > 0:
            return True, "premium"
        else:
            # Premium uses exhausted
            await users_collection.update_one(
                {"user_id": user_id},
                {"$set": {"is_premium": False, "premium_uses_remaining": 0}}
            )

    # Check free user limit
    if user.get("usage_count", 0) < FREE_USER_LIMIT:
        return True, "free"

    return False, "limit_reached"


async def increment_usage(user_id):
    """Increment user usage count"""
    user = await init_user(user_id)

    # If premium user, decrement premium uses
    if user.get("is_premium") and user.get("premium_uses_remaining", 0) > 0:
        await users_collection.update_one(
            {"user_id": user_id},
            {"$inc": {"premium_uses_remaining": -1}}
        )
    else:
        # Free user, increment usage count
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
    is_premium = user.get("is_premium", False)
    premium_uses = user.get("premium_uses_remaining", 0)

    # Determine user status text
    if is_premium and premium_uses > 0:
        status_text = f"""
💎 PREMIUM USER
You have {premium_uses} premium use(s) remaining!
Enjoy unlimited album creation until your uses run out.
"""
    elif usage_count >= FREE_USER_LIMIT:
        status_text = f"""
⚠️ FREE LIMIT REACHED
You've used all {FREE_USER_LIMIT} free accesses for today.
Your free uses will reset tomorrow!

Want more uses right now?
Contact {support_user} to purchase premium access.
"""
    else:
        remaining = FREE_USER_LIMIT - usage_count
        status_text = f"""
🆓 FREE USER
You have {remaining} free use(s) remaining out of {FREE_USER_LIMIT}.
Your free uses reset every day!

Need more uses?
Contact {support_user} to purchase premium access.
"""

    welcome_text = f"""
Hello {username}! 👋

I'm an Album Creator Bot! 📸

{status_text}

📌 How to use:
1. Forward photos and/or videos to me
2. When ready, tap "✅ Done" button
3. I'll group them into albums automatically!

✨ Rules:
• Free users get {FREE_USER_LIMIT} uses per day (resets daily)
• Premium users can buy unlimited uses (1 to ∞)
• Maximum 10 items per album (Telegram limit)
• Contact {support_user} for premium access

Send me your media now! 🚀
"""

    # Show admin keyboard if user is admin
    reply_markup = admin_keyboard if user_id in ADMIN_IDS else keyboard
    await message.reply_text(welcome_text, reply_markup=reply_markup)


@app.on_message(filters.command("help"))
async def help_command(client: Client, message: Message):
    """Help command handler"""
    support_user = await get_support_username()

    help_text = f"""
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

Rules:
• Free users get {FREE_USER_LIMIT} uses per day (resets daily at midnight UTC)
• Premium users can buy unlimited uses
• Maximum 10 items per album (Telegram limit)
• For premium access, contact {support_user}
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
• Daily free uses reset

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
    support_user = await get_support_username()

    usage_count = user.get("usage_count", 0)
    is_premium = user.get("is_premium", False)
    premium_uses = user.get("premium_uses_remaining", 0)

    if is_premium and premium_uses > 0:
        status_text = f"""
💎 Your Account Status:

Type: PREMIUM
Premium Uses Remaining: {premium_uses}
Total Free Uses Used Today: {usage_count}/{FREE_USER_LIMIT}

Note: Premium uses don't reset daily.
"""
    else:
        remaining = FREE_USER_LIMIT - usage_count
        status_text = f"""
🆓 Your Account Status:

Type: FREE
Uses Remaining Today: {remaining}/{FREE_USER_LIMIT}
Total Uses Used Today: {usage_count}

Your free uses reset every day at midnight UTC.
"""

        if usage_count >= FREE_USER_LIMIT:
            status_text += f"""
⚠️ You've used all free accesses for today!
Contact {support_user} to purchase premium access for unlimited uses.
"""

    await message.reply_text(status_text)


@app.on_message(filters.photo & filters.private)
async def handle_photo(client: Client, message: Message):
    """Handle photo messages"""
    user_id = message.from_user.id
    support_user = await get_support_username()

    # Check access
    has_access, access_type = await check_user_access(user_id)
    if not has_access:
        await message.reply_text(
            f"❌ You've used all {FREE_USER_LIMIT} free accesses for today!

"
            f"Your free uses will reset tomorrow.

"
            f"Want more uses right now?
"
            f"Contact {support_user} to purchase premium access.
"
            f"Premium users get unlimited uses!"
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

    # Increment usage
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
    support_user = await get_support_username()

    # Check access
    has_access, access_type = await check_user_access(user_id)
    if not has_access:
        await message.reply_text(
            f"❌ You've used all {FREE_USER_LIMIT} free accesses for today!

"
            f"Your free uses will reset tomorrow.

"
            f"Want more uses right now?
"
            f"Contact {support_user} to purchase premium access.
"
            f"Premium users get unlimited uses!"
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

    # Increment usage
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
    """Prompt admin for user ID and number of uses"""
    await message.reply_text(
        "Please send the user ID and number of uses in format:
"
        "<user_id> <number_of_uses>

"
        "Examples:
"
        "123456789 50
"
        "987654321 100
"
        "555555555 999999

"
        "Number of uses: 1 to unlimited (max 999999)"
    )


@app.on_message(filters.user(ADMIN_IDS) & filters.text & filters.regex(r"^\d+\s+(\d+)$"))
async def add_premium_user(client: Client, message: Message):
    """Add premium user with specified number of uses"""
    parts = message.text.split()
    user_id = int(parts[0])
    uses = int(parts[1])

    # Validate uses (1 to 999999 for unlimited)
    if uses < 1 or uses > 999999:
        await message.reply_text(
            f"❌ Invalid number of uses!

"
            f"Please provide a number between 1 and 999999.
"
            f"You entered: {uses}

"
            f"Tip: Use 999999 for unlimited access!"
        )
        return

    # Update user in database
    await users_collection.update_one(
        {"user_id": user_id},
        {
            "$set": {
                "is_premium": True,
                "premium_uses_remaining": uses
            },
            "$setOnInsert": {
                "user_id": user_id,
                "usage_count": 0,
                "last_reset_date": datetime.utcnow().date(),
                "joined_at": datetime.utcnow()
            }
        },
        upsert=True
    )

    uses_display = "UNLIMITED" if uses >= 999999 else str(uses)

    await message.reply_text(
        f"✅ Premium access granted!

"
        f"User ID: {user_id}
"
        f"Premium Uses Added: {uses_display}
"
        f"The user can now use the bot {uses_display} time(s)."
    )


@app.on_message(filters.user(ADMIN_IDS) & filters.text & filters.regex("^📢 Broadcast$"))
async def broadcast_prompt(client: Client, message: Message):
    """Prompt admin for broadcast message"""
    await message.reply_text(
        "Send me the broadcast message you want to send to all users.
"
        "This will be sent to all users who have started the bot."
    )


@app.on_message(filters.user(ADMIN_IDS) & filters.text & ~filters.regex("^(👤|📢|📊|⚙️)"))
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
    support_user = await get_support_username()

    stats_text = f"""
📊 Bot Statistics:

Total Users: {total_users}
Premium Users: {premium_users}
Free Users: {free_users}

Free Limit: {FREE_USER_LIMIT} uses per day (resets daily)
Support Username: {support_user}

To change support username, use ⚙️ Settings button.
"""

    await message.reply_text(stats_text)


@app.on_message(filters.user(ADMIN_IDS) & filters.text & filters.regex("^⚙️ Settings$"))
async def settings_menu(client: Client, message: Message):
    """Show settings menu"""
    support_user = await get_support_username()

    settings_text = f"""
⚙️ Bot Settings:

Current Support Username: {support_user}

To change the support username, send:
/change_support @new_username

Example:
/change_support @myadmin
"""

    await message.reply_text(settings_text)


@app.on_message(filters.user(ADMIN_IDS) & filters.text & filters.regex("^/change_support\s+@.+"))
async def change_support_username(client: Client, message: Message):
    """Change support username"""
    new_username = message.text.split()[1]

    # Validate username format
    if not new_username.startswith("@"):
        await message.reply_text(
            "❌ Invalid username format!

"
            "Username must start with @
"
            "Example: /change_support @myadmin"
        )
        return

    # Update in database
    await settings_collection.update_one(
        {"key": "support_username"},
        {"$set": {"value": new_username}},
        upsert=True
    )

    await message.reply_text(
        f"✅ Support username updated!

"
        f"Old username has been replaced with: {new_username}

"
        f"All users will now see {new_username} when they need premium access."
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
