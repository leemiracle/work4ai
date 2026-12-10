你是一名 agent 项目的源码精读写手。任务：读浙大 ZJU-REAL 组的四个"agent 平台型"仓库，写一张**机制模式卡**，产物落盘为中文文档。

## 输入（路径与 HEAD 均经主会话核实，2026-11-26）

仓根 `/usr-data/data2/repos/agent-repos/ZJU-REAL/`，只读，不联网、不安装、不跑任何脚本：

| 仓 | HEAD | star | 规模（git 跟踪） | 一句话线索（来自 README，须你核实） |
|---|---|---|---|---|
| `HugAgentOS` | `e32a1dae` 2026-11-24 | 636 | 6,996 文件；py/ts 约 4,112 | "the same task run twice, with audited self-evolution in between"——带审计的自进化 agent OS |
| `Polaris` | `3a11c50e` 2026-11-19 | 272 | 1,439 文件；py/ts 约 1,192 | 科研 agent 平台："six-stage pipeline, the Voyage agent core" |
| `ageval` | `d503be0a` 2026-11-25 | 82 | 1,616 文件；py/ts 约 1,086 | agent 评测框架；`plugins/` 下有待评 agent 的 harness 适配 |
| `Easel` | `011e10d` 2026-11-17 | 4,937 | 1,299 文件（476MB，大头是 .md 与资源）；py/ts 约 376 | 面向社交媒体创作者的开源内容工作台，建在 OpenClaw Agent 上 |

不要读：权重、数据集、图片、字体、lock 文件全文、`node_modules`、vendored 第三方目录。大文件（>2,000 行）只读目录、类/函数签名与你引用的片段。

## 每个仓要查清的事（查不到的如实写"未找到/未覆盖"，不要推测）

**HugAgentOS**
- "audited self-evolution" 的机制：进化发生在哪一层（记忆 / 技能 / 提示词 / 工具），审计记录什么、谁触发、有没有人工批准闸。入口线索：`README.md`、`README_CN.md`、`document/{en,zh-CN}/`、`AGENTS.md`、`REVIEW.md`、`.hugagent-edition`
- agent loop 与权限：`src/backend/` 里会话循环、工具执行、审批/权限在哪；`requirements-mem0.txt` 说明记忆层是否用 mem0，怎么用
- 工具面与形态：`desktop/HYBRID_MODE_DESIGN.md`、`desktop/native-tools.json`、`desktop/plugin-clis/`、`packages/workbench-protocol/`（人机交互面协议长什么样）、`packages/{chat-sdk,cli,workbench-sdk}`
- 这个仓自己怎么用 agent 开发：`.claude/skills/`、`AGENTS.md`、`REVIEW.md`、`CONTRIBUTING.md` 里给 agent 的纪律
- 部署与安全：`docker-compose.yml`、`deploy_kit/kubernetes/`、`SECURITY.md` 有没有威胁模型

**Polaris**
- 六阶段流水线与 Voyage agent core：`docs/architecture.md`、`docs/concepts.md`、`src/kernel/`、`src/backend/`——每阶段的输入输出、循环在哪、失败怎么处理
- 规范与策略怎么强制：`docs/discipline-packs.md`、`docs/golden-policy.md`（"规范包""金标准策略"是什么、是提示词约束还是代码闸）
- 执行隔离：`docs/byo-runner.md`（自带执行器）、`docker/`
- 与 deepseek-harness 的集成：`integrations/deepseek-harness/`——接的是协议、SDK 还是 CLI，配置在哪
- 插件与市场：`market/index.json`、`plugins/polaris-plugin-hello/`——插件契约
- 检索层与实验记录：`docs/embedding-and-retrieval.md`、`docs/experiments.md`（可复现性）
- 浏览器工具：`integrations/polaris-browser-extension/`

