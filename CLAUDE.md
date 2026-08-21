# MOFI AI — Social Media Automation Project

This folder is the handoff package from a Cowork session that scoped out a
Facebook/Instagram automation workflow for MOFI AI (AI consulting + training,
mofiai.com). Read this file first — it explains what's done, what's blocked,
and what to do next.

## What MOFI AI is

AI consulting + services/training for business owners and working
professionals who want to learn/use AI. Primary CTA: **Book a Demo**.
Goal: drive sales/leads via daily Facebook + Instagram posting.
Full details in `brand-guide.md` — read that before generating any content,
it defines voice, visual identity, content pillars, and language strategy.

Key thing to know up front: there are **two content tracks**.
- **Track A** — an existing, already-defined MOFI AI video host persona
  (21-year-old Indian male, Telugu-language spoken video, dark cinematic
  studio with blue/purple lighting). This comes from a separate Claude skill
  called `mofi-ai-video-prompt` that already existed in the user's account —
  it was NOT created in this session, just discovered and referenced. If
  you have access to the user's synced skills, search for it.
- **Track B** — a new corporate visual identity created in this session
  (no fixed character, navy/charcoal + electric blue/violet palette) for
  lead-gen posts. `reference-images/person-headshot.jpg` is the real
  person meant to represent Track B (a consultant/founder photo the user
  uploaded) — see `fal-ai-generation-prompts.md` for how it's being used.

Captions/on-screen text: English. Spoken video: Telugu. See brand guide
section 5 for the full reasoning.

## Files in this folder

- `brand-guide.md` — positioning, voice, visual identity, content pillars,
  CTAs. Source of truth for anything content-related.
- `automation-workflow.md` — the intended end-to-end pipeline (plan →
  script → generate visuals/video → QA → schedule/post → analytics),
  mapped to specific Blotato MCP tool calls.
- `content-calendar.html` — a static, non-live 2-week preview calendar
  (Aug 21 – Sep 3, 2026) showing what would post daily. Open it in a
  browser; it's just a mockup, nothing is scheduled.
- `fal-ai-generation-prompts.md` — exact prompts/settings for the first
  demo batch: 2 images (corporate visuals using the reference photo) and
  1 video ("What is an AI Agent?" 10-sec reel).
- `reference-images/person-headshot.jpg` — the real photo to use as the
  visual reference for Track B image generation (nano-banana-pro/edit).

## Status: what's done vs. blocked

**Done:**
- Brand guide drafted and approved direction-wise by the user.
- Automation workflow designed.
- Demo content calendar built (view-only).
- Generation prompts written for the first demo batch.

**Blocked — needs a human/you to resolve:**

1. **Blotato account is on a free trial.** MCP calls (`blotato_get_user`,
   `blotato_list_accounts`, etc.) fail with "Free trial does not include
   MCP access." User needs to upgrade at my.blotato.com/settings/billing,
   and confirm a Facebook Page + Instagram Business account are connected
   inside Blotato before any real posting can happen.

2. **fal.ai could not be connected as an MCP server in the Cowork session
   this package came from.** Two things were tried and both failed:
   - `claude mcp add --transport http fal-ai https://mcp.fal.ai/mcp
     --header "Authorization: Bearer YOUR_FAL_KEY"` — this only configures
     a local Claude Code CLI project, it does NOT attach to a Cowork
     browser session (different tool-loading mechanism). **If you are
     running as Claude Code with shell access, this command should
     actually work for you** — try it for real, since Claude Code's MCP
     config is exactly what this command targets. If you have a live
     `FAL_KEY` from the user, this is the fastest path — try it first.
   - Adding fal.ai as a custom connector via Claude.ai's Settings →
     Connectors UI failed with an OAuth sign-in error (reference
     `ofid_5557c9e873747ffa`) — fal's MCP server expects a plain Bearer
     token, not a full OAuth handshake, so the connector wizard's
     auto-discovery likely mismatched. Not applicable to a CLI session
     with `claude mcp add`.
   - Direct REST calls to fal.ai (`queue.fal.run`, `api.fal.ai`) from the
     Cowork sandbox's bash tool failed at the network level (connection
     refused/timeout, confirmed even with sandbox restrictions disabled)
     — that sandbox has a domain allowlist that doesn't include fal.ai.
     **This restriction is specific to that Cowork sandbox** — a normal
     Claude Code session on the user's own machine should have normal
     network access and won't hit this.

   **Practical recommendation if you're Claude Code with real network
   access:** just try `claude mcp add` with the user's real `FAL_KEY`
   (ask them for it if not provided), or make direct REST calls to
   `https://queue.fal.run/{model-id}` with header
   `Authorization: Key <FAL_KEY>` — both should work fine outside the
   Cowork sandbox. Use the exact prompts in `fal-ai-generation-prompts.md`.

## Suggested next steps (in order)

1. Get the user's `FAL_KEY` if not already available, and generate the
   demo batch from `fal-ai-generation-prompts.md` (2 images + 1 video).
2. Confirm Blotato is upgraded and FB/Instagram accounts are connected;
   run `blotato_list_accounts` to get real account/page IDs.
3. Post the demo assets manually via `blotato_create_post` once both are
   ready, to validate the pipeline end-to-end.
4. Set up `blotato_create_automation` (or a scheduled task) for the
   recurring daily pipeline once the manual run looks good.
5. Turn `content-calendar.html` into something backed by real scheduled/
   posted data if the user wants an ongoing live view, rather than the
   current static mockup.

## Model reference (fal.ai)

- Images: `fal-ai/nano-banana-pro/edit` — needs `prompt` + `image_urls`
  (array; can be a public URL or a base64 `data:image/...;base64,...`
  string for small files).
- Video: `fal-ai/ltx-2.3-22b/text-to-video` — needs `prompt`; optional
  `video_size`, `fps`, `num_frames`, `generate_audio`.
- Auth header: `Authorization: Key YOUR_FAL_KEY`
- Submit: `POST https://queue.fal.run/{model-id}`, poll
  `GET https://queue.fal.run/{model-id}/requests/{request_id}/status`,
  fetch result `GET https://queue.fal.run/{model-id}/requests/{request_id}`.
