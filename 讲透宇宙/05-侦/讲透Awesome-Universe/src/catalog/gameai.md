# catalog: gameai — 弹药目录

> 消费方：`../../gameai/`（AI+Game 制作游戏赚钱）。全量候选池=`gameai/manifest-game.tsv`（114 仓，14 分类）；本文件按**需求条目**组织精选+评级。
> 评级口径：**三条真指标**（被微调/被接入/被协议化），各 强/中/弱/无。**初判**=star+共识被引+生态事实（README 级证据，未经实验）；Phase 2 最小验证通过后升格。
> 结论图例：★核心弹药（可直接投产）●可用（特定场景）○观察（证据不足/需验证）×风险（停更/许可/合规）。
> 硬约束（2026-11-13 修订）：本机 JM9100 无 CUDA，但**集群节点 13 沐曦 C500×4 硬件就位**（torch 适配待实测，短期 CPU 先行，见 `../../tools/gpu-nodes.md`）；智谱 CogView 端点可用但**钱包另扣非订阅内含**。生成类=「国产卡实测 / API 按量付费 / CPU 轻量」三路径并行评估。

## G1 2D/视觉小说引擎（MVP 起步首选）

| 项目 | ★ | 三真(微/接/协) | 结论 | 验证 | 接入建议 |
|---|---:|---|---|---|---|
| godotengine/godot | 97k | 强·强·中 | ★ | 未验证 | VN/2D 起步首选：GDScript+场景树对 AI 生成代码友好；导出全平台 |
| phaserjs/phaser | 38k | 强·强·中 | ★ | 未验证 | Web 小游戏线：微信小游戏 H5 引擎备选 |
| pixijs/pixijs | 45k | 强·强·中 | ● | 未验证 | 渲染层库（非完整引擎），配合 Phaser 生态复用 |
| 4ian/GDevelop | 16k | 中·中·弱 | ● | 未验证 | 无代码事件表——AI 生成事件 JSON 的目标平台，值得实验 |
| love2d/love | 6k | 中·中·弱 | ● | 未验证 | Lua 极简内核，AI 写 Lua 无负担；工具链薄 |
| cocos/cocos-engine | 3.6k(GH) | 强·强·中 | ● | 未验证 | 微信小游戏原生支持最强（国产商业引擎开源部分） |
| ⚠️ Ren'Py | — | — | **缺口** | — | **manifest 无此仓**（BRIEF 点名 VN 专用引擎）——Python 系、AI 代码兼容性最好，建议补 clone |

## G2 3D/Web 引擎（M1 生产底座，中期）

three.js(105k★核心·Web3D 事实标准) · BabylonJS(23k●) · bevyengine/bevy(39k★·Rust 生态最活跃) · FlaxEngine(3k○) · Fyrox(○) · o3de(8k○重) · stride(○) · HeapsIO/heaps(○小众) · jmonkeyengine(○老) · urho3d(×停更) · panda3d(○教育)
**判定**：3D 不是 1 人+AI 产能结构的最优解——G2 整层降优先级，作为「AI 生成 3D 资产的消费端参考」保留。

## G3 游戏服务端/联机（M3）

| 项目 | ★ | 三真 | 结论 | 接入 |
|---|---:|---|---|---|
| heroiclabs/nakama | 10k | 强·强·中 | ★ | Go 开源游戏服务端事实标准：账号/房间/匹配/存储全包，单人团队联机首选 |
| cloudwu/skynet | 13k | 中·强·中 | ★ | 中文游戏服务端事实标准（C+Lua actor）；国内招聘口径优势 |
| colyseus/colyseus | 6k | 中·中·弱 | ● | TS 房间模型，与 Web 引擎栈一致 |
| skywind3000/kcp | 16k | 强·强·强 | ★ | 可靠 UDP 协议被全行业集成（协议化最强）；弱网同步底座 |
| name5566/leaf | 6k | 中·中·弱 | ● | Go 游戏服务端框架，中文社区 |
| ValveSoftware/GameNetworkingSockets | 8k | 中·中·中 | ● | Valve UDP 协议参考实现 |
| agones-dev/agones | 6k | 强·中·中 | ○ | K8s 专用游戏服务器编排——需 K8s 运维，超单人产能 |
| NetEase/pomelo | ×已归档 | — | × | 勿投入 |
| lsalzman/enet / lonng/nano / topfreegames/pitaya / googleforgames/open-match | — | — | ○ | 长尾备选 |

