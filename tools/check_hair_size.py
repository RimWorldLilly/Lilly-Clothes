#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Lilly-Clothes 헤어 사이즈/위치 검사.

기준 머리(docs/body-reference/Thin_Average_Normal_<방향>.png, 없으면
Female_Average_Normal_<방향>.png)의 알파 마스크와 각 헤어
south/north/east 텍스처의 알파 마스크를 128x128 논리 좌표로 정규화해
겹쳐 본다. 기준 머리는 bbox x41..86, y39..88 (폭 46px, 중심 x63.5)이다.

현재 제작 표준 (2026-12-26 사용자 최종 승인 상태, AI_WORK_GUIDE.md 14절)
  - 방향 파일은 표시 크기의 2배 해상도: 기본 256x256, 긴 헤어 256x320.
    128 캔버스는 옛 표준이라 FAIL. Def에 drawSize/스케일 modExtensions를
    넣지 않는다 (스케일 없이 표시 크기가 맞음을 게임에서 확인).
  - 색은 흰색(255) 메인, 명암은 5% 회색(242) 정도만. 회색 3톤 같은
    강한 명암(중간 회색 면)은 FAIL. 머리색은 게임에서 틴트하므로
    유채색 픽셀도 FAIL/WARN이다.
  - 외곽선은 256 파일 기준 약 3px(옛 약 6px의 절반, 바깥 윤곽만 줄인
    상태). 행 양끝에서 잰 어두운 런 중앙값으로 두께를 본다.
  - 계단 현상 금지: 알파 가장자리가 안티앨리어싱으로 부드러워야 한다.
    중간 알파가 거의 없으면(이진 알파) 계단으로 보고 FAIL, 너무 많으면
    뭉개짐/흐려짐으로 WARN/FAIL이다.
  - 256->128 정규화는 2x2 블록 중 하나라도 보이면(알파>10) 덮인 것으로
    센다. 게임에서 축소 표시될 때 반투명 가장자리도 머리 외곽선을
    가리므로, 단일 픽셀 샘플링보다 실제 표시와 가깝다. (단일 샘플링은
    RoseBunHalfUpLongHair south 외곽선 노출을 7점으로 과대 측정했다.)
  - 그림체(캔버스/색/외곽선/알파) 판정은 예외 목록으로 면제되지 않는다.
    예외는 사용자 정상 판정에 대한 크기/위치 판정만 면제한다.

지표 (방향별)
  - 돔 상단 top_y   : 머리 중앙 구간(x52..75) 안에서 헤어 폭이 12px
                      (중앙 구간의 절반) 이상 되는 첫 행 y. 꽁지/번/리본
                      같은 좁은 돌출부는 폭이 모자라 제외되고, 돔 본체가
                      넓어지는 행부터 잰다. 목표 31..37 (머리 상단 39보다
                      1..8px 위). 2026-12-26 현재 41종 실측 상단은
                      27..37이라 목표를 31..37, WARN 27..38로 다시 잡았다.
                      반묶음/번은 돔과 이어져 상단이 27까지 올라가는 게
                      현재 정상 형태다.
  - 돔 폭 dome_w    : y=48 행에서 중앙(x64)을 포함하는 헤어 구간의 폭.
                      머리 폭(y48에서 40px) 대비 비율 dome_ratio로 본다.
                      하한 1.02 (east 1.05), 상한 없음. 작으면 얼굴 옆에 안 붙고, 크면
                      머리가 커 보인다. 트윈테일처럼 옆으로 벌어진 꼬리는
                      중앙 구간과 떨어져 있어 폭에 안 들어간다.
  - 옆 붙음 side_gap: south y=60,68 행에서 머리 양옆(x41, x86) 바깥
                      가장 가까운 헤어까지의 간격. 0..4px가 붙은 상태.
                      옆머리가 없는 스타일(포니테일 정면 등)은 WARN만.
  - 뒷머리 덮임률   : north에서 기준 머리 픽셀 중 헤어가 덮은 비율.
    north_cov         뒷머리는 머리 뒤를 다 가려야 한다. 목표 85% 이상.
  - east 덮임률/위치: east에서 기준 머리 덮임률과 헤어 중심 dx(머리 중심
    east_cov, dx      대비). 얼굴 앞쪽이 비는 디자인이라 north보다 낮게 잡는다.
  - 얼굴 가림 face_cov: south 얼굴 중앙(x56..71, y68..84)을 헤어가 덮은
                      비율. 높으면 얼굴이 묻힌 것.
  - 외곽선 노출 outline_exposed:
                      머리 상단 구간(y39..58)에서 기준 머리 경계 픽셀 중
                      헤어가 덮지 못한 점 수. south/north는 좌우 경계,
                      east는 이미지 좌측(뒤통수) 경계만 센다. east 우측은
                      얼굴 앞 헤어라인이라 제외한다. 4점 이상이면 머리
                      외곽선이 선으로 보일 정도라 FAIL, 1..3점은 WARN.
                      (2026-12-25 기준 예시: BowTwoTone/Gradient/Loop/
                      LowPonytail/Ribbon은 노출이 크고, ShortBob/BraidBob는 0)

크기 분류 (작은 것만 추리기)
  FAIL/WARN에는 넓음/상단/덮임률 같은 "작음"과 무관한 사유가 섞인다.
  방향별 돔 폭 비율과 외곽선 노출만으로 크기를 따로 분류한다.
  - 강한 작음 증거: 외곽선 노출 4점 이상, 또는 돔 비율이 FAIL 기준
    미만(south/north 1.02, east 0.92)
  - 약한 작음 증거: 돔 비율 1.05 미만, 또는 south 옆 간격 3px 이상.
    외곽선 노출 1..3점은 정상 판정(StraightLongHair/GradientHimeLongHair
    3점)에도 있어 약한 증거에서 뺐다. 돔 1.05..1.09도 정상 판정에
    겹쳐(StraightLongHair north 1.05) 의심으로 잡지 않는다. 반면
    LoopTwinTailHair는 돔이 넓게 잡혀도 옆 간격 4px로 작게 보여
    옆 간격을 약한 증거에 넣었다. (2026-12-25 사용자 판정 반영)
  - 전체 작음: 전 방향 돔 비율 1.05 미만, 또는 전 방향 외곽선 노출
    4점 이상, 또는 south/north 노출 4점 이상 + east 돔 1.05 미만.
    전 방향 확대 대상이다.
  - 방향별 덜 그려짐: 강한 증거가 있는 방향이 있으나 전체 작음은
    아닌 경우. 정상 방향이 섞여 있어 해당 방향만 키우면 된다.
  - 작음 의심: 강한 증거는 없고 약한 증거만 있는 경우.
  - 정상 크기: 그 외. 넓음/상단/덮임률 WARN은 여기에 들어간다.
  (2026-12-25 검증: 작음 판정 FAIL 9종 중 BowTwoTone/LoopTwinTail/
  Ribbon은 전체 작음, Gradient/LongCurl/LongWave/LowPonytail/Ombre/
  TwinBraid는 방향별 덜 그려짐으로 갈렸다. 정상 판정 9종은 강한
  증거가 없어 전체 작음/방향별 덜 그려짐에 들어가지 않는다.)

자동 스케일 제안
  돔 폭 비율과 상단 y로 균일 스케일 배율과 y 이동량을 제안한다.
  앵커는 머리 중심 (64, 62). 예) "0.95배 + dy+3"은 머리 중심 기준으로
  0.95배 축소하고 3px 내리라는 뜻. 제안일 뿐 텍스처는 건드리지 않는다.

의존성: Pillow가 있으면 사용하고, 없으면 표준 라이브러리 PNG 디코더로 읽는다
(비인터레이스, 8/16비트, 컬러타입 0/2/3/4/6). check_east_alignment.py와 동일.

