#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Lilly-Clothes 측면(east) 정렬·허리 중심·방향축·좌우 반전 + 정·후면(south/north) 좌우 틀어짐·허리 가늘음 + 모자 눈 가림 검사.

기준 체형(docs/body-reference/Naked_Thin_east.png)의 알파 마스크와
각 의상 east 텍스처의 알파 마스크를 128x128 좌표로 정규화해 겹쳐 본다.
정·후면은 같은 폴더의 south/north 텍스처를 기준 체형 south/north와
비교해 좌우 중심 틀어짐을 본다 (2026-12-26 추가: CreamFurDuffleCoat
정면이 오른쪽으로 약 7px 틀어졌는데 east 검사만으로는 못 잡았다).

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
  - 측면 허리 중심 오프셋: east 텍스처 허리 구간(y66..79)에서 기준
                          체형 구간과 가장 많이 겹치는 알파 덩어리(몸통
                          덩어리)의 좌우 끝·중앙값 중심을 기준 체형과
                          비교한다. 케이프·꼬리·치마 뒷자락만 왼쪽으로
                          길면 중심만 치우치므로, 좌우 끝이 같은 방향으로
                          같이 밀렸을 때만 위치 어긋남으로 판정한다.
                          (2026-12-26 추가: RedSantaBunnyDress 측면
                          허리 중심 -6.0px, 좌우 끝 -5.0/-6.5px로
                          전체가 왼쪽으로 어긋났는데 덮임률만으로는
                          WARN에 그쳤다.)
  - 정·후면 좌우 오프셋: south/north 텍스처의 행별 좌우 끝 중심
                          ((왼쪽 끝+오른쪽 끝)/2)의 중앙값 - 기준 체형의
                          같은 값 (128 좌표 px, 양수면 오른쪽으로 틀어짐).
                          행 중앙값이라 한쪽 리본·장식 몇 행에는 안 흔들리고,
                          마스크 무게중심 오프셋이 같은 방향으로 같이 클 때만
                          판정해 비대칭 디자인을 오탐하지 않는다.
                          예외 목록은 east 판정에만 적용되고 정·후면
                          틀어짐 판정은 면제되지 않는다.
  - 정·후면 허리 폭     : south/north 텍스처의 행별 중앙 덩어리(중심 x=63을
                          포함하거나 가장 가까운 알파 구간) 폭을 3행 중앙값으로
                          다듬어, 허리 구간(y72..86) 최소 폭을 본다. 림월드
                          몸통은 허리 곡선 없는 통나무라 기준 체형 폭이
                          y60..84 내내 27px로 일정하다. 옷 허리가 그보다
                          한참 가늘면 인간처럼 허리를 조인 것이다. 가슴
                          구간(y62..68)·치마 구간(y88..94) 중앙값 중 작은
                          쪽으로 나눈 조임 비율이 같이 작을 때만 판정해,
                          전체가 작은 옷을 허리 문제로 오탐하지 않는다.
                          예외 목록은 이 판정을 면제하지 않는다.
  - 측면 좌우 반전      : east를 좌우로 뒤집고 시계 방향 12도 돌린
                          (반전+회전으로 만든 측면의 역변환) 마스크가
                          원래 east보다 기준 체형을 얼마나 더 덮는지
                          (반전 덮임 개선폭%p)와 초과율이 얼마나 주는지를
                          본다. 측면은 앞쪽(오른쪽)·등쪽(왼쪽) 요소와
                          몸통 기울기가 정해져 있어, 좌우 반대로 만들어
                          회전시킨 측면은 실루엣이 체형과 어긋나고
                          역변환하면 덮임이 좋아진다. 이동 최적화를 하면
                          어긋남이 보상돼 구분이 사라지므로 고정 위치로
                          비교한다. 예외 목록은 이 판정을 면제하지 않는다.
                          (2026-12-26 추가: PinkWhiteKimonoMaidDress
                          측면의 등 리본이 앞쪽에 있었다.)

  - 측면 방향축         : east 몸통 구간(y48..83)에서 행마다 기준 체형과
                          가장 많이 겹치는 알파 덩어리(몸통 덩어리)의
                          좌우 끝·중심 x를 y에 대해 회귀한 기울기를
                          각도(atan)로 바꿔 기준 체형의 같은 각도와
                          비교한다. 기준 체형 축은 약 -14도(아래로 갈수록
                          왼쪽으로 기우는 몸통 기울기)다. 편차가 양수면
                          덜 기울어 직립에 가깝고, 음수면 과하게 기울어진
                          것이다. 치마·케이프가 한쪽만 길면 한쪽 가장자리
                          축만 치우치므로, 좌우 가장자리 축 편차가 같은
                          방향으로 같이 클 때만 판정한다. 몸통보다 22px
                          넘게 넓은 행(케이프·큰 소매가 붙은 행)은 축
                          계산에서 제외한다.
                          (2026-12-26 추가: 측면 방향축 검사 가능 여부
                          확인 요청. 덮임률 회전 탐색은 초과율이 큰
                          디자인에서 둔감해 축 각도를 직접 재는 쪽으로
                          잡았다.)
  - 모자 눈 가림        : 모자류(_Thin_ 접미사 없는 south/east 텍스처)의
                          알파가 기준 머리(Thin_Average_Normal) 눈 영역을
                          덮는 비율을 본다. 눈 영역은 128 좌표에서
                          south 왼쪽 눈 x51..58, 오른쪽 눈 x69..76,
                          east 눈 x70..77, 모두 y66..72다. 모자 챙·리본
                          끝이 눈 위로 내려오면 그만큼 덮임률이 오른다.
                          예외 목록은 이 판정을 면제하지 않는다.
                          (2026-12-26 추가: RedIdolSideBow 정면 리본 끝이
                          얼굴을 가렸고, PurpleWhiteMilitaryHornCap은
                          측면이 너무 내려와 눈 영역을 100% 덮었다.)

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
import math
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

# 측면 허리 중심 기준 (2026-12-26 기존 의상 east 205종 작업본 분포로 보정)
#   허리 구간(y66..79) 몸통 덩어리 중심 오프셋: 중앙값 -0.5px,
#   5% -6.5px, 95% +3.8px. 중심만 보면 케이프·꼬리·치마 뒷자락이
#   긴 디자인이 왼쪽으로 치우쳐 보이므로, 좌우 끝 오프셋이 같은
#   방향으로 같이 클 때만 판정한다. 이 기준이면 작업본 205종 중
#   FAIL 4종(RedSantaBunnyDress -6.0px, 좌우 끝 -5.0/-6.5px 포함) /
#   WARN 6종이 걸린다. 양수면 오른쪽, 음수면 왼쪽으로 어긋난 것이다.
FAIL_EAST_WAIST_CENTER = 6.0   # 허리 중심 오프셋 절대값
FAIL_EAST_WAIST_EDGE = 4.0     # 좌우 끝 오프셋 절대값 (같은 방향)
WARN_EAST_WAIST_CENTER = 4.5
WARN_EAST_WAIST_EDGE = 3.0
EAST_WAIST_Y0 = 66
EAST_WAIST_Y1 = 80

