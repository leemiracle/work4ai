# 讲透 frontend-slides

> zarazhangrui/frontend-slides @24e420e（v2.1.0）· Claude Code skill 仓：把讲稿变成零依赖 HTML 幻灯片
> 源仓：/usr-data/data2/repos/agent-repos/repo/agent/awesome-agent-skills/skills-repos/zarazhangrui_frontend-slides

## 全链状态

| 阶段 | 状态 | 产物 |
| --- | --- | --- |
| understand 图谱 | ✅ | 仓内 .understand-anything/knowledge-graph.json：**185 节点/260 边/10 层/14 步 tour**，finalize 内置校验+独立 ua-inline-validate 双验 0 issues 0 warnings，fingerprints 161 文件基线@24e420e |
| onboarding | ✅ | onboarding/ONBOARDING.md：8 节，非空白 5347 字符，38 锚全源码核实 |
| explain | ✅ | explain/ 6 篇（每篇总字符 2200-2900），六节结构，行号锚全源码核实 |

## 仓库一句话

写给 coding agent 的「幻灯片工厂说明书」：SKILL.md 是 380 行操作宪法（Phase 0-6 状态机），34 套模板以 design.md/preview.md 双文件+selection-index.json 五维路由存在，固定 1920×1080 舞台是不可协商铁律，产出零依赖单文件 HTML。

## 图谱分层

1. 仓库入口与分发清单（3）
2. 幻灯片生成规范层（4）
3. deck-stage 渲染引擎与模板路由（3）
4-8. 34 模板按情绪谱系五组（暗色高冲击 6/编辑部杂志 7/网格海报 6/温暖手作复古 7/活泼+专业 8，共 68 文件）
9. 脚本工具链（3）
10. plugins 镜像分发结构（80）

## explain 索引

1. 01-SKILL.md-操作宪法——Phase 0-6 状态机、反 AI-slop 宣言、五原则
2. 02-deck-stage.js-渲染引擎——619 行 Web Component：shadow DOM 切页、slidechange 广播、print 分页
3. 03-模板体系与selection-index路由——五维元数据漏斗、design.md 令牌、clamp 翻译规则
4. 04-固定舞台基座viewport-base与HTML骨架——133 行强制 CSS、SlidePresentation、双轨渲染对比
5. 05-风格预设与动效语言——12 预设、情绪映射表、-clamp() 陷阱
6. 06-工具链与插件分发——extract/export/deploy 三脚本、79 文件逐字节镜像

## 源码级实证勘误（钉版）

1. **镜像规模**：根侧与 plugins/frontend-slides/skills/frontend-slides/ 的逐字节镜像为 **79 文件**（md5 全对账 0 差异），非直觉的 61；镜像侧另有 plugin.json，共 80 文件节点。
2. **deck-stage.js 宿主遗迹**：注释中 viewer-handle.ts、comment flow、data-om-validate（L49/L443）在本仓**无实现**——组件是从上游评论/审阅宿主系统抽出的复用件。
3. **两套切页机制并存**：生成物默认走 .slide.active 轻量路线（export-pdf.sh:209 依赖 .slide 选择器）；deck-stage.js 的 ::slotted([data-deck-active]) 是组件版——deck-stage 版幻灯片没有 .slide 类，直接跑导出脚本会 0 slides。
4. **design.md 的 clamp() 值非最终 CSS**：模板资产继承自流式排版的母库（zarazhangrui/beautiful-html-templates），SKILL.md:221 钉版须翻译成 1920×1080 舞台坐标。
5. **deck-stage.js 方法数**：DeckStage 类含 26 个成员（5 生命周期+13 私有方法+2 getter+6 公共 API），非粗看的"10 方法"。

2026-11-18 · understand 全链收官
