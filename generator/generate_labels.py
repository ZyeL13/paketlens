#!/usr/bin/env python3
"""PaketLens dummy shipping-label generator (pre-existing work, Dec 2026).

Generates fictional Indonesian-style courier labels with ground truth.
All brands, people, phone numbers and tracking numbers are invented.
Layout elements (header, routing grid, Code128 barcode, QR code, koli
count, marketplace footer) are modelled on the general structure of
Indonesian shipping labels, not copied from any real courier.

Usage:
    python generate_labels.py [--count 40] [--seed 42] [--out ../samples]

Requires: pillow, python-barcode, qrcode
"""
import argparse
import io
import json
import os
import random

import barcode
import qrcode
from barcode.writer import ImageWriter
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1200, 800
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
FALLBACK_DIRS = ["/usr/share/fonts/truetype/liberation", "/usr/share/fonts/truetype/noto"]


def font(size, bold=False):
    names = ["DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
             "LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf"]
    for d in [FONT_DIR] + FALLBACK_DIRS:
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default(size=size)


COURIERS = [
    {"name": "YE EXPRESS", "prefix": "YE", "color": (0, 128, 64),
     "services": ["REGULER", "KILAT", "SAME DAY"], "digits": 10},
    {"name": "KirimAja", "prefix": "KA", "color": (200, 30, 45),
     "services": ["Ekonomi", "Reguler", "Express"], "digits": 12},
    {"name": "LajuKirim", "prefix": "LK", "color": (20, 80, 180),
     "services": ["STD", "ONS", "SDS"], "digits": 11},
    {"name": "AntarBisa", "prefix": "AB", "color": (240, 130, 0),
     "services": ["Reguler", "Next Day", "Instant"], "digits": 10},
    {"name": "PaketKu", "prefix": "PK", "color": (110, 40, 160),
     "services": ["Hemat", "Reguler", "Prioritas"], "digits": 12},
]

NAMES = ["Budi Santoso", "Sari Wulandari", "Agus Prasetyo", "Dewi Lestari",
         "Rina Amelia", "Joko Hartono", "Fitri Rahmawati", "Andi Kurniawan",
         "Maya Putri", "Rudi Setiawan", "Nina Anggraini", "Bambang Wijaya"]
STREETS = ["Jl. Merdeka", "Jl. Kenanga", "Jl. Melati", "Jl. Cendana",
           "Jl. Flamboyan", "Jl. Anggrek", "Jl. Bougenville", "Jl. Dahlia"]
# (kecamatan, kota, kode pos) — real postal codes so region validation is meaningful
AREAS = [("Ciputat", "Tangerang Selatan", "15411"),
         ("Serpong", "Tangerang Selatan", "15311"),
         ("Pamulang", "Tangerang Selatan", "15417"),
         ("Pondok Aren", "Tangerang Selatan", "15224"),
         ("Kebayoran Baru", "Jakarta Selatan", "12110"),
         ("Tebet", "Jakarta Selatan", "12810"),
         ("Cilandak", "Jakarta Selatan", "12430"),
         ("Jagakarsa", "Jakarta Selatan", "12620")]
SENDERS = ["Toko Berkah", "Gudang Sinar", "Warung Digital", "Sumber Rejeki",
           "Bintang Timur", "Cahaya Abadi"]
NOTES = ["JANGAN DIBANTING", "PECAH BELAH", "TITIP SATPAM", "AWAS KACA",
         "jangan ditindih ya", "hubungi dulu sebelum antar"]
ROUTE_CODES = ["TGS", "JKT", "BGR", "DPK", "BKS", "SRP", "CPT", "PML"]


def make_record(rng):
    courier = rng.choice(COURIERS)
    tracking = courier["prefix"] + "".join(rng.choice("0123456789")
                                           for _ in range(courier["digits"]))
    area = rng.choice(AREAS)
    fragile = rng.random() < 0.35
    return {
        "courier": courier["name"],
        "service": rng.choice(courier["services"]),
        "tracking_number": tracking,
        "recipient_name": rng.choice(NAMES),
        "recipient_phone": "0812-0000-%04d" % rng.randint(0, 9999),
        "address": "%s No. %d, RT %03d/RW %03d, %s, %s %s" % (
            rng.choice(STREETS), rng.randint(1, 99), rng.randint(1, 12),
            rng.randint(1, 15), area[0], area[1], area[2]),
        "postal_code": area[2],
        "weight_gram": rng.choice([250, 500, 750, 1000, 1200, 2000, 3500, 5000]),
        "is_fragile": fragile,
        "handwritten_note": rng.choice(NOTES) if rng.random() < 0.3 else None,
        "sender": rng.choice(SENDERS),
        "koli": "001/001",
        "route": [rng.choice(ROUTE_CODES) for _ in range(3)],
        "_color": courier["color"],
    }


