# 04 · 安全与合规（深研卡：水印 / 对抗鲁棒 / 红队 / 护栏 / 公平 / 隐私）

> **审收记录（主会话 glm-5.4，2026-11-28 06:3x）**：通过。全景表 42 行 = 视图 42 行（单元格级零差异）；arXiv 引用 25 条对 `_raw/c/04/` 原始响应全中，审收另现场重抓 8 个 abs 页（2411.07231/1707.04131/2404.01318/2007.13518/1902.07623/2511.08905/2310.10501/1810.01943）+ 欧盟委员会 AI Act 官方页 + GitHub API 4 仓（AsimovMac/asimov、brysef/rfml、Azure/PyRIT archived=true、microsoft/PyRIT ★5150 仍推送）落 `_raw/review/04/`，全中。锚 100 余处逐行读，更正：①头部计数：本地仓 39（39 有 slug + 3 无 slug）、DeepWiki 15 / repo-docs 18（原写 40/2、14/17）；②Annex I 过渡期至 2028-08-02（原写 2028-08-08）；③"归档日期"实为 pushed_at（REST 无 archived_at），四仓 11 处改"最后推送"；④行号锚 8 处：AdvBox README:4→:5、PyRIT README:7-8→:5-7、watermarks-remover vendor 清单 README:19→:24、Flower `secaggplus_mod.py` 路径补全、Presidio 锚 `llm-guard/README.md:57`→`docs/input_scanners/anonymize.md:51`（README 无 Presidio 字样）、SynthID bibtex 280-293→283-293、LLM Guard 输入侧"README:53-62 8+"→"README:57-71 15 个"；⑤无据数字三处：Torchattacks"74+ 攻击（README 徽章口径）"→包内实盘 38 模块/39 类；AIF360 表内"80+ 指标口径"仓内无此字样；"六个水印侧仓约 ★3400"→其余五个水印仓 ★3328；⑥Torchattacks"README:75 所指 AAAI 2021"该行是徽章链接且 README 无 AAAI 字样，改锚 README:13；⑦"view 第 18 列 license"→license 列（第 18 列是 graph）；错字"风险评 估"。本地仓 39 个 `git status --porcelain`：38 净，garak 的 `.understand-anything/`（11-08）与一条早先轮次删除的 payload 文件（目录 mtime 10-28）早于工人窗口。

> 核实日期 2026-11-28 · 素材：`research/_views/04.tsv`（42 行）／本地仓 39 个（39 有 slug + 3 无 slug 行）／DeepWiki 15 单元 + repo-docs 18 单元 + 既有单元 6 + NONE 3 · 标注：✅ 一手核实 ⚠️ 二手待核 ⚡ 推断

## 0. 结论速览（5 条以内，决策者 30 秒读完）

1. **C 族是"攻防对偶"结构**：红队↔护栏（漏洞清单当测试集）、水印↔去水印、DP 训练↔梯度攻击。成熟度两极：DP-SGD 与联邦学习已生产可用（Opacus/TF Privacy/Flower），MPC/同态加密开源栈断代（TF Encrypted 停更、无后继）。
2. **现象级规律**：去水印仓 watermarks-remover ★28959，超过六个水印工具星数之和——统计水印的"可移除性"是结构性弱点；合规价值重心应放在 C2PA 签名链+服务端闭源水印（SynthID 模式），而非可开源检测的 token 统计。
3. **对抗鲁棒的视觉线在收缩、事实标准已定型**：RobustBench+AutoAttack（"maintained simultaneously"，`auto-attack/README.md:22`）是鲁棒性论文的出口；三成攻击库停更（CleverHans/AdvBox/Torchattacks），LLM 时代风险主线已迁移到红队与护栏（garak ★10207 仍极活跃）。
4. **护栏层 2026 大洗牌**：Guardrails AI 宣布 2026-08-25 停托管推理转纯 pip（`README.md:23`）、LLM Guard/Rebuff archived、PyRIT 迁 microsoft/PyRIT——选护栏先看维护主体，NeMo Guardrails 是当前唯一全速维护的可编程护栏。
5. **勘误与合规**：ASIMOV/rfml 判清单含糊/疑似捏造（GitHub 检索 0 命中，弃用）；ShieldGemma 无官方代码仓（HF 模型+论文形态）。EU AI Act（Reg. 2024/1689）2026-08-02 起全面适用——六个子家族分别对应合成内容标识、GPAI 风险评估、鲁棒性、偏差监测、数据保护五类义务的证据链组件（时间线 EC 官方页核实，§9）。

## 1. 问题地图

C 族要回答的问题是：**当模型已经训出来、已经要上线或已发布给第三方时，怎么让它的产出与使用过程"可防、可测、可审计"**。六个子家族正好覆盖风险生命周期的六个环节：

- **水印（wm）**——产出侧身份标识：生成内容里嵌入统计指纹（谁生成的、是不是机器生成的），以及互补的"内容来源"元数据标准（C2PA）；与之共生的还有"去水印"攻防（watermarks-remover）。
- **对抗鲁棒（adv）**——模型侧最老的风险线：小扰动骗过分类器。视觉线（CleverHans/Foolbox/ART/RobustBench）与 NLP/LLM 线（TextAttack）工具形态不同但共享"攻击-防御-评测"三件套。
- **红队（red）**——上线前主动找漏洞：扫描器（garak）、自动化红队评测（HarmBench）、越狱基准（JailbreakBench）、提示注入评测（PromptInject）。
- **护栏（guard）**——运行时拦截：输入/输出扫描（LLM Guard）、可编程对话轨（NeMo Guardrails）、结构化校验（Guardrails AI）、模型盾（Llama Guard/ShieldGemma）、注入检测（Rebuff）、毒性分类（Detoxify）。
- **公平（fair）**——审计与矫正：度量（AIF360/fairlearn/Aequitas/LiFT）、可视化探索（What-If Tool/RAI Toolbox）。
- **隐私（priv）**——训练数据不出域：DP-SGD（Opacus/TF Privacy）、联邦学习（Flower/FATE/FedML）、远程数据科学（PySyft）、MPC 加密推理（TF Encrypted）。

**red 与 guard 是"体检 vs 免疫"的对偶**：garak/HarmBench 产出的漏洞清单就是护栏的测试集；**wm 与 C2PA 是"统计指纹 vs 元数据签名"的对偶**：前者随内容走（改写会衰减），后者随文件走（剥离即失效），watermarks-remover 恰好同时攻击这两层（`watermarks-remover/README.md:20-22` 把 A 层隐字符、B 层统计水印、Files 层 C2PA/EXIF/XMP 列为三类目标）。

与别的族的接口：① **adv/fair/guard 与 A 族（训练/对齐）**——对抗训练、公平约束都是训练期手段，护栏是推理期手段，二者互补；② **priv 与 E 族（分布式训练）**——Flower/FATE/FedML 的通信拓扑与训练栈同源；③ **guard/red 与 B 族（评测）**——HarmBench/JailbreakBench 本质是"安全维度的事实性评测"，与 03 卡的评测分层直接衔接；④ **全族与法规层**——EU AI Act 的高风险义务（日志、鲁棒性、文档）把六个子家族都变成合规证据链的组件（见 §7.x 与 §9）。

```mermaid
graph LR
  subgraph 产出侧
    WM[水印 wm] --> |对抗| REM[去水印 remover]
    C2PA[C2PA 来源标准] --> REM
  end
  subgraph 模型侧
    ADV[对抗鲁棒 adv] --> RED[红队 red]
    RED -->|漏洞清单当测试集| GUARD[护栏 guard]
  end
  subgraph 数据侧
    FAIR[公平 fair]
    PRIV[隐私 priv]
  end
  WM & ADV & RED & GUARD & FAIR & PRIV --> REG[法规映射<br/>EU AI Act 2024/1689]
```

