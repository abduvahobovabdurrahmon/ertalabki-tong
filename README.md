# 🗞 Ertalabki Tong — a living morning newspaper

An open-source newspaper for the first minutes of your day, in **Uzbek, Russian and English**.
It runs as a website and as a Telegram mini app, for free, on GitHub Pages and GitHub Actions. No server.

**Read it:** https://abduvahobovabdurrahmon.github.io/ertalabki-tong/

## Inside
- News from Uzbekistan and the world, reportages, education
- Animated weather for any city, prayer times with countdown
- Quran surahs with pronunciation and recitation, duas, a hadith of the day
- Dhikr (tasbih) counter
- Sport: football tables and matches, Formula 1, NHL hockey
- A daily 5-question quiz; chess and checkers against a bot; Spy and Mafia with an invite link
- illustrated "wonders", a family film every day

## Start your own edition (about 10 minutes)
1. In Telegram open [@BotFather](https://t.me/BotFather), send `/newbot`, copy the token.
2. **Fork** this repository (keep it public).
3. *Settings → Secrets and variables → Actions → New repository secret*: `BOT_TOKEN` = your token.
4. *Settings → Pages → Source*: **GitHub Actions**.
5. *Actions* tab → enable workflows → **Ertalabki Tong** → *Run workflow* (`yubor`).
6. Open your bot in Telegram and tap the menu button.

**Daily message (optional).** Press `/start` in your bot, run the workflow with `id`; the bot replies with your ID.
Add the secret `CHAT_IDS`, for example `123456789:uz, 987654321:ru, @mychannel:en`.

Never put the token or anyone's chat ID into the code: the repository is public.

GitHub may start scheduled runs late, and it pauses schedules after 60 days without repository activity
(re-enable them on the *Actions* tab).

## Change it
| What | Where |
|---|---|
| News sources, content filter, morning message | `bot.py` |
| Translations, hadiths, duas, surahs, facts, films, links | `content.js` |
| Design and sections | `index.html` |
| Sport, quiz questions, games | `extra.js` |
| Delivery time (UTC) | `.github/workflows/daily.yml` |

## Sources and fair use
Headlines and short summaries link to their publishers; full articles are read on the publisher's site.
Check each publisher's reuse terms before running a public edition.
Data: Open-Meteo, Aladhan, AlQuran Cloud / Islamic Network, ESPN (unofficial public feed), Jolpica F1, Wikipedia, CBU.

Pronunciation guides and translations in `content.js` need review by knowledgeable readers. Corrections are welcome.

## O'zbekcha
Tongingizni boshlaydigan ochiq kodli gazeta. O'z nashringizni ochish uchun yuqoridagi 6 qadamni bajaring.
Token va ID raqamlarni faqat *Secrets* bo'limiga yozing.

## По-русски
Открытая утренняя газета. Чтобы запустить свой выпуск, выполните 6 шагов выше.
Токен и ID храните только в *Secrets*.

## License
[MIT](LICENSE) for the code. News, Quran translations, audio and images belong to their owners.
