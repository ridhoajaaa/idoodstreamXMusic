import time
from pyrogram import filters, Client
from pyrogram.enums import ChatMemberStatus
from pyrogram.types import Message
from XMusic.utils.decorators import capture_err
from config import PREFIX
from XMusic.core.mongo import welcome_db, imposter_db

from XMusic.core.mongo import db

imposter_db = db.imposter_stats

@Client.on_message(filters.group & ~filters.bot, group=1)
async def imposter_watcher(client, message):
    if not message.from_user: return
    user_id = message.from_user.id
    chat_id = message.chat.id
    
    # Ambil data lama dari DB
    user_data = await imposter_db.find_one({"user_id": user_id})
    
    current_name = f"{message.from_user.first_name} {message.from_user.last_name or ''}".strip()
    current_username = message.from_user.username

    if user_data:
        old_name = user_data.get("name")
        old_username = user_data.get("username")
        
        # Deteksi perubahan Nama
        if old_name != current_name:
            await client.send_message(
                chat_id, 
                f"🚨 **IMPOSTER DETECTED!**\n\n"
                f"👤 {message.from_user.mention}\n"
                f"📝 Nama Lama: `{old_name}`\n"
                f"📝 Nama Baru: `{current_name}`"
            )
        
        # Update data terbaru
        await imposter_db.update_one(
            {"user_id": user_id}, 
            {"$set": {"name": current_name, "username": current_username}}
        )
    else:
        # Simpan data pertama kali
        await imposter_db.insert_one({
            "user_id": user_id,
            "name": current_name,
            "username": current_username
        })

@Client.on_message(filters.command("imposter", PREFIX) & filters.group)
async def imposter_toggle(client, message):
    # Fitur ini otomatis nyala (selalu memantau), kodingan di atas sudah cukup.
    await message.reply_text("✅ **Sistem Imposter Aktif.** Bot sedang memantau perubahan profil anggota.")

# --- SET PHOTO & DESKRIPSI ---
@Client.on_message(filters.command("setphoto", PREFIX) & filters.group)
@capture_err
async def set_group_photo(client, message):
    if not message.reply_to_message or not message.reply_to_message.photo:
        return await message.reply_text("Balas ke foto untuk dijadikan profil grup.")
    
    photo = await message.reply_to_message.download()
    await client.set_chat_photo(message.chat.id, photo=photo)
    await message.reply_text("✅ Foto grup berhasil diubah.")

@Client.on_message(filters.command("removephoto", PREFIX) & filters.group)
@capture_err
async def remove_group_photo(client, message):
    await client.delete_chat_photo(message.chat.id)
    await message.reply_text("✅ Foto grup berhasil dihapus.")

@Client.on_message(filters.command("setdescription", PREFIX) & filters.group)
@capture_err
async def set_group_desc(client, message):
    if len(message.command) < 2:
        return await message.reply_text("Berikan teks deskripsi baru.")
    desc = message.text.split(None, 1)[1]
    await client.set_chat_description(message.chat.id, desc)
    await message.reply_text("✅ Deskripsi grup berhasil diubah.")

# --- ZOMBIES (KICK AKUN TERHAPUS) ---
@Client.on_message(filters.command("zombies", PREFIX) & filters.group)
@capture_err
async def kick_zombies(client, message):
    m = await message.reply_text("🧟‍♂️ Mencari akun terhapus...")
    deleted_users = 0
    async for member in client.get_chat_members(message.chat.id):
        if member.user.is_deleted:
            try:
                await client.ban_chat_member(message.chat.id, member.user.id)
                deleted_users += 1
            except Exception:
                pass
    await m.edit_text(f"🧹 Berhasil menghapus `{deleted_users}` zombie (akun terhapus) dari grup ini.")

# --- WELCOME SYSTEM (TEXT ONLY) ---
@Client.on_message(filters.command("welcome", PREFIX) & filters.group)
@capture_err
async def toggle_welcome(client, message):
    if len(message.command) < 2 or message.command[1].lower() not in ["on", "off"]:
        return await message.reply_text("Gunakan: `/welcome on` atau `/welcome off`")
    
    status = message.command[1].lower() == "on"
    await welcome_db.update_one({"chat_id": message.chat.id}, {"$set": {"status": status}}, upsert=True)
    await message.reply_text(f"✅ Sistem Welcome telah di-{'aktifkan' if status else 'matikan'}.")

# Listener untuk anggota baru (Ringan, langsung kirim teks, tanpa generate gambar berat)
@Client.on_chat_member_updated(filters.group)
async def welcome_new_member(client, member_updated):
    # Cek apakah user baru bergabung
    if member_updated.new_chat_member and member_updated.new_chat_member.status == ChatMemberStatus.MEMBER:
        chat_id = member_updated.chat.id
        # Cek DB apakah welcome nyala
        data = await welcome_db.find_one({"chat_id": chat_id})
        if data and data.get("status"):
            user = member_updated.new_chat_member.user
            text = f"Halo {user.mention}! 👋\nSelamat datang di **{member_updated.chat.title}**."
            await client.send_message(chat_id, text)