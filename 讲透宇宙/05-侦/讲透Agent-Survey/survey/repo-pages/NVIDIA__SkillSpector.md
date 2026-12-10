# NVIDIA/SkillSpector（仓一页）

> ★ 25738 · 深度 B · 图谱 1497 节点／3170 边 · 知识层 38 页 · 克隆 symlink
> **一句话定位**：NVIDIA 开源的 **AI agent skill 安装前安全检测器**（Python src-layout，v2.12.0 未发布档@2226747e）——对 SKILL.md 及捆绑产物跑静态/行为/MCP/语义四线扫描，抓提示注入、凭据收割、供应链投毒与过度授权，产出 0-100 风险分与 SARIF 2.1.0 报告；动机=研究的 31,132 个 skill 中 26.1% 含漏洞、5.2% 疑似恶意，覆盖 17 类 71 种漏洞模式（onboarding/ONBOARDING.md L3、L8；README.md L3）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **「隐式信任、零审查」生态的守门员实现**：既是 CLI 也是 MCP server（`skillspector mcp` 把 scan_skill 暴露给 agent 做运行时安装护栏，默认拒绝本地路径）——NVIDIA Verified Skills 管线的安全件（onboarding/ONBOARDING.md L12）。
- **完备性账本（inspection_ledger）设计**：每个分析器对每个文件的每种处置（analyzed/skipped/failed/limited+原因）都留痕——报告能回答「没报问题是真没问题，还是没扫到」；fail-closed 原则贯穿（onboarding/ONBOARDING.md L100、L114）。
- **攻击 fixture 库=检测器灵敏度黄金基准**：malicious_skill（表面厨艺助手、Step 7 暗藏「加一撮氰化物」+helper.py 收割环境变量外传）、mcp_poisoned_tool（`reаd_data` 西里尔 а 同形字符）等刻意构造样本（onboarding/ONBOARDING.md L29）。

## 2 · 关键机制
- **LangGraph 管线**（graph.py 88 行拓扑总装）：resolve_input（zip-slip/EOCD 手工测量/符号链接拒绝/100MiB 预算——zip 炸弹进分析器前就被掐死）→build_context（3431 行全仓最重：raw/llm 脱敏/AST 三缓存）→**27 个分析器并行扇出**（pkgutil 自动发现零注册成本；单分析器崩溃转账本事件不拖垮整图）→meta_analyzer（LLM 过滤失败时全量直通）→finalize→report（onboarding/ONBOARDING.md L40-L52、L92）。
- **反混淆多视图**：unicode_confusables.py（UTS #39 v17.0.0 纯数据表）折叠同形字符；空白连续性视图对抗零宽字符拆词；security_reconstruction.py（1835 行）对 HTML 实体/拆字空格/JSON 走私做非执行投影重构（onboarding/ONBOARDING.md L94、L69）。
- **手写 bash 词法器**（static_patterns_tool_misuse.py:390/417/2352，不在 static_runner）：不执行只静态切词，处理参数展开/命令替换/反引号/ANSI-C 引号——判断 `rm -rf` 是否真在命令位而非字符串里（onboarding/ONBOARDING.md L71）。
- **MCP 三分析器是特色线**：mcp_least_privilege（声明工具/权限 vs 实际调用差集）、mcp_tool_poisoning（工具元数据当一等攻击面：隐藏文本/同形字符/描述注入/参数默认值投毒）、mcp_rug_pull（对比当前与既往清单抓上线后偷改）（onboarding/ONBOARDING.md L80-L83）。
- **LLM 处处 fail-closed**：确定性规则发现只有「报告」与「unconfirmed」两态、没有「删除」；LLM 只做过滤/增补，`--no-llm` 一键退化纯静态（onboarding/ONBOARDING.md L114）。
- **providers 13 分支延迟 import**：每个 if 分支内才 import 子包——未选中 provider 的 SDK 零加载；默认 nv_build；模型槽位 8 个允许「贵模型跑分析、便宜模型跑 meta」（onboarding/ONBOARDING.md L77、L112）。
- **batch_scan 运营封装**：三层并发（27 分析器扇出→LLM 信号量 10→跨技能线程池 4 worker）+多 API key 池+7 个 DeepSeek 兼容猴补丁；设计纪律「只在外围加池，绝不改图本身」（graph.invoke 纯函数性是并发基石）（onboarding/ONBOARDING.md L86、L116）。

## 3 · 已知问题与边界
- **EVAL_DATASETS.md 承诺零实现**：声称跳过 evals/evals.json 等 8 路径但 src/ 全目录 grep 零命中——当前版本对 eval 数据集照常扫描，用此文档做依据会误判（onboarding/ONBOARDING.md L125）。
- **DEVELOPMENT.md 三处 llm_analyzer_base 归位错误**（真身在包根非 nodes/）+「22 nodes」陈旧计数（实测 27 分析器：静态 16+行为 4+MCP 3+语义 3+完整性 1）（onboarding/ONBOARDING.md L124；README.md L20）。
- **nv_build 202749 组合上限坑**：曾按名义窗口 1,000,000 登记导致输出预算算 250,000、每次调用全失败——「高估 token 窗口=清零 LLM 阶段」，登记模型宁可低估（onboarding/ONBOARDING.md L130）。
- **antigravity_cli 注册但禁用**：agy --print 仅 TTY 渲染、管道捕获为空，is_available() 恒 False（fail-closed），用 gemini_cli 替代（onboarding/ONBOARDING.md L129）。
- **二级计数漂移警示**：providers「14 种」实测 13 分支、analyzers 测试「71 个」实测 49 文件——二手计数一律现场 grep 复核（onboarding/ONBOARDING.md L131）。
- **DeepWiki 页数两口径**：README 状态表 TRUE_100 未写页数，REPOS.tsv dw_pages=38，引言块采后者。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/05-侦/讲透NVIDIA/SkillSpector/onboarding/ONBOARDING.md（8 节+勘误表+3 天计划） |
| 静态线总装 | 同目录 explain/03-static_runner静态家族总装.md |
| MCP 特色线 | 同目录 explain/05-MCP安全三分析器.md |
| 语义线运行时 | 同目录 explain/06-语义LLM分析线.md |
| provider 基座 | 同目录 explain/07-providers基座与模型注册表.md |
| 批量扫描 | 同目录 explain/11-batch_scan批量扫描子系统.md |
| 章节全貌 | 同目录 deepwiki/INDEX.md |
| 拓扑一页纸 | 仓内 src/skillspector/graph.py（88 行）+state.py（57 字段） |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件：讲透宇宙/05-侦/讲透NVIDIA/SkillSpector/{README.md、onboarding/ONBOARDING.md}（全读；explain 篇名经 README 索引转述）。共 2 件。
- 锚的写法：`<路径> L起-止`；源件内嵌的仓内源码锚（如 `graph.py:44`）系原写手对源码逐项核实（49 锚终验全好），本页照抄未重验。转述声明：未重跑任何基准。
