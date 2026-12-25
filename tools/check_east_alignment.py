#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Lilly-Clothes 측면(east) 정렬 검사.

기준 체형(docs/body-reference/Naked_Female_east.png)의 알파 마스크와
각 의상 east 텍스처의 알파 마스크를 128x128 좌표로 정규화해 겹쳐 본다.

지표
  - 덮임률(coverage)   : 체형 픽셀 중 옷이 덮은 비율. 낮으면 몸이 비치거나
                          옷이 작거나 어긋난 것.
  - 상체/하체 덮임률    : y<76(상체), y>=76(하체) 구간별 덮임률.
  - 초과율(excess)      : 옷 픽셀 중 체형 밖 비율. 덮임률이 높은데 초과율도
                          높으면 오버핏(치마·소매·케이프가 큰 디자인).
  - 중심 오프셋(dx,dy)  : 옷 마스크 중심 - 체형 마스크 중심 (128 좌표 px).
                          치마 자락 때문에 dx는 음수, dy는 양수가 보통이다.
  - 최적 이동(best shift): 옷을 dx -12..12, dy -4..4 범위에서 옮겼을 때
                          덮임률이 가장 좋아지는 이동량과 개선폭(gain).
                          gain이 크면 "작은 옷"이 아니라 "어긋난 옷"이다.
                          dy 범위를 좁게 잡은 이유: 옷 밑단이 체형보다 길어
                          위로 올릴수록 덮임률이 좋아지는 편향이 있기 때문.

의존성: Pillow가 있으면 사용하고, 없으면 표준 라이브러리 PNG 디코더로 읽는다
(비인터레이스, 8/16비트, 컬러타입 0/2/3/4/6).

사용법
  python check_east_alignment.py [--root <모드 루트>] [--out-md 보고서.md]
                                 [--out-csv 결과.csv] [--exceptions 예외목록.txt]

예외 목록: 스크립트 옆 east_alignment_exceptions.txt (기본값).
  한 줄에 항목 이름 하나, 뒤에 # 또는 | 로 사유를 적을 수 있다.
  예) RedWhiteChineseMaidDress # 2026-12-25 보정 완료
  목록에 있는 항목은 FAIL/WARN 판정에서 제외하고 보고서의
  "보정 완료/예외" 섹션에 원래 판정과 함께 표시한다.
