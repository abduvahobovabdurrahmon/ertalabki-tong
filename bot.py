"""Ertalabki Tong: gazeta sahifasini tuzadi va Telegramga yuboradi. Faqat Python standart kutubxonasi."""
import os, sys, json, html, re, datetime as dt, urllib.request, urllib.parse
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from kontent import DUOLAR, OYATLAR, FAKTLAR

TZ = dt.timezone(dt.timedelta(hours=5))
NOW = dt.datetime.now(TZ)
LAT, LON = 41.2995, 69.2401
FEEDS = {
    "🇺🇿 O'zbekiston": ["https://www.gazeta.uz/oz/rss/", "https://kun.uz/news/rss"],
    "🌍 Dunyo": ["https://feeds.bbci.co.uk/uzbek/rss.xml"],
}
# Uyatsiz yoki og'ir mavzular: shu so'zlar bor xabar yuborilmaydi
TAQIQ = re.compile(r"porn|seks|sex|erotik|fohisha|zo'rlash|zo‘rlash|behayo|yalang'och|yalang‘och|"
                   r"intim|порно|секс|эрот|изнасил|проститу|nude|naked|rape|escort|жинсий|фоҳиша", re.I)

def get(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "ErtalabkiTong/1.0", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def obhavo():
    d = json.loads(get(f"https://api.open-meteo.com/v1/forecast?latitude={LAT}&longitude={LON}"
        "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max"
        "&timezone=Asia%2FTashkent&forecast_days=1"))["daily"]
    return (f"Kunduzi {round(d['temperature_2m_max'][0])}°, kechasi {round(d['temperature_2m_min'][0])}°, "
            f"yog'in ehtimoli {d['precipitation_probability_max'][0]}%")

def namoz():
    q = urllib.parse.urlencode({"latitude": LAT, "longitude": LON, "method": 99,
        "methodSettings": "15,null,15", "school": 1, "tune": "0,-3,0,0,0,3,0,0,0",
        "timezonestring": "Asia/Tashkent"})
    t = json.loads(get(f"https://api.aladhan.com/v1/timings/{NOW:%d-%m-%Y}?{q}"))["data"]["timings"]
    nomlar = [("Bomdod","Fajr"),("Quyosh","Sunrise"),("Peshin","Dhuhr"),("Asr","Asr"),("Shom","Maghrib"),("Xufton","Isha")]
    return "\n".join(f"{u}: {t[k][:5]}" for u, k in nomlar)

def tozala(s, n=900):
    """RSS matnidan HTML teglarni olib tashlaydi va gap oxirida qisqartiradi."""
    s = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", s or "")).split())
    if len(s) > n:
        s = s[:n]; s = s[:s.rfind(".") + 1] or s + "…"
    return s

def yangiliklar(urls, soni=10):
    out, seen = [], set()
    for url in urls:
        try:
            items = ET.fromstring(get(url)).iter("item")
        except Exception as e:
            print("Manba ishlamadi:", url, e); continue
        k = 0
        for it in items:
            title = tozala(it.findtext("title"), 300)
            link = (it.findtext("link") or "").strip()
            matn = tozala(it.findtext("description"))
            try:
                sana = parsedate_to_datetime(it.findtext("pubDate"))
                eski = NOW - sana > dt.timedelta(hours=24)
            except Exception:
                sana, eski = None, True
            if (not title or eski or title in seen or not link.startswith("https://")
                    or TAQIQ.search(f"{title} {matn} {link}")):
                continue
            seen.add(title); k += 1
            rasm = ""
            for el in it:
                if el.tag == "enclosure" and el.get("type", "").startswith("image"):
                    rasm = el.get("url", "")
                elif el.tag.endswith(("}thumbnail", "}content")) and el.get("url"):
                    rasm = rasm or el.get("url")
            out.append({"t": title, "m": matn, "l": link, "r": rasm if rasm.startswith("https://") else "",
                        "v": sana, "s": urllib.parse.urlparse(url).netloc.replace("www.", "").replace("feeds.", "")})
            if k >= soni // len(urls): break
    return out

def futbol():
    key = os.environ.get("FOOTBALL_KEY")
    if not key: return ""
    d1, d2 = (NOW - dt.timedelta(days=1)).date(), (NOW + dt.timedelta(days=2)).date()
    data = json.loads(get("https://api.football-data.org/v4/matches?competitions=PL,PD,SA,BL1,FL1"
        f"&dateFrom={d1}&dateTo={d2}", {"X-Auth-Token": key}))
    rows = []
    for m in data["matches"]:
        vaqt = dt.datetime.fromisoformat(m["utcDate"].replace("Z", "+00:00")).astimezone(TZ)
        if not NOW - dt.timedelta(hours=18) <= vaqt <= NOW + dt.timedelta(hours=24): continue
        uy, mehmon = m["homeTeam"]["shortName"], m["awayTeam"]["shortName"]
        s = m["score"]["fullTime"]
        o = f"{uy} {s['home']}:{s['away']} {mehmon}" if m["status"] == "FINISHED" else f"{vaqt:%H:%M} {uy} - {mehmon}"
        rows.append(html.escape(f"• {o} ({m['competition']['name']})"))
    return "\n".join(rows) or "Top-5 ligada bu kunlarda o'yin yo'q."

def xavfsiz(fn, zaxira):
    try:
        return fn()
    except Exception as e:
        print("Xato:", fn.__name__, e); return zaxira

E = lambda s: html.escape(str(s))

def malumot():
    k = NOW.date().toordinal()
    bosh = (k * 10) % len(FAKTLAR)
    return {
        "obhavo": xavfsiz(obhavo, "Bugun olib bo'lmadi."),
        "namoz": xavfsiz(namoz, "Bugun olib bo'lmadi."),
        "yangi": {nom: yangiliklar(urls) for nom, urls in FEEDS.items()},
        "futbol": xavfsiz(futbol, "Bugun olib bo'lmadi."),
        "duolar": [DUOLAR[(k + i) % len(DUOLAR)] for i in range(5)],
        "oyatlar": [OYATLAR[(k + i) % len(OYATLAR)] for i in range(3)],
        "faktlar": [FAKTLAR[(bosh + i) % len(FAKTLAR)] for i in range(10)],
    }

def sahifa(d):
    """Yangiliklar portali uslubidagi mini app: tepada bo'limlar, katta bosh xabar, ro'yxat."""
    vaqt = lambda x: x["v"].astimezone(TZ).strftime("%H:%M") if x["v"] else ""
    meta = lambda x: f"<small>{E(x['s'])} · {vaqt(x)}</small>"
    rasm = lambda x, c: f"<img class={c} src='{E(x['r'])}' alt='' loading=lazy onerror='this.remove()'>" if x["r"] else ""
    def ochiladi(x, c):
        bosh = (rasm(x, "katta") + f"<h3>{E(x['t'])}</h3>{meta(x)}") if c == "lead" else \
               (f"<div><h3>{E(x['t'])}</h3>{meta(x)}</div>{rasm(x, 'kichik')}")
        return (f"<details class={c}><summary>{bosh}</summary><p>{E(x['m'])}</p>"
                f"<a href='{E(x['l'])}'>To'liq o'qish →</a></details>")
    def lenta(lst):
        if not lst:
            return "<div class=card>Bugun yangi xabar olinmadi.</div>"
        return ochiladi(lst[0], "lead") + "".join(ochiladi(x, "row") for x in lst[1:])
    karta = lambda ichi: f"<div class=card>{ichi}</div>"
    matn = lambda s: E(s).replace("\n", "<br>")
    arab = lambda lst: "".join(karta(f"<p class=ar dir=rtl>{a}</p><p>{E(m)}</p><small>Qur'on {r}</small>") for a, m, r in lst)
    namozlar = "".join(f"<div><small>{E(q.split(': ')[0])}</small><b>{E(q.split(': ')[1])}</b></div>"
                       for q in d["namoz"].split("\n") if ": " in q) or "<p>Bugun olib bo'lmadi.</p>"
    yurt, dunyo = (list(d["yangi"].values()) + [[], []])[:2]
    hammasi = sorted(yurt + dunyo, key=lambda x: x["v"].timestamp() if x["v"] else 0, reverse=True)
    bolimlar = [
        ("So'nggi", f"<div class=card>🌤 {E(d['obhavo'])}</div><div class=namoz>{namozlar}</div>" + lenta(hammasi[:12])),
        ("O'zbekiston", lenta(yurt)),
        ("Dunyo", lenta(dunyo)),
        ("Futbol", karta(matn(d["futbol"] or "Futbol kaliti kiritilmagan."))),
        ("Duo va oyat", arab(d["duolar"]) + "<h2>Oyatlar</h2>" + arab(d["oyatlar"])),
        ("Faktlar", "".join(karta(f"<b class=n>{i}</b> {E(f)}") for i, f in enumerate(d["faktlar"], 1))),
    ]
    menyu = "".join(f"<button onclick='och({i})'{' class=on' if i == 0 else ''}>{E(n)}</button>"
                    for i, (n, _) in enumerate(bolimlar))
    tana = "".join(f"<section{'' if i == 0 else ' hidden'}>{ichi}</section>" for i, (_, ichi) in enumerate(bolimlar))
    return f"""<!DOCTYPE html><html lang=uz><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><meta name=robots content=noindex>
<title>Ertalabki Tong</title><script src="https://telegram.org/js/telegram-web-app.js"></script><style>
:root{{--f:#f1f3f6;--k:#fff;--t:#14181f;--m:#737b87;--a:#0b63ce;--c:#e6e9ee}}
@media(prefers-color-scheme:dark){{:root{{--f:#0f1216;--k:#191e25;--t:#eceef2;--m:#98a0ac;--a:#5ea8ff;--c:#2a313b}}}}
body{{margin:0;background:var(--f);color:var(--t);font:16px/1.5 -apple-system,Roboto,"Segoe UI",sans-serif}}
header{{position:sticky;top:0;z-index:1;background:var(--k);border-bottom:1px solid var(--c)}}
.logo{{display:flex;justify-content:space-between;align-items:center;padding:10px 14px}}
.logo b{{font-size:21px;font-weight:800}}.logo b span{{color:var(--a)}}small{{color:var(--m);font-size:12px}}
nav{{display:flex;overflow-x:auto;padding:0 6px;scrollbar-width:none}}
button{{flex:none;border:0;border-bottom:3px solid transparent;background:none;color:var(--m);font:600 14px sans-serif;padding:8px 10px}}
button.on{{color:var(--a);border-color:var(--a)}}main{{max-width:640px;margin:0 auto;padding:10px}}
.card,details{{background:var(--k);border-radius:12px;padding:12px 14px;margin-bottom:8px}}
summary{{list-style:none;cursor:pointer}}summary::-webkit-details-marker{{display:none}}
h2{{font-size:17px}}h3{{margin:0 0 4px;font-size:16px;line-height:1.35}}.lead h3{{font-size:21px;font-weight:800}}
.row summary{{display:flex;gap:10px;justify-content:space-between}}
.katta{{width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:8px;margin-bottom:8px}}
.kichik{{width:92px;height:68px;object-fit:cover;border-radius:8px;flex:none}}
a{{color:var(--a);text-decoration:none;font-weight:600}}.ar{{font-size:25px;line-height:2;text-align:right}}
.namoz{{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-bottom:8px}}
.namoz div{{background:var(--k);border-radius:10px;text-align:center;padding:6px}}.namoz b{{display:block}}
.n{{color:var(--a);margin-right:6px}}</style>
<header><div class=logo><b>Ertalabki <span>Tong</span></b><small>{NOW:%d.%m.%Y} · yangilandi {NOW:%H:%M}</small></div>
<nav>{menyu}</nav></header><main>{tana}</main>
<script>window.Telegram&&Telegram.WebApp.expand();
function och(n){{document.querySelectorAll("section").forEach((s,i)=>s.hidden=i!=n);
document.querySelectorAll("button").forEach((b,i)=>b.className=i==n?"on":"");scrollTo(0,0)}}</script></html>"""

def tg(method, **data):
    data = {k: json.dumps(v) if isinstance(v, dict) else v for k, v in data.items()}
    token = os.environ.get("BOT_TOKEN")
    if not token:
        raise SystemExit("BOT_TOKEN maxfiy kaliti kiritilmagan.")
    r = urllib.request.urlopen(f"https://api.telegram.org/bot{token}/{method}",
                               urllib.parse.urlencode(data).encode(), timeout=30)
    return json.load(r)["result"]

def yubor():
    chats = [c for c in re.split(r"[\s,;]+", os.environ.get("CHAT_IDS", "")) if c]
    url = os.environ.get("PAGE_URL", "")
    if not chats or not url:
        raise SystemExit("CHAT_IDS yoki sahifa manzili yo'q.")
    url = f"{url}?d={NOW:%Y%m%d%H%M}"  # eski nusxa ochilib qolmasligi uchun
    matn = (f"🗞 Ertalabki Tong · {NOW:%d.%m.%Y}\n\n🌤 {xavfsiz(obhavo, '-')}\n\n"
            f"🕌 Namoz vaqtlari:\n{xavfsiz(namoz, '-')}")
    xatolar = 0
    for n, chat in enumerate(chats, 1):
        try:
            tg("setChatMenuButton", chat_id=chat,
               menu_button={"type": "web_app", "text": "📰 Gazeta", "web_app": {"url": url}})
            tg("sendMessage", chat_id=chat, text=matn,
               reply_markup={"inline_keyboard": [[{"text": "📰 Gazetani ochish", "web_app": {"url": url}}]]})
            print(f"{n}-odamga yuborildi")
        except Exception as e:
            xatolar += 1; print(f"{n}-odamga yuborilmadi:", getattr(e, "code", type(e).__name__))
    if xatolar:
        raise SystemExit(f"{xatolar} kishiga yuborilmadi.")

def idlar():
    """Har kimga o'z ID raqamini Telegramda yuboradi. Logga hech narsa yozilmaydi (repo ochiq)."""
    try:
        yangi = tg("getUpdates")
    except Exception as e:
        raise SystemExit(f"Telegram javob bermadi: {getattr(e, 'code', type(e).__name__)}. Tokenni tekshiring.")
    ids = {u["message"]["chat"]["id"] for u in yangi
           if u.get("message", {}).get("chat", {}).get("type") == "private"}
    for i in ids:
        try:
            tg("sendMessage", chat_id=i, text=f"Sizning ID raqamingiz: {i}")
        except Exception:
            print("Bir kishiga yuborilmadi.")
    print(f"{len(ids)} kishiga ID yuborildi." if ids else "Hech kim topilmadi. /start yozib, qayta urining.")

if __name__ == "__main__":
    buyruq = sys.argv[1] if len(sys.argv) > 1 else "sayt"
    if buyruq == "id":
        idlar()
    elif buyruq == "yubor":
        yubor()
    else:
        os.makedirs("site", exist_ok=True)
        open("site/index.html", "w", encoding="utf-8").write(sahifa(malumot()))
        print("Sahifa tayyor.")
