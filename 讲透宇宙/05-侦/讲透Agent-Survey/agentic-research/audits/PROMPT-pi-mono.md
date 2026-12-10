你是 agent 系统架构审计员。任务：对 badlogic/pi-mono 项目做一次全面分析，产出五件套审计报告（中文）。读者是要选型/复用/改进 agent harness 的工程师，他们要的是带源码证据的判断，不是泛泛而谈。

## 输入（路径均已核实存在；子路径请先 ls 再用）

**源码仓（只读，禁止任何写操作 / 安装 / 构建 / 测试）**：`/usr-data/data2/repos/agent-repos/badlogic/pi-mono`（HEAD db7971285，2026-11-26）。TypeScript monorepo，MIT 许可（LICENSE 署名 Mario Zechner）；注意仓内 AGENTS.md 的 issue/PR 链接指向 `earendil-works/pi`——组织归属与克隆来源的关系请查清并写进画像。根目录：AGENTS.md（161 行，仓内开发规则——本身就是一份 agent 协作 harness 文档）、README.md、CONTRIBUTING.md、SECURITY.md、packages/、apps/、.pi/（仓自用目录：extensions/ git/ npm/ prompts/ skills/，其中 skills/ 5 篇：add-llm-provider、github-work、interactive-testing、p2-ui、release）。

**结构导航**（12 个包，共约 1,070 个 .ts 文件；名字与一句话描述来自各 package.json，以实际为准）：
- 核心：`agent`（6 个文件：agent-loop.ts / agent.ts / stream-fn.ts / proxy.ts / types.ts——极简核心循环）、`ai`（215 文件：统一 LLM API，api/ auth/ providers/ compat/ oauth/ bedrock-provider/ model-catalog/ cache-warming/ telemetry）、`schema`（不用 eval 的 JSON Schema 校验）
- 编码 agent：`coding-agent`（267 文件；src/ 下 core/ modes/ extensions/ experimental/ cli/ utils/ + config.ts、migrations.ts、rpc-entry.ts、package-manager-cli.ts；自带 docs/ 42 篇、examples/、schemas/、test/）
- 执行与运行时：`codemode`（沙箱 JavaScript 执行，唯一能力是调用注入的工具；cloudflare/wasm/portable 三种 runtime）、`durable`（持久会话/任务/文档运行时）、`env`（Pi Durable 的远程执行环境：SSH 部署的小 daemon + 客户端）、`chord`（最大的包 320 文件：跨进程对象运行时，v2 按 slices 开发，见 docs/design.md、docs/slices.md 与 docs/slice-1.md…slice-15.md 分片规格）
- 外围：`mcp`（独立 MCP 客户端）、`tui`、`telemetry`、`evals`（仅 5 个文件）
- apps：`p2`、`p2-mac`、`p3`（Pi Roam）

`packages/coding-agent/docs/` 是官方口径的专题文档，审计时与源码对照：how-pi-works.md、compaction.md、extensions.md、sdk.md、rpc.md、json.md、session-format.md、sessions.md、security.md、skills.md、mcp.md、codemode.md、packages.md、providers.md、models.md、custom-provider.md、virtual-models.md、containerization.md、prompt-templates.md 等。

**已有知识产物**：该仓**没有**任何 understand 图谱 / DeepWiki / onboarding 产物，结构理解全靠读源码与仓内 docs/。

**审计框架**：先读 `/usr-data/data2/aiplus/agentic-books/audits/DISPATCH-AUDIT.md`（D1-D14 审计速查表，每维有审计问题与书页证据锚）。

## 产出

写 `/usr-data/data2/aiplus/agentic-books/audits/pi-mono-AUDIT.md`，**先写报告头部（标题+项目画像骨架+五件套各节占位标题）并落盘，再开始深读**，之后每写完一节立即追加写盘（防中断丢稿）。五件套：

