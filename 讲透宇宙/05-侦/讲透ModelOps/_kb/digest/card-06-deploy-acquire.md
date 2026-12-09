---
unit: card-06-deploy-acquire
title: 06 · 部署与获取：编译转换／推理引擎／分布式训练／KV 压缩／网关路由／模型获取（深研卡）
type: card
source: research/06-deploy-acquire.md
level: 进阶
topics: [推理引擎 serving, PagedAttention, 投机解码, PD 分离, 分布式训练, ZeRO, FSDP2, KV Cache 压缩, LLM 网关路由, GGUF, Hugging Face Hub]
related: [card-01b-compress-merge-context, card-05-automation-management, unit-huggingface-hub, audit-license, doc-00-overview]
---
# E/F 两族部署获取六子家族深研卡（37 行全景＋三层接口约定）
模型到手后的工程环节：格式转换编译／serving／分布式训练／KV 压缩／网关路由／模型获取；给部署选型与跨仓引用当地图。

## 根本价值
回答「模型怎么部署、从哪获取、哪些声明已失效」：37 行全景表逐仓带许可／维护／知识源（L64-104）；交换格式≠编译≠厂商运行时（L10）；8 条勘误含 license=none 六仓实况（L390、L396）；20 条 arXiv 全 ✅＋1 条拒引（L452）。

## 关键结论
- E-conv 三接口约定：标准格式（ONNX 系）／编译器（TVM→MLC-LLM、MLIR→IREE）／权重容器（GGUF 把量化做进格式）（L129）；GGUF 是格式名非工具名、转换逻辑＝llama.cpp 仓内单文件（L394）。
- E-infer 论文主线已成引擎默认底座：PagedAttention 是所有引擎默认（L157）；连续批处理出自 Orca、无 arXiv 版（误引的 2205.05158 实为 MIMO 预失真论文）（L158、L452）；前缀缓存 vLLM 已默认开启（L159）；投机解码内置 n-gram/suffix/EAGLE/DFlash（L160）；PD 分离＋大规模 EP 是 2025-2026 主战场（L161、L408）。
- 引擎两大引用陷阱：DeepSpeed-MII「2.5× vs vLLM」系 2024-01 口径、停更 17 个月（L178、L185）；TGI 维护模式、官方改荐 vLLM/SGLang（L177、L185）。
- 训练三栈无互换性：Megatron（TP+PP+DP+EP+CP）／DeepSpeed ZeRO（JSON 外挂）／FSDP2（框架原生 fully_shard）（L213-215）；HF↔Megatron 断层靠 Bridge 缝合——转换器存在即断层证据（L213、L238）；论文并行数字出自 DGX A100 级 NVLink+IB 拓扑、以太网 8 卡机复现率显著低（L238）；FSDP1/FSDP2 两代并存、教程须锚 torch 版本（L215、L397）。
- KV 压缩 4 仓全停更/近停更（2024-07~2025-07）、活跃实现在引擎内（L13、L399、L411）；H2O 29× 系对 2023 基线的跨代失效声明（L285）；没有方法保证检索精度不降（L285）。
- 网关三层：换协议（LiteLLM/Portkey）／决策（RouteLLM 阈值路由）／基础设施（Kong AI 插件）（L325）；LiteLLM 默认 simple-shuffle——不改配置的「成本感知路由」其实没有在路由（L307、L330）；provider 数三口径（模型/API/提供商）须归一（L325、L330）。
- 三悬案：onnxruntime 远端 404（双证、对照 onnx/onnx 正常）归因无证据，可用性以 PyPI/官网为准（L127、L418）；Megatron-npu「主托管 Gitee」两探 404 未证实、GitHub 镜像 ★2 止 2023-12（L231、L395）；Magpie「调度台」＝yetone/magpie ★42518 Go MIT，与合成数据 magpie-align/Magpie 同名异物（L311、L419）。
- license=none 六仓实况（L396）：TensorRT-LLM 实为 Apache-2.0；Megatron-LM 是 BSD-3-Clause 式 NVIDIA 条款（徽章 Apache 误导）；litellm＝MIT＋enterprise 目录例外；H2O 徽章 MIT 但无 LICENSE 文件；pytorch＝BSD-3-Clause 式；onnxruntime＝MIT。
- F-hub：huggingface_hub 是全链路事实入口（model_info／snapshot_download）（L355）；单点依赖无解药、镜像只解可达性（L377）；Model Card「概念赢、工具死」、MCT 2023-07 归档（L357、L370）。
- 图谱补核（L468-472）：huggingface_hub 图谱 2,226 节点/3,855 边；validate_hf_hub_args 只装饰 105/176 公开方法；「锁 revision」仍是第一原则。

## 去哪查
- L1-6 头部：审收记录（2026-11-28 通过）
- L8-15 §0 结论速览：5 条
- L17-104 §1 问题地图＋全景表 37 行（L64）
- L106-150 §2 E-conv：谱系/横评/批判/选型＋onnxruntime 404 事件（L127）
- L151-205 §3 E-infer：六主线（L153-164）＋横评/批判/选型
- L207-253 §4 E-train：三栈谱系＋Megatron-npu 核查（L231）＋批判/选型
- L255-298 §5 E-kv：三谱系（L257）＋横评/批判/选型
- L300-347 §6 E-gw：四级谱系＋Magpie 核查（L311）＋批判/选型
- L349-388 §7 F-hub：谱系＋横评/批判/选型
- L390-403 §8 勘误 8 条：license=none 六仓实况（L396）
- L404-424 §9 趋势 7 条＋开放 5 项（L418-422）
- L425-456 §10 引用清单：20 条 arXiv 全 ✅＋拒引记录（L452）
- L457-467 §11 下一步：understand 候选 3 仓＋待核实 5 项
- L468-472 §12 〔图谱补核〕（2026-12-09 追加）：huggingface_hub

## 何时来查
- 问「serving／训练栈／网关选哪个仓」→ 先读本 digest，再读 L187／L241／L332 选型节
- 问「license=none 的仓实际什么许可」→ L396（再查 audit-license）
- 问「onnxruntime 404／Megatron-npu／Magpie 悬案」→ L127、L231、L311、L418-422

## 局限与勘误
- 审收记录（L5）：Megatron-LM 许可实为 BSD-3-Clause 式全文（API 判 Other/NOASSERTION）；锚 207 处回源（L454）；Magpie 官方仓已核；onnxruntime PyPI 1.32.0（2026-11-13）仍发版；Gitee API 403 限流、Megatron-npu 维持 ⚠️。
- 开放 5 项（L418-422）：onnxruntime 归因无证据；Magpie 已销案；Megatron-npu 渠道未明；genai 同源性无证据；TGI 后 HF 引擎格局未收口。
- ⚠️／⚡ 照抄不升级：H2O「NeurIPS 2023」仅仓描述自述、abs 页无 venue（L261）；KV 传输中间件独立成层系 ⚡（L408）；AI 网关赛道拥挤系第三方横评 ⚠️、Bifrost 未入线（L414）。
- §12 系静态读源码、未运行（L469）；yetone/magpie 本线未克隆未精读、选型暂不评（L345）。
