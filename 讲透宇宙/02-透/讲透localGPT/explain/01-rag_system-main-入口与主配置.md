# 01 rag_system/main.py —— CLI 入口与全系统主配置

## 角色定位

`rag_system/main.py`（369 行）是 rag_system 包的双重门面：既是**唯一主配置源**（所有管线的模型与参数都从这里出发），又是**交互式 CLI 入口**（`python -m rag_system.main` 弹菜单：索引/聊天/图谱/API 启动四路）。`rag_system/factory.py`（81 行）是它的配套装配工厂，把配置变成可运行的 Agent 与 IndexingPipeline 实例。图谱中两者构成 L03 层"包骨架与 CLI 入口"，被 L08 API 服务与 L10 脚本双向消费。

## 内部结构

配置区（L29-120）自上而下四段：
- `LLM_BACKEND`（L29）：`os.getenv("LLM_BACKEND", "ollama")`，可切 `watsonx`；
- `OLLAMA_CONFIG`（L32-36）：主力 `qwen3:8b` + 轻量路由 `qwen3:0.6b`，host 默认 `localhost:11434`；
- `WATSONX_CONFIG`（L38-44）：云端 granite-13b-chat-v2 主力，**轻量模型选了 granite-8b-japanese**（L43，一个面向日语的模型干英文 enrichment 活，选型值得玩味）；
- `EXTERNAL_MODELS`（L47-52）：HF 直载四件套——`Qwen/Qwen3-Embedding-0.6B`（1024 维，注释标明 fresh start）、`answerdotai/answerai-colbert-small-v1` 重排、`Qwen/Qwen-VL-Chat` 视觉、`BAAI/bge-reranker-base` 重排兜底。

`PIPELINE_CONFIGS`（L58 起）定义 default/fast/balanced/indexing 四套预设，default 档开齐 hybrid 检索（dense 0.7 权重 + BM25）、AI 重排、查询分解（max_sub_queries=3）、引用验证、上下文富化，语义缓存阈值 0.98（L108）。

菜单区：`run_indexing`（L242）、`run_chat`（L264）、`show_graph`（L283）、`run_api_server`（L313）、`main`（L318）交互循环；`validate_model_config`（L211）做配置一致性体检。

## 外部连接

- `factory.py:10` 反向 import 本文件的 PIPELINE_CONFIGS/OLLAMA_CONFIG/LLM_BACKEND/WATSONX_CONFIG——工厂不自持配置；
- `rag_system/__init__.py:33` 的 `_hf_auto_login` 处理 HF 私有门禁模型登录（L66 包加载即执行）；
- `system_health_check.py:24-60` 与 `backend/server.py:17`（`from rag_system.main import PIPELINE_CONFIGS`）都把这里当配置唯一真源。

## 数据流

CLI 路径：`main()` 菜单 → `run_indexing(docs_path)` → L251 构造 `IndexingPipeline(PIPELINE_CONFIGS[config_mode])` → L261 `indexing_pipeline.process_documents(pdf_files)`。API 路径：`api_server.handle_index` → `factory.get_indexing_pipeline()`（factory.py:50-80）→ 同一份 PIPELINE_CONFIGS。

## 设计决策

1. **配置中心化**：注释明言 "MASTER configuration … to prevent conflicts"，所有组件引用同一字典，避免嵌入模型名散落各处漂移。
2. **本地导入防循环**：`run_indexing` 内 `from rag_system.pipelines... import IndexingPipeline` 放函数体内（L247 注释 "avoid circular dependencies"），factory 同款手法。
3. **factory 双后端对称**：get_agent（L3-48）与 get_indexing_pipeline（L50-80）都按 LLM_BACKEND 分流，WatsonX 缺 key 直接 ValueError（L18-22）快速失败。

## 新人提示

**CLI 索引是死路**：L251 只传 1 参而构造器要 3 必选参（indexing_pipeline.py:14 `def __init__(self, config, ollama_client, ollama_config)`）→ 必 TypeError；L261 调的 `process_documents` 方法**全仓不存在**（正确入口 `run(file_paths=…)`，indexing_pipeline.py:131；`process_documents` 全仓唯一出现处就是这行调用）。要看正确装配看 `factory.py:80` `IndexingPipeline(config, llm_client, llm_config)`。另外 `run_chat` 里 `Agent(PIPELINE_CONFIGS['default'], ollama_client, OLLAMA_CONFIG)`（L279）是三参正确姿势——同一个文件里对错两种调用并存，正是双代代码演进的历史层积。
