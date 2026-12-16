# 04 · huggingface-llm-trainer：LLM 训练主技能

## 角色定位
`skills/huggingface-llm-trainer/SKILL.md` 738 行是全仓第一大技能文档，L7 标题 "TRL Training on Hugging Face Jobs" 直说立场：TRL 训练跑在 HF 托管 GPU 上（L11 "No local GPU setup required"），产物自动回 Hub。它 L06 层的搭档 trl-training（318 行）走 CLI 路线，本技能走脚本路线，二者共享 TRL 方法词汇。frontmatter description（L3）覆盖 SFT/DPO/GRPO、GGUF 转换、数据集校验、硬件选型、成本估算、Trackio 监控全链。

## 内部结构
三层渐进：SKILL.md 讲方法选择（L13 起 TRL 多方法、L19 指路 references、L41 "When to Use Unsloth" 给出加速替代的条件）；10 篇 references 各管一段深水区——training_methods（SFT/DPO/GRPO 关系）、training_patterns（HF Jobs 上多 GPU/断点续训/批量作业模式）、hardware_guide（flavor 选型性价比表）、troubleshooting（13 节现象→根因→解法，训练卡在 Starting/OOM/挂起不超时都在内）、reliability_principles（从真实故障提炼的八原则）、hub_saving、gguf_conversion、local_training_macos、trackio_guide、unsloth；8 个 scripts 是可跑模板：train_sft/dpo/grpo_example.py 三入门、unsloth_sft_example.py（512 行全流程）、dataset_inspector.py（416 行判数据与各训练法兼容性）、estimate_cost.py（149 行估时长成本）、hf_benchmarks.py（659 行查基准/解析 model card 分数）、convert_to_gguf.py（424 行）。

## 外部连接
向上：hf-cli 技能提供 `hf jobs` 提交入口（apps/quests/04 的 Week 3 任务书就是"经 hf_jobs() 提交 HF Jobs 云 GPU 训练"）；向下：huggingface-trackio 技能承接指标可视化（trackio_guide 是桥文档）；横向：hf_benchmarks.py 与 huggingface-best/papers 技能同源（都在消费 leaderboard 与 model card 数据）。

## 数据流
标准训练流：dataset_inspector 体检数据集→定方法（training_methods）→选硬件（hardware_guide+estimate_cost）→拷对应 train_*_example.py 模板改参数→HF Jobs 提交→trackio 实时看指标→**push 回 Hub**（hub_saving.md:1-3 用加粗警告开头："Training environments are ephemeral. ALL results are lost when the job completes unless pushed"——作业环境一次性，训练结束即失忆）→可选 convert_to_gguf 转 llama.cpp/Ollama 格式。

## 设计决策
①模板优于生成：给"最小可跑的起点脚本"而不是教 agent 从零合成——同思想在 train-sentence-transformers 的 SKILL.md:12 说得更狠；②可靠性成文：把生产故障教训固化为 reliability_principles（先验证再使用、防御式检查点、幂等恢复），让 agent 少踩人类踩过的坑；③保存纪律前置：hub_saving 独立成篇且 CRITICAL 开头，因为 HF Jobs 的易失环境是新手最大盲区；④Mac 本地路线保留：local_training_macos 给冒烟测试选项，小迭代不必上云。

## 关键锚速查
- `SKILL.md:3` frontmatter description（激活条件全集：cloud GPU training/GGUF/HF Jobs 关键词）；`:7` 主标题；`:11` "No local GPU setup required"；`:41` Unsloth 启用条件节
- `SKILL.md` 738 行 = 全仓第一大；vision-trainer 593 行、trl-training 318 行可作规模对照
- `references/hub_saving.md:1-3` CRITICAL 警告原文："Training environments are ephemeral. ALL results are lost when the job completes unless pushed to the Hub"
- `references/local_training_macos.md` Mac 冒烟 vs HF Jobs 云端取舍表；`references/trackio_guide.md` 无 Space 时指标随 ephemeral 环境丢弃的兜底说明
- `scripts/dataset_inspector.py`（416 行）/`estimate_cost.py`（149 行）/`hf_benchmarks.py`（659 行）/`convert_to_gguf.py`（424 行）——四个工具型脚本全仓最大一组

## 新人提示
读序建议：SKILL.md 方法节→training_methods→拷 train_sft_example.py 跑通最小闭环，再按需下潜。改模板时保留其结构性代码（PEP 723 内联依赖、uv run 入口），那是与 HF Jobs 环境的契约。云端作业挂起先查 troubleshooting.md 的"卡在 Starting"节，多数是配额/镜像问题而非代码问题。训练前必跑 dataset_inspector——它直接判定数据与 SFT/DPO/GRPO 的兼容性并生成适配建议，比试错快一个数量级。
