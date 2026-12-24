"""Built Differently v3: baut index.html, en/index.html, sq/index.html und die Porträt-Seiten aus werkstatt/texte.py.

Aufruf aus dem Repo-Ordner:
  python3 werkstatt/seite.py             -> schreibt die echten Seiten (live-Pfade, mit Tracking)
  python3 werkstatt/seite.py vorschau D  -> schreibt eine Vorschau nach Ordner D (relative Pfade, ohne Tracking)

Typografie: genau fünf Grössen (--t1 Titel, --t2 Zwischentitel, --t3 Text, --t4 klein/Knopf, --t5 Etikett).
"""
import html, math, json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from texte import T, REELS, HERO, JOURNEY, PORTRAET

SITE = "https://builtdifferently.ch/"
MAIL = "builtdifferently.book@gmail.com"
REEL_ALT = json.load(open(os.path.join(os.path.dirname(__file__), "reels_alt.json"), encoding="utf-8"))


def e(s):
    return html.escape(s, quote=True)


def pr(t, s):
    """Preis je Land: beide Währungen stehen im HTML, das Skript im Kopf zeigt vor dem ersten Bild nur die richtige."""
    nb = lambda x: e(x).replace(" ", "&nbsp;")
    return e(s).replace(e(t["price"]), f'<data class="p0" value="39">{nb(t["price"])}</data><data class="p1" value="39">{nb(t["price_eu"])}</data>')


def land(lang):
    """Kopf-Skript: Zeitzone des Geräts -> Währung. DE/SQ: Schweiz und Liechtenstein CHF, sonst Euro. EN: Europa Euro, sonst Dollar."""
    test = (r"/^(Europe|Arctic)\/|^Atlantic\/(Canary|Madeira|Azores|Reykjavik|Faroe)$|^Africa\/Ceuta$|^Asia\/(Nicosia|Famagusta)$/.test(z)" if lang == "en"
            else r"/\//.test(z)&&!/^(Etc\/|Europe\/(Zurich|Vaduz|Busingen)$)/.test(z)")
    return ('<script>(function(){var z="";try{z=Intl.DateTimeFormat().resolvedOptions().timeZone||""}catch(x){}'
            f'if({test})document.documentElement.className="eu"}})();</script>')


# Am Seitenende: die nicht gezeigte Währung ganz entfernen und den Kauflink auf Euro stellen
WAEHRUNG = ('var eu=document.documentElement.className==="eu";Array.prototype.forEach.call(document.querySelectorAll(eu?".p0":".p1"),function(n){n.parentNode.removeChild(n)});'
            'if(eu)Array.prototype.forEach.call(document.querySelectorAll("a[data-kauf]"),function(a){a.href=a.href.replace(/currency=[A-Z]{3}/,"currency=EUR")});')


def kauf(t):
    """Kauflink: Währung wie auf der Seite, Menge fest auf 1 (keine Mengenauswahl in der Kasse)."""
    return f'{t["buy"]}?currency={t["currency"]}&amp;quantity_1=1&amp;quantity_locked'


def schalter(lang, ziel):
    """Sprachschalter oben rechts: DE und EN (Albanisch bleibt unten, nur auf der albanischen Seite steht oben auch SQ)."""
    ls = ("de", "en") if lang != "sq" else ("de", "en", "sq")
    return ('<nav class="sw" aria-label="Sprache / Language">' + "".join(
        f'<a href="{ziel[l]}" hreflang="{l}" lang="{l}" data-lang="{l}" aria-label="{T[l]["lang_name"]}"' + (' aria-current="page"' if l == lang else "") + f'>{l.upper()}</a>'
        for l in ls) + "</nav>")


def fuss_link(h, n, P, preview):
    if preview:   # in der Vorschau geht nur das Porträt auf, die Rechtsseiten sind nicht dabei
        h = P + h.lstrip("/") + "index.html" if "arigon-ramosaj" in h else "#"
    return f'<a href="{h}">{e(n)}</a>'


def fmt_views(n, lang):
    # immer abrunden: nie mehr anzeigen, als Instagram zeigt
    if n >= 1_000_000:
        m = f"{math.floor(n / 100_000) / 10:.1f}"
        return {"de": m.replace(".", ",") + " Mio.", "en": m + "M", "sq": m.replace(".", ",") + " milionë"}[lang]
    ks = f"{n // 1000}" if n % 1000 == 0 else f"{math.floor(n / 100) / 10:.1f}"
    return {"de": ks.replace(".", ",") + " Tsd.", "en": ks + "K", "sq": ks.replace(".", ",") + " mijë"}[lang]


def fmt_int(n, lang):
    s = f"{n:,}"
    return {"de": s.replace(",", "'"), "en": s, "sq": s.replace(",", ".")}[lang]


def fmt_day(iso, t, long=False):
    y, m, d = (int(x) for x in iso.split("-"))
    return (t["date_long"] if long else t["date_short"]).format(d=d, m=(t["months_long"] if long else t["months"])[m - 1])


def spark(kind, lang, t, label):
    """Kleiner Verlauf (Linie mit Fläche ab null) aus JOURNEY: Follower oder Aufrufe in 30 Tagen."""
    import datetime
    W, H, PL, PR, PT, PB = 160, 56, 6, 7, 8, 5
    days = [datetime.date.fromisoformat(d) for d, _, _ in JOURNEY]
    vals = [f if kind == "followers" else v for _, f, v in JOURNEY]
    fmtv = (lambda n: fmt_int(n, lang)) if kind == "followers" else (lambda n: fmt_views(n, lang))
    span = (days[-1] - days[0]).days or 1
    top, base = max(vals), H - PB
    pts = [(round(PL + (d - days[0]).days / span * (W - PL - PR), 1), round(base - v / top * (base - PT), 1),
            fmt_day(d.isoformat(), t), fmtv(v)) for d, v in zip(days, vals)]
    xy = " L".join(f"{x},{y}" for x, y, _, _ in pts)
    xe, ye = pts[-1][0], pts[-1][1]
    svg = (f'<svg viewBox="0 0 {W} {H}" aria-hidden="true" focusable="false">'
           f'<line class="bl" x1="{PL}" x2="{W - PR}" y1="{base}" y2="{base}"/>'
           f'<path class="sa" d="M{pts[0][0]},{base} L{xy} L{xe},{base} Z"/><path class="sl" d="M{xy}"/>'
           f'<line class="sx" x1="{xe}" x2="{xe}" y1="{PT - 4}" y2="{base}"/>'
           f'<circle class="sd" cx="{xe}" cy="{ye}" r="4"/><circle class="sh" cx="{xe}" cy="{ye}" r="4"/></svg>')
    aria = t["journey_aria"].format(l=label, v0=pts[0][3], d0=fmt_day(days[0].isoformat(), t, True),
                                    v1=pts[-1][3], d1=fmt_day(days[-1].isoformat(), t, True))
    start = t["journey_from"].format(d=pts[0][2], v=pts[0][3])
    return svg, aria, start, json.dumps([list(q) for q in pts], ensure_ascii=False)


