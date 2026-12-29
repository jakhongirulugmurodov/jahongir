# @it_school_official (IT School) karusel navbati — content/itschool-queue.json, rasmlar content/itschool/<n>/1..6.jpg + story.jpg.
# 30-12 (Jahongir): KUNORA 1 ta karusel, 20:00 (Toshkent); karusel chiqqach 1-slayd story bo'lib chiqadi (story.jpg, 9:16).
# Kechiksa shu kuni 23:00 gacha chiqadi. content/itschool-pauza bor ekan — hech narsa chiqmaydi. Token: IG_TOKEN (IG_TOKEN_ITSCHOOL).
# "darhol": true — jadvalni kutmaydi (qo'shimcha post, kunora hisobiga kirmaydi).
import json, os, sys, time, urllib.request, urllib.parse
from datetime import datetime, timezone, timedelta
TZ = timezone(timedelta(hours=5)); Q = "content/itschool-queue.json"; SOAT = 20
T_ = os.environ.get("IG_TOKEN", "").strip()
if not T_ or not os.path.exists(Q): sys.exit(0)
if os.path.exists("content/itschool-pauza"): print("itschool: pauza"); sys.exit(0)
REPO = os.environ.get("GITHUB_REPOSITORY", "jakhongirulugmurodov/jahongir")
raw = lambda p: f"https://raw.githubusercontent.com/{REPO}/main/{p}"
B = "https://graph.instagram.com/v23.0/"
def call(path, method="GET", **p):
    p["access_token"] = T_; q = urllib.parse.urlencode(p)
    req = urllib.request.Request(B + path + ("?" + q if method == "GET" else ""), q.encode() if method == "POST" else None)
    try: return json.load(urllib.request.urlopen(req, timeout=90))
    except urllib.error.HTTPError as e:
        try: return json.load(e)
        except Exception: return {"error": {"message": f"HTTP {e.code}"}}
    except Exception as e: return {"error": {"message": str(e)}}
def wait(cid, n=60):
    for _ in range(n):
        s = call(cid, fields="status_code").get("status_code")
        if s == "FINISHED": return True
        if s == "ERROR": return False
        time.sleep(5)
    return False
def xato(r): return json.dumps(r.get("error", r), ensure_ascii=False)[:200]
def karusel(x, uid):
    kids = []
    for i in range(1, 7):
        c = call(f"{uid}/media", "POST", image_url=raw(f"{x['papka']}/{i}.jpg"), is_carousel_item="true")
        if "id" not in c: return None, f"slayd {i}: {xato(c)}"
        kids.append(c["id"])
    for k in kids:
        if not wait(k): return None, "Instagram slaydni qabul qilmadi"
    c = call(f"{uid}/media", "POST", media_type="CAROUSEL", children=",".join(kids), caption=x.get("izoh", ""))
    if "id" not in c: return None, "karusel: " + xato(c)
    if not wait(c["id"]): return None, "karusel konteyner tayyor bo'lmadi"
    r = call(f"{uid}/media_publish", "POST", creation_id=c["id"])
    return (r["id"], None) if "id" in r else (None, "publish: " + xato(r))
def story(x, uid):
    c = call(f"{uid}/media", "POST", media_type="STORIES", image_url=raw(f"{x['papka']}/story.jpg"))
    ok = "id" in c and wait(c["id"], 40)
    r = call(f"{uid}/media_publish", "POST", creation_id=c["id"]) if ok else c
    x["story_natija"] = {"vaqt": datetime.now(TZ).isoformat(timespec="minutes"), "ok": "id" in r and ok, "id": r.get("id") if ok else None, "xato": None if ok and "id" in r else xato(r)}
    print("story:", x["story_natija"])
def joyla(x):
    uid = call("me", fields="user_id").get("user_id")
    if not uid: print("itschool: akkaunt topilmadi (token?)"); return False
    mid, err = karusel(x, uid)
    x["holat"] = "chiqdi" if mid else "xato"
    x["natija"] = {"vaqt": datetime.now(TZ).isoformat(timespec="minutes"), "id": mid, "xato": err}
    print("karusel:", x["n"], x["natija"])
    if mid: x["media_id"] = mid; story(x, uid)
    return True
q = json.load(open(Q)); now = datetime.now(TZ)
T = lambda s: datetime.fromisoformat(s).astimezone(TZ)
kut = [x for x in q["navbat"] if x.get("holat") == "kutmoqda"]
asosiy = [x for x in q["navbat"] if x.get("holat") in ("chiqdi", "xato") and not x.get("qoshimcha") and x.get("natija")]
oxirgi = max((T(x["natija"]["vaqt"]).date() for x in asosiy), default=None)
kun = now.date() if oxirgi is None else max(now.date(), oxirgi + timedelta(days=2))
if kun == now.date() and now.hour >= 23: kun += timedelta(days=1)
navb = kun
for x in kut:
    if not x.get("darhol"): x["vaqt"] = datetime(navb.year, navb.month, navb.day, SOAT, tzinfo=TZ).isoformat(timespec="minutes"); navb += timedelta(days=2)
qarz = next((x for x in q["navbat"] if x.get("holat") == "chiqdi" and not (x.get("story_natija") or {}).get("ok") and not x.get("story_urinish_tugadi")), None)
d = next((x for x in kut if x.get("darhol")), None)
if d: d["qoshimcha"] = True; d.pop("darhol", None); joyla(d)
elif kut and kun == now.date() and SOAT <= now.hour < 23: joyla(kut[0])
elif qarz and SOAT <= now.hour < 23:
    uid = call("me", fields="user_id").get("user_id")
    if uid:
        qarz["story_urinish"] = qarz.get("story_urinish", 0) + 1
        if qarz["story_urinish"] >= 3: qarz["story_urinish_tugadi"] = True
        story(qarz, uid)
open(Q, "w").write(json.dumps(q, ensure_ascii=False, indent=2))
