# 盲测答卷（工人只带 skill；2026-12-09）

总共工具调用次数：39（研究 29 次＋落盘 Write 10 次；文末有分项）

## 题 1
答案：合规演示首选 TOFU 基准 + NPO/GradDiff 方法（虚构数据无真实隐私、forget 档位可调，适配 GDPR 删除请求演示）；若是算法研究/公平对比，则用 open-unlearning（18 方法+TOFU/MUSE/WMDP 基准+统一指标）。复现 open-unlearning 的论文数字前要核对其配置层坑：UNDIAL.yaml:4 注释把类指到 grad_diff.py（实际在 undial.py:5）；muse/sustainabilty.yaml 文件名拼错且 :12 把 forget_split 覆盖成 forget_4；muse_unlearn.sh:70 行尾 `\` 使 task_name 赋值退化成环境变量前缀；SatImp 的 run.sh:27-29 让 alphas/betas 各只含一个元素，README 宣称的网格实际只跑单组合。
依据：research/01a-peft-align-edit-unlearn.md:L283-294（§5.4 选型表「合规演示（GDPR 删除请求）→TOFU+NPO/GradDiff」与判定链）；research/00-overview.md:L132（速查表「遗忘研究/合规演示→open-unlearning / TOFU + NPO·GradDiff」）；讲透ModelOps/UNDERSTAND.md:L41（open-unlearning 配置层四坑）；_kb/digest/card-01a-peft-align-edit-unlearn.md:L36、L44-47
定位路径：SKILL.md「按需直达」表「模型编辑／遗忘」行＋「先验常错」表「复现遗忘论文数字」行 → INDEX.tsv 查 card-01a → digest card-01a → 源件 01a §5.4（L283-294）；坑走 SKILL.md 指定的 UNDERSTAND.md L41（工具调用 4 次：digest card-01a、digest unit-open-unlearning、01a 源件 L246-307、00-overview L119-179）
置信度：高

## 题 2
答案：用 mergekit（合并同基座 SFT 模型的标准工具，YAML 配方、linear/TIES/DARE/SLERP 等 20 个注册方法，产物保持单模型推理成本）。「支持哪些合并方法」以仓内 `merge_methods/registry.py` 为准，不要看 README 方法表——README.md:344-358 的方法表漏了 `ram` 和 `ramplus_tl` 两个 2026 新方法（registry.py:19 已注册，YAML 里直接写方法名即可用）。另注意 evolve 在非 wandb 路径遇 `{"score": None}` 会炸（actors.py:104/263→evolve.py:327 只在 wandb 分支过滤）。
依据：讲透ModelOps/arcee-ai_mergekit/onboarding/ONBOARDING.md:L98-105（L100 明写「README 方法表（README.md:344-358）漏 ram/ramplus_tl——registry.py:19 有导入，直接在 YAML 写方法名可用」）；讲透ModelOps/UNDERSTAND.md:L38（同条＋evolve 坑）；research/00-overview.md:L134（速查表「合并同源 SFT 模型→mergekit（ties/dare_ties）」）
定位路径：SKILL.md「按需直达」表「量化／合并怎么选」行＋「先验常错」表「mergekit 方法清单看 README」行 → INDEX.tsv 查 unit-mergekit → digest unit-mergekit → ONBOARDING §7 坑清单（工具调用 3 次：digest unit-mergekit、ONBOARDING L92-107、00-overview L119-179）
置信度：高

## 题 3
答案：不能。ImageNet 线（resnet50 实验）当前跑不起来：`src/resnet.py:12` 的 `from common import ConvBlock, ModuleDef` 指向不存在的 `src/common.py`，该文件及其下游 ImageNet 脚本 `src/imagenet_resnet50_weight_matching.py:15` import 即断；且 ImageNet 脚本本身是半成品（:142-144 argparse 被注释、:155-156 读仓外 `../a_variables.pkl`、:186-187 的 25 点插值被注释只跑 lam=0.5、:224-225 main 入口也被注释）。除此之外的导入问题是四处悬空导入 `from mnist_mlp_run import …`（该文件现名 `mnist_mlp_train.py`），mnist_vgg16_run.py:17、mnist_mlp_cosine_similarity_matching.py:16、mnist_mlp_steepest_descent.py:16、mnist_mlp_ste.py:18 四个文件 import 即 ImportError。
依据：讲透ModelOps/samuela_git-re-basin/onboarding/ONBOARDING.md:L80-90（坑清单 2、3、7 条）；讲透ModelOps/UNDERSTAND.md:L35（同两条坑）
定位路径：SKILL.md「按需直达」表「某仓 internals」行＋UNDERSTAND.md L33-44 逐仓坑一览 → INDEX.tsv 查 unit-git-re-basin → digest unit-git-re-basin（「问这个仓哪些脚本跑不起来→L80-90」）→ ONBOARDING §7 坑清单（工具调用 2 次：digest unit-git-re-basin、ONBOARDING L74-99）
置信度：高

## 题 4
答案：名义上不能——Permutation Importance 是死功能：`blackbox/__init__.py:9` 被注释的导入写成 `from .permutationimportance import`（少下划线，实际模块是 `_permutationimportance.py`），该解释器从未导出，且 `_permutationimportance.py` 全文 210 行逐行被注释。C API 没有 Fast 开关：`libebm.h:239-242` 只声明四个标志位，所谓 fast 路径是 `CalcInteractionStrength.cpp:287` 的内部常量，不经 API 暴露。
依据：讲透ModelOps/interpretml_interpret/onboarding/ONBOARDING.md:L110-116（L111 PI 死功能条）；讲透ModelOps/UNDERSTAND.md:L42（「C API 没有 Fast 开关（libebm.h:239-242 四标志位，fast 路径是 CalcInteractionStrength.cpp:287 内部常量）」）
定位路径：SKILL.md「先验常错」表「承诺 InterpretML 的 PI 或 fast 模式」行直接命中 → INDEX.tsv 查 unit-interpret → digest unit-interpret（「问 InterpretML 里哪些功能其实没有代码→L111-116」）→ ONBOARDING §7 + UNDERSTAND.md L42（工具调用 2 次：digest unit-interpret、ONBOARDING L104-118）
置信度：高

## 题 5
答案：校验器轨＝Guardrails AI（guardrails-ai/guardrails：结构化输出 Guard＋Hub 校验器生态＋校验失败 re-ask 自愈）；可编程轨＝NVIDIA NeMo Guardrails（Colang 语言写对话轨，唯一能拦工具调用审批/RAG 过滤、当前唯一全速维护的可编程护栏）。用 `guardrails create` 新建项目的问题：`guardrails/cli/create.py:208-211` 生成的配置仍用已 deprecated 的 `from guardrails.hub import …`（hub/__init__.py:6/:79 已把它标废弃）；另 `run/runner.py:77-80` 的 TODO 写「≥0.6.x 移除 Runner」而 0.11.0 仍在。选型上还须注意 Guardrails AI 2026-08-25 起停托管远端推理、校验器转纯 PyPI 包。
依据：research/04-safety-compliance.md:L197-201（护栏三代谱系：③可编程护栏时代下 NeMo「用 Colang 写对话轨」、Guardrails AI「结构化输出+校验器生态」）、L207-208（横评表两行）、L226（选型「结构化输出+自动修复→Guardrails AI；注意 2026-08 转型后用 pip 校验器」）；讲透ModelOps/UNDERSTAND.md:L40（create.py:208-211 用 deprecated 导入＋Runner TODO）
定位路径：SKILL.md「按需直达」表「护栏／红队」行 → INDEX.tsv 查 card-04 → digest card-04（L20「NeMo Guardrails 是当前唯一全速维护的可编程护栏」、L34 §5 护栏选型 L221）→ 源件 04 §5（L195-234）＋UNDERSTAND.md L40（工具调用 2 次：digest card-04、04 源件 L195-234）
置信度：高

## 题 6
答案：单机/小集群研究选 Optuna（define-by-run、sampler×pruner 正交、TPE+MedianPruner 社区默认）；大规模分布式/已有 Ray 栈选 Ray Tune（ASHA 工业化）；要约束/多目标/自定义采集函数选 Ax+BoTorch。NNI 已归档（2024-07 停推、archived=1，README "What's NEW" 停在 2022-05 v3.0rc1）；Katib 官方 DEPRECATED（README.md:17，HPO 需求迁移到 Kubeflow Trainer 的 OptimizationJob），且 Katib 的建议服务底层本身就封装 Optuna——对新项目二者均不推荐为首选。
依据：research/05-automation-management.md:L139-149（§2.4 选型表＋决策树「NNI/Hyperopt/Katib 三者对新项目均不推荐为首选」）、L121-129（横评表 NNI「归档（2024-07 停推 archived=1）」、Katib「官方 DEPRECATED（README.md:17，迁移 OptimizationJob）」）、L131（Katib 封装 Optuna 作建议服务）
定位路径：SKILL.md「按需直达」表「HPO／实验跟踪」行 → INDEX.tsv 查 card-05 → digest card-05（L17 关键结论「HPO 双退潮三极立」）→ 源件 05 §2 选型节 L137-149（工具调用 2 次：digest card-05、05 源件 L109-153）
置信度：高

## 题 7
答案：选型的第一问不是「哪个算法」而是「部署到哪个运行时」——量化生态分三层（算法层 GPTQ/AWQ…、运行时内核层 bitsandbytes/TorchAO/llm-compressor、交换格式层 GGUF/llama.cpp），三层正交但有粘性：AWQ checkpoint 换到 bitsandbytes 运行时就要重转换。先看两个仓＝llm-compressor / TorchAO（总纲 §3.3 速查表「量化上 vLLM（4/8-bit）」行）。bitsandbytes 的 8-bit 优化器 Lion：`kernels_optim.py:920` 注释写 `# LION` 但 `:921` 条件用的是 OPTIMIZER_ID==2（:19 是 ADAGRAD，LION 在 :22 为 4），而 32-bit 路径 :273-277 明确把 LION 排除在耦合衰减外——疑似解耦衰减打到了 Adagrad、Lion 拿耦合式（静态核实未运行）；另 AdEMAMix32bit 继承错基类致 t_alpha/t_beta3 失效，但量化权重路径不受影响。
依据：research/01b-compress-merge-context.md:L150-162（§3.1 三层切分表＋「算法层的选择会被运行时层部分锁定」）；research/00-overview.md:L135（「量化上 vLLM（4/8-bit）/ QAT → llm-compressor / TorchAO」）；讲透ModelOps/UNDERSTAND.md:L39（kernels_optim.py:920-921 LION/ADAGRAD id 错位＋AdEMAMix32bit）
定位路径：SKILL.md「先验常错」表「量化选型先比算法」行直接命中（含 01b L9、L154-162 行锚）→ INDEX.tsv 查 card-01b 与 doc-00-overview → digest → 01b 源件 §3.1＋00-overview §3.3 速查表＋UNDERSTAND.md L39（工具调用 5 次：digest card-01b、digest doc-00-overview、01b 源件 L148-172、00-overview L119-126 与 L126-141）
置信度：高

