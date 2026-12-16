<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langchain · extra page Anthropic Middleware (Prompt Caching, Tools) · fetched 2026-11-13 -->

# Anthropic Middleware (Prompt Caching, Tools)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/messages/content.py](libs/core/langchain_core/messages/content.py)
- [libs/core/tests/unit_tests/language_models/test_imports.py](libs/core/tests/unit_tests/language_models/test_imports.py)
- [libs/core/tests/unit_tests/prompts/test_few_shot_with_templates.py](libs/core/tests/unit_tests/prompts/test_few_shot_with_templates.py)
- [libs/langchain_v1/langchain/agents/middleware/file_search.py](libs/langchain_v1/langchain/agents/middleware/file_search.py)
- [libs/langchain_v1/langchain/agents/middleware/tool_error.py](libs/langchain_v1/langchain/agents/middleware/tool_error.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_file_search.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_file_search.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_error.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_error.py)
- [libs/partners/anthropic/langchain_anthropic/__init__.py](libs/partners/anthropic/langchain_anthropic/__init__.py)
- [libs/partners/anthropic/langchain_anthropic/middleware/__init__.py](libs/partners/anthropic/langchain_anthropic/middleware/__init__.py)
- [libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py](libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py)
- [libs/partners/anthropic/langchain_anthropic/middleware/bash.py](libs/partners/anthropic/langchain_anthropic/middleware/bash.py)
- [libs/partners/anthropic/langchain_anthropic/middleware/file_search.py](libs/partners/anthropic/langchain_anthropic/middleware/file_search.py)
- [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py](libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py)
- [libs/partners/anthropic/tests/unit_tests/__snapshots__/test_standard.ambr](libs/partners/anthropic/tests/unit_tests/__snapshots__/test_standard.ambr)
- [libs/partners/anthropic/tests/unit_tests/middleware/test_anthropic_tools.py](libs/partners/anthropic/tests/unit_tests/middleware/test_anthropic_tools.py)
- [libs/partners/anthropic/tests/unit_tests/middleware/test_bash.py](libs/partners/anthropic/tests/unit_tests/middleware/test_bash.py)
- [libs/partners/anthropic/tests/unit_tests/middleware/test_file_search.py](libs/partners/anthropic/tests/unit_tests/middleware/test_file_search.py)
- [libs/partners/anthropic/tests/unit_tests/middleware/test_prompt_caching.py](libs/partners/anthropic/tests/unit_tests/middleware/test_prompt_caching.py)
- [libs/partners/anthropic/tests/unit_tests/test_imports.py](libs/partners/anthropic/tests/unit_tests/test_imports.py)
- [libs/partners/anthropic/tests/unit_tests/test_llms.py](libs/partners/anthropic/tests/unit_tests/test_llms.py)
- [libs/partners/anthropic/tests/unit_tests/test_standard.py](libs/partners/anthropic/tests/unit_tests/test_standard.py)

</details>



### Purpose and Scope
This page documents the Anthropic-specific middleware implementations provided in the `langchain-anthropic` partner package (`libs/partners/anthropic/langchain_anthropic/middleware/`) and related agent file search utilities (`libs/langchain_v1/langchain/agents/middleware/file_search.py`). These components extend LangChain v1 agent capabilities with native Anthropic optimizations, including ephemeral prompt caching, virtual file system management (text editor and memory tools), secure file search (glob and grep), and execution sandboxes like Claude's native bash tool.

Sources:  
- `libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py` [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:1-189]()  
- `libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py` [libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py:1-204]()  
- `libs/partners/anthropic/langchain_anthropic/middleware/bash.py` [libs/partners/anthropic/langchain_anthropic/middleware/bash.py:1-84]()  
- `libs/partners/anthropic/langchain_anthropic/middleware/file_search.py` [libs/partners/anthropic/langchain_anthropic/middleware/file_search.py:1-216]()  

---

## 1. Prompt Caching Middleware

The `AnthropicPromptCachingMiddleware` class enables optimization of Anthropic chat model calls by utilizing Anthropic's ephemeral prompt caching [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:47-68](). This reduces token usage and latency by caching conversation prefixes, particularly stable system messages and tool definitions, across requests.

### Implementation and Data Flow

