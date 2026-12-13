# 前沿精读笔记索引（papers/）

深度精读笔记目录。每篇含：元信息 / 一句话与向外行解释（Feynman 自检）/ 问题 / 设计 / 评估 / 批判性评估（Reviewer#2 视角）/ 与知识库关联 / snowball 待读清单。总目录见上级 [LLM-x-NETWORKING.md](../LLM-x-NETWORKING.md)。

## 已完成（批 1，2026-09-23）

| 文件 | 论文 | 主题域 |
|---|---|---|
| [mooncake-fast25.md](mooncake-fast25.md) | Mooncake（FAST'25 最佳论文，Kimi 生产平台） | 分离式推理 / KVCache 调度 |
| [bst-sigcomm26.md](bst-sigcomm26.md) | Balanced Sparse Tree（SIGCOMM'26，华为+上交） | AI 集群拓扑 |
| [meta-100k-ncclx.md](meta-100k-ncclx.md) | Meta 100K GPU + NCCLX（SIGCOMM'26 + arXiv） | 集合通信栈 |
| [gencc-llm-cc.md](gencc-llm-cc.md) | GenCC（LLM 生成拥塞控制） | LLM for Networking |
| [netllm-sigcomm24.md](netllm-sigcomm24.md) | NetLLM（SIGCOMM'24） | LLM 网络适配 |
| [mycroft-sosp25.md](mycroft-sosp25.md) | Mycroft（SOSP'25，字节） | CCL 可观测性 |
| [hpn7-sigcomm24.md](hpn7-sigcomm24.md) | 阿里 HPN 7.0（SIGCOMM'24） | AI 集群拓扑（含四路线对照） |
| [dragonfly-ultra-sigcomm26ws.md](dragonfly-ultra-sigcomm26ws.md) | Dragonfly-Ultra（SIGCOMM'26 正会，中国移动+北大） | AI 集群拓扑（四路线证据强度对照；仅仿真，数字已修正 82%/81%） |

## 批 2（2026-09-23，全部完成）

| 文件 | 论文 | 主题域 |
|---|---|---|
| [tract-cxl-kv.md](tract-cxl-kv.md) | TraCT（SK hynix） | CXL 共享内存 KV（vs Mooncake 的 RDMA 路线） |
| [splitwise-distserve.md](splitwise-distserve.md) | Splitwise（ISCA'24）+ DistServe（OSDI'24） | 分离式推理奠基石双作（goodput/三池弹性） |
| [pcc-hercules-cc.md](pcc-hercules-cc.md) | PCC/Vivace + Hercules（在线学习 CC 主线） | 拥塞控制七代谱系（已挂接 TOPICS T2） |
| [meshagent-sigmetrics26.md](meshagent-sigmetrics26.md) | MeshAgent（SIGMETRICS'26/PACM） | LLM 网络管理（约束引导 vs NetLLM 低秩适配；摘要级精读） |

## 批 3（2026-09-23，全部完成）

| 文件 | 论文 | 主题域 |
|---|---|---|
| [ark-sigcomm26.md](ark-sigcomm26.md) | ARK（SIGCOMM'26，7 页短文） | KV 象流 ECMP 整流（摘要级精读；发现竞品 TENT） |
| [beluga-kv.md](beluga-kv.md) | Beluga（arXiv:2511.20172，Utah） | 交换机级 CXL KV 池 + 九条调优准则 O1–O9 |
| [proteus-sigcomm20.md](proteus-sigcomm20.md) | Proteus（SIGCOMM'20） | online-learning CC 谱系补全（Rozen Schiff 三连作起点；含作者署名勘误） |
| [repllm-sigcomm26.md](repllm-sigcomm26.md) | RepLLM（SIGCOMM'26，厦大） | 多智能体论文复现（含跨裁判分数批判） |

## 批 4（2026-09-23，全部完成）

| 文件 | 论文 | 主题域 |
|---|---|---|
| [tent-elephant-spray.md](tent-elephant-spray.md) | TENT（arXiv:2604.00368，Mooncake 团队） | KV 象流切片喷雾（vs ARK 整流预留；分离式推理第五环） |
| [minder-nsdi25.md](minder-nsdi25.md) | Minder（NSDI'25，字节） | 坏机器检测（与 Mycroft/C4 构成可靠性三件套） |
| [opsharness-rca.md](opsharness-rca.md) | OpsHarness（arXiv:2608.25661） | 自进化 RCA harness（LLM 工程化第五路线） |

