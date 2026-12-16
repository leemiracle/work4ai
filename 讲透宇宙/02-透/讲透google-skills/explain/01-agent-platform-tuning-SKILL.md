# 01 · agent-platform-tuning/SKILL.md——全仓最长的工作流文档

## 角色定位

`skills/cloud/agent-platform-tuning/SKILL.md`（389 行）是 agent-platform-tuning 技能的主文档，也是全仓篇幅最长、流程最重的 SKILL 之一。它把"在 Agent Platform 上调优一个开源模型或 Gemini 模型"这件事固化成 agent 可执行的八步决策树，从模型类别确认一路走到部署收尾。frontmatter 的 description 同时划出负向边界：模型部署用 `agent-platform-deploy`、端点管理用 `agent-platform-endpoint-management`（后者不在本仓，是内部技能池成员）——SKILL.md 之间靠这种互相指名做职责切分。

## 内部结构

骨架是 "Workflow Decision Tree"（L20 起）：①模型类别确认（Open Model 还是 Gemini？没说就 STOP 反问，环境类问题例外须同步给 Phase 0 说明）→②环境→③数据集→④列映射确认→⑤超参→⑥提交→⑦监控→⑧部署。正文按 Phase 0-5 展开：Phase 0 环境与 IAM（L84 起）强制创建名为 `tuning_agent_venv` 的 venv（L140-145），且后续所有 Python 命令必须带 `source ~/tuning_agent_venv/bin/activate && ` 前缀（L151/L155）——这是给 agent 的确定性环境约定；IAM 部分要求双服务账号就位；提交前的硬约束是必须 `gcloud storage ls $DATASET_URI` 验证数据集真实存在（L286），防止拿假 URI 直接跑；成本估算环节调用 `scripts/calculate_cost.py`（L258），失败还有缺数据集错误处置段（L266）。Tier M 确认弹窗在提交与部署两处出现（L334/L370）。

## 外部连接

向上，被 README 技能清单收录；向下分派五篇 references：`data_prep.md`（GCS JSONL 双格式规范）、`hf_datasets.md`（五类推荐数据集）、`models.md`（可调优模型目录+基线超参表，明令禁止推荐目录外模型）、`tuning_guide.md`（FULL vs PEFT 取舍启发式）、`requirements.txt`（7 包版本锁定）。横向连五个脚本（calculate_cost/prepare_dataset/tune_open_model/monitor_tuning_job/cancel_tuning_job），文档与脚本一一行号级对应——例如 L258 的成本估算命令就是 calculate_cost.py 的 CLI 入口。姊妹技能 tuning-management 管"已存在作业"的 list/get/cancel，与本技能的"发起调优"互补。

## 数据流

典型链路：本地 CSV/JSON/Parquet → `prepare_dataset.py` 清洗映射为 messages 或 prompt/completion 双格式 JSONL（train_test_split 默认 0.2）→ 上传 GCS → `calculate_cost.py` smart_open 流式数字符×价目表出美元估算 → 用户 Tier M 确认 → `tune_open_model.py` 组装 CreateTuningJobConfig 提交（labels 打 `mg-source=agent-platform-tuning-skill` 溯源）→ `monitor_tuning_job.py` 轮询四终态（SUCCEEDED/FAILED/CANCELLED/PARTIALLY_SUCCEEDED）→ 交棒 deploy 技能部署。SKILL.md 就是这条流水线的总调度单。

## 设计决策

三个决策值得注意：其一，把"STOP 并反问"写成决策树第一分支——宁可不干活也不瞎猜模型类别，错误的调优作业烧的是真金白银；其二，venv 命名与前缀写死在文档里，消除 agent 自选环境的漂移；其三，成本估算前置且强制（估算→确认→提交的顺序不可倒置），与 Tier M 弹窗配合把"花钱操作"全部关进确认闸。GCS 预检（L286）则是防呆：URI 拼错时在提交前就失败，而不是等作业报错。

## 新人提示

读这份 SKILL 的正确姿势是把它当"决策树+阶段关卡"复合体：先看 L20 的树看清全局，再按 Phase 顺序下钻。注意 `agent-platform-endpoint-management`、`agent-platform-eval` 等被引用的技能不在本仓（属未公开内部池），别在仓内找。调数据集先读 data_prep.md 的 25% 验证集上限与质量优先原则；选模型先读 models.md 的超参表，目录外模型是禁选的。它旁边的 `agent-platform-tuning-management/SKILL.md` 只有 157 行，只管存量作业的三操作，别与本文档混淆。
