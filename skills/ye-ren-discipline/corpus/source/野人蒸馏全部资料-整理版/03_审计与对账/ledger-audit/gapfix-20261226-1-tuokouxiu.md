# 缺口攻坚 1：脱口秀条 7719859479249108264 取件尝试报告（2026-12-26 00:14 CST 前后）

- 对象：全能的野人「脱口秀大会第一季」，旧 ID 7719859479249108264（2026-12-18 主页 top10 卡片读到，见 cards-top10-20261218-ids.txt 第 4 张）。
- 结论：**没取到**。本轮所有不登录、无 Cookie、无签名的公开通道均未返回该条的 desc / play_addr / 视频直链，未下载、未转写，未生成 extra-7719859479249108264-transcript-whisper.md；未改底稿与全量版。
- 新证据一句话：公开分享页 SSR 内嵌 JSON 对该 ID 给出的是 `filter_reason: SYSTEM_ITEM_NOT_EXIST` + `item_list: []`（与 detail 接口的 `core_dep` 互相印证为「该 ID 在公开接口层不存在/被过滤」），而同环境对照条（已知可取条）detail 与分享页均正常返回——即不是本机管线坏了，是该旧 ID 本身在公开层取不到。最可能的路仍是 12 月 24 日已验证过的「同标题卡片换新 ID」：需主聊云端浏览器在主页按标题定位该卡、核真实 href（见文末）。

## 方法 1：detail 接口原样重试 2 次

请求：`GET https://www.douyin.com/aweme/v1/web/aweme/detail/?aweme_id=7719859479249108264&aid=6383`，头 `Origin: https://open.douyin.com`，无 Cookie、无签名。

| 次 | HTTP | 响应（211 字节）关键字段 |
|---|---|---|
| 1 | 200 | `{"aweme_detail":null,"filter_detail":{"aweme_id":"7719859479249108264","detail_msg":"","filter_reason":"core_dep","icon":"","notice":""},"status_code":0}`（log_pb.impr_id=202612260013326125DFEA601BDD0AEF94） |
| 2 | 200 | 同上，`aweme_detail:null`、`filter_reason:core_dep`、`status_code:0`（log_pb.impr_id=20261226001334001434A701FD20477AE0） |

与此前多轮一致，无变化。

## 方法 2：detail 接口参数变体（只试公开无签名参数）

同上请求头（除注明外），逐项结果：

| 变体 | HTTP | 关键字段 |
|---|---|---|
| aid=1128 | 200 | aweme_detail:null，filter_reason=core_dep，status_code=0 |
| aid=2906 | 200 | 同上 core_dep |
| aid=1243（+device_platform=webapp） | 200 | 同上 core_dep |
| aid=2329（+device_platform=webapp） | 200 | 同上 core_dep |
| aid=13（+device_platform=webapp） | 200 | 同上 core_dep |
| aid=6383 + device_platform=webapp | 200 | 同上 core_dep |
| aid=1128 + device_platform=webapp + channel=channel_pc_web | 200 | 同上 core_dep |
| aid=6383 + device_platform=webapp + pc_client_type=1 + version_code=170400 + version_name=17.4.0 | 200 | 同上 core_dep |
| 无 aid（只有 aweme_id） | 200 | 同上 core_dep |
| aweme_id + item_ids 并存（aid=6383） | 200 | 同上 core_dep |
| item_ids 替代 aweme_id（aid=6383） | 200 | aweme_detail:null，status_code=5，无 filter_detail（95 字节）——参数名不对，接口不认 |
| aid=6383 但去掉 Origin 头 | 403 | `Blocked by ArgusSecurityPlugin Uifid Not Found`（46 字节）——印证 Origin 头是既有管线的必要条件 |
| iesdouyin 旧 iteminfo：`https://www.iesdouyin.com/web/api/v2/aweme/iteminfo/?item_ids=7719859479249108264` | 200 | status_code=11110，status_msg=encrypt_data_miss，无 item 数据——旧公开口已要求加密参数，不在「不破解签名」边界内，未继续 |
| multi detail 试探：`/aweme/v1/web/multi/aweme/detail/?aweme_ids=…&aid=6383` | 200 | 响应体 0 字节，无数据 |

结论：换 aid / 加公开参数 / 换参数名都不改变 core_dep 过滤结果；过滤发生在条目层，不是参数层。

## 方法 3：公开分享页 HTML 找内嵌 JSON / 直链

用 curl 取公开页 HTML（桌面 UA 与移动 UA 各试），在 HTML 中搜 play_addr / playApi / douyinvod / .mp4 / desc / 标题：

| 页面 | 结果 |
|---|---|
| `https://www.douyin.com/video/7719859479249108264`（桌面 UA） | HTTP 200，72,914 字节，反爬 JS 壳页（body 为空 + jsvmprt 脚本）；play_addr / aweme_id / 该 ID /「脱口秀」出现次数均为 0，无内嵌数据 |
| 同上（移动 UA） | HTTP 200，同为 72,914 字节 JS 壳页，同样无任何条目数据 |
| `https://www.iesdouyin.com/share/video/7719859479249108264/`（桌面 UA） | 302 跳到 `https://www.douyin.com/video/7719859479249108264?previous_page=app_code_link`，落点同上 JS 壳页，无数据 |
| `https://www.iesdouyin.com/share/video/7719859479249108264/`（移动 UA，SSR） | HTTP 200，65,660 字节。内嵌 JSON `videoInfoRes` 为：`filter_list:[{"aweme_id":"7719859479249108264","filter_reason":"SYSTEM_ITEM_NOT_EXIST","notice":"","detail_msg":"","icon":""}]`、`item_list:[]`、`status_code:0`、`is_oversea:1`。play_addr 0 处、url_list 0 处、无 desc/时长/点赞；页面标题为占位「在抖音记录美好生活20261226 - 抖音」，meta description 为占位「于20261226发布在抖音，已经收获了0个喜欢…」（20261226 是取页当天、0 喜欢是空数据占位，不是该条真实信息）；可见文案「抱歉出错了 / 请尝试在抖音内观看 / 打开抖音」 |
| `https://m.douyin.com/share/video/7719859479249108264`（移动 UA；该 URL 由上一页 meta mobile-agent 给出） | HTTP 200，65,698 字节，同为 SYSTEM_ITEM_NOT_EXIST + item_list 空，无 play_addr |
| iesdouyin 分享页无尾斜杠版、带 `?previous_page=app_code_link` 版（移动 UA） | 均 HTTP 200，同为 SYSTEM_ITEM_NOT_EXIST + item_list 空，无 play_addr |

