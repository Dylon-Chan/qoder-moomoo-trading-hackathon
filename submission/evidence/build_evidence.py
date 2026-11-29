"""Write the submission's decision log, fills and equity from the dashboard's synced data.

Run from the repo root after `pnpm export` in the dashboard repo:
    uv run --no-project --python 3.12 python submission/evidence/build_evidence.py ../trading-hackathon-dashboard

Reads the dashboard's Memory Store cache (.cache/qoder/v1/memory) and its exported
document (dist/site/data). Masks the paper account id everywhere it appears.
"""

import csv
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ET = ZoneInfo("America/New_York")
# Competition virtual fees for stocks: $0.99 platform fee per order, and on the sell
# side $0.000166 per share capped at $8.30. A round trip has two orders and one sell.
PLATFORM_FEE, SELL_FEE_PER_SHARE, SELL_FEE_CAP = 0.99, 0.000166, 8.30


def summary(trades: list[dict]) -> dict:
    wins = [t["net"] for t in trades if t["net"] > 0]
    losses = [t["net"] for t in trades if t["net"] <= 0]
    return {
        "closed": len(trades),
        "winners": len(wins),
        "hit_rate": round(len(wins) / len(trades), 4) if trades else None,
        "average_win_usd": round(sum(wins) / len(wins), 2) if wins else None,
        "average_loss_usd": round(sum(losses) / len(losses), 2) if losses else None,
        "profit_factor": round(sum(wins) / -sum(losses), 3) if losses and sum(losses) else None,
        "net_pnl_usd": round(sum(t["net"] for t in trades), 2),
        "cumulative_r": round(sum(t["r"] for t in trades), 2),
        "expectancy_usd": round(sum(t["net"] for t in trades) / len(trades), 2) if trades else None,
    }


def et(ms: int | None) -> str:
    return datetime.fromtimestamp(ms / 1000, ET).strftime("%Y-%m-%d %H:%M:%S") if ms else ""


def text(value) -> str:
    return value.get("untrusted", "") if isinstance(value, dict) else ("" if value is None else str(value))


def main() -> None:
    dashboard = Path(sys.argv[1]).resolve()
    account = json.loads((REPO / "config/account.json").read_text())["account_id"]
    mask = lambda s: s.replace(account, "•" * (len(account) - 2) + account[-2:])

    cache = dashboard / ".cache/qoder/v1/memory"
    index = json.loads((cache / "index.json").read_text())
    store = HERE / "memory-store"
    for path, meta in sorted(index.items()):
        target = (store / path).resolve()
        if store.resolve() not in target.parents:
            sys.exit(f"refusing to write outside {store}: {path}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(mask((cache / "blobs" / f"{meta['id']}.{meta['sha256']}").read_text()))

    data = dashboard / "dist/site/data"
    doc = json.loads((data / "dashboard.json").read_text())
    features = doc["features"]

    closed = []
    with open(HERE / "trades.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["trade_id", "leg", "side", "ticker", "qty", "entry_et", "entry_price", "entry_order",
                    "exit_et", "exit_price", "exit_order", "stop", "risk_usd", "gross_pnl_usd", "fees_usd", "net_pnl_usd", "r", "exit_reason"])
        for t in sorted(features["trades"]["view"]["rows"], key=lambda r: r["entry"]["at"]):
            x = t["exit"] or {}
            pnl = [""] * 4
            if x:
                sign = 1 if t["side"] == "long" else -1
                gross = sign * t["qty"] * (x["price"] - t["entry"]["price"])
                fees = 2 * PLATFORM_FEE + min(SELL_FEE_PER_SHARE * t["qty"], SELL_FEE_CAP)
                net = gross - fees
                pnl = [round(gross, 2), round(fees, 2), round(net, 2), round(net / t["riskUsd"], 2)]
                closed.append({"leg": t["leg"], "net": net, "r": net / t["riskUsd"]})
            w.writerow([t["id"], t["leg"], t["side"], t["ticker"], t["qty"], et(t["entry"]["at"]), t["entry"]["price"],
                        t["entry"]["orderId"], et(x.get("at")), x.get("price", ""), x.get("orderId", ""), t["stopPrice"],
                        round(t["riskUsd"], 2), *pnl, mask(text(t["exitReason"]))])

    with open(HERE / "decisions.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["time_et", "agent", "action", "leg", "ticker", "cycle", "reason", "source"])
        for day in sorted((data / "decisions").glob("*.json")):
            for r in sorted(json.loads(day.read_text())["rows"], key=lambda r: r["at"]):
                w.writerow([et(r["at"]), r["agent"], r["action"], r["leg"] or "", r["ticker"] or "", r["cycleId"] or "",
                            mask(text(r["reason"])), r["id"]])

    with open(HERE / "equity_days.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "open", "close_or_last", "samples"])
        for d in features["equity"]["view"]["days"]:
            last = d["close"] if d["close"] is not None else (d["samples"][-1]["equity"] if d["samples"] else "")
            w.writerow([d["date"], d["open"], last, len(d["samples"])])

    view = features["metrics"]["view"]
    (HERE / "metrics.json").write_text(json.dumps({
        "synced_at_et": et(doc["generatedAt"]),
        "trades_from_fills": {"all": summary(closed), **{leg: summary([c for c in closed if c["leg"] == leg])
                                                        for leg in sorted({c["leg"] for c in closed})}},
        "equity_metrics_to_24_nov": {k: view[k] for k in ("sessions", "cumulativeReturn", "maxDrawdown", "worstDay", "sharpe")},
        "credits": {k: v for k, v in features["credits"]["view"].items() if k != "byDay"},
        "dashboard_issues": doc["issues"],
    }, indent=2, default=str))

    files = sum(1 for p in store.rglob("*") if p.is_file())
    print(f"memory-store: {files} files; trades.csv, decisions.csv, equity_days.csv, metrics.json written")


if __name__ == "__main__":
    main()
