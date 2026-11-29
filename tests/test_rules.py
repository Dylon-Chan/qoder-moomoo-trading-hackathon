import contextlib
import datetime
import io
import json
import pathlib
import sys
import tempfile
import types
import unittest
import unittest.mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
for skill in ("risk-check", "signal-rules", "journal", "scout"):
    sys.path.insert(0, str(ROOT / "skills" / skill / "scripts"))

import bar_close
import clock
import journal
import opening_history
import rank_candidates
import select_open
import risk_check
import signal_rules
import static_cache
import stop_check
import stops_from_orders

LIMITS = json.loads((ROOT / "config" / "limits.json").read_text())
STRATEGY = json.loads((ROOT / "config" / "strategy.json").read_text())


def account(**overrides):
    base = {"total_asset": 100_000, "day_start_equity": 100_000, "start_equity": 100_000,
            "orders_today": 0, "long_mv": 0, "short_mv": 0, "positions": []}
    return base | overrides


def proposal(**overrides):
    base = {"id": "orb-US.AAA", "leg": "orb", "symbol": "US.AAA", "side": "long",
            "entry_ref_price": 100.0, "stop_price": 98.5, "price": 100.0, "market_cap": 5e9}
    return base | overrides


def gate(proposals, now="10:00", kill=None, **account_overrides):
    signals = {"cycle_id": "c1", "proposals": proposals}
    return risk_check.run(signals, account(**account_overrides), LIMITS, kill or {"active": False}, now)


class RiskGate(unittest.TestCase):
    def test_position_cap_binds_before_the_risk_budget(self):
        ticket = gate([proposal()])["approved"][0]
        self.assertEqual(ticket["qty"], 380)
        self.assertLess(ticket["risk_usd"], 1000)
        self.assertEqual(ticket["limit_price"], 100.1)
        self.assertEqual(ticket["key"], "c1-US.AAA-orb")

    def test_wide_stop_is_sized_by_risk(self):
        ticket = gate([proposal(stop_price=90.0)])["approved"][0]
        self.assertEqual(ticket["qty"], 200)
        self.assertEqual(ticket["risk_usd"], 2000)

    def test_competition_cap_is_a_share_of_the_starting_balance(self):
        ticket = gate([proposal()], total_asset=110_000, day_start_equity=110_000)["approved"][0]
        self.assertEqual(ticket["notional_usd"], 40_000)

    def test_short_gets_a_limit_below_the_reference(self):
        ticket = gate([proposal(side="short", stop_price=101.5)])["approved"][0]
        self.assertEqual(ticket["limit_price"], 99.9)

    def test_kill_switch_rejects_everything(self):
        result = gate([proposal()], kill={"active": True, "reason": "manual"})
        self.assertEqual(result["approved"], [])
        self.assertIn("kill switch", result["halt"])

    def test_daily_loss_stop_rejects_everything(self):
        result = gate([proposal()], total_asset=96_900)
        self.assertEqual(result["halt"], "daily loss stop reached")

    def test_rejections_carry_a_reason(self):
        cases = {
            "outside the 09:45-14:00 ET entry window": dict(now="14:15"),
            "stop is on the wrong side of the entry": dict(proposals=[proposal(stop_price=101)]),
            "stop too close for 5-minute polling": dict(proposals=[proposal(stop_price=99.9)]),
            "market cap below USD 500M": dict(proposals=[proposal(market_cap=4e8)]),
            "price below the minimum": dict(proposals=[proposal(price=3.0)]),
            "already holding this symbol": dict(positions=[{"symbol": "US.AAA", "qty": 10, "cur_price": 100}]),
        }
        for reason, case in cases.items():
            proposals = case.pop("proposals", [proposal()])
            result = gate(proposals, **case)
            self.assertEqual(result["rejected"][0]["reason"], reason)

    def test_gross_exposure_cap_limits_later_tickets(self):
        many = [proposal(id=f"p{i}", symbol=f"US.S{i}") for i in range(8)]
        result = gate(many)
        self.assertEqual(len(result["approved"]), 5)
        self.assertEqual(sum(t["notional_usd"] for t in result["approved"]), 160_000)
        self.assertEqual(result["rejected"][0]["reason"], "size rounds to zero after the caps")

    def test_half_day_keeps_the_morning_cutoff_for_breakout_entries(self):
        signals = {"cycle_id": "c1", "proposals": [proposal()]}
        full = risk_check.run(signals, account(), LIMITS, {"active": False}, "12:15")
        half = risk_check.run(signals, account(), LIMITS, {"active": False}, "12:15", half_day=True)
        self.assertEqual(len(full["approved"]), 1)
        self.assertEqual(half["rejected"][0]["reason"], "outside the 09:45-11:30 ET entry window")

    def test_spy_leg_only_inside_its_window(self):
        spy = proposal(id="spy-close", leg="spy_close", symbol="US.SPY", market_cap=None, stop_price=99.7)
        self.assertEqual(len(gate([spy], now="15:31")["approved"]), 1)
        self.assertEqual(len(gate([spy], now="10:00")["approved"]), 0)


def watch(positions, plan, now="10:05", half_day=False, **account_overrides):
    return stop_check.run(account(positions=positions, **account_overrides), plan, LIMITS, now, half_day)


