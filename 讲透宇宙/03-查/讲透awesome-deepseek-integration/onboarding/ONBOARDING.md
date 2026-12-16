# awesome-deepseek-integration 上手指南（ONBOARDING）

> 仓库：`deepseek-ai/awesome-deepseek-integration` @94a8348（"fix：修复了多语言 readme 中表格的格式问题"）
> 图谱：`.understand-anything/knowledge-graph.json`——155 节点/312 边（documents 218 + related 94）/10 层/14 步 tour，validator 0 issues，fingerprints 155 文件基线。
> 本文档所有行号锚均从源码核实（2026-11-13）。

## 1. 这是一个什么仓库

DeepSeek 官方维护的"集成案例精选"清单（awesome list），主体是**一份五语言索引加 93 个工具专页目录**。它不是代码库——149 个 document 节点全部是 Markdown——而是一个**以文档形态存在的生态位地图**：每个接入 DeepSeek API 的第三方工具（IDE 插件、聊天客户端、RAG 引擎、翻译插件）在 `docs/<工具名>/` 下有一个专页，根索引 `README.md` 用 HTML 表格把这些专页按 22 个分类陈列（`README.md:16` Table of Contents，`README.md:43` Project List）。

图谱层面它极轻：无 function/class 节点，全部 312 条边只有两种语义——`documents`（某工具的专页间引用与被根索引收录，218 条）与 `related`（工具间的生态关联与图片资产引用，94 条）。理解这个仓 = 理解**索引与专页的双层结构**与**五语言同步维护机制**。

## 2. 知识版图（10 层分层）

图谱按功能分 10 层（layers.json L01-L10）：

| 层 | 名称 | 节点 | 内容 |
|---|---|---|---|
| L01 | 根索引与流水线基座 | 8 | 五语言 README + understand 配置 + 品牌规范 |
| L02 | IDE 编码工具 | 14 | cline/continue/cursor/codegate 等 |
| L03 | Neovim 与原生编辑器 | 12 | avante.nvim 等 4 套插件 + Typral/wusigram |
| L04 | Agent 框架与协议集成 | 15 | agentUniverse/MCP 中文版/ATTPs/promptfoo |
| L05 | RAG 与知识工程 | 25 | ragflow/huixiangdou/dbgpt/translate.js |
| L06 | 通用聊天客户端 | 20 | chatbox/cherrystudio/chatgpt_next_web |
| L07 | IM 与平台入口 | 14 | 钉钉/raycast/SiYuan/Geneplore AI |
| L08 | 浏览器翻译与划词插件 | 18 | 沉浸式翻译/bob_translate/hcfy |
| L09 | 笔记效率与系统级集成 | 17 | liubai/zotero/UOS AI/siri 快捷指令 |
| L10 | 多语言翻译变体群 | 12 | Rearview 五语言全套 + docky-ai |

93 个 `docs/` 目录中仅 72 个进入图谱——其余 21 个（如 `docs/operit`、`docs/tencent`、`docs/eino`）只含 logo 图片无文本，被扫描器如实跳过。

## 3. 核心机制一：五语言索引与译本滞后

根索引有五个语言版本，章节（H3）数量分别是：**英文 22、繁中 21、西语 19、简中 17、日语 15**。也就是说四个译本全部滞后于英文版，且滞后程度随语言热度递增（`grep -c "^### " README*.md` 可复核）。仓库最新一条提交（94a8348）恰是"修复多语言 readme 表格格式"，说明译本同步是持续痛点。

语言变体的命名约定并不统一：主流是 `README_cn.md` 后缀，但 `docs/aingdesk/README.zh_cn.md` 用点分式、`docs/eechat/assets/README.zh-CN.md` 用大写 CN——三种写法并存（`docs/aingdesk/README.zh_cn.md:1`、`docs/eechat/assets/README.zh-CN.md:1`）。专页级多语言覆盖也分层：多数工具只有 en+cn 双语；`translate.js`、`4EVERChat`、`Alpha派`、`agentUniverse`、`docky-ai` 加了 ja；只有 `Rearview` 做到五语言全套（en/cn/es/ja/zh_tw + 4 个 webp 截图资产，见 `docs/Rearview/README_es.md:1`）。

## 4. 核心机制二：双 RAG frameworks 标题与编辑事故现场

英文版 `README.md` 存在**两个同名 "RAG frameworks" H3**：

- `README.md:625`——裸标题（无 span 锚）。其下条目是 ATTPs（agent 可信通信协议）、translate.js（翻译插件）、agentUniverse/BotSharp/eino（agent 框架）、腾讯优图 Youtu-agent——**没有一个是 RAG 引擎**。
- `README.md:678`——带 `<span id="rag">` 锚的标准段，ragflow 领衔，才是真 RAG 分类。

这是编辑事故的化石：新条目（ATTPs 等）曾被错插进一个旧标题下，后来的分类重构建了带锚的新段，旧段未清理。TOC 锚点全部指向 span id 版本，所以导航不会撞到孤儿段——只有顺序读原文或 `grep -n "^### RAG"` 才会暴露。图谱把 ATTPs 归 L04（协议层）、translate.js 归 L05（依 README 名义分类），并在两处 summary 记录了这个瑕疵。

## 5. 关键文件走读

