from pyrogram import filters, Client
from pyrogram.enums import ChatType
from XMusic.utils.decorators import capture_err
from config import PREFIX

@Client.on_message(filters.command(["whois", "info"], PREFIX))
@capture_err
async def whois_user(client, message):
    user_id = message.from_user.id
    if message.reply_to_message:
        user_id = message.reply_to_message.from_user.id
    elif len(message.command) > 1:
        user_id = message.command[1]

    user = await client.get_users(user_id)
    text = f"""
👤 **Info Pengguna**
**Nama:** {user.first_name} {user.last_name or ''}
**ID:** `{user.id}`
**Username:** @{user.username if user.username else 'Tidak ada'}
**DC ID:** {user.dc_id if user.dc_id else 'Tidak diketahui'}
**Status:** {'Premium 🌟' if user.is_premium else 'Standar'}
"""
    await message.reply_text(text)

@Client.on_message(filters.command(["groupinfo", "cg"], PREFIX) & filters.group)
@capture_err
async def group_info(client, message):
    chat = await client.get_chat(message.chat.id)
    text = f"""
👥 **Info Grup**
**Nama:** {chat.title}
**ID:** `{chat.id}`
**Username:** @{chat.username if chat.username else 'Private'}
**Anggota:** {chat.members_count}
**Deskripsi:** {chat.description or 'Tidak ada'}
"""
    await message.reply_text(text)