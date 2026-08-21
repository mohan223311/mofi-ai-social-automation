# fal.ai Generation Prompts — MOFI AI Demo Assets

These are ready-to-paste prompts for generating the first demo batch of visuals/video.
The fal.ai custom MCP connector could not be authenticated (OAuth registration failure,
reference `ofid_5557c9e873747ffa`), and this workspace's sandbox cannot reach fal.ai's
API directly (network allowlist restriction), so — for now — these are meant to be run
manually on fal.ai's own playground, or by a Claude Code session with real network access
and a working fal.ai MCP/API connection (see CLAUDE.md).

Reference photo to use for both images: `reference-images/person-headshot.jpg`

---

## Image 1 — "Book a Demo" corporate visual

**Model:** `fal-ai/nano-banana-pro/edit`
**Page:** https://fal.ai/models/fal-ai/nano-banana-pro/edit

**Prompt:**
```
Professional corporate promotional graphic. Keep the person's face and identity
exactly the same as the reference photo. Show him in a modern, minimal
tech-consulting office setting, wearing the same black suit and white shirt,
arms crossed confidently, softly lit with a deep navy background and subtle
electric blue and violet glowing accent lighting. Add clean bold white text
overlay at the bottom reading 'MOFI AI — Book a Demo' with a smaller subtitle
'AI Consulting & Training for Business Owners'. Sharp, high-end, minimalist
corporate design, 4K quality, professional photography look, no cartoonish
elements.
```

**Settings:** `image_urls`: [person-headshot.jpg] · `aspect_ratio`: 4:5 · `resolution`: 2K · `output_format`: png

---

## Image 2 — Quote card (Practical AI Tips pillar)

**Model:** `fal-ai/nano-banana-pro/edit`
**Page:** https://fal.ai/models/fal-ai/nano-banana-pro/edit

**Prompt:**
```
Professional corporate quote-card graphic. Keep the person's face and identity
exactly the same as the reference photo. Show him in the same suit, confident
half-smile, positioned to one side of the frame against a deep navy/charcoal
background with soft electric blue and violet glow. Add clean bold white
typography quote text: 'AI won't replace you. Someone using AI will.' with a
small MOFI AI logo wordmark in the corner. Minimalist, premium consulting-brand
aesthetic, 4K, professional photography look.
```

**Settings:** `image_urls`: [person-headshot.jpg] · `aspect_ratio`: 4:5 · `resolution`: 2K · `output_format`: png

---

## Video — "What is an AI Agent?" 10-second reel

**Model:** `fal-ai/ltx-2.3-22b/text-to-video`
**Page:** https://fal.ai/models/fal-ai/ltx-2.3-22b/text-to-video

**Prompt:**
```
A modern minimal dark tech studio background with soft blue and violet glowing
light strips, subtle floating holographic UI elements showing a simple diagram
of an 'AI Agent': a central node connecting to task icons — email, calendar,
chat bubble — animating in sequence one by one. Smooth slow camera push-in.
Bold minimal on-screen text appears near the end: 'What is an AI Agent?'
fading into a MOFI AI logo reveal. Cinematic cool color grade, 4K, abstract
explainer motion-graphics style, no people.
```

**Settings:** vertical/portrait `9:16` (for Reels) · duration ~10 seconds if available, otherwise trim after generation

---

## Notes for whoever runs these

- The nano-banana-pro/edit prompts are deliberately written to preserve the
  uploaded person's identity ("keep the face exactly the same as the reference
  photo") — check the output actually kept his likeness intact before using it.
- Auth for direct API calls (once network/connector access exists): header
  `Authorization: Key YOUR_FAL_KEY`, base `https://queue.fal.run/{model-id}`.
- Small local images (<~1MB, this headshot is 75KB) can be inlined as a
  base64 `data:image/jpeg;base64,...` string in `image_urls` instead of
  needing a separate upload step.
