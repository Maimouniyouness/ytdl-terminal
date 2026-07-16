# ytdl-terminal

An interactive terminal tool: paste a YouTube link, pick a quality, and it
downloads the video (or audio-only MP3). Once installed, it's available
anywhere in your terminal as the `ytdl` command.

## Installation

```bash
git clone https://github.com/Maimouniyouness/ytdl-terminal.git
cd ytdl-terminal
pip install .
ytdl
```

That's it — `ytdl` is now available as a command from any directory.

> Prefer to hack on the code? Use `pip install -e .` instead, which installs
> in "editable" mode so your changes take effect without reinstalling.

### ffmpeg

ffmpeg is needed to merge separate video/audio streams (for resolutions
above what YouTube serves as a single file) and to extract MP3 audio.

**You don't need to install it manually** — if `ytdl` doesn't find ffmpeg
on your system, it will ask:

```
ffmpeg was not found on your system.
It's needed for higher-quality downloads and MP3 audio extraction.
Install it automatically now? (y/n):
```

Type `y` and it installs ffmpeg for you using your system's package manager
(`winget` on Windows, `brew` on macOS, `apt` on Linux).

> **Windows only:** after the automatic install finishes, close and reopen
> your terminal, then run `ytdl` again. Windows doesn't apply the updated
> PATH to a terminal that's already open, so this one restart is required.

Without ffmpeg, the tool still works but quality options are limited to
formats YouTube serves as a single file (usually up to ~360p–480p).

If you'd rather install it yourself ahead of time:
- **macOS:** `brew install ffmpeg`
- **Ubuntu/Debian:** `sudo apt install ffmpeg`
- **Windows:** `winget install ffmpeg`

Verify it's found with:
```bash
ffmpeg -version
```

## Usage

```bash
ytdl
```

Then:
1. Paste a YouTube URL when prompted.
2. Pick a quality from the numbered list (e.g. 1080p, 720p, or audio-only).
3. The file downloads to your `Downloads` folder (or the current folder if
   that doesn't exist).
4. You'll be asked if you want to download another — enter `n` or `q` to quit.

Downloads use parallel fragment fetching by default for faster speeds —
no configuration needed.

## Updating

```bash
cd ytdl-terminal
git pull
pip install .
```

If downloads suddenly stop working, YouTube likely changed something —
update yt-dlp directly:
```bash
pip install -U yt-dlp
```

## Uninstalling

```bash
pip uninstall ytdl-terminal
```

## Notes

- Only use this tool to download content you have the right to download
  (your own videos, Creative Commons content, content where the creator
  permits downloads, etc.) — respect YouTube's Terms of Service and
  copyright law in your jurisdiction.
- This project depends on [yt-dlp](https://github.com/yt-dlp/yt-dlp) for
  the actual extraction/downloading.

## License

MIT — see [LICENSE](LICENSE).
