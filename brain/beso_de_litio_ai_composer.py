"""
COMPOSITOR PROFESIONAL DE HITS INDIE-ROCK — BESO DE LITIO (@BesoDeLitioOficial)
==============================================================================
Usa Gemini AI como compositor élite de Indie Pop-Punk / Garage Pop-Rock Venezolano
(Fórmula "Modo Avión" • 148 BPM • ADN Caramelos de Cianuro / The Strokes / Weezer).

Regla de Oro:
- SONIDO INMUTABLE: 144–152 BPM, guitarras eléctricas con crunch moderno picante,
  bajo rápido con púa, batería bailable explosiva y voz masculina joven, limpia,
  ligeramente nasal y relajada con actitud caraqueña/sifrina (cero rock de los 80,
  cero voz rasgada/gritada, cero acento de España).
- LETRAS CON CHISPA, IRONÍA Y ACTITUD NOCTURNA URBANA:
  Rumbas, bares, escapes secretos, niñas bien rebeldes, comedia ácida de fiestas,
  autopistas a las 4 AM, química eléctrica y resacas con estilo. Cero cursilería.
"""

import os
import sys
import json
import random
import requests

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

GEMINI_KEYS = [
    k for k in (
        os.getenv("GEMINI_API_KEY", "").strip(),
        os.getenv("GEMINI_API_KEY_1", "").strip(),
        os.getenv("GEMINI_API_KEY_2", "").strip(),
        os.getenv("GEMINI_API_KEY_3", "").strip(),
    ) if k
]

try:
    _ks_keys_path = r"C:\Users\PABLO\Desktop\CANALYOUTUBE\KidStoryBot\api_keys.json"
    if os.path.exists(_ks_keys_path):
        with open(_ks_keys_path, "r", encoding="utf-8") as _fk:
            _kd = json.load(_fk)
        _extra = ([_kd.get("GEMINI_API_KEY")] if _kd.get("GEMINI_API_KEY") else []) + (_kd.get("GEMINI_BACKUP_KEYS") or [])
        for _k in reversed(_extra):
            if _k and _k not in GEMINI_KEYS:
                GEMINI_KEYS.insert(0, _k)
except Exception:
    pass

# ── 6 UNIVERSOS TEMÁTICOS DIVERSOS DE ROCK ALTERNATIVO REAL (Cero cliché de discoteca) ──
BESO_IDEA_SPARKS = [
    # 1. Insomnio urbano, lluvia y nostalgia
    "mirar la lluvia desde la ventana con un café frío recordando una relación que se enfrió sin dramas",
    "caminar solo por la ciudad vacía a las tres de la mañana bajo semáforos amarillos",
    "la calma extraña de escuchar discos viejos un domingo nublado cuando todos salieron",
    # 2. Rebeldía contra el burnout y la rutina gris
    "odiar la oficina gris, los correos sin sentido y las reuniones que no llevan a nada",
    "prometer que este lunes sí me rindo pero salir a tocar guitarra con la banda igual",
    "ver el tráfico paralizado desde la moto y soñar con renunciar para respirar aire real",
    # 3. Carretera, trenes y escapes reales
    "agarrar la autopista de noche sin mapa con dos mochilas rotas y la radio cambiando de estación",
    "una despedida honesta y agridulce en el andén del último tren de octubre bajo lluvia",
    "perderse en un pueblo de montaña sin señal solo para escuchar tus propios pensamientos",
    # 4. Desamor crudo y sin cursilería
    "pintar de blanco una pared donde quedó escrito el nombre de alguien que ya se fue",
    "encontrar una nota vieja tuya en un libro prestado y sonreír sin querer volver atrás",
    "entender que amar también es soltar la mano antes de empezar a lastimarse",
    # 5. Vida de banda, garaje y amigos en la azotea
    "ensayar a todo volumen en un garaje con cables rotos mientras el vecino golpea la pared",
    "subir sillas viejas y guitarras a una azotea al atardecer con los amigos de toda la vida",
    # 6. Sarcasmo social moderno y pantallas
    "burlarse de la obsesión por los likes, las vidas falsas en redes y el silencio en el metro",
    "apagar las notificaciones todo un fin de semana para volver a sentir el mundo real",
]

