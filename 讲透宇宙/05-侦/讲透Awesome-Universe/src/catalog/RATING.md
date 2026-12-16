# RATING — 三条真指标评级汇总（Phase 1c，2026-11-13）

> 汇总 `catalog/` 四线评级。**证据口径**：初判=star（2026-11-12 实测）+ 共识被引（indexed-universe.tsv）+ 生态事实（README 级），**未经实验验证**——Phase 2 最小验证通过后升格「已验证」，不通过降级。
> 三真=被微调（可复用基座）/被接入（进生产链路）/被协议化（成事实接口）。★核心弹药=三真≥2 强或生态事实压倒性。

## 首位未知（2026-11-13 09:02 用户令插入）→ **T2I 已实证（20:0x shortdrama）**

**国产 GPU 实测可行性**——集群新增两节点（情报 `/usr-data/data2/aiplus/tools/gpu-nodes.md`）：**节点 13 沐曦 C500×4（64G×4 全闲，MACA 3.9.1.6+CoreX 4.3.0，主力）** + 节点 18 海光 K100_AI（64G 轻用，DTK 26.04.1，让路已有业务）。原「本机无 CUDA→本地生成不可行」结论**作废**。

**shortdrama 先行实测结论（2026-11-13 20:0x，节点 13）**：
1. **容器捷径**：节点 docker 内已有官方镜像 `cr.metax-tech.com/public-ai-release/maca/vllm-omni-metax:0.22.0-...torch2.10-py312`（torch 2.10.0+metax3.8.0.9 + diffusers 0.38 + accelerate），`--device=/dev/dri --device=/dev/mxcd --group-add video` 直起——**无需开发者社区登录/pip 折腾**
2. **T2I ✅**：SD-Turbo fp32 出图 7/10（提示词元素全中，5.3s/图），**gameai 立绘线现在就能接**
3. **⚠ 半精度全崩钉版**：fp16 与 bf16 在该容器对 SD 类负载输出绿色噪声/网格纹理（1/10）——**国产卡 diffusers 一律 fp32 起步**（显存翻倍预算：64G 卡仍宽裕）
4. **网络钉版**：节点对 HF（000）/魔搭 CDN-LFS（TLS 重置）不通 → 大模型走「本机魔搭→scp」通道（早上 7MB/s，晚间 0.3MB/s）；HF_HUB_DISABLE_XET=1
5. **I2V 在途**：Wan2.2-TI2V-5B-Diffusers 31GB 下载中（本机 /tmp/wan22，断点续传，标记 WAN_DL_DONE）——通则 shortdrama 47 缺片镜解锁+四线视频生成全免费

**原第 0 项（智谱媒体端点）已验证**（shortdrama 2026-11-13）：cogview-4/cogvideox-3/cogvideox-flash 在 coding 端点全可用，但**钱包另扣非订阅内含**（1113 实证，~¥23 耗尽）+ flash 免费档拥堵（1305 整小时零窗口）——此结论正是国产卡路径的经济学动机。

## ★核心弹药清单（按线，60 项全列）

| 线 | ★数 | 名单 |
|---|---:|---|
| gameai | ~30 | godot · three.js · bevy · phaser · nakama · skynet · kcp · recast · blender · aseprite · tiled · **G9 中间件群**（assimp/glTF/draco/meshoptimizer/imgui/stb/SDL/wgpu/bgfx/renderdoc）· Jolt/box2d/rapier/bullet · entt/flecs · Mindustry/shapez/gb-studio · RetroArch/dolphin · CC-Game-Studios（待验证） |
| shortdrama | 7 | ViMax（已有全链知识）· GPT-SoVITS · ChatTTS · Wav2Lip · Wan2.2 · CogVideo · HunyuanVideo（后三者=API 口径） |
| writing | 4 | **Fountain 格式系**（协议层★）· twinejs（协议层★）· screenwriting-skills · novel-to-game（跨线桥） |
| finance | 19 | akshare · yfinance · OpenBB · TA-Lib · backtesting.py · vectorbt · quantstats · ai-hedge-fund · vnpy · freqtrade · TradingAgents · qlib · ccxt · QuantLib · PyPortfolioOpt · awesome-quant · awesome-systematic-trading · actual · beancount（+ghostfolio 准★） |

