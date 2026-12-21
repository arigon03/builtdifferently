"""Built Differently v2: baut index.html, en/index.html, sq/index.html aus werkstatt/texte.py.

Aufruf aus dem Repo-Ordner:
  python3 werkstatt/seite.py            -> schreibt die echten Seiten (live-Pfade, mit Tracking)
  python3 werkstatt/seite.py vorschau D  -> schreibt eine Vorschau nach Ordner D (relative Pfade, ohne Tracking)
"""
import html, json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from texte import T, REELS

SITE = "https://builtdifferently.ch/"
MAIL = "builtdifferently.book@gmail.com"
V = "2"  # Cache-Version für CSS-freie Seite (Bilder tragen eigene Namen)
REEL_ALT = json.load(open(os.path.join(os.path.dirname(__file__), "reels_alt.json"), encoding="utf-8"))


def e(s):
    return html.escape(s, quote=True)


def fmt_views(n, lang):
    if n >= 1_000_000:
        m = f"{n / 1e6:.1f}"
        return {"de": m.replace(".", ",") + " Mio.", "en": m + "M", "sq": m.replace(".", ",") + " milionë"}[lang]
    k = n / 1000
    ks = f"{k:.0f}" if k == int(k) else f"{k:.1f}"
    return {"de": ks.replace(".", ",") + " Tsd.", "en": ks + "K", "sq": ks.replace(".", ",") + " mijë"}[lang]