class Watchdog(unittest.TestCase):
    LONG = {"symbol": "US.AAA", "qty": 100, "cur_price": 98.0}

    def test_long_stop_hit_sells(self):
        result = watch([self.LONG], {"US.AAA": {"stop_price": 98.5}})
        self.assertEqual(result["closes"], [{"symbol": "US.AAA", "order_side": "sell", "qty": 100, "reason": "stop hit"}])

    def test_short_stop_hit_buys_back(self):
        short = {"symbol": "US.AAA", "qty": -50, "cur_price": 102.0}
        self.assertEqual(watch([short], {"US.AAA": {"stop_price": 101.5}})["closes"][0]["order_side"], "buy")

    def test_position_inside_its_stop_is_left_alone(self):
        self.assertEqual(watch([self.LONG], {"US.AAA": {"stop_price": 97.0}})["closes"], [])

    def test_position_without_a_stop_is_closed(self):
        self.assertEqual(watch([self.LONG], {})["closes"][0]["reason"], "no stop on file for this position")

    def test_no_close_is_sent_before_the_open(self):
        result = watch([self.LONG], {}, now="09:05")
        self.assertEqual(result["closes"], [])
        self.assertFalse(result["cancel_open_orders"])
        self.assertEqual(result["deferred_closes"][0]["reason"], "no stop on file for this position")

    def test_carried_position_is_closed_at_the_open(self):
        result = watch([self.LONG], {}, now="09:30")
        self.assertEqual(result["closes"], [{"symbol": "US.AAA", "order_side": "sell", "qty": 100,
                                             "reason": "no stop on file for this position"}])

    def test_kill_switch_is_still_set_before_the_open(self):
        result = watch([self.LONG], {}, now="09:05", total_asset=80000.0)
        self.assertTrue(result["set_kill_switch"])
        self.assertEqual(result["closes"], [])

    def test_flatten_time_closes_everything(self):
        plan = {"US.AAA": {"stop_price": 90.0}}
        self.assertEqual(watch([self.LONG], plan, now="15:50")["halt"], "end-of-day flatten")
        self.assertIsNone(watch([self.LONG], plan, now="13:00")["halt"])
        self.assertEqual(watch([self.LONG], plan, now="12:50", half_day=True)["halt"], "end-of-day flatten")

    def test_drawdown_sets_the_kill_switch(self):
        result = watch([self.LONG], {"US.AAA": {"stop_price": 90.0}}, total_asset=89_900)
        self.assertTrue(result["set_kill_switch"])
        self.assertEqual(len(result["closes"]), 1)

    def test_vwap_exit_fires_in_the_first_ten_minutes_of_each_half_hour(self):
        position = self.LONG | {"vwap": 99.0}
        plan = {"US.AAA": {"stop_price": 90.0, "vwap_exit": True}}
        for now in ("10:00", "10:03", "10:30", "10:31"):
            self.assertEqual(watch([position], plan, now=now)["closes"][0]["reason"],
                             "price crossed VWAP against the position", now)
        for now in ("10:15", "10:45"):
            self.assertEqual(watch([position], plan, now=now)["closes"], [], now)


class StopsFromOrders(unittest.TestCase):
    ENTRY = {"symbol": "NVDA", "text": "2026-11-18T10:00-US.NVDA-orb stop=146.30 vwap=1", "side": 1, "status": 6}

    def test_recovers_stop_and_vwap_from_entry_text(self):
        plan = stops_from_orders.run([self.ENTRY], {})
        self.assertEqual(plan, {"US.NVDA": {"stop_price": 146.30, "vwap_exit": True}})

    def test_spy_close_leg_carries_vwap_false(self):
        order = {"symbol": "SPY", "text": "c-US.SPY-spy_close stop=599.70 vwap=0"}
        self.assertEqual(stops_from_orders.run([order], {})["US.SPY"], {"stop_price": 599.70, "vwap_exit": False})

    def test_plan_file_wins_over_order_text(self):
        plan = {"US.NVDA": {"stop_price": 145.0, "vwap_exit": True}}
        self.assertEqual(stops_from_orders.run([self.ENTRY], plan)["US.NVDA"]["stop_price"], 145.0)

    def test_order_text_fills_a_symbol_missing_from_the_plan(self):
        plan = {"US.AAA": {"stop_price": 98.5, "vwap_exit": True}}
        result = stops_from_orders.run([self.ENTRY], plan)
        self.assertEqual(set(result), {"US.AAA", "US.NVDA"})

    def test_close_orders_without_a_stop_are_ignored(self):
        close = {"symbol": "NVDA", "text": "wd-2026-11-18-US.NVDA-1030", "side": 2}
        self.assertEqual(stops_from_orders.run([close], {}), {})

    def test_accepts_the_full_tool_result_shape(self):
        result = {"ret_code": 0, "data": {"orders": [self.ENTRY]}}
        self.assertEqual(stops_from_orders.run(result, {}), {"US.NVDA": {"stop_price": 146.30, "vwap_exit": True}})

    def test_recovered_stop_drives_the_watchdog(self):
        plan = stops_from_orders.run([self.ENTRY], {})
        position = {"symbol": "US.NVDA", "qty": 100, "cur_price": 146.0}
        result = stop_check.run(account(positions=[position]), plan, LIMITS, "10:05", False)
        self.assertEqual(result["closes"][0]["reason"], "stop hit")


def stock(**overrides):
    daily = [{"high": 102, "low": 98, "close": 100, "volume": 5_000_000} for _ in range(15)]
    base = {"market_cap": 5e9, "prev_close": 100.0, "last": 103.2, "day_volume": 2_000_000,
            "day_turnover": 2_000_000 * 102.5,
            "opening_bar": {"open": 101.0, "high": 103.0, "low": 100.8, "close": 102.8, "volume": 600_000},
            "daily_bars": daily}
    return base | overrides


def signals(symbols=None, spy=None, half_day=False, entered=()):
    market = {"cycle_id": "c1", "half_day": half_day, "symbols": symbols or {}}
    if spy:
        market["spy"] = spy
    return signal_rules.run(market, STRATEGY, entered)


