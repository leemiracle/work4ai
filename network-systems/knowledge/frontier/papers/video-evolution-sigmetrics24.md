# 视频流演化全局视角（SIGMETRICS'24）——Starlink 上的过去、现在与未来

## 元信息

- **论文**：A Global Perspective on the Past, Present, and Future of Video Streaming over Starlink
- **作者**：Liz Izhikevich（UCLA，**即本库 [hitchhiking-leo-sigmetrics24.md](hitchhiking-leo-sigmetrics24.md) 的同一第一作者**）+ Reese Enghardt、Te-Yuan Huang、Renata Teixeira（Netflix——Te-Yuan Huang 正是 BBA 一作 [22]，Renata Teixeira 是 Sammy 一作 [43]：作者名单本身就是视频流谱系）
- **venue**：ACM SIGMETRICS/PACMNET——正式版 *Proc. ACM Meas. Anal. Comput. Syst.* **8(3), pp.1–22, 2024-12-10**，DOI 10.1145/3700412（Crossref 已核，2026-10 引用 26）；2025-06 于 SIGMETRICS 会场报告（摘要 DOI 10.1145/3726854.3727268）
- **本地 PDF**：`data/venues/pdf/sigmetrics/2024/0267-a-global-perspective-on-the-past-present-and-future-of-video.pdf`——实为 arXiv:2409.09846v1（2024-09-15）预印本 21 页，页眉水印在抽取稿可见；与 22 页正式版的差异未核〔V〕
- **读法**：pypdf 全文抽取（21 页 / 77,640 字符，暂存 `data/venues/.scratch/agent-cg/video.txt`），摘要→§9 结论通读 + §3/§4/§5 精读 + 参考文献扫读；正文数字均对抽取稿核过
- **定位说明（对任务前提的诚实纠偏）**：本篇不是文献综述，而是"平台内全球测量 + 干预实验"型——Past/Present/Future 是它的叙事框架（Past=LEO 增长史、Present=QoE 现状、Future=算法改造实验），材料全部第一手。本笔记按"测量史型"变体写：谱系地图一节同时给论文自身的三段切分与它嵌入的更大视频流技术谱系。

## 一句话与向外行解释

**一句话**：借 Netflix 服务端视角完成 LEO 视频流首次全球测量（**1M+ Starlink 家庭 / 85 国 / 2022-01–2024-04**）——感知质量（VMAF 口径）已追平常网、在非洲与小岛等欠服务地区反超本地替代（尾部 +10.6%~+18.1%），但吞吐波动与非拥塞丢包使换码率概率 +60%、rebuffer 概率 +216%（vs top-10 ISP）；随后用仿真 + 两场百万用户级真实 A/B 证明：New Reno 加 MulTCP 可换吞吐 +30–40%，代价是重传 +300%、p95 时延 +77%；ABR 三旋钮（smoothing/discount）无论怎么调都**追不平** rebuffer 差距——"现有设计原则对 LEO 不可完全适配"是被实验钉死的结构性结论，出路是把吞吐**方差**当一等公民。

**外行版**：卫星上网（Starlink）这几年从"极客玩具"长成全球第 29 大"运营商"（按 Netflix 观看秒数）。Netflix 从自家服务器上看了两年多、一百多万户卫星用户的播放数据：画质分数已经跟地面宽带差不多，在非洲一些国家甚至比当地宽带还好。但卫星网的网络像"过山车"——网速忽高忽低，导致视频频繁换清晰度、偶尔卡住缓冲。研究者试着调了两个老旋钮（TCP 拥塞控制的自适应码率算法）：激进一点确实网速上去了，代价是把网络队列塞满、丢包重传翻了三倍；保守旋钮怎么调，卡顿率都追不平地面网。结论：不是调参能解决的，得为"天生波动的网络"重新设计算法。

## 谱系地图（论文怎么切分 + 它嵌在哪条谱系里）

### 论文自身的 Past/Present/Future 三段切分

