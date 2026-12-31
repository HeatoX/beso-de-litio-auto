"""Orquestador Cloud 100% Autónomo ($0) — BESO DE LITIO (@BesoDeLitioOficial).

Indie Pop-Punk / Garage Pop-Rock Venezolano (148 BPM, A Major, estilo The Strokes / Caramelos de Cianuro).
- `--mode cancion`: Elige una canción inédita de BESO_DE_LITIO_SONGS (o compone con Gemini),
  produce el audio maestro con YuE 2, genera Videoclip 16:9 + Miniatura Alto CTR, sube a YouTube,
  guarda audio exacto en caché cloud y empaqueta FLAC 16-bit + portada 3000x3000 para RouteNote.
- `--mode short`: Verifica EN VIVO qué canciones completas están 100% PÚBLICAS en @BesoDeLitioOficial,
  descarga su audio exacto de la nube y publica un Short promocional 9:16 con enlace directo a la canción.
"""

from __future__ import annotations

import argparse
import datetime
import json
import logging
import os
import random
import re
import subprocess
import sys
import time
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger("BesoDeLitio.CloudRunner")

STATE_FILE = ROOT / "brain" / "beso_rotation_state.json"
TOKEN_FILE = ROOT / "brain" / "youtube_token.json"


def _load_state() -> Dict[str, Any]:
    if STATE_FILE.is_file():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"used_songs": [], "promo_counts": {}, "published_song_urls": {}, "history": []}


def _save_state(state: Dict[str, Any]) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    state["history"] = state.get("history", [])[-300:]
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def _slugify(title: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "_", unicodedata.normalize("NFKD", title or "track").encode("ascii", "ignore").decode("ascii")).strip("_")[:48] or "Beso_Track"


def _is_song_published(title: str, existing: List[str]) -> bool:
    def _norm(s: str) -> str:
        s = unicodedata.normalize("NFKD", (s or "").lower()).encode("ascii", "ignore").decode("ascii")
        s = re.sub(r"\b(beso\s+de\s+litio|video\s+oficial|videoclip\s+oficial|shorts?|rock|indie)\b", "", s)
        return re.sub(r"[^a-z0-9]+", " ", s).strip()
    tn = _norm(title)
    if not tn:
        return False
    for ex in existing:
        en = _norm(ex)
        if en and (tn == en or (len(tn) >= 5 and (tn in en or en in tn))):
            return True
    return False


def _fetch_live_public_long_songs() -> Dict[str, str]:
    if not TOKEN_FILE.is_file() or TOKEN_FILE.stat().st_size < 20:
        return {}
    try:
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import Request
        from googleapiclient.discovery import build

        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE))
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
            TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
        yt = build("youtube", "v3", credentials=creds)
        ch = yt.channels().list(part="contentDetails", mine=True).execute()
        pl = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        items = yt.playlistItems().list(part="contentDetails", playlistId=pl, maxResults=50).execute().get("items", [])
        vids = [it["contentDetails"]["videoId"] for it in items]
        if not vids:
            return {}
        vdata = yt.videos().list(part="snippet,contentDetails,status", id=",".join(vids)).execute().get("items", [])
        live_map: Dict[str, str] = {}
        for v in vdata:
            if (v.get("status") or {}).get("privacyStatus") != "public":
                continue
            m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", (v.get("contentDetails") or {}).get("duration", ""))
            secs = (int(m.group(1) or 0) * 3600 + int(m.group(2) or 0) * 60 + int(m.group(3) or 0)) if m else 0
            if secs >= 90:
                t = (v.get("snippet") or {}).get("title", "").strip()
                if t:
                    live_map[t] = f"https://youtu.be/{v['id']}"
        logger.info("📺 [YouTube Live] Canciones completas PÚBLICAS en @BesoDeLitioOficial: %d", len(live_map))
        return live_map
    except Exception as exc:
        logger.warning("YouTube live check skipped: %s", exc)
        return {}


