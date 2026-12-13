---
unit: unit-peft
title: PEFT ONBOARDING（huggingface/peft @eb74a79a）
type: audit
source: ../huggingface_peft/onboarding/ONBOARDING.md
level: 工程
topics: [PEFT, LoRA, 参数高效微调, BaseTuner, 提示学习, 量化后端, merge 可逆性, LoftQ, DeepWiki 勘误, 源码级坑]
related: [card-01a-peft-align-edit-unlearn, doc-00-overview, unit-trl]
---
# PEFT ONBOARDING（huggingface/peft @eb74a79a）
Hugging Face 参数高效微调库：`get_peft_model` 把已训 `nn.Module` 就地改装成只训少量新增参数、其余全冻结（L7）；方法版图由 `PeftType` 45 成员＋`TaskType` 6 成员两张枚举划定（L9）。图谱 16 层／16 步导览／1,974 节点／3,846 边（L3）。

## 根本价值
三条主线读全仓（L13）：注入与包装（注册表是四张空 dict，靠各子包 `register_peft_method` 自填充，L15）；存取与热替换（键名还原沿模块树实走、`auto.py` 白名单拦任意导入、torch.compile 图不重编换秩，L17）；量化统一桥（LoRA 九件量化桥 vs 新 `QuantizationBackend` 协议，L19）。45 个算法子包按数学形态归八大谱系（L9），长尾方法坑密集，选型前必读 §7。

## 关键结论
- 方法版图：`tuners/__init__.py` 46 条子包导入＝45 个算法子包＋`.mixed` 的 `MixedModel`，`__all__` 109 项（L9）；八大谱系＝低秩 LoRA 生态／自适应路由／随机基共享／乘积分解／正交子空间／谱域稀疏／轻量缩放偏置词元／提示学习 KV 前缀，另有 3 个专用优化器（L9）。
- 注入链：`get_peft_model`（`mapping_func.py:105`）按 TaskType 映射到 `PeftModel`（`peft_model.py:134`）或六个任务子类（L15）；具体方法落到 `BaseTuner`／`BaseTunerLayer`（`tuners_utils.py`，2,800 行）（L15）。
- 存取与安全：键名还原沿模块树实走而非字符串替换（L17）；`auto.py` 导入白名单四项拦安全风险（L17）；`hotswap.py`（723 行）支持 torch.compile 图不重编原地换秩（L17）；`transformers_weight_conversion.py` 仅支持 v4→v5 单向转换（L17）。
- 量化两代体系：旧模式每种量化后端一套层子类、LoRA 有 9 个（aqlm/awq/bnb/eetq/gptq/hqq/inc/te/torchao）（L19）；新抽象 `QuantizationBackend`（`quantization_utils.py:44`）五实现（ForwardOnly/Bnb8bit/Bnb4bit/Hqq/Torchao），vera 等新方法已改走该协议（L19）。
- LoftQ 真 bug：基类 `loftq_init(self, adapter_name, config)` 与三处调用 `self.loftq_init(adapter_name)` 签名不符——LoftQ 初始化路径会 TypeError（L41）。
- 注释与实现打架：`peft-cpu` Dockerfile 注释称 GPU 与 multi-staged、实为单阶段 CPU 镜像（L67）；`mixed_model.py:130` 注释称与 `PeftModel` 相同、`:143` 只乘 2（L73）；gralora／miss docstring 分别抄 VeRA／HRA 忘改（L73）。
- 上游缺陷样本：`peft_model.py:2613` 在 try 内直接 return、跳过 `:2619` else 不恢复 `prepare_inputs_for_generation` 备份（L74）；`:2241` 硬编码 `"default"` 适配器名（L74）；XLORA 跳过分支把配置对象与枚举成员比较、恒为真（`tuners_utils.py:343`）（L39）。
- merge 可逆性分谱：加减可逆（lora/loha/lokr/shira）、缓存精确恢复（deft/peanut）、代数逆（glora）、API 层拒绝（shadow/lily/poly）（L72）；共享参数方法序列化靠 `save_projection`/`save_indices` 开关，取舍是「重生成确定性 vs checkpoint 体积」（L72）。
- `AGENTS.md:13` 明言纯代码 agent PR 不允许（L66）；ruff `required-version == 0.16.4` 与 `.pre-commit-config.yaml` 双处钉死（L64）。
- DeepWiki 快照六处不符（L75）：Python 3.9+ 错（`setup.py:67` 实为 >=3.10.0）、`infer_device` 清单漏 mlu、MiSS/HRA/HiRA 三处全称错、`wiki_full.md` 21 处围栏内伪一级标题——引用快照页口径必须对照本地源码。

## 去哪查
- L1-4 头部：钉版与图谱口径
- L5-10 §1 这是什么项目：定位／版本与依赖／八大谱系
- L11-20 §2 五分钟架构：三条主线
- L21-32 §3 目录地图：16 层归并 7 组
- L33-48 §4 核心子系统深读：门面／工具／基座／LoRA／优化器／方法家族／运维
- L49-60 §5 新人第一周路线：16 步导览排 5 天
- L61-68 §6 构建、测试与发布：lint／GPU 测试目标／Docker 双镜像
- L69-76 §7 设计哲学与坑：安全门面／可逆分谱／注释打架／上游缺陷／DeepWiki 勘误
- L77-81 §8 深入索引：精讲与图谱位置
- explain/ 12 篇（覆盖全部 315 个入图文件）：01 根门面与配置／02 工具与存取／03 基座与混合模型／04 LoRA 主线／05 LoRA 量化后端／06 自适应路由／07 随机基共享／08 乘性分解／09 正交子空间／10 谱域稀疏与轻量旁路／11 提示学习／12 脚本 Docker 与 DeepWiki 审计；图谱＝本地克隆 `.understand-anything/knowledge-graph.json`

## 何时来查
- 问「PEFT 一次微调内部怎么走、新方法怎么注册」→ 先读本 digest，再读 L15
- 问「某个长尾适配器方法能不能直接用」→ L74-75 与单元 README 坑清单
- 问「量化模型上 PEFT 走哪条路」→ L19
- 问「DeepWiki 上的 peft 说法能不能直接抄」→ L75

## 局限与勘误
- 锚口径：`tests/`、`examples/`、`docs/source/`、`.github/` 未入图，本文档不给它们的行号锚（L59）。
- 单元 README（次源，不挂行锚）钉：验收 2026-12-13——32 批 61 片全落盘、双 validator 0/0、1,067 锚（ONBOARDING 83＋explain 984）坏=0、merge 回补 255 条 importMap 边 AST 验真 255/255 全真；LT 层摘要曾有 9 层跨层导入方向读反、已订正。`waveft/waverec2d.py:4` 为 EUPL v1.2 与全仓 Apache 2.0 异质、二次分发须注意；waveft 三表失配、`ia3` 量化 unload 抛异常、`psoft` off-by-one 等更多长尾坑见单元 README。
