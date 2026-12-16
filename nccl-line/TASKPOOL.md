# nccl 调研+仿真双线任务池（nccl-lit / nccl-simexp 消费 · 2026-11-18 建）

> 协议：完成当前任务后立即认领下一个 pending；每完成一项改 done+产出链接；池消费过半在文尾追加请求补充。
> 分工：nccl-lit=L1-L10（调研/文献）；nccl-simexp=E1-E12（解析模型+仿真实验）。产出分别在 uccl/docs/ 与 gpu/sim-experiments/。

## L 调研线（nccl-lit）
- [x] L1 论文雷达 PAPERS-2026-comm.md → [uccl/docs/PAPERS-2026-comm.md](../../../usr-data/data2/kylin/uccl/docs/PAPERS-2026-comm.md)（A-G 七组 36 篇+撞车警报两篇 HetCCL+待核实清单；2026-11-18 done）
- [x] L2 MSCCL 机制深挖 → [uccl/docs/COMPETITORS-MECHANISMS.md](../../../usr-data/data2/kylin/uccl/docs/COMPETITORS-MECHANISMS.md) §1-2（msccl@ed4d30a 运行时四级结构+msccl-tools@030a750 Z3 SMT 合成+MSCCLang DSL；2026-11-18 done）
- [x] L3 TACCL 合成器机制 → 同文档 §3（taccl@426bd1e；**勘误钉版：Gurobi ILP 三段流水非 SMT**，sketch 指导路由 MILP→贪心排序→定序 ILP；2026-11-18 done）
- [x] L4 拓扑感知算法族谱 → [uccl/docs/ALGORITHM-FAMILY.md](../../../usr-data/data2/kylin/uccl/docs/ALGORITHM-FAMILY.md)（三代谱系+族谱总图；**甄别钉版：CASSINI=NSDI24 调度器非算法、Ermine 双通道零命中判不存在**；新收 ForestColl NSDI26；2026-11-18 done）
- [x] L5 仿真器能力矩阵 SIMULATOR-MATRIX.md → [uccl/docs/SIMULATOR-MATRIX.md](../../../usr-data/data2/kylin/uccl/docs/SIMULATOR-MATRIX.md)（Q1-Q7 需求定义+7 仿真器矩阵+能仿/不能仿分界线+SimUCCL/CLEM 路线；2026-11-18 done）
- [x] L6 异构 GPU 通信专题 → [uccl/docs/HETERO-INTERCONNECT-2026.md](../../../usr-data/data2/kylin/uccl/docs/HETERO-INTERCONNECT-2026.md)（国际 NVLink Fusion/UALink/UE 竞局+国产超节点群雄逐鹿+对 uccl 四点意义；**HXN 未核实**；2026-11-18 done）
- [x] L7 通信算法专题 → [uccl/docs/BUSBW-DERIVATIONS.md](../../../usr-data/data2/kylin/uccl/docs/BUSBW-DERIVATIONS.md)（5 算法通用式+协议有效带宽+上界汇总表；与 E2 数字版互引不重复；2026-11-18 done）
- [x] L8 相关工作对比表 → [uccl/docs/RELATED-WORK-COMPARISON.md](../../../usr-data/data2/kylin/uccl/docs/RELATED-WORK-COMPARISON.md)（4 类对象×6 维矩阵+差异化声明 5 条+诚实劣势 4 条 Limitation 预答；2026-11-18 done）
- [x] L9 Introduction 素材 → [uccl/docs/INTRO-EVIDENCE.md](../../../usr-data/data2/kylin/uccl/docs/INTRO-EVIDENCE.md)（7 素材卡{claim/证据/引用链/uccl 钩子}+gap 总陈述+uccl 量化弹药表；2026-11-18 done）
- [x] L10 引用库 refs.bib → [uccl/docs/refs.bib](../../../usr-data/data2/kylin/uccl/docs/refs.bib)（8 节 44 条去重；venue 未核实者标 @misc+TODO 注释；2026-11-18 初版，作者列表 TODO 随后补）

