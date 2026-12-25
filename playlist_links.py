#!/usr/bin/venv python3
import csv
import re
import os
from pathlib import Path
from urllib.parse import urlparse, parse_qs

from yt_dlp import YoutubeDL


def get_playlist_id(url):
    """Data Source: tách tham số list= từ bất kỳ link nào."""
    query = parse_qs(urlparse(url.strip()).query)
    if "list" not in query:
        raise ValueError("Link không có 'list=', đây không phải link playlist.")
    playlist_id = query["list"][0]
    if playlist_id.startswith("RD") or playlist_id in ("WL", "LL"):
        raise ValueError("Không hỗ trợ Mix (danh sách tự sinh), Xem sau, Video đã thích.")
    return playlist_id


def get_videos(playlist_id):
    """Transformation: đọc danh sách video, không tải video về."""
    url = f"https://www.youtube.com/playlist?list={playlist_id}"
    options = {"extract_flat": "in_playlist", "quiet": True}
    with YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=False)

    videos = []
    for position, entry in enumerate(info["entries"], start=1):
        videos.append({
            "position": position,
            "video_id": entry["id"],
            "title": entry.get("title", ""),
            "url": f"https://www.youtube.com/watch?v={entry['id']}&list={playlist_id}",
        })
    title_playlist = info.get("title", "")
    return title_playlist,videos


def save_csv(videos, path):
    """Target: ghi CSV (utf-8-sig để Excel đọc đúng tiếng Việt)."""
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["position", "video_id", "title", "url"])
        writer.writeheader()
        writer.writerows(videos)


def main():
    try:
        playlist_id = get_playlist_id(input("Dán link playlist: "))
        title_playlist,videos = get_videos(playlist_id)
    except Exception as error:
        print(f"Lỗi: {error}")
        return
    data_dir = Path("~/ytb-get-api/data").expanduser()
    data_dir.mkdir(parents=True, exist_ok=True)

    raw_name = (title_playlist or "").strip() or playlist_id
    safe_name = re.sub(r"\s+", "_", raw_name)  
    path = f"playlist_{safe_name}.csv"

    data_path = data_dir / path

    
    save_csv(videos, data_path)
    print(f"Đã lưu {len(videos)} video vào {data_path}")


if __name__ == "__main__":
    main()