## G4 游戏内 AI（NPC 行为，M0 直赛道）

| 项目 | ★ | 三真 | 结论 | 接入 |
|---|---:|---|---|---|
| Unity-Technologies/ml-agents | 15k | 强·中·中 | ● | RL 训 NPC 的教材级基线；但绑 Unity 闭源——研究参考用 |
| recastnavigation/recastnavigation | 7k | 强·强·强 | ★ | 寻路 NavMesh 事实标准（协议化：无数引擎内置）；godot 内置同源 |
| MineDojo/Voyager | ×停更 | 强·中·弱 | ○ | LLM agent 玩 Minecraft 开山作——思路参考（skill 库自进化），代码已停 |

## G5 美术资产生产（M2）

blender(14k★·DCC 事实标准·Python API=AI 脚本化入口) · KDE/krita(8k●) · aseprite(32k★付费源码·像素画事实标准) · mapeditor/tiled(11k★·tilemap 格式被协议化) · deepnight/ldtk(4k●·现代 tilemap，JSON 格式 AI 友好) · GNOME/gimp(○) · audacity(13k●)
**接入**：AI 生成立绘→aseprite/krita 修；tilemap 用 Tiled 格式（.tmx JSON）让 AI 直接产出。

## G6 音频引擎

kcat/openal-soft(6k●·3D 音频协议标准) · jarikomppa/soloud(2k●·嵌入友好)
**⚠️ 缺口**：BGM/SFX **生成**类无候选（BRIEF 点名「Suno 类开源替代」）——本地无 CUDA，实际路径=在线 API 或外求 AudioCraft/MusicGen 类仓补 clone（CPU 推理慢但可接受短音效）。

## G7 AI 数字人/视频生成（cat12，与 shortdrama 共享 shared_drama 8 仓）

**整层 GPU 重（视频生成模型 13B+），本机不可跑**——评级按「管线/思路参考 + 在线 API 对应」口径：

| 项目 | ★ | 三真 | 结论 | 接入 |
|---|---:|---|---|---|
| Rudrabha/Wav2Lip | 13k | 强·强·中 | ●(CPU 可跑) | 唇形同步经典；轻量有 CPU 实现可能，游戏过场配音口型可用 |
| KlingAIResearch/LivePortrait | 20k | 强·中·中 | ○ | 快手肖像驱动；对应可灵 API |
| Tencent-Hunyuan/HunyuanVideo | 13k | 强·中·中 | ○ | 开源 T2V 头部；对应混元 API |
| Tencent-Hunyuan/Hunyuan3D-2 | 15k | 强·中·中 | ○ | 图生 3D——**游戏资产线最有价值**：2D 立绘→3D 模型管线；走在线服务 |
| VAST-AI-Research/TripoSR | 7k | 强·中·弱 | ○ | 快速图生 3D，同上 |
| TMElyralab/MuseTalk / bytedance/LatentSync / antgroup/echomimic_v2 / jixiaozhong/Sonic | 3-7k | 中·弱·弱 | ○ | 说话头细分赛道参考 |
| OpenTalker/SadTalker | ×停更 | — | ○ | 思路参考 |

## G8 用 AI 直接做游戏（cat13 新赛道，M0 最高优先）