- The middleware is an `AgentMiddleware` subclass that intercepts model invocation requests via the `wrap_model_call` and `awrap_model_call` methods [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:47-189]().  
- It checks that the model is an instance of `ChatAnthropic` and that the conversation length meets or exceeds a minimum threshold (`min_messages_to_cache`) before applying caching [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:106-135]().  
- If caching applies:  
  - The `cache_control` dictionary is injected into the `model_settings`. This contains cache type (`"ephemeral"`) and TTL (time-to-live) such as `"5m"` or `"1h"` [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:102-104,152-155]().  
  - The last content block of the system message and the contiguous tool definitions are tagged with the `cache_control` property to mark them as cacheable content blocks [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:157-163](). This is essential because Anthropic caches conversation prefixes by recognizing these tagged blocks.  
- The modified request is then forwarded to the underlying model handler. If the model is unsupported, behavior depends on configuration: ignore, warn, or raise an error [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:72-101]().  

### Key Methods

| Method                  | Description                                         |
|-------------------------|-----------------------------------------------------|
| `_should_apply_caching`  | Checks if caching should be applied to this request [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:106-135]() |
| `_apply_caching`         | Returns a modified `ModelRequest` with caching tags [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:136-165]() |
| `wrap_model_call`        | Intercepts synchronous calls and applies caching [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:167-185]() |
| `awrap_model_call`       | Intercepts async calls and applies caching [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:186-189]() |

Diagram: Bridging Prompt Caching Natural Language Concepts to Code Entities
```mermaid
graph TD
    UserPrompt[""Natural Language: Agent Model Request""] --> AnthropicPromptCachingMiddleware[""Code Entity: AnthropicPromptCachingMiddleware""]
    AnthropicPromptCachingMiddleware --> CheckModel[""Method: _should_apply_caching""]
    CheckModel --> ApplyCache[""Method: _apply_caching""]
    ApplyCache --> TagSys[""Function: _tag_system_message""]
    ApplyCache --> TagTools[""Function: _tag_tools""]
    ApplyCache --> ModelSettings[""Dict: model_settings with cache_control""]
    TagSys --> ModifiedRequest[""Code Entity: ModelRequest""]
    TagTools --> ModifiedRequest
    ModelSettings --> ModifiedRequest
```

Sources:  
- `libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py` [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:47-189]()  
- `libs/partners/anthropic/tests/unit_tests/middleware/test_prompt_caching.py` [libs/partners/anthropic/tests/unit_tests/middleware/test_prompt_caching.py:1-185]()

---

## 2. Anthropic Tools Middleware (Text Editor & Memory)

The `anthropic_tools` module provides client-side implementations of Anthropic's specialized tools: the text editor tool (`str_replace_based_edit_tool`, type `text_editor_20250728`) and the memory tool (`memory`, type `memory_20250818`) [libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py:1-45]().

### State and File Reducers

- **`AnthropicToolsState`**: Extends `AgentState` with virtual file systems (`text_editor_files` and `memory_files`), tracked using `FileData` dictionaries containing content lines, creation timestamps, and modification timestamps [libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py:46-95]().  
- **`files_reducer`**: Custom state reducer that merges file updates and handles deletions when `None` values are passed [libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py:60-84]().  

### Security and Path Validation

- **`_validate_path`**: Normalizes paths, rejects path traversal attempts (`..`, `~`), enforces leading slashes, and validates against `allowed_prefixes` using segment-boundary comparisons (`_is_within_allowed_prefix`) to prevent prefix boundary bypasses (e.g., rejecting `/memories2/evil.txt` when prefix is `/memories`) [libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py:96-157]().  

Sources:  
- `libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py` [libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py:1-204]()  
- `libs/partners/anthropic/tests/unit_tests/middleware/test_anthropic_tools.py` [libs/partners/anthropic/tests/unit_tests/middleware/test_anthropic_tools.py:1-173]()

---

## 3. Bash Tool Middleware

The `ClaudeBashToolMiddleware` class exposes Anthropic's native bash execution tool (`bash_20250124`) to chat models [libs/partners/anthropic/langchain_anthropic/middleware/bash.py:1-84]().

### Implementation Details

- Inherits from `ShellToolMiddleware` in `langchain.agents.middleware.shell_tool` [libs/partners/anthropic/langchain_anthropic/middleware/bash.py:8-19]().  
- Overrides `wrap_model_call` and `awrap_model_call` to filter out any existing generic bash tools from `request.tools` and append the Anthropic native bash descriptor (`{"type": BASH_TOOL_TYPE, "name": BASH_TOOL_NAME}`) [libs/partners/anthropic/langchain_anthropic/middleware/bash.py:59-82]().  
- Configures workspace directories, startup/shutdown commands, execution policies, and environment variables [libs/partners/anthropic/langchain_anthropic/middleware/bash.py:22-56]().  

