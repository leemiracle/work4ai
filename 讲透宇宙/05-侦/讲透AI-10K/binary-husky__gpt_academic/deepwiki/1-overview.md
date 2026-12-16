<!-- source: DeepWiki mcp.deepwiki.com · repo binary-husky/gpt_academic · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.py](config.py)
- [crazy_functional.py](crazy_functional.py)
- [main.py](main.py)
- [requirements.txt](requirements.txt)
- [themes/common.css](themes/common.css)
- [themes/common.js](themes/common.js)
- [themes/welcome.js](themes/welcome.js)
- [toolbox.py](toolbox.py)
- [version](version)

</details>



## Purpose and Scope

GPT Academic is an LLM-powered web application designed to accelerate academic research and development workflows. The system provides a Gradio-based interface for interacting with multiple large language model providers, with specialized plugins for academic tasks including PDF/LaTeX translation, code analysis, paper summarization, and document processing.

This document provides a high-level overview of the system architecture, core components, and design patterns. For detailed information on specific subsystems:
- Application initialization and lifecycle: see [Application Core](#2.1)
- Plugin development and registration: see [Plugin System Architecture](#2.3)
- LLM provider integration: see [LLM Integration](#3)
- Configuration options: see [Configuration System](#7)
- Deployment procedures: see [Deployment](#8)

**Current Version**: 4.00 ([version:2]())

**Primary Dependencies**:
- Gradio 3.32.15 (custom build) for web UI ([requirements.txt:1]())
- FastAPI 0.110 for backend services ([requirements.txt:2]())
- Multiple LLM SDKs (OpenAI, Anthropic, Zhipuai, DashScope) ([requirements.txt:10,14,23]())

Sources: [README.md:1-62](), [version:1-5](), [requirements.txt:1-46]()

---

## System Architecture Overview

GPT Academic implements a modular, layered architecture designed for extensibility and multi-provider LLM integration. The system follows a request-response pattern where user inputs flow through middleware, plugin handlers, and LLM bridges before returning formatted responses.

### Component Topology

```mermaid
graph TB
    subgraph UI["User Interface Layer"]
        Main["main.py<br/>Gradio Application"]
        CommonJS["themes/common.js<br/>Client-Side Logic"]
        WelcomeJS["themes/welcome.js<br/>Welcome Screen"]
    end
    
    subgraph Core["Application Core"]
        Toolbox["toolbox.py<br/>ArgsGeneralWrapper<br/>ChatBotWithCookies<br/>update_ui"]
        Config["config.py<br/>get_conf<br/>Configuration Priority"]
        CheckProxy["check_proxy.py<br/>Proxy Management<br/>Auto-Update"]
    end
    
    subgraph Plugins["Plugin Ecosystem"]
        CrazyFunctional["crazy_functional.py<br/>get_crazy_functions<br/>Plugin Registry"]
        PluginImpls["crazy_functions/*<br/>Plugin Implementations"]
        CrazyUtils["crazy_utils.py<br/>Multi-threading<br/>request_gpt_model_multi_threads"]
    end
    
    subgraph LLM["LLM Integration Layer"]
        BridgeAll["bridge_all.py<br/>predict<br/>predict_no_ui_long_connection"]
        BridgeChatGPT["bridge_chatgpt.py<br/>OpenAI Integration"]
        BridgeAzure["bridge_azure.py<br/>Azure OpenAI"]
        KeyManager["key_pattern_manager.py<br/>select_api_key"]
    end
    
    subgraph Processing["Document Processing"]
        ParsePDF["parse_pdf.py<br/>GROBID Integration"]
        LaTeXActions["latex_actions.py<br/>LaTeX Processing"]
        BreakdownTxt["breakdown_txt.py<br/>Token Segmentation"]
        MarkdownFormat["advanced_markdown_format.py<br/>markdown_convertion"]
    end
    
    Main --> Toolbox
    Main --> Config
    Main --> CrazyFunctional
    CommonJS --> Main
    WelcomeJS --> Main
    
    Toolbox --> BridgeAll
    CrazyFunctional --> PluginImpls
    PluginImpls --> CrazyUtils
    PluginImpls --> ParsePDF
    PluginImpls --> LaTeXActions
    
    CrazyUtils --> BridgeAll
    BridgeAll --> BridgeChatGPT
    BridgeAll --> BridgeAzure
    BridgeAll --> KeyManager
    
    ParsePDF --> BreakdownTxt
    LaTeXActions --> BreakdownTxt
    BridgeAll --> MarkdownFormat
    
    Config --> CheckProxy
```

**Architecture Characteristics**:

| Layer | Primary Responsibility | Key Files | Importance Score |
|:---:|:---|:---|:---:|
| User Interface | Gradio UI rendering, client-side interactions | `main.py`, `themes/common.js` | 604.48 |
| Application Core | Request routing, configuration, utilities | `toolbox.py`, `config.py` | 604.48 |
| Plugin Ecosystem | Extensible functionality, plugin registration | `crazy_functional.py`, `crazy_functions/*` | 604.48 |
| LLM Integration | Multi-provider abstraction, API key management | `bridge_all.py`, `bridge_chatgpt.py` | 252.28 |
| Document Processing | PDF/LaTeX parsing, text segmentation | `parse_pdf.py`, `latex_actions.py` | 186.41 |

Sources: [main.py:1-360](), [toolbox.py:1-150](), [crazy_functional.py:1-100](), [config.py:1-100]()

---

## Directory Structure and Key Files

```mermaid
graph LR
    Root["/"]
    
    Root --> MainPy["main.py"]
    Root --> ConfigPy["config.py"]
    Root --> ToolboxPy["toolbox.py"]
    Root --> CrazyFunctionalPy["crazy_functional.py"]
    
    Root --> Themes["themes/"]
    Themes --> CommonJS["common.js"]
    Themes --> WelcomeJS["welcome.js"]
    Themes --> CommonCSS["common.css"]
    
    Root --> CrazyFunctions["crazy_functions/"]
    CrazyFunctions --> PDFTranslate["批量翻译PDF文档"]
    CrazyFunctions --> LaTeXFunction["Latex_Function.py"]
    CrazyFunctions --> InternetGPT["Internet_GPT.py"]
    
    Root --> RequestLLMs["request_llms/"]
    RequestLLMs --> BridgeAll["bridge_all.py"]
    RequestLLMs --> BridgeChatGPT["bridge_chatgpt.py"]
    RequestLLMs --> BridgeAzure["bridge_azure.py"]
    
    Root --> SharedUtils["shared_utils/"]
    SharedUtils --> ConfigLoader["config_loader.py"]
    SharedUtils --> KeyPatternMgr["key_pattern_manager.py"]
    SharedUtils --> AdvancedMD["advanced_markdown_format.py"]
```

**Critical File Mapping**:

| Component | File Path | Primary Classes/Functions |
|:---|:---|:---|
| Application Entry | `main.py` | `main()`, Gradio block setup |
| Configuration | `config.py` | 232+ configuration variables |
| Request Middleware | `toolbox.py` | `ArgsGeneralWrapper`, `ChatBotWithCookies`, `update_ui()` |
| Plugin Registry | `crazy_functional.py` | `get_crazy_functions()` → `dict[str, PluginMetadata]` |
| LLM Abstraction | `request_llms/bridge_all.py` | `predict()`, `predict_no_ui_long_connection()` |
| Multi-threading | `crazy_utils.py` | `request_gpt_model_multi_threads()` |
| Markdown Rendering | `shared_utils/advanced_markdown_format.py` | `markdown_convertion()` |
| Client Logic | `themes/common.js` | `chatbotContentChanged()`, `addCopyButton()` |

Sources: [main.py:1-360](), [toolbox.py:1-200](), [crazy_functional.py:1-500](), [themes/common.js:1-100]()

---

## Core Request Flow

The system processes user requests through a multi-stage pipeline involving middleware transformation, plugin execution, LLM API calls, and response formatting.

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio UI<br/>(main.py:99-332)"
    participant ArgsWrapper as "ArgsGeneralWrapper<br/>(toolbox.py:91-156)"
    participant Plugin as "Plugin Function<br/>(crazy_functions/*)"
    participant CrazyUtils as "crazy_utils.py<br/>request_gpt_model_multi_threads"
    participant BridgeAll as "bridge_all.py<br/>predict / predict_no_ui"
    participant Provider as "LLM Provider<br/>(OpenAI/Azure/etc)"
    participant Markdown as "markdown_convertion<br/>(advanced_markdown_format.py)"
    
    User->>GradioUI: Input text + click button
    Note over GradioUI: Route determined by<br/>button type
    
    GradioUI->>ArgsWrapper: cookies, max_length, llm_model, txt, etc.
    Note over ArgsWrapper: Normalize parameters<br/>Extract user context
    
    alt Basic Conversation
        ArgsWrapper->>BridgeAll: predict(input, llm_kwargs)
        BridgeAll->>Provider: Stream API request
        Provider-->>BridgeAll: Yield response chunks
        BridgeAll-->>ArgsWrapper: Stream chunks
    else Plugin Function
        ArgsWrapper->>Plugin: Execute plugin logic
        Plugin->>CrazyUtils: request_gpt_model_multi_threads
        Note over CrazyUtils: Parallel requests<br/>with watchdog
        CrazyUtils->>BridgeAll: Multiple predict_no_ui calls
        BridgeAll->>Provider: Parallel API requests
        Provider-->>BridgeAll: Multiple responses
        BridgeAll-->>CrazyUtils: Results array
        CrazyUtils-->>Plugin: Aggregated results
        Plugin->>Plugin: Post-process outputs
    end
    
    ArgsWrapper->>Markdown: markdown_convertion(result)
    Markdown-->>ArgsWrapper: Formatted HTML
    ArgsWrapper->>GradioUI: update_ui(chatbot, history)
    GradioUI-->>User: Display response
```

**Request Flow Components**:

1. **Entry Point**: `main.py` Gradio blocks ([main.py:99-332]())
2. **Middleware**: `ArgsGeneralWrapper` decorator normalizes inputs ([toolbox.py:91-156]())
3. **Plugin Routing**: `crazy_functional.py` maps button clicks to functions ([crazy_functional.py:5-500]())
4. **LLM Bridge**: `bridge_all.py` abstracts provider differences ([request_llms/bridge_all.py]())
5. **Response Formatting**: `markdown_convertion()` renders output ([shared_utils/advanced_markdown_format.py]())

Sources: [main.py:219-298](), [toolbox.py:91-156](), [crazy_functional.py:1-100]()

---

## Configuration System Architecture

GPT Academic implements a three-tier configuration priority system enabling flexible deployment across different environments.

```mermaid
graph TB
    EnvVars["Environment Variables<br/>Highest Priority<br/>docker-compose.yml"]
    PrivateConfig["config_private.py<br/>User-Specific Overrides<br/>Git-Ignored"]
    PublicConfig["config.py<br/>Default Values<br/>Version Controlled"]
    
    Runtime["get_conf() Runtime Loader<br/>(shared_utils/config_loader.py)"]
    
    EnvVars -->|Override| Runtime
    PrivateConfig -->|Override| Runtime
    PublicConfig -->|Default| Runtime
    
    Runtime --> APIKeys["API_KEY<br/>LLM_MODEL<br/>AVAIL_LLM_MODELS"]
    Runtime --> Network["USE_PROXY<br/>proxies<br/>API_URL_REDIRECT"]
    Runtime --> UI["THEME<br/>DARK_MODE<br/>LAYOUT"]
    Runtime --> Paths["PATH_PRIVATE_UPLOAD<br/>PATH_LOGGING<br/>ARXIV_CACHE_DIR"]
    Runtime --> Azure["AZURE_CFG_ARRAY<br/>Dynamic Model Switching"]
    
    style EnvVars fill:#e1f5ff
    style Runtime fill:#fff4e1
```

**Configuration Priority** ([config.py:2-8]()):
1. **Environment Variables** (Highest) - Docker deployments, CI/CD
2. **config_private.py** (Medium) - User-specific secrets (not version-controlled)
3. **config.py** (Lowest) - Default values and documentation

**Key Configuration Groups**:

| Category | Key Variables | Purpose |
|:---|:---|:---|
| LLM Provider | `API_KEY`, `LLM_MODEL`, `AVAIL_LLM_MODELS` | Model selection and API credentials |
| Azure | `AZURE_CFG_ARRAY`, `AZURE_ENDPOINT`, `AZURE_ENGINE` | Multi-deployment Azure configuration |
| Network | `USE_PROXY`, `proxies`, `API_URL_REDIRECT` | Proxy and URL redirection |
| UI Appearance | `THEME`, `DARK_MODE`, `LAYOUT`, `CHATBOT_HEIGHT` | Interface customization |
| File Paths | `PATH_PRIVATE_UPLOAD`, `PATH_LOGGING`, `ARXIV_CACHE_DIR` | Storage locations |
| Performance | `DEFAULT_WORKER_NUM`, `TIMEOUT_SECONDS`, `MAX_RETRY` | Concurrency and retry logic |

**Configuration Loading** ([toolbox.py:602-620]()):
```python
# Example: get_conf retrieves configuration with priority resolution
API_KEY, LLM_MODEL = get_conf("API_KEY", "LLM_MODEL")
# Checks: os.environ → config_private → config
```

Sources: [config.py:1-477](), [toolbox.py:602-620](), [README.md:156-161]()

---

## Plugin Architecture

The plugin system provides extensibility through a registry-based architecture supporting both legacy function-based plugins and modern class-based plugins with advanced UI generation.

```mermaid
graph TB
    Registry["get_crazy_functions()<br/>(crazy_functional.py:5-500)"]
    
    Registry --> PluginMeta["Plugin Metadata Dict"]
    
    PluginMeta --> Group["Group: 对话/编程/学术/智能体"]
    PluginMeta --> Color["Color: stop/primary/secondary"]
    PluginMeta --> AsButton["AsButton: True/False"]
    PluginMeta --> Function["Function: Legacy callable"]
    PluginMeta --> Class["Class: GptAcademicPluginTemplate"]
    PluginMeta --> AdvancedArgs["AdvancedArgs: Requires user input"]
    
    Function --> HotReload["@HotReload Decorator<br/>(toolbox.py:254-274)"]
    Function --> CatchException["@CatchException Decorator<br/>(toolbox.py:226-251)"]
    
    Class --> AdvancedPlugin["Advanced Plugin Class<br/>Custom UI Generation"]
    
    HotReload --> PluginImpl["Plugin Implementation<br/>(crazy_functions/*)"]
    CatchException --> PluginImpl
    AdvancedPlugin --> PluginImpl
    
    PluginImpl --> PDFTranslate["批量翻译PDF文档<br/>PDF_Translate.py"]
    PluginImpl --> ArxivLocal["Arxiv_Localize<br/>Latex_Function_Wrap.py"]
    PluginImpl --> InternetGPT["连接网络回答问题<br/>Internet_GPT.py"]
    PluginImpl --> VoidTerminal["Void_Terminal<br/>Natural Language Plugin Dispatch"]
```

**Plugin Registration Pattern** ([crazy_functional.py:57-394]()):

```python
function_plugins = {
    "Arxiv论文翻译": {
        "Group": "学术",                    # Plugin category
        "Color": "stop",                    # Button color
        "AsButton": True,                   # Show as button
        "Info": "ArXiv论文精细翻译",         # Tooltip
        "Function": HotReload(Latex翻译),   # Legacy interface
        "Class": Arxiv_Localize,            # New class-based interface
        "AdvancedArgs": True,               # Requires additional input
        "ArgsReminder": "自定义翻译命令..."  # Advanced arg prompt
    }
}
```

**Plugin Execution Flow**:

1. **Registration**: `get_crazy_functions()` returns plugin metadata dict
2. **UI Generation**: `main.py` creates Gradio buttons from metadata ([main.py:143-177]())
3. **Invocation**: Button click triggers plugin function/class ([main.py:247-258]())
4. **Decoration**: `@HotReload` enables code hot-swapping ([toolbox.py:254-274]())
5. **Error Handling**: `@CatchException` catches and displays errors ([toolbox.py:226-251]())

**Built-in Plugin Categories**:

| Category | Example Plugins | Count |
|:---|:---|:---:|
| 对话 (Conversation) | `虚空终端`, `保存当前的对话`, `询问多个GPT模型` | ~10 |
| 编程 (Programming) | `解析整个Python项目`, `注释Python项目`, `翻译README` | ~15 |
| 学术 (Academic) | `Arxiv论文翻译`, `PDF论文翻译`, `批量总结PDF文档` | ~20 |
| 智能体 (Agent) | `多媒体智能体`, `虚空终端` | ~5 |

Sources: [crazy_functional.py:1-500](), [toolbox.py:254-274](), [main.py:143-258]()

---

## LLM Provider Integration

The system abstracts differences between LLM providers through a unified bridge interface, supporting 20+ models from OpenAI, Azure, Chinese providers (Qwen, GLM, DeepSeek), and open-source models.

```mermaid
graph TB
    UserInput["User Input + llm_kwargs"]
    
    BridgeAll["bridge_all.py<br/>predict() / predict_no_ui_long_connection()"]
    
    ModelInfo["model_info Registry<br/>Max Tokens, Endpoint, Key Pattern"]
    
    KeyManager["key_pattern_manager.py<br/>select_api_key()"]
    
    UserInput --> BridgeAll
    BridgeAll --> ModelInfo
    BridgeAll --> KeyManager
    
    ModelInfo --> ChatGPT["bridge_chatgpt.py<br/>OpenAI GPT-3.5/4/4o"]
    ModelInfo --> Azure["bridge_azure.py<br/>Azure OpenAI<br/>AZURE_CFG_ARRAY"]
    ModelInfo --> Qwen["bridge_qwen.py<br/>DashScope Qwen-Max"]
    ModelInfo --> DeepSeek["bridge_deepseek.py<br/>DeepSeek-Coder/Reasoner"]
    ModelInfo --> GLM["bridge_glm.py<br/>Zhipuai GLM-4"]
    ModelInfo --> Local["bridge_local.py<br/>ChatGLM/MOSS Local Models"]
    
    KeyManager --> KeyValidation["Validate API Key Format<br/>is_any_api_key()"]
    KeyManager --> KeySelection["Multi-Key Load Balancing<br/>Round-Robin Selection"]
    
    ChatGPT --> OpenAI["OpenAI API"]
    Azure --> AzureAPI["Azure OpenAI API"]
    Qwen --> DashScope["DashScope API"]
    DeepSeek --> DeepSeekAPI["DeepSeek API"]
    GLM --> ZhipuAI["Zhipuai API"]
    Local --> LocalInference["Local Model Inference"]
```

**Bridge Interface** ([request_llms/bridge_all.py]()):

| Function | Purpose | Streaming |
|:---|:---|:---:|
| `predict()` | Standard LLM call with UI updates | ✓ |
| `predict_no_ui()` | Background LLM call without UI | ✗ |
| `predict_no_ui_long_connection()` | Long-running requests with timeout | ✗ |

**Supported Model Families** ([config.py:40-50]()):

```python
AVAIL_LLM_MODELS = [
    "qwen-max", "o1-mini", "o1-preview", 
    "gpt-4o", "gpt-4o-mini", "gpt-4-turbo",
    "gpt-3.5-turbo-16k", "azure-gpt-3.5",
    "glm-4", "glm-4v", "chatglm3", "chatglm4",
    "deepseek-chat", "deepseek-coder", "deepseek-reasoner",
    "gemini-1.5-pro", # ... 20+ more models
]
```

**API Key Management** ([shared_utils/key_pattern_manager.py]()):
- **Multi-key support**: Comma-separated API keys for load balancing
- **Provider detection**: Regex patterns identify provider from key format
- **Automatic selection**: `select_api_key()` chooses appropriate key for model
- **Validation**: `is_any_api_key()` checks key format validity

**Azure Multi-Deployment** ([config.py:232]()):
```python
AZURE_CFG_ARRAY = {
    "azure-gpt-35": {
        "AZURE_ENDPOINT": "https://xxx.openai.azure.com/",
        "AZURE_API_KEY": "xxx",
        "AZURE_ENGINE": "deployment-name"
    }
    # Multiple Azure deployments with dynamic switching
}
```

Sources: [config.py:38-74](), [README.md:62-74](), [toolbox.py:23-24]()

---

## Document Processing Pipeline

GPT Academic includes specialized pipelines for academic document processing, particularly PDF and LaTeX translation with compilation verification.

```mermaid
graph LR
    Input["PDF/LaTeX/ArxivID Input"]
    
    Input --> ArxivCheck{ArxivID?}
    
    ArxivCheck -->|Yes| ArxivDown["arxiv_download<br/>Fetch LaTeX Source"]
    ArxivCheck -->|No| PDFInput["Direct PDF Input"]
    
    ArxivDown --> CloudCheck["check_gptac_cloud<br/>Check Translation Cache"]
    CloudCheck -->|Cache Miss| ParseTeX["parse_pdf<br/>GROBID Extraction"]
    
    PDFInput --> OCR{Need OCR?}
    OCR -->|Yes| Mathpix["Mathpix/Doc2X API<br/>PDF to LaTeX"]
    OCR -->|No| ParseTeX
    
    Mathpix --> ParseTeX
    
    ParseTeX --> FindMain["find_main_tex_file<br/>Locate Entry Point"]
    FindMain --> MergeFiles["merge_tex_files<br/>Combine Multi-File Project"]
    MergeFiles --> Split["Latex精细分解与转化<br/>Mask: PRESERVE vs TRANSFORM"]
    Split --> Token["breakdown_text_to_satisfy_token_limit<br/>Token-Based Segmentation"]
    
    Token --> MultiThread["request_gpt_model_multi_threads<br/>Parallel Translation"]
    MultiThread --> Aggregate["Merge Results<br/>Handle Errors"]
    
    Aggregate --> CompileOrig["Compile Original<br/>pdflatex/xelatex"]
    CompileOrig --> CompileTrans["Compile Translated"]
    CompileTrans --> ErrorCheck{Compilation OK?}
    
    ErrorCheck -->|No| ErrorRecovery["remove_buggy_lines<br/>Progressive Error Recovery<br/>Max 32 Attempts"]
    ErrorRecovery --> CompileTrans
    
    ErrorCheck -->|Yes| Diff["latexdiff<br/>Generate Comparison"]
    Diff --> MergePDF["merge_pdfs<br/>Side-by-Side Output"]
    
    MergePDF --> Upload{allow_cloudio?}
    Upload -->|Yes| CloudUpload["upload_to_gptac_cloud<br/>Community Sharing"]
    Upload -->|No| Promote["promote_file_to_downloadzone"]
```

**Key Processing Components**:

1. **PDF Parsing** ([crazy_functions/parse_pdf.py]()):
   - GROBID integration for structure extraction
   - Mathpix/Doc2X for OCR-based PDF-to-LaTeX
   - Nougat for academic paper parsing

2. **LaTeX Decomposition** ([crazy_functions/latex_actions.py]()):
   - Character-level masking (PRESERVE vs TRANSFORM)
   - Equation/figure/table preservation
   - Multi-file project merging ([latex_actions.py:find_main_tex_file]())

3. **Token Segmentation** ([crazy_functions/breakdown_txt.py]()):
   - Token-aware text splitting
   - Context-preserving boundaries
   - Multi-stage segmentation strategy

4. **Compilation Verification** ([crazy_functions/Latex_Function.py]()):
   - Progressive error recovery (5→10→15 lines)
   - Log file parsing for error locations
   - Up to 32 retry attempts with backoff

5. **Cloud Caching** ([toolbox.py:check_gptac_cloud]()):
   - Community translation sharing ("人人为我，我为人人")
   - Cache via agent-matrix.com
   - Privacy-preserving upload

**Translation Quality Features**:
- **Terminology consistency**: Custom translation commands via `AdvancedArgs`
- **Comparison output**: `latexdiff` generates side-by-side PDF
- **Error resilience**: Automatic rollback of problematic sections
- **Multi-format support**: PDF, LaTeX, Arxiv ID inputs

Sources: [crazy_functional.py:115-384](), [README.md:64-77]()

---

## Security and File Management

The system implements defense-in-depth security for file uploads and access control based on user isolation.

```mermaid
graph TB
    UserUpload["User File Upload"]
    
    UserUpload --> OnUpload["on_file_uploaded<br/>(toolbox.py:509-572)"]
    
    OnUpload --> CreatePath["Create User-Specific Path<br/>PATH_PRIVATE_UPLOAD/{user}/{timestamp}"]
    OnUpload --> ExtractArchive["extract_archive<br/>Auto-Unzip .zip/.tar"]
    OnUpload --> CleanupOld["del_outdated_uploads<br/>Remove Files > 1 Hour"]
    
    CreatePath --> PathValidation{Path Safe?}
    
    PathValidation --> CheckSensitive["Check Sensitive Directories<br/>PATH_LOGGING, PATH_PRIVATE_UPLOAD"]
    CheckSensitive --> ExtractUser["Extract username from path"]
    ExtractUser --> Whitelist{User in whitelist?}
    
    Whitelist -->|No| Deny["FriendlyException<br/>Access Denied"]
    Whitelist -->|Yes| FastAPI["FastAPI Route Protection<br/>/file={path}"]
    
    FastAPI --> BlockHTTP{Starts with http://?}
    BlockHTTP -->|Yes| Deny
    BlockHTTP -->|No| BlockTraversal{Contains '../'?}
    BlockTraversal -->|Yes| Deny
    BlockTraversal -->|No| BlockPycache{Contains __pycache__?}
    BlockPycache -->|Yes| Deny
    BlockPycache -->|No| Allow["Serve File"]
    
    Allow --> PromoteFile["promote_file_to_downloadzone<br/>(toolbox.py:417-449)"]
    PromoteFile --> DownloadZone["gpt_log/{user}/downloadzone/"]
```

**Security Mechanisms**:

1. **User Isolation** ([toolbox.py:509-572]()):
   - Per-user upload directories: `PATH_PRIVATE_UPLOAD/{username}/{timestamp}/`
   - Per-user logging: `PATH_LOGGING/{username}/`
   - Default user fallback: `default_user_name = "default_user"` ([toolbox.py:45]())

2. **Path Validation** ([toolbox.py:validate_path_safety]()):
   - Normalization: `os.path.relpath()` prevents traversal
   - Sensitive directory checks: PATH_LOGGING, PATH_PRIVATE_UPLOAD, tests/
   - User whitelist: current user, `'autogen'`, `'arxiv_cache'`, `default_user_name`

3. **FastAPI Route Protection** ([shared_utils/fastapi_server.py]()):
   - SSRF prevention: Block URLs starting with `http://`
   - Path traversal blocks: Reject paths containing `../`
   - System file blocks: Reject `__pycache__` directories
   - Token validation: Extract `access-token` from cookies

4. **File Lifecycle** ([toolbox.py:457-473]()):
   - **Upload**: Move to user-specific timestamped directory
   - **Extract**: Auto-extract .zip/.tar archives
   - **Cleanup**: Delete files older than 1 hour (`del_outdated_uploads`)
   - **Promote**: Copy to download zone for user retrieval

**Access Control Whitelist** ([toolbox.py]()):
- **Current user**: From `request.username` or cookies
- **`'autogen'`**: Bot-generated content (AutoGen plugin)
- **`'arxiv_cache'`**: Community-shared paper cache
- **`default_user_name`**: Anonymous/default user

**File Organization**:

| Directory | Purpose | Retention |
|:---|:---|:---|
| `PATH_PRIVATE_UPLOAD/{user}/` | Temporary uploads | 1 hour |
| `PATH_LOGGING/{user}/` | User-specific logs | Persistent |
| `gpt_log/{user}/downloadzone/` | Output files for download | User-managed |
| `ARXIV_CACHE_DIR/` | Shared paper cache | Persistent |

Sources: [toolbox.py:509-620](), [config.py:326-334]()

---

## Key Design Patterns

### 1. ArgsGeneralWrapper Middleware Pattern

The `ArgsGeneralWrapper` decorator ([toolbox.py:91-156]()) transforms Gradio's UI component outputs into a normalized parameter structure for all plugins and core functions.

**Transformation Flow**:
```
Gradio Outputs (12 parameters)
  ↓ ArgsGeneralWrapper
  ↓ Extract: txt, txt2, chatbot, history, system_prompt, etc.
  ↓ Normalize: merge txt/txt2, parse JSON history
  ↓ Build: ChatBotWithCookies, llm_kwargs, plugin_kwargs
  ↓
Standardized Plugin Interface
```

**Usage Example**:
```python
@ArgsGeneralWrapper
def my_plugin(txt, llm_kwargs, plugin_kwargs, chatbot_with_cookie, history, system_prompt, request):
    # txt: user input (merged from txt/txt2)
    # llm_kwargs: {api_key, llm_model, top_p, temperature, max_length}
    # chatbot_with_cookie: ChatBotWithCookies with user context
    # history: list of conversation turns
    yield from update_ui(chatbot_with_cookie, history, msg="Processing...")
```

Sources: [toolbox.py:91-156](), [main.py:219-242]()

### 2. ChatBotWithCookies State Management

The `ChatBotWithCookies` class ([toolbox.py:61-90]()) extends Python's `list` to carry conversation history plus user-specific cookies (state).

**Cookie Structure**:
```python
cookies = {
    'api_key': selected_api_key,
    'llm_model': current_model,
    'top_p': sampling_top_p,
    'temperature': sampling_temperature,
    'user_name': username,
    'lock_plugin': 'module->function' or None,  # Plugin lock state
    'files_to_promote': [file_paths],            # Pending downloads
    'most_recent_uploaded': {                    # Last upload metadata
        'path': upload_path,
        'time': timestamp,
        'time_str': formatted_time
    }
}
```

**State Propagation**:
- Forward: `yield from update_ui(chatbot, history)` → Frontend receives cookies
- Backward: Frontend cookies persist across requests
- Isolation: Each browser tab has unique `uuid` cookie

Sources: [toolbox.py:61-90](), [toolbox.py:159-190]()

### 3. HotReload Plugin Development

The `@HotReload` decorator ([toolbox.py:254-274]()) enables live code updates without server restart by reimporting the plugin module on each invocation.

**Implementation**:
```python
def HotReload(f):
    if get_conf("PLUGIN_HOT_RELOAD"):
        @wraps(f)
        def decorated(*args, **kwargs):
            fn_name = f.__name__
            f_hot_reload = getattr(importlib.reload(inspect.getmodule(f)), fn_name)
            yield from f_hot_reload(*args, **kwargs)
        return decorated
    else:
        return f  # No-op in production
```

**Use Case**: During plugin development, modify plugin code and immediately test without restarting `main.py`.

**Configuration**: `PLUGIN_HOT_RELOAD = False` ([config.py:343]())

Sources: [toolbox.py:254-274](), [config.py:343]()

### 4. Multi-Threaded LLM Request Pattern

The `request_gpt_model_multi_threads()` function ([crazy_utils.py]()) executes parallel LLM requests with sophisticated error recovery:

**Features**:
- **Parallel execution**: Multiple LLM calls simultaneously
- **Watchdog monitoring**: Detects stalled requests
- **Token overflow handling**: Auto-retry with reduced context
- **Error recovery**: Exponential backoff with max retries
- **Mutable state communication**: Shared dict for inter-thread updates

**Invocation Example**:
```python
# From plugin code
gpt_response_collection = yield from request_gpt_model_multi_threads(
    inputs_array=text_chunks,                # List of input texts
    inputs_show_user_array=display_texts,    # User-facing display
    llm_kwargs=llm_kwargs,                   # LLM config
    chatbot_with_cookie=chatbot,             # State container
    history_array=[[]]*len(text_chunks),     # Per-chunk history
    sys_prompt_array=prompts,                # System prompts
    max_workers=8,                           # Thread pool size
    scroller_max_len=100,                    # UI update throttling
    handle_token_overflow=True,              # Enable overflow recovery
    retry_times_at_unknown_error=3           # Retry count
)
```

Sources: [crazy_functional.py:300-400]() (usage examples in plugins)

### 5. Configuration Priority System

The three-tier configuration loading ([config.py:2-8]()) enables deployment flexibility:

**Resolution Order**:
```python
# shared_utils/config_loader.py: get_conf()
1. Check environment variable (e.g., os.environ['API_KEY'])
2. Check config_private.py (user secrets, git-ignored)
3. Check config.py (defaults, version-controlled)
```

**Deployment Scenarios**:
- **Development**: Use `config_private.py` for local API keys
- **Docker**: Pass secrets via environment variables ([docker-compose.yml]())
- **CI/CD**: Inject config via env vars without code changes

Sources: [config.py:1-8](), [README.md:156-161]()

---

## Summary

GPT Academic is a **Gradio-based multi-LLM academic assistant** with modular architecture supporting:

**Core Capabilities**:
- Multi-provider LLM integration (OpenAI, Azure, Qwen, GLM, DeepSeek, etc.)
- Extensible plugin system with hot-reload development
- Academic document processing (PDF/LaTeX translation, compilation verification)
- Multi-threaded parallel LLM requests with error recovery
- User-isolated file management with security controls

**Key Technical Characteristics**:
- **Entry Point**: `main.py` orchestrates Gradio UI ([main.py:35-359]())
- **Configuration**: Three-tier priority system ([config.py:2-8]())
- **Request Flow**: `ArgsGeneralWrapper` → Plugin/Core → `bridge_all.py` → LLM Provider
- **State Management**: `ChatBotWithCookies` carries user context across requests
- **Plugin Registry**: `get_crazy_functions()` returns 50+ plugin metadata entries
- **Security**: Per-user file isolation with path validation and route protection

**Deployment Flexibility**:
- Direct Python execution with virtual environments (venv, conda, uv)
- Docker images: NoLocal (API-only), Full (CUDA+LaTeX), With-LLM (local models)
- Environment variable configuration for production deployments

**Version**: 4.00 with optimized Dockerfile builds and new GUI frontend coming soon ([version:1-5]()).

Sources: [README.md:1-462](), [main.py:1-360](), [config.py:1-477](), [crazy_functional.py:1-500](), [toolbox.py:1-620]()

---