# 정·후면 좌우 틀어짐 기준 (2026-12-26 기존 의상 126종 south/north 분포로 보정)
#   행 중심 중앙값 오프셋 절대값: south 중앙값 0.5px, 95% 2.0px,
#   north 중앙값 0.5px, 95% 1.0px. 4px 이상은 분포 밖의 실제 틀어짐이고
#   (CreamFurDuffleCoat south +7.0px), 무게중심 오프셋이 같은 방향으로
#   같이 클 때만 판정한다.
FAIL_FRONT_OFFSET = 4.0        # 행 중심 오프셋 절대값
FAIL_FRONT_CENTROID = 3.0      # 무게중심 오프셋 절대값 (같은 방향)
WARN_FRONT_OFFSET = 2.5
WARN_FRONT_CENTROID = 2.0

# 정·후면 허리 가늘음 기준 (2026-12-26 기존 의상 south 233종 분포로 보정)
#   기준 체형(Naked_Thin) 몸통 폭은 y60..84 내내 27px(통나무)다.
#   허리 구간(y72..86) 중앙 덩어리 최소 폭: 중앙값 36px, 5% 22px.
#   22px 이하는 몸통의 81% 이하로 인간처럼 조인 허리이고, 조임 비율
#   (허리 최소 폭 / min(가슴, 치마) 중앙값)이 같이 작을 때만 판정한다.
#   이 기준이면 기존 south 233종 중 FAIL 1종(WineFurCapeCoat 20px,
#   조임 0.40) / WARN 8종이 걸린다.
FAIL_WAIST_WIDTH = 22.0        # 허리 최소 폭 절대값 (128 좌표 px)
FAIL_WAIST_PINCH = 0.65        # 조임 비율 상한
WARN_WAIST_WIDTH = 24.0
WARN_WAIST_PINCH = 0.60
WAIST_BODY_WIDTH = 27.0        # 기준 체형 통나무 몸통 폭

# 모자 눈 가림 기준 (2026-12-26 추가)
#   눈 영역은 기준 머리 Thin_Average_Normal의 검은 눈 픽셀 실측이다:
#   south 왼쪽 눈 x51..58, 오른쪽 눈 x69..76, east 눈 x70..77, y66..72
#   (각 8x7=56px). 모자 알파가 눈 영역을 덮은 비율 중 가장 큰 눈으로
#   판정한다. 25%면 눈의 1/4이 가려진 것이고, 5%는 리본 끝이 눈가에
#   닿기 시작한 수준이라 WARN으로 본다.
EYE_BOXES = {
    "south": [(51, 66, 59, 73), (69, 66, 77, 73)],   # (x0, y0, x1, y1) 배타 끝
    "east": [(70, 66, 78, 73)],
}
FAIL_EYE_COVERAGE = 25.0       # 가장 많이 가려진 눈의 덮임률%
WARN_EYE_COVERAGE = 5.0

# 측면 좌우 반전 기준 (2026-12-26 기존 의상 east 153종 분포로 보정)
#   east를 좌우 반전 + 시계 방향 12도 회전한 마스크의 고정 위치
#   덮임 개선폭: 중앙값 -10.4%p, 95% +0.6%p. 정상 측면은 역변환하면
#   덮임이 크게 나빠진다. 반대로 만들어 회전시킨 측면은 역변환에서
#   덮임이 좋아지고 초과율도 준다 (PinkWhiteKimonoMaidDress 수정 전
#   개선폭 +3.0%p, 초과율 감소 1.8%p). 두 지표가 같이 클 때만 판정한다.
FLIP_ROTATE_DEG = 12.0         # 역변환 회전각 (시계 방향, 몸통 기울기의 약 2배)
FAIL_FLIP_COV_GAIN = 3.0       # 반전 덮임 개선폭 %p
FAIL_FLIP_EXCESS_DROP = 1.5    # 반전 초과율 감소 %p
WARN_FLIP_COV_GAIN = 2.5
WARN_FLIP_EXCESS_DROP = 0.8

# 측면 방향축 기준 (2026-12-26 기존 의상 east 151종 작업본 분포로 보정)
#   몸통 구간(y48..83) 중심축 편차: 중앙값 +3.1도, 5% -9.6도, 95% +14.5도.
#   중심만 보면 케이프·치마 뒷자락이 긴 디자인이 치우쳐 보이므로 좌우
#   가장자리 축 편차가 같은 방향으로 같이 클 때만 판정한다. 이 기준이면
#   작업본 151종 중 FAIL 6종 / WARN 3종이 걸린다. 합성 검증: 정상 항목을
#   반시계 방향 10도 돌리면 60종 중 20종이 FAIL/WARN으로 잡혔다.
#   양수 편차는 덜 기울어 직립에 가까운 것, 음수는 과하게 기울어진 것이다.
EAST_AXIS_Y0 = 48
EAST_AXIS_Y1 = 84
EAST_AXIS_MAX_EXTRA_WIDTH = 22  # 몸통 폭보다 이만큼 넘게 넓은 행은 제외
FAIL_AXIS_CENTER = 12.0         # 중심축 편차 절대값 (도)
FAIL_AXIS_EDGE = 10.0           # 좌우 가장자리 축 편차 절대값 (같은 방향)
WARN_AXIS_CENTER = 10.0
WARN_AXIS_EDGE = 8.0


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


def row_center_median(rows):
    """행별 좌우 끝 중심의 중앙값. 좁은 행(장식·끈)은 제외한다."""
    centers = []
    for bits in rows:
        if not bits:
            continue
        left = (bits & -bits).bit_length() - 1
        right = bits.bit_length() - 1
        if right - left >= 10 and popcount(bits) >= 8:
            centers.append((left + right) / 2.0)
    if not centers:
        return None
    return statistics.median(centers)


def front_offset(path, body_center, body_cx):
    """south/north 텍스처의 좌우 틀어짐 (행 중심 오프셋, 무게중심 오프셋).

    파일이 없거나 마스크가 비면 (None, None).
    """
    if not path or not Path(path).is_file():
        return None, None
    _size, rows = load_mask_128(path)
    center = row_center_median(rows)
    cx, _cy, area = mask_centroid(rows)
    if center is None or not area:
        return None, None
    return center - body_center, cx - body_cx