CSS = r"""
@font-face{font-family:PF;src:url(%(F)splayfair-600.woff2) format("woff2");font-weight:600;font-style:normal;font-display:swap}
@font-face{font-family:OS;src:url(%(F)soswald-500.woff2) format("woff2");font-weight:500;font-style:normal;font-display:swap}
:root{--bg:#0A0A0B;--bg2:#131315;--line:#29292D;--text:#F1EBDF;--soft:#CEC6B6;--muted:#968F82;--gold:#C9A227;--gold2:#DDB945;--g:max(20px,env(safe-area-inset-left,0px));--gr:max(20px,env(safe-area-inset-right,0px));--max:1120px;color-scheme:dark}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%%;text-size-adjust:100%%}
body{margin:0;background:var(--bg);color:var(--text);font:400 17px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
img{max-width:100%%;height:auto;display:block}
a{color:inherit}
p{margin:0}
h1,h2,h3{margin:0;font-family:PF,Georgia,"Times New Roman",serif;font-weight:600;letter-spacing:-.005em;text-wrap:balance}
h1{font-size:clamp(30px,8.3vw,60px);line-height:1.07}
h2{font-size:clamp(28px,7vw,46px);line-height:1.1}
.wrap{max-width:var(--max);margin:0 auto;padding-left:var(--g);padding-right:var(--gr)}
.lbl{font:500 12px/1.3 OS,"Arial Narrow",Arial,sans-serif;letter-spacing:.18em;text-transform:uppercase;color:var(--gold)}
.sub{color:var(--soft);font-size:17px;max-width:60ch}
.skip{position:absolute;left:-999px;top:8px;background:var(--gold);color:#000;padding:10px 14px;z-index:99}
.skip:focus{left:8px}
.btn{display:flex;align-items:center;justify-content:center;gap:12px;min-height:58px;padding:0 26px;background:var(--gold);color:#0A0A0B;font:500 16px/1.1 OS,"Arial Narrow",Arial,sans-serif;letter-spacing:.14em;text-transform:uppercase;text-decoration:none;border-radius:3px;box-shadow:0 10px 28px rgba(201,162,39,.25);transition:background .15s ease,transform .1s ease;-webkit-tap-highlight-color:transparent}
.btn:hover{background:var(--gold2)}
.btn:active{transform:translateY(1px)}
.btn:focus-visible,a:focus-visible,summary:focus-visible{outline:2px solid var(--gold2);outline-offset:3px}
.btn i{font-style:normal;font-family:system-ui,sans-serif;letter-spacing:0}
.buy{display:grid;gap:9px;margin-top:22px;max-width:460px}
.buy__sub{font-size:14px;color:var(--muted);text-align:center}
.ticks{list-style:none;margin:20px 0 0;padding:0;display:grid;gap:9px}
.ticks li{display:flex;gap:11px;align-items:flex-start;font-size:15px;line-height:1.4;color:var(--soft)}
.ck{flex:none;width:18px;height:18px;margin-top:1px;border:1px solid var(--gold);border-radius:50%%;position:relative}
.ck::after{content:"";position:absolute;left:5px;top:4px;width:6px;height:3.5px;border-left:1.6px solid var(--gold);border-bottom:1.6px solid var(--gold);transform:rotate(-45deg)}
/* Kopf */
.top{display:flex;align-items:center;justify-content:space-between;height:58px}
.mark{font:500 13px/1 OS,"Arial Narrow",Arial,sans-serif;letter-spacing:.34em;text-decoration:none;color:var(--text)}
.langs{display:flex;gap:4px}
.langs a{font:500 12px/1 OS,"Arial Narrow",Arial,sans-serif;letter-spacing:.14em;color:var(--muted);text-decoration:none;padding:12px 7px}
.langs a[aria-current]{color:var(--gold)}
/* Hero */
.hero__media{position:relative;height:clamp(220px,40vh,440px)}
@supports (height:1svh){.hero__media{height:clamp(220px,40svh,440px)}}
.hero__media picture,.hero__media .ph{display:block;width:100%%;height:100%%}
.hero__media .ph{object-fit:cover;object-position:40%% 36%%}
.hero__media::after{content:"";position:absolute;inset:0;pointer-events:none;background:linear-gradient(180deg,rgba(10,10,11,.2) 0%%,rgba(10,10,11,0) 20%%,rgba(10,10,11,0) 48%%,rgba(10,10,11,.78) 80%%,var(--bg) 100%%)}
.who{position:absolute;z-index:2;left:var(--g);bottom:20px;font:500 11px/1.2 OS,"Arial Narrow",Arial,sans-serif;letter-spacing:.2em;text-transform:uppercase;color:var(--soft)}
.phone{position:absolute;z-index:3;right:var(--gr);bottom:78px;height:min(176px,calc(100%% - 100px));aspect-ratio:86/176;padding:6px;background:#050506;border:1px solid #3B3B40;border-radius:19px;box-shadow:0 22px 44px rgba(0,0,0,.65),0 0 0 1px rgba(201,162,39,.12);transform:rotate(4deg)}
.phone__s{height:100%%;border-radius:13px;background:#101012;display:flex;align-items:center;overflow:hidden}
.hero__media .phone__s picture{height:auto;width:100%%}.phone__s img{width:100%%}
.hero__text{position:relative;z-index:2;margin-top:-64px;padding-bottom:44px}
.hero h1{margin-top:10px}
.lead{margin-top:14px;font-size:18px;line-height:1.5;color:var(--soft);max-width:34em}
/* Abschnitte */
.sec{padding:68px 0;border-top:1px solid var(--line)}
.hd{display:grid;gap:12px;max-width:760px}
.alt{background:#0E0E10}
/* Schienen zum Wischen */
.rail{display:grid;grid-auto-flow:column;grid-auto-columns:min(64%%,290px);gap:14px;overflow-x:auto;overscroll-behavior-x:contain;scroll-snap-type:x mandatory;padding:26px var(--gr) 8px var(--g);scroll-padding-left:var(--g);scrollbar-width:none;-webkit-overflow-scrolling:touch}
.rail::-webkit-scrollbar{display:none}
.rail>*{scroll-snap-align:start;margin:0}
.pg img{width:100%%;aspect-ratio:520/737;object-fit:cover;background:#EDE6D8;border-radius:2px;box-shadow:0 12px 30px rgba(0,0,0,.55)}
.cap{margin-top:12px;font:500 11px/1.35 OS,"Arial Narrow",Arial,sans-serif;letter-spacing:.15em;text-transform:uppercase;color:var(--muted)}
.cap b{color:var(--gold);font-weight:500;margin-right:6px}
.swipe{margin-top:8px;font:500 11px/1 OS,"Arial Narrow",Arial,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--muted)}
/* Paket */
.pack{list-style:none;margin:28px 0 0;padding:0;border-top:1px solid var(--line)}
.pack li{display:grid;grid-template-columns:30px 1fr;gap:12px;padding:17px 0;border-bottom:1px solid var(--line)}
.pack .ck{width:22px;height:22px;margin-top:3px}
.pack .ck::after{left:6px;top:5.5px;width:8px;height:4.5px;border-width:0 0 2px 2px}
.pack b{display:block;font:600 19.5px/1.3 PF,Georgia,serif;color:var(--text)}
.pack span{display:block;margin-top:4px;font-size:16px;line-height:1.5;color:var(--soft)}
.card{margin-top:28px;padding:24px 22px;border:1px solid rgba(201,162,39,.4);border-radius:4px;background:linear-gradient(180deg,#151410 0%%,#101011 100%%)}
.card__top{display:flex;align-items:center;gap:16px}
.card__top img{width:64px;box-shadow:0 8px 20px rgba(0,0,0,.5)}
.price{font:600 46px/1 PF,Georgia,serif;color:var(--text)}
.price small{display:block;margin-top:8px;font:400 14px/1.4 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif;color:var(--muted)}
.card .buy{max-width:none}
/* Nutzen */
.know{list-style:none;counter-reset:k;margin:28px 0 0;padding:0;display:grid;gap:20px;max-width:760px}
.know li{counter-increment:k;display:grid;grid-template-columns:42px 1fr;gap:8px;font-size:18px;line-height:1.55;color:var(--soft)}
.know li::before{content:counter(k);font:600 30px/1 PF,Georgia,serif;color:var(--gold)}
.more{margin-top:22px;color:var(--muted);font-size:16px;max-width:760px}
details.parts{margin-top:26px;border:1px solid var(--line);border-radius:4px;background:var(--bg2);max-width:760px}
details.parts>summary{list-style:none;cursor:pointer;padding:18px 48px 18px 20px;position:relative;font:500 13px/1.3 OS,"Arial Narrow",Arial,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
summary::-webkit-details-marker{display:none}
details.parts>summary::after,.faq summary::after{content:"+";position:absolute;right:18px;top:50%%;transform:translateY(-50%%);font:300 26px/1 system-ui,sans-serif;color:var(--gold)}
details[open]>summary::after{content:"\2013"}
.parts ol{list-style:none;margin:0;padding:0 20px 8px}
.parts li{display:grid;grid-template-columns:46px 1fr;gap:6px;padding:16px 0;border-top:1px solid var(--line)}
.parts li i{font:600 18px/1.4 PF,Georgia,serif;font-style:normal;color:var(--gold)}
.parts li b{display:block;font:600 18px/1.35 PF,Georgia,serif}
.parts li span{display:block;margin-top:4px;font-size:15.5px;line-height:1.5;color:var(--soft)}
/* Autor */
.autor{display:grid;gap:28px}
.autor__img{position:relative}
.autor__img img{width:100%%;aspect-ratio:4/5;object-fit:cover;border-radius:3px}
.name{margin-top:18px;font:600 26px/1.2 PF,Georgia,serif}
.role{margin-top:6px;font:500 12px/1.4 OS,"Arial Narrow",Arial,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}
.story{display:grid;gap:14px;margin-top:18px;color:var(--soft);max-width:62ch}
.code{margin-top:26px;padding:20px 22px;border-left:2px solid var(--gold);background:var(--bg2)}
.code ol{list-style:none;margin:12px 0 0;padding:0;display:grid;gap:10px}
.code li{font:600 18.5px/1.4 PF,Georgia,serif}
.links{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:22px}
.links a{display:block;padding:12px 14px;border:1px solid var(--line);border-radius:3px;text-decoration:none;font-size:14.5px;line-height:1.3;overflow-wrap:anywhere}
.links small{display:block;margin-bottom:5px;font:500 10px/1.2 OS,"Arial Narrow",Arial,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--muted)}
.proof{margin-top:40px;display:grid;gap:16px}
.proof__imgs{display:grid;grid-template-columns:1fr 1fr;gap:12px;max-width:560px}
.proof__imgs img{width:100%%;border:1px solid #3A3220;border-radius:2px}
/* Reels */
.reels{grid-auto-columns:min(42%%,190px);gap:12px}
.reel{position:relative;display:block;text-decoration:none;border-radius:3px;overflow:hidden;background:#181B20}
.reel img{width:100%%;aspect-ratio:4/5;object-fit:cover}
.reel::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,0) 50%%,rgba(0,0,0,.82) 100%%)}
.reel span{position:absolute;z-index:2;left:10px;right:10px;bottom:10px;display:grid;gap:3px}
.reel b{font:600 22px/1 PF,Georgia,serif;color:var(--gold)}
.reel em{font:500 10px/1 OS,"Arial Narrow",Arial,sans-serif;font-style:normal;letter-spacing:.16em;text-transform:uppercase;color:var(--soft)}
.note{margin-top:14px;font-size:13.5px;line-height:1.5;color:var(--muted);max-width:70ch}
/* Ehrlich */
.nots{list-style:none;margin:24px 0 0;padding:0;display:grid;gap:12px}
.nots li{font-size:17px;color:var(--soft)}
.nots b{font:600 19px/1.4 PF,Georgia,serif;color:var(--text);margin-right:6px}
.end-note{margin-top:20px;font-style:italic;color:var(--soft)}
/* Garantie */
.gar{display:flex;flex-wrap:wrap;gap:22px;align-items:flex-start;padding:28px 22px;border:1px solid rgba(201,162,39,.45);border-radius:4px;background:linear-gradient(180deg,#16150F 0%%,#0F0F10 100%%)}
.seal{flex:none;width:92px;height:92px;border-radius:50%%;border:1px solid var(--gold);display:grid;place-content:center;text-align:center;color:var(--gold);font:600 36px/.95 PF,Georgia,serif;box-shadow:inset 0 0 0 5px #0F0F10,inset 0 0 0 6px rgba(201,162,39,.5)}
.seal span{display:block;margin-top:4px;font:500 10px/1 OS,"Arial Narrow",Arial,sans-serif;letter-spacing:.2em;text-transform:uppercase}
.gar__t{flex:1 1 260px;display:grid;gap:12px}
.gar__t h2{font-size:clamp(24px,6vw,34px)}
.sign{font:600 24px/1 PF,Georgia,serif;font-style:italic;color:var(--gold)}
.small{font-size:13.5px;color:var(--muted)}
/* Fragen */
.faq{margin-top:22px;border-top:1px solid var(--line);max-width:820px}
.faq details{border-bottom:1px solid var(--line)}
.faq summary{list-style:none;cursor:pointer;position:relative;padding:19px 44px 19px 0;font:600 19px/1.35 PF,Georgia,serif}
.faq summary::after{right:6px}
.faq p{padding:0 0 20px;color:var(--soft);max-width:68ch}
/* Schluss */
.end{display:grid;justify-items:center;text-align:center;gap:16px}
.end img{width:150px;box-shadow:0 18px 40px rgba(0,0,0,.6)}
.end .buy{width:100%%;margin-top:8px}
.quote{margin-top:10px;font:600 19px/1.4 PF,Georgia,serif;font-style:italic;color:var(--soft)}
/* Fuss */
footer{border-top:1px solid var(--line);padding:36px 0 130px;color:var(--muted);font-size:14px}
.fl{display:flex;flex-wrap:wrap;gap:6px 18px}
.fl a{text-decoration:none;font:500 11px/2 OS,"Arial Narrow",Arial,sans-serif;letter-spacing:.16em;text-transform:uppercase}
.fl a:hover{color:var(--text)}
.fn{margin-top:18px;font-size:13px}
/* Kaufleiste unten (Handy) */
.bar{position:fixed;z-index:60;left:0;right:0;bottom:0;display:flex;align-items:center;justify-content:space-between;gap:14px;padding:10px var(--gr) calc(10px + env(safe-area-inset-bottom,0px)) var(--g);background:rgba(12,12,13,.95);border-top:1px solid var(--line);transform:translateY(110%%);transition:transform .25s ease;-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px)}
.bar.on{transform:none}
.bar__t{font:500 12px/1.35 OS,"Arial Narrow",Arial,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:var(--soft)}
.bar .btn{min-height:46px;padding:0 18px;font-size:14px;box-shadow:none;white-space:nowrap}
@media (min-width:900px){
 body{font-size:18px}
 .hero{display:grid;grid-template-columns:1.08fr .92fr;gap:56px;align-items:center;max-width:var(--max);margin:0 auto;padding:18px var(--gr) 88px var(--g)}
 .hero__media{order:2;height:640px;border-radius:4px;overflow:visible}
 .hero__media picture{border-radius:4px;overflow:hidden}
 .hero__media::after{border-radius:4px;background:linear-gradient(180deg,rgba(10,10,11,0) 60%%,rgba(10,10,11,.75) 100%%)}
 .phone{height:288px;left:-56px;right:auto;bottom:44px;transform:rotate(-5deg)}
 .hero__text{order:1;padding:0;margin-top:0}
 .sec{padding:104px 0}
 .rail{max-width:var(--max);margin:0 auto;grid-auto-columns:calc((100%% - 3*18px)/4.35);gap:18px;padding-left:var(--g);padding-right:var(--gr)}
 .reels{grid-auto-columns:calc((100%% - 5*14px)/6.3);gap:14px}
 .paket{display:grid;grid-template-columns:1.15fr .85fr;gap:56px;align-items:start}
 .paket .card{margin-top:0;position:sticky;top:28px}
 .autor{grid-template-columns:.85fr 1.15fr;gap:64px;align-items:start}
 .bar{display:none}
 footer{padding-bottom:48px}
}
@media (prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
"""


