#!/usr/bin/env python3
"""
SNATCH - a small-time frame heist.

You bring the link. Snatch cases the joint (downloads the video, no audio,
nobody needs to hear the getaway), lifts the frames, lays out the loot on
contact sheets, and stuffs the lot in a zip before anyone notices.

  python snatch.py "https://www.youtube.com/watch?v=..."
  python snatch.py clip.mp4 --fps 15 --start 1:30 --end 4:00

Only rob videos you're allowed to use. We're crooks with principles.
"""
import argparse
import json
import random
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

PATTER = {
    "case": [
        "Casing the joint...",
        "Getting the lay of the land...",
        "Pricing up the job...",
    ],
    "grab": [
        "Lifting the goods. Act natural.",
        "Hands in the till...",
        "Frames going in the bag...",
    ],
    "sheets": [
        "Laying the loot out on the table...",
        "Counting it twice, like a professional...",
    ],
    "zip": [
        "Stuffing it all in the holdall...",
        "Zipping the bag. Mind the dog.",
    ],
    "done": [
        "Clean getaway.",
        "In and out. Nobody saw nothing.",
        "Job's a good 'un.",
    ],
}


def say(kind, extra=""):
    print(f"> {random.choice(PATTER[kind])}{(' ' + extra) if extra else ''}")


def die(msg):
    print(f"\n!! The job's gone sideways: {msg}", file=sys.stderr)
    sys.exit(1)


def parse_time(t):
    """Accept 90, 1:30 or 0:01:30; return seconds."""
    if t is None:
        return None
    secs = 0.0
    for part in str(t).split(":"):
        secs = secs * 60 + float(part)
    return secs


def stamp(secs):
    m, s = divmod(secs, 60)
    h, m = divmod(int(m), 60)
    return f"{h:02d}-{m:02d}-{s:06.3f}".replace(".", "_")


def need(tool):
    if shutil.which(tool) is None:
        die(f"no '{tool}' on this machine. Can't crack a safe without tools. See the README.")


def download(url, workdir, max_height, cookies=None):
    out = workdir / "source.%(ext)s"
    fmt = f"bv*[height<={max_height}]/bv*/b[height<={max_height}]/b"
    cmd = [sys.executable, "-m", "yt_dlp", "-f", fmt, "--no-playlist", "-o", str(out)]
    if cookies:
        cmd += ["--cookies", str(cookies)]
    cmd.append(url)
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError:
        die("couldn't get in. Check the link, or update yt-dlp: pip install -U yt-dlp. "
            "If it said to sign in to prove you're not a bot, the site spotted the crew: "
            "see 'cookies' in the README.")
    files = [f for f in workdir.glob("source.*") if f.suffix not in (".part", ".ytdl")]
    if not files:
        die("we got in, but the safe was empty (no video file found).")
    return files[0]


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "json", str(path)], capture_output=True, text=True, check=True)
    return float(json.loads(r.stdout)["format"]["duration"])


def trim_args(start, end):
    args = []
    if start is not None:
        args += ["-ss", f"{start}"]
    if end is not None:
        args += ["-to", f"{end}"]
    return args


def extract_frames(video, outdir, fps, width, start, end, fmt):
    outdir.mkdir(parents=True)
    ext = "jpg" if fmt == "jpg" else "png"
    quality = ["-q:v", "3"] if ext == "jpg" else []
    subprocess.run(["ffmpeg", "-v", "error", *trim_args(start, end), "-i", str(video), "-an",
                    "-vf", f"fps={fps},scale={width}:-2", *quality,
                    str(outdir / f"f_%07d.{ext}")], check=True)
    offset = start or 0.0
    frames = sorted(outdir.glob(f"f_*.{ext}"))
    for i, f in enumerate(frames):
        f.rename(outdir / f"{i + 1:06d}_t{stamp(offset + i / fps)}.{ext}")
    return len(frames)