def front_level(offset, centroid_offset):
    """정·후면 한 방향의 좌우 틀어짐 판정. 두 지표가 같은 방향일 때만."""
    if offset is None or centroid_offset is None:
        return "OK"
    if offset * centroid_offset <= 0:
        return "OK"
    if abs(offset) >= FAIL_FRONT_OFFSET and \
            abs(centroid_offset) >= FAIL_FRONT_CENTROID:
        return "FAIL"
    if abs(offset) >= WARN_FRONT_OFFSET and \
            abs(centroid_offset) >= WARN_FRONT_CENTROID:
        return "WARN"
    return "OK"


def alpha_runs(bits):
    """한 행의 알파 구간 [(왼쪽 끝, 오른쪽 끝), ...] 목록."""
    runs = []
    start = prev = None
    b = bits
    while b:
        lsb = b & -b
        x = lsb.bit_length() - 1
        b ^= lsb
        if start is None:
            start = prev = x
        elif x > prev + 1:
            runs.append((start, prev))
            start = x
        prev = x
    if start is not None:
        runs.append((start, prev))
    return runs


def east_waist_metrics(rows, body_rows):
    """east 허리 구간 몸통 덩어리의 (왼쪽 끝, 중심, 오른쪽 끝) 오프셋.

    행마다 기준 체형 구간과 가장 많이 겹치는 알파 덩어리를 몸통으로
    보고, 그 좌우 끝과 중심의 기준 체형 대비 오프셋 중앙값을 낸다.
    떨어진 케이프·장식 덩어리는 제외되지만 몸통에 붙은 치마 뒷자락은
    포함되므로, 판정은 east_waist_level에서 좌우 끝을 같이 본다.
    허리 구간에 알파가 없으면 (None, None, None).
    """
    lefts = []
    centers = []
    rights = []
    for y in range(EAST_WAIST_Y0, EAST_WAIST_Y1):
        body_runs = alpha_runs(body_rows[y])
        cloth_runs = alpha_runs(rows[y])
        if not body_runs or not cloth_runs:
            continue
        body_left, body_right = body_runs[0]
        body_center = (body_left + body_right) / 2.0
        run = max(cloth_runs, key=lambda r: (
            min(r[1], body_right) - max(r[0], body_left) + 1,
            -abs((r[0] + r[1]) / 2.0 - body_center)))
        lefts.append(run[0] - body_left)
        centers.append((run[0] + run[1]) / 2.0 - body_center)
        rights.append(run[1] - body_right)
    if not centers:
        return None, None, None
    return (statistics.median(lefts), statistics.median(centers),
            statistics.median(rights))


def east_waist_level(left_offset, center_offset, right_offset):
    """측면 허리 중심 판정. 중심과 좌우 끝이 같은 방향일 때만."""
    if center_offset is None or left_offset is None or right_offset is None:
        return "OK"
    if left_offset * center_offset <= 0 or right_offset * center_offset <= 0:
        return "OK"
    if abs(center_offset) >= FAIL_EAST_WAIST_CENTER and \
            abs(left_offset) >= FAIL_EAST_WAIST_EDGE and \
            abs(right_offset) >= FAIL_EAST_WAIST_EDGE:
        return "FAIL"
    if abs(center_offset) >= WARN_EAST_WAIST_CENTER and \
            abs(left_offset) >= WARN_EAST_WAIST_EDGE and \
            abs(right_offset) >= WARN_EAST_WAIST_EDGE:
        return "WARN"
    return "OK"


def _axis_angle(points):
    """(y, x) 점들의 회귀 기울기를 각도(도)로. 점이 적으면 None."""
    if len(points) < 8:
        return None
    my = statistics.mean(pt[0] for pt in points)
    mx = statistics.mean(pt[1] for pt in points)
    denom = sum((pt[0] - my) ** 2 for pt in points)
    if not denom:
        return None
    slope = sum((pt[0] - my) * (pt[1] - mx) for pt in points) / denom
    return math.degrees(math.atan(slope))


def east_axis_metrics(rows, body_rows):
    """east 방향축 (왼쪽 편차, 오른쪽 편차, 중심 편차, 중심축 각도) 도.

    몸통 구간(y48..83)에서 행마다 기준 체형과 가장 많이 겹치는 알파
    덩어리를 몸통으로 보고, 그 좌우 끝(기준 체형 끝과의 차이)과 중심의
    y 대비 기울기 각도를 기준 체형의 같은 각도와 비교한다. 몸통보다
    22px 넘게 넓은 행은 케이프·큰 소매가 붙은 행이라 제외한다.
    계산할 행이 적으면 (None, None, None, None).
    """
    def collect(mask_rows):
        lefts, rights, centers = [], [], []
        for y in range(EAST_AXIS_Y0, EAST_AXIS_Y1):
            body_runs = alpha_runs(body_rows[y])
            cloth_runs = alpha_runs(mask_rows[y])
            if not body_runs or not cloth_runs:
                continue
            body_left, body_right = body_runs[0]
            body_center = (body_left + body_right) / 2.0
            run = max(cloth_runs, key=lambda r: (
                min(r[1], body_right) - max(r[0], body_left) + 1,
                -abs((r[0] + r[1]) / 2.0 - body_center)))
            if min(run[1], body_right) - max(run[0], body_left) + 1 < 3:
                continue
            if run[1] - run[0] + 1 > (body_right - body_left + 1) \
                    + EAST_AXIS_MAX_EXTRA_WIDTH:
                continue
            lefts.append((y, run[0] - body_left))
            rights.append((y, run[1] - body_right))
            centers.append((y, (run[0] + run[1]) / 2.0))
        return lefts, rights, centers

    body_lefts, body_rights, body_centers = collect(body_rows)
    lefts, rights, centers = collect(rows)
    angles = []
    for cloth_pts, body_pts in ((lefts, body_lefts), (rights, body_rights),
                                (centers, body_centers)):
        cloth_angle = _axis_angle(cloth_pts)
        body_angle = _axis_angle(body_pts)
        if cloth_angle is None or body_angle is None:
            return None, None, None, None
        angles.append(cloth_angle - body_angle)
    center_angle = _axis_angle(centers)
    return angles[0], angles[1], angles[2], center_angle


def east_axis_level(left_dev, right_dev, center_dev):
    """측면 방향축 판정. 중심과 좌우 가장자리 편차가 같은 방향일 때만."""
    if left_dev is None or right_dev is None or center_dev is None:
        return "OK"
    if left_dev * center_dev <= 0 or right_dev * center_dev <= 0:
        return "OK"
    if abs(center_dev) >= FAIL_AXIS_CENTER and \
            abs(left_dev) >= FAIL_AXIS_EDGE and \
            abs(right_dev) >= FAIL_AXIS_EDGE:
        return "FAIL"
    if abs(center_dev) >= WARN_AXIS_CENTER and \
            abs(left_dev) >= WARN_AXIS_EDGE and \
            abs(right_dev) >= WARN_AXIS_EDGE:
        return "WARN"
    return "OK"