1. **Past（§2）——LEO 作为一个新接入网类的崛起史**：2022-01 起 Netflix 流量中的 Starlink（ASN 14593）份额指数增长；2024-08 已是全部 2 万 ISP 中观看秒数第 29 名，线性外推 2025-04 进 top-20；85 国（地理多样性第二的网络不足其半）；美加澳墨巴五国占观看秒数 ~90%，但**非洲是增速最快区域**（月增 >20% vs 其他区域 ~10%，>50% 增速持续 4 个月 vs 2 个月）；皮特凯恩群岛 30% 视频走 Starlink、赞比亚/卢旺达/马拉维 >5%、美国 <1%——"依赖度"与"总量"是两个相反的地理分布，这是全篇公平视角的底座。
2. **Present（§3）——QoE 现状的双面结论**：感知质量持平（欠服务地区更好）与波动代价（换码率/rebuffer 显著更多）并存，且代价不成比例地落在欠服务区域（rebuffer 概率：拉美 3.7×、非洲 2.7×、加拿大 0.66×，以美国为 1）。
3. **Future（§4–§5+§8）——现有算法的适配性边界**：CC 与 ABR 两组干预实验给出"能改但必有不可接受的 tradeoff"，§8 收束为设计哲学：不要 overfit 到某一刻的 Starlink，把 Starlink 当作"持续变化网络"的样本，做跨 LEO/GEO/地面/移动的通用算法——非拥塞丢包与吞吐方差必须是一等输入。

### 它嵌入的视频流技术谱系（本库已有对应线）

论文 §7 把自己放进 HTTP 自适应流（HAS）的延长线：速率平滑（Salehi 1996 [39]）→ 用户参与度测量（Dobrian SIGCOMM'11 [15]）→ buffer-based（BBA，SIGCOMM'14 [22]）/ rate-based（Probe&Adapt [29]）→ 混合控制论（MPC，SIGCOMM'15 [50]；FESTIVE [25]）→ 预测驱动（CS2P [45]、Pensieve [32]、Oboe [7]）→ 在线随机实验（Fugu/Puffer，NSDI'20 [49]）→ BOLA（ToN'20 [44]）。**这恰是本库 frontier/decade 已铺好的"自适应流三代"线（BBA→BOLA→Puffer：启发式→控制论→在线实验，见 `../decade/README.md`）**；卫星 CC 一支则上溯 TCP-Peach（2001 [8]）到 SaTCP（INFOCOM'23 [13]）——"多为理论、商用 LEO 出现之前"是论文对这条支线的判词。本论文的历史位置：**三代方法论（测量→建模→实验）在 LEO 上的合流重演**，并开出第四代问题——方差感知 ABR。

### 驱动因素（论文隐含的三股力）

(a) 接入网多样性：LEO 从边缘接入变成全球性 ISP，视频栈必须同时活在多种网络里；(b) LEO 的物理/运营特性：15 秒级路由重配置周期、非拥塞随机丢包、秒级 RTT 尾部——这些不是 bug 而是常态；(c) 数字公平：非洲/小岛是增长与依赖的双重前沿，QoE 尾部即公平问题。

## 核心技术节精读（四节，机制/证据/局限三行式）

### 1. §3.2–3.3 QoE 度量与地理公平（Present 的"好"一半）

- **机制**：会话过滤四条（订阅/设备支持 ≥720p、时长 ≥5 min、TV 端、2024-04 第一周）隔离网络因素；质量用 **VMAF**（编码时逐 chunk 标注所有码率档），并提出 **Maximum Quality Ratio = 时间加权 VMAF / 该会话可达最大 VMAF**——用内容自身的上限归一化，消掉"动作片难编码"的片源差异。
- **证据**：全程满质量的会话占比 49%（Starlink 与非 Starlink 相同）/ 51%（top-10）；但 <0.99 的尾部 Starlink 10% vs 非 Starlink 6% vs top-10 4%。国家层面 83% 的国家 ≥ 本地替代中位数；马拉维/赞比亚**尾部**（10 分位）+10.6%/+18.1%，墨西哥/卢旺达/巴西最差至 −8%。时间轴上非洲 VMAF 改善与 RTT 下降同步（卢旺达 min RTT 两月减半、赞比亚 max RTT 四月降 6×，归因地面设施/路由/卫星加密〔论文引 Starlink 官方说法〕），但 min RTT 仍约 2× 于他国、尾部可达秒级；吞吐曲线反而平稳（澳洲最高）——**质量改善的归因是 RTT 不是吞吐**。播放延迟：非洲曾比美国高至 250%，2024-04 仍比世界其他地区高 ≥15%，却比本地非 Starlink 替代低 5–10%。
- **局限**：Maximum Quality Ratio 只压"整段时间加权"一个数，论文自己承认它抹掉段间质量波动（§3.4.1 用 Hoßfeld [21] 的幅度/频率研究补论证）；TV-only 过滤排除了移动场景〔V：论文未报告移动端占比〕；RTT 改善归因是转述官方解释，非受控实验。

