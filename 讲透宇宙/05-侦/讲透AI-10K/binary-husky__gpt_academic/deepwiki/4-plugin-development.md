<!-- source: DeepWiki mcp.deepwiki.com · repo binary-husky/gpt_academic · page 4 Plugin Development · fetched 2026-11-19 -->

# Plugin Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.py](config.py)
- [crazy_functional.py](crazy_functional.py)
- [crazy_functions/crazy_utils.py](crazy_functions/crazy_utils.py)
- [crazy_functions/pdf_fns/parse_pdf.py](crazy_functions/pdf_fns/parse_pdf.py)
- [main.py](main.py)
- [requirements.txt](requirements.txt)
- [toolbox.py](toolbox.py)

</details>



This page provides comprehensive guidance for developing custom plugins for GPT Academic. Plugins extend the application's functionality by adding specialized processing capabilities, from document translation to code analysis to internet search integration.

**Scope**: This document covers the plugin system architecture, registration process, execution models, and available utilities. For detailed tutorials, see [Simple Function-Based Plugins](#4.2) and [Advanced Class-Based Plugins](#4.3). For utility function reference, see [Plugin Utilities Reference](#4.4). For information about the multi-threaded LLM request system that plugins utilize, see [Multi-threaded Request Execution](#3.3).

---

## Plugin System Overview

The plugin system in GPT Academic is designed for extensibility and modularity. All plugins are registered in a central registry and can be invoked through the UI or programmatically.

### Plugin Architecture

```mermaid
graph TB
    Registry["get_crazy_functions()<br/>[crazy_functional.py:5-762]"]
    PluginDict["function_plugins dict<br/>Key: Display Name<br/>Value: Metadata dict"]
    
    subgraph "Plugin Metadata Structure"
        Meta["Plugin Metadata Dictionary"]
        Group["Group: str<br/>e.g. '对话|编程|学术|智能体'"]
        Color["Color: str<br/>e.g. 'stop', 'secondary'"]
        AsButton["AsButton: bool<br/>Visible as button"]
        Info["Info: str<br/>Tooltip description"]
        Function["Function: callable<br/>Legacy execution path"]
        Class["Class: GptAcademicPluginTemplate<br/>Advanced plugin class"]
        AdvancedArgs["AdvancedArgs: bool<br/>Has parameter input"]
        ArgsReminder["ArgsReminder: str<br/>Parameter prompt text"]
    end
    
    subgraph "Registration Flow"
        Import["Import plugin functions<br/>[crazy_functional.py:6-54]"]
        BuildDict["Build function_plugins dict<br/>[crazy_functional.py:57-762]"]
        SetDefaults["Set default values<br/>[crazy_functional.py:752-761]"]
    end
    
    subgraph "UI Integration"
        MainLoad["main.py loads plugins<br/>[main.py:71-73]"]
        CreateButtons["Create plugin buttons<br/>[main.py:150-158]"]
        RegisterCallbacks["Register click callbacks<br/>[main.py:247-258]"]
    end
    
    Registry --> PluginDict
    PluginDict --> Meta
    Meta --> Group
    Meta --> Color
    Meta --> AsButton
    Meta --> Info
    Meta --> Function
    Meta --> Class
    Meta --> AdvancedArgs
    Meta --> ArgsReminder
    
    Import --> BuildDict
    BuildDict --> SetDefaults
    SetDefaults --> Registry
    
    Registry --> MainLoad
    MainLoad --> CreateButtons
    CreateButtons --> RegisterCallbacks
```

**Sources**: [crazy_functional.py:1-762](), [main.py:71-73](), [main.py:150-158](), [main.py:247-258]()

---

## Plugin Registration and Metadata

Plugins are registered by adding entries to the `function_plugins` dictionary returned by `get_crazy_functions()` in [crazy_functional.py:5-762]().

### Metadata Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `Group` | `str` | No (default: "对话") | Plugin category, pipe-separated for multiple groups |
| `Color` | `str` | No (default: "secondary") | Button color: "stop", "primary", "secondary" |
| `AsButton` | `bool` | No (default: True) | Whether to display as visible button |
| `Info` | `str` | No | Tooltip text shown on hover |
| `Function` | `callable` | Conditional | Legacy function-based plugin entry point |
| `Class` | `type` | Conditional | Advanced class-based plugin (must inherit from template) |
| `AdvancedArgs` | `bool` | No (default: False) | Enable advanced parameter input area |
| `ArgsReminder` | `str` | No | Prompt text for advanced parameter input |

At least one of `Function` or `Class` must be provided.

### Registration Example

```python
# From crazy_functional.py:72-78
"解析整个Python项目": {
    "Group": "编程",
    "Color": "stop",
    "AsButton": True,
    "Info": "解析一个Python项目的所有源文件(.py) | 输入参数为路径",
    "Function": HotReload(解析一个Python项目),
},
```

**Sources**: [crazy_functional.py:57-762](), [crazy_functional.py:752-761]()

---

## Plugin Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant GradioUI["Gradio UI<br/>[main.py]"]
    participant ArgsWrapper["ArgsGeneralWrapper<br/>[toolbox.py:91-156]"]
    participant HotReload["@HotReload<br/>[toolbox.py:254-274]"]
    participant CatchException["@CatchException<br/>[toolbox.py:226-251]"]
    participant Plugin["Plugin Function/Class"]
    participant CrazyUtils["crazy_utils.py"]
    participant Bridge["LLM Bridge<br/>[bridge_all.py]"]
    
    User->>GradioUI: Click plugin button
    GradioUI->>ArgsWrapper: Route with parameters<br/>(cookies, llm_kwargs, plugin_kwargs)
    ArgsWrapper->>ArgsWrapper: Build ChatBotWithCookies<br/>[toolbox.py:131-132]
    ArgsWrapper->>HotReload: decorated(*args)
    
    alt PLUGIN_HOT_RELOAD=True
        HotReload->>HotReload: importlib.reload(module)<br/>[toolbox.py:269]
        HotReload->>Plugin: Execute reloaded function
    else PLUGIN_HOT_RELOAD=False
        HotReload->>Plugin: Execute original function
    end
    
    Plugin->>CatchException: Wrapped execution
    
    alt Normal Execution
        CatchException->>Plugin: yield from plugin(...)
        Plugin->>CrazyUtils: request_gpt_model_multi_threads...<br/>[crazy_utils.py:187-356]
        CrazyUtils->>Bridge: predict_no_ui_long_connection<br/>parallel requests
        Bridge-->>CrazyUtils: Stream responses
        CrazyUtils-->>Plugin: Aggregated results
        Plugin-->>ArgsWrapper: yield chatbot updates
    else Exception Occurs
        CatchException->>CatchException: Catch exception<br/>[toolbox.py:234-249]
        CatchException->>ArgsWrapper: yield error HTML<br/>[toolbox.py:241-242]
    end
    
    ArgsWrapper->>ArgsWrapper: update_ui()<br/>[toolbox.py:159-189]
    ArgsWrapper-->>GradioUI: Update chatbot display
    GradioUI-->>User: Show results
```

**Sources**: [main.py:247-258](), [toolbox.py:91-156](), [toolbox.py:254-274](), [toolbox.py:226-251](), [crazy_utils.py:187-356]()

---

## Function-Based Plugins (Legacy)

Function-based plugins are the simpler plugin type, using a standardized function signature.

### Function Signature

```python
def plugin_function(
    txt: str,                              # Main input text
    llm_kwargs: dict,                      # LLM configuration
    plugin_kwargs: dict,                   # Plugin-specific arguments
    chatbot_with_cookie: ChatBotWithCookies,  # Chatbot with cookies
    history: list,                         # Conversation history
    system_prompt: str,                    # System prompt
    request: gradio.Request                # Gradio request object
):
    """
    Plugin function decorated with @HotReload and @CatchException
    """
    # Plugin implementation
    yield from update_ui(chatbot=chatbot_with_cookie, history=history, msg="Processing...")
```

### Standard Parameters Breakdown

| Parameter | Type | Description |
|-----------|------|-------------|
| `txt` | `str` | Primary input from user (path, question, or text) |
| `llm_kwargs` | `dict` | Contains `api_key`, `llm_model`, `top_p`, `temperature`, `max_length`, `client_ip` |
| `plugin_kwargs` | `dict` | Advanced arguments from UI, key: `"advanced_arg"` |
| `chatbot_with_cookie` | `ChatBotWithCookies` | Enhanced chatbot list with cookie access via `.get_cookies()` |
| `history` | `list` | Conversation history as flat list [user1, ai1, user2, ai2, ...] |
| `system_prompt` | `str` | System-level prompt for LLM |
| `request` | `gradio.Request` | Gradio request object with `.username`, `.client.host` |

### Decorator Pattern

```mermaid
graph LR
    Raw["Raw Plugin Function"]
    Hot["@HotReload decorator<br/>[toolbox.py:254-274]"]
    Catch["@CatchException decorator<br/>[toolbox.py:226-251]"]
    Final["Final Decorated Function"]
    
    Raw -->|"if PLUGIN_HOT_RELOAD"| Hot
    Hot --> Catch
    Catch --> Final
    
    Note1["Enables code reload<br/>without restart"]
    Note2["Catches exceptions<br/>displays in UI"]
    
    Hot -.-> Note1
    Catch -.-> Note2
```

**Sources**: [toolbox.py:91-156](), [toolbox.py:254-274](), [toolbox.py:226-251](), [crazy_functional.py:1-3]()

---

## Class-Based Plugins (Advanced)

Advanced plugins use a class-based approach, providing secondary menus and custom UI generation capabilities.

### Plugin Class Structure

```mermaid
classDiagram
    class GptAcademicPluginTemplate {
        +can_handle(txt: str) bool
        +handle(txt, llm_kwargs, plugin_kwargs, chatbot, history, system_prompt, request) generator
        +add_project_config(default_kwargs: dict) dict
        +get_js_code_for_generating_menu(plugin_name: str) str
    }
    
    class ConcretePlugin {
        +can_handle(txt: str) bool
        +handle(...) generator
        +add_project_config(default_kwargs: dict) dict
        +get_js_code_for_generating_menu(plugin_name: str) str
    }
    
    class Arxiv_Localize {
        +can_handle(txt: str) bool
        +handle(...) generator
        +add_project_config(default_kwargs: dict) dict
    }
    
    class PDF_Tran {
        +can_handle(txt: str) bool
        +handle(...) generator
    }
    
    GptAcademicPluginTemplate <|-- ConcretePlugin
    ConcretePlugin <|-- Arxiv_Localize
    ConcretePlugin <|-- PDF_Tran
```

### Key Methods

#### `can_handle(txt: str) -> bool`
Determines if the plugin can process the given input. Used for input validation and routing.

```python
# Example from Arxiv_Localize plugin
def can_handle(self, txt):
    # Checks if txt is an arxiv ID or contains arxiv URL
    return is_arxiv_id(txt) or 'arxiv.org' in txt
```

#### `handle(...) -> generator`
Main execution method with same signature as function-based plugins. Must be a generator that yields UI updates.

#### `add_project_config(default_kwargs: dict) -> dict`
Extends default plugin kwargs with project-specific configuration. Return value becomes available in `plugin_kwargs`.

#### `get_js_code_for_generating_menu(plugin_name: str) -> str`
Returns JavaScript code to generate custom secondary menu UI. Registered in [main.py:250-251]().

**Sources**: [main.py:192-194](), [main.py:249-251]()

---

## Plugin Utilities and Multi-threading

The `crazy_utils.py` module provides critical utilities for plugin development, especially for parallel LLM requests.

### Multi-threaded Request Function

```mermaid
graph TB
    subgraph "Input Preparation"
        Inputs["inputs_array: List[str]<br/>Each item = one LLM request"]
        InputsShow["inputs_show_user_array: List[str]<br/>Display version for UI"]
        History["history_array: List[List[str]]<br/>History for each request"]
        SysPrompt["sys_prompt_array: List[str]<br/>System prompt for each"]
    end
    
    subgraph "request_gpt_model_multi_threads_with_very_awesome_ui_and_high_efficiency"
        ThreadPool["ThreadPoolExecutor<br/>max_workers from config<br/>[crazy_utils.py:234]"]
        Mutable["mutable: List[List]<br/>Thread-safe state<br/>[index][0]=output<br/>[index][1]=timestamp<br/>[index][2]=status"]
        
        subgraph "Per-Thread Logic [crazy_utils.py:246-309]"
            ThreadFunc["_req_gpt(index, inputs, history, sys_prompt)"]
            Watchdog["Watchdog timeout check<br/>[crazy_utils.py:254]"]
            PredictCall["predict_no_ui_long_connection<br/>[crazy_utils.py:257-260]"]
            TokenOverflow["Handle ConnectionAbortedError<br/>input_clipping()<br/>[crazy_utils.py:263-282]"]
            RetryLogic["Retry on other errors<br/>exponential backoff<br/>[crazy_utils.py:283-309]"]
        end
        
        UpdateUI["Visual scroller effect<br/>scrolling_visual_effect<br/>[crazy_utils.py:329]"]
    end
    
    subgraph "Output"
        Results["gpt_response_collection: List[str]<br/>[input1, response1, input2, response2, ...]<br/>[crazy_utils.py:343-346]"]
    end
    
    Inputs --> ThreadPool
    InputsShow --> ThreadPool
    History --> ThreadPool
    SysPrompt --> ThreadPool
    
    ThreadPool --> ThreadFunc
    ThreadFunc --> Watchdog
    Watchdog --> PredictCall
    PredictCall --> TokenOverflow
    TokenOverflow --> RetryLogic
    
    ThreadPool --> Mutable
    Mutable --> UpdateUI
    UpdateUI --> Results
```

### Usage Pattern

```python
# From crazy_functions/pdf_fns/parse_pdf.py:134-142
gpt_response_collection = yield from request_gpt_model_multi_threads_with_very_awesome_ui_and_high_efficiency(
    inputs_array=inputs_array,              # List of prompts
    inputs_show_user_array=inputs_show_user_array,  # Display versions
    llm_kwargs=llm_kwargs,
    chatbot=chatbot,
    history_array=[meta for _ in inputs_array],  # Same meta for all
    sys_prompt_array=[
        "请你作为一个学术翻译，负责把学术论文准确翻译成中文。" 
        for _ in inputs_array
    ],
)
```

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `inputs_array` | `List[str]` | Array of input prompts, one per thread |
| `inputs_show_user_array` | `List[str]` | User-friendly versions shown in UI |
| `llm_kwargs` | `dict` | Shared LLM configuration |
| `chatbot` | `ChatBotWithCookies` | Chatbot for UI updates |
| `history_array` | `List[List[str]]` | History for each thread |
| `sys_prompt_array` | `List[str]` | System prompt for each thread |
| `max_workers` | `int` | Thread pool size (default from `DEFAULT_WORKER_NUM` config) |
| `handle_token_exceed` | `bool` | Auto-clip on token overflow (default: True) |
| `retry_times_at_unknown_error` | `int` | Retry attempts on failure (default: 2) |

**Sources**: [crazy_utils.py:187-356](), [crazy_utils.py:7-66](), [crazy_functions/pdf_fns/parse_pdf.py:134-142]()

---

## Token Management and Input Clipping

When requests exceed token limits, `input_clipping()` automatically truncates text.

### Input Clipping Algorithm

```mermaid
graph TD
    Start["input_clipping(inputs, history, max_token_limit)"]
    CalcInput["Calculate input token count<br/>[crazy_utils.py:26]"]
    CheckRatio{"input tokens < limit/2?"}
    
    ModeInput["Mode: 'input-and-history'<br/>Clip both"]
    ModeHistory["Mode: 'only-history'<br/>Clip history only<br/>[crazy_utils.py:29-30]"]
    
    Combine["Combine into everything[] array<br/>[crazy_utils.py:32-33]"]
    TokenizeAll["Get tokens for each element<br/>[crazy_utils.py:35]"]
    
    Loop{"tokens > limit?"}
    FindMax["Find element with max tokens<br/>np.argmax<br/>[crazy_utils.py:40]"]
    ClipElement["Clip element by delta<br/>enc.encode/decode<br/>[crazy_utils.py:41-44]"]
    
    Return["Return clipped inputs, history<br/>[crazy_utils.py:47-53]"]
    
    Start --> CalcInput
    CalcInput --> CheckRatio
    CheckRatio -->|Yes| ModeHistory
    CheckRatio -->|No| ModeInput
    ModeHistory --> Combine
    ModeInput --> Combine
    Combine --> TokenizeAll
    TokenizeAll --> Loop
    Loop -->|Yes| FindMax
    FindMax --> ClipElement
    ClipElement --> Loop
    Loop -->|No| Return
```

### Usage in Multi-threading

The clipping function is automatically invoked when `ConnectionAbortedError` (token overflow) is caught:

```python
# From crazy_utils.py:266-275
except ConnectionAbortedError as token_exceeded_error:
    if handle_token_exceed:
        exceeded_cnt += 1
        from toolbox import get_reduce_token_percent
        p_ratio, n_exceed = get_reduce_token_percent(str(token_exceeded_error))
        MAX_TOKEN = get_max_token(llm_kwargs)
        EXCEED_ALLO = 512 + 512 * exceeded_cnt
        inputs, history = input_clipping(inputs, history, max_token_limit=MAX_TOKEN-EXCEED_ALLO)
        gpt_say += f'[Local Message] 警告，文本过长将进行截断，Token溢出数：{n_exceed}。\n\n'
        mutable[index][2] = f"截断重试"
        continue  # Retry with clipped input
```

**Sources**: [crazy_utils.py:7-66](), [crazy_utils.py:263-282]()

---

## UI Updates and Chatbot Management

### ChatBotWithCookies Class

```mermaid
classDiagram
    class ChatBotWithCookies {
        +list _cookies
        +__init__(cookie: dict)
        +write_list(list: List)
        +get_list() List
        +get_cookies() dict
        +get_user() str
        +append(item)
        +clear()
    }
    
    note for ChatBotWithCookies "Inherits from list\nStores conversation and state\n[toolbox.py:61-89]"
```

The `ChatBotWithCookies` class extends Python's `list` to store conversation pairs while maintaining stateful cookies.

### Cookies Structure

```python
# From toolbox.py:64-74
cookies = {
    'top_p': float,                    # LLM parameter
    'temperature': float,              # LLM parameter
    'llm_model': str,                  # Model name
    'api_key': str,                    # API key
    'lock_plugin': str,                # Plugin lock state "module->function"
    "files_to_promote": List[str],     # Files for download zone
    "most_recent_uploaded": {          # Recent upload metadata
        "path": str,
        "time": float,
        "time_str": str,
    },
    'user_name': str,                  # Username from request or default
}
```

### Update UI Pattern

```python
# Standard pattern for yielding UI updates
def my_plugin(txt, llm_kwargs, plugin_kwargs, chatbot_with_cookie, history, system_prompt, request):
    # Update chatbot display
    chatbot_with_cookie.append(["User message", "Processing..."])
    yield from update_ui(chatbot=chatbot_with_cookie, history=history, msg="状态信息")
    
    # Do work...
    result = some_processing()
    
    # Update final result
    chatbot_with_cookie[-1] = [chatbot_with_cookie[-1][0], result]
    yield from update_ui(chatbot=chatbot_with_cookie, history=history, msg="完成")
```

The `update_ui()` function [toolbox.py:159-189]() performs:
1. Backs up history to cookies
2. Updates chatbot label if plugin is locked
3. Serializes history to JSON
4. Yields `(cookies, chatbot_gr, json_history, msg)` tuple

**Sources**: [toolbox.py:61-89](), [toolbox.py:159-189]()

---

## File Management Utilities

### File Upload and Download Workflow

```mermaid
graph LR
    subgraph "Upload Process [toolbox.py:509-572]"
        Upload["User uploads files"]
        CreatePath["Create user-specific path<br/>PATH_PRIVATE_UPLOAD/user/timestamp"]
        MoveFiles["Move files to path<br/>shutil.move"]
        Extract["extract_archive()<br/>Auto-unzip if archive"]
        UpdateCookies["Update most_recent_uploaded<br/>in cookies"]
    end
    
    subgraph "Plugin Processing"
        PluginRun["Plugin processes files"]
        GenerateOutput["Generate output files"]
    end
    
    subgraph "Download Zone [toolbox.py:417-449]"
        Promote["promote_file_to_downloadzone()"]
        CheckPath["Check if already in zone"]
        CopyFile["Copy to PATH_LOGGING/user/downloadzone/"]
        AddCookie["Add to files_to_promote cookie"]
    end
    
    subgraph "Report Generation [toolbox.py:584-598]"
        OnReport["on_report_generated()"]
        GetPromo["Get files_to_promote from cookies"]
        GenLinks["Generate download links"]
        ShowUI["Display in chatbot"]
    end
    
    Upload --> CreatePath
    CreatePath --> MoveFiles
    MoveFiles --> Extract
    Extract --> UpdateCookies
    UpdateCookies --> PluginRun
    
    PluginRun --> GenerateOutput
    GenerateOutput --> Promote
    
    Promote --> CheckPath
    CheckPath --> CopyFile
    CopyFile --> AddCookie
    
    AddCookie --> OnReport
    OnReport --> GetPromo
    GetPromo --> GenLinks
    GenLinks --> ShowUI
```

### Key Functions

#### `promote_file_to_downloadzone(file, rename_file, chatbot)`
Copies a file to the user's download zone and adds it to the download list.

```python
# Usage example
output_path = "/some/temp/path/result.pdf"
new_path = promote_file_to_downloadzone(
    output_path, 
    rename_file=f"translated_{gen_time_str()}.pdf",
    chatbot=chatbot
)
# File is now in gpt_log/{user}/downloadzone/ and added to cookies
```

#### `on_file_uploaded(request, files, chatbot, txt, txt2, checkboxes, cookies)`
Callback triggered when user uploads files. Automatically:
- Creates timestamped user directory
- Moves uploaded files
- Extracts archives
- Updates input text to uploaded path
- Records in `most_recent_uploaded` cookie

#### `on_report_generated(cookies, files, chatbot)`
Callback after plugin execution. Displays download links for all files in `files_to_promote` cookie.

**Sources**: [toolbox.py:417-449](), [toolbox.py:509-572](), [toolbox.py:584-598](), [main.py:244-245](), [main.py:288]()

---

## Common Plugin Utilities

### Helper Functions Reference

| Function | Location | Purpose |
|----------|----------|---------|
| `get_plugin_arg(plugin_kwargs, key, default)` | [crazy_utils.py:647-651]() | Safely extract plugin argument with default |
| `can_multi_process(llm)` | [crazy_utils.py:166-185]() | Check if model supports multi-threading |
| `get_files_from_everything(txt, type)` | [crazy_utils.py:542-587]() | Parse path/URL, get files of specific type |
| `read_and_clean_pdf_text(fp)` | [crazy_utils.py:359-539]() | Extract and clean text from PDF |
| `write_history_to_file(history, file_basename, ...)` | [toolbox.py:314-346]() | Save conversation to markdown |
| `gen_time_str()` | [toolbox.py:782-785]() | Generate timestamp string YYYY-MM-DD-HH-MM-SS |
| `get_log_folder(user, plugin_name)` | [toolbox.py:788-798]() | Get plugin's log directory |
| `zip_folder(source_folder, dest_folder, zip_name)` | [toolbox.py:743-773]() | Create zip archive |

### Path Management

```python
# Get plugin-specific log folder
log_dir = get_log_folder(chatbot_with_cookie.get_user(), plugin_name="my_plugin")
# Returns: gpt_log/{user}/my_plugin/

# Get user upload folder
upload_dir = get_upload_folder(user=chatbot_with_cookie.get_user(), tag=gen_time_str())
# Returns: private_upload/{user}/{timestamp}/
```

**Sources**: [crazy_utils.py:542-651](), [toolbox.py:314-346](), [toolbox.py:782-798]()

---

## Advanced Plugin Features

### Plugin Locking Mechanism

Plugins can lock themselves to maintain state across multiple requests:

```python
# Set lock
cookies['lock_plugin'] = 'crazy_functions.my_module->my_function'

# Clear lock
cookies.pop('lock_plugin', None)
```

When locked, the specified plugin will handle all subsequent requests until unlocked. See [toolbox.py:144-147]().

### File Promotion Pattern

For plugins generating downloadable outputs:

```python
@HotReload
@CatchException
def my_translation_plugin(txt, llm_kwargs, plugin_kwargs, chatbot_with_cookie, history, system_prompt, request):
    # Process files
    output_file = process_documents(txt)
    
    # Promote to download zone
    promoted = promote_file_to_downloadzone(
        output_file,
        rename_file=f"result_{gen_time_str()}.pdf",
        chatbot=chatbot_with_cookie
    )
    
    chatbot_with_cookie.append([None, f"处理完成，文件已准备好下载"])
    yield from update_ui(chatbot=chatbot_with_cookie, history=history)
```

After plugin completes, [main.py:288]() calls `on_report_generated()` to display download links.

### Advanced Arguments

For plugins requiring additional configuration:

```python
# In crazy_functional.py registration:
{
    "解析Jupyter Notebook文件": {
        "AdvancedArgs": True,
        "ArgsReminder": "若输入0，则不解析notebook中的Markdown块",
        "Function": HotReload(解析ipynb文件),
    }
}

# In plugin function:
def 解析ipynb文件(txt, llm_kwargs, plugin_kwargs, ...):
    # Extract advanced argument
    skip_markdown = plugin_kwargs.get("advanced_arg", "1") == "0"
    # Use the argument...
```

**Sources**: [crazy_functional.py:193-201](), [toolbox.py:127-130](), [main.py:288]()

---

## Best Practices Summary

### Performance Optimization

1. **Use multi-threading for batch operations**: Utilize `request_gpt_model_multi_threads_with_very_awesome_ui_and_high_efficiency()` when processing multiple independent items
2. **Enable token overflow handling**: Set `handle_token_exceed=True` to automatically clip oversized inputs
3. **Check model multi-thread capability**: Call `can_multi_process(llm_model)` before spawning threads
4. **Configure worker count**: Adjust `DEFAULT_WORKER_NUM` in config for optimal throughput

### Error Handling

1. **Always use decorators**: Apply `@HotReload` and `@CatchException` to all plugin functions
2. **Yield UI updates frequently**: Keep user informed during long operations
3. **Catch specific exceptions**: Handle expected errors (file not found, network timeout) explicitly
4. **Provide helpful error messages**: Display actionable information in chatbot

### File Management

1. **Use plugin-specific directories**: Call `get_log_folder(user, plugin_name)` for isolation
2. **Clean up temporary files**: Delete or promote outputs to prevent disk bloat
3. **Promote important outputs**: Use `promote_file_to_downloadzone()` for user-facing files
4. **Check file existence**: Validate paths before processing

### Code Organization

1. **Separate concerns**: Put complex logic in separate modules under `crazy_functions/`
2. **Use hot reload during development**: Set `PLUGIN_HOT_RELOAD=True` in config
3. **Document parameters**: Provide clear `ArgsReminder` for advanced arguments
4. **Choose appropriate plugin type**: Use function-based for simple tasks, class-based for complex workflows

**Sources**: [crazy_utils.py:187-356](), [toolbox.py:254-274](), [toolbox.py:226-251](), [toolbox.py:788-798](), [config.py:343]()

---