class EntryRules(unittest.TestCase):
    def test_breakout_above_range_and_vwap_proposes_a_long(self):
        result = signals({"US.AAA": stock()})
        p = result["proposals"][0]
        self.assertEqual((p["side"], p["leg"]), ("long", "orb"))
        self.assertEqual(p["stop_price"], 101.2)

    def test_bearish_opening_bar_proposes_a_short(self):
        bar = {"open": 99.0, "high": 99.2, "low": 97.0, "close": 97.3, "volume": 600_000}
        result = signals({"US.AAA": stock(opening_bar=bar, last=96.8, day_turnover=2_000_000 * 97.5)})
        self.assertEqual(result["proposals"][0]["side"], "short")

    def test_skips_carry_a_reason(self):
        cases = {
            "no breakout yet": stock(last=102.5),
            "price on the wrong side of VWAP": stock(day_turnover=2_000_000 * 104.0),
            "price already too far past the range": stock(last=106.0, day_turnover=2_000_000 * 103.0),
            "opening bar is a doji": stock(opening_bar={"open": 101, "high": 103, "low": 100, "close": 101, "volume": 600_000}),
            "relative volume below the threshold": stock(opening_bar={"open": 101, "high": 103, "low": 100.8, "close": 102.8, "volume": 100_000}),
            "opening gap too large": stock(prev_close=80.0),
            "market cap below USD 500M": stock(market_cap=3e8),
        }
        for reason, data in cases.items():
            result = signals({"US.AAA": data})
            self.assertEqual(result["proposals"], [], reason)
            self.assertEqual(result["skipped"][0]["reason"], reason)

    def test_a_no_breakout_skip_shows_the_price_against_the_level(self):
        skipped = signals({"US.AAA": stock(last=102.5, quote_time=1795015858245)})["skipped"][0]
        self.assertEqual(skipped["reason"], "no breakout yet")
        self.assertEqual({k: skipped["evidence"][k] for k in ("side", "last", "breakout_level", "beyond", "quote_time")},
                         {"side": "long", "last": 102.5, "breakout_level": 103.0, "beyond": -0.5, "quote_time": 1795015858245})

    def test_a_short_skip_measures_from_the_range_low(self):
        bar = {"open": 99.0, "high": 99.2, "low": 97.0, "close": 97.3, "volume": 600_000}
        evidence = signals({"US.AAA": stock(opening_bar=bar, last=97.4)})["skipped"][0]["evidence"]
        self.assertEqual((evidence["side"], evidence["breakout_level"], evidence["beyond"]), ("short", 97.0, -0.4))

    def test_a_relative_volume_skip_shows_the_score_and_threshold(self):
        quiet = stock(opening_volume_history=[900_000] * 14)
        evidence = signals({"US.AAA": quiet})["skipped"][0]["evidence"]
        self.assertEqual((evidence["relative_volume"], evidence["threshold"], evidence["method"]), (0.67, 1.0, "exact"))

    def test_a_spy_skip_shows_both_returns(self):
        evidence = signals(spy={"prev_close": 730.2, "price_1000": 736.25, "last": 716.48})["skipped"][0]["evidence"]
        self.assertGreater(evidence["first_half_hour_return"], 0)
        self.assertLess(evidence["rest_of_day_return"], 0)

    def test_every_skip_is_journaled_with_its_evidence(self):
        result = signals({"US.AAA": stock(), "US.BBB": stock(last=102.5)})
        with tempfile.TemporaryDirectory() as state:
            journal.append(state, "trader-strategist", "1115", journal.signal_entries(result))
            lines = [json.loads(l) for f in pathlib.Path(state).rglob("*.jsonl") for l in f.read_text().splitlines()]
        self.assertEqual([l["action"] for l in lines], ["PROPOSE", "SKIP"])
        self.assertEqual(lines[1]["data"]["last"], 102.5)
        self.assertEqual(lines[1]["data"]["cycle_id"], "c1")

    def test_a_symbol_entered_today_is_not_proposed_again(self):
        result = signals({"US.AAA": stock()}, entered={"US.AAA"})
        self.assertEqual(result["proposals"], [])
        self.assertEqual(result["skipped"][0]["reason"], "already entered today")

    def test_an_entered_symbol_frees_its_candidate_slot(self):
        loud = stock(opening_bar={"open": 101.0, "high": 103.0, "low": 100.8, "close": 102.8, "volume": 900_000})
        names = {f"US.S{i}": loud for i in range(STRATEGY["orb"]["max_candidates"])} | {"US.NEXT": stock()}
        self.assertNotIn("US.NEXT", [p["symbol"] for p in signals(names)["proposals"]])
        self.assertIn("US.NEXT", [p["symbol"] for p in signals(names, entered={"US.S0"})["proposals"]])

    def test_exact_relative_volume_is_used_when_history_is_given(self):
        quiet = stock(opening_volume_history=[900_000] * 14)
        self.assertEqual(signals({"US.AAA": quiet})["skipped"][0]["reason"], "relative volume below the threshold")

    def test_only_the_top_candidates_by_relative_volume_trade(self):
        cap = STRATEGY["orb"]["max_candidates"]
        symbols = {f"US.S{i}": stock(opening_bar={"open": 101.0, "high": 103.0, "low": 100.8, "close": 102.8,
                                                  "volume": 400_000 + i * 50_000}) for i in range(cap + 2)}
        result = signals(symbols)
        self.assertEqual(len(result["proposals"]), cap)
        self.assertFalse({"US.S0", "US.S1"} & {p["symbol"] for p in result["proposals"]})

    def test_spy_leg_needs_both_returns_to_agree(self):
        agree = {"prev_close": 500.0, "price_1000": 501.0, "last": 502.0}
        self.assertEqual(signals(spy=agree)["proposals"][0]["side"], "long")
        self.assertEqual(signals(spy=agree | {"price_1000": 499.0, "last": 498.0})["proposals"][0]["side"], "short")
        self.assertEqual(signals(spy=agree | {"last": 499.0})["proposals"], [])
        self.assertEqual(signals(spy=agree, half_day=True)["proposals"], [])


class Calendar(unittest.TestCase):
    PATH = ROOT / "config" / "calendar.json"

    def test_thanksgiving_is_closed_and_the_friday_is_a_half_day(self):
        self.assertEqual(clock.session_kind(self.PATH, "2026-11-26"), "closed")
        self.assertEqual(clock.session_kind(self.PATH, "2026-11-27"), "half")
        self.assertEqual(clock.session_kind(self.PATH, "2026-11-18"), "full")
        self.assertEqual(clock.session_kind(self.PATH, "2026-11-21"), "closed")

    def test_time_is_reported_in_eastern(self):
        self.assertEqual(clock.now_et("2026-11-18T10:02"), ("2026-11-18", "10:02"))


