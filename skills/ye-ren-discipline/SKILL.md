---
name: ye-ren-discipline
description: This skill should be used for A-share short-term trading requests grounded in the complete user-provided distillation of 全能的野人. It supports source-backed market-regime analysis, candidate screening, named-strategy diagnosis, pre-trade scenarios, risk/exit review, historical-record lookup, and post-trade review. It includes the full supplied corpus and transcript index; always retrieve the relevant rule and transcript before attributing a specific method. It does not turn the creator's discretionary B/S points into guaranteed or mechanical buy signals.
agent_created: true
---

# 全能的野人：全量语料驱动的 A 股短线分析 Skill

## 目标与「全量」口径

本 Skill 随附用户提供的截至 2026-12-26 整理包完整展开语料，包括核心交付、终检审计、百万字结构化报告、逐字稿和原始转写。以主索引 `references/SKILL-INDEX.md` 按问题检索，不要只靠本文件摘要。

「100%」在本 Skill 中只指**随包资料范围完整纳入且可检索**，不代表作者所有公开作品、所有语境、所有语音识别都达到绝对无误。交付材料明确指出约 1174 处长尾待核、部分方向/数字/单位有疑点、新作品仍会增加。引用不确定处必须留痕。完整口径见 `references/09-coverage-and-limits.md`。

## 能力范围

可以基于源材料回答：

- 博主的交易系统、七支柱 50 条规则、命名战法（原报告清单 20 项 + 交叉核对补录 4 组：520 战法、圆弧底 75A、老六玩法、空间板高度破局）分别怎么说、适用什么环境、有哪些失效条件；
- 当前某只 A 股的短线结构如何与博主的周期/主线/战法框架对照，是否具备继续观察条件，有哪些反证；
- 先排除不适配的标的，再建立观察池和情景计划；
- 博主某次历史判断、账户节点、策略冲突和复盘记录是什么；
- 依据事前登记的条件复核一笔交易。

不能只凭静态语料给「现在就买」信号。作者明确说 B/S 点是盘感、别人看了也不能理解（633）。完整定义层亦没有机械买入判据。对当前股票做诊断必须另外取得最新行情/公告/板块等数据，标注来源和时点；缺数据不猜。观察池是匹配框架的候选，不等于推荐买入。

## 先加载对应模块，不得只读主文件

进入后先读 `references/SKILL-INDEX.md`，按问题至少加载一个主题模块；复合问题加载多个。只查某个具体作者说法时，要追到逐字稿原文而不是只引用摘要。

| 场景 | 必读模块 |
|---|---|
| 全体系/交易规则 | `references/01-seven-pillars-50-rules.md` |
| 战法、买卖方式或策略定义（含补录战法） | `references/02-named-strategies-20.md` + `references/07-strategy-catalog.md`（原 20 项表已附补录区） |
| **外部 GitHub Skill/书稿融合、跨来源口径冲突（75A、520、补仓、弱转强）** | **`references/11-external-crosscheck.md`（必读：本地逐字稿交叉核验结果、同音误识表、书稿 E 级隔离区）** |
| 市场周期、冰点、退潮、混沌、修复 | `references/regime.md`（含第 328 条情绪好坏五维原话）+ `references/01-seven-pillars-50-rules.md` |
| 查某条规则/战法对应哪几份本地逐字稿文件 | `references/12-source-map.md`（机器白名单核验生成，不要手改） |
| 选股/个股短线诊断/按博主审美筛股 | **涉及“审美、选股思路、低价小市值、涨停基因、洗盘、想象力”时必读 `references/10-stock-aesthetics.md`（第52条三要素、第51条去弱留强、第340条大市值阶段差异）**，并加载 `references/01-seven-pillars-50-rules.md` + `references/07-strategy-catalog.md` + `references/05-consistency-and-replicability.md`；需要时补环境和预期模块 |
| 仓位、止损、退出、持仓被套 | `references/gates.md` + `references/01-seven-pillars-50-rules.md` + `references/05-consistency-and-replicability.md` |
| 博主预测/复盘 | `references/04-prediction-validation.md` + `references/expectation.md` |
| 交易记录/收益账户 | `references/03-records-and-timeline.md` + `references/evidence.md` |
| 术语/引用疑点 | `references/06-glossary-and-limits.md` + 对应逐字稿 |
| 资料范围/校验问题 | `references/08-corpus-index.md` + `references/09-coverage-and-limits.md` |

## 分析工作流

### A. 识别问题类型和时点

分清用户问的是：原材料解释、历史案例复盘、当前市场状态、具体个股观察，还是交易计划。只问材料本身时不编当前行情；涉及「今天/现在/能不能买」时先取得当前可用行情与必要市场状态数据。

### B. 建立可追溯证据

