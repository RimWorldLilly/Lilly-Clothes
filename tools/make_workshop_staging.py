#!/usr/bin/env python3
"""창작마당 업로드용 스테이징 폴더 생성.

작업 폴더(GitHub 원본)에서 배포 파일만 골라
!<모드폴더>_workshop 폴더로 하드링크로 연결한다. .git/tools/docs 등 제외.
사용: py -3 tools/make_workshop_staging.py [--dry-run]
기본은 미리보기, --apply 를 붙여야 실제 복사.
"""
import os
import pathlib
import shutil
import sys

INCLUDE_DIRS = ["About", "Defs", "Textures", "Languages", "Assemblies",
                "1.6", "1.7", "Common", "Sounds", "Patches"]
INCLUDE_FILES = ["LoadFolders.xml", "CHANGELOG.txt"]
EXCLUDE_NAMES = {".git", "tools", "docs", ".agents", "__pycache__"}
EXCLUDE_SUFFIXES = {".bat.txt", ".py", ".pyc", ".md"}


def main():
    apply = "--apply" in sys.argv
    root = pathlib.Path(__file__).resolve().parent.parent
    staging = root.parent / ("!" + root.name + "_workshop")  # 먼저 로딩되게
    copied, skipped = [], []
    for name in INCLUDE_DIRS:
        src = root / name
        if not src.is_dir():
            continue
        for path in src.rglob("*"):
            if path.is_dir():
                continue
            rel = path.relative_to(root)
            if any(part in EXCLUDE_NAMES for part in rel.parts):
                skipped.append(str(rel))
                continue
            if path.suffix.lower() in EXCLUDE_SUFFIXES and \
                    path.name != "Preview.png":
                skipped.append(str(rel))
                continue
            copied.append(rel)
    for name in INCLUDE_FILES:
        if (root / name).is_file():
            copied.append(pathlib.Path(name))
    print(f"원본: {root}")
    print(f"스테이징: {staging}")
    print(f"복사 대상 {len(copied)}개, 제외 {len(skipped)}개")
    if not apply:
        print("미리보기입니다. 실제 복사는 --apply")
        return
    locked = []
    if staging.exists():
        def onexc(func, path, exc):
            # Assets.zip처럼 게임이 잠근 파일은 지우지 않고 넘어간다.
            locked.append(path)
        shutil.rmtree(staging, onexc=onexc)
    done = 0
    for rel in copied:
        dest = staging / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists():
            # 잠겨서 못 지운 기존 파일이 남아 있으면 건너뛴다.
            locked.append(str(dest))
            continue
        try:
            os.link(root / rel, dest)  # 하드링크: 즉시, 수정 반영
        except OSError:
            try:
                shutil.copy2(root / rel, dest)  # 다른 드라이브 등 fallback
            except OSError:
                locked.append(str(dest))
                continue
        done += 1
    if locked:
        print(f"잠겨서 건너뜀 {len(locked)}개:")
        for p in locked:
            print(f"  {p}")
    print(f"완료: {staging} ({done}개 파일)")
    print("창작마당 업로드는 이 폴더에서 하세요.")


if __name__ == "__main__":
    main()