def _pick_fresh_song(state: Dict[str, Any], forced_title: str = "") -> Dict[str, Any]:
    from brain.beso_de_litio_catalog import BESO_DE_LITIO_SONGS, BESO_DE_LITIO_PROFILE
    if forced_title:
        for s in BESO_DE_LITIO_SONGS:
            if s["title"].lower().strip() == forced_title.lower().strip():
                return {**BESO_DE_LITIO_PROFILE, **s}
    existing = list(state.get("used_songs", [])) + list(state.get("published_youtube_titles", []))
    unused = [s for s in BESO_DE_LITIO_SONGS if not _is_song_published(s["title"], existing)]
    if unused:
        # Priorizar primero el lote nuevo de rock diverso (fresh_rock=True) para salir del ciclo de discoteca
        fresh_pool = [s for s in unused if s.get("fresh_rock")]
        return {**BESO_DE_LITIO_PROFILE, **random.choice(fresh_pool or unused)}
    try:
        from brain.beso_de_litio_ai_composer import generate_beso_de_litio_song_with_gemini
        ns = generate_beso_de_litio_song_with_gemini()
        if isinstance(ns, dict) and ns.get("title") and ns.get("lyrics"):
            return {**BESO_DE_LITIO_PROFILE, **ns}
    except Exception as exc:
        logger.warning("Gemini composer fallback: %s", exc)
    return {**BESO_DE_LITIO_PROFILE, **random.choice(BESO_DE_LITIO_SONGS)}


def _pick_published_song_for_promo(state: Dict[str, Any], forced_title: str = "") -> Optional[Dict[str, Any]]:
    from brain.beso_de_litio_catalog import BESO_DE_LITIO_SONGS, BESO_DE_LITIO_PROFILE
    if forced_title:
        for s in BESO_DE_LITIO_SONGS:
            if s["title"].lower().strip() == forced_title.lower().strip():
                return {**BESO_DE_LITIO_PROFILE, **s}
    live_public = _fetch_live_public_long_songs()
    if live_public:
        url_map = state.setdefault("published_song_urls", {})
        published = []
        for s in BESO_DE_LITIO_SONGS:
            for yt_t, yt_u in live_public.items():
                if _is_song_published(s["title"], [yt_t]):
                    url_map[s["title"]] = yt_u
                    published.append(s)
                    break
        if published:
            pc = state.get("promo_counts") or {}
            min_c = min(int(pc.get(s["title"], 0)) for s in published)
            chosen = random.choice([s for s in published if int(pc.get(s["title"], 0)) == min_c])
            return {**BESO_DE_LITIO_PROFILE, **chosen}
    return None


def _cache_song_audio_cloud(slug: str, wav_path: Path) -> None:
    try:
        tok = os.getenv("GITHUB_TOKEN", "").strip()
        repo = os.getenv("GITHUB_REPOSITORY", "").strip() or "HeatoX/beso-de-litio-auto"
        if not tok or not wav_path.is_file():
            return
        mp3_tmp = wav_path.parent / f"song_{slug}.mp3"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav_path), "-vn", "-acodec", "libmp3lame", "-b:a", "192k", str(mp3_tmp)], check=True, timeout=120)
        hdrs = {"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"}
        r = requests.get(f"https://api.github.com/repos/{repo}/releases/tags/beso-songs-audio", headers=hdrs, timeout=25)
        rel = r.json() if r.status_code == 200 else requests.post(
            f"https://api.github.com/repos/{repo}/releases", headers=hdrs,
            json={"tag_name": "beso-songs-audio", "name": "Beso de Litio Songs Audio Cache", "draft": False, "prerelease": False}, timeout=25
        ).json()
        up_base = rel["upload_url"].split("{")[0]
        with open(mp3_tmp, "rb") as fh:
            requests.post(f"{up_base}?name={mp3_tmp.name}", headers={**hdrs, "Content-Type": "audio/mpeg"}, data=fh, timeout=180)
    except Exception as exc:
        logger.warning("Audio cache skipped: %s", exc)