사용법
  python check_hair_size.py [--root <모드 루트>] [--out-md 보고서.md]
                            [--out-csv 결과.csv] [--exceptions 예외목록.txt]
                            [--small-only]
  --small-only: 콘솔에 작은 것(전체 작음/방향별 덜 그려짐/작음 의심,
  예외 제외)만 출력한다. 보고서/CSV는 분류 열 포함 전체를 쓴다.

예외 목록: 스크립트 옆 hair_size_exceptions.txt (기본값, 없으면 무시).
  한 줄에 항목 이름 하나, 뒤에 # 또는 | 로 사유. 목록 항목은 FAIL/WARN
  판정에서 제외하고 보고서 "예외" 섹션에 원래 판정과 함께 표시한다.
  (번/리본이 중앙에 있어 상단이 높게 잡히는 스타일 등)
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
ALPHA_THRESHOLD = 10
DIRECTIONS = ("south", "north", "east")

# 기준 머리 실측 (Thin_Average_Normal, 128 좌표)
HEAD_X0, HEAD_X1 = 41, 86
HEAD_TOP, HEAD_BOTTOM = 39, 88
HEAD_CX = (HEAD_X0 + HEAD_X1) / 2.0
DOME_X0, DOME_X1 = 52, 75     # 돔 상단을 재는 중앙 구간
DOME_TOP_MIN_WIDTH = 12       # 돔 상단으로 인정하는 중앙 구간 최소 폭(px).
                              # 이보다 좁은 행은 꽁지/번/리본 돌출부로 보고 제외
DOME_ROW_Y = 48               # 돔 폭을 재는 행
ANCHOR = (64, 62)             # 스케일 제안 앵커 (머리 중심 부근)

# 판정 기준 (2026-12-26 현재 헤어 41종 실측으로 재보정)
# 현재 표준(256 캔버스, 흰색 메인, 외곽선 절반 두께)으로 다시 만든
# 41종 실측: 상단 27..37, 돔 비율 S 0.95..1.80 N 1.02..1.80 E 1.05..1.55,
# 외곽선 노출은 StraightLongHair(예외)/TwinCurlLongHair east 외 1점 이하,
# 뒷머리 덮임 78.8..100, east 덮임 65.3..98.7, 돔 중심 S/N 최대 69.5,
# east 최대 71.5. 원칙: 현재 승인 상태는 OK/WARN 안에 두고, 옛 실패
# (작음 판정 9종, 회색 3톤, 128 캔버스, 외곽선 6px)는 계속 걸러낸다.
# 작음은 외곽선 노출>=4가 핵심 지표다.
TOP_OK = (31, 37)
TOP_WARN = (27, 38)           # 이 밖이면 FAIL (신뢰 불가 상단은 제외)
RATIO_OK = (1.02, 99.0)       # 상한 없음: 트윈테일/컬은 넓은 게 정상
RATIO_WARN = (0.98, 99.0)
EAST_RATIO_OK = (1.05, 99.0)
EAST_RATIO_WARN = (0.95, 99.0)
OUTLINE_Y0, OUTLINE_Y1 = 39, 58
OUTLINE_FAIL = 4              # 정상 최대 3, 작음 판정 최소 4
OUTLINE_WARN = 4              # 1..3점은 정상에도 있어 WARN 아님
SIDE_GAP_WARN = 6
NORTH_COV_WARN = 75.0         # 현재 최소 78.8 (HighTwinTailLongHair)
NORTH_COV_FAIL = 60.0
EAST_COV_WARN = 65.0          # 현재 최소 65.3 (LowTwinTailHair, 얼굴 쪽 개방)
EAST_COV_FAIL = 50.0
FACE_COV_WARN = 30.0          # 정상 최대 21.0
EAST_DX_WARN = 999.0          # 꼬리 질량 의존이라 판정 제외 (수치만 표시)
DOME_CENTER_OK = (60.0, 70.0)       # S/N 돔 중심 (현재 최대 69.5 SidePonytail)
EAST_DOME_CENTER_OK = (55.0, 72.0)  # east는 현재 최대 71.5 (TwinCurlLongHair)
TOP_JUMP_MIN = 8              # 상단 폭 증가가 이 미만이면 돌출부로 보고 제외

# 크기 분류 기준 (작은 것만 추리기)
SMALL_DOME_RATIO = 1.02       # 정상 최소(north 1.02)와 같아 의심 제외
SMALL_SIDE_GAP = 3
SMALL_STRONG_RATIO = {"south": 1.02, "north": 1.02, "east": 0.95}
SIZE_CLASSES = ("전체 작음", "방향별 덜 그려짐", "작음 의심", "정상 크기")

# 그림체 기준 (2026-12-26 현재 41종 123파일 실측)
# 캔버스 256x256 90개 / 256x320 33개. 불투명 픽셀 중 흰색(>=250)
# 31.9..90.4%, 중간 회색(100..234) 0..3.6%, 어두움(<100) 9.6..52.4%,
# 유채색(채널 차>12) 0%. 중간 알파 비율 4.4..13.7%. 행 양끝 어두운
# 런 중앙값(외곽선 두께 대용) 파일별 4..12 (중앙 7). 옛 회색 3톤은
# 흰색 0..5.2%/중간 회색 58.7% 이상, 외곽선 절반 전은 런 중앙값
# 파일별 7..18/어두움 최대 61.8%, 128 1px 외곽선은 런 중앙값 1이라
# 아래 기준으로 갈린다.
EXPECTED_CANVAS = {(256, 256), (256, 320)}
WHITE_WARN = 0.30             # 흰색 비율 이 미만 WARN
WHITE_FAIL = 0.20
MIDGRAY_WARN = 0.05           # 중간 회색 비율 이 초과 WARN (강한 명암)
MIDGRAY_FAIL = 0.10
DARK_WARN_HIGH = 0.55         # 어두움 비율 이 초과 WARN (외곽선/내부선 과다)
DARK_FAIL_HIGH = 0.70
DARK_WARN_LOW = 0.04          # 이 미만 WARN (외곽선 없음/너무 얇음)
COLORED_WARN = 0.01           # 유채색 비율 이 초과 WARN
COLORED_FAIL = 0.05
ALPHA_MID_FAIL_LOW = 0.005    # 중간 알파 이 미만 FAIL (이진 알파=계단)
ALPHA_MID_WARN_LOW = 0.02
ALPHA_MID_WARN_HIGH = 0.20    # 이 초과 WARN (뭉개짐)
ALPHA_MID_FAIL_HIGH = 0.35
OUTLINE_RUN_FAIL_LOW = 2.0    # 외곽선 런 중앙값 이 미만 FAIL
OUTLINE_RUN_WARN_LOW = 3.0
OUTLINE_RUN_WARN_HIGH = 10.0  # 이 초과 WARN (절반 전 두께, 현재 최대 12는 TwinCurlBob 1종뿐이라 10 초과부터 의심)
OUTLINE_RUN_FAIL_HIGH = 14.0
BOTTOM_TOUCH_WARN = 40        # 256x256에서 하단 접촉 이 초과 WARN (320 권장)


# ---------------------------------------------------------------- PNG 읽기
# check_east_alignment.py의 디코더와 동일 (단독 실행을 위해 복사).

def _rgba_via_pillow(path):
    from PIL import Image

    with Image.open(path) as im:
        rgba = im.convert("RGBA")
        return rgba.size, list(rgba.getdata())


