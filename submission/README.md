# Submission

Deadline: 30 Nov 2026, 11:59 PM SGT, through the submission link on the Luma event page (https://luma.com/oezyv35j).

## What is here

| Path | What it is |
|---|---|
| `facts.md` | Every number, with its source and as-of time |
| `presentation-script.md` | 16 slides with speaker notes, ordered by the judging rubric |
| `qoder-deck-prompt.md` | One prompt for Qoder Desktop that builds the deck in `deck/` |
| `qoder-deck-update-prompt.md` | Follow-up prompt that moves the generated deck to the credits and Huang story |
| `demo/dashboard-demo.mp4` | Narrated dashboard demo, 2:32, 1080p, SDR |
| `demo/narration.json`, `demo/build_demo.py` | Narration text and the script that rebuilds the video |
| `evidence/decisions.csv` | The decision log: 4,706 lines, every agent decision including rejections |
| `evidence/trades.csv` | 24 trades with entry and exit fills, order ids, stops, P&L and exit reasons |
| `evidence/equity_days.csv`, `evidence/metrics.json` | Equity by session and the recomputed metrics |
| `evidence/memory-store/` | The Qoder Memory Store as of 28 Nov, with the account id masked |
| `evidence/build_evidence.py` | Rebuilds the evidence folder from the dashboard's synced data |

Rebuild the demo:

```bash
uv run --no-project --python 3.12 --with pillow python submission/demo/build_demo.py
```

Rebuild the evidence after `pnpm build && pnpm export` in the dashboard repo:

```bash
uv run --no-project --python 3.12 python submission/evidence/build_evidence.py ../trading-hackathon-dashboard
```

## Checklist

Required by the handbook:

- [x] Final equity $95,221.63 (−4.78%), read through the Moomoo MCP on 29 Nov.
- [ ] Close DE and INSM, or say in the talk that they were still open at settlement.
- [ ] Generate the deck in Qoder Desktop with `qoder-deck-prompt.md`. The deck must be Qoder-generated.
- [ ] Give the judges a readable link to the deck. Host `deck/` on Qoder Sites, or export a PDF.
- [ ] Give them the runnable agent package. Both GitHub repos are private, so make them public, add the organisers as collaborators, or upload a zip.
- [ ] Commit the risk changes that ran live from 23 Nov. `config/limits.json` (2% risk, 1.6x gross) and `config/strategy.json` (25% gap) are still uncommitted.
- [ ] Submit on Luma before 30 Nov 11:59 PM SGT.

A zip must leave out `.env`, `.qoder-ids.json`, the `.rollback-*` folders and `submission/demo/build/`.

Worth doing before you submit:

- [ ] Pause the 15 schedules in the Qoder console. They are still active and will fire on 30 Nov if sessions start working again. DE and INSM may also still be open in the account.
- [ ] Update `docs/open-questions.md`. It still says nothing has run and no dashboard exists.
- [ ] Decide whether `config/account.json` should stay in a public repo. It holds the paper account id.
