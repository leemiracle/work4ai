<!-- source: DeepWiki mcp.deepwiki.com · repo Niko1221/Strata · extra page Reasoning and Tool Calling · fetched 2026-11-19 -->

# Reasoning and Tool Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [serve/frontend.py](serve/frontend.py)
- [serve/test_dsv41.py](serve/test_dsv41.py)
- [serve/test_history_tools.py](serve/test_history_tools.py)
- [serve/test_param_end_options.py](serve/test_param_end_options.py)
- [serve/test_parser_call_scan.py](serve/test_parser_call_scan.py)
- [serve/test_parser_markdown_code.py](serve/test_parser_markdown_code.py)
- [serve/test_parser_track.py](serve/test_parser_track.py)
- [serve/test_quoted_call_values.py](serve/test_quoted_call_values.py)
- [serve/test_stop_holdback.py](serve/test_stop_holdback.py)
- [serve/test_tool_search.py](serve/test_tool_search.py)

</details>



## Purpose and Scope

This page documents the reasoning and tool-calling mechanisms within the Strata serving layer (section 4.1.3). It details how `serve/frontend.py` recognizes, tracks, and processes structured reasoning spans (``), tool calls (`<tool_call><function=NAME><parameter=P>VALUE</parameter>...</function></tool_call>`), markdown-fenced code rules, history-backed tool resolution, and DeepSeek chat template rendering.

Sources: [serve/frontend.py:1-125](), [serve/test_tool_search.py:1-43]()

---

## OutputParser and Reasoning Spans

The `OutputParser` class defined in [serve/frontend.py:40-125]() processes streamed text tokens incrementally. It parses incoming chunks without emitting partial tags or malformed XML fragments to API clients.

### Key Mechanisms
- **Stateful Buffer Tracking**: The parser maintains an internal buffer and tracks line structures, fences, and backticks via `_track` in [serve/frontend.py]() to ensure token chunking boundaries do not corrupt parsing state.
- **Reasoning Isolation**: Content enclosed within `` is routed into reasoning channels or specialized event streams, separating internal deliberation from final outputs.

### Data Flow Diagram: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Engine Stream (Text Tokens)"] --> B["Token ID Detokenization"]
    end
    subgraph "Code Entity Space"
        B --> C["serve/frontend.py:OutputParser.feed(text)"]
        C --> D{{"Tag Matcher"}}
        D -->|""| E["Emit reasoning Event"]
        D -->|"<tool_call>..."| F["Emit tool_call Event"]
        D -->|Plain Text| G["Emit content Event"]
        E --> H["serve/frontend.py:OutputParser.finish()"]
        F --> H
        G --> H
    end
    H --> I["Streaming HTTP Response"]
```

Sources: [serve/frontend.py:40-125](), [serve/test_parser_track.py:13-41]()

---

## Reasoning Effort Mapping

API clients can request varying degrees of reasoning effort or budget via parameters like OpenAI's effort configurations or Anthropic's reasoning budget tokens and explicit thinking flags.

### Implementation Details
- Normalization functions such as `anthropic_to_messages` and `openai_to_messages` in [serve/frontend.py]() convert client parameters into template rendering directives.
- System prompt adjustments and deliberation depth modifiers are coordinated through prompt template wrappers.

### Data Flow Diagram: Effort Parameter Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Client API Request with effort/budget"] --> B["Request Normalization"]
    end
    subgraph "Code Entity Space"
        B --> C["serve/frontend.py:anthropic_to_messages"]
        C --> D["serve/frontend.py:ChatTemplate.render()"]
        D --> E["serve/server.py:Service"]
        E --> F["serve/server.py:MockEngine.generate()"]
    end
```

Sources: [serve/frontend.py:40-125](), [serve/server.py:57-68]()

---

## Tool-Call Rescue, Validation, Name Aliasing, and History Tools

Models emit tool calls in structured XML tags. The parsing pipeline implements rescue rules, deferred tool loading (Tool Search), history preservation, and aliasing to handle formatting deviations gracefully.

### Rescue Logic and Aliasing
- **Rescue Rules**: Tool calls inside a `<think>` block are rescued and treated as genuine tool calls if matching declared client tools exist [serve/test_tool_search.py:91-94]().
- **History Tools**: Utilities like `with_history_tools` in [serve/server.py]() ensure that a call to a tool previously invoked in conversation history remains recognized as a tool call even if omitted from the current turn's tool declaration list [serve/test_history_tools.py:1-31]().
- **Tool Search & Deferred Loading**: Supports Anthropic's `defer_loading` and `ToolSearch` patterns where MCP tools are loaded dynamically via reference blocks [serve/test_tool_search.py:1-43]().
- **Name Aliasing & Prefixes**: Handles prefixed names like `tools.write` or `functions.write` mapped to declared tool definitions [serve/test_history_tools.py:73-104]().

