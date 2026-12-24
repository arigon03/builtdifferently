"""Built Differently v2: macht alle Bilder für die neue Seite klein und schnell (WebP + JPEG-Ersatz).
Quellen: echte Fotos aus Arigon-Content-Archiv (Pfade unten), echte Buchseiten aus assets/bd/buch/, Reel-Bilder.
Aufruf: python3 werkstatt/bilder.py  (aus dem Repo-Ordner)"""
import cv2, os, glob, numpy as np

OUT = 'assets/v2'
ARCHIV = '/mnt/user-data/uploads/Arigon-Content-Archiv/BILDER'
os.makedirs(OUT, exist_ok=True)

def lift(img, gamma=0.88):
    lut = np.array([((i / 255.0) ** gamma) * 255 for i in range(256)]).clip(0, 255).astype('uint8')
    return cv2.LUT(img, lut)

def save(img, name, widths, q_webp=74, q_jpg=80, jpg=True):
    h, w = img.shape[:2]
    for tw in widths:
        th = round(h * tw / w)
        r = cv2.resize(img, (tw, th), interpolation=cv2.INTER_AREA) if tw < w else img
        cv2.imwrite(f'{OUT}/{name}-{tw}.webp', r, [cv2.IMWRITE_WEBP_QUALITY, q_webp])
        if jpg:
            cv2.imwrite(f'{OUT}/{name}-{tw}.jpg', r, [cv2.IMWRITE_JPEG_QUALITY, q_jpg, cv2.IMWRITE_JPEG_PROGRESSIVE, 1])

# 1) Hero: Arigon nachts unter der Strassenlaterne (echtes Foto)
im = cv2.imread(f'{ARCHIV}/04_AUSWAHL_AUS_REST/1_Autorfoto/portrait-nacht-laterne.jpg')
crop = im[500:2490, 240:1932]
save(lift(crop), 'arigon-hero', [800, 1100], q_webp=66, q_jpg=76)

# 2) Autor: Arigon im Anzug vor der Lichterwand (echtes Foto)
im = cv2.imread(f'{ARCHIV}/01_BESTE/zuerich-lichterwand-anzug.jpg')
crop = im[380:1770, 400:1512]
save(lift(crop, 0.9), 'arigon-autor', [600, 900], q_webp=60, q_jpg=74)

# 3) Cover (echtes Buchcover)
# pro Sprache das Cover der eigenen Ausgabe; rechts und unten 3 px weg (heller Rand vom PDF-Export)
for src, name in (('assets/bd/cover.jpg', 'cover'), ('assets/bd/en/cover.jpg', 'cover-en'), ('assets/bd/sq/cover.jpg', 'cover-sq')):
    cov = cv2.imread(src)[:-3, :-3]
    save(cov, name, [300, 620], q_webp=82)

# 4) Echte Buchseiten pro Sprache
for lang in ['de', 'en', 'sq']:
    os.makedirs(f'{OUT}/buch/{lang}', exist_ok=True)
    for i in range(1, 8):
        src = f'assets/bd/buch/{lang}/seite-{i}.jpg'
        if not os.path.exists(src):
            print('fehlt', src); continue
        im = cv2.imread(src)
        r = cv2.resize(im, (520, round(im.shape[0] * 520 / im.shape[1])), interpolation=cv2.INTER_AREA)
        cv2.imwrite(f'{OUT}/buch/{lang}/seite-{i}.webp', r, [cv2.IMWRITE_WEBP_QUALITY, 72])

