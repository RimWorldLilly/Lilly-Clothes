#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_about_previews.py - Lilly-Clothes About 폴더 프리뷰 갱신

본 폴더(Lilly-Clothes)에 들어 있는 통과 항목만으로 About 프리뷰를 다시 만든다.
bak(Lilly-Clothes bak)의 미판정 항목은 포함하지 않는다.

만드는 것:
  About/Preview.png            1024x1024, 아이콘(헤어는 정면 합성) 촘촘한 그리드
  About/workshop-preview-N.png 576x576 시트, 가로 9칸 x 세로 3세트 = 27개/장
                               칸(64x192)은 정면/후면/측면을 위에서 아래로 쌓음
                               옷/모자는 텍스처만, 헤어는 몸+머리+헤어 합성
  남는 옛 workshop-preview-*.png는 지운다(지우기 전 백업).

옛 Preview/workshop-preview-*.png는 tools/about_preview_backup/<시각>/에
백업한 뒤 덮어쓴다. About.xml(제목 개수 포함)은 건드리지 않는다.
발견한 항목 수와 About 제목 개수가 다르면 경고만 출력한다.

실행:
  미리보기만:  py -3 tools\\make_about_previews.py
  실제 갱신:   py -3 tools\\make_about_previews.py --write
  (make_about_previews.bat.txt의 .txt를 지워 .bat로 실행하면 --write로 돈다)