SYSTEM_PROMPT = """Eres el COMPOSITOR PRINCIPAL de rock alternativo en español para la banda BESO DE LITIO (ADN: Caramelos de Cianuro, Zoé, Enjambre, Soda Stereo, The Strokes y Weezer).

REGLA DE ORO #1 — DIVERSIDAD TEMÁTICA REAL (PROHIBIDO CLICHÉS DE DISCOTECA):
- Escribe letras humanas, honestas, nostálgicas, rebeldes o con sarcasmo inteligente sobre la vida real: desamor crudo, lluvia e insomnio urbano, carretera y escape, burnout laboral/rutina, ensayos en garaje, amigos en azoteas y crítica a las pantallas/redes.
- PROHIBIDO REPETIR clichés gastados de discoteca: NO uses "VIP", "discoteca", "disco", "lentes oscuros", "modo avión", "novio aburrido", "diez minutos", "perreo" ni "trago en la barra".
- PROHIBIDO usar cursilería vacía ("mi alma llora", "pasión eterna", "princesa"). Usa imágenes concretas y reales.

REGLA DE ORO #2 — ESTRUCTURA MÉTRICA LIMPIA (20 LÍNEAS CANTADAS, 8 A 11 SÍLABAS POR LÍNEA):
[verse 1]
4 líneas de 8 a 11 sílabas cada una situando una escena concreta y visual

[pre-chorus]
2 líneas que elevan la tensión emocional o la rebeldía hacia el coro

[chorus]
4 líneas memorables y coreables de 8 a 11 sílabas:
- La línea 1 DEBE ir entre signos de exclamación ¡...! e incluir el gancho/título.

[verse 2]
4 líneas de 8 a 11 sílabas desarrollando la historia o el giro

[chorus]
Las mismas 4 líneas exactas del primer [chorus]

[guitar solo]

[bridge]
2 líneas directas y honestas de 8 a 11 sílabas

[outro]
2 líneas finales cerrando con el título

REGLA DE ORO #3 — PUNTUACIÓN LIMPIA PARA YUE 2:
- NO pongas comas ni puntos al final de cada verso para que el fraseo de rock fluya natural.
- Usa ¡...! en la primera línea del [chorus].
"""


