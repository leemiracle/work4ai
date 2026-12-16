# 03 | sft.py 与三份配方：蒸馏线、YAML 结构与 chat_template 的 prefill 陷阱

## 一、角色定位

src/open_r1/sft.py 是冷启动（SFT 蒸馏）入口，与 grpo.py 构成两段式主线：先用大模型长思维链数据蒸馏小模型，再上 GRPO 强化。它最"薄"：无奖励、无生成循环，全文仅 170 行。本篇同时对照三份配方：recipes/OpenR1-Distill-7B/sft/config_distill.yaml（蒸馏主配方）与两份 GRPO demo（Qwen2.5-1.5B-Instruct、DeepSeek-R1-Distill-Qwen-1.5B），看同一套 TrlParser 协议如何承载两条训练线。

## 二、内部结构

sft.py 的 main() 与 grpo.py 同构：装载 dataset / tokenizer / model（src/open_r1/sft.py:90-92）后，独有一步是 chat_template 回落——tokenizer.chat_template 为 None 就 setup_chat_format(model, tokenizer, format="chatml")（sft.py:94-96），保证裸基座也有对话格式。SFTTrainer 装配（sft.py:101-109）比 GRPOTrainer 少 reward_funcs 一参，其余一致。文件头 docstring（sft.py:15-34）就是官方蒸馏命令：8×H100、bf16、liger、lr 4e-5、5 epochs、max_seq_length 32768（sft.py:26-28）。

config_distill.yaml 严格三段式。model 段：open-r1/Qwen2.5-Math-7B-RoPE-300k（recipes/OpenR1-Distill-7B/sft/config_distill.yaml:3）——数学基座 + 300k 长上下文 RoPE，为 32k 思维链准备。data 段：open-r1/Mixture-of-Thoughts、config=all（config_distill.yaml:10-11），eos_token 显式 <|im_end|>（config_distill.yaml:13），以及巨型 chat_template 字段（config_distill.yaml:9）——把 Open-R1 的 system prompt 整个烘进 Jinja 模板。trainer 段：lr 4.0e-05（config_distill.yaml:25）、epochs 5（config_distill.yaml:36）、max_length 32768（config_distill.yaml:34）、packing: false（config_distill.yaml:32）、cosine_with_min_lr + liger（config_distill.yaml:29、config_distill.yaml:47）。

两份 GRPO demo 同构对照：Qwen 版（原生抽基座）用 system_prompt 注入 <think>/<answer> 格式指令（recipes/Qwen2.5-1.5B-Instruct/grpo/config_demo.yaml:10），lr 2.0e-05（config_demo.yaml:22）、max_completion_length 1024（config_demo.yaml:30）；DeepSeek 蒸馏版 lr 降到 1.0e-06（recipes/DeepSeek-R1-Distill-Qwen-1.5B/grpo/config_demo.yaml:24）、completion 放宽到 2048（config_demo.yaml:34）、补 temperature 0.7（config_demo.yaml:56）。共同点：num_generations: 16（Qwen config_demo.yaml:32、DeepSeek config_demo.yaml:36）、use_vllm: true（Qwen config_demo.yaml:14）、reward_funcs 三件套 + reward_weights [1.0, 1.0, 1.0]（Qwen config_demo.yaml:41-48）。

## 三、外部连接

sft.py 上游接 configs.py（sft.py:45）与 utils 三件套，下游是 trl.SFTTrainer + setup_chat_format（sft.py:49）。配方侧连接 TrlParser：--config 一个 flag 吃下整份文件（sft.py:167-168，grpo.py 同款协议），Slurm 与 accelerate 再包集群参数；Mixture-of-Thoughts 与 OpenR1-Math-220k 都来自 open-r1 自家 dataset 仓——代码、数据、配方同一 org 闭环。

## 四、数据流

蒸馏线：Mixture-of-Thoughts 的对话数据（含 R1 风格长推理）→ tokenizer 套配方自带 chat_template（不走 ChatML 回落）→ SFTTrainer 在 max_length 32768 内 teacher forcing，全部 token 计损失——含 <think> 段，蒸馏目标就是把推理学进去。GRPO 线：OpenR1-Math-220k 的 problem 列经 dataset_prompt_column 指定（Qwen config_demo.yaml:9）→ make_conversation 组装 → vLLM 以 num_generations=16 采样 → 三奖励等权求和 → 组内归一化算优势。

关键陷阱在 DeepSeek 蒸馏版的 chat_template：官方模板会丢弃 <think> 块内容、且在 assistant prefill 里预置 <think>——completion 就不含 <think> 起始标签，format 奖励永远匹配不上。open-r1 整段覆写模板，配方第 8 行注释写明两目的：(a) <think> 推理块留在 completion 内；(b) <think> 不进 prefill——这样 format reward 才起效（config_demo.yaml:8）；README 的 WARNING 块有官方解释（README.md:228）。

## 五、设计决策

其一，packing: false 是质量取舍：packing 提吞吐但把不同样本思维链拼进同一序列，跨样本注意力污染推理学习；显存余量够，选择不打包。其二，cosine_with_min_lr + min_lr_rate 0.1（config_distill.yaml:29-31）而非纯 cosine：蒸馏 5 epochs 是长 schedule，尾部保留 10% 学习率防后期停滞。其三，Open-R1 system prompt（烘在 config_distill.yaml:9 模板里）强制 "Thought and Solution" 两节结构——format / tag_count 奖励的 prompt 侧配合：SFT 用模板教格式、RL 用奖励强化，两段主线靠同一套标签语法衔接。其四，两份 demo 的 reward_weights 全 1.0，等权和是默认姿势，调权留给用户消融。其五，lr 差 20 倍（2e-05 vs 1e-06）反映起点差异：Qwen 原生 instruct 还要学格式步子大，DeepSeek 蒸馏版已会推理只需轻推。

## 六、新人提示

跑蒸馏先算显存账：7B×32768×bf16，per_device_train_batch_size 2 配 gradient_accumulation_steps 8（config_distill.yaml:19、config_distill.yaml:40）是 80GB H100 安全配置，换卡先降 batch。用自己的基座务必检查 tokenizer.chat_template——为 None 会静默回落 ChatML（sft.py:95），不匹配要到训练曲线异常才发现。做 DeepSeek 蒸馏模型的 GRPO 直接抄 demo 的 chat_template 覆写整段，别自己改官方模板——README.md:228 的 WARNING 就是前人踩坑的墓志铭。改 num_generations 须保证整除有效 batch size（trl 组采样约束）。想对齐复现分数，先固定 seed 42 与 temperature，再动 reward_weights。