**结构性发现**：★分布 gameai 30/shortdrama 7/writing 4——**越靠近基础设施（格式/引擎/协议），三真越硬；越靠近应用层（AI 平台/agent），三真越弱**。writing/shortdrama 的应用层无基座可站，弹药库对这两线的正确供给=「机制拆解样本+格式协议层」而非「平台选型」。

## Phase 2 验证进度（2026-11-13 18:5x 批量升格）

| # | 对象 | 状态 | 结论要点 |
|---|---|---|---|
| 0 | 智谱端点 | ✅ 已验（shortdrama 侧） | cogview-4/cogvideox 可用但**钱包另扣**；flash 拥堵——国产卡路径经济学动机 |
| 1 | TradingAgents | ✅ ★已验证（verify/1） | NVDA→Underweight 25min；SEC 真数据+多空辩论+研究→交易分层 |
| 2 | ai-hedge-fund | ✅ ★已验证（verify/2） | 零代码改造接智谱；7s 应答，agent 辩论通道成立 |
| 3 | torch-maca 调研 | ✅ 完成（verify/3） | 官方容器 `mxc500-torch2.x-py310-mc2.32.x` 首选；mcFlashattn 全家；**T2I 已实证（SD-Turbo fp32 7/10，20:0x）** |
| 4 | GPT-SoVITS | ✅ ★已验证（verify/4） | CPU 单句 10s 级 wav；九层依赖链全钉版；OFFLINE 环境变量=决定性；本机→scp 通道范式 |
| 5 | akshare | ✅ ★已验证（verify/5，三日 3/3） | 新浪源 6031 行 <1.5s 稳定；东财限流坑钉版；finance 数据层钉版 |
| 6 | 回测三件套 | ✅ ★已验证（verify/6） | 双引擎交叉一致；pip 包名=`backtesting`；0.6.x API 断代范式钉版；双均线 -0.2% vs 持有 -23.2% 风控洞察 |
| 6b | CC-Game-Studios | ✅ ★已验证（verify/6-ccgs） | 49 agents+78 skills+scaffold vite build 53ms 实锤；工程基座定位 |
| 7 | novel-to-game | ✅ ★已验证（verify/7） | 一章小说 374s→13.7KB 自包含 HTML 文字冒险游戏（JS 语法验证过+多结局图鉴） |
| 8 | Wav2Lip | ✅ ★已验证（verify/8） | h264 25fps+aac 4.06s mp4；2020 仓三补丁配方；dcat2 数字人线解封 |
| 9 | 编剧 skill×智谱 | ✅ ★已验证（verify/9） | 1069 字《战神归来》钩子/反转/付费钩全达标；**glm-5.3 reasoning 计入 max_tokens 坑钉版（≥16000）** |
| H4 | writing 长文×智谱 | ✅ ★已验证（verify/11，2026-11-17） | 1813 字章节/187s 无报错；OpenAI 兼容通道承载长文仓（novel/webnovel-writer 系只差 base_url） |
| H2 | dcat1 文字环节 | ✅ ★已验证（verify/12，2026-11-17） | huobao 双 SKILL：剧本 1370 字+分镜 JSON 8 段 26 子镜头全合规；**OGA 34k=营销壳剔除**；文字管线×智谱全通 |

## Phase 2 验证队列（Top 10，按 价值×成本 排序）

| # | 对象 | 线 | 假设 | 最小验证（输入→动作→观测→判定） | 成本 |
|---|---|---|---|---|---|
| 0 | 智谱端点 CogView/CogVideoX | 四线 | 图像视频生成可用 | curl 端点 models 列表→试一张图/一段视频→200 且产出→API 路径成立 | 5min |
| 1 | TradingAgents | finance | LLM 金融决策链可跑通 | clone→装依赖→配智谱 base_url→跑 1 次分析→产出结构化决策→★升格 | ~1h |
| 2 | ai-hedge-fund | finance | 同上（MIT 更干净） | 同上→跑 1 次 agent 辩论→产出→升格 | ~1h |
| 3 | akshare | finance | A股数据稳定（H3） | 拉沪深300 日线 5 年×3 天→成功率≥2/3→数据层钉版 | 3 天（挂 cron） |
| 4 | GPT-SoVITS | shortdrama | CPU 推理可用 | clone→CPU 模式推理 1 句中文→产出 wav 可听→TTS 层钉版 | ~2h |
| 5 | vectorbt+backtesting.py+quantstats | finance | 回测三件套在 A股数据可用 | akshare 数据→双均线回测含手续费→图+报告产出→Phase 2 原型直出 | ~2h |
| 6 | CC-Game-Studios | gameai | AI 做游戏模板可用 | clone→跑 1 个模板→产出可打开游戏工程→cat13 判定 | ~1h |
| 7 | novel-to-game | writing↔gameai | 小说→游戏桥真通 | 用 1 章测试小说→跑 skill→产出可玩 Twine/HTML→桥接钉版 | ~1h |
| 8 | Wav2Lip | shortdrama/gameai | CPU 口型同步可用 | 1 段音频+1 张图→产出视频口型对齐→过场动画路径成立 | ~1h |
| 9 | screenwriting-skills+Micro-Drama-Skills | writing | 剧本 skill 并入智谱 agent | 装 skill→生成 1 集微短剧剧本→节奏公式达标（30s 反转）→W3 钉版 | ~30min |

