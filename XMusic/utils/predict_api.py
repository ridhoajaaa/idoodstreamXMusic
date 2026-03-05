"""
predict_api.py — API wrapper GRATIS (100%)
==========================================
API 1: Free API Live Football Data (Smart API via RapidAPI)
  → Fixtures, Live scores, 2100+ liga termasuk Liga 1 Indonesia, Odds bookmaker
  Host: free-api-live-football-data.p.rapidapi.com

API 2: Football Prediction (boggio analytics via RapidAPI)
  → Prediksi 1X2, BTTS, Over/Under + odds per market
  Host: football-prediction-api.p.rapidapi.com

API 3: PandaScore (langsung dari pandascore.co)
  → Esports: Mobile Legends, PUBG, Valorant, Dota2, CS2, dll
  Token: dari app.pandascore.co/dashboard/main

API 4: The Odds API (dari dash.the-odds-api.com)
  → Odds real dari Bet365, SBOBET, William Hill, dll
  → 500 credits/bulan GRATIS
  Key: dari dash.the-odds-api.com/api-subscriptions

Setup .env:
  RAPIDAPI_KEY=   ← dari rapidapi.com/developer/apps → copy Application Key
  PANDASCORE_KEY= ← dari app.pandascore.co/dashboard/main → copy Your access token
  ODDS_API_KEY=   ← dari dash.the-odds-api.com/api-subscriptions → copy API key
"""

import os
import asyncio
import aiohttp
from datetime import datetime, timezone, timedelta

# ── Keys ───────────────────────────────────────────────────────────────────
RAPIDAPI_KEY   = os.getenv("RAPIDAPI_KEY", "")
PANDASCORE_KEY = os.getenv("PANDASCORE_KEY", "")
ODDS_API_KEY   = os.getenv("ODDS_API_KEY", "")

FOOTBALL_DATA_HOST = "free-api-live-football-data.p.rapidapi.com"
PREDICTION_HOST    = "football-prediction-api.p.rapidapi.com"

FOOTBALL_DATA_BASE = f"https://{FOOTBALL_DATA_HOST}"
PREDICTION_BASE    = f"https://{PREDICTION_HOST}"
PANDASCORE_BASE    = "https://api.pandascore.co"
ODDS_API_BASE      = "https://api.the-odds-api.com/v4"

# Sport keys The Odds API — liga populer dunia + Indonesia
ODDS_SPORT_KEYS = [
    "soccer_epl",                        # Premier League
    "soccer_spain_la_liga",              # La Liga
    "soccer_italy_serie_a",              # Serie A
    "soccer_germany_bundesliga",         # Bundesliga
    "soccer_france_ligue_one",           # Ligue 1
    "soccer_uefa_champs_league",         # Champions League
    "soccer_uefa_europa_league",         # Europa League
    "soccer_brazil_campeonato",          # Liga Brasil
    "soccer_argentina_primera_division", # Liga Argentina
    "soccer_usa_mls",                    # MLS
    "soccer_australia_aleague",          # A-League
    "soccer_japan_j_league",             # J-League
    "soccer_korea_kleague1",             # K-League
    "soccer_china_superleague",          # CSL China
]

WIB = timezone(timedelta(hours=7))

# Mapping nama game → slug PandaScore
ESPORT_GAMES = {
    "ml":       "mobile-legends",
    "mlbb":     "mobile-legends",
    "pubg":     "pubg",
    "valorant": "valorant",
    "dota2":    "dota-2",
    "cs2":      "cs-go",
    "lol":      "league-of-legends",
    "codm":     "call-of-duty",
    "rl":       "rocket-league",
}


def _hd():  # headers football data
    return {"X-RapidAPI-Key": RAPIDAPI_KEY, "X-RapidAPI-Host": FOOTBALL_DATA_HOST}

def _hp():  # headers prediction
    return {"X-RapidAPI-Key": RAPIDAPI_KEY, "X-RapidAPI-Host": PREDICTION_HOST}

