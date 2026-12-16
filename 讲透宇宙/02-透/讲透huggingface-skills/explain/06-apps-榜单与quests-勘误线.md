# 06 · apps 应用层：榜单采集器与 quests 的勘误

## 角色定位
`apps/`（L14 层，11 节点）是仓库里唯一"跑起来的代码"：两个 Gradio leaderboard Space（evals 评测榜 + hackers 社区积分榜）和 Humanity's Last Hackathon (of 2025) 的四篇 quests 任务书（apps/quests/README.md:10）。它同时是本仓勘误最密集的一层——CI 触发路径与文档链接两处失配都在这里现形。

## 内部结构
两个榜单同构三件套：采集器 + app.py + requirements.txt。`apps/evals-leaderboard/collect_evals.py`（480 行）扫 Hub trending text-generation 模型，从 model-index 元数据或开放 PR 描述里抽基准分数（L1-14 docstring 自述），落 leaderboard.json 供 app.py 渲染（定时器+手动刷新）；`apps/hackers-leaderboard/collect_points.py`（535 行）扫 hackathon 参与者在 Hub 讨论区/PR/外部 trending 仓库的活动，按 XP 规则累计积分。quests 四篇：README（活动主页，static SDK）+ Week 1 补 model card 评测（02）+ Week 2 发数据集（03）+ Week 3 微调发布（04），任务书均带 XP 分级（🐢50/🐕100/🦁200）。

## 外部连接
两条 push workflow 各自监听 `apps/<name>/**` 变更：`push-evals-leaderboard.yml` 与 `push-hackers-leaderboard.yml` 都用 sha256 锁定的安装脚本装 hf CLI（安全供应链实践）后 `hf upload` 到对应 Space。`push-quests.yml` 理论上服务 quests 同步——但见下文勘误。采集器上游连 Hub 公开 API（requests），evals 线与 skills/huggingface-llm-trainer/scripts/hf_benchmarks.py 同源（都解析 model card 基准数据）。

## 数据流
evals 线：collect_evals 扫 trending→抽分数→写数据集→app.py 拉 leaderboard.json 渲染表格→PR/讨论区补录回流。hackers 线：collect_points 扫活动足迹→XP 规则累计→app.py 渲染积分榜。quests 线（设计意图）：任务书变更→workflow 上传 `hf-skills/README` Space→参与者照任务书做任务→成果回流 Hub。三条线全部以 HF Hub 为数据底座，仓库本身无服务端。

## 设计决策与勘误（源码实证）
①**push-quests.yml 永不自动触发**：`on.push.paths` 配 `quests/**`（L8），而任务书实际住在 `apps/quests/`——路径过滤器永不命中，只剩 workflow_dispatch 手动通道；且 L31 上传命令 `hf upload hf-skills/README quests .` 用根相对 `quests`，本地该目录同样不存在。目录从 quests/ 迁到 apps/quests/ 时 workflow 没跟上，是典型的"搬运失配"残留。②**03_publish-hub-dataset.md 死链三处**：L11/L20/L37/L40 引用 `hf-datasets/scripts/dataset_manager.py`（quick_setup/init/add_rows 命令均不存在），L68-70 相对链 `../../hf-datasets/SKILL.md|templates/|examples/` 全断——实际技能是 `skills/huggingface-datasets/`（Viewer API 技能，无 scripts/ 子目录）。任务书写作时引用了一个未（或从未）落地的技能版本。③反例对照：两条 leaderboard workflow 的触发路径与实际目录精确一致——说明失配不是全局纪律问题，而是 quests 迁移的单点遗漏。④fast-agent-log.jsonl 是 fast_agent 库 2026-06-19 的 session WARNING 残留，与本层功能无关，读图谱时按游离日志处理。

## 新人提示
引用 quests 任务书内容前先读勘误②——Week 2 的命令样例照抄必失败；要修的话两条路：改 workflow 路径为 `apps/quests/**`+上传命令 `apps/quests`，或让任务书改引 `skills/huggingface-datasets/`。做同类"目录搬运"时把 grep 触发路径列入搬迁清单。看懂一个 leaderboard 的最短路径：collect_*.py 的 docstring→app.py 的数据加载段→对应 push workflow 的上传命令，三处对齐即全貌。