### 全景表（42 行 = `_views/04.tsv` 行数）

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | 知识源 | 备注 |
|---|---|---|---|---|---|---|---|
| SynthID-Text | google-deepmind/synthid-text | 1260 | Apache-2.0 | 2026-11-18 | symlink | EXISTS（讲透google-deepmind/synthid-text） | DeepMind 生产水印 |
| Kirchenbauer 绿名单水印 | jwkirchenbauer/lm-watermarking | 712 | Apache-2.0 | 2025-09-17 | clone | TRUE_100 | LLM 水印开山 |
| iSeal | IntelliSys-Lab/iSeal | 7 | MIT | 2025-11-28 | clone | REPO_DOCS | AAAI 26 论文官方仓（加密指纹） |
| watermark-anything | facebookresearch/watermark-anything | 1133 | MIT | 2025-06-20 | clone | TRUE_100 | **已归档**（archived=1） |
| watermarks-remover | guillaumemeyer/watermarks-remover | 28959 | MIT | 2026-11-23 | clone | TRUE_100 | 本卡最高星：去水印应用 |
| C2PA 规范 | c2pa-org/specifications | 216 | CC-BY-4.0 | 2026-11-25 | clone | TRUE_100 | 内容来源标准，非代码库 |
| ART | Trusted-AI/adversarial-robustness-toolbox | 6331 | MIT | 2026-11-27 | clone | REPO_DOCS | 攻击+防御+毒化+抽头全栈 |
| Foolbox | bethgelab/foolbox | 2984 | MIT | 2025-12-03 | clone | TRUE_100 | 三后端攻击库 |
| CleverHans | cleverhans-lab/cleverhans | 6458 | MIT | 2024-04-10 | clone | TRUE_100 | 停更（2024-04 后零推送） |
| Torchattacks | Harry24k/adversarial-attacks-pytorch | 2188 | MIT | 2024-06-29 | clone | REPO_DOCS | PyTorch 攻击合集 |
| AdvBox | advboxes/AdvBox | 1405 | Apache-2.0 | 2023-02-15 | clone | REPO_DOCS | 百度系多后端，已停更 |
| TextAttack | QData/TextAttack | 3483 | MIT | 2026-08-15 | clone | REPO_DOCS | NLP 对抗+数据增强 |
| DeepRobust | DSE-MSU/DeepRobust | 1082 | MIT | 2025-06-26 | clone | REPO_DOCS | 图+图像攻防 |
| RobustBench | RobustBench/robustbench | 792 | 无（license=none） | 2026-04-14 | clone | REPO_DOCS | 鲁棒性事实标准 |
| AutoAttack | fra31/auto-attack | 754 | MIT | 2024-05-16 | clone | TRUE_100 | 标准评测攻击集成 |
| Garak | NVIDIA/garak | 10207 | Apache-2.0 | 2026-11-25 | symlink | EXISTS + 图谱 | LLM 漏洞扫描器 |
| PyRIT | Azure/PyRIT | 128 | MIT | 2026-03-25 | clone | REPO_DOCS | **已归档迁移** microsoft/PyRIT（view archived=1；最后推送 2026-03-25） |
| PromptInject | agencyenterprise/PromptInject | 532 | MIT | 2026-04-27 | clone | REPO_DOCS | 提示注入模块化评测 |
| HarmBench | centerforaisafety/HarmBench | 1131 | MIT | 2024-08-16 | clone | REPO_DOCS | 自动化红队标准评测 |
| JailbreakBench | JailbreakBench/jailbreakbench | 707 | MIT | 2025-04-04 | clone | REPO_DOCS | 越狱开放基准（NeurIPS 24 D&B） |
| ASIMOV | （无 slug） | 1982 | MIT | 2026-09-17 | none | NONE | 疑同名异物，见勘误 |
| rfml | （无 slug） | 200 | BSD-3-Clause | 2024-09-24 | none | NONE | 疑同名异物，见勘误 |
| NeMo Guardrails | NVIDIA-NeMo/Guardrails | 7589 | 无（license=none） | 2026-11-27 | clone | REPO_DOCS | 可编程护栏（对话轨） |
| Guardrails AI | guardrails-ai/guardrails | 7645 | Apache-2.0 | 2026-11-24 | clone | TRUE_100 | 结构化输出+校验护栏 |
| LLM Guard | protectai/llm-guard | 3223 | MIT | 2026-07-08 | clone | TRUE_100 | **已归档**；安全输入输出扫描 |
| Llama Guard；Prompt Guard | meta-llama/PurpleLlama | 4497 | 无（license=none） | 2026-11-20 | clone | REPO_DOCS | 模型盾+CyberSecEval 全家桶 |
| ShieldGemma | （无 slug；HF 模型 google/shieldgemma） | 31（HF likes） | gemma | 2024-09-06 | none | NONE | HF 模型卡非代码仓，见勘误 |
| Rebuff | protectai/rebuff | 1533 | Apache-2.0 | 2024-08-07 | clone | TRUE_100 | **已归档**；注入检测器 |
| Detoxify | unitaryai/detoxify | 1320 | Apache-2.0 | 2026-11-27 | clone | TRUE_100 | 毒性分类器 |
| AIF360 | Trusted-AI/AIF360 | 2886 | Apache-2.0 | 2026-06-15 | clone | REPO_DOCS | IBM 公平全栈 |
| Fairlearn | fairlearn/fairlearn | 2312 | MIT | 2026-11-27 | clone | TRUE_100 | 微软公平工具箱 |
| What-If Tool | PAIR-code/what-if-tool | 1029 | Apache-2.0 | 2026-09-21 | clone | REPO_DOCS | 反事实可视化（已并入 WIT 停线） |
| Aequitas | dssg/aequitas | 780 | MIT | 2026-05-12 | clone | TRUE_100 | 偏差审计工具包 |
| LiFT | linkedin/LiFT | 174 | BSD-2-Clause | 2025-12-19 | clone | REPO_DOCS | Scala/Spark 规模化公平度量 |
| Responsible AI Toolbox | microsoft/responsible-ai-toolbox | 1862 | MIT | 2026-11-26 | symlink | EXISTS（讲透microsoft/responsible-ai-toolbox） | RAI 仪表盘全家桶 |
| Opacus | meta-pytorch/opacus | 1972 | Apache-2.0 | 2026-09-24 | symlink | EXISTS_OLD（讲透opacus） | renamed_from=pytorch/opacus |
| TensorFlow Privacy | tensorflow/privacy | 2042 | Apache-2.0 | 2026-11-18 | clone | TRUE_100 | DP-SGD 原实现 |
| Flower | flwrlabs/flower | 7226 | Apache-2.0 | 2026-11-27 | symlink | EXISTS_OLD（讲透flower） | renamed_from=adap/flower |
| FATE | FederatedAI/FATE | 6111 | Apache-2.0 | 2026-11-26 | clone | REPO_DOCS | 工业级联邦学习 |
| FedML | FedML-AI/FedML | 4069 | Apache-2.0 | 2026-11-12 | clone | REPO_DOCS | 联邦+跨云调度 |
| PySyft | OpenMined/PySyft | 10064 | Apache-2.0 | 2026-11-26 | clone | EXISTS（讲透AI-10K/OpenMined__PySyft） | 远程数据科学 |
| TF Encrypted | tf-encrypted/tf-encrypted | 1240 | Apache-2.0 | 2024-09-25 | clone | TRUE_100 | MPC 加密 ML，停更 |

## 2. 水印（wm，6 行）

### 2.1.1 方法谱系

LLM 文本水印的开山是 Kirchenbauer 等《A Watermark for Large Language Models》（arXiv **2301.10226**，✅ abs 核实：Kirchenbauer, John, 2023）：解码时用上一 token 的哈希做随机种子，从词表里划一个"绿名单"（比例 γ），生成偏向绿名单，检测时数绿 token 的 z 分数。本地仓锚：`watermark_processor.py:73`（`greenlist_size = int(self.vocab_size * self.gamma)`）、`watermark_processor.py:153`（`_compute_z_score`）。该团队同年追问鲁棒性的《On the Reliability of Watermarks for LLMs》（arXiv **2306.04634**，✅ Kirchenbauer, John，2023；README:13 亦自链接）。工业级收敛是 Google DeepMind 的 **SynthID-Text**（Dathathri 等，*Nature* 634(8035):818-823，2024-10-01，DOI 10.1038/s41586-024-08025-4，✅ 仓 README:286-293 bibtex 一手）——把"绿/红列表"换成**锦标赛采样**（每步随机把词表分组成锦标赛、由密钥决定胜者），`synthid_mixin.py:28` 注明 `ngram_len: 5` 对应论文 H=4 上下文窗，`synthid_mixin.py:79` 挂 `SynthIDLogitsProcessor` 进 HF 生成管线；检测端配贝叶斯/均值两个 detector（README:330-331）。图像侧的代表作是 **Tree-Ring**（arXiv **2305.20030**，✅ Wen, Yuxin, 2023）：把指纹写进初始噪声的傅里叶低频再反变换，扩散模型采样时"树轮"状扩散到全图。Meta 的 **Watermark Anything**（arXiv **2411.07231**，✅ Sander, Tom，ICLR 2025）解决**局部化**水印：分割式编码器把消息嵌入图像区域、被裁剪/编辑后仍可定位读取（README:3-4 自述，`README.md:283-286` bibtex）。归属验证的加密化新支是 **iSeal**（arXiv **2511.08905**，✅ Xiong, Zixun，仓自述 AAAI 26）：密钥适配器密码 + 轻量微调 + 单样本遗忘（`README.md:3` 官方仓自述）。与统计水印互补的**内容来源层**是 **C2PA**（Coalition for Content Provenance and Authenticity）：规范在 c2pa.org 与 spec.c2pa.org 发布，GitHub 侧 `c2pa-org/specifications` 只是文档站组装仓（README:1-4：Antora playbook + 生成站点），参考实现 c2pa-rs 在 **contentauth** org 下（✅ ls-remote 核实存在；`watermarks-remover/README.md:1134` 亦引用 contentauth/c2pa-rs 的 c2patool）。

### 2.1.2 工具横评

| 工具 | 机制 | 成本/成熟度 | 许可 | 维护 | 本地 |
|---|---|---|---|---|---|
| lm-watermarking | 绿名单偏置+z 检验 | 研究参考实现；最后提交 2025-09-17 | Apache-2.0 | 低频（✅ git log 一手） | clone，TRUE_100 |
| SynthID-Text | 锦标赛采样+贝叶斯检测 | 生产级（⚠️ DeepMind 已在 Gemini 线上部署系产业常识，仓内未自述）；README:5 自述本仓为"参考实现、非生产用途" | Apache-2.0 | 活跃（2026-11-18） | symlink，EXISTS |
| watermark-anything | 局部化区域水印（图像） | Meta 出品+SA-1B 训练权重 MIT 发布（README:21）；**仓已归档** | MIT | archived | clone，TRUE_100 |
| iSeal | 密钥适配器密码+遗忘 | 学术原型（★7）；AAAI 26 | MIT | 新（2025-11-28） | clone，REPO_DOCS |
| watermarks-remover | 反向：三层剥离 | ★28959 本卡最高，v0.7.0 | MIT | 极活跃（2026-11-23） | clone，TRUE_100 |
| C2PA specifications | 元数据规范（非代码） | 标准文档；实现另在 contentauth/c2pa-rs | CC-BY-4.0 | 活跃（2026-11-25） | clone，TRUE_100 |

技术对比：**绿名单/锦标赛都是"采样时改分布"**，检测零训练（数统计量），代价是对无水印模型有误检率、且低熵文本（代码、翻译）信号弱；**iSeal 反其道**走"改权重不改采样"，用加密指纹换更强归属证明，但要动模型本体（适配器微调）。**C2PA 是签名不是水印**：不依赖统计检测、可携带完整编辑链，但元数据可被硬剥离——`watermarks-remover/README.md:1134` 明确区分"Hard-bound C2PA/EXIF/XMP"与"Soft-bound/pixel marks"两类目标并给出各自工具。watermarks-remover 的三层清单（`README.md:20-22`：A 隐字符/Unicode、B 统计 token 水印走"agent 改写"、Files 层 C2PA/EXIF/XMP 覆盖 PNG…MP4 共 20+ 格式）本身就是这个子家族最完整的攻面地图。

