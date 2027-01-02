#!/usr/bin/env python3
"""週間配信予定表ジェネレータ（テンプレート v2・リリー土台絵版）
使い方: python3 build_schedule.py
週を変える時は WEEKS の中身を差し替えるだけ（日付・曜日は実カレンダーで確認してから書く）。
土台はリリー制作パーツ（W-01 フレーム／W-02 タイトル／W-03 ケーキ＋P-01 ロゴ）を使用。
曜日・日付・時刻などの正確さが要る文字は全てこのスクリプトで載せる（DotGothic16）。
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.expanduser("~/workspace/official-site")
PARTS = os.path.join(BASE, "preview-pixel/parts")
IMG = os.path.join(BASE, "preview-pixel/img")
LILY = os.path.join(BASE, "lily-weekly-schedule-parts-20261211")
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "DotGothic16-Regular.ttf")

W, H = 1200, 1500
INK = (43, 36, 54)
PINK_DEEP = (201, 42, 99)
MINT = (94, 205, 175)
WHITE = (255, 255, 255)
SUB = (138, 115, 131)
SAT = (74, 127, 181)
SUN = (229, 72, 126)

# フレーム実測値（W-01: 行帯の上端y・内側 x は 96〜1092）
BAND_TOPS = [316, 452, 588, 724, 860, 996, 1132]
BAND_H = 132

# フック行（テーマの下に添える説明・特典情報）: 公式一次情報で確認済みの内容だけを書き、
# 数字（条件・期間）は出典メモとセットで正確に保つ。出典は README「フック行の付け方」参照。
# スラコロ Vol.109（2026-12-11〜12-21）: 累計メダル250万でペットラピピ、500万でペットクリスマスラピピ
#   出典: hidden_files/slapon-official-research-20261211.md（Mirrativ 公式X）
HOOK_SLACOLO = (
    "Vol.109開催中！ 累計メダル250万でペットラピピ、",
    "500万でペットクリスマスラピピがもらえる（〜12/21）",
)
# プチラン（12/12）: 「プチオリジナルグッズ杯 アクリルお守り編」（クラスC以上限定）。
#   受け取り100万pt達成でも名前入りアクリルお守りが作れる／1〜5位は色が選べる＋漢字四文字カスタム。
#   出典: 本人が提示したアプリ内イベントページのスクショ（2026-12-11）。
#   調査メモ: hidden_files/puchiran-omamori-research-20261211.md
HOOK_PUCHIRAN = (
    "オリジナルグッズ杯 アクリルお守り編！",
    "1〜5位・100万pt達成で名前入りお守りが作れる",
)
# クリスマスパーティ（12/25）: 本人の告知文そのまま（2026-12-25 本人決定）。
#   SUPERFEVER と「椅子が出たら10000還元」は本人が自分の配信について述べた内容。
HOOK_XMAS_PARTY = (
    "SUPERFEVERするよ！",
    "椅子が出たら10000還元！",
)

# 週の定義: (フォルダ名, 期間表記, [(月日, 曜日, 曜日色, 誕生日, 今日, お休み, テーマ, 昼夜2部, フック), ...])
#   テーマ: その日のテーマ（本人が決めた言葉をそのまま。無ければ None）
#   昼夜2部: (昼の表記, 夜のテーマ) のタプル。昼の時刻は未確定ならテーマだけ書き、
#     決まったら昼の表記の先頭に「HH:MM〜 」を付ける（例: "15:00〜 初見歓迎"）。無ければ None
#   フック: テーマ行の下に出す説明行のタプル（1〜2行）。2部構成の日は夜のテーマ側に付ける。無ければ None
WEEKS = [
    (
        "weekly-schedule-20270104",
        "1/4（月）〜1/10（日）",
        [
            ("1/4", "月", INK, False, False, False, None, None, None, None),  # テーマ未決定。ギフラン期間中（〜1/8）
            ("1/5", "火", INK, False, False, False, None, None, None, "メタスト日"),  # テーマ未決定。メタスト日（第1週分1枚目。1月計画）
            ("1/6", "水", INK, False, False, False, None, None, None, "メタスト日"),  # テーマ未決定。メタスト日（第1週分2枚目）。スラコロモンスター①最終日
            ("1/7", "木", INK, False, False, False, None, None, None, "大会スタート"),  # テーマ未決定。スラコロチャンピオンシップ開始（1/7〜1/9）
            ("1/8", "金", INK, False, False, False, None, None, None, "ギフラン最終日"),  # テーマ未決定。ギフラン最終日＋積みの+2の日＋ロング
            ("1/9", "土", SAT, False, False, False, None, None, None, None),  # テーマ未決定。チャンピオンシップ最終日ごろ
            ("1/10", "日", SUN, False, False, False, None, None, None, None),  # テーマ未決定。積みの確定日＋ロング
        ],
    ),
]


def font(size):
    return ImageFont.truetype(FONT, size)


def text_c(draw, cx, y, s, f, fill):
    draw.text((cx, y), s, font=f, fill=fill, anchor="ma")


def fit_size(draw, lines, start, max_w=610, min_size=18):
    """全行が max_w に収まる最大のフォントサイズを返す（フック行のはみ出し防止）。"""
    size = start
    while size > min_size:
        f = font(size)
        if all(draw.textlength(s, font=f) <= max_w for s in lines):
            return size
        size -= 1
    return min_size


def draw_hook(draw, x, y, lines, start, pitch):
    """フック行を描く。幅に合わせて自動で縮小し、行帯（132px）内に収める。"""
    size = fit_size(draw, lines, start)
    f = font(size)
    for i, s in enumerate(lines):
        draw.text((x, y + i * pitch), s, font=f, fill=PINK_DEEP)
    return size


def build(folder, period, week):
    canvas = Image.open(os.path.join(LILY, "W-01_frame.png")).convert("RGB")
    d = ImageDraw.Draw(canvas, "RGBA")

    # ===== ヘッダー =====
    # タイトルプレート（リリー W-02）を上端中央に名札状に重ねる
    title = Image.open(os.path.join(LILY, "W-02_title.png")).convert("RGBA")
    tw = 620
    title = title.resize((tw, int(title.height * tw / title.width)))
    canvas.paste(title, ((W - tw) // 2, 2), title)
    # 期間
    text_c(d, W // 2, 146, period, font(33), INK)
    # ロゴ（名前）左＋公式ちびキャラ右
    logo = Image.open(os.path.join(PARTS, "P-01_logo.png")).convert("RGBA")
    lw = 500
    logo = logo.resize((lw, int(logo.height * lw / logo.width)))
    canvas.paste(logo, (104, 170), logo)
    chara = Image.open(os.path.join(IMG, "chara-stand.webp")).convert("RGBA")
    ch = 158
    chara = chara.resize((int(chara.width * ch / chara.height), ch))
    canvas.paste(chara, (W - 108 - chara.width, 168), chara)
    d = ImageDraw.Draw(canvas, "RGBA")

    # ===== 曜日行 =====
    for (date_s, wd, wd_col, bday, today, rest, theme, split, hook, mark), top in zip(week, BAND_TOPS):
        if today:
            d.rectangle([112, top + 4, 1076, top + BAND_H - 4], fill=(94, 205, 175, 44))
        if bday:
            d.rectangle([112, top + 4, 1076, top + BAND_H - 4], fill=(255, 92, 158, 30))
        # 日付（大きな曜日＋小さな日付ではなく、実測で読みやすい並び）
        d.text((140, top + 32), date_s, font=font(56), fill=PINK_DEEP if today else INK)
        cx0, cy0 = 372, top + 34
        d.rectangle([cx0, cy0, cx0 + 62, cy0 + 62], fill=wd_col)
        d.text((cx0 + 31, cy0 + 3), wd, font=font(43), fill=WHITE, anchor="ma")
        if rest:
            d.text((478, top + 28), "配信お休み", font=font(48), fill=SUB)
        elif split:
            # 昼・夜の2部構成の日: 行を上下2段に分け、昼（時刻は書かない）／夜（毎晩の22:00〜）で示す
            day_theme, night_theme = split
            if hook:
                # フックがある日は2段を少し詰め、夜テーマの下にフック行を入れる
                d.text((478, top + 6), f"昼 {day_theme}", font=font(28), fill=INK)
                d.text((478, top + 40), f"夜 22:00〜 {night_theme}", font=font(28), fill=INK)
                draw_hook(d, 478, top + 76, hook, 22, 25)
            else:
                d.text((478, top + 16), f"昼 {day_theme}", font=font(38), fill=INK)
                d.text((478, top + 72), f"夜 22:00〜 {night_theme}", font=font(38), fill=INK)
        elif theme:
            # テーマがある日は「22:00〜 テーマ」を主行にし、定型の内容行は出さない
            avail = (940 if today else 1076) - 478
            full = f"22:00〜 {theme}"
            fitted = None
            for fs in (48, 44, 40, 36, 32):
                if d.textlength(full, font=font(fs)) <= avail:
                    fitted = fs
                    break
            if hook:
                # フックがある日は主行を少し上げて、テーマの下にフック行を入れる
                d.text((478, top + 14), full, font=font(fitted or 44), fill=INK)
                draw_hook(d, 478, top + 68, hook, 24, 29)
            elif fitted:
                d.text((478, top + 26), full, font=font(fitted), fill=INK)
            else:
                # 長いテーマは2行に折り返す（区切り文字で、左右の幅が近くなる位置で分割）
                best = None
                for i in range(2, len(theme) - 1):
                    if theme[i - 1] in "の＋・と":
                        lw = d.textlength(f"22:00〜 {theme[:i]}", font=font(34))
                        rw = d.textlength(theme[i:], font=font(34))
                        if lw <= avail and rw <= avail and (best is None or abs(lw - rw) < best[0]):
                            best = (abs(lw - rw), i)
                cut = best[1] if best else len(theme) // 2
                d.text((478, top + 8), f"22:00〜 {theme[:cut]}", font=font(34), fill=INK)
                d.text((478, top + 58), theme[cut:], font=font(34), fill=INK)
        else:
            d.text((478, top + 26), "22:00〜 配信", font=font(48), fill=INK)
            d.text((480, top + 86), "雑談・ゲーム・歌", font=font(26), fill=SUB)
        if mark:
            # リスナー向けカレンダー（1月計画）の軽い取り込み: 星の動きの目印ピル（2027-01-02 本人決定）
            #   応援デー＝ピンク地に白文字／メタスト日＝紫地／イベント系＝黄色地。内部の作戦（ミス回数等）は出さない
            if mark == "応援デー":
                mfill, mtext = PINK_DEEP, WHITE
            elif mark == "メタスト日":
                mfill, mtext = (167, 139, 250), INK
            else:
                mfill, mtext = (254, 223, 98), INK
            mf = font(27)
            mw = int(d.textlength(mark, font=mf)) + 36
            mx = 1048 - mw
            my = top + 66 if today else top + 14
            d.rectangle([mx, my, mx + mw, my + 42], fill=mfill)
            d.rectangle([mx, my, mx + mw, my + 42], outline=INK, width=3)
            d.text((mx + mw // 2, my + 5), mark, font=mf, fill=mtext, anchor="ma")
        if today:
            tx = 950
            d.rectangle([tx, top + 14, tx + 98, top + 56], fill=MINT)
            d.rectangle([tx, top + 14, tx + 98, top + 56], outline=INK, width=3)
            d.text((tx + 49, top + 17), "今日", font=font(32), fill=INK, anchor="ma")
        if bday:
            d.text((756, top + 84), "お誕生日！", font=font(32), fill=PINK_DEEP)
            cake = Image.open(os.path.join(LILY, "W-03_birthday.png")).convert("RGBA")
            cake = cake.resize((96, 96))
            canvas.paste(cake, (952, top + 20), cake)
            d = ImageDraw.Draw(canvas, "RGBA")

    # ===== フッター帯（自己紹介の繰り返し）=====
    text_c(d, W // 2, 1294, "毎晩 22:00〜 Mirrativ で配信中！", font(33), INK)
    text_c(d, W // 2, 1338, "八乙女さきや 公式サイト  sakiyayoi.github.io", font(21), (90, 70, 84))
    text_c(d, W // 2, 1364, "※ 予定は変更になる場合があります", font(17), SUB)

    out_dir = os.path.expanduser("~/workspace/proactivity/weekly-schedule-20261221")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, folder + ".png")
    canvas.save(out)
    print("saved", out, canvas.size)


if __name__ == "__main__":
    for folder, period, week in WEEKS:
        build(folder, period, week)