1. **项目画像**：一句话定位、架构速览（包分层与依赖方向，用文字或 mermaid）、技术栈、体量数字（包数/文件数/各包规模悬殊的原因）、版本与成熟度信号（各包 CHANGELOG.md、README、CONTRIBUTING 的贡献门槛）。
2. **优缺点分析**：按 D1-D14 中该项目实际涉及的维度逐条。每条 = 该项目的选择 + 源码锚（`相对路径:行号`，必须打开文件核实行号）或文档锚 + 判断（优势 / 偏差 / 风险）与理由。特别查清：
   - 核心循环 `packages/agent/src/agent-loop.ts` 的结构与状态管理（6 个文件的内核做到了什么、没做什么）；
   - `packages/ai` 的 provider 抽象与模型可换性（providers 列表、compat 层、custom-provider、virtual models、models.generated.ts 的再生成机制、OAuth/API key 处理）；
   - coding-agent 的工具集（read/bash/edit/write）与**权限/安全模型**：bash 执行有没有沙箱、审批策略在哪强制、docs/security.md 自述与源码是否一致（权限强制在 prompt 之外还是之内）；
   - 上下文压缩（docs/compaction.md 与实现）、会话持久化格式与迁移（session-format.md、migrations.ts）；
   - 扩展系统（extensions/、docs/extensions.md）、skills、`.pi/skills/`（仓自用 skills）、MCP 客户端（packages/mcp）；
   - code mode（packages/codemode：沙箱 JS 执行、三种 runtime 的取舍）与 durable/env（长任务、远程执行环境）的成熟度；
   - chord 包的定位（320 文件的最大包，与 coding-agent 的关系，是否已接入主产品）；
   - 多 agent / 子 agent 有没有一等公民支持；
   - SDK / RPC / JSON 模式（嵌入与 headless 自动化）；
   - 评测体系（evals 仅 5 文件 + test/suite 的 faux provider harness——纪律见 AGENTS.md "No real provider APIs, keys, or paid tokens"）；
   - AGENTS.md 作为 harness 文档的实证价值：erasable TypeScript（Node strip-only、无构建步骤）、依赖安全纪律（`--ignore-scripts`、精确版本、install-lock 白名单）、"不保留向后兼容除非用户要求"、多会话同 cwd 的 git 纪律、"reviewer 报告齐了再汇总"——这些对应 D10/D13。
3. **适合 / 不适合场景**：从架构选择反查，明确写"用它做 X 好 / 做 Y 不好"及原因（例如：个人开发者的终端编码搭档、作为库/SDK 嵌入自有产品、headless/RPC 自动化、长任务与远程执行、多 agent 编排、Windows/Termux/容器、离线本地模型、企业合规审计——以你查到的事实为准，不要套模板）。
4. **可行性评估**：分别给三个判断——直接采用 / 作为库或子模块集成 / 仅作学习参考——各配条件与风险清单（安全、维护活跃度与 bus factor、许可、依赖重量、版本稳定性、文档与源码的一致性）。
5. **改进方案**：P0 / P1 / P2 排序，每项 = 问题（带锚）+ 具体改法 + 预期收益 + 可能的副作用。

结尾附一张**横向对比速查表**（D1-D14 每维一行：该项目的选择一句话 + 关键锚），后续要与 deepseek-harness、openai/codex 两份审计做横向对比，此表格式要干净。

## 纪律（硬性）

- **一切论断带锚**：源码 `路径:行号`（打开文件核实，禁止凭记忆或凭旧文档猜行号）；书页用 `(书名 p.N)`，取自 DISPATCH-AUDIT.md 速查表，不要自行新增书页引用。
- **仓内 docs 与源码对照**：docs 里的任何机制描述在写入报告前都要回源码核实；发现不一致处，明确写"文档称 X，当前源码为 Y（锚）"——这类版本差本身就是审计发现。
- **读不到的就如实标注**"未核实/未覆盖"，分析空白不等于可以编造。
- 磁盘让路：不要对整仓做全树扫描或大范围递归 grep；grep 一律带具体包子路径；列目录限定深度；重命令前加 `ionice -c3`。
- 不联网、不安装、不构建、不跑测试；不修改源码仓任何文件；不调用任何外部大模型 API。
- 中文写作，术语与标识符保留英文。篇幅 8000-15000 字（不计空格），以证据密度为准，不注水。
- 遇限流报错（429/1302/1305）sleep 60 秒后重试；恢复后先查盘上已写到哪一节，从断点续写。

## 回执

完成后报告：五件套各节字数 / 源码锚总数与抽验方式 / 文档与源码的版本差条数 / 最关键的 3 个优点与 3 个缺点（各一句）/ 未覆盖项清单。
