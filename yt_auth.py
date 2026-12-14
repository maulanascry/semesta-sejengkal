"""YouTube credentials: validate YOUTUBE_TOKEN_JSON *before* spending minutes on rendering.

The secret must be the token.json written by tools/get_youtube_token.py:
  {"token": ..., "refresh_token": ..., "client_id": ..., "client_secret": ..., "scopes": [...], ...}
"""
import json

NEEDED = ("refresh_token", "client_id", "client_secret")
SCOPE_SSL = "https://www.googleapis.com/auth/youtube.force-ssl"

FIX = ("Cara memperbaiki: di Termux jalankan  python tools/get_youtube_token.py  lalu\n"
       "  gh secret set YOUTUBE_TOKEN_JSON --repo maulanascry/shellora-autoshorts < token.json\n"
       "(jangan menempel isi client_secret.json ke secret ini).")


class TokenError(RuntimeError):
    pass


def parse_token(token_json):
    try:
        info = json.loads(token_json)
    except ValueError:
        raise TokenError("YOUTUBE_TOKEN_JSON bukan JSON yang valid (mungkin terpotong saat disalin).\n" + FIX)
    if not isinstance(info, dict):
        raise TokenError("YOUTUBE_TOKEN_JSON formatnya salah.\n" + FIX)
    if "installed" in info or "web" in info:
        raise TokenError("YOUTUBE_TOKEN_JSON berisi client_secret.json dari Google Cloud, BUKAN token login.\n" + FIX)
    if str(info.get("token", "")).startswith(("ghp_", "github_pat_")):
        raise TokenError("YOUTUBE_TOKEN_JSON berisi token GitHub, bukan token YouTube.\n" + FIX)
    missing = [k for k in NEEDED if not info.get(k)]
    if missing:
        raise TokenError(f"YOUTUBE_TOKEN_JSON tidak lengkap, field hilang: {', '.join(missing)}.\n" + FIX)
    return info


def youtube_client(token_json, log=print):
    """Parse + refresh the token and return a YouTube API client. Raises TokenError with a clear fix."""
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from google.auth.exceptions import RefreshError
    from googleapiclient.discovery import build
    info = parse_token(token_json)
    creds = Credentials.from_authorized_user_info(info)
    try:
        if not creds.valid:
            creds.refresh(Request())
    except RefreshError as e:
        raise TokenError(f"Token YouTube ditolak Google ({str(e)[:120]}). Token kedaluwarsa/dicabut.\n" + FIX)
    scopes = info.get("scopes") or []
    if scopes and SCOPE_SSL not in scopes:
        log("  (info) Token hanya punya izin upload: sampul & komentar otomatis akan dilewati.")
    return build("youtube", "v3", credentials=creds, cache_discovery=False)