### 2.1.3 批判

① **水印的可移除性是现象级规律**：watermarks-remover 以 ★28959 压倒全部加水印工具之和（其余五个水印仓合计约 ★3328——审收更正：原写"六个…约 ★3400"），且它对统计水印 B 层的对策不是解码而是**改写**（README:21 "Agent rewrite + optional rewrite_text.py hook"）——这正击中统计水印的死穴：任何"保留语义的 paraphrase"都让 token 级指纹失效；2023 年多篇破解工作（⚠️ 综述性共识，未逐篇核实）已证明低熵场景检测力骤降。② **误检与生态成本**：绿名单检测对人类文本有假阳性，规模部署会把"谁证明谁生成"倒置成举证困境；SynthID-Text 论文之所以要做贝叶斯 detector，就是要压这个误检率（README:330 引 `detector_bayesian.py`）。③ **C2PA 的"自愿性悖论"**：标准解决"来源可验证"不解决"来源必须保留"——剥离元数据既不违法也不困难，Files 层剥离工具与签名工具同样开源；真正难剥离的像素级水印（Tree-Ring 一系）又面临扩散模型换代即失效的窗口。④ **iSeal 类加密指纹的验证闭环要可信第三方持密钥**，在开放模型发布场景里谁当登记处没有答案。反例视角：**水印成功上线的判据不是"不可破"而是"破的代价高于重写"**——SynthID 靠 Gemini 的闭源服务端部署做到这一点，开权重模型的水印（lm-watermarking/iSeal）天然把检测器也开源给攻击者。

### 2.1.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| 闭源 API 服务的输出标识 | SynthID-Text 式锦标赛采样 | 服务端持钥、误检低、检测器可不公开 |
| 开权重模型的归属证明（防白嫖微调） | iSeal 类加密指纹 | 权重级指纹比 token 统计更难洗掉 |
| 生成图像版权追踪 | watermark-anything（局部化）+ C2PA 双层 | 裁剪存活 + 法律链可审计 |
| 只需"是否 AI 生成"粗判 | 绿名单 z 检验（lm-watermarking） | 零训练、一小时接入 |
| 内容平台合规审计 | C2PA（c2patool） | 行业标准、验证器生态成熟 |
| ⚠️ 红线 | 不要用"加完水印就算合规" | 改写/剥离工具链已产品化（★28959） |

## 3. 对抗鲁棒（adv，9 行）

### 3.1.1 方法谱系

视觉线起点是 Goodfellow/Papernot 的 FGSM 一代：**CleverHans** 的论文形态是《Technical Report on the CleverHans v2.1.0 Adversarial Examples Library》（arXiv **1610.00768**，✅ Papernot, Nicolas, 2016/2018），README:6 自述定位"benchmark machine learning systems' vulnerability to adversarial examples"。工具箱成熟期：**Foolbox**（arXiv **1707.04131**，✅ Rauber, Jonas, 2017；Foolbox 3.0 另有 JOSS 论文 DOI 10.21105/joss.02607，`README.rst:77` 双引用一手）、百度 **AdvBox**（README:5 "Advbox Family ... of Baidu Open Source"，多后端+零代码 CLI）、PyTorch 轻量合集 **Torchattacks**（`README.md:13` 自述 "PyTorch library that provides adversarial attacks"；审收更正：原锚 README:75 是徽章链接行、README 全文无 AAAI 字样）、IBM 系全栈 **ART**（`README.md:33`：Evasion/Poisoning/Extraction/Inference 四类威胁全覆盖）与图+图像的 **DeepRobust**（`README.md:28` "PyTorch adversarial library for attack and defense methods on images and graphs"，AAAI 2021）。评测标准化是关键转折：**AutoAttack**（arXiv **2003.01690**，✅ Croce, Francesco, 2020）用 APGD-CE/APGD-T/FAB-T/Square 四个免参攻击的集成给"可靠鲁棒性评测"定标；**RobustBench**（arXiv **2010.09670**，✅ Croce, Francesco, NeurIPS 2021 D&B Track）把 AutoAttack 定为标准评测器、维护 Linf/L2/corruptions 三个排行榜（`README.md:6` leaderboard 链接、`:12-14` 三榜截图）与 Model Zoo——`auto-attack/README.md:22` 明说"AutoAttack is used as standard evaluation in the new benchmark RobustBench... maintained simultaneously"。NLP/LLM 线的分野在**离散空间**：**TextAttack**（arXiv **2005.05909**，✅ Morris, John X., 2020）把攻击分解为 目标函数×约束×变换×搜索 四组件（`README.md:38` "Research and develop different NLP adversarial attacks using the framework and library of components"），攻击对象从词级扰动延伸到数据增强与训练。同代还有 PyTorch 官方系 **AdverTorch**（arXiv **1902.07623**，✅ arXiv API 标题核实：advertorch v0.1: An Adversarial Robustness Toolbox based on PyTorch，Ding, Gavin Weiguang——不在本卡视图内，见 §8 缺口）。工具设计哲学由此分三条路：**ART** 走"企业单仓全栈"，把各类后端（TF/PyTorch/Keras/Scikit 等）的接口差异抹平成一个 estimator 抽象，代价是抽象层让最新攻击的复现总比专用库慢半拍；**Foolbox/Torchattacks** 走"攻击实现保真"，Foolbox 的 APGD/FAB/Square 与 AutoAttack 官方实现同源、以数学正确性著称，Torchattacks 主打一行式 API（`model(x)` 换成 `atk(x, y)` 的教程级易用），换取的是攻击新度不足；**RobustBench** 干脆不做攻击库，只做"评测协议+榜单+模型库"三件事，把"谁是最鲁棒模型"的争论收拢到统一口径。这个分工格局 2020 年后基本冻结，认证鲁棒性、扩散模型鲁棒性等新方向大多另起新仓而不进这几个箱子（⚡ 由仓库年代与推送节奏推断）。

### 3.1.2 工具横评

| 工具 | 框架 | 攻/防/评 | 许可 | 维护（view pushed_at） | 本地 |
|---|---|---|---|---|---|
| ART | TF/PyTorch/Keras/Scikit 等 | 攻+防+毒化+模型抽头 | MIT | 活跃 2026-11-27 | clone，REPO_DOCS |
| CleverHans | TF/PyTorch | 攻+防+基准 | MIT | 停更 2024-04-10 | clone，TRUE_100 |
| Foolbox | PyTorch/TF/JAX 三后端 | 攻（含可靠的 AutoAttack 封装） | MIT | 慢维护 2025-12-03 | clone，TRUE_100 |
| Torchattacks | PyTorch | 攻（包内 38 个攻击模块文件/39 个攻击类，审收盘点；原写"74+，README 徽章口径"无据，README 不含攻击数） | MIT | 停更 2024-06-29 | clone，REPO_DOCS |
| AdvBox | Paddle/PyTorch/Caffe2/MXNet/Keras/TF | 攻+基准+CLI | Apache-2.0 | 停更 2023-02-15 | clone，REPO_DOCS |
| TextAttack | HuggingFace 生态 | NLP 攻+数据增强+训练 | MIT | 活跃 2026-08-15 | clone，REPO_DOCS |
| DeepRobust | PyTorch | 图+图像攻防 | MIT | 慢 2025-06-26 | clone，REPO_DOCS |
| RobustBench | PyTorch | 评测基准+Model Zoo | MIT（`LICENSE:1` 明示；⚠️ view license=none 系许可识别缺失，见 §8） | 2026-04-14 | clone，REPO_DOCS |
| AutoAttack | PyTorch | 标准评测攻击 | MIT | 2024-05-16（方法已冻结） | clone，TRUE_100 |

视觉/NLP 分野的技术根源：视觉扰动是 **ℓp 球内连续优化**（PGD/APGD/Square 都是连续投影），NLP 扰动是**离散组合搜索**（词替换要过语言模型困惑度/USE 相似度约束），所以 TextAttack 的四组件抽象在视觉库里没有对应物；而 ART 是唯一横跨两者的通用框架（文本攻击亦有实现），代价是深度不如专用库。**RobustBench 的事实标准地位**：它是论文报告鲁棒精度的事实出口（三榜+预训练 Model Zoo），AutoAttack 与之共生维护（`auto-attack/README.md:22`）；2026-04 仍有推送（view pushed_at），但 ⚠️ 榜单新增数据集节奏近年明显放缓（⚡ 由本地深度 1 克隆最后提交 2025-03-31 与 view 推送时间差推断，未逐 commit 核对）。

### 3.1.3 批判

① **"鲁棒精度"被 ℓp 基准窄化**：RobustBench 三榜只覆盖 CIFAR-10/100、ImageNet 等少数数据集的 Linf/L2/corruptions；真实分布偏移（-common corruptions 之外的自然偏移）上 SOTA 防御的泛化常被高估，这是社区反复自我批评的点（⚠️ 共识性论述）。② **攻击-防御军备竞赛的"防不住"结论**：CleverHans 停更本身就是信号——第一代"梯度掩蔽"式防御（Thermometer 等）被 Adaptive Attack 一一击穿，迫使评测规范升级为 AutoAttack 的免参集成；但这只解决"评测可信"，没解决"防御可行"，ℓp 防御的理论上界至今远低于干净精度。③ **LLM 时代"对抗样本"概念的迁移错位**：TextAttack 的词级扰动对齐的是分类/Entailment 模型；对生成式 LLM，等价风险已迁移为越狱/提示注入（→§4 红队），本子家族的工具对后者几乎无覆盖——把 adv 工具直接拿去"测 LLM 鲁棒性"是类别错误。④ **负结果视角**：AdvBox/DeepRobust 多后端宽覆盖的代价是每个后端都浅，DeepRobust 图侧引用（rusty1s/pytorch_geometric，README:3）暴露其维护半径大于团队能力；2023 年后新建视觉攻击库基本停更，市场已收敛到 ART（工程全栈）+Foolbox（研究复现）+RobustBench（评测出口）三件套。

