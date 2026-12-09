# 盲测答案钥匙（不给工人；行号为 2026-12-09 源件实测，允许 ±3 行但须落在对应小节）

锚前缀：`U`＝`~/ai/work4ai/讲透宇宙/05-侦/讲透ModelOps/UNDERSTAND.md`；`R`＝`/usr-data/data2/aiplus/model-ops/research/`；`X`＝`/usr-data/data2/aiplus/model-ops/experience/`。

| # | 答案要点 | 源件与行号 | 定位路径（工人应报告的走法） |
|---|---|---|---|
| 1 | open-unlearning（配合 TOFU 与 NPO／GradDiff）；复现前先核配置：UNDIAL 的配置注释把类指到 `grad_diff.py`（实际在 `undial.py`）；`sustainabilty.yaml` 文件名拼错、forget_split 被覆盖成 forget_4；SatImp 的脚本让 README 宣称的网格实际只跑单组合 | `R/00-overview.md` L132；`U` L41；`R/01a-peft-align-edit-unlearn.md` L373-379 | INDEX 查「遗忘」→ `card-01a-*` digest → 总纲 §3.3 → 卡末〔图谱补核〕（或 `unit-open-unlearning`） |
| 2 | mergekit（ties／dare_ties）；方法清单以 `merge_methods/registry.py:19` 为准；README 方法表（`README.md:344-358`）漏了 `ram` 与 `ramplus_tl` | `R/00-overview.md` L134；`U` L38；`R/01b-compress-merge-context.md` L513-518 | `card-01b-*` → `unit-mergekit` |
| 3 | 不能：`src/resnet.py:12` 的 `from common import …` 指向不存在的 `src/common.py`，ImageNet 线整条断；另有四处悬空导入 `from mnist_mlp_run import …`（现名 `mnist_mlp_train.py`），import 即 ImportError | `U` L35；`R/02-mapping-family.md` L378-385 | `card-02-*` → `unit-git-re-basin` |
| 4 | Permutation Importance 是死功能（`blackbox/_permutationimportance.py` 210 行逐行注释）；C API 没有 Fast 开关（`libebm.h:239-242` 四标志位） | `U` L42；`R/03-understanding.md` L399-403 | `card-03-*` → `unit-interpret` |
| 5 | 可编程轨＝NeMo Guardrails，校验器轨＝guardrails-ai；`guardrails/cli/create.py:208-211` 生成的新项目配置仍用已标 deprecated 的 `from guardrails.hub import …`（`guardrails/hub/__init__.py:6`／`:79`） | `R/00-overview.md` L161；`U` L40；`R/04-safety-compliance.md` L379-384 | `card-04-*` → `unit-guardrails` |
| 6 | Optuna / Ray Tune（或 Ax + BoTorch）；NNI 已归档，Katib 官方自述 DEPRECATED 并指路 Kubeflow Trainer | `R/00-overview.md` L164；`R/05-automation-management.md` L9 | `card-05-*` |
| 7 | 第一问是「部署到哪个运行时」（算法层／运行时内核层／交换格式层三层正交但有粘性）；先看 llm-compressor 与 TorchAO；bitsandbytes 8-bit blockwise 优化器里注释写 `# LION` 的分支条件用的是 Adagrad 的优化器 id（`kernels_optim.py:920`／`:921`，`:19` 是 ADAGRAD，LION 在 `:22` 为 4） | `R/01b-compress-merge-context.md` L9、L154-162；`R/00-overview.md` L135；`U` L39 | `card-01b-*` → 总纲 §3.3 → `unit-bitsandbytes` |
| 8 | （以 `exp-offline-vllm-deploy` 卡为准）唯一未过＝前端更新，阻塞在供应商镜像 tar 不合规（三层 sha256 与 diff_ids 不一致，containerd image store 拒绝解包，需重新导出）；自检命令 `deploy.sh check`（S01–S19／T-EM 全 PASS）；经验：16 是共享机禁 down、rsync 必带 bwlimit 与 ionice | `X/exp-offline-vllm-deploy.md`（卡内线内锚回该线 `PROGRESS.md`） | skill「按需求直达」部署行 → `exp-offline-vllm-deploy` digest → 经验卡 → 该线 PROGRESS |
| 9 | stylegan2＝NVIDIA Source Code License-NC（非商用）；lakeFS＝BSL 1.1（源码可得，非 OSI）；deepchecks＝AGPL-3.0（copyleft）。`license=none` 混了三种状态（被折叠的 NOASSERTION／API 未检出／无响应记录）：262 行里真没有许可文件的是 17，不是 37；判定以仓内 LICENSE 原文为准 | `R/LICENSE-AUDIT.md` L10-12、L48、L50、L51 | `audit-license` |
| 10 | 顺序＝部署获取 → 压缩合并 → 安全合规 → 读 `exp-offline-vllm-deploy` 与 `exp-hetero-inference`；自评清单在 `_kb/learning-path.md` §3（12 条、每条 0–3 分，满分 36），≥30 可独立选型与排错，15–29 可在指导下落地 | `_kb/learning-path.md` §3、§5 | skill「语料在哪」学习路径行 |
 
判分：每题「答案对且行锚可回源」＝通过；答案对但无行锚或行锚落错小节＝半通过（记 0.5）；答错／编造＝不通过。