## E 仿真实验线（nccl-simexp）
> 2026-11-19 凌晨追加：E1-E12+下轮四项+工具链考古三件套全清（EXPERIMENTS.md §6b）。仿真侧可做项清零，剩余候选需真机窗口/用户裁决（见请求补充）。
- [x] E1 实验矩阵 MATRIX.md → [gpu/sim-experiments/MATRIX.md](../../../usr-data/data2/repos/agent-repos/gpu/sim-experiments/MATRIX.md)（3拓扑×3+1算法×26尺寸×3协议+分层结构化仿真方法论+~1300run；2026-11-18 done）
- [x] E2 解析基线 → [gpu/sim-experiments/ANALYTIC.md](../../../usr-data/data2/repos/agent-repos/gpu/sim-experiments/ANALYTIC.md)（ring 上界 436GB/s/tree 148.8/交叉点 6.9MB+协议交叉点慢链前移 2 个量级+分层 RS-AG 式 busbw 19.6GB/s vs 全域 ring 1.6-6.25+四主假设 H1-H4；2026-11-18 done）
- [x] E3 单域基线 → EXPERIMENTS.md §2（156 点；256MB ring·simple 119.6GB/s；LL>64KB fork eager 伪影弃用；协议映射 v2=S 杠杆）
- [x] E4 分层 RS-AG → EXPERIMENTS.md §3（gen_hier_goal.py 与 schedgen 精确等价；小消息 1.9× 大消息割集修正 ~5×；LGS 线性拼接反转=均匀模型失真已定位；E4b K 扫描补：最优 K=4 结构性存在（ETH 0.603×/PCIe 1.325× 反超理想），域数=一等设计变量）
- [x] E5 比例扫 → data/e5_ratio.tsv+fig3（Bx 800→6.25GB/s 7 档；交叉点 Bx≈64GB/s PCIe 级；Bx>域内 14% 分层必赢）
- [x] E6 协议交叉点 → EXPERIMENTS.md §4（三段式：≤256KB 重合→512KB-1MB LL128 窗→≥2MB Simple；定性复现论文 LL 系中段窗口；δ_flag 注入补（填 UCCL-GAP gap#5 第一版）：G_eff=G+δ/粒度同态注入法，LL δ@8B 崩 144×，粒度单参数控制窗口位置，论文 LL128 慢 5% 对应有效粒度=名义×并行线数）
- [x] E7 真机对账 → EXPERIMENTS.md §5（三层互洽：LGS G=0.08≈双QP 12.85>单QP 8.11；P0-b 模型 2.97ms≈LGS inter 3.04ms 差 2%；分层收益割集 5× vs 真机 3.8× 吻合）
- [x] E8 论文对账 → 并入 §4/§5（对照 PAPER-VERIFY-2507.04786.md 图锚：Alps inter 交叉 64-256MB/δ_flag 109vs3.9ns/LL128 仅慢 5% 均已对表）
- [x] E9 图 → plots/fig1-4（3.5in 单栏 300dpi；fig2 割集修正曲线视觉验证合格）
- [x] E10 主报告 → [gpu/sim-experiments/EXPERIMENTS.md](../../../usr-data/data2/repos/agent-repos/gpu/sim-experiments/EXPERIMENTS.md)（四假设裁决：H2 证伪修正/H3 割集口径成立/H1 部分/H4 留下轮；局限五条诚实清单）
- [x] E11 敏感性 → EXPERIMENTS.md §6（E5=128× 扰动带；G 线性缩放下相对结论不变；**fork S 语义=二值开关新发现**（S 64KB/512KB/2MB 同值），非块粒度）
- [x] E12 多 QP 建模 → EXPERIMENTS.md §5（裁决：纯 α-β/LGS **不可解释**——均匀模型预测单流即线速；必须加 per-packet δ_pkt=123ns/pkt（P0-b）才可解释=LogGP 模型外机制，论文 gap#2 的模型边界证据）

请求补充：
- [x] L11 HetCCL 精读 → [uccl/docs/PAPER-DEEPREAD-HetCCL.md](../../../usr-data/data2/kylin/uccl/docs/PAPER-DEEPREAD-HetCCL.md)（30KB 14 处诚实未读标注；**Moreh=NeurIPS26 已录用已开源**+数字口径勘误；**单位勘误：ICT 版实为 PKU+BAAI**（已回灌 refs.bib/雷达/RW 三文档）；border-communicator 机制拆解+AR 70.8% 短板可打；2026-11-18 done）
- [x] L12 MSCCL++ 源码深挖 → [uccl/docs/MSCCLPP-DEEPDIVE.md](../../../usr-data/data2/kylin/uccl/docs/MSCCLPP-DEEPDIVE.md)（331 行@7da47a07；transport=编译期枚举+四步握手；LL packet 零 CUDA 依赖可整体搬；"无 proxy"实为双轨；可搬 8/不可搬 5 清单；2026-11-18 done）
- [x] L13 论文 outline → [uccl/docs/PAPER-SECTION-MAP.md](../../../usr-data/data2/kylin/uccl/docs/PAPER-SECTION-MAP.md)（与 SCI-OUTLINE v0.1 互补：逐节段落地图+图表总清单+写作顺序；Abstract-§9 全节素材映射；2026-11-18 done）
- [x] L14 refs.bib TODO 清理 → 同 refs.bib（三批 arXiv id_list 回填：28 条作者+4 venue 升级 HCCL-Meta=SC26/NIXT=IISWC26/T-CCL=SC26W/astra-sim journal_ref；**勘误：2003.03009=NUDT 非 PFN 已三文档同步**；残留占位 0，TODO 9 处=真待核实；2026-11-18 done）