### 2. §3.4 波动解剖：换码率与 rebuffer（Present 的"坏"一半，也是后两节的动机）

- **机制**：把"质量持平但有代价"拆到两个可操作指标——换码率（bitrate switch，伤 QoE 但不伤 VMAF 均值）与 rebuffer（最重质量事故），再向下钻到吞吐统计结构：>95% 分位的 Starlink 单连接吞吐低于对照、约 top-10 ISP 的一半、常低于 20 Mb/s（4K 门槛；>90% 换码事件发生在 <20 Mb/s）；80% 的吞吐升降幅度大于对照；跌破 10 Mb/s 后恢复需 ~15 s（对照 ~5 s）——**恰为 Starlink 路由重配置周期**（论文用 "Coincidentally"，诚实标注为巧合级相关）。
- **证据**：换码率概率 +60%；有换码的会话中 50% 换码次数 >2× 对照、半数分辨率 <1080p。rebuffer 概率 vs top-10 +216%、vs 任意非 Starlink +40%；有一次者 50% 更可能再发生、最坏 2× 次数。rebuffer 时 60% 更可能已处最低码率档（排除"选码过高"归因）、中位情况下降档后停留时间少 50%（buffer 没来得及回填）、outage（≥8 s，阈值来自采集方式）概率 6×。
- **局限**：相对概率（60%/216%）建立在"全网 rebuffer 本就极罕见"的基数上，全文未给绝对基数〔V：抽取稿未见〕，读者无法自评实际严重度；15 s 恢复期与路由重配置的因果只停在时间常数巧合；rebuffer 机制三分法（低吞吐/高方差/outage）是归因而非受控分解。

### 3. §4 拥塞控制干预：New Reno + MulTCP 的百万用户 A/B（Future 之一）

- **机制**：先诊断——75% 会话 min RTT ≥2× 对照、重传率约 2×（随机丢包 + Starlink 路由器 FQ-CoDel 以丢保延 + 可能的乱序），New Reno 的 AIMD 在长 RTT/非拥塞丢包下窗口涨不动、误退避 → 单连接低估可用带宽。干预用 **MulTCP**（Crowcroft & Oechslin 1998 [14]）：每 ACK 窗口 +3 字节模拟 3 条并发连接、丢包只按 1/3 流退避——显式说明不试 LEO 专用 TCP（如 SaTCP），因为 Netflix 亿级用户横跨万象接入网，按网络选 TCP 的运维复杂度不可接受。
- **证据**：A/B 于 2024-04 中旬一周、>1M Starlink 会话：吞吐 +30–40%（追近非 Starlink）；低分位 VMAF +0.08–1%、rebuffer/小时 −7%、播放延迟 −2%、换码率 −5%（仍比对照 +33%）；**代价**：重传率 +300%、p95 时延 +77%——填满网络队列的典型症状。结论明确指向 rate-based CC（BBR 类，不以丢包为拥塞信号），但引 [52]（BBRv3 评测）自警各版本自有 tradeoff。
- **局限**：单周 A/B、单参数组（3 条模拟连接的 m=3 为何最优未扫）；对共存实时流的级联伤害只有推测没有测量；MulTCP 加重非拥塞丢包路径的公平性问题（对同瓶颈常规流是否挤压）未评估〔V〕。

### 4. §5 ABR 三旋钮：仿真扫参 + 30 万用户 A/B（Future 之二，全篇方法论核心）

