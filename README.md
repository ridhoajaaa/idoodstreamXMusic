# idoodstreamXMusic V2

> Ultra-Lightweight Telegram Music Bot — Fast, Clean, No Bloat.

Versi remake total dari base bot musik Telegram ([AnnieXMusic](https://github.com/CertifiedCoders/AnnieXMusic) dan [YukkiMusicBot](https://github.com/TeamYukki/YukkiMusicBot)). Dibangun ulang dari nol dengan fokus pada performa, efisiensi server, dan arsitektur yang bersih.

---

## Mengapa Cepat?

- **Text-Only Interface** — Tidak ada proses download/upload thumbnail berat
- **Direct Stream** — Audio di-stream langsung dari URL `yt-dlp` via `PyTgCalls`, tanpa menyimpan file ke server
- **No Bloatware** — Tidak ada pengecekan database per-pesan yang tidak perlu
- **Clean Architecture** — Pyrogram v2 murni, tanpa modul tambahan yang memberatkan

---

## Tech Stack

| Komponen | Library |
|---|---|
| Bot Framework | Pyrogram v2 |
| Voice/Music Streaming | PyTgCalls |
| Database | MongoDB + Motor (AsyncIO) |
| Deployment | Docker + Docker Compose |
| HTTP Async | aiohttp |

---

## Fitur

### Musik
- `/play` — Stream audio dari YouTube
- `/vplay` — Stream video dari YouTube
- `/playforce` — Langsung ganti lagu
- `/queue` — Lihat antrian lagu
- `/cplay` — Stream ke linked channel
- Pause, Resume, Skip, Stop, End

### Prediksi Pertandingan
- `/matches` — Prediksi sepakbola & esports
  - Browse per federasi: UEFA, AFC, CONMEBOL, CAF, CONCACAF
  - Filter: Live / Hari Ini / Besok
  - Tampil prediksi 1X2 + odds per pertandingan
  - Kelompok per liga/negara
  - Esports: ML, PUBG, Valorant, CS2, Dota2, dll
- Data dari: Football Prediction API, Free Football Data, PandaScore

### Grup & Admin
- Ban, Kick, Mute, Unban, Unmute
- Temp Ban, dban, sban
- Promote, Demote, Kickme
- Pin, Staff, Bots, SetTitle, SetPhoto
- Welcome message
- Zombies cleanup

### Info & Tools
- Ping, Start, Help, ID
- Whois, GroupInfo, Github
- AI Chat (ChatGPT integration)
- Sangmata (history lookup)

### Games
- Dice, Dart, Basket, Football

### Sticker
- Kang, MMF (Meme Maker)
- Tiny, Stid, Stdl

---

## Struktur Folder

```
idoodstreamXMusic/
├── .env
├── config.py
├── main.py
├── requirements.txt
├── docker-compose.yml
├── Dockerfile
└── XMusic/
    ├── core/
    │   ├── bot.py
    │   ├── call.py
    │   └── mongo.py
    ├── utils/
    │   ├── decorators.py
    │   └── predict_api.py        # API wrapper prediksi
    └── plugins/
        ├── admin/
        │   └── music_admin.py
        ├── ai/
        │   └── ai.py
        ├── games/
        │   └── games.py
        ├── group/
        │   ├── management.py
        │   └── extra_mgmt.py
        ├── info/
        │   ├── github.py
        │   └── advanced.py
        ├── moderation/
        │   ├── mod.py
        │   ├── extended.py
        │   └── advanced_mod.py
        ├── play/
        │   ├── play.py
        │   └── play_variants.py
        ├── predict/
        │   ├── __init__.py
        │   └── matches.py        # Plugin prediksi /matches
        └── sticker/
            ├── stickers.py
            └── extra_sticker.py
```

---

## Setup

### 1. Clone & konfigurasi

```bash
git clone https://github.com/username/idoodstreamXMusicV2
cd idoodstreamXMusicV2
cp .env.example .env
```

### 2. Isi `.env`

```env
# Bot
API_ID=
API_HASH=
BOT_TOKEN=
MONGO_URI=

# Prediksi API (semua gratis)
RAPIDAPI_KEY=       # rapidapi.com → My Apps → Authorization Key
PANDASCORE_KEY=     # app.pandascore.co → Your access token
ODDS_API_KEY=       # dash.the-odds-api.com → API key
```

### 3. Jalankan

```bash
docker-compose up -d
```

---

## API Prediksi (Gratis)

| API | Kegunaan | Daftar |
|---|---|---|
| Free Football Data (RapidAPI) | Fixture & livescore 2100+ liga | [rapidapi.com](https://rapidapi.com/Creativesdev/api/free-api-live-football-data) |
| Football Prediction (RapidAPI) | Prediksi 1X2 + odds | [rapidapi.com](https://rapidapi.com/boggio-analytics/api/football-prediction) |
| PandaScore | Esports (ML, PUBG, Valorant, dll) | [pandascore.co](https://app.pandascore.co) |
| The Odds API | Odds multi-bookmaker | [the-odds-api.com](https://the-odds-api.com) |

---

## Requirements

```
pyrogram==2.0.106
tgcrypto
pytgcalls
yt-dlp
motor
aiohttp
```

---

## Disclaimer

Bot ini dibuat untuk keperluan hiburan dan edukasi. Fitur prediksi bersifat analisis statistik, bukan jaminan hasil pertandingan.

---

<p align="center">Made with Python — idoodstream</p>