CSS = r"""
@font-face{font-family:PF;src:url(%(F)splayfair-600.woff2) format("woff2");font-weight:600;font-display:swap}
@font-face{font-family:OS;src:url(%(F)soswald-500.woff2) format("woff2");font-weight:500;font-display:swap}
:root{--bg:#0A0A0B;--bg2:#131315;--line:#29292D;--text:#F1EBDF;--soft:#C9C1B2;--muted:#938C80;--gold:#C9A227;--gold2:#DDB945;
--title:22px;--text:16px;--small:13px;
--t1:var(--title);--t2:var(--title);--t3:var(--text);--t4:var(--small);--t5:var(--small);
--g:max(24px,env(safe-area-inset-left,0px));--gr:max(24px,env(safe-area-inset-right,0px));--max:980px;color-scheme:dark}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%%;text-size-adjust:100%%}
body{margin:0;background:var(--bg);color:var(--text);font:400 var(--t3)/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;-webkit-font-smoothing:antialiased}
img{max-width:100%%;height:auto;display:block}
a{color:inherit}
p,ul,ol,figure{margin:0}
h1,h2{margin:0;font-family:PF,Georgia,"Times New Roman",serif;font-weight:600;text-wrap:balance}
h1{font-size:var(--t1);line-height:1.15}
h2{font-size:var(--t2);line-height:1.22}
.wrap{max-width:var(--max);margin:0 auto;padding-left:var(--g);padding-right:var(--gr)}
@media (min-width:600px) and (max-width:899px){body{max-width:640px;margin:0 auto}}
.lbl{font:500 var(--t5)/1.3 OS,"Arial Narrow",Arial,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--gold)}
.p1,.eu .p0{display:none}
.eu .p1{display:inline}
.small{font-size:var(--t4);line-height:1.5;color:var(--muted)}
.skip{position:absolute;left:-999px;top:8px;background:var(--gold);color:#000;padding:10px 14px;z-index:99}
.skip:focus{left:8px}
.btn{display:flex;align-items:center;justify-content:center;gap:10px;min-height:52px;padding:0 22px;background:var(--gold);color:#0A0A0B;font:500 var(--t4)/1 OS,"Arial Narrow",Arial,sans-serif;letter-spacing:.12em;text-transform:uppercase;text-decoration:none;border-radius:3px;-webkit-tap-highlight-color:transparent;transition:background .15s}
.btn b{font:inherit}
.btn:hover{background:var(--gold2)}
.btn span{font:400 var(--t3)/1 system-ui,sans-serif;letter-spacing:0}
.btn:focus-visible,a:focus-visible,summary:focus-visible{outline:2px solid var(--gold2);outline-offset:3px}
.buy{display:grid;gap:8px;margin-top:20px;max-width:440px}
.buy .small{text-align:center}
.ck{flex:none;width:16px;height:16px;margin-top:3px;border:1px solid var(--gold);border-radius:50%%;position:relative}
.ck::after{content:"";position:absolute;left:4.5px;top:3.5px;width:5px;height:3px;border-left:1.5px solid var(--gold);border-bottom:1.5px solid var(--gold);transform:rotate(-45deg)}
/* Kopf */
.top{display:flex;align-items:center;height:52px}
.mark{font:500 var(--t5)/1 OS,"Arial Narrow",Arial,sans-serif;letter-spacing:.26em;text-transform:uppercase;text-decoration:none;color:var(--text)}
/* Sprachschalter oben rechts */
.sw{margin-left:auto;display:flex;border:1px solid var(--line);border-radius:3px}
.sw a{display:grid;place-items:center;min-width:44px;height:32px;font:500 var(--t5)/1 OS,"Arial Narrow",Arial,sans-serif;letter-spacing:.12em;text-indent:.12em;text-decoration:none;color:var(--soft);position:relative}
.sw a::before{content:"";position:absolute;inset:-9px 0}
.sw a+a{border-left:1px solid var(--line)}
.sw a[aria-current]{background:rgba(201,162,39,.16);color:var(--gold2)}
@media (max-width:350px){.sw a{min-width:36px}.top .mark{letter-spacing:.2em}}
/* Hero mit Wechselbildern */
.show{position:relative;overflow:hidden;background:#111;height:clamp(180px,calc(100vh - 400px),520px)}
@supports (height:1svh){.show{height:clamp(180px,calc(100svh - 400px),520px)}}
.slide{position:absolute;inset:0;opacity:0;transition:opacity .6s ease}
.slide.on{opacity:1}
.slide img{width:100%%;height:100%%;object-fit:cover}
.go .slide.on img{animation:kb 4s ease-out both}
@keyframes kb{from{transform:scale(1)}to{transform:scale(1.06)}}
.bars{position:absolute;z-index:2;top:10px;left:var(--g);right:var(--gr);display:flex;gap:4px}
.bars i{flex:1;height:2px;background:rgba(255,255,255,.28);border-radius:2px;overflow:hidden}
.bars i::after{content:"";display:block;height:100%%;background:#fff;transform:scaleX(0);transform-origin:0 50%%}
.bars i.done::after{transform:none}
.go .bars i.run::after{animation:bar 3s linear both}
@keyframes bar{to{transform:none}}
.tag{position:absolute;z-index:2;left:0;right:0;bottom:0;padding:28px var(--gr) 10px var(--g);background:linear-gradient(180deg,rgba(10,10,11,0),rgba(10,10,11,.75));font-size:var(--t4);color:var(--soft)}
.hero__text{padding-top:16px;padding-bottom:36px}
.hero h1{margin-top:10px}
.lead{margin-top:12px;color:var(--soft);max-width:36em}
/* Abschnitte */
.sec{padding:52px 0;border-top:1px solid var(--line)}
.alt{background:#0E0E10}
.hd{display:grid;gap:10px;max-width:720px}
/* Montag 06:00: vier Fotos, jedes mit seiner Zeile */
.pain{list-style:none;padding:0;margin:18px 0 0;display:grid;grid-template-columns:1fr 1fr;gap:20px 12px}
.pain li{min-width:0}
.pain img{width:100%%;aspect-ratio:9/16;object-fit:cover;background:#101114;border-radius:3px}
.pain p{margin-top:10px;font:600 var(--t3)/1.35 PF,Georgia,serif;text-wrap:pretty}
.pain span{display:block}
.pain__end{margin-top:22px;max-width:640px;color:var(--soft)}
.pain__end strong{color:var(--gold);font-weight:600}
/* Schienen zum Wischen */
.rail{display:grid;grid-auto-flow:column;grid-auto-columns:min(58%%,250px);gap:12px;overflow-x:auto;overscroll-behavior-x:contain;scroll-snap-type:x mandatory;padding:20px var(--gr) 6px var(--g);scroll-padding-left:var(--g);scrollbar-width:none}
.rail::-webkit-scrollbar{display:none}
.rail>*{scroll-snap-align:start;min-width:0}
.pg img{width:100%%;aspect-ratio:520/737;object-fit:cover;background:#EDE6D8;border-radius:2px}
.cap{margin-top:8px;font-size:var(--t4);color:var(--muted)}
/* Paket */
.chips{list-style:none;padding:0;margin:18px 0 0;display:grid;grid-template-columns:1fr 1fr;gap:10px}
.chips li{display:flex;gap:8px;align-items:flex-start;padding:10px 12px;border:1px solid var(--line);border-radius:3px;background:var(--bg2);font-size:var(--t4);line-height:1.35;font-weight:600}
.acc{margin-top:14px;border:1px solid var(--line);border-radius:3px;background:var(--bg2)}
.acc>summary{list-style:none;cursor:pointer;position:relative;padding:14px 44px 14px 14px;font:500 var(--t4)/1.3 OS,"Arial Narrow",Arial,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:var(--gold)}
summary::-webkit-details-marker{display:none}
.acc>summary::after,.faq summary::after{content:"+";position:absolute;right:14px;top:50%%;transform:translateY(-50%%);font:400 var(--t3)/1 system-ui,sans-serif;color:var(--gold)}
details[open]>summary::after{content:"\2013"}
.acc__in{padding:0 14px 14px}
.parts{list-style:none;padding:0;margin:0}
.parts li{display:grid;grid-template-columns:34px 1fr;gap:4px;padding:12px 0;border-top:1px solid var(--line)}
.parts i{font-style:normal;color:var(--gold);font-weight:600}
.parts b{display:block}
.parts span{display:block;color:var(--soft);font-size:var(--t4)}
.card{margin-top:22px;padding:20px;border:1px solid rgba(201,162,39,.45);border-radius:4px;background:linear-gradient(180deg,#151410,#101011)}
.card__top{display:flex;align-items:center;gap:14px}
.card__top img{width:58px;border:1px solid #2B2820}
.price{font:600 var(--t1)/1 PF,Georgia,serif}
.card .buy{max-width:none}
.ticks{list-style:none;padding:0;margin:14px 0 0;display:grid;gap:6px}
.ticks li{display:flex;gap:9px;font-size:var(--t4);color:var(--soft)}
/* Autor */
.autor{display:grid;gap:22px}
.autor__img img{width:100%%;aspect-ratio:4/5;object-fit:cover;object-position:50%% 30%%;border-radius:3px}
.name{margin-top:14px;font-weight:600}
/* Porträt-Seite */
.por{margin-top:16px;display:grid;gap:14px;max-width:60ch}
.por p{color:var(--soft)}
.por p:first-child{color:var(--text)}
.buch{max-width:520px}
.buch .card{margin-top:14px}
.story{margin-top:10px;color:var(--soft);max-width:60ch}
.code{list-style:none;padding:0;margin:0;display:grid;gap:8px}
.code li{font:600 var(--t3)/1.45 PF,Georgia,serif}
.links{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.links a{display:block;padding:10px 12px;border:1px solid var(--line);border-radius:3px;text-decoration:none;font-size:var(--t4);overflow-wrap:anywhere}
.links small{display:block;font:500 var(--t5)/1.3 OS,"Arial Narrow",Arial,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}
.proof{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:12px}
.proof img{width:100%%;border:1px solid #3A3220;border-radius:2px}
.proof img.wide{grid-column:1/-1}
/* Proof: echte Zahlen */
.stats{list-style:none;margin:14px 0 0;padding:0;display:grid;gap:8px}
.stat{display:flex;align-items:baseline;gap:14px;padding:12px 14px;border:1px solid var(--line);border-radius:3px;background:#101114}
.stat b{font:600 var(--t2)/1.1 PF,Georgia,serif;color:var(--gold);min-width:6.4ch;font-variant-numeric:lining-nums tabular-nums}
.stat span{font-size:var(--t4);color:var(--soft)}
.stat.sp{display:grid;grid-template-columns:minmax(0,1fr) clamp(96px,34vw,128px);align-items:center;gap:12px}
.st{display:grid;gap:3px;min-width:0}
.st small{font-size:var(--t5);color:var(--muted);letter-spacing:.02em}
.spk{position:relative;touch-action:pan-y;cursor:crosshair;border-radius:2px}
.spk svg{display:block;width:100%%;height:auto;overflow:visible}
.spk .bl{stroke:var(--line);stroke-width:1;vector-effect:non-scaling-stroke}
.spk .sa{fill:var(--gold);opacity:.1}
.spk .sl{fill:none;stroke:var(--gold);stroke-width:2;stroke-linejoin:round;stroke-linecap:round;vector-effect:non-scaling-stroke}
.spk .sd,.spk .sh{fill:var(--gold);stroke:#101114;stroke-width:2;vector-effect:non-scaling-stroke}
.spk .sx{stroke:var(--muted);stroke-width:1;vector-effect:non-scaling-stroke;visibility:hidden}
.spk .sh{visibility:hidden}
.spk:focus-visible{outline:2px solid var(--gold2);outline-offset:4px}
.sr{position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}
/* Reels */
.reels{grid-auto-columns:min(40%%,170px);gap:10px}
.reel{position:relative;border-radius:3px;overflow:hidden;background:#181B20}
.reel img{width:100%%;aspect-ratio:4/5;object-fit:cover}
.reel::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,0) 55%%,rgba(0,0,0,.8))}
.reel span{position:absolute;z-index:2;left:8px;right:8px;bottom:8px;font-size:var(--t4);color:var(--soft)}
.reel b{display:block;font:600 var(--t3)/1.2 PF,Georgia,serif;color:var(--gold)}
.note{margin-top:12px}
/* Garantie */
.gar{display:flex;flex-wrap:wrap;gap:18px;align-items:flex-start;padding:22px 20px;border:1px solid rgba(201,162,39,.45);border-radius:4px;background:linear-gradient(180deg,#16150F,#0F0F10)}
.seal{flex:none;width:76px;height:76px;border-radius:50%%;border:1px solid var(--gold);display:grid;place-content:center;text-align:center;color:var(--gold);font:600 var(--t2)/1 PF,Georgia,serif}
.seal span{display:block;margin-top:3px;font:500 var(--t5)/1 OS,"Arial Narrow",Arial,sans-serif;letter-spacing:.16em;text-transform:uppercase}
.gar__t{flex:1 1 240px;display:grid;gap:10px}
.gar__t p{color:var(--soft)}
.sign{font:600 var(--t3)/1 PF,Georgia,serif;font-style:italic;color:var(--gold)}
/* Fragen */
.faq{margin-top:14px;border-top:1px solid var(--line);max-width:780px}
.faq details{border-bottom:1px solid var(--line)}
.faq summary{list-style:none;cursor:pointer;position:relative;padding:16px 40px 16px 0;font-weight:600}
.faq summary::after{right:4px}
.faq p{padding:0 0 16px;color:var(--soft)}
/* Schluss */
.end{display:grid;justify-items:center;text-align:center;gap:12px}
.end img{width:110px}
.end .buy{width:100%%;margin-top:6px}
.vid{margin:0;display:grid;gap:8px;justify-items:center}
.vid video{display:block;width:min(260px,64vw);height:auto;aspect-ratio:9/16;object-fit:cover;border-radius:14px;background:#0B0A09;box-shadow:0 18px 48px rgba(0,0,0,.5)}
@media (min-width:900px){.vid video{width:290px}}
.quote{margin-top:6px;font-style:italic;color:var(--soft)}
/* Fuss */
footer{border-top:1px solid var(--line);padding:30px 0 120px;color:var(--muted)}
.fl{display:flex;flex-wrap:wrap;gap:4px 16px}
.fl a{text-decoration:none;font:500 var(--t5)/2.2 OS,"Arial Narrow",Arial,sans-serif;letter-spacing:.12em;text-transform:uppercase}
.fl a[aria-current]{color:var(--gold)}
.fn{margin-top:12px}
/* Kaufleiste unten (Handy) */
.bar{position:fixed;z-index:60;left:0;right:0;bottom:0;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:10px var(--gr) calc(10px + env(safe-area-inset-bottom,0px)) var(--g);background:rgba(12,12,13,.95);border-top:1px solid var(--line);transform:translateY(110%%);transition:transform .25s ease;-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px)}
.bar.on{transform:none}
.bar .small{color:var(--soft)}
.bar .btn{min-height:44px;padding:0 16px;white-space:nowrap}
@media (min-width:900px){
 :root{--title:30px;--text:17px;--small:13.5px}
 .hero{display:grid;grid-template-columns:1fr 1fr;gap:56px;align-items:center;max-width:var(--max);margin:0 auto;padding:8px var(--gr) 80px var(--g)}
 .show{order:2;height:600px;border-radius:4px}
 .bars{left:16px;right:16px}
 .tag{padding-left:16px;padding-right:16px}
 .hero__text{order:1;padding:0}
 .sec{padding:96px 0}
 .pain{grid-template-columns:repeat(4,1fr);gap:18px}
 .rail{max-width:var(--max);margin:0 auto;grid-auto-columns:calc((100%% - 3*14px)/4.3);gap:14px}
 .reels{grid-auto-columns:calc((100%% - 5*12px)/6.3)}
 .stats{grid-template-columns:repeat(3,1fr)}
 .stat{display:block}
 .stat b{display:block;margin-bottom:6px}
 .stat.sp{display:block}
 .spk{margin-top:12px}
 .paket{display:grid;grid-template-columns:1.1fr .9fr;gap:56px;align-items:start}
 .paket .card{margin-top:0;position:sticky;top:24px}
 .autor{grid-template-columns:.8fr 1.2fr;gap:56px;align-items:start}
 .bar{display:none}
 footer{padding-bottom:44px}
}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
"""