def _rgba_via_stdlib(path):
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
    bpp = channels * (bit_depth // 8)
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
    pixels = []
    for line in rows:
        for x in range(width):
            base = x * bpp
            if color_type == 6:
                pixels.append((line[base], line[base + step],
                               line[base + 2 * step],
                               line[base + 3 * step]))
            elif color_type == 4:
                v = line[base]
                pixels.append((v, v, v, line[base + step]))
            elif color_type == 3:
                idx = line[base]
                r, g, b = palette[idx] if idx < len(palette) else (0, 0, 0)
                a = trns[idx] if idx < len(trns) else 255
                pixels.append((r, g, b, a))
            elif color_type == 2:
                pixels.append((line[base], line[base + step],
                               line[base + 2 * step], 255))
            else:
                v = line[base]
                pixels.append((v, v, v, 255))
    return (width, height), pixels


def load_rgba(path):
    """PNG를 ((w, h), RGBA 픽셀 리스트)로 읽는다."""
    try:
        return _rgba_via_pillow(path)
    except ImportError:
        return _rgba_via_stdlib(path)


def png_size(path):
    """PNG IHDR에서 크기만 읽는다 (프리뷰 크기 확인용)."""
    with open(path, "rb") as fh:
        head = fh.read(24)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("PNG가 아님: %s" % path)
    return struct.unpack(">II", head[16:24])


def mask_from_rgba(size, pixels, threshold=ALPHA_THRESHOLD):
    """RGBA를 128x128 마스크(행별 128비트 정수 리스트)로 정규화.

    256 캔버스는 2x2 블록 중 하나라도 보이면 덮인 것으로 센다(블록
    최대 알파). 세로로 늘린 캔버스(256x320)는 머리 돔 좌표가 위쪽
    256행에 그대로이므로 세로를 압축하지 않고 위쪽만 같은 좌표로
    읽는다. 320행 아래쪽 긴 머리카락은 마스크에서 빠지지만 그림체
    통계에는 포함된다.
    """
    w, h = size
    src_h = w if h > w else h
    rows = [0] * CANVAS
    for y in range(min(h, src_h)):
        ly = y * CANVAS // src_h
        base = y * w
        bits = rows[ly]
        for x in range(w):
            if pixels[base + x][3] > threshold:
                bits |= 1 << (x * CANVAS // w)
        rows[ly] = bits
    return rows


def load_mask_128(path, threshold=ALPHA_THRESHOLD):
    size, pixels = load_rgba(path)
    return size, mask_from_rgba(size, pixels, threshold)


def style_stats(size, pixels):
    """그림체 통계: 색 비율, 중간 알파, 외곽선 런 중앙값, 경계 접촉."""
    w, h = size
    opaque = visible = mid_alpha = 0
    white = midgray = dark = colored = 0
    for r, g, b, a in pixels:
        if a > ALPHA_THRESHOLD:
            visible += 1
            if a < 250:
                mid_alpha += 1
        if a >= 250:
            opaque += 1
            v = (r + g + b) / 3.0
            if v >= 250:
                white += 1
            elif 100 <= v < 235:
                midgray += 1
            elif v < 100:
                dark += 1
            if max(r, g, b) - min(r, g, b) > 12:
                colored += 1
    # 외곽선 두께 대용: 행 양끝에서 반투명 가장자리(최대 3px)를 건너뛰고
    # 이어지는 어두운 런 길이의 중앙값. 가닥이 많은 스타일은 런이 길게
    # 잡히므로 파일별 중앙값으로 본다.
    runs = []
    for y in range(h):
        base = y * w
        xs = [x for x in range(w) if pixels[base + x][3] > ALPHA_THRESHOLD]
        if not xs:
            continue
        for seq in (xs, xs[::-1]):
            i = 0
            while i < min(3, len(seq)):
                r, g, b, a = pixels[base + seq[i]]
                if a >= 150 and (r + g + b) / 3.0 < 100:
                    break
                i += 1
            n = 0
            while i + n < len(seq):
                r, g, b, a = pixels[base + seq[i + n]]
                if not (a >= 150 and (r + g + b) / 3.0 < 100):
                    break
                n += 1
            if n:
                runs.append(n)
    touch = {
        "top": sum(1 for x in range(w) if pixels[x][3] > ALPHA_THRESHOLD),
        "bottom": sum(1 for x in range(w)
                      if pixels[(h - 1) * w + x][3] > ALPHA_THRESHOLD),
        "left": sum(1 for y in range(h)
                    if pixels[y * w][3] > ALPHA_THRESHOLD),
        "right": sum(1 for y in range(h)
                     if pixels[y * w + w - 1][3] > ALPHA_THRESHOLD),
    }
    denom = opaque or 1
    return {
        "white_ratio": round(white / denom, 4),
        "midgray_ratio": round(midgray / denom, 4),
        "dark_ratio": round(dark / denom, 4),
        "colored_ratio": round(colored / denom, 4),
        "alpha_mid_ratio": round(mid_alpha / visible, 4) if visible else 0.0,
        "outline_run_median": float(statistics.median(runs)) if runs else 0.0,
        "touch": touch,
    }


# ---------------------------------------------------------------- 마스크 연산

def popcount(n):
    return bin(n).count("1")


def mask_area(rows):
    return sum(popcount(r) for r in rows)


def mask_overlap(a_rows, b_rows):
    return sum(popcount(a & b) for a, b in zip(a_rows, b_rows))


def row_xs(bits):
    xs = []
    b = bits
    while b:
        lsb = b & -b
        xs.append(lsb.bit_length() - 1)
        b ^= lsb
    return xs


def mask_centroid_x(rows):
    area = 0
    sx = 0.0
    for bits in rows:
        for x in row_xs(bits):
            area += 1
            sx += x
    return sx / area if area else 0.0


def dome_top_y(rows):
    """돔 상단 y. 중앙 구간(x52..75) 폭이 한 행에서 가장 크게 늘어나는
    행(y25..45)을 돔 본체 시작으로 본다. 정상 파일은 0에서 13px 이상
    jump하지만, 꽁지/번이 돔과 이어진 스타일(PonytailHair south)은
    폭이 서서히 늘어 jump가 작다. jump < TOP_JUMP_MIN이면 상단을
    신뢰할 수 없어 None을 돌려주고 판정에서 제외한다."""
    window = ((1 << (DOME_X1 - DOME_X0 + 1)) - 1) << DOME_X0
    widths = [popcount(bits & window) for bits in rows]
    y = max(range(25, 46), key=lambda i: widths[i] - widths[i - 1])
    if widths[y] - widths[y - 1] < TOP_JUMP_MIN:
        return None
    return y


def central_run_width(rows, y, cx=64):
    """y 행에서 중앙(cx)을 포함하는 연속 구간의 폭. 중앙이 비면 0."""
    bits = rows[y]
    if not (bits >> cx) & 1:
        return 0
    x0 = cx
    while x0 > 0 and (bits >> (x0 - 1)) & 1:
        x0 -= 1
    x1 = cx
    while x1 < CANVAS - 1 and (bits >> (x1 + 1)) & 1:
        x1 += 1
    return x1 - x0 + 1


def dome_span_width(rows, y):
    """y 행에서 머리 확장 구간(x28..99) 안 헤어의 좌우 span 폭.
    가르마로 중앙이 비어도 양쪽 돔을 함께 잰다."""
    xs = [x for x in row_xs(rows[y]) if 28 <= x <= 99]
    return (max(xs) - min(xs) + 1) if xs else 0


def side_gap(rows, y):
    """y 행에서 머리 양옆 바깥 가장 가까운 헤어까지 간격 (left, right).
    바깥 헤어가 없으면 None."""
    xs = row_xs(rows[y])
    if not xs:
        return None, None
    left = [x for x in xs if x <= HEAD_X0]
    lg = (HEAD_X0 - max(left)) if left else (min(xs) - HEAD_X0)
    right = [x for x in xs if x >= HEAD_X1]
    rg = (min(right) - HEAD_X1) if right else (HEAD_X1 - max(xs))
    return lg, rg


def outline_exposed(rows, head_rows, direction):
    """머리 상단 구간에서 헤어가 덮지 못한 머리 경계점 수.

    south/north는 좌우 경계 모두, east는 이미지 좌측(뒤통수) 경계만
    센다. east 우측은 얼굴 앞 헤어라인이라 정상적으로 비므로 제외한다.
    """
    exposed = 0
    for y in range(OUTLINE_Y0, OUTLINE_Y1 + 1):
        head_xs = row_xs(head_rows[y])
        if not head_xs:
            continue
        points = [min(head_xs)] if direction == "east" else \
            [min(head_xs), max(head_xs)]
        exposed += sum(1 for x in points if not (rows[y] >> x) & 1)
    return exposed


def rect_coverage(rows, x0, x1, y0, y1):
    """직사각형 영역을 헤어가 덮은 비율(%)."""
    window = ((1 << (x1 - x0 + 1)) - 1) << x0
    covered = sum(popcount(rows[y] & window) for y in range(y0, y1 + 1))
    return covered / ((x1 - x0 + 1) * (y1 - y0 + 1)) * 100.0


# ---------------------------------------------------------------- 예외 목록

def load_exceptions(path):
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

def judge_range(value, ok, warn, label, fmt="%.2f"):
    """(level, reason or None). value가 None이면 FAIL."""
    if value is None:
        return "FAIL", "%s 없음" % label
    if ok[0] <= value <= ok[1]:
        return "OK", None
    level = "WARN" if warn[0] <= value <= warn[1] else "FAIL"
    return level, "%s %s" % (label, fmt % value)


def worse(a, b):
    order = {"OK": 0, "WARN": 1, "FAIL": 2}
    return a if order[a] >= order[b] else b


def scale_suggestion(top_y, dome_ratio):
    """돔 폭 비율/상단으로 균일 스케일 배율과 dy 제안. (배율, dy, 문구)"""
    scale = 1.0
    if dome_ratio and dome_ratio < 1.10:
        # 작을 때만 확대 제안. 넓은 스타일(트윈테일/컬)은 축소 제안 안 함.
        scale = max(1.0, min(1.12, 1.18 / dome_ratio))
    # 스케일은 돔 상단을 앵커로 잡는다고 보고, dy는 상단 y를 34로 맞추는 값.
    # 상단 27..37(반묶음/번 포함 현재 정상 범위)이면 이동 제안하지 않는다.
    dy = int(round(34 - top_y)) if top_y is not None and (top_y < 27 or top_y > 37) else 0
    if abs(scale - 1.0) < 0.02 and dy == 0:
        return scale, dy, "-"
    parts = []
    if abs(scale - 1.0) >= 0.02:
        parts.append("%.2f배" % scale)
    if dy:
        parts.append("dy%+d" % dy)
    return scale, dy, " ".join(parts)


def judge_style(direction, size, st):
    """그림체 판정. (level, [사유])"""
    level = "OK"
    reasons = []

    def add(lv, why):
        nonlocal level
        level = worse(level, lv)
        reasons.append(why)

    if size not in EXPECTED_CANVAS:
        add("FAIL", "%s 캔버스 %dx%d (표준 256x256/256x320)"
            % (direction, size[0], size[1]))
    if st["white_ratio"] < WHITE_FAIL:
        add("FAIL", "%s 흰색 비율 %.1f%%" % (direction, st["white_ratio"] * 100))
    elif st["white_ratio"] < WHITE_WARN:
        add("WARN", "%s 흰색 비율 %.1f%%" % (direction, st["white_ratio"] * 100))
    if st["midgray_ratio"] > MIDGRAY_FAIL:
        add("FAIL", "%s 중간 회색 %.1f%% (강한 명암)"
            % (direction, st["midgray_ratio"] * 100))
    elif st["midgray_ratio"] > MIDGRAY_WARN:
        add("WARN", "%s 중간 회색 %.1f%%" % (direction, st["midgray_ratio"] * 100))
    if st["dark_ratio"] > DARK_FAIL_HIGH:
        add("FAIL", "%s 어두움 %.1f%%" % (direction, st["dark_ratio"] * 100))
    elif st["dark_ratio"] > DARK_WARN_HIGH:
        add("WARN", "%s 어두움 %.1f%% (외곽선/내부선 과다)"
            % (direction, st["dark_ratio"] * 100))
    elif st["dark_ratio"] < DARK_WARN_LOW:
        add("WARN", "%s 어두움 %.1f%% (외곽선 얇음)"
            % (direction, st["dark_ratio"] * 100))
    if st["colored_ratio"] > COLORED_FAIL:
        add("FAIL", "%s 유채색 %.1f%%" % (direction, st["colored_ratio"] * 100))
    elif st["colored_ratio"] > COLORED_WARN:
        add("WARN", "%s 유채색 %.1f%%" % (direction, st["colored_ratio"] * 100))
    am = st["alpha_mid_ratio"]
    if am < ALPHA_MID_FAIL_LOW:
        add("FAIL", "%s 중간 알파 %.2f%% (이진 알파, 계단 현상)"
            % (direction, am * 100))
    elif am < ALPHA_MID_WARN_LOW:
        add("WARN", "%s 중간 알파 %.2f%% (계단 의심)" % (direction, am * 100))
    elif am > ALPHA_MID_FAIL_HIGH:
        add("FAIL", "%s 중간 알파 %.1f%% (뭉개짐)" % (direction, am * 100))
    elif am > ALPHA_MID_WARN_HIGH:
        add("WARN", "%s 중간 알파 %.1f%% (뭉개짐 의심)" % (direction, am * 100))
    run = st["outline_run_median"]
    if run < OUTLINE_RUN_FAIL_LOW:
        add("FAIL", "%s 외곽선 런 중앙값 %.1fpx (너무 얇음)" % (direction, run))
    elif run < OUTLINE_RUN_WARN_LOW:
        add("WARN", "%s 외곽선 런 중앙값 %.1fpx (얇음)" % (direction, run))
    elif run > OUTLINE_RUN_FAIL_HIGH:
        add("FAIL", "%s 외곽선 런 중앙값 %.1fpx (너무 두꺼움)" % (direction, run))
    elif run > OUTLINE_RUN_WARN_HIGH:
        add("WARN", "%s 외곽선 런 중앙값 %.1fpx (두꺼움)" % (direction, run))
    for side in ("top", "left", "right"):
        if st["touch"][side] > 10:
            add("FAIL", "%s 캔버스 %s 경계 접촉 %dpx (잘림)"
                % (direction, side, st["touch"][side]))
        elif st["touch"][side] > 0:
            add("WARN", "%s 캔버스 %s 경계 접촉 %dpx"
                % (direction, side, st["touch"][side]))
    if size == (256, 256) and st["touch"]["bottom"] > BOTTOM_TOUCH_WARN:
        add("WARN", "%s 하단 접촉 %dpx (긴 헤어는 256x320 권장)"
            % (direction, st["touch"]["bottom"]))
    return level, reasons


def inspect_direction(path, head_rows, head_area, head_row_width, direction):
    size, pixels = load_rgba(path)
    rows = mask_from_rgba(size, pixels)
    top_y = dome_top_y(rows)
    dome_w = dome_span_width(rows, DOME_ROW_Y)
    dome_ratio = dome_w / head_row_width if head_row_width else 0.0
    coverage = mask_overlap(rows, head_rows) / head_area * 100.0 if head_area else 0.0
    xs48 = [x for x in row_xs(rows[DOME_ROW_Y]) if 28 <= x <= 99]
    dome_center = round((min(xs48) + max(xs48)) / 2.0, 1) if xs48 else None
    return {
        "size": size, "rows": rows, "style": style_stats(size, pixels),
        "top_y": top_y, "dome_w": dome_w,
        "dome_center": dome_center,
        "dome_ratio": round(dome_ratio, 3), "coverage": round(coverage, 2),
        "outline_exposed": outline_exposed(rows, head_rows, direction),
    }


def classify_size(per, side_gap_max=None):
    """방향별 측정값으로 크기 분류. (분류, 해당 방향 목록, 근거 문구)

    per: {방향: inspect_direction 결과 또는 None}
    side_gap_max: south 옆 간격 최대값(px) 또는 None
    전체 작음 / 방향별 덜 그려짐 / 작음 의심 / 정상 크기 / 판정 불가
    """
    if any(per.get(d) is None for d in DIRECTIONS):
        missing = [d for d in DIRECTIONS if per.get(d) is None]
        return "판정 불가", missing, "파일 없음/읽기 오류: %s" % ",".join(missing)

    strong, suspect = [], []
    for d in DIRECTIONS:
        ratio = per[d]["dome_ratio"]
        outline = per[d]["outline_exposed"]
        if outline >= OUTLINE_FAIL or ratio < SMALL_STRONG_RATIO[d]:
            strong.append(d)
        elif ratio < SMALL_DOME_RATIO:
            suspect.append(d)
    if (side_gap_max is not None and side_gap_max >= SMALL_SIDE_GAP
            and "south" not in strong and "south" not in suspect):
        suspect.append("south")

    ratios = {d: per[d]["dome_ratio"] for d in DIRECTIONS}
    outlines = {d: per[d]["outline_exposed"] for d in DIRECTIONS}
    detail = "돔 %s 외곽선 %s" % (
        "/".join("%.2f" % ratios[d] for d in DIRECTIONS),
        "/".join("%d" % outlines[d] for d in DIRECTIONS))
    if side_gap_max is not None:
        detail += " 옆간격 %d" % side_gap_max

    overall = (
        all(ratios[d] < SMALL_DOME_RATIO for d in DIRECTIONS)
        or all(outlines[d] >= OUTLINE_FAIL for d in DIRECTIONS)
        or (outlines["south"] >= OUTLINE_FAIL
            and outlines["north"] >= OUTLINE_FAIL
            and ratios["east"] < SMALL_DOME_RATIO))
    if overall:
        return "전체 작음", list(DIRECTIONS), detail
    if strong:
        return "방향별 덜 그려짐", strong, detail
    if suspect:
        return "작음 의심", suspect, detail
    return "정상 크기", [], detail


def check_def_preview(name, root):
    """Def/프리뷰 현재 표준 확인. 폴더가 없으면 검사하지 않는다.

    Def: Hair_<이름>.xml 존재, drawSize/스케일 modExtensions 없음,
    texPath 일치, label 영어(한글 없음). 프리뷰: docs/previews/hair/
    <이름>.png 존재, 576x576.
    """
    if root is None:
        return "OK", []
    level = "OK"
    reasons = []
    def_dir = root / "Defs" / "Hair" / "General"
    if def_dir.is_dir():
        def_path = def_dir / ("Hair_%s.xml" % name)
        if not def_path.is_file():
            level = "FAIL"
            reasons.append("Def 없음: Defs/Hair/General/Hair_%s.xml" % name)
        else:
            text = def_path.read_text(encoding="utf-8-sig", errors="replace")
            if "drawSize" in text or "modExtensions" in text:
                level = worse(level, "WARN")
                reasons.append("Def에 drawSize/modExtensions 있음 "
                               "(현재 표준은 스케일 없음)")
            if ("Hair/General/%s/%s" % (name, name)) not in text:
                level = worse(level, "WARN")
                reasons.append("Def texPath가 Hair/General/%s/%s 아님"
                               % (name, name))
            label = ""
            if "<label>" in text and "</label>" in text:
                label = text.split("<label>", 1)[1].split("</label>", 1)[0]
            if any("\uac00" <= ch <= "\ud7a3" for ch in label):
                level = worse(level, "WARN")
                reasons.append("Def label에 한글 있음 (영어 label, 한글은 DefInjected)")
    preview_dir = root / "docs" / "previews" / "hair"
    if preview_dir.is_dir():
        preview = preview_dir / ("%s.png" % name)
        if not preview.is_file():
            level = worse(level, "WARN")
            reasons.append("프리뷰 없음: docs/previews/hair/%s.png" % name)
        else:
            try:
                if png_size(preview) != (576, 576):
                    level = worse(level, "WARN")
                    reasons.append("프리뷰 크기 %dx%d (표준 576x576)"
                                   % png_size(preview))
            except Exception as exc:
                level = worse(level, "WARN")
                reasons.append("프리뷰 읽기 오류: %s" % exc)
    return level, reasons


def inspect(name, hair_dir, heads, exceptions=None, root=None):
    """heads: {방향: (rows, area, y48 폭)}"""
    per = {}
    reasons = []
    level = "OK"          # 크기/위치 판정 (예외 면제 대상)
    style_level = "OK"    # 그림체/Def/프리뷰 판정 (예외 면제 아님)
    for direction in DIRECTIONS:
        path = hair_dir / ("%s_%s.png" % (name, direction))
        if not path.is_file():
            per[direction] = None
            reasons.append("%s 파일 없음" % direction)
            level = "FAIL"
            style_level = "FAIL"
            continue
        head_rows, head_area, head_w = heads[direction]
        try:
            d = inspect_direction(path, head_rows, head_area, head_w, direction)
        except Exception as exc:
            per[direction] = None
            reasons.append("%s 읽기 오류: %s" % (direction, exc))
            level = "FAIL"
            style_level = "FAIL"
            continue
        per[direction] = d
        lv, whys = judge_style(direction, d["size"], d["style"])
        style_level = worse(style_level, lv)
        reasons.extend(whys)

        if d["top_y"] is not None:  # None = 돌출부로 상단 신뢰 불가
            lv, why = judge_range(d["top_y"], TOP_OK, TOP_WARN,
                                  "%s 상단 y" % direction, "%d")
            level = worse(level, lv)
            if why:
                reasons.append(why)
        cok = EAST_DOME_CENTER_OK if direction == "east" else DOME_CENTER_OK
        if d["dome_center"] is not None and not cok[0] <= d["dome_center"] <= cok[1]:
            reasons.append("%s 돔 중심 %.1f" % (direction, d["dome_center"]))
            level = worse(level, "WARN")
        ok, warn = (EAST_RATIO_OK, EAST_RATIO_WARN) if direction == "east" \
            else (RATIO_OK, RATIO_WARN)
        lv, why = judge_range(d["dome_ratio"], ok, warn,
                              "%s 돔 폭 비율" % direction)
        level = worse(level, lv)
        if why:
            reasons.append(why)
        if d["outline_exposed"] >= OUTLINE_FAIL:
            reasons.append("%s 머리 외곽선 노출 %d점"
                           % (direction, d["outline_exposed"]))
            level = "FAIL"
        elif d["outline_exposed"] >= OUTLINE_WARN:
            reasons.append("%s 머리 외곽선 노출 %d점"
                           % (direction, d["outline_exposed"]))
            level = worse(level, "WARN")

    south, north, east = per.get("south"), per.get("north"), per.get("east")

    side_gaps = []
    face_cov = None
    if south:
        for y in (60, 68):
            lg, rg = side_gap(south["rows"], y)
            side_gaps.extend([g for g in (lg, rg) if g is not None])
        if side_gaps and max(side_gaps) > SIDE_GAP_WARN:
            reasons.append("south 옆 간격 최대 %dpx" % max(side_gaps))
            level = worse(level, "WARN")
        face_cov = round(rect_coverage(south["rows"], 56, 71, 68, 84), 2)
        if face_cov > FACE_COV_WARN:
            reasons.append("south 얼굴 가림 %.1f%%" % face_cov)
            level = worse(level, "WARN")

    north_cov = north["coverage"] if north else None
    if north_cov is not None:
        if north_cov < NORTH_COV_FAIL:
            reasons.append("뒷머리 덮임률 %.1f%%" % north_cov)
            level = "FAIL"
        elif north_cov < NORTH_COV_WARN:
            reasons.append("뒷머리 덮임률 %.1f%%" % north_cov)
            level = worse(level, "WARN")

    east_cov = east["coverage"] if east else None
    east_dx = None
    if east:
        east_dx = round(mask_centroid_x(east["rows"]) - HEAD_CX, 2)
        if east_cov < EAST_COV_FAIL:
            reasons.append("east 머리 덮임률 %.1f%%" % east_cov)
            level = "FAIL"
        elif east_cov < EAST_COV_WARN:
            reasons.append("east 머리 덮임률 %.1f%%" % east_cov)
            level = worse(level, "WARN")
        if abs(east_dx) > EAST_DX_WARN:
            reasons.append("east 중심 dx %+.1f" % east_dx)
            level = worse(level, "WARN")

    # 스케일 제안: south 기준 (없으면 north, east 순)
    base = south or north or east
    if base:
        scale, dy, suggestion = scale_suggestion(base["top_y"], base["dome_ratio"])
    else:
        scale, dy, suggestion = 1.0, 0, "-"

    size_class, size_dirs, size_reason = classify_size(
        per, max(side_gaps) if side_gaps else None)

    lv, whys = check_def_preview(name, root)
    style_level = worse(style_level, lv)
    reasons.extend(whys)

    exception_note = (exceptions or {}).get(name)
    size_level = level
    original_level = worse(size_level, style_level)
    if exception_note is not None and style_level == "OK":
        level = "EXCEPTION"
        reasons.append("예외" + (": " + exception_note if exception_note else ""))
    elif exception_note is not None:
        # 그림체 문제는 예외로 면제되지 않는다.
        level = style_level
        reasons.append("예외(크기 판정만 면제, 그림체 판정 유지)"
                       + (": " + exception_note if exception_note else ""))
    else:
        level = original_level

    def top(d):
        return d["top_y"] if d else None

    def ratio(d):
        return d["dome_ratio"] if d else None

    def outline(d):
        return d["outline_exposed"] if d else None

    return {
        "name": name,
        "size_class": size_class,
        "size_dirs": ",".join(size_dirs),
        "size_reason": size_reason,
        "level": level,
        "original_level": original_level,
        "size_level": size_level,
        "style_level": style_level,
        "exception": exception_note is not None,
        "exception_note": exception_note or "",
        "south_top_y": top(south), "north_top_y": top(north),
        "east_top_y": top(east),
        "south_dome_ratio": ratio(south), "north_dome_ratio": ratio(north),
        "east_dome_ratio": ratio(east),
        "south_outline_exposed": outline(south),
        "north_outline_exposed": outline(north),
        "east_outline_exposed": outline(east),
        "side_gap_max": max(side_gaps) if side_gaps else None,
        "face_cov": face_cov,
        "north_cov": north_cov,
        "east_cov": east_cov,
        "east_dx": east_dx,
        "canvas": "/".join("%dx%d" % per[d]["size"] if per.get(d) else "-"
                            for d in DIRECTIONS),
        "white_min_pct": round(min(per[d]["style"]["white_ratio"]
                                   for d in DIRECTIONS if per.get(d)) * 100, 1)
        if any(per.get(d) for d in DIRECTIONS) else None,
        "midgray_max_pct": round(max(per[d]["style"]["midgray_ratio"]
                                     for d in DIRECTIONS if per.get(d)) * 100, 1)
        if any(per.get(d) for d in DIRECTIONS) else None,
        "dark_max_pct": round(max(per[d]["style"]["dark_ratio"]
                                  for d in DIRECTIONS if per.get(d)) * 100, 1)
        if any(per.get(d) for d in DIRECTIONS) else None,
        "alpha_mid_min_pct": round(min(per[d]["style"]["alpha_mid_ratio"]
                                       for d in DIRECTIONS if per.get(d)) * 100, 2)
        if any(per.get(d) for d in DIRECTIONS) else None,
        "alpha_mid_max_pct": round(max(per[d]["style"]["alpha_mid_ratio"]
                                       for d in DIRECTIONS if per.get(d)) * 100, 1)
        if any(per.get(d) for d in DIRECTIONS) else None,
        "outline_run_min": min(per[d]["style"]["outline_run_median"]
                               for d in DIRECTIONS if per.get(d))
        if any(per.get(d) for d in DIRECTIONS) else None,
        "outline_run_max": max(per[d]["style"]["outline_run_median"]
                               for d in DIRECTIONS if per.get(d))
        if any(per.get(d) for d in DIRECTIONS) else None,
        "suggest_scale": round(scale, 3),
        "suggest_dy": dy,
        "suggestion": suggestion,
        "reasons": "; ".join(reasons),
    }


def percentile(values, q):
    if not values:
        return 0.0
    s = sorted(values)
    idx = min(len(s) - 1, max(0, int(round(q * (len(s) - 1)))))
    return s[idx]


def fmt(value, fmt="%.1f"):
    return fmt % value if value is not None else "-"


def fmt_row(r):
    size_label = r["size_class"]
    if r["size_dirs"] and r["size_class"] != "전체 작음":
        size_label += " (%s)" % r["size_dirs"]
    return ("| %s | %s | %s | %s | %s/%s/%s | %s/%s/%s | %s/%s/%s | %s | %s | %s | %s | %s | %s |" % (
        r["name"], r["level"], r["style_level"], size_label,
        fmt(r["south_top_y"], "%d"), fmt(r["north_top_y"], "%d"),
        fmt(r["east_top_y"], "%d"),
        fmt(r["south_dome_ratio"], "%.2f"), fmt(r["north_dome_ratio"], "%.2f"),
        fmt(r["east_dome_ratio"], "%.2f"),
        fmt(r["south_outline_exposed"], "%d"),
        fmt(r["north_outline_exposed"], "%d"),
        fmt(r["east_outline_exposed"], "%d"),
        fmt(r["side_gap_max"], "%d"),
        fmt(r["north_cov"]), fmt(r["east_cov"]),
        fmt(r["east_dx"], "%+.1f"),
        r["suggestion"],
        r["reasons"] or "-"))


TABLE_HEAD = ("| 이름 | 판정 | 그림체 | 크기 분류 | 상단 y (S/N/E) | 돔 폭 비율 (S/N/E) | "
              "외곽선 노출 (S/N/E) | 옆 간격px | 뒷머리 덮임% | east 덮임% | "
              "east dx | 스케일 제안 | 사유 |\n"
              "|---|---|---|---|---|---|---|---:|---:|---:|---:|---|---|\n")


def write_report(results, out_md, head_paths):
    fails = [r for r in results if r["level"] == "FAIL"]
    warns = [r for r in results if r["level"] == "WARN"]
    oks = [r for r in results if r["level"] == "OK"]
    exceptions = [r for r in results if r["level"] == "EXCEPTION"]
    lines = []
    lines.append("# 헤어 사이즈/위치/그림체 검사 보고서")
    lines.append("")
    lines.append("- 기준 머리: %s" % ", ".join("`%s`" % p for p in head_paths))
    lines.append("- 검사 대상: 헤어 %d종 (256 캔버스를 128 논리 좌표로 "
                 "블록 최대 알파 정규화)" % len(results))
    lines.append("- 그림체 판정: FAIL %d / WARN %d / OK %d (예외 면제 아님)"
                 % tuple(sum(1 for r in results if r["style_level"] == lv)
                         for lv in ("FAIL", "WARN", "OK")))
    lines.append("- 판정: FAIL %d / WARN %d / OK %d / 예외 %d"
                 % (len(fails), len(warns), len(oks), len(exceptions)))
    small = [r for r in results if r["level"] != "EXCEPTION"
             and r["size_class"] in SIZE_CLASSES[:3]]
    lines.append("- 작은 것만 추림 (예외 제외): 전체 작음 %d / "
                 "방향별 덜 그려짐 %d / 작음 의심 %d"
                 % tuple(sum(1 for r in small if r["size_class"] == c)
                         for c in SIZE_CLASSES[:3]))
    lines.append("")
    lines.append("## 작은 것만 추림 (%d)" % len(small))
    lines.append("")
    lines.append("넓음/상단/덮임률 WARN은 제외하고, 돔 폭 비율과 외곽선 "
                 "노출로 작다고 볼 것만 모았다. 예외(사용자 정상 판정)는 "
                 "제외한다.")
    lines.append("")
    if small:
        lines.append(TABLE_HEAD.rstrip("\n"))
        order = {c: i for i, c in enumerate(SIZE_CLASSES)}
        for r in sorted(small, key=lambda r: (order[r["size_class"]],
                                               r["name"])):
            lines.append(fmt_row(r))
    else:
        lines.append("(없음)")
    lines.append("")
    lines.append("## 지표 분포")
    lines.append("")
    lines.append("| 지표 | 최소 | 5% | 중앙값 | 95% | 최대 |")
    lines.append("|---|---:|---:|---:|---:|---:|")
    for key, label in [("south_top_y", "south 상단 y"),
                       ("north_top_y", "north 상단 y"),
                       ("east_top_y", "east 상단 y"),
                       ("south_dome_ratio", "south 돔 폭 비율"),
                       ("north_cov", "뒷머리 덮임률%"),
                       ("east_cov", "east 덮임률%"),
                       ("east_dx", "east 중심 dx"),
                       ("white_min_pct", "흰색 비율 최소% (방향별)"),
                       ("midgray_max_pct", "중간 회색 최대%"),
                       ("dark_max_pct", "어두움 최대%"),
                       ("alpha_mid_min_pct", "중간 알파 최소%"),
                       ("outline_run_max", "외곽선 런 중앙값 최대px")]:
        vals = [r[key] for r in results if r[key] is not None]
        if not vals:
            continue
        lines.append("| %s | %.2f | %.2f | %.2f | %.2f | %.2f |" % (
            label, min(vals), percentile(vals, 0.05), statistics.median(vals),
            percentile(vals, 0.95), max(vals)))
    lines.append("")
    lines.append("## 판정 기준")
    lines.append("")
    lines.append("- 돔 상단 y: 목표 %d..%d, WARN %d..%d 밖은 FAIL "
                 "(중앙 구간 x%d..%d에서 폭 %dpx 이상인 첫 행, "
                 "꽁지/번/리본 같은 좁은 돌출부 제외)"
                 % (TOP_OK[0], TOP_OK[1], TOP_WARN[0], TOP_WARN[1],
                    DOME_X0, DOME_X1, DOME_TOP_MIN_WIDTH))
    lines.append("- 돔 폭 비율(y=%d span 폭 / 머리 폭): %.2f 이상 OK "
                 "(상한 없음, east %.2f 이상), %.2f 미만 FAIL"
                 % (DOME_ROW_Y, RATIO_OK[0], EAST_RATIO_OK[0], RATIO_WARN[0]))
    lines.append("- 머리 외곽선 노출(y%d..%d 경계점, south/north 좌우, "
                 "east 좌측만): %d점 이상 FAIL (정상 최대 3점이라 1..3점은 OK)"
                 % (OUTLINE_Y0, OUTLINE_Y1, OUTLINE_FAIL))
    lines.append("- 뒷머리(north) 덮임률: %.0f%% 미만 WARN, %.0f%% 미만 FAIL"
                 % (NORTH_COV_WARN, NORTH_COV_FAIL))
    lines.append("- east 머리 덮임률: %.0f%% 미만 WARN, %.0f%% 미만 FAIL; "
                 "east 중심 dx는 꼬리 질량 의존이라 수치만 표시"
                 % (EAST_COV_WARN, EAST_COV_FAIL))
    lines.append("- south 옆 간격 > %dpx 또는 옆머리 없음, 얼굴 가림 > %.0f%%: WARN"
                 % (SIDE_GAP_WARN, FACE_COV_WARN))
    lines.append("- 크기 분류: 강한 작음 증거(외곽선 노출 %d점 이상 또는 돔 "
                 "비율 south/north %.2f/east %.2f 미만)와 약한 증거(돔 "
                 "%.2f 미만 또는 south 옆 간격 %dpx 이상)로 나눈다. "
                 "노출 1..3점은 정상 판정에도 있어 약한 증거에서 뺐다. "
                 "전 방향 돔 %.2f 미만, 전 방향 노출 %d점 이상, 또는 "
                 "south/north 노출 %d점 이상 + east 돔 %.2f 미만이면 "
                 "전체 작음, 강한 증거가 일부 방향에만 있으면 방향별 "
                 "덜 그려짐, 약한 증거만 있으면 작음 의심, 그 외는 "
                 "정상 크기다."
                 % (OUTLINE_FAIL, SMALL_STRONG_RATIO["south"],
                    SMALL_STRONG_RATIO["east"], SMALL_DOME_RATIO,
                    SMALL_SIDE_GAP, SMALL_DOME_RATIO,
                    OUTLINE_FAIL, OUTLINE_FAIL, SMALL_DOME_RATIO))
    lines.append("- 돔 중심(y=%d span 중심): S/N %.0f..%.0f, east %.0f..%.0f "
                 "밖이면 WARN (좌표 틀어짐 검출)"
                 % (DOME_ROW_Y, DOME_CENTER_OK[0], DOME_CENTER_OK[1],
                    EAST_DOME_CENTER_OK[0], EAST_DOME_CENTER_OK[1]))
    lines.append("- 기준: 2026-12-26 현재 헤어 41종(256 캔버스, 흰색 메인, "
                 "외곽선 절반 두께) 실측 범위를 OK/WARN으로 잡았다. 돔 "
                 "상단은 중앙 폭 jump 행으로 재고, jump가 %dpx 미만"
                 "(꽁지/번이 돔과 이어짐)이면 판정에서 제외한다."
                 % TOP_JUMP_MIN)
    lines.append("- 그림체: 캔버스는 256x256/256x320만 OK(128은 FAIL). "
                 "흰색(>=250) %.0f%% 미만 WARN/%.0f%% 미만 FAIL, 중간 "
                 "회색(100..234) %.0f%% 초과 WARN/%.0f%% 초과 FAIL"
                 "(회색 3톤 명암), 어두움(<100) %.0f%% 초과 WARN/"
                 "%.0f%% 초과 FAIL, 유채색 %.0f%% 초과 WARN. 현재 "
                 "41종 실측은 흰색 31.9%% 이상, 중간 회색 3.6%% 이하, "
                 "어두움 52.4%% 이하, 유채색 0%%다."
                 % (WHITE_WARN * 100, WHITE_FAIL * 100,
                    MIDGRAY_WARN * 100, MIDGRAY_FAIL * 100,
                    DARK_WARN_HIGH * 100, DARK_FAIL_HIGH * 100,
                    COLORED_WARN * 100))
    lines.append("- 계단/뭉개짐: 중간 알파(10<알파<250) 비율 %.1f%% 미만 "
                 "FAIL(이진 알파), %.0f%% 미만 WARN, %.0f%% 초과 WARN/"
                 "%.0f%% 초과 FAIL(뭉개짐). 현재 실측 4.4..13.7%%다."
                 % (ALPHA_MID_FAIL_LOW * 100, ALPHA_MID_WARN_LOW * 100,
                    ALPHA_MID_WARN_HIGH * 100, ALPHA_MID_FAIL_HIGH * 100))
    lines.append("- 외곽선 두께: 행 양끝 어두운 런 중앙값 %.0fpx 미만 "
                 "FAIL/%.0fpx 미만 WARN, %.0fpx 초과 WARN/%.0fpx 초과 "
                 "FAIL. 현재 파일별 4..12(중앙 7), 절반 전 7..18, "
                 "128 1px 외곽선은 1이다. 캔버스 상/좌/우 경계 접촉은 "
                 "잘림으로 WARN/FAIL, 256x256 하단 접촉 %dpx 초과는 "
                 "256x320 권장 WARN이다."
                 % (OUTLINE_RUN_FAIL_LOW, OUTLINE_RUN_WARN_LOW,
                    OUTLINE_RUN_WARN_HIGH, OUTLINE_RUN_FAIL_HIGH,
                    BOTTOM_TOUCH_WARN))
    lines.append("- Def/프리뷰: Defs/Hair/General 폴더가 있으면 Hair_<이름>.xml "
                 "존재(없으면 FAIL), drawSize/modExtensions 없음, texPath "
                 "일치, label 영어(한글 없음)를 본다. docs/previews/hair "
                 "폴더가 있으면 프리뷰 존재와 576x576을 본다(없거나 다르면 WARN).")
    lines.append("- 예외: hair_size_exceptions.txt는 크기/위치 판정만 "
                 "면제한다. 그림체/Def/프리뷰 판정은 예외여도 유지된다.")
    lines.append("- 스케일 제안: 돔 비율 1.10 미만일 때만 확대 배율"
                 "(최대 1.12)과 상단 y를 34로 맞추는 dy. 넓은 스타일은 "
                 "축소 제안하지 않는다.")
    lines.append("")
    for title, group in [("FAIL", fails), ("WARN", warns), ("OK", oks)]:
        lines.append("## %s (%d)" % (title, len(group)))
        lines.append("")
        if group:
            lines.append(TABLE_HEAD.rstrip("\n"))
            for r in sorted(group, key=lambda r: r["name"]):
                lines.append(fmt_row(r))
        else:
            lines.append("(없음)")
        lines.append("")
    lines.append("## 예외 (%d)" % len(exceptions))
    lines.append("")
    lines.append("예외 목록(hair_size_exceptions.txt)에 등록돼 크기/위치 "
                 "FAIL/WARN 판정에서 제외된 항목이다. 그림체 판정이 OK인 "
                 "것만 여기 오고, 판정 열은 원래 판정이다.")
    lines.append("")
    if exceptions:
        lines.append(TABLE_HEAD.rstrip("\n"))
        for r in sorted(exceptions, key=lambda r: r["name"]):
            lines.append(fmt_row(dict(r, level=r["original_level"])))
    else:
        lines.append("(없음)")
    lines.append("")
    Path(out_md).write_text("\n".join(lines), encoding="utf-8")


def find_head(root, direction):
    for prefix in ("Thin_Average_Normal", "Female_Average_Normal"):
        path = root / "docs" / "body-reference" / ("%s_%s.png" % (prefix, direction))
        if path.is_file():
            return path
    return None


def main(argv=None):
    script_dir = Path(__file__).resolve().parent
    default_root = script_dir.parent if script_dir.name == "tools" else script_dir
    ap = argparse.ArgumentParser(description="Lilly-Clothes 헤어 사이즈 검사")
    ap.add_argument("--root", default=str(default_root), help="모드 루트 폴더")
    ap.add_argument("--hair-dir", default=None, help="헤어 텍스처 폴더")
    ap.add_argument("--out-md", default=None, help="보고서 .md 경로")
    ap.add_argument("--out-csv", default=None, help="결과 .csv 경로")
    ap.add_argument("--exceptions", default=None,
                    help="예외 목록 .txt 경로 (기본: 스크립트 옆 hair_size_exceptions.txt)")
    ap.add_argument("--small-only", action="store_true",
                    help="콘솔에 작은 것(전체 작음/방향별 덜 그려짐/작음 의심, "
                         "예외 제외)만 출력")
    args = ap.parse_args(argv)

    root = Path(args.root)
    hair_dir = Path(args.hair_dir) if args.hair_dir else \
        root / "Textures" / "Hair" / "General"
    out_md = Path(args.out_md) if args.out_md else \
        script_dir / "hair_size_report.md"
    out_csv = Path(args.out_csv) if args.out_csv else \
        script_dir / "hair_size_results.csv"
    exceptions_path = Path(args.exceptions) if args.exceptions else \
        script_dir / "hair_size_exceptions.txt"
    exceptions = load_exceptions(exceptions_path)

    if not hair_dir.is_dir():
        print("헤어 텍스처 폴더가 없습니다: %s" % hair_dir)
        return 1
    heads = {}
    head_paths = []
    for direction in DIRECTIONS:
        head_path = find_head(root, direction)
        if head_path is None:
            print("기준 머리 파일이 없습니다: docs/body-reference/"
                  "Thin_Average_Normal_%s.png" % direction)
            return 1
        _size, rows = load_mask_128(head_path)
        heads[direction] = (rows, mask_area(rows),
                            central_run_width(rows, DOME_ROW_Y))
        try:
            head_paths.append(str(head_path.relative_to(root)))
        except ValueError:
            head_paths.append(str(head_path))

    names = sorted(p.name for p in hair_dir.iterdir() if p.is_dir())
    results = [inspect(name, hair_dir / name, heads, exceptions, root=root)
               for name in names]
    if not results:
        print("검사할 헤어가 없습니다.")
        return 1

    write_report(results, out_md, head_paths)
    fieldnames = ["name", "size_class", "size_dirs", "size_reason",
                  "level", "original_level", "size_level", "style_level",
                  "exception",
                  "exception_note", "south_top_y", "north_top_y", "east_top_y",
                  "south_dome_ratio", "north_dome_ratio", "east_dome_ratio",
                  "south_outline_exposed", "north_outline_exposed",
                  "east_outline_exposed",
                  "side_gap_max", "face_cov", "north_cov", "east_cov",
                  "east_dx", "canvas", "white_min_pct", "midgray_max_pct",
                  "dark_max_pct", "alpha_mid_min_pct", "alpha_mid_max_pct",
                  "outline_run_min", "outline_run_max",
                  "suggest_scale", "suggest_dy", "suggestion",
                  "reasons"]
    with open(out_csv, "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for r in sorted(results, key=lambda r: r["name"]):
            writer.writerow({k: r[k] for k in fieldnames})

    fails = [r for r in results if r["level"] == "FAIL"]
    warns = [r for r in results if r["level"] == "WARN"]
    exc = [r for r in results if r["level"] == "EXCEPTION"]
    print("검사 %d종: FAIL %d / WARN %d / OK %d / 예외 %d"
          % (len(results), len(fails), len(warns),
             len(results) - len(fails) - len(warns) - len(exc), len(exc)))
    small = [r for r in results if r["level"] != "EXCEPTION"
             and r["size_class"] in SIZE_CLASSES[:3]]
    print("그림체 판정: FAIL %d / WARN %d / OK %d (예외 면제 아님)"
          % tuple(sum(1 for r in results if r["style_level"] == lv)
                  for lv in ("FAIL", "WARN", "OK")))
    print("작은 것만 추림 (예외 제외): 전체 작음 %d / 방향별 덜 그려짐 %d / "
          "작음 의심 %d"
          % tuple(sum(1 for r in small if r["size_class"] == c)
                  for c in SIZE_CLASSES[:3]))
    order = {c: i for i, c in enumerate(SIZE_CLASSES)}
    shown = sorted(small, key=lambda r: (order[r["size_class"]], r["name"])) \
        if args.small_only else \
        sorted(fails + warns, key=lambda r: (r["level"], r["name"]))
    for r in shown:
        print("  %-28s %s [%s%s] 상단 %s/%s/%s 돔 %s/%s/%s 뒷머리 %s%% "
              "east %s%% 제안 %s | %s"
              % (r["name"], r["level"], r["size_class"],
                 (" " + r["size_dirs"]) if r["size_dirs"]
                 and r["size_class"] != "전체 작음" else "",
                 fmt(r["south_top_y"], "%d"), fmt(r["north_top_y"], "%d"),
                 fmt(r["east_top_y"], "%d"),
                 fmt(r["south_dome_ratio"], "%.2f"),
                 fmt(r["north_dome_ratio"], "%.2f"),
                 fmt(r["east_dome_ratio"], "%.2f"),
                 fmt(r["north_cov"]), fmt(r["east_cov"]),
                 r["suggestion"], r["reasons"]))
    print("보고서: %s" % out_md)
    print("CSV: %s" % out_csv)
    return 0


if __name__ == "__main__":
    sys.exit(main())