def central_run_widths(rows):
    """행별 중앙 덩어리 폭. 중심 x=63을 포함하거나 가장 가까운 구간."""
    widths = []
    for bits in rows:
        if not bits:
            widths.append(0)
            continue
        runs = []
        start = prev = None
        b = bits
        while b:
            lsb = b & -b
            x = lsb.bit_length() - 1
            b ^= lsb
            if start is None:
                start = prev = x
            elif x > prev + 1:
                runs.append((start, prev))
                start = x
            prev = x
        runs.append((start, prev))
        run = min(runs, key=lambda r: 0 if r[0] <= 63 <= r[1]
                  else min(abs(r[0] - 63), abs(r[1] - 63)))
        widths.append(run[1] - run[0] + 1)
    return widths


def waist_metrics(path):
    """south/north 텍스처의 (허리 최소 폭, 그 y, 조임 비율).

    파일이 없거나 마스크가 비면 (None, None, None).
    """
    if not path or not Path(path).is_file():
        return None, None, None
    _size, rows = load_mask_128(path)
    if not mask_area(rows):
        return None, None, None
    widths = central_run_widths(rows)
    smooth = [statistics.median(widths[max(0, y - 1):y + 2])
              for y in range(CANVAS)]
    chest = statistics.median(smooth[62:69])
    skirt = statistics.median(smooth[88:95])
    seg = smooth[72:87]
    waist = min(seg)
    waist_y = 72 + seg.index(waist)
    base = min(chest, skirt)
    pinch = waist / base if base > 0 else None
    return waist, waist_y, pinch


def waist_level(waist, pinch):
    """정·후면 한 방향의 허리 가늘음 판정. 폭과 조임 비율을 같이 본다."""
    if waist is None or pinch is None:
        return "OK"
    if waist <= FAIL_WAIST_WIDTH and pinch <= FAIL_WAIST_PINCH:
        return "FAIL"
    if waist <= WARN_WAIST_WIDTH and pinch <= WARN_WAIST_PINCH:
        return "WARN"
    return "OK"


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


def flip_metrics(rows, body_rows, body_area, coverage, excess):
    """east 좌우 반전 의심 지표 (반전 덮임 개선폭%p, 반전 초과율 감소%p).

    east 마스크를 캔버스 중심 기준으로 좌우 반전하고 시계 방향
    FLIP_ROTATE_DEG만큼 돌린 마스크를 같은 위치에서 기준 체형과
    비교한다. 좌우 반대로 만들어 회전시킨 측면은 이 역변환에서
    덮임률이 오르고 초과율이 준다. Pillow 없이 마스크만으로 계산한다.
    """
    theta = math.radians(FLIP_ROTATE_DEG)
    cos_t, sin_t = math.cos(theta), math.sin(theta)
    cx, cy = (CANVAS - 1) / 2.0, 80.0
    flipped = []
    for y in range(CANVAS):
        bits = 0
        for x in range(CANVAS):
            # 출력 픽셀을 반시계 방향으로 되돌려 반전 전 좌표를 찾는다.
            dx, dy = x - cx, y - cy
            mx = cx + dx * cos_t + dy * sin_t
            my = cy - dx * sin_t + dy * cos_t
            sx = int(round((CANVAS - 1) - mx))
            sy = int(round(my))
            if 0 <= sx < CANVAS and 0 <= sy < CANVAS and \
                    (rows[sy] >> sx) & 1:
                bits |= 1 << x
        flipped.append(bits)
    area = mask_area(flipped)
    overlap = mask_overlap(flipped, body_rows)
    flip_cov = overlap / body_area * 100.0 if body_area else 0.0
    flip_excess = (area - overlap) / area * 100.0 if area else 0.0
    return flip_cov - coverage, excess - flip_excess


def flip_level(cov_gain, excess_drop):
    """측면 좌우 반전 판정. 덮임 개선과 초과율 감소가 같이 클 때만."""
    if cov_gain >= FAIL_FLIP_COV_GAIN and \
            excess_drop >= FAIL_FLIP_EXCESS_DROP:
        return "FAIL"
    if cov_gain >= WARN_FLIP_COV_GAIN and \
            excess_drop >= WARN_FLIP_EXCESS_DROP:
        return "WARN"
    return "OK"


# ---------------------------------------------------------------- 예외 목록

def eye_coverage(rows, boxes):
    """눈 영역 상자별 알파 덮임률(%) 목록."""
    out = []
    for x0, y0, x1, y1 in boxes:
        mask = ((1 << (x1 - x0)) - 1) << x0
        covered = sum(popcount(rows[y] & mask) for y in range(y0, y1))
        out.append(covered / float((x1 - x0) * (y1 - y0)) * 100.0)
    return out


def eye_level(worst):
    if worst is None:
        return "OK"
    if worst >= FAIL_EYE_COVERAGE:
        return "FAIL"
    if worst >= WARN_EYE_COVERAGE:
        return "WARN"
    return "OK"


