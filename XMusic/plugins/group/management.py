from pyrogram import filters, Client
from pyrogram.enums import ChatMembersFilter
from XMusic.utils.decorators import capture_err
from config import PREFIX

@Client.on_message(filters.command(["pin", "unpin"], PREFIX) & filters.group)
@capture_err
async def pin_message(client, message):
    if not message.reply_to_message:
        return await message.reply_text("Balas pesan yang ingin di-pin/unpin.")
    
    if message.command[0].lower() == "pin":
        await message.reply_to_message.pin(disable_notification=True)
        await message.reply_text("Pesan berhasil di-pin! 📌")
    else:
        await message.reply_to_message.unpin()
        await message.reply_text("Pesan berhasil di-unpin! 🔓")

@Client.on_message(filters.command("staff", PREFIX) & filters.group)
@capture_err
async def group_staff(client, message):
    admins =[]
    async for admin in client.get_chat_members(message.chat.id, filter=ChatMembersFilter.ADMINISTRATORS):
        if not admin.user.is_bot:
            admins.append(f"• {admin.user.mention}")
    
    text = "**Daftar Admin Grup:**\n" + "\n".join(admins) if admins else "Tidak ada admin."
    await message.reply_text(text)

@Client.on_message(filters.command("bots", PREFIX) & filters.group)
@capture_err
async def group_bots(client, message):
    bots =[]
    async for bot in client.get_chat_members(message.chat.id, filter=ChatMembersFilter.BOTS):
        bots.append(f"• {bot.user.mention}")
    
    text = "**Daftar Bot di Grup:**\n" + "\n".join(bots) if bots else "Tidak ada bot."
    await message.reply_text(text)

@Client.on_message(filters.command("settitle", PREFIX) & filters.group)
@capture_err
async def set_title(client, message):
    if len(message.command) < 2:
        return await message.reply_text("Berikan teks untuk nama grup baru.")
    new_title = message.text.split(None, 1)[1]
    await client.set_chat_title(message.chat.id, new_title)
    await message.reply_text(f"Nama grup diubah menjadi: **{new_title}**")