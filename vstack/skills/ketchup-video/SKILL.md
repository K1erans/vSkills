---
name: ketchup-video
description: Catch the user up with a short subtitled video of slides, covering this chat since their last message or a vstack run, with every call waiting on them as text under it. Wraps pstack's ketchup-video. Use for /vstack:ketchup-video.
disable-model-invocation: true
---

# Ketchup video

`VSTACK` is two folders above this file. `PSTACK` is `VSTACK/pstack`. Read `PSTACK/docs/harness/claude-code.md` and `VSTACK/reference/tiers.md` once per session.

Read `PSTACK/skills/ketchup-video/SKILL.md` and `PSTACK/skills/ketchup/SKILL.md`, and follow them with the changes below.

## Scope

- **Default:** this chat since the user's last message before `/vstack:ketchup-video`, as ketchup-video defines it.
- **A run** (the user names one, or this is a `/vstack:main` session whose run just finished): the run's story from `RUN/spec.md` to `RUN/final.md`. Draw from `COORDINATOR.md`, `contract.md`, the reports, and any screenshots, recordings or diffs the workers saved. Open Questions and unread Answers in `COORDINATOR.md` are the calls waiting on the user.

## Render

Writing and rendering outside the repo is the one exception to ketchup's read-only rule.

- Work in a temporary folder, such as the session scratchpad.
- Save the final video to `<videos>/<Project>/ketchup-<YYYYMMDD-HHMM>.mp4`, where `<Project>` is the repo's folder name. `<videos>` is the folder that a `videos:` line in `~/.claude/rules/vstack-prefs.md` names. Without that line, it is the user's own videos folder: `~/Movies` on macOS, `~/Videos` on Linux, and the Windows user's `Videos` folder under `/mnt/c/Users/` in WSL. Create the folder if it's missing.
- A pipeline that works where `rsvg-convert` and `ffmpeg` are installed: write each slide as a 1920×1080 SVG with the subtitle strip drawn inside it, convert with `rsvg-convert -w 1920 -h 1080 slide-N.svg -o slide-N.png`, then join with `ffmpeg`, using `-loop 1 -t <hold+fade>` per slide and `xfade` for the motion, encoding `libx264 -pix_fmt yuv420p`. Any other pipeline is fine if it meets ketchup-video's rules.
- Run ketchup-video's checks on the rendered file before you embed it: one frame per slide at chat size, and each hold measured against the words the slide adds.

## Reply

Follow ketchup-video's reply shape. Embed the video with Markdown image syntax and its absolute path, `![catch-up](<videos>/<Project>/ketchup-<stamp>.mp4)`, and give the path on the next line for harnesses that don't play it. End with the "Waiting on you" list, with run and Q ids for run Questions. When the user answers one, write it as a `> ` line under that item in `COORDINATOR.md` and append it to the run's `directives.md`.