class BesoDeLitioComposer:
    """Compositor profesional de hits de Indie Pop-Rock Venezolano usando Gemini AI."""

    def __init__(self):
        self._key_index = 0
        self._configure_gemini()

    def _configure_gemini(self):
        self._current_key = GEMINI_KEYS[self._key_index % len(GEMINI_KEYS)] if GEMINI_KEYS else ""

    def _call_gemini(self, prompt: str) -> str:
        if not self._current_key:
            raise RuntimeError("No hay GEMINI_API_KEY configurada")
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
            "generationConfig": {
                "temperature": 0.90,
                "maxOutputTokens": 4096,
            }
        }
        last_err = None
        for model_name in ("gemini-flash-lite-latest", "gemini-flash-latest"):
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={self._current_key}"
            resp = requests.post(url, json=payload, timeout=45)
            data = resp.json()
            if resp.status_code == 200:
                candidates = data.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    text_parts = [p.get("text", "") for p in parts if isinstance(p, dict) and "text" in p]
                    full_text = "".join(text_parts).strip()
                    if full_text:
                        return full_text
            error_msg = data.get("error", {}).get("message", str(data))
            last_err = f"{resp.status_code}: {error_msg[:200]}"
            if resp.status_code in (402, 429, 403):
                break
        raise RuntimeError(last_err or "Error llamando a Gemini")

    def _rotate_key(self):
        if GEMINI_KEYS:
            self._key_index += 1
            self._configure_gemini()

    def get_random_viral_spark(self) -> str:
        return random.choice(BESO_IDEA_SPARKS)

    def _get_existing_titles(self) -> list:
        titles = []
        try:
            from brain.beso_de_litio_catalog import BESO_DE_LITIO_SONGS
            titles.extend([s.get("title", "") for s in BESO_DE_LITIO_SONGS if s.get("title")])
        except Exception:
            pass
        try:
            from brain import memory_manager
            titles.extend([s.get("title", "") for s in memory_manager.get_all_songs(band_filter="Beso de Litio") if s.get("title")])
        except Exception:
            pass
        return list(dict.fromkeys(titles))

    def invent_random_idea_with_ai(self) -> dict:
        """Pide a Gemini AI que invente una idea nocturna/irónica y un título original para Beso de Litio."""
        universes = [
            "Desamor crudo, honesto y nostálgico sin cursilería",
            "Lluvia, insomnio urbano y caminar solo de madrugada por la ciudad",
            "Carretera de noche, trenes y escapar de la ciudad sin mapa",
            "Rebeldía contra la rutina gris, el burnout laboral y la oficina",
            "Juventud, ensayos de banda en el garaje y amigos en la azotea",
            "Sarcasmo moderno sobre las pantallas, redes sociales y vidas falsas",
        ]
        chosen_universe = random.choice(universes)
        existing = ", ".join(self._get_existing_titles()[:35])

        prompt = (
            f"Inventa una IDEA 100% ORIGINAL de rock alternativo en español y un TÍTULO corto (2 a 4 palabras) "
            f"para un nuevo tema de la banda BESO DE LITIO dentro de esta categoría:\n"
            f"CATEGORÍA: {chosen_universe}\n\n"
            f"TÍTULOS YA USADOS (PROHIBIDO REPETIRLOS): {existing}\n\n"
            f"REGLAS:\n"
            f"- PROHIBIDO mencionar VIP, discoteca, disco, lentes oscuros, modo avión, novio aburrido ni diez minutos.\n"
            f"- Estilo Caramelos de Cianuro / Zoé / Enjambre / The Strokes: auténtico, emocional y con imágenes concretas.\n"
            f"- Responde EXACTAMENTE en 2 líneas:\n"
            f"TITULO: [Título original de 2-4 palabras]\n"
            f"IDEA: [Descripción concreta de la escena en 1 frase de 12 a 22 palabras]"
        )

        for _ in range(max(1, len(GEMINI_KEYS))):
            try:
                raw = self._call_gemini(prompt)
                title_out, idea_out = "", ""
                for line in raw.splitlines():
                    cl = line.replace("**", "").strip()
                    if cl.upper().startswith("TITULO:"):
                        title_out = cl.split(":", 1)[1].strip().strip('"').strip("'")
                    elif cl.upper().startswith("IDEA:"):
                        idea_out = cl.split(":", 1)[1].strip().strip('"').strip("'")
                if idea_out:
                    return {"title": title_out, "idea": idea_out, "category": chosen_universe}
            except Exception:
                self._rotate_key()

        return {"title": "", "idea": self.get_random_viral_spark(), "category": chosen_universe}

    def compose_autonomous_viral_hit(self) -> dict:
        inspired = self.invent_random_idea_with_ai()
        return self.compose_from_idea(
            idea_or_phrase=inspired.get("idea") or self.get_random_viral_spark(),
            custom_title=inspired.get("title") or None
        )

    def _build_local_fallback_song(self, idea_or_phrase: str, custom_title: str = None) -> dict:
        from brain.beso_de_litio_songbook import BESO_DE_LITIO_SONGBOOK
        from brain import memory_manager

        produced = set()
        try:
            produced = {s["title"].lower().strip() for s in memory_manager.get_all_songs(band_filter="Beso de Litio")}
        except Exception:
            pass

        unproduced = [s for s in BESO_DE_LITIO_SONGBOOK if s["title"].lower().strip() not in produced]
        pick = random.choice(unproduced) if unproduced else random.choice(BESO_DE_LITIO_SONGBOOK)
        return {
            "title": custom_title.strip() if custom_title and custom_title.strip() else pick["title"],
            "theme": pick.get("theme", idea_or_phrase),
            "lyrics": pick["lyrics"],
            "chars": len(pick["lyrics"]),
        }

    def compose(self, title: str, theme: str, hook_technique: str = None) -> str:
        techniques = [
            "Doble sentido elegante y picante (estilo 'Sanitarios')",
            "Ironía ácida caraqueña contra lo aburrido o pretencioso",
            "Complicidad secreta en medio de una fiesta llena de gente",
            "Gancho rítmico rápido y bailable con actitud sobrada",
            "Escapada nocturna con objetos urbanos reales (modo avión, lentes, VIP, taxi)",
        ]
        if not hook_technique:
            hook_technique = random.choice(techniques)

        prompt = (
            f"Compón una canción hit COMPLETA para la banda BESO DE LITIO.\n\n"
            f"TÍTULO: {title}\n"
            f"TEMA / ESCENA NOCTURNA: {theme}\n"
            f"TÉCNICA DE GANCHO PARA EL CORO: {hook_technique}\n\n"
            f"ESTRUCTURA OBLIGATORIA ('MODO AVIÓN' — 148 BPM):\n"
            f"[verse 1]\n(4 líneas de 8-11 sílabas sin comas ni puntos al final)\n\n"
            f"[pre-chorus]\n(2 líneas tensas de 8-11 sílabas)\n\n"
            f"[chorus]\n(4 líneas bailables y afiladas; la 1ra con ¡...! y el título)\n\n"
            f"[verse 2]\n(4 líneas desarrollando el giro picaresco)\n\n"
            f"[chorus]\n(las mismas 4 líneas del coro)\n\n"
            f"[guitar solo]\n\n"
            f"[bridge]\n(2 líneas eléctricas)\n\n"
            f"[outro]\n(2 líneas finales con el título)\n\n"
            f"Escribe SOLO la letra, sin explicaciones."
        )

        for _ in range(max(1, len(GEMINI_KEYS))):
            try:
                lyrics = self._call_gemini(prompt)
                if "```" in lyrics:
                    lyrics = lyrics.split("```")[1] if lyrics.count("```") >= 2 else lyrics
                    lyrics = lyrics.strip().lstrip("text").strip()
                print(f"⚡ [Compositor Beso de Litio] Canción '{title}' compuesta ({len(lyrics)} chars)")
                return lyrics
            except Exception as e:
                print(f"[Compositor Beso de Litio] Aviso key #{self._key_index + 1}: {str(e)[:100]}")
                self._rotate_key()

        return self._build_local_fallback_song(theme, custom_title=title)["lyrics"]

    def compose_from_idea(self, idea_or_phrase: str, custom_title: str = None) -> dict:
        if not idea_or_phrase or not idea_or_phrase.strip():
            idea_or_phrase = self.get_random_viral_spark()

        title_instruction = (
            f"USA ESTE TÍTULO: {custom_title.strip()}"
            if custom_title and custom_title.strip()
            else "INVENTA UN TÍTULO CORTO (2 a 4 palabras), PICANTE Y ULTRA-PEGADIZO."
        )

        prompt = (
            f"El usuario te da esta IDEA para un nuevo hit de BESO DE LITIO (indie pop-rock venezolano estilo Caramelos de Cianuro):\n"
            f"\"{idea_or_phrase}\"\n\n"
            f"{title_instruction}\n\n"
            f"RESPONDE OBLIGATORIAMENTE CON ESTE FORMATO:\n"
            f"TITULO: [Título corto de 2-4 palabras]\n"
            f"TEMA: [Descripción de la historia en 1 frase]\n"
            f"LETRA:\n"
            f"[verse 1]\n(4 líneas de 8 a 11 sílabas sin comas ni puntos al final)\n\n"
            f"[pre-chorus]\n(2 líneas de 8 a 11 sílabas preparando el estallido)\n\n"
            f"[chorus]\n(4 líneas ultra-pegadizas; la 1ra con ¡...! incluyendo el título)\n\n"
            f"[verse 2]\n(4 líneas con un giro picaresco o irónico)\n\n"
            f"[chorus]\n(repetir exactamente las 4 líneas del coro)\n\n"
            f"[guitar solo]\n\n"
            f"[bridge]\n(2 líneas eléctricas)\n\n"
            f"[outro]\n(2 líneas finales cerrando con el título)\n\n"
            f"Sin explicaciones adicionales."
        )

        for _ in range(max(1, len(GEMINI_KEYS))):
            try:
                raw = self._call_gemini(prompt)
                if "```" in raw:
                    raw = raw.split("```")[1] if raw.count("```") >= 2 else raw
                    raw = raw.strip().lstrip("text").strip()

                parsed_title = custom_title.strip() if custom_title and custom_title.strip() else ""
                parsed_theme = ""
                lyrics_lines = []
                lyrics_started = False

                for line in raw.split("\n"):
                    clean_line = line.replace("**", "").replace("__", "").replace("##", "").strip()
                    if not lyrics_started:
                        if clean_line.upper().startswith("TITULO:") and not parsed_title:
                            parsed_title = clean_line.split(":", 1)[1].strip().strip('"').strip("'")
                        elif clean_line.upper().startswith("TEMA:"):
                            parsed_theme = clean_line.split(":", 1)[1].strip()
                        elif clean_line.upper().startswith("LETRA"):
                            lyrics_started = True
                        elif "[" in clean_line and "]" in clean_line:
                            lyrics_started = True
                            lyrics_lines.append(line[line.find("["):].strip())
                    else:
                        lyrics_lines.append(line)

                parsed_lyrics = "\n".join(lyrics_lines).strip()
                if len(parsed_lyrics) < 300 and "[" in raw:
                    parsed_lyrics = raw[raw.find("["):].strip()
                if not parsed_lyrics:
                    parsed_lyrics = raw.strip()

                cap_lines = []
                for l in parsed_lyrics.split("\n"):
                    s_l = l.strip()
                    if not s_l or s_l.startswith("["):
                        cap_lines.append(s_l)
                    elif s_l.startswith(("¡", "¿", "(")) and len(s_l) > 1:
                        cap_lines.append(s_l[0] + s_l[1].upper() + s_l[2:])
                    else:
                        cap_lines.append(s_l[0].upper() + s_l[1:])
                parsed_lyrics = "\n".join(cap_lines).strip()

                if not parsed_title:
                    clean_idea = "".join(c for c in idea_or_phrase if c.isalnum() or c in " ").strip()
                    parsed_title = (clean_idea[:25] or "Hit Beso de Litio").title()
                if not parsed_theme:
                    parsed_theme = f"Historia nocturna: {idea_or_phrase}"

                print(f"⚡ [Compositor Beso de Litio] Nueva canción '{parsed_title}' compuesta ({len(parsed_lyrics)} chars)")
                return {
                    "title": parsed_title,
                    "theme": parsed_theme,
                    "lyrics": parsed_lyrics,
                    "chars": len(parsed_lyrics),
                }
            except Exception as e:
                print(f"[Compositor Beso de Litio] Intento Gemini falló: {str(e)[:100]}")
                self._rotate_key()

        return self._build_local_fallback_song(idea_or_phrase, custom_title=custom_title)


composer = BesoDeLitioComposer()


def generate_beso_de_litio_song_with_gemini() -> dict:
    """Entry point usado por cloud_beso_runner.py cuando se agota el catálogo base."""
    return composer.compose_autonomous_viral_hit()