> L 线 L1-L10 于 2026-11-18 done；**L11-L14 补充请求同日全清（nccl-lit 会话）——L 线 14/14 完毕**。

请求补充（写作阶段 · 第三批）：
- [x] L15 §3 初稿 → [uccl/docs/paper-draft/sec3-data-planes.tex](../../../usr-data/data2/kylin/uccl/docs/paper-draft/sec3-data-planes.tex)（英文 1578 词 4 小节，编译 0 error 双栏 2 页；数字全对一手数据（δ 模型 ±7%/MTU2048 证伪 5.91/LGS 11.77∈[8.11,12.85]/imm 位域按 xchan.cpp 实况）；\todo 1 处已补 refs.bib（demystifyingnccl2025）；风险=WRITE-push 单链路局限须 Discussion 声明；2026-11-19 done）
- [x] L16 Bine/ForestColl 补读 → [uccl/docs/PAPER-NOTES-bine-forestcoll.md](../../../usr-data/data2/kylin/uccl/docs/PAPER-NOTES-bine-forestcoll.md)（Bine=2508.17311 **勘误：-33%/+80% 系 vs-binomial 口径，vs NCCL 仅 +5%/+24%**，对 uccl D=2 退化定位域内对照；ForestColl=2402.06787 多项式图算法非 LP，**可替代 TACCL 系作跨域合成器**+bottleneck-cut 下界可算 12.85 离最优差距；回填 6 处全落位；2026-11-19 done）
- [x] L17 中文渠道扫描 → [uccl/docs/CN-CHANNEL-SCAN.md](../../../usr-data/data2/kylin/uccl/docs/CN-CHANNEL-SCAN.md)（**重磅：InfiniCCL=国内跨厂商 CCL 开源先例**（InfiniTensor 2026-06，非沐曦自研——归属澄清）→差异化声明已修正；另收 oneCCL 论文/BCCL/TCCL/高翔综述/NeuScale MICRO26；2026-11-19 done）
- [x] L18 HetCCL 仓跟踪 → 并入 CN-CHANNEL-SCAN.md §2（**mcrl/hetccl=Moreh 版官方实现钉版**（NeurIPS26 复现仓）；PKU 版仓仍未公开转跟踪；**撞名三连终局**：+HeteCCL=NSDI'26 合成器（引 7）已入雷达 H 组+refs.bib；2026-11-19 done）

- [x] L19 论文全节初稿（L15 续）→ [uccl/docs/paper-draft/](../../../usr-data/data2/kylin/uccl/docs/paper-draft/)（**main.tex 总装 11 页 PDF 编译全绿**（bibtex 0 错 0 undefined）；§1/6/7/8/9 主会话+§2/§4/5 子代理×2；正文 ~6900 词；bib 坑钉版=注释内 @misc() 会被 bibtex 误解析；2026-11-19 done）

复盘：[PRACTICE-RECORD-lit-20261118.md](PRACTICE-RECORD-lit-20261118.md)（十六字段；二手降级链三层证伪+Purba Pal 编造事故实录）。

请求补充（2026-11-19 追加，仿真线视角）：
- [x] E13 δ 反演 → EXPERIMENTS.md §6d+data/e13_qps_inverse.tsv（**数据侧等价物**：盘上 gdopt 原始 jsonl 提取 QPS{1,2,3}/PIPE 曲线；PIPE 零收益钉有效 δ 粒度=WR 块级；GD 无 flag 机制=协议空白机制解释；新真机窗口标定仍可深化但非必需；2026-11-19 done）
- [ ] E14 K>4 域切片真机验证（2+2 拓扑已有，4 域组网待窗口；**仿真预测已就绪**：fig5/fig7/fig8+SIM-PREDICTIONS-20261119.md P1/P2——S\*≈8-16 收益 1.4-1.6×、域数×切片联合地图，真机窗口一到即可对照；**验证器预制 2026-11-19**：`gpu/sim-experiments/bin/e14_verify.py`——`--real <scan.json> --mode domains` 秒出对照表，P2 锚内置（无流水 K=4 最优/有流水 K=2 S=16/S\* 谱系 2+2=8、3+1=4），selftest 用 P1 数据回放 PASS（1.20×@S=8 双尺寸精确复现）；再证伪时优先查 B_share 封顶+多 rank 域 per-slice staging 税（P1 两教训））
- [x] E15 fork 补丁版 → EXPERIMENTS.md §6c（三轮递进 patch：UQ 零效/RQ 1MB -37.6%/组合无改善——**单因解释证伪=多因复合**；make 时间戳陷阱+x86 .o 残留两事故修复；2026-11-19 done）
- [x] E16 2D 切片建模 → EXPERIMENTS.md §6c+fig7（gen_2d_goal.py 片间零依赖流水；慢链单调 -39%/快链最优 S=8；**真机可检验预测 S≈8-16 收益 1.4-1.6×**；2026-11-19 done）

