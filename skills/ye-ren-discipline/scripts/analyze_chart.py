#!/usr/bin/env python3
"""Offline deterministic K-line analyzer for the Ye Ren discipline/aesthetics skill.

Clean-room implementation using ONLY Python standard library.
It computes facts from supplied daily bars; it does not fetch market data,
does not infer limit-up from intraday touches alone, and never substitutes
daily bars for next-day auction (竞价) confirmation.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path
from typing import Any

FIELD_ALIASES = {
    "date": ["date", "time", "日期", "交易日期", "交易日", "day"],
    "open": ["open", "开盘", "开盘价", "今开"],
    "high": ["high", "最高", "最高价"],
    "low": ["low", "最低", "最低价"],
    "close": ["close", "last", "收盘", "收盘价", "最新价"],
    "volume": ["volume", "vol", "成交量"],
    "amount": ["amount", "成交额", "成交金额", "turnovervalue"],
    "turnover_rate": ["turnover_rate", "turnoverrate", "换手率", "换手率(%)", "exchange"],
    "limit_up_price": ["limit_up_price", "limitup", "priceceiling", "涨停价"],
    "total_mv": ["total_mv", "totalmv", "总市值"],
}

DISCLAIMER = (
    "脚本输出仅由输入 K 线按确定性公式计算，并用工程参数做条件核对；"
    "它不是博主原话，不构成买入或卖出信号。量价/均线形态不能证明主力洗盘或换庄行为。"
)


def _norm_key(key: Any) -> str:
    return str(key).strip().lower().replace(" ", "").replace("_", "")


ALIAS_MAP = {
    _norm_key(alias): canonical
    for canonical, aliases in FIELD_ALIASES.items()
    for alias in aliases
}


def _to_float(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        if math.isnan(value) or math.isinf(value):
            return None
        return float(value)
    text = str(value).strip().replace(",", "").replace("%", "")
    if not text or text in ("-", "--", "—", "None", "nan", "null"):
        return None
    try:
        return float(text)
    except ValueError:
        return None


def normalize_row(raw: dict[str, Any]) -> dict[str, Any]:
    mapped: dict[str, Any] = {}
    for key, val in raw.items():
        canonical = ALIAS_MAP.get(_norm_key(key))
        if canonical and canonical not in mapped:
            mapped[canonical] = val
    for field in ("open", "high", "low", "close", "volume"):
        if field not in mapped:
            raise ValueError(f"缺少必需字段：{field}（支持中英文列名，close 兼容 last）")
        mapped[field] = _to_float(mapped[field])
        if mapped[field] is None or (field != "volume" and mapped[field] <= 0) or mapped[field] < 0:
            raise ValueError(f"字段 {field} 数值非法：{mapped[field]}")
    date_val = mapped.get("date")
    mapped["date"] = str(date_val).strip()[:10] if date_val is not None else ""
    for opt in ("amount", "turnover_rate", "limit_up_price", "total_mv"):
        mapped[opt] = _to_float(mapped.get(opt))
    return mapped


def load_bars(path: str | Path) -> tuple[list[dict[str, Any]], list[str]]:
    """Load CSV or JSON list-of-dicts, sort by date, and return (bars, quality_warnings)."""
    p = Path(path)
    if not p.exists():
        raise ValueError(f"输入文件不存在：{p}")
    warnings: list[str] = []
    if p.suffix.lower() == ".csv":
        with p.open("r", encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
    else:
        obj = json.loads(p.read_text(encoding="utf-8-sig"))
        if isinstance(obj, dict):
            for key in ("rows", "data", "klines", "list"):
                if isinstance(obj.get(key), list):
                    obj = obj[key]
                    break
            else:
                raise ValueError("JSON 是对象但未找到 rows/data/klines/list 数组")
        if not isinstance(obj, list) or not obj:
            raise ValueError("JSON 必须是非空的对象数组（每根 K 线一个对象）")
        rows = obj
    if not rows:
        raise ValueError("输入没有任何 K 线行")

    bars = [normalize_row(r) for r in rows]
    if any(b["date"] for b in bars):
        bars.sort(key=lambda b: b["date"])
    if len(bars) < 5:
        warnings.append("K 线不足 5 根，短周期指标无法可靠计算。")
    return bars, warnings


def sma_series(values: list[float], n: int) -> list[float | None]:
    out: list[float | None] = []
    running = 0.0
    for i, v in enumerate(values):
        running += v
        if i >= n:
            running -= values[i - n]
        out.append(round(running / n, 4) if i >= n - 1 else None)
    return out


def mean(values: list[float]) -> float | None:
    return sum(values) / len(values) if values else None


def detect_limit_pct(code: str | None, override: float | None) -> float:
    if override is not None:
        return override
    c = (code or "").lower()
    digits = "".join(ch for ch in c if ch.isdigit())
    if c.startswith("bj") or digits.startswith(("8", "43", "920")):
        return 30.0
    if digits.startswith(("300", "301", "688", "689")):
        return 20.0
    return 10.0


def is_limit_up_bar(bar: dict[str, Any], prev_close: float | None, limit_pct: float) -> bool:
    if prev_close is None or prev_close <= 0:
        return False
    close = bar["close"]
    high = bar["high"]
    chg_pct = (close / prev_close - 1.0) * 100.0
    if bar.get("limit_up_price") and bar["limit_up_price"] > 0:
        lp = bar["limit_up_price"]
        return close >= lp - 0.005 and high <= close + 0.02
    return chg_pct >= limit_pct - 0.25 and high <= close * 1.002


def status_item(item_id: str, name: str, kind: str, status: str, basis: str, evidence: dict[str, Any], note: str = "") -> dict[str, Any]:
    return {
        "id": item_id,
        "name": name,
        "kind": kind,  # gate | pattern | risk
        "status": status,  # met | not_met | needs_data (for risk, met = 风险触发)
        "basis": basis,  # 原话归纳 / 工程参数 / 外部书稿对照
        "evidence": evidence,
        "note": note,
    }


def analyze(
    bars: list[dict[str, Any]],
    warnings: list[str] | None = None,
    *,
    code: str | None = None,
    limit_pct_override: float | None = None,
    market_cap_yi: float | None = None,
    min_price: float = 5.0,
    max_price: float = 10.0,
    max_mv_yi: float = 100.0,
    box_days: int = 15,
    box_max_range_pct: float = 12.0,
    vol_breakout: float = 1.5,
    stagnation_bias: float = 15.0,
    stagnation_chg: float = 2.0,
    pre_cross_near_pct: float = 1.5,
    auction_gain_pct: float | None = None,
    auction_amount_wan: float | None = None,
    prev_auction_amount_wan: float | None = None,
) -> dict[str, Any]:
    warnings = list(warnings or [])
    n = len(bars)
    closes = [b["close"] for b in bars]
    highs = [b["high"] for b in bars]
    lows = [b["low"] for b in bars]
    opens = [b["open"] for b in bars]
    vols = [b["volume"] for b in bars]
    limit_pct = detect_limit_pct(code, limit_pct_override)

    # Data quality checks
    big_gap_days = []
    field_mismatch_days = []
    for i in range(1, n):
        chg = (closes[i] / closes[i - 1] - 1.0) * 100.0
        if abs(chg) > limit_pct + 2.0:
            big_gap_days.append(bars[i]["date"])
        # compare with exchange/change_pct if supplied? left out: exchange alias is turnover_rate
    if big_gap_days:
        warnings.append(
            f"以下交易日收盘价跳变幅度超过 {limit_pct + 2.0:.0f}%：{big_gap_days[:5]}"
            "。请确认 K 线是否使用前复权数据，除权缺口会扭曲均线与涨停统计。"
        )

    ma_windows = (5, 10, 20, 30, 60, 75, 120)
    mas = {w: sma_series(closes, w) for w in ma_windows}
    last = bars[-1]
    prev = bars[-2] if n >= 2 else None
    last_chg_pct = round((closes[-1] / closes[-2] - 1.0) * 100.0, 2) if n >= 2 else None

    ma_summary: dict[str, Any] = {}
    for w in ma_windows:
        val = mas[w][-1]
        ma_summary[f"ma{w}"] = round(val, 3) if val is not None else None
        prev5 = mas[w][-6] if n >= w + 5 else None
        ma_summary[f"ma{w}_slope5_pct"] = round((val / prev5 - 1.0) * 100.0, 2) if val is not None and prev5 else None

    ma5, ma10, ma20, ma30 = mas[5][-1], mas[10][-1], mas[20][-1], mas[30][-1]
    ma_bull_5_10_20 = bool(ma5 is not None and ma10 is not None and ma20 is not None and ma5 > ma10 > ma20)
    ma_full_bull_20_30 = bool(ma_bull_5_10_20 and ma30 is not None and ma20 > ma30)
    ma_bear_5_10_20 = bool(ma5 is not None and ma10 is not None and ma20 is not None and ma5 < ma10 < ma20)

    # Volume ratios (explicit denominators to avoid "量比" ambiguity)
    prev5_vols = vols[-6:-1] if n >= 6 else []
    prev20_vols = vols[-21:-1] if n >= 21 else []
    avg5_prev_vol = mean(prev5_vols)
    avg20_prev_vol = mean(prev20_vols)
    vol_ratio_5 = round(vols[-1] / avg5_prev_vol, 2) if avg5_prev_vol and avg5_prev_vol > 0 else None
    vol_ratio_20 = round(vols[-1] / avg20_prev_vol, 2) if avg20_prev_vol and avg20_prev_vol > 0 else None

    # Limit-up statistics
    lu_flags = [False] + [is_limit_up_bar(bars[i], closes[i - 1], limit_pct) for i in range(1, n)]
    def streak_ending_at(idx: int) -> int:
        s = 0
        j = idx
        while j >= 0 and lu_flags[j]:
            s += 1
            j -= 1
        return s

    max_streak_20 = 0
    for i in range(max(0, n - 20), n):
        max_streak_20 = max(max_streak_20, streak_ending_at(i))
    max_streak_all = max((streak_ending_at(i) for i in range(n)), default=0)
    lu_count_10 = sum(1 for x in lu_flags[-10:] if x)
    lu_count_20 = sum(1 for x in lu_flags[-20:] if x)
    lu_dates_20 = [bars[i]["date"] for i in range(max(0, n - 20), n) if lu_flags[i] and bars[i]["date"]]

    # 20-day position & box stats
    win20_start = max(0, n - 20)
    high_20 = max(highs[win20_start:])
    low_20 = min(lows[win20_start:])
    pos_20 = (closes[-1] - low_20) / (high_20 - low_20) if high_20 > low_20 else 0.5
    drawdown_from_20_high_pct = round((closes[-1] / high_20 - 1.0) * 100.0, 2)

    # Market cap: CLI override or CSV column (yuan -> yi when > 1e7)
    resolved_mv = market_cap_yi
    mv_source = "CLI --market-cap-yi"
    if resolved_mv is None and last.get("total_mv") is not None:
        raw_mv = last["total_mv"]
        resolved_mv = round(raw_mv / 1e8, 2) if raw_mv > 1e7 else round(raw_mv, 2)
        mv_source = "CSV/JSON total_mv 列"

    # ---------------- Gates & patterns ----------------
    checks: list[dict[str, Any]] = []

    # 1. 价格 / 市值 (52条审美, C工程边界)
    price_ok = min_price <= closes[-1] <= max_price
    if resolved_mv is None:
        checks.append(status_item(
            "aesthetic_price_mv", "审美·价格与市值区间", "gate", "needs_data", "原话归纳+工程边界",
            {"close": closes[-1], "price_range": [min_price, max_price], "price_in_range": price_ok, "total_mv_yi": None},
            "已能判断价格，但缺少总市值，无法核对市值门槛。可通过 --market-cap-yi（亿元）补入。",
        ))
    else:
        mv_ok = resolved_mv < max_mv_yi
        checks.append(status_item(
            "aesthetic_price_mv", "审美·价格与市值区间", "gate",
            "met" if (price_ok and mv_ok) else "not_met", "原话归纳+工程边界",
            {"close": closes[-1], "price_range": [min_price, max_price], "price_in_range": price_ok,
             "total_mv_yi": resolved_mv, "max_mv_yi": max_mv_yi, "mv_in_range": mv_ok, "mv_source": mv_source},
            "价格上下限原转写边界待回听（底稿归纳约5–10元）；市值<100亿来自第52条原话。",
        ))

    # 2. 涨停基因（近10/20日涨停 + 窗口内最高连板）
    gene_ok = lu_count_10 >= 1 or lu_count_20 >= 1
    checks.append(status_item(
        "aesthetic_limit_gene", "审美·涨停与连板基因", "gate", "met" if gene_ok else "not_met", "原话归纳",
        {"limit_up_pct_used": limit_pct, "limit_up_count_10d": lu_count_10, "limit_up_count_20d": lu_count_20,
         "limit_up_dates_20d": lu_dates_20, "max_consecutive_in_20d": max_streak_20,
         "max_consecutive_in_input": max_streak_all, "current_consecutive": streak_ending_at(n - 1)},
        "原话提「前十天、前二十天有没有过涨停」及「历史有没有两板基因」；max_consecutive_in_input 受输入 K 线长度限制。",
    ))

    # 3. 箱体整理后放量突破（洗盘/震仓的工程代理，不是主力行为证明）
    box_info: dict[str, Any] = {"required_prior_days": box_days}
    box_breakout_status = "needs_data"
    if n >= box_days + 2:
        prior = bars[-(box_days + 1):-1]
        p_high = max(b["high"] for b in prior)
        p_low = min(b["low"] for b in prior)
        p_range_pct = (p_high - p_low) / p_low * 100.0 if p_low > 0 else 999.0
        tight = p_range_pct <= box_max_range_pct
        breakout = closes[-1] > p_high
        vol_ok = (vol_ratio_5 is not None and vol_ratio_5 >= vol_breakout)
        box_vol_first5 = mean([b["volume"] for b in prior[:5]])
        box_vol_last5 = mean([b["volume"] for b in prior[-5:]])
        shrink = (box_vol_last5 / box_vol_first5 < 1.0) if box_vol_first5 and box_vol_last5 else None
        box_info.update({
            "prior_box_high": round(p_high, 3), "prior_box_low": round(p_low, 3),
            "prior_box_range_pct": round(p_range_pct, 2), "box_tight": tight,
            "close_above_box_high": breakout, "vol_ratio_vs_prior_5d": vol_ratio_5,
            "vol_ok": vol_ok, "box_volume_last5_vs_first5_shrink": shrink,
        })
        box_breakout_status = "met" if (tight and breakout and vol_ok) else "not_met"
    box_info["criteria"] = f"前{box_days}日振幅≤{box_max_range_pct}%、收盘突破箱体上沿、当日量/前5日均量≥{vol_breakout}"
    checks.append(status_item(
        "pattern_box_breakout", "图形·箱体整理后放量突破（工程代理）", "pattern", box_breakout_status, "工程参数",
        box_info, "仅说明价格缩量整理与放量突破的量价事实，不能证明「主力洗盘」。",
    ))

    # 4. 缩量回踩均线止跌（工程代理）
    pull_info: dict[str, Any] = {}
    pull_status = "needs_data"
    if n >= 21 and ma10 is not None and ma20 is not None:
        d10 = abs(closes[-1] / ma10 - 1.0) * 100.0
        d20 = abs(closes[-1] / ma20 - 1.0) * 100.0
        near_ma = min(d10, d20) <= 3.0
        body = abs(closes[-1] - opens[-1])
        lower_shadow = min(opens[-1], closes[-1]) - lows[-1]
        bullish_or_shadow = closes[-1] >= opens[-1] or (body > 0 and lower_shadow >= 1.5 * body) or (body == 0 and lower_shadow > 0)
        vol_shrink = vol_ratio_5 is not None and vol_ratio_5 <= 0.85
        trend_ok = ma20 >= mas[20][-6] if n >= 26 and mas[20][-6] is not None else True
        pull_info = {"dist_ma10_pct": round(d10, 2), "dist_ma20_pct": round(d20, 2),
                     "near_ma_3pct": near_ma, "bullish_or_lower_shadow": bullish_or_shadow,
                     "vol_ratio_vs_prior_5d": vol_ratio_5, "vol_shrink": vol_shrink, "ma20_not_falling_5d": trend_ok}
        pull_status = "met" if (near_ma and bullish_or_shadow and vol_shrink and trend_ok) else "not_met"
    checks.append(status_item(
        "pattern_pullback_shrink", "图形·缩量回踩均线承接（工程代理）", "pattern", pull_status, "工程参数",
        pull_info, "观察 MA10/MA20 附近缩量企稳；未结合板块与大盘环境时不构成独立买点。",
    ))

    # 5. 竞价弱转强（885/1165 原话语境：必须有次日竞价，日线不可代替）
    prev_turnover = prev.get("turnover_rate") if prev else None
    prev_chg = round((closes[-2] / closes[-3] - 1.0) * 100.0, 2) if n >= 3 else None
    wts_evidence: dict[str, Any] = {
        "prev_bar_turnover_rate_pct": prev_turnover, "prev_bar_change_pct": prev_chg,
        "auction_gain_pct": auction_gain_pct, "auction_amount_wan": auction_amount_wan,
        "prev_auction_amount_wan": prev_auction_amount_wan,
    }
    if auction_gain_pct is None:
        wts_status = "needs_data"
        wts_note = "日线无法核验次日竞价弱转强。须补次日 9:25 竞价涨幅（--auction-gain-pct）及竞价量能（--auction-amount-wan 与 --prev-auction-amount-wan）。第885条原话明确：前日烂板当天没有确定点，确认在次日竞价。"
    else:
        auction_open_high = auction_gain_pct > 0
        if auction_amount_wan is not None and prev_auction_amount_wan and prev_auction_amount_wan > 0:
            a_ratio = round(auction_amount_wan / prev_auction_amount_wan, 2)
            wts_evidence["auction_amount_vs_prev_ratio"] = a_ratio
            auction_burst = a_ratio >= 1.5
        else:
            wts_evidence["auction_amount_vs_prev_ratio"] = None
            auction_burst = None
        wts_evidence["high_open_ok"] = auction_open_high
        wts_evidence["auction_burst_ok"] = auction_burst
        if auction_burst is None:
            wts_status = "needs_data"
            wts_note = "已知竞价涨幅，仍缺竞价成交额对比，无法核对「爆量」条件。"
        else:
            wts_status = "met" if (auction_open_high and auction_burst) else "not_met"
            wts_note = "仅核对次日高开与竞价成交额放大；前日是否烂板/换手及题材大小仍需人工核对。第885条60%换手与竞价「一个多亿」均为当日个股案例数值，不作通用阈值。"
    checks.append(status_item(
        "pattern_weak_to_strong", "战法·竞价弱转强次日确认（885）", "pattern", wts_status, "原话归纳", wts_evidence, wts_note,
    ))

    # 6. 520 战法：抖音 141 原话口径 vs 外部书稿口径分开输出
    ma5_now, ma5_prev = mas[5][-1], mas[5][-2]
    ma20_now, ma20_prev = mas[20][-1], mas[20][-2]
    ma5_turn_down = bool(ma5_now is not None and ma5_prev is not None and ma5_now < ma5_prev)
    dy520 = {"status": "needs_data", "basis": "抖音141原话归纳", "note": ""}
    book520 = {"status": "needs_data", "basis": "外部书稿对照（E级）", "note": "书稿口径未经抖音逐字稿证实，141原话口径见 douyin_520。"}
    if n >= 25 and None not in (ma5_now, ma5_prev, ma20_now, ma20_prev, mas[30][-1]):
        # Cross-up index within last 10 bars
        cross_idx = None
        for j in range(max(1, n - 10), n):
            a, b = mas[5][j - 1], mas[20][j - 1]
            c, d = mas[5][j], mas[20][j]
            if None not in (a, b, c, d) and a <= b and c > d:
                cross_idx = j
                break
        ma5_rising = ma5_now > ma5_prev
        dist_to_ma20_pct = round((ma20_now - ma5_now) / closes[-1] * 100.0, 2)
        near_below = 0 <= dist_to_ma20_pct <= pre_cross_near_pct
        just_crossed = cross_idx is not None and cross_idx >= n - 2
        pre_cross_met = ma5_rising and (near_below or just_crossed)
        # Exit rule in #141: once cross completed, MA5 slight turn down = take profit; MA5 cross below MA20 = full exit
        dy520 = {
            "status": "met" if pre_cross_met else "not_met",
            "basis": "抖音141原话归纳",
            "evidence": {
                "ma5": ma5_now, "ma20": ma20_now, "ma30": mas[30][-1],
                "ma5_rising_1d": ma5_rising, "ma20_minus_ma5_pct_of_price": dist_to_ma20_pct,
                "near_below_ma20": near_below, "cross_up_within_2d": just_crossed,
                "ma5_turned_down": ma5_turn_down,
            },
            "note": "141原话：大阴线下跌止跌后小阴小阳横盘三四天，5日线拐头、即将上穿20日线时进场（等完全上穿就迟了）；属套利。离场两档：5日线刚一点拐头就走，完全离场是5日线下穿20日线。下方风险检查单列。",
        }
        # book 520: MA20 flat/up + recent cross within 3 bars + latest bullish close above cross-day close
        book_ok = False
        book_ev: dict[str, Any] = {"ma20_slope5_pct": ma_summary["ma20_slope5_pct"], "cross_index_found": cross_idx}
        if cross_idx is not None:
            cross_close = closes[cross_idx]
            book_ev.update({"cross_date": bars[cross_idx]["date"], "cross_day_close": cross_close,
                            "latest_bullish": closes[-1] > opens[-1], "close_above_cross_close": closes[-1] > cross_close,
                            "days_since_cross": n - 1 - cross_idx})
            ma20_flat_up = (ma_summary["ma20_slope5_pct"] is not None and ma_summary["ma20_slope5_pct"] >= -0.2)
            book_ok = (ma20_flat_up and (n - 1 - cross_idx) <= 2 and closes[-1] > opens[-1] and closes[-1] > cross_close)
        book520 = {
            "status": "met" if book_ok else "not_met", "basis": "外部书稿对照（E级）", "evidence": book_ev,
            "note": "书稿版 520 要求20日线走平/向上、金叉后次日收阳确认；与抖音141「提前在即将上穿时进场、做短线套利」的时点不同，二者不要混用。",
        }
    checks.append(status_item("douyin_520_pre_cross", "战法·520套利（抖音141口径）", "pattern", dy520["status"], dy520["basis"], dy520.get("evidence", {}), dy520["note"]))
    checks.append(status_item("book_520_confirm", "战法·520确认（书稿口径对照，非原话）", "pattern", book520["status"], book520["basis"], book520.get("evidence", {}), book520["note"]))

    # 7. 风险项（met = 风险信号触发）
    body_abs = abs(closes[-1] - opens[-1])
    upper_shadow = highs[-1] - max(opens[-1], closes[-1])
    long_upper = upper_shadow >= max(0.01, 1.5 * max(body_abs, 0.005))
    bias_pct = round((closes[-1] / ma20 - 1.0) * 100.0, 2) if ma20 else None
    stagnation_cond = (
        bias_pct is not None and vol_ratio_5 is not None
        and bias_pct >= stagnation_bias and vol_ratio_5 >= vol_breakout
        and (last_chg_pct is not None and last_chg_pct <= stagnation_chg or long_upper)
    )
    checks.append(status_item(
        "risk_high_volume_stagnation", "风险·高位放量滞涨/长上影", "risk",
        "needs_data" if ma20 is None or vol_ratio_5 is None else ("met" if stagnation_cond else "not_met"),
        "原话归纳+工程参数",
        {"bias_vs_ma20_pct": bias_pct, "bias_threshold_pct": stagnation_bias, "vol_ratio_vs_prior_5d": vol_ratio_5,
         "change_pct": last_chg_pct, "long_upper_shadow": long_upper},
        "触发后按664/807语境警惕出货或兑现；仍需核对位置与板块。",
    ))

    # Risk: MA5 turn-down / cross-below after recent strength (141 exit discipline proxy)
    exit_warn = bool(ma5_now is not None and ma20_now is not None and (ma5_now < ma20_now or (ma5_turn_down and n >= 25)))
    checks.append(status_item(
        "risk_ma5_weakening", "风险·短期5日线走弱/下穿（141离场纪律代理）", "risk",
        "needs_data" if ma5_now is None else ("met" if exit_warn else "not_met"), "原话归纳",
        {"ma5": ma5_now, "ma20": ma20_now, "ma5_down_1d": ma5_turn_down, "ma5_below_ma20": ma5_now < ma20_now if ma5_now and ma20_now else None},
        "141原话语境针对520套利仓：上穿成立后的拐头即离场信号；不可机械外推到所有波段仓，波段仓仍看20日线趋势。",
    ))

    # Risk: broken-board heavy drawdown (断板/退潮代理)
    recent_lu = any(lu_flags[-4:-1]) if n >= 4 else False
    recent_bad = (last_chg_pct is not None and last_chg_pct <= -5.0) or any(
        (closes[i] / closes[i - 1] - 1.0) * 100.0 <= -5.0 for i in range(max(1, n - 2), n)
    )
    broken_heavy = recent_lu and recent_bad and closes[-1] < max(highs[-3:])
    checks.append(status_item(
        "risk_broken_limit_withdrawal", "风险·近端涨停断板后大跌/退潮", "risk",
        "not_met" if n < 4 else ("met" if broken_heavy else "not_met"), "原话归纳+工程参数",
        {"limit_up_in_prior_3d": recent_lu, "big_drop_within_2d_or_today": recent_bad, "last_change_pct": last_chg_pct},
        "触发提示可能进入断板负反馈/鱼尾区，按715/779纪律优先检查预期失效。",
    ))

    gate_items = [c for c in checks if c["kind"] == "gate"]
    pattern_items = [c for c in checks if c["kind"] == "pattern"]
    active_risks = [c["name"] for c in checks if c["kind"] == "risk" and c["status"] == "met"]
    missing_data = [c["name"] for c in checks if c["status"] == "needs_data"]

    return {
        "input_summary": {
            "code": code, "bars_count": n, "start_date": bars[0]["date"], "end_date": last["date"],
            "last_close": closes[-1], "last_change_pct": last_chg_pct,
            "limit_up_pct_assumed": limit_pct,
            "data_quality_warnings": warnings,
        },
        "technical_snapshot": {
            "moving_averages": ma_summary,
            "ma_bull_5_10_20": ma_bull_5_10_20, "ma_bull_5_10_20_30": ma_full_bull_20_30,
            "ma_bear_5_10_20": ma_bear_5_10_20,
            "volume_ratio_vs_prior_5d": vol_ratio_5, "volume_ratio_vs_prior_20d": vol_ratio_20,
            "high_20d": round(high_20, 3), "low_20d": round(low_20, 3),
            "close_position_in_20d_range": round(pos_20, 3),
            "drawdown_from_20d_high_pct": drawdown_from_20_high_pct,
            "ma75_technical_only_not_75A_code": ma_summary["ma75"],
        },
        "aesthetic_three_factors_summary": {
            "graphic_checks": [c for c in checks if c["id"].startswith(("pattern_", "douyin_520"))],
            "price_mv_check": next(c for c in checks if c["id"] == "aesthetic_price_mv"),
            "limit_gene_check": next(c for c in checks if c["id"] == "aesthetic_limit_gene"),
            "imagination_check": {
                "status": "manual_required",
                "note": "想象力（题材新鲜度、多重概念、故事空间）无法从K线计算；必须核对最新公司公告是否澄清业务、是否蹭已被证伪概念。",
            },
        },
        "checks": checks,
        "summary": {
            "gates_met": [c["name"] for c in gate_items if c["status"] == "met"],
            "gates_not_met": [c["name"] for c in gate_items if c["status"] == "not_met"],
            "gates_needs_data": [c["name"] for c in gate_items if c["status"] == "needs_data"],
            "patterns_met": [c["name"] for c in pattern_items if c["status"] == "met"],
            "risk_flags_triggered": active_risks,
            "needs_data_items": missing_data,
        },
        "boundary_notes": [
            "第52条 75A 与均线无关：抖音第180条的「75A/75B/75C/36D」是图上离压力位有空间的档位代号；ma75_technical_only_not_75A_code 只是普通均线数值，不等于75A。",
            "520 在抖音141原话与外部书稿中的触发时点不同，本脚本分别计算，不可混称。",
        ],
        "disclaimer": DISCLAIMER,
    }


def render_text(report: dict[str, Any]) -> str:
    info = report["input_summary"]
    lines = [
        f"=== K 线确定性分析 | {info['code'] or '未填代码'} | {info['start_date']} → {info['end_date']} | 共 {info['bars_count']} 根 ===",
        f"收盘：{info['last_close']}（当日涨跌 {info['last_change_pct']}%） | 涨停幅度按 {info['limit_up_pct_assumed']}% 统计",
    ]
    for w in info["data_quality_warnings"]:
        lines.append(f"⚠️ 数据质量：{w}")
    ts = report["technical_snapshot"]
    lines.append(f"均线：{ts['moving_averages']}")
    lines.append(f"量比(当日/前5日均量)={ts['volume_ratio_vs_prior_5d']}，(当日/前20日均量)={ts['volume_ratio_vs_prior_20d']}；20日区间位置={ts['close_position_in_20d_range']}")
    lines.append("")
    lines.append("【逐项条件核对】met=条件成立/风险触发，not_met=不成立，needs_data=缺数据")
    for c in report["checks"]:
        lines.append(f"- [{c['status']}] {c['name']}（{c['kind']} / {c['basis']}）")
        if c["note"]:
            lines.append(f"    说明：{c['note']}")
        if c["evidence"]:
            lines.append(f"    证据：{json.dumps(c['evidence'], ensure_ascii=False)}")
    lines.append("")
    lines.append("【汇总】")
    for k, v in report["summary"].items():
        lines.append(f"  {k}: {', '.join(v) if v else '无'}")
    lines.append("")
    for note in report["boundary_notes"]:
        lines.append(f"注：{note}")
    lines.append(report["disclaimer"])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", help="日线 CSV 或 JSON 文件路径（支持中文列名及 date/open/high/low/close或last/volume/turnover_rate或exchange）")
    parser.add_argument("--code", help="证券代码（如 sz002212 / 300340 / 688001），用于自动判定涨停幅度 10%%/20%%/30%%")
    parser.add_argument("--limit-pct", type=float, default=None, help="手动指定涨停幅度百分数（如 10、20、5）")
    parser.add_argument("--market-cap-yi", type=float, default=None, help="总市值（亿元），不填则尝试读 K 线里的总市值列，仍无则标 needs_data")
    parser.add_argument("--min-price", type=float, default=5.0, help="审美价格下限（默认5.0，工程边界）")
    parser.add_argument("--max-price", type=float, default=10.0, help="审美价格上限（默认10.0，工程边界）")
    parser.add_argument("--max-mv-yi", type=float, default=100.0, help="审美市值上限亿元（默认100，第52条原话）")
    parser.add_argument("--box-days", type=int, default=15, help="箱体观察天数（默认15，不含最新一根）")
    parser.add_argument("--box-max-range-pct", type=float, default=12.0, help="箱体最大振幅百分数（默认12.0，工程参数）")
    parser.add_argument("--vol-breakout", type=float, default=1.5, help="放量倍数阈值：当日量/前5日均量（默认1.5，工程参数）")
    parser.add_argument("--stagnation-bias", type=float, default=15.0, help="高位乖离阈值：收盘高于MA20百分数（默认15）")
    parser.add_argument("--stagnation-chg", type=float, default=2.0, help="滞涨当日涨幅上限百分数（默认2.0）")
    parser.add_argument("--pre-cross-near-pct", type=float, default=1.5, help="抖音141口径：MA5距MA20下方多近算即将上穿（默认占股价1.5%%）")
    parser.add_argument("--auction-gain-pct", type=float, default=None, help="次日竞价涨幅百分数（补入后才会核验竞价弱转强）")
    parser.add_argument("--auction-amount-wan", type=float, default=None, help="次日竞价成交额（万元）")
    parser.add_argument("--prev-auction-amount-wan", type=float, default=None, help="参考基准竞价成交额（万元，如昨日或近期同时段均值）")
    parser.add_argument("--json", action="store_true", help="输出 JSON 而非文本")
    parser.add_argument("--out", help="把 JSON 报告另存到指定文件路径")
    args = parser.parse_args()

    try:
        bars, warnings = load_bars(args.input)
        report = analyze(
            bars, warnings,
            code=args.code, limit_pct_override=args.limit_pct, market_cap_yi=args.market_cap_yi,
            min_price=args.min_price, max_price=args.max_price, max_mv_yi=args.max_mv_yi,
            box_days=args.box_days, box_max_range_pct=args.box_max_range_pct, vol_breakout=args.vol_breakout,
            stagnation_bias=args.stagnation_bias, stagnation_chg=args.stagnation_chg, pre_cross_near_pct=args.pre_cross_near_pct,
            auction_gain_pct=args.auction_gain_pct, auction_amount_wan=args.auction_amount_wan,
            prev_auction_amount_wan=args.prev_auction_amount_wan,
        )
    except (ValueError, json.JSONDecodeError, csv.Error) as e:
        print(f"输入错误：{e}", file=sys.stderr)
        return 2

    if args.out:
        Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(render_text(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
