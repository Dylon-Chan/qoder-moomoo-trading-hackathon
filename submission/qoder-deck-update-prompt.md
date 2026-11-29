# Follow-up prompt for Qoder: update the deck's failure story

Paste everything inside the fence into the same Qoder Desktop workspace that generated `submission/deck/index.html`.

```text
Update the existing deck at submission/deck/index.html. Do not rebuild it from scratch. Keep the layout, styles, navigation and every slide not named below.

Re-read submission/presentation-script.md and submission/facts.md first. Both changed: the 20 Nov failure is now explained as the Qoder account running out of credits, and the weekend loss as NVIDIA reinstating Jensen Huang before Monday's open.

Apply these changes so the deck matches presentation-script.md exactly:
1. Slide 2: replace the speaker note with the new "Say" text.
2. Slide 9: the video is now 2 minutes 32 seconds. Update the caption. The new file is already at submission/deck/assets/dashboard-demo.mp4. Regenerate the poster frame from it.
3. Slide 10: replace the speaker note with the new "Say" text.
4. Slide 13: replace the six failures with the six in the script, in the same order. The first is now "Credits ran out, three times." and the second "The missed 20 Nov flatten met the Huang news." The old "Missed flatten on 20 Nov." and "Scheduled sessions stopped starting." items are gone. Replace the speaker note.
5. Slide 14: "Budget credits like risk." moves to the top with the new body text. The other five follow in the script's order.

Rules from the original prompt still apply: numbers verbatim from facts.md or presentation-script.md, slide 13 complete and plain, at most 6 bullets per slide, no secrets.

When done, step through slides 2, 9, 10, 13 and 14 in a browser, confirm the video plays, and list any number on those slides that you could not find verbatim in the two files.
```
