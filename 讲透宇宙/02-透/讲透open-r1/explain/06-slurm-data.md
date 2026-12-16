# 06 · 集群作业与数据工程线：从去污染到分块发射的 R1 产线

（锚约定：行号均经源码逐条核实。）

## 一、角色定位

这一线是 R1 复现的外围产线：slurm/train.slurm 把 GRPO/SFT 作业编排上多节点集群；scripts/decontaminate.py 做评测集去污染；scripts/pass_rate_filtering/compute_pass_rate.py 用通过率带过滤数据难度；scripts/generate_reasoning.py 高并发拉推理端点产蒸馏数据；slurm/serve_r1.slurm 常驻双节点 sglang 服务。图谱上 slurm 作业在 layer-8/9/10、数据工程在 layer-7，正是"数据先于训练"的依赖序：每份训练数据都先经这条线。

## 二、内部结构

train.slurm 是编排核心。SBATCH 头（slurm/train.slurm:2-10）：--exclusive --gres=gpu:8 --requeue 三天。--model/--task/--config/--accelerator 四参拼出 `CONFIG_FILE=recipes/$MODEL/$TASK/config_$CONFIG_SUFFIX.yaml`（:95）；梯度累积 `grep ... | awk` 硬抠（:96），可被 --args 覆盖（:101-107）。vLLM 探测同样是 grep 正则 `^\s*use_vllm:\s*true`（:124），命中则拓扑重组：末节点专职 `trl vllm-serve`（:133，--tp/--dp 由参数传入），训练节点砍到 N-1（:129）、WORLD_SIZE 减 8（:131）。启动器 accelerate（:150-161）走 c10d rendezvous（--rdzv_backend=c10d、machine_rank=$SLURM_PROCID、max_restarts 1）。srun 容错 `--wait=60 --kill-on-bad-exit=1`（:167-173，:162-164 有语义注释）；:139 `NCCL_ASYNC_ERROR_HANDLING=1` 对付挂起的 NCCL 广播。

serve_r1.slurm：双节点（slurm/serve_r1.slurm:5-6）各 8 卡跑 `sglang.launch_server --tp 16 --nnodes 2 --dist-init-addr`（:47-58）；`--max-running-requests 56`（:57，:46 注释自述防 16k 长请求被逐的粗估）；300 秒健康轮询（:103-108），-r 可注册上游 router（:82-86）。

decontaminate.py：词级 8-gram 检污染（scripts/decontaminate.py:45-48 生成、:51-61 倒排）。五个评测集硬编码（:100-111）：aime_2024/aime_2025/math_500/gpqa/lcb，各建倒排打 contaminated_* 列（:116-124），cleanup 逐列删除（:127-138）。方法出自 s1 论文 2501.19393 的 decontaminate_util.py（:18-19）。

compute_pass_rate.py：`PassRateScriptArguments(GRPOScriptArguments)`（scripts/pass_rate_filtering/compute_pass_rate.py:38）加 pass_rate_min=0.1/max=0.9（:41-42）。流程：vLLM 离线 LLM（:101-105）+ n=num_generations 采样（:107-113）→ batch_score 按 64 批生成并打分（:115-158）→ 双 push：revision=gen 全量（:185）与 pass_rate 过滤版（:198），条件 `0.1<nanmean<0.9` 开区间（:187-192）。发射器 launch_filtering.sh 按 200 步长分块 sbatch（scripts/pass_rate_filtering/launch_filtering.sh:5-13），尾块 17200-17398（:15）——非整 17400，反推数据集 17399 行。

generate_reasoning.py：aiohttp 并发打 OpenAI 兼容端点（scripts/generate_reasoning.py:26-27），`retry_budget = 10` 失败睡 10 秒（:22/:41）；断点续跑靠 md5：扫输出文件收集已处理 uuid（:91-101）逐例跳过（:148-149）；并发闸默认 1000（:120/:151-152）；:173 `uvloop.install()` 换事件循环。

## 三、外部连接

train.slurm 消费 recipes/ 两级配置（config_*.yaml 与 accelerate_configs，slurm/train.slurm:151），启动 src/open_r1/$TASK.py（:147）。compute_pass_rate 复用 GRPOScriptArguments 与 get_reward_funcs（compute_pass_rate.py:28-29），奖励函数训练判分+数据过滤两用。generate_reasoning 的 --api-addr 默认 localhost:39876，与 serve_r1 的 39877 端口（:18）相邻，同集群配套。launch_filtering.sh → slurm/compute_pass_rate.slurm → recipes/dataset_filtering/filter_dapo.yaml（launch_filtering.sh:12）。*_decontaminated 数据集（decontaminate.py:143）是 benchmark_e2b.py 与 recipe 的输入。

## 四、数据流

产线主干：原始题库 → decontaminate（五评测集 8-gram 倒排，撞上即删）→ compute_pass_rate（教师 n 采样打分，0.1<通过率<0.9 存活：满分题无学习信号、零分题太难或坏）→ GRPO 训练消费；launch_filtering.sh 把过滤段按 200 行分块撒成 87 个作业并行。蒸馏支线：serve_r1.slurm 起双节点 R1 服务 → generate_reasoning.py 千并发拉 n=4 采样 → jsonl 追加写盘 → SFT。训练作业内：读 YAML → 拓扑决策 → c10d 组网 → trl 循环，vLLM 滚动生成与训练交替。

## 五、设计决策

grep YAML 而非引解析器是集群脚本的零依赖哲学，代价是格式脆弱：use_vllm 缩进一变 :124 正则静默失配，vLLM 悄悄不启用。vLLM 独占末节点是"砍一节点买隔离"：生成与训练抢 SM 互相抖。容错三件套针对 NCCL 最阴的失败模式：挂起的集合通信不抛错，无 :139 开关则一个 rank 卡死干烧三天时限。

怪味（必写）：compute_pass_rate.py:19 `from git import Optional`——从 GitPython 包侧通道导入 typing.Optional！setup.py 未声明 git 依赖，环境恰装 GitPython 才能跑；正确写法 `from typing import Optional`。pass_rate 开区间是 DAPO 式难度过滤：通过率即难度代理，训练价值集中在中间带。generate_reasoning 用 md5 而非裸 uuid 做断点键（:98/:148）防分隔符破坏比对。

## 六、新人提示

sbatch train.slurm 前核对四参齐全（slurm/train.slurm:88-92 缺一即退）；改 recipes YAML 须保住 use_vllm/gradient_accumulation_steps 两个 grep 锚的书写格式。跑 compute_pass_rate 前先确认环境有 GitPython，或干脆把 :19 改成 typing 导入。数据集规模变了须手工同步 launch_filtering.sh 的循环上界与尾块 17398（:15）。serve_r1 健康等待 1 小时超时（:61-75），加载半小时属正常。generate_reasoning 中断直接重跑（md5 断点跳过已完成）；jsonl 追加写，勿并行两实例。