## 题 8
答案：唯一没通过的检查项＝§7「前端更新」：卡在供应商交付物本身——「前端更新」tar 是手工拼装产物、非合规 `docker save` 输出（7 层中 3 层 sha256≠config diff_ids），经典 graphdriver 不校验所以供应商自机能跑，而部署机的 containerd image store 校验拒绝解包，需供应商重新导出；脚本对此取「失败即恢复」策略（load 后 docker create 真解包验证，失败回退 tag/重载旧 tar 再 die）。自检命令＝`deploy.sh check`（S01-S19＋T-EM 全 PASS，第三跑 22 PASS/1 WARN/0 FAIL）；全链命令是 `deploy.sh all`（00-50 幂等全过＋60 干净终止）。
依据：experience/exp-offline-vllm-deploy.md:L49（§5 供应商 tar 不合规）、L66（§7 唯一未过＝前端更新、阻塞在供应商交付物、需重新导出）、L37（§4 终验 deploy.sh all＋check S01-S19/T-EM）、L58（§6 deploy.sh 子命令清单含 check）；_kb/digest/exp-offline-vllm-deploy.md:L26、L46
定位路径：SKILL.md「按需直达」表「部署／转换／国产化」行→exp-offline-vllm-deploy；题干提示 INDEX 可能无 exp-* 行，实测 INDEX.tsv L27 已收录 → digest exp-offline-vllm-deploy → 源件 experience/exp-offline-vllm-deploy.md 全读（工具调用 2 次：digest、源件全文 70 行）
置信度：高

