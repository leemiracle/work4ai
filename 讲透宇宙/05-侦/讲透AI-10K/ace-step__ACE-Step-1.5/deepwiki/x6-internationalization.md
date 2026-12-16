<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · extra page Internationalization · fetched 2026-11-19 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/local_cache.py](acestep/local_cache.py)
- [acestep/local_cache_thread_safety_test.py](acestep/local_cache_thread_safety_test.py)
- [acestep/ui/gradio/__init__.py](acestep/ui/gradio/__init__.py)
- [acestep/ui/gradio/api/__init__.py](acestep/ui/gradio/api/__init__.py)
- [acestep/ui/gradio/api/api_routes_thread_safety_test.py](acestep/ui/gradio/api/api_routes_thread_safety_test.py)
- [acestep/ui/gradio/i18n/__init__.py](acestep/ui/gradio/i18n/__init__.py)
- [acestep/ui/gradio/i18n/en.json](acestep/ui/gradio/i18n/en.json)
- [acestep/ui/gradio/i18n/he.json](acestep/ui/gradio/i18n/he.json)
- [acestep/ui/gradio/i18n/i18n.py](acestep/ui/gradio/i18n/i18n.py)
- [acestep/ui/gradio/i18n/i18n_thread_safety_test.py](acestep/ui/gradio/i18n/i18n_thread_safety_test.py)
- [acestep/ui/gradio/i18n/ja.json](acestep/ui/gradio/i18n/ja.json)
- [acestep/ui/gradio/i18n/pt.json](acestep/ui/gradio/i18n/pt.json)
- [acestep/ui/gradio/i18n/zh.json](acestep/ui/gradio/i18n/zh.json)
- [acestep/ui/gradio/interfaces/generation_advanced_primary_controls.py](acestep/ui/gradio/interfaces/generation_advanced_primary_controls.py)

</details>



## Purpose and Scope

The internationalization (i18n) system in ACE-Step 1.5 provides a robust, thread-safe framework for localizing the Gradio Web UI and associated services. It manages multi-language support through JSON-based translation files, allowing for dynamic switching of UI labels, tooltips, and status messages. The system is specifically designed to handle concurrent user requests in a web environment by isolating language contexts using Python's `contextvars`, ensuring that the language preference of one user does not leak into the session of another.

---

## Core Architecture

The i18n system is centered around the `I18n` class, which acts as a central registry for all translations. It supports a singleton pattern via `get_i18n()` to ensure consistent state across the application.

### Key Components

| Entity | Role | Source |
|:---|:---|:---|
| `I18n` | Main handler class for loading JSON files and resolving keys. | [acestep/ui/gradio/i18n/i18n.py:21-143]() |
| `_current_language_var` | A `contextvars.ContextVar` that stores the language for the current execution thread. | [acestep/ui/gradio/i18n/i18n.py:16-18]() |
| `t()` | Global convenience function for translating keys based on current context. | [acestep/ui/gradio/i18n/i18n.py:199-211]() |
| `set_language_context` | Scopes the current thread/request to a specific language. | [acestep/ui/gradio/i18n/i18n.py:173-191]() |
| `_i18n_lock` | Threading lock used to protect the singleton initialization and instance-level state. | [acestep/ui/gradio/i18n/i18n.py:147-147]() |

### Data Flow and Translation Resolution

The following diagram illustrates how a translation request (Natural Language Space) is resolved through the code entities (Code Entity Space).

Title: Translation Resolution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Req["UI Request (e.g., 'Generate' button label)"]
        UserLang["User Preferred Language (e.g., 'zh')"]
    end

    subgraph "Code Entity Space"
        TFunc["t(key, **kwargs)"]
        CtxVar["_current_language_var (ContextVar)"]
        I18nInst["I18n Singleton Instance"]
        TransDict["self.translations (Dict)"]
        Lock["self._lock (threading.Lock)"]
        NestedVal["_get_nested_value()"]
    end

    Req --> TFunc
    UserLang --> CtxVar
    TFunc --> CtxVar
    
    CtxVar -- "1. Try Context Language" --> TransDict
    CtxVar -- "2. If None" --> Lock
    Lock --> I18nInst
    I18nInst -- "Fallback to Instance Default" --> TransDict
    
    TransDict --> NestedVal
    NestedVal -- "Resolution Chain" --> FinalStr["Localized String"]
    
    subgraph "Fallback Hierarchy"
        direction TB
        F1["Target Language"]
        F2["English ('en')"]
        F3["Raw Key String"]
        F1 --> F2 --> F3
    end
    FinalStr --- F1
