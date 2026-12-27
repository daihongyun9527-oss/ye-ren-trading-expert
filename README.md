# 全量蒸馏版本全能的野人

**全量蒸馏版本全能的野人** —— 基于「全能的野人」用户提供全量语料蒸馏的 **A 股短线选股审美、交易纪律、个股观察与复盘专家包**，支持 WorkBuddy Agent 安装，内嵌独立 Skill 与完整语料。

> English: **Ye Ren Trading Expert (Full Distillation Edition)** — a source-backed A-share short-term trading expert and installable WorkBuddy Agent package, distilled from the complete user-provided corpus of the Douyin creator 全能的野人.

> **Identity and risk notice:** This is an AI analysis package based on a historical public-content corpus. It is not the creator, does not represent the creator's current trades, and does not promise returns or win rates. It is not investment advice.

[简体中文](#简体中文)

## What is included

- `agents/ye-ren-trading-expert.md` — the WorkBuddy Agent profile and operating workflow.
- `skills/ye-ren-discipline/` — the complete bundled Skill, including the full supplied archive, source transcript corpus, audit materials, indexed references, and local analysis scripts.
- `avatars/expert.png` — the expert avatar.

The bundled corpus contains 1,342 transcript files and the supplied 1,712-file organized archive. The transcript corpus includes speech-recognition uncertainties; this repository preserves those uncertainties rather than claiming perfect transcription.

## Core framework

- Seven pillars and 50 source-anchored trading rules.
- The original 20-item named-strategy catalog, plus transcript-verified additions: 520, 圆弧底 75A, 老六玩法, and space-board height-breakout trials.
- Stock-selection aesthetics from transcript #52, next-day 去弱留强 from #51, and the phase-specific large-cap institutional-market view from #340.
- Emotion-cycle and market-regime checks, pre-registered expectations, invalidation rules, audit boundaries, and post-trade review.
- A clean-room Python standard-library K-line analyzer and a local transcript citation/source-map guard.

## Quick start

### Install as a WorkBuddy expert

1. Download the latest `ye-ren-trading-expert.zip` asset from the [Releases](https://github.com/daihongyun9527-oss/ye-ren-trading-expert/releases) page.
2. Extract the archive.
3. Place the `ye-ren-trading-expert/` folder in your WorkBuddy personal expert directory:
   `~/.workbuddy-ai/plugins/marketplaces/my-experts/plugins/`
4. Register it using the official WorkBuddy Expert Manager `register_expert.py` script.

### Use the standalone Skill

The installable Skill is at `ye-ren-trading-expert/skills/ye-ren-discipline/`. Invoke it for market-regime analysis, aesthetics-based candidate screening, single-stock diagnosis, strategy/source lookup, or post-trade review. For current-market questions, retrieve fresh market data and filings first; static transcripts are not real-time data.

### Run the local K-line analyzer

Requires Python 3.10+ and no third-party packages.

```bash
python3 skills/ye-ren-discipline/scripts/analyze_chart.py /path/to/daily-bars.csv --code sz002212 --market-cap-yi 99.9 --json
```

Supported input: daily-bar CSV or JSON. The script computes moving averages, explicitly defined volume ratios, recent limit-up counts/streaks, box-breakout and pullback proxies, and selected risk flags. It does not fetch market data and cannot determine story/imagination factors automatically. See `python3 skills/ye-ren-discipline/scripts/analyze_chart.py --help` for options.

### Verify bundled scripts

```bash
python3 skills/ye-ren-discipline/scripts/test_analyze_chart.py -v
python3 skills/ye-ren-discipline/scripts/test_source_map.py -v
python3 skills/ye-ren-discipline/scripts/build_source_map.py --check-only
```

The source map is generated from the local transcript filename whitelist. Missing direct-quote anchors make the guard fail.

## Evidence and provenance

- Evidence levels A/B/C/D/E distinguish local transcript quotations, numbered summaries, engineering additions, unresolved transcription items, and external-book/third-party summaries.
- Transcript IDs and file paths are recorded in `skills/ye-ren-discipline/references/12-source-map.md`.
- Cross-source conflicts and third-party licensing notices are documented in `skills/ye-ren-discipline/references/11-external-crosscheck.md` and `skills/ye-ren-discipline/THIRD_PARTY_NOTICES.md`.
- The transcript-confirmed meaning of 75A is a chart-position label relative to overhead resistance, not a 75-day moving average. The Douyin #141 520 entry timing is kept separate from the external book's different 520 confirmation rule.
- The full dataset and historical account fragments do not establish strategy profitability. Do not infer a guaranteed signal from aesthetics or a matching chart pattern.

## License

The original code, authored documentation, and packaging structure in this repository are licensed under the MIT License in `LICENSE`, except for content identified in `skills/ye-ren-discipline/THIRD_PARTY_NOTICES.md` and any bundled corpus materials whose rights or notices are separately stated. This repository's MIT license does not replace a third-party license or permission notice.

## 简体中文

### 项目简介

「全量蒸馏版本全能的野人」是基于用户提供的「全能的野人」抖音作品蒸馏资料构建的 **A 股短线选股审美、交易纪律、个股观察与复盘专家包**，支持 WorkBuddy Agent 安装；内嵌独立 Skill 与全量用户提供语料。

> **身份与风险声明：** 本项目是基于历史公开内容语料的 AI 分析包，不是博主本人，不代表博主实时持仓或观点，不承诺收益或胜率，不构成投资建议。

### 项目包含

- `agents/ye-ren-trading-expert.md`：WorkBuddy Agent 角色定义与工作流程。
- `skills/ye-ren-discipline/`：完整内嵌 Skill、原整理包、逐字稿、审计资料、主题参考、索引和本地分析脚本。
- `avatars/expert.png`：专家头像。

随包语料含 1342 份逐字稿和用户提供的 1712 个整理文件。转写中的待核词句按原资料保留，本项目不声称语音转写 100% 无误。

### 方法框架

- 七支柱 50 条有视频编号锚定的规则。
- 原报告 20 个命名战法，加上逐字稿核实补录的 520 战法、圆弧底 75A、老六玩法、空间板高度破局。
- 第 52 条选股审美、第 51 条去弱留强、第 340 条机构主导行情的大市值口径差异。
- 情绪周期、主线与龙头、预期预登记、失效条件、账户证据边界和复盘方法。
- 纯 Python 标准库 K 线分析脚本与本地出处映射守卫。

### 安装与运行

从 [Releases](https://github.com/daihongyun9527-oss/ye-ren-trading-expert/releases) 下载 `ye-ren-trading-expert.zip`，解压后将 `ye-ren-trading-expert/` 文件夹放入：

`~/.workbuddy-ai/plugins/marketplaces/my-experts/plugins/`

再用 WorkBuddy 官方 Expert Manager 的 `register_expert.py` 注册。

本地 K 线脚本需要 Python 3.10+，无需第三方包：

```bash
python3 skills/ye-ren-discipline/scripts/analyze_chart.py /path/to/daily-bars.csv --code sz002212 --market-cap-yi 99.9 --json
```

脚本只计算用户提供的日线数据，不拉实时行情；图形条件是确定性核对/工程代理，不自动识别想象力、公司公告真伪或主力意图。

### 许可证

本仓库自研代码、作者撰写文档与打包结构采用 `LICENSE` 中的 MIT License；`skills/ye-ren-discipline/THIRD_PARTY_NOTICES.md` 和其中另行声明的第三方/语料材料不因此自动改变各自的权利或许可状态。