## 批 5（2026-10-11，语料管线首批，全部摘要级精读 + 实验扩展设计）

| 文件 | 论文 | 主题域 |
|---|---|---|
| [cachegen-sigcomm24.md](cachegen-sigcomm24.md) | CacheGen（SIGCOMM'24，UChicago，选取排名第 1） | KV cache 压缩流送 / 分离式推理"传输编码"环 |
| [mell-infocom25.md](mell-infocom25.md) | MELL（INFOCOM'25，HKUST） | 多 GPU KV 迁移调度（带竞争比；token vs cache 迁移切换） |
| [te-ccl-mcf-sigcomm24.md](te-ccl-mcf-sigcomm24.md) | TE-CCL（SIGCOMM'24，MSR） | 集合通信=多商品流（copy/store-and-forward MILP） |
| [negotiator-sigcomm24.md](negotiator-sigcomm24.md) | NegotiaToR（SIGCOMM'24，清华+华为+上交） | 按需重配置光 DCN（二值需求分布式 matching + incast 旁路） |
| [autodroid-mobicom24.md](autodroid-mobicom24.md) | AutoDroid（MobiCom'24，选取排名第 2；子代理撰写） | LLM 端侧任务自动化（UTG 记忆蒸馏；GPT-4 三重角色污染洞） |
| [spin-infocom25.md](spin-infocom25.md) | SPIN（INFOCOM'25；子代理撰写） | 异构投机模型 + MAB 匹配（与 MELL 同作者群；资源账缺失洞） |
| [genai-agents-satellite-jsac24.md](genai-agents-satellite-jsac24.md) | GenAI Agents for Satellite（JSAC'24，选取排名第 3；子代理撰写） | LLM+RAG 卫星组网配置生成（生成侧无校验回路洞） |

## 批 6（2026-10-11，全池下载并行轮）

| 文件 | 论文 | 主题域 |
|---|---|---|
| [semantic-caching-infocom26.md](semantic-caching-infocom26.md) | Semantic Caching（INFOCOM'26，UW/CMU/CUHK/MSRA） | 查询级语义缓存 = CMAB（超模 reverse greedy + 换出代价界） |
| [mobilegpt-mobicom24.md](mobilegpt-mobicom24.md) | MobileGPT（MobiCom'24，KAIST） | 端侧三层 App 记忆（函数调用式子任务共享；与 AutoDroid 双作） |
| [jupiter-infocom25.md](jupiter-infocom25.md) | Jupiter（INFOCOM'25；子代理撰写） | 边缘 PP 流水线 + 投机解码协同推理（26.1× 基线残废洞） |
| [frcc-nsdi26.md](frcc-nsdi26.md) | FRCC（NSDI'26，CMU/UT Austin；子代理撰写） | 可证明免饿死 CC（流数契约 + Z3 验证；挂 labs/py t2_cc） |
| [symphony-nsdi26.md](symphony-nsdi26.md) | SYMPHONY（NSDI'26，UT Austin/UW-Madison；子代理撰写） | 算存分离 LLM 服务（advisory 信号预取 KV；合成时序洞） |
| [d2moe-mobicom25.md](d2moe-mobicom25.md) | D2MoE（MobiCom'25，HKUST Song Guo 组） | 端侧 MoE 双路由（专家+位宽）× 套娃嵌套量化 × HEBF 流水 |
| [halo-infocom26.md](halo-infocom26.md) | HALO（INFOCOM'26；子代理撰写） | 有损边缘上的 TP 容错（重要性分组派发 + 超时合并不等重传） |
| [agentic-ai-tutorial-jsac26.md](agentic-ai-tutorial-jsac26.md) | LAM→Agentic AI 教程（JSAC'26 综述；子代理撰写） | 综述索引：谱系地图 + 指出 MCP/A2A 协议层与过程评估两大空白 |
| [verisafe-mobicom25.md](verisafe-mobicom25.md) | VeriSafe（MobiCom'25；子代理撰写） | GUI agent 逻辑护栏（autoformalize Horn 子句 + pre-action 硬拦截） |
| [melting-point-mobicom24.md](melting-point-mobicom24.md) | MELT 基准（MobiCom'24；子代理撰写） | 端侧 LLM 六设备农场基准（吞吐/能耗/热/精度；三张皮不对齐洞） |
| [galaxy-infocom24.md](galaxy-infocom24.md) | Galaxy（INFOCOM'24，SYSU；子代理撰写） | 边缘层内混合并行（Galaxy→Jupiter"换并行轴"两代谱系） |
| [scalo-ran-infocom24.md](scalo-ran-infocom24.md) | ScalO-RAN（INFOCOM'24；子代理撰写） | O-RAN AI 应用能效伸缩（time-constrained 准入 QCQP） |
| [promptfl-tmc24.md](promptfl-tmc24.md) | PromptFL（TMC'24，选取 rank 10；子代理撰写） | 联邦只训 soft prompt（110× 通信节省；隐私主张零实验洞） |
| [semantic-comm-theory-tmc24.md](semantic-comm-theory-tmc24.md) | A Theory of Semantic Communication（TMC'24；子代理撰写） | 语义通信 rate-distortion 理论（与 semantic-caching 共享"语义度量公理化"空白） |
| [fedcache-tmc24.md](fedcache-tmc24.md) | FedCache（TMC'24；子代理撰写） | 联邦 logits 知识缓存（隐私泄漏面大于 FedAvg 洞） |
| [llm-sched-optimal-sigmetrics25.md](llm-sched-optimal-sigmetrics25.md) | Optimal Scheduling for LLM Inference（SIGMETRICS'25，UT Austin） | RAD 吞吐最优 + SLAI 截止期调度（−53% TTFT；排队论锚点） |

