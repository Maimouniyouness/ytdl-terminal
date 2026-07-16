
import os
import sys
import shutil
import subprocess

try:
    import yt_dlp
except ImportError:
    print("The 'yt-dlp' package is required but not installed.")
    print("Install it with:  pip install yt-dlp")
    sys.exit(1)


def find_ffmpeg():
    """
    Return the directory containing ffmpeg if it can be found, else None.
    Checks PATH first, then falls back to common install locations
    (e.g. winget on Windows tucks it away in a versioned folder that
    doesn't always make it onto PATH).
    """
    on_path = shutil.which("ffmpeg")
    if on_path:
        return os.path.dirname(on_path)

    candidates = []

    if sys.platform == "win32":
        localappdata = os.environ.get("LOCALAPPDATA", "")
        winget_root = os.path.join(localappdata, "Microsoft", "WinGet", "Packages")
        if os.path.isdir(winget_root):
            for entry in os.listdir(winget_root):
                if "ffmpeg" in entry.lower():
                    pkg_dir = os.path.join(winget_root, entry)
                    for root, _dirs, files in os.walk(pkg_dir):
                        if "ffmpeg.exe" in files:
                            candidates.append(root)
        candidates.append(r"C:\ffmpeg\bin")
    else:
        candidates.extend(["/usr/local/bin", "/opt/homebrew/bin", "/usr/bin"])

    for path in candidates:
        exe = "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg"
        if os.path.isfile(os.path.join(path, exe)):
            return path

    return None


def offer_ffmpeg_install():
    """
    ffmpeg wasn't found. Offer to install it automatically using the
    system's package manager. Returns the ffmpeg directory if the
    install succeeded and it can now be found, else None.
    """
    print("\nffmpeg was not found on your system.")
    print("It's needed for higher-quality downloads and MP3 audio extraction.")
    choice = input("Install it automatically now? (y/n): ").strip().lower()
    if choice != "y":
        return None

    try:
        if sys.platform == "win32":
            print("\nRunning: winget install ffmpeg")
            print("(This may take a minute — a UAC prompt may appear, accept it.)\n")
            subprocess.run(
                ["winget", "install", "-e", "--id", "Gyan.FFmpeg",
                 "--accept-package-agreements", "--accept-source-agreements"],
                check=True,
            )
        elif sys.platform == "darwin":
            if shutil.which("brew") is None:
                print("\nHomebrew isn't installed, so automatic install isn't possible.")
                print("Install Homebrew first: https://brew.sh")
                return None
            print("\nRunning: brew install ffmpeg\n")
            subprocess.run(["brew", "install", "ffmpeg"], check=True)
        elif sys.platform.startswith("linux"):
            print("\nRunning: sudo apt install -y ffmpeg")
            print("(You may be asked for your password.)\n")
            subprocess.run(["sudo", "apt", "install", "-y", "ffmpeg"], check=True)
        else:
            print(f"\nAutomatic install isn't supported on '{sys.platform}'.")
            print("Please install ffmpeg manually.")
            return None
    except FileNotFoundError:
        print("\nCouldn't find the package manager needed for this install.")
        return None
    except subprocess.CalledProcessError as e:
        print(f"\nInstall command failed: {e}")
        return None

    print("\nInstall command finished. Checking for ffmpeg...")
    found = find_ffmpeg()
    if not found and sys.platform == "win32":
        print("ffmpeg was installed but isn't detected in this session yet.")
        print("Close this terminal, open a new one, and run 'ytdl' again.")
    return found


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

    
    ydl_opts["concurrent_fragment_downloads"] = 8

    if ffmpeg_path:
        ydl_opts["ffmpeg_location"] = ffmpeg_path

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])


def main():
    print("=" * 50)
    print("  YouTube Downloader")
    print("=" * 50)

    ffmpeg_dir = find_ffmpeg()
    if not ffmpeg_dir:
        ffmpeg_dir = offer_ffmpeg_install()

    if not ffmpeg_dir:
        print("\nContinuing without ffmpeg — downloads will be limited to")
        print("lower-resolution formats that don't require merging.\n")
    else:
        print(f"\nUsing ffmpeg from: {ffmpeg_dir}\n")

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

        choices = build_quality_choices(info, ffmpeg_dir is not None)
        if not choices:
            print("No downloadable formats found for this video.")
            continue

        idx = prompt_choice("Choose a quality:", [c["label"] for c in choices])
        chosen = choices[idx]

        output_dir = get_download_folder()
        print(f"\nDownloading to: {output_dir}")
        try:
            download(url, chosen["format"], output_dir, ffmpeg_dir)
            print("Done! ✅")
        except Exception as e:
            print(f"Download failed: {e}")

        again = input("\nDownload another video? (y/n): ").strip().lower()
        if again != "y":
            print("Goodbye!")
            break


if __name__ == "__main__":
    main()