def _hps():  # headers pandascore (Bearer token)
    return {"Authorization": f"Bearer {PANDASCORE_KEY}"}


async def _get(url: str, headers: dict, params: dict = None):
    try:
        async with aiohttp.ClientSession() as s:
            async with s.get(url, headers=headers, params=params,
                             timeout=aiohttp.ClientTimeout(total=12)) as r:
                body = await r.text()
                print(f"[API] {r.status} {url.split('/')[-1]} | {body[:200]}")
                if r.status == 200:
                    import json
                    return json.loads(body)
    except Exception as e:
        print(f"[API ERROR] {e}")
    return None

def _list(data, key="response") -> list:
    if not data:
        return []
    v = data.get(key, [])
    return v if isinstance(v, list) else []


# ════════════════════════════════════════════════════════════════════════════
# API 1 — FREE FOOTBALL DATA
# ════════════════════════════════════════════════════════════════════════════

async def get_fixtures_today() -> list:
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    print(f"[API CALL] get_fixtures_today date={today} key={RAPIDAPI_KEY[:10]}...")
    # Coba beberapa endpoint name yang mungkin benar
    for endpoint in ["football-get-all-fixtures-by-date", "fixtures", "getFixturesByDate"]:
        data = await _get(f"{FOOTBALL_DATA_BASE}/{endpoint}", _hd(), {"date": today})
        if data is not None:
            print(f"[API RESULT] fixtures today via /{endpoint}: {str(data)[:200]}")
            return _list(data)
    print(f"[API RESULT] get_fixtures_today all endpoints failed")
    return []

async def get_fixtures_tomorrow() -> list:
    tmrw = (datetime.now(timezone.utc) + timedelta(days=1)).strftime("%Y-%m-%d")
    for endpoint in ["football-get-all-fixtures-by-date", "fixtures", "getFixturesByDate"]:
        data = await _get(f"{FOOTBALL_DATA_BASE}/{endpoint}", _hd(), {"date": tmrw})
        if data is not None:
            return _list(data)
    return []

async def get_live_fixtures() -> list:
    print(f"[API CALL] get_live_fixtures key={RAPIDAPI_KEY[:10]}...")
    for endpoint in ["football-get-all-live-fixtures", "livescores", "getLiveFixtures"]:
        data = await _get(f"{FOOTBALL_DATA_BASE}/{endpoint}", _hd())
        if data is not None:
            print(f"[API RESULT] live fixtures via /{endpoint}: {str(data)[:200]}")
            return _list(data)
    print(f"[API RESULT] get_live_fixtures all endpoints failed")
    return []

async def get_fixture_detail(fixture_id: int) -> dict | None:
    data = await _get(f"{FOOTBALL_DATA_BASE}/football-get-fixture-by-id",
                      _hd(), {"fixture_id": fixture_id})
    resp = _list(data)
    return resp[0] if resp else None

async def get_fixture_odds(fixture_id: int) -> list:
    data = await _get(f"{FOOTBALL_DATA_BASE}/football-get-fixture-odds",
                      _hd(), {"fixture_id": fixture_id})
    return _list(data)


# ════════════════════════════════════════════════════════════════════════════
# API 2 — FOOTBALL PREDICTION (boggio)
# ════════════════════════════════════════════════════════════════════════════
# Markets gratis: classic | btts | over_25 | over_35
# Federasi: UEFA | AFC | CONMEBOL | CAF | CONCACAF | OFC

async def get_predictions(date: str = None, market: str = "classic",
                          federation: str = None) -> list:
    params = {"market": market}
    if date:       params["iso_date"]   = date
    if federation: params["federation"] = federation
    data = await _get(f"{PREDICTION_BASE}/api/v2/predictions", _hp(), params)
    return _list(data, "data")

async def get_prediction_detail(match_id: int) -> dict | None:
    data = await _get(f"{PREDICTION_BASE}/api/v2/predictions/{match_id}", _hp())
    resp = _list(data, "data")
    return resp[0] if resp else None

