#!/usr/bin/env python3
"""Ertalabki Tong: a morning newspaper (static page + Telegram mini app).

python3 bot.py sayt    build site/ with fresh news in Uzbek, Russian and English
python3 bot.py yubor   set the bot menu button and send the morning message
python3 bot.py id      tell everyone who pressed /start their chat ID
Standard library only.
"""
import html, json, os, re, shutil, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

NOW = datetime.now(timezone(timedelta(hours=5)))
LANGS = ("uz", "ru", "en")
UA = "Mozilla/5.0 (compatible; ErtalabkiTong/2.0; +https://github.com/abduvahobovabdurrahmon/ertalabki-tong)"

# (source name, RSS address, default section). Add or remove lines freely.
FEEDS = {
    "uz": [
        ("Gazeta.uz", "https://www.gazeta.uz/oz/rss/", "uz"),
        ("Kun.uz", "https://kun.uz/news/rss", "uz"),
        ("Daryo", "https://daryo.uz/feed/", "uz"),
        ("BBC O'zbek", "https://feeds.bbci.co.uk/uzbek/rss.xml", "world"),
        ("Championat.asia", "https://championat.asia/oz/news/rss", "sport"),
    ],
    "ru": [
        ("Газета.uz", "https://www.gazeta.uz/ru/rss/", "uz"),
        ("Kun.uz", "https://kun.uz/news/rss?lang=ru", "uz"),
        ("Spot", "https://www.spot.uz/ru/rss/", "uz"),
        ("UPL", "https://upl.uz/rss.xml", "uz"),
        ("BBC", "https://feeds.bbci.co.uk/russian/rss.xml", "world"),
        ("DW", "https://rss.dw.com/rdf/rss-ru-all", "world"),
        ("Чемпионат", "https://www.championat.com/rss/news/", "sport"),
    ],
    "en": [
        ("Gazeta.uz", "https://www.gazeta.uz/en/rss/", "uz"),
        ("Kun.uz", "https://kun.uz/en/news/rss", "uz"),
        ("BBC", "https://feeds.bbci.co.uk/news/world/rss.xml", "world"),
        ("Al Jazeera", "https://www.aljazeera.com/xml/rss/all.xml", "world"),
        ("DW", "https://rss.dw.com/rdf/rss-en-all", "world"),
        ("BBC Education", "https://feeds.bbci.co.uk/news/education/rss.xml", "edu"),
        ("The PIE News", "https://thepienews.com/feed/", "edu"),
        ("BBC Sport", "https://feeds.bbci.co.uk/sport/football/premier-league/rss.xml", "sport:fb"),
        ("BBC F1", "https://feeds.bbci.co.uk/sport/formula1/rss.xml", "sport:f1"),
        ("BBC Hockey", "https://feeds.bbci.co.uk/sport/ice-hockey/rss.xml", "sport:hk"),
        ("BBC Sport+", "https://feeds.bbci.co.uk/sport/rss.xml", "sport"),
    ],
}

AP = "[ʻ'‘’`ʼ]?"
UZB = re.compile(rf"(?i)\b(o{AP}zbek|uzbek|toshkent|tashkent|samar[qk]and|buxoro|bukhara|andij[ao]n|farg{AP}ona|fergana|"
                 r"namangan|xorazm|khorezm|qashqadaryo|surxondaryo|jizzax|sirdaryo|navoiy|qoraqalpog|karakalpak|nukus|"
                 r"mirziyo|mirziya|узбек|ташкент|самарканд|бухар|андижан|ферган|наманган|хорезм|кашкадар|сурхандар|"
                 r"джизак|сырдар|каракалпак|нукус|мирзиё)")
FOREIGN = re.compile(r"(?i)\b(aqsh|rossiya|xitoy|ukraina|isroil|eron|turkiya|yevropa|g.azo\b|jahon|dunyo|сша|росси|"
                     r"кита[йе]|украин|израил|газ[аеу]\b|иран|турци|европ|мир[еа]?\b|world\b)")