- [ ] U18 fig10 单栏版可选替换：b9fa289 将 fig_slices_pred_vs_meas 以 \\columnwidth 接入 sec6——原图为 7in 双面板横排，缩至单栏字号预计 <5pt 不可读；**图作者已重出单栏专用版** figures/fig_slices_pred_vs_meas_colwidth.png（3.5×4.6in 双面板纵排，字号适配单栏），替换只需改一行文件名，排版决策归论文线

- [ ] U19 multivendor-gpu-comms skill 增补建议：skill（蒸馏自 UCCL）目前零仿真线引用——本线三件套方法论（分层结构化仿真/割集修正/δ 注入）+预测-检验-修正闭环已论文级实证，可作为 skill 新节「异构拓扑的仿真预演方法」回灌（素材=gpu/sim-experiments/{EXPERIMENTS §2/§3/§6g,REPRODUCE.md}+记忆 uccl-simexp-line）；决策归 skill 维护方（主会话），本条仅登记建议
- [x] E14b（值守产出）N 域外推对表 → EXPERIMENTS §6h+data/e5_ndomain_check.tsv（论文 e5_extrapolate 的 GD 臂 vs LGS K∈{8,16,32}——**双向裁决**：①论文 B_share 封顶模型被独立验证正确（朴素 LGS 大 K 快 5×=独立链路伪影，N>8 域 LGS 不可信）②论文小消息端偏乐观 1.6×（α 保守口径）；两模型互补定位确认；2026-11-20 done）
请求补充（写作阶段 · 第四批 · 2026-11-19）：
- [x] L20 图表实体化+接线 → [paper-draft/figures/](../../../usr-data/data2/kylin/uccl/docs/paper-draft/)（F2b fig_delta_model+F4 fig_pipe_pred 由 /tmp/paper_figs.py 从一手数据新绘（delta_result.json 多块 JSON 用 raw_decode 解）；F3=fig2_hier_speedup+新增 fig:bxsweep(fig3_bw_ratio) 复用 E9；F5 fig4_protocol_crossover 备用未接入（正文无对应段落，不硬塞）；(a) 路径/拓扑图留 TikZ 占位；**重编 12 页 0 error 0 undefined**；**bib 姊妹坑钉版：note 字段中文会被 unsrtnat 打印进 .bbl→inputenc 264 错**，21 条内部笔记挪 entry 外 % 注释行修复；2026-11-19 done）
- [x] L21 refs.bib TODO 清零+题录核验 → refs.bib（**四连题录爆雷全纠**：SCCL 真题录="Synthesizing Optimal Collective Communication Algorithms"（Cai/Liu/Maleki/Musuvathi/Mytkowicz/Nelson/Saarikivi，arXiv 2008.08708）；TACCL=Communication **Sketches** 非 Templates+一作 Aashaka（2111.04867）；BlueConnect 作者=Cho/Finkler/Kung/Hunter（IBM）非 Kurokawa、无 arXiv；ASTRA-sim2.0 一作=William Won 非 Anand（2303.14006）+Woohyun Kwon 实为 1.0 作者=混淆源；SimAI 真题录="Unifying Architecture Design..."一作 Xizheng Wang（NSDI'25 官方 PDF 佐证）——ALGORITHM-FAMILY 同步勘误；**记忆 ID 五连错实证（2302.02409/2108.11436/1905.08903/2310.03541/2411.13790 全是无关论文）=id_list 验证先行纪律再立功**；note 全部规范化+21 条中文内部笔记 entry 外化；新收 ASTRA-sim 3.0（2606.10440，SIMULATOR-MATRIX 版本动态已补）；终态 12 页 0 error 0 undefined；2026-11-19 done）
- [x] L22 TikZ 示意图+\todo 闭环 → paper-draft（**两张 (a) 图从占位框变 TikZ 实体**：fig:planes 三数据面路径图（GPU/host 双行+三条路径：TCP pinhole 虚点线/ibv staging 虚线/GD 设备内存直达粗箭头）+fig:hier leader-relay 2D 拓扑（双域框+leader 星标+leader-only cut 标注+三阶段说明）；域框语义修正（两个独立域框非总框）+superscript 语法坑（r'_0^{\star} 双上标）+图宽收窄回版心（右 margin 53→75px）；**\todo 8→4**：闭环 4 处（sec3 Demystifying 改 §5 交叉引用去重/sec1 数字核验注记=README L47-49+BASELINES L80/L117 零差异/sec45 3.3× 对账=两口径恰差 Prop-2 因子 2（naive 2α 基准 3.08× vs 单流基准 1.54×）正文已统一单流口径/sec2 p-face 警示转源注释防回归），保留 4 处真外部依赖（appendix+hardware table 投稿期/Hygon SSH+K>1 真机）；**12 页 0 error 0 undefined**；2026-11-19 done）
- [x] L23 ASTRA-sim 3.0 精读+仿真边界复核 → SIMULATOR-MATRIX.md §1.2 版本动态（arXiv 2606.10440 全文精读：CU 级 GPU 执行模型+128B cache-line 粒度+MSCCL++ 算法表示+Simple/ns-3/HTSim 三后端；**vendor CCL 行为仍不仿+零真机验证**→Q6"厂商栈行为不可仿"边界裁决成立，3.0 保真度增量在 GPU 执行模型轴非 CCL 行为轴——uccl 真机锚点数据对这类基础设施恰是互补品；refs.bib astrasim2026 已入；2026-11-19 done）
- [x] L24 Appendix 证明+hardware table 填充 → paper-draft/appendix-proofs.tex + sec6（**Prop 1/2 正式陈述+证明落地**（Prop1 co-located pairing 不可达=E_x⊆leaders×leaders+值错误论证；Prop2 K=1 无红利=字节界双紧+双 epoch+空域内层三分量证明+Scope 段划清适用边界），amsthm 挂接 main.tex，sec45 todo 转 Appendix~\ref；**hardware table 主体填充**（200G HDR perftest 线速/10GbE 0.97GB/s 管理路径/29520 pinhole/PCIe Gen4 22.6GB/s=71%/K100 194Gb/s 引用）——C500 100.1GB/s 归属修正（系 4×C500 kccl 引用数据非 .15 单卡实测，删）；**13 页 0 error 0 undefined**（appendix +1 页）；todo 终态 3 处全真外部依赖（CPU/NIC 型号/K>1 真机/Hygon SSH）；2026-11-19 done）
- [x] L25 全稿数字审计 → paper-draft（正则抽取 77 个高价值数字断言逐类溯源：84.7=V3 翻案三文档一致 ✓/34.64ms=e4b tsv 34643118ns ✓/14.5-8.7=BASELINES QPS4 14.53/8.67 ✓/12.85ms=64B TCP 延迟 ✓；**真错一处双料修正**：sec45 "16MiB 29.8→7.9 3.8×" 实为 **4MiB**（尺寸错标）+**c95b935 修复前旧数**——改写为 29.8→7.9→4.3ms 三点演化链（3.8×→6.9× 双侧夹住割集 ~5×，修复摆幅本身=软件栈开销的量级证明，叙事反而更强）；**一组不可溯源数字排除**：README 3+1 五数（AR 1.4ms/RS 7.5/AG 16.3 等）盘上任何源无尺寸/路径标注（PROGRESS 最新可溯源=11-12 复测 4MiB 4.3ms）——论文改用 PROGRESS 链，五数留源注释+下条请主会话确认；13 页 0 error 0 undefined；2026-11-19 done；GD 缩写定义补齐（§5 workload 段首用处）+sec6 3.8× 对齐三点演化链+GB/s-Gb/s 口径自查通过+paper-draft/README.md 交接索引（外化律）

