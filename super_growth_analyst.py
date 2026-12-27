"""Daily AI Super Growth Analyst for Beso de Litio (@BesoDeLitioOficial)."""

from __future__ import annotations

import datetime
import json
import logging
import os
from pathlib import Path
from typing import Any, Dict

import requests

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger("BesoDeLitio.Analyst")

ROOT = Path(__file__).resolve().parent
TOKEN_FILE = ROOT / "brain" / "youtube_token.json"
BRAIN_FILE = ROOT / "brain" / "growth_brain.json"
RPM_USD = 2.2  # Latin Rock / Pop-Punk RPM


def _forecast(subs: int, views: int, created_iso: str) -> Dict[str, Any]:
    today = datetime.date.today()
    try:
        created = datetime.date.fromisoformat(created_iso[:10])
    except Exception:
        created = today
    age_days = max(1, (today - created).days)
    subs_pd = max(0.35, subs / float(age_days))
    views_pd = max(25.0, views / float(age_days))
    rem = max(0, 1000 - subs)
    days = int(min(365, max(30, rem / subs_pd))) if rem > 0 else 0
    est_m = max(views_pd * 30.0 * 1.8, 12000.0 if subs < 1000 else views_pd * 30.0)
    return {
        "eta": "ACTIVO" if rem == 0 else (today + datetime.timedelta(days=days)).strftime("%b %Y"),
        "usd": f"${(est_m/1000.0)*(RPM_USD*0.7):,.0f} – ${(est_m/1000.0)*(RPM_USD*1.4):,.0f}/mes",
    }


def main() -> None:
    if not TOKEN_FILE.is_file():
        return
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build

    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE))
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
    yt = build("youtube", "v3", credentials=creds)
    ch = yt.channels().list(part="snippet,statistics,contentDetails", mine=True).execute()["items"][0]
    st = ch["statistics"]
    subs, views, vids = int(st.get("subscriberCount", 0)), int(st.get("viewCount", 0)), int(st.get("videoCount", 0))
    pl = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    items = yt.playlistItems().list(part="contentDetails", playlistId=pl, maxResults=15).execute().get("items", [])
    v_ids = [it["contentDetails"]["videoId"] for it in items]
    top_t, top_v, likes = "—", 0, 0
    if v_ids:
        for v in yt.videos().list(part="snippet,statistics", id=",".join(v_ids)).execute().get("items", []):
            vc = int(v["statistics"].get("viewCount", 0))
            likes += int(v["statistics"].get("likeCount", 0))
            if vc >= top_v:
                top_v, top_t = vc, v["snippet"]["title"]
    fc = _forecast(subs, views, ch["snippet"].get("publishedAt", datetime.date.today().isoformat()))
    BRAIN_FILE.parent.mkdir(parents=True, exist_ok=True)
    BRAIN_FILE.write_text(json.dumps({"updated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "stats": {"subs": subs, "views": views, "videos": vids, "likes": likes}, "forecast": fc}, indent=2), encoding="utf-8")
    tok, cid = os.getenv("TELEGRAM_BOT_TOKEN", "").strip(), os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if tok and cid:
        msg = (
            f"⚡🎸 REPORTE DIARIO — BESO DE LITIO\n\n"
            f"👥 Suscriptores: {subs} | 👁️ Vistas: {views} | ❤️ Likes: {likes} | 🎬 Videos: {vids}\n"
            f"🏆 Top video: {top_t[:55]} ({top_v} vistas)\n"
            f"📅 Meta monetización (1k subs): {fc['eta']}\n"
            f"💰 Proyección mensual al monetizar: {fc['usd']}"
        )
        _safe_tg_send(tok, cid, msg, markdown=False)


def _safe_tg_send(tok: str, cid: str, msg: str, markdown: bool = True) -> None:
    import time as _t
    url = f"https://api.telegram.org/bot{tok}/sendMessage"
    for att in range(1, 3):
        try:
            payload = {"chat_id": cid, "text": msg[:3900]}
            if markdown:
                payload["parse_mode"] = "Markdown"
            r = requests.post(url, json=payload, timeout=25)
            if markdown and r.status_code != 200:
                requests.post(url, json={"chat_id": cid, "text": msg[:3900].replace("*", "").replace("_", "")}, timeout=25)
            return
        except Exception as _exc:
            if att < 2:
                _t.sleep(3)
            else:
                logger.warning("Telegram aviso (no fatal): %s", str(_exc)[:100])


if __name__ == "__main__":
    main()
