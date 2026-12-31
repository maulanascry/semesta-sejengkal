"""The channel's banner (the wide picture on top of the channel page).

    python sampul.py            only tests: uploads the picture to YouTube's holding place, changes nothing
    python sampul.py --pasang   puts it on the channel, once Nek Ipah's first video is public

The picture is assets/brand/sampul_channel.jpg (2560x1440, the names and faces sit in the middle 1546x423).
All other channel settings are read first and sent back as they were.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAMBAR = os.path.join(HERE, "assets", "brand", "sampul_channel.jpg")


def main():
    from googleapiclient.http import MediaFileUpload
    from yt_auth import youtube_client
    pasang = "--pasang" in sys.argv
    yt = youtube_client(os.environ["YOUTUBE_TOKEN_JSON_SEMESTA"].strip())
    ch = yt.channels().list(part="snippet,brandingSettings", mine=True).execute()["items"][0]
    print("channel:", ch["snippet"]["title"])
    if pasang:
        with open(os.path.join(HERE, "kokgitu_state.json"), encoding="utf-8") as f:
            vid = next(h["video_id"] for h in json.load(f)["history"] if h["id"] == "timbangan-kucing")
        v = yt.videos().list(part="status", id=vid).execute()["items"]
        if not v or v[0]["status"]["privacyStatus"] != "public":
            print("(info) video Nek Ipah belum tampil untuk umum, sampul belum diganti:", vid)
            return
    url = yt.channelBanners().insert(media_body=MediaFileUpload(GAMBAR, mimetype="image/jpeg")).execute()["url"]
    print("gambar diterima YouTube")
    if not pasang:
        print("uji saja, sampul channel tidak diubah")
        return
    b = ch["brandingSettings"]
    b.setdefault("image", {})["bannerExternalUrl"] = url
    yt.channels().update(part="brandingSettings", body={"id": ch["id"], "brandingSettings": b}).execute()
    print("sampul channel sudah diganti")


if __name__ == "__main__":
    main()
