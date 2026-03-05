import time
from pyrogram import filters, Client
from XMusic.utils.decorators import capture_err
from XMusic.utils.inline import START_BUTTON, HELP_MAIN_BUTTON, BACK_HELP
from config import PREFIX

@Client.on_message(filters.command("ping", PREFIX))
@capture_err
async def ping_cmd(client, message):
    start = time.time()
    reply = await message.reply_text("Pinging...")
    end = time.time()
    ms = round((end - start) * 1000)
    await reply.edit_text(f"Pong! 🏓\nLatency: {ms}ms")

@Client.on_message(filters.command("start", PREFIX))
@capture_err
async def start_cmd(client, message):
    if message.chat.type.value == "private":
        await message.reply_text(
            f"Welcome to the official interface {message.from_user.mention}.\n\n"
            "I am a versatile bot designed to provide music streaming and advanced group management tools. "
            "You can explore all my features by using the interactive menu provided below.",
            reply_markup=START_BUTTON
        )
    else:
        await message.reply_text("idoodstreamXMusic V2 is now active in this group.")

@Client.on_message(filters.command("help", PREFIX))
@capture_err
async def help_cmd(client, message):
    await message.reply_text(
        "Welcome to the Help and Documentation Center.\n\n"
        "available in this bot. We provide specialized modules for Music Streaming, Group Security, and UNO Games. "
        "Please select one of the categories below to proceed with the specific command list:",
        reply_markup=HELP_MAIN_BUTTON
    )

@Client.on_callback_query(filters.regex(r"help_|start_"))
async def help_callback(client, query):
    data = query.data
    
    if data == "start_back":
        await query.edit_message_text(
            f"Welcome back to the main menu, {query.from_user.mention}.\n\n"
            "I am idoodstreamXMusic V2, your all-in-one solution for telegram group management and voice chat music streaming. "
            "Select an option below to continue.",
            reply_markup=START_BUTTON
        )
    
    elif data == "help_main":
        await query.edit_message_text(
            "Help and Documentation Center.\n\n"
            "Please select a specialized category from the grid below to view "
            "the detailed command descriptions and usage instructions for each module:",
            reply_markup=HELP_MAIN_BUTTON
        )

    elif data == "help_play":
        text = (
            "Music Streaming Module\n\n"
            "This module allows you to stream high-quality audio and video directly into the group voice chat.\n\n"
            "• /play [title/link] - Stream audio from YouTube\n"
            "• /vplay [title/link] - Stream video from YouTube\n"
            "• /playforce - Immediately switch to a new song\n"
            "• /queue - View the upcoming tracks in the list\n"
            "• /cplay - Start streaming music in a linked channel"
        )
        await query.edit_message_text(text, reply_markup=BACK_HELP)

    elif data == "help_uno":
        text = (
            "UNO Card Game Module\n\n"
            "Enjoy the classic UNO card game with your group members directly on Telegram.\n\n"
            "• /new - Initialize a new game lobby for players\n"
            "• /join - Participate in the currently active lobby\n"
            "• /start - Officially start the game session\n"
            "• /open or /close - Toggle the public lobby access\n"
            "• /kick - Remove a specific player from the game\n"
            "• /kill - Terminate the active game session immediately"
        )
        await query.edit_message_text(text, reply_markup=BACK_HELP)

    elif data == "help_admin":
        text = (
            "Music Administrative Controls\n\n"
            "These commands are restricted to group administrators to manage the current live stream.\n\n"
            "• /pause - Temporarily pause the current stream\n"
            "• /resume - Resume the playback from where it stopped\n"
            "• /skip - Skip the current song and play the next one\n"
            "• /stop - Stop the stream and clear the entire queue\n"
            "• /player - Open the interactive music control panel"
        )
        await query.edit_message_text(text, reply_markup=BACK_HELP)

    elif data == "help_mod":
        text = (
            "Group Moderation Module\n\n"
            "Advanced tools to keep your group safe from spammers and toxic users.\n\n"
            "• /ban, /unban - Permanently manage user access\n"
            "• /kick - Remove a user from the group chat\n"
            "• /mute, /unmute - Restrict a user from sending messages\n"
            "• /tban, /tmute - Temporary restrictions with a timer\n"
            "• /dban - Delete the user's message and ban them instantly"
        )
        await query.edit_message_text(text, reply_markup=BACK_HELP)

    elif data == "help_group":
        text = (
            "Group Management Module\n\n"
            "General management tools to organize your telegram community effectively.\n\n"
            "• /pin, /unpin - Manage important group announcements\n"
            "• /staff - Display the list of active group administrators\n"
            "• /bots - Show all the automated bots in the group\n"
            "• /zombies - Detect and remove deleted user accounts\n"
            "• /welcome on/off - Toggle the automated welcome system"
        )
        await query.edit_message_text(text, reply_markup=BACK_HELP)

    elif data == "help_ai":
        text = (
            "Artificial Intelligence & Analysis\n\n"
            "Connect with modern AI and retrieve deep information about users and repositories.\n\n"
            "• /ask [query] - Get an instant answer from the AI assistant\n"
            "• /sg - View the name history of a specific user\n"
            "• /github [user] - Retrieve public data from a GitHub profile\n"
            "• /whois - Fetch a detailed profile summary of a user"
        )
        await query.edit_message_text(text, reply_markup=BACK_HELP)

    elif data == "help_sticker":
        text = (
            "Sticker & Media Tools\n\n"
            "Utilities to manipulate and download stickers or meme media.\n\n"
            "• /kang - Add any sticker or image to your personal pack\n"
            "• /mmf - Create a custom meme sticker with top/bottom text\n"
            "• /tiny - Convert any sticker into a tiny transparent version\n"
            "• /stdl - Download the source file of a specific sticker"
        )
        await query.edit_message_text(text, reply_markup=BACK_HELP)

    elif data == "help_info":
        text = (
            "General Information & Latency\n\n"
            "Basic utility commands for bot information and entertainment.\n\n"
            "• /id - Retrieve your unique ID and the Chat ID\n"
            "• /ping - Check the current bot latency and server status\n"
            "• /dice, /dart, /basket, /ball, /football, /jackpot - Interactive mini-games"
        )
        await query.edit_message_text(text, reply_markup=BACK_HELP)

    elif data == "help_predict":
        text = (
            "Match Prediction Module\n\n"
            "Statistical predictions for football and esports matches. "
            "Data is fetched from multiple sports APIs in real-time.\n\n"
            "• /matches - Browse match predictions\n\n"
            "Navigation:\n"
            "  ⚽ Football → Club League / National Team\n"
            "  → Live / Today / Tomorrow\n"
            "  → Grouped by league with 1X2 prediction + odds\n\n"
            "  🎮 Esports → Live / Upcoming\n"
            "  → CS2, Valorant, Mobile Legends, Dota2, PUBG, etc\n\n"
            "Note: Predictions are statistical analysis only, not a guarantee of match results."
        )
        await query.edit_message_text(text, reply_markup=BACK_HELP)