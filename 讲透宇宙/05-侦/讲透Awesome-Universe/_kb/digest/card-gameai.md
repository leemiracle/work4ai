---
unit: card-gameai
title: 弹药目录：gameai 线
type: card
source: catalog/gameai.md
level: 工程
topics: [弹药目录, gameai 线, 三真指标, 评级图例, Godot, 游戏服务端, NavMesh 寻路, glTF 资产管道, AI 做游戏, CC-Game-Studios, 缺口清单, 国产卡]
related: [card-writing, card-shortdrama, card-rating, verify-06-ccgs, verify-07-novel-to-game, verify-08-wav2lip, verify-03-torch-maca]
---
# gameai 线弹药目录：114 仓候选池按 13 个需求层精选评级，★ 图例与三真口径以本件为准（107 行）
gameai 线（AI＋Game 制作游戏赚钱）的弹药目录（L3）：候选池是 `gameai/manifest-game.tsv`（114 仓，14 分类），本文件按需求条目组织精选＋评级（L3）。对 agent 的用处：一是查「做游戏某环节拿哪个开源件」，二是读 ★／●／○／× 与三真的口径——writing／shortdrama／finance 三份目录的文首都写「评级口径同 gameai.md」。

## 根本价值
解决「哪些游戏开源件可直接投产、哪些只能参考」。独特之处是评级图例与三真定义就写在本件文首（L4-5），并且所有结论都带着「初判、未经实验」的限定（L4）。

## 关键结论
- 评级口径：三条真指标＝被微调/被接入/被协议化，各分 强/中/弱/无；初判＝star＋共识被引＋生态事实（README 级证据，未经实验），Phase 2 最小验证通过后升格（L4）。
- 图例：★核心弹药（可直接投产）●可用（特定场景）○观察（证据不足/需验证）×风险（停更/许可/合规）（L5）。
- 硬约束（2026-11-13 修订）：本机 JM9100 无 CUDA，集群节点 13 沐曦 C500×4 硬件就位（torch 适配待实测，短期 CPU 先行）；智谱 CogView 端点可用但钱包另扣、非订阅内含；生成类＝「国产卡实测／API 按量付费／CPU 轻量」三路径并行评估（L6）。
- G1：godot（97k）与 phaser（38k）评 ★，「验证」列均为未验证（L12-13）；Ren'Py 标缺口——manifest 无此仓，Python 系、AI 代码兼容性最好，建议补 clone（L18）。
- G2 整层降优先级：3D 不是 1 人＋AI 产能结构的最优解，作为「AI 生成 3D 资产的消费端参考」保留（L23）。
- G3 三个 ★：nakama（Go 开源游戏服务端事实标准）（L29）、skynet（中文游戏服务端事实标准，C＋Lua actor）（L30）、kcp（可靠 UDP 协议被全行业集成，协议化最强）（L32）；pomelo 已归档，勿投入（L36）。
- G4：recastnavigation 评 ★，寻路 NavMesh 事实标准（L44）；ml-agents 只作研究参考，因绑 Unity 闭源（L43）。
- 资产管道两条：AI 生成立绘→aseprite/krita 修，tilemap 用 Tiled 格式（.tmx JSON）让 AI 直接产出（L50）；glTF＋meshoptimizer＋assimp 是「AI 生成 3D 资产→引擎」的标准管道，全 ★（L84）。
- G7 整层 GPU 重（视频生成模型 13B+），本机不可跑，评级按「管线/思路参考＋在线 API 对应」口径（L59）；Hunyuan3D-2 的图生 3D 被标为游戏资产线最有价值，走在线服务（L66）。
- G8：Claude-Code-Game-Studios（~20k）标「★待验证」，是本库 Phase 2 首批验证对象（L75）；层判定＝cat13 全层是新赛道仓（三真普遍弱），价值在方法模板不在复用基座，验证重点是「能否直接套用产出游戏工程」（L79）。
- 两个明确缺口：BGM/SFX 生成类无候选，实际路径＝在线 API 或外求 AudioCraft/MusicGen 类仓（L55）；AI 立绘 T2I 主路径＝节点 13 沐曦 C500 跑 SD 类，torch-maca 适配＝关键未知（L106）。

## 去哪查
- L1-6 文首：候选池、三真口径、图例、硬约束
- L8-18 G1 2D/视觉小说引擎（MVP 起步首选）：两家 ★＋Ren'Py 缺口
- L20-24 G2 3D/Web 引擎（M1 生产底座，中期）：一行清单＋整层降优先级判定
- L25-38 G3 游戏服务端/联机（M3）：三个 ★ 与长尾
- L39-46 G4 游戏内 AI（NPC 行为，M0 直赛道）
- L47-51 G5 美术资产生产（M2）：清单＋接入一行
- L52-56 G6 音频引擎：两个 ●＋生成类缺口
- L57-70 G7 AI 数字人/视频生成（cat12，与 shortdrama 共享 shared_drama 8 仓）
- L71-80 G8 用 AI 直接做游戏（cat13 新赛道，M0 最高优先）
- L81-85 G9 资产格式与中间件（M1）：清单＋标准管道
- L86-89 G10 物理引擎（M1）
- L90-93 G11 ECS：两家 ★＋「走 bevy 线则无需单独接入」
- L94-97 G12 开源游戏本体（M3 玩法/工程参考）
- L98-101 G13 模拟器与逆向（M3 参考）
- L102-107 本线缺口汇总（外求清单）：四条

## 何时来查
- 问「★／●／○／× 与三真(微/接/协) 怎么读」→ 先读本 digest，再读 L4-5
- 问「想做 2D 或视觉小说游戏，用哪个引擎」→ 读 L8-18、L104
- 问「用 AI 直接做游戏，该拿哪个仓、验到什么程度」→ 读 L71-80，再读 verify-06-ccgs
- 问「没有 CUDA，美术/音频/视频这类生成资产怎么出」→ 读 L6、L55、L57-59、L106

## 局限与勘误
- ★不等于已验证：初判是 README 级证据、未经实验（L4）；G1 表「验证」列六行全是「未验证」（L12-17），G8 的 ★ 也标着「待验证」（L75）。本件是 Phase 2 验证之前的快照，Claude-Code-Game-Studios 的后续结果见 verify-06-ccgs。
- 源件自标的未知项：节点 13 的 torch 适配待实测（L6），torch-maca 适配＝关键未知，由 shortdrama 线先行实测后共享结论（L106）。
- 外求清单四条：Ren'Py 补 clone（L104）；BGM/SFX 生成补 clone＋CPU 可行性验证（L105）；AI 立绘 T2I（L106）；itch.io/Steam 发布工具链 Phase 3 需要时补（L107）。
- 候选池写「14 分类」（L3），正文只列 G1–G13 十三节，差的一类源件未说明。
- 源件未见验收 caveat。