async def get_predictions_merged(date: str = None) -> list:
    """
    Ambil prediksi. Free plan hanya support market: classic
    """
    if not date:
        date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    print(f"[API CALL] get_predictions_merged date={date} key={RAPIDAPI_KEY[:10]}...")
    # Free plan hanya classic — tidak request market lain agar tidak waste quota
    results = await get_predictions(date=date, market="classic")
    print(f"[API RESULT] predictions classic: {len(results)} matches")

    merged = []
    for p in results:
        mid = p.get("id")
        if not mid:
            continue

        # Log sample untuk debug
        if len(merged) == 0:
            print(f"[API PRED SAMPLE] keys={list(p.keys())} | {str(p)[:300]}")

        # Ambil prediction langsung dari root object (bukan prediction_per_market)
        pred_data = {}
        # Format 1: ada key "prediction"
        if "prediction" in p:
            pred_data = {
                "prediction": p.get("prediction"),
                "probabilities": p.get("probabilities", {}),
                "odds":          p.get("odds", {}),
            }
        # Format 2: ada key "prediction_per_market"
        elif "prediction_per_market" in p:
            ppm = p.get("prediction_per_market", {})
            pred_data = ppm.get("classic", {})

        merged.append({
            "id":               mid,
            "home_team":        p.get("home_team", "?"),
            "away_team":        p.get("away_team", "?"),
            "competition_name": p.get("competition_name", ""),
            "federation":       p.get("federation", ""),
            "start_date":       p.get("start_date", ""),
            "predictions":      {"classic": pred_data},
        })

    return merged


# ════════════════════════════════════════════════════════════════════════════
# HELPERS FORMAT
# ════════════════════════════════════════════════════════════════════════════

def build_prediction_text(pred: dict) -> str:
    """Teks prediksi lengkap untuk ditampilkan di Telegram."""
    home   = pred.get("home_team", "Home")
    away   = pred.get("away_team", "Away")
    league = pred.get("competition_name", "")
    fed    = pred.get("federation", "")
    start  = pred.get("start_date", "")
    preds  = pred.get("predictions", {})

    # Format waktu WIB
    try:
        dt      = datetime.fromisoformat(start.replace("Z", "+00:00"))
        time_str = dt.astimezone(WIB).strftime("%d %b %Y  %H:%M WIB")
    except Exception:
        time_str = start or "?"

    lines = [
        f"🏆 <b>{league}</b>  <i>({fed})</i>",
        f"⚽ <b>{home}</b> vs <b>{away}</b>",
        f"🕐 {time_str}",
        "━━━━━━━━━━━━━━━━━━━━━━",
    ]

    # 1X2
    c = preds.get("classic", {})
    if c:
        prob = c.get("probabilities", {}); odds = c.get("odds", {})
        pick = c.get("prediction", "?")
        home_p = prob.get("1", prob.get("home", 0))
        draw_p = prob.get("X", prob.get("draw", 0))
        away_p = prob.get("2", prob.get("away", 0))
        home_o = odds.get("1", odds.get("home", "-"))
        draw_o = odds.get("X", odds.get("draw", "-"))
        away_o = odds.get("2", odds.get("away", "-"))
        pick_label = {"1": f"Home Win 🏠 ({home[:12]})", "X": "Draw 🤝", "2": f"Away Win ✈️ ({away[:12]})"}.get(pick, pick)
        lines += [
            "📊 <b>1X2</b>",
            f"  🏠 {home[:16]}:  {_pct(home_p)}  @ <b>{home_o}</b>",
            f"  🤝 Draw:          {_pct(draw_p)}  @ <b>{draw_o}</b>",
            f"  ✈️  {away[:16]}:  {_pct(away_p)}  @ <b>{away_o}</b>",
            f"  ➡️  Prediksi: <b>{pick_label}</b>",
            "━━━━━━━━━━━━━━━━━━━━━━",
        ]

    # Over/Under 2.5
    o = preds.get("over_25", {})
    if o:
        prob = o.get("probabilities", {}); odds = o.get("odds", {})
        pick = o.get("prediction", "?")
        lines += [
            "⚽ <b>Over/Under 2.5</b>",
            f"  ⬆️  Over:   {_pct(prob.get('yes'))}  @ <b>{odds.get('yes', '-')}</b>",
            f"  ⬇️  Under:  {_pct(prob.get('no'))}   @ <b>{odds.get('no', '-')}</b>",
            f"  ➡️  Prediksi: <b>{'Over 2.5' if pick=='yes' else 'Under 2.5'}</b>",
            "━━━━━━━━━━━━━━━━━━━━━━",
        ]

    # BTTS
    b = preds.get("btts", {})
    if b:
        prob = b.get("probabilities", {}); odds = b.get("odds", {})
        pick = b.get("prediction", "?")
        lines += [
            "🎯 <b>BTTS (Kedua Tim Cetak Gol)</b>",
            f"  ✅ Yes:  {_pct(prob.get('yes'))}  @ <b>{odds.get('yes', '-')}</b>",
            f"  ❌ No:   {_pct(prob.get('no'))}   @ <b>{odds.get('no', '-')}</b>",
            f"  ➡️  Prediksi: <b>BTTS {'Yes' if pick=='yes' else 'No'}</b>",
            "━━━━━━━━━━━━━━━━━━━━━━",
        ]

    # Over/Under 3.5
    o35 = preds.get("over_35", {})
    if o35:
        prob = o35.get("probabilities", {})
        pick = o35.get("prediction", "?")
        lines += [
            "⚽ <b>Over/Under 3.5</b>",
            f"  ⬆️  Over:   {_pct(prob.get('yes'))}",
            f"  ⬇️  Under:  {_pct(prob.get('no'))}",
            f"  ➡️  Prediksi: <b>{'Over 3.5' if pick=='yes' else 'Under 3.5'}</b>",
        ]

    return "\n".join(lines)


