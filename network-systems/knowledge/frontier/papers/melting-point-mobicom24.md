# Melting Point：语言模型端侧评测基准（MobiCom'24）

## 元信息

- **论文**：MELTing point: Mobile Evaluation of Language Transformers（即基准套件 MELT）
- **作者**：Stefanos Laskaridis、Kleomenis Katevas、Lorenzo Minto（Brave Software）、Hamed Haddadi（Brave Software & Imperial College London）
  ——一作即 SPINN（MobiCom'20 端云协同推理）作者，端侧 ML 系统老班底
- **venue**：ACM MobiCom 2024（本库语料 mobicom/2024；arXiv:2403.12844v4）；代码开源：github.com/brave-experiments/MELT-public
- **本地 PDF**：`data/venues/pdf/mobicom/2024/0108-melting-point-mobile-evaluation-of-language-transformers.pdf`（18 页）
- **读法**：本地 PDF pypdf 全文通读（含附录 Table 5/6 精确数值）

## 一句话与向外行解释

- **一句话**：第一个系统性的端侧 LLM 评测基准——自建"手机农场"（拆电池接 Monsoon 功率计 + 热像仪 + 自动化注入 prompt），
  跨 Android/iOS/Jetson 六台设备、7 个开源模型（1.1B–13B）、3 套框架，量出吞吐/能耗/发热/精度四张底牌；
  结论：推理是 memory-bound 的，量化让"跑得动"成为可能但有精度税，连续推理受 DVFS 与热约束"仍不可持续"。
- **外行版**：把各种开源大模型装进普通手机，用拆掉电池、直接接功率计的手机阵列 24 小时自动"体检"——
  哪个手机跑得动哪个模型、打字回复多快、一块电池够聊几天、机身烫到多少度。
  第一份系统报告：旗舰机能跑 7B 但烫到 48°C、电池只够五百多个回合；小模型快但 3-bit 量化后开始胡说八道。

## 基准设计（测什么、怎么测）

**五个研究问题**：
- RQ1 端侧私密高效部署可行吗；RQ2 异构消费级设备的性能/能耗现状；RQ3 当前瓶颈在哪；
- RQ4 量化对性能与精度的影响；RQ5 能否卸载到 ambient 边缘设备。

**基础设施（MELT device farm，Fig.1）**：
- RPi 4 协调器（客户端-服务器架构）：调度实验、推送模型、收集结果；
- **PhoneLab**：4 台手机（Galaxy S23/8GB、Pixel 6a/8GB、iPhone 14 Pro/6GB、iPhone SE/4GB，高中档各二）；
  电池**物理旁路**后接 Monsoon AAA10F 功率计（最高 5kHz）；YKUSH 可切换 USB hub 切断充电线供电噪声；
  Flir One Edge 热像仪测表面温度；Android 走 ADB（WiFi 6），iOS 无官方工具链——自建 Python 服务模拟蓝牙 HID 键鼠远程操控；
- **JetsonLab**：Orin AGX（64GB）与 Orin Nano（8GB），SysFS 探针 ~100Hz，可分组件（CPU/GPU/DRAM）计量，支持 TDP 档位切换；
- 控制变量：关自动更新/自适应亮度/自适应充电、暗色模式、亮度锁 25%；实验重复 3 次报均值±方差。

**覆盖矩阵**：
- **模型 ×7**：TinyLlama-1.1B、Zephyr-3B、Gemma-2B/7B、Mistral-7B、Llama-2-7B/13B（instruction-tuned 跑性能，pretrained 变体测精度）；
- **框架 ×3**：MLC-LLM（TVM 编译，iOS Metal/Android GPU/CUDA）、llama.cpp（k-quants，Android CPU/CUDA）、LLMFarm（iOS 壳）；版本钉到 commit；
- **量化**：MLC q3f16_1/q4f16_1（group quantization）、llama.cpp q3_k/q4_k/q4_0、AWQ/GPTQ（精度评测用）；
- **指标**：prefill/generation 吞吐（tok/s）、每 token 放电（mAh/token）与能耗（mWh/token）、模型加载时间、
  功率时间线（W）、表面温度、per-op kernel 耗时（自编译 TVM 开 vm_profiler）、内存分配轨迹（xctrace）、精度（5 数据集）；
