<!-- source: DeepWiki mcp.deepwiki.com · repo binary-husky/gpt_academic · page 12 Troubleshooting and Best Practices · fetched 2026-11-19 -->

# Troubleshooting and Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [check_proxy.py](check_proxy.py)
- [config.py](config.py)
- [crazy_functional.py](crazy_functional.py)
- [main.py](main.py)
- [requirements.txt](requirements.txt)
- [toolbox.py](toolbox.py)

</details>



## Purpose and Scope

This document provides troubleshooting guidance, debugging strategies, and best practices for developing, deploying, and maintaining the GPT Academic system. It covers common issues encountered during setup and operation, recommended development patterns, and performance optimization techniques.

For general configuration guidance, see [Configuration System](#7). For deployment instructions, see [Deployment](#8). For plugin development tutorials, see [Plugin Development](#4).

---

## Common Issues and Solutions

### Configuration Issues

#### API Key Problems

**Issue**: "在此处填写APIKEY" or invalid API key errors

The system supports multiple API key formats and providers. Common mistakes include:

| Problem | Cause | Solution |
|---------|-------|----------|
| API key not recognized | Using default placeholder value | Replace `"在此处填写APIKEY"` in [config.py:11]() with actual key |
| Wrong key format | Mixing provider-specific keys | Use comma-separated keys: `"sk-openai1,azure-key2,fk-api2d3"` per [config.py:11]() |
| Azure key conflicts | Misconfigured AZURE_CFG_ARRAY | Ensure Azure keys start with "azure" prefix [config.py:617-618]() |
| Key selection failure | Invalid key pattern | Verify key format matches provider expectations via `select_api_key()` |

**Validation Flow**:

```mermaid
flowchart TD
    Start["User provides API_KEY"]
    CheckEmpty{"API_KEY == '在此处填写APIKEY'?"}
    ParseKeys["Split by comma<br/>key_pattern_manager.py"]
    ValidateFormat["Validate each key format<br/>is_any_api_key()"]
    AzureCheck{"Using Azure?"}
    MergeAzure["Merge AZURE_API_KEY<br/>or AZURE_CFG_ARRAY"]
    SelectKey["select_api_key()<br/>Choose key for model"]
    Success["API Key Ready"]
    Error["FriendlyException:<br/>Invalid API Key"]
    
    Start --> CheckEmpty
    CheckEmpty -->|Yes| Error
    CheckEmpty -->|No| ParseKeys
    ParseKeys --> ValidateFormat
    ValidateFormat -->|Invalid| Error
    ValidateFormat -->|Valid| AzureCheck
    AzureCheck -->|Yes| MergeAzure
    AzureCheck -->|No| SelectKey
    MergeAzure --> SelectKey
    SelectKey --> Success
```

**Sources**: [config.py:11](), [config.py:225-232](), [config.py:602-624](), [toolbox.py:22-24]()

---

#### Model Not Available

**Issue**: Selected `LLM_MODEL` not in `AVAIL_LLM_MODELS`

The system enforces that `LLM_MODEL` must exist in `AVAIL_LLM_MODELS`. If mismatch occurs:

```python
# main.py:55 automatically adds missing model
if LLM_MODEL not in AVAIL_LLM_MODELS: 
    AVAIL_LLM_MODELS += [LLM_MODEL]
```

**Best Practice**: Always verify model availability before deployment:

```python
# Recommended pattern in config_private.py
LLM_MODEL = "gpt-4o"
AVAIL_LLM_MODELS = ["gpt-4o", "gpt-3.5-turbo", "qwen-max"]
```

**Sources**: [config.py:38-50](), [main.py:55]()

---

#### Proxy Configuration Errors

**Issue**: Proxy not working or connection timeouts

```mermaid
flowchart LR
    subgraph ConfigLayer["Configuration Layer"]
        UseProxy["USE_PROXY = True/False"]
        ProxiesDict["proxies = {'http': ..., 'https': ...}"]
        WhenToUse["WHEN_TO_USE_PROXY list"]
    end
    
    subgraph ValidationLayer["Validation check_proxy.py"]
        CheckProxy["check_proxy(proxies)"]
        TestConnection["requests.get('ipapi.co')"]
        BackupCheck["_check_with_backup_source()"]
    end
    
    subgraph RuntimeLayer["Runtime Usage"]
        ProxyActivate["ProxyNetworkActivate context"]
        Conditional{"Operation in WHEN_TO_USE_PROXY?"}
        UseIt["Apply proxies"]
        SkipIt["proxies=None"]
    end
    
    UseProxy --> CheckProxy
    ProxiesDict --> CheckProxy
    CheckProxy --> TestConnection
    TestConnection -->|Fail| BackupCheck
    
    WhenToUse --> Conditional
    Conditional -->|Yes| UseIt
    Conditional -->|No| SkipIt
```

**Common Problems**:

1. **Wrong Protocol**: [config.py:32-33]() shows format `"socks5h://localhost:11284"` vs `"http://127.0.0.1:7890"`
   - **socks5h**: For v2ray, shadowsocks (h = resolve hostname remotely)
   - **http**: For clash, http proxies

2. **Port Conflicts**: Check proxy software's actual listening port

3. **Scope Misconfig**: [config.py:338-339]() defines `WHEN_TO_USE_PROXY`. Only listed operations use proxy:
   ```python
   WHEN_TO_USE_PROXY = ["Connect_OpenAI", "Download_LLM", "Download_Gradio_Theme", 
                        "Connect_Grobid", "Warmup_Modules", "Nougat_Download", 
                        "AutoGen", "Connect_OpenAI_Embedding"]
   ```

**Debugging Steps**:

```bash
# Test proxy manually
python check_proxy.py

# Check output for location
# Expected: "代理配置 socks5h://localhost:11284, 代理所在地：United States"
```

**Sources**: [config.py:19-36](), [config.py:338-339](), [check_proxy.py:3-45](), [check_proxy.py:47-63]()

---

### Dependency Issues

#### Gradio Version Mismatch

**Critical Issue**: [main.py:37-38]() enforces Gradio 3.32.15:

```python
if gr.__version__ not in ['3.32.15']:
    raise ModuleNotFoundError("使用项目内置Gradio获取最优体验! 请运行 `pip install -r requirements.txt`...")
```

**Why This Matters**: Custom patches in bundled Gradio enable:
- Cookie-based state management
- Custom UI components
- Streaming response fixes

**Solution**:
```bash
pip uninstall gradio gradio-client
pip install -r requirements.txt
```

**Sources**: [main.py:37-38](), [requirements.txt:1-3]()

---

#### Missing Dependencies

**Issue**: Import errors for optional plugins

The plugin system uses try-except blocks to gracefully handle missing dependencies:

```mermaid
flowchart TD
    LoadPlugin["Load plugin in crazy_functional.py"]
    TryImport["try: from crazy_functions.X import Y"]
    ImportSuccess{"Import successful?"}
    RegisterPlugin["function_plugins.update({...})"]
    CatchError["except: logger.error(trimmed_format_exc())"]
    Continue["Continue loading other plugins"]
    
    LoadPlugin --> TryImport
    TryImport --> ImportSuccess
    ImportSuccess -->|Yes| RegisterPlugin
    ImportSuccess -->|No| CatchError
    RegisterPlugin --> Continue
    CatchError --> Continue
```

**Common Missing Deps**:

| Plugin | Required Dependency | Install Command |
|--------|-------------------|-----------------|
| Audio plugins | `edge-tts>=7.0.0` | `pip install edge-tts` |
| PDF parsing | `scipdf_parser>=0.52`, `spacy==3.7.4` | Per [requirements.txt:12-13]() |
| Math animation | `manim` | `pip install manim` (not in requirements.txt) |
| Vector DB | `llama-index-*` packages | Per [requirements.txt:38-44]() |

**Best Practice**: Check logs during startup for plugin load failures:
```python
# Pattern used throughout crazy_functional.py
try:
    from crazy_functions.Feature import FeatureFunc
    function_plugins.update({"Feature": {...}})
except:
    logger.error(trimmed_format_exc())  # Uses toolbox.py:204-210
    logger.error("Load function plugin failed")
```

**Sources**: [crazy_functional.py:429-445](), [crazy_functional.py:448-465](), [requirements.txt:1-46](), [toolbox.py:204-214]()

---

### Network and Timeout Issues

#### Request Timeouts

**Issue**: `TIMEOUT_SECONDS` expired during LLM requests

Default timeout is 30 seconds [config.py:142](), but some operations need more:

```python
# Adjust in config_private.py
TIMEOUT_SECONDS = 120  # For long translations
```

**Retry Mechanism**: [config.py:154]() sets `MAX_RETRY = 2`

The retry logic with exponential backoff is handled in LLM bridge layers (see [System Architecture](#2)).

**Sources**: [config.py:142](), [config.py:154]()

---

#### Proxy Check Failures

When [check_proxy.py:18]() times out (4 second timeout), fallback occurs:

```python
# check_proxy.py:47-63 backup check
def _check_with_backup_source(proxies):
    random_string = ''.join(random.choices(string.ascii_letters + string.digits, k=32))
    res_json = requests.get(f"http://{random_string}.edns.ip-api.com/json", 
                           proxies=proxies, timeout=4).json()
    return res_json['dns']['geo'], res_json['dns']['ip']
```

**Troubleshooting**:
1. Ensure proxy is running before starting application
2. Test proxy with curl: `curl -x socks5h://localhost:11284 https://ipapi.co/json/`
3. Check firewall rules blocking localhost connections

**Sources**: [check_proxy.py:3-45](), [check_proxy.py:47-63]()

---

### Plugin Issues

#### Plugin Loading Failures

**Debug Pattern**:

```mermaid
flowchart TD
    LoadPlugin["get_crazy_functions() called"]
    ImportModule["Import plugin module"]
    CheckClass{"Has 'Class' key?"}
    CheckFunction{"Has 'Function' key?"}
    HotReload["Wrap with HotReload decorator"]
    Register["Add to function_plugins dict"]
    Error["Exception caught<br/>trimmed_format_exc()"]
    LogError["logger.error('Load function plugin failed')"]
    
    LoadPlugin --> ImportModule
    ImportModule -->|Success| CheckClass
    ImportModule -->|Fail| Error
    CheckClass -->|Yes| Register
    CheckClass -->|No| CheckFunction
    CheckFunction -->|Yes| HotReload
    CheckFunction -->|No| Error
    HotReload --> Register
    Error --> LogError
```

**Common Issues**:

1. **Missing Function/Class**: Plugin dict must have either `"Function"` or `"Class"` key [crazy_functional.py:253-257]()

2. **Import Errors**: Check if plugin file exists and dependencies are installed

3. **HotReload Conflicts**: When `PLUGIN_HOT_RELOAD=True`, ensure plugin functions are properly decorated:
   ```python
   @HotReload  # toolbox.py:254-274
   def my_plugin_function(...):
       ...
   ```

**Validation**: After startup, check UI for missing plugins. Missing plugins won't appear in dropdown or button list.

**Sources**: [crazy_functional.py:5-762](), [crazy_functional.py:253-257](), [toolbox.py:254-274]()

---

#### Hot Reload Issues

**Issue**: Plugin code changes not reflected without restart

[config.py:343]() controls hot reload:
```python
PLUGIN_HOT_RELOAD = False  # Set True for development
```

**How It Works** [toolbox.py:254-274]():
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
        return f
```

**Limitations**:
- Only works for function-based plugins, not class-based
- Cannot reload imported dependencies
- May cause issues with persistent state

**Best Practice**: Use hot reload in development only. For production, restart server after plugin changes.

**Sources**: [config.py:343](), [toolbox.py:254-274]()

---

## File and Path Issues

### Path Validation Failures

**Issue**: `FriendlyException: Access Denied` when accessing files

The system implements strict path validation [toolbox.py:217-223]():

```mermaid
flowchart TD
    UserPath["User provides file path"]
    Normalize["os.path.relpath() normalization"]
    CheckSensitive{"Path in sensitive dirs?"}
    ExtractUser["Extract username from path"]
    AllowList{"User in allowlist?"}
    ServFile["Serve file via FastAPI"]
    DenyAccess["Raise FriendlyException"]
    
    UserPath --> Normalize
    Normalize --> CheckSensitive
    CheckSensitive -->|PATH_LOGGING or PATH_PRIVATE_UPLOAD| ExtractUser
    CheckSensitive -->|Public paths| ServFile
    ExtractUser --> AllowList
    AllowList -->|Current user, 'autogen', 'arxiv_cache', default_user_name| ServFile
    AllowList -->|Other users| DenyAccess
```

**Allowed Users** [toolbox.py:45]():
- Current logged-in user
- `"autogen"` (bot-generated content)
- `"arxiv_cache"` (community-shared papers)
- `"default_user"` (when no authentication)

**Protected Directories**:
- [config.py:326](): `PATH_PRIVATE_UPLOAD = "private_upload"`
- [config.py:330](): `PATH_LOGGING = "gpt_log"`
- [config.py:334](): `ARXIV_CACHE_DIR = "gpt_log/arxiv_cache"`

**Security Blocks**:
- URLs starting with `http://` or `https://`
- Paths containing `../` (traversal attack)
- Paths containing `__pycache__`

**Sources**: [config.py:326](), [config.py:330](), [config.py:334](), [toolbox.py:45](), [toolbox.py:217-223]()

---

### File Upload Issues

**Issue**: Files not extracted or old uploads consuming space

**Auto-cleanup**: [toolbox.py:457-473]() removes uploads older than 1 hour:
```python
def del_outdated_uploads(outdate_time_seconds=3600, target_path_base=None):
    current_time = time.time()
    one_hour_ago = current_time - outdate_time_seconds
    for subdirectory in glob.glob(f"{user_upload_dir}/*"):
        if os.path.getmtime(subdirectory) < one_hour_ago:
            shutil.rmtree(subdirectory)
```

**Archive Extraction**: [toolbox.py:535-537]() automatically extracts:
```python
upload_msg += extract_archive(
    file_path=this_file_path, 
    dest_dir=this_file_path + ".extract"
)
```

Supported formats: `.zip`, `.tar`, `.tar.gz`, `.tar.bz2`, `.tar.xz` (via `extract_archive` in shared_utils)

**Troubleshooting**:
1. Check disk space: `df -h`
2. Manually clean old uploads: `rm -rf private_upload/*`
3. Reduce retention time in custom code

**Sources**: [toolbox.py:457-473](), [toolbox.py:509-572]()

---

## Development Best Practices

### Plugin Development Patterns

#### Error Handling Pattern

**Always use `@CatchException` decorator** [toolbox.py:226-251]():

```python
@CatchException
def my_plugin(main_input, llm_kwargs, plugin_kwargs, chatbot_with_cookie, history, system_prompt, request):
    # Plugin logic here
    yield from update_ui(chatbot_with_cookie, history, msg="Processing...")
```

**What It Does**:
- Catches all exceptions including `FriendlyException`
- Displays error in chat UI with traceback
- Prevents plugin crashes from breaking entire application

**Custom Error Messages**:
```python
from toolbox import FriendlyException

if not valid_input:
    raise FriendlyException("请提供有效的输入参数", "支持的格式: PDF, DOCX, TXT")
```

**Sources**: [toolbox.py:217-223](), [toolbox.py:226-251]()

---

#### Multi-threading Safety

When using `request_gpt_model_multi_threads` (referenced in plugin utilities), ensure:

1. **Mutable state is isolated**: Each thread gets independent `llm_kwargs`
2. **Token limits respected**: Use `input_clipping()` before multi-thread calls
3. **Watchdog monitoring**: Let the framework handle timeout/retry

**Pattern**:
```python
from crazy_utils import request_gpt_model_multi_threads, input_clipping

# Clip inputs to token limit
inputs = [input_clipping(text, llm_kwargs) for text in texts]

# Multi-threaded execution with watchdog
gpt_response = yield from request_gpt_model_multi_threads(
    inputs_array=inputs,
    inputs_show_user_array=inputs,  # What user sees
    llm_kwargs=llm_kwargs,
    chatbot=chatbot_with_cookie,
    history_array=[[]]*len(inputs),
    sys_prompt_array=[system_prompt]*len(inputs)
)
```

**Sources**: Documentation references from architecture diagrams (multi-threading system)

---

#### State Management

**Use ChatBotWithCookies for persistent state** [toolbox.py:61-89]():

```python
def my_plugin(..., chatbot_with_cookie, ...):
    cookies = chatbot_with_cookie.get_cookies()
    user = chatbot_with_cookie.get_user()  # Get username
    
    # Store data in cookies
    cookies.update({"my_plugin_state": {"key": "value"}})
    
    # Add files to download zone
    cookies.update({"files_to_promote": [file_path] + cookies.get("files_to_promote", [])})
```

**Cookie Structure** [toolbox.py:63-76]():
```python
cookies = {
    'top_p': float,
    'temperature': float,
    'lock_plugin': "module->function" or None,
    "files_to_promote": ["file1", "file2"],
    "most_recent_uploaded": {
        "path": "uploaded_path",
        "time": time.time(),
        "time_str": "timestr",
    },
    "user_name": "username",
    "api_key": "...",
    "llm_model": "...",
}
```

**Sources**: [toolbox.py:61-89](), [toolbox.py:104-116]()

---

#### File Output Pattern

**Promote files to download zone** [toolbox.py:417-449]():

```python
from toolbox import promote_file_to_downloadzone

# Generate output file
output_path = "/tmp/result.pdf"
# ... create file ...

# Make it downloadable
downloadable_path = promote_file_to_downloadzone(
    output_path, 
    rename_file="translated_paper.pdf",
    chatbot=chatbot_with_cookie
)

yield from update_ui(chatbot_with_cookie, history, 
                     msg=f"完成！文件已保存到: {downloadable_path}")
```

**File Link Generation** [toolbox.py:575-581]():
```python
file_links = f'<a href="file={os.path.abspath(output_path)}" target="_blank">{output_path}</a>'
chatbot.append([None, f"下载链接：{file_links}"])
```

**Sources**: [toolbox.py:417-449](), [toolbox.py:575-581]()

---

### Testing and Debugging

#### Log Analysis

**Log Location**: [config.py:330]() defines `PATH_LOGGING = "gpt_log"`

**Enable detailed logging** [main.py:17-19]():
```python
from shared_utils.logging import setup_logging
setup_logging(PATH_LOGGING)
```

**Log Patterns**:
```bash
# Check for plugin failures
grep "Load function plugin failed" gpt_log/*.log

# Find API errors
grep "API" gpt_log/*.log

# Check proxy issues
grep "代理" gpt_log/*.log
```

**Sources**: [main.py:17-19](), [config.py:330]()

---

#### Traceback Sanitization

**Always use `trimmed_format_exc()`** [toolbox.py:204-214]():
```python
import traceback
str = traceback.format_exc()
current_path = os.getcwd()
return str.replace(current_path, ".")  # Hide absolute paths
```

**Why**: Prevents exposing server filesystem structure in error messages

**Usage**:
```python
from toolbox import trimmed_format_exc

try:
    risky_operation()
except Exception as e:
    logger.error(trimmed_format_exc())
    chatbot.append(["错误", f"```\n{trimmed_format_exc()}\n```"])
```

**Sources**: [toolbox.py:204-214]()

---

## Deployment Best Practices

### Environment Configuration

#### Configuration Priority

```mermaid
flowchart LR
    EnvVars["Environment Variables<br/>(Highest Priority)"]
    PrivateConfig["config_private.py<br/>(Medium Priority)"]
    PublicConfig["config.py<br/>(Lowest Priority/Default)"]
    Runtime["get_conf() runtime value"]
    
    EnvVars -->|Overrides| Runtime
    PrivateConfig -->|Overrides| Runtime
    PublicConfig -->|Default| Runtime
    
    style EnvVars fill:#ffebee
    style PrivateConfig fill:#fff3e0
    style PublicConfig fill:#e8f5e9
```

**Best Practice**:
1. **Never modify `config.py`** - it gets overwritten during updates [check_proxy.py:127-130]()
2. **Use `config_private.py`** for secrets (automatically created during first update)
3. **Use environment variables** for Docker deployments

**Example `config_private.py`**:
```python
API_KEY = "sk-actual-openai-key,azure-key"
DASHSCOPE_API_KEY = "sk-actual-dashscope-key"
USE_PROXY = True
proxies = {
    "http": "socks5h://localhost:7890",
    "https": "socks5h://localhost:7890",
}
```

**Sources**: [config.py:1-8](), [check_proxy.py:127-130]()

---

#### Docker Environment Variables

**Port Configuration**: [config.py:146]() uses `WEB_PORT = -1` (random port). Override with:
```bash
docker run -e WEB_PORT=8080 -p 8080:8080 ghcr.io/binary-husky/gpt_academic:master
```

**API Keys**:
```bash
docker run -e API_KEY="sk-..." -e DASHSCOPE_API_KEY="sk-..." ...
```

**All env vars follow same names as config.py** (uppercase)

**Sources**: [config.py:1-8](), [config.py:146]()

---

### Security Considerations

#### API Key Protection

**Never commit keys to git**: [.gitignore:142]() excludes `config_private.py`

**Key rotation**: When keys are compromised, update `config_private.py` and restart (no code change needed)

**Multi-key setup**: Distribute load and provide fallback:
```python
API_KEY = "key1,key2,key3,key4"  # System rotates through them
```

**Sources**: [.gitignore:142](), [config.py:11]()

---

#### Path Traversal Prevention

**Blocked Patterns** (enforced in FastAPI routes):
- Paths starting with `http://` or `https://`
- Paths containing `../`
- Paths containing `__pycache__`

**User Isolation**: Files are segregated by username in `PATH_PRIVATE_UPLOAD/{username}/` and `PATH_LOGGING/{username}/`

**Validation Function** (referenced in architecture, implemented in shared_utils):
```python
def validate_path_safety(path, user):
    # Normalize path
    path = os.path.relpath(path)
    
    # Extract user from path
    if path.startswith("PATH_PRIVATE_UPLOAD") or path.startswith("PATH_LOGGING"):
        path_user = extract_user_from_path(path)
        if path_user not in [user, 'autogen', 'arxiv_cache', default_user_name]:
            raise FriendlyException("无权访问此文件")
    
    return path
```

**Sources**: References from architecture diagram 6 on security

---

### Update and Maintenance

#### Auto-Update System

**How It Works** [check_proxy.py:168-219]():

```mermaid
flowchart TD
    Startup["Application starts"]
    CheckVersion["auto_update() fetches version"]
    Compare{"remote_version > current_version?"}
    PromptUser["Prompt user: Y/n?"]
    Backup["backup_and_download()<br/>Copy to history/backup-{version}"]
    Download["Download master.zip"]
    Patch["patch_and_restart()<br/>Copy new files"]
    PreserveConfig["Keep config_private.py"]
    UpdateDeps["pip install -r requirements.txt"]
    Restart["os.execl(sys.executable, ...)"]
    Continue["Continue startup"]
    
    Startup --> CheckVersion
    CheckVersion --> Compare
    Compare -->|Yes| PromptUser
    Compare -->|No| Continue
    PromptUser -->|Y| Backup
    PromptUser -->|n| Continue
    Backup --> Download
    Download --> Patch
    Patch --> PreserveConfig
    PreserveConfig --> UpdateDeps
    UpdateDeps --> Restart
```

**Triggered at**: [main.py:345]() in delayed tasks thread

**Backup Location**: `./history/backup-{current_version}/`

**Manual Update**:
```bash
# Disable auto-update in config_private.py
# AUTO_OPEN_BROWSER = False  # Prevent prompt

# Manual git pull
git pull origin master
pip install -r requirements.txt
python main.py
```

**Sources**: [check_proxy.py:65-150](), [check_proxy.py:168-219](), [main.py:341-348]()

---

#### Dependency Updates

**Check for updates**:
```bash
pip list --outdated | grep -E "(gradio|openai|transformers|tiktoken)"
```

**⚠️ Gradio Update Warning**: Never update Gradio beyond 3.32.15 [main.py:37-38]() without testing - it may break custom UI components

**Safe Update Pattern**:
1. Test in development environment first
2. Check [requirements.txt:1]() for custom Gradio build
3. Verify all plugins load correctly after update
4. Test file upload and streaming responses

**Sources**: [requirements.txt:1-46](), [main.py:37-38]()

---

## Performance Optimization

### Context Length Management

#### Auto Context Clipping

**When Enabled**: [config.py:363]() `AUTO_CONTEXT_CLIP_ENABLE = True`

**Trigger Threshold**: [config.py:365]() `AUTO_CONTEXT_CLIP_TRIGGER_TOKEN_LEN = 30*1000` (30K tokens)

```mermaid
flowchart TD
    UserInput["User submits message"]
    CheckEnabled{"AUTO_CONTEXT_CLIP_ENABLE?"}
    CountTokens["Count total tokens in history"]
    Exceeds{"Tokens > TRIGGER_TOKEN_LEN?"}
    Policy["Apply clipping policy"]
    SearchOptimal["auto_context_clip_search_optimal()<br/>Binary search for optimal clip"]
    ClipHistory["Remove oldest messages"]
    Proceed["Continue with predict()"]
    
    UserInput --> CheckEnabled
    CheckEnabled -->|Yes| CountTokens
    CheckEnabled -->|No| Proceed
    CountTokens --> Exceeds
    Exceeds -->|Yes| Policy
    Exceeds -->|No| Proceed
    Policy --> SearchOptimal
    SearchOptimal --> ClipHistory
    ClipHistory --> Proceed
```

**Algorithm** [toolbox.py:721-727]():
```python
def auto_context_clip(current, history, policy='search_optimal'):
    if policy == 'each_message':
        return auto_context_clip_each_message(current, history)
    elif policy == 'search_optimal':
        return auto_context_clip_search_optimal(current, history)  # Default
```

**Configuration** [config.py:367-369]():
```python
AUTO_CONTEXT_MAX_ROUND = 64  # Unconditionally drop rounds above this
AUTO_CONTEXT_MAX_CLIP_RATIO = [0.80, 0.60, 0.45, ...]  # Retention ratios
```

**Best Practice**: For long documents, disable auto-clip and use plugin-specific chunking instead (e.g., `breakdown_text_to_satisfy_token_limit`).

**Sources**: [config.py:363-369](), [toolbox.py:721-727](), [toolbox.py:40-42]()

---

### Multi-threading Optimization

#### Worker Configuration

**Default**: [config.py:87]() `DEFAULT_WORKER_NUM = 8`

**Adjust Based on**:
- **API Rate Limits**: OpenAI free tier = 3/min, paid = 3500/min
- **Server CPU Cores**: `DEFAULT_WORKER_NUM ≤ cpu_count()`
- **Memory**: Each thread holds conversation context

**Per-Plugin Override** (in crazy_utils):
```python
# For rate-limited APIs
gpt_response = yield from request_gpt_model_multi_threads(
    ...,
    max_workers=min(config.DEFAULT_WORKER_NUM, 3)  # Limit to 3 for free tier
)
```

**Sources**: [config.py:87]()

---

### Caching Strategies

#### Arxiv Cache

**Location**: [config.py:334]() `ARXIV_CACHE_DIR = "gpt_log/arxiv_cache"`

**Shared Community Cache**: Translations uploaded to `agent-matrix.com` and shared via `check_gptac_cloud()` / `upload_to_gptac_cloud()`

**Benefits**:
- Skip re-translation of popular papers
- Reduce API costs
- Faster turnaround

**Sources**: [config.py:334](), architecture diagram 4 references

---

#### Module Warm-up

**Purpose**: Preload tokenizers and NLTK data at startup [check_proxy.py:221-233]()

```python
def warm_up_modules():
    from request_llms.bridge_all import model_info
    with ProxyNetworkActivate("Warmup_Modules"):
        # Preload tiktoken for common models
        enc = model_info["gpt-3.5-turbo"]['tokenizer']
        enc.encode("模块预热", disallowed_special=())
        enc = model_info["gpt-4"]['tokenizer']
        enc.encode("模块预热", disallowed_special=())
        try_warm_up_vectordb()  # Download NLTK punkt
```

**Triggered**: [main.py:346]() after 6 second delay

**Why**: First tokenization is slow due to lazy loading. Warming up prevents first-request latency.

**Sources**: [check_proxy.py:221-291](), [main.py:343-346]()

---

## Summary Table: Quick Reference

| Issue Category | Primary Config | Debug Location | Fix Priority |
|---------------|----------------|----------------|--------------|
| API Key Invalid | [config.py:11]() | Startup logs | ⚠️ Critical |
| Proxy Timeout | [config.py:19-36]() | [check_proxy.py:3-45]() | High |
| Gradio Version | [requirements.txt:1]() | [main.py:37-38]() | ⚠️ Critical |
| Plugin Load Fail | [crazy_functional.py]() | Startup logs | Medium |
| File Access Denied | User mismatch in path | FastAPI logs | Medium |
| Context Too Long | [config.py:363-369]() | LLM API errors | Low (auto-handled) |
| Slow First Request | Not warmed up | [check_proxy.py:221-291]() | Low (cosmetic) |

**Sources**: All sections above

---

**Key Takeaways**:

1. **Always use `config_private.py`** for secrets - never modify `config.py` directly
2. **Test proxy configuration** with `check_proxy.py` before deploying
3. **Pin Gradio to 3.32.15** - custom build is required for functionality
4. **Use `@CatchException` decorator** on all plugin functions
5. **Monitor logs** during startup for plugin load failures
6. **Enable auto-context-clip** for long conversations to prevent token overflow
7. **Backup before updates** - auto-update creates `history/backup-{version}/`