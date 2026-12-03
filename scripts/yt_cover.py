# YouTube Shorts coveri: Instagram reels coverini (thumbnail_url) olib, YouTube videoga thumbnails.set bilan qo'yadi.
# Foydalanish: YT_ID=... IG_MEDIA=... python3 scripts/yt_cover.py   (kalitlar faqat muhitdan, chop etilmaydi)
import json, os, sys, urllib.request, urllib.parse, urllib.error
YT, IG = os.environ["YT_ID"].strip(), os.environ["IG_MEDIA"].strip()
def get(u, **kw):
    try: return urllib.request.urlopen(urllib.request.Request(u, **kw), timeout=90)
    except urllib.error.HTTPError as e: sys.exit(f"xato {e.code}: {e.read().decode()[:400]}")
m = json.load(get("https://graph.instagram.com/v23.0/" + IG + "?" + urllib.parse.urlencode({"fields": "thumbnail_url,media_type", "access_token": os.environ["IG_TOKEN"]})))
if not m.get("thumbnail_url"): sys.exit("Instagram cover topilmadi: " + json.dumps(m)[:200])
img = get(m["thumbnail_url"]).read(); print("cover olindi:", len(img), "bayt")
open("/tmp/cover.jpg", "wb").write(img)
d = urllib.parse.urlencode({k: os.environ[v] for k, v in (("client_id", "YT_CLIENT_ID"), ("client_secret", "YT_CLIENT_SECRET"), ("refresh_token", "YT_REFRESH_TOKEN"))} | {"grant_type": "refresh_token"}).encode()
at = json.load(get("https://oauth2.googleapis.com/token", data=d))["access_token"]
r = json.load(get("https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=" + YT, data=img, method="POST",
                  headers={"Authorization": "Bearer " + at, "Content-Type": "image/jpeg"}))
print("YouTube javobi:", json.dumps(r)[:400])
