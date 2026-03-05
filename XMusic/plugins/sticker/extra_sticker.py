import os
from PIL import Image
from pyrogram import filters, Client
from XMusic.utils.decorators import capture_err
from config import PREFIX

@Client.on_message(filters.command("stid", PREFIX))
@capture_err
async def get_sticker_id(client, message):
    if not message.reply_to_message or not message.reply_to_message.sticker:
        return await message.reply_text("Balas ke stiker untuk mendapatkan ID-nya.")
    await message.reply_text(f"**Sticker ID:** `{message.reply_to_message.sticker.file_id}`")

@Client.on_message(filters.command("stdl", PREFIX))
@capture_err
async def sticker_download(client, message):
    if not message.reply_to_message or not message.reply_to_message.sticker:
        return await message.reply_text("Balas ke stiker untuk mendownloadnya.")
    m = await message.reply_text("⏳ Mendownload...")
    dl_path = await message.reply_to_message.download()
    await client.send_document(message.chat.id, dl_path)
    await m.delete()
    os.remove(dl_path)

@Client.on_message(filters.command("tiny", PREFIX))
@capture_err
async def tiny_sticker(client, message):
    if not message.reply_to_message or not (message.reply_to_message.photo or message.reply_to_message.sticker):
        return await message.reply_text("Balas ke stiker/foto.")
    
    m = await message.reply_text("⏳ Membuat tiny...")
    dl_path = await message.reply_to_message.download()
    
    try:
        im = Image.open(dl_path).convert("RGBA")
        # Buat background transparan ukuran 512x512
        background = Image.new('RGBA', (512, 512), (255, 255, 255, 0))
        # Resize gambar asli jadi sangat kecil (100x100)
        im.thumbnail((100, 100))
        # Paste di tengah
        offset = ((512 - im.width) // 2, (512 - im.height) // 2)
        background.paste(im, offset)
        
        out_path = f"tiny_{message.from_user.id}.webp"
        background.save(out_path, "WEBP")
        
        await client.send_sticker(message.chat.id, out_path)
        await m.delete()
    except Exception as e:
        await m.edit_text(f"❌ Error: {e}")
    finally:
        if os.path.exists(dl_path): os.remove(dl_path)
        if os.path.exists(out_path): os.remove(out_path)