## 批 9（2026-10-11，第六波子代理 + 主会话自读）

| 文件 | 论文 | 主题域 |
|---|---|---|
| [netdiffusion-sigmetrics24.md](netdiffusion-sigmetrics24.md) | NetDiffusion（SIGMETRICS'24，Feamster 组；子代理撰写） | 包级生成式流量增广（LoRA-SD + RFC 依赖树后处理；时序保真"借来的"洞） |
| [ml-bloated-sigmetrics24.md](ml-bloated-sigmetrics24.md) | ML Systems are Bloated and Vulnerable（SIGMETRICS'24；子代理撰写） | ML 容器臃肿测量（bloat 80%/CVE 归因口径洞） |
| [tail-optimal-mg1-sigmetrics24.md](tail-optimal-mg1-sigmetrics24.md) | Strongly Tail-Optimal M/G/1（SIGMETRICS'24；子代理撰写） | γ-Boost 解决 Boxma–Zwart 2007 开放问题（与吞吐最优/竞争比成口径三棱镜） |
| [megascale-nsdi24.md](megascale-nsdi24.md) | MegaScale（NSDI'24，字节+北大） | 万卡训练全栈（55.2% MFU；meta-100k 对位篇） |
| [mutant-nsdi25.md](mutant-nsdi25.md) | Mutant（NSDI'25，SLU+都灵理工） | 博弈论选专家 + 模仿切换 CC（与 SPIN 专家路由同构） |

## 批 10（2026-10-11，第七波子代理 + 主会话自读）

| 文件 | 论文 | 主题域 |
|---|---|---|
| [sidekick-nsdi24.md](sidekick-nsdi24.md) | Sidekick（NSDI'24，Oslo+Stanford） | 加密传输网内助手（aquACK 密文区间确认 + PACUBIC） |
| [holmes-nsdi25.md](holmes-nsdi25.md) | Holmes（NSDI'25，腾讯+复旦；子代理撰写） | 万卡训练 silent irregularity 定位（CommOps log + COG 图回溯；可靠性三部曲收官） |
| [credence-nsdi24.md](credence-nsdi24.md) | Credence（NSDI'24，TU Berlin；子代理撰写） | 预测式 push-out 缓冲管理（RF 预测 LQD 丢包；训练-部署闭环断裂洞） |
| [reverie-nsdi24.md](reverie-nsdi24.md) | Reverie（NSDI'24，TU Berlin+MSR+Princeton） | 低通滤波缓冲准入（与 Credence 成"预测未来 vs 平滑现在"姊妹路线） |
| [cassini-nsdi24.md](cassini-nsdi24.md) | Cassini（NSDI'24；子代理撰写） | 时间圆错峰作业调度（communication-aware time-shift；承诺 JCT 只报 iteration 洞） |

