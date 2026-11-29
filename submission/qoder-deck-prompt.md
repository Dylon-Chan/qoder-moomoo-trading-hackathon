# One-shot prompt for Qoder

Open this repo as the workspace in Qoder Desktop. Fill `[REPO_URL]` and `[YOUR NAME]` below, then paste everything inside the fence.

```text
Build the presentation deck for my Moomoo x Qoder AI Trading Agent Challenge submission.

Read these files in full first. They are the only source of content:
- submission/presentation-script.md: 16 slides, each with on-screen content and a "Say" speaker note
- submission/facts.md: every number, with its as-of date
- docs/architecture.png: the architecture diagram
- submission/demo/dashboard-demo.mp4: a 2 minute 32 second narrated demo of the dashboard

Placeholders to substitute everywhere they appear:
- [REPO_URL] = <fill in>
- [YOUR NAME] = <fill in>

Output:
1. A single self-contained HTML slide deck at submission/deck/index.html. Copy the video and the diagram into submission/deck/assets/ and reference them by relative path, so the folder works when zipped or hosted on Qoder Sites.
2. One slide per section of presentation-script.md, in the same order, 16 slides, 16:9.
3. Put each "Say" text in that slide's speaker notes, visible with the N key. Never put it on the slide.
4. Keyboard navigation with the arrow keys, a slide counter, and a print stylesheet so I can export a PDF with one slide per page.
5. Slide 9 embeds the video with controls, preload="metadata", no autoplay, and a poster frame.
6. Slide 10 draws the equity line chart from the session closes in facts.md as an inline SVG, with the 23 Nov weekend gap visible and the $90,000 kill-switch line marked. Use no chart library from a CDN.

Content rules:
- Use only numbers that appear in facts.md or presentation-script.md, verbatim. Do not recompute, round differently, extrapolate or invent any figure, trade, quote or claim.
- Keep slide 13, "What failed and why", complete and plain. Do not soften it.
- Do not claim Slack or any notification channel. None was built.
- Include no tokens, API keys, vault ids, account ids or the contents of .env or .qoder-ids.json.
- Sentence case headings. No emojis. No marketing adjectives. One idea per bullet. At most 6 bullets per slide. Tables keep the columns given in the script.

Visual style:
- Dark theme to match the dashboard in the video. Background #141414, text #f2f2f2, secondary text #8a8a8a, one accent #4f8cff. Losses in a muted red, gains in a muted green.
- A clean sans-serif for text and a monospace font for numbers, both from system fonts.
- Generous whitespace. The number on each results slide is the largest element.
- Small footer on every slide: "Moomoo x Qoder AI Trading Agent Challenge 2026 · [YOUR NAME] · Paper trading only".

When done:
- Open the deck in a browser, step through all 16 slides, and confirm the video plays and every image loads.
- List any number on the slides that you could not find verbatim in facts.md or presentation-script.md. The list should be empty.
- Tell me the path to the deck and how to export the PDF.
```