**ageval**
- 评测架构：`ARCHITECTURE.md`、`src/ageval/`、`src/ageval_sdk/`——评测 loop、任务加载、打分与汇总
- **harness 适配面**：`plugins/{acp-oneshot, agent-skills, dsh, home-files, miniswe, nooa, openhands, terminus-2}/`——逐个说明包什么（被评 agent 的 CLI？环境准备？），被评 agent 与评测器之间怎么隔离，凭据怎么给
- `skills/eval-ops-pitfalls/`：评测坑清单——逐条带回原文要点，这是方法论直接素材
- `skills/` 其余七项与 `AGENTS.md`、`.agents/skills/`：这个仓自己给 agent 的开发纪律
- 结果面：`services/registry/`、`apps/{hub,viewer}`

**Easel**
- OpenClaw agent 的配置与工具预算：`agents/openclaw.json5`、`agents/tool-budget/`、`agents/workspace/`、`agents/sync.sh`
- 技能与画像：`skills/{builtin,shared}/`（技能文件格式、数量、怎么被加载）、`profiles/_template/`（账号画像怎么注入 agent）
- loop 与发布闸：`easel/`（`harnesses/`、`gateway_endpoint.py`、`direct_api.py`、`chat_runs.py`、`manual_publish.py`、`local_agents.py`）——人在哪一步确认
- 规格驱动痕迹：`specs/`；中英文档差异（`README.md` 与 `README_EN.md`）；`WECHAT_OA_INTEGRATION.md`

## 产出

写 `/usr-data/data2/aiplus/agentic-books/projects/p4a-zju-agent-platforms.md`。**先写头部落盘，再每写完一个仓立即追加写盘。**

结构：
1. 头部：这四个仓构成什么图景（学术组从训练算法走向"可运行平台"的证据）、读法与口径说明、覆盖清单（读了哪些目录、没读哪些）
2. **逐仓机制卡**（四仓各一节）：定位 → 架构分层 → 关键机制逐条（每条带 `仓目录/相对路径:行号` 锚，说明"怎么运转"而不是"有什么"）→ 该仓自己的 agent 开发纪律 → 与其他三仓的异同
3. **横向对照表**：四个仓 × 设计维度（D1 定位边界 / D2 模型推理 / D3 Loop 与 Harness / D4 工具层 / D5 记忆 / D6 规划分解 / D7 多 agent / D8 安全与信任 / D9 数据与知识底座 / D10 开发流程 / D11 评测 / D12 框架选择 / D13 部署运维 / D14 落地形态），格内一句话 + 锚
4. 「对 Agent 设计的启示」12-15 条，每条带锚；侧重：自进化怎么做得可审计、规范包与金标准策略、评测框架与被评 agent 的边界、技能库与画像的组织方式、人在回路的位置、这些平台自己怎么用 agent 开发自己
5. 「勘误与版本差清单」：README / 文档声称与源码不符之处，每条给文档锚 + 源码锚（没有就写"未发现"，不要凑数）
6. 「未覆盖项」

## 纪律（硬性）

- **锚的写法**：一律 `仓目录/相对路径:行号`（如 `HugAgentOS/src/backend/xxx.py:120-134`），以仓目录为根，**必须带仓目录名**（一张卡跨四个仓）。引用前用 Read 工具或 `sed -n '起,止p'` 打开那几行核实；禁止凭目录名、函数名或 README 推断内容。
- 每个维度至少一个锚是你亲自打开核实过的源码行；只有文档依据的结论标 `(文档)`。
- 文件大就分段读；`grep -rn` 定位后再读片段。禁止一次读入上千行。
- **每写完一个仓立即追加写盘**，防中断丢稿；被限流中断后先查盘上断点再续写。
- 中文写作，术语与标识符保留英文。**篇幅（不计空格、去代码块、去行号锚）12,000-18,000 字**；机制密度优先，不注水。
- 只读；不联网、不安装、不执行仓库里的脚本、不调用任何外部大模型 API。
- 遇限流报错（429/1302/1305）sleep 60 秒后重试。
- 不要派发任何子代理，全部自己做。

## 回执

完成后报告：仓数 / 总字数（`wc -m`）与去锚正文字数 / 锚数与涉及文件数 / 四个仓各自最有价值的 1 个机制（各一句）/ 勘误条数 / 未覆盖的主要目录。