## 批 11（2026-10-11，第八波子代理）

| 文件 | 论文 | 主题域 |
|---|---|---|
| [mtp-nsdi25.md](mtp-nsdi25.md) | MTP（NSDI'25；子代理撰写） | 网内计算专属传输（双 RTO + virtual channels exactly-once；与 Sidekick 成两翼） |
| [horus-nsdi24.md](horus-nsdi24.md) | Horus（NSDI'24，SFU+HP Labs；子代理撰写） | 交换机数据面微秒任务调度（idleNodes + lazy 状态更新逼近 JSQ） |
| [gpu-disagg-rec-nsdi25.md](gpu-disagg-rec-nsdi25.md) | Prism（NSDI'25，阿里；子代理撰写） | DLRM 算子亲和性 CPU/GPU 分离池（分离谱系三采样：阶段/状态/算子） |

## 批 12（2026-10-11，第九波子代理）

| 文件 | 论文 | 主题域 |
|---|---|---|
| [otter-nsdi25.md](otter-nsdi25.md) | Otter（NSDI'25；子代理撰写） | 5G 跨云 QoS overlay（LP+贪心联合编排；"云怪癖红利"洞） |
| [empower-nsdi24.md](empower-nsdi24.md) | RAPID/Empower（NSDI'24；子代理撰写） | 状态化包处理流水线（反向侧环 + muTable 一致性声明） |
| [invisiflow-nsdi25.md](invisiflow-nsdi25.md) | InvisiFlow（NSDI'25，UPenn；子代理撰写） | 沉默遥测传输（拥塞梯度 pull 搭车；零丢失有时延代价洞） |

## 批 13（2026-10-11，第十波子代理，终波）

| 文件 | 论文 | 主题域 |
|---|---|---|
| [afdm-im-jsac25.md](afdm-im-jsac25.md) | AFDM 索引调制（JSAC'25；子代理撰写） | 6G chirp 波形 + DAF 域索引调制（物理层首篇；含正文数字自相矛盾勘误〔自算〕） |
| [ran-slicing-assurance-nsdi24.md](ran-slicing-assurance-nsdi24.md) | Zipper（NSDI'24，MIT+MSR；子代理撰写） | 应用级 RAN 切片保障（MPC + 单调性二分；最强近邻未实测洞） |
| [quicksand-nsdi25.md](quicksand-nsdi25.md) | Quicksand（NSDI'25，MIT/Brown；子代理撰写） | 毫秒级 proclet 收割搁浅资源（证据面窄于叙事面洞） |

## 批 14（2026-10-11，第十一波 6 并发 + 补深轮）

| 文件 | 论文 | 主题域 |
|---|---|---|
| [clubheap-nsdi25.md](clubheap-nsdi25.md) | ClubHeap（NSDI'25；子代理撰写） | 交换机优先队列数据结构（簇状堆 CPR=1；可编程数据面四件套收官） |
| [vran-energy-nsdi25.md](vran-energy-nsdi25.md) | RENC（NSDI'25，微软；子代理撰写） | 黑盒 vRAN CPU 节能（eBPF+二进制改写外挂测量；idle 数字洞） |
| [tecc-nsdi24.md](tecc-nsdi24.md) | TECC（NSDI'24，阿里；子代理撰写） | QUIC 隧道协同 pacing（三端全改部署洞；QUIC 三切面） |
| [edgemoe-tmc25.md](edgemoe-tmc25.md) | EdgeMoE（TMC'25，北邮；子代理撰写） | 端侧 MoE 专家换入 + Markov-2 预取（激活路径可预测性洞） |
| [fedsn-tmc25.md](fedsn-tmc25.md) | FedSN（TMC'25；子代理撰写） | LEO 星座联邦（对角块拼装窄网洞 + 正文自相矛盾） |
| [6d-movable-antenna-jsac25.md](6d-movable-antenna-jsac25.md) | 6D 可动天线（JSAC'25，选取 rank 12；子代理撰写） | 天线面板 6D 移位优化容量（T=M²L² 开销洞；物理层第二篇） |

