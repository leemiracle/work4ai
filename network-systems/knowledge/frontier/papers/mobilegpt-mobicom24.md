# MobileGPT：类人 App 记忆增强的移动任务自动化（MobiCom'24）

## 元信息

- **论文**：MobileGPT: Augmenting LLM with Human-like App Memory for Mobile Task Automation
- **作者**：Sunjae Lee 等（KAIST Insik Shin 组 + SFU + 高丽大学）
- **venue**：ACM MobiCom 2024（本库语料 mobicom/2024；本地 PDF：`data/venues/pdf/mobicom/2024/0103-mobilegpt-augmenting-llm-with-human-like-app-memory-for-mobi.pdf`，16 页）
- **读法**：本地 PDF pypdf 全文通读

## 一句话与向外行解释

**一句话**：把"学过的任务"存成三层记忆（任务 → 函数调用式子任务 → 原子动作），重复任务直接从记忆回放、子任务跨任务共享——完成率 82.7%（超 AutoDroid 8 个点），回放省 62.5% 时间 / 68.8% LLM 开销。

**外行版**：让 LLM 像人一样"学会用 App"：第一次做"给 Bob 发消息"时慢慢摸索（探索屏幕→选子步骤→拆成点击/输入），做完把整套动作**总结成笔记**；下次"给 Alice 发消息"不重新想，翻笔记换个名字就干完。不同任务共用子步骤（找联系人）也像人一样复用。

## 问题

1. LLM 任务自动化三大痛点：非确定性/不可靠（移动场景涉隐私，错不起）、贵（人 30 秒的任务 LLM 要 2 分钟+超 1 美元/次）、对重复任务无记忆，每次从零推理；
2. 记忆化的三难：首执行如何保准（C1）、存储如何避免任务级冗余（C2）、回放如何适应参数/界面变化（C3）。

## 设计

1. **学习循环**：Explore（解析当前屏，列候选子任务）→ Select（LLM 选推进目标的子任务）→ Derive（翻译成 click/input/scroll 原子动作，翻页或子任务完成即回到 Select）；
2. **三层记忆**：task / sub-task / action；子任务用**函数调用格式**参数化（`find_contact(name)`），任务=函数调用序列——隐式参数（如"发消息给 Bob"里的消息内容）增量识别；子任务级存取实现跨任务共享（"发消息"与"开聊天"共用"找联系人"）；
3. **双通道纠错**：LLM 自检（重试/修正提示）+ 用户人工修复（human-in-the-loop repair，23 人可用性研究验证）；
4. **自适应回放**：pattern matching + in-context learning 让旧动作适配新参数与界面变化，直接适配失败则回退到学习循环。

### 三层记忆的落地图：per-app 转移图（§4 重读补充）

三层记忆实际落成一张**以 App 为单位的转移图**（同 App 内所有任务共享，不是 per-task 图）：

- **节点 = app page**：按"提供哪些子任务"而非视觉外观聚类的屏幕等价类——外观不同的屏幕可同属一个 page（功能相同），外观相似的也可分属不同 page（论文例：'Subscribe' 页 vs 'Follow' 页）；节点就用子任务列表表示。
- **边 = 子任务**：每条边携带该子任务的原子动作序列（Derive 概括而来）；执行未知子任务时建立新边；**边跨任务共享**——这是 C2 冗余消除的物理载体。
- **任务 = (节点, 子任务) 对的集合**：回放时三阶段全跳过，且天然 state-agnostic——不管当前停在哪个 page，都能查到下一步该执行哪个子任务。
- **屏幕归类靠"关键 UI 元素"指纹匹配**：Explore 产出子任务时附 UI_index，该 UI 的 (ui_id/description/class_name) 属性即该子任务的执行前提；新屏幕只要能凑齐某节点全部子任务的关键 UI 即归入该节点；无匹配则在线跑 Explore，再对子任务列表做余弦相似度二次查重、防止建冗余节点把已学的边作废。评测 269 个屏幕仅 3 个假阳性 / 0 假阴性，远优于 SotA 文本法（38/14）与视觉法（57/28）。
- **函数调用式子任务的真实形状**（论文原例）：`{name:"Search", desc:"Search for a contact", params:{"query":"who are you looking for?"}, UI_index:3}`、`{name:"Open_Menu", params:{}, UI_index:7}`；Select 阶段把参数填实：`{name:"Search", parameters:{"query":"Bob"}, UI_index:3}`；Derive 阶段输出形如 `click(ui_index=5)`。
- **隐式参数的增量识别**：参数不是一次性从指令抽取，而是随子任务推进逐个暴露——"send message to Bob" 的消息内容参数直到执行 `send(message_content)` 前才向用户追问；"call the first contact from the recent call" 则由系统先读通话记录自行解析出 contact_name。对比按指令词泛化的 prior work [26]，这直接解决了不完整/隐式指令两个失败模式。

