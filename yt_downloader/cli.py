"""
Interactive YouTube Downloader
--------------------------------
Paste a YouTube link, pick a quality, and it downloads the video.
"""

import os
import sys
import shutil

try:
    import yt_dlp
except ImportError:
    print("The 'yt-dlp' package is required but not installed.")
    print("Install it with:  pip install yt-dlp")
    sys.exit(1)


def find_ffmpeg():
    """Return path to ffmpeg if found on PATH, else None."""
    return shutil.which("ffmpeg")


def get_download_folder():
    downloads = os.path.join(os.path.expanduser("~"), "Downloads")
    if not os.path.isdir(downloads):
        downloads = os.getcwd()
    return downloads


def fetch_formats(url):
    ydl_opts = {"quiet": True, "no_warnings": True, "skip_download": True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
    return info


def build_quality_choices(info, ffmpeg_available):
    """
    Build a de-duplicated list of quality options from the formats
    yt-dlp reports, highest first, plus an audio-only option.
    If ffmpeg isn't available, restrict to formats that don't need merging.
    """
    seen_heights = {}
    for f in info.get("formats", []):
        height = f.get("height")
        vcodec = f.get("vcodec")
        acodec = f.get("acodec")
        if not height or not vcodec or vcodec == "none":
            continue
        if not ffmpeg_available and (not acodec or acodec == "none"):
            # This format has no audio track and we can't merge without ffmpeg
            continue
        if height not in seen_heights or (f.get("tbr") or 0) > (seen_heights[height].get("tbr") or 0):
            seen_heights[height] = f

    choices = []
    for height in sorted(seen_heights.keys(), reverse=True):
        label = f"{height}p"
        if height >= 2160:
            label += " (4K)"
        elif height >= 1440:
            label += " (2K)"
        if ffmpeg_available:
            fmt = f"bestvideo[height<={height}]+bestaudio/best[height<={height}]"
        else:
            fmt = f"best[height<={height}]"
        choices.append({"label": label, "format": fmt})

    if ffmpeg_available:
        choices.append({"label": "Audio only (best quality, .mp3)", "format": "AUDIO_ONLY"})

    return choices


def prompt_choice(prompt, options):
    print(f"\n{prompt}")
    for i, opt in enumerate(options, start=1):
        print(f"  {i}. {opt}")
    while True:
        raw = input("Enter number: ").strip()
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return int(raw) - 1
        print("Invalid choice, try again.")


def download(url, format_spec, output_dir, ffmpeg_path):
    if format_spec == "AUDIO_ONLY":
        ydl_opts = {
            "format": "bestaudio/best",
            "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
        }
    else:
        ydl_opts = {
            "format": format_spec,
            "merge_output_format": "mp4",
            "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
        }

    if ffmpeg_path:
        ydl_opts["ffmpeg_location"] = ffmpeg_path

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])


def main():
    print("=" * 50)
    print("  YouTube Downloader")
    print("=" * 50)

    ffmpeg_path = find_ffmpeg()
    if not ffmpeg_path:
        print("\nNote: ffmpeg was not found on your system.")
        print("Downloads will be limited to lower-resolution formats that")
        print("don't require merging separate video/audio streams.")
        print("Install ffmpeg for full quality options (see README).\n")

    while True:
        url = input("\nPaste a YouTube link (or 'q' to quit): ").strip()
        if url.lower() in ("q", "quit", "exit"):
            print("Goodbye!")
            break
        if not url:
            continue

        print("Fetching video info...")
        try:
            info = fetch_formats(url)
        except Exception as e:
            print(f"Couldn't fetch that video: {e}")
            continue

        title = info.get("title", "Unknown title")
        duration = info.get("duration")
        print(f"\nTitle: {title}")
        if duration:
            mins, secs = divmod(duration, 60)
            print(f"Duration: {mins}m {secs}s")

        choices = build_quality_choices(info, ffmpeg_path is not None)
        if not choices:
            print("No downloadable formats found for this video.")
            continue

        idx = prompt_choice("Choose a quality:", [c["label"] for c in choices])
        chosen = choices[idx]

        output_dir = get_download_folder()
        print(f"\nDownloading to: {output_dir}")
        try:
            download(url, chosen["format"], output_dir, ffmpeg_path)
            print("Done! ✅")
        except Exception as e:
            print(f"Download failed: {e}")

        again = input("\nDownload another video? (y/n): ").strip().lower()
        if again != "y":
            print("Goodbye!")
            break


if __name__ == "__main__":
    main()
