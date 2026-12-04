# 2-minute demo video: voice-over script

The video is a screen recording of the Three.js demo in [demo/index.html](../demo/index.html)
(published artifact: https://claude.ai/artifact/HPHoWYkD2p68msKbF13SgK). Total length 1:54.

The demo narrates itself with recorded clips in a Microsoft neural voice ("Andrew", made by
`scripts/make_demo_voice.py` into `demo/audio/`) and plays its own sound effects. For a more personal video, turn **Narration: off**, keep **Sound: on**, and read
the lines below yourself while it plays. Each line starts at its timestamp, matches the
on-screen caption, and fits its window at a normal speaking pace.

The `CAPTIONS` table in `demo/index.html` and the `LINES` list in `scripts/make_demo_voice.py`
hold these lines; keep all three in step if you edit one, then rerun the voice script with
`--force`. In the clips, "LiDAR" is spelled "lidar" and "VoxelNeXt" "Voxel Next" so the voice
pronounces them correctly; say them the same way if you narrate yourself ("lie-dar", "voxel next").

## Voice-over

| Time | On screen | Say |
| --- | --- | --- |
| 0:01 | Title card; a beam sweeps the street into view | "When the LiDAR gets cheaper, what should a self-driving car still trust?" |
| **The sensor** | | |
| 0:09 | Full 64-line scan, camera circling; counter 112,644 | "A sixty-four line LiDAR sees this street as a hundred and twelve thousand points." |
| 0:15 | Detector boxes appear | "A frozen VoxelNeXt detector puts a box on every car it finds." |
| **Cheaper sensor** | | |
| 0:21 | Rings start to fall away | "Now swap in a cheaper, sixteen-line sensor." |
| 0:27 | Counter lands on 27,975 | "Three of every four laser rings are gone. Twenty-eight thousand points left." |
| **Car A** | | |
| 0:33 | Camera flies to car A; scan rewinds to 64 lines; car's points light up | "Let's zoom in on one real car, about thirteen metres away." |
| 0:38 | Points vanish: 1,069 → 94; support gauge s slides +0.27 → −2.13 at the same time | "Its box held over a thousand points. Now, ninety-four." |
| 0:43 | Card shows confidence 0.92 → 0.88 | "The detector barely blinks. And the box is still correct." |
| **The monitor** | | |
| 0:47 | Gauge: s sits beside false positives (avg −1.98) | "My monitor asks: does this box have the points a real car here should?" |
| 0:53 | "A real car here should have ≈ 810 points" | "Expected: about eight hundred. It has ninety-four. That looks like a false positive." |
| 0:59 | Box turns orange: DROPPED BY MONITOR | "So it throws away a real car." |
| **Car C** | | |
| 1:02 | Cut to frame 007012; points vanish 283 → 111 while s slides +0.33 → −0.60 | "It also works the other way. Car C is twenty-three metres away." |
| 1:07 | Gauge stays in the real-car range; ≈ 200 points expected | "Far cars are expected to be sparse, so its points still look normal." |
| 1:12 | RESCUED BY MONITOR; confidence 0.57 | "Confidence alone would drop it. The monitor keeps it." |
| **Across the test set** | | |
| 1:16 | Camera pulls back; bars 118 lost vs 60 rescued | "Across the test set: a hundred and eighteen real cars lost, sixty rescued." |
| 1:22 | Correct-box average slides 0 → −1.38, next to false positives at −1.98 | "Every sparse car now looks under-supported. Correct boxes slide to minus one point four, right beside the false positives." |
| **The fix** | | |
| 1:30 | Third chart appears | "The problem is the definition of normal. It was learned on clean scans only." |
| 1:36 | Correct-box average returns to +0.01; bars +6.0 → +1.6 → −0.5 pp | "Learn what normal looks like at every density, and most of the damage is gone." |
| **Takeaway** | | |
| 1:44 | End card and GitHub link | "A trust signal is only as good as its definition of normal. The code is on GitHub." |

## Sound design (built in)

Soft ambient pad while playing; a noise sweep with the scanning beam; a two-note chime when the boxes
appear; a "rain" of falling blips each time laser rings drop (0:23, 0:38, 1:04); a falling two-note tone
on DROPPED (0:54); a rising one on RESCUED (1:11); soft tones as the charts build; a closing chord at 1:43.

## Recording

1. Open the demo, make the window full screen, and click once so the browser allows sound.
2. Press **H** to hide the controls and cursor, then **Space** to play from the start.
3. Record the screen with system audio, for example Windows Game Bar (**Win + Alt + R**) or OBS
   with "Desktop Audio" on. If you narrate yourself, record your microphone as well.
4. Trim the first and last second and check the length is under 2:00 before uploading.
5. Set the video link so anyone with it can view.

Numbers on screen come from the locked VoxelNeXt test results; the 1:30 and 1:36 lines are the exploratory
anchoring check, which the chart labels as exploratory.

## Two-minute cut of the extended demo

**Rendered video:** [renders/short.mp4](../renders/short.mp4) (1:57, 1920×1080, 30 fps, H.264 + AAC narration).
It was rendered frame by frame from `demo/short.html` by `scripts/render_demo_video.py` (on the `video-renderer`
branch), so it needs no screen recording. The browser sound effects are not in the file; only the narration is.

[demo/short.html](../demo/short.html) (1:57) plays the extended story through a time warp: each narrated section
runs at 1.2 to 1.5x, and the stretches between sections fast-forward in short bridges whose speed eases in and
out, so the 3D scene never jumps. It covers the failure, both fixes, LMD-lite and the scoreboard. One narration
line per section (clips in `demo/audio_short/`, made with `python scripts/make_demo_voice.py --set short`). The
spoken text spells LiDAR "lidar", VoxelNeXt "Voxel Next" and LMD-lite "L M D light" for pronunciation.

| Time | Say |
| --- | --- |
| 0:00 | "When the lidar gets cheaper, what should a self-driving car still trust?" |
| 0:06 | "A sixty-four line lidar, and a frozen Voxel Next detector that boxes every car." |
| 0:15 | "Swap in a cheap sixteen-line sensor, and three of every four laser rings vanish." |
| 0:23 | "This real car drops from over a thousand points to ninety-four. The detector is still sure." |
| 0:32 | "My monitor expected about eight hundred points, sees ninety-four, calls it a false positive, and drops a real car." |
| 0:42 | "Far cars are expected to be sparse, so this one gets rescued." |
| 0:51 | "Across the test set: a hundred and eighteen real cars lost, sixty rescued. Normal was learned on clean scans only." |
| 1:02 | "Fix one: learn normal at every density. Car A is kept, and extra errors fall from six points to one point six." |
| 1:15 | "Fix two: also train on sparse scans. Now it rescues more real cars than it loses." |
| 1:26 | "Against L M D light, the same features without relative support: it helps on clean scans, but at sixteen lines L M D light never broke, and it matches the best fix." |
| 1:41 | "The honest result: relative support helps on clean data, but under sparse lidar it adds little over L M D light." |
| 1:51 | "A trust signal is only as good as its definition of normal." |
