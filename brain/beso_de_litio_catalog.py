"""
CATÁLOGO Y PERFIL MUSICAL — BESO DE LITIO (@BesoDeLitioOficial)
Banda virtual de Indie Pop-Punk / Garage Pop-Rock Venezolano (Fórmula "Modo Avión" • 148 BPM).
Regla de Oro:
- SONIDO INMUTABLE: 144–152 BPM, guitarras eléctricas con crunch moderno picante (estilo The Strokes /
  Weezer / Caramelos de Cianuro), bajo rápido con púa, batería bailable explosiva y voz masculina joven,
  limpia, ligeramente nasal y relajada con actitud caraqueña/sifrina (cero rock de los 80, cero España).
- LETRAS CON CHISPA: Rumbas nocturnas, ironía urbana, escapes secretos, comedia ácida y seducción elegante.
"""

import os
import re
import unicodedata

BESO_DE_LITIO_PROFILE = {
    "band_name": "Beso de Litio",
    "genre": "2002 Energetic Indie Pop-Punk / Garage Pop-Rock Venezolano",
    "bpm": 148,
    "tuning": "A Major",
    "key": "A Major",
    "groove": "indie_garage_caracas",
    "groove_name": "Indie Pop-Punk / Garage Rock Caracas (Fórmula Modo Avión)",
    "feel": "snappy crunchy overdriven indie electric guitar riffing with punchy rhythmic drive and explosive bright powerchord chorus, fast bouncy picked electric bassline, tight adrenaline-pumping live rock drums",
    "style_prompt": (
        "2002 Energetic Indie Pop-Punk, Upbeat Garage Pop-Rock, Dance-Punk Revival, 148 BPM, A Major, "
        "snappy crunchy overdriven indie electric guitar riffing with punchy rhythmic drive and explosive bright powerchord chorus like The Strokes and Weezer, "
        "fast bouncy picked electric bassline and tight adrenaline-pumping live rock drums with crisp snare and energetic open hi-hats, "
        "youthful slightly nasal charismatic male indie-rock vocalist singing in Venezuelan South American Spanish with fast rhythmic snappy phrasing, playful sarcastic preppy Caracas swagger, "
        "tight punchy vocal delivery with zero slow ballad notes, zero 80s rock, zero raspy screaming, electric party nightlife spark, infectious gang-vocal hook in chorus"
    ),
    "is_acoustic_latin": False,
    "is_beso_de_litio": True,
}

from brain.beso_de_litio_songbook import BESO_DE_LITIO_SONGBOOK
try:
    from brain.beso_de_litio_songbook_gemini import BESO_DE_LITIO_SONGBOOK_GEMINI
except Exception:
    BESO_DE_LITIO_SONGBOOK_GEMINI = []

BESO_DE_LITIO_SONGS = list(BESO_DE_LITIO_SONGBOOK)
for s in BESO_DE_LITIO_SONGBOOK_GEMINI:
    if s["title"].lower().strip() not in {x["title"].lower().strip() for x in BESO_DE_LITIO_SONGS}:
        BESO_DE_LITIO_SONGS.append(s)


def save_or_update_beso_song(title: str, theme: str, lyrics: str) -> dict:
    t_clean = title.strip()
    theme_clean = theme.strip()
    lyrics_clean = lyrics.strip()
    song_obj = {"title": t_clean, "theme": theme_clean, "lyrics": lyrics_clean}

    found = False
    for i, s in enumerate(BESO_DE_LITIO_SONGS):
        if s["title"].lower().strip() == t_clean.lower():
            BESO_DE_LITIO_SONGS[i] = {**s, **song_obj}
            found = True
            break
    if not found:
        BESO_DE_LITIO_SONGS.insert(0, song_obj)

    gemini_file = os.path.join(os.path.dirname(__file__), "beso_de_litio_songbook_gemini.py")
    current_list = []
    try:
        from brain import beso_de_litio_songbook_gemini
        import importlib
        importlib.reload(beso_de_litio_songbook_gemini)
        current_list = list(beso_de_litio_songbook_gemini.BESO_DE_LITIO_SONGBOOK_GEMINI)
    except Exception:
        pass

    c_found = False
    for i, s in enumerate(current_list):
        if s["title"].lower().strip() == t_clean.lower():
            current_list[i] = {"title": t_clean, "theme": theme_clean, "lyrics": lyrics_clean}
            c_found = True
            break
    if not c_found:
        current_list.append({"title": t_clean, "theme": theme_clean, "lyrics": lyrics_clean})

    try:
        with open(gemini_file, "w", encoding="utf-8") as f:
            f.write('"""\nCANCIONERO OFICIAL ÉLITE — BESO DE LITIO (Generado por Gemini AI)\n"""\n\n')
            f.write('BESO_DE_LITIO_SONGBOOK_GEMINI = [\n')
            for s in current_list:
                t_esc = s["title"].replace('\\', '\\\\').replace('"', '\\"')
                th_esc = s.get("theme", "").replace('\\', '\\\\').replace('"', '\\"')
                lyrics_esc = s["lyrics"].replace('\\', '\\\\').replace('"""', '\\"\\"\\"')
                f.write('    {\n')
                f.write(f'        "title": "{t_esc}",\n')
                f.write(f'        "theme": "{th_esc}",\n')
                f.write(f'        "lyrics": """{lyrics_esc}"""\n')
                f.write('    },\n')
            f.write(']\n')
    except Exception as e:
        print(f"⚠️ Error guardando en {gemini_file}: {e}")

    return song_obj


