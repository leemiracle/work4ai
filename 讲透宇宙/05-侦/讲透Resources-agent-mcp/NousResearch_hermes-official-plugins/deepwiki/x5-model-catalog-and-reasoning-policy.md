<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-official-plugins · extra page Model Catalog and Reasoning Policy · fetched 2026-11-16 -->

# Model Catalog and Reasoning Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [claude-subscription-directsdk/model_catalog.py](claude-subscription-directsdk/model_catalog.py)
- [claude-subscription-directsdk/tests/test_directsdk.py](claude-subscription-directsdk/tests/test_directsdk.py)
- [claude-subscription-directsdk/tests/test_directsdk_headers.py](claude-subscription-directsdk/tests/test_directsdk_headers.py)
- [claude-subscription-directsdk/tests/test_directsdk_models.py](claude-subscription-directsdk/tests/test_directsdk_models.py)
- [claude-subscription-directsdk/tests/test_directsdk_reasoning_off.py](claude-subscription-directsdk/tests/test_directsdk_reasoning_off.py)
- [claude-subscription-directsdk/tests/test_directsdk_tool_names.py](claude-subscription-directsdk/tests/test_directsdk_tool_names.py)

</details>



The purpose and scope of `claude-subscription-directsdk/model_catalog.py` is to manage the translation between Hermes model aliases (such as `sonnet`, `haiku`, `opus`) and native Anthropic Claude CLI model identifiers. It defines context window boundaries, handles `[1m]` 1-million-token routing, enforces mandatory-thinking constraints for models that reject disabled thinking states, configures adaptive thinking parameters, and coordinates metadata and capabilities with Hermes core.

---

## 1. Model Catalog, Aliases, and Context Windows

The module maintains static definitions for supported model families, their mapping through short-name aliases, and their maximum supported context windows (`[claude-subscription-directsdk/model_catalog.py:2-31]()`).

### Context Windows and Aliases
The `CONTEXT_WINDOWS` dictionary maps canonical model identifiers to integer token counts, predominantly `1_000_000` or `200_000` `[claude-subscription-directsdk/model_catalog.py:2-11]()`. The `ALIASES` dictionary maps shorthand handles (`sonnet`, `haiku`, `opus`, `fable`) to their corresponding pinned canonical versions `[claude-subscription-directsdk/model_catalog.py:22-28]()`.

### Route Normalization (`_route_base`)
The function `_route_base(base)` resolves user-supplied or shorthand strings to catalogued identifiers `[claude-subscription-directsdk/model_catalog.py:34-50]()`. It normalizes dots to dashes, strips vendor prefixes like `claude-`, and validates against both `CONTEXT_WINDOWS` and `ALIASES`. If no match is found, it returns the string unchanged so that downstream CLI validation can handle unknown routes cleanly.

```python
def _route_base(base):
    if base in ALIASES or base in CONTEXT_WINDOWS:
        return base
    dotted = base.replace('.', '-')
    if dotted != base:
        return _route_base(dotted)
    without_vendor = base.removeprefix('claude-')
    if 'claude-' + without_vendor in CONTEXT_WINDOWS or 'claude-' + without_vendor in ALIASES:
        return 'claude-' + without_vendor
    return base
```
*(Reference: `claude-subscription-directsdk/model_catalog.py:34-50`)*

### Native Model Selection (`native_model`)
The function `native_model(model)` extracts the base model string by removing any `[1m]` suffix, resolves its base via `_route_base()`, matches it against canonical targets, and appends `[1m]` if the context window is 1,000,000 tokens `[claude-subscription-directsdk/model_catalog.py:53-67]()`. For Haiku 4.5 (200K window), requesting `[1m]` raises a `ValueError` `[claude-subscription-directsdk/model_catalog.py:63-65]()`.

```mermaid
title "Natural Language Route Translation"

graph TD
    A["UserRequest(model='sonnet-5.5')"] --> B["_route_base('sonnet-5.5')"]
    B --> C["ALIASES.get('sonnet-5-5') -> 'claude-sonnet-5-5'"]
    C --> D["native_model()"]
    D --> E{{"Window == 1_000_000?"}}
    E -->|Yes| F["Return 'claude-sonnet-5-5[1m]'"]
    E -->|No| G["Return canonical model"]
```
*Sources: `claude-subscription-directsdk/model_catalog.py:34-67`*, `[claude-subscription-directsdk/tests/test_directsdk_models.py:35-55]()`

---

## 2. Reasoning Policy and Thinking Configuration

Certain modern Claude models reject requests that explicitly set `thinking: {"type": "disabled"}` with an upstream `400` error code `[claude-subscription-directsdk/model_catalog.py:12-21]()`. `model_catalog.py` implements specialized policy checks to handle these families safely.

