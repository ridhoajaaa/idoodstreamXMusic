from pyrogram import filters, Client
from pyrogram.errors import UserNotParticipant
from pytgcalls.types import MediaStream, AudioQuality
from XMusic.core.call import pytgcalls, queue, get_audio_url, assistant
from XMusic.utils.decorators import capture_err
from config import PREFIX

@Client.on_message(filters.command(["play", "vplay"], PREFIX) & filters.group)
@capture_err
async def play_music(client, message):
    if len(message.command) < 2:
        return await message.reply_text("🔎 **Berikan judul lagu!**")
    
    query = message.text.split(None, 1)[1]
    m = await message.reply_text("⚡ **Memproses...**")
    chat_id = message.chat.id

    # --- AUTO JOIN ASSISTANT ---
    try:
        await assistant.get_chat_member(chat_id, "me")
    except Exception:
        try:
            invite_link = await client.export_chat_invite_link(chat_id)
            await assistant.join_chat(invite_link)
            await assistant.get_chat(chat_id) # Paksa Assistant kenal grup ini
        except Exception as e:
            return await m.edit_text(f"❌ **Assistant gagal join.**\n\nPastikan Bot adalah Admin (Invite Users).\nError: `{e}`")

    try:
        title, stream_url, duration = await get_audio_url(query)
        
        # Pake chat_id (int) langsung ke calls
        active_calls = await pytgcalls.calls
        
        if chat_id not in active_calls:
            await pytgcalls.play(
                chat_id, 
                MediaStream(stream_url, audio_parameters=AudioQuality.HIGH)
            )
            queue[chat_id] = []
            await m.edit_text(f"▶️ **Memutar:** `{title}`\n⏳ **Durasi:** `{duration // 60}:{duration % 60:02d}`")
        else:
            if chat_id not in queue: queue[chat_id] = []
            queue[chat_id].append({"title": title, "url": stream_url})
            await m.edit_text(f"➕ **Antrean:** `{title}`\n🔢 **Posisi:** `{len(queue[chat_id])}`")
    except Exception as e:
        await m.edit_text(f"❌ **Gagal:** `{str(e)}`")