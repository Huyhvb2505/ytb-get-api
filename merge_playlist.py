import re
import sys
from pathlib import Path

from docx import Document
from docx.shared import Pt

TRANSCRIPT_DIR = Path(__file__).parent / "transcript"
DATA_DIR = TRANSCRIPT_DIR / "data"
SUMMARY_DIR = TRANSCRIPT_DIR / "summary_playlist"

# ký tự điều khiển mà file Word không chấp nhận
BAD_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def merge(folder):
    files = sorted(folder.glob("*.txt"))
    if not files:
        print(f"Không có file .txt trong {folder}")
        return

    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.5

    for index, path in enumerate(files):
        text = BAD_CHARS.sub("", path.read_text(encoding="utf-8"))
        # dòng đầu là tiêu đề, phần còn lại là transcript
        title, _, body = text.partition("\n")

        heading = doc.add_heading(title.strip(), level=1)
        # từ video thứ 2 trở đi, tiêu đề bắt đầu ở trang mới
        heading.paragraph_format.page_break_before = index > 0
        doc.add_paragraph(body.strip())

    SUMMARY_DIR.mkdir(parents=True, exist_ok=True)
    output = SUMMARY_DIR / f"{folder.name}.docx"
    doc.save(output)
    print(f"Đã gộp {len(files)} video -> {output}")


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
