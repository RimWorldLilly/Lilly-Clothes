#!/usr/bin/env python3
"""이미지 유사도 해시 UI.

- 폴더 안 이미지의 pHash(256비트)를 계산해, 해밍 거리 비율이 설정값
  (기본 10% 이내)인 이미지끼리 그룹으로 묶어 썸네일로 보여준다.
  거리 비율 = 다른 비트 수 / 256 * 100. 10% 이내 = 25비트 이하 차이.
- "파일명 변경" 버튼은 기존 rename_images_to_hash.py 동작 그대로다
  (해시명으로 변경, 같은 해시 중복은 1개만 남기고 삭제, 로그 없음).
- 체크한 이미지는 "선택 삭제"로 지울 수 있다 (확인 창 표시).
- 썸네일 더블클릭 = 기본 뷰어로 열기.

Requires Pillow:  pip install Pillow
같은 폴더의 rename_images_to_hash.py 를 불러 쓴다.
"""

from __future__ import annotations

import os
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    from PIL import Image, ImageOps, ImageTk
except ImportError:
    root = tk.Tk()
    root.withdraw()
    messagebox.showerror("Pillow 필요", "Pillow가 필요합니다.\n\npip install Pillow")
    sys.exit(1)

import rename_images_to_hash as core

DEFAULT_FOLDER = core.DEFAULT_FOLDER
THUMB = 160
COLUMNS = 5