结论：分享页公开 SSR 明确说该 ID「SYSTEM_ITEM_NOT_EXIST」，没有可下载的直链。未找到直链，故未下载、未跑 Whisper。

### 对照组（证明不是本机环境问题）

同一环境、同一管线对已知可取条复测：

- detail 接口取 7721186382228998543（12月20日周末闲聊）：HTTP 200，aweme_detail 非空，desc 一致，时长 178834ms。
- detail 接口取 7688044785999573071（12月24日换新 ID 的置顶条）：HTTP 200，aweme_detail 非空，desc 一致，时长 180067ms。
- iesdouyin 分享页（移动 UA）取 7721186382228998543：65KB 级 SSR 中 filter_list 为空、item_list 有该条（desc、作者全能的野人、create_time 等齐全）、play_addr 出现 1 处；其 `is_oversea` 同样为 1——说明 is_oversea=1 本身不导致过滤，脱口秀条的 SYSTEM_ITEM_NOT_EXIST 是条目级状态。

## 方法 4：搜索引擎公开索引

用 browser.search 共 5 个查询（只看搜索结果，未登录任何站）：

1. `7719859479249108264`——无任何相关结果（返回的都是无关数字串 SEO 页）。该 ID 未被搜索引擎索引。
2. `全能的野人 脱口秀大会第一季 抖音`——命中两条抖音视频页的「推荐视频」区（见下），其余为综艺《脱口秀大会》本身的百科/影院页，与野人该条无关。
3. `"脱口秀大会第一季" "全能的野人"`——同上。
4. `"脱口秀大会第一季#日常分享" 全能的野人`——同上。
5. `site:douyin.com/video "脱口秀大会第一季" "全能的野人"`——只剩那两条抖音页。

有价值的索引残留（两条他人视频页的推荐区，搜索引擎缓存）：

- https://www.douyin.com/video/7718383226272593555 （2026-12-16 21:49 UTC 抓取，约 8 天前）：推荐区有「02:57 脱口秀大会第一季#日常分享 #生活感悟 #生活碎碎念 #真实生活写照，18.8K，全能的野人」。
- https://www.douyin.com/video/7719696943433369033 （约 7 天前抓取）：推荐区有同条，点赞显示 23.7K。

由此可确认（仅为索引残留，非本轮取到的条目数据）：该条完整 desc 应为「脱口秀大会第一季#日常分享 #生活感悟 #生活碎碎念 #真实生活写照」，时长 02:57，12 月 16–18 日前后点赞约 18.8K→23.7K，即当时在推荐流里是活的。但：

- 搜索结果没有给出该条自身的视频页 URL / 新 ID；打开第一条缓存页全文，推荐区只有标题+时长+点赞+作者，**没有暴露该条的 href/ID**，拿不到可替换的 ID。
- 未发现任何公开转载、字幕站或文字稿索引；综艺同名结果与本条无关，未采用。

## 还剩什么路（按可行性排）

1. **【需主聊云端浏览器】主页按标题定位卡片、核真实 href**：12 月 24 日 4 条接口不可见条目正是靠「主页同标题卡片已换新 ID」补上的；脱口秀条不在主页顶部（12 月 25 日 top15 无它），需在云端浏览器里打开全能的野人主页、向下滚动/定位到「脱口秀大会第一季#日常分享…」卡片（02:57），逐张核标题与真实 href。若 href ID ≠ 7719859479249108264，用新 ID 走既有 detail 管线取直链转写（旧 ID 作废、不双计）；若主页已无此卡，则该条大概率已删除/设私密，应按「主页不可见+接口 SYSTEM_ITEM_NOT_EXIST」留痕定稿。本子代理无浏览器，未尝试此路。
2. 云端浏览器直接打开 `https://www.douyin.com/video/7719859479249108264` 看登录态/真实浏览器渲染下是否能播（公开无登录通道已判 SYSTEM_ITEM_NOT_EXIST，浏览器结果若能播则说明是公开层过滤、条目仍在；若同样报错，佐证已删/私密）。只读观看、不互动即可。
3. 隔数日再重试 detail 接口（此前多轮+本轮均 core_dep，期望低，仅作例行复核）。
4. 若以上皆无：接受留痕——覆盖 distinct 含未转写 1 条，注明旧 ID 公开层 SYSTEM_ITEM_NOT_EXIST、索引残留 desc/时长 02:57，不硬凑逐字稿。

## 边界声明

本轮未登录、未互动、未绕过登录墙、未破解签名/加密参数（iteminfo 的 encrypt_data_miss 即停）；分享页只取公开 HTML 找直链。未改底稿、全量版及任何逐字稿计数。