**补深轮（保质保量标准：单篇正文汉字 ≥2000，目标 ≥2400）**：批 5/6 中主会话手写的 12 篇（CacheGen/语义缓存/MELL/D2MoE/TE-CCL/MegaScale/Mutant/Reverie/NegotiaToR/Sidekick/MobileGPT/LLM-Sched）经 6 个补深子代理重读源 PDF 扩深，终值 2506-3717 字全部达标；新增论文原文勘误 5 处（CacheGen 非 SVC 乃 simulcast、MELL Lemma 2.2 不等式方向疑误、AFDM 405km/h 参数矛盾、卫星论文 GEO 高度、FedSN non-IID 宣称与数字相反）留档于各笔记。

## 批 15/16（2026-10-11，十二/十三波 12 并发 + 主会话自读，本日收官）

| 文件 | 论文 | 主题域 |
|---|---|---|
| [entanglement-sched-infocom26.md](entanglement-sched-infocom26.md) | 量子纠缠分组调度（INFOCOM'26；子代理） | 量子网络首发（在线调度 vs 静态时刻表；建模选择自伤洞） |
| [everything-scheduling-nsdi25.md](everything-scheduling-nsdi25.md) | PACKS（NSDI'25，ETH；子代理） | Tofino 存量近似 PIFO（模拟甜点 vs 硬件 |W|=16 断层洞） |
| [embedding-sharding-nsdi24.md](embedding-sharding-nsdi24.md) | Herald（NSDI'24，HKUST；子代理） | embedding 调度省 48-89% 传输（checkpoint flush 缺失洞） |
| [6g-transceiver-jsac25.md](6g-transceiver-jsac25.md) | 6G 收发机教程（JSAC'25，选取 rank 9；子代理） | 综述地图（"transceiver"名实不符偏倚 + 自引 1/3） |
| [colosseum-twin-tmc24.md](colosseum-twin-tmc24.md) | Colosseum 数字孪生（TMC'24；子代理） | 孪生保真度（"形状相似≠数值保真"口径洞） |
| [llm-dev-characterization-nsdi24.md](llm-dev-characterization-nsdi24.md) | LLM 数据中心开发实测（NSDI'24，上海 AI Lab；子代理） | 109 万作业 trace（取消作业 60% GPU 时去向洞） |
| [idn-ton24.md](idn-ton24.md) | IDN 推理分发网络（TON'24；子代理） | TON 首篇（推理能力放置 = CDN 翻转；1−1/e 近似） |
| [timely-inference-ton24.md](timely-inference-ton24.md) | 远程推理时效（TON'24，Yin Sun 系；子代理） | L-conditional entropy（误差-AoI 非单调 + γ-index 门限） |
| [aoii-ton24.md](aoii-ton24.md) | AoII 错误信息时效（TON'24；子代理） | average-cost MDP 阈值最优（Condition 1 从未被攻击洞） |
| [autoiot-mobicom25.md](autoiot-mobicom25.md) | AutoIoT（MobiCom'25；子代理） | LLM 编译型 AIoT（精度主张全在图内洞；三部曲第三形态） |
| [eexapp-infocom26.md](eexapp-infocom26.md) | EEXApp（INFOCOM'26；子代理，429 后恢复） | O-RAN RU 睡眠×PRB 联合 PPO（能耗证据链断在代理指标洞） |
| [flash-fl-tmc24.md](flash-fl-tmc24.md) | Flash FL 基准（TMC'24；子代理） | 13.6 万手机 FL 异构实测（联邦四部曲收官） |
| [wifimlo-ton24.md](wifimlo-ton24.md) | Wi-Fi 7 MLO 时延实测（TON'24，主会话自读） | 不对称占用反噬 +112%（静态指派根因；MLO-STR+） |

> 本日终态：前沿笔记 81 篇（本会话新增 57，全部 ≥2000 字）；批 1-4 遗产 11 篇 <2000 字待用户指示。

## 批 17（2026-10-11 续会话，第十四波 + 主会话自读）

