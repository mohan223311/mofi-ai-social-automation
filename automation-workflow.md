# MOFI AI — Social Automation Workflow (Blotato)
*Companion to the MOFI AI Brand Guide — August 2026*

---

## 1. Status Check (read this first)

Blotato is already connected as an MCP tool in this session, but calling it returned:

> "Free trial does not include MCP access. Upgrade to a paid plan at my.blotato.com/settings/billing"

**Nothing below can actually run until the Blotato account is on a paid plan.** Everything in this document is the design/plan — the moment the account is upgraded, I can execute it directly using the connected Blotato tools (no separate integration work needed).

Also needed before go-live:
- Facebook Page connected inside Blotato
- Instagram **Business/Creator** account connected inside Blotato (IG requires this, usually linked via the Facebook Page)

---

## 2. End-to-End Workflow

```
[1] Content Planning        →  [2] Script & Copy          →  [3] Visual/Video Generation
 (weekly, by pillar)             (per post, EN + TE)            (Blotato)
        ↓                              ↓                              ↓
[4] Quality Check            →  [5] Schedule & Publish     →  [6] Analytics & Feedback
 (brand voice check)              (Blotato, FB + IG)             (loop back to planning)
```

### Step 1 — Content Planning (weekly)
Pull from the 5 content pillars in the brand guide (Practical Tips, Case Studies, Thought Leadership, Direct CTA, Educational Explainers). Plan 7 days × 2 platforms in advance, tagging each post with its pillar and track (A = existing Telugu video host, B = new corporate graphic).

### Step 2 — Script & Copy Generation
- **Track A (video):** Telugu spoken script + English caption, following the same structure as the existing `mofi-ai-video-prompt` skill (hook → explain → CTA), but tightened toward business/consulting topics rather than general AI education.
- **Track B (graphic/corporate):** English headline + supporting caption, written in the "credible, clear, actionable" voice from the brand guide.
- Every post ends with one clear CTA (mostly "Book a Demo").

### Step 3 — Visual/Video Generation (Blotato)
- **Track A:** Generate the video externally per the existing skill's prompt structure, then upload via `blotato_create_presigned_upload_url` and attach to the post.
- **Track B:** Use `blotato_create_visual` (check `blotato_list_visual_templates` first for on-brand templates) to generate graphics/carousels in the corporate palette from the brand guide. Poll with `blotato_get_visual_status` until ready.

### Step 4 — Quality Check
Before scheduling, check each post against the brand guide: correct tone, one clear CTA, caption stands alone without audio, visual matches the assigned track's identity. (This mirrors what the `post-grader` skill in the Blotato skills repo does — I can replicate that check manually since that specific plugin isn't installable in this environment.)

### Step 5 — Schedule & Publish (Blotato)
- `blotato_list_accounts` → confirm Facebook Page ID + Instagram account ID.
- `blotato_create_post` → create the post with the generated visual/video, caption, and target account(s).
- For the daily cadence, `blotato_create_automation` (with `blotato_update_automation` to adjust later) can handle recurring scheduling rather than creating each post manually.
- `blotato_get_post_status` / `blotato_list_posts` → confirm publish success.

### Step 6 — Analytics & Feedback
- `blotato_get_post_analytics` and `blotato_list_top_posts` weekly → see which pillar/track performs best.
- `blotato_get_automation_analytics` → track the automation's overall output/performance.
- Feed results back into Step 1's pillar weighting (e.g., if case studies outperform tips, shift the mix).

---

## 3. What I need from you to go live

1. Confirm the Blotato account is upgraded to a plan with MCP access.
2. Confirm Facebook Page and Instagram Business account are connected in Blotato.
3. Give the go-ahead to run `blotato_list_accounts` so I can pull the exact account/page IDs and start building the first week of posts.

Once those are in place, I can move straight into generating and scheduling actual posts using the brand guide as the source of truth.