- **机制**：把生产 ABR 抽象为 MPC 型 r_i ≤ f(T_i, B_{i−1})（真实算法因商业约束**不公开**，脚注 5），暴露三个文献通用旋钮：**throughput smoothing**（EWMA 半衰期）、**throughput discount**（吞吐估计折扣）、**buffer discount**（低 buffer 时加折扣的阈值）。在 Netflix 自家 trace 驱动仿真器上对 50 万 Starlink + 50 万非 Starlink 会话（2024-04-20–05-05，500 ms 粒度吞吐轨迹）每次扫一参固定其余（基准：smoothing ~100 s / buffer ~50 s / discount ~15%，50 次随机搜索选出）。
- **证据**：三旋钉死三条平行结论——(a) smoothing 越大越容易**高估**吞吐（Starlink 比 -对照多高估至多 10%），同配置下 Starlink rebuffer/小时高 ~35% 且**任何 smoothing 值都追不平**；调小 smoothing 降 rebuffer 但增换码、降 VMAF。真实 A/B 印证：~30 万 Starlink 用户 20 s vs 50 s smoothing，rebuffer −5%、尾 10% VMAF −7%。(b) buffer discount 需更大 buffer 阈值（对应 3× 恢复时长与 6× outage）。(c) Starlink 需 **50% throughput discount** 才追平非 Starlink 零折扣的 rebuffer 率——而折扣必然吃掉 VMAF。诊断收束：三旋钮全是**点估计**，不表达方差；未来 ABR 应测量/预测吞吐方差并直接进决策，ML-ABR 的训练集也须含方差代表性。
- **局限**：仿真器与 ABR 均私有，结果不可独立复现〔V：论文未附开源工件〕；扫参每次单维，三参联合交互未探；"追不平"论断限于三旋钮张成的设计空间——这正是作者本意（证明该空间不足），但读者须防读成"ABR 无解"。

## 与本库笔记的对接

- **[cachegen-sigcomm24.md](cachegen-sigcomm24.md)（SVC/ABR 思想直接血亲）**：CacheGen 把 KV cache 当"可编码码流"按带宽自适应分档，正是视频 ABR/SVC 思想反哺 LLM 推理的样本；本论文恰好提供了那条思想血脉的**视频侧实证地面**——EWMA 点估计在高方差路径系统性高估（§5）、档位切换的反应延迟上限一个 chunk（CacheGen 用上一 chunk 实测吞吐，等价于"极短 smoothing"）。论文证明短窗反应式换档降 rebuffer 但抬换码/降质量——对应 CacheGen 笔记批判第 3/5 条（反应式档位振荡、simulcast 档位锁死）：**KV 流送的档位切换代价问题在本库两份笔记里现在有了视频侧的量化参照系**（换码率 +60% 的 QoE 证据链）。
- **[idn-ton24.md](idn-ton24.md)（视频=CDN 原初负载）**：IDN 把"放置什么"从视频副本换成模型档位；本论文给出"同一内容多保真表示"在客户端侧的对偶问题——bitrate ladder（码率阶梯，0 为最低档）就是运行时的"模型目录"，ABR 选档 = IDN 的按代价饱和选模型，VMAF 归一化（Maximum Quality Ratio）与 IDN 的精度惩罚 α(1−a) 同为"跨对象质量可比性"的构造。视频是 CDN 的原初负载，本论文是这份负载在接入网新边疆（LEO）的体检报告。
- **[semantic-caching-infocom26.md](semantic-caching-infocom26.md)（缓存对象谱系）**：语义缓存在查询层权衡"失配代价 γ·d vs 重算成本"；ABR 在传输层权衡"降档的质量损失 vs rebuffer 风险"——同构的**有损服务决策**：都是"牺牲保真度换可用性"，且都因对象带质量谱（embedding 距离谱 / VMAF 码率谱）而不再是精确匹配问题。三份笔记拼出"质量谱上的在线决策"横切面。
- **LEO 星座线（同域四邻）**：与 [hitchhiking-leo-sigmetrics24.md](hitchhiking-leo-sigmetrics24.md) 构成**同一作者的两个互补观测点**——HitchHiking 从外部搭便车（2.4K 用户/13 国、主动探测、RTT 为主），本文从 Netflix 内部遥测（1M 家庭/85 国、被动 QoE 为主）；且两文结论互证：HitchHiking 的发现②"用户时延由附近 POP 可用性主导"与本文"非洲 VMAF/RTT 改善与地面设施扩张同步"指向同一地面侧瓶颈。与 [d2c-leo-nsdi24.md](d2c-leo-nsdi24.md)（多租户 D2C 架构）、[slim-constellation-infocom24.md](slim-constellation-infocom24.md)（星座定容）构成"容量设计 ↔ 应用体验"两端——Slim 回答"发几颗星"，本文回答"这些星上的视频体验还差哪口气"。
- **TOPICS 文字引用**：[T2 拥塞控制与性能](../../topics/T2-congestion-control-and-performance.md)——§4 是 New Reno/MulTCP 的生产级案例，平方根定律（吞吐 ∝ 1/(RTT·√p)）的"非拥塞 p"失效现场，且 TOPICS.md 前沿映射明列"自适应流三代（BBA→BOLA→Puffer）→ T2"，本论文是这条线的 LEO 延伸；[T8 硬件-网络交叉](../../topics/T8-hardware-network-intersection.md)——LEO 的 RTT 物理坐标系（常态 min RTT ~2× 地面、尾部秒级 vs GEO 480 ms 下限，见 hitchhiking 笔记）是"把慢放进延迟数量级表定位作用档位"方法论的直接应用；另经 [idn-ton24.md](idn-ton24.md) 侧挂 T7 的 overlay/CDN 分类学。**诚实注记**：任务建议的 T6（网络自动化）锚点与本文内容不贴——若要挂，只能经"遥测闭环"类比（客户端 QoE + 服务端 TCP 栈指标喂 A/B 决策 ≈ T6 第四级'状态面'的 CDN 规模镜像），属延伸级联想，本笔记不作为正式锚点。

