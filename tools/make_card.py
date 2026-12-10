#!/usr/bin/env python3
"""投稿用の「文字入りカード」画像を作る(スタイルC+見出し)。

使い方:
  python3 tools/make_card.py --headline "あれ、いつ決めたっけ？\\nを3行で無くす" \
      --sub "3行だけ残せば、迷わない" --motif order \
      --out images/2026-12-11-decision.png

見出しのコツ: \\n で句の切れ目(意味のまとまり)ごとに改行を指定する。各行は全角11字以内。
  例: "乾燥機の中の籾、\\nどの田んぼの？"  (1行目8字・2行目7字)

出力: --out のPNG(本体)と、同名の .jpg(Instagram投稿用)。
  Instagram APIはJPEGしか受け付けないため、JPEGも同時に作る。
サイズ: 1080x1350 (4:5)。APIが受け付ける比率は 4:5〜1.91:1。
モチーフ(--motif): rows=畝の波線 / order=散らばった点→並んだ点 / field=遠近の畑と朝日
色: 緑 #1D9E75 / 黄 #EF9F27 / 白。文字だけ読みやすさのため濃い緑 #17382E。
"""
import argparse
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
G = (0x1D, 0x9E, 0x75)      # 緑
A = (0xEF, 0x9F, 0x27)      # 黄
INK = (0x17, 0x38, 0x2E)    # 文字用の濃い緑
GRAY = (0xC4, 0xCC, 0xC8)   # 「散らばった点」用
MARGIN = 90                 # 左右の余白(プロフィールのグリッド表示で端が切れても安全)

FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
]


def find_font_path():
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            return p
    # 見つからないときは fc-list で日本語フォントを探す
    import subprocess
    try:
        out = subprocess.run(["fc-list", ":lang=ja", "file"], capture_output=True, text=True).stdout
        for line in out.splitlines():
            path = line.split(":")[0].strip()
            if path:
                return path
    except Exception:
        pass
    return None


FONT_PATH = find_font_path()


def font(size):
    if FONT_PATH is None:
        return ImageFont.load_default()
    return ImageFont.truetype(FONT_PATH, size, index=0)


NO_LINE_START = set("、。，．）」』】！？!?,.ー")


def wrap(d, text, f, maxw):
    """文字単位で折り返す。\\n は手動の改行(句の切れ目を指定したいとき)。行頭に句読点が来ないようにする。"""
    lines = []
    for para in text.replace("\\n", "\n").split("\n"):
        cur = ""
        for ch in para:
            if cur and d.textlength(cur + ch, font=f) > maxw:
                if ch in NO_LINE_START:
                    cur += ch
                    continue
                lines.append(cur)
                cur = ch
            else:
                cur += ch
        if cur:
            lines.append(cur)
    return lines


def draw_headline(d, text, top, max_lines=3):
    """見出しを描く。\\n で句の切れ目を指定すると、各行が折り返されずに収まる最大の字の大きさを選ぶ。
    指定が無い・収まらないときは、3行以内に収まる大きさで自動折り返しする。"""
    maxw = W - MARGIN * 2
    n_manual = len(text.replace("\\n", "\n").split("\n"))
    chosen = None
    for size in range(116, 59, -2):           # 1) 手動の改行どおりに、折り返し無しで収まる最大サイズ
        f = font(size)
        lines = wrap(d, text, f, maxw)
        if len(lines) == n_manual and len(lines) <= max_lines:
            chosen = (size, f, lines)
            break
    if chosen is None:                         # 2) 収まらなければ、3行以内になる最大サイズで自動折り返し
        for size in range(116, 59, -2):
            f = font(size)
            lines = wrap(d, text, f, maxw)
            if len(lines) <= max_lines:
                chosen = (size, f, lines)
                break
    if chosen is None:
        size = 60
        f = font(size)
        chosen = (size, f, wrap(d, text, f, maxw)[:max_lines])
    size, f, lines = chosen
    y = top
    for ln in lines:
        d.text((MARGIN, y), ln, font=f, fill=INK)
        y += int(size * 1.28)
    return y


def draw_sub(d, text, top):
    if not text:
        return top
    maxw = W - MARGIN * 2
    f = font(46)
    lines = wrap(d, text, f, maxw)[:2]
    y = top
    for ln in lines:
        d.text((MARGIN, y), ln, font=f, fill=G)
        y += 66
    return y


def wave(d, y0, color, phase, amp=26, width=9):
    pts = [(x, y0 + amp * math.sin(x / 95.0 + phase)) for x in range(0, W + 1, 6)]
    d.line(pts, fill=color, width=width, joint="curve")


def tint(c, a):
    return tuple(int(255 - (255 - v) * a) for v in c)


def motif_rows(d, base):
    for i, (dy, a) in enumerate([(0, 1.0), (110, 0.65), (220, 0.4)]):
        wave(d, base + dy, tint(G, a), i)
    d.ellipse((W - MARGIN - 150, base - 190, W - MARGIN, base - 40), fill=A)


def motif_order(d, base):
    import random
    rnd = random.Random(7)
    # 左: 散らばった灰色の点
    for _ in range(16):
        x = rnd.randint(MARGIN, 470)
        y = rnd.randint(base - 120, base + 130)
        r = rnd.randint(7, 16)
        d.ellipse((x - r, y - r, x + r, y + r), fill=GRAY)
    # 矢印(細い線)
    ay = base + 5
    d.line((500, ay, 590, ay), fill=G, width=7)
    d.polygon([(590, ay - 18), (590, ay + 18), (625, ay)], fill=G)
    # 右: 並んだ緑の点
    for i in range(4):
        cx = 690 + i * 78
        d.ellipse((cx - 24, ay - 24, cx + 24, ay + 24), fill=G)
    d.ellipse((W - MARGIN - 130, base + 90, W - MARGIN, base + 220), fill=A)


def motif_field(d, base):
    horizon = base - 40
    d.line((0, horizon, W, horizon), fill=G, width=8)
    for x in range(-200, W + 201, 180):
        d.line((x, H + 20, W / 2 + (x - W / 2) * 0.12, horizon), fill=tint(G, 0.75), width=7)
    d.pieslice((W / 2 - 130, horizon - 130, W / 2 + 130, horizon + 130), 180, 360, fill=A)


MOTIFS = {"rows": motif_rows, "order": motif_order, "field": motif_field}


def make(headline, sub, motif, out_png):
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    y = draw_headline(d, headline, top=130)
    draw_sub(d, sub, top=y + 36)
    MOTIFS[motif](d, base=980)
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    img.save(out_png, "PNG", optimize=True)
    out_jpg = os.path.splitext(out_png)[0] + ".jpg"
    img.convert("RGB").save(out_jpg, "JPEG", quality=95, subsampling=0, optimize=True)
    return out_png, out_jpg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--headline", required=True, help="見出し。全角20字以内、2〜3行。\\nで改行位置を指定できる")
    ap.add_argument("--sub", default="", help="補足の一行。全角24字以内")
    ap.add_argument("--motif", choices=sorted(MOTIFS), default="rows")
    ap.add_argument("--out", required=True, help="出力PNGのパス(同名の.jpgも作る)")
    a = ap.parse_args()
    if FONT_PATH is None:
        print("警告: 日本語フォントが見つかりません。文字が正しく出ません", file=sys.stderr)
    png, jpg = make(a.headline, a.sub, a.motif, a.out)
    print(png)
    print(jpg)


if __name__ == "__main__":
    main()
