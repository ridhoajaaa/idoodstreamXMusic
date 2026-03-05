import asyncio
import sys
import time
from pyrogram import idle
import config
from XMusic.core.bot import app
from XMusic.core.call import assistant, pytgcalls
from XMusic.core.mongo import client as mongo_client

async def check_mongo():
    try:
        await asyncio.wait_for(mongo_client.admin.command('ping'), timeout=5)
        return True
    except:
        return False

async def main():
    start_time = time.perf_counter()
    print("\n--- [ idoodstreamXMusic V2 - System Check ] ---", flush=True)
    
    # 1. Database
    if not await check_mongo():
        print("❌ MongoDB Offline!", flush=True)
        sys.exit(1)
    
    # 2. Start Bot
    await app.start()
    
    # 3. Start Assistant
    try:
        await assistant.start()
    except Exception as e:
        print(f"🔴 Assistant Error: {e}")
        sys.exit(1)

    # 4. Start Call Engine
    await pytgcalls.start()
    
    boot_duration = round(time.perf_counter() - start_time, 2)
    print(f"\n🚀 idoodstreamXMusic V2 ONLINE! (Boot: {boot_duration}s)", flush=True)

    # --- SEND LOG TO TELEGRAM ---
    if config.LOGGER_ID:
        try:
            log_text = (
                "🤖 **BOT Started!**\n\n"
                f"✅ **Loaded:** `{app.loaded_count}` plugins\n"
                f"✅ **Failed:** `{app.failed_count}` plugins\n"
                f"⚡ **Boot:** `{boot_duration}s`"
            )
            await app.send_message(config.LOGGER_ID, log_text)
        except Exception as e:
            print(f"⚠️ Failed to send log to LOGGER_ID: {e}")

    await idle()
    
    await app.stop()
    await assistant.stop()

if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    try:
        loop.run_until_complete(main())
    except KeyboardInterrupt:
        pass
    finally:
        if loop.is_running():
            loop.close()