## 批判性评估（Reviewer#2 视角）

1. **单一平台/单一负载的幸存者偏差（论文 §6 自认，但可更深）**：全部结论绑定 Netflix 的算法栈——A/B 实验本身证明结论随算法配置而变（MulTCP 组的吞吐/质量分布就不同），故"Starlink QoE 持平"部分是"Netflix 栈 + Starlink"的联合属性；且 TV-only/≥5 min/≥720p 三滤与 on-demand 场景（大 buffer 藏抖动）外推到 live streaming/会议/移动场景的边界未探（论文只一句带过 live 类只有 Zhao [55] 一篇）。
2. **Starlink=LEO 的单星系 + 移动靶**：其他 LEO 网因样本不足被排除（§2），全部"LEO 结论"实为"Starlink 结论"；而 Starlink 自身星座/路由/地面设施在测量窗口内剧变（论文靠这点解释非洲改善），两年趋势的每个切片都是不同网络——历史叙事的稳健性靠"多个国家同步改善"支撑，缺乏对网络版本混杂的显式控制。
3. **相对风险的头条化**：+60%/+216%/6× 等均为相对倍数，基数（"极罕见"）全文未报绝对值；干预收益侧同样（VMAF +0.08–1%）用统计显著包装极小绝对效应——两方向的不对称呈现放大了叙事张力。
4. **因果归因与可复现性**：15 s 恢复期↔路由重配置只到"巧合"级；重传三源（随机丢包/FQ-CoDel/乱序）未分解；ABR 仿真器、生产 ABR、trace 全私有（脚注 5 明说不公开），核心论断"三旋钮追不平"依赖不可审计的仿真——与其倡导的"方差为一等公民"相比，方差证据链本身不够开放。

## snowball 待读清单（8 条）

1. **[49] Yan et al., "Learning in situ"（Fugu/Puffer, NSDI'20）**——生产环境随机化 A/B 方法学源头，本文 A/B 设计的直系方法论文母；本库已有 `../decade/nsdi/2020-puffer.md`，可做三线互证（BBA→BOLA→Puffer→本文）。
2. **[22] Huang et al., BBA（SIGCOMM'14）**——本文作者 Te-Yuan Huang 的成名作、buffer-based 路线起点；读它才能看清"§5 三旋钮"是 BBA/MPC 血统的参数化收编。本库已有 `../decade/sigcomm/2014-bba-buffer.md`。
3. **[13] Cao & Zhang, SaTCP（INFOCOM'23）**——跨层（预测切换）LEO TCP，被本文以运维复杂度为由拒用；对照 MulTCP 结果读，可见"通用可部署 vs LEO 专用高效"的真实取舍面。
4. **[52] Zeynali et al., "Promises and Potential of BBRv3"（PAM'24）**——本文点名的下一步（rate-based CC）现成评测；与本库 T2 的 BBR 线（pcc-hercules 等）汇合处。
5. **[17] Garcia et al., Starlink 多时间尺度吞吐（LEOComm'23）**——与本文 §3/§4 发现对齐的小规模实测（吞吐波动+链路低利用），可核"外部实测 vs 平台内测量"的一致性边界。
6. **[45] Sun et al., CS2P（SIGCOMM'16）**——数据驱动吞吐预测（分位数/先验混合），恰是"方差进决策"未来方向的早期模板，验证其方法在高方差 LEO 轨迹上是否失效极有价值。
7. **[43] Spang et al., Sammy（SIGCOMM'23）**——共同作者 Teixeira 参与的"视频流量整形做友好邻居"，与本文构成方向互补（视频适应网络 vs 网络包容视频），且其"平滑发送"与 §5 "平滑估计"的对照有趣。
8. **[35] Page et al., LEO 分布式概率拥塞控制（COMSNETS'23）**——被本文 §7 点名的理论侧代表（周期性重配置→流数波动→公平性），补"理论预言 vs 实测反证"的对照样本。

