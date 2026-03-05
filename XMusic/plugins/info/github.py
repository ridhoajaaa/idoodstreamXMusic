import requests
from pyrogram import filters, Client
from XMusic.utils.decorators import capture_err
from config import PREFIX

@Client.on_message(filters.command("github", PREFIX))
@capture_err
async def github_info(client, message):
    if len(message.command) < 2:
        return await message.reply_text("Ketik username GitHub-nya. Contoh: `/github ridhoajaaa`")
    
    username = message.command[1]
    url = f"https://api.github.com/users/{username}"
    res = requests.get(url).json()
    
    if "message" in res and res["message"] == "Not Found":
        return await message.reply_text("Pengguna GitHub tidak ditemukan.")
        
    text = f"""
**GitHub Info: {res.get('login')}**
👤 **Nama:** {res.get('name', 'Tidak ada')}
🏢 **Perusahaan:** {res.get('company', 'Tidak ada')}
📖 **Bio:** {res.get('bio', 'Tidak ada')}
📁 **Repo Publik:** {res.get('public_repos')}
👥 **Followers:** {res.get('followers')}
🔗 **Link:** {res.get('html_url')}
"""
    await message.reply_text(text)

@Client.on_message(filters.command(["id", "info"], PREFIX))
@capture_err
async def get_id_info(client, message):
    chat_id = message.chat.id
    user_id = message.from_user.id if message.from_user else "Anonim"
    
    if message.reply_to_message:
        target_id = message.reply_to_message.from_user.id
        await message.reply_text(f"🆔 **ID Dia:** `{target_id}`\n💬 **Chat ID:** `{chat_id}`")
    else:
        await message.reply_text(f"🆔 **ID Kamu:** `{user_id}`\n💬 **Chat ID:** `{chat_id}`")