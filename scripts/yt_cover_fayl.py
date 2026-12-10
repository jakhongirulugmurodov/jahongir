# 10-12: content/yt-cover/qolda/<videoId>.jpg — Jahongir bergan tayyor coverlarni YouTube videolarga qo'yadi (thumbnails.set).
import glob, json, os, urllib.request, urllib.parse, urllib.error
d = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"], "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
at = json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", d, timeout=60))["access_token"]
for f in sorted(glob.glob("content/yt-cover/qolda/*.jpg")):
    vid = os.path.basename(f)[:-4]
    try:
        urllib.request.urlopen(urllib.request.Request("https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=" + vid, open(f, "rb").read(),
                               {"Authorization": "Bearer " + at, "Content-Type": "image/jpeg"}, method="POST"), timeout=90)
        print("qo'yildi", vid)
    except urllib.error.HTTPError as e: print("xato", vid, e.code, e.read().decode()[:150])
