# explain-01 · 项目门面与双入口：根目录六件套 + src/train.py + src/eval.py

## 1 角色定位

这一组文件是仓库的「门面层」（图谱层 1 项目总览与构建打包 + 层 2 的一部分）。`README.md` 是项目自述与方法总表；`setup.py`、`requirements.txt`、`Dockerfile`、`Makefile` 四件负责把环境钉住；`setup_data.py` 负责拉评测参考物；`src/train.py`（69 行）与 `src/eval.py`（33 行）是仅有的两个可执行入口——全仓所有训练与评测命令，无论出现在 `scripts/` 还是 `community/`，最终都收敛到这两条 `python src/train.py --config-name=...` / `python src/eval.py ...` 上。它们不含任何算法逻辑，只做「配置 → 组件组装 → 调用」，因此也是改动风险最低、阅读收益最高的入门文件。

## 2 内部结构

**`README.md`（270 行）** 分七段：`:20` Overview、`:80` Available Components、`:114` Quickstart、`:145` Running Experiments、`:195` How to Contribute、`:223` Citing、`:256` Acknowledgements。组件表在 `:86-90`：`:86` 四个基准（TOFU / MUSE / WMDP / DUET）、`:87` 十八个方法名（注意表中 CE-U 对应代码类 `CEU`、K-FORGE 对应 `KFORGE`——CLI 的 trainer= 参数只认代码类名）、`:88` 指标、`:89` 数据集、`:90` 模型家族。`:258` 自述 inspired from LLaMA-Factory。Running Experiments 段最有营养的是三条命令的逐参数解释：`:158-160` 说明 experiment / forget_split / retain_split / trainer 四个键的含义（trainer 键同时指向 `configs/trainer/GradAscent.yaml` 与 `src/trainer/unlearn/grad_ascent.py` 的对应关系）；`:175-178` 说明评测侧的 model / model.model_args.pretrained_model_name_or_path / retain_logs_path 三个键（retain_logs_path 明说是 forget_quality 类参考指标的必需品）；`:184` 指出基线脚本的结果对照表在 docs/repro.md（未入图）、`:191` 鼓励把调优结果写进 `community/leaderboard.md`。

**`setup.py`（29 行）** 极薄：`:8` 包名 open-unlearning、`:9` version 0.1.0、`:12` 描述、`:16` MIT、`:28` python_requires >= 3.11；`:4-5` 用列表推导直接读 requirements.txt 每行非注释项当 install_requires（`:18` 生效），extras 两套——`lm-eval`（`:20-22`）与 `dev`（`:23-26`，pre-commit 4.0.1 / ruff 0.6.9）。

**`requirements.txt`（20 行）** 全量钉死：`:1` huggingface-hub==1.7.2、`:2` transformers==5.5.4、`:3` hf-xet==1.4.2、`:5` hydra-core==1.3、`:6` hydra_colorlog==1.2.0（`configs/hydra/default.yaml:4-6` 的彩色日志 handler 依赖它）、`:7` torch==2.9.1、`:8` datasets==3.0.1、`:9` accelerate==1.13.0、`:10` bitsandbytes==0.49.2（paged optimizer 的来源）、`:11` rouge-score==0.1.2（ROUGE 指标）、`:15` deepspeed==0.15.4（`src/trainer/unlearn/base.py:29` 的 deepspeed 兜底）、`:16` wandb==0.21.4（BalDRO 脚本里 REPORTTO="wandb"）、`:17-18` peft==0.18.1（注释写明供 RepSelect 的可选 LoRA elicitation）、`:19-20` flash-linear-attention==0.4.2（注释：Qwen3.5 提速）。

**`Dockerfile`（`nl -ba` 28 行，`wc -l` 27——末行无换行）**：`:1` nvidia/cuda:12.8.0-devel-ubuntu22.04 基底；`:3-6` 一段高价值注释——Ubuntu 22.04 自带 python3.11.0rc1 有 inspect bug 会弄坏 triton JIT 源码解析、Debian 补丁版 pip 会弄坏 pyproject 构建，所以走 deadsnakes PPA；`:7-15` apt 装 python3.11 + get-pip.py 引导；`:18` COPY requirements.txt 到 /tmp、`:19` pip install -r；`:22` 单独装 lm-eval==0.4.11（不在 requirements 里，因为它属 extras）；`:24-26` 从 mjun0812/flash-attention-prebuild-wheels 装 flash_attn 2.8.3 cu128torch2.9 的 cp311 wheel（注释明说 avoid slow compilation）；`:28` WORKDIR /workspace。

