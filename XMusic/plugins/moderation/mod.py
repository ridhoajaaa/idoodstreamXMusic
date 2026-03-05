from pyrogram import filters, Client
from pyrogram.types import ChatPermissions
from XMusic.utils.decorators import capture_err
from config import PREFIX

@Client.on_message(filters.command(["ban", "unban", "kick", "mute", "unmute"], PREFIX) & filters.group)
@capture_err
async def basic_mod(client, message):
    # Cek apakah user membalas pesan orang
    if not message.reply_to_message:
        return await message.reply_text("Balas pesan pengguna yang ingin dieksekusi.")
        
    user_id = message.reply_to_message.from_user.id
    chat_id = message.chat.id
    cmd = message.command[0].lower()

    # Cek hak akses admin di sini (Logika sederhana, nanti bisa ditingkatkan)
    user_member = await client.get_chat_member(chat_id, message.from_user.id)
    if user_member.status not in["administrator", "creator"]:
        return await message.reply_text("Kamu bukan admin!")

    try:
        if cmd == "ban":
            await client.ban_chat_member(chat_id, user_id)
            await message.reply_text(f"Berhasil mem-banned {user_id}")
        elif cmd == "unban":
            await client.unban_chat_member(chat_id, user_id)
            await message.reply_text(f"Berhasil unbanned {user_id}")
        elif cmd == "kick":
            await client.ban_chat_member(chat_id, user_id)
            await client.unban_chat_member(chat_id, user_id)
            await message.reply_text(f"Berhasil kick {user_id}")
        elif cmd == "mute":
            await client.restrict_chat_member(chat_id, user_id, ChatPermissions())
            await message.reply_text(f"Berhasil mute {user_id}")
        elif cmd == "unmute":
            await client.restrict_chat_member(chat_id, user_id, ChatPermissions(can_send_messages=True))
            await message.reply_text(f"Berhasil unmute {user_id}")
    except Exception as e:
        await message.reply_text(f"Gagal: {str(e)}")