# awesome-universe — 开源宇宙弹药库（aiplus 的基础设施层）

> 创建 2026-11-12 · tmux session: `awesome-universe` · 本文件是项目总任务书

## 目标（用户原话）
充分利用开源项目。定位：**本机开源资产的情报中枢与弹药库**——为 finance/gameai/shortdrama/writing 四个赚钱项目供给「哪个开源项目能直接用、怎么用、成熟度如何」的持续供给线。

## 方法论基座（源自 DeepSeek「人类提问史」对话，2026-11-12 抓取）
- **三条真指标作为开源项目评级维度**（对话尾部「被微调/被接入/被协议化」直接落地）：
  - **被微调**：有人在其上做二次开发/插件/LoRA（=可复用基座，非一次性 demo）
  - **被接入**：被真实产品/工作流集成（=进入生产链路，非榜单玩具）
  - **被协议化**：成为标准/事实接口（MCP/API/文件格式，=基础设施）
  三条全满足=核心弹药；零条满足=谨慎投入。用此框架建 `RATING.md` 评级表。
- **问题先行**：不为了盘点而盘点——每次盘点挂靠一个消费方问题（「gameai 需要开源 TTS：哪些项目三条指标达标？」），Index 按「需求→项目」双向组织。
- **实验=提问的物化**：评级不停留在 README 印象——关键项目跑最小验证（clone/build/hello world）。

## 本地已有资产（先盘点再外求）
- **仓库群**：`/usr-data/data2/repos/`（3063 个 .git，含 agent-repos 2549 仓全量清单 `deepwiki-batch/inventory-master.tsv`——A 层 star>10k 已有 264+ 仓）+ `/usr-data/data1/`、`~/ai/`（13 仓推理栈等）
- **知识库**：`~/ai/work4ai/讲透*/`（NCCL/vLLM/SGLang/DeepSeek 全家桶/Android 148 仓等数十仓 DeepWiki+图谱+explain 深度知识库）
- **工具库**：`~/ai/pipeline-bin/`（deepwiki 抓取/git 镜像/understand 流水线脚本）
- **trending**：`~/ai/trend/github-trending-monthly/` 19 个月度 trending 仓

## 阶段计划
- **Phase 0（立即）**：`PROGRESS.md` 台账 + 本地资产清单 `INVENTORY.md`（各仓群规模/主题分布/索引文件路径）。
- **Phase 1**：按四个消费项目的需求建 `catalog/`（finance.md/gameai.md/shortdrama.md/writing.md）——每个需求条目：候选项目→三条指标评级→最小验证状态→接入建议。优先用 DeepWiki（`pipeline-bin/deepwiki/dw_fetch_mcp.py`）抓候选仓情报。
- **Phase 2**：关键弹药最小验证（跑通hello world 的记录+坑），产出《弹药简报》交四个项目。
- **Phase 3**：持续供给机制——每周扫描新增 trending/四个项目的新需求进目录。

## 工作纪律（硬性）
- tmux 运行，权限弹窗等人处理；每阶段落盘 `PROGRESS.md`；产物在本目录。
- 1302 自动重试；1308 watchdog 恢复后读 `PROGRESS.md` 续跑；子代理并发 ≤4；只用智谱 coding plan。
- 外抓 curl；GitHub clone 走 `pipeline-bin/git/` 镜像脚本（直连→gh-proxy→clash 三级容错）；大仓先浅克隆 depth1。
- 不重复盘点已有索引（先读 inventory-master.tsv 再动手）。

## 立即开始
写 `PROGRESS.md` → 盘点本地资产出 `INVENTORY.md` 初稿 → 按四个项目需求建 catalog 骨架。
