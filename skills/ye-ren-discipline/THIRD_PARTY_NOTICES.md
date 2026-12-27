# 第三方资料与许可证声明（THIRD_PARTY NOTICES）

本 Skill 的主体与全量语料来自用户自有资料整理（截至 2026-12-26）。在 v1.1 融合增强时参考了两个公开的第三方 GitHub 仓库，处理原则如下：

## 1. `LisonEvf/finance-skills`（MIT License）

- 来源仓库：https://github.com/LisonEvf/finance-skills
- 参考子路径：`skills/yeren-trading-system/SKILL.md`（作者自述基于「野人/野人哥」885 个口播稿蒸馏，最后提交于 2026-05-15）。
- 融合方式：参考其结构与规则归纳线索后，**逐条回查本 Skill 本地 1342 份抖音逐字稿进行复核**。凡经本地逐字稿证实的内容，优先引用本地逐字稿编号与原话；参考/改编了该第三方文件独有表述或结构的部分，按 MIT License 要求保留以下版权与许可声明。

```text
MIT License

Copyright (c) 2026 LisonEvf

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## 2. `shiliantao/yeren-trading-judge`（未声明开源许可证 / 书稿来源）

- 来源仓库：https://github.com/shiliantao/yeren-trading-judge
- 许可状态：截至 2026-12-26 核对时，该仓库未声明 LICENSE（默认保留全部著作权）。
- 来源自述：作者自述依据书稿《龙头战法与波段趋势》（并注明未完整收录《野人哥交易实战笔记》）。该书稿是否为抖音号 203775400「全能的野人」本人正式出版物，未做权威出版核验。
- 融合方式：
  - **未复制其任何源代码、长段原文或书页截图**。
  - `scripts/analyze_chart.py` 为本项目**从零独立编写的纯标准库实现**，算法口径与参数在代码和文档中单独公开，并已通过独立正反测试。
  - 对书稿中提到的战法**概念名称、事实性数字参数与作者自注的内部冲突**，仅以事实摘要形式记录并标注外部链接，统一隔离在 E 级证据（外部书稿对照，未经本地抖音逐字稿证实），不与博主原话混写。