def page(lang, preview=False):
    t = T[lang]
    depth = 0 if lang == "de" else 1
    if preview:
        P = "" if depth == 0 else "../"           # Wurzel der Vorschau
    else:
        P = "/"
    A = P + "assets/v2/"
    url = SITE + t["path"]
    if preview:  # Vorschau als Claude-Artefakt: Dateien direkt verlinken
        home = {"de": P + "index.html", "en": P + "en/index.html", "sq": P + "sq/index.html"}
    else:
        home = {"de": "/", "en": "/en/", "sq": "/sq/"}

    def ck():
        return '<span class="ck" aria-hidden="true"></span>'

    buy_attr = f'href="{t["buy"]}" data-kauf rel="noopener"'

    def buyblock(idattr=""):
        return (f'<div class="buy"{idattr}><a class="btn" {buy_attr}>{e(t["cta"])} <i aria-hidden="true">→</i></a>'
                f'<p class="buy__sub">{e(t["price_sub"])}</p></div>')

    # ---------- head ----------
    hreflang = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE + T[l]["path"]}">' for l in ("de", "en", "sq"))
    hreflang += f'<link rel="alternate" hreflang="x-default" href="{SITE}">'
    og_img = {"de": "og-v2.jpg", "en": "og-v2-en.jpg", "sq": "og-v2-sq.jpg"}[lang]
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Book", "@id": url + "#buch", "name": "Built Differently", "inLanguage": lang,
             "bookFormat": "https://schema.org/EBook", "numberOfPages": t["pages"],
             "author": {"@type": "Person", "@id": SITE + "#arigon", "name": "Arigon Ramosaj",
                        "url": SITE + "arigon-ramosaj/", "sameAs": ["https://www.instagram.com/arigon.ramosaj"]},
             "image": SITE + "assets/v2/cover-620.jpg", "description": t["desc"], "url": url},
            {"@type": "Product", "@id": url + "#produkt", "name": "Built Differently (E-Book, PDF)",
             "image": [SITE + "assets/v2/cover-620.jpg", SITE + "assets/" + og_img],
             "description": t["desc"], "brand": {"@type": "Brand", "name": "Built Differently"},
             "offers": {"@type": "Offer", "price": t["price_num"], "priceCurrency": t["currency"],
                        "availability": "https://schema.org/InStock", "url": url}},
        ],
    }
    redirect = ""
    if lang == "de" and not preview:
        # Sprache: wer kein Deutsch eingestellt hat, landet auf /en/ (oder /sq/). ?lang=de merkt sich die Wahl.
        redirect = ('<script>(function(){var k="bd-lang",s=null,q=location.search.match(/[?&]lang=(de|en|sq)(&|$)/);'
                    'try{if(q){localStorage.setItem(k,q[1]);s=q[1]}else{s=localStorage.getItem(k)}}catch(e){s=q?q[1]:null}'
                    'if(/bot|crawl|spider|slurp|lighthouse|headless/i.test(navigator.userAgent))return;var t=s;'
                    'if(!t){var L=navigator.languages&&navigator.languages.length?navigator.languages:[navigator.language||""];'
                    'var f=String(L[0]||"").toLowerCase();t=/^de/.test(f)?"de":/^sq/.test(f)?"sq":"en"}'
                    'if(t!=="de"){location.replace("/"+t+"/"+location.search+location.hash)}})();</script>')
    langmem = ""
    if lang != "de" and not preview:
        # Wer bewusst eine Sprache anklickt, soll sie behalten.
        langmem = ('<script>document.addEventListener("click",function(v){var a=v.target.closest&&v.target.closest("a[data-lang]");'
                   'if(a){try{localStorage.setItem("bd-lang",a.getAttribute("data-lang"))}catch(x){}}});</script>')

    css = CSS % {"F": A + "fonts/"}
    css = " ".join(line.strip() for line in css.strip().splitlines())

    hero_srcset = f'{A}arigon-hero-800.webp 800w, {A}arigon-hero-1100.webp 1100w'
    hero_sizes = "(min-width:900px) 500px, 100vw"

    head = f'''<!doctype html>
<html lang="{t["lang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{redirect}
<title>{e(t["title"])}</title>
{('<meta name="claude:search" content="Vorschau der neuen Verkaufsseite für das E-Book Built Differently: dunkle, schnelle Seite mit echtem Foto des Autors, Kaufknopf im ersten Bildschirm, echten Buchseiten zum Wischen, Paket, Garantie und Fragen. Auf Deutsch, Englisch und Albanisch.">') if preview else ''}
<meta name="description" content="{e(t["desc"])}">
<meta name="robots" content="{"noindex" if preview else "index, follow, max-image-preview:large"}">
<link rel="canonical" href="{url}">
{hreflang}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Built Differently">
<meta property="og:locale" content="{t["og_locale"]}">
<meta property="og:title" content="{e(t["title"])}">
<meta property="og:description" content="{e(t["desc"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}assets/{og_img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(t["og_alt"])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0A0A0B">
<link rel="icon" href="{P}favicon.svg" type="image/svg+xml">
<link rel="icon" href="{P}favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{P}apple-touch-icon.png">
<link rel="manifest" href="{P}site.webmanifest">
<link rel="preload" as="image" type="image/webp" imagesrcset="{hero_srcset}" imagesizes="{hero_sizes}" fetchpriority="high">
<link rel="preload" href="{A}fonts/playfair-600.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{A}fonts/oswald-500.woff2" as="font" type="font/woff2" crossorigin>
<style>{css}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{"" if preview else '<script src="/assets/stats.js?v=2" defer></script>'}
{langmem}
</head>'''

    # ---------- body ----------
    langs = "".join(
        f'<a href="{home[l]}" hreflang="{l}" lang="{l}" data-lang="{l}"' + (' aria-current="page"' if l == lang else '') + f'>{l.upper()}</a>'
        for l in ("de", "en", "sq"))

    hero = f'''
<header class="wrap top"><a class="mark" href="{home[lang]}">Built Differently</a><nav class="langs" aria-label="Sprache / Language">{langs}</nav></header>
<main id="inhalt-start">
<section id="start" class="hero">
 <div class="hero__media">
  <picture><source type="image/webp" srcset="{hero_srcset}" sizes="{hero_sizes}"><img class="ph" src="{A}arigon-hero-800.jpg" srcset="{A}arigon-hero-800.jpg 800w, {A}arigon-hero-1100.jpg 1100w" sizes="{hero_sizes}" width="800" height="941" alt="{e(t["hero_alt"])}" fetchpriority="high" decoding="async"></picture>
  <div class="phone" aria-hidden="false"><div class="phone__s"><picture><source type="image/webp" srcset="{A}cover-300.webp"><img src="{A}cover-300.jpg" width="300" height="425" alt="{e(t["phone_alt"])}" decoding="async"></picture></div></div>
 </div>
 <div class="wrap hero__text">
  <p class="lbl">{e(t["eyebrow"])}</p>
  <h1>{e(t["h1"])}</h1>
  <p class="lead">{e(t["lead"])}</p>
  {buyblock(' id="herobuy"')}
  <ul class="ticks">{"".join(f"<li>{ck()}{e(x)}</li>" for x in t["ticks"])}</ul>
 </div>
</section>'''

    order = [0, 2, 4, 5, 3, 6, 1]  # Inhalt, Kapitel 1.1, Daily Quest, Tafel, Quelle, Anhang, Deckblatt
    pages = "".join(
        f'<figure class="pg"><img loading="lazy" decoding="async" src="{A}buch/{lang}/seite-{i + 1}.webp" width="520" height="737" alt="{e(t["pages_alt"][i])}">'
        f'<figcaption class="cap"><b>{n + 1}</b>{e(t["pages_cap"][i])}</figcaption></figure>'
        for n, i in enumerate(order))
    look = f'''
<section id="einblick" class="sec">
 <div class="wrap hd"><p class="lbl">{e(t["look_lbl"])}</p><h2>{e(t["look_h2"])}</h2><p class="sub">{e(t["look_sub"])}</p></div>
 <div class="rail" tabindex="0" aria-label="{e(t["look_h2"])}">{pages}</div>
</section>'''

    pack_items = "".join(f'<li>{ck()}<div><b>{e(a)}</b><span>{e(b)}</span></div></li>' for a, b in t["pack"])
    paket = f'''
<section id="paket" class="sec alt">
 <div class="wrap paket">
  <div><div class="hd"><p class="lbl">{e(t["pack_lbl"])}</p><h2>{e(t["pack_h2"])}</h2></div>
  <ul class="pack">{pack_items}</ul></div>
  <div class="card">
   <div class="card__top"><picture><source type="image/webp" srcset="{A}cover-300.webp"><img loading="lazy" src="{A}cover-300.jpg" width="300" height="425" alt=""></picture>
   <p class="price">{e(t["price"])}<small>{e(t["pack_price_note"])}</small></p></div>
   {buyblock()}
   <ul class="ticks">{"".join(f"<li>{ck()}{e(x)}</li>" for x in t["ticks"][:2])}</ul>
  </div>
 </div>
</section>'''

    know = "".join(f"<li><span>{e(x)}</span></li>" for x in t["know"])
    parts = "".join(f'<li><i>{a}</i><div><b>{e(b)}</b><span>{e(c)}</span></div></li>' for a, b, c in t["parts"])
    nutzen = f'''
<section id="nutzen" class="sec">
 <div class="wrap">
  <div class="hd"><p class="lbl">{e(t["know_lbl"])}</p><h2>{e(t["know_h2"])}</h2></div>
  <ol class="know">{know}</ol>
  <p class="more">{e(t["know_more"])}</p>
  <details class="parts"><summary>{e(t["parts_summary"])}</summary><ol>{parts}</ol></details>
  {buyblock()}
 </div>
</section>'''

    links = [("okrelaxi.ch", "OKRELAXI · 2024", "https://okrelaxi.ch"),
             ("@onyx.zuerich", "ONYX Rent Zürich", "https://www.instagram.com/onyx.zuerich"),
             ("@arigon.ramosaj", "Instagram", "https://www.instagram.com/arigon.ramosaj"),
             (MAIL, "E-Mail", "mailto:" + MAIL)]
    linkhtml = "".join(f'<a href="{h}" rel="noopener"><small>{e(s)}</small>{e(n)}</a>' for n, s, h in links)
    autor = f'''
<section id="autor" class="sec alt">
 <div class="wrap autor">
  <div class="autor__img"><picture><source type="image/webp" srcset="{A}arigon-autor-600.webp 600w, {A}arigon-autor-900.webp 900w" sizes="(min-width:900px) 440px, 100vw"><img loading="lazy" decoding="async" src="{A}arigon-autor-600.jpg" width="600" height="750" alt="{e(t["author_alt"])}"></picture></div>
  <div>
   <div class="hd"><p class="lbl">{e(t["author_lbl"])}</p><h2>{e(t["author_h2"])}</h2></div>
   <p class="name">Arigon Ramosaj</p><p class="role">{e(t["author_role"])}</p>
   <div class="story">{"".join(f"<p>{e(x)}</p>" for x in t["author_txt"])}</div>
   <div class="code"><p class="lbl">{e(t["code_lbl"])}</p><ol>{"".join(f"<li>{e(x)}</li>" for x in t["code"])}</ol></div>
   <p class="lbl" style="margin-top:26px">{e(t["check_lbl"])}</p>
   <div class="links">{linkhtml}</div>
  </div>
 </div>
 <div class="wrap proof">
  <p class="lbl">{e(t["proof_lbl"])}</p><p class="sub">{e(t["proof_txt"])}</p>
  <div class="proof__imgs"><img loading="lazy" decoding="async" src="{A}okrelaxi-1.webp" width="420" height="733" alt="{e(t["proof_alts"][0])}"><img loading="lazy" decoding="async" src="{A}okrelaxi-2.webp" width="420" height="733" alt="{e(t["proof_alts"][1])}"></div>
 </div>
</section>'''

    reels = "".join(
        f'<a class="reel" href="https://www.instagram.com/reel/{rid}/" target="_blank" rel="noopener">'
        f'<img loading="lazy" decoding="async" src="{A}reels/{img}.webp" width="400" height="500" alt="{e(REEL_ALT[lang].get(rid, "Reel"))}">'
        f'<span><b>{fmt_views(v, lang)}</b><em>{e(t["views"])} →</em></span></a>'
        for rid, img, v in REELS)
    reach = f'''
<section id="reichweite" class="sec">
 <div class="wrap hd"><p class="lbl">{e(t["reach_lbl"])}</p><h2>{e(t["reach_h2"])}</h2><p class="sub">{e(t["reach_sub"])}</p></div>
 <div class="rail reels" tabindex="0" aria-label="Reels">{reels}</div>
 <div class="wrap"><p class="note">{e(t["reach_note"])}</p></div>
</section>'''

    nots = "".join(f"<li><b>{e(a)}</b>{e(b)}</li>" for a, b in t["nots"])
    ehrlich = f'''
<section id="ehrlich" class="sec alt">
 <div class="wrap"><div class="hd"><p class="lbl">{e(t["not_lbl"])}</p><h2>{e(t["not_h2"])}</h2></div>
 <ul class="nots">{nots}</ul><p class="end-note">{e(t["not_end"])}</p></div>
</section>'''

    garantie = f'''
<section id="garantie" class="sec">
 <div class="wrap"><div class="gar">
  <div class="seal" aria-hidden="true">{t["gar_days"]}<span>{e(t["gar_unit"])}</span></div>
  <div class="gar__t"><h2>{e(t["gar_h2"])}</h2><p class="sub">{e(t["gar_txt"])}</p><p class="sign">{e(t["sign"])}</p><p class="small">{e(t["gar_small"])}</p></div>
 </div></div>
</section>'''

    def faq_a(a):
        a = e(a).replace("{mail}", f'<a href="mailto:{MAIL}">{MAIL}</a>')
        return a
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{faq_a(a)}</p></details>" for q, a in t["faq"])
    fragen = f'''
<section id="fragen" class="sec alt">
 <div class="wrap"><div class="hd"><p class="lbl">{e(t["faq_lbl"])}</p><h2>{e(t["faq_h2"])}</h2></div>
 <div class="faq">{faq}</div></div>
</section>'''

    schluss = f'''
<section id="schluss" class="sec">
 <div class="wrap end">
  <picture><source type="image/webp" srcset="{A}cover-300.webp"><img loading="lazy" src="{A}cover-300.jpg" width="300" height="425" alt="Built Differently"></picture>
  <p class="lbl">{e(t["end_lbl"])}</p>
  <h2>{e(t["end_h2"])}</h2>
  {buyblock()}
  <p class="quote">{e(t["end_quote"])}</p>
 </div>
</section>
</main>'''

    foot_links = "".join(f'<a href="{(h if h.startswith("http") or not preview else "#")}">{e(n)}</a>' for h, n in t["foot"])
    foot = f'''
<footer><div class="wrap">
 <nav class="fl" aria-label="Rechtliches">{foot_links}</nav>
 <nav class="fl" style="margin-top:10px" aria-label="Sprache / Language">{"".join(f'<a href="{home[l]}" hreflang="{l}" lang="{l}" data-lang="{l}">{T[l]["lang_name"]}</a>' for l in ("de", "en", "sq"))}</nav>
 <p class="fn">{e(t["foot_note"])} © 2026 Arigon Ramosaj</p>
</div></footer>
<div class="bar" id="leiste" data-stelle="leiste" inert><span class="bar__t">{e(t["bar_txt"])}</span><a class="btn" {buy_attr}>{e(t["cta_short"])} <i aria-hidden="true">→</i></a></div>
<script>(function(){{var b=document.getElementById("leiste"),h=document.getElementById("herobuy"),z=document.getElementById("schluss");if(!b||!h||!z||!("IntersectionObserver" in window))return;var hv=true,zv=false;function u(){{var on=!hv&&!zv;b.classList.toggle("on",on);if(on){{b.removeAttribute("inert")}}else{{b.setAttribute("inert","")}}}}new IntersectionObserver(function(x){{hv=x[0].isIntersecting||x[0].boundingClientRect.top>0;u()}}).observe(h);new IntersectionObserver(function(x){{zv=x[0].isIntersecting;u()}}).observe(z)}})();</script>
{"" if preview else f'<script src="{t["badge"]}" async></script>'}
'''
    skip = f'<a class="skip" href="#inhalt-start">{e(t["skip"])}</a>'
    return head + "\n<body>\n" + skip + hero + look + paket + nutzen + autor + reach + ehrlich + garantie + fragen + schluss + foot + "</body>\n</html>\n"


def build(out=".", preview=False):
    for lang in ("de", "en", "sq"):
        d = os.path.join(out, T[lang]["path"])
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(page(lang, preview))
        print("geschrieben", os.path.join(d, "index.html"), os.path.getsize(os.path.join(d, "index.html")))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "vorschau":
        build(sys.argv[2], preview=True)
    else:
        build(".", preview=False)
