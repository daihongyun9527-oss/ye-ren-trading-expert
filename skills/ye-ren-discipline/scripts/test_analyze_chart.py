#!/usr/bin/env python3
"""Unit and reverse-control tests for analyze_chart.py (stdlib unittest only)."""
from __future__ import annotations

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import analyze_chart as ac  # noqa: E402


def make_bar(date: str, close: float, open_: float | None = None, high: float | None = None,
             low: float | None = None, vol: float = 1000.0, **extra) -> dict:
    o = open_ if open_ is not None else close
    h = max(o, close) if high is None else high
    l = min(o, close) if low is None else low
    b = {"date": date, "open": o, "high": h, "low": l, "close": close, "volume": vol}
    b.update(extra)
    return b


def dates_seq(count: int, start_day: int = 1) -> list[str]:
    # Simple synthetic trading dates (content-agnostic for calculations)
    return [f"2026-06-{start_day + (i % 28):02d}" for i in range(count)]


def check_by_id(report: dict, item_id: str) -> dict:
    return next(c for c in report["checks"] if c["id"] == item_id)


class TestAnalyzeChart(unittest.TestCase):
    def base_bars(self, n: int = 60, base: float = 6.0, vol: float = 1000.0) -> list[dict]:
        out = []
        for i in range(n):
            # Small deterministic oscillation that never triggers limit-up
            delta = 0.03 if i % 2 == 0 else -0.03
            c = round(base + delta, 3)
            out.append(make_bar(f"2026-01-{i + 1:03d}", c, round(base, 3), round(base + 0.05, 3), round(base - 0.05, 3), vol))
        return out

    def test_1_box_breakout_positive_and_reverse_controls(self):
        # Positive: 15-day tight box around 6.00, last day breaks out on 3x volume
        bars = self.base_bars(60, base=6.0, vol=1000)
        for i in range(45, 60):
            bars[i] = make_bar(f"2026-02-{i:03d}", 6.0, open_=6.0, high=6.05, low=5.95, vol=800)
        bars.append(make_bar("2026-03-01", 6.25, open_=6.02, high=6.26, low=6.01, vol=3000))
        rep = ac.analyze(bars, market_cap_yi=60.0)
        self.assertEqual(check_by_id(rep, "pattern_box_breakout")["status"], "met")
        self.assertEqual(check_by_id(rep, "aesthetic_price_mv")["status"], "met")

        # Reverse 1: price stays inside box despite high volume -> MUST fail
        bars_fail_price = [dict(b) for b in bars[:-1]] + [make_bar("2026-03-01", 6.04, open_=6.0, high=6.05, low=5.99, vol=3000)]
        rep1 = ac.analyze(bars_fail_price, market_cap_yi=60.0)
        self.assertEqual(check_by_id(rep1, "pattern_box_breakout")["status"], "not_met")

        # Reverse 2: price breaks box but NO volume expansion -> MUST fail
        bars_fail_vol = [dict(b) for b in bars[:-1]] + [make_bar("2026-03-01", 6.25, open_=6.02, high=6.26, low=6.01, vol=800)]
        rep2 = ac.analyze(bars_fail_vol, market_cap_yi=60.0)
        self.assertEqual(check_by_id(rep2, "pattern_box_breakout")["status"], "not_met")

    def test_2_limit_gene_positive_and_strong_rally_negative(self):
        # Positive: two consecutive limit-up closes at exact limit price (10 -> 11 -> 12.1)
        bars = self.base_bars(40, base=10.0)
        bars[-2] = make_bar("2026-03-02", 11.0, open_=10.5, high=11.0, low=10.4)
        bars[-1] = make_bar("2026-03-03", 12.1, open_=11.6, high=12.1, low=11.5)
        # Adjust preceding bar close so bar[-2] is a clean 10% limit-up
        bars[-3] = make_bar("2026-03-01", 10.0, open_=10.0, high=10.05, low=9.95)
        rep = ac.analyze(bars, code="sz002212")
        gene = check_by_id(rep, "aesthetic_limit_gene")
        self.assertEqual(gene["status"], "met")
        self.assertGreaterEqual(gene["evidence"]["limit_up_count_20d"], 2)
        self.assertEqual(gene["evidence"]["current_consecutive"], 2)
        self.assertGreaterEqual(gene["evidence"]["max_consecutive_in_20d"], 2)

        # Negative: strong +5% daily rally for 20 days (none at 10% limit-up) -> gene MUST be not_met
        rally = []
        price = 10.0
        for i in range(40):
            if i >= 20:
                prev = price
                price = round(prev * 1.05, 3)
                rally.append(make_bar(f"2026-04-{i:03d}", price, open_=prev, high=price * 1.01, low=prev * 0.99, vol=1500))
            else:
                rally.append(make_bar(f"2026-03-{i:03d}", price, vol=1000))
        rep_neg = ac.analyze(rally, code="sz002212")
        gene_neg = check_by_id(rep_neg, "aesthetic_limit_gene")
        self.assertEqual(gene_neg["evidence"]["limit_up_count_20d"], 0)
        self.assertEqual(gene_neg["status"], "not_met")

    def test_3_price_mv_three_states_and_creates_no_fake_cap(self):
        bars = self.base_bars(40, base=8.0)
        # State 1: missing market cap -> needs_data, never met
        r_missing = ac.analyze(bars, market_cap_yi=None)
        self.assertEqual(check_by_id(r_missing, "aesthetic_price_mv")["status"], "needs_data")
        # State 2: market cap 150 yi > 100 -> not_met
        r_big = ac.analyze(bars, market_cap_yi=150.0)
        self.assertEqual(check_by_id(r_big, "aesthetic_price_mv")["status"], "not_met")
        # State 3: market cap 60 yi & price 8.0 -> met
        r_ok = ac.analyze(bars, market_cap_yi=60.0)
        self.assertEqual(check_by_id(r_ok, "aesthetic_price_mv")["status"], "met")

    def test_4_weak_to_strong_requires_auction_data(self):
        bars = self.base_bars(30, base=8.0)
        # Without auction data, even a high-turnover yesterday MUST return needs_data (NOT met)
        bars[-2] = make_bar("2026-05-01", 8.8, open_=8.2, high=8.8, low=8.0, vol=5000, turnover_rate=62.0)
        r_no = ac.analyze(bars)
        self.assertEqual(check_by_id(r_no, "pattern_weak_to_strong")["status"], "needs_data")

        # With high open (+3%) and auction volume ratio >=1.5 -> met
        r_yes = ac.analyze(bars, auction_gain_pct=3.2, auction_amount_wan=18000.0, prev_auction_amount_wan=10000.0)
        self.assertEqual(check_by_id(r_yes, "pattern_weak_to_strong")["status"], "met")

        # With low open (-2%) -> not_met
        r_low = ac.analyze(bars, auction_gain_pct=-2.0, auction_amount_wan=18000.0, prev_auction_amount_wan=10000.0)
        self.assertEqual(check_by_id(r_low, "pattern_weak_to_strong")["status"], "not_met")

    def test_5_douyin_141_520_differs_from_book_520(self):
        # 20 days at 20.0, then 8 days decline to 18.2, then 4 tiny rising days (MA5 turns up, still near/below MA20)
        closes = [20.0] * 20 + [19.95, 19.90, 19.85, 19.80, 19.75, 19.70, 19.66, 19.64] + [19.65, 19.68, 19.73, 19.80]
        bars = [make_bar(f"2026-07-{i:03d}", round(c, 3), open_=round(c - 0.01, 3)) for i, c in enumerate(closes)]
        rep = ac.analyze(bars)
        dy = check_by_id(rep, "douyin_520_pre_cross")
        bk = check_by_id(rep, "book_520_confirm")
        self.assertEqual(dy["status"], "met", f"Expected 141 pre-cross state, got {dy['evidence']}")
        self.assertEqual(bk["status"], "not_met", f"Book 520 should NOT be met before confirmed cross, got {bk['evidence']}")

    def test_6_stagnation_risk_and_broken_limit_risk_controls(self):
        # Build a steady run-up so close is >15% above MA20, then high-volume tiny-gain doji day
        bars = [make_bar(f"2026-08-{i:03d}", 10.0, open_=10.0) for i in range(20)]
        price = 10.0
        for i in range(20):
            price = round(price * 1.028, 3)  # +2.8%/day -> not limit up, MA20 lags behind
            bars.append(make_bar(f"2026-09-{i:03d}", price, open_=round(price * 0.995, 3)))
        # Small gain (+0.3%) on huge volume and long upper shadow
        c = round(price * 1.003, 3)
        bars.append(make_bar("2026-10-01", c, open_=price * 1.001, high=c * 1.06, low=price * 0.99, vol=6000))
        rep = ac.analyze(bars)
        self.assertEqual(check_by_id(rep, "risk_high_volume_stagnation")["status"], "met")

        # Negative: same high position but LOW volume (vol=500) -> stagnation MUST NOT trigger
        bars_lowvol = bars[:-1] + [make_bar("2026-10-01", c, open_=price * 1.001, high=c * 1.06, low=price * 0.99, vol=500)]
        rep_low = ac.analyze(bars_lowvol)
        self.assertEqual(check_by_id(rep_low, "risk_high_volume_stagnation")["status"], "not_met")

    def test_7_csv_and_json_loaders_and_missing_field_error(self):
        with tempfile.TemporaryDirectory() as td:
            csv_path = Path(td) / "k.csv"
            with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f)
                w.writerow(["日期", "开盘", "最高", "最低", "收盘", "成交量", "换手率", "总市值"])
                for i in range(25):
                    w.writerow([f"2026-06-{i + 1:02d}", 8.0, 8.2, 7.9, 8.1, 10000, 5.5, 6000000000])
            bars, _ = ac.load_bars(csv_path)
            self.assertEqual(bars[-1]["close"], 8.1)
            self.assertEqual(bars[-1]["turnover_rate"], 5.5)
            rep = ac.analyze(bars)  # market_cap_yi omitted -> auto-read CSV 60亿
            self.assertEqual(check_by_id(rep, "aesthetic_price_mv")["status"], "met")

            json_path = Path(td) / "k.json"
            json_rows = [{"date": f"2026-06-{i + 1:02d}", "open": 8.0, "high": 8.2, "low": 7.9, "last": 8.1, "volume": 1000, "exchange": 6.2} for i in range(25)]
            json_path.write_text(json.dumps({"rows": json_rows}), encoding="utf-8")
            jbars, _ = ac.load_bars(json_path)
            self.assertEqual(jbars[-1]["close"], 8.1)
            self.assertEqual(jbars[-1]["turnover_rate"], 6.2)

            bad_csv = Path(td) / "bad.csv"
            bad_csv.write_text("日期,开盘,最高\n2026-01-01,1,2\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                ac.load_bars(bad_csv)


if __name__ == "__main__":
    unittest.main()