| 文件 | 论文 | 主题域 |
|---|---|---|
| [d2c-leo-nsdi24.md](d2c-leo-nsdi24.md) | MOSAIC（NSDI'24，清华；子代理） | 星地直连近无状态化（盲签名代币"投币上网"；overbilling 缺角洞） |
| [slim-constellation-infocom24.md](slim-constellation-infocom24.md) | MEGAREDUCE（INFOCOM'24；子代理） | 星座瘦身 SPLD（r=6 时省 20%+ 卫星；近似质量零证据洞） |
| [entanglement-delay-jsac25.md](entanglement-delay-jsac25.md) | 纠缠分发时延优化（JSAC'25；子代理） | 量子第二篇（NV center 物理旋钮 × min-max 优化；无排队无准入洞） |
| [service-migration-tmc25.md](service-migration-tmc25.md) | SR-CL（TMC'25；子代理） | 车联网服务迁移两层解耦（增益主要来自内层闭式分配洞） |
| [traffic-steering-tmc24.md](traffic-steering-tmc24.md) | ns-O-RAN（TMC'24；子代理） | 真实 RIC×仿真 RAN 的离线 RL 切换（无真机交叉验证洞） |
| [simac-jsac26.md](simac-jsac26.md) | SimAC（JSAC'26；子代理） | 语义 ISAC 多任务框架（合成数据循环论证洞） |
| [hitchhiking-leo-sigmetrics24.md](hitchhiking-leo-sigmetrics24.md) | HitchHiking（SIGMETRICS'24，主会话自读） | 搭便车 LEO 测量（2400 用户；ISL 增时延反直觉——直接打脸 FedSN 的无 ISL 假设引证） |

## 批 18（2026-10-11 续会话，第十五波 + 主会话自读）

| 文件 | 论文 | 主题域 |
|---|---|---|
| [video-evolution-sigmetrics24.md](video-evolution-sigmetrics24.md) | LEO 视频流全球测量（SIGMETRICS'24，Netflix+UCLA；子代理） | 百万用户 A/B（VMAF 追平但 rebuffer +216%；方差感知 ABR 第四代缺口） |
| [fair-oran-sigmetrics24.md](fair-oran-sigmetrics24.md) | vRAN 双侧长期公平在线凸优化（SIGMETRICS'24，NEC+Delft；子代理） | minTB 省 72% 能耗（基线全自家变体洞） |
| [hat-shaped-infocom26.md](hat-shaped-infocom26.md) | HAT 端云投机解码（INFOCOM'26，USTC；子代理） | U 形切分 + 蒸馏 adapter（隐私零量化洞） |
| [genai-wireless-tmc24.md](genai-wireless-tmc24.md) | CSI→ControlNet 生成（TMC'24；子代理） | 感知-生成-激励三层（QoS 指标符号语义疑点洞） |
| [hsfl-tmc25.md](hsfl-tmc25.md) | 分层分裂 FL（TMC'25；子代理） | 任意层收敛上界 + MS/MA 联合规划（non-IID 全盲洞） |
| [piecemaker-jsac26.md](piecemaker-jsac26.md) | Piecemaker（JSAC'26；子代理） | 量子协议篇：到一对融一对 + MLC 尾部（无噪门结构性偏置洞）——量子三篇成族 |
| [tao-microarch-sim-sigmetrics24.md](tao-microarch-sim-sigmetrics24.md) | TAO（SIGMETRICS'24，Rutgers+DeepMind，主会话自读） | DL 微架构模拟三重改造（体系结构域首篇；18.06×） |

## 批 19（2026-10-11 续会话，第十六波 + 主会话自读）

| 文件 | 论文 | 主题域 |
|---|---|---|
| [b2lora-mobicom25.md](b2lora-mobicom25.md) | B2LoRa（MobiCom'25；子代理） | 卫星 IoT 跨包相干合并（+9dB 盲增益；接收端代价与叙事脱节洞） |
| [skycastle-infocom24.md](skycastle-infocom24.md) | SkyCastle（INFOCOM'24；子代理） | 星上锚点移动管理（簇内不换 IP；纯仿真失真洞） |
| [filling-missing-tmc24.md](filling-missing-tmc24.md) | FIMI（TMC'24；子代理） | 扩散模型补缺 FL 数据（正文与表格数字对不上洞） |
| [radiomap-leo-infocom25.md](radiomap-leo-infocom25.md) | DeepRM（INFOCOM'25；子代理） | LEO 4D 无线地图（neural CS/TD；时间维缺席洞） |
| [age-scheduling-mec-tmc24.md](age-scheduling-mec-tmc24.md) | AoI-MEC 调度（TMC'24；子代理） | PDS 剥离已知动力学加速 DDPG（基线无刻度洞） |
| [crossmodal-sc-tmc24.md](crossmodal-sc-tmc24.md) | MASP（TMC'24；子代理） | 注意图语义通信（带宽主张对不现实基线测的洞） |
| [rf-diffusion-mobicom24.md](rf-diffusion-mobicom24.md) | RF-Diffusion（MobiCom'24，主会话自读） | 时频扩散生成射频信号（生成式 AI×网络三态收官） |