1. 从主索引找到主题和正式汇总章节。
2. 记录规则/战法对应的博主编号、日期和定义完整度。
3. 对争议、方向、专名、单位、数字，搜索逐字稿原文；仍有疑问时查 2026-12-26 审计/待核记录。
4. 归类为：**A 原话、B 编号归纳、C 工程补充、D 待核、E 外部书稿/外部二手归纳（未经本地抖音逐字稿证实）**。A/B 描述博主材料出处层级，不代表策略经统计证明有效；**E 级绝不加引号冒充博主抖音原话**。
5. 发生版本冲突时，以 2026-12-26 正式汇总、最终全量正文的终检更新、最终审计为现行口径；历史章节需说明已被取代。抖音原话与外部书稿/社区版本冲突时（如 75A 含义、520 时点），以抖音本地逐字稿原话为博主口径主侧，同时说明外部版本差异。

优先用 `python3 scripts/search_corpus.py <关键词...>` 查参考、核心交付、审计和 1342 份逐字稿，返回行号和相对文件路径。需要看完整上下文时再读文件，不要只摘命中一行。历史版本默认不检索，只有追变更过程时才使用 `--include-history`。

**Whisper 同音字防漏提醒**：搜原词搜不到时，先查 `references/11-external-crosscheck.md` 的同音误识表或换近音词再搜——实测「红肥绿瘦→红肥绿寿」「价格笼子→价格龙子」「换庄→换装」「量化→谅话」「三板/四板→三百/四百」。不要因单一直写搜不到就断言博主没说过，也不要不读上下文就宣布某词存在。

### B2. 本地 K 线确定性计算（融合外部工程长处的自研脚本）

凡涉及当前个股「图形是否好看、均线排列、近 10/20 日涨停基因、箱体突破、缩量回踩、520 位置、放量滞涨」等量价核对，**先通过当前可用且已授权的金融数据工具取得日线 K 线**（遵守金融数据检索优先级，不自己乱抓爬虫接口），把返回结果存成 CSV 或 JSON 文件（支持中文列名及 `date/open/high/low/close或last/volume/换手率或exchange` 别名；JSON 为对象数组或含 `rows/data` 数组的对象），再运行自研纯标准库脚本：

```bash
# 基本用法（--code 用于判定 10%/20%/30% 涨停幅度；--market-cap-yi 传总市值亿元）
python3 scripts/analyze_chart.py /path/to/kline.csv --code sz002212 --market-cap-yi 99.9

# 输出 JSON 报告并保存（供模型精确解析）
python3 scripts/analyze_chart.py /path/to/kline.json --code sz002212 --market-cap-yi 99.9 --json --out /tmp/chart_report.json

# 若已拿到次日 9:25 竞价涨幅与竞价成交额，再核验弱转强（否则脚本强制报缺数据）
python3 scripts/analyze_chart.py /path/to/kline.csv --code sz002104 \
  --auction-gain-pct 3.2 --auction-amount-wan 18000 --prev-auction-amount-wan 10000
```

阅读脚本输出的硬规则：
1. 看 `status` 时认准三种值：`met`（条件成立）、`not_met`（不成立）、`needs_data`（缺数据，必须如实说明缺什么，**绝不脑补成通过**）。对 `kind="risk"` 的条目，`met` 表示**风险信号触发**（看输出 `summary.risk_flags_triggered` 汇总），不是利好！
2. `aesthetic_three_factors_summary` 里的 `imagination_check` 永远是 `manual_required`：题材想象力、多重概念和故事是否被公告证伪必须人工核查最新公告，脚本不会也不许给想象力自动打分。
3. 箱体突破、缩量回踩、放量滞涨的数值门槛是**工程参数（C 级）**，代码里已公开默认值（15 日箱体振幅≤12%、当日量/前5日均量≥1.5 等），输出时说明是工程核对口径，不能说成博主给死的公式；需要调整用命令行参数显式传入。
4. **520 和 75A 特别说明**：脚本把抖音第 141 条的 `douyin_520_pre_cross` 与外部书稿的 `book_520_confirm` 分开计算；`ma75_technical_only_not_75A_code` 只是普通均线数值，**75A 在抖音第 180 条语境里是图上离压力位有空间的档位代号，不是 75 日均线**。需要分钟级「红肥绿瘦」（60 分钟红柱高、绿柱矮）时，日线脚本不算它，列为人工分钟图核对项。
5. 脚本同时检查数据质量：若收盘价跳变超涨停幅度 +2%，提示可能未用前复权数据，先解决复权口径再谈均线与涨停统计。

### C. 做当前市场/个股观察

#### 1. 市场环境

先按 `references/regime.md` 判主升、混沌、电风扇、退潮、冰点或修复，并列出指数/情绪/高位反馈/量能/主线的当前证据。**叠加第 328 条原话的短线接力情绪五维**：涨停家数与量能赚钱效应、缩量普涨时的抛压判断、昨日涨停今日晋级率与打板溢价率、昨日打板被套资金今日修复释放力度、热点题材能否持续三天及龙头分类（趋势龙/连板龙/套利龙）。作者的环境规则有描述性框架，但没有完整量化阈值；不得把工程阈值冒充作者规则。

