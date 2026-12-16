<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnlp/dspy · page 6 Configuration & Integration · fetched 2026-11-19 -->

# Configuration & Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/utils/configure.md](docs/docs/api/utils/configure.md)
- [dspy/dsp/utils/settings.py](dspy/dsp/utils/settings.py)
- [dspy/predict/parallel.py](dspy/predict/parallel.py)
- [dspy/utils/parallelizer.py](dspy/utils/parallelizer.py)
- [tests/predict/test_parallel.py](tests/predict/test_parallel.py)
- [tests/utils/test_parallelizer.py](tests/utils/test_parallelizer.py)
- [tests/utils/test_settings.py](tests/utils/test_settings.py)

</details>



This page covers system configuration, external integrations, model providers, retrieval backends, observability tools, and deployment considerations for DSPy. It serves as an overview linking to detailed child pages for each subsystem.

For detailed treatment of each topic, see the sub-pages: [Settings & Configuration Management](#6.1), [Model Providers & Custom Engines](#6.2), [Vector Databases & Retrieval](#6.3), [Observability & Monitoring](#6.4), [External Framework Integration](#6.5), and [Model Context Protocol (MCP)](#6.6).

---

## 6.1 Settings & Configuration Management

DSPy manages global runtime configuration through a thread-safe singleton pattern implemented by the `Settings` class in `dspy/dsp/utils/settings.py` [dspy/dsp/utils/settings.py:55-58](). Global settings include default language models (`lm`), adapters (`adapter`), retrieval models (`rm`), thread counts, and tracking flags [dspy/dsp/utils/settings.py:15-40]().

Configuration is updated via `dspy.configure(**kwargs)` [dspy/dsp/utils/settings.py:169-170](), which restricts direct modifications to the initial owner thread or task to avoid race conditions [dspy/dsp/utils/settings.py:121-168](). For temporary overrides across threads, async tasks, or parallel blocks, users employ `dspy.context(...)`, which leverages `contextvars.ContextVar` (`thread_local_overrides`) to isolate state [dspy/dsp/utils/settings.py:50-62](), [tests/utils/test_settings.py:31-39]().

**Diagram: Configuration Architecture and Context Flow**
```mermaid
graph TD
    UserCode["UserCode"] -->|calls| Configure["dspy.configure()"]
    Configure -->|updates| SettingsSingleton["dspy.dsp.utils.settings.Settings"]
    SettingsSingleton -->|stores in| MainConfig["main_thread_config (dotdict)"]
    
    UserCode -->|uses block| Context["dspy.context()"]
    Context -->|sets| ThreadOverrides["thread_local_overrides (ContextVar)"]
    
    ThreadOverrides -->|propagates to| ParallelExec["dspy.utils.parallelizer.ParallelExecutor"]
    ThreadOverrides -->|propagates to| AsyncTasks["Async Tasks / asyncio.gather"]
```
Sources: [dspy/dsp/utils/settings.py:15-48](), [dspy/dsp/utils/settings.py:51-65](), [dspy/dsp/utils/settings.py:117-145]()

For a deep dive into configuration options, singletons, and thread isolation, see [Settings & Configuration Management](#6.1).

---

## 6.2 Model Providers & Custom Engines

Language model interactions in DSPy are mediated through the `dspy.LM` class and the underlying engine layer. The architecture abstracts provider-specific APIs (such as OpenAI, Anthropic, Gemini, Databricks, and local SGLang endpoints) into a normalized request-response contract (`complete(Request) -> Response`) [dspy/dsp/utils/settings.py:16](). 

Custom engines and the LiteLLM compatibility path allow seamless integration of new backends while preserving telemetry, cost tracking, and caching behaviors.

**Diagram: Model Provider & Engine Architecture**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / Completion Request"]
    end

    subgraph "Code Entity Space"
        LMClass["dspy.LM"] --> EngineLayer["dspy/clients/engines (LM15Engine / AsyncLM15Engine)"]
        EngineLayer --> Provider["dspy/clients/provider.Provider"]
        Provider --> OAI["OpenAIProvider"]
        Provider --> Local["LocalProvider"]
        Provider --> DB["DatabricksProvider"]
    end

    subgraph "External Backends"
        OAI --> OpenAIAPI["OpenAI API"]
        Local --> SGLang["sglang.launch_server"]
        DB --> DBServing["Databricks Serving"]
    end

    UserPrompt --> LMClass
```
Sources: [dspy/clients/provider.py:12-80](), [tests/utils/test_settings.py:14-16]()

For details on provider integrations, custom engines, and the normalized LM API, see [Model Providers & Custom Engines](#6.2).

---

## 6.3 Vector Databases & Retrieval

Retrieval-augmented generation (RAG) workflows in DSPy rely on retrieval models configured via the `rm` setting [dspy/dsp/utils/settings.py:18]() or passed explicitly to retrieval modules. The framework supports integrations with backends like ColBERTv2, Weaviate, and Databricks vector search indices.

The `Embedder` class and specialized retrievers handle document encoding, vector similarity searches, and integration into retrieval-augmented predictors.

Sources: [dspy/dsp/utils/settings.py:15-18]()

For implementation details on retrievers and vector database adapters, see [Vector Databases & Retrieval](#6.3).

---

## 6.4 Observability & Monitoring

DSPy provides robust mechanisms for monitoring execution, tracking token usage, inspecting history, and registering custom callbacks [dspy/dsp/utils/settings.py:20-29](). 

Key capabilities include:
*   **Callbacks**: Hooking into module lifecycle events (`on_module_start`, `on_module_end`) via `dspy.settings.callbacks` [dspy/dsp/utils/settings.py:21](), [tests/predict/test_parallel.py:58-70]().
*   **Tracing & History**: Recording inputs, outputs, and intermediate states across execution graphs for debugging [dspy/dsp/utils/settings.py:20]().
*   **Usage Tracking**: Aggregating token consumption globally via `track_usage` and `usage_tracker` [dspy/dsp/utils/settings.py:25-26]().

Sources: [dspy/dsp/utils/settings.py:20-29](), [tests/predict/test_parallel.py:58-70]()

For complete details on setting up tracing, logging, and callbacks, see [Observability & Monitoring](#6.4).

---

## 6.5 External Framework Integration

DSPy integrates with external Python ecosystems through optional dependencies. These integrations allow users to leverage third-party libraries for prompt optimization (e.g., Optuna), experiment tracking (e.g., MLflow), workflow orchestration (e.g., LangChain), and production serving via FastAPI.

Sources: [dspy/dsp/utils/settings.py:15-40]()

For usage examples and configuration guides, see [External Framework Integration](#6.5).

---

## 6.6 Model Context Protocol (MCP)

DSPy supports the Model Context Protocol (MCP) to standardize tool discovery and execution. Utilities like `convert_mcp_tool` bridge MCP tool schemas with DSPy’s native `Tool` representations, allowing seamless execution against active `mcp.ClientSession` instances.

Sources: [docs/docs/api/utils/configure.md:1-35]()

For asynchronous session handling and MCP v2 compatibility details, see [Model Context Protocol (MCP)](#6.6).

---