## 批 20（2026-10-11 续会话，第十七波 + 主会话自读）

| 文件 | 论文 | 主题域 |
|---|---|---|
| [aoi-correlated-infocom24.md](aoi-correlated-infocom24.md) | 相关源 AoI 调度（INFOCOM'24；子代理） | AoI 族收官：常数比上界 + Schur 补（高相关区界失效洞） |
| [traffic-synthesis-tmc24.md](traffic-synthesis-tmc24.md) | FS-GAN（TMC'24；子代理） | 分布式流量合成+分类（non-iid 主张未验证洞） |
| [diff-fedrl-te-tmc24.md](diff-fedrl-te-tmc24.md) | DFSAC（TMC'24；子代理） | 联邦 RL：Actor 不共享/Critic 共享（DEC-POMDP 名实不符洞） |
| [soundspring-jsac25.md](soundspring-jsac25.md) | SoundSpring（JSAC'25，北邮；子代理） | MLM 双功能音频收发机（压缩+丢包完形填空；丢包通知免费假设洞） |
| [dnn-partition-tmc25.md](dnn-partition-tmc25.md) | DNN 切分卸载（TMC'25；子代理） | Lyapunov+QMIX+伪扩散 Q 网络（扩散用法名不副实洞） |
| [pygim-sigmetrics24.md](pygim-sigmetrics24.md) | PyGim（SIGMETRICS'24；子代理） | UPMEM PIM 上 GNN 库（int32 绑定洞；工具链家族） |
| [sageserve-sigmetrics25.md](sageserve-sigmetrics25.md) | SageServe（SIGMETRICS'25，UIUC+Microsoft，主会话自读） | 千万级日流量刻画 + 多时间尺度 ILP（调度三尺度闭环；traces 开源） |

## 批 21（2026-10-11 续会话，第十八波 + 主会话自读）

| 文件 | 论文 | 主题域 |
|---|---|---|
| [pemi-quic-sigmetrics26.md](pemi-quic-sigmetrics26.md) | PeMI（SIGMETRICS'26；子代理） | QUIC 透明中间盒增强（密文 flowlet 对齐推断；部署哲学三态齐备） |
| [d-hnsw-sigmetrics26.md](d-hnsw-sigmetrics26.md) | D-HNSW（SIGMETRICS'26；子代理） | RDMA 分离内存向量检索（分离式家族第五形态；基线稻草人洞） |
| [wisp-sigmetrics26.md](wisp-sigmetrics26.md) | WISP（SIGMETRICS'26；子代理） | 分布式投机解码两瓶颈命名（WDT+VI；缓存混入洞） |
| [fastflow-sigmetrics25.md](fastflow-sigmetrics25.md) | FastFlow（SIGMETRICS'25，UNSW；子代理） | 双通道早判流分类（RL 引擎还是包装洞） |
| [thz-uav-tmc26.md](thz-uav-tmc26.md) | THz 多无人机 MEC（TMC'26；子代理） | PDD 双环四变量联合优化（时延门限有名无实洞） |
| [genai-aug-wireless-jsac26.md](genai-aug-wireless-jsac26.md) | 无线生成增强（JSAC'26；子代理） | 生成式家族第四篇 |
| [p2pgsd-sigmetrics25.md](p2pgsd-sigmetrics25.md) | P2PGSD（SIGMETRICS'25，RPI+UChicago，主会话自读） | 量子图态 P2P 分发（量子四篇谱系收官；时空对称记账） |

## 补深终轮（2026-10-11，用户"自动继续完成所有"授权）