请求补充（给主代码会话 · 2026-11-19）：
- [x] U17 五数口径确认 → git 全链溯源完成（simexp 会话 2026-11-19）：**五数=2026-11-09~10 M2-T3 期 3+1 拓扑（.14×3+.15×1）4MiB GPU-direct 各协议变体实测**——AR 1.4ms=5954b09 计算-回发协议（message 原文『3+1 AR 4MiB：1.5ms vs host 29.8 累计 20×』，README 1.4 系同批另 rep）；RD 6.3ms=884f2ca 定向 GD；AG 16.3ms=9ae37f4（明示 4MiB 全 4 rank）；RS 7.5ms=c842fdb 混合序。**与 11-12 复测 4.3ms 的关系=不同协议版本**：1.5=计算-回发专属（kernel 在位+惰性端协议），4.3=ce05593 修 2D bug 后常规 GD 复测——两者都有源，论文回填建议写『计算-回发协议下 4MiB 1.5ms（commit 5954b09），常规 GD 路径复测 4.3ms（11-12）』双点演化链；README 表可加脚注锚 commit
- [x] L26 新增数字审计+仓跟踪复查 → sec6/CN-CHANNEL-SCAN/refs.bib（**主会话新增 §6.6/§6.7 数字全溯源通过**：SP 12.8×=paper-gap-experiments 表+PROGRESS U12 修 bug 后锚定（1378.4→107.7ms@9.97GB/s）、S*≈3.14MiB=U13-RECONCILIATION D=32 交叉——零修改；**mcrl 归属钉版经受复查**：WebSearch 摘要把 PKU 版 border-communicator 套到 mcrl 仓（摘要混合实录）→直接仓 README 定夺=Moreh 版官方实现维持（bibtex 9 人 NeurIPS26+TACC+NCCL2.18.3/RCCL6.0.2），**作者 6→9 人补齐**（+Choi/Lee/Lee）；Abstract 补 SP 12.8× 半句（183 词区间内）；13 页 0 error 0 undefined；2026-11-19 done）
- [x] L27 收官复盘八问+记忆沉淀 → PRACTICE-RECORD §收官八问+memory/paper-writing-discipline（八维度全过：目标/设计/条件/执行/测量/解释/验证/迁移——执行项教训="投稿期再做"是懒惰分类两例被推翻；局部≠整体新案例=sec1 抽验通过≠全稿对；跨项目记忆=论文三坑（数字归属/题录零置信/bib note 中文）已入项目记忆库；2026-11-19 done）
- [x] L28 审计补全+venue 扫描+Highlights → paper-draft/VENUE-HIGHLIGHTS.md（**审计补全零残留**：sec8/sec79/sec1 无旧口径数字（12.85 全部正确使用）、refs.bib 无未核新条目；**venue 四候选**：TPDS 首投（CCF-A+rolling+measurement fit）/JPDC 备选/Cluster Computing/FGCS（有 Feb 28 特刊窗）——竞争烈度再确认（HetCCL×2+oneCCL 密集→测量体裁差异化主轴不变）；Highlights 5 条 ≤85 字符成稿+投稿期 checklist 六项；oneCCL 已在库零增量；2026-11-19 done）
- [x] L29 §6.8 切片验证审计 → sec6-evaluation（**主会话新增 §6.8（P1/P2 仿真预测真机检验）三级溯源全过**：一手 infra-analysis/measured/p1_slices/p1_result.json（S 扫描全表）+SIM-PREDICTIONS §5 真机回灌（bf81d90 锚）+paper-gap 表——P1 1.20×@S=8（16MiB 2.229→1.861/64MiB 8.079→6.739）P2 1.14×@S=8 被证伪+根因（B_share 封顶/多 rank 域 per-slice 排序税）零修改；**14 页 0 error 0 undefined**（+1 页）；E16 预测闭环=方向确认（S=8）+定量证伪（1.14-1.20 vs 1.4-1.6）+反哺校准——预测-证伪-反哺方法论闭环成为论文新亮点；2026-11-19 done；**discussion 同步**：§7 仿真边界段补 P1/P2 呼应（两次证伪各定位一个缺失机制——B_share 封顶/多 rank 域 staging 税=同构域模型缺陷即"仿真边界"的微缩实例），§6.8↔§7 闭环成型
- [x] L30 主会话新增审计+交接文档同步 → sec6/sec2/README/VENUE（**三项新增全溯源**：CPU/NIC 型号（飞腾 S5000C/64+ConnectX-6 MT28908+Intel 82599ES，PROGRESS 7c76196/c6dad6a 锚+VENDOR-SYMBOL-MATRIX 勘误"IB 实为 MT28908 非 MT4123"）+B_share 敏感性扫（bshare_sensitivity.py 明确扫 12.85/20/25.8 线速/35/∞，docstring 写明=论文 §7 敏感性段）+sec2 数字同步（VENDOR-SYMBOL-MATRIX 更新回灌）；**14 页 0 error 0 undefined**；**交接文档被消费实证**：主会话按 VENUE-HIGHLIGHTS checklist 执行（PROGRESS 原话"VENUE checklist 首项完成，sec6 todo 清零"）——我方 todo 清单 3→2（CPU/NIC 闭环）、checklist 划项同步；U17 口径确认仍真 pending；2026-11-19 done）
- [x] L31 sec3 文本损坏修复 → sec3-data-planes.tex:110（**多会话协同编辑事故抓出**：主会话手滑在 \texttt{IBV\_WR\_RDMA\_WRITE} 后打了行中 %——把 CQE 介绍句整段静默吞掉（编译零警告，句子语法断裂）；python 正则全文扫描（(?<!\\\\)%\\s*\\S 排除行首合法注释）确认唯一损坏点，修复后 PDF 句子恢复+14 页 0 error 0 undefined；**坑钉版：tex 行中 % 是静默吞文操作，多会话编辑后的验收步骤应加"行中 % 扫描"**；2026-11-19 done）
- [x] L32 匿名化启动轮验证 → sec1/sec3/sec79（**主会话启动头注释清理**（匿名化第一步=VENUE checklist 项）：三文件删 "% Draft v0.1, generated..." 内部溯源行+sec1 预备 \\ie 宏；我方验证：14 页 0 error 0 undefined+Abstract SP 12.8× 半句无回归+三文件行中 % 扫描零吞文+\\ie 零使用无害；**协同边界裁决：其余文件（sec2/sec45/sec6/sec8/appendix）头注释由主会话按其节奏清理，我方不越界跟改**（清理标准归执行方，避免双版本不一致）；2026-11-19 done）
- [x] L33 U17 裁决消费+checklist 三项划账 → VENUE-HIGHLIGHTS/任务池（**U17 闭环消费**：主会话裁决 755ebe5 与 L25 排除决定完全一致（1.4ms 无 raw log 不可考→排除，论文用有锚 4.3/15.2ms）——sec6 已由主会话落地（15.2ms 补+注释清）我方验证零动作；**数字归属纪律被采纳为裁决依据**（L25 铁律→主会话 commit 语义）；checklist 划账：U17 ✓/Overfull 13→8 进行中/Anonymous 方案落地（ANON-PLAN.md 5 动作+6 文件头注释清理）；git 全干净（主会话持续 commit 双线产出）；14 页 0 error 0 undefined；2026-11-19 done）

