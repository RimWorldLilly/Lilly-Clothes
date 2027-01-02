#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
review_tool.py - Lilly-Clothes 판정/편집 도구

판정 안 된 항목과 새로 만든 항목은 본 모드 폴더가 아니라 옆 폴더
"Lilly-Clothes bak" 에 둔다. 이 도구는 bak의 항목을 하나씩 보여주며
판정하고, S(통과/성공)인 것만 Lilly-Clothes 본 폴더로 옮긴다.
새 항목을 만들 때도 bak 쪽 같은 상대 경로(Textures/Defs/docs/previews/
Languages)에 넣으면 큐에 자동으로 들어온다. bak에는 About.xml을 두지
않는다(게임이 중복 모드로 읽지 않게).

기존 본 폴더의 미판정 항목 일괄 이동:
  py -3 tools\review_tool.py --migrate   (미리보기 후 YES 입력)
완성된 프리뷰 이미지를 보여주는 게 아니라, 몸/얼굴 기준 png를 고정해 두고
그 위에 옷/헤어/장비 텍스처를 실시간으로 합성해서 보여준다.
위 절반: 몸/머리 뒤 불투명, 아이템 앞 불투명 (아이템 우선)
아래 절반: 아이템 뒤 불투명, 몸/머리 앞 반투명 25% (몸 우선, 맞춤 확인용)
위/아래는 같은 편집값으로 연동된다.

키 (모드별):
  [공통]
  1/2/3    정면(south)/후면(north)/측면(east) 선택
  R        다시 만들기: 원본 재참조해 새로 만들 항목으로 표시하고 다음 항목으로.
           bak에 그대로 두고 tools/remake_queue.txt 에 기록되며, 다시 만들기
           전까지 판정 큐에서 빠진다. 다시 만든 뒤에는
           py -3 tools\review_tool.py --clear-remake <이름> 으로 큐에 되돌린다.
  Q        지시 입력: 입력창에 지시를 적으면 처리하고 다음 항목으로 넘어간다.
           바로 처리 가능한 지시(예: "정면 가로 10% 줄여",
           "측면 오른쪽 3px", "측면 시계방향 3도 기울여", "전후면 좌우 절반",
           "통과", "삭제", "다시 만들어")는 즉시 반영하고, 그 외 지시
           (예: "팔까지 그려", "좌우 두께 좁게 다시그려")는
           tools/instruction_queue.txt 에 기록해 두고 다음 항목으로 넘어간다.
           기록된 지시는 처리 후
           py -3 tools\review_tool.py --clear-instruction <이름> 으로
           판정 큐에 되돌린다. Z로 지시 기록도 복원할 수 있다.
  E        샘플 헤어(Matriarch) 표시/숨김 토글. (Tab도 동작) 옷은 샘플 헤어를
           옷 위에, 모자는 샘플 헤어 위에 그려서 보여준다. 헤어 항목
           판정 때는 후보 헤어 자체를 숨겼다 보여준다. 샘플 헤어는
           화면 합성에만 쓰고 저장되는 프리뷰에는 넣지 않는다.
  Ctrl+F   이름으로 다시 편집: 왼쪽 위 입력칸에 영문 항목명(예:
           OffShoulderMaidHeaddress)이나 한국어명(예: 오프숄더 메이드
           헤드드레스, 일부만/초성만도 가능)을 입력하고 Enter를 누르면, 판정
           큐에 없는 본 폴더 통과 항목이나 bak의 다시 만들기/지시 대기
           항목도 바로 열어 편집한다. 일부만 입력하면 후보 목록이 뜨고,
           더블클릭이나 Enter로 고른다. 같은 이름이 본/bak 둘 다 있으면
           목록에서 어느 쪽인지 골라야 한다. 다시 편집 중 W는 그 자리에
           반영하고 머무르며, S는 반영 후 판정 큐로 돌아가고(본 폴더
           항목은 이동/개수 변경 없음, bak 항목은 통과 처리), ESC는
           반영 없이 판정 큐로 돌아간다.
  O        설정창: 유사도 해시 크기, 검사 거리값(기준 이내 비율),
           헤어 투명도와 바디 투명도를 각각 바꿔
           tools/review_settings.json 에 저장한다. 다음 실행 때도
           저장된 값을 쓴다. 투명도는 화면 합성에만 적용되고 저장되는
           프리뷰에는 적용되지 않는다 (0% 불투명, 100% 완전 투명).
           헤어 투명도는 샘플 헤어와 헤어 항목에, 바디 투명도는
           몸/얼굴 기준 png에 적용된다. 아래 절반의 기존 몸 반투명
           25%에는 바디 투명도가 추가로 곱해진다.
           해시 캐시는 크기별로 따로 보관되므로, 예전 크기로
           되돌리면 그때 캐시를 다시 쓴다.
  [판정 모드]
  S        통과/성공: 반영 전에 본 폴더 기존 항목(같은 종류)과 이미지
           해시로 비교해, 기준 이내로 비슷한 항목이 있으면 그 프리뷰를
           전부 보여주고 반영 여부를 묻는다. 반영을 고른 것만
           bak -> Lilly-Clothes 본 폴더로 이동
           (텍스처/Def/프리뷰/번역, About 개수 +1, 검사 예외 목록 등록).
           해시는 tools/similarity_cache.json에 캐시되며 파일이 바뀌면
           (수정시각/크기) 자동으로 다시 계산한다.
           해시 크기와 기준값은 O 설정창에서 바꿔 저장할 수 있고,
           명령줄 --hash-size / --similar-threshold 는 그 실행에만
           저장값보다 우선한다.
           목록만 확인: --check-similar <이름>
           중복창에서도 삭제할 수 있다: 후보 삭제(Delete, 확인 창) 또는
           비슷한 기존 항목마다 붙은 삭제 버튼(확인 창). 둘 다
           bak/tools/review_deleted/ 로 이동 보관되며 Z로 복원된다.
           기존 항목을 지우면 About 개수와 통과 기록도 함께 빠진다.
  Delete   삭제 (확인 창) -> 다음 항목. 파일은 Lilly-Clothes bak/tools/review_deleted/ 로 이동 보관
           (본 폴더 tools/review_deleted/ 에 옛 삭제본이 남아 있으면
           시작할 때 bak 쪽으로 쓸어 옮긴다)
  F        실패 + 편집-이동 모드 진입 (bak에 그대로 둠)
  Z        이전 판정 복원 (통과는 bak로 되돌리고, 삭제/실패/다시 만들기도 복원)
  PgDn/PgUp 다음 / 이전 항목 (N/P와 동일, 판정 없이 이동)
  [편집-이동 모드]
  방향키   선택 방향 이동 (1px)
  A / D    선택 방향 기울기 조정 (정/후/측면 모두, A 반시계 / D 시계, 1도,
           Shift+A/D 5도). 허리(옷)/머리 중심(모자·헤어)을 축으로 돈다.
  X        사이즈 조정 모드 켜기/끄기 (이동 모드와 왔다갔다)
  W        편집 반영 (백업 후 텍스처 덮어쓰기 + 프리뷰 재생성)
  S        편집 반영 후 통과 (bak -> 본 폴더 이동)
  ESC      판정 모드로
  [편집-사이즈 모드]
  ←/→      가로 크기 (← 축소, → 확대, 1%)
  ↑/↓      세로 크기 (↓ 축소, ↑ 확대, 1%)
  Shift+방향키  상하좌우 이동 조정 (1px)
  A / D    선택 방향 기울기 조정 (정/후/측면 모두, 위와 동일)
  W        편집 반영
  S        편집 반영 후 통과
  X        다시 누르면 편집-이동 모드로
  ESC      편집-이동 모드로
실행: py -3 tools\\review_tool.py   (Pillow 필요: py -3 -m pip install Pillow)
상태 파일: tools/review_state.json
판정 프리뷰 오른쪽에는 원본 이미지를 함께 보여준다. 원본은
tools/original_sources.tsv (항목명<TAB>파일명 또는 절대경로) 매핑으로
D:\\dress 와 그 bak 하위 폴더에서 찾고,
매핑이 없으면 docs/originals/<항목명>.* 를 찾는다. 못 찾으면
오른쪽에 "원본 없음"으로 표시한다. 새 항목을 만들 때는 이 매핑에
원본 파일명을 한 줄 추가하면 된다.
옷/모자/헤어를 만들 때는 시작할 때
  py -3 tools\review_tool.py --creation-start <이름>
끝날 때
  py -3 tools\review_tool.py --creation-finish <이름>
