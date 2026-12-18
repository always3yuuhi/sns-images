#!/usr/bin/env python3
"""「1日のスマホ使う時間はどれくらい？」のカルーセル（3枚）を作る。

使い方:
  python3 tools/make_carousel_sumahojikan.py --home home.png --card card.png --outdir images

部品（スマホ枠・注釈線）は make_carousel_codebasho.py のものを使う。
"""
import argparse
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from make_carousel_codebasho import (W, H, G, A, INK, SUB, BG, PALE, MARGIN,  # noqa: E402
                                     f, lines, phone, pin)

TOTAL = 3


def page_no(d, n):
    d.text((W - MARGIN, 60), f"{n} / {TOTAL}", font=f(28, False), fill=SUB, anchor="ra")


def slide1(home):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    page_no(d, 1)
    y = lines(d, (MARGIN, 120), "1日のスマホ、\n使う時間は\nどれくらい？", f(84), INK, 1.35)
    lines(d, (MARGIN, y + 20), "AIを使い始めて\n1日約2時間減った話", f(44), G, 1.45)
    phone(img, home, 640, 610, x=W - MARGIN - 430, crop=(0, 120, 1080, 1700))
    d = ImageDraw.Draw(img)
    d.text((MARGIN, H - 190), "スワイプして\n中を見る →", font=f(36), fill=A, spacing=14)
    return img


def slide2(home):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    page_no(d, 2)
    lines(d, (MARGIN, 110), "① 1日の使い方を\nホーム画面で毎日見る", f(56), INK, 1.35)
    geo = phone(img, home, 340, 900, x=MARGIN - 20, crop=(0, 150, 1080, 2300))
    d = ImageDraw.Draw(img)
    tx = 600
    pin(d, geo, 760, 629, tx, 360, "24時間を色で表示", "睡眠・画面・移動・行動\nどこに時間を使ったか\nひと目でわかる")
    pin(d, geo, 520, 1010, tx, 640, "画面を見た時間", "1日の中で2.3h", box=(340, 950, 520, 1065))
    pin(d, geo, 760, 1268, tx, 840, "今日のスクリーンタイム", "昨日は1時間31分\n画面をつけた回数も出る",
        box=(40, 1190, 760, 1345))
    return img


def slide3(card):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    page_no(d, 3)
    lines(d, (MARGIN, 110), "② 浮いた時間で\nやることが明確に", f(56), INK, 1.35)
    geo = phone(img, card, 340, 900, x=MARGIN - 20, crop=(0, 150, 1080, 2340))
    d = ImageDraw.Draw(img)
    tx = 600
    pin(d, geo, 585, 575, tx, 350, "進行中のプロジェクト", "21件を1枚ずつ見直す", box=(105, 530, 575, 615))
    pin(d, geo, 960, 1000, tx, 600, "いまの状況", box=(100, 850, 965, 1055))
    pin(d, geo, 960, 1235, tx, 780, "次の一手", "迷わず次に動ける", box=(100, 1088, 965, 1295))
    lines(d, (tx, 1030), "無駄な時間が\n本当になくなった", f(34), G, 1.4)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--home", required=True)
    ap.add_argument("--card", required=True)
    ap.add_argument("--outdir", default="images")
    ap.add_argument("--prefix", default="carousel-sumahojikan")
    a = ap.parse_args()
    home = Image.open(a.home).convert("RGB")
    card = Image.open(a.card).convert("RGB")
    os.makedirs(a.outdir, exist_ok=True)
    for i, im in enumerate([slide1(home), slide2(home), slide3(card)], 1):
        p = os.path.join(a.outdir, f"{a.prefix}-{i}.jpg")
        im.save(p, "JPEG", quality=90)
        print(p)


if __name__ == "__main__":
    main()
