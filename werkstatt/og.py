"""Built Differently v2: Vorschaubilder für WhatsApp, Instagram-DM usw. (1200x630), mit echtem Foto und echtem Cover."""
import cv2, numpy as np, io, os
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

def ttf(src, out):
    if not os.path.exists(out):
        f = TTFont(src); f.flavor = None; f.save(out)
    return out
PF = ttf('assets/v2/fonts/playfair-600.woff2', '/tmp/pf600.ttf')
OS_ = ttf('assets/v2/fonts/oswald-500.woff2', '/tmp/os500.ttf')

ARCHIV = '/mnt/user-data/uploads/Arigon-Content-Archiv/BILDER'
photo = cv2.imread(f'{ARCHIV}/04_AUSWAHL_AUS_REST/1_Autorfoto/portrait-nacht-laterne.jpg')
lut = np.array([((i / 255.0) ** 0.88) * 255 for i in range(256)]).clip(0, 255).astype('uint8')
photo = cv2.LUT(photo, lut)
# Ausschnitt: Gesicht und Oberkörper, Format 560x630
crop = photo[620:2620, 140:1918]          # 1778 x 2000  (0.889)
crop = cv2.resize(crop, (560, 630), interpolation=cv2.INTER_AREA)
COVER = {'de': 'assets/bd/cover.jpg', 'en': 'assets/bd/en/cover.jpg', 'sq': 'assets/bd/sq/cover.jpg'}   # Cover der eigenen Ausgabe

TXT = {
 'de': ('DAS E-BOOK VON ARIGON RAMOSAJ', 'Was dir Schule, Bank und Chef nie erklärt haben.', '157 SEITEN · PDF · SOFORT AUF DEM HANDY'),
 'en': ('THE E-BOOK BY ARIGON RAMOSAJ', 'What school, the bank and your boss never explained to you.', '156 PAGES · PDF · INSTANTLY ON YOUR PHONE'),
 'sq': ('LIBRI ELEKTRONIK I ARIGON RAMOSAJT', 'Çka nuk ta kanë shpjeguar kurrë shkolla, banka dhe shefi.', '153 FAQE · PDF · MENJËHERË NË TELEFON'),
}

def wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=font) <= width: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

for lang, (lbl, sub, foot) in TXT.items():
    cover = cv2.imread(COVER[lang])[:-3, :-3]   # heller Rand vom PDF-Export weg
    canvas = np.full((630, 1200, 3), (11, 10, 10), np.uint8)
    canvas[:, :560] = crop
    # weicher Übergang vom Foto ins Schwarz
    grad = np.linspace(0, 1, 160)[None, :, None]
    canvas[:, 400:560] = (canvas[:, 400:560] * (1 - grad) + np.array([11, 10, 10]) * grad).astype(np.uint8)
    # Cover mit Schatten
    cw, ch = 200, int(200 * cover.shape[0] / cover.shape[1])
    cv_ = cv2.resize(cover, (cw, ch), interpolation=cv2.INTER_AREA)
    x0, y0 = 450, 630 - ch - 46
    sh = np.zeros_like(canvas); cv2.rectangle(sh, (x0 + 10, y0 + 16), (x0 + cw + 10, y0 + ch + 16), (255, 255, 255), -1)
    sh = cv2.GaussianBlur(sh, (0, 0), 14).astype(np.float32) / 255 * 0.75
    canvas = (canvas * (1 - sh)).astype(np.uint8)
    canvas[y0:y0 + ch, x0:x0 + cw] = cv_
    img = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(img)
    gold, white, soft = (201, 162, 39), (241, 235, 223), (150, 143, 130)
    X, W = 700, 450
    f_lbl = ImageFont.truetype(OS_, 20); f_t = ImageFont.truetype(PF, 64); f_s = ImageFont.truetype(PF, 32); f_f = ImageFont.truetype(OS_, 20)
    y = 104
    d.text((X, y), lbl, font=f_lbl, fill=gold, spacing=0); y += 52
    d.text((X, y), 'Built', font=f_t, fill=white); y += 72
    d.text((X, y), 'Differently', font=f_t, fill=white); y += 104
    for line in wrap(d, sub, f_s, W):
        d.text((X, y), line, font=f_s, fill=soft); y += 44
    d.text((X, 630 - 86), foot, font=f_f, fill=gold)
    name = {'de': 'og-v2.jpg', 'en': 'og-v2-en.jpg', 'sq': 'og-v2-sq.jpg'}[lang]
    img.save(f'assets/{name}', quality=86, optimize=False, progressive=True)
    print(name, os.path.getsize(f'assets/{name}'))
