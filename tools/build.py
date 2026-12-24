#!/usr/bin/env python3
"""Builds the Yallist site (GitHub Pages) from src/*.md.

    python3 tools/build.py

Writes a folder per language (index, guide, privacy, support, report; es serves both kinds of Spanish) and the root pages that send a visitor to
their language. The app opens <lang>/guide.html?device=iphone|ipad|mac#<section>, <lang>/privacy.html,
<lang>/support.html and <lang>/report.html (HelpLinks.swift) — keep those names and the guide's anchors.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
LANGS = ["en", "ru", "he", "ar", "de", "es", "fr", "pt-BR", "tr", "uk"]
RTL = {"he", "ar"}
# Languages whose cards have no upper case headings of their own.
NO_CASE = {"he", "ar"}
REPO = "https://github.com/IgorGorelik/yallist-app"
# The store page opens only after the release: set to True then, and the home page links to it.
RELEASED = True
# The Mac version is still in review: set to True when it is out, and the line names the Mac too.
MAC_RELEASED = False
STORE = "https://apps.apple.com/app/id6850260040"
PAGES = ["index", "guide", "privacy", "support", "report"]

T = {
    "en": dict(
        name="English", home="Home", guide="Guide", support="Support", privacy="Privacy", report="Report a problem",
        guide_title="Yallist Guide", contents="Contents", all_devices="All devices",
        privacy_title="Yallist Privacy Policy", support_title="Support",
        support_intro="Have a question, or did something not work? Here is how to reach the developer.",
        ask="Ask a question", ask_text="Write on GitHub Issues. Please add no personal details there: the page is public. You need a free GitHub account.",
        ask_link="Open GitHub Issues", report_text="The app showed an error? Send its report to the developer — nothing personal is in it.",
        guide_text="Every screen of the app, step by step, for iPhone, iPad and Mac.", guide_link="Open the guide",
        faq="Frequently asked questions", privacy_text="The developer collects no data. Read the", privacy_link="privacy policy",
        features="What it does", get="Free on the App Store for iPhone, iPad and Mac.", get_ios="Free on the App Store for iPhone and iPad.", mac_soon="The Mac version is coming soon.", soon="Coming soon to the App Store for iPhone, iPad and Mac. Free.",
        report_intro="Something didn't work — a list didn't sync, prices didn't download, a file didn't open? Tell us here. Every report reaches the developer, and we fix it.",
        report_how="When the app shows an error, press “Report This Error” under it: this form opens on GitHub with the app's report already filled in. Or press “Copy Report” and paste it below.",
        report_note="The report has nothing personal: the app version, the device, the language and the error text. Your report is public on GitHub, so please don't add names, list items or addresses. You need a free GitHub account to send it.",
        f_what="What happened?", f_steps="What were you doing just before?", f_report="The app's report (paste it here)",
        f_go="Open the report on GitHub", f_copy="Copy", f_copied="Copied",
        rights="© 2026 Igor Gorelik",
    ),
    "ru": dict(
        name="Русский", home="Главная", guide="Руководство", support="Поддержка", privacy="Приватность", report="Сообщить о проблеме",
        guide_title="Руководство Yallist", contents="Содержание", all_devices="Все устройства",
        privacy_title="Политика приватности Yallist", support_title="Поддержка",
        support_intro="Есть вопрос или что-то не работает? Вот как связаться с разработчиком.",
        ask="Задать вопрос", ask_text="Напишите в GitHub Issues. Пожалуйста, без личных данных: страница открыта всем. Нужна бесплатная учётная запись GitHub.",
        ask_link="Открыть GitHub Issues", report_text="Приложение показало ошибку? Отправьте её отчёт разработчику — личного в нём нет.",
        guide_text="Все экраны приложения по шагам — для iPhone, iPad и Mac.", guide_link="Открыть руководство",
        faq="Частые вопросы", privacy_text="Разработчик не собирает никаких данных. Подробнее — в", privacy_link="политике приватности",
        features="Что умеет приложение", get="Бесплатно в App Store для iPhone, iPad и Mac.", get_ios="Бесплатно в App Store для iPhone и iPad.", mac_soon="Версия для Mac скоро выйдет.", soon="Скоро в App Store для iPhone, iPad и Mac. Бесплатно.",
        report_intro="Что-то не сработало — список не синхронизировался, цены не скачались, файл не открылся? Напишите здесь. Каждый отчёт доходит до разработчика, и мы это чиним.",
        report_how="Когда приложение показывает ошибку, нажмите под ней «Сообщить об ошибке»: откроется эта форма на GitHub, и отчёт приложения в ней уже будет. Или нажмите «Скопировать отчёт» и вставьте его ниже.",
        report_note="В отчёте нет личного: версия приложения, устройство, язык и текст ошибки. Обращение на GitHub видно всем, поэтому не добавляйте имён, товаров из списков и адресов. Чтобы отправить, нужна бесплатная учётная запись GitHub.",
        f_what="Что случилось?", f_steps="Что вы делали перед этим?", f_report="Отчёт приложения (вставьте сюда)",
        f_go="Открыть обращение на GitHub", f_copy="Скопировать", f_copied="Скопировано",
        rights="© 2026 Igor Gorelik",
    ),
    "he": dict(
        name="עברית", home="ראשי", guide="מדריך", support="תמיכה", privacy="פרטיות", report="דיווח על בעיה",
        guide_title="המדריך של Yallist", contents="תוכן העניינים", all_devices="כל המכשירים",
        privacy_title="מדיניות הפרטיות של Yallist", support_title="תמיכה",
        support_intro="יש לכם שאלה או שמשהו לא עובד? כך פונים למפתח.",
        ask="לשאול שאלה", ask_text="כתבו ב‑GitHub Issues. בבקשה בלי פרטים אישיים: הדף גלוי לכולם. צריך חשבון GitHub חינמי.",
        ask_link="לפתוח את GitHub Issues", report_text="האפליקציה הציגה שגיאה? שלחו את הדוח שלה למפתח — אין בו שום דבר אישי.",
        guide_text="כל המסכים של האפליקציה, צעד אחר צעד, ל‑iPhone, ל‑iPad ול‑Mac.", guide_link="לפתוח את המדריך",
        faq="שאלות נפוצות", privacy_text="המפתח לא אוסף שום נתונים. פרטים ב", privacy_link="מדיניות הפרטיות",
        features="מה האפליקציה יודעת לעשות", get="חינם ב‑App Store ל‑iPhone, ל‑iPad ול‑Mac.", get_ios="חינם ב‑App Store ל‑iPhone ול‑iPad.", mac_soon="הגרסה ל‑Mac תצא בקרוב.", soon="בקרוב ב‑App Store ל‑iPhone, ל‑iPad ול‑Mac. חינם.",
        report_intro="משהו לא עבד — רשימה לא הסתנכרנה, מחירים לא ירדו, קובץ לא נפתח? כתבו כאן. כל דיווח מגיע למפתח, ואנחנו מתקנים.",
        report_how="כשהאפליקציה מציגה שגיאה, לחצו מתחתיה „דיווח על השגיאה”: הטופס הזה ייפתח ב‑GitHub עם הדוח של האפליקציה כבר בפנים. או לחצו „העתקת הדוח” והדביקו אותו למטה.",
        report_note="בדוח אין שום דבר אישי: גרסת האפליקציה, המכשיר, השפה ונוסח השגיאה. הפנייה ב‑GitHub גלויה לכולם, לכן אל תוסיפו שמות, פריטים מהרשימות או כתובות. כדי לשלוח צריך חשבון GitHub חינמי.",
        f_what="מה קרה?", f_steps="מה עשיתם רגע לפני?", f_report="הדוח של האפליקציה (הדביקו כאן)",
        f_go="לפתוח פנייה ב‑GitHub", f_copy="העתקה", f_copied="הועתק",
        rights="© 2026 Igor Gorelik",
    ),
}

# The languages added with 1.1 keep their strings next to the texts: src/site-<lang>.json, the same keys as "en".
for _lang in LANGS:
    if _lang not in T:
        T[_lang] = json.loads((SRC / f"site-{_lang}.json").read_text())
        assert T[_lang].keys() == T["en"].keys(), _lang

DEVICE_NAMES = {"iphone": "iPhone", "ipad": "iPad", "mac": "Mac"}

CSS = """
:root{--bg:#fdf8f3;--card:#fff;--text:#2b2118;--quiet:#7b6a5c;--acc:#d9661c;--acc2:#f29a3f;--line:#eedfd0;--chip:#fbeadb}
@media(prefers-color-scheme:dark){:root{--bg:#18130f;--card:#241c16;--text:#f5ece4;--quiet:#bba795;--acc:#f59a4b;--acc2:#f7b26a;--line:#3a2e25;--chip:#3a2a1d}}
*{box-sizing:border-box}html{color-scheme:light dark}body{margin:0;background:var(--bg);color:var(--text);font:17px/1.6 -apple-system,BlinkMacSystemFont,'Segoe UI','Helvetica Neue','Arial Hebrew','Geeza Pro',Arial,sans-serif}
header{display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between;padding:14px 20px;border-bottom:1px solid var(--line)}
header>div{display:flex;flex-wrap:wrap;gap:6px 16px;align-items:center}header a{color:var(--text);text-decoration:none}header a.on{color:var(--acc);font-weight:600}
.brand{display:flex;align-items:center;gap:8px;font-weight:700;color:var(--acc)!important;font-size:20px}.brand img{width:30px;height:30px;border-radius:7px}
.langs a{font-size:15px;color:var(--quiet)}.langs a.on{color:var(--acc)}
.shot{margin:1.2em 0}.shot img{max-width:100%;height:auto;display:block;border-radius:14px;border:1px solid var(--line)}.shot img.iphone{max-width:260px;border-radius:26px}.shot img.mac{border:0;filter:drop-shadow(0 8px 20px #0003)}
.get{font-weight:600;color:var(--acc)}.shots{display:flex;gap:16px;align-items:center;justify-content:center;margin:1.6em 0}.shots img{width:23%;border-radius:20px;border:1px solid var(--line)}.shots img.mac{width:74%;border:0;border-radius:0;filter:drop-shadow(0 8px 20px #0003)}
main{max-width:860px;margin:0 auto;padding:24px 20px 60px}h1{font-size:34px;line-height:1.2;margin:.4em 0}h2{margin-top:1.9em;scroll-margin-top:16px}h3{margin-top:1.5em}
a{color:var(--acc)}.tag{font-size:20px;color:var(--quiet)}.mut{color:var(--quiet)}
.hero{display:flex;gap:20px;align-items:center;flex-wrap:wrap}.hero img{width:112px;height:112px;border-radius:26px;box-shadow:0 8px 26px #d9661c40}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px;padding:0;list-style:none}
.cards li{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:16px}.cards b{display:block;color:var(--acc);margin-bottom:4px}
.cards li p{margin:.3em 0}
nav.toc{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:12px 20px;margin:18px 0}nav.toc ol{margin:0;padding-inline-start:22px;columns:2 220px}
.devices{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}.devices button{font:inherit;font-size:15px;padding:6px 14px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--text);cursor:pointer}
.devices button[aria-pressed=true]{background:var(--acc);border-color:var(--acc);color:#fff;font-weight:600}
.dev{border-inline-start:3px solid var(--acc2);padding-inline-start:14px;margin:12px 0}.dev>.on-dev{display:inline-block;font-size:13px;font-weight:600;color:var(--acc);letter-spacing:.02em}
.btn{display:inline-block;background:var(--chip);border-radius:8px;padding:0 7px;font-weight:600;white-space:nowrap}
code{background:var(--chip);border-radius:6px;padding:0 5px;font-size:.92em}
table{border-collapse:collapse;width:100%;margin:12px 0;font-size:15px}th,td{border:1px solid var(--line);padding:6px 10px;text-align:start}th{background:var(--card)}
hr{border:0;border-top:1px solid var(--line);margin:28px 0}
form{display:grid;gap:14px;margin:22px 0 40px;max-width:680px}label{display:grid;gap:6px;font-weight:600}
textarea{font:inherit;font-weight:400;min-height:90px;padding:10px 12px;border:1px solid var(--line);border-radius:12px;background:var(--card);color:var(--text);resize:vertical}
textarea[name=report]{font-family:ui-monospace,Menlo,monospace;font-size:13px;min-height:130px;direction:ltr;text-align:left}
.row{display:flex;flex-wrap:wrap;gap:10px}button.go,button.cp{font:inherit;font-size:16px;padding:10px 16px;border-radius:12px;cursor:pointer;border:1px solid var(--line)}
button.go{background:var(--acc);border-color:var(--acc);color:#fff;font-weight:600}button.cp{background:var(--card);color:var(--text)}
footer{color:var(--quiet);font-size:14px;text-align:center;padding:30px 20px;border-top:1px solid var(--line)}footer a{color:var(--quiet)}
[hidden]{display:none!important}
"""


def esc(s):
    return html.escape(s, quote=False)


def inline(text, link_prefix=""):
    """Markdown inline: [[btn:symbol|label]], **bold**, `code`, [text](url), bare https:// links."""
    s = esc(text)
    s = re.sub(r"\[\[btn:[^|\]]+\|([^\]]+)\]\]",
               lambda m: '<span class="btn">' + m.group(1).strip("«»„”“\"") + "</span>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)

    def link(m):
        label, url = m.group(1), m.group(2)
        if url.startswith("#"):
            url = link_prefix + url
        return f'<a href="{url}">{label}</a>'

    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)
    s = re.sub(r"(?<![\"=>])(https://[^\s<]+[^\s<.,;)])", r'<a href="\1">\1</a>', s)
    return s


def render(md, link_prefix="", device_label=None, skip_h1=True, lang=None):
    """A small markdown subset → HTML, with `<!-- devices: … -->` blocks as `.dev` divs."""
    out, para, items, kind, start, table = [], [], [], None, 1, []

    def flush():
        nonlocal para, items, kind, table
        if para:
            out.append("<p>" + "<br>".join(inline(p, link_prefix) for p in para) + "</p>")
            para = []
        if items:
            attr = f' start="{start}"' if kind == "ol" and start != 1 else ""
            out.append(f"<{kind}{attr}>" + "".join(f"<li>{inline(i, link_prefix)}</li>" for i in items) + f"</{kind}>")
            items, kind = [], None
        if table:
            rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in table]
            rows = [r for r in rows if not all(re.fullmatch(r":?-+:?", c) for c in r)]
            head, body = rows[0], rows[1:]
            out.append("<table><thead><tr>" + "".join(f"<th>{inline(c, link_prefix)}</th>" for c in head) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{inline(c, link_prefix)}</td>" for c in r) + "</tr>" for r in body)
                       + "</tbody></table>")
            table = []

    for line in md.splitlines():
        s = line.strip()
        m = re.fullmatch(r"<!--\s*devices:\s*([a-z,\s]+?)\s*-->", s)
        if m:
            flush()
            devs = [d.strip() for d in m.group(1).split(",")]
            label = " · ".join(DEVICE_NAMES[d] for d in devs)
            out.append(f'<div class="dev" data-dev="{" ".join(devs)}"><span class="on-dev">{label}</span>')
            continue
        if re.fullmatch(r"<!--\s*/devices\s*-->", s):
            flush()
            out.append("</div>")
            continue
        if not s:
            flush()
            continue
        if s.startswith("!["):  # ![text](shot:mac/main) -> shots/<lang>/mac-main.*; no such file yet: skipped
            flush()
            m = re.match(r"!\[(.*?)\]\(shot:(\w+)/([\w-]+)\)", s)
            found = sorted((ROOT / "shots" / lang).glob(f"{m[2]}-{m[3]}.*")) if m and lang else []
            if found:
                out.append(f'<p class="shot"><img class="{m[2]}" loading="lazy" src="../shots/{lang}/{found[0].name}" alt="{esc(m[1])}"></p>')
            continue
        if s.startswith("|"):
            if para or items:
                flush()
            table.append(s)
            continue
        h = re.fullmatch(r"(#{1,3})\s+(.*?)(?:\s*\{#([\w-]+)\})?", s)
        if h:
            flush()
            level = len(h.group(1))
            if level == 1 and skip_h1:
                continue
            idattr = f' id="{h.group(3)}"' if h.group(3) else ""
            out.append(f"<h{level}{idattr}>{inline(h.group(2), link_prefix)}</h{level}>")
            continue
        if s == "---":
            flush()
            out.append("<hr>")
            continue
        li = re.fullmatch(r"-\s+(.*)", s)
        oi = re.fullmatch(r"(\d+)\.\s+(.*)", s)
        if li or oi:
            if para:
                flush()
            k = "ul" if li else "ol"
            if kind and kind != k:
                flush()
            if not items and oi:
                start = int(oi.group(1))
            kind = k
            items.append((li or oi).group(li and 1 or 2))
            continue
        if items or table:
            flush()
        para.append(s)
    flush()
    return "\n".join(out)


def section(md, anchor):
    """The body of the `## … {#anchor}` section."""
    m = re.search(r"^## .*\{#" + anchor + r"\}\n(.*?)(?=^## |\Z)", md, re.S | re.M)
    return m.group(1) if m else ""


def page(lang, name, title, body, description="", script=""):
    t = T[lang]
    d = "rtl" if lang in RTL else "ltr"
    nav = "".join(
        f'<a href="{p}.html"{" class=on" if p == name else ""}>{t[k]}</a>'
        for p, k in [("index", "home"), ("guide", "guide"), ("support", "support"), ("privacy", "privacy")])
    langs = " · ".join(
        f'<a href="../{l}/{name}.html" hreflang="{l}" lang="{l}"{" class=on" if l == lang else ""}>{T[l]["name"]}</a>'
        for l in LANGS)
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="../{l}/{name}.html">' for l in LANGS)
    foot = " · ".join(f'<a href="{p}.html">{t[k]}</a>' for p, k in
                      [("guide", "guide"), ("support", "support"), ("report", "report"), ("privacy", "privacy")])
    desc = f'<meta name="description" content="{html.escape(description)}">' if description else ""
    return f"""<!DOCTYPE html><html lang="{lang}" dir="{d}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title>{desc}
<meta name="color-scheme" content="light dark"><link rel="icon" href="../icon.png"><link rel="apple-touch-icon" href="../apple-touch-icon.png">{alts}
<style>{CSS}</style></head><body>
<header><div><a class="brand" href="index.html"><img src="../icon.png" alt="">Yallist</a>{nav}</div><div class="langs">{langs}</div></header>
<main>
{body}
</main><footer>{foot}<br><span dir="ltr">{t["rights"]}</span></footer>
<script>document.querySelectorAll('.langs a').forEach(a=>a.href+=location.search+location.hash);</script>{script}
</body></html>
"""


def heading(text, lang):
    """The store description's CAPITALS as a sentence; Turkish has its own i and I."""
    if lang in NO_CASE:
        return text
    lower = (text.replace("I", "ı").replace("İ", "i") if lang == "tr" else text).lower()
    first = "İ" if lang == "tr" and lower[0] == "i" else lower[0].upper()
    out = first + lower[1:].replace("mac", "Mac").replace("iphone", "iPhone")
    if lang == "de":  # German nouns keep their capital
        out = re.sub(r"\b(liste|familie|geschäfte?|preise|gesichter|stil|anfang)\b", lambda m: m[0].capitalize(), out)
    return out


def home(lang):
    t = T[lang]
    md = (SRC / f"home-{lang}.md").read_text()
    head, desc = md.split("\n---\n", 1)
    hl = [l for l in head.strip().splitlines() if l.strip()]
    title, subtitle, promo = hl[0].lstrip("# "), hl[1], hl[2]
    chunks = [c.strip() for c in desc.strip().split("\n\n")]
    cards = []
    for c in chunks[1:]:
        lines = c.splitlines()
        cards.append(f"<li><b>{esc(heading(lines[0].strip(), lang))}</b>"
                     + "".join(f"<p>{esc(l)}</p>" for l in lines[1:]) + "</li>")
    if not RELEASED:
        get = t["soon"]
    elif MAC_RELEASED:
        get = f'<a href="{STORE}">{t["get"]}</a>'
    else:
        get = f'<a href="{STORE}">{t["get_ios"]}</a> {t["mac_soon"]}'
    body = f"""<div class="hero"><img src="../icon.png" alt="Yallist"><div><h1>{esc(title)}</h1><p class="tag">{esc(subtitle)}</p></div></div>
<p class="get">{get}</p>
<p>{esc(promo)}</p><p>{esc(chunks[0])}</p>
<div class="shots"><img class="mac" src="../shots/{lang}/mac-main.png" alt="Yallist, Mac"><img src="../shots/{lang}/iphone-list.jpg" alt="Yallist, iPhone"></div>
<h2>{t["features"]}</h2><ul class="cards">{"".join(cards)}</ul>
<p><a href="guide.html">{t["guide"]} →</a> · <a href="support.html">{t["support"]} →</a></p>"""
    return page(lang, "index", f"{title} — {subtitle}", body, promo)


GUIDE_JS = """<script>(function(){const all=['iphone','ipad','mac'];const q=new URLSearchParams(location.search);let d=q.get('device');if(!all.includes(d))d='';
function set(x){d=x;document.querySelectorAll('.dev').forEach(e=>{e.hidden=!!x&&!e.dataset.dev.split(' ').includes(x)});
document.querySelectorAll('.dev>.on-dev').forEach(e=>e.hidden=!!x);
document.querySelectorAll('.devices button').forEach(b=>b.setAttribute('aria-pressed',b.value==x));
const u=new URL(location.href);if(x)u.searchParams.set('device',x);else u.searchParams.delete('device');history.replaceState(null,'',u)}
document.querySelectorAll('.devices button').forEach(b=>b.onclick=()=>set(b.value));set(d);
function go(){if(!location.hash)return;const t=document.getElementById(decodeURIComponent(location.hash.slice(1)));if(t)t.scrollIntoView()}go();addEventListener('load',go);
document.querySelectorAll('.langs a').forEach(a=>{const u=new URL(a.href);u.search=location.search;a.href=u})})();</script>"""


def guide(lang):
    t = T[lang]
    md = (SRC / f"guide-{lang}.md").read_text()
    h2s = re.findall(r"^## (.*?)\s*\{#([\w-]+)\}", md, re.M)
    toc = "".join(f'<li><a href="#{a}">{inline(n)}</a></li>' for n, a in h2s)
    intro_end = md.index("\n## ")
    title = md.splitlines()[0].lstrip("# ").strip()
    buttons = f'<button value="">{t["all_devices"]}</button>' + "".join(
        f'<button value="{k}">{v}</button>' for k, v in DEVICE_NAMES.items())
    body = (f"<h1>{esc(title)}</h1>" + render(md[:intro_end], lang=lang)
            + f'<div class="devices" role="group">{buttons}</div>'
            + f'<nav class="toc"><b>{t["contents"]}</b><ol>{toc}</ol></nav>' + render(md[intro_end:], lang=lang))
    return page(lang, "guide", t["guide_title"], body, script=GUIDE_JS)


def privacy(lang):
    md = (SRC / f"privacy-{lang}.md").read_text()
    md = md.replace("https://igorgorelik.github.io/yallist-app/support.html", f"[{T[lang]['support']}](support.html)")
    title = md.splitlines()[0].lstrip("# ").strip()
    return page(lang, "privacy", title, f"<h1>{esc(title)}</h1>" + render(md))


def support(lang):
    t = T[lang]
    faq = section((SRC / f"guide-{lang}.md").read_text(), "faq")
    body = f"""<h1>{t["support_title"]}</h1><p class="tag">{t["support_intro"]}</p>
<ul class="cards">
<li><b>{t["ask"]}</b><p>{t["ask_text"]}</p><p><a href="{REPO}/issues">{t["ask_link"]} →</a></p></li>
<li><b>{t["report"]}</b><p>{t["report_text"]}</p><p><a href="report.html">{t["report"]} →</a></p></li>
<li><b>{t["guide"]}</b><p>{t["guide_text"]}</p><p><a href="guide.html">{t["guide_link"]} →</a></p></li>
</ul>
<h2 id="faq">{t["faq"]}</h2>
{render(faq, link_prefix="guide.html")}
<h2 id="privacy">{t["privacy"]}</h2><p>{t["privacy_text"]} <a href="privacy.html">{t["privacy_link"]}</a>.</p>"""
    return page(lang, "support", f"Yallist — {t['support_title']}", body)


REPORT_JS = """<script>(function(){const f=document.getElementById('rf');
f.onsubmit=ev=>{ev.preventDefault();const w=f.what.value.trim(),u=new URLSearchParams({template:'problem.yml',labels:'problem',
title:(w.split('\\n')[0]||'Problem').slice(0,80),what:w.slice(0,1500),steps:f.steps.value.trim().slice(0,1000),report:f.report.value.trim().slice(0,3000)});
location.href='REPO/issues/new?'+u.toString()};
const cp=document.getElementById('cp');cp.onclick=async()=>{const r=f.report;try{await navigator.clipboard.writeText(r.value);cp.textContent=cp.dataset.ok}catch(e){r.select()}};
const q=new URLSearchParams(location.search);if(q.get('report'))f.report.value=q.get('report');if(q.get('what'))f.what.value=q.get('what')})();</script>""".replace("REPO", REPO)


def report(lang):
    t = T[lang]
    body = f"""<h1>{t["report"]}</h1><p>{t["report_intro"]}</p><p>{t["report_how"]}</p><p class="mut">{t["report_note"]}</p>
<form id="rf"><label>{t["f_what"]}<textarea name="what" required></textarea></label>
<label>{t["f_steps"]}<textarea name="steps"></textarea></label>
<label>{t["f_report"]}<textarea name="report" dir="ltr"></textarea></label>
<div class="row"><button class="go" type="submit">{t["f_go"]}</button><button class="cp" type="button" id="cp" data-ok="{t["f_copied"]}">{t["f_copy"]}</button></div></form>"""
    return page(lang, "report", f"Yallist — {t['report']}", body, script=REPORT_JS)


def redirect(name):
    """Root page: send the visitor to their language's copy, keeping ?query and #anchor."""
    links = " · ".join(f'<a href="{l}/{name}.html">{T[l]["name"]}</a>' for l in LANGS)
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Yallist</title><meta name="color-scheme" content="light dark"><link rel="icon" href="icon.png">
<script>(function(){{let l='en';for(const x of (navigator.languages||[navigator.language||'en'])){{let c=x.slice(0,2).toLowerCase();
if(c=='iw')c='he';if(c=='pt')c='pt-BR';if({json.dumps(LANGS)}.includes(c)){{l=c;break}}}}location.replace(l+'/{name}.html'+location.search+location.hash)}})();</script>
<style>body{{font:17px/1.6 -apple-system,system-ui,sans-serif;text-align:center;padding:60px 20px}}a{{color:#d9661c}}@media(prefers-color-scheme:dark){{body{{background:#18130f;color:#f5ece4}}a{{color:#f59a4b}}}}</style></head>
<body><p><img src="icon.png" alt="" width="72" height="72" style="border-radius:16px"></p><p><b>Yallist</b></p><p>{links}</p></body></html>
"""


def main():
    for lang in LANGS:
        d = ROOT / lang
        d.mkdir(exist_ok=True)
        for name, fn in [("index", home), ("guide", guide), ("privacy", privacy), ("support", support), ("report", report)]:
            (d / f"{name}.html").write_text(fn(lang))
    for name in PAGES:
        (ROOT / f"{name}.html").write_text(redirect(name))


if __name__ == "__main__":
    main()