TAGS = {k: re.compile("(?i)" + v) for k, v in {
    "politics": r"siyos|prezident|hukumat|parlament|senat\b|saylov|vazir|politic|president|government|election|"
                r"parliament|minister|полит|президент|правительств|парламент|выбор|министр|сенат",
    "islam": r"islom|musulmon|masjid|\bhaj(?!m)|\bumra\b|ramazon|qur.on|\bislam|muslim|mosque|ramadan|quran|\beid\b|"
             r"ислам|мусульман|мечет|хадж|рамадан|коран",
    "edu": r"universitet|talaba|ta.lim|maktab|\bgrant|stipendiya|ielts|abituriyent|universit|student|scholarship|"
           r"school|education|admission|университет|студент|образован|школ|\bгрант|стипенди|абитуриент",
    "sport": r"futbol|\bsport|chempionat|olimpiad|football|soccer|championship|olympic|футбол|\bспорт|чемпионат|олимпи",
}.items()}
# Family newspaper: anything matching this is dropped.
BAD = re.compile(r"(?i)\b(porn|erotic|erotik|sex|seks(?!iya|tet|tant)|nude|nudity|naked|prostitu|onlyfans|rape[sd]?\b|"
                 r"raping|rapist|intim(?!id)|fahsh|behayo|yalang.och|zo.rla[sn]|порн|эрот|секс(?!тет|тант)|обнаж|"
                 r"голы[хмй]\b|проститу|изнасил|насилова|интим(?!ид)|фахш|бесстыд)")
REPORT = re.compile(r"(?i)reportaj|репортаж|tahlil|анализ|analysis|explain|feature|intervyu|интервью|interview")


KINDS = {k: re.compile("(?i)" + v) for k, v in {
    "f1": r"formula.?1|формул|\bf1\b|ф-1|гран.при|grand prix|ferstappen|verstappen|ферстаппен|hamilton|хэмилтон|ferrari|феррари|mclaren|макларен",
    "hk": r"hockey|xokkey|хокке|\bnhl\b|нхл|\bкхл\b|овечкин|ovechkin",
    "fb": r"futbol|football|soccer|футбол|premier league|premyer|апл\b|la liga|serie a|bundesliga|chempionlar|лига чемпионов|"
          r"arsenal|арсенал|liverpool|ливерпул|chelsea|челси|manchester|манчестер|barcelona|барселона|\breal\b|реал|husanov|хусанов",
}.items()}


