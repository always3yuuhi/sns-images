#!/usr/bin/env python3
"""「自分のアプリのコード、どこにしまった？」のカルーセル（5枚）を作る。

使い方:
  python3 tools/make_carousel_codebasho.py --home home.png --card card.png --outdir images

home.png: ホーム画面アプリのスクショ（1080x2424）
card.png: 「プロジェクトの進行」カード画面のスクショ（1080x2424）
出力: outdir に carousel-codebasho-1.jpg 〜 -5.jpg（1080x1350, JPEG）
色とフォントは make_card.py と同じ（緑 #1D9E75 / 黄 #EF9F27 / 文字 #17382E）。
"""
import argparse
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1350
G = (0x1D, 0x9E, 0x75)
A = (0xEF, 0x9F, 0x27)
INK = (0x17, 0x38, 0x2E)
SUB = (0x5A, 0x6E, 0x66)
GRAY = (0xC4, 0xCC, 0xC8)
BG = (0xFF, 0xFF, 0xFF)
PALE = (0xEE, 0xF7, 0xF3)
MARGIN = 90
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"


def f(size, bold=True):
    return ImageFont.truetype(BOLD if bold else REG, size, index=0)


def lines(d, xy, text, font, fill, gap=1.45):
    x, y = xy
    for ln in text.split("\n"):
        d.text((x, y), ln, font=font, fill=fill)
        y += int(font.size * gap)
    return y


def page_no(d, n, total=5):
    d.text((W - MARGIN, 60), f"{n} / {total}", font=f(28, False), fill=SUB, anchor="ra")


def phone(img, shot, top, height, x=None, crop=None):
    """スクショを角丸＋縁つきのスマホ風に貼る。戻り値は (左上x, 左上y, 倍率)。"""
    if crop:
        shot = shot.crop(crop)
    s = height / shot.height
    w = int(shot.width * s)
    sc = shot.resize((w, height), Image.LANCZOS)
    if x is None:
        x = (W - w) // 2
    bez = 12
    r = 44
    # 影
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).rounded_rectangle((x - bez + 8, top - bez + 14, x + w + bez + 8, top + height + bez + 14), r + bez, fill=70)
    sh = sh.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(5)).resize((W, H))
    img.paste((0, 0, 0), (0, 0), sh)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x - bez, top - bez, x + w + bez, top + height + bez), r + bez, fill=(0x1E, 0x22, 0x2B))
    mask = Image.new("L", (w, height), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w, height), r, fill=255)
    img.paste(sc, (x, top), mask)
    return x, top, s, (crop[0] if crop else 0), (crop[1] if crop else 0)


def pin(d, geo, ox, oy, tx, ty, label, sub=None, box=None):
    """スクショ上の点(ox,oy:元画像座標)から右側の説明(tx,ty)へ線を引く。"""
    x0, y0, s, cx, cy = geo
    px, py = x0 + (ox - cx) * s, y0 + (oy - cy) * s
    if box:
        bx0, by0, bx1, by1 = box
        d.rounded_rectangle((x0 + (bx0 - cx) * s, y0 + (by0 - cy) * s, x0 + (bx1 - cx) * s, y0 + (by1 - cy) * s), 12, outline=A, width=5)
    d.line((px, py, tx - 16, ty + 20), fill=A, width=4)
    d.ellipse((px - 11, py - 11, px + 11, py + 11), fill=A, outline=BG, width=3)
    y = lines(d, (tx, ty), label, f(31), INK, 1.35)
    if sub:
        lines(d, (tx, y + 2), sub, f(26, False), SUB, 1.4)


def slide1(home):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    page_no(d, 1)
    y = lines(d, (MARGIN, 120), "自分のアプリのコード、\nどこにしまった？", f(78), INK, 1.4)
    lines(d, (MARGIN, y + 20), "記録を「ホーム画面」に\n置いたら迷わなくなった話", f(42), G, 1.45)
    # 下半分にスマホ（上部だけ見せる）
    phone(img, home, 640, 600, x=W - MARGIN - 470, crop=(0, 120, 1080, 1500))
    d = ImageDraw.Draw(img)
    d.text((MARGIN, H - 190), "スワイプして\n中を見る →", font=f(36), fill=A, spacing=14)
    return img