def _restore_cached_song_audio(slug: str, out_wav: Path) -> bool:
    try:
        repo = os.getenv("GITHUB_REPOSITORY", "").strip() or "HeatoX/beso-de-litio-auto"
        r = requests.get(f"https://github.com/{repo}/releases/download/beso-songs-audio/song_{slug}.mp3", timeout=45)
        if r.status_code != 200 or len(r.content) < 50_000:
            return False
        out_wav.parent.mkdir(parents=True, exist_ok=True)
        mp3_tmp = out_wav.parent / f"song_{slug}.mp3"
        mp3_tmp.write_bytes(r.content)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3_tmp), "-acodec", "pcm_s16le", "-ar", "44100", "-ac", "2", str(out_wav)], check=True, timeout=120)
        return out_wav.is_file() and out_wav.stat().st_size > 200_000
    except Exception:
        return False


def _produce_audio_master(song: Dict[str, Any], out_wav: Path, slug: str, allow_cloud_cache: bool = False) -> Path:
    if out_wav.is_file() and out_wav.stat().st_size > 200_000:
        return out_wav
    if allow_cloud_cache:
        if _restore_cached_song_audio(slug, out_wav):
            (out_wav.parent / "5_LETRA_COMPLETA.txt").write_text(f"BESO DE LITIO — {song['title'].upper()}\n\n{song.get('lyrics', '')}", encoding="utf-8")
            return out_wav
        raise RuntimeError(f"❌ BLOQUEO ANTI-CAMBIO-DE-RITMO: Short de '{song['title']}' sin audio exacto en beso-songs-audio.")
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    from modulo_3_musica_y_ritmo_n8n.rhythm_and_sound_engine import RhythmAndSoundEngine

    eng = RhythmAndSoundEngine(song_number=random.randint(100, 999), is_malecon=False)
    raw_lyrics = song.get("lyrics", "")
    lyrics_data = {
        "title": song["title"],
        "theme": song.get("theme", ""),
        "lyrics": raw_lyrics,
        "lyrics_english": raw_lyrics,
        "band_name": "Beso de Litio",
        "bpm": song.get("bpm", 148),
        "key": song.get("key", "A Major"),
        "style_prompt": song.get("style_prompt", ""),
        "is_acoustic_latin": False,
        "is_beso_de_litio": True,
    }
    res = eng.produce_soundtrack_from_lyrics(lyrics_data, str(out_wav))
    res_p = Path(res[0] if isinstance(res, tuple) else (res or out_wav))
    if not res_p.is_file() or res_p.stat().st_size < 100_000:
        raise RuntimeError(f"Audio maestro Beso de Litio falló: {res_p}")
    # Limitar duración máxima a 2:55 (175s) con fade-out de estudio para evitar outros instrumentales de 5 min
    try:
        dur_s = float(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(res_p)],
            timeout=15,
        ).decode().strip() or 0)
        if dur_s > 182.0:
            trimmed = res_p.with_suffix(".trim.wav")
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-i", str(res_p), "-t", "175",
                 "-af", "afade=t=out:st=169:d=6", "-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le", str(trimmed)],
                check=True, timeout=60,
            )
            trimmed.replace(res_p)
            logger.info("✂️ Audio Beso de Litio ajustado de %.1fs a 175.0s (2:55) con fade-out limpio.", dur_s)
    except Exception as _te:
        logger.warning("Trim check skipped: %s", _te)
    try:
        sung = eng._format_lyrics_for_yue(raw_lyrics)
    except Exception:
        sung = raw_lyrics
    (out_wav.parent / "5_LETRA_COMPLETA.txt").write_text(f"BESO DE LITIO — {song['title'].upper()}\n\n{sung}", encoding="utf-8")
    (out_wav.parent / "metadata_release.json").write_text(
        json.dumps({"band_name": "Beso de Litio", "title": song["title"], "theme": song.get("theme", ""), "bpm": song.get("bpm", 148), "key": "A Major", "lyrics": sung}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return res_p


def _upload_to_youtube(video_path: Path, title: str, description: str, tags: List[str], thumb: Optional[Path] = None, privacy: str = "public", is_short: bool = False) -> str:
    if not TOKEN_FILE.is_file() or TOKEN_FILE.stat().st_size < 20:
        return ""
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE))
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
    yt = build("youtube", "v3", credentials=creds)
    body = {
        "snippet": {"title": title[:98], "description": description[:4900], "tags": tags[:25], "categoryId": "10", "defaultLanguage": "es", "defaultAudioLanguage": "es"},
        "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False, "embeddable": True},
    }
    media = MediaFileUpload(str(video_path), mimetype="video/mp4", chunksize=4 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    vid = resp["id"]
    url = f"https://youtube.com/shorts/{vid}" if is_short else f"https://youtu.be/{vid}"
    if thumb and thumb.is_file():
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumb), mimetype="image/jpeg")).execute()
        except Exception:
            pass
    return url


