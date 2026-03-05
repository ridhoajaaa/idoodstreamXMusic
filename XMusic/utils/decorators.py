from pyrogram.errors import FloodWait, MessageNotModified
from pyrogram.types import Message
import asyncio
import config

def capture_err(func):
    async def wrapper(client, message: Message, *args, **kwargs):
        try:
            return await func(client, message, *args, **kwargs)
        except FloodWait as e:
            # Jika terkena limit, bot akan tidur otomatis sesuai durasi limit
            await asyncio.sleep(e.value)
            return await func(client, message, *args, **kwargs)
        except MessageNotModified:
            pass
        except Exception as e:
            err_log = f"**❌ Error di `{func.__name__}`**\n`{str(e)[:500]}`"
            try:
                await message.reply_text(err_log)
                if config.LOGGER_ID:
                    await client.send_message(config.LOGGER_ID, err_log)
            except:
                pass
    return wrapper