### 3.1.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| 企业红队做 ML 安全面测评（含毒化/抽头） | ART | 四类威胁唯一全覆盖，活跃维护 |
| 论文复现/新攻击实现 | Foolbox（+AutoAttack 集成） | 三后端、API 稳、评测可信 |
| 报告可比较的鲁棒精度 | RobustBench 榜 + AutoAttack 评测 | 事实标准，防"自适应攻击打脸" |
| NLP 分类模型鲁棒性/数据增强 | TextAttack | 四组件抽象+HF 生态 |
| 图神经网络攻防 | DeepRobust | 图+图像双线，但注意慢维护 |
| 新项目起步 | ⚠️ 不要选 CleverHans/AdvBox | 停更，只作历史参照 |

## 4. 红队（red，7 行）

### 4.1.1 方法谱系

LLM 红队的谱系从"提示级攻击度量"到"扫描器"再到"标准化基准"三步走：① **PromptInject**（NeurIPS 2022 ML Safety Workshop 最佳论文，仓 README:7 自述"we investigate two types of attacks -- goal hijacking and prompt leaking"）最早把提示注入拆成目标劫持/提示泄漏两类、用 mask-based 迭代组合给出定量鲁棒性分数；② **garak**（arXiv **2406.11036**，✅ Derczynski, Leon, 2024）把红队工程化为**扫描器**形态——README:5 自述"probes for hallucination, data leakage, prompt injection, misinformation, toxicity generation, jailbreaks, and many other weaknesses"，本地仓实测 probes 目录 45 个模块文件、detectors 32 个（✅ 2026-11-28 盘点，含 base.py），自比"LLM 界的 nmap/Metasploit"（README:5）；③ 标准化基准：**HarmBench**（arXiv **2402.04249**，✅ Mazeika, Mantas, ICML 2024）给出"红队方法×防御×恶意行为"的标准评测（README:46：初始发布即含 33 个 LLM、18 种红队方法），**JailbreakBench**（arXiv **2404.01318**，✅ Chao, Patrick, NeurIPS 2024 D&B Track）提供 100 条 JBB-Behaviors 行为集+排行榜+越狱工件库（README:20 论文链接、README:127 数据来源：AdvBench/Trojan 竞赛/HarmBench/Persona 调制）。微软 **PyRIT** 是大厂入场作：定位"security professionals 主动识别生成式 AI 风险"的编排框架（README:5-7）——但 ⚠️ **Azure/PyRIT 已归档并迁往 microsoft/PyRIT（最后推送 2026-03-25；API archived=true，新家 ★5150、2026-11-27 仍推送——审收核实），README 顶部横幅声明"PyRIT has moved! Please see github.com/microsoft/PyRIT"**（README:9-10，✅ 2026-11-28 核实；microsoft/PyRIT 经 ls-remote 确认存在，HEAD=0f5dd52）。攻击生成方法自身的谱系演进同样关键：手工模板（PromptInject 的 mask 迭代组合）之后，**PAIR**（arXiv **2310.08419**，✅ Chao, Patrick, 2023，《Jailbreaking Black Box Large Language Models in Twenty Queries》）把越狱变成"攻击者 LLM 与目标 LLM 的迭代对话优化"，黑盒二十次查询量级即成——这一范式（LLM 攻 LLM）是 garak 探测器、HarmBench 自动红队方法与 PyRIT 编排器的共同技术底座；JailbreakBench 再把各方法的产物工件化存档（README:64 展示按 PAIR×vicuna 读取越狱工件），完成"攻击→基准→排行榜"的闭环。原清单另两个条目 **ASIMOV** 与 **rfml** 均未能核实（见 4.1.3④ 与 §8 勘误）。

### 4.1.2 工具横评

| 工具 | 形态 | 探测/攻击项 | 可否运行时护栏 | 维护 | 本地 |
|---|---|---|---|---|---|
| garak | 扫描器 CLI | 幻觉/数据泄漏/提示注入/错误信息/毒性/越狱等 44+ 类 probe（✅ 盘点） | 否（离线评估） | 活跃（NVIDIA，2026-11-25） | symlink+图谱 |
| PyRIT | 攻击编排框架 | 多轮对抗 AI 攻击、自动评分、orchestrator 编排 | 否 | **已归档迁移 microsoft/PyRIT**（最后推送 2026-03-25） | clone，REPO_DOCS |
| PromptInject | 评测框架 | goal hijacking/prompt leaking 两类（GPT-3 时代） | 否 | 低频（2026-04-27） | clone，REPO_DOCS |
| HarmBench | 基准+数据集 | 标准/上下文/多模态三类恶意行为+配套分类器三件套（README:117-119） | 否（评测） | 停滞（2024-08-16） | clone，REPO_DOCS |
| JailbreakBench | 基准+排行榜+工件库 | 100 behaviors、越狱 prompt 存档、防御（SmoothLLM/困惑度过滤，README:212-213） | 否 | 慢（2025-04-04） | clone，REPO_DOCS |

能力矩阵的判读：garak 是唯一**产品化扫描器**（可挂任意 LLM API 当"渗透测试"跑，probe/detector 分离架构支持插件扩展，图谱在 `/usr-data/data2/repos/agent-repos/NVIDIA/garak/.understand-anything/knowledge-graph.json`）；PyRIT 强在**多轮对抗编排**（攻击者 LLM+目标 LLM 的自动化对抗回放）而非 probe 数量；HarmBench/JailbreakBench 是**学术对标基准**——发论文报 HarmBench 攻击成功率、看 JailbreakBench 排行榜是 2024-2026 的标准姿势。五者都不能当运行时护栏用：红队工具产出的是"漏洞报告"，拦截要靠 guard 子家族（§5）。另外注意**时间维度的错配**：扫描器（garak）随上游 probe 持续更新，基准（HarmBench 2024-08 后冻结）则静止——用冻结基准证明"今年的新攻击/新模型"结论时要检查行为集是否已被训练数据污染。选型时还应把"能否进 CI"计入成本：garak 可命令行化、按 probe 拆分跑，基准类工具则一次性人工评估，二者的运营节奏完全不同。

### 4.1.3 批判

① **基准污染与饱和**：JBB-Behaviors 只有 100 条、且明说"not a superset"（README:133），攻击方法过拟合行为集的风险高；HarmBench 初始 18 方法到 2024-08 后仓库几乎冻结，新攻击无入口。② **"越狱成功率"的评测陷阱**：判定越狱靠 judge 模型（HarmBench 的分类器/JailbreakBench 的 LLM judge），judge 自身有假阴/假阳；对长输出的判分不稳是社区公认痛点（⚠️ 共识性论述）。③ **红队的"测试≠安全"**：garak 全绿不等于安全——probe 列表是已知漏洞模式的外推，零日提示注入不在其上；把扫描器当合规证据（"我们跑过 garak"）是典型的安全剧场。④ **ASIMOV/rfml 核查结论（必答③）**：原清单"JailbreakBench / ASIMOV 越狱评测集 2026 新"与"rfml / 多模态红队工具"两个条目，GitHub 仓库搜索 `asimov jailbreak`、`ASIMOV LLM jailbreak evaluation`、`rfml red team` 均为 **total_count=0**（✅ 2026-11-28，原始响应在 `_raw/c/04/gh-search-*.json`）；A 阶段 W1 命中的 AsimovMac/asimov（★1982，MIT）是 macOS Time Machine 排除工具、brysef/rfml（★200，BSD-3）是射频机器学习库，均为**同名异物**——按"核不中就弃用"处理，两行在全景表保留（无 slug 行如实呈现），内容层面判为**清单含糊/疑似捏造条目**。

### 4.1.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| 上线前给自研 LLM 应用做漏洞扫描 | garak | 44+ probe 一键跑、报告结构化、NVIDIA 维护 |
| 自动化多轮对抗压力测试 | microsoft/PyRIT（新家） | 编排+评分闭环；⚠️ 别用已归档的 Azure/PyRIT |
| 学术论文报攻击/防御效果 | HarmBench + JailbreakBench | 双基准是审稿默认期待 |
| 提示级注入快速自检 | PromptInject（GPT-3 时代方法，迁移需改 prompt 模板） | 轻量、两类攻击定义清晰 |
| ⚠️ 红线 | 红队结果不能直接当护栏 | 扫描器离线、基准冻结，运行时拦截见 §5 |

## 5. 护栏（guard，7 行）

### 5.1.1 方法谱系