def _stamp_beso_short_badge(video_path: Path, song_title: str) -> Path:
    """Estampa badge rock neón carmesí ('BESO DE LITIO • NUEVO SINGLE' + título + CTA) en Shorts 9:16."""
    try:
        from PIL import Image, ImageDraw, ImageFont
        w, h = 1080, 1920
        badge_png = video_path.parent / "_beso_short_badge.png"
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        f_sub = f_main = f_cta = None
        for fp in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"):
            if Path(fp).is_file():
                f_sub = ImageFont.truetype(fp, 24)
                f_main = ImageFont.truetype(fp, 38)
                f_cta = ImageFont.truetype(fp, 26)
                break
        f_sub = f_sub or ImageFont.load_default()
        f_main = f_main or ImageFont.load_default()
        f_cta = f_cta or ImageFont.load_default()

        # Top-safe neon crimson rock badge (clear of Shorts notch/header)
        bx, by, bw, bh = 54, 145, 720, 112
        d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=18, fill=(10, 8, 12, 192), outline=(230, 36, 59, 235), width=3)
        d.rectangle([bx + 18, by + 18, bx + 26, by + bh - 18], fill=(230, 36, 59, 255))
        d.text((bx + 42, by + 16), "BESO DE LITIO   •   NUEVO SINGLE", font=f_sub, fill=(255, 77, 109, 255))
        d.text((bx + 42, by + 52), song_title.upper()[:24], font=f_main, fill=(255, 255, 255, 252))

        # Bottom-safe crimson pill CTA pointing to full song link
        cta_txt = "CANCION COMPLETA EN LA DESCRIPCION"
        cw = d.textbbox((0, 0), cta_txt, font=f_cta)[2]
        cx = (w - cw) // 2
        cy = 1585
        d.rounded_rectangle([cx - 28, cy - 12, cx + cw + 28, cy + 44], radius=24, fill=(230, 36, 59, 215), outline=(255, 255, 255, 180), width=2)
        d.text((cx, cy), cta_txt, font=f_cta, fill=(255, 255, 255, 255))
        im.save(badge_png)

        stamped = video_path.with_suffix(".badged.mp4")
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-i", str(video_path), "-i", str(badge_png),
                "-filter_complex", "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920[base];[base][1:v]overlay=0:0:eof_action=repeat,format=yuv420p[vout]",
                "-map", "[vout]", "-map", "0:a?",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-c:a", "copy", "-movflags", "+faststart",
                str(stamped),
            ],
            check=True, timeout=240,
        )
        badge_png.unlink(missing_ok=True)
        if stamped.is_file() and stamped.stat().st_size > 200_000:
            stamped.replace(video_path)
            logger.info("🔥 Badge rock neón carmesí estampado en Short de '%s'.", song_title)
    except Exception as exc:
        logger.warning("Badge Short omitido: %s", exc)
    return video_path


