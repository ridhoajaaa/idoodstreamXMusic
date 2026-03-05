from pyrogram import filters, Client
from XMusic.utils.decorators import capture_err
from config import PREFIX

@Client.on_message(filters.command(["dice", "dart", "basket", "ball", "football", "jackpot"], PREFIX))
@capture_err
async def play_games(client, message):
    cmd = message.command[0].lower()
    emojis = {
        "dice": "🎲",
        "dart": "🎯",
        "basket": "🏀",
        "ball": "🎳",
        "football": "⚽",
        "jackpot": "🎰"
    }
    emoji = emojis.get(cmd, "🎲")
    await client.send_dice(message.chat.id, emoji=emoji)