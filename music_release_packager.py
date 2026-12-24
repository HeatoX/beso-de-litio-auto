"""Autonomous $0 Music Royalties Packager (FLAC 16-bit 44.1kHz for RouteNote + 3000x3000 Cover)."""

from __future__ import annotations

import datetime
import json
import logging
import os
import re
import subprocess
import zipfile
from pathlib import Path
from typing import Optional

import requests
from PIL import Image, ImageOps

logger = logging.getLogger("MusicReleasePackager")
RELEASE_TAG = "music-releases"


def _slugify(text: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "_", (text or "track").strip()).strip("_")[:48] or "track"


def publish_music_release_pack(
    root_dir: Path,
    source_media: Path,
    title: str,
    artist: str = "Beso de Litio",
    genre: str = "Rock",
    secondary_genre: str = "Indie / Pop-Punk",
    language: str = "Spanish",
    instrumental: bool = False,
    bpm: int = 148,
    musical_key: str = "A Major",
    cover_source: Optional[Path] = None,
    fallback_logo: Optional[Path] = None,
    github_repo: str = "HeatoX/beso-de-litio-auto",
    max_duration_sec: int = 0,
) -> Optional[str]:
    try:
        token = os.getenv("GITHUB_TOKEN", "").strip()
        repo = os.getenv("GITHUB_REPOSITORY", "").strip() or github_repo
        if not token or not repo:
            return None

        clean_title = re.sub(r"\[[^\]]*\]|\([^)]*oficial[^)]*\)|#[^\s]+", "", title or "", flags=re.I).strip()[:90]
        slug = _slugify(clean_title)
        date_str = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d")
        pack_dir = source_media.parent / f"_release_{slug}"
        pack_dir.mkdir(parents=True, exist_ok=True)

        flac_path = pack_dir / f"{slug}_16bit_44100Hz.flac"
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(source_media), "-vn",
             "-acodec", "flac", "-sample_fmt", "s16", "-ar", "44100", "-ac", "2", str(flac_path)],
            check=True, timeout=180,
        )

        src_cov = cover_source if (cover_source and cover_source.is_file()) else fallback_logo
        cover_path = pack_dir / "cover_3000x3000.jpg"
        img = Image.open(src_cov).convert("RGB") if (src_cov and src_cov.is_file()) else Image.new("RGB", (3000, 3000), (10, 8, 16))
        ImageOps.fit(img, (3000, 3000), method=Image.Resampling.LANCZOS).save(cover_path, format="JPEG", quality=93, optimize=True)

        meta_f = pack_dir / "metadata_routenote.json"
        meta_f.write_text(json.dumps({
            "artist": artist, "track_title": clean_title, "primary_genre": genre,
            "secondary_genre": secondary_genre, "language": language, "instrumental": instrumental,
            "explicit": False, "bpm": bpm, "key": musical_key, "copyright": f"2026 {artist}",
        }, ensure_ascii=False, indent=2), encoding="utf-8")

        zip_path = pack_dir.parent / f"RELEASE_{_slugify(artist)}_{date_str}_{slug}.zip"
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=4) as zf:
            zf.write(flac_path, flac_path.name)
            zf.write(cover_path, cover_path.name)
            zf.write(meta_f, meta_f.name)

        hdrs = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
        r = requests.get(f"https://api.github.com/repos/{repo}/releases/tags/{RELEASE_TAG}", headers=hdrs, timeout=25)
        rel = r.json() if r.status_code == 200 else requests.post(
            f"https://api.github.com/repos/{repo}/releases", headers=hdrs,
            json={"tag_name": RELEASE_TAG, "name": f"{artist} — RouteNote FLAC Packs", "draft": False, "prerelease": False}, timeout=25
        ).json()
        up_base = rel["upload_url"].split("{")[0]
        with open(zip_path, "rb") as fh:
            up = requests.post(f"{up_base}?name={zip_path.name}", headers={**hdrs, "Content-Type": "application/zip"}, data=fh, timeout=240)
        up.raise_for_status()
        zip_url = up.json()["browser_download_url"]

        tok_tg, cid_tg = os.getenv("TELEGRAM_BOT_TOKEN", "").strip(), os.getenv("TELEGRAM_CHAT_ID", "").strip()
        if tok_tg and cid_tg:
            requests.post(
                f"https://api.telegram.org/bot{tok_tg}/sendMessage",
                json={"chat_id": cid_tg, "text": f"💿🎸 PACK ROUTENOTE LISTO ({artist})\n\n🎵 {clean_title} (FLAC 16-bit + Portada 3000x3000)\n⬇️ Descargar: {zip_url}"},
                timeout=20,
            )
        return zip_url
    except Exception as exc:
        logger.warning("Music pack skipped: %s", exc)
        return None