def get(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(6_000_000)


def clean(s, n=0):
    s = re.sub(r"(?s)<(script|style).*?</\1>|<[^>]+>", " ", html.unescape(s or ""))
    s = " ".join(html.unescape(s).split())
    if n and len(s) > n:
        s = s[:n].rsplit(" ", 1)[0].rstrip(",.;:–- ") + "…"
    return s


def https(u):
    u = (u or "").strip()
    if u.startswith("//"):
        u = "https:" + u
    if u.startswith("http://"):
        u = "https://" + u[7:]
    return u if u.startswith("https://") and not any(c in u for c in " \"'<>") else ""


def when(s):
    s = (s or "").strip()
    for f in (parsedate_to_datetime, lambda x: datetime.fromisoformat(x.replace("Z", "+00:00"))):
        try:
            d = f(s)
            return d if d.tzinfo else d.replace(tzinfo=NOW.tzinfo)
        except Exception:
            pass
    return None


def parse(data):
    """Yields items from RSS 2.0, RDF or Atom."""
    local = lambda tag: tag.rsplit("}", 1)[-1].lower()
    for el in ET.fromstring(data).iter():
        if local(el.tag) not in ("item", "entry"):
            continue
        it = {"title": "", "link": "", "desc": "", "full": "", "date": "", "img": "", "cats": []}
        for c in el.iter():
            if c is el:
                continue
            k, text, u = local(c.tag), (c.text or "").strip(), c.get("url", "")
            if k == "title" and not it["title"]:
                it["title"] = text
            elif k == "link" and not it["link"]:
                it["link"] = text or (c.get("href", "") if c.get("rel", "alternate") == "alternate" else "")
            elif k in ("description", "summary") and not it["desc"]:
                it["desc"] = text
            elif k in ("encoded", "content", "full-text") and text:
                it["full"] = it["full"] or text
            elif k in ("pubdate", "date", "published", "updated") and not it["date"]:
                it["date"] = text
            elif k == "category":
                it["cats"].append(text or c.get("term", ""))
            if u and not it["img"] and k in ("enclosure", "thumbnail", "content"):
                if (k == "thumbnail" or c.get("type", "").startswith("image") or c.get("medium") == "image"
                        or re.search(r"(?i)\.(jpe?g|png|webp)(\?|$)", u)):
                    it["img"] = u
        if not it["img"]:
            m = re.search(r"""<img[^>]+src=["']([^"']+)""", it["desc"] + it["full"])
            it["img"] = html.unescape(m.group(1)) if m else ""
        yield it


def mix(items, n):
    """Newest n items, taking turns between sources so one outlet cannot fill the page."""
    by = {}
    for x in items:
        by.setdefault(x["m"], []).append(x)
    out = []
    while by and len(out) < n:
        for k in list(by):
            out.append(by[k].pop(0))
            if not by[k]:
                del by[k]
    return sorted(out[:n], key=lambda x: -x["ts"])


def collect(lang):
    items, status, seen = [], [], set()
    for name, url, default in FEEDS[lang]:
        got = 0
        try:
            for it in parse(get(url)):
                title, link = clean(it["title"]), https(it["link"])
                summary, full = clean(it["desc"] or it["full"]), clean(it["full"])
                cats = " ".join(it["cats"])
                if not title or not link or BAD.search(f"{title} {summary} {full[:1500]} {cats}"):
                    continue
                d = when(it["date"]) or NOW
                key = re.sub(r"\W", "", title.lower())[:60]
                if NOW - d > timedelta(days=7) or key in seen:
                    continue
                seen.add(key)
                head = f"{title} {cats}"
                section = ("sport" if default.startswith("sport") else "edu" if default == "edu" else "uz" if UZB.search(head)
                           else "world" if FOREIGN.search(head) else default)
                text = f"{head} {summary}"
                items.append({
                    "t": title[:250], "s": clean(summary, 280), "l": link, "m": name, "r": https(it["img"]),
                    "v": d.isoformat(timespec="minutes"), "ts": d.timestamp(), "sec": section,
                    "g": [g for g, rx in TAGS.items() if rx.search(text)],
                    "k": default.partition(":")[2] or next((k for k, rx in KINDS.items() if rx.search(head)), "ot"),
                    "rep": section not in ("edu", "sport") and bool(REPORT.search(head) or len(full or summary) > 900),
                    "len": len(full or summary)})
                got += 1
        except Exception as e:
            print(f"::warning::{lang} {name}: {type(e).__name__} {getattr(e, 'code', '')}")
        status.append({"n": name, "k": got})
    items.sort(key=lambda x: -x["ts"])

    def bucket(sec, n=45):
        a = [x for x in items if x["sec"] == sec]
        recent = [x for x in a if NOW.timestamp() - x["ts"] < 3 * 86400]
        return mix(recent if len(recent) >= 20 else a, n)

    report = sorted((x for x in items if x["rep"]), key=lambda x: (bool(x["r"]), x["ts"]), reverse=True)[:14]
    longest = sorted((x for x in items if not x["rep"] and x["sec"] not in ("edu", "sport") and x["r"] and x["len"] >= 120),
                     key=lambda x: -x["len"])
    report += longest[:max(0, 8 - len(report))]
    edu = mix([x for x in items if x["sec"] == "edu" or "edu" in x["g"]], 30)
    sport = [x for x in items if x["sec"] == "sport" or "sport" in x["g"]]
    sport = [x for k in ("fb", "f1", "hk", "ot") for x in mix([s for s in sport if s["k"] == k], 20)]
    data = {"updated": NOW.isoformat(timespec="minutes"), "uz": bucket("uz"), "world": bucket("world"),
            "edu": edu, "report": report, "sport": sport, "sources": status}
    return data


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))


ESPN = "https://site.api.espn.com/apis"
LEAGUES = ("eng.1", "esp.1", "ita.1", "ger.1", "fra.1")


def attempt(name, make, fallback):
    try:
        return make()
    except Exception as e:
        print(f"::warning::sport {name}: {type(e).__name__} {getattr(e, 'code', '')}")
        return fallback


