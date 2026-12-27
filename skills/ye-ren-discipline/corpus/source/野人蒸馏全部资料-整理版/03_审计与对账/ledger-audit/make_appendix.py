#!/usr/bin/env python3
"""附录-原编号逐条记录表：从逐字稿抽取式提炼要点（核心句评分选取），不编造。"""
import csv, os, re

BASE = os.path.expanduser("~/workspace/goals/quan-neng-de-ye-ren-trading-system-distillation/hidden_files")
LEDGER = os.path.join(BASE, "ledger-audit/ledger-1-1237.csv")
OUT = os.path.join(BASE, "ledger-audit/附录-原编号-2026-12-17.md")
ENGLISH = {487: "liao-ji-shu-35-yi-rou-san-chi-transcript-whisper.md",
           519: "liao-ji-shu-32-fu-lao-tai-tai-transcript-whisper.md"}
KW = {
    "清仓": 6, "满仓": 6, "空仓": 6, "仓位": 5, "减仓": 5, "加仓": 5, "止损": 5, "止盈": 5,
    "买入": 4, "卖出": 4, "抄底": 4, "逃顶": 4, "建仓": 4, "持仓": 4, "梭哈": 4,
    "判断": 4, "预期": 3, "大盘": 3, "反弹": 3, "反转": 3, "震荡": 3, "突破": 3, "回踩": 3,
    "支撑": 3, "压力": 3, "止跌": 3, "见顶": 3, "见底": 3, "风险": 3, "机会": 2,
    "战法": 4, "题材": 2, "主线": 3, "龙头": 3, "涨停": 3, "跌停": 3, "连板": 3,
    "账户": 3, "收益": 3, "亏损": 3, "盈利": 3, "回撤": 4, "本金": 3,
    "明天": 2, "下周": 2, "后市": 3, "看好": 3, "看空": 3, "看多": 3, "谨慎": 2,
    "不要": 1, "不能": 1, "必须": 1, "记住": 2, "原则": 3, "纪律": 3,
}
FILLER = ["大家好", "我是野人", "点赞", "关注", "评论区", "下期", "再见", "拜拜", "谢谢大家",
          "欢迎", "直播间", "粉丝", "家人们", "老铁", "兄弟们", "今天这个视频", "这个视频"]
NUM_RE = re.compile(r"\d+(?:\.\d+)?\s*(?:%|万|亿|点|成|倍|块|元|天|年|月|日|个|只|手)?")
CN_NUM = re.compile(r"[一二三四五六七八九十百千万两]+(?:成|万|亿|点|倍|%)")

def body_text(path):
    txt = open(path, encoding="utf-8", errors="replace").read()
    m = (re.search(r"##\s*转写全文（已断句[^）]*）\s*\n(.*?)(?=\n##\s|\Z)", txt, re.S)
         or re.search(r"##\s*原始转写全文[^\n]*\n(.*?)(?=\n##\s|\Z)", txt, re.S))
    if m:
        body = m.group(1)
        body = re.sub(r"^\[\d+\.\d+-\d+\.\d+\]\s*", "", body, flags=re.M)
    else:
        segs = re.findall(r"^\[\d+\.\d+-\d+\.\d+\]\s*(.*)$", txt, re.M)
        body = "".join(segs)
    body = body.replace("[待核对]", "")
    body = re.sub(r"\s+", "", body)
    return body.strip()

def clauses(body):
    parts = [x for x in re.split(r"[。！？!?；;]", body) if x.strip()]
    # 合并过短分句，避免只选到碎片
    merged, buf = [], ""
    for x in parts:
        buf = buf + ("，" if buf else "") + x.strip("，, ")
        if len(buf) >= 28:
            merged.append(buf); buf = ""
    if buf:
        if merged and len(buf) < 12:
            merged[-1] += "，" + buf
        else:
            merged.append(buf)
    parts = merged
    out = []
    for p in parts:
        p = p.strip("，,、 ")
        while len(p) > 70:
            cut = 55
            for i in range(70, 35, -1):
                if p[i-1] in "了的呢啊吧嘛么":
                    cut = i
                    break
            out.append(p[:cut])
            p = p[cut:]
        if len(p) >= 6:
            out.append(p)
    return out

