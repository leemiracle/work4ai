# 讲透 shap-e（openai/shap-e）

OpenAI Shap-E：文生 3D / 图生 3D 潜空间扩散系统（arXiv 2305.02463）。两阶段架构——transmitter 把 3D 资产编码成 latent，latent 空间条件扩散生成；latent 经 MetaModule 参数注入展开为 NeRF/SDF 双头模型。

## 全链状态

| 步骤 | 状态 | 产物 |
|---|---|---|
| understand 图谱 | ✅ 完成 | 仓内 `/usr-data/data2/repos/agent-repos/openai/shap-e/.understand-anything/knowledge-graph.json` |
| merge | ✅ 294n/659e 零丢失 | assembled-graph（已清理） |
| layers | ✅ 13 层 | 77 file 节点全覆盖断言通过 |
| tour | ✅ 15 步 | 98 个节点引用 |
| finalize | ✅ 0 issues 0 warnings | fingerprints 77 文件 @5013101 |
| onboarding | ✅ 8 节 | `onboarding/ONBOARDING.md`（44 锚） |
| explain | ✅ 6 篇 | `explain/`（六节结构，共 34 锚） |
| 锚终验 | ✅ 79/79 全过 | basename 消歧+全限定改写 |

## 图谱规格

- **commit**：5013101（normalize_scene bug fix #60）
- **节点/边**：294 节点（74 file + 105 function + 112 class + 3 document）/ 660 边
- **13 层**：L01 门面文档 → L02 util → L03 渲染数据结构 → L04 raycast → L05 Blender → L06 nn 基元 → L07 STF → L08 NeRF/NeRSTF → L09 transmitter → L10 generation → L11 diffusion → L12 模型装配 → L13 examples
- **15 步 tour**：T01 门面 → T02 模型工厂 → T03 notebook → T04 sample_latents → T05 高斯扩散 → T06 Karras → T07 transformer → T08 perceiver/适配 → T09 CLIP → T10 transmitter → T11 latent 工程 → T12 nn 积木 → T13 NeRF 体渲染 → T14 NeRSTF 双头 → T15 渲染基础设施

## explain 目录

| 篇 | 主题 |
|---|---|
| 01 | gaussian_diffusion.py — 扩散数学引擎（1143 行 improved-diffusion 移植） |
| 02 | transmitter 契约与 latent 工程（base/bottleneck/params_proj 三件套） |
| 03 | channels_encoder.py — transmitter 主战场（959 行仓内最大文件+unroll 训练） |
| 04 | nerstf/ — NeRSTF 双头模型与渲染器（论文核心创新） |
| 05 | nn/meta.py+ops.py — MetaModule 参数注入与积木箱 |
| 06 | rendering/blender/ — 离线渲染数据工厂（BLENDER_PATH 实名勘误） |

## 源码级勘误钉版

- **BLENDER_PATH 环境变量实名**（blender/render.py:135 `os.getenv("BLENDER_PATH", None)`）——不存在 `BLNDER_BINARY` 之类的名字；报错文案自带提示（:144）。
- **models/nn/__init__.py 是全仓唯一非空 barrel**（`from .meta import *; from .ops import *`），其余 12 个 `__init__.py` 全空。
- **notebook 图覆盖为零是扫描器局限**：examples 对 util/transmitter 的 13 条 depends_on 边为工人手工补录。
- **direction_dependent_shape=True 是历史包袱**（nerstf/mlp.py 构造参数注释明示「To be able to load old models」）——视线方向参与 SDF 预测物理上不自然，注释建议未来模型设 False。
- **仓内无训练入口**：训练脚本在 OpenAI 内部，本仓定位是推理+transmitter 复现；`training_losses` 在本仓视角下是文档化代码。

## 消费入口

```bash
REPO=/usr-data/data2/repos/agent-repos/openai/shap-e
python3 -c "
import json
kg = json.load(open('$REPO/.understand-anything/knowledge-graph.json'))
print(kg['project'], len(kg['nodes']), len(kg['edges']))
"
```

生成于 2026-11-12 · understand 流水线全链（merge→phase4→手写 layers/tour→finalize→onboarding→explain→归档）