### Explore/Select/Derive 的 prompt 构成（§3 重读补充）

- **屏幕表示先行**：Accessibility Service 抽层级布局 → 剪掉非交互且无语义的元素（如空容器）→ 映射成简化 HTML（clickable→`<button>`、editable→`<input>`、scrollable→`<scroll>`），每元素编唯一索引作为与 LLM 的交互句柄；token 平均省 84.6%。
- **Explore**（离线、与用户指令无关）：prompt = 屏幕表示 + "以函数调用格式枚举本屏子任务（名称/描述、参数名/描述、相关 UI 索引）"；靠 random explorer（随机 UI 动作遍历）+ user trace monitor（后台跟踪真实使用）预热；未探索到的屏幕执行期在线补。
- **Select**：prompt = i) 用户指令 + ii) 当前屏幕表示 + iii) 可用子任务列表（Explore 结果 ∪ 全局子任务——'Read_Screen'（读屏答问）与 'Finish'（收尾）对全部屏幕预定义）；LLM 选子任务并填参数，缺参时反问用户（交互式补全）。已学过的子任务在此处直接从记忆执行、跳过 Derive。
- **Derive**：prompt = i) 待执行子任务 + ii) 屏幕表示 + iii) 预定义原子动作集（click/input/scroll/long-click）；输出动作+目标索引；**页面切换或 LLM 明示完成**即返回 Select，直到选出 Finish。
- **双通道纠错的实现细节**：自检是规则式反馈生成器，盯两类错误——错误 UI 交互（"There is no UI with index i" / "The UI is not (clickable)"，动作执行失败即检出）与死循环（"There is no change in the screen" / "You have looped the same screens X times"，靠屏幕变化监控检出）；反馈串拼在下一条 prompt 尾部。HITL 修复经悬浮按钮进入，用户可回退屏幕后按三类失败分别修（增删子任务列表 / 改所选子任务与参数 / 演示式重教动作）；修复意图封装成 "User repaired how to: Search for a contact" 追加进下一条 prompt——**子任务级组织正是人机互相理解的关键**，否则 LLM 会重复犯错或重复用户已做的动作。
- **模型分工与外围**：Explore/Select/Derive 用 GPT-4-turbo（屏幕理解+多步推理），指令→高层任务翻译与参数 slot-filling 用 GPT-3.5-turbo（快且便宜）；App 选择靠爬 Google Play 描述入向量库、按指令取 top-3 推荐；回放中 scroll 类动作若无确定目标 UI，先探下一动作目标是否在屏、在则跳过中间全部滚动。

## 评估（要点）

- 完成率 82.7%（新任务），超 AutoDroid +8%、AppAgent +15.3%；
- 已学任务的**指令变体适配成功率 98.75%**；
- 回放路径：任务完成时间 −62.5%、LLM 查询成本 −68.8%（消融）；
- 23 人可用性研究：人工修复机制实际可用。

### 三数据集交叉对比完整数字（§7.2 Table 1：行=数据集，列=系统）

| 数据集（任务/App） | AutoDroid | AppAgent | MobileGPT 冷启 | MobileGPT 热启 |
|---|---|---|---|---|
| AutoDroid 数据集（91 任务/7 App） | 83.5% | 80.2% | 86.8% | 85.7% |
| AppAgent 数据集（14 任务/3 App） | 27.3% | 21.4% | 50.0% | 50.0% |
| MobileGPT 数据集（80 任务/8 App） | 68.8% | 60.5% | 82.5% | 82.5% |
| **总体（185 任务/18 App）** | **74.7%** | **67.4%** | **82.7%** | **82.16%** |

