<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/E-CommerceBench · page 4 Context Management · fetched 2026-11-18 -->

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [context_manager/__init__.py](context_manager/__init__.py)
- [context_manager/base.py](context_manager/base.py)

</details>



The Context Management subsystem handles token-counted conversation history and context window editing for long-horizon merchant runs. Because E-Commerce Bench evaluates agents over extended multi-day operational spans, conversation histories can exceed model context limits. The `ContextManager` class tracks message token footprints, evaluates token budgets, and purges obsolete tool-call and response groups while preserving critical initialization messages [context_manager/base.py:16-157]().

This is a parent page providing a high-level overview. For detailed technical specifications, refer to the child pages:
- [Context Editor Strategy](#4.1) — Trigger thresholds, keep/clear policy, truncation notices, and the `ContextManager` base interface.
- [Bundled Tokenizer Assets](#4.2) — Local tokenizer files (vocab, merges, `tokenizer.json`, chat templates, configs) used for precise token counting.

---

## Architecture Overview

The context management architecture bridges natural language agent interactions with underlying code entities and tokenization utilities. The diagram below maps system components to their concrete implementations.

```mermaid
graph TD
    "AgentLoop" -->|"appends messages"| CM["ContextManager\n(context_manager/base.py:16)"]
    CM -->|"encodes/counts"| Tok["AutoTokenizer\n(transformers)"]
    CM -->|"evaluates capacity"| CE["apply_context_editing\n(context_manager/context_editor.py)"]
    CE -->|"marks cleared"| Msgs["Message Array\n(_cleared=True)"]
    
    subgraph "Code Entity Space"
    CM
    Tok
    CE
    Msgs
    end
    
    subgraph "Natural Language Space"
    NL_Prompt["System / User Prompts"]
    NL_Tools["Tool Calls & Responses"]
    end
    
    NL_Prompt -->|"adds"| CM
    NL_Tools -->|"adds"| CM
```

Sources: `context_manager/base.py:16-157`

---

## Core Interface & Lifecycle

The primary entry point for context tracking is the `ContextManager` class defined in `context_manager/base.py` [context_manager/base.py:16](). It wraps an underlying HuggingFace tokenizer (`AutoTokenizer`) to measure text and message footprints (`count_tokens`, `_count_message_tokens`) [context_manager/base.py:49-73]().

Messages are added via `add_message()` [context_manager/base.py:79-84](), which tracks individual message token counts. When active token usage approaches capacity limits, `apply_context_editing()` is invoked to selectively clear historical tool interactions without breaking tool-response pairing constraints [context_manager/base.py:123-136]().

```mermaid
sequenceDiagram
    participant Agent as EcommerceBenchAgent
    participant CM as ContextManager<br/>(context_manager/base.py)
    participant Tok as AutoTokenizer

    Agent->>CM: add_message(message)
    CM->>Tok: encode(content / tool_calls)
    Tok-->>CM: token count
    CM-->>Agent: record stored
    
    Note over Agent,CM: Periodic Check
    Agent->>CM: apply_context_editing()
    CM->>CM: evaluate token usage vs trigger
    CM->>CM: mark obsolete turns _cleared=True
    CM-->>Agent: return warning notice & freed count
    
    Agent->>CM: get_messages()
    CM-->>Agent: return filtered active conversation
```

Sources: `context_manager/base.py:30-157`

---

## Child Page Links

- **[Context Editor Strategy](#4.1)**: Covers trigger thresholds, keep/clear policies, truncation warning notices, and the complete `ContextManager` interface.
- **[Bundled Tokenizer Assets](#4.2)**: Details the local tokenizer files, vocabularies, merge rules, and configuration assets required for deterministic token counting.

---