def build_odds_text(odds_response: list, home: str = "", away: str = "") -> str:
    """Format odds dari Free Football Data API."""
    if not odds_response:
        return "<i>(Odds belum tersedia untuk pertandingan ini)</i>"

    lines = ["📊 <b>ODDS BOOKMAKER</b>\n━━━━━━━━━━━━━━━━━━━━━━"]
    for bm in odds_response[:4]:
        bm_name = bm.get("bookmaker", {}).get("name", "Bookmaker")
        lines.append(f"\n🏦 <b>{bm_name}</b>")
        for bet in bm.get("bets", []):
            bet_name = bet.get("name", "")
            vals     = "  |  ".join(
                f"{v.get('value','?')}: <b>{v.get('odd','?')}</b>"
                for v in bet.get("values", [])[:3]
            )
            lines.append(f"  <i>{bet_name}</i>  →  {vals}")

    return "\n".join(lines)


# ════════════════════════════════════════════════════════════════════════════
# API 4 — THE ODDS API (odds real dari Bet365, SBOBET, dll)
# ════════════════════════════════════════════════════════════════════════════
# 1 request = 1 credit. Hemat credit: gunakan markets spesifik, bukan semua.
# Pasar yang didukung: h2h (1X2), totals (Over/Under), btts

async def get_odds_by_sport(sport_key: str) -> list:
    """
    Ambil odds upcoming matches untuk 1 sport key.
    Return list of match dengan odds dari semua bookmaker.
    """
    params = {
        "apiKey":      ODDS_API_KEY,
        "regions":     "uk,eu",          # Bet365(uk), SBOBET(asia), dll
        "markets":     "h2h,totals",     # 1X2 + Over/Under (btts tidak didukung endpoint ini)
        "oddsFormat":  "decimal",
        "dateFormat":  "iso",
    }
    data = await _get(f"{ODDS_API_BASE}/sports/{sport_key}/odds", {}, params)
    return data if isinstance(data, list) else []


