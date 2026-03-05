from pyrogram import filters, Client
from pytgcalls.types import MediaStream, AudioQuality
from XMusic.core.call import pytgcalls, queue, get_audio_url
from XMusic.utils.decorators import capture_err
from config import PREFIX

@Client.on_message(filters.command(["playforce", "vplayforce", "forceplay"], PREFIX) & filters.group)
@capture_err
async def play_force_logic(client, message):
    chat_id = message.chat.id
    # Cek Admin
    user = await client.get_chat_member(chat_id, message.from_user.id)
    if user.status.value not in ["administrator", "owner"]:
        return await message.reply_text("❌ Khusus Admin!")

    query = message.text.split(None, 1)[1] if len(message.command) > 1 else None
    if not query: 
        return await message.reply_text("🔎 **Tulis judul lagu atau link!**")

    m = await message.reply_text("🔥 **Force Play...**")
    try:
        title, url, _ = await get_audio_url(query)
        
        # --- FIX 2026: GUNAKAN .calls DAN MediaStream ---
        active_calls = [call.chat_id for call in pytgcalls.calls]
        
        # Jika asisten sudah ada di VC, langsung play (mengganti stream yang ada)
        # Jika belum ada, otomatis join dan play
        await pytgcalls.play(
            chat_id, 
            MediaStream(url, audio_parameters=AudioQuality.HIGH)
        )
        
        # Kosongkan antrean karena lagu baru sudah dipaksa masuk
        queue[chat_id] = []
        await m.edit_text(f"🔥 **Diputar Paksa:** `{title}`\n💡 *Antrean dibersihkan.*")
        
    except Exception as e:
        await m.edit_text(f"❌ **Gagal Force Play:** `{str(e)}`")

@Client.on_message(filters.command(["cplay", "cvplay", "channelplay"], PREFIX))
@capture_err
async def channel_play(client, message):
    if len(message.command) < 3:
        return await message.reply_text("🔎 Format: `/cplay [ID Channel] [Judul]`")
    
    channel_id = message.command[1]
    query = message.text.split(None, 2)[2]
    m = await message.reply_text("⚡ **Mencari untuk Channel...**")
    
    try:
        # Resolving Channel ID
        chat = await client.get_chat(channel_id)
        title, url, _ = await get_audio_url(query)
        
        await pytgcalls.play(
            chat.id, 
            MediaStream(url, audio_parameters=AudioQuality.HIGH)
        )
        await m.edit_text(f"▶️ **Channel Play:** `{title}`\n📢 **Chat:** `{chat.title}`")
    except Exception as e:
        await m.edit_text(f"❌ **Gagal:** `{str(e)}`")