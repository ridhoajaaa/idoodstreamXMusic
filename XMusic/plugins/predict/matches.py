"""
matches.py — Plugin /matches (Prediksi, Text Display)
======================================================
Flow:
  /matches
   → ⚽ Sepakbola / 🎮 Esports
   → (Sepakbola) 🏆 Klub / 🌍 Timnas
   → 🔴 Live / 📅 Hari Ini / 📆 Besok
   → Tampil sebagai TEKS dikelompokkan per liga
   → Tombol hanya: ◀ Halaman x/y ▶  + « Kembali

Notes:
  - Live  = sedang berlangsung (status inplay/live)
  - Hari Ini = kick off hari ini UTC (belum/sudah main)
  - Besok = kick off besok UTC
  - Semua liga ditampilkan (tanpa filter federasi)
  - Prediksi muncul inline tanpa perlu klik
"""

import math
import asyncio
from datetime import datetime, timezone, timedelta
from collections import defaultdict

from pyrogram import Client, filters, enums
from pyrogram.types import (
    Message, CallbackQuery,
    InlineKeyboardMarkup, InlineKeyboardButton,
)

from XMusic.core.bot import app
from XMusic.utils.predict_api import (
    get_predictions,
    get_esports_all, get_esports_running,
)

PER_PAGE = 10   # jumlah match per halaman
WIB      = timezone(timedelta(hours=7))
UTC      = timezone.utc

# Keyword untuk bedain Timnas vs Klub
NATIONAL_KEYWORDS = [
    "world cup", "nations league", "copa america", "euro", "afcon",
    "asian cup", "gold cup", "olympic", "u-20", "u-23", "u17", "u21",
    "piala dunia", "piala asia", "piala afrika", "friendly",
    "qualification", "qualifier",
]


# ════════════════════════════════════════════════════════════════════════════
# /matches
# ════════════════════════════════════════════════════════════════════════════

@app.on_message(filters.command("matches"))
async def cmd_matches(_, msg: Message):
    await msg.reply_text(
        "🏆 <b>Prediksi Pertandingan</b>\nPilih kategori:",
        reply_markup=_kb_sport(),
        parse_mode=enums.ParseMode.HTML,
    )


def _kb_sport():
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("⚽ Sepakbola", callback_data="sport|football"),
        InlineKeyboardButton("🎮 Esports",   callback_data="sport|esports"),
    ]])


@app.on_callback_query(filters.regex(r"^sport\|"))
async def cb_sport(_, cq: CallbackQuery):
    sport = cq.data.split("|")[1]

    if sport == "esports":
        await cq.message.edit_text(
            "🎮 <b>Esports</b>\nPilih waktu:",
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("🔴 Live",     callback_data="show|esports|all|live|0"),
                    InlineKeyboardButton("📅 Upcoming", callback_data="show|esports|all|today|0"),
                ],
                [InlineKeyboardButton("« Kembali", callback_data="back|home")],
            ]),
            parse_mode=enums.ParseMode.HTML,
        )
        return

    # Sepakbola → Klub atau Timnas
    await cq.message.edit_text(
        "⚽ <b>Sepakbola</b>\nPilih jenis kompetisi:",
        reply_markup=InlineKeyboardMarkup([
            [
                InlineKeyboardButton("🏆 Liga Klub",   callback_data="type|club"),
                InlineKeyboardButton("🌍 Timnas/Piala", callback_data="type|national"),
            ],
            [InlineKeyboardButton("« Kembali", callback_data="back|home")],
        ]),
        parse_mode=enums.ParseMode.HTML,
    )


@app.on_callback_query(filters.regex(r"^type\|"))
async def cb_type(_, cq: CallbackQuery):
    comp_type = cq.data.split("|")[1]
    label = "🏆 Liga Klub" if comp_type == "club" else "🌍 Timnas / Piala"
    await cq.message.edit_text(
        f"⚽ {label}\nPilih waktu:",
        reply_markup=InlineKeyboardMarkup([
            [
                InlineKeyboardButton("🔴 Live",     callback_data=f"show|football|{comp_type}|live|0"),
                InlineKeyboardButton("📅 Hari Ini", callback_data=f"show|football|{comp_type}|today|0"),
                InlineKeyboardButton("📆 Besok",    callback_data=f"show|football|{comp_type}|tomorrow|0"),
            ],
            [InlineKeyboardButton("« Kembali", callback_data="sport|football")],
        ]),
        parse_mode=enums.ParseMode.HTML,
    )


# ════════════════════════════════════════════════════════════════════════════
# Tampilkan Pertandingan (TEXT MODE)
# ════════════════════════════════════════════════════════════════════════════

