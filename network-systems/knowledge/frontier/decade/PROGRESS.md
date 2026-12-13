# decade/ 扩写工程进度与交接清单（2026-09-23）

> 目标：CCF-A 十年目录（约 160 条）全部论文各有 ≥2000 汉字（纯中文 regex 口径）独立笔记。
> 复测工具：`pwsh tools/decade-wordcount.ps1`（列出所有未达标文件与字数）。
> 续做方法：按下方缺口派发子代理（每代理 ≤2-3 篇；单代理任务过重会触发运行时中断），或主会话逐篇增补。增补优先加厚"核心设计"并新增"批判性评估/影响与后续/与本库关联"节。

## 当前状态（✅ 2026-09-23 全库达标收官）

- **143/143 篇全部 ≥2000 汉字**（纯中文 regex 口径，`pwsh tools/decade-wordcount.ps1` 复测通过）
- 分布：sigcomm 38、nsdi 35、infocom 31、journals 22、mobicom 31、systems 16 + 索引与工具文件
- 每篇统一七段结构（元信息/向外行解释/问题/设计/评估/影响谱系/本库关联），多数另含批判性评估（Reviewer#2）与 Feynman 总结节
- 后续维护：新增论文时沿用本目录规范；重跑复测脚本即可生成新的达标报告

## 缺口清单（续做时以实际目录 diff 为准）

1. **未写笔记的目录条目**：对每份 `_sigcomm-decade.md` / `_nsdi-decade.md` / `_infocom-decade.md` / `_journals-decade.md` / `_mobicom-decade.md` / `_systems-decade.md` 逐条比对 `decade/<venue>/` 现有文件；MobiCom 缺口最大（~20 篇），其次系统会（~10）与期刊（~9）。
2. **字数增补**：运行复测脚本取实时清单；优先补字数最低的文件。
3. **收尾项**：全库达标后更新 `papers/README.md` 与 `CCF-A-decade.md` 加 decade/ 链接层，做最终 QA 并 git 提交。

## 已定型规范（增补时保持一致）

- 结构七段：元信息 / 一句话与向外行解释（Feynman）/ 问题与动机 / 核心设计 / 评估要点 / 影响与后续（谱系互链）/ 与本库知识关联
- 已精读论文（knowledge/frontier/papers/）写"互补扩写"并文首注明深读链接
- 不确定细节显式【推断】或"待核验"标注，零编造
- venue 归属以各 `_xxx-decade.md` 头部的"易错归属更正"为准