def inspect_headwear_eye(south_path):
    """모자류 south/east 텍스처의 눈 가림 검사. 파일이 없으면 None."""
    name = south_path.name[:-len("_south.png")]
    result = {"name": name, "path": str(south_path)}
    worst = None
    reasons = []
    for direction in ("south", "east"):
        path = south_path.with_name("%s_%s.png" % (name, direction))
        coverages = []
        if path.is_file():
            _size, rows = load_mask_128(path)
            coverages = eye_coverage(rows, EYE_BOXES[direction])
        for i, cov in enumerate(coverages):
            key = "%s_eye%d_coverage" % (direction, i + 1)
            result[key] = round(cov, 2)
            if worst is None or cov > worst:
                worst = cov
        result["%s_eye_coverage" % direction] = \
            round(max(coverages), 2) if coverages else ""
        if coverages and max(coverages) >= WARN_EYE_COVERAGE:
            label = "정면" if direction == "south" else "측면"
            reasons.append("%s 눈 가림 %.1f%%" % (label, max(coverages)))
    result["eye_coverage"] = round(worst, 2) if worst is not None else ""
    result["eye_level"] = eye_level(worst)
    result["reasons"] = "; ".join(reasons)
    return result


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
            upper_rows, upper_area, lower_rows, lower_area, exceptions=None,
            front_bodies=None):
    # front_bodies: {"south": (행 중심 중앙값, 무게중심 x), "north": (...)}
    # 없으면 정·후면 좌우 검사를 건너뛴다.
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

    # 측면 좌우 반전: 뒤집어 돌리면 체형을 더 잘 덮는 측면은
    # 좌우 반대로 만들어 회전시킨 것이다.
    flip_cov_gain, flip_excess_drop = flip_metrics(
        rows, body_rows, body_area, coverage, excess)
    flip_worst = flip_level(flip_cov_gain, flip_excess_drop)
    if flip_worst != "OK":
        reasons.append("측면 좌우 반전 의심 (뒤집어 돌리면 덮임 %+.1f%%p, "
                       "초과율 %+.1f%%p)"
                       % (flip_cov_gain, -flip_excess_drop))

    # 측면 허리 중심: east 판정이므로 예외 목록이 적용된다.
    east_waist_left, east_waist_center, east_waist_right = \
        east_waist_metrics(rows, body_rows)
    east_waist_lvl = east_waist_level(
        east_waist_left, east_waist_center, east_waist_right)
    if east_waist_lvl != "OK":
        reasons.append(
            "측면 허리 중심 %+.1fpx (좌우 끝 %+.1f/%+.1fpx)"
            % (east_waist_center, east_waist_left, east_waist_right))
        if east_waist_lvl == "FAIL":
            level = "FAIL"
        elif level == "OK":
            level = "WARN"

    # 측면 방향축: east 판정이므로 예외 목록이 적용된다.
    axis_left, axis_right, axis_center, axis_angle = \
        east_axis_metrics(rows, body_rows)
    axis_lvl = east_axis_level(axis_left, axis_right, axis_center)
    if axis_lvl != "OK":
        tilt = "덜 기울어짐(직립에 가까움)" if axis_center > 0 \
            else "과하게 기울어짐"
        reasons.append(
            "측면 방향축 편차 %+.1f도 %s (축 %+.1f도, 좌우 가장자리 "
            "%+.1f/%+.1f도)" % (axis_center, tilt, axis_angle,
                                axis_left, axis_right))
        if axis_lvl == "FAIL":
            level = "FAIL"
        elif level == "OK":
            level = "WARN"

    # 정·후면(south/north) 좌우 틀어짐: east 파일 옆의 같은 이름 파일로 본다.
    name = cloth_path.name.replace("_Thin_east.png", "")
    front = {}
    front_worst = "OK"
    waist = {}
    waist_worst = "OK"
    for direction in ("south", "north"):
        offset = centroid_offset = None
        sibling = cloth_path.with_name(
            "%s_Thin_%s.png" % (name, direction))
        if front_bodies and direction in front_bodies:
            body_center, front_body_cx = front_bodies[direction]
            offset, centroid_offset = front_offset(
                sibling, body_center, front_body_cx)
        front[direction] = (offset, centroid_offset)
        # 허리 가늘음: 기준 체형 파일 없이도 본다 (통나무 폭 상수 기준).
        waist_width, waist_y, pinch = waist_metrics(sibling)
        waist[direction] = (waist_width, waist_y, pinch)
        wlvl = waist_level(waist_width, pinch)
        if wlvl != "OK":
            label = "정면" if direction == "south" else "후면"
            reasons.append(
                "%s 허리 가늘음 %.0fpx (y%d, 통나무 몸통 %.0fpx, "
                "조임 비율 %.2f)" % (label, waist_width, waist_y,
                                      WAIST_BODY_WIDTH, pinch))
            if wlvl == "FAIL":
                waist_worst = "FAIL"
            elif waist_worst == "OK":
                waist_worst = "WARN"
        lvl = front_level(offset, centroid_offset)
        if lvl != "OK":
            label = "정면" if direction == "south" else "후면"
            reasons.append("%s 좌우 틀어짐 %+.1fpx (무게중심 %+.1fpx)"
                           % (label, offset, centroid_offset))
            if lvl == "FAIL":
                front_worst = "FAIL"
            elif front_worst == "OK":
                front_worst = "WARN"

    exception_note = (exceptions or {}).get(name)
    original_level = level
    if exception_note is not None:
        level = "EXCEPTION"
        reasons.append("보정 완료/예외" + (": " + exception_note if exception_note else ""))
    # 예외 목록은 east 판정만 면제한다. 정·후면 틀어짐·허리·측면
    # 좌우 반전은 그대로 판정한다.
    if front_worst == "FAIL" or waist_worst == "FAIL" or \
            flip_worst == "FAIL":
        level = "FAIL"
    elif (front_worst == "WARN" or waist_worst == "WARN" or
            flip_worst == "WARN") and level in ("OK", "EXCEPTION"):
        level = "WARN"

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
        "east_waist_left_offset": round(east_waist_left, 2)
            if east_waist_left is not None else "",
        "east_waist_center_offset": round(east_waist_center, 2)
            if east_waist_center is not None else "",
        "east_waist_right_offset": round(east_waist_right, 2)
            if east_waist_right is not None else "",
        "east_waist_level": east_waist_lvl,
        "east_axis_left_dev": round(axis_left, 2)
            if axis_left is not None else "",
        "east_axis_right_dev": round(axis_right, 2)
            if axis_right is not None else "",
        "east_axis_center_dev": round(axis_center, 2)
            if axis_center is not None else "",
        "east_axis_angle": round(axis_angle, 2)
            if axis_angle is not None else "",
        "east_axis_level": axis_lvl,
        "south_offset": round(front["south"][0], 2)
            if front["south"][0] is not None else "",
        "south_centroid_offset": round(front["south"][1], 2)
            if front["south"][1] is not None else "",
        "north_offset": round(front["north"][0], 2)
            if front["north"][0] is not None else "",
        "north_centroid_offset": round(front["north"][1], 2)
            if front["north"][1] is not None else "",
        "front_level": front_worst,
        "south_waist_width": waist["south"][0]
            if waist["south"][0] is not None else "",
        "south_waist_y": waist["south"][1]
            if waist["south"][1] is not None else "",
        "south_waist_pinch": round(waist["south"][2], 2)
            if waist["south"][2] is not None else "",
        "north_waist_width": waist["north"][0]
            if waist["north"][0] is not None else "",
        "north_waist_y": waist["north"][1]
            if waist["north"][1] is not None else "",
        "north_waist_pinch": round(waist["north"][2], 2)
            if waist["north"][2] is not None else "",
        "waist_level": waist_worst,
        "flip_cov_gain": round(flip_cov_gain, 2),
        "flip_excess_drop": round(flip_excess_drop, 2),
        "flip_level": flip_worst,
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


def _fmt_offset(value):
    return "%+.1f" % value if isinstance(value, (int, float)) else "-"


def _fmt_waist(value):
    return "%.0f" % value if isinstance(value, (int, float)) else "-"


