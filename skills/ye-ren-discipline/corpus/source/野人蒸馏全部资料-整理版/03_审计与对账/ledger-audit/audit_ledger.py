#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全能的野人蒸馏 数据审计与台账清洗 (2026-12-17)
只读底稿/中期文档/逐字稿文件头，产出结构化清单与审计报告。不写蒸馏结论。
"""
import re, csv, json, math, pathlib, collections

HOME = pathlib.Path.home()
LEDGER = HOME / "workspace/全能的野人蒸馏工作底稿.md"
MID = HOME / "workspace/goals/quan-neng-de-ye-ren-trading-system-distillation/files/野人蒸馏中期文档-逐字稿补齐版.md"
HF = HOME / "workspace/goals/quan-neng-de-ye-ren-trading-system-distillation/hidden_files"
OUT = HF / "ledger-audit"
OUT.mkdir(parents=True, exist_ok=True)

ID_RE = re.compile(r"\b(\d{19})\b")
DATE_RE = re.compile(r"(20\d{2}-\d{2}-\d{2}(?:[ T]\d{2}:\d{2}(?::\d{2})?)?)")
LIKE_RE = re.compile(r"点赞\s*([\d,.]+)\s*(万)?")
LIKE2_RE = re.compile(r"([\d,.]+)\s*(万)?赞")

def parse_likes(s):
    head = (s or "")[:500]
    m = LIKE_RE.search(head) or LIKE2_RE.search(head)
    if not m: return None
    try:
        v = float(m.group(1).replace(",", ""))
    except ValueError:
        return None
    if m.group(2): v *= 10000
    return int(round(v))

def first_id(s):
    m = re.search(r"ID\s*(\d{19})[，,]\s*累计", s or "")
    if m: return m.group(1)
    m = re.search(r"ID\s*[:：]?\s*(\d{19})", s or "")
    if m: return m.group(1)
    m = ID_RE.search(s or "")
    return m.group(1) if m else ""

def first_date(s):
    m = DATE_RE.search(s or "")
    return m.group(1) if m else ""

candidates = []  # dict: number,title,video_id,published,likes,source,line,section,excerpt

ledger_lines = LEDGER.read_text(errors="ignore").splitlines()
section = ""
for i, line in enumerate(ledger_lines, 1):
    if line.startswith("## "):
        section = line[3:].strip()
        continue
    s = line.strip()
    if not s.startswith("-"):
        continue
    num = title = None
    kind = ""
    m = re.match(r"^- (\d{1,4})「(.+?)」ID\s*(\d{19})", s)
    if m:
        num, title, kind = int(m.group(1)), m.group(2), "ledger_bracket"
    if num is None:
        m = re.match(r"^- (\d{1,4})[：:]\s*(.+?)[，,]\s*ID\s*(\d{19})", s)
        if m:
            num, title, kind = int(m.group(1)), m.group(2), "ledger_colon"
    if num is None and ("平铺相对第" in s or "平铺断点后第" in s) and "累计" in s:
        mnum = re.search(r"累计\s*(\d{1,4})\b", s)
        mtitle = re.match(r"^- 平铺(?:相对|断点后)第\s*\d+\s*条(?:（[^）]*）)?[：:]\s*(.+?)(?:（|；|，累计)", s)
        if mnum and mtitle:
            if "重播，未计入" in s[:60] or "重播未计入" in s[:60]:
                kind = "ledger_replay_skip"
            else:
                num, title, kind = int(mnum.group(1)), mtitle.group(1), "ledger_cumulative"
    if num is None:
        m = re.match(r"^- 平铺第\s*(\d{1,4})\s*(?:条|格)[：:]\s*(.+?)(?:（|；|。|$)", s)
        if m:
            num, title, kind = int(m.group(1)), m.group(2), "ledger_pingpu"
    if num is None:
        m = re.match(r"^- (?:旧序)?第\s*(\d{1,4})\s*条[：:]\s*(.+?)(?:（|；|。|$)", s)
        if m:
            num, title, kind = int(m.group(1)), m.group(2), "ledger_di"
    if num is None or not (1 <= num <= 2000):
        continue
    candidates.append(dict(number=num, title=(title or "").strip(), video_id=first_id(s),
                           published=first_date(s), likes=parse_likes(s),
                           source=kind, line=i, section=section[:120], excerpt=s[:400]))

# 逐字稿文件头
transcript_files = sorted(HF.glob("*-transcript-whisper.md"))
transcript_numbers = {}   # number -> file
transcript_special = {}   # label -> file
for f in transcript_files:
    head = "\n".join(f.read_text(errors="ignore").splitlines()[:8])
    mnum = re.match(r"(\d+)-transcript", f.name)
    vid = first_id(head)
    vline = next((l for l in head.splitlines() if l.startswith("- 视频")), head)
    date = first_date(vline)
    likes = parse_likes(head)
    mtitle = re.search(r"[“\"](.+?)[”\"]", head)
    title = mtitle.group(1) if mtitle else ""
    if mnum:
        n = int(mnum.group(1))
        transcript_numbers[n] = f.name
        candidates.append(dict(number=n, title=title, video_id=vid, published=date, likes=likes,
                               source="transcript_header", line=0, section=f.name, excerpt=head[:400]))
    else:
        label = "聊技术32" if "32" in f.name else ("聊技术35" if "35" in f.name else f.name)
        transcript_special[label] = f.name
        candidates.append(dict(number=None, title=title, video_id=vid, published=date, likes=likes,
                               source="transcript_special:"+label, line=0, section=f.name, excerpt=head[:400]))

# 中期文档逐字稿标题行 ### N「title」（date，dur，ID ...）
mid_lines = MID.read_text(errors="ignore").splitlines()
for i, line in enumerate(mid_lines, 1):
    m = re.match(r"^### (\d{1,4})「(.+?)」[（(]([^）)]*)[）)]", line)
    if m:
        candidates.append(dict(number=int(m.group(1)), title=m.group(2),
                               video_id=first_id(m.group(3)), published=first_date(m.group(3)),
                               likes=parse_likes(m.group(3)), source="mid_heading",
                               line=i, section="中期文档", excerpt=line[:400]))

# 合并：每编号选最完整候选；记录冲突
by_num = collections.defaultdict(list)
for c in candidates:
    if c["number"] is not None:
        by_num[c["number"]].append(c)

def richness(c):
    return (bool(c["video_id"]) * 4 + bool(c["published"]) * 2 + bool(c["title"]) * 2
            + (c["likes"] is not None) + (3 if c["source"].startswith("ledger") else 0))

rows = []
conflicts = []
MAXN = 1237
for n in range(1, MAXN + 1):
    cs = sorted(by_num.get(n, []), key=richness, reverse=True)
    if not cs:
        rows.append(dict(number=n, title="", video_id="", published="", likes="",
                         has_transcript="否", source="", ledger_line="", status="底稿无条目"))
        continue
    best = cs[0]
    ledger_cs = [c for c in cs if c["source"].startswith("ledger")]
    def pick(field):
        for pool in (ledger_cs, cs):
            v = next((c[field] for c in pool if c[field]), "")
            if v: return v
        return ""
    title, vid, date = pick("title"), pick("video_id"), pick("published")
    likes = best["likes"] if best["likes"] is not None else next((c["likes"] for c in cs if c["likes"] is not None), None)
    ids = sorted({c["video_id"] for c in cs if c["video_id"]})
    if len(ids) > 1:
        conflicts.append(dict(type="same_number_multi_id", number=n, ids=ids,
                              sources=[(c["source"], c["line"], c["video_id"]) for c in cs if c["video_id"]]))
    srcs = ";".join(sorted({c["source"] for c in cs}))
    lline = next((c["line"] for c in cs if c["source"].startswith("ledger") and c["line"]), "")
    status = "有ID" if vid else "缺ID"
    if not title: status += "/缺标题"
    if not date: status += "/缺日期"
    rows.append(dict(number=n, title=title, video_id=vid, published=date,
                     likes=likes if likes is not None else "",
                     has_transcript="是" if n in transcript_numbers else "否",
                     source=srcs, ledger_line=lline, status=status))

# 同一 ID 多编号
id_to_nums = collections.defaultdict(list)
for r in rows:
    if r["video_id"]:
        id_to_nums[r["video_id"]].append(r["number"])
dup_ids = {k: v for k, v in id_to_nums.items() if len(v) > 1}
for vid, nums in dup_ids.items():
    conflicts.append(dict(type="same_id_multi_number", video_id=vid, numbers=nums))

# 完成清单（底稿抬头完整细度行）
head_line = next((l for l in ledger_lines[:15] if "完整细度记录" in l), "")
declared = set()
m = re.search(r"完整细度记录[：:]\s*(\d+)\s*条（(.+)", head_line)
declared_count = int(m.group(1)) if m else None
if m:
    for seg in m.group(2).split("定级口径")[0].split("；"):
        lead = re.match(r"^\s*([\d、，,\s聊技术第集]+?)(?:，20\d\d|，定级|，9 条|，其中|；|$)", seg)
        chunk = lead.group(1) if lead else ""
        chunk = re.sub(r"聊技术第\s*\d+\s*集", "", chunk)
        for tok in re.findall(r"(?<![\d.])(\d{1,4})(?![\d.])", chunk):
            v = int(tok)
            if 1 <= v <= MAXN:
                declared.add(v)
declared_special = [x for x in ["聊技术第 32 集", "聊技术第 35 集"] if x in head_line]

# 聊技术32/35 特殊文件按 ID 对应到编号行
special_id_to_label = {}
for c in candidates:
    if c["source"].startswith("transcript_special") and c["video_id"]:
        special_id_to_label[c["video_id"]] = c["source"].split(":",1)[1]
special_mapped = {}
for r in rows:
    if r["video_id"] in special_id_to_label:
        r["has_transcript"] = "是"
        special_mapped[special_id_to_label[r["video_id"]]] = r["number"]
stats_extra = dict(special_mapped=special_mapped)
stats = dict(
    rows_total=len(rows),
    with_id=sum(1 for r in rows if r["video_id"]),
    without_id=sum(1 for r in rows if not r["video_id"]),
    with_title=sum(1 for r in rows if r["title"]),
    with_date=sum(1 for r in rows if r["published"]),
    with_likes=sum(1 for r in rows if r["likes"] != ""),
    no_ledger_entry=sum(1 for r in rows if r["status"] == "底稿无条目"),
    unique_ids=len(id_to_nums),
    dup_id_count=len(dup_ids),
    transcript_files=len(transcript_files),
    transcript_numeric=len(transcript_numbers),
    transcript_special=transcript_special,
    declared_count=declared_count,
    declared_numeric_parsed=len(declared),
    declared_special=declared_special,
    declared_not_in_files=sorted(declared - set(transcript_numbers)),
    files_not_in_declared=sorted(set(transcript_numbers) - declared),
    special_mapped=special_mapped,
    transcript_numbers_effective=len(transcript_numbers)+len(special_mapped),
)
# 分段统计
segments = [(1,140),(141,390),(391,623),(624,813),(814,873),(874,1076),(1077,1237)]
stats["segments"] = {}
for a,b in segments:
    seg = rows[a-1:b]
    stats["segments"][f"{a}-{b}"] = dict(total=len(seg), with_id=sum(1 for r in seg if r["video_id"]),
        with_title=sum(1 for r in seg if r["title"]), with_date=sum(1 for r in seg if r["published"]),
        with_likes=sum(1 for r in seg if r["likes"]!=""),
        transcripts=sum(1 for r in seg if r["has_transcript"]=="是"))
missing_ranges = []
start = None
for r in rows + [dict(number=MAXN+1, video_id="x")]:
    if not r["video_id"] and start is None: start = r["number"]
    if r["video_id"] and start is not None:
        missing_ranges.append([start, r["number"]-1]); start = None
stats["missing_id_ranges"] = missing_ranges

# 粗记录评分
KEYWORDS = [
 ("干货",6),("聊技术",6),("战法",6),("什么是",5),("怎么",3),("逻辑",4),("交易系统",6),
 ("情绪周期",6),("周期",3),("预期",3),("仓位",4),("清仓",5),("空仓",4),("回撤",5),
 ("止损",5),("止盈",5),("龙头",3),("主线",3),("分歧",3),("抱团",3),("低吸",4),
 ("波段",3),("入场",5),("离场",5),("卖飞",4),("洗盘",5),("出货",5),("回封",5),
 ("弱转强",5),("高切低",5),("去弱留强",5),("确定性",4),("盈亏比",5),("实盘",2),
 ("提现",4),("冰点",4),("退潮",3),("主升",3),("量价",5),("资金异动",5),("流动性",4),
 ("人性",3),("纪律",3),("执行力",4),("稳定盈利",6),("模式",3),("复盘自己的",4),
 ("重要",3),("必看",4),("核心",2),("买点",4),("卖点",4),("套利",3),("补涨",2),
 ("一肉三吃",6),("扶老太太",6),("扶楼梯",6),("慢就是快",2),("自渡",3),
]
# 底稿条目原文（按编号取最长 ledger excerpt 所在行全文）用于关键词与要点
ledger_text_by_num = {}
for c in candidates:
    if c["number"] and c["source"].startswith("ledger") and c["line"]:
        full = ledger_lines[c["line"]-1]
        if len(full) > len(ledger_text_by_num.get(c["number"], "")):
            ledger_text_by_num[c["number"]] = full

scored = []
for r in rows:
    if r["has_transcript"] == "是" or r["number"] == 711:
        continue
    text = (r["title"] or "") + " " + ledger_text_by_num.get(r["number"], "")[:600]
    hits = [(k,w) for k,w in KEYWORDS if k in text]
    kw = sum(w for _,w in hits)
    likes = r["likes"] if isinstance(r["likes"], int) else 0
    like_score = round(math.log10(likes+1) * 4, 1) if likes else 0
    # 标题本身命中加权（标题干货信号强于正文提及）
    title_kw = sum(w for k,w in KEYWORDS if k in (r["title"] or ""))
    score = kw + title_kw + like_score
    if not r["video_id"]:
        score -= 8  # 无ID无法直接转写，降权但保留
    scored.append(dict(number=r["number"], title=r["title"], published=r["published"],
                       likes=r["likes"], video_id=r["video_id"], score=round(score,1),
                       kw_hits="、".join(k for k,_ in hits[:8]),
                       grade="A-干货/系统级" if score>=28 else ("B-实盘关键/方法" if score>=18 else "C-日常复盘")))
scored.sort(key=lambda x: (-x["score"], x["number"]))
top100 = scored[:100]
stats["rough_total_scored"] = len(scored)
stats["grade_counts"] = dict(collections.Counter(s["grade"] for s in scored))

# 写文件
with open(OUT/"ledger-1-1237.csv","w",newline="",encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
with open(OUT/"ledger-1-1237.json","w",encoding="utf-8") as f:
    json.dump(rows,f,ensure_ascii=False,indent=1)
with open(OUT/"candidates-raw.json","w",encoding="utf-8") as f:
    json.dump(candidates,f,ensure_ascii=False,indent=1)
with open(OUT/"priority-top100.csv","w",newline="",encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(top100[0].keys())); w.writeheader(); w.writerows(top100)
with open(OUT/"audit-stats.json","w",encoding="utf-8") as f:
    json.dump(dict(stats=stats, conflicts=conflicts, dup_ids=dup_ids),f,ensure_ascii=False,indent=1)

print(json.dumps(stats,ensure_ascii=False,indent=1))
print("CONFLICTS", len(conflicts))
for c in conflicts[:30]: print(c)
print("TOP20")
for s in top100[:20]: print(s)