### Mandatory Thinking Families
The tuple `MANDATORY_THINKING` lists model prefixes (`claude-fable`, `claude-opus-5-5`, `claude-sonnet-5-5`, `claude-haiku-5-5`) where thinking cannot be disabled `[claude-subscription-directsdk/model_catalog.py:21]()`. 

- **`accepts_thinking_disable(model)`**: Evaluates whether a given model route permits a disabled thinking block `[claude-subscription-directsdk/model_catalog.py:70-73]()`. If the model belongs to a mandatory-thinking family, this returns `False`, causing the request builder to omit the disable parameter and instead apply `output_config.effort: low` `[claude-subscription-directsdk/tests/test_directsdk_reasoning_off.py:14-22]()`.
- **`supports_adaptive_thinking(model)`**: Determines if adaptive thinking is supported `[claude-subscription-directsdk/model_catalog.py:76-80]`. Models like `claude-haiku-4-5-20251001` belong to `NO_ADAPTIVE_THINKING` and reject adaptive mode `[claude-subscription-directsdk/model_catalog.py:29-31]()`.

```mermaid
title "Reasoning Policy Evaluation Flow"

graph TD
    A["Request(model, reasoning_config)"] --> B["accepts_thinking_disable(model)"]
    B --> C{{"Is model in MANDATORY_THINKING?"}}
    C -->|Yes| D["Omit disable / Set output_config.effort = low"]
    C -->|No| E["Apply thinking: {'type': 'disabled'}"]
    
    F["supports_adaptive_thinking(model)"] --> G{{"Model in NO_ADAPTIVE_THINKING?"}}
    G -->|Yes| H["Exclude adaptive thinking type"]
    G -->|No| I["Apply thinking: {'type': 'adaptive', 'display': 'summarized'}"]
```
*Sources: `claude-subscription-directsdk/model_catalog.py:70-80`*, `[claude-subscription-directsdk/tests/test_directsdk_reasoning_off.py:1-43]()`

---

## 3. Capabilities and Session Metadata Integration

To ensure Hermes core correctly recognizes capabilities, window lengths, and vision support, `model_catalog.py` exposes structured dictionaries derived from the catalog tables `[claude-subscription-directsdk/model_catalog.py:83-104]()`.

### Metadata and Session Identification
- **`MODEL_METADATA`**: Maps native model identifiers back to their canonical names and context window lengths `[claude-subscription-directsdk/model_catalog.py:83-86]()`.
- **`_session_ids(canonical)`**: Aggregates all valid string variants (canonical name, native model string, and all associated aliases) that a session might reference for a given route `[claude-subscription-directsdk/model_catalog.py:89-95]()`.
- **`MODEL_CAPABILITIES`**: Exports capability dicts declaring `supports_vision: True` and the appropriate `context_window` for every known session variant `[claude-subscription-directsdk/model_catalog.py:100-104]()`.

| Constant / Function | Target Scope | Return Type | Purpose |
| :--- | :--- | :--- | :--- |
| `CONTEXT_WINDOWS` | Catalog keys | `dict[str, int]` | Defines token limits per model route. |
| `ALIASES` | Shorthand mappings | `dict[str, str]` | Maps names like `sonnet` to pinned identifiers. |
| `native_model()` | Request payload | `str` | Prepares model strings and injects `[1m]` tags. |
| `MODEL_CAPABILITIES` | Hermes core sync | `dict[str, dict]` | Informs core of vision and context window limits. |

*Sources: `claude-subscription-directsdk/model_catalog.py:2-11`, `83-104`*

---

## 4. Tool and Schema Normalization

While `model_catalog.py` handles model-level routing and policy, tool and schema normalization guarantees that MCP tool definitions adhere to Anthropic CLI constraints (such as 64-character name limits and structured argument formatting) [claude-subscription-directsdk/tests/test_directsdk_tool_names.py:1-143](). Long tool names (>50 characters) are mapped deterministically using SHA-256 truncation to prevent collisions while preserving round-trip history state [claude-subscription-directsdk/tests/test_directsdk_tool_names.py:23-37]().

```mermaid
title "Tool Name Normalization and Manifest Mapping"

graph TD
    A["ToolDefinition(name='mcp__server__long_name_...')"] --> B["Check length > 50"]
    B -->|Exceeds| C["Generate 50-char alias + SHA-256 digest"]
    B -->|Valid| D["Preserve literal name"]
    C --> E["Build wire payload with `directsdk.PREFIX`"]
    D --> E
    E --> F["Maintain name mapping dict for history replay"]
```
*Sources: `claude-subscription-directsdk/tests/test_directsdk_tool_names.py:15-64`*

---