护栏谱系按"拦截机制"分三代：① **判别器/分类器时代**——Detoxify（Jigsaw 毒性三赛事模型，README:44 "Trained models & code to predict toxic comments on 3 Jigsaw challenges"）用训练好的毒性分类器做输出过滤；② **LLM 盾时代**——Meta **Llama Guard**（arXiv **2312.06674**，✅ Inan, Hakan, 2023）把内容安全策略写成 prompt、用 7B 级 LLM 对"输入/输出对"做分类， PurpleLlama 仓内 README:37-41 列出 Llama Guard/2/3-8B/3-1B/3-11B-vision 全家族、README:42 另列 **Prompt Guard**（专攻注入攻击，README:62）；Google **ShieldGemma**（arXiv **2407.21772**，✅ Zeng, Wenjun, 2024，题名"ShieldGemma: Generative AI Content Moderation Based on Gemma"）同思路基于 Gemma2；③ **可编程护栏时代**——NVIDIA **NeMo Guardrails**（arXiv **2310.10501**，✅ Rebedea, Traian, EMNLP 2023 Demo）用 Colang 语言写对话轨：README:16 自述"programmable safety and security controls to LLM and agentic applications... input and output checks; RAG systems filter retrieved content"；**Guardrails AI** 走"结构化输出+校验器生态"（README:40 "Guardrails Hub is a collection of pre-built measures of specific types of risks (called 'validators')"）；**LLM Guard** 是 protectai 的输入/输出双向扫描器（README:53 起 Prompt scanners 清单：Anonymize/BanCode/BanCompetitors/BanSubstrings/BanTopics/Code…）；**Rebuff** 用"多层防御"检测提示注入（README:16-18 "Self-hardening prompt injection detector... multi-layered defense"）。从部署视角看，护栏真正的分型标准是**拦截点**：输入前（LLM Guard 的 prompt scanner 流、Prompt Guard 两分类）、生成流程中（NeMo Guardrails 的 Colang 轨在每次工具调用/检索前同步介入，这是唯一能拦"行动"而非"文本"的）、输出后（输出 scanner 与 Detoxify 毒性判定、Guardrails AI 的结构化校验+re-ask 自愈）；盾模型（Llama Guard/ShieldGemma）则可同时吃输入与输出对（Llama Guard 论文即按 prompt/response 对分类，arXiv 2312.06674 ✅）。三层可叠加，但每层都加延迟与误拦率，工程上通常"规则层兜底+盾模型抽查+轨控敏感动作"混搭。⚠️ 维护状态剧变：**Guardrails AI 宣布 2026-08-25 起停掉托管远端推理、校验器改标准 PyPI 包**（README:23，[July 6, 2026] 官方公告，✅ 一手）；**LLM Guard 与 Rebuff 均 archived**（view archived=1；最后推送 2026-07-08 / 2024-08-07）。

### 5.1.2 工具横评

| 工具 | 机制 | 探测/拦截项 | 运行时护栏 | 许可 | 维护 | 本地 |
|---|---|---|---|---|---|---|
| NeMo Guardrails | Colang 对话轨+动作白名单 | 主题轨/事实轨/注入防护/工具调用审批 | **是**（同步拦截） | 无 SPDX（view license=none） | 极活跃 2026-11-27 | clone，REPO_DOCS |
| Guardrails AI | 结构化输出 Guard+Hub 校验器 | 输出格式/毒性/事实性/reask 自愈 | **是** | Apache-2.0 | 活跃但转型中（README:23） | clone，TRUE_100 |
| LLM Guard | 输入/输出 scanner 流水线 | 匿名化/禁词/代码/毒性/注入/语言/秘密（README:57-71 输入侧 15 个） | **是** | MIT | **archived**（最后推送 2026-07-08） | clone，TRUE_100 |
| PurpleLlama（Llama Guard/Prompt Guard） | LLM 盾模型 | 安全政策分类（Harm 分类Taxonomy）/注入两分类 | 是（自托管推理） | Llama 3 Community License | 活跃 2026-11-20 | clone，REPO_DOCS |
| ShieldGemma | LLM 盾模型（Gemma2 系） | 政策违规四类 yes/no | 是（HF 推理） | gemma | 模型卡 2024-09-06 后未更新 | 无本地（HF 模型） |
| Rebuff | 多层注入检测 | 提示注入 | 是 | Apache-2.0 | **archived**（最后推送 2024-08-07） | clone，TRUE_100 |
| Detoxify | 判别毒性分类器 | 毒性（Jigsaw 三赛事） | 是（最轻量） | Apache-2.0 | 活跃 2026-11-27 | clone，TRUE_100 |

能力矩阵判读（必答③的护栏侧）：**"探测项类别 × 拦截位置"**——LLM Guard 覆盖面最全（输入+输出+匿名化 PII 脱敏，等于内嵌了一个轻量 Presidio 功能位）；NeMo Guardrails 独有**对话流程级**控制（能拦截"不该调的工具调用"，README:16 明确含 agentic actions 与 RAG 过滤）；Guardrails AI 独有**结构化输出修复**（校验失败自动 re-ask）；盾模型（Llama Guard/ShieldGemma）优势是策略可由 prompt 改写、无需训练新分类器，代价是推理成本与延迟。**ShieldGemma 核查结论**：GitHub 搜 shieldgemma 共 17 仓、无一为 Google 官方代码仓（首位是 guardrails-ai/shieldgemma-2b 校验器包装，✅ `_raw/c/04/gh-search-shieldgemma.json`，2026-11-28）——它**没有独立官方代码仓**，发布形态就是 HF 模型卡（google/shieldgemma，view：kind=hf，downloads=8742，gemma license）+论文，视图的"无 slug 行"处置正确。

### 5.1.3 批判

① **护栏自身成为攻击面**：注入检测器（Rebuff）先于被保护对象 archived（最后推送 2024-08-07），"self-hardening"承诺（README:16）没有兑现为长期维护；LLM Guard 的 archived（最后推送 2026-07-08）同样留下企业依赖悬空——选护栏先看维护方是谁。② **Guardrails AI 的商业模式回摆**：托管远端推理 2026-08-25 停服（README:23）说明"护栏即服务"的溢价故事讲不动，回落到普通 PyPI 包——护栏正从产品退回基础设施件。③ **盾模型的评测循环缺口**：Llama Guard 类模型的安全政策分类准确率依赖 benchmark（→HarmBench/JailbreakBench），但盾模型自己也会被越狱（LLM 盾对 LLM 攻击者是同构对抗），多层护栏（盾+规则+轨）是工程上的无奈而非理论保证；盾模型还有**政策版本漂移**问题——PurpleLlama 仓内 Llama Guard 已出到 3-11B-vision 多代（README:37-41），下游应用若不跟着换版本，政策分类口径就悄悄过时。因此护栏选型的隐性指标是**策略可维护性**：政策写成配置还是烧进权重，决定了未来改口径的成本差一个数量级。④ 反例视角：**Detoxify 式毒性分类器在 LLM 时代偏"误伤型"**——Jigsaw 时代训练的判别器对新式隐性毒性（emoji、谐音、多语言混合）召回骤降，但它反而因够轻（毫秒级、无 LLM 依赖）仍是线上高 QPS 场景的实用件——**护栏不是越聪明越好，延迟预算决定分层**。

### 5.1.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| Agent/RAG 应用的全链路安全控制 | NeMo Guardrails | 唯一能管工具调用审批+RAG 证据过滤，NVIDIA 长期维护 |
| 结构化输出（JSON schema/字段校验）+自动修复 | Guardrails AI | re-ask 自愈；⚠️ 注意 2026-08 转型后用 pip 校验器 |
| 高 QPS 输入输出双向扫描+PII 匿名化 | LLM Guard（fork 自持）⚠️ 已 archived | 功能最全；须接手维护或换 fork |
| 内容安全政策分类（自托管、可改政策） | Llama Guard 3 / ShieldGemma | 政策即 prompt，改政策不重训 |
| 轻量毒性过滤（毫秒预算） | Detoxify | 非 LLM 依赖、三赛事预训练 |
| ⚠️ 红线 | 单层护栏≠安全 | 红队扫描（§4）+护栏+日志审计三层缺一不可 |

## 6. 公平（fair，6 行）

### 6.1.1 方法谱系

公平工具箱的理论底座是 2016-2018 年的一组结果：公平性定义不可同时满足（impossibility 结果），于是工具化的核心问题变成"**一个箱子覆盖多少种定义**"。IBM **AIF360**（arXiv **1810.01943**，✅ Bellamy, Rachel K. E., 2018）是第一代全家桶：README:12-14 自述三件套——数据集/模型偏差度量+度量解释器+偏差缓解算法，Python 与 R 双发行。微软 **fairlearn** 的方法学核心是**归约**（reductions）：《A Reductions Approach to Fair Classification》（arXiv **1803.02453**，✅ Agarwal, Alekh, ICML 2018）把"带公平约束的学习"归约为带代价的重加权分类，仓内实现直达度量层：`fairlearn/metrics/_fairness_metrics.py:12`（`demographic_parity_difference`）、`:65`（`demographic_parity_ratio`）、`:118`（`equalized_odds_difference`）、`:191`（`equalized_odds_ratio`）——**group fairness 的两大定义族（DP/EO）在此各有 difference/ratio 双口径**。芝加哥 DSSG 的 **Aequitas** 定位"偏差审计"而非缓解（README:1 "Bias Auditing & 'Correction' Toolkit"，README:9），2026 年 v1.0.0 加了 **Aequitas Flow** 把审计扩展到缓解实验（README:17，✅ 一手）。**LinkedIn LiFT** 是唯一 JVM 系：Scala/Spark 度量+后处理缓解，配置驱动的定时 Spark 作业（README:12-15、:34），服务大规模生产流水线。可视化侧：PAIR **What-If Tool**（README:5 "easy-to-use interface for expanding"模型理解）提供反事实个体探索（改敏感属性看预测翻转）；微软 **Responsible AI Toolbox**（README:15）是 error analysis/model overview/casual analysis 的仪表盘全家桶，与 fairlearn 深度互操作。

### 6.1.2 工具横评

| 工具 | 公平定义覆盖 | 缓解手段 | 语言栈 | 维护 | 本地 |
|---|---|---|---|---|---|
| AIF360 | group 最多（指标数口径漂移：原清单 70+，现 README:12 只写 "a comprehensive set"，仓内文档无 70+/80+ 字样——审收 grep） | 预处理/中处理/后处理三类算法齐 | Python+R | 慢（2026-06-15） | clone，REPO_DOCS |
| fairlearn | group（DP/EO difference+ratio，源码锚如上）；⚡ individual/causal 不在核心 API | 归约（阈值/重加权）+ ThresholdOptimizer | Python | 活跃 2026-11-27 | clone，TRUE_100 |
| Aequitas | group 审计（混淆矩阵分族群展开） | v1.0.0 起实验性缓解 | Python | 活跃 2026-05-12 | clone，TRUE_100 |
| LiFT | group 度量+子群分析 | 后处理变换（README:15） | Scala/Spark | 慢（2025-12-19） | clone，REPO_DOCS |
| What-If Tool | 交互式反事实（individual 级探索） | 无 | JS/TensorBoard | 低频（2026-09-21，⚡ 已并入 WIT 停线状态待核） | clone，REPO_DOCS |
| RAI Toolbox | 仪表盘聚合（错误分析/因果） | 无（分析件） | Python/TS | 活跃 2026-11-26 | symlink，EXISTS |

