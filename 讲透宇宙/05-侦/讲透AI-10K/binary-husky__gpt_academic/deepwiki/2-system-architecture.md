<!-- source: DeepWiki mcp.deepwiki.com · repo binary-husky/gpt_academic · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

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



This document describes the overall system architecture of GPT Academic, including the organization of major components, their relationships, and key architectural patterns. It provides a technical overview of how the application orchestrates web UI, plugin execution, LLM integration, and document processing workflows.

**Scope**: This page covers the structural design and interaction patterns between subsystems. For detailed configuration options, see [Configuration System](#7). For plugin development details, see [Plugin Development](#4). For LLM integration specifics, see [LLM Integration](#3).

---

## Core Architecture Overview

GPT Academic implements a layered architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph "Presentation Layer"
        GradioUI["Gradio Web UI<br/>main.py:99-355"]
        ClientJS["Client JavaScript<br/>themes/common.js<br/>themes/welcome.js"]
    end
    
    subgraph "Application Layer"
        ArgsWrapper["ArgsGeneralWrapper<br/>toolbox.py:91-156"]
        UpdateUI["update_ui<br/>toolbox.py:159-189"]
        CatchException["@CatchException<br/>toolbox.py:226-251"]
    end
    
    subgraph "Business Logic Layer"
        PluginRegistry["get_crazy_functions<br/>crazy_functional.py:5-555"]
        CoreFunctional["get_core_functions<br/>core_functional.py"]
        LLMBridge["predict<br/>bridge_all.py"]
    end
    
    subgraph "Infrastructure Layer"
        ConfigLoader["get_conf<br/>shared_utils/config_loader.py"]
        FileHandler["on_file_uploaded<br/>toolbox.py:509-572"]
        KeyManager["select_api_key<br/>shared_utils/key_pattern_manager.py"]
    end
    
    GradioUI --> ArgsWrapper
    ClientJS --> GradioUI
    ArgsWrapper --> CatchException
    CatchException --> PluginRegistry
    CatchException --> CoreFunctional
    PluginRegistry --> LLMBridge
    CoreFunctional --> LLMBridge
    ArgsWrapper --> UpdateUI
    
    LLMBridge --> KeyManager
    ArgsWrapper --> ConfigLoader
    GradioUI --> FileHandler
```

**Sources**: [main.py:1-360](), [toolbox.py:1-1200](), [crazy_functional.py:1-555]()

---

## Component Interactions

### Request Processing Pipeline

The system uses a middleware pattern to normalize and route all user requests through a single entry point:

```mermaid
sequenceDiagram
    participant User
    participant Gradio as "Gradio Event Handler<br/>main.py:222-242"
    participant Wrapper as "ArgsGeneralWrapper<br/>toolbox.py:91-156"
    participant ChatbotCookie as "ChatBotWithCookies<br/>toolbox.py:61-89"
    participant Plugin as "Plugin Function<br/>crazy_functions/*"
    participant Bridge as "predict()<br/>bridge_all.py"
    participant UpdateUI as "update_ui()<br/>toolbox.py:159-189"
    
    User->>Gradio: Click button / Submit
    Gradio->>Wrapper: Pass all UI components
    Wrapper->>Wrapper: Extract txt/txt2<br/>Parse json_history<br/>Build llm_kwargs
    Wrapper->>ChatbotCookie: Create with cookies
    
    alt Plugin Execution
        Wrapper->>Plugin: Execute with normalized args
        Plugin->>Bridge: predict_no_ui_long_connection
        Bridge-->>Plugin: Stream response
        Plugin->>UpdateUI: yield from update_ui
    else Basic Function / Conversation
        Wrapper->>Wrapper: auto_context_clip
        Wrapper->>Bridge: predict()
        Bridge-->>Wrapper: Stream response
        Wrapper->>UpdateUI: yield from update_ui
    end
    
    UpdateUI->>ChatbotCookie: Update cookies["history"]
    UpdateUI-->>Gradio: Yield cookies, chatbot, history, msg
    Gradio-->>User: Display response
```

**Key Responsibilities**:
- **ArgsGeneralWrapper**: Parameter normalization, context clipping, plugin lock handling
- **ChatBotWithCookies**: State preservation across requests via cookies dictionary
- **update_ui**: Interface refresh with state synchronization

**Sources**: [toolbox.py:91-189](), [main.py:216-242]()

---

## State Management Architecture

The application uses a dual-state model to manage both backend logic and frontend persistence:

```mermaid
graph LR
    subgraph "Backend State"
        Cookies["cookies: dict<br/>API keys, user_name,<br/>lock_plugin,<br/>files_to_promote"]
        History["history: list<br/>Conversation pairs<br/>JSON serializable"]
    end
    
    subgraph "Frontend State"
        WebCookieCache["web_cookie_cache<br/>Gradio component<br/>themes/gui_*.py"]
        LocalStorage["Browser localStorage<br/>themes/common.js"]
    end
    
    subgraph "State Transfer"
        AssignUUID["assign_user_uuid<br/>themes/theme.py"]
        LoadCache["load_web_cookie_cache<br/>cookie_manager.py"]
        PersistentInit["persistent_cookie_init<br/>themes/init.js"]
    end
    
    Cookies --> WebCookieCache
    WebCookieCache --> LocalStorage
    LocalStorage --> PersistentInit
    PersistentInit --> LoadCache
    LoadCache --> Cookies
    
    History --> |JSON serialize| Frontend
    Frontend --> |JSON parse| History
    
    AssignUUID --> Cookies
```

**Cookie Structure**:
```python
cookies = {
    'api_key': str,           # Selected API key
    'llm_model': str,         # Current model
    'top_p': float,           # Sampling parameter
    'temperature': float,     # Sampling parameter
    'user_name': str,         # Username from request
    'lock_plugin': str,       # "module->function" for locked plugins
    'files_to_promote': list, # Files ready for download
    'most_recent_uploaded': dict, # Latest upload metadata
    'uuid': uuid.UUID         # Browser session identifier
}
```

**Sources**: [toolbox.py:61-89](), [shared_utils/cookie_manager.py](), [themes/theme.py]()

---

## Plugin Execution Model

### Plugin Registration

Plugins are registered in a centralized dictionary with metadata:

```mermaid
graph TD
    GetCrazy["get_crazy_functions()<br/>crazy_functional.py:5"]
    
    subgraph "Plugin Metadata"
        PluginDict["function_plugins: dict"]
        Metadata["Metadata per plugin:<br/>- Group: str<br/>- Color: str<br/>- AsButton: bool<br/>- AdvancedArgs: bool<br/>- Function: callable<br/>- Class: type"]
    end
    
    subgraph "Plugin Types"
        Legacy["Legacy Plugin<br/>Function-based<br/>HotReload wrapper"]
        Advanced["Advanced Plugin<br/>Class-based<br/>GptAcademicPluginTemplate"]
    end
    
    subgraph "UI Generation"
        Buttons["Button widgets<br/>main.py:150-158"]
        Dropdown["Dropdown menu<br/>main.py:167"]
        SecondaryMenu["Secondary menu<br/>Advanced plugins only"]
    end
    
    GetCrazy --> PluginDict
    PluginDict --> Metadata
    Metadata --> Legacy
    Metadata --> Advanced
    
    Legacy --> Buttons
    Advanced --> Buttons
    Advanced --> SecondaryMenu
    Metadata --> Dropdown
```

**Plugin Execution Flow**:

```mermaid
sequenceDiagram
    participant UI as "Plugin Button<br/>main.py:247-258"
    participant Route as "route()<br/>main.py:280-284"
    participant Wrapper as "ArgsGeneralWrapper<br/>decorated plugin"
    participant Plugin as "Plugin Implementation"
    participant Report as "on_report_generated<br/>toolbox.py:584-598"
    
    UI->>UI: Click event triggers JS
    Note over UI: run_classic_plugin_via_id<br/>or run_advanced_plugin_launch_code
    UI->>Route: Invoke with plugin name
    Route->>Wrapper: Pass all input_combo
    Wrapper->>Plugin: Execute with normalized args
    Plugin->>Plugin: Process input
    Plugin->>Plugin: yield from update_ui
    Plugin-->>Wrapper: Generator stream
    Wrapper-->>Route: Generator stream
    Route-->>UI: Update chatbot
    UI->>Report: Check files_to_promote
    Report->>Report: Move to download zone
    Report-->>UI: Update file_upload widget
```

**HotReload Decorator**: Enables plugin code updates without server restart ([toolbox.py:254-274]())

**Sources**: [crazy_functional.py:5-555](), [main.py:143-258](), [toolbox.py:254-274]()

---

## Configuration Resolution

Configuration values are resolved in a three-tier priority system:

| Priority | Source | Loader | Scope |
|:---:|:---|:---|:---|
| 1 (Highest) | Environment Variables | `os.environ` | Deployment-specific overrides |
| 2 | `config_private.py` | Python import | User-specific secrets |
| 3 (Lowest) | `config.py` | Python import | Default values |

```mermaid
graph TD
    GetConf["get_conf(*keys)<br/>shared_utils/config_loader.py"]
    
    subgraph "Resolution Order"
        EnvCheck["Check os.environ"]
        PrivateCheck["Check config_private.py"]
        PublicCheck["Check config.py"]
    end
    
    subgraph "Caching"
        LRU["@lru_cache decorator<br/>Performance optimization"]
    end
    
    subgraph "Usage Patterns"
        SingleValue["get_conf('API_KEY')"]
        MultiValue["get_conf('API_KEY', 'LLM_MODEL')"]
    end
    
    GetConf --> EnvCheck
    EnvCheck --> |Found| Return
    EnvCheck --> |Not Found| PrivateCheck
    PrivateCheck --> |Found| Return
    PrivateCheck --> |Not Found| PublicCheck
    PublicCheck --> Return
    
    GetConf --> LRU
    
    SingleValue --> GetConf
    MultiValue --> GetConf
```

**Dynamic Configuration Update**: 
- `set_conf(key, value)` modifies runtime configuration ([shared_utils/config_loader.py]())
- Changes persist only for current process lifecycle
- Docker deployments use environment variables exclusively ([docker-compose.yml]())

**Sources**: [config.py:1-477](), [shared_utils/config_loader.py](), [main.py:49-55]()

---

## Gradio Application Block Structure

The main UI is constructed as a hierarchical Gradio Blocks application:

```mermaid
graph TD
    AppBlock["gr.Blocks()<br/>main.py:99"]
    
    subgraph "Layout Structure"
        L1["gr_L1(): Row/DummyWith<br/>main.py:88-93"]
        L2_Left["gr_L2(scale=2)<br/>Chatbot area"]
        L2_Right["gr_L2(scale=1)<br/>Control panel"]
    end
    
    subgraph "Left Panel Components"
        Chatbot["gr.Chatbot<br/>main.py:107"]
        History["history: gr.State<br/>main.py:109"]
    end
    
    subgraph "Right Panel Components"
        InputPanel["Input Area<br/>main.py:111-129"]
        BasicFn["Basic Functions<br/>main.py:131-142"]
        PluginPanel["Plugin Panel<br/>main.py:143-176"]
    end
    
    subgraph "Floating Components"
        Toolbar["Toolbar<br/>themes/gui_toolbar.py"]
        FloatingMenu["Floating Menu<br/>themes/gui_floating_menu.py"]
        AdvancedPlugin["Advanced Plugin UI<br/>themes/gui_advanced_plugin_class.py"]
    end
    
    AppBlock --> L1
    L1 --> L2_Left
    L1 --> L2_Right
    
    L2_Left --> Chatbot
    L2_Left --> History
    
    L2_Right --> InputPanel
    L2_Right --> BasicFn
    L2_Right --> PluginPanel
    
    AppBlock --> Toolbar
    AppBlock --> FloatingMenu
    AppBlock --> AdvancedPlugin
```

**Component Registration Pattern**:
```python
# Event binding (main.py:222-242)
cancel_handles.append(
    submit_btn.click(
        fn=ArgsGeneralWrapper(predict),
        inputs=[*input_combo, gr.State(True)],
        outputs=output_combo
    )
)
```

**Dynamic UI Updates**: JavaScript callbacks handle real-time UI state without server round-trips ([themes/common.js:1-1500]())

**Sources**: [main.py:99-355](), [themes/gui_toolbar.py](), [themes/gui_floating_menu.py]()

---

## Multi-Threading and Concurrency

The system handles concurrent LLM requests through worker pools:

```mermaid
graph TD
    MainThread["Main Thread<br/>Gradio event loop"]
    
    subgraph "Plugin Execution"
        PluginCall["Plugin calls<br/>request_gpt_model_multi_threads<br/>crazy_utils.py"]
        WorkerPool["Worker Pool<br/>DEFAULT_WORKER_NUM threads<br/>config.py:87"]
    end
    
    subgraph "LLM Request Management"
        KeySelection["select_api_key<br/>Round-robin / Random"]
        RateLimiting["Rate limiting per key"]
        ErrorRecovery["Auto-retry with backoff"]
    end
    
    subgraph "State Synchronication"
        MutableDict["mutable: dict<br/>Shared state between threads"]
        StatusUpdates["update_ui called periodically"]
    end
    
    MainThread --> PluginCall
    PluginCall --> WorkerPool
    WorkerPool --> KeySelection
    KeySelection --> RateLimiting
    RateLimiting --> ErrorRecovery
    
    WorkerPool --> MutableDict
    MutableDict --> StatusUpdates
    StatusUpdates --> MainThread
```

**Concurrency Parameters**:

| Parameter | Default | Location | Purpose |
|:---|:---:|:---|:---|
| `DEFAULT_WORKER_NUM` | 8 | config.py:87 | Max parallel LLM requests |
| `CONCURRENT_COUNT` | 100 | config.py:190 | Gradio queue size |
| `MAX_RETRY` | 2 | config.py:154 | Failed request retries |
| `TIMEOUT_SECONDS` | 30 | config.py:142 | Request timeout |

**Thread Safety**: `ChatBotWithCookies` and `mutable` dict provide thread-safe state sharing ([toolbox.py:61-89](), [crazy_utils.py]())

**Sources**: [config.py:87-190](), [crazy_utils.py](), [toolbox.py:61-89]()

---

## File Upload and Processing Pipeline

User file uploads trigger a multi-stage processing workflow:

```mermaid
sequenceDiagram
    participant User
    participant FileWidget as "gr.Files<br/>main.py:175"
    participant Handler as "on_file_uploaded<br/>toolbox.py:509-572"
    participant Extract as "extract_archive<br/>shared_utils/handle_upload.py"
    participant Cleanup as "del_outdated_uploads<br/>toolbox.py:457-473"
    participant Plugin as "Plugin Function"
    participant Promote as "promote_file_to_downloadzone<br/>toolbox.py:417-449"
    
    User->>FileWidget: Upload files
    FileWidget->>Handler: Trigger upload event
    Handler->>Handler: Create user-specific folder<br/>PATH_PRIVATE_UPLOAD/{user}/{timestamp}
    Handler->>Cleanup: Remove files > 1 hour old
    Handler->>Extract: Auto-extract .zip/.tar/.gz
    Extract-->>Handler: Extracted file paths
    Handler->>Handler: Update cookies['most_recent_uploaded']
    Handler-->>FileWidget: Update chatbot with file list
    
    User->>Plugin: Execute plugin
    Plugin->>Plugin: Process files from upload path
    Plugin->>Promote: Move output to download zone
    Promote->>Promote: Add to cookies['files_to_promote']
    Promote-->>Plugin: New file path
    Plugin-->>User: Display download links
```

**Path Structure**:
```
private_upload/{user}/{timestamp}/
    ├── original_file.pdf
    └── archive.zip.extract/
        ├── file1.tex
        └── file2.bib

gpt_log/{user}/downloadzone/
    └── {timestamp}-output.pdf
```

**Security Validation**: `validate_path_safety()` prevents directory traversal attacks ([toolbox.py]())

**Sources**: [toolbox.py:509-572](), [toolbox.py:417-449](), [shared_utils/handle_upload.py]()

---

## Error Handling and Exception Management

The system implements a decorator-based exception handling pattern:

```mermaid
graph TD
    Entry["Function Entry"]
    
    subgraph "CatchException Decorator"
        TryBlock["try:<br/>Execute wrapped function"]
        CatchFriendly["except FriendlyException<br/>User-friendly HTML error"]
        CatchGeneric["except Exception<br/>Full traceback + context"]
    end
    
    subgraph "Error Display"
        Chatbot["Update chatbot[-1]<br/>Show error message"]
        Status["Set status to '异常'"]
        UI["yield from update_ui"]
    end
    
    subgraph "Safety Features"
        TrimPath["trimmed_format_exc<br/>Hide absolute paths"]
        Markdown["Wrap in markdown code block"]
    end
    
    Entry --> TryBlock
    TryBlock --> |Success| Return
    TryBlock --> |FriendlyException| CatchFriendly
    TryBlock --> |Generic Exception| CatchGeneric
    
    CatchFriendly --> TrimPath
    CatchGeneric --> TrimPath
    TrimPath --> Markdown
    Markdown --> Chatbot
    Chatbot --> Status
    Status --> UI
```

**Exception Types**:
- **FriendlyException**: User-facing errors with custom HTML rendering ([toolbox.py:217-223]())
- **Generic Exception**: Unexpected errors with full traceback ([toolbox.py:243-249]())

**Usage Pattern**:
```python
@CatchException
@HotReload
def my_plugin(txt, llm_kwargs, plugin_kwargs, chatbot, history, ...):
    # Plugin implementation
    if invalid_input:
        raise FriendlyException("请检查输入格式")
    # ... rest of logic
```

**Sources**: [toolbox.py:226-251](), [toolbox.py:204-214]()

---

## Initialization and Startup Sequence

Application startup follows a deterministic sequence:

```mermaid
sequenceDiagram
    participant Main as "main()<br/>main.py:35"
    participant Config as "get_conf<br/>config_loader.py"
    participant Proxy as "check_proxy<br/>check_proxy.py"
    participant Theme as "adjust_theme<br/>themes/theme.py"
    participant Blocks as "gr.Blocks<br/>main.py:99"
    participant Delayed as "run_delayed_tasks<br/>main.py:335-351"
    participant Server as "start_app<br/>fastapi_server.py"
    
    Main->>Main: enable_log()
    Main->>Config: Load configuration
    Config-->>Main: proxies, WEB_PORT, etc.
    Main->>Proxy: check_proxy(proxies)
    Proxy-->>Main: proxy_info
    Main->>Theme: adjust_theme()
    Theme-->>Main: set_theme
    
    Main->>Blocks: Build UI components
    Blocks->>Blocks: Register event handlers
    Blocks->>Blocks: Load JavaScript init code
    Blocks-->>Main: app_block
    
    Main->>Delayed: Start background tasks
    par Parallel Execution
        Delayed->>Delayed: auto_update() (t=0s)
        Delayed->>Delayed: open_browser() (t=2s)
        Delayed->>Delayed: warm_up_modules() (t=6s)
    end
    
    Main->>Server: start_app(app_block, ...)
    Server->>Server: Mount FastAPI routes
    Server->>Server: Start uvicorn server
    Server-->>Main: Server running
```

**Background Tasks**:
- **auto_update**: Check for new version on GitHub ([check_proxy.py]())
- **warm_up_modules**: Preload tiktoken and NLTK data ([check_proxy.py]())
- **open_browser**: Launch default browser (if `AUTO_OPEN_BROWSER=True`)

**JavaScript Initialization**: `GptAcademicJavaScriptInit()` sets dark mode, fonts, and welcome screen ([main.py:331](), [themes/init.js]())

**Sources**: [main.py:35-356](), [check_proxy.py](), [shared_utils/fastapi_server.py]()

---

## Summary

GPT Academic's architecture is designed for extensibility and modularity:

**Key Architectural Patterns**:
1. **Middleware Pattern**: `ArgsGeneralWrapper` normalizes all request paths
2. **Plugin Registry**: Centralized plugin metadata with dynamic loading
3. **State Management**: Cookie-based backend state + localStorage frontend persistence  
4. **Bridge Pattern**: Unified LLM interface abstracts provider differences
5. **Decorator Pattern**: `@CatchException`, `@HotReload`, `@CatchException` for cross-cutting concerns

**Scalability Considerations**:
- Multi-threading for parallel LLM requests (configured via `DEFAULT_WORKER_NUM`)
- File upload cleanup prevents disk exhaustion ([toolbox.py:457-473]())
- LRU caching for configuration lookups ([shared_utils/config_loader.py]())
- Stateless request handling enables horizontal scaling

**Extension Points**:
- Add plugins via `crazy_functional.py` registration
- Add LLM providers via `bridge_all.py` model registry
- Add UI themes via `themes/` directory
- Add languages via `multi_language.py` translation mappings

For implementation details of specific subsystems, refer to the child sections in this wiki.

---