def barcode_img(text, width=560, height=110):
    buf = io.BytesIO()
    barcode.get("code128", text, writer=ImageWriter()).write(
        buf, options={"write_text": False, "module_height": 12.0,
                      "quiet_zone": 2.0, "dpi": 200})
    buf.seek(0)
    return Image.open(buf).convert("RGB").resize((width, height))


def qr_img(text, size=150):
    qr = qrcode.QRCode(border=1, box_size=6)
    qr.add_data(text)
    qr.make()
    return qr.make_image(fill_color="black", back_color="white").convert("RGB").resize((size, size))


def draw_label(rec):
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, W - 8, H - 8], outline="black", width=5)
    # header band
    d.rectangle([8, 8, 700, 118], fill=rec["_color"])
    d.text((36, 30), rec["courier"], fill="white", font=font(56, bold=True))
    d.text((36, 92), "www.example.invalid", fill="white", font=font(20))
    d.text((740, 26), "Kirim", fill="black", font=font(30))
    d.text((740, 60), rec["service"], fill="black", font=font(44, bold=True))
    # routing grid
    x0, y0, cw, ch = 36, 140, 150, 56
    for i, code in enumerate(rec["route"]):
        x = x0 + i * cw
        d.rectangle([x, y0, x + cw, y0 + ch], outline="black", width=3)
        d.text((x + 34, y0 + 8), code, fill="black", font=font(36, bold=True))
        d.rectangle([x, y0 + ch, x + cw, y0 + 2 * ch], outline="black", width=3)
        d.text((x + 40, y0 + ch + 10), "%s%02d" % (chr(65 + i), i + 2),
               fill="black", font=font(32))
    d.text((740, 150), rec["koli"], fill="black", font=font(40, bold=True))
    d.text((740, 205), "%.2f kg" % (rec["weight_gram"] / 1000),
           fill="black", font=font(34))
    # barcode + tracking number
    img.paste(barcode_img(rec["tracking_number"]), (36, 280))
    d.text((36, 398), rec["tracking_number"], fill="black", font=font(40, bold=True))
    # recipient block
    addr = rec["address"]
    cut = addr.rfind(", ", 0, len(addr) - 12)
    lines = [
        ("Penerima: %s" % rec["recipient_name"], 40, True),
        ("Telp: %s" % rec["recipient_phone"], 36, False),
        (addr[:cut + 1], 34, False),
        (addr[cut + 2:], 34, False),
        ("Pengirim: %s" % rec["sender"], 32, False),
    ]
    y = 462
    for text, size, bold in lines:
        d.text((36, y), text, fill="black", font=font(size, bold=bold))
        y += size + 16
    # QR code bottom-right
    img.paste(qr_img(rec["tracking_number"]), (W - 200, H - 230))
    # fragile stamp
    if rec["is_fragile"]:
        d.rectangle([760, 300, 1150, 430], outline=(200, 0, 0), width=6)
        d.text((800, 322), "FRAGILE", fill=(200, 0, 0), font=font(56, bold=True))
        d.text((800, 388), "PECAH BELAH", fill=(200, 0, 0), font=font(32, bold=True))
    # handwritten note, slightly rotated, blue ink
    if rec["handwritten_note"]:
        note = Image.new("RGBA", (640, 90), (0, 0, 0, 0))
        nd = ImageDraw.Draw(note)
        nd.text((10, 18), rec["handwritten_note"], fill=(20, 40, 180, 255),
                font=font(44, bold=True))
        note = note.rotate(3, expand=True, resample=Image.BICUBIC)
        img.paste(note, (420, H - 150), note)
    # marketplace footer (fictional)
    d.line([8, H - 64, W - 8, H - 64], fill="black", width=3)
    d.text((36, H - 52), "pasarku | Shop", fill="black", font=font(32, bold=True))
    return img