- **配置网格**：context {512,1024,2048} ⊙ max-gen {64,128,256} × batch {128,512,1024}，逐设备取最优；
- **两级负载**：macro（oasst1 英文多轮会话 50 组，6–10 轮/组，80 分位 prompt <36 词，变长输出）贴近真实 chat；
  micro（固定 256 prefill/256 生成、去 EOS）做算子级受控测量；
- **精度链路**：LM-Evaluation-Harness + 自建推理服务器桥接各后端（手工实现 token log-prob 提取）；
  HellaSwag/Winogrande/ARC-E/C 用累计 log 似然选答案，TruthfulQA 用 BLEURT。

## 核心发现（每条带数字证据）

1. **生成是 memory-bound 的，prefill ≫ generation**：KV-cache 使 prefill 吞吐比 generation 高一个量级
   （Fig.3：高档机 prefill 轴到 200 tok/s vs generation 30）；iPhone 14 Pro 上 xctrace 轨迹显示 GPU 内存分配与计算**交替出现**
   ——GPU 停摆等数据（Fig.9b），端侧印证了数据中心的 bandwidth-bound 结论。
2. **框架与平台排序**：MLC-LLM 平均 generation +4%（GPU vs GPU）、+28%（vs llama.cpp CPU）、最高 3.53×
   （TVM 算子融合之功，代价是按平台重编译）；**iPhone（Metal）比 Android（OpenCL）平均快 78.93%**；
   llama.cpp 在 Android 上 GPU 几乎无增益（TinyLlama-4bit@S23：CPU 13.61±0.54 vs GPU 13.22±0.46 tok/s，故论文用 CPU 口径对比）。
   参照系：M2 Mac Studio 跑 Llama-2-7B-4bit 持续 46.8 tok/s——手机与桌面差距悬殊。
3. **4-bit 反而比 3-bit 快 24.77%**（平均吞吐）：反直觉但合理——dequantize 开销与 cache 对齐；
   附录精值：iPhone 14 Pro LLMFarm 上 TinyLlama q4_k 24.65 vs q3_k 22.98 tok/s、Zephyr-3B q4 14.82 vs q3 10.59 tok/s。
4. **功率与热的天花板**：iPhone 14 Pro 推理时**持续 13.8W / 瞬时 >18W**（S23 瞬时 14W、持续 <8.5W）；
   一段完整会话后表面温度 **47.9°C**（超出舒适阈值）；模型加载（Zephyr-3B 2.41±0.09s，7B 级以十秒计，Fig.6）
   期间设备近乎无响应（GPU 同时承担 GUI 渲染）。
5. **连续推理不可持续（QoE 三宗罪：响应性/持续性/温度）**：50 个 prompt 连续跑 Zephyr-3B@iPhone 14 Pro，
   吞吐**从第一个 prompt 起就下滑**，第 20/32 个 prompt 处两次跳降（DVFS 换档，且三次重复间跳变位置漂移、方差大）；
   实验中还遭遇 OOM 杀进程与不明原因设备重启（DoS）。Jetson AGX@50W 则吞吐平稳——主动散热买回稳定性。
6. **能耗账本**：Zephyr-3B-4bit 每 token **0.21（S23）/0.20（14 Pro MLC）/0.16（14 Pro LLMFarm）mWh**；
   按输入 40/输出 135 token 外推，一块电池分别够 **542.78/490.05/590.93 个 prompt**——重度使用撑不过数天；
   模型越大 discharge/token 越高（附录：iPhone 14 Pro 上 Llama2-7B q3 为 0.0528 mAh/token，是 TinyLlama 的 6.7 倍）。
7. **算子级归因**：Llama-7B(3-bit)@S23 MLC 上，**prefill 97% / decode 95.7% 的时间花在 fused dequantize+matmul**
   ——端侧 LLM 的时间几乎全是"搬权重+解量化+矩阵乘"，解释了发现 3（3-bit 更慢）与发现 1（带宽受限）。
8. **量化精度税**：精度差异主要来自**架构与参数规模**（跨数据集持续）；bitwidth 越低错误率越高，
   **≤3B 模型 3-bit 定性上"不可用"**（幻觉/复读 prompt）；无一致最优量化方案，≥7B 时 AWQ/GPTQ 略好但模型更大。
