# 讲透 smolagents

> huggingface/smolagents @227ef5e4 · v1.27.0.dev0 · "Agents that think in code!"
> HuggingFace 官方极简 agent 框架：核心逻辑约一千行，动作=python 代码块，AST 解释器+四档云沙箱保安全。

## 全链状态

| 阶段 | 状态 | 产物 |
|---|---|---|
| 批分析（26/26 批，8 分片） | ✅ | 仓内 `.understand-anything/intermediate/`（finalize 后已清，scan-result 留存） |
| merge | ✅ | 703 节点/1520 边（4 条 toctree 前缀错位悬空边手工回补：document:→config:） |
| layers | ✅ | 15 层，188 file 级节点全集断言通过 |
| tour | ✅ | 16 步 |
| finalize | ✅ | `knowledge-graph.json` 703n/1520e/15 层/16 步，validator 0 issues 0 warnings |
| fingerprints | ✅ | 182 文件基线 @227ef5e4 |
| onboarding | ✅ | `onboarding/ONBOARDING.md`（8 节，40+ 锚全源码核实） |
| explain | ✅ | 6 篇（`explain/`，六节结构，2000-3500 字符/篇） |

## 分层地图（15 层）

| 层 | 名 | 规模 |
|---|---|---|
| L01 | 项目根与社区配置 | 13 |
| L02 | CI/CD 流水线 | 12 |
| L03 | 包入口与公共设施 | 5 |
| L04 | agents 核心引擎 | 3 |
| L05 | 模型层 | 1 |
| L06 | 工具体系 | 4 |
| L07 | 代码执行引擎 | 2 |
| L08 | 提示词模板 | 3 |
| L09 | 交互界面与浏览器 | 2 |
| L10 | 序列化 | 1 |
| L11 | 测试体系 | 27 |
| L12 | 基础示例集 | 17 |
| L13 | open_deep_research 与基准评测 | 17 |
| L14 | 英文文档树 | 25 |
| L15 | 多语言文档树（es/hi/ko/zh） | 56 |

## 源码级实证勘误（读码防坑）

1. **`serialization.py:397/401` 的「重复类」是假象**——真类 SerializationError/SafeSerializer 在 L39/L45；L397/401 是 f-string 字典模板内的字符串（inspect.getsource 取真类源码嵌进模板生成沙箱版），静态分析会误报。
2. **`OpenAIServerModel` 不是独立类**——`models.py:1796` 一行别名赋值 `OpenAIServerModel = OpenAIModel`（AzureOpenAIServerModel 同理 L1856）。
3. **`__init__.py:20` 防循环依赖注释实证**——agents 必须先于 cli 导入（"Above noqa avoids a circular dependency due to cli.py"），cli 排在再导出序列最后（L32）。
4. **内置工具是 11 个不是 4 个**——default_tools.py 除 FinalAnswer/PythonInterpreter/UserInput 外还有 DuckDuckGo/Google/ApiWebSearch/WebSearch 四搜索 + VisitWebpage/WikipediaSearch/SpeechToText。
5. **远程沙箱是四档不是文档常说的 E2B 一档**——remote_executors.py 实有 E2BExecutor:335/DockerExecutor:551/ModalExecutor:726/BlaxelExecutor:859，README 官方并列四选项。
6. **GAIA 评测线有 o1 特调分支**——run_gaia.py:52 默认 model-id=o1，:188 `if model_id == "o1":` 对推理模型做提示词绕行。
7. **conftest 全局静音范式**——tests/conftest.py:10 pytest_plugins 动态加载 fixtures（:9 是注释行，锚勿写 :9），:13 起 autouse fixture patch MultiStepAgent.__init__ 强制 verbosity_level=OFF。
8. **local_python_executor 不是 exec()**——AST 逐节点求值解释器（evaluate_* 函数族），DANGEROUS_MODULES:130/DANGEROUS_FUNCTIONS:143 双黑名单 + build_import_tree:360 白名单。

## explain 索引

- explain-01-agents.py.md —— 心脏：MultiStepAgent 主循环与双范式
- explain-02-tools.py.md —— 工具体系三元组（tools/default_tools/tool_validation）
- explain-03-models.py.md —— 模型供应商矩阵与流式通道
- explain-04-python-executor.md —— AST 安全解释器与四档云沙箱
- explain-05-memory-monitoring-serialization.md —— 记忆/监控/checkpoint 三件套
- explain-06-ecosystem-interfaces.md —— 生态接口层（MCP/Gradio/CLI）

2026-11-17 · understand 流水线全链收官