- [x] L34 全文英文 proofread+45 处修复 → paper-draft 9 文件（子代理报告制审出 25 条三类系统性风险：内部词汇泄露（D16/D24/L3/variant-style/README row/MODEL-mode）+符号漂移（δ 文本下标 vs \mathrm、S\* 双义、GD 提前用、α-B）+数字-文字不一致（0.68vs0.71 口径/±5%vs5.2%/1.36s 逻辑/dilutes zero）；**逐条核实后 45 处修复**：sec45×11（含 cross-machine 乱码/K=1→D=1 表格符号错/模型名统一）/sec2×8/sec3×7+符号 11 实例/sec6×10/sec1×2/main×2/sec8×2/sec79×1/appendix×3（1.36s 补 668ms 净惩罚口径）；跳过 2 条（path/arm 混杂=改动面风险、sec79 比较句=低价值）；**14 页 0 error 0 undefined overfull 维持 8**；2026-11-19 done）

- [x] L35 过夜产出审计+双源归因同步 → sec6-evaluation（主会话过夜 5 commit：fig_slices+fig4 两孤儿图接线（7 图全接）+SIM-PREDICTIONS §6 双源归因+D28 决策+代码修复 30cd98a——审计零问题；**双源归因同步 sec6.8**：P1 discrepancy 从单因（B_share 封顶——其"single-QP slicing cannot exceed it"论断被真机 S=8 达 9.0GB/s 突破单 QP 部分证伪）更新为双源（fork rendezvous 罚拉高仿真基线：实测 S=1 2.229ms 已贴无罚下界 2.21ms+切片隐性双 QP 独立互证 B_share）；**顺带修自己 L34 引入的语法断裂**（was...is 残留）——修复也要复检的教训；14 页 0 error 0 undefined overfull 8；2026-11-20 done）

