#!/usr/bin/env python3
"""Build references/12-source-map.md and verify local transcript anchors.

Whitelist design: a token is treated as a cited video ID only when it appears in
the actual local transcript filename whitelist (not merely looking numeric).
Direct-quote anchors of form `<ID>「...」` are strictly checked against the local
corpus; if any are missing, the script exits with code 1 (non-zero).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

SKILL_ROOT = Path(os.environ.get("YE_REN_SKILL_ROOT", str(Path(__file__).resolve().parents[1])))
TRANSCRIPT_REL = Path("corpus/source/野人蒸馏全部资料-整理版/02_逐字稿/逐字稿-1342份")
PILLAR_HEADING_RE = re.compile(r"^## ([一二三四五六七])、(.+)")
RULE_RE = re.compile(r"^(\d+)\.\s+\*\*(.+?)\*\*")
TOKEN_RE = re.compile(r"(?<![A-Za-z0-9-])(?:new-\d+|extra-\d+|\d{1,4})(?![A-Za-z0-9-])")
ANCHOR_RE = re.compile(r"(?<![0-9-])(new-\d+|extra-\d+|\d{1,4})(?=「)")
UNIT_CHARS = set("%%％万亿圆元块毛板成倍数分只个家天日点角线层手亿")
NON_ID_PREV = ("MA", "ma", "前", "近", "第", "超", "大于", "小于", "低于")


def collect_transcript_index(root: Path) -> tuple[dict[str, list[str]], dict[str, str]]:
    tdir = root / TRANSCRIPT_REL
    index: dict[str, list[str]] = {}
    if tdir.exists():
        for p in sorted(tdir.glob("*.md")):
            if p.name.endswith("-transcript-whisper.md"):
                vid = p.name.removesuffix("-transcript-whisper.md")
                index.setdefault(vid, []).append(str(p.relative_to(root)))
    special: dict[str, str] = {}
    for key, needle in (("聊技术32", "liao-ji-shu-32"), ("聊技术35", "liao-ji-shu-35")):
        matches = [rel for vid, rels in index.items() for rel in rels if needle in vid]
        if matches:
            special[key] = matches[0]
    return index, special


def _clean_non_citations(text: str) -> str:
    s = re.sub(r"`[^`]*`", "", text)
    s = re.sub(r"^\s*\d+\.\s*", "", s)  # leading list number
    s = re.sub(r"\d{4}\s*[-年/.]\s*\d{1,2}\s*[-月/.]\s*\d{1,2}日?", " ", s)  # dates
    s = re.sub(r"\d{1,2}:\d{2}(?::\d{2})?", " ", s)  # times like 11:38
    s = re.sub(r"\d+\.\d+", " ", s)  # decimals like 10.01
    s = re.sub(r"\d+\s*[–—~～]\s*\d+", " ", s)  # en-dash ranges like 15–20 (keep / for ID lists like 675/677)
    s = re.sub(r"\d+(?:\.\d+)?%", " ", s)  # percentages
    s = re.sub(r"\d+\s*(?:万|亿|块|元|毛|分|层|手)", " ", s)  # explicit currency/volume units
    s = re.sub(r"\d+(?:\s*/\s*\d+)+\s*日?(?:均线|线)", " ", s)  # MA lists like 10/20/30 日线
    s = re.sub(r"\d+\s*日?均线|\d+\s*日线", " ", s)  # single MA like 20 日线
    return s


def _is_citation_position(clean: str, start: int, end: int, token: str = "") -> bool:
    before = clean[:start]
    after = clean[end:]
    # (a) directly before Chinese quote bracket 「 or after short noun 原话 before 「
    if after.startswith("「") or re.match(r"^\s*原话\s*「", after):
        return True
    # (a2) long explicit IDs like new-N / extra-... are unambiguous citation tokens
    if token.startswith(("new-", "extra-")):
        return True
    # (a3) directly followed by parenthesized date/remark like 475（2026-...）or 713（逐字稿）
    if after.lstrip().startswith(("（", "(")):
        return True
    # (b) immediately after closing bold marker, colon, clause semicolon, period, or conjunction
    b = before.rstrip()
    if not b or b.endswith(("**", "：", ":", "；", ";", "。", "与", "及", "和", "或")):
        return True
    # (c) inside parentheses ONLY when inner prefix before current token is a numeric ID list (or empty / 映射 / 编号)
    lp = max(before.rfind("（"), before.rfind("("))
    rp = max(before.rfind("）"), before.rfind(")"))
    if lp > rp:
        inner = before[lp + 1:].strip()
        if inner == "" or re.fullmatch(r"[\d\s、，,/;；]+", inner) or inner.startswith(("映射", "编号")):
            return True
    # (d) continuation of an ID list via 、 or / (e.g., 713、795、807)
    tail = before[-12:]
    if re.search(r"[、/]\s*$", tail) or re.search(r"\d{1,4}\s*[、/]\s*(?:\d{1,4}\s*[、/]\s*)*$", tail):
        return True
    return False


def extract_cited_ids(line: str, valid_ids: set[str]) -> list[str]:
    clean = _clean_non_citations(line)
    found: list[str] = []
    for m in TOKEN_RE.finditer(clean):
        tok = m.group(0)
        if tok not in valid_ids:
            continue
        if re.fullmatch(r"(?:19|20)\d{2}", tok):
            continue
        # Exclude ordinals like 第 4 条 / 断点 8 / 节 5
        left_stripped = clean[:m.start()].rstrip()
        right_stripped = clean[m.end():].lstrip()
        if any(left_stripped.endswith(p) for p in ("第", "断点", "反例", "页", "集")):
            continue
        if right_stripped and right_stripped[0] in ("条", "页", "节", "板", "天") and not right_stripped.startswith("「"):
            continue
        if right_stripped.startswith(("多", "成", "倍")) and not right_stripped.startswith("多条件"):
            # e.g., "60 多" leftover inside notes
            continue
        if not _is_citation_position(clean, m.start(), m.end(), tok):
            continue
        if tok not in found:
            found.append(tok)
    return found


def paths_for(tokens: list[str], index: dict[str, list[str]], special: dict[str, str]) -> list[str]:
    out: list[str] = []
    for t in tokens:
        rels = index.get(t) or ([special[t]] if t in special else [])
        for rel in rels:
            if rel not in out:
                out.append(rel)
    return out


def render_md_cell(paths: list[str]) -> str:
    if not paths:
        return "—"
    return "<br>".join(f"`{p}`" for p in paths)


def build_markdown(root: Path) -> tuple[str, dict]:
    index, special = collect_transcript_index(root)
    valid_ids = set(index.keys())
    refs_dir = root / "references"

    # 1. Parse 50 rules
    p50 = (refs_dir / "01-seven-pillars-50-rules.md").read_text(encoding="utf-8-sig")
    current_pillar = ""
    rule_rows: list[tuple[str, str, str, list[str], list[str]]] = []
    for raw_line in p50.splitlines():
        line = raw_line.strip()
        pm = PILLAR_HEADING_RE.match(line)
        if pm:
            current_pillar = pm.group(2)
            continue
        rm = RULE_RE.match(line)
        if rm and current_pillar and "50" not in current_pillar:
            # Extract tokens also including aliases written like 聊技术 35 集
            # Parse citations from BOTH title parentheses and body (list number stripped inside helper)
            ids = extract_cited_ids(line, valid_ids)
            if "聊技术 35" in line and "聊技术35" not in ids:
                ids.append("聊技术35")
            if "聊技术 32" in line and "聊技术32" not in ids:
                ids.append("聊技术32")
            # Missing check on explicit video numbers quoted directly is handled globally
            paths = paths_for(ids, index, special)
            rule_rows.append((current_pillar, rm.group(1), rm.group(2), ids, paths))

    # 2. Curated key topics (strategies, aesthetics, and newly cross-checked items)
    topics = [
        ("去弱留强", ["713", "795", "807", "726", "715", "51"]),
        ("分歧转一致（第二次买点）", ["792", "785", "690", "713", "675", "677"]),
        ("弱势切抱团 / 分歧切核心", ["754", "758", "759", "763", "845", "1216", "1215", "829", "828"]),
        ("高切低", ["529", "763", "739", "731", "732", "715"]),
        ("要信早信", ["713", "750", "743", "718", "715"]),
        ("锁定龙头套利", ["795", "798", "801"]),
        ("波段接入点 / 离场点（含红肥绿瘦）", ["807", "783", "1201", "389", "1001", "1051", "1198"]),
        ("二次回踩", ["1201", "886"]),
        ("弱转强（竞价爆量高开/换庄/价格笼子）", ["885", "1165"]),
        ("回封逻辑", ["1165"]),
        ("洗盘 / 出货分辨（含 60 分钟红肥绿寿）", ["1103", "747", "998", "1001", "1051"]),
        ("一肉三吃（聊技术35）", ["聊技术35", "475"]),
        ("扶老太太下楼梯（聊技术32）", ["聊技术32", "501", "332"]),
        ("补涨龙禁区 / 穿越谨慎", ["721", "547", "872"]),
        ("冰点套利与冰点定义", ["767", "821", "822", "943", "766"]),
        ("抢跑逻辑 / 干净的交易 / 反对做 T", ["742", "1138", "1131"]),
        ("慢就是快", ["1110", "1197", "1213", "1214", "1222"]),
        ("选股审美三要素（第 52 条）", []),
        ("审美后去弱留强（第 51 条）", ["51"]),
        ("机构主导期大市值审美（第 340 条）", ["340"]),
        ("补录：520 战法（抖音 141 口径）", ["141", "1232"]),
        ("补录：圆弧底 75A（图面档位非 MA75）", ["180", "177", "302", "141", "106", "111"]),
        ("补录：老六玩法（空仓等确定性）", ["562"]),
        ("补录：空间板与高度压制破局", ["524", "511", "411", "309", "121"]),
        ("补入环境：情绪好坏五维判断（涨停溢价/打板修复/三天主线）", ["328", "892"]),
        ("补入：量化收割流动性与应对两句话", ["493", "619"]),
        ("反补仓纪律原话核验", ["75", "46", "152", "196", "304", "1131"]),
        ("定义层四条（交易系统/冰点/止盈止损/被埋实操）", ["942", "943", "986", "993"]),
    ]
    # Resolve 52 manually (it has no numeric id inside its own label)
    explicit_map = {
        "选股审美三要素（第 52 条）": ["52"],
        "审美后去弱留强（第 51 条）": ["51"],
        "机构主导期大市值审美（第 340 条）": ["340"],
    }

    topic_lines: list[str] = []
    for title, ids in topics:
        use_ids = explicit_map.get(title, ids)
        paths = paths_for(use_ids, index, special)
        missing_ids = [i for i in use_ids if not paths_for([i], index, special)]
        miss_str = "、".join(missing_ids) if missing_ids else "无"
        topic_lines.append(f"| {title} | {'、'.join(use_ids)} | {miss_str} | {render_md_cell(paths)} |")

    # 3. Global direct-quote anchor guard across core authored reference files
    guard_files = [
        "01-seven-pillars-50-rules.md", "02-named-strategies-20.md", "10-stock-aesthetics.md",
        "11-external-crosscheck.md", "regime.md", "gates.md", "expectation.md", "05-consistency-and-replicability.md",
    ]
    missing_anchors: list[dict] = []
    anchor_total = 0
    for fname in guard_files:
        fp = refs_dir / fname
        if not fp.exists():
            continue
        for lineno, raw_line in enumerate(fp.read_text(encoding="utf-8-sig").splitlines(), 1):
            line = raw_line.strip()
            # Skip code-fence backticks lines only if pure fence
            if line.startswith("```"):
                continue
            for am in ANCHOR_RE.finditer(line):
                vid = am.group(1)
                anchor_total += 1
                # Special case: quoted generic labels like 52「? only numeric/new-/extra- followed by 「 are anchors
                if vid not in index:
                    missing_anchors.append({"file": fname, "line": lineno, "id": vid, "context": line[max(0, am.start() - 20):am.end() + 30]})

    stats = {
        "local_transcript_ids": len(index),
        "rules_parsed": len(rule_rows),
        "topics_listed": len(topics),
        "direct_quote_anchors_checked": anchor_total,
        "missing_direct_quote_anchors": len(missing_anchors),
    }

    md = [
        "# 出处映射表（机器核验本地逐字稿）",
        "",
        "> 本文件由 `scripts/build_source_map.py` 自动生成并通过白名单与直接引文守卫校验。不要手工改表内路径；更新语料或规则后重跑脚本。",
        "",
        "## 核验摘要",
        "",
        f"- 本地逐字稿白名单 ID 数：**{stats['local_transcript_ids']}** 个（目录 `corpus/source/野人蒸馏全部资料-整理版/02_逐字稿/逐字稿-1342份/`）。",
        f"- 从 50 条规则文件解析出的规则条数：**{stats['rules_parsed']}** 条。",
        f"- 关键战法/审美/补录专题条目：**{stats['topics_listed']}** 条。",
        f"- 严格检查的直接引文锚点（形如 `编号「...」`）：**{stats['direct_quote_anchors_checked']}** 处；未在本地逐字稿定位：**{stats['missing_direct_quote_anchors']}** 处。",
        "- 生成脚本只用「本地真实存在的逐字稿文件名白名单」识别编号，并剔除 `% / 万 / 亿 / 块 / 板 / 天 / 线` 等单位前的数字，避免把价格与均线参数误当成视频编号。",
        "",
        "## 一、七支柱 50 条规则 → 本地逐字稿映射",
        "",
        "| 支柱 | 序号 | 规则标题 | 本地编号 | 本地逐字稿相对路径（均从 Skill 根目录起算） |",
        "|---|---:|---|---|---|",
    ]
    for pillar, num, title, ids, paths in rule_rows:
        id_str = "、".join(ids) if ids else "见正文归纳"
        md.append(f"| {pillar} | {num} | {title} | {id_str} | {render_md_cell(paths)} |")

    md += [
        "",
        "## 二、战法、审美与补录专题 → 本地逐字稿映射",
        "",
        "| 主题 | 本地编号/专集 | 未定位编号 | 本地逐字稿相对路径 |",
        "|---|---|---|---|",
    ]
    md.extend(topic_lines)
    md += [
        "",
        "## 三、外部队列与书稿的出处边界",
        "",
        "- S2（书稿版）独有的 `回马枪`、`上升三法`、`鲤鱼跃龙门`、`下跌起始位` 等名称**不在本地逐字稿白名单中**，因此在本映射表中不会出现它们的本地抖音路径；其内容只能在 `references/11-external-crosscheck.md` 中按 **E 级外部参考**查看。",
        "- `75A` 的抖音原话路径指向 **180 / 177 / 141** 等本地文件（图上档位代号语境），不指向书稿「75 日均线」解释。",
    ]
    return "\n".join(md) + "\n", {"stats": stats, "missing_anchors": missing_anchors}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true", help="只运行引文守卫校验，不写文件")
    parser.add_argument("--json", action="store_true", help="以 JSON 输出统计与错误")
    args = parser.parse_args()

    md, result = build_markdown(SKILL_ROOT)
    if not args.check_only and result["stats"]["missing_direct_quote_anchors"] == 0:
        (SKILL_ROOT / "references/12-source-map.md").write_text(md, encoding="utf-8")

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        s = result["stats"]
        print(f"本地逐字稿白名单 ID: {s['local_transcript_ids']} | 解析 50 条规则数: {s['rules_parsed']} | 专题映射: {s['topics_listed']}")
        print(f"直接引文锚点检查: {s['direct_quote_anchors_checked']} 处，未定位 {s['missing_direct_quote_anchors']} 处")
        for m in result["missing_anchors"]:
            print(f"MISSING {m['file']}:{m['line']} -> ID {m['id']} | {m['context']}")

    if result["stats"]["missing_direct_quote_anchors"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
