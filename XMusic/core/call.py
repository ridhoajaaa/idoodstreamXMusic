import os
import asyncio
import yt_dlp
import requests
import logging # TAMBAHKAN INI
from pyrogram import Client 
from pytgcalls import PyTgCalls
from pytgcalls.types import MediaStream, AudioQuality, Update

import config

# --- MATIKAN LOG SPAM TELEGRAM 500 ---
logging.getLogger("pyrogram.session.session").setLevel(logging.ERROR)
logging.getLogger("pyrogram.connection.connection").setLevel(logging.ERROR)
# -------------------------------------

assistant = Client(
    name="XMusicAssistant",
    api_id=config.API_ID,
    api_hash=config.API_HASH,
    session_string=config.STRING_SESSION,
    no_updates=True, # Tetap aktifkan ini
    in_memory=True,  # Tetap aktifkan ini
)

pytgcalls = PyTgCalls(assistant)
queue = {}

YDL_OPTS = {
    'format': 'bestaudio/best',
    'noplaylist': True,
    'quiet': True,
    'no_warnings': True,
    'cookiefile': "cookies.txt" if os.path.exists("cookies.txt") else None,
    'nocheckcertificate': True,
    'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36',
}

async def get_audio_url(query):
    loop = asyncio.get_running_loop()
    with yt_dlp.YoutubeDL(YDL_OPTS) as ydl:
        try:
            info = await loop.run_in_executor(None, lambda: ydl.extract_info(f"ytsearch:{query}", download=False))
            if not info or 'entries' not in info or not info['entries']:
                raise Exception("Lagu tidak ditemukan.")
            info = info['entries'][0]
            title = info.get("title", "Unknown")
            url = info.get("url")
            if not url:
                raise Exception("URL streaming tidak tersedia.")
            return title, url, info.get("duration", 0)
        except Exception as e:
            raise Exception(str(e)[:100])

@pytgcalls.on_update()
async def handle_updates(client, update: Update):
    update_type = update.__class__.__name__
    chat_id = getattr(update, "chat_id", None)
    if not chat_id: return

    if update_type == "StreamAudioEnded":
        if chat_id in queue and queue[chat_id]:
            next_track = queue[chat_id].pop(0)
            try:
                await pytgcalls.change_stream(
                    chat_id, 
                    MediaStream(next_track['url'], audio_parameters=AudioQuality.HIGH)
                )
            except: pass
        else:
            try:
                await pytgcalls.leave_call(chat_id)
            except: pass
            queue.pop(chat_id, None)
    elif update_type in ["KickedFromGroupCall", "CallEnded", "LeftGroupCall"]:
        queue.pop(chat_id, None)