def slide2():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    page_no(d, 2)
    lines(d, (MARGIN, 120), "直そうとしたら、\n本体が2つあった", f(66), INK, 1.4)
    lines(d, (MARGIN, 350), "自作の音楽アプリを直そうとしたら、\n似た名前の作業フォルダが2つ出てきた。", f(34, False), SUB, 1.6)
    # フォルダ2つ
    def folder(x, y, name):
        d.rounded_rectangle((x, y + 30, x + 360, y + 300), 26, fill=PALE, outline=G, width=5)
        d.rounded_rectangle((x, y, x + 150, y + 60), 18, fill=PALE, outline=G, width=5)
        d.rectangle((x + 5, y + 33, x + 145, y + 62), fill=PALE)
        d.text((x + 180, y + 170), name, font=f(46), fill=INK, anchor="mm")
    folder(MARGIN, 560, "Flutter版")
    folder(W - MARGIN - 360, 560, "Kotlin版")
    d.text((W // 2, 730), "？", font=f(80), fill=A, anchor="mm")
    d.rounded_rectangle((MARGIN, 960, W - MARGIN, 1180), 26, fill=(0xFD, 0xF3, 0xE4))
    lines(d, (MARGIN + 40, 995), "関連する最後の記録は 8月16日。\nどちらが本体か、思い出すのに\n時間がかかった。", f(36), INK, 1.45)
    return img


def slide3(home):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    page_no(d, 3)
    lines(d, (MARGIN, 110), "① ホーム画面に\n全プロジェクトの「今」", f(56), INK, 1.35)
    geo = phone(img, home, 340, 900, x=MARGIN - 20, crop=(0, 150, 1080, 2300))
    d = ImageDraw.Draw(img)
    tx = 600
    pin(d, geo, 760, 629, tx, 360, "1日の使い方を\n色で表示", "睡眠・画面・移動・行動")
    pin(d, geo, 200, 1246, tx, 640, "今日の\nスクリーンタイム", "スマホを見すぎない工夫")
    pin(d, geo, 1000, 1810, tx, 900, "プロジェクトの進行", "構想15・設計5・実装1\n完成25・保留11\n全57件がひと目でわかる",
        box=(40, 1715, 1045, 1900))
    return img


def slide4(card):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    page_no(d, 4)
    lines(d, (MARGIN, 110), "② 進行中の21件を\n1枚ずつめくって見直す", f(56), INK, 1.35)
    geo = phone(img, card, 340, 900, x=MARGIN - 20, crop=(0, 150, 1080, 2340))
    d = ImageDraw.Draw(img)
    tx = 600
    pin(d, geo, 585, 575, tx, 350, "いまの段階", "構想 → 設計 → 実装 → 完成", box=(105, 530, 575, 615))
    pin(d, geo, 960, 1000, tx, 560, "いまの状況を1行", box=(100, 850, 965, 1055))
    pin(d, geo, 960, 1235, tx, 750, "次の一手を1行", box=(100, 1088, 965, 1295))
    pin(d, geo, 1000, 2120, tx, 950, "ボタン1つで\n段階を更新", "カードをタップすると\n元の記録（Notion）が開く")
    return img


def slide5():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    page_no(d, 5)
    lines(d, (MARGIN, 140), "この3つを、1行で残す", f(64), INK, 1.4)
    items = [("本体の場所", "どのフォルダ・どのリポジトリか"), ("最後に触った日", "いつ止まったか"), ("次の一手", "再開したら何をするか")]
    y = 330
    for i, (t, s) in enumerate(items):
        d.ellipse((MARGIN, y + 4, MARGIN + 64, y + 68), fill=G)
        d.text((MARGIN + 32, y + 36), str(i + 1), font=f(36), fill=BG, anchor="mm")
        d.text((MARGIN + 100, y), t, font=f(44), fill=INK)
        d.text((MARGIN + 100, y + 66), s, font=f(30, False), fill=SUB)
        y += 170
    lines(d, (MARGIN, 870), "書くだけでなく、毎日目に入る場所に\n置いておくのがコツでした。", f(36), G, 1.5)
    d.rounded_rectangle((MARGIN, 1060, W - MARGIN, 1230), 26, fill=PALE)
    lines(d, (MARGIN + 40, 1090), "個人開発の方、コードの置き場所は\nどう管理していますか？", f(36), INK, 1.45)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--home", required=True)
    ap.add_argument("--card", required=True)
    ap.add_argument("--outdir", default="images")
    ap.add_argument("--prefix", default="carousel-codebasho")
    a = ap.parse_args()
    home = Image.open(a.home).convert("RGB")
    card = Image.open(a.card).convert("RGB")
    slides = [slide1(home), slide2(), slide3(home), slide4(card), slide5()]
    os.makedirs(a.outdir, exist_ok=True)
    for i, im in enumerate(slides, 1):
        p = os.path.join(a.outdir, f"{a.prefix}-{i}.jpg")
        im.save(p, "JPEG", quality=90)
        print(p)


if __name__ == "__main__":
    main()