async def get_odds_live(sport_key: str) -> list:
    """Odds live/in-play untuk 1 sport key."""
    params = {
        "apiKey":     ODDS_API_KEY,
        "regions":    "uk,eu",
        "markets":    "h2h,totals",
        "oddsFormat": "decimal",
    }
    data = await _get(f"{ODDS_API_BASE}/sports/{sport_key}/odds-live", {}, params)
    return data if isinstance(data, list) else []


async def get_odds_multi_league(limit: int = 5) -> list:
    """
    Ambil odds dari beberapa liga sekaligus (paralel).
    Hemat credit: ambil max `limit` liga.
    """
    keys  = ODDS_SPORT_KEYS[:limit]
    tasks = [get_odds_by_sport(k) for k in keys]
    results = await asyncio.gather(*tasks)
    combined = []
    for r in results:
        combined.extend(r)
    return combined


def parse_best_odds(match_odds: dict) -> dict:
    """
    Dari 1 match odds (The Odds API format), ambil odds terbaik
    per outcome dari semua bookmaker.
    Return: { "h2h": {team: {odd, bookmaker}}, "totals": {...}, "btts": {...} }
    """
    best = {"h2h": {}, "totals": {}, "btts": {}}

    for bm in match_odds.get("bookmakers", []):
        bm_name = bm.get("key", bm.get("title", "?"))
        for market in bm.get("markets", []):
            mkey = market.get("key", "")
            if mkey not in best:
                continue
            for outcome in market.get("outcomes", []):
                name = outcome.get("name", "?")
                odd  = outcome.get("price", 0)
                pt   = outcome.get("point")
                # Untuk totals, gabungkan nama + point (e.g. "Over 2.5")
                if mkey == "totals" and pt is not None:
                    name = f"{name} {pt}"
                if name not in best[mkey] or odd > best[mkey][name]["odd"]:
                    best[mkey][name] = {"odd": odd, "bm": bm_name}

    return best


def build_theodds_text(match: dict) -> str:
    """Format teks odds dari The Odds API untuk Telegram."""
    home       = match.get("home_team", "Home")
    away       = match.get("away_team", "Away")
    sport      = match.get("sport_title", "")
    commence   = match.get("commence_time", "")

    try:
        dt       = datetime.fromisoformat(commence.replace("Z", "+00:00"))
        time_str = dt.astimezone(WIB).strftime("%d %b %Y  %H:%M WIB")
    except Exception:
        time_str = commence

    best = parse_best_odds(match)
    lines = [
        f"🏆 <b>{sport}</b>",
        f"⚽ <b>{home}</b> vs <b>{away}</b>",
        f"🕐 {time_str}",
        "━━━━━━━━━━━━━━━━━━━━━━",
    ]

    # 1X2
    h2h = best.get("h2h", {})
    if h2h:
        lines.append("📊 <b>1X2 — Odds Terbaik</b>")
        for name, info in h2h.items():
            icon = "🏠" if name == home else ("✈️ " if name == away else "🤝")
            lines.append(f"  {icon} {name[:16]}: <b>{info['odd']}</b>  <i>{info['bm']}</i>")
        lines.append("━━━━━━━━━━━━━━━━━━━━━━")

    # Over/Under
    totals = best.get("totals", {})
    if totals:
        lines.append("⚽ <b>Over / Under</b>")
        for name, info in list(totals.items())[:6]:
            icon = "⬆️ " if "Over" in name else "⬇️ "
            lines.append(f"  {icon} {name}: <b>{info['odd']}</b>  <i>{info['bm']}</i>")
        lines.append("━━━━━━━━━━━━━━━━━━━━━━")

    # BTTS
    btts = best.get("btts", {})
    if btts:
        lines.append("🎯 <b>BTTS</b>")
        for name, info in btts.items():
            icon = "✅" if name.lower() == "yes" else "❌"
            lines.append(f"  {icon} {name}: <b>{info['odd']}</b>  <i>{info['bm']}</i>")

    return "\n".join(lines)


# ════════════════════════════════════════════════════════════════════════════
# API 3 — PANDASCORE (Esports langsung dari pandascore.co)
# ════════════════════════════════════════════════════════════════════════════

