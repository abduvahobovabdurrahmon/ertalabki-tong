"""Ertalabki Tong: har kuni Telegramga xabar yuboradi. Faqat Python standart kutubxonasi."""
import os, json, html, re, datetime as dt, urllib.request, urllib.parse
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

def yangiliklar(urls, soni=6):
    out, seen = [], set()
    for url in urls:
        try:
            items = ET.fromstring(get(url)).iter("item")
        except Exception as e:
            print("Manba ishlamadi:", url, e); continue
        n = 0
        for it in items:
            title = (it.findtext("title") or "").strip()
            link = (it.findtext("link") or "").strip()
            matn = f"{title} {it.findtext('description') or ''} {link}"
            try:
                eski = NOW - parsedate_to_datetime(it.findtext("pubDate")) > dt.timedelta(hours=24)
            except Exception:
                eski = True
            if not title or eski or title in seen or TAQIQ.search(matn):
                continue
            seen.add(title); n += 1
            out.append(f'• <a href="{html.escape(link)}">{html.escape(title)}</a>')
            if n >= soni // len(urls): break
    return "\n".join(out)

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

def bolim(nom, fn):
    try:
        matn = fn()
    except Exception as e:
        print(nom, "xato:", e); matn = "Bugun olib bo'lmadi."
    return f"<b>{nom}</b>\n{matn}" if matn else ""

def xabar():
    k = NOW.date().toordinal()
    parts = [f"🗞 <b>Ertalabki Tong</b> · {NOW:%d.%m.%Y}",
             bolim("🌤 Toshkent ob-havosi", obhavo), bolim("🕌 Namoz vaqtlari", namoz)]
    parts += [bolim(n, lambda u=u: yangiliklar(u)) for n, u in FEEDS.items()]
    parts.append(bolim("⚽️ Futbol", futbol))
    duo = [DUOLAR[(k + i) % len(DUOLAR)] for i in range(2)]
    parts.append("<b>🤲 Duolar</b>\n" + "\n\n".join(f"{a}\n{m} (Qur'on {r})" for a, m, r in duo))
    a, m, r = OYATLAR[k % len(OYATLAR)]
    parts.append(f"<b>📖 Kun oyati</b>\n{a}\n{m} (Qur'on {r})")
    bosh = (k * 10) % len(FAKTLAR)
    f = [FAKTLAR[(bosh + i) % len(FAKTLAR)] for i in range(10)]
    parts.append("<b>💡 10 ta qiziq fakt</b>\n" + "\n".join(f"{i}. {html.escape(x, quote=False)}" for i, x in enumerate(f, 1)))
    return [p for p in parts if p]

def yubor(parts):
    bolaklar, joriy = [], ""
    for p in parts:
        if joriy and len(joriy) + len(p) > 3800:
            bolaklar.append(joriy); joriy = ""
        joriy += p + "\n\n"
    bolaklar.append(joriy)
    token = os.environ.get("BOT_TOKEN")
    chats = [c for c in re.split(r"[\s,;]+", os.environ.get("CHAT_IDS", "")) if c]
    if not token or not chats:
        if os.environ.get("GITHUB_ACTIONS"):
            raise SystemExit("BOT_TOKEN yoki CHAT_IDS maxfiy kaliti kiritilmagan.")
        print("\n".join(bolaklar)); return  # sinov rejimi
    xatolar = 0
    for n, chat in enumerate(chats, 1):  # biriga bormasa ham qolganlarga yuboriladi
        try:
            for b in bolaklar:
                data = urllib.parse.urlencode({"chat_id": chat, "text": b, "parse_mode": "HTML",
                                               "disable_web_page_preview": "true"}).encode()
                urllib.request.urlopen(f"https://api.telegram.org/bot{token}/sendMessage", data, timeout=30)
            print(f"{n}-odamga yuborildi")
        except Exception as e:
            xatolar += 1; print(f"{n}-odamga yuborilmadi:", getattr(e, "code", type(e).__name__))
    if xatolar:
        raise SystemExit(f"{xatolar} kishiga yuborilmadi.")

def idlar():
    """Botga /start bosganlarning ismi va ID raqamini chiqaradi."""
    token = os.environ.get("BOT_TOKEN")
    if not token:
        raise SystemExit("BOT_TOKEN maxfiy kaliti kiritilmagan.")
    try:
        data = json.loads(get(f"https://api.telegram.org/bot{token}/getUpdates"))
    except Exception as e:
        raise SystemExit(f"Telegram javob bermadi: {getattr(e, 'code', type(e).__name__)}. Tokenni tekshiring.")
    topildi = {}
    for u in data["result"]:
        c = u.get("message", {}).get("chat", {})
        if c.get("type") == "private":
            topildi[c["id"]] = c.get("first_name", "?")
    for i, ism in topildi.items():
        print(f"{ism}: {i}")
    if not topildi:
        print("Hech kim topilmadi. Har bir kishi botga /start yozsin, keyin qayta ishga tushiring.")
    else:
        print("CHAT_IDS uchun:", ",".join(map(str, topildi)))

if __name__ == "__main__":
    if os.environ.get("REJIM") == "id":
        idlar()
    else:
        yubor(xabar())