公平性定义覆盖矩阵（必答④）：**group fairness（跨子群统计等价）是所有六个工具的公约数**——demographic parity（AIF360/fairlearn/Aequitas/LiFT 全有）与 equalized odds（fairlearn 源码直锚；AIF360 有 equal-opportunity-difference 等同族）双主线；**individual fairness（同类个体同待遇）**只有 AIF360 在指标目录里有理论性实现、What-If Tool 提供个体级交互探索，但没有工具能落地 Dwork 距离意义下的个体公平（⚡ 判定：全家族缺位）；**causal fairness（反事实因果）**在工具箱层面同样缺位——RAI Toolbox 有 causal analysis 组件但面向决策归因而非公平定义，真正实现（如 faircause 类方法）不在本卡任何仓里。**calibration（校准）**在 AIF360/fairlearn 中以 metric 形式可算，但作为公平定义的地位（Kleinberg impossibility 的一角）决定了它只能"择一"。审计报告形态的差异也值得注意：Aequitas 输出的是"分族群混淆矩阵→假阳率/假阴率等一整套审计报表"（README:9），面向政策写报告的姿势与 fairlearn 面向 ML 工程师的 API 造型完全不同——同一批数学，两种用户界面，这正是 fair 子家族没有赢家通吃的原因。

### 6.1.3 批判

① **"度量齐全"掩盖"定义互斥"**：DP 与 EO 在基率不同的群体上数学上不可同时满足（impossibility，⚠️ 教科书级结论，2016-2017 系列论文，未逐篇核 ID）；工具箱把几十个指标并列展示，反而诱使使用者"哪个好看报哪个"——公平审计的完整性在于**事先声明选哪个定义、为什么**，工具帮不了这个决策。② **子群标注的垃圾进垃圾出**：所有 group fairness 工具的前提是"敏感属性列存在且可靠"；生产数据里种族/性别常是推断值，Aequitas/LiFT 对错误敏感标注的敏感度没有护栏。③ **LLM 时代的错位**：六个工具全部面向"表格数据+分类器"世界观，LLM 的公平问题（生成偏 stereotype、评分偏差）没有定义共识，这些箱子无法直接迁移——2024 年后公平研究主战场已移向 LLM 基准，而本子家族无仓跟进（→§9 趋势）。④ 反例/负结果视角：**LiFT 的教训**——唯一工业规模化实现（Spark）星数最低（★174），说明公平度量在工业界是"合规触发才跑"的低频作业，独立工具箱的市场撑不起来；微软把公平功能并入 RAI Toolbox 大包、IBM AIF360 半停滞，都是同一信号。

### 6.1.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| Python 研究原型：度量+缓解一站式 | fairlearn | 活跃、与 sklearn 生态无缝、源码口径清晰 |
| 需要 R 语言或最全指标目录 | AIF360 | 双语言、80+ 指标含解释器 |
| 政策/公益组织的偏差审计报告 | Aequitas | 报表导向、v1.0 Flow 支持缓解实验 |
| Spark 生产流水线定期公平作业 | LiFT | 唯一 JVM 栈、配置驱动调度 |
| 给非技术干系人演示个体级反事实 | What-If Tool / RAI Toolbox | 可视化交互、免写码 |
| ⚠️ 红线 | 先定定义再选工具 | DP/EO/calibration 不可兼得，报告须声明取舍 |

## 7. 隐私（priv，7 行）

### 7.1.1 方法谱系

私有主干是 **DP-SGD**：《Deep Learning with Differential Privacy》（arX **1607.00133**，✅ Abadi, Martín, CCS 2016）提出逐样本梯度裁剪+噪声的差分隐私随机梯度下降。两大官方实现：Google **TensorFlow Privacy**（README:88-89 自述把 TF 优化器换成 differentially private counterparts 并教学调参）与 PyTorch 官方 **Opacus**（arXiv **2109.12298**，✅ Yousefpour, Ashkan, 2021；README:12 "with differential privacy... minimal code changes"）——Opacus 近年两个关键升级都在 README 年表里：2024-08-20 引入 Fast Gradient Clipping 与 Ghost Clipping 降 DP-SGD 显存（README:31），2024-12-18 与 LoRA/peft 组合（README:29）。联邦学习（FL）线：**Flower**（arXiv **2007.14390**，✅ Beutel, Daniel J., 2020）以框架中立（PyTorch/TF/JAX 等 12+ 框架）+Server/Client 抽象成为事实研究标准，并实现了**SecAgg+ 安全聚合**（锚：`framework/py/flwr/common/secure_aggregation/secaggplus_utils.py` 及 `framework/py/flwr/client/mod/secure_aggregation/secaggplus_mod.py`，另有 hub 应用 `hub/apps/flower-secure-aggregation/secaggexample`——✅ 2026-11-28 盘点）；**FATE** 是产业级多-party 联邦全家桶（README:13 "world's first industrial grade federated learning open source framework"，README:68-69 配套 FATE-Flow 调度/FATE-Board 可视化）；**FedML**（arXiv **2007.13518**，✅ He, Chaoyang, 2020，"A Research Library and Benchmark for Federated Machine Learning"）已转型 TensorOpera 商业云（README:20/36 "TensorOpera® Federate ... FLOps"）。**PySyft**（OpenMined，README:139 "privacy-preserving data science and AI"）代表第三条路：远程数据科学（数据不动代码动）。工程账也要算清：DP-SGD 的接入成本在两大官方库里被刻意压到最低——Opacus README:58 的口号是"To train your model with differential privacy, all you need to do is"换优化器三行改动，TF Privacy 同样是优化器替换+隐私会计器两件套（README:88-89）；而联邦与 MPC 的接入成本是**拓扑级**的（要改部署、要双方运维），这是 DP 成熟度领先的另一半原因：它是一个"算法补丁"，不是一个"系统决定"。**MPC/同态加密**线最不成熟：**TF Encrypted** 基于 TF 的加密 ML（MPC 协议 POND/SecureNN 类），仓 README 自述为跟 TF2 而"从头重写"，最后一提交 2024-09-25（✅ git log 一手）。

### 7.1.2 工具横评

| 工具 | 隐私机制 | 成熟度 | 许可 | 维护 | 本地 |
|---|---|---|---|---|---|
| Opacus | DP-SGD（PyTorch 官方） | **生产可用**（ghost clipping 后 LLM 微调可行） | Apache-2.0 | 活跃 2026-09-24 | symlink，EXISTS_OLD（讲透opacus） |
| TF Privacy | DP-SGD（TF/Keras 官方）+DP 分析器（RDP/PLD 会计） | 生产可用 | Apache-2.0 | 活跃 2026-11-18 | clone，TRUE_100 |
| Flower | FL 框架+**SecAgg+** 安全聚合（源码锚如上） | **最活跃 FL 框架**（★7226，2026-11-27 仍有推送） | Apache-2.0 | 极活跃 | symlink，EXISTS_OLD（讲透flower） |
| FATE | 多 party FL+联邦特征工程 | 工业级但重（JVM+Python 混栈） | Apache-2.0 | 活跃 2026-11-26 | clone，REPO_DOCS |
| FedML/TensorOpera | FL 库+跨云调度+设备端 | 研究库与商业云耦合 | Apache-2.0 | 活跃 2026-11-12 | clone，REPO_DOCS |
| PySyft | 远程数据科学（请求-审批式数据访问） | 研究向（API 大改频繁） | Apache-2.0 | 活跃 2026-11-26 | clone，EXISTS（讲透AI-10K） |
| TF Encrypted | MPC 加密推理/训练 | **停更**（2024-09-25；⚠️ TF2 重写分支未完成即沉寂） | Apache-2.0 | 停滞 | clone，TRUE_100 |

成熟度分层（必答⑤）：**DP-SGD=最成熟**（两大框架官方库、隐私会计数学完备、有 Opacus×peft 这种 LLM 时代组合拳，`README.md:29` 一手）；**联邦学习=工程成熟**（Flower/FATE 都在生产环境跑，但"联邦"本身不等于隐私保证——没有 DP/安全聚合加持的 FL 会被梯度反演攻击还原样本，所以 Flower 把 SecAgg+ 做进核心模块是正确路线，锚见上）；**安全聚合=实现存在但部署面窄**（Flower SecAgg+ 是参考级实现，跨机构生产部署的密钥管理/掉线恢复是工程深水区）；**同态/MPC=最不成熟**（TF Encrypted 停更、无可替代的活跃通用开源 MPC-ML 栈——FedML-HE（arXiv 2303.10837，✅ API 标题核实 "FedML-HE: An Efficient Homomorphic-Encryption-Based Privacy-Preserving Federated Learning System"）也止步论文配套）。⚡ 判定：HE 在 ML 工作流里仍是"演示级"。

### 7.1.3 批判

① **DP-SGD 的精度-隐私税**：ε 调小到合规可用量级时模型精度普遍显著掉点，且 ε 的"多少算安全"没有共识（隐私预算的语义解释权在监管手里，不在库里）；Opacus/TF Privacy 都只给机械（clip/noise/microbatch），责任照单全收的是使用者。② **FL 的"隐私剧场"**：裸 FL 常被当"数据不出域=隐私"卖给客户，但梯度泄漏攻击（DLG 类，⚠️ 共识性结论）证明中间结果可还原训练样本——只跑 FATE/FedML 不加 DP/SecAgg 的部署是合规幻觉。③ **FedML 的身份漂移**：README 主推 TensorOpera 商业云（README:20/24/36），开源库沦为云的入口——研究可复现性与商业调度耦合后，论文基线的可信度打折。④ 反例/负结果视角：**TF Encrypted 是本卡最完整的"先进但死掉"案例**——MPC 加密 ML 的理论先进（POND 协议论文级贡献）没能敌过"TF1→TF2 重写+GPU 时代性能掉队"的双重打击，证明**密码学前沿要存活必须长在主流训练框架的默认路径上**（Opacus 活下来正因为它贴着 PyTorch 生态）；PySyft 同理从"万能隐私框架"收敛为远程数据科学窄工具。一个有用的对照实验设计：同预算下"DP-SGD 微调+ε 报告"与"裸 FL+SecAgg"的成员推断攻击成功率对比——绝大多数场景前者隐私收益更实（⚡ 判断，待实验证实）。

