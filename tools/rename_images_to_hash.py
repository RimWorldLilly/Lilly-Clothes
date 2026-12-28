#!/usr/bin/env python3
"""Rename image files to their perceptual (similarity) hash.

Default target folder:
    D:\\dress

Usage:
    python rename_images_to_hash.py [folder] [--dry-run] [--yes]
                                     [--hash phash|dhash|ahash]

The hash is computed from the image *content* as seen, not from the file
bytes, so the same picture at a different size or compression level gets
the same (or a very close) name. Two names that differ in only a few hex
digits are visually similar images; the Hamming distance between the
hashes is the similarity measure.

Default is pHash (256-bit, 64 hex chars): grayscale -> 64x64 -> DCT ->
top-left 16x16 low frequencies compared against their median.
dHash (gradient) and aHash (average) are available via --hash.

Only files directly inside the folder are processed (subfolders are not
touched). The original extension is kept, lower-cased. Files whose name
is already their hash are skipped. If several images produce the same
hash, only one is kept (an already hash-named file first, otherwise the
largest file) and the duplicates are deleted. No log file is written.

Requires Pillow:  pip install Pillow
"""

from __future__ import annotations

import argparse
import math
import sys
import uuid
from pathlib import Path

DEFAULT_FOLDER = Path(r"D:\dress")
IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp",
    ".tif", ".tiff", ".avif", ".heic", ".heif",
}

try:
    from PIL import Image, ImageOps
except ImportError:
    print("Pillow가 필요합니다. 먼저 설치하세요:  pip install Pillow")
    sys.exit(1)


def load_gray(path: Path, size: tuple[int, int]) -> list[list[float]]:
    """Open image, flatten transparency on white, resize, return gray rows."""
    with Image.open(path) as image:
        image = ImageOps.exif_transpose(image)
        if getattr(image, "is_animated", False):
            image.seek(0)
        if image.mode in ("RGBA", "LA", "PA") or (
                image.mode == "P" and "transparency" in image.info):
            rgba = image.convert("RGBA")
            background = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
            image = Image.alpha_composite(background, rgba)
        gray = image.convert("L").resize(size, Image.LANCZOS)
        pixels = list(gray.getdata())
    width, height = size
    return [pixels[row * width:(row + 1) * width] for row in range(height)]


def bits_to_hex(bits: list[int]) -> str:
    value = 0
    for bit in bits:
        value = (value << 1) | bit
    return f"{value:0{len(bits) // 4}x}"


