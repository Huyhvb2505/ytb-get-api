"""Gộp transcript của một playlist thành một file Markdown.

Chạy:  python merge_transcripts.py TÊN_THƯ_MỤC_PLAYLIST
"""
#!/usr/bin/env python3
import sys
from pathlib import Path

TRANSCRIPT_DIR = Path(__file__).parent / "transcript" 
DATA_DIR = TRANSCRIPT_DIR / "data"
SUMMARY_DIR = TRANSCRIPT_DIR / "summary_playlist"


def merge(folder):
    blocks = []
    for path in sorted(folder.glob("*.txt")):
        # dòng đầu là tiêu đề, phần còn lại là transcript
        title, _, body = path.read_text(encoding="utf-8").partition("\n")
        blocks.append(f"## **{title.strip()}**\n\n{body.strip()}\n")

    if not blocks:
        print(f"Không có file .txt trong {folder}")
        return

    SUMMARY_DIR.mkdir(parents=True, exist_ok=True)
    output = SUMMARY_DIR / f"{folder.name}.md"
    output.write_text("\n".join(blocks), encoding="utf-8")
    print(f"Đã gộp {len(blocks)} video -> {output}")


def main():
    if len(sys.argv) != 2:
        print("Cách dùng: python merge_transcripts.py TÊN_THƯ_MỤC_PLAYLIST")
        return
    # nhận cả tên thư mục lẫn đường dẫn
    folder = DATA_DIR / Path(sys.argv[1]).name
    if not folder.is_dir():
        print(f"Không tìm thấy thư mục: {folder}")
        return
    merge(folder)


if __name__ == "__main__":
    main()