class Reporting(unittest.TestCase):
    def test_metrics_from_equity_and_exits(self):
        equity = [("2026-11-17", 100_500.0), ("2026-11-18", 100_200.0), ("2026-11-19", 101_000.0)]
        lines = [
            {"action": "ENTER", "symbol": "US.AAA", "leg": "orb", "data": {}},
            {"action": "EXIT", "symbol": "US.AAA", "leg": "orb", "data": {"pnl": 300.0}},
            {"action": "EXIT", "symbol": "US.BBB", "leg": "orb", "data": {"pnl": -100.0}},
        ]
        report = journal.summarise(equity, lines)
        self.assertAlmostEqual(report["cumulative_return"], 0.01)
        self.assertAlmostEqual(report["max_drawdown"], 1 - 100_200 / 100_500)
        self.assertGreater(report["sharpe_annualised"], 0)
        self.assertEqual(report["trades"]["hit_rate"], 0.5)
        self.assertEqual(report["trades"]["expectancy_usd"], 100.0)
        self.assertEqual(report["trades"]["profit_factor"], 3.0)

    def test_an_exit_logged_by_two_sessions_is_one_trade(self):
        lines = [
            {"action": "EXIT", "symbol": "US.TTWO", "leg": "orb", "data": {"pnl": -152.725, "order_id": "3299769"}},
            {"action": "EXIT", "symbol": "US.MDLN", "leg": "orb", "data": {"pnl": 62.99, "order_id": "3299903"}},
            {"action": "EXIT", "symbol": "US.MDLN", "leg": "orb", "data": {"pnl": 62.992, "order_id": 3299903}},
        ]
        trades = journal.summarise([], lines)["trades"]
        self.assertEqual(trades["closed"], 2)
        self.assertEqual(trades["hit_rate"], 0.5)
        self.assertAlmostEqual(trades["by_leg"]["orb"]["pnl"], -152.725 + 62.99)

    def test_sharpe_is_withheld_for_a_single_session(self):
        self.assertIsNone(journal.summarise([("2026-11-17", 100_500.0)], [])["sharpe_annualised"])


    def test_closing_equity_is_the_watchdogs_last_total_asset(self):
        lines = [
            {"ts_et": "2026-11-17T15:46", "agent": "watchdog", "data": {"total_asset": 100406.55}},
            {"ts_et": "2026-11-17T15:56", "agent": "watchdog", "data": {"total_asset": 100345.186}},
            {"ts_et": "2026-11-17T15:51", "agent": "watchdog", "data": {"qty": 142}},
            {"ts_et": "2026-11-17T16:00", "agent": "trader-risk-manager", "data": {"total_asset": 1.0}},
        ]
        self.assertEqual(journal.closing_equity(lines), 100345.186)
        self.assertIsNone(journal.closing_equity(lines[2:]))

    def test_equity_command_backfills_and_is_safe_to_rerun(self):
        with tempfile.TemporaryDirectory() as folder:
            state = pathlib.Path(folder)
            for date, agent, value in (("2026-11-17", "watchdog", 100345.186), ("2026-11-18", "trader-watchdog", 100100.0)):
                (state / "journal" / date).mkdir(parents=True)
                (state / "journal" / date / f"{agent}.jsonl").write_text(
                    "not json\n" + json.dumps({"ts_et": date, "agent": agent, "data": {"total_asset": value}}) + "\n")
            for _ in range(2):
                journal.equity(types.SimpleNamespace(state_dir=folder))
            self.assertEqual(journal.read_equity(folder), [("2026-11-17", 100345.186), ("2026-11-18", 100100.0)])

    def test_each_run_logs_to_its_own_part_file_and_the_day_reads_as_one(self):
        with tempfile.TemporaryDirectory() as folder:
            for agent, part, action in (("trader-strategist", "1100", "SKIP"), ("trader-strategist", "1115", "PROPOSE"),
                                        ("trader-watchdog", "1115", "NOTE"), ("trader-watchdog", None, "EXIT")):
                with contextlib.redirect_stdout(io.StringIO()):
                    journal.log(types.SimpleNamespace(state_dir=folder, agent=agent, action=action, symbol="US.TTWO",
                                                      leg="orb", reason="r", data='{"total_asset": 100500.0}', part=part))
            day = next((pathlib.Path(folder) / "journal").iterdir())
            self.assertEqual(sorted(p.name for p in day.iterdir()), [
                "trader-strategist.1100.jsonl", "trader-strategist.1115.jsonl",
                "trader-watchdog.1115.jsonl", "trader-watchdog.jsonl"])
            (day / "trader-strategist.1100.jsonl").write_text((day / "trader-strategist.1100.jsonl").read_text().strip() + '{"broken"\n')
            self.assertEqual([line["action"] for line in journal.read_journal(folder)].count("PROPOSE"), 1)
            shown = io.StringIO()
            with contextlib.redirect_stdout(shown):
                journal.show(types.SimpleNamespace(state_dir=folder, date=day.name, all=False))
                journal.equity(types.SimpleNamespace(state_dir=folder))
            self.assertEqual([json.loads(row)["action"] for row in shown.getvalue().splitlines()[:-1]], ["PROPOSE", "EXIT"])
            self.assertEqual(journal.read_equity(folder), [(day.name, 100500.0)])

    def test_metrics_work_before_any_equity_row_exists(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(journal.read_equity(folder), [])
        self.assertEqual(journal.summarise([], [])["sessions"], 0)


class Scouting(unittest.TestCase):
    def test_ranks_by_pre_market_activity_and_filters_ineligible(self):
        snaps = [
            {"symbol": "US.BIG", "price": 100, "prev_close": 100, "market_cap": 5e9, "pre_market_price": 108, "pre_market_volume": 900_000},
            {"symbol": "US.MID", "price": 50, "prev_close": 50, "market_cap": 5e9, "pre_market_price": 51, "pre_market_volume": 100_000},
            {"symbol": "US.TINY", "price": 20, "prev_close": 20, "market_cap": 2e8, "pre_market_price": 25, "pre_market_volume": 900_000},
        ]
        result = rank_candidates.run(snaps, STRATEGY["orb"], top=1)
        self.assertEqual([c["symbol"] for c in result["candidates"]], ["US.BIG"])
        self.assertEqual({d["symbol"] for d in result["dropped"]}, {"US.MID", "US.TINY"})

    def test_a_repriced_mid_cap_outranks_a_mega_cap_on_an_ordinary_morning(self):
        snaps = [
            {"symbol": "US.MEGA", "price": 150, "prev_close": 150, "market_cap": 3e12, "pre_market_price": 153, "pre_market_volume": 12_000_000},
            {"symbol": "US.MOVER", "price": 40, "prev_close": 40, "market_cap": 4e9, "pre_market_price": 42, "pre_market_volume": 1_000_000},
        ]
        result = rank_candidates.run(snaps, STRATEGY["orb"], top=1)
        self.assertEqual([c["symbol"] for c in result["candidates"]], ["US.MOVER"])

    def test_a_thin_pre_market_is_dropped(self):
        snaps = [{"symbol": "US.THIN", "price": 20, "prev_close": 20, "market_cap": 1e9, "pre_market_price": 22, "pre_market_volume": 5_000}]
        result = rank_candidates.run(snaps, STRATEGY["orb"], top=5)
        self.assertEqual(result["candidates"], [])
        self.assertEqual(result["dropped"][0]["reason"], "pre-market dollar volume too low")

    def test_a_move_too_large_to_be_real_is_dropped(self):
        # 20 Nov: SNDK ranked first at -88.6% pre-market, a bad quote that took a watchlist slot.
        snaps = [{"symbol": "US.BAD", "price": 100, "prev_close": 100, "market_cap": 5e9, "pre_market_price": 11.4, "pre_market_volume": 900_000},
                 {"symbol": "US.REAL", "price": 50, "prev_close": 50, "market_cap": 5e9, "pre_market_price": 60, "pre_market_volume": 100_000}]
        result = rank_candidates.run(snaps, STRATEGY["orb"], top=5)
        self.assertEqual([c["symbol"] for c in result["candidates"]], ["US.REAL"])
        self.assertEqual(result["dropped"], [{"symbol": "US.BAD", "reason": "pre-market move too large to be a real quote"}])

    def test_the_watchlist_file_holds_the_candidates_without_the_drops(self):
        snaps = [{"symbol": "US.REAL", "price": 50, "prev_close": 50, "market_cap": 5e9, "pre_market_price": 55, "pre_market_volume": 100_000},
                 {"symbol": "US.THIN", "price": 20, "prev_close": 20, "market_cap": 1e9, "pre_market_price": 22, "pre_market_volume": 5_000}]
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            (folder / "snaps.json").write_text(json.dumps(snaps))
            argv = ["rank", "--snapshots", str(folder / "snaps.json"), "--strategy", str(ROOT / "config" / "strategy.json"),
                    "--out", str(folder / "ranked.json"), "--watchlist-out", str(folder / "watchlist.json")]
            with unittest.mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(io.StringIO()):
                rank_candidates.main()
            watchlist = json.loads((folder / "watchlist.json").read_text())
            ranked = json.loads((folder / "ranked.json").read_text())
        self.assertEqual(watchlist, {"candidates": ranked["candidates"]})
        self.assertEqual(len(ranked["dropped"]), 1)

    def test_the_scout_journal_is_one_line_per_pick_and_one_note_for_the_drops(self):
        ranked = {"candidates": [{"symbol": "US.A", "pre_market_change_pct": 5.0, "pre_market_dollar_volume": 2e6, "score": 1e-4}],
                  "dropped": [{"symbol": f"US.Q{i}", "reason": "outside the top by pre-market activity"} for i in range(300)]
                             + [{"symbol": "US.BAD", "reason": "pre-market move too large to be a real quote"}]}
        entries = journal.scout_entries(ranked)
        self.assertEqual([e[0] for e in entries], ["SCOUT", "NOTE"])
        summary = entries[1][4]["dropped_by_reason"]
        self.assertEqual(summary["outside the top by pre-market activity"], {"count": 300})
        self.assertEqual(summary["pre-market move too large to be a real quote"], {"count": 1, "symbols": ["US.BAD"]})


def kbar(date_str, hhmm, volume):
    moment = datetime.datetime.fromisoformat(f"{date_str}T{hhmm}:00").replace(tzinfo=opening_history.ET)
    return {"time_key": int(moment.timestamp() * 1000), "volume": volume}


class SpyTenOClock(unittest.TestCase):
    def test_reads_the_close_of_todays_1000_bar(self):
        bars = [dict(kbar("2026-11-17", "10:00", 1), close=739.33), dict(kbar("2026-11-18", "09:45", 1), close=700.0),
                dict(kbar("2026-11-18", "10:00", 1), close=701.5), dict(kbar("2026-11-18", "10:15", 1), close=702.0)]
        self.assertEqual(bar_close.close_at({"data": {"kline_list": bars}}, "2026-11-18", "10:00"), 701.5)

    def test_a_missing_bar_is_never_guessed(self):
        bars = [dict(kbar("2026-11-18", "09:45", 1), close=700.0)]
        self.assertIsNone(bar_close.close_at(bars, "2026-11-18", "10:00"))


class OpeningHistory(unittest.TestCase):
    def test_takes_only_the_0945_opening_bar_oldest_first(self):
        bars = [
            kbar("2026-11-16", "09:35", 100), kbar("2026-11-16", "09:45", 200), kbar("2026-11-16", "10:00", 300),
            kbar("2026-11-17", "09:45", 400), kbar("2026-11-17", "10:00", 500),
        ]
        self.assertEqual(opening_history.opening_volumes(bars), [200, 400])

    def test_skips_days_without_a_usable_opening_bar(self):
        bars = [kbar("2026-11-16", "09:45", 200), kbar("2026-11-17", "09:45", 0), kbar("2026-11-17", "10:00", 500)]
        self.assertEqual(opening_history.opening_volumes(bars), [200])

    def test_limits_to_the_most_recent_days(self):
        bars = [kbar(f"2026-10-{day:02d}", "09:45", day) for day in range(1, 17)]
        self.assertEqual(opening_history.opening_volumes(bars, days=14), list(range(3, 17)))

    def test_accepts_the_full_tool_result_shape(self):
        payload = {"ret_code": 0, "data": {"kline_list": [kbar("2026-11-17", "09:45", 400)]}}
        self.assertEqual(opening_history.opening_volumes(payload), [400])


def cron_field(field, lo, hi):
    values = set()
    for part in field.split(","):
        base, _, step = part.partition("/")
        step = int(step) if step else 1
        if base == "*":
            start, end = lo, hi
        elif "-" in base:
            start, end = (int(x) for x in base.split("-"))
        else:
            start = end = int(base)
        values.update(range(start, end + 1, step))
    return values


def cron_runs_on(cron, date):
    minute, hour, dom, month, dow = cron.split()
    if date.month not in cron_field(month, 1, 12):
        return []
    dom_match = date.day in cron_field(dom, 1, 31)
    dow_match = ((date.weekday() + 1) % 7) in cron_field(dow, 0, 6)
    day_ok = (dom_match or dow_match) if dom != "*" and dow != "*" else (dom_match and dow_match)
    if not day_ok:
        return []
    return [h * 60 + m for h in sorted(cron_field(hour, 0, 23)) for m in sorted(cron_field(minute, 0, 59))]


class WatchdogScheduleCoverage(unittest.TestCase):
    """The Watchdog schedules must produce a run at or after the flatten time, so only a planned hold stays overnight."""

    @classmethod
    def setUpClass(cls):
        schedules = json.loads((ROOT / "schedules" / "schedules.json").read_text())
        cls.crons = [s["cron"] for s in schedules if s["template"] == "watchdog"]
        cls.timeout_minutes = max(s["timeout_ms"] for s in schedules if s["template"] == "watchdog") / 60000
        calendar = json.loads((ROOT / "config" / "calendar.json").read_text())
        half, closed = set(calendar["half_days"]), set(calendar["closed"])
        cls.full_day = datetime.date.fromisoformat(next(d for d in calendar["sessions"] if d not in half and d not in closed))
        cls.half_day = datetime.date.fromisoformat(calendar["half_days"][0])

    def runs(self, date):
        return sorted(r for cron in self.crons for r in cron_runs_on(cron, date))

    @staticmethod
    def minutes(hhmm):
        return int(hhmm[:2]) * 60 + int(hhmm[3:])

    def test_a_watchdog_run_never_starts_while_another_may_still_be_running(self):
        """Two overlapping sessions both read the position before either closes it, and both send a close."""
        calendar = json.loads((ROOT / "config" / "calendar.json").read_text())
        for day in calendar["sessions"]:
            runs = self.runs(datetime.date.fromisoformat(day))
            close = [f"{a // 60:02d}:{a % 60:02d}/{b // 60:02d}:{b % 60:02d}" for a, b in zip(runs, runs[1:])
                     if b - a < self.timeout_minutes]
            self.assertEqual(close, [], f"Watchdog runs closer than their {self.timeout_minutes}-minute timeout on {day}")

    def test_full_day_runs_at_or_after_flatten_and_before_16(self):
        flatten = self.minutes(LIMITS["design"]["flatten_et"])
        runs = self.runs(self.full_day)
        self.assertTrue(any(flatten <= r < 16 * 60 for r in runs),
                        f"no Watchdog run at/after flatten_et and before 16:00 on {self.full_day}: {runs}")

    def test_half_day_runs_at_or_after_flatten_and_before_13(self):
        flatten = self.minutes(LIMITS["design"]["flatten_half_day_et"])
        runs = self.runs(self.half_day)
        self.assertTrue(any(flatten <= r < 13 * 60 for r in runs),
                        f"no Watchdog run at/after flatten_half_day_et and before 13:00 on {self.half_day}: {runs}")


def universe_row(symbol, avg=100e6, cap=5e9):
    return {"symbol": symbol, "market_cap": cap, "prev_close": 50.0, "avg_daily_turnover": avg}


def open_snap(symbol, turnover, **overrides):
    return {"symbol": symbol, "last": 51.0, "open": 50.5, "prev_close": 50.0, "turnover": turnover} | overrides


class OpenSelection(unittest.TestCase):
    def select(self, universe, snapshots, listed=()):
        watchlist = {"candidates": [{"symbol": s} for s in listed]}
        return select_open.run(universe, snapshots, watchlist, STRATEGY["orb"], "2026-11-20T09:47")

    def test_adds_the_busiest_names_by_share_of_normal_turnover(self):
        universe = [universe_row("US.LOUD", avg=50e6), universe_row("US.BIG", avg=2e9), universe_row("US.MID")]
        snaps = [open_snap("US.LOUD", 20e6), open_snap("US.BIG", 100e6), open_snap("US.MID", 15e6)]
        result = self.select(universe, snaps)
        self.assertEqual([a["symbol"] for a in result["added"]], ["US.LOUD", "US.MID", "US.BIG"])
        self.assertEqual(result["method"], "turnover_share")

    def test_each_added_name_carries_its_own_market_cap(self):
        # 20 Nov: every added name carried the market cap of the last stock the filter loop saw.
        universe = [universe_row("US.LOUD", avg=50e6, cap=7e9), universe_row("US.MID", cap=3e9), universe_row("US.LAST", cap=9e11)]
        snaps = [open_snap("US.LOUD", 20e6), open_snap("US.MID", 15e6), open_snap("US.LAST", 1e3)]
        caps = {a["symbol"]: a["market_cap"] for a in self.select(universe, snaps)["added"]}
        self.assertEqual(caps, {"US.LOUD": 7e9, "US.MID": 3e9, "US.LAST": 9e11})

    def test_never_adds_a_name_already_on_the_list_and_adds_at_most_the_configured_number(self):
        names = [f"US.S{i}" for i in range(STRATEGY["orb"]["open_select_add"] + 4)]
        result = self.select([universe_row(n) for n in names], [open_snap(n, 1e6 * (i + 1)) for i, n in enumerate(names)],
                             listed=["US.S9"])
        added = [a["symbol"] for a in result["added"]]
        self.assertEqual(len(added), STRATEGY["orb"]["open_select_add"])
        self.assertNotIn("US.S9", added)

    def test_filters_small_cheap_and_gapped_names(self):
        universe = [universe_row("US.TINY", cap=2e8), universe_row("US.CHEAP"), universe_row("US.GAP"), universe_row("US.OK")]
        snaps = [open_snap("US.TINY", 9e9), open_snap("US.CHEAP", 9e9, last=3.0),
                 open_snap("US.GAP", 9e9, open=70.0), open_snap("US.OK", 1e6)]
        self.assertEqual([a["symbol"] for a in self.select(universe, snaps)["added"]], ["US.OK"])

    def test_falls_back_to_volume_ratio_without_a_turnover_baseline(self):
        universe = [universe_row("US.A", avg=None), universe_row("US.B", avg=None)]
        snaps = [open_snap("US.A", 1e6, volume_ratio=1.2), open_snap("US.B", 1e6, volume_ratio=4.0)]
        result = self.select(universe, snaps)
        self.assertEqual((result["method"], [a["symbol"] for a in result["added"]]), ("volume_ratio", ["US.B", "US.A"]))

    def test_missing_input_adds_nothing(self):
        self.assertEqual(self.select(None, None)["added"], [])
        self.assertEqual(self.select([universe_row("US.A", avg=None)], [open_snap("US.A", 1e6)])["added"], [])

    def test_the_scout_writes_the_universe_with_its_turnover_baseline(self):
        snaps = [{"symbol": "US.A", "price": 10, "prev_close": 10, "market_cap": 1e9, "pre_market_price": 11,
                  "pre_market_volume": 500_000, "avg_daily_turnover": 4e7},
                 {"symbol": "US.B", "price": 10, "prev_close": 10, "market_cap": 1e9, "pre_market_price": 10,
                  "pre_market_volume": 0}]
        rows = rank_candidates.universe(snaps)
        self.assertEqual([(r["symbol"], r["avg_daily_turnover"]) for r in rows], [("US.A", 4e7), ("US.B", None)])


class MorningSchedule(unittest.TestCase):
    """A failed 09:00 scout gets a second try, and the slow history calls finish before the first entry cycle."""

    @classmethod
    def setUpClass(cls):
        schedules = json.loads((ROOT / "schedules" / "schedules.json").read_text())
        day = datetime.date(2026, 11, 19)
        cls.first = {}
        for schedule in schedules:
            kind = schedule["message"].removeprefix("Cycle type: ").rstrip(".")
            for run in cron_runs_on(schedule["cron"], day):
                cls.first.setdefault(kind, []).append((run, schedule["timeout_ms"] / 60000))

    def test_the_scout_runs_twice_before_the_prepare_cycle(self):
        scouts = sorted(run for run, _ in self.first["scout"])
        self.assertGreaterEqual(len(scouts), 2)
        self.assertLess(scouts[1], min(run for run, _ in self.first["prepare"]))

    def test_the_prepare_cycle_ends_before_the_first_entry_cycle(self):
        start, timeout = min(self.first["prepare"])
        self.assertLessEqual(start + timeout, min(run for run, _ in self.first["entries"]))


class StaticCache(unittest.TestCase):
    NVDA = {"daily_bars": [{"high": 1, "low": 0.5, "close": 0.8, "volume": 10}], "opening_volume_history": [5, 6]}

    def test_merge_reads_one_file_per_symbol_and_a_missing_folder_is_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp) / "2026-11-20.static"
            self.assertEqual(static_cache.merge(folder), {})
            folder.mkdir()
            (folder / "US.NVDA.json").write_text(json.dumps(self.NVDA))
            self.assertEqual(static_cache.merge(folder), {"US.NVDA": self.NVDA})

    def test_a_per_symbol_file_wins_over_the_old_single_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder, legacy = pathlib.Path(tmp) / "d.static", pathlib.Path(tmp) / "d.static.json"
            folder.mkdir()
            legacy.write_text(json.dumps({"US.NVDA": {"stale": True}, "US.AMD": {"x": 1}}))
            (folder / "US.NVDA.json").write_text(json.dumps(self.NVDA))
            self.assertEqual(static_cache.merge(folder, legacy), {"US.NVDA": self.NVDA, "US.AMD": {"x": 1}})

    def test_stage_writes_only_new_or_changed_symbols(self):
        with tempfile.TemporaryDirectory() as tmp:
            saved, out = pathlib.Path(tmp) / "saved", pathlib.Path(tmp) / "out"
            saved.mkdir()
            (saved / "US.NVDA.json").write_text(json.dumps(self.NVDA))
            new = {"opening_volume_history": [], "no_history": True}
            changed = static_cache.stage({"US.NVDA": self.NVDA, "US.ANT": new}, saved, out)
            self.assertEqual(changed, ["US.ANT"])
            self.assertEqual(sorted(p.name for p in out.iterdir()), ["US.ANT.json"])
            self.assertEqual(json.loads((out / "US.ANT.json").read_text()), new)

    def test_stage_with_nothing_changed_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "out"
            self.assertEqual(static_cache.stage({}, pathlib.Path(tmp) / "none", out), [])
            self.assertFalse(out.exists())

    def test_a_symbol_without_history_uses_the_volume_share_fallback(self):
        result = signals({"US.ANT": stock(opening_volume_history=[], no_history=True)})
        self.assertEqual([p["symbol"] for p in result["proposals"]], ["US.ANT"])