def standings(path):
    j = json.loads(get(f"{ESPN}/v2/sports/{path}/standings"))
    groups = []
    for g in j.get("children") or [j]:
        rows = []
        for e in g["standings"]["entries"]:
            s = {x.get("name"): x.get("displayValue", "") for x in e["stats"]}
            rows.append({"n": e["team"].get("shortDisplayName") or e["team"]["displayName"], "p": s.get("gamesPlayed"),
                         "w": s.get("wins"), "d": s.get("ties"), "l": s.get("losses"), "ot": s.get("otLosses"),
                         "gd": s.get("pointDifferential"), "pts": s.get("points")})
        rows.sort(key=lambda r: (float(r["pts"] or 0), float(str(r["gd"] or 0).replace("+", ""))), reverse=True)
        groups.append({"g": g.get("name", ""), "rows": rows})
    return groups


def scores(path):
    span = f"{NOW - timedelta(days=3):%Y%m%d}-{NOW + timedelta(days=4):%Y%m%d}"
    out = []
    for e in json.loads(get(f"{ESPN}/site/v2/sports/{path}/scoreboard?dates={span}")).get("events", []):
        side = {c["homeAway"]: c for c in e["competitions"][0]["competitors"]}
        out.append({"d": e["date"], "s": e["status"]["type"]["state"], "c": e["status"].get("displayClock", ""),
                    "h": side["home"]["team"]["shortDisplayName"], "a": side["away"]["team"]["shortDisplayName"],
                    "hs": side["home"].get("score"), "as": side["away"].get("score")})
    return out


def formula1():
    api = lambda p: json.loads(get(f"https://api.jolpi.ca/ergast/f1/{p}.json"))["MRData"]
    races = api("current")["RaceTable"]["Races"]
    season, lists = "current", api("current/driverstandings")["StandingsTable"]["StandingsLists"]
    if not lists:  # the new season has not started: show last year's final tables
        season = str(NOW.year - 1)
        lists = api(f"{season}/driverstandings")["StandingsTable"]["StandingsLists"]
    teams = api(f"{season}/constructorstandings")["StandingsTable"]["StandingsLists"]
    last = api(f"{season}/last/results")["RaceTable"]["Races"]
    name = lambda d: f"{d['givenName']} {d['familyName']}"
    return {"season": lists[0]["season"],
            "races": [{"name": r["raceName"], "date": r["date"]} for r in races],
            "drivers": [[x.get("position", "-"), name(x["Driver"]), x["Constructors"][-1]["name"], x["points"]]
                        for x in lists[0]["DriverStandings"]],
            "teams": [[x.get("position", "-"), x["Constructor"]["name"], x["points"]]
                      for x in teams[0]["ConstructorStandings"]],
            "last": {"name": last[0]["raceName"], "rows": [[x["position"], name(x["Driver"]), x["Constructor"]["name"],
                     x["points"]] for x in last[0]["Results"][:10]]} if last else None}


def sport_data():
    tables = {c: attempt(c, lambda c=c: standings(f"soccer/{c}")[0]["rows"], []) for c in LEAGUES}
    games = {c: attempt(c, lambda c=c: scores(f"soccer/{c}"), []) for c in LEAGUES}
    games["nhl"] = attempt("nhl", lambda: scores("hockey/nhl"), [])
    return {"tables": tables, "scores": games, "nhl": attempt("nhl table", lambda: standings("hockey/nhl"), []),
            "f1": attempt("f1", formula1, None)}


def sayt():
    os.makedirs("site/data", exist_ok=True)
    for f in ("index.html", "content.js", "extra.js"):
        shutil.copy(f, "site/" + f)
    for lang in LANGS:
        d = collect(lang)
        save(f"site/data/{lang}.json", d)
        print(f"{lang}: O'zbekiston {len(d['uz'])}, jahon {len(d['world'])}, ta'lim {len(d['edu'])}, "
              f"reportaj {len(d['report'])} | " + ", ".join(f"{s['n']}={s['k']}" for s in d["sources"]))
    try:
        cbu = json.loads(get("https://cbu.uz/uz/arkhiv-kursov-valyut/json/"))
        save("site/data/rates.json", [{"c": x["Ccy"], "r": x["Rate"], "d": x["Diff"], "date": x["Date"]}
                                      for x in cbu if x["Ccy"] in ("USD", "EUR", "RUB")])
    except Exception as e:
        print("::warning::valyuta kursi:", type(e).__name__)
    save("site/data/sport.json", sport_data())
    print("Sahifa tayyor.")