```

**Sources:** [acestep/ui/gradio/i18n/i18n.py:74-107](), [acestep/ui/gradio/i18n/i18n.py:145-171](), [acestep/ui/gradio/i18n/i18n.py:109-129]()

---

## Thread-Safe Context Isolation

In a Gradio or FastAPI environment, multiple users may access the UI simultaneously with different language settings. ACE-Step 1.5 prevents "cross-talk" using `ContextVar` isolation.

### Isolation Mechanism

1.  **Global Singleton:** The `I18n` instance is shared across all threads but its `current_language` attribute is only used as a global fallback [acestep/ui/gradio/i18n/i18n.py:79-81]().
2.  **Per-Request Context:** When a request starts (e.g., a Gradio event or API call), `set_language_context(lang)` is invoked. This stores the language in a `ContextVar` that is local to the current execution context and propagates across asynchronous tasks [acestep/ui/gradio/i18n/i18n.py:173-191]().
3.  **Resolution Logic:** The `t()` function prioritizes the `ContextVar`. If the `ContextVar` is unset (`None`), it falls back to the instance-level `current_language` protected by `_lock` [acestep/ui/gradio/i18n/i18n.py:78-81]().

### Thread Safety Verification

The system includes dedicated tests to ensure that concurrent calls to `get_i18n()` return the same object and that language contexts do not interfere between threads.

Title: Thread Isolation Sequence
```mermaid
sequenceDiagram
    participant T1 as "Thread 1 (User A: zh)"
    participant T2 as "Thread 2 (User B: ja)"
    participant CV as "_current_language_var"
    participant I18n as "I18n Singleton"

    Note over T1, T2: Concurrent Execution
    T1->>CV: set_language_context('zh')
    T2->>CV: set_language_context('ja')
    
    T1->>I18n: t('app.title')
    I18n->>CV: get() -> 'zh'
    I18n-->>T1: Returns Chinese Title ("游乐场")
    
    T2->>I18n: t('app.title')
    I18n->>CV: get() -> 'ja'
    I18n-->>T2: Returns Japanese Title ("プレイグラウンド")
```

**Sources:** [acestep/ui/gradio/i18n/i18n_thread_safety_test.py:22-47](), [acestep/ui/gradio/i18n/i18n_thread_safety_test.py:110-142]()

---

## Translation Management

### File Loading and Supported Languages

Translations are stored as JSON files alongside the `i18n.py` module. Upon initialization, the `I18n` class scans the directory and populates the `translations` dictionary [acestep/ui/gradio/i18n/i18n.py:37-64](). Supported languages currently include:

*   **English (`en.json`)**: Default fallback [acestep/ui/gradio/i18n/en.json:1-11]().
*   **Chinese (`zh.json`)**: [acestep/ui/gradio/i18n/zh.json:1-11]().
*   **Japanese (`ja.json`)**: [acestep/ui/gradio/i18n/ja.json:1-11]().
*   **Portuguese (`pt.json`)**: [acestep/ui/gradio/i18n/pt.json:1-11]().
*   **Hebrew (`he.json`)**: [acestep/ui/gradio/i18n/he.json:1-11]().

### Key Resolution (Dot Notation)

The system supports hierarchical JSON structures. The `_get_nested_value` method allows retrieving deeply nested keys using dot notation, such as `generation.advanced_lm_section` [acestep/ui/gradio/i18n/i18n.py:109-129]().

### Language Metadata

Each translation file contains a `common.language_metadata` section providing metadata for UI selection:

| Key | Description | Example (en.json) |
|:---|:---|:---|
| `name` | English name of the language | "English" |
| `native_name` | Native name of the language | "English" |

**Sources:** [acestep/ui/gradio/i18n/en.json:7-10](), [acestep/ui/gradio/i18n/i18n.py:58-63]()

---

## Integration with UI Components

UI components utilize the `t()` function to dynamically render labels based on the active language context. This is prevalent in complex interface builders like LoRA and LM controls.

Title: UI Control Localization
```mermaid
graph LR
    subgraph "UI Construction (Code Entity Space)"
        BLC["build_lm_controls()"]
        BLR["build_lora_controls()"]
        T["t() function"]
    end

    subgraph "Gradio Components"
        Accordion["gr.Accordion"]
        Slider["gr.Slider"]
        Checkbox["gr.Checkbox"]
    end

    BLC --> T
    BLR --> T
    T -- "Returns localized 'generation.cot_metas_label'" --> Checkbox
    T -- "Returns localized 'generation.advanced_lm_section'" --> Accordion
```

**Sources:** [acestep/ui/gradio/interfaces/generation_advanced_primary_controls.py:20-73](), [acestep/ui/gradio/interfaces/generation_advanced_primary_controls.py:127-132]()

---

## Implementation Details

### Key Functions and Classes

| Function/Class | Description |
|:---|:---|
| `I18n.__init__` | Loads all `.json` files and populates `self.translations` and `self.languages_info`. |
| `I18n.t(key, **kwargs)` | Performs the translation with support for Python string formatting (e.g., `sample {n}`). |
| `get_available_languages_info` | Returns a list of tuples `(code, name, native_name)` for populating language dropdowns. |
| `reset_language_context(token)` | Restores the `ContextVar` to its previous state using the token from `set_language_context`. |

**Sources:** [acestep/ui/gradio/i18n/i18n.py:24-35](), [acestep/ui/gradio/i18n/i18n.py:101-105](), [acestep/ui/gradio/i18n/i18n.py:135-143](), [acestep/ui/gradio/i18n/i18n.py:194-196]()

### Performance and Persistence

While the i18n system resides in memory for high-speed access, it exists alongside the `LocalCache` system. `LocalCache` provides a Redis-compatible API using `diskcache` as a backend, supporting persistent storage and TTL expiration for session-related data that may interact with user preferences [acestep/local_cache.py:19-55]().

**Sources:** [acestep/local_cache.py:19-55](), [acestep/ui/gradio/i18n/i18n.py:34-35]()

---