9. **边缘卸载与能量悖论**：Jetson 相对手机吞吐 3.3×（prefill）/1.78×（generation，Zephyr-4bit；正文写"Zephyr-7B"疑为 3B 笔误）；
   **反直觉：TDP 档越高每 token 能耗越低**（附录 Table 6：AGX@50W TinyLlama 13.31 tok/s@0.0015 mWh/token vs AGX@30W 10.77@0.0023）
   ——低功率档压的是**内存频率**，decode 带宽受限被进一步放大；同 15W 下 Orin Nano 反而比 AGX 平均快 +7.89 tok/s。
10. **同厂跨档异质性**：iPhone SE（A15/4GB）跑 TinyLlama-4bit 31.39 tok/s **快过** iPhone 14 Pro（A16/6GB）的 24.65
    ——设备间性能异质性大到排序不可凭直觉（呼应标题"melting point"的隐喻）。

## 批判性评估（Reviewer#2 视角）

1. **三张皮不对齐**：runtime 测 chat 微调模型、accuracy 用 **pretrained 变体 + autoawq 代理**
   （脚注自认 MLC-LLM 量化模型评测有坑）、QoE 只有 50-prompt 单模型个案——部署决策需要的是
   同一 (model, device, quant) 格点上吞吐×能耗×精度×热的联合矩阵，论文给的是三条不交叉的链路，"精度税"与"能耗账"无法直接换算。
2. **代表性薄弱**：50 组会话、英文、短 prompt（80 分位 <36 词）、无长上下文/多模态/agent 式突发负载；
   每档仅一台设备（无个体差与批次方差）；模型池是 2024 初快照（Phi-2/MobileLLM 仅在 Limitations 提及未测）——基准天然"时间胶囊"，数字半衰期以月计。
3. **指标缺口**：全程报吞吐，**没有 TTFT/首字时延与 token 间时延的百分位**——这恰是 chat QoE 的第一指标；
   3 次重复无显著性检验；跨设备比较在各自网格搜索最优配置下进行（"best-config"口径公平性存疑，
   llama.cpp Android 用 CPU vs MLC 用 GPU 是公开的苹果橘子）。
4. **可复现性的双面**：加分项——代码开源、框架版本钉 commit、Model Zoo 托管；
   减分项——Monsoon + 拆机电池旁路 + 热像仪的硬件门槛使第三方极难完整复刻；
   且所有 runtime 数字出自**作者改插桩的二进制**（为 trace 而改库），与用户拿到的 stock 框架性能存在未量化的漂移。

## 与知识库关联

- **[mobilegpt-mobicom24.md](mobilegpt-mobicom24.md) / [autodroid-mobicom24.md](autodroid-mobicom24.md)**（端侧 LLM 应用双作）：
  本基准是它们的"地 Benchmark"——AutoDroid 算过 LLaMA-7B 每 token 6.7 GFLOPs 的查询账并默认走云端 API；
  MELT 实测 7B 在旗舰机上仅 ~6 tok/s（iPhone 14 Pro LLMFarm q3 5.99）且连烧带耗电，等于用硬件数据解释了
  "为什么端侧应用论文都躲开本地 7B"；MobileGPT 的"省 68.8% LLM 开销"是 API 账单视角，MELT 的 mAh/token 是它的物理分母。
- **[d2moe-mobicom25.md](d2moe-mobicom25.md)**：D2MoE 式端侧优化（吞吐 +39%/内存 −53%）的收益恰恰应该回到
  MELT 式设备农场上复测——MELT 发现 2/3/7（dequant 主导、3-bit 更慢、内存带宽瓶颈）正是 D2MoE 嵌套量化+I/O 流水要吃掉的成本；
  论文明言 MoE 因内存需求"难以端侧"，是 D2MoE 的直接 problem statement。
- **[mooncake-fast25.md](mooncake-fast25.md)**：decode memory-bound 在 A800 集群（Mooncake Fig.2）与手机 SoC（本文 Fig.9b）的两个投影
  ——batch 越小越带宽受限的极端就是端侧 batch=1；Mooncake 用 P/D 分离与连续批处理救服务器，端侧没有 batch 可救，只剩量化与卸载两条路。