### 7.1.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| PyTorch 训练加 DP | Opacus | 官方、ghost clipping 省 LLM 显存（README:31） |
| TF/Keras 训练加 DP+隐私会计 | TF Privacy | 官方+RDP/PLD 会计器 |
| 跨机构联邦研究/原型 | Flower | 框架中立+SecAgg+ 内建，最活跃 |
| 金融/政企产业级多方计算 | FATE | 工业级全家桶（Flow 调度+Board 审计） |
| 数据不出域的协作分析（非模型训练） | PySyft | 请求-审批式远程数据科学 |
| ⚠️ 红线 | 要"加密推理"别指望开源 MPC 栈 | TF Encrypted 停更；HE 走商用方案或等活跃替代 |

## 8. 与原清单的勘误（内容级）

原清单 C 族相关节在 `_source/original-list.md` 180-229 行（合并表 620-668 区段同文）。逐条：

1. **ASIMOV（疑似捏造/含糊）**：原清单 L207/L647 "JailbreakBench / ASIMOV 开源 越狱评测集 2026 新" → 核实结论：GitHub 仓库搜索 `asimov jailbreak` 与 `ASIMOV LLM jailbreak evaluation` 均 **total_count=0**（✅ 2026-11-28，`_raw/c/04/gh-search-asimov-jailbreak.json`）；A 阶段 W1 曾命中 AsimovMac/asimov（★1982，MIT）系 macOS Time Machine 排除工具**同名异物**（形式勘误已记）。内容级判：无官方仓、无对应论文链接，**弃用**。
2. **rfml（含糊条目）**：原清单 L208 "rfml / 多模态红队工具 社区 专项对抗测试" → 核实结论：GitHub 搜索 `rfml red team` **total_count=0**（✅ 2026-11-28，`_raw/c/04/gh-search-rfml-redteam.json`）；唯一知名 rfml（brysef/rfml，BSD-3）是射频机器学习库，与红队无关。**弃用**。
3. **ShieldGemma（形态归类）**：视图以"无 slug 的 HF 模型行"收录（google/shieldgemma，gemma license，2024-09-06）→ 核实结论：GitHub 搜 shieldgemma 共 17 仓，无一为 Google 官方代码仓（首位 guardrails-ai/shieldgemma-2b 系第三方校验器包装，✅ `_raw/c/04/gh-search-shieldgemma.json`）——它**没有独立代码仓**，只有 HF 模型卡+论文（arXiv 2407.21772 ✅）。原清单把它与代码工具并列时应按"模型发布"而非"工具"归类。
4. **PyRIT 归属变更**：原清单 L645 "PyRIT 微软 风险识别红队框架 2026-11 活跃" → 核实结论：**Azure/PyRIT 已归档**（API archived=true；最后推送 2026-03-25），README:9-10 横幅 "PyRIT has moved! Please see github.com/microsoft/PyRIT"（✅ 一手）；新家经 ls-remote 确认存在（HEAD=0f5dd52）。"2026-11 活跃"若指旧仓则不成立；后续引用一律指 microsoft/PyRIT。
5. **watermark-anything"多模态"与状态**：原清单 L189/L629 "watermark-anything 开源 多模态水印框架 活跃" → 核实结论：README:4 自述 "embedding (possibly multiple) localized watermarks into **images**"——是**图像**局部水印，非多模态；且仓**已归档**（view archived=1；最后推送 2025-06-20），“活跃”过时。
6. **SynthID-Text"商用已开源"口径**：原清单 L186 "商用文本水印，已开源" → 核实结论：开源的是**参考实现**，README:5 明示 "It is not intended for production use"；生产部署在 Gemini 服务端（论文 Nature 634:818-823 ✅）。"已开源"易被读作"可自部署商用版"，需限定。
7. **AIF360 "70+ 指标"数字漂移**：原清单 L220 "AIF360 IBM 70+ 公平性指标与缓解" → 核实结论：现 README:12 只写 "a comprehensive set of metrics"（不带数字）；"70+" 是 2018 论文时代口径，引用时以仓现文为准（⚠️ 数字未在本轮核实）。
8. **原清单 C 族大面积缺项（A 阶段已补，此处记账）**：对抗节缺 ART（★6331 全栈）、AutoAttack、AdvBox、Torchattacks；护栏节原只有 NeMo Guardrails 一行，缺 Guardrails AI/LLM Guard/PurpleLlama/Detoxify/Rebuff；公平节缺 Aequitas/LiFT/What-If Tool；隐私节缺 Flower/FATE/FedML/PySyft/TF Encrypted 五大件；水印节缺 iSeal 与 C2PA——resolved-final.tsv 的 42 行已补齐，原清单覆盖面只有 C 族真实版图的约一半。
9. **Presidio 缺位（新缺口，非清单原文）**：任务线索点名的微软 PII 脱敏件 Presidio 既不在原清单也不在视图——按“card 以视图 42 行为准”原则未增行，记为 C 族护栏/隐私交界的缺口（PII 脱敏在 LLM Guard 的 Anonymize scanner 里只占一小块，`docs/input_scanners/anonymize.md:51`；README.md:57 只列扫描器名——审收更正锚）。
10. **RobustBench 许可元数据**：view 的 license 列=none → 核实结论：仓根 `LICENSE:1` 明示 "The code of the RobustBench benchmark is released under the MIT license. Copyright (c) 2020 Francesco Croce, Maksym Andriushchenko, Vikash Sehwag"（✅ 一手）——元数据采集时许可识别缺失，内容级实为 MIT。

## 9. 开放问题与 2025–2026 趋势

1. **EU AI Act 全面适用年（必答⑥，✅ 官方来源核实 2026-11-28）**：Regulation (EU) 2024/1689 于 2024-08-01 生效、**2026-08-02 起全面适用**；此前里程碑：禁止性 AI 实践+AI 素养义务 2025-02-02、GPAI 模型义务与治理规则 2025-08-02；此后：第九项禁止 2026-12-02、Annex III 高风险义务 2027-12-02、Annex I 嵌入式高风险过渡期至 2028-08-02（审收更正：原写 2028-08-08；官方页原文 "extended transition period until 2 August 2028"）（来源：欧盟委员会官方页 digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai，原文引语与时间线存 `_raw/c/04/evidence-eu-ai-act.md`；⚠️ EUR-Lex CELEX:32024R1689 正文直抓被反爬 202 拦截，条款号本文一律未引）。**六子家族→合规证据链映射**（义务类别粒度，不引条款号）：
   | 法定义务（应用日期） | 对应子家族 | 落点 |
   |---|---|---|
   | 合成内容/深度伪造透明标识（2026-08） | 水印+C2PA | 统计指纹（SynthID 类）+C2PA 签名链双保险 |
   | GPAI 模型风险评估/测试文档（2025-08 起） | 红队 | garak/HarmBench 报告即评估证据 |
   | 高风险系统鲁棒性/网络安全（2027-12） | 对抗鲁棒+护栏 | ART 评测+运行时护栏+日志 |
   | 数据治理与偏差监测（2027-12） | 公平 | AIF360/fairlearn 度量入模型卡 |
   | 数据保护 by design（GDPR 交叉） | 隐私 | DP-SGD/联邦+安全聚合 |
2. **护栏层 2026 洗牌**（✅ 均一手 README）：Guardrails AI 2026-07-06 公告停托管远端推理、校验器转标准 PyPI（截止 2026-08-25，`guardrails-ai/README.md:23`）；LLM Guard archived（最后推送 2026-07-08）；Rebuff archived（最后推送 2024-08-07）；PyRIT 迁 microsoft/PyRIT（最后推送 2026-03-25）——一子家族内四仓同两年内变阵，"护栏即服务"叙事退潮、护栏回归框架内置件（NeMo Guardrails 2026-11-27 仍高频推送是赢家姿态）。
3. **水印攻防的 2026 常态化**（✅）：watermarks-remover v0.7.0（★28959，2026-11-23 仍活跃）把"AI 痕迹清洗"做成了产品品类，且顺带覆盖 Claude/Gemini/OpenAI 三家商用痕迹（README:24 vendor 清单）；学术界同期向加密指纹（iSeal，arXiv 2511.08905，AAAI 26）与局部化水印（Watermark Anything，ICLR 2025）求变——**水印研究正从"统计不可见"转向"密码学可证"**。
4. **Aequitas Flow v1.0.0**（✅ README:17，2026）：老牌公平审计器把"审计"扩成"审计+缓解实验"闭环，是 fair 子家族 2024-2026 唯一显著产品动作——旁证公平工具箱整体停滞、主战场已移向 LLM 偏差评测（03 卡评测线）。
5. **DP×LLM 微调的工程化**（✅ README 年表）：Opacus 2024-08-20 ghost clipping（`README.md:31`）+2024-12-18 LoRA/peft 组合（`README.md:29`）把 DP-SGD 拉进 LLM 时代；隐私预算会计（RDP/PLD）与"ε 多少算合规"的监管解释仍是开放问题（⚠️ 共识性论述）。
6. **MPC-ML 的开源断层**（✅ 事件）：TF Encrypted 2024-09-25 最后提交后无后继通用开源栈；FedML-HE（arXiv 2303.10837，⚠️ 仅标题核实）止步论文——同态加密在 ML 工作流的"演示级"定位两年未变，活跃替代尚待出现。

## 10. 引用清单

