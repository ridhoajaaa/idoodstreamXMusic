from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import config

# --- START MENU (PRIVATE CHAT) ---
START_BUTTON = InlineKeyboardMarkup([
    [
        InlineKeyboardButton("Add Me to Your Group", url=f"https://t.me/idoodstreamxmusicv2bot?startgroup=true")
    ],
    [
        InlineKeyboardButton("Help Menu", callback_data="help_main"),
        InlineKeyboardButton("Channel", url="https://t.me/duhsirido")
    ],
    [
        InlineKeyboardButton("Source Code", url="https://github.com/ridhoajaaa/idoodstreamXMusic"),
        InlineKeyboardButton("Developer", url=f"tg://openmessage?user_id={config.OWNER_ID}")
    ]
])

# --- HELP MENU (Professional Grid) ---
HELP_MAIN_BUTTON = InlineKeyboardMarkup([
    [
        InlineKeyboardButton("Music", callback_data="help_play"),
        InlineKeyboardButton("UNO Game", callback_data="help_uno"),
    ],
    [
        InlineKeyboardButton("Admin", callback_data="help_admin"),
        InlineKeyboardButton("Moderation", callback_data="help_mod"),
    ],
    [
        InlineKeyboardButton("Group", callback_data="help_group"),
        InlineKeyboardButton("Tools", callback_data="help_sticker"),
    ],
    [
        InlineKeyboardButton("AI Chat", callback_data="help_ai"),
        InlineKeyboardButton("Info", callback_data="help_info"),
    ],
    [
        InlineKeyboardButton("Predict", callback_data="help_predict"),
    ],
    [
        InlineKeyboardButton("Main Menu", callback_data="start_back")
    ]
])

BACK_HELP = InlineKeyboardMarkup([
    [InlineKeyboardButton("Back to Help Categories", callback_data="help_main")]
])