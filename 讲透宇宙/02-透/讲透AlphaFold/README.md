# 讲透 AlphaFold · understand 图谱全链产物

> google-deepmind/alphafold @c77e5d2a（JAX 实现）· 图谱 2026-11-18 · 真源仓内 .understand-anything/

## 状态

| 产物 | 规模 | 状态 |
|---|---|---|
| knowledge-graph.json | **542 节点 / 1217 边 / 13 层 / 16 步 tour** | ✅ validator 0 issues 0 warnings |
| fingerprints | 117 文件 @c77e5d2a | ✅ |
| ONBOARDING.md | 8 节 | ✅ |
| explain/ | 6 篇（runmodel/features/evoformer/structure/relax/config 主链） | ✅ 锚抽验 10/10 |

## 备注
- 节点构成：file 106 + service 10（Dockerfile 十阶段）+ document 7 + config 3；符号节点 function 303 + class 113
- 独立复核记录见仓内 .understand-anything/PROGRESS.md（id/悬空/层引用/行号锚/imports 五项验证）
