# decade/ 扩充工程状态（供续作会话使用）

> 更新：2026-09-23（主会话派发深度达上限后转人工增补）

## 目标
CCF-A 十年目录（~155 条）中每篇论文在 `decade/<venue>/` 有独立笔记，每篇 ≥2000 汉字（纯中文 regex `[\u4e00-\u9fff]` 计数）。

## 覆盖状态（篇数/目标）
- sigcomm: 37/38（缺：核对清单，1 篇待补）
- nsdi: 34/35
- infocom: 29/30（注：Rumble-RIS 勘误为 MedComNet'24，从 31 减 1）
- journals: 10/22（缺 12：JSAC 语义四篇、ToN 尾部、TMC 等，见 `_journals-decade.md` 清单 diff 目录）
- mobicom: 14/31（缺 17，见 `_mobicom-decade.md`；注意另一并行会话也在写，先 diff）
- systems: 5/16（缺 11，见 `_systems-decade.md`）

## 字数达标状态
约 109 篇 <2000 汉字待增补。方法：读文件→保留结构→追加"批判性评估（Reviewer#2）/影响与后续/与本库知识关联"或加厚"核心设计"→只增不删→regex 自查。

## 增补优先级建议
1. nsdi 短文（32 篇，venue 已齐）
2. infocom 短文（22 篇）
3. journals/mobicom/systems 先补缺再增补

## 互链规范
增补时挂接：`../sigcomm/`、`../nsdi/`、`papers/`（精读层）、`SYNTHESIS-*.md`、`_journals-decade.md` 等谱系。

## 勘误登记
- Rumble-RIS：实为 MedComNet'24 BP，非 INFOCOM（已改 `_infocom-decade.md`）
- 2017-fb-transparent-compression.md：系统名/作者属常识性记忆，需 USENIX 官网复核
- BrickSP 作者阵容未经逐条 web 复核
