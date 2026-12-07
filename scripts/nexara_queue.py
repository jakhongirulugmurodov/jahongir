# @nexara.uz (1-12): navbatdagi reels'ni vaqti kelganda joylaydi (muqova bilan), keyin story (rasm yoki video).
# Navbat: content/nexara-queue.json (reels-inbox manzil=nexara). Muqova/story rasmlari: content/nexara/ (raw havola).
# Token faqat IG_TOKEN muhitidan (workflow'da IG_TOKEN_NEXARA), chop etilmaydi. Token bo'lmasa jim chiqadi.
import json, os, subprocess, sys, time, urllib.request, urllib.parse
from datetime import datetime, timezone, timedelta
TZ = timezone(timedelta(hours=5)); Q = "content/nexara-queue.json"
T = os.environ.get("IG_TOKEN", "").strip()
if not T or not os.path.exists(Q) or os.path.exists("content/nexara-pauza"): sys.exit(0)
REPO = os.environ.get("GITHUB_REPOSITORY", "jakhongirulugmurodov/jahongir")
raw = lambda p: f"https://raw.githubusercontent.com/{REPO}/main/{p}"
rel = lambda x, f: f"https://github.com/{REPO}/releases/download/{x['release']}/{f}"
now = datetime.now(TZ); q = json.load(open(Q))
def save(): open(Q, "w").write(json.dumps(q, ensure_ascii=False, indent=2))
def story_img(url):
    B = "https://graph.instagram.com/v23.0/"
    def call(path, method="GET", **p):
        p["access_token"] = T; qs = urllib.parse.urlencode(p)
        req = urllib.request.Request(B + path + ("?" + qs if method == "GET" else ""), qs.encode() if method == "POST" else None)
        try: return json.load(urllib.request.urlopen(req, timeout=90))
        except urllib.error.HTTPError as e: return json.load(e)
    uid = call("me", fields="user_id").get("user_id")
    c = call(f"{uid}/media", "POST", media_type="STORIES", image_url=url)
    if "id" not in c: return False, "konteyner: " + json.dumps(c.get("error", c), ensure_ascii=False)[:200]
    for _ in range(30):
        if call(c["id"], fields="status_code").get("status_code") == "FINISHED": break
        time.sleep(3)
    r = call(f"{uid}/media_publish", "POST", creation_id=c["id"])
    return "id" in r, r.get("id") or json.dumps(r.get("error", r), ensure_ascii=False)[:200]
for x in q["navbat"]:
    v = datetime.fromisoformat(x["vaqt"]).astimezone(TZ)
    if x["holat"] == "kutmoqda" and (v <= now or x.get("darhol")):
        open("/tmp/nx-cap.txt", "w").write(x.get("izoh", ""))
        env = {**os.environ, "IG_USER_TAGS": "", "IG_COLLABS": "", "IG_TRIAL": "", "IG_KUTISH_SEK": "1200"}
        if x.get("cover"): env["IG_COVER_URL"] = raw(x["cover"])
        r = subprocess.run(["python3", "scripts/ig_reel.py", rel(x, x["fayl"]), "/tmp/nx-cap.txt"], env=env, capture_output=True, text=True, timeout=900)
        ok = r.returncode == 0; out = (r.stdout + r.stderr)[-600:]
        x["natija"] = {"vaqt": now.isoformat(timespec="minutes"), "ok": ok, "chiqish": out}
        x["holat"] = "chiqdi" if ok else "xato"; x.pop("darhol", None)
        try: x["media_id"] = json.loads(out.split("natija:")[-1].strip().splitlines()[0])["id"] if ok else ""
        except Exception: pass
        print("nexara reels:", x["fayl"], x["holat"]); save(); break
    if x["holat"] == "chiqdi" and x.get("story") and not x.get("story_natija"):
        s = x["story"]
        if s.endswith(".mp4"):
            r = subprocess.run(["python3", "scripts/ig_story_video.py", rel(x, s)], capture_output=True, text=True, timeout=1500)
            ok, info = r.returncode == 0, (r.stdout + r.stderr)[-300:]
        else:
            ok, info = story_img(raw(s))
        x["story_natija"] = {"vaqt": now.isoformat(timespec="minutes"), "ok": ok, "chiqish": info}
        print("nexara story:", ok); save(); break