def page(lang, preview=False):
    t = T[lang]
    P = ("" if lang == "de" else "../") if preview else "/"
    A = P + "assets/v2/"
    url = SITE + t["path"]
    if preview:  # Vorschau als Claude-Artefakt: Dateien direkt verlinken
        home = {"de": P + "index.html", "en": P + "en/index.html", "sq": P + "sq/index.html"}
    else:
        home = {"de": "/", "en": "/en/", "sq": "/sq/"}

    ck = '<span class="ck" aria-hidden="true"></span>'
    buy_attr = f'href="{kauf(t)}" data-kauf rel="noopener"'
    cov = "cover" + ("" if lang == "de" else "-" + lang)   # Cover der eigenen Ausgabe

    def buyblock(idattr="", sub=None):
        sub = t["mini"] if sub is None else sub
        return (f'<div class="buy"{idattr}><a class="btn" {buy_attr}><b>{pr(t, t["cta"])}</b> <span aria-hidden="true">→</span></a>'
                + (f'<p class="small">{e(sub)}</p>' if sub else "") + '</div>')

    # ---------- Kopf ----------
    hreflang = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE + T[l]["path"]}">' for l in ("de", "en", "sq"))
    hreflang += f'<link rel="alternate" hreflang="x-default" href="{SITE}">'
    og_img = {"de": "og-v2.jpg", "en": "og-v2-en.jpg", "sq": "og-v2-sq.jpg"}[lang]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Book", "@id": url + "#buch", "name": "Built Differently", "inLanguage": lang,
         "bookFormat": "https://schema.org/EBook", "numberOfPages": t["pages"],
         "author": {"@type": "Person", "@id": SITE + "#arigon", "name": "Arigon Ramosaj",
                    "url": SITE + "arigon-ramosaj/", "sameAs": ["https://www.instagram.com/arigon.ramosaj"]},
         "image": SITE + f"assets/v2/{cov}-620.jpg", "description": t["desc"], "url": url},
        {"@type": "Product", "@id": url + "#produkt", "name": "Built Differently (E-Book, PDF)",
         "image": [SITE + f"assets/v2/{cov}-620.jpg", SITE + "assets/" + og_img],
         "description": t["desc"], "brand": {"@type": "Brand", "name": "Built Differently"},
         "offers": [{"@type": "Offer", "price": t["price_num"], "priceCurrency": c,
                     "availability": "https://schema.org/InStock", "url": url} for c in (t["currency"], "EUR")]}]}
    redirect = ""
    if lang == "de" and not preview:
        redirect = ('<script>(function(){var k="bd-lang",s=null,q=location.search.match(/[?&]lang=(de|en|sq)(&|$)/);'
                    'try{if(q){localStorage.setItem(k,q[1]);s=q[1]}else{s=localStorage.getItem(k)}}catch(e){s=q?q[1]:null}'
                    'if(/bot|crawl|spider|slurp|lighthouse|headless/i.test(navigator.userAgent))return;var t=s;'
                    'if(!t){var L=navigator.languages&&navigator.languages.length?navigator.languages:[navigator.language||""];'
                    'for(var i=0;i<L.length&&!t;i++){var f=String(L[i]||"").toLowerCase();t=/^(de|gsw)/.test(f)?"de":/^sq/.test(f)?"sq":/^en/.test(f)?"en":null}'
                    'if(!t){t="en"}}'
                    'if(t!=="de"){location.replace("/"+t+"/"+location.search+location.hash)}})();</script>')
    css = " ".join(line.strip() for line in (CSS % {"F": A + "fonts/"}).strip().splitlines())
    first, pos0 = HERO[0]
    hero_sizes = "(min-width:900px) 520px, 100vw"
    head = f'''<!doctype html>
<html lang="{t["lang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{redirect}{land(lang)}
<title>{e(t["title"])}</title>
{('<meta name="claude:search" content="Vorschau der neuen Verkaufsseite für das E-Book Built Differently: dunkle, schnelle Seite mit Wechselbildern aus dem echten Leben des Autors, Kaufknopf im ersten Bildschirm, echten Buchseiten zum Wischen, Paket, Garantie und Fragen.">') if preview else ''}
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
<link rel="preload" as="image" type="image/webp" imagesrcset="{A}{first}-600.webp 600w, {A}{first}-800.webp 800w, {A}{first}-900.webp 900w" imagesizes="{hero_sizes}" fetchpriority="high">
<link rel="preload" href="{A}fonts/playfair-600.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{A}fonts/oswald-500.woff2" as="font" type="font/woff2" crossorigin>
<style>{css}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{"" if preview else '<script src="/assets/stats.js?v=2" defer></script>'}
</head>'''

    # ---------- Hero ----------
    slides = []
    for i, (name, pos) in enumerate(HERO):
        srcset = f"{A}{name}-600.webp 600w, {A}{name}-800.webp 800w, {A}{name}-900.webp 900w"
        if i == 0:
            img = (f'<picture><source type="image/webp" srcset="{srcset}" sizes="{hero_sizes}">'
                   f'<img src="{A}{name}-600.jpg" width="600" height="750" alt="{e(t["hero_alts"][i])}" fetchpriority="high" style="object-position:{pos}"></picture>')
        else:  # spätere Bilder lädt das Skript erst nach dem ersten Bild
            img = (f'<img data-srcset="{srcset}" sizes="{hero_sizes}" width="600" height="750" alt="{e(t["hero_alts"][i])}" decoding="async" style="object-position:{pos}">')
        slides.append(f'<div class="slide{" on" if i == 0 else ""}">{img}</div>')
    bars = "".join('<i></i>' for _ in HERO)
    hero = f'''
<header class="wrap top"><a class="mark" href="{home[lang]}">Built Differently</a>{schalter(lang, home)}</header>
<main id="inhalt-start">
<section id="start" class="hero">
 <div class="show" id="show"><div class="bars" aria-hidden="true">{bars}</div>{"".join(slides)}<p class="tag">{e(t["hero_tag"])}</p></div>
 <div class="wrap hero__text">
  <p class="lbl">{e(t["eyebrow"])}</p>
  <h1>{e(t["h1"])}</h1>
  <p class="lead">{e(t["lead"])}</p>
  {buyblock(' id="herobuy"')}
 </div>
</section>'''

    end_parts = t["pain_end"].rsplit(". ", 1)
    pain_end = e(end_parts[0]) + ". <strong>" + e(end_parts[1]) + "</strong>" if len(end_parts) == 2 else e(t["pain_end"])
    def pain_line(x):   # zweiter Satz («Nicht du.», «Ausser dir.») steht allein auf der letzten Zeile
        a, _, b = x.rstrip(".").rpartition(". ")
        return f"{e(a)}. <span>{e(b)}.</span>" if a else e(x)
    pain_img = [f"montag-1-{lang}", "montag-2", f"montag-3-{lang}", "montag-4"]   # Wecker und Konto in der Sprache der Seite
    pain_li = "".join(
        f'<li><img loading="lazy" decoding="async" src="{A}{n}-600.webp" srcset="{A}{n}-400.webp 400w, {A}{n}-600.webp 600w" '
        f'sizes="(min-width:900px) 220px, (min-width:600px) 290px, calc(50vw - 30px)" width="600" height="1067" alt="{e(alt)}"><p>{pain_line(x)}</p></li>'
        for n, x, alt in zip(pain_img, t["pain"], t["pain_alts"]))
    pain = f'''
<section id="montag" class="sec">
 <div class="wrap"><p class="lbl">{e(t["pain_lbl"])}</p>
 <ul class="pain">{pain_li}</ul>
 <p class="pain__end">{pain_end}</p></div>
</section>'''

    order = [0, 2, 4, 5, 3, 6, 1]
    pages = "".join(
        f'<figure class="pg"><img loading="lazy" decoding="async" src="{A}buch/{lang}/seite-{i + 1}.webp" width="520" height="737" alt="{e(t["pages_alt"][i])}">'
        f'<figcaption class="cap">{e(t["pages_cap"][i])}</figcaption></figure>' for i in order)
    look = f'''
<section id="einblick" class="sec alt">
 <div class="wrap"><div class="hd"><p class="lbl">{e(t["look_lbl"])}</p><h2>{e(t["look_h2"])}</h2></div></div>
 <div class="rail" tabindex="0" aria-label="{e(t["look_h2"])}">{pages}</div>
</section>'''

    chips = "".join(f"<li>{ck}<span>{e(x)}</span></li>" for x in t["chips"])
    parts = "".join(f'<li><i>{a}</i><div><b>{e(b)}</b><span>{e(c)}</span></div></li>' for a, b, c in t["parts"])
    paket = f'''
<section id="paket" class="sec">
 <div class="wrap paket">
  <div><div class="hd"><p class="lbl">{e(t["pack_lbl"])}</p><h2>{pr(t, t["pack_h2"])}</h2></div>
   <ul class="chips">{chips}</ul>
   <details class="acc"><summary>{e(t["parts_summary"])}</summary><div class="acc__in"><ol class="parts">{parts}</ol></div></details>
  </div>
  <div class="card">
   <div class="card__top"><picture><source type="image/webp" srcset="{A}{cov}-300.webp"><img loading="lazy" src="{A}{cov}-300.jpg" width="300" height="426" alt="{e(t["cover_alt"])}"></picture>
   <div><p class="price">{pr(t, t["price"])}</p><p class="small">{e(t["price_note"])}</p></div></div>
   {buyblock(sub="")}
   <ul class="ticks">{"".join(f"<li>{ck}{e(x)}</li>" for x in t["price_ticks"])}</ul>
  </div>
 </div>
</section>'''

    links = [("okrelaxi.ch", "https://okrelaxi.ch"), ("@onyx.zuerich", "https://www.instagram.com/onyx.zuerich"),
             ("@arigon.ramosaj", "https://www.instagram.com/arigon.ramosaj"), (MAIL, "mailto:" + MAIL)]
    linkhtml = "".join(f'<a href="{h}" rel="noopener"{" target=\"_blank\"" if h.startswith("http") else ""}><small>{e(t["links_lbl"][i])}</small>{e(n)}</a>'
                       for i, (n, h) in enumerate(links))
    autor = f'''
<section id="autor" class="sec alt">
 <div class="wrap autor">
  <div class="autor__img"><picture><source type="image/webp" srcset="{A}autor-alt-600.webp 600w, {A}autor-alt-900.webp 900w" sizes="(min-width:900px) 400px, 100vw"><img loading="lazy" decoding="async" src="{A}autor-alt-600.jpg" width="600" height="750" alt="{e(t["author_alt"])}"></picture></div>
  <div>
   <div class="hd"><p class="lbl">{e(t["author_lbl"])}</p><h2>{e(t["author_h2"])}</h2></div>
   <p class="name">Arigon Ramosaj</p><p class="lbl" style="color:var(--muted);margin-top:4px">{e(t["author_role"])}</p>
   <p class="story">{e(t["author_txt"])}</p>
   <details class="acc"><summary>{e(t["code_summary"])}</summary><div class="acc__in"><ol class="code">{"".join(f"<li>{e(x)}</li>" for x in t["code"])}</ol></div></details>
   <details class="acc"><summary>{e(t["check_summary"])}</summary><div class="acc__in">
    <div class="links">{linkhtml}</div>
    <p class="small" style="margin-top:12px">{e(t["proof_txt"])}</p>
    <div class="proof"><img class="wide" loading="lazy" decoding="async" src="{A}okrelaxi-4.webp" width="700" height="1062" alt="{e(t["proof_alts"][2])}"><img loading="lazy" decoding="async" src="{A}okrelaxi-1.webp" width="420" height="733" alt="{e(t["proof_alts"][0])}"><img loading="lazy" decoding="async" src="{A}okrelaxi-2.webp" width="420" height="733" alt="{e(t["proof_alts"][1])}"></div>
   </div></details>
  </div>
 </div>
</section>'''

    reels = "".join(
        f'<div class="reel"><img loading="lazy" decoding="async" src="{A}reels/{img}.webp" width="400" height="500" alt="{e(REEL_ALT[lang].get(rid, "Reel"))}">'
        f'<span><b>{fmt_views(v, lang)}</b>{e(t["views"])}</span></div>' for rid, img, v in REELS)
    def tile(n, l, kind):
        if not kind:
            return f'<li class="stat"><b>{e(n)}</b><span>{e(l)}</span></li>'
        svg, aria, start, data = spark(kind, lang, t, l)
        return (f'<li class="stat sp"><div class="st"><b>{e(n)}</b><span>{e(l)}</span><small>{e(start)}</small></div>'
                f'<div class="spk" tabindex="0" role="img" aria-label="{e(aria)}" data-p="{e(data)}" data-f="{e(t["journey_from"])}">{svg}</div></li>')
    stats = "".join(tile(*x) for x in t["stats"])
    lbl_f, lbl_v = next(x[1] for x in t["stats"] if x[2] == "followers"), next(x[1] for x in t["stats"] if x[2] == "views")
    jrows = "".join(f'<tr><td>{e(fmt_day(d, t, True))}</td><td>{e(fmt_int(f, lang))}</td><td>{e(fmt_views(v, lang))}</td></tr>' for d, f, v in JOURNEY)
    jtable = (f'<div class="sr"><table><caption>{e(t["journey_cap"])}</caption><thead><tr><th>{e(t["journey_date"])}</th>'
              f'<th>{e(lbl_f)}</th><th>{e(lbl_v)}</th></tr></thead><tbody>{jrows}</tbody></table></div>')
    reach = f'''
<section id="reichweite" class="sec">
 <div class="wrap"><div class="hd"><p class="lbl">{e(t["reach_lbl"])}</p><h2>{e(t["reach_h2"])}</h2></div></div>
 <div class="wrap"><ul class="stats">{stats}</ul>{jtable}</div>
 <div class="rail reels" tabindex="0" aria-label="Reels">{reels}</div>
 <div class="wrap"><p class="small note">{e(t["reach_note"])}</p></div>
</section>'''

    garantie = f'''
<section id="garantie" class="sec alt">
 <div class="wrap"><div class="gar">
  <div class="seal" aria-hidden="true">{t["gar_days"]}<span>{e(t["gar_unit"])}</span></div>
  <div class="gar__t"><h2>{e(t["gar_h2"])}</h2><p>{e(t["gar_txt"])}</p><p>{e(t["honest"])}</p><p class="sign">{e(t["sign"])}</p></div>
 </div></div>
</section>'''

    def faq_a(a):
        return e(a).replace("{mail}", f'<a href="mailto:{MAIL}">{MAIL}</a>')
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{faq_a(a)}</p></details>" for q, a in t["faq"])
    fragen = f'''
<section id="fragen" class="sec">
 <div class="wrap"><p class="lbl">{e(t["faq_lbl"])}</p><div class="faq">{faq}</div></div>
</section>'''

    if t.get("end_video"):   # Video mit dem Cover und der Seite der jeweiligen Ausgabe
        end_media = (f'<figure class="vid"><video class="promo" muted playsinline loop preload="none" width="720" height="1280" '
                     f'data-poster="{A}promo-{lang}.webp" aria-label="{e(t["end_video"])}"><source data-src="{A}promo-{lang}.mp4" type="video/mp4"></video>'
                     f'</figure>')
    else:
        end_media = (f'<picture><source type="image/webp" srcset="{A}{cov}-300.webp"><img loading="lazy" src="{A}{cov}-300.jpg" '
                     f'width="300" height="426" alt="{e(t["cover_alt"])}"></picture>')
    schluss = f'''
<section id="schluss" class="sec alt">
 <div class="wrap end">
  {end_media}
  <p class="lbl">{e(t["end_lbl"])}</p>
  <h2>{e(t["end_h2"])}</h2>
  {buyblock()}
  <p class="quote">{e(t["end_quote"])}</p>
 </div>
</section>
</main>'''

    foot_links = "".join(fuss_link(h, n, P, preview) for h, n in t["foot"])
    lang_links = "".join(
        f'<a href="{home[l]}" hreflang="{l}" lang="{l}" data-lang="{l}"' + (' aria-current="page"' if l == lang else "") + f'>{T[l]["lang_name"]}</a>'
        for l in ("de", "en", "sq"))
    script = '<script>(function(){' + WAEHRUNG + '})();</script>' + '''<script>(function(){
(function(){var v=document.querySelector("video.promo");if(!v)return;var src=v.querySelector("source[data-src]");
var load=function(){if(v.hasAttribute("data-poster")){v.poster=v.getAttribute("data-poster");v.removeAttribute("data-poster")}if(src&&src.hasAttribute("data-src")){src.src=src.getAttribute("data-src");src.removeAttribute("data-src");v.load()}};
var play=function(){var p=v.play();if(p&&p.catch)p.catch(function(){})};
if(window.matchMedia("(prefers-reduced-motion: reduce)").matches){load();v.controls=true;return}
if(!("IntersectionObserver" in window)){load();play();return}
new IntersectionObserver(function(x){if(x[0].isIntersecting){load();play()}else if(!v.paused){v.pause()}},{rootMargin:"400px 0px"}).observe(v)})();
var b=document.getElementById("leiste"),h=document.getElementById("herobuy"),z=document.getElementById("schluss");
if(b&&h&&z&&"IntersectionObserver" in window){var hv=true,zv=false;var u=function(){var on=!hv&&!zv;b.classList.toggle("on",on);if(on){b.removeAttribute("inert")}else{b.setAttribute("inert","")}};
new IntersectionObserver(function(x){hv=x[0].isIntersecting||x[0].boundingClientRect.top>0;u()}).observe(h);
new IntersectionObserver(function(x){zv=x[0].isIntersecting;u()}).observe(z)}
document.addEventListener("click",function(v){var a=v.target.closest&&v.target.closest("a[data-lang]");if(a){try{localStorage.setItem("bd-lang",a.getAttribute("data-lang"))}catch(x){}}});
var s=document.getElementById("show");if(!s)return;var sl=s.querySelectorAll(".slide"),br=s.querySelectorAll(".bars i"),n=0,still=window.matchMedia("(prefers-reduced-motion: reduce)").matches,on=false;
var mark=function(){for(var i=0;i<br.length;i++){br[i].className=i<n?"done":(i===n&&!still?"run":"")}};mark();
if(sl.length<2)return;
var go=function(){if(on)return;on=true;if(!still){s.classList.add("go")}setTimeout(function(){Array.prototype.forEach.call(s.querySelectorAll("img[data-srcset]"),function(im){im.srcset=im.getAttribute("data-srcset");im.removeAttribute("data-srcset")})},700);
setInterval(function(){sl[n].classList.remove("on");n=(n+1)%sl.length;if(n===0){for(var i=0;i<br.length;i++){br[i].className=""}void s.offsetWidth}sl[n].classList.add("on");mark()},3000)};
var f0=sl[0].querySelector("img");if(!f0||f0.complete){go()}else{f0.addEventListener("load",go);f0.addEventListener("error",go);setTimeout(go,2500)}
})();</script>''' + '''<script>(function(){
var ks=document.querySelectorAll(".spk");Array.prototype.forEach.call(ks,function(k){var p;try{p=JSON.parse(k.getAttribute("data-p"))}catch(x){return}
var sv=k.querySelector("svg"),W=sv.viewBox.baseVal.width,cx=k.querySelector(".sx"),ch=k.querySelector(".sh"),o=k.parentNode.querySelector(".st small"),d0=o.textContent,f=k.getAttribute("data-f"),i=-1,tm=0;
var show=function(j){i=j;var q=p[j];cx.setAttribute("x1",q[0]);cx.setAttribute("x2",q[0]);cx.style.visibility="visible";ch.setAttribute("cx",q[0]);ch.setAttribute("cy",q[1]);ch.style.visibility="visible";o.textContent=f.replace("{d}",q[2]).replace("{v}",q[3])};
var hide=function(){i=-1;cx.style.visibility="hidden";ch.style.visibility="hidden";o.textContent=d0};
var near=function(ev){var r=sv.getBoundingClientRect(),vx=(ev.clientX-r.left)/r.width*W,b=0,m=1e9;for(var j=0;j<p.length;j++){var dd=Math.abs(p[j][0]-vx);if(dd<m){m=dd;b=j}}return b};
k.addEventListener("pointermove",function(ev){clearTimeout(tm);show(near(ev))});
k.addEventListener("pointerdown",function(ev){clearTimeout(tm);show(near(ev))});
k.addEventListener("pointerleave",function(ev){if(ev.pointerType==="mouse"){hide()}else{tm=setTimeout(hide,2500)}});
k.addEventListener("focus",function(){show(i<0?p.length-1:i)});k.addEventListener("blur",hide);
k.addEventListener("keydown",function(ev){if(ev.key==="ArrowLeft"||ev.key==="ArrowRight"){ev.preventDefault();var j=(i<0?p.length-1:i)+(ev.key==="ArrowRight"?1:-1);show(Math.max(0,Math.min(p.length-1,j)))}else if(ev.key==="Escape"){hide()}})})
})();</script>'''
    foot = f'''
<footer><div class="wrap">
 <nav class="fl" aria-label="Rechtliches">{foot_links}</nav>
 <nav class="fl" style="margin-top:6px" aria-label="Sprache / Language">{lang_links}</nav>
 <p class="small fn">{e(t["foot_note"])} © 2026 Arigon Ramosaj</p>
</div></footer>
<div class="bar" id="leiste" data-stelle="leiste" inert><span class="small">{pr(t, t["bar_txt"])}</span><a class="btn" {buy_attr}>{e(t["cta_short"])} <span aria-hidden="true">→</span></a></div>
{script}
{"" if preview else f'<script src="{t["badge"]}" async></script>'}
'''
    skip = f'<a class="skip" href="#inhalt-start">{e(t["skip"])}</a>'
    return head + "\n<body>\n" + skip + hero + pain + look + paket + autor + reach + garantie + fragen + schluss + foot + "</body>\n</html>\n"


