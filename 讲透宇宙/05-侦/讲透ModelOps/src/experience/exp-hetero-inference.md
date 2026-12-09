---
line: hetero-inference
line_root: /usr-data/data2/aiplus/research-direction/hetero-inference
status: 已收官
updated: 2026-12-09
sources: [REPORT.md, README.md, HARVEST-UCCL.md, HARVEST-KCCL-NCCL.md, FRONTIER-2026.md, FLAGCX-VS-UCCL.md, PRACTICE-RECORD.md]
---
# 经验卡 · 国产异构推理三线深研当日闭环：分域瓶颈裁决＋竞品对表＋标准窗口（hetero-inference，已收官）

> 读法：结论挂线内锚〔文件:L行〕（相对 line_root）；数字照台账原文；节点用别名（.11/.13/.14/.15/.18）；国际 UCCL 与国内 UCCL 同名异物须区分。glm-5.3 提炼，主会话逐锚抽验。

## 1. 目标与约束

- 2026-11-20 19:17-21:0x 当日闭环：预注册（E1-E4/F1-F3）→三线收割（A=UCCL 仓一手/B=kccl+nccl 图谱对照/C=web 前沿）→终版合成〔README.md:L3, PRACTICE-RECORD.md:L1〕。
- 问题＝国产四栈（NV/沐曦/天数/海光）并存下，异构推理通信层的现状/已实证优化/未解瓶颈，kccl/uccl/nccl 各处什么生态位〔PRACTICE-RECORD.md:L4〕。
- 核心约束：一手资产与公开文献口径不可对齐（内部无公开锚、公开无混合域细节）→先测后打，以 UCCL 口径反推可比公开数字〔PRACTICE-RECORD.md:L38〕；实验床＝.14 天数 4 卡（IB 200G HDR）×.15 沐曦 C500×.11 NV×.18 海光，CPU 飞腾〔HARVEST-UCCL.md:L5〕。

## 2. 模型与引擎（用了什么、为什么）

- 研究对象＝一个血统链三个生态位：nccl＝原厂能力源（⑥阶接口事实标准）、kccl＝国产机内统一 API 门面（非 fork）、uccl＝跨厂商互操作层（三平面），三者是分工不是竞争〔REPORT.md:L11-17〕。
- 方法论引擎＝预注册可证伪假设（E1 预测区间 0.5-0.8×短板上限；F1 定 85% 触发线）〔PRACTICE-RECORD.md:L44, L50〕＋collective-quant 解析模型（ring α+β、异构域 B_eff=min 链路短板律）〔REPORT.md:L41〕＋三代理并行收割（本地仓+图谱+websearch 零 API 成本）〔PRACTICE-RECORD.md:L56〕。

## 3. 关键决策

1. 解析锚先行：模型推演 15.3 GB/s 提前立靶，收割数据对表即裁决——E1/F1 裁决几乎零成本〔PRACTICE-RECORD.md:L85, REPORT.md:L46〕。
2. 口径冲突登记→分派裁决：kccl 门反推 15.3（机内 fabric）vs UCCL GD 7.86（跨节点 NIC）不同层不冲突，B 线一句话消解〔PRACTICE-RECORD.md:L63, L69〕。
3. 负结果也入账：假接管勘误链、仿真证伪两例、未找到项诚实清单〔HARVEST-UCCL.md:L15, L287-288, L331〕。
4. 对表后再定优先级：KV PoC 本机 PASS 后被 FlagCX 对表降位、转 EP 底座——不自嗨于已完成的 PoC〔README.md:L24, L26〕。
5. 假设证伪即改写定位：E3「UCCL 独跑」被证伪（平行工作三线存在），差异化主张当场收窄〔PRACTICE-RECORD.md:L68, L76〕。

## 4. 结果与证据

- 分域瓶颈裁决（核心产出）：机内 fabric 已 92% 线速（通信非主矛盾，组间协议层与组内 RS 才是）、跨节点 31-51%（国产 HCA δ_pkt=123ns=线速 2.96× 为主因）、生产即时收益在调度层（llm-d +91%）〔REPORT.md:L119, HARVEST-UCCL.md:L211〕；三论三层叠加：即时收益排序=调度＞通信＞算子，长期天花板=通信＞算子＞调度〔REPORT.md:L99-101〕。
- 真接管无感铁证：native 44.1 vs 真接管 46.4 tok/s（背靠背 <15min 窗，+5% 带内）；早先「-24%」系跨小时漂移伪影〔HARVEST-UCCL.md:L30〕。
- 跨厂商 torch TP 史上首次：.14 天数×.11 NV，max_reldiff 2.79e-06、8 层前向 104-107ms——功能互操作已证〔HARVEST-UCCL.md:L51, L53, REPORT.md:L66〕。
- kccl 性能门：G2 2+2 AllReduce 28.31→6.60ms（4.3×），跨组 185 Gb/s=92% 线速，剩余瓶颈＝组内 RS 3.2-3.5ms〔HARVEST-KCCL-NCCL.md:L31, L43〕。
- 跨域三路径 α/B：GD 80µs/7.86 GB/s、QPS=2 推荐 12.85（1.61×）、TCP 64MiB 慢 47×；纯带宽增益在模型步层流下打折为 1.02-1.22×〔HARVEST-UCCL.md:L123, L134, L163〕。
- 竞品对表终裁：FlagCX=广度机构军（12 后端编译期矩阵＋KV/PD/NIXL 落子＋当天仍在提交）、UCCL=深度单点；三主张两项成立（其一收窄），算法广度被反超〔FLAGCX-VS-UCCL.md:L223, L195, L202, L208〕。
- 标准窗口：O-01=IEEE P3762（Draft Development、草案未公开=条款窗口期），范围条款=关键概念/系统架构/互操作性——四栈实证恰是现成参照系〔FRONTIER-2026.md:L156, L158, REPORT.md:L103〕；NCCL「heterogeneous」从未指跨厂商（F3 未触发）〔FRONTIER-2026.md:L67, PRACTICE-RECORD.md:L77〕。
- 预注册裁决全记录：E1 部分命中（分域裁决优于单点）、E2/E4 命中、F1 未触发、F2 部分触发〔PRACTICE-RECORD.md:L75-80〕。

