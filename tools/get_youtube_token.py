"""Create a YouTube token with ALL the permissions the pipeline needs
(upload + thumbnails + comments + reading processing status).

1. Google Cloud Console -> APIs & Services -> Credentials -> OAuth client ID (type: Desktop app)
   -> download the JSON and save it as client_secret.json in this repo folder (it is git-ignored).
2. Termux:  pip install google-auth-oauthlib   then   python tools/get_youtube_token.py
3. Open the printed link in your phone browser, log in with the CHANNEL's Google account, allow.
4. Copy the JSON printed at the end into GitHub -> Settings -> Secrets -> Actions -> YOUTUBE_TOKEN_JSON_SEMESTA.
"""
import json
import os
import sys

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",   # thumbnails, comments, reading video status
]

secret = sys.argv[1] if len(sys.argv) > 1 else "client_secret.json"
if not os.path.exists(secret):
    sys.exit(f"File {secret} tidak ditemukan. Lihat langkah 1 di atas.")
flow = InstalledAppFlow.from_client_secrets_file(secret, SCOPES)
creds = flow.run_local_server(port=8765, open_browser=False, prompt="consent", access_type="offline")
token = json.loads(creds.to_json())
print("\n===== SALIN SEMUA BARIS DI BAWAH KE SECRET YOUTUBE_TOKEN_JSON_SEMESTA =====\n")
print(json.dumps(token))
print("\n===== SELESAI =====")
with open("token.json", "w", encoding="utf-8") as f:
    json.dump(token, f)
print("Token juga disimpan ke token.json (tidak ikut ke git). Update secret GitHub dengan:")
print("  gh secret set YOUTUBE_TOKEN_JSON_SEMESTA --repo maulanascry/semesta-sejengkal < token.json")
lack = [k for k in ("refresh_token", "client_id", "client_secret") if not token.get(k)]
if lack:
    print("ERROR: token tidak lengkap (" + ", ".join(lack) + "). Hapus akses aplikasi di "
          "https://myaccount.google.com/permissions lalu jalankan skrip ini lagi.")
missing = [s for s in SCOPES if s not in (token.get("scopes") or [])]
if missing:
    print("PERINGATAN: izin belum lengkap, ulangi dan centang semua izin:", missing)