def portraet(lang, preview=False):
    """Porträt-Seite im gleichen Design: echtes Foto, Text, darunter das Buch mit Kaufknopf."""
    t, p = T[lang], PORTRAET[lang]
    up = "../" if lang == "de" else "../../"
    P = up if preview else "/"
    A = P + "assets/v2/"
    weg = {l: T[l]["path"] + "arigon-ramosaj/" for l in ("de", "en", "sq")}
    url = SITE + weg[lang]
    home = P + T[lang]["path"] + ("index.html" if preview else "")
    ziel = {l: P + weg[l] + ("index.html" if preview else "") for l in weg}
    cov = "cover" + ("" if lang == "de" else "-" + lang)
    ck = '<span class="ck" aria-hidden="true"></span>'
    css = " ".join(line.strip() for line in (CSS % {"F": A + "fonts/"}).strip().splitlines())
    ld = {"@context": "https://schema.org", "@type": "ProfilePage", "url": url, "inLanguage": lang, "name": p["title"],
          "mainEntity": {"@type": "Person", "@id": SITE + "#arigon", "name": "Arigon Ramosaj", "url": SITE + "arigon-ramosaj/",
                         "image": SITE + "assets/v2/portraet-600.jpg", "sameAs": ["https://www.instagram.com/arigon.ramosaj"]}}
    hreflang = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE + weg[l]}">' for l in weg)
    hreflang += f'<link rel="alternate" hreflang="x-default" href="{SITE + weg["de"]}">'
    foot_links = "".join(fuss_link(h, n, P, preview).replace(">" + e(n), (' aria-current="page">' if "arigon-ramosaj" in h else ">") + e(n)) for h, n in t["foot"])
    lang_links = "".join(f'<a href="{ziel[l]}" hreflang="{l}" lang="{l}" data-lang="{l}"' + (' aria-current="page"' if l == lang else "") + f'>{T[l]["lang_name"]}</a>' for l in weg)
    ticks = "".join(f"<li>{ck}{e(x)}</li>" for x in t["price_ticks"])
    return f'''<!doctype html>
<html lang="{t["lang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{land(lang)}
<title>{e(p["title"])}</title>
<meta name="description" content="{e(p["desc"])}">
<meta name="robots" content="{"noindex" if preview else "index, follow, max-image-preview:large"}">
<link rel="canonical" href="{url}">
{hreflang}
<meta property="og:type" content="profile">
<meta property="og:site_name" content="Built Differently">
<meta property="og:locale" content="{t["og_locale"]}">
<meta property="og:title" content="{e(p["title"])}">
<meta property="og:description" content="{e(p["desc"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}assets/v2/portraet-600.jpg">
<meta name="theme-color" content="#0A0A0B">
<link rel="icon" href="{P}favicon.svg" type="image/svg+xml">
<link rel="icon" href="{P}favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{P}apple-touch-icon.png">
<link rel="manifest" href="{P}site.webmanifest">
<link rel="preload" href="{A}fonts/playfair-600.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{A}fonts/oswald-500.woff2" as="font" type="font/woff2" crossorigin>
<style>{css}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{"" if preview else '<script src="/assets/stats.js?v=2" defer></script>'}
</head>
<body>
<a class="skip" href="#portraet">{e(t["skip"])}</a>
<header class="wrap top"><a class="mark" href="{home}">Built Differently</a>{schalter(lang, ziel)}</header>
<main>
<section id="portraet" class="sec" style="border-top:0;padding-top:8px">
 <div class="wrap autor">
  <div class="autor__img"><picture><source type="image/webp" srcset="{A}portraet-600.webp 600w, {A}portraet-900.webp 900w" sizes="(min-width:900px) 400px, 100vw"><img src="{A}portraet-600.jpg" width="600" height="750" alt="{e(p["alt"])}" fetchpriority="high"></picture></div>
  <div>
   <div class="hd"><p class="lbl">{e(p["lbl"])}</p><h1>{e(p["h1"])}</h1></div>
   <div class="por">{"".join(f"<p>{e(x)}</p>" for x in p["txt"])}</div>
  </div>
 </div>
</section>
<section id="buch" class="sec alt">
 <div class="wrap"><div class="buch"><p class="lbl">{e(p["buch"])}</p>
  <div class="card">
   <div class="card__top"><picture><source type="image/webp" srcset="{A}{cov}-300.webp"><img loading="lazy" src="{A}{cov}-300.jpg" width="300" height="426" alt="{e(t["cover_alt"])}"></picture>
   <div><p class="price">{pr(t, t["price"])}</p><p class="small">{e(t["price_note"])}</p></div></div>
   <div class="buy"><a class="btn" href="{kauf(t)}" data-kauf rel="noopener"><b>{pr(t, t["cta"])}</b> <span aria-hidden="true">→</span></a></div>
   <ul class="ticks">{ticks}</ul>
  </div></div></div>
</section>
</main>
<footer style="padding-bottom:44px"><div class="wrap">
 <nav class="fl" aria-label="Rechtliches">{foot_links}</nav>
 <nav class="fl" style="margin-top:6px" aria-label="Sprache / Language">{lang_links}</nav>
 <p class="small fn">{e(t["foot_note"])} © 2026 Arigon Ramosaj</p>
</div></footer>
<script>(function(){{{WAEHRUNG}document.addEventListener("click",function(v){{var a=v.target.closest&&v.target.closest("a[data-lang]");if(a){{try{{localStorage.setItem("bd-lang",a.getAttribute("data-lang"))}}catch(x){{}}}}}})}})();</script>
</body>
</html>
'''


def build(out=".", preview=False):
    for lang in ("de", "en", "sq"):
        d = os.path.join(out, T[lang]["path"], "arigon-ramosaj")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(portraet(lang, preview))
        print("geschrieben", os.path.join(d, "index.html"))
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
