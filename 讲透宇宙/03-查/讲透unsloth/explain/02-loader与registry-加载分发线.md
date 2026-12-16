# 02 · loader.py + registry/ —— 用户入口与模型注册分发线

## 角色定位
用户接触 unsloth 的第一行代码就是 `FastLanguageModel.from_pretrained(...)` 或 `FastModel.from_pretrained(...)`。loader.py（1374 行）是两大入口的汇聚地；registry/（972 行）则是模型元数据的户口本，把"HF 上的模型名"翻译成"加载参数 + 架构选择"。

## 内部结构
- **loader.py:121 `class FastLanguageModel(FastLlamaModel)`**：语言模型入口，from_pretrained（:123）签名暴露 `load_in_4bit/load_in_8bit/load_in_16bit/full_finetuning` 四档与 `use_gradient_checkpointing="unsloth"`（字符串枚举）、`offload_embedding` 等开关。
- **loader.py:695 `class FastModel(FastBaseModel)`**：通用入口，:702 from_pretrained 按模型类型自动路由到视觉/文本/语言线。
- **loader.py:1369/1373 `FastVisionModel`/`FastTextModel`**：FastModel 的两个定向子类。
- **registry.py**：`:6 QuantType` 枚举、`:31 ModelInfo` 数据类、`:79 ModelMeta`（组织一批相关模型）、`:95 register_model`（重复注册在 :117 直接抛错）、`:150 _register_models` 批量注册。
- **六厂商文件**：`_llama.py`（125 行，Llama/LlamaVision）、`_qwen.py`（136 行，Qwen/QwenVL/QwenQwQ/QwenQVQ 四个 Info）、`_deepseek.py`（206 行，DeepseekV3/DeepseekR1）、`_gemma.py`、`_mistral.py`、`_phi.py`。

## 外部连接
- loader 依赖 mapper.py（1329 行）做旧模型名→新架构的映射兜底；loader_utils.py 处理下载、本地缓存与量化格式探测；ollama_template_mappers.py 对齐 ollama 聊天模板。
- registry 被 loader 与 save.py 共同消费：加载时查量化类型，保存时判断 GGUF 可行性。
- FastModel 的视觉路由最终落到 vision.py:321 `FastBaseModel.from_pretrained`；嵌入线进 sentence_transformer.py（1853 行）。
- tests/test_model_registry.py 直测注册表行为，是 L03 层的 tested_by 锚。

## 数据流
用户给模型名 → FastLanguageModel.from_pretrained（loader.py:123）→ registry MODEL_REGISTRY 查 ModelInfo（org="unsloth" 且 QuantType.NONE 的条目即 4bit 量化别名，registry.py:29 注释钉版此约定）→ 未命中则走 mapper.py 的映射表 → 确定架构子类后委托 llama.py:2131 主流程加载 → loader_utils.py 处理下载与本地缓存探测。

## 设计决策
1. **入口即子类**：FastLanguageModel 继承 FastLlamaModel 而非组合，让"入口"天然获得全部补丁能力——用户零配置。
2. **注册表防重复**（registry.py:117）：模型条目冲突在导入期就爆炸，宁可崩溃也不静默覆盖，避免映射错乱。
3. **别名约定中心化**：4bit 量化版通过 org 前缀约定（registry.py:29）而非独立条目膨胀注册表。
4. **厂商分文件**：_deepseek/_qwen 等按厂商拆分，新增厂商只加文件不动核心。

## 新人提示
找"我的模型支持吗"先查 registry/ 对应厂商文件的 register_model 调用，再查 mapper.py 兜底表；FastModel 与 FastLanguageModel 的区别是前者会按 config 自动路由（vision.py:321 from_pretrained 处理视觉分支）。from_pretrained 还有 `revision`（锁模型版本）与 `use_exact_model_name`（跳过映射直载原名）两个进阶开关（loader.py:123 签名尾部）；`fix_tokenizer=True` 默认开，会连带走 tokenizer_utils.py:582 的修复链。写测试可参照 tests/test_model_registry.py 的查表断言模式。锚点均 @4cb7229a。
