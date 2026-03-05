import time
from pyrogram import filters, Client
from pyrogram.types import ChatPermissions
from XMusic.utils.decorators import capture_err
from config import PREFIX

# Helper untuk parse waktu (e.g. 1d = 86400 detik)
def parse_time(time_str):
    unit = time_str[-1].lower()
    val = int(time_str[:-1])
    if unit == "m": return val * 60
    if unit == "h": return val * 3600
    if unit == "d": return val * 86400
    return 0

@Client.on_message(filters.command(["tban", "tmute"], PREFIX) & filters.group)
@capture_err
async def temp_mod(client, message):
    if not message.reply_to_message or len(message.command) < 2:
        return await message.reply_text("Balas pesan pengguna dan sebutkan waktu. Contoh: `/tban 1d` (1 hari), `1h` (1 jam), `10m` (10 menit)")
    
    user_id = message.reply_to_message.from_user.id
    duration = parse_time(message.command[1])
    if duration == 0:
        return await message.reply_text("Format waktu salah!")
    
    until_date = int(time.time()) + duration
    cmd = message.command[0].lower()
    
    if cmd == "tban":
        from pyrogram.utils import datetime
        # Pyrogram v2 menerima datetime object untuk until_date
        await client.ban_chat_member(message.chat.id, user_id, until_date=datetime.datetime.fromtimestamp(until_date))
        await message.reply_text(f"🔨 Di-banned sementara selama {message.command[1]}.")
    elif cmd == "tmute":
        import datetime
        await client.restrict_chat_member(message.chat.id, user_id, ChatPermissions(), until_date=datetime.datetime.fromtimestamp(until_date))
        await message.reply_text(f"🔇 Di-mute sementara selama {message.command[1]}.")

@Client.on_message(filters.command(["dban", "sban"], PREFIX) & filters.group)
@capture_err
async def delete_and_ban(client, message):
    if not message.reply_to_message:
        return await message.reply_text("Balas pesan yang ingin dieksekusi.")
    
    user_id = message.reply_to_message.from_user.id
    cmd = message.command[0].lower()
    
    # Hapus pesannya dulu
    await message.reply_to_message.delete()
    
    # Eksekusi ban
    await client.ban_chat_member(message.chat.id, user_id)
    
    if cmd == "dban":
        await message.reply_text(f"🔨 Pesan dihapus & User di-banned.")
    elif cmd == "sban":
        # Silent ban, hapus juga pesan command dari admin
        await message.delete()