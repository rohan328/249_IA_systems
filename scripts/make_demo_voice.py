"""Generate the demo narration with a Microsoft neural voice (edge-tts).

Writes <output>/line_XX.mp3 plus <output>/voice.json (start time, text, duration).
--set main mirrors the CAPTIONS table in demo/index.html and docs/VIDEO_SCRIPT.md
(output demo/audio); --set extended mirrors demo/extended.html (output demo/audio_ext);
--set short mirrors demo/short.html (output demo/audio_short). Spellings are adjusted only for pronunciation (LiDAR, VoxelNeXt).

Note: the text of each line is sent to Microsoft's online text-to-speech service.

Usage (from the project root):
    python -m pip install edge-tts
    python scripts/make_demo_voice.py --voice en-US-AndrewNeural
    python scripts/make_demo_voice.py --set extended
"""

from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

import edge_tts

LINES = [
    (1, "When the lidar gets cheaper, what should a self-driving car still trust?"),
    (9, "A sixty-four line lidar sees this street as a hundred and twelve thousand points."),
    (15, "A frozen Voxel Next detector puts a box on every car it finds."),
    (21.5, "Now swap in a cheaper, sixteen-line sensor."),
    (27, "Three of every four laser rings are gone. Twenty-eight thousand points left."),
    (33.5, "Let's zoom in on one real car, about thirteen metres away."),
    (38.5, "Its box held over a thousand points. Now, ninety-four."),
    (43.5, "The detector barely blinks. And the box is still correct."),
    (47.5, "My monitor asks: does this box have the points a real car here should?"),
    (53, "Expected: about eight hundred. It has ninety-four. That looks like a false positive."),
    (59, "So it throws away a real car."),
    (62.5, "It also works the other way. Car C is twenty-three metres away."),
    (67, "Far cars are expected to be sparse, so its points still look normal."),
    (72, "Confidence alone would drop it. The monitor keeps it."),
    (76.5, "Across the test set: a hundred and eighteen real cars lost, sixty rescued."),
    (82, "Every sparse car now looks under-supported. Correct boxes slide to minus one point four, right beside the false positives."),
    (90.5, "The problem is the definition of normal. It was learned on clean scans only."),
    (96, "Learn what normal looks like at every density, and most of the damage is gone."),
    (104, "A trust signal is only as good as its definition of normal. The code is on GitHub."),
]

# Extended cut (demo/extended.html): same opening up to car C, then the two fixes, LMD-lite and a scoreboard.
LINES_EXTENDED = LINES[:14] + [
    (76.5, "Across the test set: a hundred and eighteen real cars lost, sixty rescued."),
    (82, "Every sparse car now looks under-supported. Correct boxes slide to minus one point four, right beside the false positives."),
    (90.5, "The problem is the definition of normal. It was learned on clean scans only."),
    (96.5, "Fix one: learn what a real car looks like at every density."),
    (102, "Car A's support moves from minus two to minus point six. Normal, for a sparse scan."),
    (107.8, "Now the monitor keeps it. Across the test set: fifty-seven lost, forty-two rescued."),
    (113.5, "Extra errors fall from six points to one point six, and the interval includes zero."),
    (119, "Fix two: also train the monitor on sparse scans."),
    (124, "Car A's trust jumps to zero point nine. It's now in the top four percent of boxes."),
    (130, "Now it rescues more real cars than it loses: thirty-seven against thirty-two."),
    (136.5, "How does this compare with L M D light: the same features, without relative support?"),
    (142, "On clean scans, relative support does help. It cuts errors almost twice as much as L M D light."),
    (149, "At sixteen lines, L M D light never broke. Trained on sparse scans, it about matches the best fix."),
    (158.5, "Here's everything at sixteen lines. Only the clean-normal monitor breaks, and both fixes repair it."),
    (165, "The honest result: relative support helps on clean scans, but on sparse scans, it adds little over L M D light."),
    (173, "A trust signal is only as good as its definition of normal. The code is on GitHub."),
]
# Two-minute cut (demo/short.html): one line per section. Start times are playback seconds of the
# time-warped cut: each narrated segment's start in demo/short.html SEGMENTS + 0.3 s.
LINES_SHORT = [
    (0.3, "When the lidar gets cheaper, what should a self-driving car still trust?"),
    (6.88, "A sixty-four line lidar, and a frozen Voxel Next detector that boxes every car."),
    (15.97, "Swap in a cheap sixteen-line sensor, and three of every four laser rings vanish."),
    (23.77, "This real car drops from over a thousand points to ninety-four. The detector is still sure."),
    (32.78, "My monitor expected about eight hundred points, sees ninety-four, calls it a false positive, and drops a real car."),
    (42.98, "Far cars are expected to be sparse, so this one gets rescued."),
    (51.06, "Across the test set: a hundred and eighteen real cars lost, sixty rescued. Normal was learned on clean scans only."),
    (62.67, "Fix one: learn normal at every density. Car A is kept, and extra errors fall from six points to one point six."),
    (75.69, "Fix two: also train on sparse scans. Now it rescues more real cars than it loses."),
    (86.02, "Against L M D light, the same features without relative support: it helps on clean scans, but at sixteen lines L M D light never broke, and it matches the best fix."),
    (101.31, "The honest result: relative support helps on clean data, but under sparse lidar it adds little over L M D light."),
    (111.62, "A trust signal is only as good as its definition of normal."),
]
SETS = {"main": (LINES, Path("demo/audio"), 114), "extended": (LINES_EXTENDED, Path("demo/audio_ext"), 184),
        "short": (LINES_SHORT, Path("demo/audio_short"), 117.5)}


async def render(text: str, path: Path, voice: str, rate: str, tries: int = 5) -> None:
    for attempt in range(tries):
        try:
            await edge_tts.Communicate(text, voice, rate=rate).save(str(path))
            return
        except edge_tts.exceptions.EdgeTTSException:
            if attempt == tries - 1:
                raise
            await asyncio.sleep(3 * (attempt + 1))


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--voice", default="en-US-AndrewNeural")
    cli.add_argument("--rate", default="+0%")
    cli.add_argument("--set", choices=sorted(SETS), default="main")
    cli.add_argument("--output", type=Path, default=None, help="defaults to the set's folder")
    cli.add_argument("--force", action="store_true", help="regenerate clips that already exist")
    args = cli.parse_args()
    lines, default_output, total = SETS[args.set]
    args.output = args.output or default_output
    args.output.mkdir(parents=True, exist_ok=True)
    cues = []
    for i, (start, text) in enumerate(lines):
        path = args.output / f"line_{i:02d}.mp3"
        if args.force or not path.exists() or path.stat().st_size == 0:
            asyncio.run(render(text, path, args.voice, args.rate))
        seconds = path.stat().st_size * 8 / 48000  # edge-tts default: 48 kbit/s mono MP3
        nxt = lines[i + 1][0] if i + 1 < len(lines) else total
        cues.append({"start": start, "file": path.name, "text": text, "seconds": round(seconds, 2)})
        flag = "" if start + seconds <= nxt else f"  OVERRUNS next line by {start + seconds - nxt:.1f}s"
        print(f"{start:6.1f}s  {seconds:4.1f}s  {path.name}{flag}")
    (args.output / "voice.json").write_text(json.dumps({"voice": args.voice, "rate": args.rate, "cues": cues}, indent=1))


if __name__ == "__main__":
    main()
