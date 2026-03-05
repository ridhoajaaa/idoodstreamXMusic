import os
import glob
import time
from pyrogram import Client
import config

class XMusicBot(Client):
    def __init__(self):
        super().__init__(
            name="idoodstreamXMusicV2",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            bot_token=config.BOT_TOKEN,
            plugins=dict(root="XMusic/plugins"),
            # no_updates DIHAPUS agar bot merespon perintah
        )
        self.loaded_count = 0
        self.failed_count = 0

    async def start(self):
        print("🛠️  Detecting Plugins...", flush=True)
        plugin_files = glob.glob("XMusic/plugins/**/*.py", recursive=True)
        for file in sorted(plugin_files):
            if not file.endswith("__init__.py"):
                self.loaded_count += 1
        
        await super().start()
        print(f"✅ Bot Started with {self.loaded_count} plugins.", flush=True)

app = XMusicBot()