def _notify_telegram(title: str, yt_url: str, mode: str) -> None:
    tok, cid = os.getenv("TELEGRAM_BOT_TOKEN", "").strip(), os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not tok or not cid:
        return
    tag = "⚡🎸 BESO DE LITIO — VIDEOCLIP OFICIAL" if mode == "cancion" else "⚡🔥 BESO DE LITIO — SHORT PROMOCIONAL"
    msg = f"{tag}\n\n🎵 {title}\n" + (f"🚀 YouTube: {yt_url}" if yt_url else "")
    try:
        requests.post(f"https://api.telegram.org/bot{tok}/sendMessage", json={"chat_id": cid, "text": msg}, timeout=25)
    except Exception:
        pass


def main() -> None:
    parser = argparse.ArgumentParser(description="Beso de Litio — Autonomous $0 Rock/Indie Studio")
    parser.add_argument("--mode", choices=["cancion", "short"], default="cancion")
    parser.add_argument("--title", type=str, default="")
    parser.add_argument("--upload-youtube", action="store_true")
    parser.add_argument("--privacy", type=str, default=os.getenv("YOUTUBE_PRIVACY", "public"))
    args = parser.parse_args()

    t0 = time.time()
    state = _load_state()
    from engine.music_video_director import MusicVideoDirector
    from engine.beso_video_pro import produce_beso_long_video, produce_beso_promo_short, generate_beso_thumbnail

    # Si piden Short pero todavía no hay ninguna canción pública en el canal, producir primero 1 canción completa!
    mode = args.mode
    if mode == "short":
        song = _pick_published_song_for_promo(state, forced_title=args.title)
        if song is None:
            logger.info("Sin canciones públicas aún en el canal -> cambiando automáticamente a --mode cancion para estrenar!")
            mode = "cancion"
            song = _pick_fresh_song(state, forced_title=args.title)
    else:
        song = _pick_fresh_song(state, forced_title=args.title)

    title = song["title"]
    theme = song.get("theme", "Indie Pop-Punk / Garage Rock nocturno de Beso de Litio")
    lyrics = song.get("lyrics", "")
    slug = _slugify(title)
    release_dir = ROOT / "output" / f"BESO_{slug}"
    release_dir.mkdir(parents=True, exist_ok=True)
    audio_wav = _produce_audio_master(song, release_dir / "4_AUDIO_MASTER_ESTUDIO.wav", slug=slug, allow_cloud_cache=(mode == "short"))

    tags = ["Beso de Litio", "Rock Venezolano", "Indie Rock", "Pop Punk", "Garage Rock", "Caramelos de Cianuro", "The Strokes", "Rock en Español", "Musica Nueva", title]
    mvd = MusicVideoDirector()

    if mode == "cancion":
        vid_res = mvd.produce_from_folder(str(release_dir), mode="16:9") or {}
        video_file = Path(vid_res.get("video_16_9") or (release_dir / "video_youtube_16_9.mp4"))
        if not video_file.is_file() or video_file.stat().st_size < 500_000:
            video_file = produce_beso_long_video(release_dir, audio_wav, title, theme, lyrics)["video_16_9"]
        thumb_file = release_dir / "3_MINIATURA_YOUTUBE_ALTO_CTR.jpg"
        if not thumb_file.is_file():
            bg = release_dir / "_thumb_bg.jpg"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "12", "-i", str(video_file), "-vframes", "1", "-q:v", "2", str(bg)], timeout=20)
            if bg.is_file():
                thumb_file = generate_beso_thumbnail(bg, title, thumb_file)
        yt_title = f"Beso de Litio — {title} (Video Oficial) ⚡🎸"
        yt_desc = (
            f"⚡🎸 '{title}' — Nuevo lanzamiento oficial de BESO DE LITIO.\n{theme}\n\n"
            f"🔔 Suscríbete a @BesoDeLitioOficial para nuevo Indie Rock / Pop-Punk cada semana.\n\n"
            f"🎸 Guitarras, vinilos y audífonos de estudio (eBay):\n"
            f"👉 https://www.ebay.com/sch/i.html?_nkw=electric+guitar+studio+headphones&mkcid=1&mkrid=711-53200-19255-0&siteid=0&campid=5338932253&customid=beso-de-litio&toolid=10001&mkevt=1\n\n"
            f"📝 LETRA:\n{lyrics[:2200]}\n\n"
            f"Aviso: Al hacer clic en enlaces de eBay en esta descripción y realizar una compra, este canal puede recibir una comisión mediante eBay Partner Network (sin costo adicional para ti).\n\n"
            f"#BesoDeLitio #RockEnEspanol #IndieRock #PopPunk #GarageRock #RockVenezolano"
        )
        yt_url = _upload_to_youtube(video_file, yt_title, yt_desc, tags, thumb_file if thumb_file.is_file() else None, privacy=args.privacy, is_short=False) if args.upload_youtube else ""
        _notify_telegram(yt_title, yt_url, "cancion")
        _cache_song_audio_cloud(slug, audio_wav)
        try:
            from music_release_packager import publish_music_release_pack
            publish_music_release_pack(
                root_dir=ROOT, source_media=audio_wav, title=title, artist="Beso de Litio",
                genre="Rock", secondary_genre="Indie / Pop-Punk", language="Spanish", instrumental=False,
                bpm=148, musical_key="A Major", cover_source=thumb_file if thumb_file.is_file() else None,
                fallback_logo=ROOT / "assets" / "beso_cover.jpg", github_repo="HeatoX/beso-de-litio-auto", max_duration_sec=0,
            )
        except Exception as _me:
            logger.warning("Music pack skipped: %s", _me)
        if title not in state.setdefault("used_songs", []):
            state["used_songs"].append(title)
        if yt_url:
            state.setdefault("published_song_urls", {})[title] = yt_url
    else:
        pc = state.setdefault("promo_counts", {})
        variant = int(pc.get(title, 0))
        vid_res = mvd.produce_from_folder(str(release_dir), mode="9:16") or {}
        video_file = Path(vid_res.get("video_9_16") or (release_dir / "video_shorts_9_16.mp4"))
        if not video_file.is_file() or video_file.stat().st_size < 200_000:
            video_file = produce_beso_promo_short(release_dir, audio_wav, title, theme, lyrics, variant_idx=variant)["video_9_16"]
        video_file = _stamp_beso_short_badge(video_file, title)
        full_url = (state.get("published_song_urls") or {}).get(title, "")
        link_line = f"🎸 Escucha la canción completa aquí 👉 {full_url}\n" if full_url else f"🎸 Escucha '{title}' completa en @BesoDeLitioOficial.\n"
        yt_title = f"Beso de Litio — {title} ⚡🎸 #Shorts"
        yt_desc = f"⚡ Sube el volumen con Beso de Litio.\n\n{link_line}#Shorts #BesoDeLitio #RockEnEspanol #IndieRock #PopPunk"
        yt_url = _upload_to_youtube(video_file, yt_title, yt_desc, tags + ["Shorts"], None, privacy=args.privacy, is_short=True) if args.upload_youtube else ""
        _notify_telegram(yt_title, yt_url, "short")
        pc[title] = variant + 1

    state.setdefault("history", []).append({"date": datetime.datetime.now().isoformat(timespec="seconds"), "mode": mode, "title": title, "youtube": yt_url})
    _save_state(state)
    logger.info("✨ Beso de Litio [%s] completado en %.1fs", mode.upper(), time.time() - t0)


if __name__ == "__main__":
    main()