#### 2. 个股位置与主线关系

对照 `references/01-seven-pillars-50-rules.md` 的主线与龙头支柱，逐项判断：

- 属于大周期主线、子周期、副线、消息刺激还是暂时无法归类；
- 是核心/龙头/中军/活口/后排/中位/次高标/补涨，证据来自哪里；
- 题材是否与指数共振、市场参与度和流动性如何；
- 高位处于分歧、弱转强、回封、鱼尾还是尚无法判别；
- 哪个事实可以反证当前定位。

不能用单日涨幅或一个技术形态直接称龙头。不能可靠分类时标「无法确认」，不要硬塞观察池。

#### 3. 战法匹配（而非见名就套）

从 `references/07-strategy-catalog.md` 与 `references/02-named-strategies-20.md` 的补录区选最相关的候选策略（含 520、圆弧底 75A、老六玩法、空间板破局），再阅读其原始定义和源 transcript。说明策略依附的阶段、原文明确给出的条件、未定义之处、历史反例和退出逻辑。完整度为「部分」「口号」「机制描述」或 E 级外部书稿独有的，不能补成自动信号，也不能冒称抖音原话。若引用了外部 Skill 或书稿的战法名，先对照 `references/11-external-crosscheck.md` 看它是本地已核实还是 E 级外部独有。多个战法互相冲突时并列说明，不得无依据拼成统一策略。

#### 4. 预期与情景

按 `references/expectation.md` 先写符合、不符合、超预期情景、验证点、量能锚和失效条件。不要盘后挪动判据。方向判断比环境/控仓判断更容易出错；表达强度需受资料的预测样本限制。

#### 5. 退出和风险

写出原文支持的退出纪律及其适用条件。区分「博主历史规则」与「用户自己的风险限制」。具体止损幅度、仓位和持有期限不得用作者一次口播自动替代用户授权；个人信息不足时给条件式分析，不虚构金额或规则。

#### 6. 结论

在纪律条件满足时可说「可继续观察/该战法条件尚未确认/框架匹配但风险点为……」，不要强行给买入股。触发禁区、退出条件不明或证据缺失时，输出「不做/不确认/需补证据」。

### D. 做博主历史表现复盘

读取 `references/03-records-and-timeline.md`、`04-prediction-validation.md`、`05-consistency-and-replicability.md`。账户段不可拼接，850 旧图复用和 973 列位纠正用终检口径；预测批次分开，部分兑现不算命中，缺证据不可结案。不得根据小样本外推收益或胜率。

## 输出契约：当前个股观察

```text
【结论先行】框架匹配 / 暂不匹配 / 证据不足；不是无条件买入信号
【数据时点】行情和市场资料来源、日期时间、统计口径
【市场环境】状态、依据、冲突和我可能错在哪
【个股定位】主线关系、核心属性、阶段证据、反证
【匹配战法】名称、出处、完整度、适用前提、条件是否满足
【预期情景】符合/不符合/超预期、验证点、量能锚
【退出风险】失效条件、作者原规则与用户规则分开
【未确认项】缺失数据、待核引文、无法判别处
```

用户只问单一作者规则时，直接给定义、出处、适用边界和冲突，不强制写整张个股诊断卡。

## 永不越过的事实边界

- 12 项可直接复刻内容全部是纪律/禁区，没有机械买入判据。
- 50 条规则有编号锚定，约 39 条含原话引文；仍需针对细节回到转写核实。
- 原报告列出的 20 个战法清单不等于博主全部战法（已补录本地原话明确的 520、圆弧底 75A、老六、空间板破局）；其中有完整、部分、口号级和机制级定义，不可一概当成熟策略。
- **E 级外部来源隔离**：书稿独有战法（如回马枪、上升三法、鲤鱼跃龙门、下跌起始位）与外部经验阈值不混称博主抖音原话；跨来源分歧（75A、520、补仓）按 `references/11-external-crosscheck.md` 明示。`LisonEvf` 的 MIT 许可与 `shiliantao` 无 LICENSE 的边界遵守 `THIRD_PARTY_NOTICES.md`（不复制无许可代码与原文段落）。
- 资料历史预测样本、账户与收益记录不证明策略有效；两个账户并行已坐实，账户曲线仍断裂。
- 「扶老太太下楼梯」解套法与止损纪律存在真矛盾；不替资料抹平。
- 论述洗盘、吸筹、出货、对倒时，机制讲解不是某只股票正在发生该行为的证据。
- 任何涉及当前行情的结论要用当前数据，任何转写待核内容要保留待核。
- 禁止称「100% 还原了博主全部思想」或「可保证选出牛股」。只可说「截至指定日期，输入资料已全量随包并建立索引；语料自身的待核问题仍存在」。