Pillow 필요: py -3 -m pip install Pillow
"""
import argparse
import math
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    print("Pillow가 필요합니다: py -3 -m pip install Pillow")
    raise SystemExit(1)

DIRS = ["south", "north", "east"]
BG = (52, 54, 66)
KIND_ORDER = {"clothing": 0, "headwear": 1, "hair": 2}
KIND_LABEL = {"clothing": "옷", "headwear": "모자", "hair": "헤어"}


class Item:
    def __init__(self, name, kind, texdir):
        self.name = name
        self.kind = kind
        self.texdir = Path(texdir)

    def tex_path(self, direction):
        if self.kind == "clothing":
            return self.texdir / f"{self.name}_Thin_{direction}.png"
        return self.texdir / f"{self.name}_{direction}.png"

    def icon_path(self):
        p = self.texdir / f"{self.name}.png"
        return p if p.exists() else self.tex_path("south")


def discover_items(root):
    """본 폴더 Textures를 훑어 옷/모자/헤어 항목을 찾는다.

    review_tool.discover_items와 같은 규칙(폴더명 = 항목명)에 더해,
    Textures/Apparel/Lilly/Lilly_Dress_Thin_south.png처럼 폴더명과
    항목명이 다른 옛 구조도 파일명으로 찾아 포함한다.
    """
    found = {}

    def add(name, kind, texdir):
        found.setdefault((kind, name), Item(name, kind, texdir))

    apparel = root / "Textures" / "Apparel"
    if apparel.is_dir():
        for south in sorted(apparel.rglob("*_Thin_south.png")):
            add(south.name[: -len("_Thin_south.png")], "clothing", south.parent)
        for south in sorted(apparel.rglob("*_south.png")):
            if south.name.endswith("_Thin_south.png"):
                continue
            add(south.name[: -len("_south.png")], "headwear", south.parent)
    hair = root / "Textures" / "Hair"
    if hair.is_dir():
        for south in sorted(hair.rglob("*_south.png")):
            add(south.name[: -len("_south.png")], "hair", south.parent)

    items = sorted(found.values(),
                   key=lambda it: (KIND_ORDER[it.kind], it.name.lower()))
    return items


def about_title_counts(root):
    about = root / "About" / "About.xml"
    if not about.exists():
        return None
    text = about.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"옷\s*(\d+)\s*벌\s*/\s*모자\s*(\d+)\s*개\s*/\s*헤어\s*(\d+)\s*개", text)
    if not m:
        return None
    return {"clothing": int(m.group(1)), "headwear": int(m.group(2)),
            "hair": int(m.group(3))}


def load_rgba(path):
    return Image.open(path).convert("RGBA")


class RefImages:
    """헤어 합성용 몸/머리 기준 이미지. 없으면 None."""

    def __init__(self, root):
        self.dir = root / "docs" / "body-reference"
        self.cache = {}

    def get(self, filename):
        if filename not in self.cache:
            p = self.dir / filename
            self.cache[filename] = load_rgba(p) if p.exists() else None
        return self.cache[filename]


def hair_panel(item, direction, refs):
    """128x192 패널에 몸(y=52)+머리(y=12)+헤어(y=12)를 합성한다."""
    panel = Image.new("RGBA", (128, 192), (0, 0, 0, 0))
    # 헤어는 몸통 그릴 이유가 없어 머리만 합성한다
    head = refs.get(f"Thin_Average_Normal_{direction}.png")
    if head is not None:
        panel.alpha_composite(head.resize((128, 128), Image.LANCZOS), (0, 12))
    hair = load_rgba(item.tex_path(direction))
    # 헤어 텍스처는 256 너비 기준이라 128 너비로 줄여 얹는다.
    w = 128
    h = max(1, round(hair.height * w / hair.width))
    panel.alpha_composite(hair.resize((w, h), Image.LANCZOS), (0, 12))
    return panel


def fit_into(img, box_w, box_h):
    """알파 여백을 잘라 box 안에 비율 유지로 맞춘 이미지를 돌려준다."""
    bb = img.getchannel("A").getbbox()
    if bb:
        img = img.crop(bb)
    s = min(box_w / img.width, box_h / img.height)
    return img.resize((max(1, round(img.width * s)),
                       max(1, round(img.height * s))), Image.LANCZOS)


def workshop_cell(item, refs):
    """64x192 칸: 정면/후면/측면을 64x64씩 쌓는다."""
    cell = Image.new("RGBA", (64, 192), BG + (255,))
    for i, d in enumerate(DIRS):
        if item.kind == "hair":
            panel = fit_into(hair_panel(item, d, refs), 56, 56)
            cell.alpha_composite(panel, ((64 - panel.width) // 2,
                                         i * 64 + (64 - panel.height) // 2))
        else:
            tex = load_rgba(item.tex_path(d))
            cell.alpha_composite(tex.resize((64, 64), Image.LANCZOS),
                                 (0, i * 64))
    return cell.convert("RGB")


def build_workshop_sheets(items, refs):
    sheets = []
    for start in range(0, len(items), 27):
        chunk = items[start:start + 27]
        sheet = Image.new("RGB", (576, 576), BG)
        for idx, item in enumerate(chunk):
            sheet.paste(workshop_cell(item, refs),
                        ((idx % 9) * 64, (idx // 9) * 192))
        sheets.append((chunk, sheet))
    return sheets


def build_preview_grid(items, refs):
    """1024x1024 검정 배경에 아이콘/헤어 정면을 촘촘히 채운다."""
    canvas = Image.new("RGB", (1024, 1024), (0, 0, 0))
    n = len(items)
    if n == 0:
        return canvas
    cols = math.ceil(math.sqrt(n))
    rows = math.ceil(n / cols)
    cell = min(1024 // cols, 1024 // rows)
    x0 = (1024 - cell * cols) // 2
    y0 = (1024 - cell * rows) // 2
    for idx, item in enumerate(items):
        if item.kind == "hair":
            im = hair_panel(item, "south", refs)
        else:
            im = load_rgba(item.icon_path())
        im = fit_into(im, cell - 3, cell - 3)
        x = x0 + (idx % cols) * cell + (cell - im.width) // 2
        y = y0 + (idx // cols) * cell + (cell - im.height) // 2
        canvas.paste(im, (x, y), im)
    return canvas


def save_under_1mb(img, path, limit=1_000_000):
    """1MB를 넘지 않게 저장. 넘으면 팔레트 양자화로 줄인다."""
    import io
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    if len(buf.getvalue()) > limit:
        rgb = img.convert("RGB")
        for colors in (256, 192, 128, 96, 64):
            buf = io.BytesIO()
            rgb.quantize(colors=colors,
                         method=Image.MEDIANCUT).save(
                             buf, format="PNG", optimize=True)
            if len(buf.getvalue()) <= limit:
                break
    path.write_bytes(buf.getvalue())
    return len(buf.getvalue())


def main():
    parser = argparse.ArgumentParser(description="About 프리뷰 갱신")
    parser.add_argument("--write", action="store_true",
                        help="실제로 About 폴더에 쓴다 (없으면 미리보기만)")
    parser.add_argument("--root", default=None,
                        help="모드 폴더 경로 (기본: 이 스크립트 상위 폴더)")
    args = parser.parse_args()

    root = Path(args.root) if args.root else Path(__file__).resolve().parent.parent
    if not (root / "About").is_dir() or not (root / "Textures").is_dir():
        print(f"모드 폴더가 아닙니다: {root}")
        return 1

    items = discover_items(root)
    counts = {k: sum(1 for it in items if it.kind == k) for k in KIND_ORDER}
    print("발견 항목: " + ", ".join(
        f"{KIND_LABEL[k]} {counts[k]}" for k in KIND_ORDER)
        + f" (합계 {len(items)})")

    title = about_title_counts(root)
    if title is not None and title != counts:
        print("주의: About 제목 개수와 다릅니다. 제목: " + ", ".join(
            f"{KIND_LABEL[k]} {title[k]}" for k in KIND_ORDER)
            + " (제목은 건드리지 않음)")

    missing = []
    for item in items:
        for d in DIRS:
            if not item.tex_path(d).exists():
                missing.append(f"{item.name} {d}")
    if missing:
        print(f"방향 텍스처 없음 {len(missing)}개: " + ", ".join(missing[:20]))
        items = [it for it in items
                 if all(it.tex_path(d).exists() for d in DIRS)]
        print(f"제외 후 {len(items)}개로 만듭니다.")

    refs = RefImages(root)
    sheets = build_workshop_sheets(items, refs)
    grid = build_preview_grid(items, refs)
    print(f"Preview.png 1024x1024 ({len(items)}개), "
          f"workshop-preview 1~{len(sheets)}장 (576x576, 27개/장)")

    about = root / "About"
    old_sheets = sorted(about.glob("workshop-preview-*.png"))
    stale = [p for p in old_sheets
             if not re.fullmatch(r"workshop-preview-(\d+)\.png", p.name)
             or int(re.fullmatch(r"workshop-preview-(\d+)\.png", p.name).group(1))
             > len(sheets)]

    if not args.write:
        print("미리보기만 했습니다. 실제 갱신은 --write 를 붙이세요.")
        if stale:
            print("지워질 옛 시트: " + ", ".join(p.name for p in stale))
        return 0

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = root / "tools" / "about_preview_backup" / stamp
    backup.mkdir(parents=True, exist_ok=True)
    for p in [about / "Preview.png"] + old_sheets:
        if p.exists():
            shutil.copy2(p, backup / p.name)
    print(f"옛 프리뷰 백업: {backup}")

    size = save_under_1mb(grid, about / "Preview.png")
    print(f"Preview.png {size}바이트")
    for i, (chunk, sheet) in enumerate(sheets, 1):
        path = about / f"workshop-preview-{i}.png"
        size = save_under_1mb(sheet, path)
        print(f"{path.name} ({len(chunk)}개) {size}바이트")
    for p in stale:
        p.unlink()
        print(f"옛 시트 삭제: {p.name}")
    print("완료. 커밋/창작마당 재등록은 하지 않았습니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