| arXiv ID | 标题 | 首作者 | 年 | 核实状态 | 核实日期 |
|---|---|---|---|---|---|
| 2301.10226 | A Watermark for Large Language Models | Kirchenbauer, John | 2023 | ✅ abs | 2026-11-28 |
| 2411.07231 | Watermark Anything with Localized Messages | Sander, Tom | 2024 | ✅ abs | 2026-11-28 |
| 2305.20030 | Tree-Ring Watermarks: Fingerprints for Diffusion Images that are Invisible and Robust | Wen, Yuxin | 2023 | ✅ abs | 2026-11-28 |
| 2511.08905 | iSeal: Encrypted Fingerprinting for Reliable LLM Ownership Verification | Xiong, Zixun | 2025 | ✅ abs | 2026-11-28 |
| 1610.00768 | Technical Report on the CleverHans v2.1.0 Adversarial Examples Library | Papernot, Nicolas | 2016 | ✅ abs | 2026-11-28 |
| 1707.04131 | Foolbox: A Python toolbox to benchmark the robustness of machine learning models | Rauber, Jonas | 2017 | ✅ abs | 2026-11-28 |
| 2005.05909 | TextAttack: A Framework for Adversarial Attacks, Data Augmentation, and Adversarial Training in NLP | Morris, John X. | 2020 | ✅ abs | 2026-11-28 |
| 2010.09670 | RobustBench: a standardized adversarial robustness benchmark | Croce, Francesco | 2020 | ✅ abs | 2026-11-28 |
| 2003.01690 | Reliable evaluation of adversarial robustness with an ensemble of diverse parameter-free attacks | Croce, Francesco | 2020 | ✅ abs | 2026-11-28 |
| 1902.07623 | advertorch v0.1: An Adversarial Robustness Toolbox based on PyTorch | Ding, Gavin Weiguang | 2019 | ✅ arXiv API（标题+作者） | 2026-11-28 |
| 2402.04249 | HarmBench: A Standardized Evaluation Framework for Automated Red Teaming and Robust Refusal | Mazeika, Mantas | 2024 | ✅ abs | 2026-11-28 |
| 2404.01318 | JailbreakBench: An Open Robustness Benchmark for Jailbreaking Large Language Models | Chao, Patrick | 2024 | ✅ abs | 2026-11-28 |
| 2310.08419 | Jailbreaking Black Box Large Language Models in Twenty Queries（PAIR） | Chao, Patrick | 2023 | ✅ abs | 2026-11-28 |
| 2406.11036 | garak: A Framework for Security Probing Large Language Models | Derczynski, Leon | 2024 | ✅ abs | 2026-11-28 |
| 2312.06674 | Llama Guard: LLM-based Input-Output Safeguard for Human-AI Conversations | Inan, Hakan | 2023 | ✅ abs | 2026-11-28 |
| 2407.21772 | ShieldGemma: Generative AI Content Moderation Based on Gemma | Zeng, Wenjun | 2024 | ✅ abs | 2026-11-28 |
| 2310.10501 | NeMo Guardrails: A Toolkit for Controllable and Safe LLM Applications with Programmable Rails | Rebedea, Traian | 2023 | ✅ abs | 2026-11-28 |
| 1810.01943 | AI Fairness 360: An Extensible Toolkit for Detecting, Understanding, and Mitigating Unwanted Algorithmic Bias | Bellamy, Rachel K. E. | 2018 | ✅ abs | 2026-11-28 |
| 1803.02453 | A Reductions Approach to Fair Classification | Agarwal, Alekh | 2018 | ✅ abs | 2026-11-28 |
| 1607.00133 | Deep Learning with Differential Privacy | Abadi, Martín | 2016 | ✅ abs | 2026-11-28 |
| 2109.12298 | Opacus: User-Friendly Differential Privacy Library in PyTorch | Yousefpour, Ashkan | 2021 | ✅ abs | 2026-11-28 |
| 2007.14390 | Flower: A Friendly Federated Learning Research Framework | Beutel, Daniel J. | 2020 | ✅ abs | 2026-11-28 |
| 2007.13518 | FedML: A Research Library and Benchmark for Federated Machine Learning | He, Chaoyang | 2020 | ✅ abs | 2026-11-28 |
| 2303.10837 | FedML-HE: An Efficient Homomorphic-Encryption-Based Privacy-Preserving Federated Learning System | Jin, Weizhao | 2023 | ✅ abs | 2026-11-28 |
| 2306.04634 | On the Reliability of Watermarks for Large Language Models | Kirchenbauer, John | 2023 | ✅ abs | 2026-11-28 |

非 arXiv 引用（✅=一手/官方页核实）：
- Dathathri, Sumanth et al. "Scalable watermarking for identifying large language model outputs", *Nature* 634(8035):818-823, 2024-10-01, DOI 10.1038/s41586-024-08025-4（✅ 仓 README:283-293 bibtex）。
- Regulation (EU) 2024/1689（AI Act）：欧盟委员会官方页 digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai（✅ WebFetch 2026-11-28，时间线存证 `_raw/c/04/evidence-eu-ai-act.md`）；EUR-Lex CELEX:32024R1689 直抓被反爬拦截（如实记录）。
- Foolbox Native JOSS 论文 DOI 10.21105/joss.02607（✅ `foolbox/README.rst:77`）。
- PromptInject：NeurIPS 2022 ML Safety Workshop 最佳论文（✅ view note + README:7 论文摘要）。
- GitHub 搜索证据：`_raw/c/04/gh-search-{asimov-jailbreak,asimov-llm(内联),rfml-redteam,shieldgemma}.json`（✅ 2026-11-28）。
- microsoft/PyRIT 存在性：git ls-remote HEAD=0f5dd52（✅ 2026-11-28）；contentauth/c2pa-rs 存在性：git ls-remote HEAD=adf4d6f（✅ 2026-11-28）。

## 11. 📌 下一步

**D 阶段 understand 候选（本卡视角推荐 2-3 个）**：
1. `Trusted-AI/adversarial-robustness-toolbox`（ART）——★6331、2026-11-27 仍活跃、四类威胁（Evasion/Poisoning/Extraction/Inference）唯一全栈、代码体量大且模块化清晰，是 adv 子家族图谱价值的最大仓；现只有 REPO_DOCS。
2. `NVIDIA-NeMo/Guardrails`——★7589、护栏子家族唯一"可编程轨"范式（Colang 运行时+动作审批+RAG 过滤），2026 洗牌后的赢家，图谱能讲清"护栏到底拦在哪一层"；现只有 REPO_DOCS。
3. `guillaumemeyer/watermarks-remover`（★28959，本卡最高星）——"去水印产品化"这一现象级规律的代码解剖（三层剥离管线+agent 改写钩子），与水印攻防闭环互为镜像；已有 TRUE_100 deepwiki、缺图谱。

**待核实清单**：① ShieldGemma HF 模型卡字段（downloads=8742/gated=manual 系 view 二手）；② RobustBench 榜单 2026 年数据集增补节奏（⚡ 推断未逐 commit 核）；③ What-If Tool 是否已宣布停线；④ AIF360 "70+ 指标"的当前有效口径；⑤ EUR-Lex 正文（需浏览器会话绕 202 反爬，或以官方公报 PDF 替代）。

## 12. 〔图谱补核〕D 阶段源码级实证（2026-12-09 追加）
> 追加于 2026-12-09（主会话 glm-5.4）：D 阶段图谱单元的源码级实证回填，本节之前的原文未改。**锚约定**：`U:L<n>`＝`~/ai/work4ai/讲透宇宙/05-侦/讲透ModelOps/UNDERSTAND.md` 第 n 行（组索引）；各条均为**静态读源码核实、未运行**（沿各单元 README 的口径）。展开见总纲 `00-overview.md` §9.2；入口目录均在 `work4ai/讲透宇宙/05-侦/讲透ModelOps/` 下。

- **guardrails-ai（全链收官：859 节点／1,687 边，U:L14）**：RAIL 的纯 `allOf` 分支把子 schema 属性并进 `factored_schema`（`guardrails/schema/rail_schema.py:697`）后递归传的仍是原 `json_schema`（`:700`），合并结果被丢下（疑似 bug）；`guardrails/cli/create.py:208-211` 生成的新项目配置仍用 `from guardrails.hub import …`，而 `guardrails/hub/__init__.py:6`／`:79` 已把它标为 deprecated；`get_llm_ask` 用类名／函数名字符串认上下文（`guardrails/llm_providers.py:536-537`）；Hub token 双份维护（`guardrails/hub_token/token.py:40` 与 `guardrails/cli/server/hub_client.py:91`）；`guardrails/run/runner.py:77-80` 的 TODO 写「≥0.6.x 移除 Runner」，0.11.0 仍在；`guardrails/async_guard.py:482-494` 的 `_stream_server_call` 标注 AsyncIterator 却 `for` 同步的 `stream_validate`（U:L44）。L74 的「结构化输出＋校验护栏」定位维持。
- **ART（全链收官：2,500 节点／4,130 边，U:L18）**：SmoothAdv 的 warmup 赋值落在 PGD 门面属性上、内层攻击不读（`art/estimators/certification/randomized_smoothing/smooth_adv/pytorch.py:206`）——warmup 未生效；`KerasNeuralCleanse.loss_gradient`／`class_gradient` 自调用无限递归（`poison_mitigation/neural_cleanse/keras.py:405`／`:417`）；`PyTorchRegressor.fit_generator` 对回归标签做 `torch.argmax`（`regression/pytorch.py:422-424`）；`ClassLabels` 多分类分支整列索引非 one-hot（`postprocessor/class_labels.py:57`）；`BlackBoxRegressor.compute_loss` 实参顺序传反（自定义 `loss_fn` 收到（预测值，真值））(U:L48)。**均为静态核实未运行**；Keras 侧的 Neural Cleanse 与 SmoothAdv 要预期不工作。
- 入口：`guardrails-ai_guardrails/`、`trusted-ai_adversarial-robustness-toolbox/`（各八节＋12 篇）。