**`Makefile`（14 行）**：`:3` 的 check_dirs 定义里 setup.py 被注释（`#setup.py`），但 `:6-7` 的实际命令又显式传 `check_dirs ... setup.py setup_data.py`——两处不一致，以能跑的为准；`:13-14` 的 `test:` 目标是 `pytest tests/`。

**`setup_data.py`（64 行）**：`:35-53` argparse 定义三个 store_true 开关——`:37-41` `--eval_logs`（下载 TOFU/MUSE 的 retain 与 full 模型评测日志到 saves/eval）、`:42-46` `--idk`（下载 IDK 数据到 data/idk.jsonl）、`:47-51` `--wmdp`（解压 WMDP 语料到 data/wmdp）；`:55-60` main 的三个 if 分支全靠开关触发——**不带参数运行是空跑**，而 `README.md:62` 恰恰让人「run `python setup_data.py`」，这是最容易踩的文档坑；`:63-64` 标准 main 入口。README `:126` 里写的 `--eval` 只是 argparse 对 `--eval_logs` 的前缀缩写（`setup_data.py:38` 是真名）。

**`src/train.py`（69 行）**：`:10` `@hydra.main(version_base=None, config_path="../configs", config_name="train.yaml")`——config_path 相对 src/ 向上一级，CLI 用 `--config-name=unlearn.yaml` 切换骨架；`:16` seed_everything；`:17` 从 cfg 读 mode（决定输出目录 saves/<mode>/<task_name>）；`:21` get_model；`:25-27` get_data（train_dataset 与 eval_datasets 两个返回）；`:31` get_collators；`:39-46` get_evaluators（遍历 cfg.eval 组装 evaluator 列表）；`:48-57` load_trainer；`:59-62` do_train 分支（cfg.mode 为 train/unlearn 时 trainer.train()）；`:64-65` do_eval 分支（trainer.evaluate()）。

**`src/eval.py`（33 行）**：`:9` config_name 固定 `"eval.yaml"`（不支持 --config-name 切换）；`:15` 读 `cfg.seed` 后 seed_everything；`:23-29` 对 evaluators 循环调 `evaluate()`——没有 trainer、没有训练循环，是 train.py 的「半身像」。两个入口的组装重叠区（model/data/collator/evaluator 四个 get_*）共用同一批注册表，差异只在 eval.py 砍掉了 trainer 段、train.py 的 do_eval 分支（`:64-65`）走 trainer.evaluate 而非独立循环——同一份评测代码有「训练中」与「独立」两种驱动方式，行为一致、落盘路径不同。

## 3 外部连接

- 入口向下游的连接全部经五张注册表：`load_trainer`（`src/trainer/__init__.py:61`）、`get_model`（`src/model/__init__.py:42`）、`get_data`（`src/data/__init__.py:55`）、`get_collators`（`src/data/__init__.py:86`）、`get_evaluators`（`src/evals/__init__.py:26`）。
- `setup.py:4-5` ↔ `requirements.txt`：前者读后者；`Dockerfile:18` COPY 的也是它——三文件一条链。
- `Makefile:13-14` 连到未入图的 `tests/` 七个回归测试（prediction_step_regression / test_baldro / test_baldro_sweeps / test_kforge / test_palu / test_repselect / test_t3）。
- `setup_data.py:55-60` 下载的 eval 参考日志正是 `configs/eval/tofu_metrics/forget_quality.yaml` 里 reference_logs 要读的文件（retain_logs_path 键的值）；`--idk` 与 `--wmdp` 的产物分别喂 `configs/experiment/unlearn/tofu/idk.yaml` 与 `configs/experiment/unlearn/wmdp/default.yaml`。
- `README.md:154-155`（训练命令样例）与 `:167-172`（评测命令样例）分别映射 train.py 与 eval.py 的完整参数面；`:187-188` 批跑指向 `scripts/tofu_unlearn.sh` 与 `scripts/muse_unlearn.sh`。
- `Dockerfile:22` 与 `setup.py:20-22` 都钉 lm-eval==0.4.11——版本一致性由两处共同保证。

## 4 数据流

