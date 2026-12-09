# explain-08 · PALU 与 BalDRO：两个最「重」的社区方法

## 1 角色定位

本篇九个文件（图谱层 9/10 的一部分）是仓里结构最重的两个方法：**PALU**（`src/trainer/unlearn/palu.py`，131 行）做前缀感知的局部化遗忘——只压平敏感 span 的 top-k logits，非敏感位置用 KL 保真；**BalDRO**（`src/trainer/unlearn/BalDRO.py`，228 行）是分布鲁棒遗忘——两个 mixin 派生六个「Dr*/Group*」子类，把 NPO/SimNPO/SatImp 三个基方法各升级两遍。配置侧七份 yaml 全部用 `@_here_` 包裹语法挂到基方法 yaml 上，是全仓 defaults 链最深的一组。它们都有社区复现脚本与回归测试（`tests/test_palu.py`、`tests/test_baldro.py`、`tests/test_baldro_sweeps.py` 未入图）——是「社区方法进主干」的完成态样板。

## 2 内部结构

**`src/trainer/unlearn/palu.py`（131 行）**：`:1` 模块 docstring「Prefix-aware localized unlearning with configurable non-sensitive KL」；`PALU :9` 继承 GradDiff。参数五件（docstring `:12-19`）：top_k（`:13` 压平的参考候选数）、first_n（`:14` 每个敏感 span 的前缀长度，<=0 全选）、target_mode（`:15` 只支持 mean）、non_sensitive_constraint_type（`:16` kl 或 nll）、kl_direction（`:17-19` forward/reverse/mixed 三向，docstring 明确「管非敏感 forget token，不管 retain 集」）。`__init__ :22-48`——`:32-41` 五个参数各有白名单校验（非法值当场 ValueError 而非静默默认）、`:47-48` ref_model 为 None 时补建。`_sensitive_mask :50-62`——`:52` labels >= 0 选敏感位、`:53-55` 排除 EOS、`:56-61` 用 `starts & ~pad(starts)` 找每个独立 span 的起点再 cummax 传播（`:57` 注释「分离的实体各有自己的前缀」）。`compute_loss :64-131` 三段：`:68-72` forget 前向（**-200 标签绝不进 CE**，`:71` 注释）；`:86-92` 敏感位取参考模型 top-k 的当前 logits 向全词表均值平方逼近；`:94-121` 非敏感位（labels == -200）按 kl_direction 保真；`:128-130` `gamma * sensitive + alpha * (non_sensitive + retain)` 合成。

**`src/trainer/unlearn/BalDRO.py`（228 行）**：`:1` docstring 一句话定纲「BalDRO-G and BalDRO-DV plugins for NPO, SimNPO, and SatImp」。两个 mixin：
- `_BalDRODV :14-96`（分布版本 DRO）：`:17-25` 构造四参（beta_dv_forget / beta_dv_retain / forget_dro=True / retain_dro=False）；`:26-33` 两个正数断言（开了 DRO 的 beta 必须 >0）；`:35-36` retain_dro 只支持 NLL retain 的显式限制；`:42-46` `_dv_aggregate` 的核心三行——`beta_dv * (logsumexp(per_sample/beta_dv) - log(N))`，即 Rényi 风格的软最大值（beta→∞ 退化为均值、beta→0 退化为最大值）；`compute_loss :48-96`——`:56-65` 先过滤掉无有效目标 token 的 forget 样本（`:58-61` 空批抛 ValueError）、`:67-71` forget 侧 forget_dro 开则逐样本聚合否则 mean、`:77-85` retain 同款过滤、`:87-93` retain_dro 开则走逐 token 归一再 DV 聚合、`:95` gamma/alpha 合成。
- `_BalDROGroup :139-203`（组鲁棒）：`:142-146` 构造单参 sampling_ratio（`:143-144` 断言 (0,1] 区间）；`_select_groups :148-192`——`:162-168` forget 侧 no_grad 算 hardness（`:164` -nll/valid_tokens，负号=越容易忘越「难」）、`:168` topk 取 k 个最难的（`:166-167` k 至少 1 且不超有效数）；`:184-191` retain 侧随机抽等大批次（`:185` randperm 前 k）；`:194-203` compute_loss 先选组再委托 super()。

六个子类两两成对：DrNPO `:99-107`（`_compute_forget_loss :102-107`，`:106` 的 `-2/beta * logsigmoid(beta*(loss-ref_loss))` 就是逐序列 NPO 公式）、DrSimNPO `:110-118`（`:116` 长度归一化版本）、DrSatImp `:121-136`（`:132-133` 概率权重 `p^beta1 * (1-p)^beta2` 的 SatImp 内联版）；GroupNPO `:206-207`（**纯声明零覆写**——mixin 的 compute_loss + NPO 基类的组合已足够）、GroupSimNPO `:210-224`（自带 compute_loss 因 SimNPO 需要选组后再归一）、GroupSatImp `:227`。MRO 的排列（mixin 在前、基类在后）保证 compute_loss 先命中 mixin 的版本。