def hamming(a: str, b: str) -> int:
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def group_similar(items: list[tuple[Path, str]], max_bits: int) -> list[list[tuple[Path, str]]]:
    """Union-find: 거리 max_bits 이하인 쌍을 한 그룹으로 묶는다."""
    parent = list(range(len(items)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if hamming(items[i][1], items[j][1]) <= max_bits:
                ri, rj = find(i), find(j)
                if ri != rj:
                    parent[rj] = ri

    groups: dict[int, list[tuple[Path, str]]] = {}
    for i, item in enumerate(items):
        groups.setdefault(find(i), []).append(item)
    result = [g for g in groups.values() if len(g) >= 2]
    result.sort(key=lambda g: (-len(g), g[0][0].name.lower()))
    return result


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("이미지 유사도 해시")
        self.geometry("980x760")
        self.minsize(720, 520)

        self.folder_var = tk.StringVar(value=str(DEFAULT_FOLDER))
        self.percent_var = tk.DoubleVar(value=10.0)
        self.status_var = tk.StringVar(value="폴더를 고르고 [유사 이미지 찾기]를 누르세요.")
        self.items: list[tuple[Path, str]] = []       # 스캔 결과 (경로, 해시)
        self.checked: dict[Path, tk.BooleanVar] = {}
        self.thumb_refs: list[ImageTk.PhotoImage] = []  # GC 방지
        self.busy = False

        self._build_controls()
        self._build_gallery()

    # ---------- 화면 ----------
    def _build_controls(self) -> None:
        top = ttk.Frame(self, padding=8)
        top.pack(fill="x")

        ttk.Label(top, text="폴더:").grid(row=0, column=0, sticky="w")
        ttk.Entry(top, textvariable=self.folder_var).grid(
            row=0, column=1, sticky="ew", padx=4)
        ttk.Button(top, text="폴더 선택", command=self.pick_folder).grid(row=0, column=2)
        top.columnconfigure(1, weight=1)

        ttk.Label(top, text="유사도 이내:").grid(row=1, column=0, sticky="w", pady=(6, 0))
        scale = ttk.Scale(top, from_=0, to=50, variable=self.percent_var,
                          command=lambda _v: self._sync_percent())
        scale.grid(row=1, column=1, sticky="ew", padx=4, pady=(6, 0))
        spin = ttk.Spinbox(top, from_=0, to=50, increment=1, width=6,
                           textvariable=self.percent_var,
                           command=self._sync_percent)
        spin.grid(row=1, column=2, pady=(6, 0))
        self.percent_label = ttk.Label(top, text="")
        self.percent_label.grid(row=1, column=3, padx=(6, 0), pady=(6, 0))
        self._sync_percent()

        buttons = ttk.Frame(self, padding=(8, 0, 8, 4))
        buttons.pack(fill="x")
        self.scan_btn = ttk.Button(buttons, text="유사 이미지 찾기", command=self.scan)
        self.scan_btn.pack(side="left")
        self.rename_btn = ttk.Button(buttons, text="파일명 변경 (해시명, 중복 삭제)",
                                     command=self.rename_files)
        self.rename_btn.pack(side="left", padx=6)
        self.delete_btn = ttk.Button(buttons, text="선택 삭제", command=self.delete_checked)
        self.delete_btn.pack(side="left")

        self.progress = ttk.Progressbar(self, mode="determinate")
        self.progress.pack(fill="x", padx=8)
        ttk.Label(self, textvariable=self.status_var, padding=(8, 4)).pack(
            fill="x", anchor="w")

    def _build_gallery(self) -> None:
        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.canvas = tk.Canvas(frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.gallery = ttk.Frame(self.canvas)
        self.window_id = self.canvas.create_window((0, 0), window=self.gallery, anchor="nw")
        self.gallery.bind("<Configure>", lambda _e: self.canvas.configure(
            scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(
            self.window_id, width=e.width))
        self.canvas.bind_all("<MouseWheel>", self._on_wheel)

    def _on_wheel(self, event: tk.Event) -> None:
        self.canvas.yview_scroll(int(-event.delta / 120), "units")

    def _sync_percent(self) -> None:
        percent = max(0.0, min(50.0, self.percent_var.get()))
        bits = int(percent / 100 * 256)
        self.percent_label.configure(text=f"{percent:.0f}% (256비트 중 {bits}비트 이하 차이)")

    def max_bits(self) -> int:
        return int(max(0.0, min(50.0, self.percent_var.get())) / 100 * 256)

    # ---------- 동작 ----------
    def pick_folder(self) -> None:
        chosen = filedialog.askdirectory(initialdir=self.folder_var.get() or None)
        if chosen:
            self.folder_var.set(chosen)

    def folder(self) -> Path | None:
        folder = Path(self.folder_var.get().strip())
        if not folder.is_dir():
            messagebox.showerror("폴더 없음", f"폴더가 없습니다:\n{folder}")
            return None
        return folder

    def set_busy(self, busy: bool) -> None:
        self.busy = busy
        state = "disabled" if busy else "normal"
        for btn in (self.scan_btn, self.rename_btn, self.delete_btn):
            btn.configure(state=state)

    def scan(self) -> None:
        if self.busy:
            return
        folder = self.folder()
        if folder is None:
            return
        self.set_busy(True)
        self.status_var.set("해시 계산 중...")
        threading.Thread(target=self._scan_worker, args=(folder,), daemon=True).start()

    def _scan_worker(self, folder: Path) -> None:
        images = sorted(
            (p for p in folder.iterdir()
             if p.is_file() and p.suffix.lower() in core.IMAGE_EXTENSIONS),
            key=lambda p: p.name.lower())
        items: list[tuple[Path, str]] = []
        errors = 0
        for index, path in enumerate(images, 1):
            try:
                items.append((path, core.phash(path)))
            except Exception:
                errors += 1
            if index % 10 == 0 or index == len(images):
                self.after(0, self._set_progress, index, len(images))
        self.after(0, self._scan_done, items, errors)

    def _set_progress(self, done: int, total: int) -> None:
        self.progress.configure(maximum=max(total, 1), value=done)
        self.status_var.set(f"해시 계산 중... {done}/{total}")

    def _scan_done(self, items: list[tuple[Path, str]], errors: int) -> None:
        self.items = items
        self.set_busy(False)
        self.progress.configure(value=0)
        self.show_groups(errors)

    def show_groups(self, errors: int = 0) -> None:
        for child in self.gallery.winfo_children():
            child.destroy()
        self.checked.clear()
        self.thumb_refs.clear()

        groups = group_similar(self.items, self.max_bits())
        total = sum(len(g) for g in groups)
        percent = self.percent_var.get()
        message = (f"이미지 {len(self.items)}개 중 유사 그룹 {len(groups)}개, "
                   f"{total}개가 {percent:.0f}% 이내로 비슷해요.")
        if errors:
            message += f" (읽기 실패 {errors}개)"
        self.status_var.set(message)

        if not groups:
            ttk.Label(self.gallery, text="비슷한 이미지가 없어요.").pack(padx=8, pady=8)
            return

        for number, group in enumerate(groups, 1):
            header = ttk.Label(
                self.gallery,
                text=f"그룹 {number} — {len(group)}개",
                font=("", 11, "bold"))
            header.pack(anchor="w", padx=4, pady=(10, 2))
            grid = ttk.Frame(self.gallery)
            grid.pack(anchor="w")
            base_hash = group[0][1]
            for index, (path, digest) in enumerate(group):
                cell = ttk.Frame(grid, padding=4, relief="groove", borderwidth=1)
                cell.grid(row=index // COLUMNS, column=index % COLUMNS,
                          padx=3, pady=3, sticky="n")
                thumb = self._thumbnail(path)
                label = ttk.Label(cell, image=thumb)
                label.pack()
                label.bind("<Double-Button-1>", lambda _e, p=path: self.open_image(p))
                distance = hamming(base_hash, digest)
                similarity = 100 - distance / 256 * 100
                var = tk.BooleanVar(value=False)
                self.checked[path] = var
                ttk.Checkbutton(cell, variable=var).pack()
                ttk.Label(cell, text=path.name, wraplength=THUMB,
                          justify="center").pack()
                ttk.Label(cell, text=f"첫 이미지와 {similarity:.1f}% 비슷 ({distance}비트)",
                          foreground="gray").pack()

    def _thumbnail(self, path: Path) -> ImageTk.PhotoImage:
        try:
            with Image.open(path) as image:
                image = ImageOps.exif_transpose(image)
                if getattr(image, "is_animated", False):
                    image.seek(0)
                image = image.convert("RGB")
                image.thumbnail((THUMB, THUMB))
                photo = ImageTk.PhotoImage(image)
        except Exception:
            photo = ImageTk.PhotoImage(Image.new("RGB", (THUMB, THUMB), (200, 200, 200)))
        self.thumb_refs.append(photo)
        return photo

    def open_image(self, path: Path) -> None:
        try:
            os.startfile(path)  # Windows 기본 뷰어
        except (AttributeError, OSError):
            messagebox.showinfo("열기", str(path))

    def delete_checked(self) -> None:
        if self.busy:
            return
        targets = [p for p, var in self.checked.items() if var.get()]
        if not targets:
            messagebox.showinfo("선택 삭제", "체크한 이미지가 없어요.")
            return
        names = "\n".join(p.name for p in targets[:20])
        if len(targets) > 20:
            names += f"\n... 외 {len(targets) - 20}개"
        if not messagebox.askyesno(
                "선택 삭제", f"{len(targets)}개를 삭제할까요?\n\n{names}"):
            return
        failed = []
        for path in targets:
            try:
                path.unlink()
            except OSError as exc:
                failed.append(f"{path.name}: {exc}")
        self.items = [(p, h) for p, h in self.items if p not in set(targets)]
        self.show_groups()
        self.status_var.set(f"{len(targets) - len(failed)}개 삭제했어요."
                            + (f" 실패: {'; '.join(failed)}" if failed else ""))

    def rename_files(self) -> None:
        if self.busy:
            return
        folder = self.folder()
        if folder is None:
            return
        self.set_busy(True)
        self.status_var.set("변경 예정 계산 중...")
        threading.Thread(target=self._rename_worker, args=(folder,), daemon=True).start()

    def _rename_worker(self, folder: Path) -> None:
        try:
            plan = core.build_plan(folder, "phash")
        except Exception as exc:
            self.after(0, self._rename_error, str(exc))
            return
        self.after(0, self._rename_confirm, folder, plan)

    def _rename_error(self, message: str) -> None:
        self.set_busy(False)
        messagebox.showerror("파일명 변경", message)

    def _rename_confirm(self, folder: Path, plan) -> None:
        renames, deletes, already_done, errors = plan
        if not renames and not deletes:
            self.set_busy(False)
            self.status_var.set(f"바꿀 파일이 없어요. 이미 해시명 {already_done}개.")
            return
        text = (f"이미 해시명: {already_done}개\n"
                f"바꿀 파일: {len(renames)}개\n"
                f"중복 해시라 삭제할 파일: {len(deletes)}개\n")
        if errors:
            text += f"읽기 실패: {len(errors)}개\n"
        text += "\n실행할까요?"
        if not messagebox.askyesno("파일명 변경", text):
            self.set_busy(False)
            self.status_var.set("취소했어요.")
            return
        threading.Thread(target=self._rename_apply, args=(folder, plan),
                         daemon=True).start()

    def _rename_apply(self, folder: Path, plan) -> None:
        renames, deletes, _already, _errors = plan
        failures: list[str] = []
        deleted = 0
        for path in deletes:
            try:
                path.unlink()
                deleted += 1
            except OSError as exc:
                failures.append(f"{path.name}: {exc}")
        failures += core.apply_renames(renames)
        done = len(renames) - len([f for f in failures])
        self.after(0, self._rename_done, folder, done, deleted, failures)

    def _rename_done(self, folder: Path, done: int, deleted: int,
                     failures: list[str]) -> None:
        self.set_busy(False)
        self.status_var.set(
            f"완료: {done}개 변경, 중복 {deleted}개 삭제, 실패 {len(failures)}개")
        if failures:
            messagebox.showwarning("파일명 변경", "\n".join(failures[:20]))
        self.scan()  # 바뀐 이름으로 다시 보여주기


if __name__ == "__main__":
    App().mainloop()
