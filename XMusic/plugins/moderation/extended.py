from pyrogram import filters, Client
from pyrogram.types import ChatPrivileges
from XMusic.utils.decorators import capture_err
from config import PREFIX

@Client.on_message(filters.command("kickme", PREFIX) & filters.group)
@capture_err
async def kick_me(client, message):
    await client.ban_chat_member(message.chat.id, message.from_user.id)
    await client.unban_chat_member(message.chat.id, message.from_user.id)
    await message.reply_text(f"{message.from_user.mention} telah mengeluarkan dirinya sendiri. 👋")

@Client.on_message(filters.command(["promote", "fullpromote"], PREFIX) & filters.group)
@capture_err
async def promote_user(client, message):
    if not message.reply_to_message:
        return await message.reply_text("Balas pesan pengguna yang ingin dijadikan admin.")
    
    user_id = message.reply_to_message.from_user.id
    is_full = message.command[0].lower() == "fullpromote"
    
    privileges = ChatPrivileges(
        can_manage_chat=True,
        can_delete_messages=True,
        can_manage_video_chats=True,
        can_restrict_members=True,
        can_promote_members=is_full,
        can_change_info=True,
        can_invite_users=True,
        can_pin_messages=True
    )
    
    await client.promote_chat_member(message.chat.id, user_id, privileges)
    await message.reply_text(f"Berhasil {'Full ' if is_full else ''}Promote {message.reply_to_message.from_user.mention} 🛡")

@Client.on_message(filters.command("demote", PREFIX) & filters.group)
@capture_err
async def demote_user(client, message):
    if not message.reply_to_message:
        return await message.reply_text("Balas pesan admin yang ingin di-demote.")
    
    user_id = message.reply_to_message.from_user.id
    await client.promote_chat_member(message.chat.id, user_id, ChatPrivileges(
        can_manage_chat=False
    ))
    await message.reply_text(f"Berhasil menurunkan pangkat {message.reply_to_message.from_user.mention}.")