import requests
import asyncio
from pyrogram import filters, Client
from XMusic.utils.decorators import capture_err
from config import PREFIX

# ChatGPT ringan menggunakan free endpoint
@Client.on_message(filters.command(["ask", "chatgpt", "ai"], PREFIX))
@capture_err
async def chatgpt_ai(client, message):
    if len(message.command) < 2:
        return await message.reply_text("Mau tanya apa? Contoh: `/ask Cara membuat kopi`")
    
    query = message.text.split(None, 1)[1]
    m = await message.reply_text("⏳ Berpikir...")
    
    try:
        # Endpoint AI gratis yang sering dipakai bot telegram (alternatif Lexica)
        url = f"https://chatgpt.apinepdev.workers.dev/?question={query}"
        response = requests.get(url).json()
        answer = response.get("answer", "Maaf, saya tidak bisa memproses pertanyaanmu saat ini.")
        await m.edit_text(f"🤖 **Jawaban AI:**\n\n{answer}")
    except Exception:
        await m.edit_text("❌ Terjadi kesalahan pada server AI.")

# Sangmata (Cek History Nama)
@Client.on_message(filters.command("sg", PREFIX))
@capture_err
async def sangmata_history(client, message):
    if not message.reply_to_message:
        return await message.reply_text("Balas pesan pengguna untuk mengecek history namanya.")
    
    user_id = message.reply_to_message.from_user.id
    m = await message.reply_text("🔎 Mengecek riwayat nama...")
    
    try:
        # Forward ke Sangmata bot
        bot_sg = "@SangMata_BOT"
        fwd = await client.forward_messages(bot_sg, message.chat.id, message.reply_to_message.id)
        
        await asyncio.sleep(2) # Beri waktu bot merespon
        
        # Ambil 2 pesan terakhir dari bot Sangmata
        async for sg_msg in client.get_chat_history(bot_sg, limit=2):
            if sg_msg.text:
                await message.reply_text(f"**Riwayat Nama:**\n\n{sg_msg.text}")
                break
        
        await m.delete()
    except Exception as e:
        await m.edit_text("❌ Gagal mendapatkan data dari Sangmata. Pastikan bot sudah pernah start @SangMata_BOT")