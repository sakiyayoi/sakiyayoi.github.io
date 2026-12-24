#!/usr/bin/env python3
"""OGPクリスマス版の合成（SAK-240）
土台: リリー制作パーツ OG-01（1200×630、左クリーム面／右ピンク面）
キャラ: 座りちび img/chara.webp を右面に合成
文字: DotGothic16、白＋紺フチ＋ピンクのオフセット影（ステータスバナーの文字組み方式）
本番差し替えはしない。候補と比較画像の作成のみ。
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.expanduser("~/workspace/official-site")
OUT = os.path.join(BASE, "ogp-christmas-20261224")
FONT = os.path.join(BASE, "weekly-schedule-20261214/DotGothic16-Regular.ttf")
os.makedirs(OUT, exist_ok=True)

W, H = 1200, 630
INK = (43, 36, 54)          # 紺フチ（サイトの INK）
WHITE = (255, 255, 255)
PINK_SHADOW = (255, 92, 158)


def font(size):
    return ImageFont.truetype(FONT, size)


def fit(draw, s, start, max_w, min_size=20):
    size = start
    while size > min_size:
        if draw.textlength(s, font=font(size)) <= max_w:
            return size
        size -= 2
    return min_size


def deco_text(draw, cx, y, s, size):
    """白＋紺フチ＋ピンクのオフセット影。cx は中央、y は上端。"""
    f = font(size)
    sw = max(2, round(size / 11))
    off = max(3, round(size / 14))
    # ピンクのオフセット影（フチごとずらして描く）
    draw.text((cx + off, y + off), s, font=f, fill=PINK_SHADOW,
              anchor="ma", stroke_width=sw, stroke_fill=PINK_SHADOW)
    # 本体
    draw.text((cx, y), s, font=f, fill=WHITE,
              anchor="ma", stroke_width=sw, stroke_fill=INK)


def main():
    canvas = Image.open(os.path.join(BASE, "lily-ogp-parts-20261215/OG-01.png")).convert("RGB")

    # ===== キャラ合成（右のピンク面） =====
    chara = Image.open(os.path.join(BASE, "img/chara.webp")).convert("RGBA")
    bbox = chara.getchannel("A").getbbox()
    chara = chara.crop(bbox)
    th = 492  # 目標の高さ
    tw = round(chara.width * th / chara.height)
    chara = chara.resize((tw, th), Image.LANCZOS)
    cx_chara = 958                    # 右面の中心あたり
    x0 = cx_chara - tw // 2
    y0 = 548 - th                     # 下端をギンガム帯の手前にそろえる
    canvas.paste(chara, (x0, y0), chara)

    # ===== 文字組み（左のクリーム面） =====
    d = ImageDraw.Draw(canvas)
    text_cx = 372                     # クリーム面（x 40〜700）の中心
    max_w = 616

    s1 = "公式サイト"
    deco_text(d, text_cx, 140, s1, fit(d, s1, 46, max_w))

    s2 = "八乙女さきや"
    deco_text(d, text_cx, 222, s2, fit(d, s2, 104, max_w))

    s3 = "毎晩 22:00〜 Mirrativ で配信中！"
    deco_text(d, text_cx, 380, s3, fit(d, s3, 50, max_w))

    cand_path = os.path.join(OUT, "og-card-christmas.jpg")
    canvas.save(cand_path, quality=92)
    print("candidate:", cand_path, canvas.size)

    # ===== 比較画像（現行／候補を縦に並べる） =====
    cur = Image.open(os.path.join(BASE, "assets/og-card.jpg")).convert("RGB")
    label_h = 54
    comp = Image.new("RGB", (W, (H + label_h) * 2), (255, 255, 255))
    dc = ImageDraw.Draw(comp)
    lf = font(36)
    dc.text((24, 8), "現行", font=lf, fill=INK)
    comp.paste(cur, (0, label_h))
    dc.text((24, label_h + H + 8), "クリスマス版（SAK-240）", font=lf, fill=INK)
    comp.paste(canvas, (0, (label_h + H) + label_h))
    comp_path = os.path.join(OUT, "og-compare-current-vs-candidate.png")
    comp.save(comp_path)
    print("compare:", comp_path, comp.size)

    # ===== 縮小表示チェック用（幅360px） =====
    small = canvas.resize((360, round(H * 360 / W)), Image.LANCZOS)
    small_path = os.path.join(OUT, "og-card-christmas-w360.png")
    small.save(small_path)
    print("small:", small_path, small.size)


if __name__ == "__main__":
    main()
