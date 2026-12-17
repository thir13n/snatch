# Snatch

*A small-time frame heist.*

You bring the link. Snatch cases the joint, grabs the video (no audio, nobody needs to hear the getaway), lifts the frames, lays the loot out on contact sheets, and stuffs the lot in a zip.

Built to hand an AI a movement reference: timing, pacing, feel. Frames keep a steady rate and carry their time in the file name, so whoever opens the bag can measure how long a move takes.

## Run it from GitHub (no setup)

Nothing to install. GitHub's own machines pull the job for you, and it works from the GitHub mobile app too.

1. Open the **Actions** tab on this repo.
2. Pick **Snatch (pull a job)** on the left.
3. Press **Run workflow**, paste the YouTube link, and set the frame rate, times or mode if you like.
4. When the run finishes, open it and download **snatch-loot** from the bottom of the page. That's your zip. It stays there for 14 days.

**Heads up:** YouTube often blocks downloads from GitHub's servers. If a run fails with "Sign in to confirm you're not a bot", that's the block, not a broken link. Links from most other video sites, and direct .mp4 links, aren't blocked.

**Getting past YouTube's block (one-time setup):** sign in to YouTube in your browser (a spare Google account is safest, since YouTube can flag accounts used this way), export its cookies to a cookies.txt file with a browser extension, and save the whole file's text as a repository secret named `YT_COOKIES` (Settings, Secrets and variables, Actions, New repository secret). Runs use it from then on. Cookies expire now and then; when the block comes back, export and save them again.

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
| `--cookies cookies.txt` | sign in for sites that ask | none |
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