- [x] L36 Overfull 大溢出清除+止损 → sec3/sec45（**tab:planes 大溢出三步清除**：57.8→39.3（staging 行 "/side" 删）→0（表 footnotesize→scriptsize）——sec3 链路全清；kscan 列头缩写试验净负（31.1pt 非该源+丢单位）已回退保留 GB/s 注；**止损裁决**：剩 8 处 ≤31.1pt 全在表格长 token 区（\texttt 长符号名不可断型），正确解=venue 模板全重排（主会话"模板期终清"原判断维持）；三连"继续"语境下清到边际收益归零为止；14 页 0 error 0 undefined；2026-11-20 done）

- [x] L37 bib 盲区扫描+MSCCL++ 题录翻案 → refs.bib/sec8（**换视角扫盲**：非我核验的 7 条疑点条目（主会话/L19 子代理加入）——最重=**MSCCL++ 题录翻案**：作者顺序错（Cheng 排首实为 Hwang 一作）→15 作者全列表+DOI 10.1145/3779212.3790188+arXiv 2504.09014+**Best Paper Honourable Mention**（note 入 bib）；届数争议（ASPLOS 25 vs 31st/26）去届数+内部注留投稿终核；CASSINI 3 作者补全（Rajasekaran/Ghobadi/Akella）；**sec8 增益**：补"RCCL 已采用 MSCCL++ 代码进生产"（WebSearch 一手加分事实）；arXiv 三通道全限流（id_list×2 空+abs 拦）——WebSearch 硬工件裁决+届数诚实注；14 页 0 error 0 undefined；2026-11-20 done）

