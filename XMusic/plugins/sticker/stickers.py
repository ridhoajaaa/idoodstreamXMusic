import os
from PIL import Image, ImageDraw, ImageFont
from pyrogram import filters, Client
from XMusic.utils.decorators import capture_err
from config import PREFIX

# --- KANG (Curi Stiker) ---
@Client.on_message(filters.command(["kang", "curi"], PREFIX))
@capture_err
async def kang_sticker(client, message):
    if not message.reply_to_message or not (message.reply_to_message.sticker or message.reply_to_message.photo):
        return await message.reply_text("Balas ke stiker atau foto untuk di-kang!")
    
    m = await message.reply_text("⏳ Mengambil stiker...")
    dl_path = await message.reply_to_message.download()
    
    try:
        # Ubah ukuran ke 512x512 (Syarat Telegram)
        im = Image.open(dl_path)
        im.thumbnail((512, 512))
        out_path = f"kang_{message.from_user.id}.png"
        im.save(out_path, "PNG")
        
        # Kirim ulang sebagai dokumen (Simulasi Kang sederhana tanpa ribet buat pack API)
        # Jika ingin buat Pack sungguhan, butuh interaksi dengan @Stickers, tapi memakan ping/waktu.
        # Versi ringan: langsung kirim ulang sebagai stiker file.
        await client.send_sticker(message.chat.id, out_path)
        await m.delete()
    except Exception as e:
        await m.edit_text(f"❌ Gagal: {e}")
    finally:
        if os.path.exists(dl_path): os.remove(dl_path)
        if os.path.exists(out_path): os.remove(out_path)

# --- MMF (Meme Maker) ---
@Client.on_message(filters.command(["mmf", "meme"], PREFIX))
@capture_err
async def make_meme(client, message):
    if not message.reply_to_message or not (message.reply_to_message.photo or message.reply_to_message.sticker):
        return await message.reply_text("Balas ke foto/stiker dengan format: `/mmf teks atas ; teks bawah`")
    
    text = message.text.split(None, 1)[1] if len(message.command) > 1 else ""
    if ";" in text:
        top_text, bottom_text = text.split(";", 1)
    else:
        top_text, bottom_text = text, ""
        
    m = await message.reply_text("⏳ Membuat meme...")
    dl_path = await message.reply_to_message.download()
    
    try:
        img = Image.open(dl_path)
        draw = ImageDraw.Draw(img)
        # Font default PIL (kecil, tapi cukup tanpa harus download file .ttf eksternal yang berat)
        font = ImageFont.load_default() 
        
        draw.text((10, 10), top_text.strip().upper(), fill="white", font=font)
        draw.text((10, img.height - 20), bottom_text.strip().upper(), fill="white", font=font)
        
        out_path = f"mmf_{message.from_user.id}.webp"
        img.save(out_path, "WEBP")
        
        await client.send_sticker(message.chat.id, out_path)
        await m.delete()
    finally:
        if os.path.exists(dl_path): os.remove(dl_path)
        if os.path.exists(out_path): os.remove(out_path)