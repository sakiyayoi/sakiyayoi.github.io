#!/usr/bin/env python3
"""OGPお正月版の合成（SAK-244）
土台: リリー制作パーツ OG-01（1200×630、左クリーム面／右ピンク面）＝クリスマス版と同一
キャラ: 晴れ着の座りちび img/chara.webp を右面に合成（レイアウトは SAK-240 と同一）
文字: 文字デザイン正本（design-refs/text-on-image/REFERENCE.md）遵守
  - 地の色を実測: 左面 #FDF3E9（ほぼ白のクリーム）→ 明度差で読ませる
  - 文字色は1色だけ: 絵の中の暗い錨の色（帽子の深い茶 #381C1C、実測の帽子色 (48,16,16) 系）
  - グローなし／太い縁取りなし／影なし（地が明るく明度差が十分なため）
  - 書体: Kaisei Decol Bold（正本の既定）
文言は現行踏襲: 公式サイト／八乙女さきや／毎晩 22:00〜 Mirrativ で配信中！
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.expanduser("~/workspace/official-site")
OUT = os.path.join(BASE, "ogp-newyear-20261231")
FONT = os.path.expanduser("~/workspace/design-refs/text-on-image/fonts/KaiseiDecol-Bold.ttf")
os.makedirs(OUT, exist_ok=True)

W, H = 1200, 630
INK = (56, 28, 28)  # 帽子の深い茶（錨の色）

def font(size):
    return ImageFont.truetype(FONT, size)

def fit(draw, s, start, max_w, min_size=20):
    size = start
    while size > min_size:
        if draw.textlength(s, font=font(size)) <= max_w:
            return size
        size -= 2
    return min_size

def main():
    canvas = Image.open(os.path.join(BASE, "lily-ogp-parts-20261215/OG-01.png")).convert("RGB")

    # ===== キャラ合成（右のピンク面、SAK-240 と同じ配置） =====
    chara = Image.open(os.path.join(BASE, "img/chara.webp")).convert("RGBA")
    bbox = chara.getchannel("A").getbbox()
    chara = chara.crop(bbox)
    th = 492
    tw = round(chara.width * th / chara.height)
    chara = chara.resize((tw, th), Image.LANCZOS)
    cx_chara = 958
    x0 = cx_chara - tw // 2
    y0 = 548 - th
    canvas.paste(chara, (x0, y0), chara)

    # ===== 文字組み（左のクリーム面、SAK-240 と同じ位置・文言） =====
    d = ImageDraw.Draw(canvas)
    text_cx = 372
    max_w = 616

    s1 = "公式サイト"
    d.text((text_cx, 140), s1, font=font(fit(d, s1, 46, max_w)), fill=INK, anchor="ma")

    s2 = "八乙女さきや"
    d.text((text_cx, 222), s2, font=font(fit(d, s2, 104, max_w)), fill=INK, anchor="ma")

    s3 = "毎晩 22:00〜 Mirrativ で配信中！"
    d.text((text_cx, 380), s3, font=font(fit(d, s3, 50, max_w)), fill=INK, anchor="ma")

    cand_path = os.path.join(OUT, "og-card-newyear.jpg")
    canvas.save(cand_path, quality=92)
    print("candidate:", cand_path, canvas.size)

    # ===== 比較画像（現行クリスマス版／お正月版） =====
    cur = Image.open(os.path.join(BASE, "assets/og-card.jpg")).convert("RGB")
    label_h = 54
    comp = Image.new("RGB", (W, (H + label_h) * 2), (255, 255, 255))
    dc = ImageDraw.Draw(comp)
    lf = ImageFont.truetype(os.path.join(BASE, "weekly-schedule-20261214/DotGothic16-Regular.ttf"), 36)
    dc.text((24, 8), "現行（クリスマス版）", font=lf, fill=INK)
    comp.paste(cur, (0, label_h))
    dc.text((24, label_h + H + 8), "お正月版（SAK-244）", font=lf, fill=INK)
    comp.paste(canvas, (0, (label_h + H) + label_h))
    comp_path = os.path.join(OUT, "og-compare-current-vs-candidate.png")
    comp.save(comp_path)
    print("compare:", comp_path, comp.size)

    # ===== 縮小表示チェック用（幅360px） =====
    small = canvas.resize((360, round(H * 360 / W)), Image.LANCZOS)
    small_path = os.path.join(OUT, "og-card-newyear-w360.png")
    small.save(small_path)
    print("small:", small_path, small.size)

if __name__ == "__main__":
    main()