**配置侧七份**：`configs/trainer/PALU.yaml:1-2` `defaults: - /trainer/GradDiff@_here_`——`@_here_` 把 GradDiff 的整棵（含其到 finetune 的链）拉进**当前位置**展开，PALU 再覆写 handler 与 method_args（`:6-10` 五参数默认值，kl_direction 默认 reverse）；BalDRO 六份子 yaml 全部同构——`configs/trainer/BalDRO/DrNPO.yaml:2` `/trainer/NPO@_here_`、`DrSimNPO.yaml:2` `/trainer/SimNPO@_here_`、`DrSatImp.yaml:2` `/trainer/SatImp@_here_`（三份 Dr* 的 `:4` handler 各异，`:6-9` 统一是 forget_dro true / beta_dv_forget 1.0 / retain_dro false / beta_dv_retain 1.0 四参数——DrNPO.yaml `:6-9`、DrSimNPO.yaml `:6-9`、DrSatImp.yaml `:6-9` 逐行相同）；三份 Group* 更薄——`GroupNPO.yaml:2` 与 `GroupSimNPO.yaml:2` 也用 `@_here_`（分别挂 NPO/SimNPO），`GroupSatImp.yaml:6` 与 GroupNPO.yaml `:6`、GroupSimNPO.yaml `:6` 都只有 sampling_ratio 0.5 一个参数。注意 BalDRO 的调用键是 `trainer=BalDRO/DrNPO`（子目录路径）。

## 3 外部连接

- PALU 数据侧 `src/data/palu.py:10` 的 `PALUDataset`（模块 docstring `:1`「把答案字符 span 映射成 token 标签」；docstring `:13-14` 写明三值约定：token_id 敏感 / -200 其他答案位 / -100 prompt）是 compute_loss 的前提（explain-03 详述）；标注数据经 `configs/data/datasets/TOFU_QA_forget_palu.yaml:4` 指向 `community/methods/PALU/data`。它要 fast tokenizer 的字符 offset 映射（`:19`），所以 PALU 管线不能用 slow tokenizer。
- BalDRO 六子类依赖三个基方法的损失（`:8-10` import NPO/SatImp/SimNPO），也继承 GradDiff 的 gamma/alpha（`:95`）；`:11` 复用 compute_batch_nll。
- 社区脚本：`community/methods/BalDRO/run.sh:12` 是分发器（`exec bash scripts/${script}` 转发到 muse/tofu 十二份子脚本）；`community/methods/BalDRO/scripts/muse/train_muse_drnpo.sh:81` 文件末尾的 `exit "$exit_code"`（nl 81 / wc 80，末行无换行）容错退出。PALU 侧 `community/methods/PALU/run.sh:10-20` 是单命令样例（`:13-14` 用 `~data.forget.TOFU_QA_forget` 删默认数据集再挂 palu 版）。
- 回归护栏：`tests/test_palu.py` 与 `tests/test_baldro.py`、`tests/test_baldro_sweeps.py`（未入图）——六个子类每个都有测试覆盖。
- 注册：`src/trainer/__init__.py:119-124` 六行连注（DrNPO :119、DrSimNPO :120、DrSatImp :121、GroupNPO :122、GroupSimNPO :123、GroupSatImp :124）；PALU 在 `:117`。

## 4 数据流

PALU：PALUDataset 出三值标签 → collator 常规 pad → `_sensitive_mask`（`:50-62`）按标签选出敏感前缀位 → 参考模型（构造期 deepcopy，`:47-48`）给 top-k 候选 → 当前模型这些位的 logits 被拉向自己的词表均值 → 非敏感答案位做 KL/NLL 保真 → retain 常规项。BalDRO-DV：`compute_loss :48-96` 里逐样本算 forget loss（子类的 `_compute_forget_loss` 三实现）→ `_dv_aggregate :42-46` 软最大聚合（beta_dv 控制对最坏样本的敏感度）→ retain 同款 → `:95` 合成。BalDRO-G：`_select_groups :148-192` 先在 batch 内选难组（hardness topk）+ 随机 retain 组 → 委托基类 compute_loss（GroupNPO 甚至零覆写）。两者的输出仍是标量 loss，走 transformers 正常反传——「鲁棒化」只动了聚合方式与样本选择，没动训练循环。

## 5 设计决策