**验证记录**：每项落 `verify/<序号>-<slug>.md`（输入/动作/产出/坑/结论★升降格）。

## 已放弃/风险名单（钉版，防止重复评估）

×停更勿新投入：zipline/pyfolio/alphalens 三件套（教程仍可用）· backtrader（用户巨大但无维护）· tushare · Qbot · catalyst · gekko · pomelo · urho3d · amethyst 系 · SadTalker/AssetStudio/Voyager/Long-Novel-GPT · 2048
×合规/许可风险：easytrader（GUI 券商客户端自动化）· TradingAgents-CN（NOASSERTION）· fish-speech（AGPL 商用）
×本机不可跑（~~无 CUDA，纯 API 口径~~ 2026-11-13 09:02 修订：**国产卡节点落地，此名单按「国产卡适配实测后重评」口径悬置**）——**2026-11-17 部分解除**：dcat2 数字人=SoVITS TTS✅+Wav2Lip✅+双音色分轨✅（verify/4/8/13）**已解封**；dcat4 T2I=SD-Turbo✅（I2V 在途）；dcat6/Kronos/FinGPT 推理仍悬置
○star 异常验货终判（2026-11-17，3/3 清账）：**Open-Generative-AI(34k)=MuAPI 白标营销壳→剔除 dcat1·勿投入** · VoiceStudio(108k)=真仓但与已验 SoVITS/ChatTTS 冗余·不新投入 · daily_stock_analysis(70k)=真仓可用（arXiv 2608.26990 配套）·按需

## 消费状态盘点（2026-11-19 DEEP-ANALYSIS 建议1 落地；四态=评级→验证→产线→反馈）

| 线 | ★总数 | 产线级 | 验证级 | 纯评级 | 判读 |
|---|---:|---|---|---|---|
| shortdrama | 7 | **4**（SoVITS/Wav2Lip/Wan2.2/huobao剧本skill） | ChatTTS | CogVideo/HunyuanVideo（API 口径备用） | ★最少消费最深——需求来自生产痛点 |
| finance | 19 | **2**（akshare 周报cron/回测三件套原型） | 5（yfinance/TradingAgents/ai-hedge-fund/OpenBB原型链） | ~12（QuantLib/qlib/ccxt/vnpy/freqtrade 等） | 数据层已闭环，执行层未开 |
| writing | 4 | 1（编剧 skill→连载管线） | 1（novel-to-game 桥） | 2（Fountain/twinejs 协议层备用） | 自家管线为主干，协议层按需 |
| gameai | ~30 | 1（**清单外**：Ren'Py《零点便利店》1.0-slice 六包+发布就绪 2026-11-16） | 2（CCGS/SD-Turbo） | ~28（godot/G9 群/Jolt 等零消费） | **30★全部闲置，实战落地用的是清单外 Ren'Py**（RESEARCH.md 按「AI 当生产线」单选）——纸面清单与实战选型完全脱钩，倒挂实锤 |

**纪律（Phase 3 起生效）**：每次扫描/进货先盘本表库存；纯评级仓进入"验证级"须挂消费方需求条目，否则不投入。

**选型补充通道（建议5 备案）**：PyPI/npm 下载量与依赖图=比 README 硬的"被接入"证据（pipypi.org/api/packages/{name}/npm registry downloads），仅四线新增选型时用；引文结构先验用 `tools/cite_prior.py`（孤点=VERIFY_FIRST/簇核=TRUST_CITED）。