def contact_sheets(video, outdir, every, cols, rows, width, start, end):
    outdir.mkdir(parents=True)
    tile_w = max(160, width // cols)
    text = ("drawtext=text='%{pts\\:hms}':x=6:y=6:fontsize=18:"
            "fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=4")
    base = f"fps=1/{every},scale={tile_w}:-2"
    tile = f"tile={cols}x{rows}:padding=4:margin=4"
    cmd = ["ffmpeg", "-v", "error", *trim_args(start, end), "-i", str(video), "-an",
           "-vf", f"{base},{text},{tile}", "-q:v", "3", str(outdir / "sheet_%03d.jpg")]
    if subprocess.run(cmd).returncode != 0:
        # Some ffmpeg builds have no drawtext. Sheets without the timestamps, then.
        for f in outdir.glob("*"):
            f.unlink()
        cmd[cmd.index("-vf") + 1] = f"{base},{tile}"
        subprocess.run(cmd, check=True)
    return len(list(outdir.glob("sheet_*.jpg")))


def main():
    p = argparse.ArgumentParser(
        prog="snatch",
        description="A small-time frame heist: video link or file in, zip of frames out.")
    p.add_argument("source", help="the mark: a video link, or a video file you already have")
    p.add_argument("-o", "--out", help="where to stash the zip (default: snatch-<name>.zip)")
    p.add_argument("--fps", type=float, default=12, help="frames lifted per second (default 12)")
    p.add_argument("--width", type=int, default=960, help="frame width in pixels (default 960)")
    p.add_argument("--format", choices=["jpg", "png"], default="jpg", help="frame format (default jpg)")
    p.add_argument("--start", help="start time, e.g. 1:30")
    p.add_argument("--end", help="end time, e.g. 9:45")
    p.add_argument("--sheet-every", type=float, default=0,
                   help="seconds between frames on contact sheets (default: picked for you)")
    p.add_argument("--sheet-grid", default="4x4", help="contact sheet grid (default 4x4)")
    p.add_argument("--no-frames", action="store_true", help="sheets only, travel light")
    p.add_argument("--no-sheets", action="store_true", help="frames only, no table layout")
    p.add_argument("--max-height", type=int, default=720, help="download quality cap (default 720)")
    p.add_argument("--cookies", help="cookies.txt for sites that want you signed in")
    p.add_argument("--keep-video", action="store_true", help="put the silent video in the bag too")
    a = p.parse_args()

    print("SNATCH :: a small-time frame heist\n")
    need("ffmpeg")
    need("ffprobe")
    start, end = parse_time(a.start), parse_time(a.end)
    cols, rows = (int(n) for n in a.sheet_grid.lower().split("x"))

    with tempfile.TemporaryDirectory(prefix="snatch-") as tmp:
        work = Path(tmp)
        src = Path(a.source)
        say("case")
        if src.exists():
            video, name = src, src.stem
        else:
            video, name = download(a.source, work, a.max_height, a.cookies), "loot"

        span = (end if end is not None else duration(video)) - (start or 0.0)
        if span <= 0:
            die("the end time is before the start time. That's not how time works.")
        print(f"  {span:.1f} seconds of footage to work with.")

        pack = work / "bag"
        pack.mkdir()
        n_frames = n_sheets = 0
        every = None
        if not a.no_frames:
            say("grab", f"({a.fps:g} a second)")
            n_frames = extract_frames(video, pack / "frames", a.fps, a.width, start, end, a.format)
        if not a.no_sheets:
            every = a.sheet_every or max(1.0, round(span / (cols * rows * 8), 1))
            say("sheets", f"(one frame every {every:g}s)")
            n_sheets = contact_sheets(video, pack / "sheets", every, cols, rows,
                                      a.width * 2, start, end)
        if a.keep_video:
            subprocess.run(["ffmpeg", "-v", "error", *trim_args(start, end), "-i", str(video),
                            "-an", "-c:v", "copy", str(pack / f"{name}-silent.mp4")], check=True)

        notes = [
            "SNATCH: the take",
            f"Source: {a.source}",
            f"Covered: {a.start or '0:00'} to {a.end or 'the end'} ({span:.1f}s)",
        ]
        if n_frames:
            notes.append(f"frames/: {n_frames} frames at {a.fps:g} per second. Each file is named "
                         f"frame number then time (tHH-MM-SS_mmm), so frames are 1/{a.fps:g}s apart.")
        if n_sheets:
            notes.append(f"sheets/: {n_sheets} contact sheets, one frame every {every:g}s, "
                         "read left to right, top to bottom, time stamped on each.")
        (pack / "README.txt").write_text("\n".join(notes) + "\n")

        out = Path(a.out or f"snatch-{name}.zip")
        say("zip")
        with zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as z:
            for f in sorted(pack.rglob("*")):
                if f.is_file():
                    z.write(f, f.relative_to(pack))

    say("done")
    print(f"  {out}: {n_frames} frames, {n_sheets} sheets, {out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