- 自建数据集：80 任务×8 App（Dialer/Telegram/Twitter/TripAdvisor/Gmail/To-Do/Uber Eats/YT Music）×每任务 2 条参数不同的指令=160 条；平均/最大步长 5.3/13，与 DroidTask（4.5/17）、AITW（5.5/14）同档。三系统足迹合计 237 个不同 app page（82/39/116）。
- 读表要点：MobileGPT 冷启在**三个数据集上全部第一**（AppAgent 数据集因含 YouTube/Spotify/Maps 等复杂 App 整体偏低）；AppAgent 系统垫底因其纯截图表示在 Gmail/Twitter/Telegram 等文本密集 App 上信息不足；热启比冷启仅多 1 次失败（185 任务口径 82.7%→82.16%）。
- 成本/时延（77 个三系统共同完成任务上）：热启时延相对 AutoDroid/AppAgent 分别 −87%/−90%（时价 GPT-4-Turbo $0.01、GPT-3.5 $0.003 每 1K token）；冷启介于两者之间。**62.5%/68.8% 的确切口径**：对比消融基线（同 prompt、无记忆的 Derive-only 传统结构）——Select 分解的冷启代价只有时延 +3.9%、成本 +0.6%，Telegram 冷启甚至净赚。
- 离线探索账单：每 App 探出 50 个 page、10-15 分钟，覆盖评测所需 page 的 89.65%（104/116），总成本 $10.78 一次性开销。

### 命中率、逐步准确率与端侧开销（§7.3-7.4 细读）

- 记忆命中率（动作直接从记忆取、不查 LLM 的比例）冷/热启：Dialer 35.9/95.8、Telegram 50.1/98.6、Twitter 31.7/80.1、TripAdvisor 29.1/89.3、Gmail 6.7/70.6、To-Do 27.8/92.6、Uber Eats 26.1/78.0、YT Music 18.0/87.2——Gmail 冷启仅 6.7%（子任务几乎不重叠），作者预期随子任务积累成本进一步下降〔V：原文用语 exponentially，未给曲线〕。
- 阶段准确率：Explore 96.4% / Select 96.2% / Derive 99.1% / slot-filling 99.5% / in-context 适配 100%；步级准确率冷启 95.5%、热启 99.8%（同 prompt 基线 92.4%）。
- In-context 适配占比：327 个原子动作中 53 个（16.2%）属性适配失败转 few-shot（示例=过去指令+屏幕表示缩略+正确输出，优先用用户修复过的版本防重犯），53 个全部适配成功。
- 跨任务纠错传播实例：Telegram 找联系人初学时反复滚屏，经 self-feedback 学会用搜索按钮后，**后续所有共享该子任务的任务直接走搜索**；Derive-only 基线则在同类任务上反复犯同一错误——纠错价值经子任务共享被放大。
- 端侧开销实测（Android Studio profiler）：任务期均功率 330.38 mW（CPU 237.05/内存 67.15/WLAN 26.18，占整机 11.78%）、内存均值 213 MB——计算大頭在服务器侧，端侧负担轻。

### 可用性研究的具体发现（§7.5 细读）

- 23 人（16 男 7 女，均龄 23.2±3.5，19-32 岁），每人 $12，两个 30 分钟 session，合规 IRB。
- Session 1（对照 Samsung Bixby 宏=PbD 与自定义基线；三条酒店/餐厅检索指令分别对应新任务/换参数重复/相似新任务）：7 分制评分——新任务 PbD 3.2 / 基线 4.4 / MobileGPT 4.7；**换参数重复 3.0 / 4.3 / 6.1**；相似新任务 3.0 / 4.3 / 5.7。Mann-Whitney U：新任务 (U=216.5, p=0.26) 不显著，重复 (U=24.0, p=4.8e-8) 与相似 (U=67.5, p=6.5e-6) 极显著——**记忆带来的可用性增益集中在重复/相似场景，全新任务上与无记忆基线打平**。偏好投票除 1 人外全给 MobileGPT；真实使用意愿 100% vs 基线 35% / PbD 30%。
- Session 2（注入覆盖三阶段的预定义错误，执行"改 Tom 的电话号"）：修复机制 SUS 64.6±16.9（"ok"档；作者归因于单任务内修满三阶段的难度+用户对 agent 犯错无经验）；必要性/有效性评分 4.7、4.8（满分 5）；**用户可容忍准确率门槛从无修复的 96% 降到有修复的 84%**——修复机制直接放宽了自动化的可用性前提。