- **TOPICS T8（成本阶梯）**：发现 9 的能量悖论是成本阶梯的教科书案例——功率预算压内存时钟，带宽受限的负载反而更费电每 token；
  与 Jupiter 的"通信:计算比定架构"、D2MoE 的 I/O-计算重叠同属"先看硬件比率再谈调度"一族。

## snowball 待读清单

1. **SPINN**（Laskaridis et al., MobiCom 2020，本文 [56]）——一作的前作，端云协同推理渐进分割；本文 §5.5 卸载讨论与 Discussion 的"hybrid/hierarchical"展望直接承其血统。
2. **MobileLLM**（Liu et al., arXiv:2402.14905，本文 [65]）——Limitations 点名的 sub-billion 端侧模型；MELT 未测的第一代"为基准缺口而生"的模型。
3. **LLM in a flash**（Alizadeh et al., arXiv:2312.11514，本文 [4]）——闪存卸载路线，直接对 MELT 发现的 OOM/内存墙问题；Apple 后续落地为端侧 swap。
4. **EmBench**（Almeida et al. 2019，本文 [5]，含一作本人）与 AI Benchmark（Ignatov et al. 2018，[45]）——端侧 DNN benchmark 谱系的前代，看 MELT 的方法论（设备农场+功率计+自动化）从何处继承。
5. **MELT-public 仓库**——核对 50 会话 prompt 子集与原始 CSV 是否随代码开源（决定 E-MP2 能否直接复用其负载）。

## 实验扩展设计（挂 labs，E 级草案）

- **E-MP1｜Jetson 能量悖论的内存频率归因**（挂 T8，需 Jetson 或降级拟合）：
  - H1：低 TDP 档每 token 能耗更高，主因是**内存频率降档**而非核数减少——decode 带宽受限，能效由"内存频率 × 等待时间"乘积决定。
  - 方法：SysFS 锁核数、单独扫内存频率（nvpmode/jetson_clocks），测 TinyLlama/Llama-7B q3 的 tok/s 与 mWh/token 曲线；
    无 Jetson 时用论文 Table 6/Fig.11b 数据拟合"能耗 = 固定项 + 带宽等待项"两参数模型。
  - 判据/证伪：tok/s 与内存频率近线性且与核数弱相关 → H1 成立；若核数主导则论文的"内存子系统降频"解释被证伪，能量悖论需另找归因（调度/散热）。
- **E-MP2｜50 会话负载的排序稳定性审计**（本机 CPU 可做，纯本地）：
  - H2：MELT 的设备/模型**排序结论**对 prompt 分布不敏感，但**吞吐绝对值**随会话重采样波动可观——50 组会话不足以稳定宏观指标。
  - 方法：从 oasst1 重采样 20×50 组会话（构造不同长度分布），llama.cpp CPU 在本机跑 1.1B/3B（q4_k），
    比较组间方差与排序的 Kendall τ；若仓库开源了原 50 会话则先对齐复现。
  - 判据/证伪：若任何两组的模型排序翻转（τ<1），基准排名结论不稳；若排序稳定而绝对值波动 >15%，引用其 tok/s 必须带区间。
    证伪点：本机 CPU 与手机 SoC 算力差异会放大/缩小方差，结论仅对"排序稳定性"主张有效。
- **E-MP3｜Agent 负载 vs Chat 负载的画像差**（挂 mobilegpt/autodroid 关联，Android 设备级）：
  - H3：AutoDroid/MobileGPT 式任务自动化的 LLM 调用模式（短 prompt、突发多请求、与屏幕解析共享 GPU）
    在 MELT 的"连续多轮 chat"负载下被系统性错估——模型加载摊销与 GPU 争用两项成本在 chat 基准里不可见。
  - 方法：MELT-public（或其插桩路径）在 Android 上回放 AutoDroid 公开任务 trace 的 LLM 调用序列 vs MELT 50 会话，
    测 P50/P95 请求时延、OOM 率与温度轨迹。
  - 判据/证伪：agent 负载 P95 > chat 负载 3× 或 OOM 显著增多 → H3 成立，MELT 结论不能直接外推到端侧 agent 应用；
    两者接近则 chat 负载足够代表性。证伪点：AutoDroid 默认走云端 API，端侧 trace 需自建，成本在复现而非分析。