def score(c, idx, total):
    s = 0
    for k, w in KW.items():
        if k in c:
            s += w
    s += min(len(NUM_RE.findall(c)), 3) * 2
    s += min(len(CN_NUM.findall(c)), 2) * 1
    for f in FILLER:
        if f in c:
            s -= 4
    if len(c) < 12:
        s -= 2
    if len(c) > 65:
        s -= 1
    if idx == 0 or idx == total - 1:
        s += 1
    return s

def distill(body):
    if not body or set(re.sub(r"字幕by索兰娅", "", body)) <= set("。！？!?，, "):
        return "无有效口播（转写仅剩字幕水印类噪声，疑为音乐/画面作品）。"
    if len(body) <= 60:
        return body.rstrip("。") + "。"
    cs = clauses(body)
    if not cs:
        return body[:60] + "。"
    scored = sorted(((score(c, i, len(cs)), i, c) for i, c in enumerate(cs)), key=lambda x: -x[0])
    top = scored[0]
    picked = [top]
    for s, i, c in scored[1:]:
        if abs(i - top[1]) > 1 and s >= max(4, top[0] * 0.6) and c not in top[2] and top[2] not in c:
            picked.append((s, i, c))
            break
    picked.sort(key=lambda x: x[1])
    text = "；".join(c.strip("，,") for _, _, c in picked)
    if len(text) > 110:
        text = text[:108] + "…"
    return text + "。"

def esc(s):
    return (s or "").replace("|", "｜").replace("\n", " ").strip()

def main():
    rows = list(csv.DictReader(open(LEDGER, encoding="utf-8-sig")))
    assert len(rows) == 1237, len(rows)
    lines = []
    lines.append("# 附录：原编号逐条记录表（1–1237）")
    lines.append("")
    lines.append("> 生成：2026-12-17。要点由逐字稿内容抽取式提炼（按仓位/操作/判断/关键数字评分选取核心句），"
                 "未改写原意、未编造（分句标点已归一）；Whisper 转写个别字词可能有误，原文见逐字稿文件。"
                 "108 为空位、391–396 为口径切换空号（台账底稿无条目）；711 为图文、无口播；"
                 "12、53 为 article（图文文章，逐字稿为其配音/朗读转写）。487、519 逐字稿为聊技术英文文件名。")
    lines.append("")
    lines.append("| 编号 | 日期 | 标题 | 要点 | 逐字稿文件 |")
    lines.append("|---|---|---|---|---|")
    stats = {"transcript": 0, "empty": 0, "graphic": 0, "article": 0}
    for r in rows:
        n = int(r["number"])
        title = esc(r["title"])
        date = esc(r["published"])
        if n == 108 or 391 <= n <= 396:
            kind = "空位（待定编）" if n == 108 else "空号（口径切换）"
            lines.append(f"| {n} | — | — | {kind}：台账底稿无条目，无视频、无逐字稿 | — |")
            stats["empty"] += 1
            continue
        fname = ENGLISH.get(n, f"{n}-transcript-whisper.md")
        path = os.path.join(BASE, fname)
        if n == 711:
            lines.append(f"| {n} | {date} | {title} | 图文作品，无口播、无逐字稿 | — |")
            stats["graphic"] += 1
            continue
        if not os.path.exists(path):
            lines.append(f"| {n} | {date} | {title} | 逐字稿文件缺失，待补 | — |")
            continue
        point = esc(distill(body_text(path)))
        if n in (12, 53):
            point = "【article 图文文章】图文配音为歌曲，逐字稿为歌词转写，无交易口播内容。"
            stats["article"] += 1
        lines.append(f"| {n} | {date} | {title} | {point} | {fname} |")
        stats["transcript"] += 1
    lines.append("")
    lines.append(f"共 1237 行（编号 1–1237 全覆盖）：有逐字稿 {stats['transcript']} 条"
                 f"（含 article {stats['article']} 条、聊技术英文文件名 2 条），图文无口播 {stats['graphic']} 条（711），"
                 f"空位/空号 {stats['empty']} 条（108、391–396）。")
    open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(stats, "->", OUT)

if __name__ == "__main__":
    main()
