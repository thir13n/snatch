# Snatch

*A small-time frame heist.*

You bring the link. Snatch cases the joint, grabs the video (no audio, nobody needs to hear the getaway), lifts the frames, lays the loot out on contact sheets, and stuffs the lot in a zip.

Built to hand an AI a movement reference: timing, pacing, feel. Frames keep a steady rate and carry their time in the file name, so whoever opens the bag can measure how long a move takes.

## The crew you'll need

- **Python 3.9+**
- **ffmpeg** (brings ffprobe along)
  - Windows: `winget install ffmpeg`
  - Mac: `brew install ffmpeg`
  - Linux: `sudo apt install ffmpeg`
- **yt-dlp** for links: `pip install yt-dlp`

## Pulling the job

```
python snatch.py "https://www.youtube.com/watch?v=..."
```

Already got the footage? Skip the download:

```
python snatch.py clip.mp4
```

### Options

| Flag | What it does | Default |
|---|---|---|
| `--fps 15` | frames lifted per second | 12 |
| `--start 1:30 --end 9:45` | only work part of the video | whole thing |
| `--width 960` | frame width in pixels | 960 |
| `--format png` | jpg or png | jpg |
| `--sheet-grid 4x4` | contact sheet layout | 4x4 |
| `--sheet-every 2` | seconds between sheet frames | picked for you |
| `--no-frames` | sheets only (good for a regular chat) | off |
| `--no-sheets` | frames only (good for a coding agent) | off |
| `--keep-video` | add the silent video to the zip | off |
| `-o take.zip` | where to stash the zip | `snatch-<name>.zip` |

## What's in the bag

```
frames/000001_t00-00-00_000.jpg   every frame at your rate, numbered and timed
sheets/sheet_001.jpg              grids for a quick read of the pacing
README.txt                        what was taken and how it's laid out
```

**For a coding agent:** hand over the whole zip.
**For a regular chat:** upload the sheets; chats only take so many images at once.

A 10-minute video at 12 fps is about 7,200 frames. Plan your getaway accordingly.

## House rules

Only rob videos you're allowed to use. We're crooks with principles.