Diagram: Bridging Bash Tool Natural Language Concepts to Code Entities
```mermaid
graph TD
    ModelReq[""Natural Language: Model Request with Tools""] --> ClaudeBashTool[""Code Entity: ClaudeBashToolMiddleware""]
    ClaudeBashTool --> FilterTools[""Method: wrap_model_call / awrap_model_call""]
    FilterTools --> ReplaceBash[""Descriptor: bash_20250124""]
    ReplaceBash --> UpdatedRequest[""Code Entity: ModelRequest with Native Bash Tool""]
```

Sources:  
- `libs/partners/anthropic/langchain_anthropic/middleware/bash.py` [libs/partners/anthropic/langchain_anthropic/middleware/bash.py:1-84]()  

---

## 4. File Search Middleware (State and Filesystem)

File search middleware allows agents using Anthropic tools to search files either within the virtual file store state or directly on the filesystem. It supports glob pattern matching and regex-based content search (`grep`).

### State-Based Search: `StateFileSearchMiddleware`

- Operates over virtual files stored in `AnthropicToolsState` (e.g. from text editor or memory middleware) [libs/partners/anthropic/langchain_anthropic/middleware/file_search.py:89-116]().  
- Provides two main tools registered as LangChain tools [libs/partners/anthropic/langchain_anthropic/middleware/file_search.py:133-202]():  
  - `glob_search`: Matches file paths against glob patterns within the virtual store. Returns matching file paths sorted by modification time [libs/partners/anthropic/langchain_anthropic/middleware/file_search.py:134-160]().  
  - `grep_search`: Searches file contents with support for regular expressions, include pattern filters, and choice of output mode (`files_with_matches`, `content`, `count`) [libs/partners/anthropic/langchain_anthropic/middleware/file_search.py:161-202]().  

Diagram: Bridging File Search Natural Language Concepts to Code Entities
```mermaid
graph TD
    SearchRequest[""Natural Language: File Search Query""] --> SFS[""Code Entity: StateFileSearchMiddleware""]
    SFS --> GlobTool[""Tool: glob_search""]
    SFS --> GrepTool[""Tool: grep_search""]
    GlobTool --> HandleGlob[""Method: _handle_glob_search""]
    GrepTool --> HandleGrep[""Method: _handle_grep_search""]
    HandleGlob --> StateStore[""Code Entity: AnthropicToolsState""]
    HandleGrep --> StateStore
```

Sources:  
- `libs/partners/anthropic/langchain_anthropic/middleware/file_search.py` [libs/partners/anthropic/langchain_anthropic/middleware/file_search.py:1-216]()  
- `libs/partners/anthropic/tests/unit_tests/middleware/test_file_search.py` [libs/partners/anthropic/tests/unit_tests/middleware/test_file_search.py:1-192]()

---

## 5. Summary

This cluster of Anthropic middleware enhances LangChain v1 agents to leverage:

- **Ephemeral prompt caching** using `AnthropicPromptCachingMiddleware` to reduce API overhead and optimize conversation memory.  
- **Anthropic specialized tools** (`anthropic_tools`) for text editing and memory with robust path validation.  
- **Native bash execution** (`ClaudeBashToolMiddleware`) for sandboxed shell sessions.  
- **Robust file search** capabilities on virtual state or filesystem, enabling glob and grep operations with pattern validation and sorting.  

---

## 6. References

| Module                                           | Description                          | Lines Covered          |
|-------------------------------------------------|----------------------------------|-----------------------|
| `prompt_caching.py`                              | Anthropic ephemeral prompt caching | 1-189                 |
| `anthropic_tools.py`                             | Text editor and memory tools       | 1-204                 |
| `bash.py`                                        | Claude native bash tool middleware | 1-85                  |
| `file_search.py` (partners/anthropic)           | State-based file search middleware | 1-216                 |

Sources:  
- `libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py` [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:1-189]()  
- `libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py` [libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py:1-204]()  
- `libs/partners/anthropic/langchain_anthropic/middleware/bash.py` [libs/partners/anthropic/langchain_anthropic/middleware/bash.py:1-84]()  
- `libs/partners/anthropic/langchain_anthropic/middleware/file_search.py` [libs/partners/anthropic/langchain_anthropic/middleware/file_search.py:1-216]()

---