# 5) Reels (echte Standbilder aus Arigons Reels)
os.makedirs(f'{OUT}/reels', exist_ok=True)
for src in sorted(glob.glob('assets/bd/reels/*.jpg')):
    im = cv2.imread(src)
    r = cv2.resize(im, (400, 500), interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{OUT}/reels/{os.path.basename(src)[:-4]}.webp', r, [cv2.IMWRITE_WEBP_QUALITY, 70])

# 6) OKRELAXI-Belege (echte Screenshots)
for i in (1, 2):
    im = cv2.imread(f'assets/bd/okrelaxi/bestellungen-{i}.jpg')
    r = cv2.resize(im, (420, round(im.shape[0] * 420 / im.shape[1])), interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{OUT}/okrelaxi-{i}.webp', r, [cv2.IMWRITE_WEBP_QUALITY, 72])


# 7) Hero-Bilder: echtes Lifestyle aus dem Archiv, Format 4:5 (Wechselbilder oben)
HERO = [
    ('hero-licht',  f'{ARCHIV}/01_BESTE/zuerich-lichterwand-anzug.jpg',                    (0, 1890, 0, 1512), 46, 0.9),
]
for name, src, (y0, y1, x0, x1), q, g in HERO:
    im = cv2.imread(src)[y0:y1, x0:x1]
    save(lift(im, g), name, [600, 800, 900], q_webp=q, q_jpg=72)

# 7a) Titelbilder aus Fotos, die Arigon im Chat geschickt hat (21.12.2026). Farben wie im Original, so will er es:
# nicht aufhellen, das Display-P3-Profil bleibt in den Dateien. Die Vorlagen in assets/bd/ sind schon zugeschnitten
# und bereinigt: kein Warenhaus-Schriftzug (terrasse), keine Hausnummer und kein lesbares Nummernschild (einfahrt),
# keine Markenschilder an der Wand und kein Wappen auf dem Auto (garage, im Moment nicht auf der Seite),
# keine Nummernschilder und keine Markenzeichen an den Autos (vorfahrt).
from PIL import Image
for name, q in (('hero-terrasse', 76), ('hero-einfahrt', 72), ('hero-vorfahrt', 76)):
    src = Image.open(f'assets/bd/{name}.jpg'); icc = src.info.get('icc_profile')
    for tw in (600, 800, 900):
        r = src.resize((tw, round(src.height * tw / src.width)), Image.LANCZOS)
        r.save(f'{OUT}/{name}-{tw}.webp', 'WEBP', quality=q, method=6, icc_profile=icc)
        if tw == 600 and name == 'hero-terrasse':   # Ersatz-JPEG nur für das erste Bild
            r.save(f'{OUT}/{name}-600.jpg', 'JPEG', quality=74, progressive=True, icc_profile=icc)

# 7b) Belege, von Arigon im Chat geschickt (21.12.2026): drei Story-Erwähnungen aus seinem Thank-You-Bild
# und der Shopify-Screenshot mit den Bestellungen #1079 bis #1083 (Farbprofil bleibt)
im = Image.open('assets/bd/story-erwaehnungen.png').convert('RGB')
im.save(f'{OUT}/story-erwaehnungen.webp', 'WEBP', quality=80, method=6)
# Shopify-Screenshots mit Bestellungen #1079–#1083 (3) und #1197–#1201 (4, neuster, von Arigon am 22.12.2026)
for i in (3, 4):
    src = Image.open(f'assets/bd/okrelaxi/bestellungen-{i}.jpg'); icc = src.info.get('icc_profile')
    r = src.resize((700, round(src.height * 700 / src.width)), Image.LANCZOS)
    r.save(f'{OUT}/okrelaxi-{i}.webp', 'WEBP', quality=74, method=6, icc_profile=icc)

# 8) Autorfoto: das bisherige echte Foto (assets/bd/autor.jpg), wie Arigon es will
im = cv2.imread('assets/bd/autor.jpg')
save(im, 'autor-alt', [600, 900], q_webp=70, q_jpg=78)

# 9) «Montag, 06:00»: vier KI-Fotos (Higgsfield, 23.12.2026) nach Arigons Rückenfotos, von ihm so gewünscht. Bildschirme von Hand
# eingesetzt: Wecker und Konto je Sprache, Feed ohne Logo. Vorlagen 1080x1920 in assets/bd/montag/
for src in sorted(glob.glob('assets/bd/montag/*.jpg')):
    im = Image.open(src)
    for tw in (400, 600):
        im.resize((tw, round(im.height * tw / im.width)), Image.LANCZOS).save(f'{OUT}/{os.path.basename(src)[:-4]}-{tw}.webp', 'WEBP', quality=76, method=6)

# 10) Porträt-Seite: echtes Foto (Arigon nachts unter der Laterne), Farben wie im Original, Farbprofil bleibt
from PIL import ImageOps
src = Image.open(f'{ARCHIV}/04_AUSWAHL_AUS_REST/1_Autorfoto/portrait-nacht-laterne.jpg'); icc = src.info.get('icc_profile')
src = ImageOps.exif_transpose(src).crop((290, 500, 1882, 2490))
for tw in (600, 900):
    r = src.resize((tw, round(src.height * tw / src.width)), Image.LANCZOS)
    r.save(f'{OUT}/portraet-{tw}.webp', 'WEBP', quality=74, method=6, icc_profile=icc)
    if tw == 600: r.save(f'{OUT}/portraet-600.jpg', 'JPEG', quality=78, progressive=True, icc_profile=icc)

print('fertig')