# --- damage simulation (tricky cases) ---------------------------------------

def dmg_blur(img, rng):
    return img.rotate(rng.uniform(-6, 6), expand=False, fillcolor="white") \
              .filter(ImageFilter.GaussianBlur(radius=rng.uniform(2.5, 4.5)))


def dmg_glare(img, rng):
    overlay = Image.new("L", img.size, 0)
    od = ImageDraw.Draw(overlay)
    cx, cy = rng.randint(300, 900), rng.randint(200, 600)
    od.ellipse([cx - 380, cy - 150, cx + 380, cy + 150], fill=235)
    overlay = overlay.filter(ImageFilter.GaussianBlur(radius=60))
    return Image.composite(Image.new("RGB", img.size, "white"), img, overlay)


def dmg_fold(img, rng):
    out = img.copy()
    d = ImageDraw.Draw(out, "RGBA")
    x = rng.randint(350, 850)
    d.polygon([(x, 0), (x + 130, 0), (x + 40, H), (x - 90, H)],
              fill=(0, 0, 0, 110))
    d.line([(x + 130, 0), (x + 40, H)], fill=(255, 255, 255, 160), width=6)
    return out.filter(ImageFilter.GaussianBlur(radius=1.2))


def dmg_water(img, rng):
    out = img.copy()
    stain = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(stain)
    cx, cy = rng.randint(300, 900), rng.randint(250, 550)
    sd.ellipse([cx - 320, cy - 200, cx + 320, cy + 200], fill=(150, 110, 60, 90))
    stain = stain.filter(ImageFilter.GaussianBlur(radius=40))
    out.paste(Image.alpha_composite(out.convert("RGBA"), stain).convert("RGB"), (0, 0))
    region = out.crop((cx - 320, cy - 200, cx + 320, cy + 200)) \
                .filter(ImageFilter.GaussianBlur(radius=3))
    out.paste(region, (cx - 320, cy - 200))
    return out


def dmg_torn(img, rng):
    out = img.copy()
    d = ImageDraw.Draw(out)
    corner = rng.choice(["tl", "tr", "bl", "br"])
    pts = {"tl": [(0, 0), (420, 0), (0, 300)],
           "tr": [(W, 0), (W - 420, 0), (W, 300)],
           "bl": [(0, H), (420, H), (0, H - 300)],
           "br": [(W, H), (W - 420, H), (W, H - 300)]}[corner]
    d.polygon(pts, fill=(210, 200, 185))
    return out


def dmg_double(img, rng, other):
    out = img.copy()
    top = draw_label(other).resize((int(W * 0.82), int(H * 0.82)))
    out.paste(top, (rng.randint(60, 160), rng.randint(40, 120)))
    return out


DAMAGES = [("blurred", dmg_blur), ("glare", dmg_glare), ("crumpled", dmg_fold),
           ("water", dmg_water), ("torn", dmg_torn)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=40)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "samples"))
    args = ap.parse_args()
    rng = random.Random(args.seed)
    os.makedirs(args.out, exist_ok=True)
    n_clean = max(1, int(args.count * 0.375))
    truth = []
    for i in range(args.count):
        rec = make_record(rng)
        img = draw_label(rec)
        if i < n_clean:
            condition = "clean"
        elif i % 6 == 5:
            condition = "double_label"
            img = dmg_double(img, rng, make_record(rng))
            # ground truth stays the bottom label; the top one is the decoy
        else:
            condition, fn = DAMAGES[i % len(DAMAGES)]
            img = fn(img, rng)
        name = "label_%03d_%s.png" % (i, condition)
        img.save(os.path.join(args.out, name))
        entry = {k: v for k, v in rec.items() if not k.startswith("_")}
        entry["file"] = name
        entry["label_condition"] = condition
        if condition == "double_label":
            # two readable labels = ambiguous by design; correct behaviour
            # is REVIEW_NEEDED, field exact-match is not scored for these
            entry["expected_decision"] = "REVIEW_NEEDED"
        truth.append(entry)
    with open(os.path.join(args.out, "ground_truth.json"), "w") as f:
        json.dump(truth, f, indent=2, ensure_ascii=False)
    print("wrote %d labels (%d clean) to %s" % (args.count, n_clean, args.out))


if __name__ == "__main__":
    main()
