---
id: ye-ren-2026-12-25-prediction-check
title: 野人12月25日机器人预测结案检查
enabled: true
owner: goal:quan-neng-de-ye-ren-trading-system-distillation
mode: task
schedule:
  kind: runonce
  timezone: Asia/Shanghai
  at: 2026-12-25T20:59:05
delivery:
  - chat_id: 5aa48ed6-c4dc-4f08-b35f-00dda50de930
metadata:
  tags: [cron:timing-window-start:20:00:00, cron:timing-window:3600s]
  originating_chat_context_json: '{"chat_id":"5aa48ed6-c4dc-4f08-b35f-00dda50de930","origin_provider":"main","chat_kind":"direct","event_kind":"message","require_mention":false}'
  presentation_locale: zh-CN
---
今晚一次性检查：全能的野人 12月24日「机器人明天就没了」预测按预登记卡结案，并继续追新发补转。用户 2026-12-24 17:11 已明确「继续蒸馏下去」，不按冻结口径定稿。

先读预登记卡 ~/workspace/proactivity/2026-12-24-ye-ren-prediction/野人12月24日预测-预登记验证卡.md 和主题文件 ~/memory/topics/ye-ren-distillation.md，再动手。判据写死不许挪：12月25日机器人整体退潮/赚钱效应消失/追高被砸且未成持续主线=命中；明显分化、前排强后排弱或只有个别方向被砸=部分兑现；继续集体走强、赚钱效应延续并成当日主线=证伪；他不发复盘且无可核板块证据=不可结案，不硬判。「大消费依然坚守」「年底前有预期」不计入打分。证据顺序：先他12月25日自己的复盘自述，再可核的板块表现；冲突分开写。单条结果不外推正确率。

执行：只用云端浏览器，绝不用用户本地浏览器（Chrome 扩展/Mac）。打开野人抖音主页读顶部卡片，逐张核对标题与真实 href 的 ID，预读 ID 不可直接采信、不猜 ID；主页基准 1341 条（2026-12-24），逐字稿 1340 个、覆盖 distinct 1343、未转写只剩接口不可见的「脱口秀大会第一季」7719859479249108264。新发条目按既有管线补转：detail 接口 GET https://www.douyin.com/aweme/v1/web/aweme/detail/?aweme_id=<ID>&aid=6383，请求头 Origin: https://open.douyin.com，无 Cookie 无签名，先核 desc/create_time 与卡片一致，不一致跳过上报；取 video.play_addr.url_list 首条直链现取现下；本地 Whisper 用 ~/workspace/tools/transcribe_file.py（venv ~/workspace/tools/venv-transcribe、faster-whisper small、CPU int8、HF_HUB_OFFLINE=1）；只写听到的，听不清标[待核对]，数字/专名/仓位引用须回听。全程只看不互动：不点赞、不关注、不评论、不转发、不私信。若接口不可见，先回主页核同标题卡片 href 是否换了新 ID（12月24日四条就是换新 ID 后取到的），旧 ID 作废不双计。若今晚他还没发12月25日复盘，如实报「还没发、不可结案」，不要拿盘中印象硬判，也不要自行再设定时任务。

补转后更新工作底稿 ~/workspace/全能的野人蒸馏工作底稿.md 与全量版附录计数（~/workspace/goals/quan-neng-de-ye-ren-trading-system-distillation/files/野人蒸馏最终文档-全量版.md），并把结案结论写回预登记卡同目录或底稿，注明证据来源。全量版仍未经用户确认接受，不得称已获接受的最终完成；不得重推冻结定稿建议。

汇报格式：先并列两个数——原编号看完 1237 条、逐字稿文件数（磁盘实测，不沿用旧数）与覆盖 distinct；再给预测结案结论（命中/部分/证伪/不可结案）及证据；再讲他仓位线与那处张力（切核心、继续扛还是认错）的最新自述；最后讲卡点。主动消息只在当地时间 09:00–21:30 到达，今晚检查在窗口内完成汇报。