class SpyHolidayLeg(unittest.TestCase):
    """Leg 3: SPY bought before the Thanksgiving close and held to Friday's half-day flatten."""
    CALENDAR = ROOT / "config" / "calendar.json"
    WEDNESDAY, FRIDAY = "2026-11-25", "2026-11-27"
    PLAN = {"US.SPY": {"stop_price": 590.0, "vwap_exit": False, "hold_until": "2026-11-27"}}
    POSITION = {"symbol": "US.SPY", "qty": 40, "cur_price": 600.0}

    def holiday_signals(self, hold_until, spy=None):
        market = {"cycle_id": "c1", "symbols": {}, "spy_holiday": {"last": 600.0}, "hold_until": hold_until}
        if spy:
            market["spy"] = spy
        return signal_rules.run(market, STRATEGY)

    def test_the_entry_day_comes_from_the_calendar(self):
        self.assertEqual(clock.hold_until(self.CALENDAR, self.WEDNESDAY), self.FRIDAY)
        for day in ("2026-11-24", "2026-11-26", self.FRIDAY, "2026-11-20"):
            self.assertIsNone(clock.hold_until(self.CALENDAR, day), day)

    def test_both_clock_copies_match(self):
        copies = [(ROOT / "skills" / skill / "scripts" / "clock.py").read_text() for skill in ("risk-check", "signal-rules")]
        self.assertEqual(copies[0], copies[1])

    def test_the_entry_day_proposes_one_long_held_to_friday(self):
        proposal = self.holiday_signals(self.FRIDAY)["proposals"][0]
        self.assertEqual((proposal["leg"], proposal["side"], proposal["symbol"]), ("spy_holiday", "long", "US.SPY"))
        self.assertEqual(proposal["stop_price"], 591.0)
        self.assertEqual(proposal["hold_until"], self.FRIDAY)

    def test_any_other_day_proposes_nothing(self):
        result = self.holiday_signals(None)
        self.assertEqual(result["proposals"], [])
        self.assertEqual(result["skipped"][0]["reason"], "not the session before a market holiday")

    def test_the_last_half_hour_leg_skips_on_the_entry_day(self):
        spy = {"prev_close": 590.0, "price_1000": 592.0, "last": 595.0}
        result = signal_rules.run({"cycle_id": "c1", "symbols": {}, "spy": spy, "hold_until": self.FRIDAY}, STRATEGY)
        self.assertEqual(result["proposals"], [])
        self.assertEqual(result["skipped"][0]["reason"], "the holiday leg trades SPY today")
        self.assertEqual(len(signals(spy=spy)["proposals"]), 1)

    def test_signal_script_reads_the_calendar_end_to_end(self):
        with tempfile.TemporaryDirectory() as folder:
            market, out = pathlib.Path(folder, "market.json"), pathlib.Path(folder, "signals.json")
            market.write_text(json.dumps({"cycle_id": "c1", "symbols": {}, "spy_holiday": {"last": 600.0}}))
            for now, expected in (("2026-11-25T15:36", 1), ("2026-11-24T15:36", 0)):
                argv = ["signal_rules.py", "--market", str(market), "--strategy", str(ROOT / "config" / "strategy.json"),
                        "--calendar", str(self.CALENDAR), "--out", str(out), "--now", now]
                with unittest.mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(io.StringIO()):
                    signal_rules.main()
                self.assertEqual(len(json.loads(out.read_text())["proposals"]), expected, now)

    def holiday_ticket(self, now="15:42", **account_overrides):
        proposal = self.holiday_signals(self.FRIDAY)["proposals"][0]
        return gate([proposal], now=now, **account_overrides)

    def test_sized_at_a_quarter_of_equity_not_by_the_risk_budget(self):
        ticket = self.holiday_ticket()["approved"][0]
        self.assertEqual(ticket["qty"], 41)
        self.assertLessEqual(ticket["notional_usd"], 25_000)
        self.assertEqual(ticket["hold_until"], self.FRIDAY)

    def test_capped_by_the_overnight_gross_limit(self):
        limits = json.loads(json.dumps(LIMITS))
        limits["design"]["max_overnight_gross_pct"] = 0.1
        proposal = self.holiday_signals(self.FRIDAY)["proposals"][0]
        ticket = risk_check.run({"cycle_id": "c1", "proposals": [proposal]}, account(), limits, {"active": False},
                                "15:42")["approved"][0]
        self.assertEqual(ticket["qty"], 16)

    def test_only_inside_its_window(self):
        self.assertEqual(len(self.holiday_ticket(now="15:34")["approved"]), 0)
        self.assertEqual(len(self.holiday_ticket(now="15:50")["approved"]), 0)
        self.assertEqual(len(self.holiday_ticket(now="15:49")["approved"]), 1)

    def test_open_breakouts_shrink_it_to_the_intraday_gross_headroom(self):
        open_positions = [{"symbol": f"US.B{i}", "qty": 100, "cur_price": 325.0} for i in range(4)]
        ticket = self.holiday_ticket(positions=open_positions)["approved"][0]
        self.assertEqual(ticket["qty"], 41)

    def test_the_daily_loss_stop_blocks_the_entry(self):
        self.assertEqual(self.holiday_ticket(total_asset=96_900)["halt"], "daily loss stop reached")

    def watch(self, now, today, half_day=False, plan=None, **account_overrides):
        return stop_check.run(account(positions=[self.POSITION], long_mv=24_000, **account_overrides),
                              self.PLAN if plan is None else plan, LIMITS, now, half_day, today)

    def test_the_flatten_skips_the_held_position_on_the_entry_day(self):
        result = self.watch("15:50", self.WEDNESDAY)
        self.assertEqual(result["halt"], "end-of-day flatten")
        self.assertEqual(result["closes"], [])

    def test_the_flatten_still_closes_every_other_position(self):
        other = {"symbol": "US.AAA", "qty": 100, "cur_price": 100.0}
        plan = self.PLAN | {"US.AAA": {"stop_price": 98.0}}
        result = stop_check.run(account(positions=[self.POSITION, other], long_mv=34_000), plan, LIMITS, "15:50",
                                False, self.WEDNESDAY)
        self.assertEqual([c["symbol"] for c in result["closes"]], ["US.AAA"])

    def test_the_half_day_flatten_closes_it_on_friday(self):
        result = self.watch("12:50", self.FRIDAY, half_day=True)
        self.assertEqual(result["closes"][0]["reason"], "end-of-day flatten")

    def test_the_stop_and_the_account_halts_still_close_it(self):
        self.assertEqual(self.watch("15:50", self.WEDNESDAY, total_asset=96_900)["closes"][0]["reason"], "daily loss stop")
        self.assertEqual(self.watch("15:50", self.WEDNESDAY, total_asset=89_000)["closes"][0]["reason"],
                         "kill switch: drawdown from starting balance")
        stopped = self.watch("09:45", self.FRIDAY, half_day=True, plan={"US.SPY": self.PLAN["US.SPY"] | {"stop_price": 601.0}})
        self.assertEqual(stopped["closes"][0]["reason"], "stop hit")

    def test_friday_carries_the_wednesday_plan(self):
        with tempfile.TemporaryDirectory() as folder:
            pathlib.Path(folder, "2026-11-25.json").write_text(json.dumps(self.PLAN | {"US.AAA": {"stop_price": 98.0}}))
            pathlib.Path(folder, "2026-11-24.json").write_text(json.dumps({"US.BBB": {"stop_price": 10.0}}))
            holds = stops_from_orders.carried_holds(folder, self.FRIDAY)
            self.assertEqual(holds, self.PLAN)
            plan = stops_from_orders.run([], {}, holds)
            self.assertEqual(self.watch("10:05", self.FRIDAY, half_day=True, plan=plan)["closes"], [])
            self.assertEqual(stops_from_orders.carried_holds(folder, "2026-11-30"), {})

    def test_an_unreadable_plan_folder_carries_nothing(self):
        with tempfile.TemporaryDirectory() as folder:
            pathlib.Path(folder, "2026-11-25.json").mkdir()
            pathlib.Path(folder, "2026-11-24.json").write_text("{not json")
            self.assertEqual(stops_from_orders.carried_holds(folder, self.FRIDAY), {})
        self.assertEqual(stops_from_orders.carried_holds("/no/such/folder", self.FRIDAY), {})

    def test_todays_plan_wins_over_a_carried_hold(self):
        today = {"US.SPY": {"stop_price": 595.0, "vwap_exit": False}}
        self.assertEqual(stops_from_orders.run([], today, self.PLAN)["US.SPY"]["stop_price"], 595.0)

    def test_without_the_carry_the_position_is_closed_safely(self):
        self.assertEqual(self.watch("10:05", self.FRIDAY, half_day=True, plan={})["closes"][0]["reason"],
                         "no stop on file for this position")

    def test_one_schedule_runs_the_cycle_on_the_entry_day_only(self):
        schedules = json.loads((ROOT / "schedules" / "schedules.json").read_text())
        holiday = [s for s in schedules if s["message"] == "Cycle type: spy_holiday."]
        self.assertEqual(len(holiday), 1)
        calendar = json.loads(self.CALENDAR.read_text())
        days = [d for d in calendar["sessions"] if cron_runs_on(holiday[0]["cron"], datetime.date.fromisoformat(d))]
        self.assertEqual(days, [self.WEDNESDAY])
        start = cron_runs_on(holiday[0]["cron"], datetime.date.fromisoformat(self.WEDNESDAY))[0]
        opens, closes = LIMITS["design"]["entry_windows_et"]["spy_holiday"]
        self.assertEqual(f"{start // 60:02d}:{start % 60:02d}", opens)
        self.assertLessEqual(closes, LIMITS["design"]["flatten_et"])


if __name__ == "__main__":
    unittest.main()