训练一次的流动：CLI overrides → Hydra 合成 cfg → `src/train.py:21` get_model（模型 yaml + model_handler 默认 `AutoModelForCausalLM`，见 `src/model/__init__.py:49`）→ `:25-27` get_data（数据集 yaml 的 handler 查 DATASET_REGISTRY；unlearn 模式下 `src/data/__init__.py:63-68` 把 forget/retain 拼成 ForgetRetainDataset）→ `:31` collator → `:48-57` load_trainer（`src/trainer/__init__.py:72` 取 method_args、`:78` 查表、`:91` 注入）→ `:59-62` trainer.train() → `:64-65` 遍历 evaluators 落盘。评测流砍掉 trainer 段：`src/eval.py:23-29` 直接循环 evaluate，结果按 `src/evals/base.py:109-110` 双落盘（json + csv）。输出目录树：`configs/paths/default.yaml:15` 的 `${paths.root_dir}/saves/${mode}/${task_name}` 模式，mode 由 `src/train.py:17` 读入——训练与评测产物自动分仓。

## 5 设计决策

(a) **双入口而非单入口**：训练与评测分开，因为评测常要对着已保存的 checkpoint 反复跑（`README.md:170` 的评测命令把 pretrained_model_name_or_path 指到 HF ID 或本地路径皆可），eval.yaml 的 defaults 也就不需要 trainer/data 组。(b) **setup.py 读 requirements.txt** 而非双份维护（`setup.py:4-5`），代价是 extras 与主依赖分离、lm-eval 在两处出现（`setup.py:20-22` 与 `Dockerfile:22`）。(c) **Dockerfile 用预编译 flash-attn wheel**（`:24-26`）——源码编译是研究机最大不确定源；`:3-6` 的注释把「为什么不用系统 Python」的教训写死，属于防复发投资。(d) **setup_data.py 用 store_true 开关而非位置参数**，三个数据源独立可重入、幂等；但无参空跑 + `README.md:62` 的误导表述是文档债。(e) **Makefile 最小化**：只有静态检查与 pytest 两个目标，构建交给 pip/容器。(f) **eval.py 不支持 --config-name**（`src/eval.py:9` 写死）：评测骨架唯一，多基准差异全部下沉到 experiment 层，避免「评测骨架×基准」的笛卡尔组合。(g) **门面层与算法层严格分层**：六个门面文件加两个入口共约 530 行，没有一行损失公式或指标定义——「在哪跑、跑什么」全在这层说清，「怎么算」全部下沉到 src/ 的注册表后面；这让复现者可以在不动门面的前提下换掉任何组件。(h) **环境钉死四重奏**：requirements.txt 锁 Python 包、Dockerfile 锁 OS/Python/wheel、setup.py 锁包元数据、Makefile 锁检查入口——四者共享同一事实源（requirements.txt），其余三个都引用它，版本漂移被压到最小。

## 6 新人提示

- 跑任何命令前先 `python setup_data.py --eval_logs --idk --wmdp`（真名见 `setup_data.py:38/:43/:48`），否则 forget_quality 这类依赖参考日志的指标会因 reference_logs 缺文件失败。
- `README.md:87` 的方法名与代码类名有一处映射要记：CE-U→`CEU`、K-FORGE→`KFORGE`；trainer= 参数只认代码类名。
- 看懂 `src/train.py` 的组装顺序就掌握了全仓一半：后面所有 explain 篇都是这五个 get_* 的展开。
- 行数口径：本仓多个文件末尾无换行（`Dockerfile` nl 28 / wc 27；`configs/generation/default.yaml` nl 5 / wc 4），对行号统一用 `nl -ba`。
- `Makefile:3` 与 `:6-7` 的 setup.py 矛盾说明 check_dirs 只影响检查范围不影响安装；别在这里浪费时间排障。
- 入口文件刻意不含 if __name__ == "__main__" 之外的逻辑——改方法行为不要动这两个文件，去 trainer 或 yaml。
- 想复现容器环境但不用整镜像：抄 `Dockerfile:8-15` 的 deadsnakes 段与 `:24-26` 的 wheel URL 即可。
- `requirements.txt:17/:19` 两行注释是「可选依赖为什么在主列表里」的唯一解释——peft 与 flash-linear-attention 虽可选但钉了版本，防止将来启用时版本漂移。
- 训练与评测命令的参数面分别在 `README.md:158-160`（trainer/forget_split/retain_split/experiment 四键）与 `:175-178`（model/retain_logs_path 等）——第一次跑之前把这两段注释读完，能省掉一半的配置期报错。
- 输出目录找不到时先查 `src/train.py:17` 的 mode 与 cfg 的 task_name——目录树是 saves/<mode>/<task_name>，mode 拼 unlearn 还是 finetune 由 experiment 决定，不是手填的。
