# 10-12: Ekspert gapirsin YouTube kanalidagi BARCHA videolar (qo'lda yuklanganlar ham) uchun Instagram coverini topib qo'yadi.
# Moslash: avval yt-queue.json (tizim yuklaganlar), keyin sarlavha/tavsif ↔ Instagram izohi o'xshashligi.
# QOY=1 bo'lmasa faqat ro'yxat chiqaradi (hech narsa o'zgarmaydi). Kalitlar faqat muhitdan.
import json, os, re, sys, urllib.request, urllib.parse, urllib.error, difflib
def get(u, **kw):
    try: return json.load(urllib.request.urlopen(urllib.request.Request(u, **kw), timeout=90))
    except urllib.error.HTTPError as e: sys.exit(f"xato {e.code}: {e.read().decode()[:300]}")
d = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"], "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
at = get("https://oauth2.googleapis.com/token", data=d)["access_token"]; H = {"Authorization": "Bearer " + at}
yt = lambda p, **q: get("https://www.googleapis.com/youtube/v3/" + p + "?" + urllib.parse.urlencode(q), headers=H)
up = yt("channels", part="contentDetails,snippet", mine="true")["items"][0]
print("kanal:", up["snippet"]["title"])
pl = up["contentDetails"]["relatedPlaylists"]["uploads"]; vids, tok = [], ""
while True:
    r = yt("playlistItems", part="snippet", playlistId=pl, maxResults=50, **({"pageToken": tok} if tok else {}))
    vids += [(i["snippet"]["resourceId"]["videoId"], i["snippet"]["title"], i["snippet"].get("description", "")) for i in r["items"]]
    tok = r.get("nextPageToken")
    if not tok: break
print("videolar:", len(vids))
IG = os.environ["IG_TOKEN_OSISH"]; media, u = [], "https://graph.instagram.com/v23.0/me/media?" + urllib.parse.urlencode({"fields": "id,caption,media_type,thumbnail_url,timestamp", "limit": 100, "access_token": IG})
while u:
    r = get(u); media += [m for m in r.get("data", []) if m.get("media_type") == "VIDEO"]; u = r.get("paging", {}).get("next")
print("instagram reels:", len(media))
yq = json.load(open("content/yt-queue.json")); rq = {x["fayl"]: x.get("media_id") for x in json.load(open("content/reels-queue.json"))["navbat"] if x.get("media_id")}
tizim = {v["id"]: (k, rq.get(k)) for k, v in yq["chiqdi"].items() if v.get("id")}
norm = lambda s: re.sub(r"[^\w ]", " ", (s or "").lower().replace("#shorts", "")).split()
def mos(t, ds):
    a = " ".join(norm(t + " " + ds)[:40]); best = (0, None)
    for m in media:
        b = " ".join(norm(m.get("caption"))[:40]); s = difflib.SequenceMatcher(None, a, b).ratio()
        if s > best[0]: best = (s, m)
    return best
QOY = os.environ.get("QOY") == "1"; natija = []
for vid, t, ds in vids:
    if vid in tizim and tizim[vid][1]: mid, how, sc = tizim[vid][1], "tizim", 1.0
    else:
        sc, m = mos(t, ds); mid, how = (m["id"] if m else None), "o'xshash"
    row = {"id": vid, "sarlavha": t[:60], "ig": mid, "usul": how, "baho": round(sc, 2)}
    if QOY and mid and (how == "tizim" or sc >= 0.5) and os.environ.get("FAQAT", "") in ("", vid):
        try:
            th = get("https://graph.instagram.com/v23.0/" + mid + "?" + urllib.parse.urlencode({"fields": "thumbnail_url", "access_token": IG}))["thumbnail_url"]
            img = urllib.request.urlopen(th, timeout=60).read()
            get("https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=" + vid, data=img, method="POST", headers={**H, "Content-Type": "image/jpeg"})
            row["qoyildi"] = True
        except SystemExit as e: row["xato"] = str(e)[:120]
    natija.append(row); print(json.dumps(row, ensure_ascii=False))
json.dump(natija, open("content/yt-kanal-cover.json", "w"), ensure_ascii=False, indent=1)