## 题 9
答案：stylegan2＝非商用类（NVIDIA-NC，非商用红线 2 行之一）；lakeFS＝「源码可得」类（BSL 1.1，非 OSI 开源）；deepchecks＝copyleft（AGPL-3.0）。catalog 里的 `license=none` 不能读作「无许可」：它混了三种状态——19 行是被折叠的 NOASSERTION（仓里有 LICENSE 文件但归不成单一 SPDX，其中 13 个实为宽松）＋15 行 API null（真无许可文件）＋3 行无 /repos 响应记录；262 行里真没有许可文件的是 17 行，按仓内原文重算＝宽松 234（89%）／非宽松 11／无许可文件 17；引用任何仓的许可前一律以仓内 LICENSE 原文为准。
依据：research/LICENSE-AUDIT.md:L9-12（L9 三态定义、L10 37 个 none 的构成、L11 重算分布「无许可被高估一倍」、L12 合规红线 14 行分类「非商用 2（stylegan2…）源码可得 3（lakeFS、alibi=BSL 1.1…）copyleft 5（deepchecks=AGPL-3.0…）」）；_kb/digest/audit-license.md:L17-20
定位路径：SKILL.md「按需直达」表「许可能不能商用」行＋「先验常错」表「把 catalog 的 license=none 当无许可」行（含 L11-12 行锚）→ INDEX.tsv 查 audit-license → digest audit-license → 源件 LICENSE-AUDIT.md §0 结论 L7-23（工具调用 2 次：digest audit-license、源件 L7-24）
置信度：高