MSG = {
    "uz": {"hi": "Xayrli tong! ☀️", "city": "Toshkent", "prayer": "Namoz vaqtlari", "top": "Bugungi bosh xabarlar",
           "btn": "📰 Gazetani ochish", "menu": "📰 Gazeta", "short": "Har tong yangi, jonli gazeta ☀️",
           "about": "Ertalabki Tong — jonli tonggi gazeta: xabarlar, ob-havo, namoz vaqtlari, Qur'on, zikr. "
                    "Menyudagi «Gazeta» tugmasini bosing.",
           "names": ["Bomdod", "Quyosh", "Peshin", "Asr", "Shom", "Xufton"],
           "sky": ["ochiq", "bulutli", "tuman", "yomg'ir", "qor", "momaqaldiroq"]},
    "ru": {"hi": "Доброе утро! ☀️", "city": "Ташкент", "prayer": "Время намаза", "top": "Главное за утро",
           "btn": "📰 Открыть газету", "menu": "📰 Газета", "short": "Каждое утро — живая газета ☀️",
           "about": "Ertalabki Tong — живая утренняя газета: новости, погода, намаз, Коран, зикр. "
                    "Нажмите кнопку «Газета» в меню.",
           "names": ["Фаджр", "Восход", "Зухр", "Аср", "Магриб", "Иша"],
           "sky": ["ясно", "облачно", "туман", "дождь", "снег", "гроза"]},
    "en": {"hi": "Good morning! ☀️", "city": "Tashkent", "prayer": "Prayer times", "top": "This morning's headlines",
           "btn": "📰 Open the newspaper", "menu": "📰 Paper", "short": "A living newspaper every morning ☀️",
           "about": "Ertalabki Tong — a living morning newspaper: news, weather, prayer times, Quran, dhikr. "
                    "Tap the menu button.",
           "names": ["Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha"],
           "sky": ["clear", "cloudy", "fog", "rain", "snow", "thunderstorm"]},
}


def weather_line(m):
    q = urllib.parse.urlencode({"latitude": 41.3111, "longitude": 69.2797, "forecast_days": 1, "timezone": "Asia/Tashkent",
                                "daily": "weather_code,temperature_2m_max,temperature_2m_min"})
    d = json.loads(get(f"https://api.open-meteo.com/v1/forecast?{q}"))["daily"]
    c = d["weather_code"][0]
    i = 0 if c <= 1 else 1 if c <= 3 else 2 if c <= 48 else 5 if c >= 95 else 4 if 71 <= c <= 77 or c in (85, 86) else 3
    return (f"{m['city']}: {round(d['temperature_2m_min'][0])}…{round(d['temperature_2m_max'][0])}°C, {m['sky'][i]}")


def prayer_line(m):
    q = urllib.parse.urlencode({"latitude": 41.3111, "longitude": 69.2797, "method": 99, "methodSettings": "15,null,15",
                                "school": 1, "tune": "0,-3,0,0,0,3,0,0,0", "timezonestring": "Asia/Tashkent"})
    t = json.loads(get(f"https://api.aladhan.com/v1/timings/{NOW:%d-%m-%Y}?{q}"))["data"]["timings"]
    keys = ["Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha"]
    return " · ".join(f"{n} {t[k][:5]}" for n, k in zip(m["names"], keys))


def message(lang):
    m = MSG[lang]
    lines = [f"🗞 <b>Ertalabki Tong</b> · {NOW:%d.%m.%Y}", m["hi"]]
    for make in (lambda: "\n🌤 " + weather_line(m), lambda: f"\n🕌 <b>{m['prayer']}</b>\n{prayer_line(m)}"):
        try:
            lines.append(make())
        except Exception as e:
            print("::warning::xabar:", type(e).__name__)
    try:
        with open(f"site/data/{lang}.json", encoding="utf-8") as f:
            d = json.load(f)
        top = d["uz"][:3] + d["world"][:2]
        if top:
            lines.append(f"\n📰 <b>{m['top']}</b>\n" + "\n".join(
                f'• <a href="{html.escape(x["l"])}">{html.escape(x["t"])}</a>' for x in top))
    except OSError:
        pass
    return "\n".join(lines)