## 实验扩展设计（挂 labs，E 级草案）

**E-VE1 "点估计 ABR 在方差轨迹上的不可追平性"复刻与方差感知对照**（挂 T2，纯本机 stdlib 仿真）
- 假设 H1：在带 LEO 统计结构的合成吞吐轨迹（基线 + 15 s 尺度深谷 + 突发尖峰 + 6× 长 outage）下，EWMA 点估计 + 折扣三旋钮的参数空间中不存在一点使 rebuffer 率追平"低方差对照轨迹"上的同算法——复刻论文"never catches up"；而**分位数估计**（如取吞吐分布低分位代替均值估计）能以 <2% VMAF 代价把差距压掉一半以上。
- 方法：MPC 型选码 r_i ≤ f(T̂_i, B_{i−1})，扫 EWMA 半衰期 {1,5,20,50,100,300}s × discount {0,15%,30%,50%}，轨迹两族（合成 LEO / 合成低方差），指标 rebuffer/小时 + 时间加权 VMAF + 换码次数（对齐论文口径）；分位数估计器作对照臂。参数锚点全部取自论文（基准 100 s/50 s/15%、A/B 的 20 s vs 50 s、discount 50% 追平点）。
- 判据/证伪点：若存在某半衰期+折扣组合追平差距（rebuffer 差 <5% 相对），则论文结论被证伪为"未扫够参数空间"；若分位数估计无优势，则"方差一等公民"的收益不在估计器层而在预测层——两条都是有信息量的负结果。

**E-VE2 MulTCP(m) 的 m* 最优性与代价前沿**（挂 T2，解析 + 本机仿真）
- 假设 H2：在 (RTT, 随机丢包率 p, BDP) 参数面上，MulTCP 模拟连接数 m 存在内点最优 m*（吞吐增益与重传/时延代价的交点），且 m* 随 RTT·√p 增大单调上移——论文只测了 m=3 单点，"undesirable cost"是否结构性取决于这个前沿是否存在。
- 方法：AIMD 窗口仿真（每 ACK +m 字节、丢包按 1/m 流退避），非拥塞丢包用泊松到达注入，扫 m∈[1,8] × RTT ∈{50,100,300,600}ms × p∈{0.1%,0.5%,2%}，输出吞吐/重传/p95 排队三指标 Pareto；与 T2 平方根定律解析式对照（MulTCP 等价于改写增长斜率与等效 p 响应）。
- 判据/证伪点：若吞吐-m 关系单调且重传-m 亦单调但无交点（越大越糟或越小越糟），则论文的 m=3 选择无最优性可言、其 tradeoff 论断只是单点观察；若存在内点 m*，则给出论文未给的部署指南曲线，并可检验 m=3 在 Starlink 实测参数（RTT ~2×、p ~2× 重传）下是否恰在最优附近。
- 共同注记：两草案均纯 CPU/stdlib，零远程算力；E-VE1 的"追平"阈值（5% 相对差）与 VMAF 代价阈值（2%）为预设工作假设〔V〕；合成轨迹的统计结构参数（15 s 谷、outage 6×）读自论文正文，绝对基数（rebuffer 均值）论文未公开故以相对口径自设基线〔V〕。

---

*依据：本地 PDF（arXiv:2409.09846v1，21 页）pypdf 抽取稿全文通读 + §3/§4/§5 精读；venue/DOI/作者经 Crossref 核验（10.1145/3700412，PACMNET 8(3):1–22，引用 26 @2026-10）；锚点笔记 hitchhiking/cachegen/idn/semantic-caching/d2c/slim、decade/README、TOPICS T2/T8 均实际打开核对。未读部分：正式版与 arXiv v1 差异、图内逐点数值（以正文文字数字为准）、Netflix 仿真器/ABR 实现（论文即不公开）。*
