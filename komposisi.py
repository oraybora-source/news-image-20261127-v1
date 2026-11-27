"""Komposisi entry ni27 V1 — ditulis di sesi build ini.
Membaca tokens.json (satu sumber nilai), mengukur setiap teks sebelum
menggambar (fit-check), menulis elemen.json dari kotak yang digambar.
Jalan: python3 komposisi.py  (keluaran: entry.png + elemen.json + fit-check.log)
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
TOK = json.load(open(os.path.join(HERE, "tokens.json")))
W, H = TOK["kanvas"]; M = TOK["margin"]; G = TOK["gutter"]; N = TOK["napas"]
LH = TOK.get("jarak_baris", 1.2)
HU = TOK["huruf"]; KEL = TOK["keluarga"]; C = TOK["warna"]; WIL = TOK["wilayah"]
LOG = []

def font(nama, ukuran):
    path = {"DejaVuSans": KEL["sans"], "DejaVuSans-Bold": KEL["sans_bold"],
            "DejaVuSerif-Bold": KEL["serif_bold"]}[nama]
    return ImageFont.truetype(path, ukuran)

def font_untuk(peran):
    ukuran = HU[peran]
    nama = {"tanggal": "DejaVuSerif-Bold", "judul_lead": "DejaVuSerif-Bold",
            "judul_kartu": "DejaVuSans-Bold", "lencana": "DejaVuSans-Bold",
            "isi": "DejaVuSans", "daftar": "DejaVuSans",
            "sumber": "DejaVuSans", "kaki": "DejaVuSans"}[peran]
    return font(nama, ukuran)

def bungkus(d, teks, fnt, lebar):
    """Bungkus teks; kembalikan list baris. Gagal (tidak muat) bila satu kata
    lebih lebar dari kotak."""
    kata, baris, cur = teks.split(), [], ""
    for w in kata:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= lebar:
            cur = t
        else:
            if not cur:
                raise SystemExit(f"FIT-CHECK GAGAL: kata '{w}' lebih lebar dari kotak {lebar}px")
            baris.append(cur); cur = w
    if cur:
        baris.append(cur)
    return baris

def ukur(d, teks, peran, lebar, maks_baris=None):
    fnt = font_untuk(peran)
    baris = bungkus(d, teks, fnt, lebar)
    if maks_baris and len(baris) > maks_baris:
        raise SystemExit(f"FIT-CHECK GAGAL: '{teks[:40]}...' = {len(baris)} baris, maks {maks_baris} (lebar {lebar})")
    tinggi = int(len(baris) * fnt.size * LH)
    LOG.append(f"OK {peran} {fnt.size}px lebar={lebar} baris={len(baris)} tinggi={tinggi} :: {teks[:60]}")
    return baris, tinggi

def gambar_teks(d, x, y, baris, peran, warna):
    fnt = font_untuk(peran)
    for ln in baris:
        d.text((x, y), ln, fill=warna, font=fnt)
        y += int(fnt.size * LH)
    return y

def pasang_terpotong(path, slot_w, slot_h, fx=0.5, fy=0.5):
    """Center-crop + resize aset ke slot persis (tanpa distorsi).
    fx/fy = titik fokus (0..1) yang dipertahankan di tengah potongan."""
    im = Image.open(path).convert("RGB")
    sw, sh = im.size
    skala = max(slot_w / sw, slot_h / sh)
    im = im.resize((int(sw * skala + 0.5), int(sh * skala + 0.5)), Image.LANCZOS)
    x = min(max(int(fx * im.width - slot_w / 2), 0), im.width - slot_w)
    y = min(max(int(fy * im.height - slot_h / 2), 0), im.height - slot_h)
    return im.crop((x, y, x + slot_w, y + slot_h))

ELEMEN = []
def el(nama, kotak, **kw):
    ELEMEN.append({"nama": nama, "kotak": [int(v) for v in kotak], **kw})
    return kotak

def main():
    out_png = os.path.join(HERE, "entry.png")
    img = Image.new("RGB", (W, H), C["kertas"])
    d = ImageDraw.Draw(img)
    el("latar", [0, 0, W, H], latar=True)

    # ---------- header ----------
    baris, _ = ukur(d, "FRIDAY 27 NOVEMBER 2026", "tanggal", W - 2 * M, maks_baris=1)
    y = M
    y = gambar_teks(d, M, y, baris, "tanggal", C["tinta"])
    el("header.tanggal", [M, M, M + int(d.textlength(baris[0], font=font_untuk("tanggal"))), M + int(HU["tanggal"] * LH)])
    y += 10
    baris, _ = ukur(d, "Nine stories, six regions — the world in one page", "isi", W - 2 * M, maks_baris=1)
    y = gambar_teks(d, M, y, baris, "isi", C["tinta_lunak"])
    el("header.subjudul", [M, y - int(HU["isi"] * LH), W - M, y])
    # (tanpa garis pemisah — ruang tidak cukup untuk garis + napas ke subjudul)

    # ---------- lead S01 ----------
    LY, LHGT = 150, 224
    lead_img = pasang_terpotong(os.path.join(HERE, "aset", "01-lead.png"), 460, LHGT, 0.5, 0.55)
    img.paste(lead_img, (M, LY))
    el("lead.gambar", [M, LY, M + 460, LY + LHGT], induk="lead")
    tx = M + 460 + G
    tw = W - M - tx
    y = LY
    baris, _ = ukur(d, "EU SUMMIT · BRUSSELS · BUDGET 2028–2034", "lencana", tw, maks_baris=1)
    y = gambar_teks(d, tx, y, baris, "lencana", C["aksen_merah"])
    el("lead.kicker", [tx, LY, tx + int(d.textlength(baris[0], font=font_untuk("lencana"))), LY + int(HU["lencana"] * LH)], induk="lead")
    y += 10
    baris, _ = ukur(d, "EU budget talks end with no deal", "judul_lead", tw, maks_baris=2)
    y0 = y
    y = gambar_teks(d, tx, y, baris, "judul_lead", C["tinta"])
    el("lead.judul", [tx, y0, tx + max(int(d.textlength(b, font=font_untuk("judul_lead"))) for b in baris), y], induk="lead")
    y += 10
    baris, _ = ukur(d, "€1.78 trillion budget stalls; 24 back a €45bn Ukraine loan — no deal signed.", "isi", tw, maks_baris=2)
    y0 = y
    y = gambar_teks(d, tx, y, baris, "isi", C["tinta"])
    el("lead.isi", [tx, y0, tx + max(int(d.textlength(b, font=font_untuk("isi"))) for b in baris), y], induk="lead")
    y += 10
    baris, _ = ukur(d, "Sources: Euronews · AP · European Council, 27 Nov", "sumber", tw, maks_baris=1)
    y0 = y
    y = gambar_teks(d, tx, y, baris, "sumber", C["tinta_lunak"])
    el("lead.sumber", [tx, y0, tx + int(d.textlength(baris[0], font=font_untuk("sumber"))), y], induk="lead")
    if y > LY + LHGT:
        raise SystemExit(f"FIT-CHECK GAGAL: teks lead meluber sampai y={y}, slot berakhir {LY + LHGT}")
    # bingkai lead sebagai grup (tanpa tepi terlihat) — anak-anaknya di atas
    ELEMEN.append({"nama": "lead", "kotak": [M, LY, W - M, LY + LHGT], "grup": True, "cerita": "S01"})

    # ---------- kartu ----------
    kartu = [
        ("S02", "02-jazan.png", "Refinery hit in Jazan", "1 KILLED",
         "Aramco's Jazan refinery hit; 1 Nepali worker killed.", "Reuters · Saudi Energy Ministry", None, 0.65, 0.45),
        ("S03", "03-kuwait.png", "Two Italians killed in Kuwait", "IRAN DENIES",
         "Drones hit a radar post. Iran denies blame.", "Reuters · CNN", "CLAIM", 0.55, 0.5),
        ("S04", "04-storm.png", "Storm grounds Macy's parade", "POSTPONED",
         "Storm postpones Macy's parade, a first in 100 years.", "AP · BBC", None, 0.5, 0.5),
        ("S05", "05-myanmar.png", "Myanmar refuses ICJ ruling", "REFUSES",
         "Myanmar will not follow parts of the ICJ ruling.", "BBC", None, 0.45, 0.65),
        ("S06", "06-argentina.png", "Argentina bans money printing", "NO PRINTING",
         "Central bank banned from printing money.", "Al Jazeera", None, 0.5, 0.55),
        ("S08", "07-fcc.png", "Judge blocks FCC on ABC", "BLOCKED",
         "A judge stops an early FCC review of ABC's licence.", "AP", None, 0.42, 0.5),
    ]
    CW, CH = 467, 154
    y0 = 392
    for i, (sid, aset, judul, hook, isi, sumber, status, fx, fy) in enumerate(kartu):
        r, c = divmod(i, 2)
        x = M + c * (CW + G); y = y0 + r * (CH + G)
        ELEMEN.append({"nama": f"kartu{i+1}", "kotak": [x, y, x + CW, y + CH], "grup": True, "cerita": sid})
        im2 = pasang_terpotong(os.path.join(HERE, "aset", aset), 170, CH, fx, fy)
        img.paste(im2, (x, y))
        el(f"kartu{i+1}.gambar", [x, y, x + 170, y + CH], induk=f"kartu{i+1}")
        # hook: pita navy di bawah gambar
        hb = 30
        d.rectangle([x, y + CH - hb, x + 170, y + CH], fill=C["tinta"])
        hf = font("DejaVuSans-Bold", 18)
        hw = d.textlength(hook, font=hf)
        if hw > 170 - 2 * N:
            raise SystemExit(f"FIT-CHECK GAGAL: hook '{hook}' {hw:.0f}px > {170 - 2 * N}px")
        LOG.append(f"OK hook 18px lebar={hw:.0f} :: {hook}")
        d.text((x + (170 - hw) / 2, y + CH - hb + 5), hook, fill=C["kartu"], font=hf)
        el(f"kartu{i+1}.hook", [x, y + CH - hb, x + 170, y + CH], induk=f"kartu{i+1}", tumpuk=[f"kartu{i+1}.gambar"])
        if status:
            sf = font("DejaVuSans-Bold", 14)
            sw = d.textlength(status, font=sf)
            cx, cy = x + N, y + N
            d.rectangle([cx, cy, cx + sw + 12, cy + 24], fill=C["ilustrasi_arang"])
            d.text((cx + 6, cy + 4), status, fill=C["kartu"], font=sf)
            el(f"kartu{i+1}.status", [cx, cy, cx + sw + 12, cy + 24], induk=f"kartu{i+1}.gambar")
            LOG.append(f"OK status CLAIM :: {status}")
        tx = x + 170 + 12; tw = x + CW - tx
        yy = y + 4
        baris, _ = ukur(d, judul, "judul_kartu", tw, maks_baris=2)
        y1 = yy
        yy = gambar_teks(d, tx, yy, baris, "judul_kartu", C["tinta"])
        el(f"kartu{i+1}.judul", [tx, y1, tx + max(int(d.textlength(b, font=font_untuk("judul_kartu"))) for b in baris), yy], induk=f"kartu{i+1}")
        yy += 10
        baris, _ = ukur(d, isi, "isi", tw, maks_baris=2)
        y1 = yy
        yy = gambar_teks(d, tx, yy, baris, "isi", C["tinta"])
        el(f"kartu{i+1}.isi", [tx, y1, tx + max(int(d.textlength(b, font=font_untuk("isi"))) for b in baris), yy], induk=f"kartu{i+1}")
        yy += 10
        baris, _ = ukur(d, sumber, "sumber", tw, maks_baris=1)
        y1 = yy
        yy = gambar_teks(d, tx, yy, baris, "sumber", C["tinta_lunak"])
        el(f"kartu{i+1}.sumber", [tx, y1, tx + int(d.textlength(baris[0], font=font_untuk("sumber"))), yy], induk=f"kartu{i+1}")
        if yy > y + CH:
            raise SystemExit(f"FIT-CHECK GAGAL: teks kartu{i+1} meluber sampai y={yy}, kartu berakhir {y + CH}")

    # ---------- daftar + date check ----------
    fy = 906
    for teks, sid in (("Nepal mourns its citizen killed in the Jazan refinery attack; 3 more hurt. — ANI", "S07"),
                      ("Huw Edwards gives his first interviews since his conviction. — BBC", "S09")):
        baris, _ = ukur(d, teks, "daftar", W - 2 * M, maks_baris=1)
        y1 = fy
        fy = gambar_teks(d, M, fy, baris, "daftar", C["tinta"])
        el(f"daftar.{sid}", [M, y1, M + int(d.textlength(baris[0], font=font_untuk("daftar"))), fy], cerita=sid)
        fy += 10
    baris, _ = ukur(d, "NOT 27 NOV — LEFT OUT: Cairo fire (25 Nov) · Kim tour (26 Nov) · SpaceX approval (25 Nov) · UK migration (26 Nov) · HK fire (26 Nov)", "kaki", W - 2 * M, maks_baris=1)
    y1 = fy
    fy = gambar_teks(d, M, fy, baris, "kaki", C["tinta_lunak"])
    el("datecheck", [M, y1, W - M, fy])
    if fy > H - M:
        raise SystemExit(f"FIT-CHECK GAGAL: footer meluber sampai y={fy}, batas {H - M}")

    img.save(out_png, optimize=True)
    with open(os.path.join(HERE, "elemen.json"), "w") as f:
        json.dump({"elemen": ELEMEN, "jumlah_cerita_tertulis": 9,
                   "napas": N, "margin": M, "kanvas": [W, H]}, f, indent=1)
    with open(os.path.join(HERE, "bukti", "fit-check.log"), "w") as f:
        f.write("\n".join(LOG) + "\n")
    print("entry:", out_png, os.path.getsize(out_png), "byte")
    print("elemen:", len(ELEMEN), "fit-check baris:", len(LOG))

if __name__ == "__main__":
    main()