async def get_esports_running() -> list:
    """Match esports yang sedang live/running."""
    data = await _get(f"{PANDASCORE_BASE}/matches/running", _hps(),
                      {"per_page": 20, "page": 1})
    return data if isinstance(data, list) else []

async def get_esports_upcoming(game_slug: str = None) -> list:
    """Match esports upcoming. game_slug: mobile-legends | pubg | valorant | dll"""
    params = {"per_page": 30, "page": 1, "sort": "begin_at"}
    if game_slug:
        params["filter[videogame_slug]"] = game_slug
    data = await _get(f"{PANDASCORE_BASE}/matches/upcoming", _hps(), params)
    return data if isinstance(data, list) else []

async def get_esports_all(game_slug: str = None) -> list:
    """Gabungan running + upcoming esports."""
    running, upcoming = await asyncio.gather(
        get_esports_running(),
        get_esports_upcoming(game_slug),
    )
    seen, result = set(), []
    for m in (running + upcoming):
        mid = m.get("id")
        if mid and mid not in seen:
            seen.add(mid)
            result.append(m)
    return result

async def get_esports_match_detail(match_id: int) -> dict | None:
    """Detail 1 match esports."""
    data = await _get(f"{PANDASCORE_BASE}/matches/{match_id}", _hps())
    return data if isinstance(data, dict) else None

async def get_esports_odds(match_id: int) -> list:
    """Odds untuk 1 match esports (jika tersedia)."""
    data = await _get(f"{PANDASCORE_BASE}/matches/{match_id}/odds", _hps())
    return data if isinstance(data, list) else []

def build_esports_text(detail: dict, odds: list) -> str:
    """Teks detail match esports untuk Telegram."""
    game   = detail.get("videogame", {}).get("name", "Esports")
    league = detail.get("league", {}).get("name", "")
    serie  = detail.get("serie", {}).get("full_name", "")
    opps   = detail.get("opponents", [])
    t1     = opps[0].get("opponent", {}).get("name", "TBD") if opps else "TBD"
    t2     = opps[1].get("opponent", {}).get("name", "TBD") if len(opps) > 1 else "TBD"
    status = detail.get("status", "not_started")
    begin  = detail.get("begin_at", "")

    # Waktu WIB
    try:
        dt       = datetime.fromisoformat(begin.replace("Z", "+00:00"))
        time_str = dt.astimezone(WIB).strftime("%d %b %Y  %H:%M WIB")
    except Exception:
        time_str = begin or "?"

    # Skor live
    score_line = ""
    if status == "running":
        results = detail.get("results", [])
        s1 = results[0].get("score", 0) if results else 0
        s2 = results[1].get("score", 0) if len(results) > 1 else 0
        score_line = f"\n🔴 <b>LIVE:  {s1} – {s2}</b>"

    lines = [
        f"🎮 <b>{game}</b>  —  {league} {serie}".strip(),
        f"<b>{t1}</b> vs <b>{t2}</b>",
        f"🕐 {time_str}{score_line}",
        "━━━━━━━━━━━━━━━━━━━━━━",
    ]

    # Odds
    if odds:
        lines.append("📊 <b>ODDS</b>")
        for o in odds[:3]:
            market = o.get("market_name", "")
            lines.append(f"  <i>{market}</i>")
            for outcome in o.get("outcomes", [])[:2]:
                lines.append(f"    • {outcome.get('name','?')}: <b>{outcome.get('odd','?')}</b>")
    else:
        lines.append("<i>(Odds esports belum tersedia)</i>")

    return "\n".join(lines)


def calc_parlay_odds(odds_list: list) -> float:
    result = 1.0
    for o in odds_list:
        try:
            result *= float(o)
        except Exception:
            pass
    return round(result, 2)


def _pct(val) -> str:
    if val is None: return "—"
    try:    return f"{float(val)*100:.0f}%"
    except: return str(val)

def _label_classic(p: str) -> str:
    return {"home": "Home Win 🏠", "draw": "Draw 🤝", "away": "Away Win ✈️"}.get(p, p)