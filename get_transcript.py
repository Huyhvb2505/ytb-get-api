"""Lấy transcript tiếng Anh của mọi video trong một playlist.

Chạy:  python get_transcripts.py TÊN_FILE.csv [số_video_chạy_thử]
File CSV nằm trong data/, cần có cột 'title' và 'url'.
"""

#!/usr/bin/env python3
import csv
import json
import re
import sys
import time
from pathlib import Path

from yt_dlp import YoutubeDL

BASE_DIR = Path(__file__).parent
INPUT_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "transcript" / "data"


def safe_name(title):
    """Tiêu đề -> tên file/thư mục: bỏ ký tự cấm, khoảng trắng thành '_'."""
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", title)
    name = re.sub(r"\s+", "_", name.strip()).strip("._")
    # Linux giới hạn độ dài tên file theo byte
    return name.encode("utf-8")[:180].decode("utf-8", "ignore") or "untitled"


def pick_track(info):
    """Ưu tiên phụ đề người làm, không có mới dùng phụ đề tự động."""
    sources = [("manual", info.get("subtitles")),
               ("auto", info.get("automatic_captions"))]
    for kind, tracks in sources:
        tracks = tracks or {}
        for lang in ("en", "en-US", "en-GB", "en-orig"):
            for item in tracks.get(lang, []):
                if item.get("ext") == "json3":
                    return kind, item["url"]
    return None, None


def to_text(data):
    """Phụ đề json3 -> một đoạn văn liền mạch, chỉ còn lời nói."""
    pieces = []
    for event in data.get("events", []):
        pieces.append("".join(seg.get("utf8", "") for seg in event.get("segs", [])))
    text = " ".join(pieces)
    # bỏ chú thích âm thanh: [Music], (Laughter), ♪, >>
    text = re.sub(r"\[[^\]]*\]|\((?:laughter|laughs|applause|music)\)|♪|>>",
                  "", text, flags=re.IGNORECASE)
    return " ".join(text.split())


def read_csv(filename):
    """Đọc danh sách video từ file CSV (nhận tên file hoặc đường dẫn)."""
    path = Path(filename)
    if not path.exists():
        path = INPUT_DIR / filename
    with open(path, newline="", encoding="utf-8-sig") as f:
        return path, list(csv.DictReader(f))


def main():
    if len(sys.argv) < 2:
        print("Cách dùng: python get_transcripts.py TÊN_FILE.csv [số_video]")
        return
    csv_path, rows = read_csv(sys.argv[1])
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else None

    # noplaylist: link có cả list= nhưng chỉ lấy đúng 1 video
    options = {"quiet": True, "skip_download": True, "noplaylist": True,
               "ignore_no_formats_error": True}

    folder = OUTPUT_DIR / safe_name(csv_path.stem)
    folder.mkdir(parents=True, exist_ok=True)

    used_names, failed = set(), []
    rows = rows[:limit]

    with YoutubeDL(options) as ydl:
        for number, row in enumerate(rows, start=1):
            url, video_id = row["url"], row["video_id"]
            title = row["title"] or video_id
            name = safe_name(title)
            if name.lower() in used_names:  # hai video trùng tên
                name = f"{name}_{video_id}"
            used_names.add(name.lower())
            path = folder / f"{name}.txt"
            label = f"[{number}/{len(rows)}] {title}"

            if path.exists():  # chạy lại thì bỏ qua file đã có
                print(f"{label} -> đã có")
                continue
            try:
                info = ydl.extract_info(url, download=False)
                kind, track_url = pick_track(info)
                if not track_url:
                    failed.append((video_id, "không có phụ đề tiếng Anh"))
                    print(f"{label} -> không có phụ đề")
                    continue
                text = to_text(json.load(ydl.urlopen(track_url)))
                path.write_text(f"{title}\n\n{text}\n", encoding="utf-8")
                print(f"{label} -> OK ({kind})")
            except Exception as error:
                failed.append((video_id, str(error)))
                print(f"{label} -> LỖI: {error}")
                if "429" in str(error) or "not a bot" in str(error):
                    print("YouTube đang chặn, dừng lại. Hãy chạy lại sau.")
                    break
            time.sleep(3)  # nghỉ để giảm nguy cơ bị chặn

    print(f"Lưu tại: {folder}")
    for video_id, reason in failed:
        print(f"  Chưa lấy được {video_id}: {reason}")


if __name__ == "__main__":
    main()
