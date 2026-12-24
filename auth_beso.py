"""One-click OAuth authorizer for Beso de Litio (Google Cloud Project #3 — 765561713150)."""

from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow

ROOT = Path(__file__).resolve().parent
SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]

def main() -> None:
    dl = sorted(Path.home().joinpath("Downloads").glob("client_secret_765561713150*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not dl:
        dl = sorted(Path.home().joinpath("Downloads").glob("client_secret_*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not dl:
        raise FileNotFoundError("No client_secret_*.json found in Downloads.")
    cs = dl[0]
    print(f"Using Project #3 OAuth client: {cs}")
    flow = InstalledAppFlow.from_client_secrets_file(str(cs), SCOPES)
    creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")
    out = ROOT / "brain" / "youtube_token.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(creds.to_json(), encoding="utf-8")
    print(f"✅ Token saved to {out}")

if __name__ == "__main__":
    main()