으로 걸린 시간을 tools/creation_times.json 에 기록한다. 직접 초를
알면 --record-creation-time <이름> <초> 로 기록할 수 있다.
기록된 제작 시간은 판정/편집창 상단 상태 줄에 표시된다.
"""
import argparse
import colorsys
import datetime
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageTk
except ImportError:
    print("Pillow가 필요합니다: py -3 -m pip install Pillow")
    raise SystemExit(1)

DIRS = ["south", "north", "east"]
ALL_DIRS = DIRS + ["west"]
DIR_LABEL = {"south": "정면", "north": "후면", "east": "측면", "west": "서측"}
KIND_LABEL = {"clothing": "옷", "headwear": "모자", "hair": "헤어"}
GHOST = 0.25
# 머리 배치 (2026-12-26 공식 기준): Thin BodyTypeDef headOffset
# (0.09, 0.34), 메시 1.5 기준 128 캔버스에서 위로 29px
# (0.34*128/1.5), east 오른쪽 8px (0.09*128/1.5). 머리 배율 1.0.
# 헤어·헤드웨어·샘플 헤어도 같은 위치로 맞춘다. 실제 PNG에는
# 이 오프셋을 미리 적용하지 않는다 (엔진이 런타임에 더한다).
HEAD_SCALE = 1.0
HEAD_RISE = 29  # 128 기준
HEAD_EAST_SHIFT = 8  # east 오른쪽 이동 (128 기준)
BG = (52, 55, 66, 255)
# 유사 판정 기본값: 해시 거리 비율이 기준 이내면 비슷한 항목으로 본다.
# 0 = 완전 동일, 1 = 전혀 다름. O 설정창에서 바꿔
# tools/review_settings.json 에 저장하면 다음 실행에도 그 값을 쓴다.
SIMILARITY_THRESHOLD = 0.20
# 해시 크기 n = 방향마다 실루엣/명암 dHash 각 n x n 비트.
# 기본 8 = 각 64비트. 클수록 세밀하게 비교하지만, 처음 쓰는 크기는
# 해시를 새로 계산해야 한다 (크기별 캐시가 따로 쌓인다).
DEFAULT_HASH_SIZE = 8
HASH_SIZE_CHOICES = (4, 8, 12, 16, 20, 24, 32)
HASH_CACHE_VERSION = 3
# 화면 합성용 불투명도 기본값 (1=불투명). 설정창에서는 투명도 %로
# 보여준다 (투명도 0% = 불투명도 1, 투명도 100% = 불투명도 0).
DEFAULT_HAIR_OPACITY = 1.0
DEFAULT_BODY_OPACITY = 1.0
SETTINGS_FILENAME = "review_settings.json"
ORIGINAL_SOURCES_FILENAME = "original_sources.tsv"
CREATION_TIMES_FILENAME = "creation_times.json"
ORIGINAL_DIRS = (Path(r"D:\dress"),
                 Path(r"D:\dress\bak"))


def default_settings():
    return {"hash_size": DEFAULT_HASH_SIZE,
            "similarity_threshold": SIMILARITY_THRESHOLD,
            "hair_opacity": DEFAULT_HAIR_OPACITY,
            "body_opacity": DEFAULT_BODY_OPACITY,
            "preview_extras": []}


def normalize_settings(data):
    """설정 dict를 검증해 정규화한다. 잘못된 값은 기본값으로 되돌린다."""
    settings = default_settings()
    if not isinstance(data, dict):
        return settings
    try:
        hash_size = int(data.get("hash_size", DEFAULT_HASH_SIZE))
    except (TypeError, ValueError):
        hash_size = DEFAULT_HASH_SIZE
    if hash_size in HASH_SIZE_CHOICES:
        settings["hash_size"] = hash_size
    try:
        threshold = float(data.get("similarity_threshold",
                                   SIMILARITY_THRESHOLD))
    except (TypeError, ValueError):
        threshold = SIMILARITY_THRESHOLD
    if 0 <= threshold <= 1:
        settings["similarity_threshold"] = threshold
    for key, default in (("hair_opacity", DEFAULT_HAIR_OPACITY),
                         ("body_opacity", DEFAULT_BODY_OPACITY)):
        try:
            opacity = float(data.get(key, default))
        except (TypeError, ValueError):
            opacity = default
        if 0 <= opacity <= 1:
            settings[key] = round(opacity, 4)
    extras = data.get("preview_extras")
    if isinstance(extras, list):
        settings["preview_extras"] = [str(x) for x in extras
                                      if isinstance(x, str)][:30]
    return settings


def load_settings(path):
    """저장된 설정을 읽는다. 파일이 없거나 깨졌으면 기본값."""
    path = Path(path)
    if path.exists():
        try:
            return normalize_settings(
                json.loads(path.read_text(encoding="utf-8")))
        except (ValueError, OSError):
            pass
    return default_settings()


def save_settings(path, settings):
    """설정을 JSON으로 저장하고 정규화된 값을 돌려준다."""
    path = Path(path)
    normalized = normalize_settings(settings)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(normalized, ensure_ascii=False, indent=1),
                    encoding="utf-8")
    return normalized


# ---------------------------------------------------------------- 제작 시간
def creation_times_path(root):
    return Path(root) / "tools" / CREATION_TIMES_FILENAME


def load_creation_times(root):
    """tools/creation_times.json 의 제작 시간 기록.

    {"items": {이름: {"seconds": 초, "recorded_at": ISO시각}},
     "pending": {이름: 시작 ISO시각}}
    """
    path = creation_times_path(root)
    data = {"items": {}, "pending": {}}
    if path.exists():
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            loaded = None
        if isinstance(loaded, dict):
            if isinstance(loaded.get("items"), dict):
                data["items"] = loaded["items"]
            if isinstance(loaded.get("pending"), dict):
                data["pending"] = loaded["pending"]
    return data


def save_creation_times(root, data):
    path = creation_times_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1),
                    encoding="utf-8")
    return path


def format_duration(seconds):
    """초를 '1시간 2분 3초' 식으로. 기록이 없으면 '기록 없음'."""
    try:
        total = int(round(float(seconds)))
    except (TypeError, ValueError):
        return "기록 없음"
    if total < 0:
        return "기록 없음"
    hours, rest = divmod(total, 3600)
    minutes, secs = divmod(rest, 60)
    parts = []
    if hours:
        parts.append(f"{hours}시간")
    if minutes:
        parts.append(f"{minutes}분")
    if secs or not parts:
        parts.append(f"{secs}초")
    return " ".join(parts)


def creation_time_text(root, name):
    entry = load_creation_times(root)["items"].get(name)
    if not isinstance(entry, dict):
        return "기록 없음"
    return format_duration(entry.get("seconds"))


def record_creation_time(root, name, seconds):
    seconds = float(seconds)
    if seconds < 0:
        raise ValueError("제작 시간은 0초 이상이어야 합니다")
    data = load_creation_times(root)
    data["items"][name] = {
        "seconds": round(seconds, 1),
        "recorded_at": datetime.datetime.now().astimezone().isoformat(
            timespec="seconds"),
    }
    data["pending"].pop(name, None)
    save_creation_times(root, data)
    return data["items"][name]["seconds"]


def start_creation(root, name):
    data = load_creation_times(root)
    data["pending"][name] = datetime.datetime.now().astimezone().isoformat(
        timespec="seconds")
    save_creation_times(root, data)
    return data["pending"][name]


def finish_creation(root, name):
    data = load_creation_times(root)
    started = data["pending"].get(name)
    if not started:
        raise ValueError(f"시작 기록 없음: {name} "
                         "(--creation-start 를 먼저 실행)")
    start = datetime.datetime.fromisoformat(started)
    seconds = (datetime.datetime.now().astimezone() - start).total_seconds()
    return record_creation_time(root, name, max(0.0, seconds))


# ---------------------------------------------------------------- 원본 이미지
def load_original_sources(root):
    """tools/original_sources.tsv 의 항목명 -> 원본 파일명/경로 매핑."""
    path = Path(root) / "tools" / ORIGINAL_SOURCES_FILENAME
    sources = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8",
                                   errors="ignore").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "\t" not in line:
                continue
            name, source = line.split("\t", 1)
            sources[name.strip()] = source.strip()
    return sources


def find_original(item, sources):
    """항목의 원본 이미지 경로. 못 찾으면 None.

    매핑이 절대경로여도 파일이 dress에서 dress\\bak으로 옮겨졌으면
    파일명만으로 두 폴더(와 dress 하위 폴더 한 단계)를 다시 찾는다.
    """
    source = sources.get(item.name)
    if source:
        candidate = Path(source)
        if candidate.is_absolute() and candidate.exists():
            return candidate
        for folder in ORIGINAL_DIRS:
            if (folder / candidate.name).exists():
                return folder / candidate.name
        dress = ORIGINAL_DIRS[0]
        if dress.is_dir():
            for hit in dress.glob(f"*/{candidate.name}"):
                return hit
    for base in (item.root, Path(item.root).parent / "Lilly-Clothes"):
        folder = base / "docs" / "originals"
        if folder.is_dir():
            for ext in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"):
                if (folder / f"{item.name}{ext}").exists():
                    return folder / f"{item.name}{ext}"
    return None


# ---------------------------------------------------------------- 항목 탐색
class Item:
    def __init__(self, name, kind, texdir, root):
        self.name = name
        self.kind = kind            # clothing | headwear | hair
        self.texdir = Path(texdir)  # 방향 텍스처가 든 폴더
        self.root = Path(root)      # 지금 들어 있는 폴더 (본 폴더 또는 bak)
        self.ko_label = ""          # 한국어명 (이름 검색용, all_items에서 채움)
        self.en_label = ""          # 영어 라벨 (이름 검색용)

    def tex_path(self, direction):
        if self.kind == "clothing":
            return self.texdir / f"{self.name}_Thin_{direction}.png"
        return self.texdir / f"{self.name}_{direction}.png"

    def mask_path(self, direction):
        tex = self.tex_path(direction)
        return tex.with_name(tex.stem + "m.png")

    def preview_path(self):
        return self.root / "docs" / "previews" / self.kind / f"{self.name}.png"

    def __repr__(self):
        return f"<{self.kind}:{self.name}>"


def discover_items(root):
    """Textures 폴더를 훑어 옷/모자/헤어 항목 목록을 만든다."""
    items = []
    apparel = root / "Textures" / "Apparel"
    if apparel.is_dir():
        for folder in sorted(p for p in apparel.rglob("*") if p.is_dir()):
            name = folder.name
            if (folder / f"{name}_Thin_south.png").exists():
                items.append(Item(name, "clothing", folder, root))
            elif (folder / f"{name}_south.png").exists():
                items.append(Item(name, "headwear", folder, root))
    hair = root / "Textures" / "Hair"
    if hair.is_dir():
        for folder in sorted(p for p in hair.rglob("*") if p.is_dir()):
            name = folder.name
            if (folder / f"{name}_south.png").exists():
                items.append(Item(name, "hair", folder, root))
    order = {"clothing": 0, "headwear": 1, "hair": 2}
    items.sort(key=lambda it: (order[it.kind], it.name.lower()))
    return items


def normalize_item_query(text):
    """이름 검색용 정규화: 경로/확장자/방향 접미사/공백을 떼고
    영숫자·한글·초성만 남긴다.

    OffShoulderMaidHeaddress, offshouldermaidheaddress_south.png,
    LillyClothes_OffShoulderMaidHeaddress, 오프숄더 메이드 헤드드레스,
    오프숄더메이드 같은 입력이 모두 같은 항목을 찾게 한다.
    """
    text = str(text or "").strip().strip("\"'")
    text = text.replace("\\", "/").rsplit("/", 1)[-1]
    text = re.sub(r"\.(png|jpe?g|webp|gif|bmp|xml)$", "", text,
                  flags=re.I)
    text = re.sub(r"_(Thin_)?(south|north|east|west|icon)$", "", text,
                  flags=re.I)
    return re.sub(r"[^0-9a-z가-힣ㄱ-ㅎ]+", "", text.lower())


_CHOSEONG = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"


def choseong_of(text):
    """한글 문자열의 초성만 뽑는다 (오프숄더 -> ㅇㅍㅅㄷ). 초성 검색용."""
    out = []
    for ch in str(text or ""):
        code = ord(ch) - 0xAC00
        if 0 <= code < 11172:
            out.append(_CHOSEONG[code // 588])
    return "".join(out)


def load_item_labels(root):
    """DefInjected 라벨 {항목명: {"ko": 한국어명, "en": 영어명}}.

    한국어명은 Languages/Korean/DefInjected, 영어명은 English 쪽
    <Lilly_항목명.label>...</...> 줄에서 읽는다. 접두사
    LillyClothes_/Lilly_를 벗긴 이름과 원래 이름 둘 다 키로 둔다.
    """
    labels = {}
    for lang, key in (("Korean", "ko"), ("English", "en")):
        folder = Path(root) / "Languages" / lang / "DefInjected"
        if not folder.is_dir():
            continue
        for xml in sorted(folder.rglob("*.xml")):
            try:
                text = xml.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            for m in re.finditer(
                    r"<([A-Za-z0-9_]+)\.label>([^<]+)</\1\.label>", text):
                name, label = m.group(1), m.group(2).strip()
                if not label:
                    continue
                aliases, stripped = [name], name
                while stripped.startswith(("LillyClothes_", "Lilly_")):
                    stripped = stripped.split("_", 1)[1]
                    aliases.append(stripped)
                for alias in aliases:
                    labels.setdefault(alias, {})[key] = label
    return labels


def rank_item_matches(candidates, query):
    """[(항목, 위치)] 후보를 이름 일치 정도로 정렬해 돌려준다.

    영문 항목명, 한국어명(ko_label), 영어 라벨(en_label) 모두로 찾고,
    초성만 입력하면 한국어명 초성으로 찾는다.
    위치는 "본" 또는 "bak". 반환: [(순위, 항목, 위치), ...]
    순위 0 완전 일치, 1 정규화 일치, 2 앞부분 일치, 3 부분/초성 일치.
    같은 이름이 본/bak 둘 다 있으면 둘 다 남긴다 (고르는 쪽 몫).
    """
    raw = str(query or "").strip()
    norm = normalize_item_query(raw)
    if not norm:
        return []
    choseong_query = all(ch in _CHOSEONG for ch in norm)
    ranked = []
    for item, where in candidates:
        names = [item.name,
                 getattr(item, "ko_label", "") or "",
                 getattr(item, "en_label", "") or ""]
        norms = [normalize_item_query(n) for n in names if n]
        if raw in names:
            rank = 0
        elif norm in norms:
            rank = 1
        elif any(n.startswith(norm) for n in norms):
            rank = 2
        elif any(norm in n for n in norms):
            rank = 3
        elif choseong_query and norm in choseong_of(names[1]):
            rank = 3
        else:
            continue
        ranked.append((rank, item, where))
    where_order = {"본": 0, "bak": 1}
    ranked.sort(key=lambda r: (r[0], where_order.get(r[2], 2),
                               r[1].name.lower()))
    return ranked


def read_exception_names(path):
    names = set()
    if path.exists():
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                names.add(line.split("#")[0].strip())
    return names


# ---------------------------------------------------------------- 유사 비교
# 반영(S) 전에 본 폴더 기존 항목과 비교한다. 프리뷰(몸/얼굴 포함)가 아니라
# 방향 텍스처 자체를 해시한다. 방향마다 실루엣(알파) dHash와 명암 dHash
# (설정한 해시 크기 n이면 각 n x n 비트)에 색상 히스토그램을 섞어
# 정/후/측면 평균 거리 비율로 판정한다.
# 측면 실루엣만으로는 옷끼리 다 비슷하게 나와서 색상이 구분을 돕고,
# 반대로 색만 다른 변형은 실루엣/명암 해시가 거의 같으면 따로 잡는다
# (해시 거리 12% 이내면 색상과 무관하게 비슷한 것으로 본다).
def _dhash(gray, hash_size=DEFAULT_HASH_SIZE):
    """(n+1) x n 으로 줄인 명암 이미지의 가로 기울기 해시 (n x n 비트)."""
    small = gray.resize((hash_size + 1, hash_size), Image.LANCZOS)
    px = list(small.getdata())
    width = hash_size + 1
    value = 0
    for y in range(hash_size):
        for x in range(hash_size):
            value = (value << 1) | (1 if px[y * width + x]
                                    > px[y * width + x + 1] else 0)
    return value


def texture_hashes(img, hash_size=DEFAULT_HASH_SIZE):
    """RGBA 텍스처 한 장의 해시+색상 히스토그램.

    {"hash_size": n,
     "hash": [실루엣 dHash, 명암 dHash] (각 n x n 비트, hex),
     "hist": 색상 15칸 비율 (색상환 12 + 검정/흰색/회색)}
    """
    img = img.convert("RGBA")
    alpha = img.getchannel("A")
    # 투명 영역은 중간 회색으로 깔아 명암 해시가 실루엣에 끌려가지 않게
    flat = Image.new("RGBA", img.size, (128, 128, 128, 255))
    flat.alpha_composite(img)
    hist = [0.0] * 15
    total = 0
    for r, g, b, a in img.resize((32, 32), Image.LANCZOS).getdata():
        if a < 128:
            continue
        total += 1
        hue, sat, val = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if val < 0.15:
            hist[12] += 1            # 검정
        elif sat < 0.15:
            hist[13 if val > 0.85 else 14] += 1   # 흰색 / 회색
        else:
            hist[int(hue * 12) % 12] += 1
    if total:
        hist = [round(x / total, 4) for x in hist]
    hex_width = hash_size * hash_size // 4
    return {"hash_size": hash_size,
            "hash": [f"{_dhash(alpha, hash_size):0{hex_width}x}",
                     f"{_dhash(flat.convert('L'), hash_size):0{hex_width}x}"],
            "hist": hist}


def _hamming(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def hash_distance(a_hashes, b_hashes):
    """방향별 해시 dict끼리의 거리 비율 (0~1). 겹치는 방향만 평균.

    해시 거리 70% + 색상 거리 30%. 단, 해시 거리만으로 12% 이내면
    색만 다른 변형으로 보고 그쪽을 기준으로 삼는다 (기준값 20%에
    맞춰 0.6으로 나눠 환산).
    """
    bits, count, hist_total, dirs = 0, 0, 0.0, 0
    for d in DIRS:
        if d in a_hashes and d in b_hashes:
            # 해시 크기가 다르면 비교할 수 없다 (캐시는 크기별로 분리됨)
            size_a = a_hashes[d].get("hash_size")
            size_b = b_hashes[d].get("hash_size")
            if size_a and size_b and size_a != size_b:
                return 1.0
            for ha, hb in zip(a_hashes[d]["hash"], b_hashes[d]["hash"]):
                bits += _hamming(ha, hb)
                count += max(len(ha), len(hb)) * 4
            hist_total += sum(abs(x - y) for x, y in
                              zip(a_hashes[d]["hist"],
                                  b_hashes[d]["hist"])) / 2
            dirs += 1
    if not count:
        return 1.0
    hash_dist = bits / count
    combined = 0.7 * hash_dist + 0.3 * (hist_total / dirs)
    return min(combined, hash_dist / 0.6)


class SimilarityCache:
    """이미지 해시 캐시: tools/similarity_cache.json

    키는 해시크기/종류/이름/방향이라 bak에서 본 폴더로 옮겨도 그대로
    쓰이고, 해시 크기를 바꿨다 되돌려도 예전 크기 캐시를 다시 쓴다.
    수정시각(mtime_ns)과 크기가 다르면 그 항목만 다시 계산한다.
    """
    def __init__(self, path, hash_size=DEFAULT_HASH_SIZE):
        self.path = Path(path)
        self.hash_size = hash_size
        self.entries = {}
        self.dirty = False
        if self.path.exists():
            try:
                data = json.loads(self.path.read_text(encoding="utf-8"))
                if data.get("version") == HASH_CACHE_VERSION:
                    self.entries = data.get("entries", {})
                elif data.get("version") == 2:
                    # 옛 캐시(64비트 = 해시 크기 8)를 크기별 키로 옮긴다
                    for key, entry in data.get("entries", {}).items():
                        hashes = entry.get("hashes", {})
                        hashes.setdefault("hash_size", DEFAULT_HASH_SIZE)
                        self.entries[f"{DEFAULT_HASH_SIZE}/{key}"] = entry
                    self.dirty = bool(self.entries)
            except (ValueError, OSError):
                self.entries = {}

    def hashes_for(self, item):
        """항목의 방향별 해시 dict. 캐시에 있고 파일이 안 바뀌었으면 재사용."""
        result = {}
        for d in DIRS:
            path = item.tex_path(d)
            if not path.exists():
                continue
            stat = path.stat()
            key = f"{self.hash_size}/{item.kind}/{item.name}/{d}"
            entry = self.entries.get(key)
            if entry and entry.get("mtime_ns") == stat.st_mtime_ns \
                    and entry.get("size") == stat.st_size:
                result[d] = entry["hashes"]
                continue
            with Image.open(path) as img:
                hashes = texture_hashes(img, self.hash_size)
            self.entries[key] = {"mtime_ns": stat.st_mtime_ns,
                                 "size": stat.st_size, "hashes": hashes}
            self.dirty = True
            result[d] = hashes
        return result

    def save(self):
        if not self.dirty:
            return False
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(
            {"version": HASH_CACHE_VERSION, "entries": self.entries},
            ensure_ascii=False, indent=1), encoding="utf-8")
        self.dirty = False
        return True


# ---------------------------------------------------------------- 상태/판정
class ReviewCore:
    def __init__(self, root):
        self.root = Path(root)                       # Lilly-Clothes 본 폴더
        self.staging = self.root.parent / f"{self.root.name} bak"
        self.tools = self.root / "tools"
        self._def_index = {}
        self.settings_path = self.tools / SETTINGS_FILENAME
        self.settings = load_settings(self.settings_path)
        self.state_path = self.tools / "review_state.json"
        self.state = {"passed": [], "failed": [], "remake": [],
                      "instructions": [], "history": [],
                      "coord_done": []}
        if self.state_path.exists():
            try:
                self.state.update(json.loads(
                    self.state_path.read_text(encoding="utf-8")))
            except (ValueError, OSError):
                pass
        for key in ("passed", "failed", "remake", "instructions",
                    "history", "coord_done"):
            self.state.setdefault(key, [])
        self._state_mtime_ns = self._state_file_mtime()
        self._sweep_deleted_to_bak()
        self.items = discover_items(self.staging)    # 판정 큐는 bak 기준
        self.by_name = {it.name: it for it in self.items}

    def _state_file_mtime(self):
        try:
            return self.state_path.stat().st_mtime_ns
        except OSError:
            return None

    def reload_state_if_changed(self):
        """외부(Muse 등)가 review_state.json을 고쳤으면 다시 읽는다.

        판정 툴이 열려 있는 동안 큐를 비워 판정 큐로 되돌린 항목이
        다음 판정 저장 때 옛 상태로 덮어써지지 않게 한다.
        """
        mtime = self._state_file_mtime()
        if mtime is None or mtime == self._state_mtime_ns:
            return False
        try:
            loaded = json.loads(
                self.state_path.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            return False
        if not isinstance(loaded, dict):
            return False
        state = {"passed": [], "failed": [], "remake": [],
                 "instructions": [], "history": [], "coord_done": []}
        state.update(loaded)
        for key in ("passed", "failed", "remake", "instructions",
                    "history", "coord_done"):
            if not isinstance(state.get(key), list):
                state[key] = []
        self.state = state
        self._state_mtime_ns = mtime
        self.refresh_items()
        return True

    def refresh_items(self):
        self.items = discover_items(self.staging)
        self.by_name = {it.name: it for it in self.items}
        self._def_index = {}

    def _sweep_deleted_to_bak(self):
        """본 폴더에 남은 옛 삭제 보관을 bak로 옮긴다.

        삭제 보관은 Lilly-Clothes bak/tools/review_deleted/ 가 기준이다.
        옛 코드로 실행 중이던 프로그램이 본 폴더
        tools/review_deleted/ 에 만든 삭제본이 있으면, 다음 시작 때
        여기로 쓸어 옮겨 본 폴더에 남지 않게 한다. 이름이 겹치면
        뒤에 _2, _3 을 붙인다. 옮긴 뒤 본 폴더 쪽이 비면 폴더도 지운다.
        """
        src_dir = self.root / "tools" / "review_deleted"
        dst_dir = self.staging / "tools" / "review_deleted"
        try:
            if not src_dir.is_dir() or \
                    src_dir.resolve() == dst_dir.resolve():
                return []
        except OSError:
            return []
        moved = []
        for entry in sorted(src_dir.iterdir()):
            dest = dst_dir / entry.name
            if dest.exists():
                n = 2
                while (dst_dir / f"{entry.name}_{n}").exists():
                    n += 1
                dest = dst_dir / f"{entry.name}_{n}"
            try:
                dst_dir.mkdir(parents=True, exist_ok=True)
                shutil.move(str(entry), str(dest))
            except OSError:
                continue
            moved.append(entry.name)
        try:
            src_dir.rmdir()     # 비었을 때만 지워진다
        except OSError:
            pass
        return moved

    # -- 설정 저장 (유사도 해시 크기 / 검사 거리값)
    def save_settings(self, settings):
        self.settings = save_settings(self.settings_path, settings)
        return self.settings

    # -- 상태 저장
    def save_state(self):
        self.tools.mkdir(parents=True, exist_ok=True)
        self.state_path.write_text(
            json.dumps(self.state, ensure_ascii=False, indent=1),
            encoding="utf-8")
        self._write_remake_queue()
        self._write_instruction_queue()
        self._state_mtime_ns = self._state_file_mtime()

    def _write_remake_queue(self):
        """R로 표시한 다시 만들기 대기 목록을 사람이 읽을 파일로 남긴다."""
        lines = ["# 다시 만들기 대기 (review_tool R)",
                 "# 원본 이미지를 재참조해 새로 만든 뒤, 아래 명령으로",
                 "# 판정 큐에 되돌린다:",
                 "#   py -3 tools\\review_tool.py --clear-remake <이름>",
                 "# 형식: 종류<TAB>이름"]
        for entry in self.state["remake"]:
            lines.append(f"{entry['kind']}\t{entry['name']}")
        (self.tools / "remake_queue.txt").write_text(
            "\n".join(lines) + "\n", encoding="utf-8")

    def remake_names(self):
        return {entry["name"] for entry in self.state["remake"]}

    def _write_instruction_queue(self):
        """Q로 입력한 지시 중 바로 처리 못 한 것을 파일로 남긴다."""
        lines = ["# 지시 대기 (review_tool Q)",
                 "# 아래 지시를 처리한 뒤, 아래 명령으로 판정 큐에 되돌린다:",
                 "#   py -3 tools\\review_tool.py --clear-instruction <이름>",
                 "# 형식: 종류<TAB>이름<TAB>지시"]
        for entry in self.state["instructions"]:
            text = re.sub(r"[\t\r\n]+", " ", entry["text"]).strip()
            lines.append(f"{entry['kind']}\t{entry['name']}\t{text}")
        (self.tools / "instruction_queue.txt").write_text(
            "\n".join(lines) + "\n", encoding="utf-8")

    def instruction_names(self):
        return {entry["name"] for entry in self.state["instructions"]}

    # -- 통과 집합: 검사 예외 목록 + 이 도구의 통과 기록
    def passed_names(self):
        names = set(self.state["passed"])
        names |= read_exception_names(self.tools / "east_alignment_exceptions.txt")
        names |= read_exception_names(self.tools / "hair_size_exceptions.txt")
        return names

    def queue(self):
        passed = self.passed_names()
        remake = self.remake_names()   # 다시 만들기 전에는 다시 판정하지 않음
        instructed = self.instruction_names()  # 지시 처리 전에는 재판정 안 함
        return [it for it in self.items
                if it.name not in passed and it.name not in remake
                and it.name not in instructed]

    def all_items(self):
        """이름 검색용 전체 항목 [(항목, "본"|"bak"), ...].

        판정 큐(bak 미판정)만이 아니라 본 폴더 통과 항목과 bak의
        다시 만들기/지시 대기 항목까지 전부 포함한다.
        한국어명/영어 라벨도 함께 채워 한국어명으로 찾을 수 있게 한다.
        """
        result = []
        for root, where in ((self.root, "본"), (self.staging, "bak")):
            labels = load_item_labels(root)
            for item in discover_items(root):
                entry = labels.get(item.name, {})
                item.ko_label = entry.get("ko", "")
                item.en_label = entry.get("en", "")
                result.append((item, where))
        return result

    def find_items(self, query):
        """이름으로 항목 찾기. [(순위, 항목, 위치), ...] (rank_item_matches)."""
        return rank_item_matches(self.all_items(), query)

    def item_status_label(self, item, where, remake=None,
                          instructed=None, passed=None):
        """검색 후보/헤더용 위치·상태 표시 (본, bak·큐, bak·다시 만들기 등).

        후보 목록처럼 여러 개를 표시할 때는 집합을 한 번만 구해 넘긴다
        (passed_names는 예외 파일을 읽으므로 항목마다 부르면 느리다).
        """
        if where == "본":
            return "본"
        if item.name in (self.remake_names() if remake is None else remake):
            return "bak·다시 만들기 대기"
        if item.name in (self.instruction_names()
                         if instructed is None else instructed):
            return "bak·지시 대기"
        if item.name in (self.passed_names() if passed is None else passed):
            return "bak·통과 기록"
        return "bak·큐"

    def exception_file(self, item):
        if item.kind == "hair":
            return self.tools / "hair_size_exceptions.txt"
        return self.tools / "east_alignment_exceptions.txt"

    # -- 항목 파일/번역 이동 (bak <-> 본 폴더 공통)
    def def_index(self, root):
        """항목명 -> 그 항목 Def가 들어 있는 파일 목록 (병합 파일 포함)."""
        root = Path(root)
        if root not in self._def_index:
            index = {}
            defs = root / "Defs"
            if defs.is_dir():
                for xml in sorted(defs.rglob("*.xml")):
                    try:
                        text = xml.read_text(encoding="utf-8",
                                             errors="ignore")
                    except OSError:
                        continue
                    for m in re.finditer(r"<defName>([^<]+)</defName>",
                                         text):
                        dn = m.group(1)
                        for key in {dn, dn.rsplit("_", 1)[-1]}:
                            if xml not in index.setdefault(key, []):
                                index[key].append(xml)
                    for prefix in ("Apparel_", "Hair_"):
                        if xml.name.startswith(prefix):
                            key = xml.name[len(prefix):-4]
                            if xml not in index.setdefault(key, []):
                                index[key].append(xml)
            self._def_index[root] = index
        return self._def_index[root]

    @staticmethod
    def _def_blocks(text):
        """<Defs> 안 최상위 Def 블록 [(defName, 블록텍스트)] 목록."""
        blocks = []
        for m in re.finditer(
                r"[ \t]*<(\w+Def)(?:\s[^>]*)?>.*?</\1>\n?",
                text, re.S):
            block = m.group(0)
            dn = re.search(r"<defName>([^<]+)</defName>", block)
            if dn:
                blocks.append((dn.group(1), block))
        return blocks

    def _extract_defs(self, root, name):
        """root Defs에서 항목 Def 블록을 빼내 [(상대경로, 블록)] 반환.

        병합 파일에서는 해당 블록만 제거하고, 파일이 비면 파일 삭제.
        """
        root = Path(root)
        taken = []
        for xml in list(self.def_index(root).get(name, [])):
            if not xml.exists():
                continue
            text = xml.read_text(encoding="utf-8", errors="ignore")
            kept = text
            for dn, block in self._def_blocks(text):
                if dn == name or dn.endswith("_" + name):
                    taken.append((str(xml.relative_to(root)), block))
                    kept = kept.replace(block, "", 1)
            if kept != text:
                if self._def_blocks(kept):
                    xml.write_text(kept, encoding="utf-8")
                else:
                    xml.unlink()
        self._def_index = {}
        return taken

    def _insert_defs(self, root, taken):
        """_extract_defs 결과를 root 쪽 같은 상대 경로 파일에 넣는다."""
        root = Path(root)
        inserted = []
        for rel, block in taken:
            xml = root / rel
            dn = re.search(r"<defName>([^<]+)</defName>", block).group(1)
            if xml.exists():
                text = xml.read_text(encoding="utf-8", errors="ignore")
                if f"<defName>{dn}</defName>" in text:
                    continue
                if "</Defs>" in text:
                    text = text.replace("</Defs>", block + "</Defs>", 1)
                else:
                    text = text.rstrip() + "\n" + block
            else:
                xml.parent.mkdir(parents=True, exist_ok=True)
                text = ('<?xml version="1.0" encoding="utf-8"?>\n'
                        '<Defs>\n' + block + '</Defs>\n')
            xml.write_text(text, encoding="utf-8")
            inserted.append(rel)
        self._def_index = {}
        return inserted

    def item_targets(self, item):
        """항목 파일 목록 (텍스처 폴더, Def, 프리뷰). item.root 기준."""
        targets = []
        if item.texdir.is_dir():
            targets.append(item.texdir)
        preview = item.preview_path()
        if preview.exists():
            targets.append(preview)
        return targets

    def move_item(self, item, dst_root):
        """항목 파일을 dst_root의 같은 상대 경로로 이동. 충돌이면 예외."""
        dst_root = Path(dst_root)
        targets = self.item_targets(item)
        for target in targets:
            dest = dst_root / target.relative_to(item.root)
            if dest.exists():
                raise FileExistsError(f"이동 대상에 이미 있음: {dest}")
        # Def 충돌 먼저 확인 (병합 파일에 같은 defName이 있으면 중단)
        src_defs = []
        for xml in self.def_index(item.root).get(item.name, []):
            if xml.exists():
                text = xml.read_text(encoding="utf-8", errors="ignore")
                for dn, _b in self._def_blocks(text):
                    if dn == item.name or dn.endswith("_" + item.name):
                        src_defs.append((xml.relative_to(item.root), dn))
        for rel, dn in src_defs:
            dest = dst_root / rel
            if dest.exists() and f"<defName>{dn}</defName>" in \
                    dest.read_text(encoding="utf-8", errors="ignore"):
                raise FileExistsError(f"이동 대상 Def에 이미 있음: {dn}")
        moved = []
        for target in targets:
            rel = target.relative_to(item.root)
            dest = dst_root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(target), str(dest))
            moved.append(str(rel))
        taken = self._extract_defs(item.root, item.name)
        moved += self._insert_defs(dst_root, taken)
        item.texdir = dst_root / item.texdir.relative_to(item.root)
        item.root = dst_root
        self._def_index = {}
        return moved

    @staticmethod
    def _injected_files(root):
        lang = Path(root) / "Languages"
        if not lang.is_dir():
            return []
        return [xml for xml in sorted(lang.rglob("*.xml"))
                if "DefInjected" in xml.parts]

    def extract_injected(self, root, names):
        """DefInjected에서 names 항목 줄을 빼내 {상대경로:{이름:[줄]}} 반환.

        실제 라벨 키는 <Lilly_항목명.label>처럼 접두사가 붙어 있어,
        LillyClothes_/Lilly_ 접두사를 벗긴 이름으로도 맞춘다. 안 그러면
        항목이 본<->bak로 옮겨갈 때 한국어명이 따라가지 않는다.
        """
        root = Path(root)
        data = {}
        for xml in self._injected_files(root):
            lines = xml.read_text(encoding="utf-8",
                                  errors="ignore").splitlines(True)
            kept, taken = [], {}
            for line in lines:
                m = re.match(r"\s*<([A-Za-z0-9_]+)\.[^>]+>", line)
                matched = None
                if m:
                    key = m.group(1)
                    aliases, stripped = [key], key
                    while stripped.startswith(("LillyClothes_", "Lilly_")):
                        stripped = stripped.split("_", 1)[1]
                        aliases.append(stripped)
                    matched = next((a for a in aliases if a in names),
                                   None)
                if matched:
                    taken.setdefault(matched, []).append(line)
                else:
                    kept.append(line)
            if taken:
                xml.write_text("".join(kept), encoding="utf-8")
                data[str(xml.relative_to(root))] = taken
        return data

    def insert_injected(self, root, data):
        """extract_injected 결과를 root 쪽 같은 파일에 넣는다 (중복 제외)."""
        root = Path(root)
        for rel, by_name in (data or {}).items():
            xml = root / rel
            xml.parent.mkdir(parents=True, exist_ok=True)
            if xml.exists():
                text = xml.read_text(encoding="utf-8", errors="ignore")
            else:
                text = ('<?xml version="1.0" encoding="utf-8"?>\n'
                        '<LanguageData>\n</LanguageData>\n')
            add = [ln for lines in by_name.values() for ln in lines
                   if ln.strip() not in text]
            if not add:
                continue
            block = "".join(ln if ln.endswith("\n") else ln + "\n"
                            for ln in add)
            if "</LanguageData>" in text:
                text = text.replace("</LanguageData>",
                                    block + "</LanguageData>", 1)
            else:
                text = text.rstrip() + "\n" + block
            xml.write_text(text, encoding="utf-8")

    # -- 반영 전 유사 비교: 본 폴더 기존 항목(같은 종류) 중 기준 이내
    def similar_items(self, item, threshold=None, transforms=None,
                      hash_size=None):
        """[(거리비율, 기존 항목), ...] 거리 오름차순. 전부 반환한다.

        threshold/hash_size를 안 주면 저장된 설정을 쓴다.
        transforms가 있으면 편집값을 적용한 모습으로 비교한다
        (파일에 반영하기 전 판단용이라 후보 해시는 캐시하지 않는다).
        기존 항목 해시는 similarity_cache.json 캐시를 쓴다.
        """
        if threshold is None:
            threshold = self.settings["similarity_threshold"]
        if hash_size is None:
            hash_size = self.settings["hash_size"]
        cache = SimilarityCache(self.tools / "similarity_cache.json",
                                hash_size)
        if transforms and any(t.changed for t in transforms.values()):
            candidate = {}
            for d in DIRS:
                path = item.tex_path(d)
                if not path.exists():
                    continue
                with Image.open(path) as img:
                    img = img.convert("RGBA")
                t = transforms[d]
                if t.changed:
                    img = t.apply_to_image(
                        img, pivot=tilt_pivot(item, d, img.size))
                candidate[d] = texture_hashes(img, hash_size)
        else:
            candidate = cache.hashes_for(item)
        results = []
        for other in discover_items(self.root):
            if other.kind != item.kind or other.name == item.name:
                continue
            dist = hash_distance(candidate, cache.hashes_for(other))
            if dist <= threshold:
                results.append((dist, other))
        cache.save()
        results.sort(key=lambda pair: pair[0])
        return results

    # -- S 통과/성공: bak -> 본 폴더로 이동
    def mark_pass(self, item):
        moved = self.move_item(item, self.root)
        injected = self.extract_injected(self.staging, {item.name})
        self.insert_injected(self.root, injected)
        self._adjust_about_count(item.kind, +1)
        path = self.exception_file(item)
        line = f"{item.name} # 사용자 통과 (review_tool)"
        added = False
        if item.name not in read_exception_names(path):
            text = path.read_text(encoding="utf-8") if path.exists() else ""
            if text and not text.endswith("\n"):
                text += "\n"
            path.write_text(text + line + "\n", encoding="utf-8")
            added = True
        if item.name not in self.state["passed"]:
            self.state["passed"].append(item.name)
        if item.name in self.state["failed"]:
            self.state["failed"].remove(item.name)
        self.state["remake"] = [e for e in self.state["remake"]
                                 if e["name"] != item.name]
        self.state["instructions"] = [
            e for e in self.state["instructions"]
            if e["name"] != item.name]
        self.state["history"].append(
            {"action": "pass", "name": item.name, "kind": item.kind,
             "moved": moved, "injected": injected,
             "exception_line_added": added, "time": time.time()})
        self.save_state()
        self.refresh_items()
        return moved

    # -- F 실패 (bak에 그대로)
    def mark_fail(self, item):
        if item.name not in self.state["failed"]:
            self.state["failed"].append(item.name)
        self.state["history"].append(
            {"action": "fail", "name": item.name, "kind": item.kind,
             "time": time.time()})
        self.save_state()

    def return_main_to_bak(self, item):
        """본 폴더 항목을 bak로 되돌린다 (다시 만들기/지시 대기용).

        텍스처/Def/프리뷰/번역을 옮기고 About 개수, 통과 기록, 검사
        예외 줄까지 함께 되돌린다. Z 복원에 쓸 정보를 돌려준다.
        bak 항목이면 아무것도 하지 않고 None.
        """
        if Path(item.root).resolve() != self.root.resolve():
            return None
        # 이동 충돌이면 여기서 예외가 나고 다른 상태는 아직 안 바뀐다
        moved = self.move_item(item, self.staging)
        injected = self.extract_injected(self.root, {item.name})
        self.insert_injected(self.staging, injected)
        self._adjust_about_count(item.kind, -1)
        was_passed = item.name in self.state["passed"]
        if was_passed:
            self.state["passed"].remove(item.name)
        exception_lines = self._remove_exception_lines(item)
        return {"from_main": True, "moved": moved,
                "injected": injected, "was_passed": was_passed,
                "exception_lines": exception_lines}

    def _restore_returned_to_main(self, entry):
        """return_main_to_bak으로 bak에 간 항목을 본 폴더로 되돌린다 (Z)."""
        name, kind = entry["name"], entry["kind"]
        item = next((it for it in discover_items(self.staging)
                     if it.name == name), None)
        if item is not None:
            try:
                self.move_item(item, self.root)
            except FileExistsError:
                item = None
            else:
                injected = self.extract_injected(self.staging, {name})
                self.insert_injected(self.root, injected)
                self._adjust_about_count(kind, +1)
        if entry.get("was_passed") and name not in self.state["passed"]:
            self.state["passed"].append(name)
        lines = entry.get("exception_lines") or []
        if lines:
            path = self.exception_file(Item(name, kind, self.root,
                                            self.root))
            text = path.read_text(encoding="utf-8") if path.exists() else ""
            add = [ln for ln in lines if ln.strip() not in text]
            if add:
                if text and not text.endswith("\n"):
                    text += "\n"
                path.write_text(
                    text + "".join(ln if ln.endswith("\n") else ln + "\n"
                                   for ln in add), encoding="utf-8")

    # -- R 다시 만들기 (bak에 그대로, remake_queue.txt에 기록, 큐에서 제외)
    #    본 폴더 항목이면 먼저 bak로 되돌리고 기록한다.
    def mark_remake(self, item, return_info=None):
        was_failed = item.name in self.state["failed"]
        if was_failed:
            self.state["failed"].remove(item.name)
        if item.name not in self.remake_names():
            self.state["remake"].append(
                {"name": item.name, "kind": item.kind, "time": time.time()})
        entry = {"action": "remake", "name": item.name, "kind": item.kind,
                 "was_failed": was_failed, "time": time.time()}
        if return_info:
            entry.update(return_info)
        self.state["history"].append(entry)
        self.save_state()

    def mark_remake_anywhere(self, item):
        """bak/본 어느 쪽 항목이든 다시 만들기 대기로 보낸다."""
        self.mark_remake(item, self.return_main_to_bak(item))

    def clear_remake(self, names):
        """다시 만들기 완료 후 판정 큐로 되돌린다. 지운 이름 목록 반환."""
        before = self.remake_names()
        self.state["remake"] = [e for e in self.state["remake"]
                                 if e["name"] not in set(names)]
        cleared = [n for n in names if n in before]
        if cleared:
            self.save_state()
        return cleared

    # -- Q 지시 입력 중 바로 처리 못 한 것 (bak에 그대로,
    #    instruction_queue.txt에 기록, 처리 전까지 큐에서 제외)
    def mark_instruction(self, item, text, return_info=None):
        was_failed = item.name in self.state["failed"]
        if was_failed:
            self.state["failed"].remove(item.name)
        entry = {"name": item.name, "kind": item.kind,
                 "text": text.strip(), "time": time.time()}
        self.state["instructions"].append(entry)
        history = {"action": "instruction", "name": item.name,
                   "kind": item.kind, "text": entry["text"],
                   "was_failed": was_failed, "time": time.time()}
        if return_info:
            history.update(return_info)
        self.state["history"].append(history)
        self.save_state()
        return entry

    def mark_instruction_anywhere(self, item, text):
        """bak/본 어느 쪽 항목이든 지시 대기로 보낸다 (본이면 bak로)."""
        return self.mark_instruction(item, text,
                                     self.return_main_to_bak(item))

    def record_instruction_edit(self, item, text, changed, backup_dir):
        self.state["history"].append(
            {"action": "instruction_edit", "name": item.name,
             "kind": item.kind, "text": text.strip(),
             "changed": changed,
             "backup": str(Path(backup_dir).relative_to(self.root))
             if backup_dir else None,
             "time": time.time()})
        self.save_state()

    def clear_instruction(self, names):
        """지시 처리 완료 후 판정 큐로 되돌린다. 지운 이름 목록 반환."""
        before = self.instruction_names()
        self.state["instructions"] = [
            e for e in self.state["instructions"]
            if e["name"] not in set(names)]
        cleared = [n for n in names if n in before]
        if cleared:
            self.save_state()
        return cleared

    # -- D 삭제: 지우지 않고 bak/tools/review_deleted/ 로 이동 보관
    #    (삭제 보관은 본 폴더에 넣지 않음). bak 후보뿐 아니라 중복창에서
    #    본 폴더 기존 항목을 삭제할 때도 같은 보관을 쓴다.
    def delete_targets(self, item):
        return self.item_targets(item)

    def _remove_exception_lines(self, item):
        """검사 예외 목록에서 항목 줄을 빼고, 복원용으로 그 줄들을 돌려준다."""
        path = self.exception_file(item)
        if not path.exists():
            return []
        kept, removed = [], []
        for line in path.read_text(encoding="utf-8").splitlines(True):
            stripped = line.strip()
            name = stripped.split("#")[0].strip() \
                if stripped and not stripped.startswith("#") else ""
            if name == item.name:
                removed.append(line)
            else:
                kept.append(line)
        if removed:
            path.write_text("".join(kept), encoding="utf-8")
        return removed

    def delete_item(self, item):
        source_root = Path(item.root)
        from_main = source_root.resolve() == self.root.resolve()
        stamp = time.strftime("%Y%m%d-%H%M%S")
        bundle = self.staging / "tools" / "review_deleted" / f"{stamp}_{item.name}"
        if bundle.exists():
            n = 2
            while (self.staging / "tools" / "review_deleted" /
                   f"{stamp}_{item.name}_{n}").exists():
                n += 1
            bundle = self.staging / "tools" / "review_deleted" / \
                f"{stamp}_{item.name}_{n}"
        bundle.mkdir(parents=True, exist_ok=True)
        moved = []
        for target in self.delete_targets(item):
            rel = target.relative_to(source_root)
            dest = bundle / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(target), str(dest))
            moved.append(str(rel))
        taken = self._extract_defs(source_root, item.name)
        if taken:
            prefix = "Hair_" if item.kind == "hair" else "Apparel_"
            rel = Path(taken[0][0]).parent / f"{prefix}{item.name}.xml"
            dest = bundle / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(
                '<?xml version="1.0" encoding="utf-8"?>\n<Defs>\n'
                + "".join(b for _r, b in taken) + '</Defs>\n',
                encoding="utf-8")
            moved.append(str(rel))
        injected = self.extract_injected(source_root, {item.name})
        was_passed = item.name in self.state["passed"]
        exception_lines = []
        if from_main:
            # 본 폴더 기존 항목 삭제: About 개수와 통과 기록도 함께 되돌린다
            self._adjust_about_count(item.kind, -1)
            if was_passed:
                self.state["passed"].remove(item.name)
            exception_lines = self._remove_exception_lines(item)
        if item.name in self.state["failed"]:
            self.state["failed"].remove(item.name)
        self.state["remake"] = [e for e in self.state["remake"]
                                 if e["name"] != item.name]
        self.state["instructions"] = [
            e for e in self.state["instructions"]
            if e["name"] != item.name]
        self.state["history"].append(
            {"action": "delete", "name": item.name, "kind": item.kind,
             "source": "main" if from_main else "staging",
             "was_passed": was_passed,
             "exception_lines": exception_lines,
             "bundle": str(bundle.relative_to(self.staging)),
             "moved": moved, "injected": injected, "time": time.time()})
        self.save_state()
        self.refresh_items()
        return bundle

    def _adjust_about_count(self, kind, delta):
        counts = self._about_counts()
        if counts is None:
            return
        counts[kind] = max(0, counts[kind] + delta)
        self._set_about_counts(counts)

    def _about_counts(self):
        about = self.root / "About" / "About.xml"
        if not about.exists():
            return None
        text = about.read_text(encoding="utf-8", errors="ignore")
        counts = {}
        for kind, pat in (("clothing", r"옷\s*(\d+)\s*벌"),
                          ("headwear", r"모자\s*(\d+)\s*개"),
                          ("hair", r"헤어\s*(\d+)\s*개")):
            m = re.search(pat, text)
            counts[kind] = int(m.group(1)) if m else 0
        return counts

    def _set_about_counts(self, counts):
        about = self.root / "About" / "About.xml"
        if not about.exists():
            return
        text = about.read_text(encoding="utf-8", errors="ignore")
        for kind, pat in (("clothing", r"(옷\s*)\d+(\s*벌)"),
                          ("headwear", r"(모자\s*)\d+(\s*개)"),
                          ("hair", r"(헤어\s*)\d+(\s*개)")):
            text = re.sub(pat, lambda m: f"{m.group(1)}{counts[kind]}"
                          f"{m.group(2)}", text, count=1)
        about.write_text(text, encoding="utf-8")

    # -- 기존 본 폴더 미판정 항목 -> bak 일괄 이동
    def migrate_unpassed(self, assume_yes=False):
        main_items = discover_items(self.root)
        passed = self.passed_names()
        stay = [it for it in main_items if it.name in passed]
        move = [it for it in main_items if it.name not in passed]

        def counts(items):
            c = {"clothing": 0, "headwear": 0, "hair": 0}
            for it in items:
                c[it.kind] += 1
            return c

        sc, mc = counts(stay), counts(move)
        print(f"본 폴더({self.root.name}) 전체 {len(main_items)}개")
        print(f"  통과라 남음: {len(stay)}개 "
              f"(옷 {sc['clothing']} / 모자 {sc['headwear']} / "
              f"헤어 {sc['hair']})")
        print(f"  bak로 이동: {len(move)}개 "
              f"(옷 {mc['clothing']} / 모자 {mc['headwear']} / "
              f"헤어 {mc['hair']}) -> {self.staging}")
        if move:
            print(f"  이동 첫 항목: {move[0].name} / "
                  f"마지막 항목: {move[-1].name}")
        conflicts = [it.name for it in move
                     if any((self.staging / t.relative_to(self.root)).exists()
                            for t in self.item_targets(it))]
        if conflicts:
            print(f"  bak에 이미 있어 건너뜀: {len(conflicts)}개 "
                  f"{conflicts[:10]}")
            move = [it for it in move if it.name not in set(conflicts)]
        if not move:
            print("이동할 항목 없음")
            return {"moved": [], "skipped": conflicts, "stay": len(stay)}
        if not assume_yes:
            answer = input(f"{len(move)}개를 bak로 옮길까요? "
                           "YES 입력 시 실행: ").strip()
            if answer != "YES":
                print("취소됨 - 아무것도 옮기지 않음")
                return {"moved": [], "skipped": conflicts,
                        "stay": len(stay), "cancelled": True}
        stamp = time.strftime("%Y%m%d-%H%M%S")
        backup = self.tools / "review_backup" / f"migrate-{stamp}"
        for src in [self.root / "About" / "About.xml"] + \
                self._injected_files(self.root) + \
                self._injected_files(self.staging):
            if src.exists():
                base = self.root if self.root in src.parents else self.staging
                dest = backup / base.name / src.relative_to(base)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dest)
        injected = self.extract_injected(self.root,
                                         {it.name for it in move})
        self.insert_injected(self.staging, injected)
        moved_names = []
        for item in move:
            self.move_item(item, self.staging)
            moved_names.append(item.name)
        remaining = discover_items(self.root)
        self._set_about_counts(counts(remaining))
        manifest = self.tools / f"migrate_to_bak_{stamp}.json"
        manifest.write_text(json.dumps(
            {"moved": moved_names, "skipped_conflict": conflicts,
             "stay_passed": [it.name for it in stay],
             "backup": str(backup)}, ensure_ascii=False, indent=1),
            encoding="utf-8")
        self.refresh_items()
        print(f"완료: {len(moved_names)}개 bak로 이동, "
              f"본 폴더에 통과 {len(remaining)}개 남음")
        print(f"기록: {manifest}")
        return {"moved": moved_names, "skipped": conflicts,
                "stay": len(remaining)}

    # -- Z 이전 판정 복원
    def undo_last(self):
        """마지막 판정을 되돌리고 그 항목 이름을 돌려준다. 없으면 None."""
        if not self.state["history"]:
            return None
        entry = self.state["history"].pop()
        name, kind = entry["name"], entry["kind"]
        if entry["action"] == "pass":
            item = next((it for it in discover_items(self.root)
                         if it.name == name), None)
            if item is not None:
                self.move_item(item, self.staging)
                injected = self.extract_injected(self.root, {name})
                self.insert_injected(self.staging, injected)
                self._adjust_about_count(kind, -1)
            if name in self.state["passed"]:
                self.state["passed"].remove(name)
            if entry.get("exception_line_added"):
                path = self.exception_file(
                    Item(name, kind, self.staging, self.staging))
                if path.exists():
                    lines = path.read_text(encoding="utf-8").splitlines(True)
                    lines = [ln for ln in lines
                             if not ln.startswith(
                                 f"{name} # 사용자 통과 (review_tool)")]
                    path.write_text("".join(lines), encoding="utf-8")
        elif entry["action"] == "fail":
            if name in self.state["failed"]:
                self.state["failed"].remove(name)
        elif entry["action"] == "remake":
            self.state["remake"] = [e for e in self.state["remake"]
                                     if e["name"] != name]
            if entry.get("was_failed") and \
                    name not in self.state["failed"]:
                self.state["failed"].append(name)
            if entry.get("from_main"):
                self._restore_returned_to_main(entry)
        elif entry["action"] == "instruction":
            # 같은 이름의 지시가 여럿이면 마지막 것만 되돌린다
            for i in range(len(self.state["instructions"]) - 1, -1, -1):
                e = self.state["instructions"][i]
                if e["name"] == name and \
                        e.get("text") == entry.get("text"):
                    del self.state["instructions"][i]
                    break
            if entry.get("was_failed") and \
                    name not in self.state["failed"]:
                self.state["failed"].append(name)
            if entry.get("from_main"):
                self._restore_returned_to_main(entry)
        elif entry["action"] == "instruction_edit":
            item = next((it for it in discover_items(self.staging)
                         if it.name == name), None)
            if item is not None and entry.get("backup"):
                backup = self.root / entry["backup"]
                for d in entry.get("changed", []):
                    src = backup / item.tex_path(d).name
                    if src.exists():
                        shutil.copyfile(src, item.tex_path(d))
                try:
                    Composer(self.root).write_preview(item)
                except Exception:
                    pass
        elif entry["action"] == "delete":
            # 삭제 보관은 bak/tools/review_deleted/ 기준.
            # 옛 기록(본 폴더 tools/review_deleted/)도 복원되게 둘 다 찾는다.
            # 중복창에서 지운 본 폴더 기존 항목은 본 폴더로 되돌린다.
            bundle = self.staging / entry["bundle"]
            if not bundle.exists():
                bundle = self.root / entry["bundle"]
            dest_root = self.root if entry.get("source") == "main" \
                else self.staging
            for rel in entry.get("moved", []):
                src = bundle / rel
                dest = dest_root / rel
                if src.exists() and not dest.exists():
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(src), str(dest))
            self.insert_injected(dest_root, entry.get("injected"))
            if entry.get("source") == "main":
                self._adjust_about_count(kind, +1)
                if entry.get("was_passed") and \
                        name not in self.state["passed"]:
                    self.state["passed"].append(name)
                lines = entry.get("exception_lines") or []
                if lines:
                    path = self.exception_file(
                        Item(name, kind, self.root, self.root))
                    text = path.read_text(encoding="utf-8") \
                        if path.exists() else ""
                    add = [ln for ln in lines if ln.strip() not in text]
                    if add:
                        if text and not text.endswith("\n"):
                            text += "\n"
                        path.write_text(
                            text + "".join(
                                ln if ln.endswith("\n") else ln + "\n"
                                for ln in add),
                            encoding="utf-8")
        self.save_state()
        self.refresh_items()
        return name

# ---------------------------------------------------------------- 합성/편집

def adjust_vertical_thickness(img, factor):
    """상하 두께만 줄이거나 늘리되 굴곡(중심선)은 그대로 둔다.

    세로 크기(sy)를 줄이면 밴드 전체가 납작해져 굴곡까지 눌린다.
    대신 열(column)마다 알파 구간(run)의 중심 y를 구해 그 중심선을
    고정한 채 구간 두께만 factor배로 바꾼다. 중심선 곡선이 그대로라
    아치 굴곡은 유지되고 밴드만 얇아진다. 위/아래 가장자리 4px
    (외곽선)은 압축하지 않아 외곽선 두께도 유지한다. 키가 큰
    구간(몸통·긴 꼬리 등)은 적용을 점차 줄여(48px 이하 전부,
    96px 이상 없음) 전체 실루엣이 찌그러지지 않게 한다.
    """
    if abs(factor - 1.0) < 0.005:
        return img
    img = img.convert("RGBA")
    w, h = img.size
    px = img.load()
    # 열마다 알파 구간 수집
    col_runs = []
    for x in range(w):
        runs = []
        y = 0
        while y < h:
            if px[x, y][3] > 8:
                y0 = y
                while y < h and px[x, y][3] > 8:
                    y += 1
                if y - y0 >= 3:
                    runs.append([x, y0, y - 1])
            else:
                y += 1
        col_runs.append(runs)
    # 겹치는 구간끼리 트랙으로 이어 중심선을 부드럽게 다듬는다
    tracks = []
    prev = {}  # track id -> (x, y0, y1)
    for x, runs in enumerate(col_runs):
        used = set()
        for run in runs:
            best = None
            for tid, (pxx, py0, py1) in prev.items():
                if pxx == x - 1 and tid not in used and \
                        run[1] <= py1 and py0 <= run[2]:
                    best = tid
                    break
            if best is None:
                best = len(tracks)
                tracks.append([])
            used.add(best)
            run.append(best)
            tracks[best].append(run)
        prev = {run[3]: (x, run[1], run[2]) for run in runs}
    # 트랙별 중심/반두께 이동평균 (창 5)
    smoothed = {}
    for tid, runs in enumerate(tracks):
        centers = [(r[1] + r[2]) / 2 for r in runs]
        halves = [(r[2] - r[1] + 1) / 2 for r in runs]
        if len(runs) >= 5:
            def avg(vals, i):
                lo = max(0, i - 2)
                hi = min(len(vals), i + 3)
                return sum(vals[lo:hi]) / (hi - lo)
            centers = [avg(centers, i) for i in range(len(runs))]
            halves = [avg(halves, i) for i in range(len(runs))]
        for r, c, half in zip(runs, centers, halves):
            smoothed[(r[0], r[1])] = (c, half)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    opx = out.load()
    all_runs = [r for runs in col_runs for r in runs]
    # 큰 구간부터 그려 작은 장식이 위에 오게 한다
    all_runs.sort(key=lambda r: r[2] - r[1], reverse=True)
    for x, y0, y1, _tid in all_runs:
        c, half = smoothed[(x, y0)]
        height = half * 2
        taper = max(0.0, min(1.0, (96.0 - height) / 48.0))
        eff = 1.0 + (factor - 1.0) * taper
        if abs(eff - 1.0) < 0.005:
            out.alpha_composite(img.crop((x, y0, x + 1, y1 + 1)), (x, y0))
            continue
        new_half = max(1.5, half * eff)
        e_src = min(4.0, half * 0.45)
        e_dst = min(e_src, new_half * 0.8)
        oy0 = max(0, int(c - new_half))
        oy1 = min(h - 1, int(c + new_half + 0.5))
        for oy in range(oy0, oy1 + 1):
            v = oy + 0.5 - (c + 0.5)
            av = abs(v)
            if av > new_half:
                continue
            if av >= new_half - e_dst and e_dst > 0:
                u = (half - (new_half - av) * (e_src / e_dst))
                if v < 0:
                    u = -u
            else:
                denom = max(new_half - e_dst, 0.5)
                u = v * (half - e_src) / denom
            sy = c + 0.5 + u - 0.5
            y_lo = int(sy // 1)
            frac = sy - y_lo
            acc = [0.0, 0.0, 0.0, 0.0]
            for yy, wt in ((y_lo, 1 - frac), (y_lo + 1, frac)):
                if 0 <= yy < h and wt > 0:
                    r, g, b, a = px[x, yy]
                    acc[0] += r * a * wt
                    acc[1] += g * a * wt
                    acc[2] += b * a * wt
                    acc[3] += a * wt
            if acc[3] <= 0:
                continue
            a_out = int(round(acc[3]))
            if a_out <= 0:
                continue
            rgb = tuple(int(round(acc[i] / acc[3])) for i in range(3))
            old = opx[x, oy]
            if old[3] == 0:
                opx[x, oy] = rgb + (a_out,)
            else:
                # 이미 그려진 구간 위에 알파 합성
                aa = a_out / 255
                opx[x, oy] = tuple(
                    int(round(rgb[i] * aa + old[i] * (1 - aa)))
                    for i in range(3)) + (max(old[3], a_out),)
    return out



def bend_vertical(img, amount):
    """휘어짐: 좌우 가장자리는 올리고 가운데는 내리는 오목 효과.

    amount(px) 양수 = 오목(가장자리 위, 가운데 아래), 음수 = 볼록.
    내용 bbox를 기준으로 열마다 포물선만큼 세로 이동만 시키므로
    밴드 두께는 그대로 유지되고 곡선만 휘어진다. 가운데는
    +amount/2, 가장자리는 -amount/2만큼 움직여 전체 위치는 유지된다.
    """
    if not amount:
        return img
    img = img.convert("RGBA")
    w, h = img.size
    bbox = img.getchannel("A").getbbox()
    if not bbox:
        return img
    x0, y0, x1, y1 = bbox
    cx = (x0 + x1 - 1) / 2
    half_w = max((x1 - x0) / 2, 1.0)
    px = img.load()
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    opx = out.load()
    pad = int(abs(amount)) + 2
    oy0 = max(0, y0 - pad)
    oy1 = min(h - 1, y1 - 1 + pad)
    for x in range(x0, x1):
        u = max(-1.0, min(1.0, (x - cx) / half_w))
        shift = amount * (0.5 - u * u)
        for oy in range(oy0, oy1 + 1):
            sy = oy - shift
            y_lo = int(sy // 1)
            frac = sy - y_lo
            acc = [0.0, 0.0, 0.0, 0.0]
            for yy, wt in ((y_lo, 1 - frac), (y_lo + 1, frac)):
                if 0 <= yy < h and wt > 0:
                    r, g, b, a = px[x, yy]
                    if a:
                        acc[0] += r * a * wt
                        acc[1] += g * a * wt
                        acc[2] += b * a * wt
                        acc[3] += a * wt
            if acc[3] <= 0:
                continue
            a_out = int(round(acc[3]))
            if a_out > 0:
                opx[x, oy] = tuple(
                    int(round(acc[i] / acc[3])) for i in range(3)) + (a_out,)
    return out


class Transform:
    """방향 하나의 편집값. dx/dy는 텍스처 픽셀, sx/sy는 배율.

    angle은 기울기(도). 양수 = 시계 방향(D), 음수 = 반시계 방향(A).
    측면(east) 방향축을 맞출 때 쓴다.
    """
    shear_comp_default = False  # G로 켜면 다음 항목에도 계속 유지

    def __init__(self):
        self.dx = 0
        self.dy = 0
        self.sx = 1.0
        self.sy = 1.0
        self.angle = 0.0
        self.shear = 0.0  # 비틀기(전단): y에 비례해 x 이동
        self.shear_comp = Transform.shear_comp_default
        self.flip = False  # 좌우 반전 (H 키 / 버튼)
        self.flip_y = False  # 상하 반전 (Shift+H / 버튼)
        self.thick = 1.0  # 상하 두께 배율 (T 줄이기 / Shift+T 늘리기)
        self.bend = 0.0  # 휘어짐 px (U 오목 / Y 볼록, 두께 유지)

    @property
    def changed(self):
        return (self.dx or self.dy or self.sx != 1.0 or self.sy != 1.0
                or self.angle != 0.0 or self.shear != 0.0 or self.flip
                or self.flip_y or self.thick != 1.0 or self.bend != 0.0)

    def apply_to_image(self, img, pivot=None):
        """원본 캔버스 크기 그대로 확대/축소 + 이동 + 기울인 이미지.

        기울기는 pivot(캔버스 좌표)을 축으로 돈다. pivot이 없으면
        캔버스 중심. 미리보기와 W 반영이 같은 pivot을 써야 화면과
        실제 텍스처가 일치한다 (tilt_pivot 참고).
        """
        w, h = img.size
        if self.flip:
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
        if self.flip_y:
            img = img.transpose(Image.FLIP_TOP_BOTTOM)
        if self.thick != 1.0:
            img = adjust_vertical_thickness(img, self.thick)
        nw = max(1, round(w * self.sx))
        nh = max(1, round(h * self.sy))
        resized = img.resize((nw, nh), Image.LANCZOS) \
            if (nw, nh) != (w, h) else img
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        canvas.alpha_composite(
            resized, (round((w - nw) / 2) + self.dx,
                      round((h - nh) / 2) + self.dy))
        if self.bend:
            canvas = bend_vertical(canvas, self.bend)
        if self.shear:
            py = (pivot or (w / 2, h / 2))[1]
            canvas = canvas.transform(
                (w, h), Image.AFFINE,
                (1, -self.shear, self.shear * py, 0, 1, 0),
                resample=Image.BICUBIC)
        angle = self.angle
        if self.shear_comp and self.shear:
            # 전단의 회전 성분만 상쇄 (극분해): atan(shear/2)만큼 반대 회전.
            # 세로축 기울어짐이 절반으로 줄고 전체가 돌아간 느낌이 사라진다.
            import math
            angle += math.degrees(math.atan(self.shear / 2))
        if angle:
            # PIL rotate는 양수가 반시계라 부호를 뒤집는다
            canvas = canvas.rotate(
                -angle, resample=Image.BICUBIC,
                center=pivot or (w / 2, h / 2))
        return canvas

    def describe(self):
        return (f"이동 {self.dx:+d},{self.dy:+d}px  "
                f"가로 {self.sx * 100:.0f}%  세로 {self.sy * 100:.0f}%  "
                f"기울기 {self.angle:+g}°  비틀기 {self.shear:+.2f}"
                + ("  좌우 반전" if self.flip else "")
                + ("  상하 반전" if self.flip_y else "")
                + (f"  두께 {self.thick:.0%}" if self.thick != 1.0 else "")
                + (f"  휘어짐 {self.bend:+g}px" if self.bend else ""))

    def describe_compact(self, include_angle=False):
        text = (f"이동 {self.dx:+d},{self.dy:+d}px · "
                f"가로 {self.sx:.0%} × 세로 {self.sy:.0%}")
        if include_angle or self.angle:
            text += f" · 기울기 {self.angle:+g}°"
        if self.shear:
            text += f" · 비틀기 {self.shear:+.2f}"
            if self.shear_comp:
                text += " (회전보정)"
        if self.flip:
            text += " · 좌우 반전"
        if self.flip_y:
            text += " · 상하 반전"
        if self.thick != 1.0:
            text += f" · 두께 {self.thick:.0%}"
        if self.bend:
            text += f" · 휘어짐 {self.bend:+g}px"
        return text


def tilt_pivot(item, direction, size):
    """기울기 회전축 (캔버스 좌표).

    옷은 허리 중심(128 캔버스 y=72)이 축이라 기울여도 허리 위치가
    어긋나지 않고, 모자·헤어는 머리 중심(y=55)이 축이다. 캔버스
    너비를 기준으로 비례시킨다 (160 옷, 256 헤어 등).
    """
    w, h = size
    frac = 72 / 128 if item.kind == "clothing" else 55 / 128
    return (w / 2, w * frac)


def with_opacity(img, opacity):
    """알파에 불투명도(0~1)를 곱한 복사본. 1이면 그대로 돌려준다."""
    opacity = max(0.0, min(1.0, float(opacity)))
    img = img.convert("RGBA")
    if opacity >= 0.999:
        return img
    img.putalpha(img.getchannel("A").point(
        lambda v: round(v * opacity)))
    return img


def ghost(img, factor=GHOST):
    return with_opacity(img, factor)


def rainbow_dye_overlay(cloth, item, direction, transform):
    """염색 마스크 흰 부위를 흐르는 무지개로 표시 (화면 전용)."""
    import colorsys, time
    mask = Image.open(item.mask_path(direction)).convert("L")
    if transform is not None and transform.changed:
        mask = transform.apply_to_image(
            mask.convert("RGBA"),
            pivot=tilt_pivot(item, direction, mask.size)).convert("L")
    if mask.size != cloth.size:
        mask = mask.resize(cloth.size, Image.LANCZOS)
    w, h = cloth.size
    phase = time.time() * 0.35
    rainbow = Image.new("RGBA", (w, h))
    px = rainbow.load()
    for x in range(w):
        hue = (x / max(w, 1) + phase) % 1.0
        r, g, b = (int(c * 255) for c in colorsys.hsv_to_rgb(hue, 0.85, 1.0))
        for y in range(h):
            px[x, y] = (r, g, b, 255)
    # 마스크 흰 부위만 무지개로 교체, 알파는 원본 유지
    out = cloth.copy()
    out.paste(rainbow, (0, 0), mask)
    out.putalpha(cloth.getchannel("A"))
    return out


class Composer:
    """몸/얼굴 기준 png 고정 + 아이템 텍스처 합성. 프리뷰 규격과 동일 기하."""
    def __init__(self, root):
        self.ref = Path(root) / "docs" / "body-reference"
        self._cache = {}

    def _load(self, path):
        if path not in self._cache:
            self._cache[path] = Image.open(path).convert("RGBA")
        return self._cache[path].copy()

    def body(self, direction):
        path = self.ref / f"Naked_Thin_{direction}.png"
        if not path.exists() and direction == "west":
            return self.body("east")  # west는 우측 몸통 기준
        return self._load(path)

    def head(self, direction):
        if direction == "west":
            return self.head("east")  # west는 우측 기준
        for prefix in ("Thin_Average_Normal", "Female_Average_Normal"):
            path = self.ref / f"{prefix}_{direction}.png"
            if path.exists():
                return self._load(path)
        raise FileNotFoundError(f"얼굴 기준 png 없음: {direction}")

    def sample_hair(self, direction):
        """샘플 헤어 Matriarch_<방향>.png. 없으면 None (표시만 생략)."""
        path = self.ref / f"Matriarch_{direction}.png"
        if not path.exists() and direction == "west":
            east = self.sample_hair("east")
            return east
        return self._load(path) if path.exists() else None

    def panel(self, item, direction, transform, bottom,
              hair_visible=True, sample_hair=False,
              hair_opacity=DEFAULT_HAIR_OPACITY,
              body_opacity=DEFAULT_BODY_OPACITY, show_clip=False,
              extras=None, current_eff=None):
        """192x288 패널 한 장. bottom=True면 아래 절반(몸 반투명 우선).

        sample_hair=True면 Matriarch 샘플 헤어를 화면 합성에만 얹는다
        (옷 위 / 모자 아래). hair_visible=False면 샘플 헤어만 숨기고,
        헤어 항목의 후보 헤어는 항상 표시한다.
        hair_opacity는 샘플 헤어와 헤어 항목에, body_opacity는
        몸/얼굴 기준 png에 곱해진다. 아래 절반은 기존 반투명
        GHOST에 body_opacity가 추가로 곱해진다. 저장 프리뷰는
        기본값(둘 다 불투명)으로 만들어 규격이 바뀌지 않는다.
        """
        cloth = Image.open(item.tex_path(direction)).convert("RGBA")
        if transform is not None and transform.changed:
            cloth = transform.apply_to_image(
                cloth, pivot=tilt_pivot(item, direction, cloth.size))
        if show_clip and item.mask_path(direction).exists():
            cloth = rainbow_dye_overlay(
                cloth, item, direction, transform)
        if item.kind == "hair":
            cloth = with_opacity(cloth, hair_opacity)
        s = cloth.width
        body, head = self.body(direction), self.head(direction)
        if s != 128:
            body = body.resize((s, s), Image.LANCZOS)
            head = head.resize((s, s), Image.LANCZOS)
        y = round(52 * s / 128)          # 몸통 y
        hy = y - round(HEAD_RISE * s / 128)  # 머리 y
        item_y = hy if item.kind in ("hair", "headwear") else y
        # 머리·헤어·헤드웨어는 HEAD_SCALE 배율로 캔버스 중심 기준 확대
        def head_scaled(img):
            ns = round(s * HEAD_SCALE)
            return img.resize((ns, ns), Image.LANCZOS), -round((ns - s) / 2)
        head, hx = head_scaled(head)
        if direction in ("east", "west"):
            hx += round(HEAD_EAST_SHIFT * s / 128)
        if item.kind in ("hair", "headwear"):
            cloth, cx = head_scaled(cloth)
            if direction in ("east", "west"):
                cx += round(HEAD_EAST_SHIFT * s / 128)
        else:
            cx = 0
        # 샘플 헤어는 헤어 텍스처와 같은 자리(머리 y)에, 캔버스 너비에
        # 맞춰 축소해 얹는다 (Matriarch 원본 256x256).
        sample = None
        if sample_hair and hair_visible and item.kind != "hair":
            sample = self.sample_hair(direction)
            if sample is not None and sample.width != s:
                sample = sample.resize((s, s), Image.LANCZOS)
            if sample is not None:
                sample, _sx = head_scaled(sample)
            if sample is not None:
                sample = with_opacity(sample, hair_opacity)
        # def 옵션 반영 합성: 현재 항목 + 지정 샘플들을 한 스택으로.
        rot_name = direction.capitalize()
        layer_order = {"LillyClothes_Layer_Bottom": 20,
                       "LillyClothes_Layer_Top": 25,
                       "LillyClothes_Layer_Outer": 30,
                       "LillyClothes_Layer_Coat": 35,
                       "LillyClothes_Layer_Belt": 45, "Belt": 45,
                       "LillyClothes_Layer_Overhead": 50, "Overhead": 50,
                       "EyeCover": 55,
                       "LillyClothes_Layer_Earrings": 52,
                       "LillyClothes_Layer_Back": 44,
                       "LillyClothes_Layer_Halo": 53,
                       "LillyClothes_Layer_Neck": 46,
                       "OnSkin": 10, "Middle": 15,
                       "Shell": 32}
        entries = []

        layer_defaults = {
            "LillyClothes_Layer_Outer": ({"TorsoUpper", "TorsoLower"},
                                         False),
            "LillyClothes_Layer_Belt": ({"WaistAccessory"}, False),
            "LillyClothes_Layer_Overhead": ({"HeadTop"}, False),
            "LillyClothes_Layer_Bottom": ({"TorsoLower"}, False),
            "LillyClothes_Layer_Top": ({"TorsoUpper"}, False),
            "LillyClothes_Layer_Coat": ({"TorsoUpper", "TorsoLower"},
                                        False),
            "LillyClothes_Layer_Back": ({"BackAccessory"},
                                        rot_name == "South"),
            "LillyClothes_Layer_Halo": ({"HeadTop"},
                                        rot_name == "South"),
            "LillyClothes_Layer_Neck": ({"ChestAccessory"}, False),
            "LillyClothes_Layer_Earrings": ({"Ears"}, False),
            "EyeCover": ({"Eyes"}, False), "Overhead": ({"HeadTop"},
                                                        False),
            "Belt": ({"WaistAccessory"}, False),
            "Middle": ({"TorsoUpper", "TorsoLower"}, True),
            "Shell": ({"TorsoUpper", "TorsoLower"}, True),
        }
        head_areas = {"Eyes", "Ears", "HeadTop"}

        def add_entry(it, eff, img, x, y):
            eff = eff or {}
            visible = (eff.get("visible_by_rot") or {}).get(rot_name)
            if visible is False:
                return
            layers = eff.get("layers") or set()
            behind = (eff.get("behind_by_rot") or {}).get(rot_name)
            if behind is None and eff.get("inherit_missing"):
                for layer in layers:
                    if layer in layer_defaults:
                        behind = layer_defaults[layer][1]
                        break
            if behind is None and layers & {
                    "LillyClothes_Layer_Back", "LillyClothes_Layer_Halo"}:
                behind = rot_name == "South"
            if behind is None:
                behind = eff.get("behind", False)
            areas = set(eff.get("areas") or set())
            if not areas:
                for layer in layers:
                    if layer in layer_defaults:
                        areas |= layer_defaults[layer][0]
            order = (eff.get("order_by_rot") or {}).get(
                rot_name, eff.get("render_order"))
            if order is None:
                order = max([layer_order.get(l, 30)
                             for l in (eff.get("layers") or [])] or [30])
                if it.kind == "hair":
                    order = 48
            entries.append({"img": img, "x": x, "y": y,
                            "behind": bool(behind), "order": order,
                            "kind": it.kind, "areas": areas,
                            "head": bool(areas & head_areas)})

        add_entry(item, current_eff, cloth, cx, item_y + cx)
        for ex in (extras or []):
            it, eff = ex["item"], ex.get("eff") or {}
            if it.name == item.name:
                continue
            try:
                img = Image.open(it.tex_path(direction)).convert("RGBA")
            except (OSError, ValueError):
                continue
            if img.width != s:
                img = img.resize((s, s), Image.LANCZOS)
            if it.kind in ("hair", "headwear"):
                img, ex_x = head_scaled(img)
                if direction in ("east", "west"):
                    ex_x += round(HEAD_EAST_SHIFT * s / 128)
                add_entry(it, eff, img, ex_x, hy + ex_x)
            else:
                add_entry(it, eff, img, 0, y)
        entries.sort(key=lambda e: e["order"])
        # 영역 가림: 비-Behind 상위 항목이 같은 중심의 영역을 전부
        # 포함하면 하위 항목 그래픽 생략 (Manager 규칙)
        if not bottom:
            entries = [e for e in entries if not any(
                o is not e and not o["behind"] and o["head"] == e["head"]
                and o["order"] > e["order"] and e["areas"]
                and e["areas"] <= o["areas"] for o in entries)]
        panel = Image.new("RGBA", (s, int(s * 1.5)), (0, 0, 0, 0))
        if bottom:  # 아이템 스택 뒤, 몸/머리 앞 반투명
            sample_done = False
            for e in entries:
                if sample is not None and not sample_done and \
                        not e["behind"] and e["order"] >= 48:
                    panel.alpha_composite(sample, (hx, hy + hx))
                    sample_done = True
                panel.alpha_composite(e["img"], (e["x"], e["y"]))
            if sample is not None and not sample_done:
                panel.alpha_composite(sample, (hx, hy + hx))
            if item.kind != "hair":
                panel.alpha_composite(
                    ghost(body, GHOST * body_opacity), (0, y))
            panel.alpha_composite(
                ghost(head, GHOST * body_opacity), (hx, hy + hx))
        else:
            for e in entries:
                if e["behind"]:
                    panel.alpha_composite(e["img"], (e["x"], e["y"]))
            if item.kind != "hair" or extras:
                panel.alpha_composite(with_opacity(body, body_opacity),
                                      (0, y))
            head_done = False
            for e in entries:
                if e["behind"]:
                    continue
                if not head_done and (e["order"] >= 44 or e["head"]
                                      or e["kind"] in ("hair",
                                                       "headwear")):
                    panel.alpha_composite(
                        with_opacity(head, body_opacity), (hx, hy + hx))
                    if sample is not None:
                        panel.alpha_composite(sample, (hx, hy + hx))
                    head_done = True
                panel.alpha_composite(e["img"], (e["x"], e["y"]))
            if not head_done:
                panel.alpha_composite(with_opacity(head, body_opacity),
                                      (hx, hy + hx))
                if sample is not None:
                    panel.alpha_composite(sample, (hx, hy + hx))
        if show_clip:
            # 텍스처 캔버스 밖(잘리는 영역)을 붉게 표시
            x0, y0 = cx, item_y + cx
            x1, y1 = x0 + cloth.width, y0 + cloth.height
            shade = Image.new("RGBA", panel.size, (255, 40, 40, 46))
            ImageDraw.Draw(shade).rectangle(
                [x0, y0, x1 - 1, y1 - 1], fill=(0, 0, 0, 0))
            panel.alpha_composite(shade)
            ImageDraw.Draw(panel).rectangle(
                [x0, y0, x1 - 1, y1 - 1], outline=(255, 60, 60, 255),
                width=max(1, s // 128))
        resize = Image.NEAREST if s == 128 else Image.LANCZOS
        return panel.resize((192, 288), resize)

    def compose(self, item, transforms, hair_visible=True,
                sample_hair=False,
                hair_opacity=DEFAULT_HAIR_OPACITY,
                body_opacity=DEFAULT_BODY_OPACITY, show_clip=False,
                extras=None, current_eff=None, dirs=None):
        """576x576 전체 (위 아이템 우선 / 아래 몸 반투명 우선).

        기본값은 저장 프리뷰용이라 샘플 헤어를 넣지 않는다. 판정
        화면에서만 sample_hair=True로 Matriarch를 얹어 보여준다.
        """
        dirs = dirs or DIRS
        canvas = Image.new("RGBA", (192 * len(dirs), 576), BG)
        for i, d in enumerate(dirs):
            t = transforms.get(d) if transforms else None
            canvas.alpha_composite(
                self.panel(item, d, t, bottom=False,
                           hair_visible=hair_visible,
                           sample_hair=sample_hair,
                           hair_opacity=hair_opacity,
                           body_opacity=body_opacity, show_clip=show_clip,
                           extras=extras, current_eff=current_eff),
                (i * 192, 0))
            canvas.alpha_composite(
                self.panel(item, d, t, bottom=True,
                           hair_visible=hair_visible,
                           sample_hair=sample_hair,
                           hair_opacity=hair_opacity,
                           body_opacity=body_opacity, show_clip=show_clip,
                           extras=extras, current_eff=current_eff),
                (i * 192, 288))
        return canvas

    def write_preview(self, item):
        out = item.preview_path()   # 항목이 있는 폴더(bak) 쪽에 재생성
        out.parent.mkdir(parents=True, exist_ok=True)
        self.compose(item, None).convert("RGB").save(out, optimize=True)
        return out



# ---------------------------------------------------------------- 검사 (통일)
# 검사 기준은 여기 한곳(audit_item)에만 둔다. 전체 검사(audit_all)와
# 단일 항목 검사(--audit-item)가 같은 함수를 쓴다. 제작 브리프나
# 작업 스크립트에서 따로 수치를 재검사하지 않는다 (프리뷰 눈 확인은 병행).
# 기준 (2026-12-27 갱신):
# - 옷(본체): 방향·아이콘 256, 윗단 y96~104(목장식 y88~95 허용 메모),
#   밑단 y200~248(미니 200~216·보통 224~232·롱 240~248),
#   south/north 폭 100~112(113~128 케이프·넓은 치마 허용 메모, 128 초과 실패),
#   중심 x128±8, 방향별 밑단 차이 16 이내, east 중심 x119±10,
#   east 몸통 덮임 92% 이상, south=north 동일 금지.
# - 옷 장식품(Layer_Belt·EyeCover): 본체 좌표 기준 적용 안 함.
#   256·아이콘·방향 존재·south=north 동일만 본다.
# - 헤어: 256 정사각(west 있으면 같이), 경계 닿음 금지,
#   돔 윗단 y40~80, 중심 x128±10, 회색조.
#   내용 폭 (2026-12-27 분포 측정: bak 표준 152, 통과 p90 168,
#   통과 최대 227은 바닥까지 퍼지는 웨이브): south/north/west
#   170 초과 메모, 235 초과 문제(머리 2배급). east 160 초과
#   메모, 175 초과 문제(통과 최대 173). east 중심 x95~140
#   (통과 101~131, 긴 뒷머리 때문에 왼쪽 치우침은 정상).
# - 헤드웨어: 방향 존재, south=north 동일 금지,
#   south 밑단 y160 초과면 얼굴 가림/커튼 의심,
#   north 밑단이 south보다 낮지 않으면 정면 높게·후면 낮게 위반.
def def_info(root):
    """Def에서 항목명 -> {parent, layers, groups}. 분류 표시·장식품 판별용."""
    import xml.etree.ElementTree as ET
    out = {}
    defs = Path(root) / "Defs"
    if not defs.is_dir():
        return out
    for path in defs.rglob("*.xml"):
        try:
            tree = ET.parse(path)
        except Exception:
            continue
        for node in tree.getroot().iter():
            dn = node.findtext("defName")
            if not dn:
                continue
            apparel = node.find("apparel")
            layers, groups = set(), set()
            layers_no_inherit = groups_no_inherit = False
            if apparel is not None:
                layers = {li.text.strip() for li in
                          apparel.findall("layers/li")
                          if li.text and li.text.strip()}
                groups = {li.text.strip() for li in
                          apparel.findall("bodyPartGroups/li")
                          if li.text and li.text.strip()}
                ln = apparel.find("layers")
                gn = apparel.find("bodyPartGroups")
                layers_no_inherit = bool(
                    ln is not None and ln.get("Inherit") == "False")
                groups_no_inherit = bool(
                    gn is not None and gn.get("Inherit") == "False")
            # defName 접두사가 Lilly_/LillyClothes_/Lilly_Lilly_로 갈려 있고
            # 항목명(텍스처 폴더명)도 접두사가 있을 수 있어, 벗기는 단계마다
            # 별칭으로 같은 정보를 등록한다.
            aliases, name = [dn], dn
            while name.startswith(("LillyClothes_", "Lilly_")):
                name = name.split("_", 1)[1]
                aliases.append(name)
            info = None
            for alias in aliases:
                if alias in out:
                    info = out[alias]
                    break
            if info is None:
                info = {"parent": None, "layers": set(), "groups": set(),
                        "layers_no_inherit": False,
                        "groups_no_inherit": False}
            for alias in aliases:
                out[alias] = info
            if node.get("ParentName"):
                info["parent"] = node.get("ParentName")
            info["layers"].update(layers)
            info["groups"].update(groups)
            info["layers_no_inherit"] |= layers_no_inherit
            info["groups_no_inherit"] |= groups_no_inherit
    return out


def def_layers(root):
    """항목명 -> 유효 착용 레이어 (부모 베이스 상속 포함)."""
    out = {}
    for name, info in def_info(root).items():
        layers = set(info["layers"])
        if not info.get("layers_no_inherit"):
            layers |= BASE_APPAREL.get(info.get("parent") or "",
                                       (set(), set()))[0]
        out[name] = layers
    return out


# Def 분류 캐시: Def 파일이 바뀌면 다시 읽는다 (제작 중 새 항목 반영)
_def_info_cache = {}


def cached_def_info(root):
    root = Path(root)
    cached = _def_info_cache.get(str(root))
    if cached and time.time() - cached[2] < 1.0:
        return cached[1]
    defs = root / "Defs"
    sig = None
    if defs.is_dir():
        try:
            sig = max((f.stat().st_mtime_ns for f in defs.rglob("*.xml")),
                      default=None)
        except OSError:
            sig = None
    if cached and cached[0] == sig:
        _def_info_cache[str(root)] = (sig, cached[1], time.time())
        return cached[1]
    info = def_info(root)
    _def_info_cache[str(root)] = (sig, info, time.time())
    return info


def item_kind_label(item):
    """에디터 표시용 분류. 텍스처 접미사가 아니라 Def 레이어 기준.

    장식품(타이·초커 등)은 _Thin 텍스처라 kind가 clothing으로 잡히므로,
    레이어를 봐야 옷 본체와 구분된다.
    """
    if item.kind == "hair":
        return "헤어"
    info = cached_def_info(item.root).get(item.name) or {}
    layers, groups = info.get("layers", set()), info.get("groups", set())
    parent = info.get("parent") or ""
    cover = "·".join(sorted(groups)) if groups else None
    if "LillyClothes_Layer_Earrings" in layers \
            or parent == "LillyClothes_EarringAccessoryBase":
        return f"귀걸이 악세 (LillyClothes_Layer_Earrings · 커버 {cover or 'Ears'})"
    if "EyeCover" in layers or parent == "LillyClothes_EyeCoverAccessoryBase":
        return f"안경·마스크 악세 (EyeCover · 커버 {cover or 'Eyes'})"
    if "LillyClothes_Layer_Top" in layers \
            or parent == "LillyClothes_TopBase":
        return f"상의 (LillyClothes_Layer_Top · 커버 {cover or 'Torso·Arms'})"
    if "LillyClothes_Layer_Bottom" in layers \
            or parent == "LillyClothes_BottomBase":
        return f"하의 (LillyClothes_Layer_Bottom · 커버 {cover or 'Waist·Legs'})"
    if "LillyClothes_Layer_Coat" in layers \
            or parent == "LillyClothes_CoatBase":
        return (f"외투 (LillyClothes_Layer_Coat · "
                f"커버 {cover or 'Torso·Arms·Legs'})")
    if "LillyClothes_Layer_Halo" in layers \
            or parent == "LillyClothes_HaloAccessoryBase":
        return (f"헤일로 악세 (LillyClothes_Layer_Halo · 정면 Behind · "
                f"커버 {cover or 'FullHead'})")
    if "LillyClothes_Layer_Back" in layers \
            or parent == "LillyClothes_BackAccessoryBase":
        return (f"등 악세 (LillyClothes_Layer_Back · 정면 Behind · "
                f"커버 {cover or 'Torso'})")
    if "LillyClothes_Layer_Neck" in layers \
            or parent == "LillyClothes_NeckAccessoryBase":
        return (f"목 장식 (LillyClothes_Layer_Neck · "
                f"커버 {cover or 'Neck'})")
    belt_bases = {
                  "LillyClothes_WaistAccessoryBase": "Waist",
                  "LillyClothes_TorsoAccessoryBase": "Torso",
                  "LillyClothes_LegsAccessoryBase": "Legs"}
    if "LillyClothes_Layer_Belt" in layers or parent in belt_bases:
        return (f"옷 장식품 (LillyClothes_Layer_Belt · "
                f"커버 {cover or belt_bases.get(parent, '부위 미지정')})")
    if parent == "LillyClothes_HeadBehindBase":
        return (f"머리 뒤 악세 (LillyClothes_Layer_Overhead · Behind · "
                f"커버 {cover or 'FullHead'})")
    if any("Overhead" in x for x in layers) \
            or parent == "LillyClothes_HeadwearBase":
        return (f"모자·머리 악세 (LillyClothes_Layer_Overhead · "
                f"커버 {cover or 'FullHead'})")
    if "LillyClothes_Layer_Outer" in layers \
            or parent == "LillyClothes_ClothingBase":
        # ClothingBase 상속이면 전신 11부위라 이름 나열 대신 요약한다.
        return (f"옷 본체 (LillyClothes_Layer_Outer · "
                f"커버 {cover or '전신'})")
    return f"{KIND_LABEL[item.kind]} (Def 레이어 없음)"


LAYER_FILTERS = [
    (None, "전체"),
    ("outer", "옷 본체 Outer"),
    ("top", "상의 Top"),
    ("bottom", "하의 Bottom"),
    ("belt", "옷 장식품 Belt"),
    ("neck", "목 장식 Neck"),
    ("coat", "외투 Coat"),
    ("back", "등 악세 Back"),
    ("halo", "헤일로 Halo"),
    ("headbehind", "머리 뒤 악세 Behind"),
    ("overhead", "모자·머리 Overhead"),
    ("eyecover", "안경·마스크 EyeCover"),
    ("earrings", "귀걸이 Earrings"),
    ("hair", "헤어"),
    ("unknown", "레이어 없음"),
]


def item_layer_key(item):
    """레이어별 개수/필터용 분류 키. Def 착용 레이어 기준."""
    if item.kind == "hair":
        return "hair"
    info = cached_def_info(item.root).get(item.name) or {}
    layers, parent = info.get("layers", set()), info.get("parent") or ""
    if "LillyClothes_Layer_Earrings" in layers \
            or parent == "LillyClothes_EarringAccessoryBase":
        return "earrings"
    if "EyeCover" in layers or parent == "LillyClothes_EyeCoverAccessoryBase":
        return "eyecover"
    if "LillyClothes_Layer_Top" in layers \
            or parent == "LillyClothes_TopBase":
        return "top"
    if "LillyClothes_Layer_Bottom" in layers \
            or parent == "LillyClothes_BottomBase":
        return "bottom"
    if "LillyClothes_Layer_Coat" in layers \
            or parent == "LillyClothes_CoatBase":
        return "coat"
    if "LillyClothes_Layer_Halo" in layers \
            or parent == "LillyClothes_HaloAccessoryBase":
        return "halo"
    if "LillyClothes_Layer_Back" in layers \
            or parent == "LillyClothes_BackAccessoryBase":
        return "back"
    if parent == "LillyClothes_HeadBehindBase":
        return "headbehind"
    if "LillyClothes_Layer_Neck" in layers \
            or parent == "LillyClothes_NeckAccessoryBase":
        return "neck"
    if "LillyClothes_Layer_Belt" in layers or parent in (
            "LillyClothes_WaistAccessoryBase",
            "LillyClothes_TorsoAccessoryBase",
            "LillyClothes_LegsAccessoryBase"):
        return "belt"
    if any("Overhead" in x for x in layers) \
            or parent == "LillyClothes_HeadwearBase":
        return "overhead"
    if "LillyClothes_Layer_Outer" in layers \
            or parent == "LillyClothes_ClothingBase":
        return "outer"
    return "unknown"


# 추상 베이스의 레이어/커버파츠 (상속 병합 결과 계산용)
BASE_APPAREL = {
    "LillyClothes_ClothingBase": (
        {"LillyClothes_Layer_Outer"},
        {"FullHead", "Neck", "Torso", "Shoulders", "Arms", "Hands",
         "LeftHand", "RightHand", "Waist", "Legs", "Feet"}),
    "LillyClothes_HeadwearBase": (
        {"LillyClothes_Layer_Overhead"}, {"FullHead"}),
    "LillyClothes_NeckAccessoryBase": (
        {"LillyClothes_Layer_Neck"}, {"Neck"}),
    "LillyClothes_WaistAccessoryBase": (
        {"LillyClothes_Layer_Belt"}, {"Waist"}),
    "LillyClothes_TorsoAccessoryBase": (
        {"LillyClothes_Layer_Belt"}, {"Torso"}),
    "LillyClothes_LegsAccessoryBase": (
        {"LillyClothes_Layer_Belt"}, {"Legs"}),
    "LillyClothes_EyeCoverAccessoryBase": ({"EyeCover"}, {"Eyes"}),
    "LillyClothes_EarringAccessoryBase": (
        {"LillyClothes_Layer_Earrings"}, {"Ears"}),
    "LillyClothes_TopBase": (
        {"LillyClothes_Layer_Top"},
        {"Neck", "Torso", "Shoulders", "Arms", "Hands",
         "LeftHand", "RightHand"}),
    "LillyClothes_BottomBase": (
        {"LillyClothes_Layer_Bottom"}, {"Waist", "Legs"}),
    "LillyClothes_BackAccessoryBase": (
        {"LillyClothes_Layer_Back"}, {"Torso"}),
    "LillyClothes_HaloAccessoryBase": (
        {"LillyClothes_Layer_Halo"}, {"FullHead"}),
    "LillyClothes_HeadBehindBase": (
        {"LillyClothes_Layer_Overhead"}, {"FullHead"}),
    "LillyClothes_CoatBase": (
        {"LillyClothes_Layer_Coat"},
        {"Neck", "Torso", "Shoulders", "Arms", "Hands",
         "LeftHand", "RightHand", "Waist", "Legs"}),
}



# ---------------------------------------------------------------- Def XML 편집
# 미리보기와 레이어별 패널 사이 영역에서 현재 항목 Def 값을 직접 수정한다.
# 레이어/커버파츠/영역은 알려진 목록을 체크박스로 켜고 끄며, 저장 시
# 자식 Def 블록을 XML 파일에 다시 쓴다. 베이스 기본값과 같으면 자식
# 재기재를 지워 상속으로 돌아간다.
KNOWN_LAYERS = ["LillyClothes_Layer_Bottom", "LillyClothes_Layer_Top",
                "LillyClothes_Layer_Outer", "LillyClothes_Layer_Coat",
                "LillyClothes_Layer_Belt", "LillyClothes_Layer_Overhead",
                "LillyClothes_Layer_Earrings", "LillyClothes_Layer_Back",
                "LillyClothes_Layer_Halo", "LillyClothes_Layer_Neck",
                "EyeCover", "OnSkin", "Middle", "Shell", "Belt",
                "Overhead"]
KNOWN_GROUPS = ["FullHead", "UpperHead", "Eyes", "Ears", "Neck", "Torso",
                "Shoulders", "Arms", "Hands", "LeftHand", "RightHand",
                "Waist", "Legs", "Feet"]
ROTATIONS = ["North", "South", "East", "West"]
KNOWN_AREAS = ["TorsoUpper", "TorsoLower", "ChestAccessory",
               "WaistAccessory", "BackAccessory", "Eyes", "Ears",
               "HeadTop"]
KNOWN_BASES = ["LillyClothes_ClothingBase", "LillyClothes_TopBase",
               "LillyClothes_BottomBase", "LillyClothes_CoatBase",
               "LillyClothes_NeckAccessoryBase",
               "LillyClothes_WaistAccessoryBase",
               "LillyClothes_TorsoAccessoryBase",
               "LillyClothes_LegsAccessoryBase",
               "LillyClothes_BackAccessoryBase",
               "LillyClothes_EyeCoverAccessoryBase",
               "LillyClothes_EarringAccessoryBase",
               "LillyClothes_HeadwearBase",
               "LillyClothes_HaloAccessoryBase",
               "LillyClothes_HeadBehindBase"]
# 베이스별 확장 기본값 (areas, Behind) - Apparel_Base.xml과 일치해야 한다
BASE_EXTENSION = {
    "LillyClothes_ClothingBase": ({"TorsoUpper", "TorsoLower"}, False),
    "LillyClothes_TopBase": ({"TorsoUpper"}, False),
    "LillyClothes_BottomBase": ({"TorsoLower"}, False),
    "LillyClothes_CoatBase": ({"TorsoUpper", "TorsoLower"}, False),
    "LillyClothes_NeckAccessoryBase": ({"ChestAccessory"}, False),
    "LillyClothes_WaistAccessoryBase": ({"WaistAccessory"}, False),
    "LillyClothes_TorsoAccessoryBase": ({"ChestAccessory"}, False),
    "LillyClothes_LegsAccessoryBase": ({"TorsoLower"}, False),
    "LillyClothes_BackAccessoryBase": ({"BackAccessory"}, False),
    "LillyClothes_HaloAccessoryBase": ({"HeadTop"}, False),
    "LillyClothes_EyeCoverAccessoryBase": ({"Eyes"}, False),
    "LillyClothes_EarringAccessoryBase": ({"Ears"}, False),
    "LillyClothes_HeadwearBase": ({"HeadTop"}, False),
    "LillyClothes_HeadBehindBase": ({"HeadTop"}, True),
}
# 베이스 방향별 Behind 기본값 (Apparel_Base.xml과 일치)
BASE_SHELL = {}
BASE_BEHIND_BY_ROT = {
    "LillyClothes_BackAccessoryBase": {"South": True},
    "LillyClothes_HaloAccessoryBase": {"South": True},
    "LillyClothes_EarringAccessoryBase": {"East": False, "West": False},
}


def refresh_base_maps(root):
    """Apparel_Base.xml을 읽어 베이스 기본값 맵을 실제 Def와 동기화."""
    import xml.etree.ElementTree as ET
    path = Path(root) / "Defs" / "Apparel" / "Apparel_Base.xml"
    if not path.exists():
        # bak에는 베이스가 없으니 본 폴더에서 찾는다
        path = Path(root).parent / "Lilly-Clothes" / "Defs" / \
            "Apparel" / "Apparel_Base.xml"
    if not path.exists():
        return
    try:
        tree = ET.parse(path)
    except Exception:
        return
    raw = {}
    for node in tree.getroot().findall("ThingDef"):
        name = node.get("Name")
        if not name:
            continue
        block = ET.tostring(node, encoding="unicode")
        vals = parse_def_values(block)
        vals["parent"] = node.get("ParentName") or ""
        raw[name] = vals

    def resolve(name, seen=()):
        if name not in raw or name in seen:
            return {"layers": set(), "groups": set(), "areas": set(),
                    "behind": False, "behind_by_rot": {},
                    "shell_behind_head": None}
        v = raw[name]
        base = resolve(v["parent"], seen + (name,))
        return {
            "layers": v["layers"] if v["layers_no_inherit"]
            else base["layers"] | v["layers"],
            "groups": v["groups"] if v["groups_no_inherit"]
            else base["groups"] | v["groups"],
            "areas": v["areas"] if v["ext_no_inherit"]
            else base["areas"] | v["areas"],
            "behind": v["behind"] if v["ext_no_inherit"]
            else (base["behind"] or v["behind"]),
            "behind_by_rot": dict(v.get("behind_by_rot") or {})
            if v["ext_no_inherit"] else {
                **base["behind_by_rot"],
                **(v.get("behind_by_rot") or {})},
            "shell_behind_head": v["shell_behind_head"]
            if v["shell_behind_head"] is not None
            else base["shell_behind_head"],
        }

    for name in raw:
        r = resolve(name)
        BASE_APPAREL[name] = (r["layers"], r["groups"])
        BASE_EXTENSION[name] = (r["areas"], r["behind"])
        if r["behind_by_rot"]:
            BASE_BEHIND_BY_ROT[name] = r["behind_by_rot"]
        elif name in BASE_BEHIND_BY_ROT:
            del BASE_BEHIND_BY_ROT[name]
        BASE_SHELL[name] = r["shell_behind_head"]



def find_def_block(root, name):
    """항목 Def 블록이 있는 (파일, 블록텍스트, defName) 또는 None."""
    root = Path(root)
    defs = root / "Defs"
    if not defs.is_dir():
        return None
    for xml in sorted(defs.rglob("*.xml")):
        try:
            text = xml.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for m in re.finditer(r"[ \t]*<(\w+Def)(?:\s[^>]*)?>.*?</\1>\n?",
                             text, re.S):
            block = m.group(0)
            dn = re.search(r"<defName>([^<]+)</defName>", block)
            if dn and (dn.group(1) == name
                       or dn.group(1).endswith("_" + name)):
                return xml, block, dn.group(1)
    return None


def parse_def_values(block):
    """Def 블록에서 편집 가능한 값들을 읽는다."""
    import xml.etree.ElementTree as ET
    node = ET.fromstring(block.strip())
    apparel = node.find("apparel")
    def li_set(parent, tag):
        if parent is None:
            return set(), False
        el = parent.find(tag)
        if el is None:
            return set(), False
        return ({li.text.strip() for li in el.findall("li")
                 if li.text and li.text.strip()},
                el.get("Inherit") == "False")
    layers, layers_ni = li_set(apparel, "layers")
    groups, groups_ni = li_set(apparel, "bodyPartGroups")
    areas, behind, ext_ni = set(), False, False
    behind_by_rot, order_by_rot, visible_by_rot = {}, {}, {}
    inherit_missing, render_order = False, None
    ext = node.find("modExtensions")
    if ext is not None:
        ext_ni = ext.get("Inherit") == "False"
        for li in ext.findall("li"):
            cls = li.get("Class") or ""
            if cls == "Lilly.ALM.RenderExtension":
                areas_text = (li.findtext("areas") or "").strip()
                if areas_text:
                    areas = {a.strip() for a in areas_text.split(",")
                             if a.strip()}
                behind = (li.findtext("behind") or "").strip().lower() \
                    == "true"
                for rot in ROTATIONS:
                    v = li.findtext(rot.lower() + "Behind")
                    if v is not None:
                        behind_by_rot[rot] = v.strip().lower() == "true"
                    ov = (li.findtext(rot.lower() + "Order") or "").strip()
                    if ov.lstrip("-").isdigit():
                        order_by_rot[rot] = int(ov)
                ro = (li.findtext("renderOrder") or "").strip()
                if ro.lstrip("-").isdigit():
                    render_order = int(ro)
                for rot in ROTATIONS:
                    vv = li.findtext(rot.lower() + "Visible")
                    if vv is not None:
                        visible_by_rot[rot] = \
                            vv.strip().lower() != "false"
            if "ApparelRenderCoverageExtension" in cls:
                areas = {x.text.strip() for x in li.findall("areas/li")
                         if x.text and x.text.strip()}
                behind = (li.findtext("Behind") or "").strip().lower() \
                    == "true"
                for entry in li.findall("behindByRotation/li"):
                    rot = (entry.findtext("rotation") or "").strip()
                    if rot in ROTATIONS:
                        behind_by_rot[rot] = (
                            entry.findtext("behind") or ""
                        ).strip().lower() == "true"
                inherit_missing = (
                    li.findtext(
                        "inheritLayerBehindDefaultsForMissingRotations")
                    or "").strip().lower() == "true"
                ro = (li.findtext("renderOrder") or "").strip()
                render_order = int(ro) if ro.lstrip("-").isdigit() \
                    else None
                for entry in li.findall("renderOrderByRotation/li"):
                    rot = (entry.findtext("rotation") or "").strip()
                    val = (entry.findtext("order") or "").strip()
                    if rot in ROTATIONS and val.lstrip("-").isdigit():
                        order_by_rot[rot] = int(val)
                for entry in li.findall("visibilityByRotation/li"):
                    rot = (entry.findtext("rotation") or "").strip()
                    if rot in ROTATIONS:
                        visible_by_rot[rot] = (
                            entry.findtext("visible") or ""
                        ).strip().lower() != "false"
    shell = None
    if apparel is not None:
        v = apparel.findtext("shellRenderedBehindHead")
        if v is not None:
            shell = v.strip().lower() == "true"
    return {"parent": node.get("ParentName") or "",
            "label": node.findtext("label") or "",
            "texPath": node.findtext("graphicData/texPath") or "",
            "wornGraphicPath":
                node.findtext("apparel/wornGraphicPath") or "",
            "layers": layers, "layers_no_inherit": layers_ni,
            "groups": groups, "groups_no_inherit": groups_ni,
            "areas": areas, "behind": behind, "ext_no_inherit": ext_ni,
            "behind_by_rot": behind_by_rot,
            "inherit_missing": inherit_missing,
            "render_order": render_order,
            "order_by_rot": order_by_rot,
            "visible_by_rot": visible_by_rot,
            "shell_behind_head": shell}


def effective_def_values(values):
    """자식 값 + 베이스 상속을 합친 실제 적용값."""
    parent = values["parent"]
    base_layers, base_groups = BASE_APPAREL.get(parent, (set(), set()))
    base_areas, base_behind = BASE_EXTENSION.get(parent, (set(), False))
    return {
        "parent": parent, "label": values["label"],
        "layers": values["layers"] if values["layers_no_inherit"]
        else values["layers"] | base_layers,
        "groups": values["groups"] if values["groups_no_inherit"]
        else values["groups"] | base_groups,
        "areas": values["areas"] if values["ext_no_inherit"]
        else values["areas"] | base_areas,
        "behind": values["behind"] if values["ext_no_inherit"]
        else (values["behind"] or base_behind),
        "shell_behind_head": values["shell_behind_head"],
        "behind_by_rot": dict(values.get("behind_by_rot") or {})
        if values["ext_no_inherit"] else {
            **BASE_BEHIND_BY_ROT.get(parent, {}),
            **(values.get("behind_by_rot") or {})},
        "inherit_missing": bool(values.get("inherit_missing")),
        "render_order": values.get("render_order"),
        "order_by_rot": dict(values.get("order_by_rot") or {}),
        "visible_by_rot": dict(values.get("visible_by_rot") or {}),
    }


def build_def_block(defname, values, eff):
    """편집값으로 자식 Def 블록을 다시 만든다.

    베이스 기본값과 같은 레이어/커버/확장은 재기재하지 않는다.
    """
    parent = eff["parent"]
    base_layers, base_groups = BASE_APPAREL.get(parent, (set(), set()))
    base_areas, base_behind = BASE_EXTENSION.get(parent, (set(), False))
    lines = [f'  <ThingDef ParentName="{parent}">',
             f"    <defName>{defname}</defName>",
             f"    <label>{eff['label']}</label>",
             "    <graphicData>",
             f"      <texPath>{values['texPath']}</texPath>",
             "    </graphicData>",
             "    <apparel>"]
    if eff["shell_behind_head"] is not None:
        lines.append("      <shellRenderedBehindHead>"
                     f"{str(eff['shell_behind_head']).lower()}"
                     "</shellRenderedBehindHead>")
    if eff["groups"] != base_groups:
        lines.append('      <bodyPartGroups Inherit="False">')
        lines += [f"        <li>{g}</li>" for g in KNOWN_GROUPS
                  if g in eff["groups"]]
        lines += [f"        <li>{g}</li>"
                  for g in sorted(eff["groups"] - set(KNOWN_GROUPS))]
        lines.append("      </bodyPartGroups>")
    if eff["layers"] != base_layers:
        lines.append('      <layers Inherit="False">')
        lines += [f"        <li>{x}</li>" for x in KNOWN_LAYERS
                  if x in eff["layers"]]
        lines += [f"        <li>{x}</li>"
                  for x in sorted(eff["layers"] - set(KNOWN_LAYERS))]
        lines.append("      </layers>")
    lines.append("      <wornGraphicPath>"
                 f"{values['wornGraphicPath']}</wornGraphicPath>")
    lines.append("    </apparel>")
    behind_by_rot = eff.get("behind_by_rot") or {}
    if behind_by_rot == BASE_BEHIND_BY_ROT.get(parent, {}):
        behind_by_rot = {}
    order_by_rot = eff.get("order_by_rot") or {}
    visible_by_rot = eff.get("visible_by_rot") or {}
    if (eff["areas"] != base_areas or eff["behind"] != base_behind
            or behind_by_rot or eff.get("inherit_missing")
            or eff.get("render_order") is not None or order_by_rot
            or visible_by_rot):
        lines.append('    <modExtensions Inherit="False">')
        lines.append('      <li Class="Lilly.ALM.RenderExtension" '
                     'MayRequire="Lilly.ApparelLayerManager">')
        area_list = [a for a in KNOWN_AREAS if a in eff["areas"]]
        lines.append(f"        <areas>{','.join(area_list)}</areas>")
        if eff["behind"]:
            lines.append("        <behind>true</behind>")
        for rot in ROTATIONS:
            if rot in behind_by_rot:
                lines.append(f"        <{rot.lower()}Behind>"
                             f"{str(behind_by_rot[rot]).lower()}"
                             f"</{rot.lower()}Behind>")
        if eff.get("render_order") is not None:
            lines.append(f"        <renderOrder>"
                         f"{eff['render_order']}</renderOrder>")
        for rot in ROTATIONS:
            if rot in order_by_rot:
                lines.append(f"        <{rot.lower()}Order>"
                             f"{order_by_rot[rot]}"
                             f"</{rot.lower()}Order>")
        for rot in ROTATIONS:
            if rot in visible_by_rot:
                lines.append(f"        <{rot.lower()}Visible>"
                             f"{str(visible_by_rot[rot]).lower()}"
                             f"</{rot.lower()}Visible>")
        lines.append("      </li>")
        lines.append("    </modExtensions>")
    lines.append("  </ThingDef>")
    return "\n".join(lines) + "\n"


def save_def_values(root, name, eff, ko_label=None):
    """편집값을 Def XML(과 한국어 DefInjected)에 저장. 저장 파일명 반환."""
    found = find_def_block(root, name)
    if not found:
        raise FileNotFoundError(f"Def 블록 없음: {name}")
    xml, block, defname = found
    values = parse_def_values(block)
    new_block = build_def_block(defname, values, eff)
    text = xml.read_text(encoding="utf-8", errors="ignore")
    if block not in text:
        raise RuntimeError("Def 파일이 그 사이 바뀜 - 다시 열어라")
    xml.write_text(text.replace(block, new_block, 1), encoding="utf-8")
    if ko_label is not None:
        save_ko_label(root, defname, ko_label)
    return xml.name



def find_ko_label(root, defname):
    """한국어 DefInjected에서 라벨 읽기 (없으면 빈 문자열)."""
    lang = Path(root) / "Languages" / "Korean" / "DefInjected"
    if not lang.is_dir():
        return ""
    tag = re.escape(f"{defname}.label")
    for xml in sorted(lang.rglob("*.xml")):
        try:
            text = xml.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        m = re.search(rf"<{tag}>(.*?)</{tag}>", text)
        if m:
            return m.group(1).strip()
    return ""

def save_ko_label(root, defname, ko_label):
    """한국어 DefInjected 라벨 저장 (있는 파일 갱신, 없으면 추가)."""
    root = Path(root)
    tag = f"{defname}.label"
    lang = root / "Languages" / "Korean" / "DefInjected"
    target = None
    if lang.is_dir():
        for xml in sorted(lang.rglob("*.xml")):
            text = xml.read_text(encoding="utf-8", errors="ignore")
            if f"<{tag}>" in text:
                text = re.sub(rf"<{re.escape(tag)}>.*?</{re.escape(tag)}>",
                              f"<{tag}>{ko_label}</{tag}>", text, count=1)
                xml.write_text(text, encoding="utf-8")
                return xml.name
            if target is None and xml.name == "ThingDef.xml":
                target = xml
    if target is None:
        target = lang / "ThingDef" / "ThingDef.xml"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text('<?xml version="1.0" encoding="utf-8"?>\n'
                          "<LanguageData>\n</LanguageData>\n",
                          encoding="utf-8")
    text = target.read_text(encoding="utf-8", errors="ignore")
    line = f"  <{tag}>{ko_label}</{tag}>\n"
    if "</LanguageData>" in text:
        text = text.replace("</LanguageData>", line + "</LanguageData>", 1)
    else:
        text = text.rstrip() + "\n" + line
    target.write_text(text, encoding="utf-8")
    return target.name


def def_display_text(item):
    """편집창 왼쪽 패널용 Def 레이어/커버파츠 상세. 커버는 복수 나열."""
    if item.kind == "hair":
        return "분류: 헤어 (HairDef, 착용 레이어 없음)"
    info = cached_def_info(item.root).get(item.name)
    if not info:
        return "Def 정보 없음 (레이어/커버파츠 확인 불가)"
    parent = info.get("parent") or ""
    base_layers, base_groups = BASE_APPAREL.get(parent, (set(), set()))
    layers, groups = info["layers"], info["groups"]
    # 실제 적용값: Inherit=False면 자식만, 아니면 부모 베이스와 병합
    eff_layers = layers if info.get("layers_no_inherit") \
        else layers | base_layers
    eff_groups = groups if info.get("groups_no_inherit") \
        else groups | base_groups
    lines = [f"분류: {item_kind_label(item)}",
             f"부모 Def: {parent or '없음'}",
             "레이어:"]
    lines += [f"  · {x}" for x in sorted(eff_layers)] or ["  · 없음"]
    lines.append(f"커버파츠 ({len(eff_groups)}개):")
    lines += [f"  · {x}" for x in sorted(eff_groups)] or ["  · 없음"]
    merged = []
    if layers and not info.get("layers_no_inherit") and base_layers - layers:
        merged.append("레이어")
    if groups and not info.get("groups_no_inherit") and base_groups - groups:
        merged.append("커버파츠")
    if merged:
        lines.append("주의: " + "·".join(merged) +
                     "가 부모 베이스와 병합됨 (Inherit=False 없음)")
    return "\n".join(lines)


def audit_item(item, body_ref_dir=None, layers=None, composer=None,
               write_preview=False):
    """항목 하나 검사. {issues, notes, metrics, preview} 반환."""
    import hashlib
    layers = layers or set()
    accessory = bool(layers & {"LillyClothes_Layer_Belt", "EyeCover",
                                "LillyClothes_Layer_Top",
                                "LillyClothes_Layer_Bottom"})
    issues, notes, metrics = [], [], {}
    hashes, hems, boxes = {}, {}, {}
    dirs = list(DIRS)
    if item.tex_path("west").exists():
        dirs.append("west")
    for d in dirs:
        path = item.tex_path(d)
        if not path.exists():
            issues.append(f"{d} 없음")
            continue
        data = path.read_bytes()
        hashes[d] = hashlib.md5(data).hexdigest()
        img = Image.open(path).convert("RGBA")
        bb = img.getchannel("A").getbbox()
        if bb is None:
            issues.append(f"{d} 빈 텍스처")
            continue
        scale = 256 / img.width if img.width else 1
        top, hem = bb[1] * scale, bb[3] * scale
        width = (bb[2] - bb[0]) * scale
        center = (bb[0] + bb[2]) / 2 * scale
        hems[d], boxes[d] = hem, bb
        metrics[d] = {"bbox": [round(v * scale) for v in bb],
                      "width": round(width), "top": round(top),
                      "hem": round(hem), "center": round(center, 1)}
        if img.size != (256, 256):
            issues.append(f"{d} 해상도 {img.width}x{img.height} (256x256 아님)")
        # 잘라내기 오류 검사: 내용이 캔버스 경계에 닿으면 패널을 잘못
        # 잘랐거나 옆 패널이 섞인 경우다 (헤어는 아래에서 따로 검사).
        if item.kind != "hair" and (bb[0] <= 0 or bb[2] >= img.width
                                    or bb[1] <= 0 or bb[3] >= img.height):
            issues.append(f"{d} 캔버스 경계 닿음 (잘라내기 오류 의심)")
        # 떨어진 작은 조각 = 옆 패널 잔재 의심 (귀걸이 등 정상 복수 조각은
        # 크기가 비슷하므로, 본체 대비 2% 미만 조각만 문제로 잡는다)
        alpha = img.getchannel("A")
        aw, ah = alpha.size
        px = alpha.load()
        seen = bytearray(aw * ah)
        comps = []
        for sy in range(ah):
            for sx in range(aw):
                i = sy * aw + sx
                if seen[i] or px[sx, sy] <= 128:
                    continue
                stack, area = [(sx, sy)], 0
                seen[i] = 1
                minx = maxx = sx
                miny = maxy = sy
                while stack:
                    cx, cy = stack.pop()
                    area += 1
                    minx, maxx = min(minx, cx), max(maxx, cx)
                    miny, maxy = min(miny, cy), max(maxy, cy)
                    for nx, ny in ((cx-1, cy), (cx+1, cy),
                                   (cx, cy-1), (cx, cy+1)):
                        if 0 <= nx < aw and 0 <= ny < ah:
                            j = ny * aw + nx
                            if not seen[j] and px[nx, ny] > 128:
                                seen[j] = 1
                                stack.append((nx, ny))
                comps.append((area, minx, miny, maxx, maxy))
        if len(comps) > 1:
            comps.sort(reverse=True)
            # 본체 대비 작고 경계 근처에 있는 조각만 잔재로 본다
            stray = [c for c in comps[1:]
                     if c[0] < comps[0][0] * 0.05 and c[0] >= 20
                     and (c[1] <= 8 or c[2] <= 8
                          or c[3] >= aw - 9 or c[4] >= ah - 9)]
            if stray:
                issues.append(
                    f"{d} 떨어진 작은 조각 {len(stray)}개 "
                    f"(옆 패널 잔재/잘라내기 오류 의심)")
            metrics[d]["components"] = len(comps)
        if item.kind == "clothing" and not accessory:
            if top < 88:
                issues.append(f"{d} 윗단 y{top:.0f} 머리쪽으로 높음")
            elif top < 96:
                notes.append(f"{d} 윗단 y{top:.0f} 표준(96~104)보다 높음"
                             f" (목장식이면 허용)")
            elif top > 112:
                issues.append(f"{d} 윗단 y{top:.0f} 표준보다 낮음")
            if hem > 252:
                issues.append(f"{d} 밑단 y{hem:.0f} 너무 김")
            elif hem < 192:
                issues.append(f"{d} 밑단 y{hem:.0f} 너무 짧음")
            if d in ("south", "north"):
                if width > 128:
                    issues.append(f"{d} 폭 {width:.0f} 넓음 (최대 128)")
                elif width > 112:
                    notes.append(f"{d} 폭 {width:.0f} 표준(100~112) 초과"
                                 f" (케이프·넓은 치마면 허용)")
                elif width < 100:
                    issues.append(f"{d} 폭 {width:.0f} 좁음 (표준 100~112)")
                if abs(center - 128) > 8:
                    issues.append(f"{d} 중심 x{center:.0f} 치우침")
            if d == "east":
                body_path = (Path(body_ref_dir) / "Naked_Thin_east.png"
                             if body_ref_dir else None)
                if body_path and body_path.exists():
                    body = Image.open(body_path).convert("RGBA").resize(
                        (256, 256), Image.LANCZOS)
                    cloth = img.resize((256, 256), Image.LANCZOS) \
                        if img.size != (256, 256) else img
                    ba = body.getchannel("A").load()
                    ca = cloth.getchannel("A").load()
                    tot = cov = 0
                    for yy in range(84, 220, 2):
                        for xx in range(60, 200, 2):
                            if ba[xx, yy] > 128:
                                tot += 1
                                if ca[xx, yy] > 128:
                                    cov += 1
                    if tot:
                        metrics["east_coverage"] = round(cov / tot, 3)
                        if cov / tot < 0.92:
                            issues.append(
                                f"east 몸통 덮임 {cov / tot:.0%} 부족 (92% 미만)")
                else:
                    issues.append("east 몸통 기준(Naked_Thin_east.png) 없음"
                                  " - 덮임 검사 생략")
                if abs(center - 119) > 10:
                    issues.append(f"east 중심 x{center:.0f} 몸통 중심 x119에서 치우침")
        elif item.kind == "hair":
            if bb[0] <= 0 or bb[2] >= img.width or bb[1] <= 0 \
                    or bb[3] >= img.height:
                issues.append(f"{d} 캔버스 경계 닿음")
            if top < 40:
                issues.append(f"{d} 돔 윗단 y{top:.0f} 머리보다 높음")
            elif top > 80:
                issues.append(f"{d} 돔 윗단 y{top:.0f} 너무 낮음")
            if d in ("south", "north") and abs(center - 128) > 10:
                issues.append(f"{d} 중심 x{center:.0f} 치우침")
            hard, soft = (175, 160) if d == "east" else (235, 170)
            if width > hard:
                issues.append(f"{d} 폭 {width:.0f} 넓음 (최대 {hard}, "
                              f"머리보다 크게 만든 것 의심)")
            elif width > soft:
                notes.append(f"{d} 폭 {width:.0f} 표준보다 넓음 "
                             f"(바닥 웨이브 등 디자인상 넓으면 허용, "
                             f"돔 크기 확인)")
            if d == "east" and not 95 <= center <= 140:
                issues.append(f"east 중심 x{center:.0f} 배치 어긋남 "
                              f"(정상 x95~140)")
            small = img.resize((32, 32))
            px = [c for c in small.getdata() if c[3] > 128]
            if px:
                sat = sum(max(c[:3]) - min(c[:3]) for c in px) / len(px)
                if sat > 18:
                    issues.append(f"{d} 회색조 아님(채도 {sat:.0f})")
    if item.kind == "clothing":
        icon = item.texdir / f"{item.name}.png"
        if not icon.exists():
            issues.append("아이콘 없음")
        else:
            with Image.open(icon) as im:
                if im.size != (256, 256):
                    issues.append(f"아이콘 해상도 {im.width}x{im.height}"
                                  f" (256x256 아님)")
        if not accessory and len(hems) >= 3:
            core = [hems[d] for d in DIRS if d in hems]
            if len(core) == 3 and max(core) - min(core) > 16:
                issues.append("방향별 밑단 불일치 "
                              + "/".join(f"{d} y{hems[d]:.0f}" for d in DIRS))
    if item.kind == "headwear":
        if hems.get("south", 0) > 160:
            issues.append(f"south 밑단 y{hems['south']:.0f} 얼굴 가림/커튼 의심")
        if "south" in hems and "north" in hems \
                and hems["north"] <= hems["south"]:
            issues.append(f"north 밑단 y{hems['north']:.0f}가 south "
                          f"y{hems['south']:.0f}보다 낮지 않음"
                          f" (정면 높게·후면 낮게 위반)")
    if hashes.get("south") and hashes.get("south") == hashes.get("north"):
        issues.append("south=north 동일 파일")
    preview = False
    if write_preview and composer is not None and len(hashes) >= 3:
        try:
            composer.write_preview(item)
            preview = True
        except Exception as exc:
            issues.append(f"프리뷰 실패 {exc}")
    return {"issues": issues, "notes": notes, "metrics": metrics,
            "preview": preview, "accessory": accessory}


def audit_all(root, write_previews=True):
    """본 폴더+bak 전체 검사 + 프리뷰 재생성. 기준은 audit_item."""
    roots = [root]
    bak = root.parent / (root.name + " bak")
    if bak.is_dir():
        roots.append(bak)
    composer = Composer(root)
    lines = []
    totals = {"items": 0, "previews": 0, "issues": 0}
    by_kind = {}
    for r in roots:
        layers_map = def_layers(r)
        for item in discover_items(r):
            totals["items"] += 1
            by_kind[item.kind] = by_kind.get(item.kind, 0) + 1
            res = audit_item(item, root / "docs" / "body-reference",
                             layers_map.get(item.name),
                             composer, write_previews)
            if res["preview"]:
                totals["previews"] += 1
            if res["issues"] or res["notes"]:
                if res["issues"]:
                    totals["issues"] += 1
                where = "bak" if r == bak else "본"
                lines.append(f"[{where}] {item.kind}\t{item.name}\t"
                             + "; ".join(res["issues"] + res["notes"]))
    header = (f"전체 {totals['items']}개 "
              f"(옷 {by_kind.get('clothing', 0)} / 장비 {by_kind.get('headwear', 0)}"
              f" / 헤어 {by_kind.get('hair', 0)}), "
              f"프리뷰 재생성 {totals['previews']}개, "
              f"문제 항목 {totals['issues']}개")
    report = root / "tools" / "audit_report.txt"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(header + "\n\n" + "\n".join(lines) + "\n",
                      encoding="utf-8")
    print(header)
    print(f"보고서: {report}")
    return totals


def audit_one(root, name, texdir=None, kind=None, accessory=False,
              body_ref_dir=None):
    """단일 항목 검사 (audit_all과 같은 audit_item 사용). 문제 있으면 1."""
    item, layers = None, None
    if texdir:
        texdir = Path(texdir)
        if not kind:
            if (texdir / f"{name}_Thin_south.png").exists():
                kind = "clothing"
            elif "hair" in str(texdir).lower():
                kind = "hair"
            else:
                kind = "headwear"
        item = Item(name, kind, texdir, root)
        layers = {"LillyClothes_Layer_Belt"} if accessory else set()
    else:
        for r in (root, root.parent / (root.name + " bak")):
            if not r.is_dir():
                continue
            for it in discover_items(r):
                if it.name == name:
                    item = it
                    layers = def_layers(r).get(name)
                    break
            if item:
                break
    if item is None:
        print(f"항목을 찾을 수 없습니다: {name}")
        return 1
    if accessory:
        layers = (layers or set()) | {"LillyClothes_Layer_Belt"}
    res = audit_item(item, body_ref_dir or root / "docs" / "body-reference",
                     layers)
    print(f"{item.kind}\t{item.name}"
          + ("\t장식품" if res["accessory"] else ""))
    for d in DIRS + (["west"] if "west" in res["metrics"] else []):
        m = res["metrics"].get(d)
        if m:
            print(f"{d} bbox {m['bbox']} 폭 {m['width']} "
                  f"윗단 y{m['top']} 밑단 y{m['hem']} 중심 x{m['center']}")
    if "east_coverage" in res["metrics"]:
        print(f"east 몸통 덮임 {res['metrics']['east_coverage']:.1%}")
    for note in res["notes"]:
        print(f"메모: {note}")
    if res["issues"]:
        for issue in res["issues"]:
            print(f"문제: {issue}")
        return 1
    print("검사 통과")
    return 0


def coordinate_candidate(item):
    """항목 하나의 좌표 보정안. 필요 없으면 None."""
    if item.kind == "headwear":
        return None
    imgs, boxes = {}, {}
    for d in DIRS:
        path = item.tex_path(d)
        if not path.exists():
            return None
        img = Image.open(path).convert("RGBA")
        bb = img.getchannel("A").getbbox()
        if bb is None:
            return None
        imgs[d], boxes[d] = img, bb
    w = imgs["south"].width
    if w >= 256:
        return None  # 새 기준(256)으로 만든 항목은 좌표 보정 대상 아님
    scale = 256 / w
    if item.kind == "clothing":
        max_w = max((boxes[d][2] - boxes[d][0]) * scale
                    for d in ("south", "north"))
        target_w = 136 if max_w > 160 else 120
        factor = min(1.0, target_w / max_w) if max_w else 1.0
        target_top = 100
    else:
        max_w = max((boxes[d][2] - boxes[d][0]) * scale for d in DIRS)
        factor = min(1.0, 162 / max_w) if max_w else 1.0
        max_h = max((boxes[d][3] - boxes[d][1]) * scale for d in DIRS)
        if max_h:
            factor = min(factor, 190 / max_h)
        target_top = 60
    needs = factor < 0.999
    moves = {}
    for d in DIRS:
        img, bb = imgs[d], boxes[d]
        if abs(bb[1] * scale * factor - target_top) > 4:
            needs = True
        if item.kind == "hair" and img.height != w:
            needs = True
        center_px = (bb[0] + bb[2]) / 2
        dx = round(w / 2 - center_px * factor) \
            if d in ("south", "north") or item.kind == "hair" else \
            round((w - img.width * factor) / 2)
        dy = round(target_top / scale - bb[1] * factor)
        moves[d] = (dx, dy)
    if not needs:
        return None
    return {"factor": factor, "moves": moves, "width": w,
            "desc": "; ".join(
                f"{d} 배율 {factor:.2f} 이동 ({moves[d][0]:+d},{moves[d][1]:+d})"
                for d in DIRS)}


def corrected_image(img, cand, direction):
    factor = cand["factor"]
    dx, dy = cand["moves"][direction]
    w = cand["width"]
    resized = img.resize((max(1, round(img.width * factor)),
                          max(1, round(img.height * factor))),
                         Image.LANCZOS)
    out = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    out.alpha_composite(resized, (dx, dy))
    return out


def apply_coordinate_candidate(root, composer, item, cand):
    """보정안 하나 적용: 백업 후 텍스처 교체 + 프리뷰 재생성."""
    stamp = time.strftime("%Y%m%d-%H%M%S")
    where = "bak" if item.root.name.endswith(" bak") else "본"
    backup = (root / "tools" / "coordinate_backup" / stamp
              / where / item.kind / item.name)
    backup.mkdir(parents=True, exist_ok=True)
    for d in DIRS:
        path = item.tex_path(d)
        shutil.copyfile(path, backup / path.name)
        img = Image.open(path).convert("RGBA")
        corrected_image(img, cand, d).save(path, optimize=True)
    composer.write_preview(item)
    return backup

def fix_coords(root, apply=False):
    """기존 옷/헤어 좌표 일괄 보정 (새 표준).

    옷: 윗단 y100(256 기준), south/north 폭 128 이하
    (폭 160 초과 케이프류는 144 이하), 중심 x128.
    헤어: 정사각 캔버스, 돔 윗단 y60, 폭 170 이하, 중심 x128.
    해상도는 바꾸지 않는다(128은 128 그대로 좌표만 보정).
    apply=False면 미리보기 보고서만, True면 백업 후 적용+프리뷰 재생성.
    """
    roots = [root]
    bak = root.parent / (root.name + " bak")
    if bak.is_dir():
        roots.append(bak)
    composer = Composer(root)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    backup_root = root / "tools" / "coordinate_backup" / stamp
    lines = []
    changed_items = 0
    for r in roots:
        for item in discover_items(r):
            if item.kind == "headwear":
                continue
            imgs = {}
            boxes = {}
            for d in DIRS:
                path = item.tex_path(d)
                if not path.exists():
                    imgs = None
                    break
                img = Image.open(path).convert("RGBA")
                bb = img.getchannel("A").getbbox()
                if bb is None:
                    imgs = None
                    break
                imgs[d] = img
                boxes[d] = bb
            if not imgs:
                continue
            w = imgs["south"].width
            scale = 256 / w
            if item.kind == "clothing":
                max_w = max((boxes[d][2] - boxes[d][0]) * scale
                            for d in ("south", "north"))
                target_w = 136 if max_w > 160 else 120  # 리사이즈 번짐 여유
                factor = min(1.0, target_w / max_w) if max_w else 1.0
                target_top = 100
            else:
                max_w = max((boxes[d][2] - boxes[d][0]) * scale
                            for d in DIRS)
                factor = min(1.0, 162 / max_w) if max_w else 1.0
                max_h = max((boxes[d][3] - boxes[d][1]) * scale
                            for d in DIRS)
                if max_h:
                    factor = min(factor, 190 / max_h)  # 돔60+높이<=250
                target_top = 60
            needs = factor < 0.999
            for d in DIRS:
                top = boxes[d][1] * scale * factor
                if abs(top - target_top) > 4:
                    needs = True
                if item.kind == "hair" and imgs[d].height != w:
                    needs = True
            if not needs:
                continue
            changed_items += 1
            where = "bak" if r == bak else "본"
            desc = []
            for d in DIRS:
                img, bb = imgs[d], boxes[d]
                center_px = (bb[0] + bb[2]) / 2
                dx = round(w / 2 - center_px * factor) \
                    if d in ("south", "north") or item.kind == "hair" else \
                    round((w - img.width * factor) / 2)
                dy = round(target_top / scale - bb[1] * factor)
                desc.append(f"{d} 배율 {factor:.2f} 이동 ({dx:+d},{dy:+d})")
                if apply:
                    path = item.tex_path(d)
                    backup = backup_root / where / item.kind / item.name
                    backup.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(path, backup / path.name)
                    resized = img.resize(
                        (max(1, round(img.width * factor)),
                         max(1, round(img.height * factor))),
                        Image.LANCZOS)
                    out = Image.new("RGBA", (w, w), (0, 0, 0, 0))
                    out.alpha_composite(resized, (dx, dy))
                    out.save(path, optimize=True)
            lines.append(f"[{where}] {item.kind}\t{item.name}\t"
                         + "; ".join(desc))
            if apply:
                try:
                    composer.write_preview(item)
                except Exception:
                    pass
    header = (f"좌표 보정 {'적용' if apply else '미리보기'}: "
              f"{changed_items}개 항목")
    report = root / "tools" / "coordinate_fix_report.txt"
    report.write_text(header + "\n\n" + "\n".join(lines) + "\n",
                      encoding="utf-8")
    print(header)
    print(f"보고서: {report}")
    if apply:
        print(f"백업: {backup_root}")
    return changed_items

def apply_edits(core, composer, item, transforms):
    changed, _backup = apply_edits_with_backup(
        core, composer, item, transforms)
    return changed


def apply_edits_with_backup(core, composer, item, transforms):
    """W: 바뀐 방향 텍스처를 백업 후 덮어쓰고 프리뷰 재생성."""
    stamp = time.strftime("%Y%m%d-%H%M%S")
    backup_dir = core.tools / "review_backup" / f"{stamp}_{item.name}"
    changed = []
    for d in DIRS:
        t = transforms[d]
        if not t.changed:
            continue
        path = item.tex_path(d)
        img = Image.open(path).convert("RGBA")
        backup_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, backup_dir / path.name)
        t.apply_to_image(img, pivot=tilt_pivot(item, d, img.size))\
            .save(path, optimize=True)
        changed.append(d)
    if changed:
        composer.write_preview(item)
    return changed, backup_dir if changed else None


# ---------------------------------------------------------------- Q 지시
# 바로 처리 가능한 지시만 여기서 해석한다. 해석이 애매하거나 특정 부위를
# 다시 그려야 하는 지시는 None을 돌려 instruction_queue.txt에 기록한다.
_PART_WORDS = ("치마", "소매", "리본", "머리", "얼굴", "눈", "팔", "목",
               "허리", "밑단", "장식", "챙", "칼라", "카라", "앞치마",
               "꼬리", "날개", "귀", "뿔", "꽃", "보석", "단추", "끈")


def _instruction_dirs(clause, selected_dir, editing):
    if re.search(r"정후면|전후면|정면.{0,3}후면|후면.{0,3}정면", clause):
        return ["south", "north"]
    if re.search(r"전부|전체|모든\s*방향|세\s*방향|3\s*방향", clause):
        return list(DIRS)
    dirs = []
    if re.search(r"정면|앞면|south", clause, re.I):
        dirs.append("south")
    if re.search(r"후면|뒷면|north", clause, re.I):
        dirs.append("north")
    if re.search(r"측면|옆면|east", clause, re.I):
        dirs.append("east")
    if dirs:
        return dirs
    # 방향을 안 적었으면 편집 중엔 선택 방향, 판정 중엔 세 방향 전부
    return [selected_dir] if editing else list(DIRS)


def parse_instruction(text, selected_dir="south", editing=False):
    """Q 지시 해석. 반환: (동작, transforms 또는 None, 요약) 또는 None(기록).

    동작: pass / delete / remake / fail / edit
    """
    raw = re.sub(r"\s+", " ", text).strip()
    plain = raw.rstrip(".!。")
    if plain in ("ㅇ", "통과", "정상", "통과해", "통과해줘"):
        return ("pass", None, "통과")
    if re.fullmatch(r"(삭제|지워|지워줘|삭제해|삭제해줘)", plain):
        return ("delete", None, "삭제")
    if re.fullmatch(r"(다시\s*(해|만들어|만들어줘|그려|그려줘)|"
                    r"재제작|재제작해줘)", plain):
        return ("remake", None, "다시 만들기")
    if plain in ("실패", "실패로", "실패 표시"):
        return ("fail", None, "실패")
    if any(w in raw for w in _PART_WORDS):
        return None
    if re.search(r"다시|그려|만들|원본|보여|색|무늬|패턴", raw):
        return None
    clauses = [c.strip() for c in
               re.split(r"[,;·/]|그리고|(?<=[고며])\s+|하고(?=\s)", raw) if c.strip()]
    if not clauses:
        return None
    transforms = {d: Transform() for d in ALL_DIRS}
    summaries = []
    for clause in clauses:
        dirs = _instruction_dirs(clause, selected_dir, editing)
        dir_text = "/".join(DIR_LABEL[d] for d in dirs)
        if re.search(r"기울|회전|돌리|돌려", clause):
            # 기울기는 측면 방향축 조정 전용이다
            deg = re.search(r"(\d+(?:\.\d+)?)\s*(?:도|°|deg)", clause)
            if not deg or "east" not in dirs:
                return None
            if re.search(r"반시계|왼쪽|좌측", clause):
                sign, word = -1, "반시계"
            elif re.search(r"시계|오른쪽|우측", clause):
                sign, word = 1, "시계"
            else:
                return None    # 방향 없는 기울기는 기록해서 판단받는다
            value = float(deg.group(1))
            if value <= 0 or value > 45:
                return None
            transforms["east"].angle += sign * value
            summaries.append(f"측면 {word}방향 {value:g}도 기울기")
            continue
        move = re.search(r"(왼쪽|오른쪽|위쪽|아래쪽|위로|아래로|좌|우|상|하)"
                         r"\s*(?:으로|로)?\s*(\d+)\s*(?:px|픽셀|칸)?",
                         clause) or \
            re.search(r"(\d+)\s*(?:px|픽셀|칸)\s*"
                      r"(왼쪽|오른쪽|위쪽|아래쪽|위로|아래로|좌|우|상|하)",
                      clause)
        if move and re.search(r"이동|옮|밀|당기|올리|내리|왼쪽|오른쪽|"
                              r"위쪽|아래쪽|위로|아래로", clause):
            if move.group(1).isdigit():
                amount, where = int(move.group(1)), move.group(2)
            else:
                where, amount = move.group(1), int(move.group(2))
            if amount <= 0 or amount > 64:
                return None
            for d in dirs:
                if where in ("왼쪽", "좌"):
                    transforms[d].dx -= amount
                elif where in ("오른쪽", "우"):
                    transforms[d].dx += amount
                elif where in ("위쪽", "위로", "상"):
                    transforms[d].dy -= amount
                else:
                    transforms[d].dy += amount
            summaries.append(f"{dir_text} {where} {amount}px")
            continue
        shrink = bool(re.search(r"줄|축소|좁|작게|절반", clause))
        grow = bool(re.search(r"늘|확대|넓|크게|키워|두\s*배", clause))
        if shrink == grow:
            return None
        if "절반" in clause or re.search(r"두\s*배", clause):
            factor = 0.5 if shrink and "절반" in clause else 2.0
            amount_text = "절반" if factor == 0.5 else "두 배"
        else:
            pct = re.search(r"(\d+(?:\.\d+)?)\s*%", clause)
            if not pct:
                return None    # 수치 없는 "좁게" 등은 기록해서 판단받는다
            value = float(pct.group(1))
            if value <= 0 or value >= 100:
                return None
            factor = 1 - value / 100 if shrink else 1 + value / 100
            amount_text = f"{value:g}% {'축소' if shrink else '확대'}"
        axis_x = bool(re.search(r"가로|좌우|폭|너비|두께", clause))
        axis_y = bool(re.search(r"세로|상하|길이|높이", clause))
        if not axis_x and not axis_y:
            if re.search(r"크기|사이즈|전체", clause):
                axis_x = axis_y = True
            else:
                return None
        for d in dirs:
            if axis_x:
                transforms[d].sx *= factor
            if axis_y:
                transforms[d].sy *= factor
        axis_text = ("가로" if axis_x and not axis_y else
                     "세로" if axis_y and not axis_x else "크기")
        summaries.append(f"{dir_text} {axis_text} {amount_text}")
    if not any(t.changed for t in transforms.values()):
        return None
    return ("edit", transforms, ", ".join(summaries))


# ---------------------------------------------------------------- GUI
def show_settings_dialog(parent, settings):
    """설정창. 저장하면 새 설정 dict, 취소하면 None을 돌려준다.

    파일 저장은 호출한 쪽에서 한다 (여기서는 값만 고른다).
    """
    import tkinter as tk
    from tkinter import messagebox

    settings = normalize_settings(settings)
    result = {"settings": None}
    dlg = tk.Toplevel(parent)
    dlg.title("설정 - 유사 비교 / 투명도")
    dlg.configure(bg="#22242c")
    dlg.transient(parent)
    dlg.resizable(False, False)

    hash_var = tk.StringVar(value=str(settings["hash_size"]))
    threshold_var = tk.StringVar(
        value=f"{settings['similarity_threshold'] * 100:g}")

    tk.Label(dlg, text="유사 비교 / 투명도 설정", bg="#22242c", fg="#ffffff",
             font=("Malgun Gothic", 13, "bold"), anchor="w").pack(
                 fill="x", padx=14, pady=(12, 8))

    hash_row = tk.Frame(dlg, bg="#22242c")
    hash_row.pack(fill="x", padx=14, pady=4)
    tk.Label(hash_row, text="유사도 해시 크기", bg="#22242c",
             fg="#ffffff", font=("Malgun Gothic", 11), width=18,
             anchor="w").pack(side="left")
    hash_spin = tk.Spinbox(
        hash_row, values=[str(n) for n in HASH_SIZE_CHOICES],
        textvariable=hash_var, width=8, font=("Malgun Gothic", 11),
        justify="center")
    hash_spin.pack(side="left")
    # values가 있는 Spinbox는 만들 때 첫 값으로 밀리므로 다시 넣어준다
    hash_var.set(str(settings["hash_size"]))
    hash_bits = tk.Label(hash_row, bg="#22242c", fg="#8b8fa3",
                         font=("Malgun Gothic", 10), anchor="w")
    hash_bits.pack(side="left", padx=(8, 0))

    def update_hash_bits(*_args):
        try:
            n = int(hash_var.get())
            hash_bits.config(
                text=f"방향마다 실루엣/명암 각 {n * n}비트")
        except ValueError:
            hash_bits.config(text="")

    hash_var.trace_add("write", update_hash_bits)
    update_hash_bits()
    tk.Label(dlg, bg="#22242c", fg="#8b8fa3", anchor="w", justify="left",
             font=("Malgun Gothic", 10),
             text="클수록 세밀하게 비교합니다. 처음 쓰는 크기는 해시를\n"
                  "새로 계산하고, 크기별 캐시가 따로 저장됩니다.").pack(
                      fill="x", padx=14, pady=(0, 8))

    threshold_row = tk.Frame(dlg, bg="#22242c")
    threshold_row.pack(fill="x", padx=14, pady=4)
    tk.Label(threshold_row, text="검사 거리값", bg="#22242c",
             fg="#ffffff", font=("Malgun Gothic", 11), width=18,
             anchor="w").pack(side="left")
    threshold_spin = tk.Spinbox(
        threshold_row, from_=0, to=100, increment=0.5,
        textvariable=threshold_var, width=8,
        font=("Malgun Gothic", 11), justify="center")
    threshold_spin.pack(side="left")
    threshold_var.set(f"{settings['similarity_threshold'] * 100:g}")
    tk.Label(threshold_row, text="% 이내면 비슷함", bg="#22242c",
             fg="#8b8fa3", font=("Malgun Gothic", 10),
             anchor="w").pack(side="left", padx=(8, 0))

    scale_var = tk.DoubleVar(
        value=settings["similarity_threshold"] * 100)
    syncing = {"on": False}

    def scale_changed(value):
        if syncing["on"]:
            return
        syncing["on"] = True
        threshold_var.set(f"{float(value):g}")
        syncing["on"] = False

    def threshold_changed(*_args):
        if syncing["on"]:
            return
        try:
            value = float(threshold_var.get())
        except ValueError:
            return
        syncing["on"] = True
        scale_var.set(max(0.0, min(100.0, value)))
        syncing["on"] = False

    threshold_var.trace_add("write", threshold_changed)
    tk.Scale(dlg, from_=0, to=100, resolution=0.5, orient="horizontal",
             variable=scale_var, command=scale_changed, bg="#22242c",
             fg="#ffffff", highlightthickness=0,
             troughcolor="#343742", length=340).pack(
                 fill="x", padx=14, pady=(0, 4))
    tk.Label(dlg, bg="#22242c", fg="#8b8fa3", anchor="w", justify="left",
             font=("Malgun Gothic", 10),
             text="거리 0% = 완전 동일, 100% = 전혀 다름.\n"
                  "값이 클수록 더 많이 비슷한 항목으로 잡힙니다.").pack(
                      fill="x", padx=14, pady=(0, 8))

    # 투명도: 화면에는 투명도 %(0=불투명, 100=완전 투명)로 보여주고
    # 저장값은 불투명도(1-투명도/100)로 바꾼다.
    def opacity_controls(label_text, opacity):
        transparency = (1 - opacity) * 100
        var = tk.StringVar(value=f"{transparency:g}")
        row = tk.Frame(dlg, bg="#22242c")
        row.pack(fill="x", padx=14, pady=4)
        tk.Label(row, text=label_text, bg="#22242c", fg="#ffffff",
                 font=("Malgun Gothic", 11), width=18,
                 anchor="w").pack(side="left")
        spin = tk.Spinbox(row, from_=0, to=100, increment=1,
                          textvariable=var, width=8,
                          font=("Malgun Gothic", 11), justify="center")
        spin.pack(side="left")
        var.set(f"{transparency:g}")
        tk.Label(row, text="% (0=불투명, 100=완전 투명)",
                 bg="#22242c", fg="#8b8fa3",
                 font=("Malgun Gothic", 10),
                 anchor="w").pack(side="left", padx=(8, 0))
        scale_var = tk.DoubleVar(value=transparency)
        syncing = {"on": False}

        def scale_changed(value):
            if syncing["on"]:
                return
            syncing["on"] = True
            var.set(f"{float(value):g}")
            syncing["on"] = False

        def var_changed(*_args):
            if syncing["on"]:
                return
            try:
                value = float(var.get())
            except ValueError:
                return
            syncing["on"] = True
            scale_var.set(max(0.0, min(100.0, value)))
            syncing["on"] = False

        var.trace_add("write", var_changed)
        tk.Scale(dlg, from_=0, to=100, resolution=1,
                 orient="horizontal", variable=scale_var,
                 command=scale_changed, bg="#22242c", fg="#ffffff",
                 highlightthickness=0, troughcolor="#343742",
                 length=340).pack(fill="x", padx=14, pady=(0, 4))
        return var, spin

    hair_transparency_var, hair_spin = opacity_controls(
        "헤어 투명도", settings["hair_opacity"])
    body_transparency_var, body_spin = opacity_controls(
        "바디 투명도", settings["body_opacity"])
    tk.Label(dlg, bg="#22242c", fg="#8b8fa3", anchor="w", justify="left",
             font=("Malgun Gothic", 10),
             text="헤어 투명도는 샘플 헤어와 헤어 항목에, 바디 투명도는\n"
                  "몸/얼굴에 적용됩니다. 화면에만 적용되고 저장 프리뷰는\n"
                  "기존 규격(위 불투명 / 아래 몸 25%) 그대로입니다.").pack(
                      fill="x", padx=14, pady=(0, 8))

    def choose_save():
        try:
            hash_size = int(hash_var.get())
        except ValueError:
            hash_size = -1
        if hash_size not in HASH_SIZE_CHOICES:
            messagebox.showerror(
                "설정 오류",
                "해시 크기는 " + ", ".join(
                    str(n) for n in HASH_SIZE_CHOICES)
                + " 중 하나여야 합니다.", parent=dlg)
            hash_spin.focus_set()
            return
        try:
            threshold_percent = float(threshold_var.get())
        except ValueError:
            threshold_percent = -1
        if not 0 <= threshold_percent <= 100:
            messagebox.showerror(
                "설정 오류", "검사 거리값은 0~100% 사이여야 합니다.",
                parent=dlg)
            threshold_spin.focus_set()
            return
        transparencies = {}
        for key, var, spin, label_text in (
                ("hair_opacity", hair_transparency_var, hair_spin,
                 "헤어 투명도"),
                ("body_opacity", body_transparency_var, body_spin,
                 "바디 투명도")):
            try:
                transparency = float(var.get())
            except ValueError:
                transparency = -1
            if not 0 <= transparency <= 100:
                messagebox.showerror(
                    "설정 오류",
                    f"{label_text}는 0~100% 사이여야 합니다.",
                    parent=dlg)
                spin.focus_set()
                return
            transparencies[key] = round(1 - transparency / 100, 4)
        result["settings"] = {
            "hash_size": hash_size,
            "similarity_threshold": threshold_percent / 100,
            "hair_opacity": transparencies["hair_opacity"],
            "body_opacity": transparencies["body_opacity"]}
        dlg.destroy()

    def choose_default():
        defaults = default_settings()
        hash_var.set(str(defaults["hash_size"]))
        threshold_var.set(f"{defaults['similarity_threshold'] * 100:g}")
        hair_transparency_var.set(
            f"{(1 - defaults['hair_opacity']) * 100:g}")
        body_transparency_var.set(
            f"{(1 - defaults['body_opacity']) * 100:g}")

    buttons = tk.Frame(dlg, bg="#22242c")
    buttons.pack(fill="x", padx=14, pady=(4, 12))
    tk.Button(buttons, text="저장 (Enter)",
              font=("Malgun Gothic", 11, "bold"),
              command=choose_save).pack(side="left")
    tk.Button(buttons, text="취소 (Esc)", font=("Malgun Gothic", 11),
              command=dlg.destroy).pack(side="left", padx=8)
    tk.Button(buttons, text="기본값", font=("Malgun Gothic", 11),
              command=choose_default).pack(side="right")
    tk.Label(dlg, bg="#22242c", fg="#8b8fa3", anchor="w",
             font=("Malgun Gothic", 10),
             text=f"저장 위치: tools/{SETTINGS_FILENAME}").pack(
                 fill="x", padx=14, pady=(0, 10))

    dlg.bind("<Return>", lambda e: choose_save())
    dlg.bind("<Escape>", lambda e: dlg.destroy())
    dlg.protocol("WM_DELETE_WINDOW", dlg.destroy)
    dlg.grab_set()
    hash_spin.focus_set()
    parent.wait_window(dlg)
    return result["settings"]


def _win32_ime():
    """(ctypes, user32, imm32) 또는 None. HWND/HIMC는 포인터 크기라
    서명을 지정하지 않으면 64비트에서 값이 잘려 호출이 조용히 실패한다."""
    try:
        import ctypes
        if not hasattr(ctypes, "windll"):
            return None
        user32 = ctypes.windll.user32
        imm32 = ctypes.windll.imm32
        vp = ctypes.c_void_p
        user32.GetFocus.restype = vp
        user32.GetForegroundWindow.restype = vp
        user32.GetAncestor.argtypes = [vp, ctypes.c_uint]
        user32.GetAncestor.restype = vp
        user32.SetForegroundWindow.argtypes = [vp]
        user32.BringWindowToTop.argtypes = [vp]
        user32.SetFocus.argtypes = [vp]
        user32.SetFocus.restype = vp
        imm32.ImmGetContext.argtypes = [vp]
        imm32.ImmGetContext.restype = vp
        imm32.ImmReleaseContext.argtypes = [vp, vp]
        imm32.ImmGetConversionStatus.argtypes = [
            vp, ctypes.POINTER(ctypes.c_ulong),
            ctypes.POINTER(ctypes.c_ulong)]
        imm32.ImmSetConversionStatus.argtypes = [
            vp, ctypes.c_ulong, ctypes.c_ulong]
        imm32.ImmGetOpenStatus.argtypes = [vp]
        imm32.ImmSetOpenStatus.argtypes = [vp, ctypes.c_bool]
        return ctypes, user32, imm32
    except Exception:
        return None


def _ime_hwnds(win, user32):
    """IME/포커스를 걸어볼 창 핸들들 (포커스 창, 전경 창, 본 창, 루트)."""
    hwnds = []
    for hwnd in (user32.GetFocus(), user32.GetForegroundWindow(),
                 win.winfo_id()):
        if hwnd and hwnd not in hwnds:
            hwnds.append(hwnd)
    for hwnd in list(hwnds):
        root = user32.GetAncestor(hwnd, 2)   # GA_ROOT
        if root and root not in hwnds:
            hwnds.append(root)
    return hwnds


def ime_status(win):
    """진단용: 포커스/전경 HWND와 IME 변환·열림 상태."""
    got = _win32_ime()
    if not got:
        return {}
    ctypes, user32, imm32 = got
    status = {"focus_hwnd": user32.GetFocus(),
              "foreground_hwnd": user32.GetForegroundWindow(),
              "win_hwnd": win.winfo_id()}
    for hwnd in _ime_hwnds(win, user32):
        himc = imm32.ImmGetContext(hwnd)
        if not himc:
            continue
        try:
            conv, sent = ctypes.c_ulong(0), ctypes.c_ulong(0)
            if imm32.ImmGetConversionStatus(
                    himc, ctypes.byref(conv), ctypes.byref(sent)):
                status.setdefault("conv", {})[hwnd] = conv.value
                status.setdefault("open", {})[hwnd] = bool(
                    imm32.ImmGetOpenStatus(himc))
        finally:
            imm32.ImmReleaseContext(hwnd, himc)
    return status


def switch_input_mode(win, korean=False, focus=True):
    """IME를 한글/영문 모드로 바꾼다 (Windows 전용).

    영문으로 바꿀 때는 변환 모드만이 아니라 IME 자체를 닫는다
    (ImmSetOpenStatus False). MS 한글 IME는 변환 모드만 끄면 조합이
    남아 단축키를 삼키는 경우가 있다. 포커스 창만이 아니라 전경 창과
    본 창 루트에도 같이 건다.
    """
    got = _win32_ime()
    if not got:
        return {}
    ctypes, user32, imm32 = got
    try:
        if focus:
            win.focus_force()
        win.update_idletasks()
        IME_CMODE_NATIVE = 0x0001
        for hwnd in _ime_hwnds(win, user32):
            himc = imm32.ImmGetContext(hwnd)
            if not himc:
                continue
            try:
                conv, sent = ctypes.c_ulong(0), ctypes.c_ulong(0)
                if not imm32.ImmGetConversionStatus(
                        himc, ctypes.byref(conv), ctypes.byref(sent)):
                    continue
                if korean:
                    imm32.ImmSetOpenStatus(himc, True)
                    imm32.ImmSetConversionStatus(
                        himc, conv.value | IME_CMODE_NATIVE, sent.value)
                else:
                    imm32.ImmSetConversionStatus(
                        himc, conv.value & ~IME_CMODE_NATIVE, sent.value)
                    imm32.ImmSetOpenStatus(himc, False)
            finally:
                imm32.ImmReleaseContext(hwnd, himc)
    except Exception:
        pass
    return ime_status(win)


# 두벌식 자판에서 각 영문 키가 내는 자모. IME가 한글 모드인 채로
# 단축키를 누르면 keysym/char가 자모로 들어와 S/W/Q 등이 안 먹으므로,
# 자모를 원래 키로 되돌린다.
_JAMO_TO_KEY = {
    "ㅂ": "q", "ㅈ": "w", "ㄷ": "e", "ㄱ": "r", "ㅅ": "t", "ㅛ": "y",
    "ㅕ": "u", "ㅑ": "i", "ㅐ": "o", "ㅔ": "p", "ㅁ": "a", "ㄴ": "s",
    "ㅇ": "d", "ㄹ": "f", "ㅎ": "g", "ㅗ": "h", "ㅓ": "j", "ㅏ": "k",
    "ㅣ": "l", "ㅋ": "z", "ㅌ": "x", "ㅊ": "c", "ㅍ": "v", "ㅠ": "b",
    "ㅜ": "n", "ㅡ": "m",
    "ㅃ": "q", "ㅉ": "w", "ㄸ": "e", "ㄲ": "r", "ㅆ": "t", "ㅒ": "o",
    "ㅖ": "p",
}


def normalize_shortcut_key(keysym, char="", keycode=None):
    """단축키 판정용 키 이름. 한글 모드 자모와 Windows 가상키 코드도
    원래 영문 키로 되돌린다 (지시 입력 후 IME가 한글로 남아 있어도
    단축키가 먹게)."""
    key = str(keysym or "").lower()
    if len(key) == 1 and "a" <= key <= "z":
        return key
    if char in _JAMO_TO_KEY:
        return _JAMO_TO_KEY[char]
    if key in _JAMO_TO_KEY:
        return _JAMO_TO_KEY[key]
    if keycode is not None and 65 <= keycode <= 90:   # Windows VK_A~VK_Z
        return chr(keycode + 32)
    return key


def restore_main_focus(win):
    """모달 입력창이 닫힌 뒤 본 창 활성화/포커스를 되찾고 영문 모드로.

    focus_force만으로는 Windows에서 본 창이 활성화되지 않아 다른
    창으로 갔다 와야 단축키가 먹는 경우가 있어 SetForegroundWindow까지
    같이 건다.
    """
    try:
        win.lift()
    except Exception:
        pass
    got = _win32_ime()
    if got:
        _ctypes, user32, _imm32 = got
        try:
            hwnd = win.winfo_id()
            root = user32.GetAncestor(hwnd, 2) or hwnd   # GA_ROOT
            user32.SetForegroundWindow(root)
            user32.BringWindowToTop(root)
            user32.SetFocus(hwnd)
        except Exception:
            pass
    win.focus_force()
    win.focus_set()
    return switch_to_english_input(win)


def switch_to_english_input(win):
    return switch_input_mode(win, korean=False)


def switch_to_korean_input(win):
    # 입력창이 떠 있는 상태라 메인 창으로 포커스를 뺏으면 안 된다
    switch_input_mode(win, korean=True, focus=False)


def run_gui(root, similarity_threshold=None, hash_size=None):
    import tkinter as tk
    from tkinter import messagebox, simpledialog

    core = ReviewCore(root)
    # 저장된 설정을 기본으로 쓰고, 명령줄 값은 이 실행에만 덮어쓴다
    settings = dict(core.settings)
    if similarity_threshold is not None:
        settings["similarity_threshold"] = similarity_threshold
    if hash_size is not None:
        settings["hash_size"] = hash_size
    settings = normalize_settings(settings)
    composer = Composer(root)
    original_sources = load_original_sources(root)
    try:
        original_sources_mtime = [
            (root / "tools" / ORIGINAL_SOURCES_FILENAME).stat().st_mtime_ns]
    except OSError:
        original_sources_mtime = [None]

    def reload_original_sources_if_changed():
        path = root / "tools" / ORIGINAL_SOURCES_FILENAME
        try:
            mtime = path.stat().st_mtime_ns
        except OSError:
            return False
        if mtime == original_sources_mtime[0]:
            return False
        original_sources_mtime[0] = mtime
        original_sources.clear()
        original_sources.update(load_original_sources(root))
        photo["original_key"] = None  # 원본 패널 강제 갱신
        return True
    queue = core.queue()
    queue_order = {it.name: i for i, it in enumerate(queue)}
    state = {"index": 0, "mode": "move",   # judge | move | size
             "dir": "south",
             "transforms": {d: Transform() for d in ALL_DIRS},
             "similar_dialog": False, "settings_dialog": False,
             "instruction_dialog": False, "debug_keys_left": 0,
             "show_hair": True,   # E로 샘플 헤어 표시/숨김
             "coord": None,       # 좌표 보정 모드 {cands, index}
             "direct": None,      # 이름 입력으로 연 항목 (큐 밖 가능)
             "layer_filter": None,  # 레이어 필터 (None=전체)
             "all_dirs": False,  # ` 키: 3방향 동시 편집
             "settings": settings}

    win = tk.Tk()
    win.title("Lilly-Clothes bak 판정/편집 - 통과만 본 폴더로")
    win.geometry("1960x1080")
    win.configure(bg="#22242c")

    def key_debug(msg):
        """지시 입력 후 단축키가 안 먹는 문제 진단 로그 (tools/key_debug.log)."""
        try:
            path = core.tools / "key_debug.log"
            if path.exists() and path.stat().st_size > 300_000:
                path.write_text("", encoding="utf-8")
            stamp = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
            with path.open("a", encoding="utf-8") as fh:
                fh.write(f"{stamp} {msg}\n")
        except Exception:
            pass
    header_frame = tk.Frame(win, bg="#22242c")
    header_frame.pack(fill="x", padx=10, pady=(8, 2))
    header = tk.Entry(header_frame, bg="#22242c", fg="#ffffff",
                      font=("Malgun Gothic", 14, "bold"),
                      relief="flat", readonlybackground="#22242c",
                      insertbackground="#ffffff")
    header.config(state="readonly")
    header.pack(side="left", fill="x", expand=True)

    def copy_item_name(_event=None):
        """헤더(이름) 클릭 시 현재 항목명을 클립보드에 복사."""
        try:
            item = current()
        except Exception:
            item = None
        if item is None:
            return
        win.clipboard_clear()
        win.clipboard_append(item.name)
        win.update_idletasks()
        try:
            status.config(text=f"이름 복사됨: {item.name}")
        except Exception:
            pass
    def set_header(text):
        header.config(state="normal")
        header.delete(0, "end")
        header.insert(0, text)
        header.config(state="readonly")

    header.bind("<Button-1>", copy_item_name)
    tk.Button(header_frame, text="미리보기 샘플",
              font=("Malgun Gothic", 10),
              command=lambda: open_preview_samples()).pack(
                  side="right", padx=(0, 6))
    settings_button = tk.Button(
        header_frame, text="설정 (O)", font=("Malgun Gothic", 10),
        command=lambda: open_settings())
    settings_button.pack(side="right")

    def run_fix_coords(apply):
        if apply and not messagebox.askokcancel(
                "좌표 보정 적용",
                "기존 옷/헤어 좌표를 표준으로 일괄 보정합니다.\n"
                "원본은 tools/coordinate_backup에 백업됩니다.\n"
                "계속할까요?"):
            return
        count = fix_coords(root, apply=apply)
        messagebox.showinfo(
            "좌표 보정",
            f"{'적용' if apply else '미리보기'}: {count}개 항목\n"
            f"보고서: tools/coordinate_fix_report.txt")
        refresh(f"좌표 보정 {'적용' if apply else '미리보기'} {count}개")

    def cand_width(item):
        return Image.open(item.tex_path("south")).width

    def load_coord():
        coord = state["coord"]
        if coord["index"] >= len(coord["cands"]):
            state["coord"] = None
            reset_transforms()
            refresh("좌표 보정 완료")
            return
        item, cand = coord["cands"][coord["index"]]
        if not all(item.tex_path(d).exists() for d in DIRS):
            coord["index"] += 1  # 삭제/이동된 후보 건너뜀
            load_coord()
            return
        w = cand["width"]
        transforms = {}
        for d in DIRS:
            t = Transform()
            t.sx = t.sy = cand["factor"]
            dx, dy = cand["moves"][d]
            img_h = Image.open(item.tex_path(d)).height
            t.dx = round(dx - (w - w * cand["factor"]) / 2)
            t.dy = round(dy - (img_h - img_h * cand["factor"]) / 2)
            transforms[d] = t
        state["transforms"] = transforms
        state["mode"] = "move"
        state["dir"] = "south"
        refresh(f"좌표 보정안: {cand['desc']}")

    def open_coord_review():
        """메인 창에서 좌표 보정 대상을 하나씩 편집 가능하게 연다."""
        roots = [root]
        bak = root.parent / (root.name + " bak")
        if bak.is_dir():
            roots.append(bak)
        cands = []
        for r in roots:
            for it in discover_items(r):
                if it.name in core.state.get("coord_done", []):
                    continue
                if it.name in core.state.get("passed", []):
                    continue  # 성공 판정 내린 항목은 보정 대상 아님
                cand = coordinate_candidate(it)
                if cand:
                    cands.append((it, cand))
        if not cands:
            messagebox.showinfo("좌표 보정", "보정 대상이 없습니다.")
            return
        state["coord"] = {"cands": cands, "index": 0}
        state["direct"] = None
        load_coord()

    def mark_coord_done(name):
        done = core.state.setdefault("coord_done", [])
        if name not in done:
            done.append(name)
            core.save_state()

    def coord_next(msg=""):
        invalidate_search_cache()
        state["coord"]["index"] += 1
        load_coord()
        if msg and state.get("coord"):
            refresh(msg)

    tk.Button(header_frame, text="좌표 보정 하나씩",
              font=("Malgun Gothic", 10),
              command=open_coord_review).pack(side="right", padx=4)
    tk.Button(header_frame, text="좌표 보정 적용",
              font=("Malgun Gothic", 10),
              command=lambda: run_fix_coords(True)).pack(side="right", padx=4)
    tk.Button(header_frame, text="좌표 보정 미리보기",
              font=("Malgun Gothic", 10),
              command=lambda: run_fix_coords(False)).pack(side="right", padx=4)
    tk.Button(header_frame, text="전체 검사",
              font=("Malgun Gothic", 10),
              command=lambda: (audit_all(root, write_previews=True),
                               messagebox.showinfo(
                                   "전체 검사",
                                   "보고서: tools/audit_report.txt"),
                               refresh("전체 검사 완료"))).pack(
                                   side="right", padx=4)
    # 상단 상태 텍스트 색: 일반(판정)=초록, 편집-이동=하늘색, 사이즈=노랑
    mode_colors = {"judge": "#69db7c", "move": "#66d9ff",
                   "size": "#ffd479"}
    status = tk.Label(win, bg="#22242c", fg=mode_colors["judge"],
                      font=("Malgun Gothic", 11), anchor="w")
    status.pack(fill="x", padx=10)
    # 조정값은 정면/후면/측면 각각 따로 표시 (패널 열과 같은 순서)
    adjust_frame = tk.Frame(win, bg="#22242c")
    adjust_frame.pack(fill="x", padx=10, pady=(2, 0))
    adjust_labels = {}
    for d in DIRS:
        label = tk.Label(adjust_frame, bg="#22242c", fg="#cfd3dc",
                         font=("Malgun Gothic", 10), anchor="w",
                         justify="left")
        label.pack(side="left", expand=True, fill="x")
        adjust_labels[d] = label
    main_frame = tk.Frame(win, bg="#22242c")
    main_frame.pack(padx=10, pady=6)
    left_frame = tk.Frame(main_frame, bg="#22242c")
    left_frame.pack(side="left", anchor="n")
    # 레이어별 개수: 누르면 그 레이어 항목부터 편집하도록 큐를 재배열
    layer_frame = tk.Frame(left_frame, bg="#22242c")
    layer_frame.pack(side="left", anchor="n", padx=(0, 8))
    # 이름으로 다시 편집: 본 폴더 통과 항목/bak 대기 항목도 이름 입력으로 연다
    tk.Label(layer_frame, text="이름으로 다시 편집 (Ctrl+F)",
             bg="#22242c", fg="#ffffff",
             font=("Malgun Gothic", 11, "bold"), anchor="w").pack(fill="x")
    search_var = tk.StringVar()
    search_entry = tk.Entry(layer_frame, textvariable=search_var, width=30,
                            font=("Malgun Gothic", 10))
    search_entry.pack(fill="x", pady=(2, 2))
    search_button = tk.Button(
        layer_frame, text="입력한 항목 열기 (Enter)", anchor="w",
        font=("Malgun Gothic", 10),
        command=lambda: open_search_result())
    search_button.pack(fill="x", pady=1)
    search_list = tk.Listbox(layer_frame, width=30, height=6,
                             font=("Malgun Gothic", 9),
                             bg="#2c2f3a", fg="#cfd3dc",
                             selectbackground="#3d5a80",
                             selectforeground="#ffffff",
                             activestyle="none", exportselection=False)
    search_list.pack(fill="x", pady=(2, 8))
    search_matches = []        # [(항목, 위치), ...] 목록 표시 순서
    search_shown_query = [None]  # 후보를 보여준 입력값 (Enter 재입력 판정)
    all_items_cache = [None]   # 이름 검색용 전체 항목 (쓸 때만 읽음)
    tk.Label(layer_frame, text="레이어별", bg="#22242c", fg="#ffffff",
             font=("Malgun Gothic", 11, "bold"), anchor="w").pack(fill="x")
    layer_buttons = {}
    for key, label in LAYER_FILTERS:
        btn = tk.Button(layer_frame, text=label, anchor="w",
                        font=("Malgun Gothic", 10), width=24,
                        command=lambda k=key: apply_layer_filter(k))
        btn.pack(fill="x", pady=1)
        layer_buttons[key] = btn
    # Def XML 편집: 프리뷰와 레이어별 패널 사이 영역.
    # 레이어/커버파츠/영역은 체크박스로 켜고 끄고, 저장하면 XML에 반영.
    def_edit_frame = tk.Frame(left_frame, bg="#22242c", width=560,
                              height=700)
    def_edit_frame.pack(side="left", anchor="n", padx=(0, 8))
    def_edit_frame.pack_propagate(False)
    tk.Label(def_edit_frame, text="Def XML 편집", bg="#22242c",
             fg="#ffffff", font=("Malgun Gothic", 11, "bold"),
             anchor="w").pack(fill="x")
    _def_cols = tk.Frame(def_edit_frame, bg="#22242c")
    _def_cols.pack(fill="both", expand=True)
    def_col_left = tk.Frame(_def_cols, bg="#22242c", width=272)
    def_col_left.pack(side="left", anchor="n", fill="y", padx=(0, 8))
    def_col_left.pack_propagate(False)
    def_col_right = tk.Frame(_def_cols, bg="#22242c", width=272)
    def_col_right.pack(side="left", anchor="n", fill="y")
    def_col_right.pack_propagate(False)
    def_parent_var = tk.StringVar()
    tk.Label(def_col_left, text="부모 Def", bg="#22242c", fg="#8b8fa3",
             font=("Malgun Gothic", 9), anchor="w").pack(fill="x")
    def_parent_menu = tk.OptionMenu(def_col_left, def_parent_var,
                                    *KNOWN_BASES)
    def_parent_menu.config(font=("Malgun Gothic", 9), anchor="w")
    def_parent_menu.pack(fill="x")
    def_label_var = tk.StringVar()
    tk.Label(def_col_left, text="영어 라벨", bg="#22242c", fg="#8b8fa3",
             font=("Malgun Gothic", 9), anchor="w").pack(fill="x")
    tk.Entry(def_col_left, textvariable=def_label_var,
             font=("Malgun Gothic", 10)).pack(fill="x")
    def_ko_var = tk.StringVar()
    tk.Label(def_col_left, text="한국어 라벨", bg="#22242c",
             fg="#8b8fa3", font=("Malgun Gothic", 9),
             anchor="w").pack(fill="x")
    tk.Entry(def_col_left, textvariable=def_ko_var,
             font=("Malgun Gothic", 10)).pack(fill="x")

    def_check_btns = {}
    def_inherited = {"layers": set(), "groups": set(), "areas": set(),
                     "behind": False, "shell": False, "rot": set()}

    def _check_group(title, names, columns=3, parent=None):
        parent = parent or def_col_left
        tk.Label(parent, text=title, bg="#22242c", fg="#8b8fa3",
                 font=("Malgun Gothic", 9), anchor="w").pack(
                     fill="x", pady=(6, 0))
        frame = tk.Frame(parent, bg="#22242c")
        frame.pack(fill="x")
        for c in range(columns):
            frame.columnconfigure(c, weight=1, uniform="chk")
        vars_ = {}
        for i, name in enumerate(names):
            var = tk.BooleanVar()
            short = name.replace("LillyClothes_Layer_", "").replace("Accessory", "Acc")
            btn = tk.Checkbutton(
                frame, text=short, variable=var, bg="#22242c",
                fg="#cfd3dc", selectcolor="#3d5a80",
                activebackground="#3d5a80", activeforeground="#ffffff",
                font=("Malgun Gothic", 9), anchor="w",
                padx=0, pady=0)
            btn.grid(row=i // columns, column=i % columns, sticky="ew")

            def _hl(*_a, b=btn, v=var, t=title, n=name):
                on = v.get()
                key = {"레이어": "layers", "커버파츠": "groups"}.get(
                    t, "areas")
                inh = on and n in def_inherited[key]
                b.config(bg="#6b5320" if inh else
                         ("#3d5a80" if on else "#22242c"),
                         fg="#ffd98a" if inh else
                         ("#ffffff" if on else "#cfd3dc"),
                         font=("Malgun Gothic", 9, "bold") if on
                         else ("Malgun Gothic", 9))
            var.trace_add("write", _hl)
            _hl()
            vars_[name] = var
            def_check_btns[(title, name)] = (btn, _hl)
        return vars_

    def_layer_vars = _check_group("레이어", KNOWN_LAYERS)
    def_group_vars = _check_group("커버파츠", KNOWN_GROUPS)
    def_behind_var = tk.BooleanVar()
    _behind_btn = tk.Checkbutton(
        def_col_right, text="Behind (몸통/머리 뒤 렌더)",
        variable=def_behind_var, bg="#22242c", fg="#cfd3dc",
        selectcolor="#3d5a80", activebackground="#3d5a80",
        activeforeground="#ffffff",
        font=("Malgun Gothic", 10), anchor="w")
    _behind_btn.pack(fill="x", pady=(6, 0))
    def_shell_var = tk.BooleanVar()
    _shell_btn = tk.Checkbutton(
        def_col_right, text="shellRenderedBehindHead",
        variable=def_shell_var, bg="#22242c", fg="#cfd3dc",
        selectcolor="#3d5a80", activebackground="#3d5a80",
        activeforeground="#ffffff",
        font=("Malgun Gothic", 10), anchor="w")
    _shell_btn.pack(fill="x")
    def_inherit_var = tk.BooleanVar()
    _inherit_btn = tk.Checkbutton(
        def_col_right,
        text="방향 미지정 시 레이어 Behind 기본값 상속",
        variable=def_inherit_var, bg="#22242c", fg="#cfd3dc",
        selectcolor="#3d5a80", activebackground="#3d5a80",
        activeforeground="#ffffff", font=("Malgun Gothic", 10),
        anchor="w")
    _inherit_btn.pack(fill="x")
    for _btn, _var in ((_behind_btn, def_behind_var),
                       (_shell_btn, def_shell_var),
                       (_inherit_btn, def_inherit_var)):
        def _hl2(*_a, b=_btn, v=_var):
            on = v.get()
            inh = on and ((b is _behind_btn and def_inherited["behind"])
                          or (b is _shell_btn
                              and def_inherited["shell"]))
            b.config(bg="#6b5320" if inh else
                     ("#3d5a80" if on else "#22242c"),
                     fg="#ffd98a" if inh else
                     ("#ffffff" if on else "#cfd3dc"),
                     font=("Malgun Gothic", 10, "bold") if on
                     else ("Malgun Gothic", 10))
        _var.trace_add("write", _hl2)
        _hl2()
    tk.Label(def_col_right,
             text="방향별 설정 (Behind / 순서 0~100 / 표시)",
             bg="#22242c", fg="#8b8fa3", font=("Malgun Gothic", 9),
             anchor="w").pack(fill="x", pady=(6, 0))
    def_rot_behind_vars = {}
    def_rot_order_vars = {}
    def_rot_visible_vars = {}
    _rot_frame = tk.Frame(def_col_right, bg="#22242c")
    _rot_frame.pack(fill="x")
    for _c in range(4):
        _rot_frame.columnconfigure(_c, weight=1, uniform="rot")
    for _i, _rot in enumerate(ROTATIONS):
        tk.Label(_rot_frame, text=_rot, bg="#22242c", fg="#cfd3dc",
                 font=("Malgun Gothic", 9), anchor="w",
                 width=6).grid(row=_i, column=0, sticky="ew")
        _bv = tk.StringVar(value="공통")
        _bm = tk.OptionMenu(_rot_frame, _bv, "공통", "뒤", "앞")
        _bm.config(font=("Malgun Gothic", 9), width=4)
        _bm.grid(row=_i, column=1, sticky="ew")
        def_rot_behind_vars[_rot] = _bv
        _ov = tk.StringVar()
        tk.Entry(_rot_frame, textvariable=_ov, width=5,
                 font=("Malgun Gothic", 10)).grid(
                     row=_i, column=2, sticky="ew", padx=(4, 0))
        def_rot_order_vars[_rot] = _ov
        _vv = tk.StringVar(value="기본")
        _vm = tk.OptionMenu(_rot_frame, _vv, "기본", "표시", "숨김")
        _vm.config(font=("Malgun Gothic", 9), width=4)
        _vm.grid(row=_i, column=3, sticky="ew", padx=(4, 0))
        def_rot_visible_vars[_rot] = _vv
    _order_row = tk.Frame(def_col_right, bg="#22242c")
    _order_row.pack(fill="x", pady=(2, 0))
    tk.Label(_order_row, text="공통 renderOrder (빈칸=바닐라)",
             bg="#22242c", fg="#cfd3dc", font=("Malgun Gothic", 9),
             anchor="w").pack(side="left")
    def_order_var = tk.StringVar()
    tk.Entry(_order_row, textvariable=def_order_var, width=6,
             font=("Malgun Gothic", 10)).pack(side="left", padx=(4, 0))
    def_area_vars = _check_group("가림 영역 (areas)", KNOWN_AREAS,
                                 columns=2, parent=def_col_right)
    def_edit_state = {"item": None}

    def load_def_editor(item):
        """항목이 바뀔 때만 편집 패널 값을 XML에서 다시 읽는다."""
        if item is None or def_edit_state["item"] == item.name:
            return
        def_edit_state["item"] = item.name
        refresh_base_maps(item.root)
        found = find_def_block(item.root, item.name)
        if not found:
            return
        _xml, block, _dn = found
        ko_found = find_ko_label(item.root, _dn)
        _vals = parse_def_values(block)
        eff = effective_def_values(_vals)
        _bl, _bg = BASE_APPAREL.get(eff["parent"], (set(), set()))
        _ba, _bb = BASE_EXTENSION.get(eff["parent"], (set(), False))
        def_inherited["layers"] = set() if _vals["layers_no_inherit"] \
            else (_bl - _vals["layers"])
        def_inherited["groups"] = set() if _vals["groups_no_inherit"] \
            else (_bg - _vals["groups"])
        def_inherited["areas"] = set() if _vals["ext_no_inherit"] \
            else (_ba - _vals["areas"])
        def_inherited["behind"] = (not _vals["ext_no_inherit"]
                                   and _bb and not _vals["behind"])
        def_inherited["shell"] = _vals["shell_behind_head"] is None
        def_inherited["rot"] = set() if _vals["ext_no_inherit"] else {
            r for r in BASE_BEHIND_BY_ROT.get(eff["parent"], {})
            if r not in (_vals.get("behind_by_rot") or {})}
        def_parent_var.set(eff["parent"] or KNOWN_BASES[0])
        def_label_var.set(eff["label"])
        def_ko_var.set(ko_found or getattr(item, "ko_label", "") or "")
        for name, var in def_layer_vars.items():
            var.set(name in eff["layers"])
        for name, var in def_group_vars.items():
            var.set(name in eff["groups"])
        for name, var in def_area_vars.items():
            var.set(name in eff["areas"])
        def_behind_var.set(eff["behind"])
        _shell_eff = eff["shell_behind_head"]
        if _shell_eff is None:
            _shell_eff = BASE_SHELL.get(eff["parent"])
        def_shell_var.set(bool(_shell_eff))
        def_inherit_var.set(bool(eff.get("inherit_missing")))
        def_order_var.set("" if eff.get("render_order") is None
                          else str(eff["render_order"]))
        for rot in ROTATIONS:
            bv = (eff.get("behind_by_rot") or {}).get(rot)
            def_rot_behind_vars[rot].set(
                "공통" if bv is None else ("뒤" if bv else "앞"))
            ov = (eff.get("order_by_rot") or {}).get(rot)
            def_rot_order_vars[rot].set("" if ov is None else str(ov))
            vv = (eff.get("visible_by_rot") or {}).get(rot)
            def_rot_visible_vars[rot].set(
                "기본" if vv is None else ("표시" if vv else "숨김"))
        for _b, _h in def_check_btns.values():
            _h()
        _behind_btn.event_generate("<<Inherit>>")


    def collect_def_eff():
        def _int_or_none(text):
            text = (text or "").strip()
            return int(text) if text.lstrip("-").isdigit() else None
        return {"parent": def_parent_var.get(),
                "label": def_label_var.get().strip(),
                "layers": {n for n, v in def_layer_vars.items() if v.get()},
                "groups": {n for n, v in def_group_vars.items() if v.get()},
                "areas": {n for n, v in def_area_vars.items() if v.get()},
                "behind": def_behind_var.get(),
                "shell_behind_head": def_shell_var.get(),
                "inherit_missing": def_inherit_var.get(),
                "render_order": _int_or_none(def_order_var.get()),
                "behind_by_rot": {
                    r: def_rot_behind_vars[r].get() == "뒤"
                    for r in ROTATIONS
                    if def_rot_behind_vars[r].get() != "공통"},
                "order_by_rot": {
                    r: _int_or_none(def_rot_order_vars[r].get())
                    for r in ROTATIONS
                    if _int_or_none(def_rot_order_vars[r].get())
                    is not None},
                "visible_by_rot": {
                    r: def_rot_visible_vars[r].get() == "표시"
                    for r in ROTATIONS
                    if def_rot_visible_vars[r].get() != "기본"}}

    def save_def_editor():
        item = current()
        if item is None:
            return
        eff = collect_def_eff()
        try:
            fname = save_def_values(item.root, item.name, eff,
                                    ko_label=def_ko_var.get().strip()
                                    or None)
        except Exception as exc:
            status.config(text=f"Def 저장 실패: {exc}")
            return
        item.ko_label = def_ko_var.get().strip()
        def_edit_state["item"] = None
        refresh(f"Def XML 저장됨: {item.name} ({fname})")

    def save_def_editor_quiet(item):
        """W/S 반영 시 Def 편집값도 같이 저장 (실패해도 편집 반영은 계속)."""
        if item is None or def_edit_state["item"] != item.name:
            return
        eff = collect_def_eff()
        try:
            save_def_values(item.root, item.name, eff,
                            ko_label=def_ko_var.get().strip() or None)
            item.ko_label = def_ko_var.get().strip()
        except Exception:
            pass

    canvas = tk.Canvas(left_frame, width=576, height=576, bg="#343742",
                       highlightthickness=0)
    canvas.pack(side="left")
    original_frame = tk.Frame(main_frame, bg="#22242c")
    original_frame.pack(side="left", padx=(10, 0))
    original_title = tk.Label(original_frame, text="원본", bg="#22242c",
                              fg="#ffffff", font=("Malgun Gothic", 11, "bold"),
                              anchor="w")
    original_title.pack(fill="x")
    original_canvas = tk.Canvas(original_frame, width=461, height=576,
                                bg="#343742", highlightthickness=0)
    original_canvas.pack()
    original_name = tk.Label(original_frame, text="", bg="#22242c",
                             fg="#8b8fa3", font=("Malgun Gothic", 10),
                             anchor="w")
    original_name.pack(fill="x")
    # 사이즈 조절 버튼: 선택 방향 전체/가로/세로 + 전 방향 전체
    def edit_targets():
        """편집 대상 변환값 목록. ` 토글이 켜지면 3방향 전부."""
        if state.get("all_dirs"):
            return [state["transforms"][d] for d in DIRS]
        return [state["transforms"][state["dir"]]]

    def edit_scope_label():
        return "전 방향" if state.get("all_dirs") else DIR_LABEL[state["dir"]]

    def adjust_size(axis, delta, all_dirs=False):
        if state["mode"] == "judge":
            state["mode"] = "move"
        dirs = DIRS if (all_dirs or state.get("all_dirs")) else [state["dir"]]
        for d in dirs:
            t = state["transforms"][d]
            if axis in ("both", "x"):
                t.sx = max(0.1, min(3.0, t.sx + delta))
            if axis in ("both", "y"):
                t.sy = max(0.1, min(3.0, t.sy + delta))
        refresh()
        win.focus_force()

    size_button_frame = tk.Frame(win, bg="#22242c")
    size_button_frame.pack(fill="x", padx=10, pady=(0, 2))
    tk.Label(size_button_frame, text="사이즈(선택 방향):", bg="#22242c",
             fg="#cfd3dc", font=("Malgun Gothic", 10)).pack(side="left")
    for text, axis, delta, all_dirs in [
            ("전체 -5%", "both", -0.05, False),
            ("전체 -1%", "both", -0.01, False),
            ("전체 +1%", "both", 0.01, False),
            ("전체 +5%", "both", 0.05, False),
            ("가로 -1%", "x", -0.01, False),
            ("가로 +1%", "x", 0.01, False),
            ("세로 -1%", "y", -0.01, False),
            ("세로 +1%", "y", 0.01, False),
            ("전 방향 전체 -1%", "both", -0.01, True),
            ("전 방향 전체 +1%", "both", 0.01, True)]:
        tk.Button(size_button_frame, text=text,
                  font=("Malgun Gothic", 10),
                  command=lambda a=axis, d=delta, ad=all_dirs:
                  adjust_size(a, d, ad)).pack(side="left", padx=2)
    def toggle_flip():
        if state["mode"] == "judge":
            state["mode"] = "move"
        targets = edit_targets()
        value = not targets[0].flip
        for t in targets:
            t.flip = value
        refresh(f"{edit_scope_label()} 좌우 반전 "
                + ("켜짐" if value else "꺼짐"))
        win.focus_force()

    tk.Button(size_button_frame, text="좌우 반전(H)",
              font=("Malgun Gothic", 10),
              command=toggle_flip).pack(side="left", padx=2)

    def toggle_flip_y():
        if state["mode"] == "judge":
            state["mode"] = "move"
        targets = edit_targets()
        value = not targets[0].flip_y
        for t in targets:
            t.flip_y = value
        refresh(f"{edit_scope_label()} 상하 반전 "
                + ("켜짐" if value else "꺼짐"))
        win.focus_force()

    tk.Button(size_button_frame, text="상하 반전(Shift+H)",
              font=("Malgun Gothic", 10),
              command=toggle_flip_y).pack(side="left", padx=2)

    def toggle_shear_comp():
        if state["mode"] == "judge":
            state["mode"] = "move"
        targets = edit_targets()
        value = not targets[0].shear_comp
        Transform.shear_comp_default = value
        for t in targets:
            t.shear_comp = value
        refresh(f"{edit_scope_label()} 비틀기 회전보정 "
                + ("켜짐" if value else "꺼짐"))
        win.focus_force()

    tk.Button(size_button_frame, text="비틀기 회전보정(G)",
              font=("Malgun Gothic", 10),
              command=toggle_shear_comp).pack(side="left", padx=2)

    def adjust_thickness(delta):
        if state["mode"] == "judge":
            state["mode"] = "move"
        targets = edit_targets()
        for t in targets:
            t.thick = max(0.4, min(1.5, t.thick + delta))
        refresh(f"{edit_scope_label()} 상하 두께 {targets[0].thick:.0%} "
                "(굴곡 유지)")
        win.focus_force()

    tk.Button(size_button_frame, text="두께 -5%(T)",
              font=("Malgun Gothic", 10),
              command=lambda: adjust_thickness(-0.05)).pack(side="left", padx=2)
    tk.Button(size_button_frame, text="두께 +5%(Shift+T)",
              font=("Malgun Gothic", 10),
              command=lambda: adjust_thickness(0.05)).pack(side="left", padx=2)

    def adjust_bend(delta):
        if state["mode"] == "judge":
            state["mode"] = "move"
        targets = edit_targets()
        for t in targets:
            t.bend = max(-40.0, min(40.0, t.bend + delta))
        refresh(f"{edit_scope_label()} 휘어짐 {targets[0].bend:+g}px "
                + ("(오목)" if targets[0].bend > 0 else
                   "(볼록)" if targets[0].bend < 0 else ""))
        win.focus_force()

    tk.Button(size_button_frame, text="오목(U)",
              font=("Malgun Gothic", 10),
              command=lambda: adjust_bend(2.0)).pack(side="left", padx=2)
    tk.Button(size_button_frame, text="볼록(Y)",
              font=("Malgun Gothic", 10),
              command=lambda: adjust_bend(-2.0)).pack(side="left", padx=2)
    # 하단 설명은 모드별로 분류하고, 현재 모드 줄만 모드 색으로 강조한다
    help_lines = [
        ("judge", "[판정] S 통과(유사 비교 후 본 폴더) · Delete 삭제 · F 실패/편집 · "
                  "Z 복원 · PgDn/PgUp·N/P 다음/이전"),
        ("move", "[편집-이동] 방향키 이동 · A/D 기울기(정/후/측면, A 반시계/D 시계, "
                 "Shift 5°) · X 사이즈 조정 모드 · "
                 "` 3방향 동시 · H 좌우 반전 · Shift+H 상하 반전 · V/B 비틀기 · G 회전보정 · T/Shift+T 상하 두께 · U 오목/Y 볼록 휘어짐(두께 유지) · W 반영 · S 반영+통과 · ESC 판정"),
        ("size", "[편집-사이즈] ←→ 가로 크기 · ↑↓ 세로 크기 · "
                 "Shift+방향키 이동 조정 · A/D 기울기(정/후/측면) · "
                 "W 반영 · S 반영+통과 · X 다시/ESC 이동"),
        ("common", "[공통] Ctrl+F 이름으로 다시 편집(영문/한국어명, 본/bak 전체) · "
                   "1/2/3 정/후/측면 선택 · E 샘플 헤어 표시/숨김 · "
                   "R 다시 만들기 · Q 지시 입력(처리 후 다음) · "
                   "O 설정(해시 크기/검사 거리/헤어·바디 투명도)"),
    ]
    help_labels = {}
    for group, text in help_lines:
        label = tk.Label(win, text=text, bg="#22242c", fg="#8b8fa3",
                         font=("Malgun Gothic", 10), justify="left",
                         anchor="w")
        label.pack(fill="x", padx=10)
        help_labels[group] = label
    tk.Frame(win, bg="#22242c", height=8).pack(fill="x")
    photo = {"img": None, "original": None, "original_key": None}

    def refresh_original(item):
        """오른쪽 원본 패널 갱신. 같은 원본이면 다시 읽지 않는다."""
        path = find_original(item, original_sources) if item else None
        key = None
        if path is not None:
            try:
                stat = path.stat()
                key = (str(path), stat.st_mtime_ns, stat.st_size)
            except OSError:
                path = None
        if key == photo["original_key"]:
            return
        photo["original_key"] = key
        original_canvas.delete("all")
        if path is None:
            photo["original"] = None
            mapped = original_sources.get(item.name) if item else None
            if mapped:
                original_name.config(
                    text=f"원본 파일 없음: {Path(mapped).name} "
                         f"(dress·dress\\bak에 없음)")
            else:
                original_name.config(
                    text="원본 없음 (tools/original_sources.tsv 에 매핑 없음)")
            original_canvas.create_text(
                230, 288, text="원본 없음", fill="#8b8fa3",
                font=("Malgun Gothic", 16, "bold"))
            return
        try:
            with Image.open(path) as src:
                img = src.convert("RGB")
        except Exception:
            photo["original"] = None
            original_name.config(text=f"원본 열기 실패: {path}")
            original_canvas.create_text(
                230, 288, text="원본 열기 실패", fill="#8b8fa3",
                font=("Malgun Gothic", 16, "bold"))
            return
        img.thumbnail((461, 576), Image.LANCZOS)
        photo["original"] = ImageTk.PhotoImage(img)
        original_canvas.create_image(230, 288, anchor="center",
                                     image=photo["original"])
        original_name.config(text=str(path))

    def current():
        if state.get("coord"):
            cands = state["coord"]["cands"]
            idx = state["coord"]["index"]
            return cands[idx][0] if idx < len(cands) else None
        if state.get("direct") is not None:
            return state["direct"]
        return queue[state["index"]] if queue else None

    def is_main_item(item):
        return item is not None and \
            Path(item.root).resolve() == Path(root).resolve()

    def refresh_layer_counts():
        counts = {}
        for it in queue:
            k = item_layer_key(it)
            counts[k] = counts.get(k, 0) + 1
        for key, label in LAYER_FILTERS:
            n = len(queue) if key is None else counts.get(key, 0)
            selected = state.get("layer_filter") == key
            layer_buttons[key].config(
                text=f"{label}  {n}개",
                bg="#3d5a80" if selected else "#343742",
                fg="#ffffff" if selected else "#cfd3dc",
                activebackground="#3d5a80", activeforeground="#ffffff")

    def apply_layer_filter(key):
        state["layer_filter"] = key
        if key is None:
            queue.sort(key=lambda it: queue_order.get(it.name, 1 << 30))
        else:
            # 선택 레이어를 앞으로 (원래 순서 유지), 나머지는 뒤에 그대로
            queue.sort(key=lambda it: 0 if item_layer_key(it) == key else 1)
        state["index"] = 0
        state["coord"] = None
        state["direct"] = None
        reset_transforms()
        label = dict(LAYER_FILTERS)[key]
        refresh(f"레이어 필터: {label}부터 편집")
        win.focus_force()


    _extras_cache = {}

    def preview_extras():
        """설정에 지정된 샘플 항목들을 (항목, def값)으로 해석."""
        names = state["settings"].get("preview_extras") or []
        if not names:
            return []
        if all_items_cache[0] is None:
            all_items_cache[0] = core.all_items()
        by_name = {}
        for it, _where in all_items_cache[0]:
            by_name.setdefault(it.name, it)
        out = []
        for name in names:
            it = by_name.get(name)
            if it is None:
                continue
            if name not in _extras_cache:
                eff = {}
                for base in (root, core.staging):
                    found = find_def_block(base, name)
                    if found:
                        eff = effective_def_values(
                            parse_def_values(found[1]))
                        break
                _extras_cache[name] = eff
            out.append({"item": it, "eff": _extras_cache[name]})
        return out

    def open_preview_samples():
        """미리보기에 같이 입힐 헤어/의상/악세 지정 창."""
        win2 = tk.Toplevel(win)
        win2.title("미리보기 샘플 지정")
        win2.geometry("440x680")
        win2.configure(bg="#22242c")
        tk.Label(win2, text="같이 입힐 항목 선택 (검색 후 클릭, 여러 개 가능)",
                 bg="#22242c", fg="#cfd3dc",
                 font=("Malgun Gothic", 10)).pack(fill="x", padx=8, pady=6)
        query = tk.StringVar()
        tk.Entry(win2, textvariable=query,
                 font=("Malgun Gothic", 11)).pack(fill="x", padx=8)
        filter_key = [None]
        filter_frame = tk.Frame(win2, bg="#22242c")
        filter_frame.pack(fill="x", padx=8, pady=(6, 0))
        filter_buttons = {}

        def set_filter(key):
            filter_key[0] = key
            for k, b in filter_buttons.items():
                b.config(bg="#3d5a80" if k == key else "#2c2f3a",
                         fg="#ffffff" if k == key else "#cfd3dc")
            refill()

        for i, (key, label) in enumerate(LAYER_FILTERS):
            btn = tk.Button(filter_frame, text=label,
                            font=("Malgun Gothic", 9),
                            bg="#2c2f3a", fg="#cfd3dc",
                            command=lambda k=key: set_filter(k))
            btn.grid(row=i // 3, column=i % 3, sticky="ew",
                     padx=1, pady=1)
            filter_buttons[key] = btn
        for c in range(3):
            filter_frame.columnconfigure(c, weight=1)
        # 32px 아이콘 바둑판
        grid_frame = tk.Frame(win2, bg="#22242c")
        grid_frame.pack(fill="both", expand=True, padx=8, pady=6)
        canvas2 = tk.Canvas(grid_frame, bg="#2c2f3a",
                            highlightthickness=0)
        scrollbar = tk.Scrollbar(grid_frame, orient="vertical",
                                 command=canvas2.yview)
        canvas2.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas2.pack(side="left", fill="both", expand=True)
        hover_label = tk.Label(win2, text="", bg="#22242c",
                               fg="#cfd3dc", font=("Malgun Gothic", 9),
                               anchor="w")
        hover_label.pack(fill="x", padx=8)
        if all_items_cache[0] is None:
            all_items_cache[0] = core.all_items()
        selected = set(state["settings"].get("preview_extras") or [])
        shown = []
        icon_refs = []
        cell = 40
        cols = 9

        def save_selected():
            state["settings"]["preview_extras"] = sorted(selected)
            core.save_settings(state["settings"])
            refresh()

        def refill(*_a):
            q = query.get().strip().lower()
            shown.clear()
            icon_refs.clear()
            canvas2.delete("all")
            items = []
            for it, _where in all_items_cache[0]:
                if filter_key[0] is not None and \
                        item_layer_key(it) != filter_key[0]:
                    continue
                if q and q not in it.name.lower() and \
                        q not in (it.ko_label or ""):
                    continue
                items.append(it)
                if len(items) >= 600:
                    break
            for i, it in enumerate(items):
                shown.append(it.name)
                x, y = (i % cols) * cell, (i // cols) * cell
                bg = "#3d5a80" if it.name in selected else "#343742"
                canvas2.create_rectangle(
                    x + 1, y + 1, x + cell - 1, y + cell - 1,
                    fill=bg, outline="#4a7db5" if it.name in selected
                    else "#22242c", width=2 if it.name in selected else 1,
                    tags=(f"cell{i}",))
                try:
                    img = Image.open(it.tex_path("south")).convert("RGBA")
                    bbox = img.getbbox()
                    if bbox:
                        img = img.crop(bbox)
                    img.thumbnail((32, 32), Image.LANCZOS)
                    photo_img = ImageTk.PhotoImage(img)
                    icon_refs.append(photo_img)
                    canvas2.create_image(x + cell // 2, y + cell // 2,
                                         image=photo_img,
                                         tags=(f"cell{i}",))
                except (OSError, ValueError):
                    canvas2.create_text(x + cell // 2, y + cell // 2,
                                        text="?", fill="#cfd3dc",
                                        tags=(f"cell{i}",))
            rows = (len(items) + cols - 1) // cols
            canvas2.configure(scrollregion=(0, 0, cols * cell,
                                           max(rows * cell, 1)))

        def cell_index(event):
            x = canvas2.canvasx(event.x)
            y = canvas2.canvasy(event.y)
            i = int(y // cell) * cols + int(x // cell)
            return i if 0 <= i < len(shown) else None

        def on_click(event):
            i = cell_index(event)
            if i is None:
                return
            name = shown[i]
            if name in selected:
                selected.discard(name)
            else:
                selected.add(name)
            save_selected()
            refill()

        def on_hover(event):
            i = cell_index(event)
            hover_label.config(
                text=shown[i] if i is not None else "")

        canvas2.bind("<Button-1>", on_click)
        canvas2.bind("<Motion>", on_hover)
        canvas2.bind("<MouseWheel>",
                     lambda e: canvas2.yview_scroll(
                         -1 if e.delta > 0 else 1, "units"))
        query.trace_add("write", refill)

        def clear_all():
            selected.clear()
            save_selected()
            refill()

        tk.Button(win2, text="전부 해제", font=("Malgun Gothic", 10),
                  command=clear_all).pack(fill="x", padx=8,
                                          pady=(0, 8))
        set_filter(None)
        query_entry = win2.winfo_children()[1]
        query_entry.focus_set()

    def refresh(msg=""):
        item = current()
        if item is None:
            set_header("bak에 판정 대기 항목 없음")
            status.config(text=msg, fg=mode_colors["judge"])
            for d in DIRS:
                adjust_labels[d].config(
                    text=f"{DIR_LABEL[d]}\n"
                         f"{Transform().describe_compact(d == 'east')}",
                    fg="#cfd3dc", bg="#22242c",
                    font=("Malgun Gothic", 10))
            for group, label in help_labels.items():
                label.config(fg=mode_colors["judge"] if group == "judge"
                             else "#8b8fa3")
            canvas.delete("all")
            def_edit_state["item"] = None
            refresh_layer_counts()
            refresh_original(None)
            return
        failed = " [실패 표시됨]" if item.name in core.state["failed"] else ""
        mode = {"judge": "판정", "move": "편집-이동",
                "size": "편집-사이즈 조정"}[state["mode"]]
        if state.get("coord"):
            where = "bak" if item.root.name.endswith(" bak") else "본"
            header_text = (
                f"[좌표 보정 {where}] "
                f"{state['coord']['index'] + 1}/"
                f"{len(state['coord']['cands'])}  {item.name}  "
                f"({item_kind_label(item)}){failed}  "
                f"W 적용(머무름) · S 적용+다음 · N 건너뛰기 · R 다시 만들기 · Delete 삭제 · ESC 종료")
        elif state.get("direct") is not None:
            where = "본" if is_main_item(item) else "bak"
            status_label = core.item_status_label(item, where)
            finish = ("S 반영+큐 복귀" if where == "본"
                      else "S 반영+통과")
            ko = f" · {item.ko_label}" if getattr(item, "ko_label", "") else ""
            header_text = (
                f"[다시 편집·{status_label}]  {item.name}{ko}  "
                f"({item_kind_label(item)}){failed}  "
                f"W 반영(머무름) · {finish} · ESC 큐 복귀")
        else:
            header_text = (
                f"[bak] {state['index'] + 1}/{len(queue)}  {item.name}  "
                f"({item_kind_label(item)}){failed}")
        set_header(header_text)
        load_def_editor(item)
        refresh_layer_counts()
        status.config(
            fg=mode_colors[state["mode"]],
            text=f"모드: {mode} · 선택: "
                 f"{'전 방향 동시(3방향)' if state.get('all_dirs') else DIR_LABEL[state['dir']]}"
                 f" · 제작 시간 {creation_time_text(root, item.name)}"
                 f" · 샘플 헤어 {'표시' if state['show_hair'] else '숨김'}"
                 f" · 헤어 투명도 "
                 f"{(1 - state['settings']['hair_opacity']):.0%}"
                 f" · 바디 투명도 "
                 f"{(1 - state['settings']['body_opacity']):.0%}"
                 + (f" · {msg}" if msg else ""))
        for d in DIRS:
            selected = state.get("all_dirs") or d == state["dir"]
            adjust_labels[d].config(
                text=(f"{'▶ ' if selected else ''}{DIR_LABEL[d]}\n"
                      f"{state['transforms'][d].describe_compact(d == 'east')}"),
                fg=mode_colors[state["mode"]] if selected else "#cfd3dc",
                bg="#2c2f3a" if selected else "#22242c",
                font=("Malgun Gothic", 10, "bold") if selected
                else ("Malgun Gothic", 10))
        active_group = state["mode"]
        for group, label in help_labels.items():
            label.config(
                fg=mode_colors[state["mode"]] if group == active_group
                else "#8b8fa3",
                font=("Malgun Gothic", 10, "bold") if group == active_group
                else ("Malgun Gothic", 10))
        dirs = DIRS + (["west"] if item.tex_path("west").exists()
                       else [])
        canvas.config(width=192 * len(dirs))
        img = composer.compose(
            item, state["transforms"], dirs=dirs,
            hair_visible=state["show_hair"], sample_hair=True,
            hair_opacity=state["settings"]["hair_opacity"],
            body_opacity=state["settings"]["body_opacity"],
            show_clip=True, extras=preview_extras(),
            current_eff=collect_def_eff()
            if def_edit_state["item"] == item.name else None)
        photo["img"] = ImageTk.PhotoImage(img)
        canvas.delete("all")
        canvas.create_image(0, 0, anchor="nw", image=photo["img"])
        sel_dirs = dirs if state.get("all_dirs") else [state["dir"]]
        for d in sel_dirs:
            if d not in dirs:
                continue
            x = dirs.index(d) * 192
            for y in (0, 288):
                canvas.create_rectangle(x + 1, y + 1, x + 191, y + 287,
                                        outline=mode_colors[state["mode"]],
                                        width=2)
        canvas.create_line(0, 288, 192 * len(dirs), 288,
                           fill="#22242c", width=2)
        refresh_original(item)


    _def_refresh_job = [None]

    def _def_changed(*_a):
        if _def_refresh_job[0] is not None:
            win.after_cancel(_def_refresh_job[0])
        _def_refresh_job[0] = win.after(150, lambda: refresh())

    for _v in ([def_behind_var, def_shell_var, def_inherit_var,
                def_order_var]
               + list(def_layer_vars.values())
               + list(def_group_vars.values())
               + list(def_area_vars.values())
               + list(def_rot_behind_vars.values())
               + list(def_rot_order_vars.values())
               + list(def_rot_visible_vars.values())):
        _v.trace_add("write", _def_changed)

    def reset_transforms():
        state["transforms"] = {d: Transform() for d in ALL_DIRS}
        state["mode"] = "move"
        state["dir"] = "south"
        state["all_dirs"] = False

    def advance(msg=""):
        # 이름 입력으로 연 항목은 큐 항목이 아니므로 큐를 건드리지 않고
        # 다시 편집만 끝내고 원래 큐 자리로 돌아간다
        if state.get("direct") is not None:
            state["direct"] = None
            invalidate_search_cache()
            reset_transforms()
            refresh(msg)
            return
        # 판정된 항목은 큐에서 빼고 같은 자리(다음 항목)를 보여준다
        if queue:
            queue.pop(state["index"])
            if state["index"] >= len(queue):
                state["index"] = max(0, len(queue) - 1)
        invalidate_search_cache()
        reset_transforms()
        refresh(msg)

    # ---- 이름으로 다시 편집 (본 폴더 통과 항목/bak 대기 항목 포함)
    def invalidate_search_cache():
        # 항목이 이동/삭제됐으니 후보 목록을 비우고 다음 검색 때 다시 읽는다
        all_items_cache[0] = None
        search_matches[:] = []
        search_list.delete(0, "end")

    def update_search_candidates(*_args, preserve_selection=False):
        query = search_var.get()
        if all_items_cache[0] is None:
            if not query.strip():
                search_matches[:] = []
                search_list.delete(0, "end")
                return
            all_items_cache[0] = core.all_items()
        ranked = rank_item_matches(all_items_cache[0], query)[:50]
        search_matches[:] = [(item, where) for _rank, item, where in ranked]
        prev = search_list.curselection()
        search_list.delete(0, "end")
        remake = core.remake_names()
        instructed = core.instruction_names()
        passed = core.passed_names()
        korean_query = any("\uac00" <= ch <= "\ud7a3" or ch in _CHOSEONG
                           for ch in query)
        for item, where in search_matches:
            label = core.item_status_label(
                item, where, remake=remake, instructed=instructed,
                passed=passed)
            if item.ko_label and korean_query:
                text = f"[{label}] {item.ko_label} ({item.name})"
            elif item.ko_label:
                text = f"[{label}] {item.name} · {item.ko_label}"
            else:
                text = f"[{label}] {item.name}"
            search_list.insert("end", text)
        if search_matches:
            idx = prev[0] if preserve_selection and prev \
                and prev[0] < len(search_matches) else 0
            search_list.selection_clear(0, "end")
            search_list.selection_set(idx)
            search_list.activate(idx)
            search_list.see(idx)

    def focus_search():
        search_entry.focus_force()
        search_entry.selection_range(0, "end")
        search_entry.icursor("end")
        # 영문명/한국어명 둘 다 입력할 수 있게 IME 모드는 건드리지 않는다
        if all_items_cache[0] is None and search_var.get().strip():
            update_search_candidates()

    def confirm_discard_transforms(destination, same_name=None):
        if not any(t.changed for t in state["transforms"].values()):
            return True
        cur = current()
        if cur is not None and same_name and cur.name == same_name:
            return True
        return messagebox.askokcancel(
            "반영 안 한 편집값",
            f"{cur.name if cur else ''} 편집값이 아직 반영(W)되지 "
            f"않았습니다.\n{destination} 이동하면 편집값은 버려집니다.\n"
            "이동할까요?", parent=win)

    def open_found_item(item, where):
        """찾은 항목을 편집 화면에 연다. 큐에 있으면 그 자리로, 없으면
        다시 편집(direct)으로 연다."""
        if not confirm_discard_transforms(f"{item.name}으로",
                                          same_name=item.name):
            focus_search()
            return False
        state["coord"] = None
        queue_names = [it.name for it in queue]
        if where == "bak" and item.name in queue_names:
            state["direct"] = None
            state["index"] = queue_names.index(item.name)
            ko = f" · {item.ko_label}" if item.ko_label else ""
            msg = f"큐에서 열음: {item.name}{ko} [bak·큐]"
        else:
            state["direct"] = item
            label = core.item_status_label(item, where)
            ko = f" · {item.ko_label}" if item.ko_label else ""
            msg = (f"다시 편집: {item.name}{ko} [{label}] · "
                   "W 반영(머무름) · "
                   + ("S 반영 후 큐 복귀 · " if where == "본"
                      else "S 반영+통과 · ")
                   + "ESC 큐 복귀")
        reset_transforms()
        refresh(msg)
        win.focus_force()
        win.focus_set()
        switch_to_english_input(win)
        return True

    def open_search_result(chosen=None):
        """입력칸 이름으로 항목을 찾아 연다.

        정확히 하나면 바로 열고, 후보가 여럿이면 목록을 보여준 뒤
        Enter를 다시 누르거나 더블클릭하면 선택한 후보를 연다.
        """
        # 열 때는 최신 폴더 상태로 다시 찾는다 (방금 통과/제작된 항목 포함)
        all_items_cache[0] = core.all_items()
        if chosen is not None:
            item, where = chosen
            # 목록이 낡았을 수 있으니 같은 이름/위치로 다시 확인한다
            fresh = [(it, w) for it, w in all_items_cache[0]
                     if it.name == item.name and w == where]
            if not fresh:
                update_search_candidates()
                refresh(f"항목이 이동/삭제됨: {item.name} [{where}]")
                focus_search()
                return
            open_found_item(fresh[0][0], fresh[0][1])
            return
        query = search_var.get().strip()
        if not query:
            focus_search()
            return
        ranked = rank_item_matches(all_items_cache[0], query)
        update_search_candidates(preserve_selection=True)
        if not ranked:
            search_shown_query[0] = None
            refresh(f"이름으로 찾은 항목 없음: {query} "
                    "(본 폴더와 bak 전체에서 검색)")
            focus_search()
            return
        exact = [r for r in ranked if r[0] <= 1]
        if len(exact) == 1:
            search_shown_query[0] = None
            open_found_item(exact[0][1], exact[0][2])
            return
        if len(ranked) == 1:
            search_shown_query[0] = None
            open_found_item(ranked[0][1], ranked[0][2])
            return
        # 후보 여럿: 처음 Enter는 목록 제시, 같은 입력으로 다시 Enter면 선택 열기
        selection = search_list.curselection()
        if search_shown_query[0] == query and selection:
            idx = selection[0]
            if idx < len(search_matches):
                search_shown_query[0] = None
                open_found_item(*search_matches[idx])
                return
        search_shown_query[0] = query
        if exact:
            msg = (f"같은 이름이 {len(exact)}곳에 있음: {query} · "
                   "목록에서 본/bak를 골라 더블클릭하거나 Enter")
        else:
            msg = (f"후보 {len(ranked)}개: {query} · "
                   "목록에서 골라 더블클릭하거나 Enter")
        refresh(msg)
        focus_search()

    def on_search_list_open(_event=None):
        selection = search_list.curselection()
        if selection and selection[0] < len(search_matches):
            search_shown_query[0] = None
            open_search_result(chosen=search_matches[selection[0]])
        return "break"

    search_var.trace_add("write", update_search_candidates)
    search_entry.bind("<Return>", lambda e: (open_search_result(), "break")[1])
    search_entry.bind("<KP_Enter>", lambda e: (open_search_result(), "break")[1])
    search_entry.bind("<Down>", lambda e: (search_list.focus_force(),
                                           "break")[1])
    search_entry.bind("<Escape>", lambda e: (win.focus_force(), "break")[1])
    search_entry.bind("<Control-f>", lambda e: (focus_search(), "break")[1])
    search_list.bind("<Double-Button-1>", on_search_list_open)
    search_list.bind("<Return>", on_search_list_open)
    search_list.bind("<KP_Enter>", on_search_list_open)
    search_list.bind("<Escape>", lambda e: (win.focus_force(), "break")[1])
    search_list.bind("<Control-f>", lambda e: (focus_search(), "break")[1])

    def preview_thumb(item, size=352, transforms=None):
        """프리뷰 썸네일. 편집 중(transforms)이면 현재 상태로 합성."""
        if transforms is not None:
            img = composer.compose(
                item, transforms, hair_visible=state["show_hair"],
                sample_hair=True,
                hair_opacity=state["settings"]["hair_opacity"],
                body_opacity=state["settings"]["body_opacity"],
                show_clip=True, extras=preview_extras(),
                current_eff=collect_def_eff()
                if def_edit_state["item"] == item.name else None
            ).convert("RGB")
            return ImageTk.PhotoImage(
                img.resize((size, size), Image.LANCZOS))
        path = item.preview_path()
        if path.exists():
            img = Image.open(path).convert("RGB")
        else:
            img = composer.compose(item, None).convert("RGB")
        return ImageTk.PhotoImage(img.resize((size, size), Image.LANCZOS))

    def open_settings():
        if state["similar_dialog"] or state["settings_dialog"]:
            return
        state["settings_dialog"] = True
        try:
            chosen = show_settings_dialog(win, state["settings"])
        finally:
            state["settings_dialog"] = False
        if chosen is None:
            refresh("설정 취소")
            return
        state["settings"] = core.save_settings(chosen)
        n = state["settings"]["hash_size"]
        refresh(f"설정 저장: 해시 크기 {n} (각 {n * n}비트) · "
                f"검사 거리 {state['settings']['similarity_threshold']:.1%} "
                f"이내 · 헤어 투명도 "
                f"{(1 - state['settings']['hair_opacity']):.0%} · "
                f"바디 투명도 "
                f"{(1 - state['settings']['body_opacity']):.0%} "
                f"(tools/{SETTINGS_FILENAME})")

    def confirm_similar(item, transforms=None):
        """반영 전 유사 비교. 비슷한 기존 항목이 있으면 프리뷰를 전부
        보여주고 반영 여부를 묻는다.

        반환: True 반영 진행 / False 반영 보류 /
        "delete" 후보 자체를 삭제 (호출 쪽에서 삭제 후 다음 항목).
        비슷한 기존 항목은 창 안에서 바로 삭제할 수 있다.
        """
        threshold = state["settings"]["similarity_threshold"]
        results = core.similar_items(
            item, threshold, transforms,
            hash_size=state["settings"]["hash_size"])
        if not results:
            return True
        result = {"choice": False}
        state["similar_dialog"] = True
        dlg = tk.Toplevel(win)
        dlg.title(f"비슷한 기존 항목 {len(results)}개 - {item.name}")
        dlg.configure(bg="#22242c")
        dlg.transient(win)
        # 중복창은 가로로 크게: 화면 너비에 맞춰 최대 1600px
        dlg_w = min(1600, max(900, dlg.winfo_screenwidth() - 80))
        dlg_h = min(980, max(700, dlg.winfo_screenheight() - 80))
        dlg.geometry(f"{dlg_w}x{dlg_h}")
        photos = []
        top = tk.Frame(dlg, bg="#22242c")
        top.pack(fill="x", padx=10, pady=8)
        cand = preview_thumb(item, 288, transforms or state["transforms"])
        photos.append(cand)
        left = tk.Frame(top, bg="#22242c")
        left.pack(side="left")
        tk.Label(left, image=cand, bg="#22242c").pack()
        tk.Label(left, text=f"반영 후보\n{item.name}",
                 bg="#22242c", fg="#ffd479", wraplength=300,
                 font=("Malgun Gothic", 10, "bold")).pack()
        right = tk.Frame(top, bg="#22242c")
        right.pack(side="left", fill="both", expand=True, padx=(12, 0))
        info_label = tk.Label(
            right, bg="#22242c", fg="#ffffff", anchor="w",
            justify="left", font=("Malgun Gothic", 11, "bold"))
        info_label.pack(anchor="w")

        def update_info(remaining):
            dlg.title(f"비슷한 기존 항목 {remaining}개 - {item.name}")
            info_label.config(
                text=f"본 폴더 기존 {item_kind_label(item)} 중 기준 "
                     f"(해시 {state['settings']['hash_size']}, "
                     f"거리 {threshold:.1%} 이내)으로 비슷한 "
                     f"항목이 {remaining}개 있어요.\n"
                     "아래 프리뷰를 보고 반영할지, 후보나 기존 항목을 "
                     "삭제할지 정하세요.")

        update_info(len(results))
        tk.Label(right, bg="#22242c", fg="#8b8fa3", anchor="w",
                 justify="left", font=("Malgun Gothic", 10),
                 text="유사도 = 100% - 해시 거리. Enter/S 반영 · "
                      "Esc 반영 안 함 · Delete 후보 삭제\n"
                      "기존 항목 삭제는 각 프리뷰 아래 버튼. "
                      "삭제는 bak/tools/review_deleted/ 보관, Z 복원\n"
                      "스크롤: PgDn/PgUp 페이지 · 방향키 ↑↓←→").pack(
                          anchor="w", pady=(4, 10))
        buttons = tk.Frame(right, bg="#22242c")
        buttons.pack(anchor="w")

        def choose(choice):
            result["choice"] = choice
            dlg.destroy()

        def delete_candidate():
            if messagebox.askokcancel(
                    "후보 삭제 확인",
                    f"반영 후보 {item.name} ({item_kind_label(item)}) "
                    "삭제할까요?\n\n"
                    "파일은 Lilly-Clothes bak/tools/review_deleted/ 로 "
                    "이동 보관되며 Z로 복원할 수 있습니다.",
                    parent=dlg):
                choose("delete")

        tk.Button(buttons, text="그래도 반영 (Enter)",
                  font=("Malgun Gothic", 11, "bold"),
                  command=lambda: choose(True)).pack(side="left")
        tk.Button(buttons, text="반영 안 함 (Esc)",
                  font=("Malgun Gothic", 11),
                  command=lambda: choose(False)).pack(side="left", padx=8)
        tk.Button(buttons, text="후보 삭제 (Delete)",
                  font=("Malgun Gothic", 11), fg="#ff6b6b",
                  command=delete_candidate).pack(side="left")
        # 비슷한 항목 프리뷰 전부 (스크롤 그리드, 유사도 높은 순)
        frame = tk.Frame(dlg, bg="#22242c")
        frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        grid_canvas = tk.Canvas(frame, bg="#22242c", highlightthickness=0,
                                width=dlg_w - 40, height=640)
        scrollbar = tk.Scrollbar(frame, orient="vertical",
                                 command=grid_canvas.yview)
        hscrollbar = tk.Scrollbar(frame, orient="horizontal",
                                  command=grid_canvas.xview)
        grid_canvas.configure(yscrollcommand=scrollbar.set,
                              xscrollcommand=hscrollbar.set)
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        grid_canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        hscrollbar.grid(row=1, column=0, sticky="ew")
        grid = tk.Frame(grid_canvas, bg="#22242c")
        grid_canvas.create_window((0, 0), window=grid, anchor="nw")
        grid.bind("<Configure>", lambda e: grid_canvas.configure(
            scrollregion=grid_canvas.bbox("all")))
        grid_canvas.bind_all(
            "<MouseWheel>",
            lambda e: grid_canvas.yview_scroll(-e.delta // 120, "units")
            if state["similar_dialog"] else None)
        cells = []      # [(other, cell_frame), ...] 삭제 시 다시 배치

        # 가로로 넓어진 창에 맞춰 열 수 계산 (셀 약 364px)
        grid_cols = max(2, (dlg_w - 60) // 364)

        def regrid_cells():
            for i, (_other, cell) in enumerate(cells):
                cell.grid(row=i // grid_cols, column=i % grid_cols,
                          padx=4, pady=4, sticky="n")
            update_info(len(cells))

        def delete_existing(other, cell):
            if not messagebox.askokcancel(
                    "기존 항목 삭제 확인",
                    f"본 폴더 기존 항목 {other.name} "
                    f"({item_kind_label(other)}) 삭제할까요?\n\n"
                    "파일은 Lilly-Clothes bak/tools/review_deleted/ 로 "
                    "이동 보관되고 About 개수와 통과 기록도 빠집니다. "
                    "Z로 복원할 수 있습니다.",
                    parent=dlg):
                return
            core.delete_item(other)
            cells[:] = [(o, c) for o, c in cells if c is not cell]
            cell.destroy()
            regrid_cells()

        for dist, other in results:
            cell = tk.Frame(grid, bg="#2c2f3a")
            cells.append((other, cell))
            thumb = preview_thumb(other)
            photos.append(thumb)
            tk.Label(cell, image=thumb, bg="#2c2f3a").pack()
            tk.Label(cell, bg="#2c2f3a", fg="#ffffff", wraplength=352,
                     font=("Malgun Gothic", 9),
                     text=f"{other.name}\n유사도 {1 - dist:.1%} "
                          f"(거리 {dist:.1%})").pack(pady=(2, 4))
            tk.Button(
                cell, text="이 기존 항목 삭제",
                font=("Malgun Gothic", 10), fg="#ff6b6b",
                command=lambda o=other, c=cell:
                    delete_existing(o, c)).pack(pady=(0, 6))
        regrid_cells()
        dlg.bind("<Return>", lambda e: choose(True))
        dlg.bind("<Key-s>", lambda e: choose(True))
        dlg.bind("<Key-S>", lambda e: choose(True))
        dlg.bind("<Delete>", lambda e: delete_candidate())
        dlg.bind("<Key-D>", lambda e: delete_candidate())
        dlg.bind("<Escape>", lambda e: choose(False))
        # 스크롤 키: PgDn/PgUp 페이지, 방향키 단위 이동
        dlg.bind("<Next>", lambda e: grid_canvas.yview_scroll(1, "pages"))
        dlg.bind("<Prior>", lambda e: grid_canvas.yview_scroll(-1, "pages"))
        dlg.bind("<Down>", lambda e: grid_canvas.yview_scroll(3, "units"))
        dlg.bind("<Up>", lambda e: grid_canvas.yview_scroll(-3, "units"))
        dlg.bind("<Right>", lambda e: grid_canvas.xview_scroll(3, "units"))
        dlg.bind("<Left>", lambda e: grid_canvas.xview_scroll(-3, "units"))
        dlg.bind("<Home>", lambda e: grid_canvas.yview_moveto(0))
        dlg.bind("<End>", lambda e: grid_canvas.yview_moveto(1))
        dlg.protocol("WM_DELETE_WINDOW", lambda: choose(False))
        dlg.grab_set()
        dlg.focus_force()
        win.wait_window(dlg)
        state["similar_dialog"] = False
        grid_canvas.unbind_all("<MouseWheel>")
        return result["choice"]

    def on_key(event):
        if state.get("debug_keys_left", 0) > 0:
            state["debug_keys_left"] -= 1
            try:
                focused = win.focus_get()
            except Exception:
                focused = None
            key_debug(
                f"key keysym={event.keysym!r} char={getattr(event, 'char', '')!r} "
                f"keycode={getattr(event, 'keycode', None)} "
                f"widget={getattr(event, 'widget', '')} focus={focused} "
                f"flags similar={state['similar_dialog']} "
                f"settings={state['settings_dialog']} "
                f"instruction={state.get('instruction_dialog')}")
        if (state["similar_dialog"] or state["settings_dialog"]
                or state.get("instruction_dialog")):
            if event.keysym.lower() == "escape":
                # 창이 닫혔는데 플래그만 남아 키가 전부 막힌 경우 복구
                state["similar_dialog"] = False
                state["settings_dialog"] = False
                state["instruction_dialog"] = False
                win.focus_force()
                refresh("입력 잠금 해제 (ESC)")
            return    # 모달 창이 떠 있는 동안 본 창 키는 무시
        # 이름 입력칸/후보 목록에 포커스가 있으면 단축키로 가로채지 않는다
        # (입력 중 s/w/q 같은 글자가 판정/편집 키로 먹으면 안 된다)
        if str(getattr(event, "widget", "")) in (
                str(search_entry), str(search_list)):
            return
        key = normalize_shortcut_key(
            event.keysym, getattr(event, "char", ""),
            getattr(event, "keycode", None))
        if key == "f" and (event.state & 0x0004):   # Ctrl+F 이름 검색
            focus_search()
            return "break"
        _kc0 = getattr(event, "keycode", None)
        if getattr(event, "char", "") in ("+", "=") or key in (
                "plus", "equal", "kp_add") or _kc0 in (187, 107):
            key = "plus"
        elif getattr(event, "char", "") in ("-", "_") or key in (
                "minus", "underscore", "kp_subtract") or _kc0 in (189, 109):
            key = "minus"
        # 숫자 키 정규화: 키패드(KP_1 등)·한글 입력기·Shift 상태에서도
        # 0/1/2/3이 먹게 char와 Windows 가상키 코드로도 판정한다.
        _char = getattr(event, "char", "")
        _kc = getattr(event, "keycode", None)
        if _char in ("0", "1", "2", "3", "4"):
            key = _char
        elif key in ("kp_0", "kp_1", "kp_2", "kp_3", "kp_4"):
            key = key[-1]
        elif _kc in (48, 49, 50, 51, 52):        # 상단 숫자열 0~4
            key = str(_kc - 48)
        elif _kc in (96, 97, 98, 99, 100):        # 키패드 0~4
            key = str(_kc - 96)
        shift = bool(event.state & 0x0001)
        item = current()
        if key in ("e", "tab"):
            # 샘플 헤어 표시/숨김 (헤어 항목이면 후보 헤어 자체).
            # 포커스 이동으로 새지 않게 break로 막는다.
            state["show_hair"] = not state["show_hair"]
            refresh("샘플 헤어 표시" if state["show_hair"]
                    else "샘플 헤어 숨김")
            return "break"
        if (key in ("grave", "quoteleft", "asciitilde", "won")
                or getattr(event, "char", "") in ("`", "~", "\u20a9")
                or getattr(event, "keycode", None) == 192):
            state["all_dirs"] = not state.get("all_dirs")
            if state["mode"] == "judge":
                state["mode"] = "move"
            refresh("3방향 동시 편집 켜짐" if state["all_dirs"]
                    else f"선택 방향만 편집 ({DIR_LABEL[state['dir']]})")
            return "break"
        if state.get("coord") and key in ("w", "s", "n", "r", "escape", "delete", "prior", "next", "z"):
            item = current()
            if key == "escape":
                state["coord"] = None
                reset_transforms()
                refresh("좌표 보정 종료")
            elif key == "delete":
                if messagebox.askokcancel(
                        "삭제 확인",
                        f"{item.name} ({item_kind_label(item)}) "
                        "삭제할까요?\n\n파일은 Lilly-Clothes bak/tools/review_deleted/ 로 "
                        "이동 보관됩니다.", parent=win):
                    try:
                        core.delete_item(item)
                    except Exception as exc:
                        refresh(f"삭제 실패: {exc}")
                        return
                    mark_coord_done(item.name)
                    coord_next(f"삭제: {item.name}")
                else:
                    refresh("삭제 취소")
            elif key == "n":
                mark_coord_done(item.name)
                coord_next(f"건너뜀: {item.name}")
            elif key == "r":
                try:
                    # 본 폴더 항목은 bak로 되돌리며 통과 기록/예외까지 정리
                    core.mark_remake_anywhere(item)
                except Exception as exc:
                    refresh(f"다시 만들기 실패: {exc}")
                    return
                mark_coord_done(item.name)
                state["coord"]["cands"][state["coord"]["index"]] = (
                    item, {"factor": 1.0,
                           "moves": {d: (0, 0) for d in DIRS},
                           "width": cand_width(item), "desc": "처리 완료"})
                coord_next(f"다시 만들기 큐: {item.name}")
            elif key in ("w", "s"):
                changed = apply_edits(core, composer, item,
                                      state["transforms"])
                save_def_editor_quiet(item)
                if item.kind == "hair":
                    for d in DIRS:
                        path = item.tex_path(d)
                        img = Image.open(path).convert("RGBA")
                        if img.height != img.width:
                            out = Image.new(
                                "RGBA", (img.width, img.width),
                                (0, 0, 0, 0))
                            out.alpha_composite(img, (0, 0))
                            out.save(path, optimize=True)
                    composer.write_preview(item)
                mark_coord_done(item.name)
                if key == "s":
                    state["coord"]["cands"][state["coord"]["index"]] = (
                        item, {"factor": 1.0,
                               "moves": {d: (0, 0) for d in DIRS},
                               "width": cand_width(item),
                               "desc": "처리 완료"})
                if key == "w":
                    # W는 적용만, 같은 항목에 머문다 (편집값 초기화)
                    # 적용 후 보정값 초기화 (다시 축소 방지)
                    state["coord"]["cands"][state["coord"]["index"]] = (
                        item, {"factor": 1.0,
                               "moves": {d: (0, 0) for d in DIRS},
                               "width": cand_width(item),
                               "desc": "보정 완료"})
                    reset_transforms()
                    load_coord()
                    refresh(f"좌표 보정 적용: {item.name} (머무름)")
                elif item.root.name.endswith(" bak"):
                    try:
                        core.mark_pass(item)
                    except FileExistsError as e:
                        coord_next(str(e))
                        return
                    coord_next(f"좌표 보정 적용+통과: {item.name}")
                else:
                    coord_next(f"좌표 보정 적용: {item.name}")
            return
        if key == "o":
            open_settings()
            return
        if key == "0":
            # 원래 크기·위치로 초기화
            reset_transforms()
            refresh("원래 크기·위치로 초기화")
            return
        if key == "q":
            item = current()
            if item is None:
                return
            def next_after_q(msg=""):
                if state.get("coord"):
                    mark_coord_done(item.name)
                    coord_next(msg)
                else:
                    advance(msg)

            # 지시 입력창이 뜨면 한글 모드로, 닫히면 영문으로 되돌린다.
            # 짧게 입력하고 빨리 닫으면 늦은 타이머가 닫힌 뒤에 발동해
            # IME를 다시 한글로 바꿔 단축키가 안 먹으므로, 창이 아직
            # 떠 있을 때만 전환한다.
            for _delay in (150, 400, 900):
                win.after(_delay, lambda: state.get("instruction_dialog")
                          and switch_to_korean_input(win))
            state["instruction_dialog"] = True
            key_debug(f"Q open focus={win.focus_get()} ime={ime_status(win)}")
            try:
                text = simpledialog.askstring(
                f"지시 - {item.name}",
                "지시를 입력하세요. 처리 후 다음 항목으로 넘어갑니다.\n"
                "예: 정면 가로 10% 줄여 / 측면 오른쪽 3px / "
                "전후면 좌우 절반\n"
                "예: 팔까지 그려 / 좌우 두께 좁게 다시그려 "
                "(기록 후 다음)",
                    parent=win)
            finally:
                state["instruction_dialog"] = False
            state["debug_keys_left"] = 30
            key_debug(f"Q close focus={win.focus_get()} ime={ime_status(win)}")
            def _restore_after_q():
                if state.get("instruction_dialog"):
                    return
                # 이름 입력칸에 포커스가 남아 있어도 단축키가 죽으므로
                # 지시 직후에는 무조건 본 창으로 되돌린다
                status = restore_main_focus(win)
                key_debug(f"restore focus={win.focus_get()} ime={status}")
            _restore_after_q()
            for _delay in (60, 180, 500):
                win.after(_delay, _restore_after_q)
            if not text or not text.strip():
                refresh("지시 취소")
                return
            parsed = parse_instruction(
                text, selected_dir=state["dir"],
                editing=state["mode"] != "judge")
            if parsed is None:
                try:
                    # 본 폴더 항목이면 bak로 되돌리고 지시 대기에 넣는다
                    core.mark_instruction_anywhere(item, text)
                except FileExistsError as e:
                    refresh(f"지시 기록 실패: {e}")
                    return
                next_after_q(f"{item.name} 지시 기록: {text.strip()} "
                        f"(tools/instruction_queue.txt, 총 "
                        f"{len(core.state['instructions'])}개)")
                return
            action, transforms, summary = parsed
            if action == "edit":
                # 편집 중이던 변환값 위에 지시를 얹어 한 번에 반영한다
                for d in DIRS:
                    cur, add = state["transforms"][d], transforms[d]
                    cur.dx += add.dx
                    cur.dy += add.dy
                    cur.sx *= add.sx
                    cur.sy *= add.sy
                    cur.angle += add.angle
                changed, backup_dir = apply_edits_with_backup(
                    core, composer, item, state["transforms"])
                core.record_instruction_edit(
                    item, text, changed, backup_dir)
                next_after_q(f"{item.name} 지시 처리: {summary} "
                        f"(반영: {', '.join(DIR_LABEL[d] for d in changed)})")
            elif action == "pass" and is_main_item(item):
                # 이미 본 폴더에 있는 항목: 반영만 하고 큐로 돌아간다
                changed = apply_edits(core, composer, item,
                                      state["transforms"])
                next_after_q(f"{item.name} 지시 처리: 본 폴더 그대로 반영"
                        f"({', '.join(DIR_LABEL[d] for d in changed) if changed else '변경 없음'})")
            elif action == "pass":
                choice = confirm_similar(item, state["transforms"])
                if choice == "delete":
                    core.delete_item(item)
                    next_after_q(f"{item.name} 중복창에서 후보 삭제")
                    return
                if not choice:
                    refresh(f"{item.name} 비슷한 기존 항목 있어 반영 보류")
                    return
                changed = apply_edits(core, composer, item,
                                      state["transforms"])
                try:
                    core.mark_pass(item)
                except FileExistsError as e:
                    reset_transforms()
                    refresh(str(e))
                    return
                next_after_q(f"{item.name} 지시 처리: 통과 - 본 폴더로 이동")
            elif action == "delete":
                if messagebox.askokcancel(
                        "삭제 확인",
                        f"{item.name} ({item_kind_label(item)}) "
                        "삭제할까요?\n\n파일은 Lilly-Clothes bak/tools/review_deleted/ 로 "
                        "이동 보관되며 Z로 복원할 수 있습니다."):
                    core.delete_item(item)
                    next_after_q(f"{item.name} 지시 처리: 삭제")
                else:
                    refresh("삭제 취소")
            elif action == "remake":
                try:
                    core.mark_remake_anywhere(item)
                except FileExistsError as e:
                    refresh(f"다시 만들기 실패: {e}")
                    return
                next_after_q(f"{item.name} 지시 처리: 다시 만들기 대기 "
                        f"(총 {len(core.state['remake'])}개)")
            elif action == "fail":
                core.mark_fail(item)
                next_after_q(f"{item.name} 지시 처리: 실패")
            return
        if state.get("coord") and key in ("next", "prior", "z"):
            if key == "next":
                coord_next("다음 보정 대상")
            elif state["coord"]["index"] > 0:
                state["coord"]["index"] -= 1
                load_coord()
            else:
                refresh("첫 보정 대상")
            return
        if not state.get("coord") and key in ("next", "prior"):
            if state.get("direct") is not None:
                refresh("다시 편집 중: ESC로 큐에 돌아간 뒤 이동")
                return
            if key == "next" and state["index"] < len(queue) - 1:
                state["index"] += 1
                reset_transforms()
                refresh()
            elif key == "prior" and state["index"] > 0:
                state["index"] -= 1
                reset_transforms()
                refresh()
            return
        if key == "z":
            name = core.undo_last()
            if name is None:
                refresh("복원할 판정 없음")
                return
            state["direct"] = None
            queue[:] = core.queue()
            invalidate_search_cache()
            names = [it.name for it in queue]
            state["index"] = names.index(name) if name in names else 0
            reset_transforms()
            refresh(f"{name} 판정 복원")
            return
        if item is None:
            return
        if key == "r":
            try:
                # 본 폴더 항목이면 bak로 되돌리고 다시 만들기 대기로
                core.mark_remake_anywhere(item)
            except FileExistsError as e:
                refresh(f"다시 만들기 실패: {e}")
                return
            advance(f"{item.name} 다시 만들기 대기 "
                    f"(tools/remake_queue.txt, 총 "
                    f"{len(core.state['remake'])}개)")
            return
        if key in ("1", "2", "3", "4"):
            state["dir"] = ALL_DIRS[int(key) - 1]
            state["all_dirs"] = False   # 방향 선택하면 동시 편집 자동 해제
            refresh()
            return
        if key in ("plus", "minus"):
            if state["mode"] == "judge":
                state["mode"] = "move"
            big = shift and getattr(event, "keycode", None) != 187
            delta = 0.05 if big else 0.02
            if key == "minus":
                delta = -delta
            for tt in edit_targets():
                tt.sx = max(0.1, min(3.0, tt.sx + delta))
                tt.sy = max(0.1, min(3.0, tt.sy + delta))
            t = state["transforms"][state["dir"]]
            refresh(f"{edit_scope_label()} 크기 {t.sx:.0%} x {t.sy:.0%}")
            return
        if state["mode"] == "judge":
            if key == "s" and is_main_item(item):
                # 이미 본 폴더에 있는 항목: 이동/개수 변경 없이 큐 복귀
                advance(f"{item.name} 본 폴더 그대로 · 큐 복귀")
            elif key == "s":
                choice = confirm_similar(item)
                if choice == "delete":
                    core.delete_item(item)
                    advance(f"{item.name} 중복창에서 후보 삭제")
                    return
                if not choice:
                    refresh(f"{item.name} 비슷한 기존 항목 있어 반영 보류")
                    return
                save_def_editor_quiet(item)
                try:
                    core.mark_pass(item)
                except FileExistsError as e:
                    refresh(str(e))
                    return
                advance(f"{item.name} 통과 - 본 폴더로 이동")
            elif key == "delete":
                targets = core.delete_targets(item)
                listing = "\n".join(str(p.relative_to(item.root))
                                    for p in targets)
                if messagebox.askokcancel(
                        "삭제 확인",
                        f"{item.name} ({item_kind_label(item)}) 삭제할까요?\n\n"
                        f"{listing}\n\n"
                        "파일은 Lilly-Clothes bak/tools/review_deleted/ 로 이동 보관되며 "
                        "Z로 복원할 수 있습니다."):
                    core.delete_item(item)
                    advance(f"{item.name} 삭제")
                else:
                    refresh("삭제 취소")
            elif key == "f":
                core.mark_fail(item)
                state["mode"] = "move"
                refresh("실패 - 편집 모드")
            elif key in ("n", "p") and state.get("direct") is not None:
                refresh("다시 편집 중: ESC로 큐에 돌아간 뒤 이동")
            elif key in ("n", "next") and state["index"] < len(queue) - 1:  # PgDn=next
                state["index"] += 1
                reset_transforms()
                refresh()
            elif key in ("p", "prior") and state["index"] > 0:  # PgUp=prior
                state["index"] -= 1
                reset_transforms()
                refresh()
            return
        # ---- 편집 모드
        t = state["transforms"][state["dir"]]
        if key == "delete":
            if messagebox.askokcancel(
                    "삭제 확인",
                    f"{item.name} ({item_kind_label(item)}) 삭제할까요?\n\n"
                    "파일은 Lilly-Clothes bak/tools/review_deleted/ 로 이동 보관되며 "
                    "Z로 복원할 수 있습니다."):
                core.delete_item(item)
                advance(f"{item.name} 삭제")
            else:
                refresh("삭제 취소")
            return
        if key in ("plus", "minus"):
            big = shift and getattr(event, "keycode", None) != 187
            delta = 0.05 if big else 0.02
            if key == "minus":
                delta = -delta
            for tt in edit_targets():
                tt.sx = max(0.1, min(3.0, tt.sx + delta))
                tt.sy = max(0.1, min(3.0, tt.sy + delta))
            refresh(f"{edit_scope_label()} 크기 {t.sx:.0%} x {t.sy:.0%}")
            return
        if key == "s" and is_main_item(item):
            # 이름 입력으로 연 본 폴더 항목: 그 자리에 반영하고 큐 복귀.
            # 통과 이동/유사 비교/About 개수 변경은 하지 않는다.
            changed = apply_edits(core, composer, item,
                                  state["transforms"])
            save_def_editor_quiet(item)
            advance(f"{item.name} 편집 반영"
                    f"({', '.join(DIR_LABEL[d] for d in changed) if changed else '변경 없음'})"
                    " · 본 폴더 그대로 · 큐 복귀")
        elif key == "s":
            # 편집 반영(W) 후 바로 통과(S): bak -> 본 폴더 이동, 다음 항목
            # 유사 비교는 편집값을 적용한 모습으로, 파일 반영 전에 한다.
            # 보류하면 편집값과 모드를 그대로 유지한다.
            choice = confirm_similar(item, state["transforms"])
            if choice == "delete":
                core.delete_item(item)
                advance(f"{item.name} 중복창에서 후보 삭제")
                return
            if not choice:
                refresh(f"{item.name} 비슷한 기존 항목 있어 반영 보류 "
                        "(편집값 유지)")
                return
            changed = apply_edits(core, composer, item,
                                  state["transforms"])
            save_def_editor_quiet(item)
            try:
                core.mark_pass(item)
            except FileExistsError as e:
                # 편집은 이미 텍스처에 반영됐으니 변환값은 비운다
                # (남겨두면 W에서 이중 적용됨). 통과만 실패로 남긴다.
                reset_transforms()
                refresh(f"{e} · 편집 반영: "
                        + (", ".join(DIR_LABEL[d] for d in changed)
                           if changed else "변경 없음"))
                return
            advance(f"{item.name} 편집 반영"
                    f"({', '.join(DIR_LABEL[d] for d in changed) if changed else '변경 없음'})"
                    " + 통과 - 본 폴더로 이동")
        elif key == "f":
            core.mark_fail(item)
            refresh("실패 표시")
        elif key == "h":
            # 반전 토글 (선택 방향만). H 좌우, Shift+H 상하.
            if shift:
                value = not t.flip_y
                for tt in edit_targets():
                    tt.flip_y = value
                refresh(f"{edit_scope_label()} 상하 반전 "
                        + ("켜짐" if value else "꺼짐"))
            else:
                value = not t.flip
                for tt in edit_targets():
                    tt.flip = value
                refresh(f"{edit_scope_label()} 좌우 반전 "
                        + ("켜짐" if value else "꺼짐"))
        elif key == "g":
            value = not t.shear_comp
            Transform.shear_comp_default = value
            for tt in edit_targets():
                tt.shear_comp = value
            refresh(f"{edit_scope_label()} 비틀기 회전보정 "
                    + ("켜짐" if value else "꺼짐"))
        elif key in ("v", "b"):
            step = 0.10 if shift else 0.02
            for tt in edit_targets():
                tt.shear = max(-1.0, min(1.0, tt.shear + (step if key == "b" else -step)))
            refresh(f"{edit_scope_label()} 비틀기 {t.shear:+.2f}")
        elif key == "t":
            # 상하 두께: T 줄이기 / Shift+T 늘리기 (중심선 굴곡 유지)
            delta = 0.05 if shift else -0.05
            for tt in edit_targets():
                tt.thick = max(0.4, min(1.5, tt.thick + delta))
            refresh(f"{edit_scope_label()} 상하 두께 {t.thick:.0%} (굴곡 유지)")
        elif key in ("u", "y"):
            # 휘어짐: U 오목(가장자리 위·가운데 아래) / Y 볼록, Shift 10px
            step = 10.0 if shift else 2.0
            delta = step if key == "u" else -step
            for tt in edit_targets():
                tt.bend = max(-40.0, min(40.0, tt.bend + delta))
            refresh(f"{edit_scope_label()} 휘어짐 {t.bend:+g}px "
                    + ("(오목)" if t.bend > 0 else
                       "(볼록)" if t.bend < 0 else ""))
        elif key in ("a", "d"):
            # 기울기: 정/후/측면 모두 선택 방향에 적용.
            # A 반시계 / D 시계, Shift면 5도씩.
            # 판정 모드의 D(삭제)와 달리 편집 모드에서만 동작한다.
            step = 5.0 if shift else 1.0
            for tt in edit_targets():
                tt.angle = (tt.angle + (step if key == "d"
                                        else -step)) % 360.0
            refresh(f"{edit_scope_label()} 기울기 {t.angle:+g}° "
                    f"({'시계' if t.angle > 0 else '반시계' if t.angle < 0 else '없음'})")
        elif shift and key in ("left", "right", "up", "down"):
            if state["mode"] == "move":
                # 이동 모드 Shift+방향키: 사이즈 조절 (1%)
                for tt in edit_targets():
                    if key == "left":
                        tt.sx = max(0.1, tt.sx - 0.01)
                    elif key == "right":
                        tt.sx = min(3.0, tt.sx + 0.01)
                    elif key == "down":
                        tt.sy = max(0.1, tt.sy - 0.01)
                    else:
                        tt.sy = min(3.0, tt.sy + 0.01)
                refresh(f"{edit_scope_label()} 크기 가로 {t.sx:.0%} "
                        f"x 세로 {t.sy:.0%}")
            else:
                # 사이즈 모드 Shift+방향키: 상하좌우 이동 조정 (1px)
                for tt in edit_targets():
                    if key == "left":
                        tt.dx -= 1
                    elif key == "right":
                        tt.dx += 1
                    elif key == "up":
                        tt.dy -= 1
                    else:
                        tt.dy += 1
                refresh()
        elif key == "escape":
            if state["mode"] == "size":
                state["mode"] = "move"
                refresh("이동 모드")
            elif state.get("direct") is not None:
                # 다시 편집 종료: 반영 안 한 편집값이 있으면 먼저 묻는다
                if confirm_discard_transforms("판정 큐로"):
                    name = item.name
                    state["direct"] = None
                    reset_transforms()
                    refresh(f"{name} 다시 편집 종료 · 큐 복귀")
                else:
                    refresh("다시 편집 계속 (W 반영 · S 반영+큐 복귀)")
            else:
                state["mode"] = "move"
                refresh()
        elif key == "x":
            # X는 사이즈 조정 모드 토글: 이동 <-> 사이즈 조정
            state["mode"] = "move" if state["mode"] == "size" else "size"
            refresh("사이즈 조정 모드: ←→ 가로 · ↑↓ 세로"
                    if state["mode"] == "size" else "이동 모드")
        elif key == "w":
            changed = apply_edits(core, composer, item, state["transforms"])
            save_def_editor_quiet(item)
            reset_transforms()
            refresh("반영: " + (", ".join(DIR_LABEL[d] for d in changed)
                                if changed else "변경 없음"))
        elif state["mode"] == "move":
            if key not in ("left", "right", "up", "down"):
                return
            for tt in edit_targets():
                if key == "left":
                    tt.dx -= 1
                elif key == "right":
                    tt.dx += 1
                elif key == "up":
                    tt.dy -= 1
                else:
                    tt.dy += 1
            refresh()
        elif state["mode"] == "size":
            # 가로 방향키 = 가로 크기, 세로 방향키 = 세로 크기
            if key not in ("left", "right", "down", "up"):
                return
            for tt in edit_targets():
                if key == "left":
                    tt.sx = max(0.1, tt.sx - 0.01)
                elif key == "right":
                    tt.sx = min(3.0, tt.sx + 0.01)
                elif key == "down":
                    tt.sy = max(0.1, tt.sy - 0.01)
                else:
                    tt.sy = min(3.0, tt.sy + 0.01)
            refresh(f"{edit_scope_label()} 크기 가로 {t.sx:.0%} x 세로 {t.sy:.0%}")

    def rainbow_tick():
        try:
            item = current()
            if item is not None and any(
                    item.mask_path(d).exists()
                    for d in ("south", "north", "east")):
                refresh()
        finally:
            win.after(150, rainbow_tick)

    def poll_external_state():
        # 외부에서 큐를 비웠으면 판정 큐를 다시 만든다 (현재 항목 유지)
        # 원본 매핑(original_sources.tsv)이 바뀌었으면 다시 읽는다
        # (제작 중 새 항목 매핑이 추가돼도 재시작 없이 원본이 보이게)
        try:
            if reload_original_sources_if_changed():
                refresh_original(current())
            if core.reload_state_if_changed():
                queue[:] = core.queue()
                invalidate_search_cache()
                if state.get("direct") is not None:
                    # 다시 편집 중인 항목은 그대로 두고 큐만 갱신한다
                    state["index"] = min(state["index"],
                                         max(len(queue) - 1, 0))
                    win.after(1000, poll_external_state)
                    return
                cur = current()
                cur_name = cur.name if cur else None
                if cur_name:
                    names = [it.name for it in queue]
                    state["index"] = (names.index(cur_name)
                                      if cur_name in names else
                                      min(state["index"],
                                          max(len(queue) - 1, 0)))
                else:
                    state["index"] = 0
                refresh("외부 큐 변경 반영")
        except Exception:
            pass
        win.after(1000, poll_external_state)

    win.after(150, rainbow_tick)
    win.bind_all("<Key>", on_key)  # 버튼 포커스에도 키 먹게

    def _report_callback_exception(exc_type, exc, tb):
        # 콜백 예외로 모달 플래그가 남아 키가 전부 막히는 것을 방지
        import traceback
        try:
            log = root / "tools" / "review_tool_error.log"
            with open(log, "a", encoding="utf-8") as f:
                f.write("".join(traceback.format_exception(
                    exc_type, exc, tb)) + "\n")
        except Exception:
            pass
        state["similar_dialog"] = False
        state["settings_dialog"] = False
        state["instruction_dialog"] = False
        try:
            status.config(text=f"오류 발생: {exc} "
                               "(tools/review_tool_error.log 기록, "
                               "키는 계속 동작)")
            win.focus_force()
        except Exception:
            pass

    win.report_callback_exception = _report_callback_exception
    # 캔버스/상태줄 클릭 시 본 창으로 포커스 복귀
    canvas.bind("<Button-1>", lambda e: win.focus_force())
    status.bind("<Button-1>", lambda e: win.focus_force())
    header.bind("<Button-1>", copy_item_name, add="+")

    def on_window_focus_in(event):
        # 편집창이 다시 활성화되면 영문키로 전환 (단축키가 한글 모드에
        # 막히지 않게). 자식 위젯 포커스 이동에는 반응하지 않는다.
        if str(event.widget) == str(win):
            win.after(50, lambda: switch_to_english_input(win))

    win.bind("<FocusIn>", on_window_focus_in)
    win.after(1000, poll_external_state)
    win.focus_force()
    win.after(100, win.focus_force)
    refresh(f"bak 판정 대기 {len(queue)}개 · 해시 "
            f"{state['settings']['hash_size']} · 검사 거리 "
            f"{state['settings']['similarity_threshold']:.1%} 이내")
    win.mainloop()


def main():
    parser = argparse.ArgumentParser(description="Lilly-Clothes 판정/편집 도구")
    parser.add_argument("--root", default=None,
                        help="모드 루트 (기본: 이 스크립트의 상위 폴더)")
    parser.add_argument("--migrate", action="store_true",
                        help="본 폴더 미판정 항목을 bak로 일괄 이동 "
                             "(미리보기 후 YES)")
    parser.add_argument("--yes", action="store_true",
                        help="--migrate 확인 생략 (테스트용)")
    parser.add_argument("--list-remake", action="store_true",
                        help="다시 만들기 대기 목록 출력")
    parser.add_argument("--clear-remake", nargs="+", metavar="이름",
                        help="다시 만든 항목을 판정 큐로 되돌림")
    parser.add_argument("--list-instructions", action="store_true",
                        help="Q 지시 대기 목록 출력")
    parser.add_argument("--clear-instruction", nargs="+", metavar="이름",
                        help="지시 처리한 항목을 판정 큐로 되돌림")
    parser.add_argument("--similar-threshold", type=float,
                        default=None, metavar="비율",
                        help="유사 판정 기준 해시 거리 비율 (0~1). "
                             "안 주면 저장된 설정"
                             f"(tools/{SETTINGS_FILENAME}, 없으면 "
                             f"{SIMILARITY_THRESHOLD}) 사용")
    parser.add_argument("--hash-size", type=int, default=None,
                        choices=HASH_SIZE_CHOICES, metavar="크기",
                        help="유사도 해시 크기 (방향마다 각 크기x크기 비트). "
                             "안 주면 저장된 설정"
                             f"(없으면 {DEFAULT_HASH_SIZE}) 사용")
    parser.add_argument("--creation-start", metavar="이름",
                        help="제작 시작 시각 기록 "
                             f"(tools/{CREATION_TIMES_FILENAME})")
    parser.add_argument("--creation-finish", metavar="이름",
                        help="제작 종료: 시작부터 걸린 시간 기록")
    parser.add_argument("--record-creation-time", nargs=2,
                        metavar=("이름", "초"),
                        help="제작 시간을 초 단위로 직접 기록")
    parser.add_argument("--list-creation-times", action="store_true",
                        help="기록된 제작 시간 목록 출력")
    parser.add_argument("--fix-coords", action="store_true",
                        help="기존 옷/헤어 좌표 보정 미리보기 "
                             "(tools/coordinate_fix_report.txt)")
    parser.add_argument("--fix-coords-apply", action="store_true",
                        help="좌표 보정 적용 (백업 후, 프리뷰 재생성)")
    parser.add_argument("--audit-all", action="store_true",
                        help="본 폴더+bak 전체 검사 + 프리뷰 재생성 "
                             "(tools/audit_report.txt)")
    parser.add_argument("--audit-item", metavar="이름",
                        help="단일 항목 검사 (audit_all과 같은 기준). "
                             "--texdir를 주면 그 폴더 텍스처를 검사")
    parser.add_argument("--texdir", default=None,
                        help="--audit-item용 텍스처 폴더")
    parser.add_argument("--kind", default=None,
                        choices=("clothing", "headwear", "hair"),
                        help="--audit-item용 종류 (기본: 파일명으로 추정)")
    parser.add_argument("--accessory", action="store_true",
                        help="--audit-item용: 옷 장식품으로 검사")
    parser.add_argument("--body-reference", default=None,
                        help="east 몸통 기준 폴더 (Naked_Thin_east.png)")
    parser.add_argument("--check-similar", metavar="이름",
                        help="그 항목과 비슷한 본 폴더 기존 항목 목록 출력 "
                             "(해시 캐시도 갱신)")
    parser.add_argument("--find-item", metavar="이름",
                        help="이름으로 항목 찾기 (본 폴더+bak 전체, "
                             "부분 일치 포함). GUI 이름 입력과 같은 검색")
    args = parser.parse_args()
    root = Path(args.root).resolve() if args.root else \
        Path(__file__).resolve().parent.parent
    if not (root / "Textures").is_dir() and not (args.audit_item and args.texdir):
        print(f"모드 루트를 찾을 수 없습니다: {root}")
        return 1
    if args.creation_start:
        print(f"제작 시작 기록: {args.creation_start} "
              f"{start_creation(root, args.creation_start)}")
        return 0
    if args.creation_finish:
        try:
            seconds = finish_creation(root, args.creation_finish)
        except ValueError as exc:
            print(exc)
            return 1
        print(f"제작 시간 기록: {args.creation_finish} "
              f"{format_duration(seconds)} ({seconds:.1f}초)")
        return 0
    if args.record_creation_time:
        name, seconds_text = args.record_creation_time
        try:
            seconds = record_creation_time(root, name, float(seconds_text))
        except ValueError:
            print("--record-creation-time 초는 0 이상의 숫자여야 합니다")
            return 1
        print(f"제작 시간 기록: {name} {format_duration(seconds)} "
              f"({seconds:.1f}초)")
        return 0
    if args.list_creation_times:
        items = load_creation_times(root)["items"]
        for name in sorted(items):
            entry = items[name] if isinstance(items[name], dict) else {}
            print(f"{name}\t{format_duration(entry.get('seconds'))}"
                  f"\t{entry.get('recorded_at', '')}")
        print(f"제작 시간 기록 {len(items)}개")
        return 0
    if args.fix_coords or args.fix_coords_apply:
        fix_coords(root, apply=args.fix_coords_apply)
        return 0
    if args.audit_all:
        audit_all(root, write_previews=True)
        return 0
    if args.audit_item:
        return audit_one(root, args.audit_item, args.texdir, args.kind,
                         args.accessory, args.body_reference)
    if args.migrate:
        ReviewCore(root).migrate_unpassed(assume_yes=args.yes)
        return 0
    if args.list_remake or args.clear_remake:
        core = ReviewCore(root)
        if args.clear_remake:
            cleared = core.clear_remake(args.clear_remake)
            print("판정 큐로 되돌림: " + (", ".join(cleared)
                                          if cleared else "없음"))
        for entry in core.state["remake"]:
            print(f"{entry['kind']}\t{entry['name']}")
        print(f"다시 만들기 대기 {len(core.state['remake'])}개")
        return 0
    if args.list_instructions or args.clear_instruction:
        core = ReviewCore(root)
        if args.clear_instruction:
            cleared = core.clear_instruction(args.clear_instruction)
            print("판정 큐로 되돌림: " + (", ".join(cleared)
                                          if cleared else "없음"))
        for entry in core.state["instructions"]:
            print(f"{entry['kind']}\t{entry['name']}\t{entry['text']}")
        print(f"지시 대기 {len(core.state['instructions'])}개")
        return 0
    if args.similar_threshold is not None \
            and not 0 <= args.similar_threshold <= 1:
        print("--similar-threshold는 0~1 사이여야 합니다")
        return 1
    if args.find_item:
        core = ReviewCore(root)
        ranked = core.find_items(args.find_item)
        for _rank, item, where in ranked:
            print(f"[{core.item_status_label(item, where)}]\t"
                  f"{item.kind}\t{item.name}\t{item.ko_label}\t"
                  f"{item.texdir}")
        print(f"{args.find_item} 검색 결과 {len(ranked)}개 "
              "(본 폴더+bak 전체)")
        return 0 if ranked else 1
    if args.check_similar:
        core = ReviewCore(root)
        item = next((it for it in core.items
                     if it.name == args.check_similar), None) or \
            next((it for it in discover_items(root)
                  if it.name == args.check_similar), None)
        if item is None:
            print(f"항목 없음: {args.check_similar}")
            return 1
        threshold = args.similar_threshold \
            if args.similar_threshold is not None \
            else core.settings["similarity_threshold"]
        hash_size = args.hash_size if args.hash_size is not None \
            else core.settings["hash_size"]
        results = core.similar_items(item, threshold,
                                     hash_size=hash_size)
        for dist, other in results:
            print(f"{other.kind}\t{other.name}\t유사도 {1 - dist:.1%}\t"
                  f"거리 {dist:.1%}")
        print(f"{item.name} ({item_kind_label(item)}) 해시 {hash_size} "
              f"기준 {threshold:.1%} 이내 비슷한 기존 항목 "
              f"{len(results)}개")
        return 0
    run_gui(root, args.similar_threshold, args.hash_size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