(a) **mixin 而非参数化基类**：BalDRO 的 3×2 组合若用开关参数会得到一个六态巨类；两个 mixin 各自正交（DV 管聚合、Group 管选样），子类声明即文档；GroupNPO 的零覆写（`:206-207`）是这套设计的最优证明。(b) **@_here_ 包裹**：BalDRO/PALU 想把基方法 yaml「内联」到自己位置而不是并列一组——这让 `trainer=BalDRO/DrNPO` 的合成树与 `trainer=NPO` 几乎同构，只多四个 method_args。(c) **PALU 的 -200 语义隔离**（`:71`）：三值标签绝不混入 CE，防止「保真项吃掉遗忘项」。(d) **参数白名单前置**（`palu.py:32-41`、`BalDRO.py:26-33/:143-144`）：两个方法的所有非法参数都在构造期报错——比 GradDiff 家族的「静默默认」防御强一档，社区方法的代码卫生样板。(e) **DV 公式的 beta 语义**（`:42-46`）：logsumexp 减 log(N) 保证 beta→∞ 时恰好是均值（与普通训练无缝衔接）、小 beta 逼近 max——一个公式覆盖 mean 到 worst-case 的连续谱。(f) **社区脚本的模型/tokenizer 混搭**（NOTES B 线索核实成立）：`community/methods/BalDRO/scripts/muse/train_muse_drnpo.sh:14` MODEL 是 base 的 `Llama-2-7b-hf`，而 `:35` TOKENIZER_PRETRAINED 显式用 chat 的 `meta-llama/Llama-2-7b-chat-hf`——MUSE 目标模型是 base 续写模型但词表对齐 chat 版，脚本忠实记录了这一实验口径。(g) **tofu 脚本的 split 不对称**（同条线索另一半，也成立）：`community/methods/BalDRO/scripts/tofu/train_tofu_drnpo.sh:12-14` 只跑 forget01/holdout01/retain99 单 split（groupnpo 同），而 drsatimp/drsimnpo/groupsatimp/groupsimnpo 四份都跑 05/01/10 三个 split——复现时别假设六脚本同网格。(h) **六 yaml 逐行同构但拒绝再抽象**：DrNPO.yaml `:6-9`、DrSimNPO.yaml `:6-9`、DrSatImp.yaml `:6-9` 三段逐字符相同，GroupNPO.yaml `:6`、GroupSimNPO.yaml `:6`、GroupSatImp.yaml `:6` 同理——DRO 参数与基方法正交，复制六小份优于抽公共 defaults 组：`@_here_` 已是二层包裹，再抽一层会让「实际生效参数集」无法从单文件读出。(i) **PALU 标注链的显式契约**（`src/data/palu.py:13-14`）：三值标签语义写在数据类 docstring 而非 trainer——因为标签是跨模块协议（data 产、trainer 消费），放在生产侧让两边都第一时间看到。

## 6 新人提示

- 跑 BalDRO 记得路径写法：`trainer=BalDRO/DrNPO`（yaml 在子目录）；直接写 `trainer=DrNPO` 查表会失败。
- PALU 依赖特殊标注数据（带 -200 标签），普通 TOFU 数据喂进去会当全敏感处理——first_n/top_k 的语义只在标注数据上有意义。
- kl_direction 默认 reverse（`configs/trainer/PALU.yaml:10`，即 `configs/trainer/PALU.yaml:9` 五参数表里的最后一项）即 KL(current || reference)；论文网格见 `community/methods/PALU/README.md:11-16` 的参数表。
- 调 BalDRO 的 Dr* 先扫 beta_dv_forget（`train_muse_drnpo.sh:25` 的网格 0.5-10.0 五档是现成参考）；retain_dro 开启前注意 `BalDRO.py:35-36` 的 NLL 限制。
- 两方法的社区脚本质量参差：BalDRO 的 muse/tofu 十二份脚本结构工整（`exit "$exit_code"` 容错），对比 SatImp/WGA 的 run.sh 有 bash 数组写法坑（见 explain-12）。
- 改 PALU 想换保真目标：non_sensitive_constraint_type kl→nll，nll 用参考 argmax 做标签、更快但更糙。
- 读 BalDRO 代码先看 `_dv_aggregate :42-46` 与 `_select_groups :148-192` 两个函数——全部分布鲁棒的数学就这两处，其余是管道。
- 六子类的 yaml 只差 method_args 几行，复制新组合（如 GroupDPO）时照抄 GroupNPO 模式：mixin 前置的类声明 + `@_here_` 挂基方法（`GroupNPO.yaml:2` 一行即模板）。
- PALU 全链对 tokenizer 有硬要求：`src/data/palu.py:19` 要 fast tokenizer 的 offset mapping，slow tokenizer 直接 AttributeError；换模型时先确认 tokenizer 类。
- 想快速验证 BalDRO 的 DRO 行为：把 beta_dv_forget 调大（DrNPO.yaml `:7`）近似逐样本均值、调小逼近 worst-case——一参数扫出 mean→max 连续谱，比换方法族便宜。
