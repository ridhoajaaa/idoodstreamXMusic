from pyrogram import filters, Client
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from pytgcalls.types import MediaStream, AudioQuality
from XMusic.core.call import pytgcalls, queue
from XMusic.utils.decorators import capture_err
from config import PREFIX

@Client.on_message(filters.command(["pause", "resume", "stop", "end", "skip"], PREFIX) & filters.group)
@capture_err
async def admin_cmds(client, message):
    chat_id = message.chat.id
    cmd = message.command[0].lower()
    
    user = await client.get_chat_member(chat_id, message.from_user.id)
    if user.status.value not in ["administrator", "owner"]:
        return await message.reply_text("❌ Khusus Admin!")

    try:
        if cmd == "pause":
            await pytgcalls.pause(chat_id)
            await message.reply_text("⏸ **Musik Dijeda.**")
        elif cmd == "resume":
            await pytgcalls.resume(chat_id)
            await message.reply_text("▶️ **Musik Dilanjutkan.**")
        elif cmd in ["stop", "end"]:
            queue.pop(chat_id, None)
            await pytgcalls.leave_call(chat_id)
            await message.reply_text("⏹ **Musik Berhenti & Antrean Dihapus.**")
        elif cmd == "skip":
            if chat_id in queue and queue[chat_id]:
                nt = queue[chat_id].pop(0)
                await pytgcalls.change_stream(chat_id, MediaStream(nt['url'], audio_parameters=AudioQuality.HIGH))
                await message.reply_text(f"⏭ **Dilewati!** Memutar: `{nt['title']}`")
            else:
                await pytgcalls.leave_call(chat_id)
                await message.reply_text("⏹ **Antrean Habis.**")
    except Exception as e:
        await message.reply_text(f"❌ **Gagal:** `{str(e)}`")

@Client.on_message(filters.command("player", PREFIX) & filters.group)
@capture_err
async def player_panel(client, message):
    chat_id = message.chat.id
    # AWAIT CALLS (List of Chat IDs)
    active_calls = await pytgcalls.calls
    if chat_id not in active_calls:
        return await message.reply_text("❌ Tidak ada musik yang diputar.")

    await message.reply_text(
        "🎛 **Panel Kontrol idoodstream V2**",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("⏸ Pause", callback_data="cb_pause"),
             InlineKeyboardButton("▶️ Resume", callback_data="cb_resume")],
            [InlineKeyboardButton("⏭ Skip", callback_data="cb_skip"),
             InlineKeyboardButton("⏹ Stop", callback_data="cb_stop")]
        ])
    )

@Client.on_callback_query(filters.regex(r"cb_"))
async def cb_handler(client, query):
    chat_id = query.message.chat.id
    data = query.data.split("_")[1]
    try:
        if data == "pause": await pytgcalls.pause(chat_id)
        elif data == "resume": await pytgcalls.resume(chat_id)
        elif data == "skip":
            if chat_id in queue and queue[chat_id]:
                nt = queue[chat_id].pop(0)
                await pytgcalls.change_stream(chat_id, MediaStream(nt['url']))
                await query.answer(f"Skipped: {nt['title']}")
            else:
                await pytgcalls.leave_call(chat_id)
                await query.answer("Queue Empty")
        elif data == "stop": 
            await pytgcalls.leave_call(chat_id)
            queue.pop(chat_id, None)
            await query.answer("Stopped")
            await query.message.delete()
    except:
        await query.answer("Error or No Active Call", show_alert=True)