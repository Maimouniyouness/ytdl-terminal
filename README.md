# YouTube Downloader (Terminal Tool)

A simple interactive command-line tool: paste a YouTube link, pick a quality,
and it downloads the video (or audio-only MP3).

## Setup

1. **Install Python 3.8+** if you don't already have it.

2. **Install the dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install ffmpeg** (needed to merge video + audio at higher qualities,
   and to extract MP3 audio):
   - macOS: `brew install ffmpeg`
   - Ubuntu/Debian: `sudo apt install ffmpeg`
   - Windows: `choco install ffmpeg` (or download from ffmpeg.org and add to PATH)

## Usage

Run the script:

```bash
python yt_downloader.py
```

Then:
1. Paste a YouTube URL when prompted.
2. Pick a quality from the numbered list (e.g. 1080p, 720p, or audio-only).
3. The file downloads to your `Downloads` folder (or the current folder if
   that doesn't exist).
4. You'll be asked if you want to download another — enter `n` or `q` to quit.

## Notes

- Only use this tool to download content you have the right to download
  (your own videos, Creative Commons content, content where the creator
  permits downloads, etc.) — respect YouTube's Terms of Service and
  copyright law in your jurisdiction.
- yt-dlp is actively maintained; if downloads suddenly stop working,
  update it: `pip install -U yt-dlp`