def get_beso_de_litio_song(title: str = None, song_number: int = 1) -> dict:
    """Retorna una canción del catálogo de Beso de Litio o compone una 100% nueva con Gemini AI."""
    from brain import memory_manager

    if isinstance(title, int):
        song_number = title
        title = None

    def _simplify(s: str) -> str:
        if not s:
            return ""
        norm = unicodedata.normalize('NFKD', str(s)).encode('ASCII', 'ignore').decode('utf-8').lower()
        return re.sub(r"[^a-z0-9]", "", norm)

    produced = set()
    try:
        produced = {_simplify(s["title"]) for s in memory_manager.get_all_songs(band_filter="Beso de Litio")}
    except Exception:
        pass

    target_song = None

    # Caso 1: Canción específica por título
    if title and str(title).strip():
        t_clean = _simplify(str(title).strip())
        target_song = next((s for s in BESO_DE_LITIO_SONGS if _simplify(s["title"]) == t_clean), None)

        try:
            from brain import beso_de_litio_songbook_gemini
            import importlib
            importlib.reload(beso_de_litio_songbook_gemini)
            for gs in beso_de_litio_songbook_gemini.BESO_DE_LITIO_SONGBOOK_GEMINI:
                if _simplify(gs.get("title", "")) == t_clean:
                    target_song = {**target_song, **gs} if target_song else gs
                    break
        except Exception:
            pass

        if not target_song:
            try:
                from brain.beso_de_litio_ai_composer import composer
                comp = composer.compose_from_idea(str(title).strip(), custom_title=str(title).strip())
                target_song = {
                    "title": comp.get("title") or str(title).strip(),
                    "theme": comp.get("theme") or f"Hit nocturno de Beso de Litio sobre {str(title).strip()}",
                    "lyrics": comp["lyrics"]
                }
                save_or_update_beso_song(target_song["title"], target_song["theme"], target_song["lyrics"])
            except Exception as e:
                print(f"⚠️ [Beso de Litio Catalog] Error componiendo '{title}': {e}")

    # Caso 2: Sin título -> Componer 100% nueva con Gemini AI o tomar inédita del cancionero
    if not target_song:
        try:
            from brain.beso_de_litio_ai_composer import composer
            comp = composer.compose_autonomous_viral_hit()
            if comp and comp.get("lyrics"):
                target_song = {
                    "title": comp["title"],
                    "theme": comp["theme"],
                    "lyrics": comp["lyrics"]
                }
                save_or_update_beso_song(target_song["title"], target_song["theme"], target_song["lyrics"])
        except Exception as e:
            print(f"⚠️ [Beso de Litio Catalog] Aviso componiendo canción autónoma: {e}")

    if not target_song:
        unproduced = [s for s in BESO_DE_LITIO_SONGS if _simplify(s["title"]) not in produced]
        target_song = unproduced[0] if unproduced else BESO_DE_LITIO_SONGS[0]

    return {
        "title": target_song["title"],
        "theme": target_song.get("theme", "Indie Pop-Rock Nocturno Caracas"),
        "lyrics": target_song["lyrics"],
        "bpm": BESO_DE_LITIO_PROFILE["bpm"],
        "key": BESO_DE_LITIO_PROFILE["key"],
        "groove": BESO_DE_LITIO_PROFILE["groove"],
        "groove_name": BESO_DE_LITIO_PROFILE["groove_name"],
        "feel": BESO_DE_LITIO_PROFILE["feel"],
        "style_prompt": BESO_DE_LITIO_PROFILE["style_prompt"],
        "band": "Beso de Litio",
        "is_acoustic_latin": False,
        "is_beso_de_litio": True,
    }