def phash(path: Path) -> str:
    """256-bit perceptual hash (DCT based)."""
    size = 64
    rows = load_gray(path, (size, size))

    # 2D DCT-II, only the top-left 16x16 low frequencies are needed.
    cos = [[math.cos((2 * x + 1) * u * math.pi / (2 * size))
            for x in range(size)] for u in range(16)]
    dct = []
    for v in range(16):
        for u in range(16):
            total = 0.0
            for y in range(size):
                row_sum = 0.0
                row = rows[y]
                cos_u = cos[u]
                for x in range(size):
                    row_sum += row[x] * cos_u[x]
                total += row_sum * cos[v][y]
            dct.append(total)

    # Median of the 255 coefficients excluding DC (overall brightness).
    coefficients = sorted(dct[1:])
    median = coefficients[len(coefficients) // 2]
    return bits_to_hex([1 if value > median else 0 for value in dct])


def dhash(path: Path) -> str:
    """256-bit difference hash (horizontal gradient)."""
    rows = load_gray(path, (17, 16))
    bits = [1 if rows[y][x] > rows[y][x + 1] else 0
            for y in range(16) for x in range(16)]
    return bits_to_hex(bits)


def ahash(path: Path) -> str:
    """256-bit average hash."""
    rows = load_gray(path, (16, 16))
    flat = [value for row in rows for value in row]
    average = sum(flat) / len(flat)
    return bits_to_hex([1 if value > average else 0 for value in flat])


HASH_FUNCTIONS = {"phash": phash, "dhash": dhash, "ahash": ahash}


def build_plan(folder: Path, hash_name: str) -> tuple[list[tuple[Path, Path]], list[Path], int, list[str]]:
    """Return (renames, duplicate_deletes, already_done_count, errors)."""
    hash_of = HASH_FUNCTIONS[hash_name]
    images = sorted(
        (p for p in folder.iterdir()
         if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS),
        key=lambda p: p.name.lower(),
    )

    hashed: list[tuple[Path, str]] = []
    errors: list[str] = []
    for path in images:
        try:
            hashed.append((path, hash_of(path)))
        except Exception as exc:  # unreadable / unsupported image
            errors.append(f"{path.name}: {exc}")

    # Group by hash: keep one per hash, delete the rest as duplicates.
    groups: dict[str, list[Path]] = {}
    for path, digest in hashed:
        groups.setdefault(digest, []).append(path)

    deletes: list[Path] = []
    keepers: list[tuple[Path, str]] = []
    for digest, paths in groups.items():
        def keeper_key(path: Path) -> tuple[int, int, str]:
            already = path.stem.lower() == digest and path.suffix == path.suffix.lower()
            try:
                size = path.stat().st_size
            except OSError:
                size = 0
            return (0 if already else 1, -size, path.name.lower())

        ordered = sorted(paths, key=keeper_key)
        keepers.append((ordered[0], digest))
        deletes.extend(ordered[1:])

    # Reserve names of everything that stays and is not being renamed
    # (non-images, folders, unreadable images) so we never overwrite them.
    keeper_names = {p.name.lower() for p, _ in keepers}
    taken: set[str] = set()
    for entry in folder.iterdir():
        if entry.name.lower() not in keeper_names:
            taken.add(entry.name.lower())
    # Duplicate files slated for deletion do not block the keeper's name.
    for path in deletes:
        taken.discard(path.name.lower())

    already_done = 0
    renames: list[tuple[Path, Path]] = []
    for path, digest in sorted(keepers, key=lambda item: item[0].name.lower()):
        ext = path.suffix.lower()
        if path.stem.lower() == digest and path.suffix == ext:
            already_done += 1
            taken.add(path.name.lower())
            continue
        candidate = f"{digest}{ext}"
        number = 2
        while candidate.lower() in taken:
            candidate = f"{digest}_{number}{ext}"
            number += 1
        taken.add(candidate.lower())
        renames.append((path, folder / candidate))

    deletes.sort(key=lambda p: p.name.lower())
    return renames, deletes, already_done, errors


def apply_renames(renames: list[tuple[Path, Path]]) -> list[str]:
    """Rename via temporary names so name swaps/chains cannot collide."""
    errors: list[str] = []
    staged: list[tuple[Path, Path, Path]] = []  # (original, temp, final)

    for source, dest in renames:
        temp = source.with_name(f".rename-tmp-{uuid.uuid4().hex}{source.suffix}")
        try:
            source.rename(temp)
            staged.append((source, temp, dest))
        except OSError as exc:
            errors.append(f"{source.name}: {exc}")

    for original, temp, dest in staged:
        try:
            temp.rename(dest)
        except OSError as exc:
            errors.append(f"{original.name} -> {dest.name}: {exc}")
            # Best effort: put the file back under its original name.
            try:
                temp.rename(original)
            except OSError:
                errors.append(f"  복구 실패, 임시 파일로 남아 있음: {temp.name}")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="이미지 파일명을 유사도 해시(pHash)로 바꿉니다.")
    parser.add_argument("folder", nargs="?", type=Path, default=DEFAULT_FOLDER,
                        help=f"대상 폴더 (기본값: {DEFAULT_FOLDER})")
    parser.add_argument("--dry-run", action="store_true",
                        help="바꾸지 않고 예정 목록만 보여줍니다")
    parser.add_argument("--yes", action="store_true",
                        help="확인 질문 없이 바로 실행합니다")
    parser.add_argument("--hash", choices=sorted(HASH_FUNCTIONS), default="phash",
                        help="해시 종류 (기본값: phash)")
    args = parser.parse_args(argv)

    folder: Path = args.folder
    if not folder.is_dir():
        print(f"폴더가 없습니다: {folder}")
        return 1

    renames, deletes, already_done, errors = build_plan(folder, args.hash)

    print(f"폴더: {folder}")
    print(f"해시: {args.hash} (유사도 해시, 16자리)")
    print(f"이미 해시명: {already_done}개")
    print(f"바꿀 파일: {len(renames)}개")
    print(f"중복 해시라 삭제할 파일: {len(deletes)}개")
    for message in errors:
        print(f"읽기 실패: {message}")

    if args.dry_run:
        for source, dest in renames:
            print(f"  {source.name} -> {dest.name}")
        for path in deletes:
            print(f"  삭제: {path.name}")
        print("dry-run이라 아무것도 바꾸지 않았습니다.")
        return 0

    if not renames and not deletes:
        print("바꿀 파일이 없습니다.")
        return 0

    if not args.yes:
        answer = input("이름을 유사도 해시로 바꾸고 중복 해시를 삭제할까요? YES 입력: ").strip()
        if answer != "YES":
            print("취소했습니다.")
            return 0

    delete_errors: list[str] = []
    deleted = 0
    for path in deletes:
        try:
            path.unlink()
            deleted += 1
        except OSError as exc:
            delete_errors.append(f"{path.name}: {exc}")

    rename_errors = apply_renames(renames)
    done = len(renames) - len(rename_errors)
    failures = delete_errors + rename_errors
    print(f"완료: {done}개 변경, 중복 {deleted}개 삭제, 실패 {len(failures)}개")
    for message in failures:
        print(f"실패: {message}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
