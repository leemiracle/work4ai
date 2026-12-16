# 05 — Hackathon2023 ControlNet 主线与 vendored mmcv/mmseg 孤岛

## 角色定位
`Hackathon2023/controlnet/`（122 件，图谱 L14）是第三届决赛主战场：把 SD+ControlNet 全链路 TRT 化。它携带图谱最大的 vendored 孤岛——`annotator/uniformer/` 下 327 件冻结第三方栈（L15），为语义分割注释器供血。

## 内部结构
模型核心 `cldm/cldm.py`（509 行）：`:19` `class ControlledUnetModel(UNetModel)`、`:66` `class ControlNet(nn.Module)`、`:170` `input_hint_block`（hint 特征注入块）、`:306` forward。工厂 `cldm/model.py`（29 行）经 OmegaConf instantiate 建 cldm。导出铺路的 monkeypatch 在 `cldm/hack.py`：`:16` 替换 `ldm.modules.attention.CrossAttention.forward` 为 sliced 版，`:23` 替换 `FrozenCLIPEmbedder.forward`，`:30` 起是 hacked CLIP 前向的 tokenize/transformer_encode 闭包。`export_onnx.py` 把模型拆四模块导出：`CLIPNet:25`、`GuidedHintNet:53`、`ControlNet:66`、`Decoder:156`（`:20` load_state_dict 硬编码 `/home/player/...` 路径是参赛环境残留）。推理两级入口：`canny2image_TRT.py`（240 行普通路径）与 `infer_cudagraph.py`（CUDA Graph 路径）；11 个 `gradio_*.py` 演示入口覆盖 canny/hed/depth/pose/seg 等注释器组合。

插件线 `plugin/`：自研 groupNormPlugin（groupNormPlugin.cpp/.h + groupNormKernel.cu/.h + groupNormPluginCommon.h）+ `common/` vendored 的 BERT plugin 公共头（BasePlugin/BaseCreator）。注释器线 `annotator/`：`util.py:9` HWC3（灰度/BGR→三通道）、`:28` resize_image、`:6` annotator_ckpts_path 是公共底座；canny/hed/mlsd/openpose/midas 五类小注释器 + uniformer 语义分割。

## 外部连接
vendored 孤岛三方块：mmcv 170 个 .py（runner/parallel/ops）、mmseg 100 个 .py（24 种 decode_heads+十大骨干）、mmcv_custom+configs 45 件实验配置。`uniformer/mmcv/__init__.py` 近空壳（仅版权声明，刻意不 import torch 使 mmcv 可独立使用）；`mmcv/utils/ext_loader.py` 是全部 mmcv-ops 动态库入口（惰性编译 _ext）；`mmseg/models/builder.py` 挂 MODELS 主 registry 派生 BACKBONES/NECKS/HEADS/LOSSES/SEGMENTORS 五视图。ldm 侧 38 件含 `ldm/modules/diffusionmodules/util.py`（make_beta_schedule/ddim 参数）与**第二份 MiDaS 拷贝**（`ldm/modules/midas/` 与 `annotator/midas/` 同构，前者无 LICENSE）。`ldm/util.py` 的 instantiate_from_config/get_obj_from_str 是全仓 config→对象反射核心。

## 数据流
输入图 → annotator（canny/uniformer 等）出 hint → ControlNet（cldm.py）算 control_outputs/中间特征 → ControlledUnetModel 注入 UNet 去噪 → DDIMSampler（`cldm/ddim_hacked.py`，420 行）循环采样 → 输出图。TRT 化后四模块各自成引擎，CUDA Graph 路径把采样循环的 launch 开销压掉。

## 设计决策
① monkeypatch 而非改上游源码——hack.py 集中管理导出补丁，原模型代码保持可 diff；② 四模块拆分导出而非整图——规避整张 SD 图的超大 engine 与动态形状灾难；③ vendored 整栈冻结（327 件不随上游演化）换取"黑客松仓库自包含可复现"；④ groupNorm 自研插件因 TRT 当时无原生 GroupNorm 高效实现。

## 新人提示
先读 `Hackathon2023/controlnet/HACKATHON.md` 与 README 拿赛题语境，再按"annotator 产 hint → cldm 前向 → export_onnx 四模块 → canny2image_TRT 推理"走一遍；改 mmcv/mmseg 岛内代码前认清它是冻结依赖（升级策略=整块替换）；两份 MiDaS 拷贝改一处要检查另一处是否受影响；`export_onnx.py:20` 的绝对路径需按本机改。