@app.on_callback_query(filters.regex(r"^show\|"))
async def cb_show(_, cq: CallbackQuery):
    _, sport, comp_type, tf, pg = cq.data.split("|")
    page = int(pg)
    await cq.message.edit_text("⏳ Mengambil data...")

    try:
        if sport == "esports":
            matches = await get_esports_running() if tf == "live" else await get_esports_all()
            text    = _build_esports_text(matches, page)
            total   = len(matches)
        else:
            matches = await _fetch_football(comp_type, tf)
            text    = _build_football_text(matches, tf, page)
            total   = len(matches)

        total_pages = max(1, math.ceil(total / PER_PAGE))
        page        = max(0, min(page, total_pages - 1))

        if not text:
            tf_lbl  = {"live": "🔴 Live", "today": "📅 Hari Ini", "tomorrow": "📆 Besok"}.get(tf, "")
            text    = f"😔 Tidak ada pertandingan untuk <b>{tf_lbl}</b>.\n<i>Coba waktu lain.</i>"

        back_cb = f"type|{comp_type}" if sport == "football" else "sport|esports"
        buttons = _nav_buttons(sport, comp_type, tf, page, total_pages, back_cb)

        await cq.message.edit_text(
            text,
            reply_markup=InlineKeyboardMarkup(buttons),
            parse_mode=enums.ParseMode.HTML,
        )

    except Exception as e:
        import traceback; traceback.print_exc()
        await cq.message.edit_text(
            f"❌ <code>{e}</code>",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("« Kembali", callback_data="back|home")
            ]]),
            parse_mode=enums.ParseMode.HTML,
        )


# ════════════════════════════════════════════════════════════════════════════
# Fetch Data
# ════════════════════════════════════════════════════════════════════════════

async def _fetch_football(comp_type: str, tf: str) -> list:
    """Ambil semua prediksi tanpa filter federasi, lalu filter by klub/timnas."""
    today = datetime.now(UTC).strftime("%Y-%m-%d")
    tmrw  = (datetime.now(UTC) + timedelta(days=1)).strftime("%Y-%m-%d")

    if tf == "live":
        date = today
    elif tf == "today":
        date = today
    else:
        date = tmrw

    # Ambil semua tanpa filter federasi
    preds = await get_predictions(date=date, market="classic")

    result = []
    for p in preds:
        if p.get("is_expired"):
            continue

        # Filter Live: hanya yang status inplay/live
        if tf == "live":
            status = p.get("status", "")
            if status not in ("inplay", "live", "running", "1H", "2H", "HT"):
                continue

        # Filter Klub vs Timnas
        comp = (p.get("competition_name", "") + " " + p.get("competition_cluster", "")).lower()
        is_national = any(kw in comp for kw in NATIONAL_KEYWORDS)

        if comp_type == "club" and is_national:
            continue
        if comp_type == "national" and not is_national:
            continue

        result.append(p)

    return result


# ════════════════════════════════════════════════════════════════════════════
# Build Text — Sepakbola
# ════════════════════════════════════════════════════════════════════════════

def _build_football_text(matches: list, tf: str, page: int) -> str:
    if not matches:
        return ""

    total_pages = max(1, math.ceil(len(matches) / PER_PAGE))
    page        = max(0, min(page, total_pages - 1))
    slice_      = matches[page * PER_PAGE:(page + 1) * PER_PAGE]

    tf_lbl = {"live": "LIVE", "today": "Hari Ini", "tomorrow": "Besok"}.get(tf, "")
    lines  = [
        f"<b>Sepakbola — {tf_lbl}</b>",
        f"{len(matches)} pertandingan  |  Hal. {page+1}/{total_pages}",
    ]

    # Kelompokkan per liga
    grouped: dict[str, list] = defaultdict(list)
    for p in slice_:
        cluster = p.get("competition_cluster") or p.get("competition_name", "Lainnya")
        league  = p.get("competition_name", "?")
        key     = f"{cluster}|{league}"
        grouped[key].append(p)

    for key, group in grouped.items():
        cluster, league = key.split("|", 1)
        lines.append("")
        lines.append(f"<b>{league}</b>  —  {cluster}")
        lines.append("─────────────────")

        for p in group:
            home   = p.get("home_team", "?")
            away   = p.get("away_team", "?")
            pred   = p.get("prediction", "")
            odds   = p.get("odds", {})
            start  = p.get("start_date", "")
            status = p.get("status", "")

            # Waktu WIB
            try:
                dt       = datetime.fromisoformat(start.replace("Z", "+00:00"))
                time_wib = dt.astimezone(WIB).strftime("%H:%M WIB")
            except Exception:
                time_wib = "?"

            # Prediksi
            pred_label = {
                "1": f"Home ({home})",
                "X": "Draw",
                "2": f"Away ({away})",
            }.get(pred, "")

            live_tag = "[LIVE] " if status in ("inplay", "live", "running", "1H", "2H", "HT") else ""

            lines.append("")
            lines.append(f"{live_tag}<b>{home} vs {away}</b>  {time_wib}")

            if pred_label:
                lines.append(f"Prediksi: <b>{pred_label}</b>")

            # Odds per bookmaker (dari data Football Prediction API)
            if odds:
                o1 = odds.get("1", "—")
                ox = odds.get("X", "—")
                o2 = odds.get("2", "—")
                lines.append(f"Odds  1: <b>{o1}</b>  X: <b>{ox}</b>  2: <b>{o2}</b>")

                # Odds tambahan jika ada
                extra = []
                if odds.get("1X"): extra.append(f"1X: <b>{odds['1X']}</b>")
                if odds.get("X2"): extra.append(f"X2: <b>{odds['X2']}</b>")
                if odds.get("12"): extra.append(f"12: <b>{odds['12']}</b>")
                if extra:
                    lines.append("       " + "  ".join(extra))

            # Link cari di platform bet
            query   = f"{home} vs {away}".replace(" ", "+")
            bet365  = f"https://www.bet365.com/#/AS/B1/"
            sbobet  = f"https://www.sbobet.com/betting/soccer"
            lines.append(
                f'Cek odds: <a href="{bet365}">Bet365</a>  |  <a href="{sbobet}">SBOBET</a>'
            )

    return "\n".join(lines)