## 批判性评估（Reviewer#2 视角）

1. **同一评测族污染问题与 AutoDroid 共担**：与 AutoDroid 同用 DroidTask/PixelHelp 系基准，GPT-4 对这些 how-to 文本的记忆污染无法排除——**两个系统的差距（8 个点）比绝对值更可信，但绝对值都要打折**；
2. **记忆的正确性维护是开环**：App 界面改版后旧记忆何时失效、失效子任务如何淘汰（记忆遗忘/版本化）没有机制——只有"直接适配失败回退学习"的被动兜底，长期运行的记忆腐化率未测；
3. **函数调用格式的表达力税**：子任务分解质量取决于 LLM 的一次性划分，分解粒度不当（过细/过粗）对后续共享与适配的影响无消融；
4. **成本模型只算 LLM 查询**：探索期的屏幕解析（截图/embedding）、记忆检索与维护的端侧开销未入账——"省 68.8%"是 API 账单视角。重读后补两个已量化的数：离线探索一次性 $10.78（8 App）、端侧任务期均功率仅 330.38 mW/内存 213 MB——端侧开销确已自证轻微，但**冷启探索期的时延（每 App 10-15 分钟）与在线 Explore 补探的成本仍未进对比表**。

## 与知识库关联

- **端侧记忆双作**：[autodroid-mobicom24.md](autodroid-mobicom24.md)（UTG 图记忆 + 蒸馏）↔ MobileGPT（函数调用式分层记忆 + 回放）——同题竞作，记忆表示粒度（图 vs 树/函数序列）是核心分叉；
- **缓存谱系呼应**：回放=查询级缓存命中（[semantic-caching-infocom26.md](semantic-caching-infocom26.md) 的工程化亲戚：子任务=可复用缓存对象，函数参数=查询参数化）；论文相关工作自认属 "caching LLM responses" 谱系并自称首个把它搬进任务自动化语境；
- **LLM 服务栈两端的缓存/调度双视角**：[llm-sched-optimal-sigmetrics25.md](llm-sched-optimal-sigmetrics25.md) 在服务器侧用批内混排+临期插队压**单次推理**的延迟与吞吐（供给侧：给定到达率 λ 扩可支撑上限），MobileGPT 在端侧用记忆复用**砍掉查询次数本身**（需求侧：warm-start 成本 −68.8%、把每任务多轮 E/S/D 循环压成 slot-filling 级，等效整形到达率）——同一"每次交互成本"指标的两端发力，机制正交可叠加（端侧缓存降 λ、服务侧调度抬容量界），两文互不引用；
- **LLM×端侧**：与 netllm/gencc 的"LLM 进网络决策"互为镜像（LLM 进端侧执行）。

## snowball 待读清单

- AppAgent（多模态 LLM 探索式自动化的另一代表，本文对照系）；
- AutoDroid 的 UTG 后续（作者群的 DroidTask 基准论文）；
- 语义记忆表示比较系：SkillLibraries / Voyager（游戏域的技能库记忆）；
- 记忆腐化与版本化：Web agent 领域的 site-change 适配工作。

## 实验扩展设计（挂 labs，E 级草案）

**E-MG1 记忆共享的压缩律**（stdlib 仿真）
- 假设 H5：N 个任务的三层记忆总条目数随共享子任务增长呈亚线性（~O(N^α)，α<1）；
- 方法：合成任务集（子任务复用率 ρ 可控），对比任务级存储 vs 子任务级共享的条目数与命中路径长度；扫 ρ 找共享收益翻转点；
- 判据：ρ<某阈值时共享收益（条目数差 <10%）不抵检索复杂度 → 界定分层记忆适用域。
**E-MG2 记忆腐化压力测试**（Android 模拟器，WSL2/本机）
- 固定 5 个 App 剧本，人工注入界面变更（改控件 id/层级/文案），测回放成功率随变更幅度的衰减曲线与"回退学习"的重学成本；
- 证伪点：若轻度变更即成功率 <50%，记忆系统需主动失效检测而非被动回退。
**E-MG3（远期）与 AutoDroid 记忆互换消融**：同一任务集上 UTG 图记忆 ↔ 函数调用记忆互换执行器，2×2 消融把"记忆表示"与"执行策略"的贡献分离——补上两边论文都没做的交叉实验。