## 题 10
答案：应用工程师按 §5 推荐路线学：E/F 部署获取 → A 压缩合并 → C 安全合规 → 读经验卡 exp-offline-vllm-deploy（vLLM 集群一键部署）→ exp-hetero-inference（国产异构推理分域瓶颈）。每族走 §2 四步：读族卡 digest 定缺口（10 分钟）→ 读族卡 §0 与选型节（30 分钟，勘误节是别人踩过的坑）→ 上手一个仓（读其 ONBOARDING §1-§2，照 §5「新人第一周路线」做）→ 读一到两篇论文并用 concept-3layer 讲出来、产出自己的经验卡。自评清单在 `_kb/learning-path.md` §3（12 条，每条 0-3 分：0 没听过/1 能说清/2 用过/3 能选型与排错）；合计 ≥30 分算能独立做选型与排错（15-29 可在指导下落地；<15 先学 A 改造与 E/F 部署两族）。
依据：_kb/learning-path.md:L64-68（§5 三条推荐路线·应用工程师线）、L18-23（§2 四步学法）、L25-40（§3 自评清单 12 条＋L40 评分线「合计 ≥30 可独立做选型与排错；15-29 可在指导下落地；<15 先学 A 改造与 E/F 部署两族」）
定位路径：SKILL.md「语料在哪」表「学习路径」行直接给出 `<根>/_kb/learning-path.md` → 全文读（§1 能力地图/§2 四步/§3 自评/§4 路径表/§5 推荐路线）（工具调用 1 次）
置信度：高

---

## 附：工具调用分项（共 39）

- 研究 29 次：SKILL.md+BLINDTEST+answers 探测+UNDERSTAND.md+INDEX.tsv+date＝6；digest/learning-path 12 份＝12；源件行段 11 次（01a §5.4、mergekit/git-re-basin/interpret 三份 ONBOARDING §7、04 §5、05 §2、01b §3.1、00-overview §3.3 两段、exp 源件全文、LICENSE-AUDIT §0）。
- 落盘 Write 10 次：题 1 起首次建文件（前置 Read 已含在研究 6 次中、彼时文件不存在），题 2-10 各 1 次整体重写追加——每次 Write 前 harness 已确认上一版文件状态为最新（file state current），等效于「先读现有内容再整体重写」。

## 附：工人对 skill 本身的反馈（说不通/找不到的地方）

1. **INDEX.tsv 的 exp-* 行其实已收录**（题干提示「可能没有 exp-* 行」与实况不符——L27-30 有 4 张 exp 卡；但 exp-mx-perf、exp-speech-asr、exp-realtime-asr、exp-impersonator 确实缺，与 SKILL.md「单元类型与 id 规则」表宣称的 8 张经验卡不一致，靠「按 id 规则直接读文件」兜底可行）。
2. SKILL.md L25 的机算件 `kb_tool.py` 路径在 `/usr-data/data2/aiplus/tools/` 下，本次未用、未验证存在性。
3. 「先验常错」表里 bitsandbytes 条目（SKILL.md L70）只提 8-bit 优化器与 AdEMAMix32bit，没提「Lion」字样——题 7 问 Lion 时靠 UNDERSTAND.md L39 才拿到 OPTIMIZER_ID 细节；SKILL 与题干口径能对上但要多跳一跳。
4. 题 5 的「校验器轨」一词在 SKILL.md 里没有直接出现，落在 learning-path.md L14（「护栏三代（校验器轨 vs 可编程轨）」）与 04 卡 §5 谱系里；从 skill 的「护栏」直达行出发可到，但术语对齐靠源件读全节。
5. 其余：无。三步定位（INDEX → digest → 源件行区间）全部走得通，行锚回源全部命中。