| 项目 | ★ | 三真 | 结论 | 接入 |
|---|---:|---|---|---|
| Donchitos/Claude-Code-Game-Studios | ~20k | 中·中·弱 | ★待验证 | star 最高 AI 做游戏仓；与 gameai understand 队列重合，本库 Phase 2 首批验证对象 |
| htdt/godogen | 低 | 弱·弱·无 | ○ | 小型实验仓 |
| WhiteTowerAI/ohmygame | 低 | 弱·弱·无 | ○ | 同上 |
| studioigor/ref2game | 低 | 弱·弱·无 | ○ | 参考资料转游戏——与 writing 线内容桥接思路 |
**判定**：cat13 全层是**新赛道仓（三真普遍弱）**——价值在方法模板不在复用基座；验证重点=「能否直接套用产出游戏工程」。

## G9 资产格式与中间件（M1）

assimp(12k★·3D 资产格式转换事实标准) · KhronosGroup/glTF(8k★·协议化最强·glTF=Web 3D 交换标准) · google/draco(6k★·压缩被 glTF 协议化) · zeux/meshoptimizer(5k★·被无数引擎内置) · ocornut/imgui(64k★·调试 UI 事实标准·被引 8 次共识第一) · nothings/stb(28k★·单头库协议化) · Immediate-Mode-UI/Nuklear(9k●) · libsdl-org/SDL(11k★) · gfx-rs/wgpu(13k★·WebGPU 协议实现) · bkaradzic/bgfx(16k★) · google/filament(18k●) · baldurk/renderdoc(10k★·图形调试标准) · guillaumeblanc/ozz-animation(3k●) · DragonBonesJS(○停) · effekseer(○) · microsoft/DirectXTK(○)
**接入**：glTF+meshoptimizer+assimp 是「AI 生成 3D 资产→引擎」的标准管道，全 ★。

## G10 物理引擎（M1）

jrouwe/JoltPhysics(7k★·被 Horizon/最新引擎采用，事实新标准) · erincatto/box2d(9k★·2D 物理祖师) · dimforge/rapier(4k★·Rust/wasm) · bulletphysics/bullet3(13k★·老标准) · newton(○) · PhysX(×上游归档) · Genesis(○新·生成式物理仿真，研究向)

## G11 ECS

skypjack/entt(10k★·C++ ECS 事实标准·被引 4) · SanderMertens/flecs(4k★·被 Bevy 生态参照)——若走 bevy 线则自带 ECS，此层无需单独接入。amethyst 系 3 仓×停更勿投入。

## G12 开源游戏本体（M3 玩法/工程参考）

Anuken/Mindustry(24k★·Java 体量参考+mod 生态极强) · tobspr-games/shapez.io(9k★·TS 工厂玩法，代码干净适合学) · chrismaltby/gb-studio(9k★·无代码 GB 游戏制作器——AI 生成思路同构) · jynew/jynew(8k●·中文金庸群侠传复刻·Unity) · OpenRA/OpenRCT2/supertuxkart/0ad(○参考) · gabrielecirulli/2048(×停更但代码 200 行=教学标本) · id-Software/DOOM(○历史) · bobeff/open-source-games(○索引)

## G13 模拟器与逆向（M3 参考）

libretro/RetroArch(11k★·被引 6) · dolphin-emu/dolphin(13k★) · RPCS3(○) · BepInEx(4k●·Unity mod 事实标准) · Il2CppDumper(●) · AssetStudio(×停更)

## 本线缺口汇总（外求清单）

1. **Ren'Py**（VN 引擎，BRIEF 点名）——补 clone
2. **BGM/SFX 生成**（AudioCraft/MusicGen/Stable Audio 类）——补 clone + CPU 可行性验证
3. **AI 立绘 T2I**：智谱 CogView 已验证可用但**钱包另扣**（~¥23 实证耗尽）；主路径=节点 13 沐曦 C500 跑 SD 类（torch-maca 适配=关键未知，shortdrama 线先行实测后共享结论）
4. **itch.io/Steam 发布工具链**（butler CLI 等）——轻量，Phase 3 需要时补