- `README.md`（1319 行）——唯一权威源。22 个 H3 分类从 Applications（`README.md:45`）到 Others（`README.md:1155`），每分类是 HTML 三列表格（icon/链接/一句话描述）。`README.md:1317` Star History 收尾。
- `docs/cline/README.md`（49 行）——全仓措辞最特殊的专页：官方在自家集成清单里**劝退自家模型**。四条最佳实践中三条是负面清单：`docs/cline/README.md:39` 建议禁用 Cline 的 Auto Approve（并发请求会拖慢）、`:43` 大项目不推荐 DeepSeek+Cline（上下文过大显著变慢）、`:45` 干脆建议"换其他 LLM provider 获得更流畅体验"。这是理解 DeepSeek 官方对自身 API 在 agentic 场景短板定位的一手材料。
- `docs/translate.js/README.md`（89 行）——企业内网部署 translate.js 的操作手册。`:34-38` 给出华为 ModelArts 推理端点与 `translate.service.deepSeek.key=QM8jrVl98...ywA`（80 字符 Access token）。**该 token 在 cn/ja 译本（`README_cn.md:35`、`README_ja.md:34`）原样复制三份**——格式真实、非 `sk-` 占位符，疑似真实凭据硬编码进公开文档，属于应当上报的泄露样本（图谱 related 边保留了三语言页的关联，便于追责定位）。
- `docs/model_context_protocol/README_cn.md`——MCP 规范中文镜像页，是 L04 协议层的入口读物。
- `docs/_logo svg/guidelines.md`——DeepSeek 品牌素材使用规范（中英双语）：只准在真实接入 DeepSeek 模型/API 的前提下使用素材、禁止暗示官方合作、违规可撤销许可（`docs/_logo svg/guidelines.md:3-7`）。

## 6. 数据流：一条边怎么长出来

图谱的 312 条边刻画的是**文档引用流**而非代码执行流：根索引 README 表格条目 → `documents` 边 → 工具专页；专页之间的生态引用（如 README 同时收录 immersive_translate 与其阅读指引版）→ `related` 边；专页内嵌截图（`docs/Rearview/README.md` 引用 assets/ 下 4 个 webp）→ `related` 边指向 file 节点。六幅 webp 图（`docs/Rearview/assets/*.webp`、`docs/anda/assets/anda_diagram.webp`、`docs/anything-copilot/assets/Screenshot_DeepSeek.webp`）是仅有的 file 类资产节点。

工具专页自身的结构高度模板化：标题（工具名+一句话定位）→ 截图 → 安装/配置步骤（API Key 填哪里、base URL 指向 `https://api.deepseek.com`）→ 特色功能列表。读透一个专页（如 cline）即可横向迁移到全部 72 个。

## 7. 设计决策与已知问题

- **为什么用 HTML 表格而非 markdown 列表**：icon 列需要 `<img>` 定宽（`width="64"`），markdown 表格无法承载复杂样式；代价是译本 diff 噪声大——最新提交修的正是译本表格格式。
- **为什么分类带 span id**：TOC 锚点稳定（`README.md:45` 的 `<span id="applications">` 模式贯穿 22 个分类），新增分类不改锚名不破外链。L625 孤儿段正是这一机制**半途切换**的遗迹。
- **勘误清单**（图谱 summary 已同步记录）：①双 RAG frameworks H3（L625/L678）；②L625 段内容与标题完全不符；③四译本章节滞后（22/21/19/17/15）；④translate.js 三语言页疑似真实凭据；⑤语言变体命名三制并存（_cn/.zh_cn/.zh-CN）；⑥21 个纯图片目录无专页（索引里的 operit/eino 等条目外链 GitHub，无本地 docs 内容）；⑦`README.md:1143` Providers 分类仅 2 条目，是全索引最薄的一段。
- **图谱工艺备注**：批产物曾出现 `documentation:` 前缀（不在 merge 白名单），已全量归一为 `document:`（142 节点），另修复 batch-4 中 15 处 webp 边端点前缀错位——155n/312e 全量无损。

## 8. 新人提示与导览入口

1. **从 tour 走起**：`knowledge-graph.json` 的 14 步 tour 从五语言对比（S01）出发，经双 RAG 瑕疵（S02）→ cline 劝退页（S04）→ MCP 协议（S07）→ translate.js 凭据事件（S10）→ Rearview 多语言标本（S14）收束，覆盖全部 10 层。
2. **别把译本当真相**：任何章节计数、分类归属，以 `README.md` 为准；引用分类时优先用 span id 锚（`#rag` 而非行号——行号会漂，L625/L678 就是活证）。
3. **找配置配方直接进专页**：所有专页的 API Key/base URL 填写位是模板化的，`docs/cline/README_cn.md` 与 `docs/chatbox/README_cn.md` 是最短路径样例。
4. **安全红线**：translate.js 专页的 token 样例不要复制进任何真实环境；若fork 本仓，先脱敏 `docs/translate.js/README*.md` 三份文件。
5. **贡献新工具的正确姿势**：在 `docs/<工具名>/` 建专页（en+cn 双语起步），再在 `README.md` 对应**带 span id 的**分类表格里加一行——千万别重演 L625 的错插事故。

（完 · 2026-11-13 · 图谱基线 94a8348）