## 5. 坑与教训

- 假接管 6 天未察觉：corex torch 走 ixccl* 34 私有符号＋dlopen，LD_PRELOAD 单挂拦不住——接管实验必须「符号级＋性能签名双验」；真接管配方＝文件替换＋patchelf 双改＋preload 三件套〔HARVEST-UCCL.md:L15-16〕。
- 跨小时漂移伪影：native 峰值 56.4 撞 uccl 谷值 42.9 非同窗——红线＝背靠背配对（<15min 窗）才裁决〔HARVEST-UCCL.md:L251, L30〕。
- Q-H4 归因终判：kccl vLLM「+24%/+22%」不可作结构性增益引用（测量伪影主导，剔除 R1 后残余 +5~9% 含 0）——正确引用口径「晨窗配对轮 +5~9%」〔REPORT.md:L21, README.md:L27〕。
- 仿真乐观 bias 1.25-1.3×：P1 预测 1.5×→实测 1.20×@S=8、P2 1.50×→1.14×——预估必须打折〔REPORT.md:L70, HARVEST-UCCL.md:L287-288〕。
- cudnn 非确定性对拍假阳性：关 benchmark 开 deterministic 后 native-vs-native 才逐位等〔HARVEST-UCCL.md:L86〕；mx-smi 跨厂盲区：.14 容器 85% 被占而报「空闲」〔HARVEST-UCCL.md:L90〕。
- 两范式级裁决：WRITE-push 被国产互联真机否决（CQE 已到数据未可见）→READ-pull；四栈 Broadcast 原厂缺陷全定案→域内分发统一 AllReduce-Sum〔REPORT.md:L68〕。
- 同名异物硬约束：国际 UCCL（AWS 系，UCCL-EP 移植 DeepEP 进 NIXL/llm-d）与国内 UCCL 同名——对外发表必须加区分说明〔FRONTIER-2026.md:L119, REPORT.md:L74〕。

## 6. 可复用资产

- REPORT.md v0.2 终版（七章+执行摘要）与产物索引表〔README.md:L10〕；HARVEST-UCCL.md 333 行一手实测账（16 决策/24 失败模式/α/B 分解/四栈符号矩阵）〔README.md:L11〕。
- 决策台账精选 D3-D28：三平面架构/READ-pull/QPS 分流门槛/2D 泛化零改动等一手理由〔HARVEST-UCCL.md:L219-238〕。
- FlagCX 对表方法论：差异化主张逐项检验＋该抄清单（插件契约/计划 XML/KV benchmark/NIXL 通道）〔FLAGCX-VS-UCCL.md:L195-219〕。
- P3762-CONTRIBUTION.md 四建议全挂真机判例〔README.md:L25〕；PoC 双件：KV-POC（TCP 面 32MiB 逐位正确）＋EP-POC（AllGather 降级路径 PASS）〔README.md:L24, L35〕。
- G2-PROTOCOL-DESIGN.md：KGP 三级＋国产 HCA 适配（δ_pkt 123ns→块下限 256B 勿照抄 128B）〔README.md:L36〕。

## 7. 未决与边界

- 修订后优先级（v0.3）：EP/DeepEP 异构移植＞G2 组间协议层（三家共同缺口）＞混布占比自测＞抄 FlagCX 四件——EP=唯一「国内空白×国际已验证」窗口〔README.md:L29, FLAGCX-VS-UCCL.md:L161〕。
- 结构性 blocked：跨厂商 vLLM 终段需厂商级协作（E0/E0b 关闭 vanilla-worker 路线）；2+2 同构 2D 真机待 .11 授权；多节点 DDP 无第二 torch 节点〔HARVEST-UCCL.md:L276-279〕。
- F2' 语言线口径 1 维持阻断（代理节点不通 pypistats）〔README.md:L38〕；国产混布通信占比无人测量＝可自测空位（Meta 公开口径 MoE all-to-all 占 per-token 10-30%）〔REPORT.md:L76, FRONTIER-2026.md:L135〕。
- 数字时效边界：全部实测为 2026-11-05~11-20 快照，跨小时/跨日禁比、同日配对臂才是裁决口径〔HARVEST-UCCL.md:L332〕。
