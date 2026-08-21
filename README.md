# MOFI AI — Social Content Automation

An end-to-end demo of an AI-driven social media content pipeline: plan daily
topics → generate on-brand images/video with [fal.ai](https://fal.ai) →
publish to Instagram and LinkedIn with [Upload-Post](https://upload-post.com)
— wrapped in a small realtime dashboard and a reusable Claude Code skill.

## What's here

- **`dashboard/`** — a small Node/Express + vanilla HTML/CSS/JS dashboard.
  Shows a day-by-day content planning grid (topics for 2 images + 1 video per
  day, with a "Generate" action) and a live "Post" flow that streams progress
  via Server-Sent Events while it publishes to Instagram (Reel + Carousel)
  and LinkedIn.
- **`.claude/skills/mofi-content-automation/`** — a
  [Claude Code](https://claude.com/claude-code) project skill that packages
  the same generate/post workflow as reusable scripts (`generate_day.py`,
  `post_day.py`), so it can be invoked directly or wired into a scheduled
  agent.
- **`brand-guide.md`**, **`automation-workflow.md`**, **`content-calendar.html`**
  — the planning artifacts behind the pipeline: brand voice/visual identity,
  the intended end-to-end workflow, and a static content calendar mockup.
- **`fal-ai-generation-prompts.md`** — example prompts and settings for the
  image/video generation step.

## Stack

- **Generation:** fal.ai (`nano-banana-pro/edit` for images,
  `ltx-2.3-22b/text-to-video` for video), called via its queue REST API.
- **Publishing:** Upload-Post's REST API (`/api/upload`,
  `/api/upload_photos`), supporting Instagram, LinkedIn, and 20+ other
  platforms.
- **Dashboard:** Node.js + Express backend, plain HTML/CSS/JS frontend, no
  build step.

## Running the dashboard

```bash
cd dashboard
npm install
cp .env.example .env   # fill in your own API keys
npm start
```

Then open `http://localhost:5177`.

## Using the Claude Code skill

With this repo open in [Claude Code](https://claude.com/claude-code):

```bash
python .claude/skills/mofi-content-automation/scripts/generate_day.py 2 \
  --img1 "Practical AI tip for small business owners" \
  --img2 "Quote card about AI adoption" \
  --video "How AI agents automate repetitive tasks"

python .claude/skills/mofi-content-automation/scripts/post_day.py 2
```

Both scripts read credentials from `dashboard/.env` — see
`.claude/skills/mofi-content-automation/SKILL.md` for the full workflow
description and known gotchas.

## Configuration

Copy `dashboard/.env.example` to `dashboard/.env` and fill in:

| Variable | Description |
|---|---|
| `FAL_KEY` | fal.ai API key — [fal.ai/dashboard/keys](https://fal.ai/dashboard/keys) |
| `UPLOAD_POST_API_KEY` | Upload-Post API key — app.upload-post.com → API Keys |
| `UPLOAD_POST_PROFILE` | Your Upload-Post profile username |
| `PORT` | Local port for the dashboard server (default `5177`) |

**Never commit `.env`** — it's gitignored by default.

## Note on media assets

This repo intentionally excludes the reference headshot and the day-1
generated images/video, since they depict a real person's likeness. Bring
your own reference photo and generated assets when running this yourself.

## License

MIT — see [LICENSE](LICENSE).
