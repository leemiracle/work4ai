# 05 · trainer.py + models/rl*.py —— 训练器补丁与 RL 替换线

## 角色定位
这条线（图谱 L10 层 31 节点）负责"训练循环层"的改造：trainer.py（438 行）覆盖常规 SFT，rl.py（1526 行）+ rl_replacements.py（1172 行）+ dpo.py 重写 GRPO/PPO/DPO 的热路径。仓库最近一次提交（4cb7229a "Grpo compile settings update"）正是打在这条线上——RL 是当前演进主战场。

## 内部结构
- **trainer.py**：`:133 UnslothTrainingArguments(TrainingArguments)` 注入 unsloth 默认值；`:139 _create_unsloth_optimizer` 自定义优化器路径；`:182 UnslothTrainer(SFTTrainer)` 主体；`:203 _backwards_compatible_trainer` 做版本兼容包装；`:275 _patch_sft_trainer_auto_packing` 与 `:410 _patch_trl_trainer` 运行时改写 TRL 的 sample packing / auto padding-free 行为（`:63 _should_pack`、`:69 _should_auto_padding_free` 按模型 config 判定）。
- **rl.py**：`:81 PatchRL(FastLanguageModel)` 混入 RL 所需的生成期行为——`unsloth_unwrap_model_for_generation` 上下文管理器在 unwrap 时调用 `for_inference` 并用 `generate_with_clone` 包裹 generate（inference_mode 张量必须 clone 才能跨回训练）；`:263 prepare_for_training_mode` 装饰器保存/恢复 training 态并重置梯度检查点缓冲；**类是模板生成的**——`:315 Unsloth{RLConfig_name}({RLConfig_name})` 与 `:362 Unsloth{RLTrainer_name}(_Unsloth{RLTrainer_name})` 是 f-string 模板，运行时为每个 TRL trainer 生成 UnslothGRPOConfig/UnslothGRPOTrainer 这类类；`:412 _patch_trl_rl_trainers`（公开别名 `:1498 patch_trl_rl_trainers`）+ `:1187 patch_functions` + `:1513 patch_trl_openenv` 组成补丁安装链。
- **rl_replacements.py**：按 trainer 方法粒度的替换表——`:246 grpo_trainer__generate_and_score_completions`（最重的热路径）、`:201 grpo_trainer__prepare_inputs`、`:227 grpo_trainer__generate_single_turn`、`:428 grpo_trainer_fix_maybe_apply_chat_template`，以及 SFT/DPO 侧的 `:61 sft_trainer_fix_untrained_tokens`、`:79 dpo_trainer_fix_columns`、`:178 sft_trainer_compute_loss`。

## 外部连接
上承 loader.py 的模型对象（PatchRL 直接以 FastLanguageModel 为基类混入）；横向依赖 trl 包（import 期检查其版本）；utils/packing.py 与 trainer.py 的 packing 补丁配合；unsloth_zoo 提供 vLLMSamplingParams（rl.py:73）等桥接。

## 数据流
用户 `from unsloth import UnslothTrainer`（trainer.py:182，继承 TRL SFTTrainer）→ _patch_trl_trainer（:410）在首次训练时改写 TRL 内部方法 → packing/padding-free 按 _should_pack（:63）分流。RL 路径：patch_trl_rl_trainers（:1498）拦截 TRL 各 trainer 文件的 import（rl.py:412 参数 trainer_file="grpo_trainer"）→ 用 rl_replacements.py 的替换表逐方法替换 → 生成期走 PatchRL 的 unwrap 上下文（:81）：for_inference 切推理态 → 生成（clone 输出）→ prepare_for_training_mode（:263）装饰的训练方法恢复训练态。

## 设计决策
1. **模板生成类（rl.py:315/362）**：一个补丁函数服务全部 TRL trainer 家族（GRPO/PPO/...），新增 trainer 零成本；代价是 IDE/grep 找不到 UnslothGRPOTrainer 定义处，必须读模板字符串。
2. **方法级替换表**（rl_replacements.py）：按 function_name 分发替换，粒度比整体 fork trainer 细，升级 TRL 时只需核对被替换方法签名。
3. **生成期 clone 防护**（rl.py:81 注释自述）：inference_mode 下输出不 clone 会在反向时炸——这是踩坑后钉版的防御。

## 新人提示
追"为什么我的 GRPO 慢/行为怪"先看 rl_replacements.py 的替换表是否覆盖了你所在 TRL 版本的方法名；改 trainer 兼容性跑 tests/utils/test_packing.py。读 rl.py 别搜类名定义，直接读 :315/:362 两段模板。锚点均 @4cb7229a。