def fmt_row(r):
    return ("| %s | %s | %.1f | %.1f | %.1f | %.1f | %+.1f | %+.1f | "
            "%.1f (%+d,%+d) | %s | %s | %s/%s | %s/%s | %s |" % (
                r["name"], r["level"], r["coverage"], r["upper_coverage"],
                r["lower_coverage"], r["excess"], r["dx"], r["dy"],
                r["best_coverage"], r["best_dx"], r["best_dy"],
                _fmt_offset(r.get("east_waist_center_offset")),
                _fmt_offset(r.get("east_axis_center_dev")),
                _fmt_offset(r.get("south_offset")),
                _fmt_offset(r.get("north_offset")),
                _fmt_waist(r.get("south_waist_width")),
                _fmt_waist(r.get("north_waist_width")),
                r["reasons"] or "-"))


TABLE_HEAD = ("| 이름 | 판정 | 덮임률% | 상체% | 하체% | 초과율% | dx | dy | "
              "최적 이동 후 덮임률% (dx,dy) | 측면 허리 중심px | "
              "측면 축 편차도 | 정면/후면 좌우px | 정면/후면 허리px | 사유 |\n"
              "|---|---|---:|---:|---:|---:|---:|---:|---|---|---|---|---|---|\n")


def write_report(results, out_md, body_path, headwear_results=None):
    fails = [r for r in results if r["level"] == "FAIL"]
    warns = [r for r in results if r["level"] == "WARN"]
    oks = [r for r in results if r["level"] == "OK"]
    exceptions = [r for r in results if r["level"] == "EXCEPTION"]
    active = [r for r in results if r["level"] != "EXCEPTION"]
    overfits = sorted((r for r in active if r["overfit"]),
                      key=lambda r: -r["excess"])
    lines = []
    lines.append("# 측면(east) 정렬·허리 중심·방향축·좌우 반전 + 정·후면 좌우 틀어짐·허리 가늘음 검사 보고서")
    lines.append("")
    lines.append("- 기준 체형: `%s`" % body_path)
    lines.append("- 검사 대상: 의상 east 텍스처 %d종 (128 좌표 정규화)" % len(results))
    lines.append("- 판정: FAIL %d / WARN %d / OK %d / 오버핏 %d / 보정 완료·예외 %d"
                 % (len(fails), len(warns), len(oks), len(overfits),
                    len(exceptions)))
    if headwear_results is not None:
        eye_fails = [r for r in headwear_results if r["eye_level"] == "FAIL"]
        eye_warns = [r for r in headwear_results if r["eye_level"] == "WARN"]
        lines.append("- 모자 눈 가림: 모자류 %d종 중 FAIL %d / WARN %d"
                     % (len(headwear_results), len(eye_fails),
                        len(eye_warns)))
    lines.append("")
    lines.append("## 지표 분포")
    lines.append("")
    lines.append("| 지표 | 최소 | 5% | 중앙값 | 95% | 최대 |")
    lines.append("|---|---:|---:|---:|---:|---:|")
    for key, label in [("coverage", "덮임률%"), ("upper_coverage", "상체 덮임률%"),
                       ("lower_coverage", "하체 덮임률%"), ("excess", "초과율%"),
                       ("dx", "중심 dx"), ("dy", "중심 dy"), ("gain", "이동 개선폭%p"),
                       ("east_waist_center_offset", "측면 허리 중심 오프셋px"),
                       ("east_axis_center_dev", "측면 방향축 편차도"),
                       ("flip_cov_gain", "측면 반전 덮임 개선폭%p"),
                       ("south_offset", "정면 좌우 오프셋px"),
                       ("north_offset", "후면 좌우 오프셋px"),
                       ("south_waist_width", "정면 허리 최소 폭px"),
                       ("north_waist_width", "후면 허리 최소 폭px")]:
        vals = [r[key] for r in results
                if isinstance(r.get(key), (int, float))]
        if not vals:
            continue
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
    lines.append("- 측면 허리 중심 FAIL: 허리 구간(y%d..%d) 몸통 덩어리 중심 "
                 "오프셋 절대값 >= %.1fpx 이고 좌우 끝 오프셋 절대값이 "
                 "각각 >= %.1fpx (같은 방향). WARN: >= %.1fpx 이고 "
                 ">= %.1fpx. 양수면 오른쪽, 음수면 왼쪽으로 어긋난 "
                 "것이다. 케이프·꼬리·치마 뒷자락만 길어 중심만 치우친 "
                 "디자인은 좌우 끝 조건에서 걸러진다."
                 % (EAST_WAIST_Y0, EAST_WAIST_Y1 - 1,
                    FAIL_EAST_WAIST_CENTER, FAIL_EAST_WAIST_EDGE,
                    WARN_EAST_WAIST_CENTER, WARN_EAST_WAIST_EDGE))
    lines.append("- 측면 방향축 FAIL: 몸통 구간(y%d..%d) 중심축 편차 "
                 "절대값 >= %.0f도 이고 좌우 가장자리 축 편차 절대값이 "
                 "각각 >= %.0f도 (같은 방향). WARN: >= %.0f도 이고 "
                 ">= %.0f도. 기준 체형 축은 약 -14도이며, 양수 편차는 "
                 "덜 기울어 직립에 가까운 것, 음수는 과하게 기울어진 "
                 "것이다. 케이프·치마 뒷자락만 길어 한쪽 가장자리만 "
                 "치우친 디자인은 좌우 가장자리 조건에서 걸러진다."
                 % (EAST_AXIS_Y0, EAST_AXIS_Y1 - 1,
                    FAIL_AXIS_CENTER, FAIL_AXIS_EDGE,
                    WARN_AXIS_CENTER, WARN_AXIS_EDGE))
    lines.append("- 정·후면 좌우 틀어짐 FAIL: 행 중심 오프셋 절대값 >= %.1fpx "
                 "이고 무게중심 오프셋 절대값 >= %.1fpx (같은 방향). "
                 "WARN: >= %.1fpx 이고 >= %.1fpx. 양수면 오른쪽으로 틀어진 "
                 "것이다. 예외 목록은 이 판정을 면제하지 않는다."
                 % (FAIL_FRONT_OFFSET, FAIL_FRONT_CENTROID,
                    WARN_FRONT_OFFSET, WARN_FRONT_CENTROID))
    lines.append("- 정·후면 허리 가늘음 FAIL: 허리 구간(y72..86) 중앙 덩어리 "
                 "최소 폭 <= %.0fpx 이고 조임 비율 <= %.2f. WARN: <= %.0fpx "
                 "이고 <= %.2f. 기준 체형 몸통은 허리 곡선 없는 통나무로 "
                 "폭 %.0fpx가 일정하므로, 그보다 한참 가는 허리는 인간처럼 "
                 "조인 것이다. 예외 목록은 이 판정을 면제하지 않는다."
                 % (FAIL_WAIST_WIDTH, FAIL_WAIST_PINCH,
                    WARN_WAIST_WIDTH, WARN_WAIST_PINCH, WAIST_BODY_WIDTH))
    lines.append("- 측면 좌우 반전 FAIL: east를 좌우 반전 + 시계 방향 "
                 "%.0f도 회전한 마스크의 고정 위치 덮임 개선폭 >= %.1f%%p "
                 "이고 초과율 감소 >= %.1f%%p. WARN: >= %.1f%%p 이고 "
                 ">= %.1f%%p. 정상 측면은 역변환하면 덮임이 크게 나빠지므로 "
                 "(기존 153종 중앙값 -10.4%%p), 뒤집어 돌릴수록 체형에 "
                 "맞는 측면은 좌우 반대로 만들어 회전시킨 것이다. "
                 "예외 목록은 이 판정을 면제하지 않는다."
                 % (FLIP_ROTATE_DEG, FAIL_FLIP_COV_GAIN,
                    FAIL_FLIP_EXCESS_DROP, WARN_FLIP_COV_GAIN,
                    WARN_FLIP_EXCESS_DROP))
    lines.append("- 모자 눈 가림 FAIL: 눈 영역(south x51..58·x69..76, "
                 "east x70..77, y66..72) 중 가장 많이 가려진 눈의 모자 "
                 "알파 덮임률 >= %.0f%%. WARN: >= %.0f%%. 모자 챙·리본 "
                 "끝이 눈 위로 내려온 것이다. 예외 목록은 이 판정을 "
                 "면제하지 않는다."
                 % (FAIL_EYE_COVERAGE, WARN_EYE_COVERAGE))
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
    lines.append("## 측면 허리 중심 어긋남 큰 순 (상위 30)")
    lines.append("")
    lines.append(TABLE_HEAD.rstrip("\n"))

    def _east_waist_abs(r):
        value = r.get("east_waist_center_offset")
        return abs(value) if isinstance(value, (int, float)) else 0.0

    for r in sorted(results, key=lambda r: -_east_waist_abs(r))[:30]:
        lines.append(fmt_row(r))
    lines.append("")
    lines.append("## 측면 방향축 어긋남 큰 순 (상위 30)")
    lines.append("")
    lines.append(TABLE_HEAD.rstrip("\n"))

    def _axis_abs(r):
        value = r.get("east_axis_center_dev")
        return abs(value) if isinstance(value, (int, float)) else 0.0

    for r in sorted(results, key=lambda r: -_axis_abs(r))[:30]:
        lines.append(fmt_row(r))
    lines.append("")
    lines.append("## 정·후면 좌우 틀어짐 큰 순 (상위 30)")
    lines.append("")
    lines.append(TABLE_HEAD.rstrip("\n"))

    def _front_abs(r):
        vals = [abs(r[k]) for k in ("south_offset", "north_offset")
                if isinstance(r.get(k), (int, float))]
        return max(vals) if vals else 0.0

    for r in sorted(results, key=lambda r: -_front_abs(r))[:30]:
        lines.append(fmt_row(r))
    lines.append("")
    lines.append("## 정·후면 허리 가늘은 순 (상위 30)")
    lines.append("")
    lines.append(TABLE_HEAD.rstrip("\n"))

    def _waist_min(r):
        vals = [r[k] for k in ("south_waist_width", "north_waist_width")
                if isinstance(r.get(k), (int, float))]
        return min(vals) if vals else 999.0

    for r in sorted(results, key=_waist_min)[:30]:
        lines.append(fmt_row(r))
    lines.append("")
    lines.append("## 측면 좌우 반전 의심 큰 순 (상위 30)")
    lines.append("")
    lines.append(TABLE_HEAD.rstrip("\n"))
    for r in sorted(results,
                    key=lambda r: -r.get("flip_cov_gain", -999))[:30]:
        lines.append(fmt_row(r))
    lines.append("")
    if headwear_results is not None:
        lines.append("## 모자 눈 가림 큰 순 (상위 30)")
        lines.append("")
        lines.append("| 이름 | 판정 | 정면 눈 덮임률% | 측면 눈 덮임률% | 사유 |")
        lines.append("|---|---|---:|---:|---|")
        for r in sorted(headwear_results,
                        key=lambda r: -(r["eye_coverage"]
                                        if isinstance(r["eye_coverage"],
                                                      (int, float)) else 0.0))[:30]:
            lines.append("| %s | %s | %s | %s | %s |" % (
                r["name"], r["eye_level"],
                ("%.1f" % r["south_eye_coverage"])
                if isinstance(r["south_eye_coverage"], (int, float)) else "-",
                ("%.1f" % r["east_eye_coverage"])
                if isinstance(r["east_eye_coverage"], (int, float)) else "-",
                r["reasons"] or "-"))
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
    ap.add_argument("--body-south", default=None,
                    help="기준 체형 south PNG 경로 (정면 좌우 검사)")
    ap.add_argument("--body-north", default=None,
                    help="기준 체형 north PNG 경로 (후면 좌우 검사)")
    ap.add_argument("--apparel-dir", default=None, help="의상 텍스처 폴더")
    ap.add_argument("--out-md", default=None, help="보고서 .md 경로")
    ap.add_argument("--out-csv", default=None, help="결과 .csv 경로")
    ap.add_argument("--exceptions", default=None,
                    help="예외 목록 .txt 경로 (기본: 스크립트 옆 east_alignment_exceptions.txt)")
    args = ap.parse_args(argv)

    root = Path(args.root)
    body_path = Path(args.body) if args.body else \
        root / "docs" / "body-reference" / "Naked_Thin_east.png"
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

    # 정·후면 좌우 검사 기준 체형. 파일이 없으면 그 방향은 건너뛴다.
    front_bodies = {}
    for direction, arg_path in (("south", args.body_south),
                                ("north", args.body_north)):
        path = Path(arg_path) if arg_path else \
            root / "docs" / "body-reference" / ("Naked_Thin_%s.png" % direction)
        if path.is_file():
            _s, rows = load_mask_128(path)
            center = row_center_median(rows)
            cx, _cy, _area = mask_centroid(rows)
            if center is not None:
                front_bodies[direction] = (center, cx)

    targets = sorted(apparel_dir.rglob("*_Thin_east.png"))
    results = []
    errors = []
    for path in targets:
        try:
            results.append(inspect(path, body_rows, body_area, body_cx, body_cy,
                                   upper_rows, upper_area, lower_rows, lower_area,
                                   exceptions, front_bodies))
        except Exception as exc:  # 개별 파일 오류는 건너뛰고 보고
            errors.append("%s: %s" % (path, exc))

    if not results:
        print("검사할 east 텍스처가 없습니다.")
        return 1

    # 모자 눈 가림: _Thin_ 접미사 없는 south 텍스처 중 east 짝이 있고
    # _Thin_south 짝이 없는 것을 모자류로 본다.
    headwear_results = []
    for path in sorted(apparel_dir.rglob("*_south.png")):
        if path.name.endswith("_Thin_south.png"):
            continue
        name = path.name[:-len("_south.png")]
        if not path.with_name("%s_east.png" % name).is_file():
            continue
        if path.with_name("%s_Thin_south.png" % name).is_file():
            continue
        try:
            headwear_results.append(inspect_headwear_eye(path))
        except Exception as exc:
            errors.append("%s: %s" % (path, exc))

    write_report(results, out_md, body_path, headwear_results)
    with open(out_csv, "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=[
            "name", "level", "original_level", "exception", "exception_note", "overfit", "width", "height", "area", "coverage",
            "upper_coverage", "lower_coverage", "excess", "dx", "dy",
            "best_coverage", "best_dx", "best_dy", "gain",
            "east_waist_left_offset", "east_waist_center_offset",
            "east_waist_right_offset", "east_waist_level",
            "east_axis_left_dev", "east_axis_right_dev",
            "east_axis_center_dev", "east_axis_angle", "east_axis_level",
            "south_offset", "south_centroid_offset",
            "north_offset", "north_centroid_offset", "front_level",
            "south_waist_width", "south_waist_y", "south_waist_pinch",
            "north_waist_width", "north_waist_y", "north_waist_pinch",
            "waist_level", "flip_cov_gain", "flip_excess_drop",
            "flip_level", "reasons", "path"])
        writer.writeheader()
        for r in sorted(results, key=lambda r: r["coverage"]):
            writer.writerow({k: r[k] for k in writer.fieldnames})
    eye_csv = out_csv.with_name("headwear_eye_results.csv")
    with open(eye_csv, "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=[
            "name", "eye_level", "eye_coverage",
            "south_eye_coverage", "south_eye1_coverage",
            "south_eye2_coverage", "east_eye_coverage",
            "east_eye1_coverage", "reasons", "path"])
        writer.writeheader()
        for r in sorted(headwear_results,
                        key=lambda r: -(r["eye_coverage"]
                                        if isinstance(r["eye_coverage"],
                                                      (int, float)) else 0.0)):
            writer.writerow({k: r.get(k, "") for k in writer.fieldnames})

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
    east_waist_bad = [r for r in results
                      if r.get("east_waist_level") in ("FAIL", "WARN")]
    print("측면 허리 중심 어긋남: FAIL %d / WARN %d"
          % (sum(1 for r in east_waist_bad
                 if r["east_waist_level"] == "FAIL"),
             sum(1 for r in east_waist_bad
                 if r["east_waist_level"] == "WARN")))
    for r in sorted(east_waist_bad, key=lambda r: r["name"]):
        print("  %-40s 허리 중심 %spx (좌우 끝 %s/%spx) %s"
              % (r["name"], _fmt_offset(r.get("east_waist_center_offset")),
                 _fmt_offset(r.get("east_waist_left_offset")),
                 _fmt_offset(r.get("east_waist_right_offset")),
                 r["east_waist_level"]))
    axis_bad = [r for r in results
                if r.get("east_axis_level") in ("FAIL", "WARN")]
    print("측면 방향축 어긋남: FAIL %d / WARN %d"
          % (sum(1 for r in axis_bad if r["east_axis_level"] == "FAIL"),
             sum(1 for r in axis_bad if r["east_axis_level"] == "WARN")))
    for r in sorted(axis_bad, key=lambda r: r["name"]):
        print("  %-40s 축 편차 %s도 (축 %s도, 좌우 가장자리 %s/%s도) %s"
              % (r["name"], _fmt_offset(r.get("east_axis_center_dev")),
                 _fmt_offset(r.get("east_axis_angle")),
                 _fmt_offset(r.get("east_axis_left_dev")),
                 _fmt_offset(r.get("east_axis_right_dev")),
                 r["east_axis_level"]))
    front_bad = [r for r in results if r.get("front_level") in ("FAIL", "WARN")]
    print("정·후면 좌우 틀어짐: FAIL %d / WARN %d"
          % (sum(1 for r in front_bad if r["front_level"] == "FAIL"),
             sum(1 for r in front_bad if r["front_level"] == "WARN")))
    for r in sorted(front_bad, key=lambda r: r["name"]):
        print("  %-40s 정면 %s 후면 %s %s"
              % (r["name"], _fmt_offset(r.get("south_offset")),
                 _fmt_offset(r.get("north_offset")), r["front_level"]))
    waist_bad = [r for r in results if r.get("waist_level") in ("FAIL", "WARN")]
    print("정·후면 허리 가늘음: FAIL %d / WARN %d"
          % (sum(1 for r in waist_bad if r["waist_level"] == "FAIL"),
             sum(1 for r in waist_bad if r["waist_level"] == "WARN")))
    for r in sorted(waist_bad, key=lambda r: r["name"]):
        print("  %-40s 정면 허리 %spx 후면 허리 %spx %s"
              % (r["name"], _fmt_waist(r.get("south_waist_width")),
                 _fmt_waist(r.get("north_waist_width")), r["waist_level"]))
    flip_bad = [r for r in results if r.get("flip_level") in ("FAIL", "WARN")]
    print("측면 좌우 반전 의심: FAIL %d / WARN %d"
          % (sum(1 for r in flip_bad if r["flip_level"] == "FAIL"),
             sum(1 for r in flip_bad if r["flip_level"] == "WARN")))
    for r in sorted(flip_bad, key=lambda r: -r["flip_cov_gain"]):
        print("  %-40s 반전 덮임 개선 %+.1f%%p 초과율 감소 %.1f%%p %s"
              % (r["name"], r["flip_cov_gain"], r["flip_excess_drop"],
                 r["flip_level"]))
    eye_bad = [r for r in headwear_results
               if r.get("eye_level") in ("FAIL", "WARN")]
    print("모자 눈 가림: 모자류 %d종 중 FAIL %d / WARN %d"
          % (len(headwear_results),
             sum(1 for r in eye_bad if r["eye_level"] == "FAIL"),
             sum(1 for r in eye_bad if r["eye_level"] == "WARN")))
    for r in sorted(eye_bad, key=lambda r: r["name"]):
        print("  %-40s 정면 눈 %s%% 측면 눈 %s%% %s"
              % (r["name"],
                 ("%.1f" % r["south_eye_coverage"])
                 if isinstance(r["south_eye_coverage"], (int, float)) else "-",
                 ("%.1f" % r["east_eye_coverage"])
                 if isinstance(r["east_eye_coverage"], (int, float)) else "-",
                 r["eye_level"]))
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
    print("모자 눈 가림 CSV: %s" % eye_csv)
    for err in errors:
        print("오류: %s" % err)
    return 0


if __name__ == "__main__":
    sys.exit(main())