- [x] L38 孤儿条目审计+两处漏引修复 → sec79/sec45（53 条 bib 孤儿 29 条=正常（引用库全集 vs draft 核心引），但其中真漏引两处：**CLEM 概念裸用无引**（sec79 SimUCCL 路线段——审稿人必问）补 \cite{simiclem2026}；**Bine 属 §4 树谱系漏引**（"grids and tunable trees"句——Bine=SC25 locality 树最新作，L16 精读结论"对 uccl D=2 退化定位域内对照"支撑）补引+半句定位；atlahs/LogGOPSim 已引核过零动作；MSCCLPP-DEEPDIVE 零作者名命中（L12 只写机制）无扩散；雷达/RW 的 ASPLOS25×3 与 bib 届数争议同源——投稿终核一处改三处（INTERNAL-NOTE 已锚）；14 页 0 error 0 undefined；2026-11-20 done）

- [x] L39 交叉引用完整性审计+6 幽灵图接线 → 全 draft（**第三类盲区**：claim-evidence 映射与 \ref 完整性——C1-C4 声明→目标节全存在 ✓/refs-to-nowhere 零 ✓/表全被引 ✓，但**6 个图全部幽灵**（定义后正文从未 \ref——SCI 排版规范硬伤）+eq:thier 孤儿公式；**全部接线**：fig:planes（δ 模型总起句）/fig:proto-x（chunking 段尾）/fig:hier（Verdict 1 反转句）/fig:bxsweep（Bx sweep 句）/fig:pred（LOO 句）/fig:slices（P1/P2 总起）+eq:thier（cut-set correction 呼应句）——7 处正文引用句自然嵌入非机械塞入；eqref 误报甄别（\ref 正则不匹配 \eqref——审计工具先自校准）；14 页 0 error 0 undefined；2026-11-20 done）

- [x] L40 缩写首现定义链 → sec1/sec3/sec45/sec6（**第四类盲区**：26 个缩写按文档序扫首现定义——6 处真未定义补齐（LOO=leave-one-out/QP=queue pair/HCA=host-channel-adapter/HDR=High-Data-Rate/MAPE=mean absolute percentage error/TP=tensor parallelism）；11 处放行裁决（MTU/NIC/ABI/SMT/ILP=领域普遍常识、KV/AR=注释区或表内紧凑语境自明）；注释区首现误报甄别（扫描须排除 % 注释行——审计工具第二轮自校准）；14 页 0 error 0 undefined；2026-11-20 done）

- [x] L41 论文质量六层审计工具箱 → [uccl/docs/PAPER-QA-TOOLBOX.md](../../../usr-data/data2/kylin/uccl/docs/PAPER-QA-TOOLBOX.md)（**战役资产最后一块外化**：第〇层多会话协同验收（% 吞文/修复复检/冲突感知）+L1 数字（溯源铁律/口径三查/版本链）+L2 题录（零置信三通道/摘要混合陷阱/bib 三坑）+L3 引用完整性（label-ref 对账/幽灵图表/该引漏引）+L4 缩写术语（首现分类/内部泄露）+L5 语言（报告制子代理）+L6 版式（假绿灯/Overfull 策略/图兜底链）+五条元原则（盲区在非我建资产/工具自校准/真空=视角函数/边际收窄换任务/双会话纪律采纳）——全部带 L37-L40 实战案例锚；跨项目可复用（与 practice-methodology 互补：彼管过程纪律本管产物验收）；2026-11-20 done）