기본값: 스크립트가 <모드 루트>/tools/ 안에 있다고 보고 루트를 자동 판정한다.
"""

import argparse
import csv
import statistics
import struct
import sys
import zlib
from pathlib import Path

CANVAS = 128
UPPER_SPLIT_Y = 76  # 상체/하체 경계 (128 좌표)
ALPHA_THRESHOLD = 10

# 판정 기준 (2026-12-25 전수 153종 분포로 보정)
#   덮임률 중앙값 약 92%, 상체 덮임률 중앙값 약 85%였다.
#   체형 상체의 가슴·등 돌출부를 측면 옷이 전부 덮지 않는 경우가 많아
#   절대 95% 같은 기준은 절반 이상을 탈락시키므로 아래처럼 잡았다.
FAIL_COVERAGE = 80.0
WARN_COVERAGE = 88.0
FAIL_UPPER = 65.0
WARN_UPPER = 78.0
FAIL_GAIN = 10.0
WARN_GAIN = 6.0
OVERFIT_EXCESS = 42.0
OVERFIT_MIN_COVERAGE = 90.0


# ---------------------------------------------------------------- PNG 읽기

def _alpha_via_pillow(path):
    from PIL import Image

    with Image.open(path) as im:
        size = im.size
        rgba = im.convert("RGBA")
        alpha = rgba.getchannel("A")
        return size, list(alpha.getdata())


def _alpha_via_stdlib(path):
    data = Path(path).read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("PNG가 아님: %s" % path)
    pos = 8
    width = height = bit_depth = color_type = interlace = None
    palette = []
    trns = b""
    idat = bytearray()
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            width, height, bit_depth, color_type, _comp, _filt, interlace = \
                struct.unpack(">IIBBBBB", chunk)
        elif ctype == b"PLTE":
            palette = [tuple(chunk[i:i + 3]) for i in range(0, len(chunk), 3)]
        elif ctype == b"tRNS":
            trns = chunk
        elif ctype == b"IDAT":
            idat += chunk
        elif ctype == b"IEND":
            break
    if interlace:
        raise ValueError("인터레이스 PNG는 Pillow 필요: %s" % path)
    if bit_depth not in (8, 16):
        raise ValueError("지원하지 않는 비트 깊이 %s: %s" % (bit_depth, path))
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color_type]
    bpp = channels * (bit_depth // 8)          # 픽셀당 바이트
    stride = width * bpp
    raw = zlib.decompress(bytes(idat))
    rows = []
    prev = bytearray(stride)
    p = 0
    for _y in range(height):
        ftype = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if ftype == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pred = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pred) & 0xFF
        elif ftype != 0:
            raise ValueError("알 수 없는 PNG 필터 %s" % ftype)
        rows.append(line)
        prev = line

    step = bit_depth // 8
    alpha = []
    for line in rows:
        for x in range(width):
            base = x * bpp
            if color_type == 6:        # RGBA
                alpha.append(line[base + 3 * step])
            elif color_type == 4:      # LA
                alpha.append(line[base + 1 * step])
            elif color_type == 3:      # 팔레트 + tRNS
                idx = line[base]
                alpha.append(trns[idx] if idx < len(trns) else 255)
            else:                      # 알파 없음
                alpha.append(255)
    return (width, height), alpha


def load_mask_128(path, threshold=ALPHA_THRESHOLD):
    """PNG 알파를 128x128 마스크(행별 128비트 정수 리스트)로 정규화."""
    try:
        (w, h), alpha = _alpha_via_pillow(path)
    except ImportError:
        (w, h), alpha = _alpha_via_stdlib(path)
    rows = []
    for y in range(CANVAS):
        sy = min(h - 1, int((y + 0.5) * h / CANVAS))
        bits = 0
        base = sy * w
        for x in range(CANVAS):
            sx = min(w - 1, int((x + 0.5) * w / CANVAS))
            if alpha[base + sx] > threshold:
                bits |= 1 << x
        rows.append(bits)
    return (w, h), rows


# ---------------------------------------------------------------- 마스크 연산

def popcount(n):
    return bin(n).count("1")


def mask_area(rows):
    return sum(popcount(r) for r in rows)


def mask_overlap(a_rows, b_rows):
    return sum(popcount(a & b) for a, b in zip(a_rows, b_rows))


def mask_centroid(rows):
    area = 0
    sx = 0.0
    sy = 0.0
    for y, bits in enumerate(rows):
        cnt = popcount(bits)
        if not cnt:
            continue
        area += cnt
        sy += y * cnt
        b = bits
        while b:
            lsb = b & -b
            sx += lsb.bit_length() - 1
            b ^= lsb
    if not area:
        return 0.0, 0.0, 0
    return sx / area, sy / area, area


def mask_bbox(rows):
    xs = []
    ys = []
    for y, bits in enumerate(rows):
        if bits:
            ys.append(y)
            xs.append((bits & -bits).bit_length() - 1)
            xs.append(bits.bit_length() - 1)
    if not ys:
        return (0, 0, 0, 0)
    return (min(xs), min(ys), max(xs), max(ys))


def region_rows(rows, y0, y1):
    return [rows[y] if y0 <= y < y1 else 0 for y in range(CANVAS)]


def best_shift(cloth_rows, body_rows, body_area):
    """옷을 옮겨 덮임률이 가장 좋아지는 (덮임률, dx, dy) 탐색."""
    full = (1 << CANVAS) - 1
    best = (-1.0, 0, 0)
    for dy in range(-4, 5):
        for dx in range(-12, 13):
            overlap = 0
            for y in range(CANVAS):
                sy = y - dy
                if sy < 0 or sy >= CANVAS:
                    continue
                bits = cloth_rows[sy]
                if dx > 0:
                    bits = (bits << dx) & full
                elif dx < 0:
                    bits >>= -dx
                overlap += popcount(bits & body_rows[y])
            cov = overlap / body_area * 100.0
            if cov > best[0]:
                best = (cov, dx, dy)
    return best


# ---------------------------------------------------------------- 예외 목록

def load_exceptions(path):
    """예외 목록 파일 읽기. {이름: 사유} 반환. 파일이 없으면 빈 dict."""
    exceptions = {}
    if not path or not Path(path).is_file():
        return exceptions
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        note = ""
        for sep in ("#", "|"):
            if sep in line:
                line, note = line.split(sep, 1)
                note = note.strip()
                break
        name = line.strip()
        if name:
            exceptions[name] = note
    return exceptions


# ---------------------------------------------------------------- 검사

def inspect(cloth_path, body_rows, body_area, body_cx, body_cy,
            upper_rows, upper_area, lower_rows, lower_area, exceptions=None):
    size, rows = load_mask_128(cloth_path)
    area = mask_area(rows)
    overlap = mask_overlap(rows, body_rows)
    coverage = overlap / body_area * 100.0 if body_area else 0.0
    upper_cov = mask_overlap(rows, upper_rows) / upper_area * 100.0
    lower_cov = mask_overlap(rows, lower_rows) / lower_area * 100.0
    excess = (area - overlap) / area * 100.0 if area else 0.0
    cx, cy, _ = mask_centroid(rows)
    best_cov, best_dx, best_dy = best_shift(rows, body_rows, body_area)
    gain = best_cov - coverage

    reasons = []
    level = "OK"
    if coverage < FAIL_COVERAGE:
        reasons.append("덮임률 %.1f%%" % coverage)
        level = "FAIL"
    elif coverage < WARN_COVERAGE:
        reasons.append("덮임률 %.1f%%" % coverage)
        level = "WARN"
    if upper_cov < FAIL_UPPER:
        reasons.append("상체 덮임률 %.1f%%" % upper_cov)
        level = "FAIL"
    elif upper_cov < WARN_UPPER:
        reasons.append("상체 덮임률 %.1f%%" % upper_cov)
        if level == "OK":
            level = "WARN"
    if gain >= FAIL_GAIN:
        reasons.append("이동하면 +%.1f%%p (dx%+d,dy%+d)" % (gain, best_dx, best_dy))
        level = "FAIL"
    elif gain >= WARN_GAIN:
        reasons.append("이동하면 +%.1f%%p (dx%+d,dy%+d)" % (gain, best_dx, best_dy))
        if level == "OK":
            level = "WARN"
    overfit = excess >= OVERFIT_EXCESS and coverage >= OVERFIT_MIN_COVERAGE
    if overfit:
        reasons.append("오버핏(초과율 %.1f%%)" % excess)

    name = cloth_path.name.replace("_Female_east.png", "")
    exception_note = (exceptions or {}).get(name)
    original_level = level
    if exception_note is not None:
        level = "EXCEPTION"
        reasons.append("보정 완료/예외" + (": " + exception_note if exception_note else ""))

    return {
        "name": name,
        "path": str(cloth_path),
        "width": size[0],
        "height": size[1],
        "area": area,
        "coverage": round(coverage, 2),
        "upper_coverage": round(upper_cov, 2),
        "lower_coverage": round(lower_cov, 2),
        "excess": round(excess, 2),
        "dx": round(cx - body_cx, 2),
        "dy": round(cy - body_cy, 2),
        "bbox": mask_bbox(rows),
        "best_coverage": round(best_cov, 2),
        "best_dx": best_dx,
        "best_dy": best_dy,
        "gain": round(gain, 2),
        "level": level,
        "original_level": original_level,
        "exception": exception_note is not None,
        "exception_note": exception_note or "",
        "overfit": overfit,
        "reasons": "; ".join(reasons),
    }


def percentile(values, q):
    if not values:
        return 0.0
    s = sorted(values)
    idx = min(len(s) - 1, max(0, int(round(q * (len(s) - 1)))))
    return s[idx]


def fmt_row(r):
    return ("| %s | %s | %.1f | %.1f | %.1f | %.1f | %+.1f | %+.1f | "
            "%.1f (%+d,%+d) | %s |" % (
                r["name"], r["level"], r["coverage"], r["upper_coverage"],
                r["lower_coverage"], r["excess"], r["dx"], r["dy"],
                r["best_coverage"], r["best_dx"], r["best_dy"],
                r["reasons"] or "-"))


TABLE_HEAD = ("| 이름 | 판정 | 덮임률% | 상체% | 하체% | 초과율% | dx | dy | "
              "최적 이동 후 덮임률% (dx,dy) | 사유 |\n"
              "|---|---|---:|---:|---:|---:|---:|---:|---|---|\n")


def write_report(results, out_md, body_path):
    fails = [r for r in results if r["level"] == "FAIL"]
    warns = [r for r in results if r["level"] == "WARN"]
    oks = [r for r in results if r["level"] == "OK"]
    exceptions = [r for r in results if r["level"] == "EXCEPTION"]
    active = [r for r in results if r["level"] != "EXCEPTION"]
    overfits = sorted((r for r in active if r["overfit"]),
                      key=lambda r: -r["excess"])
    lines = []
    lines.append("# 측면(east) 정렬 검사 보고서")
    lines.append("")
    lines.append("- 기준 체형: `%s`" % body_path)
    lines.append("- 검사 대상: 의상 east 텍스처 %d종 (128 좌표 정규화)" % len(results))
    lines.append("- 판정: FAIL %d / WARN %d / OK %d / 오버핏 %d / 보정 완료·예외 %d"
                 % (len(fails), len(warns), len(oks), len(overfits),
                    len(exceptions)))
    lines.append("")
    lines.append("## 지표 분포")
    lines.append("")
    lines.append("| 지표 | 최소 | 5% | 중앙값 | 95% | 최대 |")
    lines.append("|---|---:|---:|---:|---:|---:|")
    for key, label in [("coverage", "덮임률%"), ("upper_coverage", "상체 덮임률%"),
                       ("lower_coverage", "하체 덮임률%"), ("excess", "초과율%"),
                       ("dx", "중심 dx"), ("dy", "중심 dy"), ("gain", "이동 개선폭%p")]:
        vals = [r[key] for r in results]
        lines.append("| %s | %.1f | %.1f | %.1f | %.1f | %.1f |" % (
            label, min(vals), percentile(vals, 0.05), statistics.median(vals),
            percentile(vals, 0.95), max(vals)))
    lines.append("")
    lines.append("## 판정 기준 제안")
    lines.append("")
    lines.append("- FAIL: 덮임률 < %.0f%% 또는 상체 덮임률 < %.0f%% 또는 "
                 "이동 개선폭 >= %.0f%%p (어긋남)"
                 % (FAIL_COVERAGE, FAIL_UPPER, FAIL_GAIN))
    lines.append("- WARN: 덮임률 < %.0f%% 또는 상체 덮임률 < %.0f%% 또는 "
                 "이동 개선폭 >= %.0f%%p"
                 % (WARN_COVERAGE, WARN_UPPER, WARN_GAIN))
    lines.append("- 오버핏: 초과율 >= %.0f%% 이고 덮임률 >= %.0f%% "
                 "(잘못이 아니라 큰 디자인으로 별도 분류)"
                 % (OVERFIT_EXCESS, OVERFIT_MIN_COVERAGE))
    lines.append("- 이동 개선폭이 큰데 최적 덮임률도 낮으면 어긋남+작음, "
                 "최적 덮임률이 높으면 위치만 어긋난 것이다.")
    lines.append("")
    lines.append("## 덮임률 낮은 순 (상위 30)")
    lines.append("")
    lines.append(TABLE_HEAD.rstrip("\n"))
    for r in sorted(active, key=lambda r: r["coverage"])[:30]:
        lines.append(fmt_row(r))
    lines.append("")
    lines.append("## 이동 개선폭 큰 순 (어긋남 의심, 상위 30)")
    lines.append("")
    lines.append(TABLE_HEAD.rstrip("\n"))
    for r in sorted(active, key=lambda r: -r["gain"])[:30]:
        lines.append(fmt_row(r))
    lines.append("")
    lines.append("## 오버핏 (초과율 높은 순)")
    lines.append("")
    lines.append(TABLE_HEAD.rstrip("\n"))
    for r in overfits:
        lines.append(fmt_row(r))
    lines.append("")
    lines.append("## 보정 완료/예외")
    lines.append("")
    lines.append("예외 목록(east_alignment_exceptions.txt)에 등록돼 "
                 "FAIL/WARN 판정에서 제외된 항목이다. 판정 열은 원래 판정이다.")
    lines.append("")
    if exceptions:
        lines.append(TABLE_HEAD.rstrip("\n"))
        for r in sorted(exceptions, key=lambda r: r["name"]):
            shown = dict(r, level=r["original_level"])
            lines.append(fmt_row(shown))
    else:
        lines.append("(없음)")
    lines.append("")
    lines.append("## 전체 목록 (덮임률 낮은 순)")
    lines.append("")
    lines.append(TABLE_HEAD.rstrip("\n"))
    for r in sorted(results, key=lambda r: r["coverage"]):
        lines.append(fmt_row(r))
    lines.append("")
    Path(out_md).write_text("\n".join(lines), encoding="utf-8")


def main(argv=None):
    script_dir = Path(__file__).resolve().parent
    default_root = script_dir.parent if script_dir.name == "tools" else script_dir
    ap = argparse.ArgumentParser(description="Lilly-Clothes east 정렬 검사")
    ap.add_argument("--root", default=str(default_root), help="모드 루트 폴더")
    ap.add_argument("--body", default=None, help="기준 체형 east PNG 경로")
    ap.add_argument("--apparel-dir", default=None, help="의상 텍스처 폴더")
    ap.add_argument("--out-md", default=None, help="보고서 .md 경로")
    ap.add_argument("--out-csv", default=None, help="결과 .csv 경로")
    ap.add_argument("--exceptions", default=None,
                    help="예외 목록 .txt 경로 (기본: 스크립트 옆 east_alignment_exceptions.txt)")
    args = ap.parse_args(argv)

    root = Path(args.root)
    body_path = Path(args.body) if args.body else \
        root / "docs" / "body-reference" / "Naked_Female_east.png"
    apparel_dir = Path(args.apparel_dir) if args.apparel_dir else \
        root / "Textures" / "Apparel"
    out_md = Path(args.out_md) if args.out_md else \
        script_dir / "east_alignment_report.md"
    out_csv = Path(args.out_csv) if args.out_csv else \
        script_dir / "east_alignment_results.csv"
    exceptions_path = Path(args.exceptions) if args.exceptions else \
        script_dir / "east_alignment_exceptions.txt"
    exceptions = load_exceptions(exceptions_path)

    if not body_path.is_file():
        print("기준 체형 파일이 없습니다: %s" % body_path)
        return 1
    if not apparel_dir.is_dir():
        print("의상 텍스처 폴더가 없습니다: %s" % apparel_dir)
        return 1

    _size, body_rows = load_mask_128(body_path)
    body_area = mask_area(body_rows)
    body_cx, body_cy, _ = mask_centroid(body_rows)
    upper_rows = region_rows(body_rows, 0, UPPER_SPLIT_Y)
    lower_rows = region_rows(body_rows, UPPER_SPLIT_Y, CANVAS)
    upper_area = mask_area(upper_rows)
    lower_area = mask_area(lower_rows)

    targets = sorted(apparel_dir.rglob("*_Female_east.png"))
    results = []
    errors = []
    for path in targets:
        try:
            results.append(inspect(path, body_rows, body_area, body_cx, body_cy,
                                   upper_rows, upper_area, lower_rows, lower_area, exceptions))
        except Exception as exc:  # 개별 파일 오류는 건너뛰고 보고
            errors.append("%s: %s" % (path, exc))

    if not results:
        print("검사할 east 텍스처가 없습니다.")
        return 1

    write_report(results, out_md, body_path)
    with open(out_csv, "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=[
            "name", "level", "original_level", "exception", "exception_note", "overfit", "width", "height", "area", "coverage",
            "upper_coverage", "lower_coverage", "excess", "dx", "dy",
            "best_coverage", "best_dx", "best_dy", "gain", "reasons", "path"])
        writer.writeheader()
        for r in sorted(results, key=lambda r: r["coverage"]):
            writer.writerow({k: r[k] for k in writer.fieldnames})

    fails = [r for r in results if r["level"] == "FAIL"]
    warns = [r for r in results if r["level"] == "WARN"]
    exc = [r for r in results if r["level"] == "EXCEPTION"]
    overfits = [r for r in results if r["overfit"] and r["level"] != "EXCEPTION"]
    print("검사 %d종: FAIL %d / WARN %d / OK %d / 오버핏 %d / 보정 완료·예외 %d"
          % (len(results), len(fails), len(warns),
             len(results) - len(fails) - len(warns) - len(exc),
             len(overfits), len(exc)))
    for r in exc:
        print("  예외: %s (원래 %s, 덮임 %.1f%%) %s"
              % (r["name"], r["original_level"], r["coverage"],
                 r["exception_note"]))
    print("덮임률 중앙값 %.1f%%, 상체 중앙값 %.1f%%"
          % (statistics.median([r["coverage"] for r in results]),
             statistics.median([r["upper_coverage"] for r in results])))
    print("")
    print("덮임률 낮은 순 상위 10:")
    for r in sorted((r for r in results if r["level"] != "EXCEPTION"),
                    key=lambda r: r["coverage"])[:10]:
        print("  %-40s 덮임 %.1f%% 상체 %.1f%% 초과 %.1f%% dx %+.1f "
              "이동후 %.1f%% (%+d,%+d) %s"
              % (r["name"], r["coverage"], r["upper_coverage"], r["excess"],
                 r["dx"], r["best_coverage"], r["best_dx"], r["best_dy"],
                 r["level"]))
    print("")
    print("보고서: %s" % out_md)
    print("CSV: %s" % out_csv)
    for err in errors:
        print("오류: %s" % err)
    return 0


if __name__ == "__main__":
    sys.exit(main())