### Diagram: Tool-Call Processing and Rescue Decision

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Token Stream with <tool_call>"] --> B["Incremental Text Buffer"]
    end
    subgraph "Code Entity Space"
        B --> C["serve/frontend.py:OutputParser.feed()"]
        C --> D{{"Declared or History Tool?"}}
        D -->|Yes| E["serve/frontend.py:Emit tool_call Event"]
        D -->|No / Unresolved| F["serve/frontend.py:Fall back to content/reasoning"]
        E --> G["serve/mcp.py:McpServer Tool Execution"]
    end
```

Sources: [serve/frontend.py:40-125](), [serve/test_tool_search.py:1-43](), [serve/test_history_tools.py:1-31]()

---

## Parameter End Options and Markdown Code Fences

To prevent ordinary documentation, markdown blocks, or source code examples from being incorrectly parsed as active tool calls, `OutputParser` enforces strict structural guardrails.

### Guardrail Rules
- **Markdown Fences (`#4702`, `#4703`)**: Tool calls embedded within 3- or 4-backtick markdown blocks or indented code blocks (4 spaces after a blank line) are treated as literal text rather than executable tool calls [serve/test_parser_markdown_code.py:1-77]().
- **Parameter Closing (`#4701`)**: Closing tags like `</parameter>`, `</function>`, and `</tool_call>` settle parameter values unless followed by prose and a subsequent closing sequence without an intervening opener [serve/test_param_end_options.py:1-47](). Lookahead is bounded by `CLOSE_LOOKAHEAD_CHARS`.

Sources: [serve/test_param_end_options.py:1-47](), [serve/test_parser_markdown_code.py:1-77]()

---

## Parser Tracks, Loop Recovery, and Test Fixtures

Strata relies on a test suite and parsing tracks to ensure resilience against streaming fragmentation and malformed outputs.

- **Parser Track Tests (`serve/test_parser_track.py`)**: Validate that splitting engine output into varying chunk sizes produces invariant parsing and state tracking results [serve/test_parser_track.py:43-75]().
- **Call Scan Parity (`serve/test_parser_call_scan.py`)**: Compares wrapped-call prechecks against structural text scans.
- **Quoted Call Values (`serve/test_quoted_call_values.py`)**: Verifies that string arguments containing quoted tool transcripts or heredocs remain intact [serve/test_quoted_call_values.py:28-54]().

Sources: [serve/test_parser_track.py:43-75](), [serve/test_parser_call_scan.py:1-44](), [serve/test_quoted_call_values.py:28-54]()

---

## DeepSeek Chat Template Handling

DeepSeek model variants utilize specialized chat templates, reasoning tags, and DSML (DeepSeek Model Language) tool-calling specifications.

### Template Integration
- Managed via `ChatTemplate` in [serve/frontend.py:40-115](), which initializes an `ImmutableSandboxedEnvironment` with custom JSON filters and exception handling [serve/frontend.py:40-56]().
- Tested via specialized harnesses like `serve/test_dsv41.py`, verifying tokenizers, DSML tool translation, and golden prompt compatibility [serve/test_dsv41.py:1-138]().

Sources: [serve/frontend.py:40-115](), [serve/test_dsv41.py:1-138]()

---

# Summary Table of Key Files and Roles

| File Path | Role Description | Lines / Section |
|---|---|---|
| `serve/frontend.py` | Implements `OutputParser`, `ChatTemplate`, reasoning/tool extraction, and capability detection | [serve/frontend.py:1-1961]() |
| `serve/server.py` | Service lifecycle, stop matching, history tools integration, and engine wrapping | [serve/server.py:1-150]() |
| `serve/test_tool_search.py` | Tests Anthropic tool search, deferred loading, and placeholder tool resolution | [serve/test_tool_search.py:1-148]() |
| `serve/test_history_tools.py` | Validates retention of conversation history tool calls and namespace prefixes | [serve/test_history_tools.py:1-106]() |
| `serve/test_param_end_options.py` | Tests parameter closing options, lookahead limits, and streaming chunk resilience | [serve/test_param_end_options.py:1-97]() |
| `serve/test_parser_track.py` | Validates parser state tracking invariance across varied chunk sizes | [serve/test_parser_track.py:1-136]() |
| `serve/test_dsv41.py` | Tests DeepSeek-V4.1 tokenization, chat template rendering, and DSML integration | [serve/test_dsv41.py:1-793]() |

Sources: [serve/frontend.py:1-1961](), [serve/server.py:1-150](), [serve/test_tool_search.py:1-148](), [serve/test_history_tools.py:1-106](), [serve/test_param_end_options.py:1-97](), [serve/test_parser_track.py:1-136](), [serve/test_dsv41.py:1-793]()

---