# ════════════════════════════════════════════════════════════════════════════
# Build Text — Esports
# ════════════════════════════════════════════════════════════════════════════

def _build_esports_text(matches: list, page: int) -> str:
    if not matches:
        return ""

    total_pages = max(1, math.ceil(len(matches) / PER_PAGE))
    page        = max(0, min(page, total_pages - 1))
    slice_      = matches[page * PER_PAGE:(page + 1) * PER_PAGE]

    lines = [
        "<b>Esports</b>",
        f"{len(matches)} pertandingan  |  Hal. {page+1}/{total_pages}",
    ]

    grouped: dict[str, list] = defaultdict(list)
    for m in slice_:
        game = m.get("videogame", {}).get("name", "Esports")
        grouped[game].append(m)

    for game, group in grouped.items():
        lines.append("")
        lines.append(f"<b>{game}</b>")
        lines.append("─────────────────")
        for m in group:
            opps   = m.get("opponents", [])
            t1     = opps[0].get("opponent", {}).get("name", "TBD") if opps else "TBD"
            t2     = opps[1].get("opponent", {}).get("name", "TBD") if len(opps) > 1 else "TBD"
            league = m.get("league", {}).get("name", "")
            begin  = m.get("begin_at", "")
            status = m.get("status", "")

            try:
                dt       = datetime.fromisoformat(begin.replace("Z", "+00:00"))
                time_wib = dt.astimezone(WIB).strftime("%d %b  %H:%M WIB")
            except Exception:
                time_wib = "?"

            live_tag = "[LIVE] " if status == "running" else ""
            results  = m.get("results", [])
            score    = ""
            if status == "running" and results:
                s1 = results[0].get("score", 0) if results else 0
                s2 = results[1].get("score", 0) if len(results) > 1 else 0
                score = f"  [{s1} – {s2}]"

            lines.append("")
            lines.append(f"{live_tag}<b>{t1} vs {t2}</b>{score}")
            lines.append(f"{league}  |  {time_wib}")

    return "\n".join(lines)


# ════════════════════════════════════════════════════════════════════════════
# Navigation
# ════════════════════════════════════════════════════════════════════════════

def _nav_buttons(sport, comp_type, tf, page, total_pages, back_cb) -> list:
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton("◀ Prev", callback_data=f"show|{sport}|{comp_type}|{tf}|{page-1}"))
    if total_pages > 1:
        nav.append(InlineKeyboardButton(f"{page+1}/{total_pages}", callback_data="noop"))
    if page < total_pages - 1:
        nav.append(InlineKeyboardButton("Next ▶", callback_data=f"show|{sport}|{comp_type}|{tf}|{page+1}"))

    rows = []
    if nav:
        rows.append(nav)
    rows.append([InlineKeyboardButton("« Kembali", callback_data=back_cb)])
    return rows


# ════════════════════════════════════════════════════════════════════════════
# Helpers
# ════════════════════════════════════════════════════════════════════════════

@app.on_callback_query(filters.regex(r"^back\|home$"))
async def cb_back_home(_, cq: CallbackQuery):
    await cq.message.edit_text(
        "🏆 <b>Prediksi Pertandingan</b>\nPilih kategori:",
        reply_markup=_kb_sport(),
        parse_mode=enums.ParseMode.HTML,
    )

@app.on_callback_query(filters.regex(r"^noop$"))
async def cb_noop(_, cq: CallbackQuery):
    await cq.answer()