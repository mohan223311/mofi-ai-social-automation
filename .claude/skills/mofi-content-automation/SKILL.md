---
name: mofi-content-automation
description: Generate a day's MOFI AI social content (2 images + 1 video via fal.ai, on-brand navy/blue/violet corporate style with the reference headshot) and/or post an already-generated day's assets to Instagram (Reel + Carousel) and LinkedIn via Upload-Post. Use this whenever the user asks to generate content for a specific day of the MOFI AI content calendar, wants to post/publish a day's assets to Instagram or LinkedIn, mentions "day N" content in this project, or wants to run/extend the daily content pipeline — including for a scheduled/cron agent that should do this unattended. Scoped to the mofi-ai-social-automation project.
---

# MOFI AI Content Automation

Turns a day's topics into published social posts, in two independent steps:
**generate** (fal.ai → images + video) and **post** (Upload-Post → Instagram +
LinkedIn). Keep them separate — a user (or a scheduled agent) might generate
today's assets and review them before deciding to post, or might re-post an
already-generated day without regenerating.

This exists because both integrations required real trial-and-error to get
working correctly in this project (wrong enum values, JSON-escaping bugs in
naive shell curl calls, etc.) — the scripts below already have those fixes
baked in. Reach for them instead of hand-rolling new API calls.

## Prerequisites

Both scripts read credentials from `dashboard/.env` (project root), same file
`dashboard/server.js` uses — `FAL_KEY`, `UPLOAD_POST_API_KEY`,
`UPLOAD_POST_PROFILE`. Never hardcode keys in prompts, scripts, or output;
if `.env` is missing the scripts fail loudly telling you what's needed.

If the `fal-ai` and `upload-post` MCP servers are connected in this session
(check with the MCP tool list — they're registered in this project's Claude
Code config), you can use their native MCP tools directly instead of the
scripts below for one-off exploratory calls (e.g. checking connected social
accounts). The scripts are the reliable path for the actual generate/post
workflow, especially inside scheduled/unattended runs where MCP tools may not
be loaded — prefer them for that.

## Generate a day's content

```bash
cd .claude/skills/mofi-content-automation/scripts
python generate_day.py <day_number> --img1 "<topic>" --img2 "<topic>" --video "<topic>"
```

Example:
```bash
python generate_day.py 2 \
  --img1 "Practical AI tip for small business owners" \
  --img2 "Quote card about AI adoption in 2026" \
  --video "How AI agents automate repetitive tasks"
```

What it does:
- Wraps each topic in the same brand-style prompt scaffolding used for Day 1
  (navy/charcoal background, electric blue + violet glow, reference headshot
  identity-locked via `reference-images/person-headshot.jpg`).
- Submits all 3 jobs to fal.ai (`nano-banana-pro/edit` for images,
  `ltx-2.3-22b/text-to-video` for video), polls until each completes, and
  downloads results into a new `day <N>/` folder at the project root —
  `image1_0.png`, `image2_0.png`, `video.mp4` — matching the existing
  `day 1/` layout exactly.
- Takes several minutes; the video job is the slow one. Prints progress as
  each job's status changes.

**Known gotcha already fixed in the script:** the video model's `video_size`
only accepts `square_hd`, `square`, `portrait_4_3`, `portrait_16_9`,
`landscape_4_3`, `landscape_16_9` — NOT `portrait_9_16`, which the fal API
accepts at submit time but then fails validation and silently reports
`COMPLETED` with an error body instead of a real result. If you're ever
extending this script, don't reintroduce that value.

## Post a day's assets

```bash
cd .claude/skills/mofi-content-automation/scripts
python post_day.py <day_number>
```

Example: `python post_day.py 1` posts the existing `day 1/` assets.

What it does, in order (same flow as the dashboard's Post button in
`dashboard/server.js`):
1. `video.mp4` → Instagram as a Reel
2. `image1_0.png` + `image2_0.png` → Instagram as a Carousel (2-photo post)
3. `image1_0.png` → LinkedIn as a single image

Requires the day's folder (`day <N>/`) to already contain all three files —
run `generate_day.py` first if it doesn't. Exits non-zero if the folder or
any file is missing, or if any of the 3 posts fails, and prints which step(s)
failed so it's clear what to retry.

**Known gotcha already fixed in the script:** building multipart form
requests by hand-escaping quotes in a shell `curl -d` command is fragile —
an em-dash or apostrophe in a topic/caption can silently corrupt the JSON and
fal/Upload-Post will accept the malformed request but fail internally while
still reporting a misleading success-looking status. `common.py`'s
`_multipart_request` builds the request body directly in Python instead of
shelling out, which sidesteps this entirely. Don't rewrite this as a curl
one-liner.

## Verifying connected accounts

Before posting to a platform for the first time in a session, it's worth
confirming which accounts Upload-Post actually has connected — the account
name might be a placeholder/test account rather than the real MOFI AI
business account:

```python
import common
common.load_env()
print(common.list_connected_accounts())
```

## Extending to a scheduled/cron pipeline

Both scripts are plain CLI tools with clear exit codes (0 = success, non-zero
= failure with a printed reason), so they're safe to call from a cron-style
scheduled agent: generate day N's content in the morning, optionally gate
posting on a human review step, then post. If wiring this into `/schedule`
or a cron job, keep generate and post as separate scheduled steps rather than
chaining them in one script — that preserves the option of a
review-before-posting gate, which is deliberate given these post live to
real social accounts.