def tg(method, **data):
    token = os.environ.get("BOT_TOKEN")
    if not token:
        raise SystemExit("BOT_TOKEN maxfiy kaliti kiritilmagan.")
    data = {k: json.dumps(v) if isinstance(v, dict) else v for k, v in data.items()}
    r = urllib.request.urlopen(f"https://api.telegram.org/bot{token}/{method}",
                               urllib.parse.urlencode(data).encode(), timeout=30)
    return json.load(r)["result"]


def quiet(method, **data):
    try:
        tg(method, **data)
    except Exception as e:
        print(f"::warning::{method}: {getattr(e, 'code', type(e).__name__)}")


def yubor():
    url = os.environ.get("PAGE_URL", "")
    if not url:
        raise SystemExit("Sahifa manzili (PAGE_URL) yo'q.")
    link = lambda lang: f"{url}?lang={lang}&d={NOW:%Y%m%d%H%M}"
    # Everybody who opens the bot gets the newspaper button.
    quiet("setChatMenuButton", menu_button={"type": "web_app", "text": "📰 Gazeta", "web_app": {"url": url}})
    for lang, code in (("en", ""), ("uz", "uz"), ("ru", "ru")):
        quiet("setMyDescription", description=MSG[lang]["about"], language_code=code)
        quiet("setMyShortDescription", short_description=MSG[lang]["short"], language_code=code)

    # CHAT_IDS: "123456789", "123456789:ru", "@mychannel:en" separated by commas or spaces
    chats = [c for c in re.split(r"[\s,;]+", os.environ.get("CHAT_IDS", "")) if c]
    if not chats:
        print("CHAT_IDS bo'sh: faqat menyu tugmasi sozlandi, xabar yuborilmadi.")
        return
    texts, errors = {}, 0
    for n, entry in enumerate(chats, 1):
        chat, _, lang = entry.partition(":")
        lang = lang if lang in LANGS else "uz"
        private = chat.isdigit()  # web_app buttons work only in private chats
        button = {"text": MSG[lang]["btn"]}
        button.update({"web_app": {"url": link(lang)}} if private else {"url": link(lang)})
        try:
            if private:
                quiet("setChatMenuButton", chat_id=chat, menu_button={
                    "type": "web_app", "text": MSG[lang]["menu"], "web_app": {"url": link(lang)}})
            texts[lang] = texts.get(lang) or message(lang)
            tg("sendMessage", chat_id=chat, text=texts[lang], parse_mode="HTML",
               link_preview_options={"is_disabled": True}, reply_markup={"inline_keyboard": [[button]]})
            print(f"{n}-odamga yuborildi")
        except Exception as e:
            errors += 1
            print(f"{n}-odamga yuborilmadi:", getattr(e, "code", type(e).__name__))
    if errors:
        raise SystemExit(f"{errors} kishiga yuborilmadi.")


def idlar():
    """Sends each /start user their own ID. Nothing personal is logged (the repo is public)."""
    try:
        updates = tg("getUpdates")
    except Exception as e:
        raise SystemExit(f"Telegram javob bermadi: {getattr(e, 'code', type(e).__name__)}. Tokenni tekshiring.")
    ids = {u["message"]["chat"]["id"] for u in updates
           if u.get("message", {}).get("chat", {}).get("type") == "private"}
    for i in ids:
        quiet("sendMessage", chat_id=i, text=f"ID: {i}\n\nCHAT_IDS: {i}:uz  /  {i}:ru  /  {i}:en")
    print(f"{len(ids)} kishiga ID yuborildi." if ids else "Hech kim topilmadi. /start yozib, qayta urining.")


if __name__ == "__main__":
    {"id": idlar, "yubor": yubor}.get(sys.argv[1] if len(sys.argv) > 1 else "sayt", sayt)()