批 1-4 遗产 11 篇（Minder/NetLLM/HPN7/BST/Meta-100K/Mycroft/Proteus/GenCC/Beluga/ARK/MeshAgent）全部补深至 2674-4060 字。源文本实绩：Minder/NetLLM 用库内 PDF；Meta-100K（NCCLX）/Mycroft/GenCC 抓得 arXiv 全文；**MeshAgent 经 Playwright 真浏览器过 ACM 挑战取回 CC-BY 全文（36 页）升级为正文级**；Proteus 无 arXiv 但取得官方代码库做代码级精读；ARK 确认无公开预印本（如实标注，扩写不含新数字）。

**全库终态：116 篇全部 ≥2000 字（中位数 3057，最大 4735）；8 venues 全覆盖；论文原文勘误 20+ 处留档；E 级实验设计约 150 个候选入 labs。**

## 批 22（2026-10-12，高分未读池数据驱动选题）

| 文件 | 论文 | 主题域 |
|---|---|---|
| [entanglement-routing-ton24.md](entanglement-routing-ton24.md) | Q-CAST 并发纠缠路由（TON'24，289c；子代理） | 量子第五篇：路由问题面（EXT=量子版 ETX；吞吐无 fidelity 洞；作者勘误 Shi/Qian 非 Vardoyan） |
| [meta-rdma-ethernet-sigcomm24.md](meta-rdma-ethernet-sigcomm24.md) | Meta RDMA over Ethernet（SIGCOMM'24，278c，选取 rank 6；子代理） | 万卡 AI Zone 网络三代演进（弃 DCQCN→PFC→CTS；摘要级+官方姊妹文诚实降级） |
| [parallel-split-tmc24.md](parallel-split-tmc24.md) | EPSL（TMC'24，253c；子代理） | average-then-backprop 并行分裂学习（φ 不进优化问题洞；HSFL 前身） |
| [uav-offloading-pair-tmc24.md](uav-offloading-pair-tmc24.md) | UAV MEC 卸载两代对照（TMC'24，240c+218c；子代理） | 双篇对照式笔记（可证核×学习壳光谱两端；轨迹维度只有叙事没有测量洞） |
| [bargain-match-tmc24.md](bargain-match-tmc24.md) | BARGAIN-MATCH（TMC'24，215c；子代理） | 议价+匹配两层博弈（Theorem 4 稳定性存疑洞；博弈两支与 Mutant 合流） |
| [leo-shortest-path-jsac24.md](leo-shortest-path-jsac24.md) | STEP CLIMB（JSAC'24，139c，主会话自读） | LEO 最短路径解析算法（卫星族数学地基；99.4% 省 vs Dijkstra；高纬偏好规律） |

## 批 23（2026-10-12，≥200c 滞留清零收官）

| 文件 | 论文 | 主题域 |
|---|---|---|
| [diffusion-rl-edge-tmc24.md](diffusion-rl-edge-tmc24.md) | D2SAC（TMC'24，208c；子代理） | 扩散模型当 RL actor（去噪步=探索旋钮；无线只是叙事外壳洞） |
| [mmwave-ecg-tmc24.md](mmwave-ecg-tmc24.md) | 毫米波 ECG（TMC'24，207c；子代理） | 77GHz 雷达测心电（机械→电域逆映射；P 波缺席洞 + 三处数字矛盾） |

**引用 ≥200 的未读池清零**。150-200c 梯队剩余项均为无 arXiv 的判死项（机构访问后可补）。本语料精读任务在高价值区间正式完结。

> 批 5 源自 `data/venues/` 顶会语料管线（tools/venues/，8 venues × 2024–2026 精选 1000 篇）；三篇各附 E 级实验扩展设计（E-CG/E-ML/E-TC 系列），候选入 labs。

## 主题线索（读法建议）

- **AI 集群网络四路线**：hpn7 → bst → dragonfly-ultra → meta-100k（配合各笔记内的路线对照表）
- **分离式推理谱系**：splitwise-distserve → mooncake → tract（RDMA vs CXL 之争）+ ARK（ECMP 象流，见总目录）
- **拥塞控制完整演进链**：见 T2 → pcc-hercules-cc → gencc
- **可靠性三件套**：mycroft（定位）+ Minder/C4（见总目录 2.1 节）
- **LLM 入网两条路线**：netllm（低秩适配）vs meshagent（约束引导）
