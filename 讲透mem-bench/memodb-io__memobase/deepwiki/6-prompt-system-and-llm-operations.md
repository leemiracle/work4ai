<!-- source: DeepWiki mcp.deepwiki.com · repo memodb-io/memobase · page 6 Prompt System and LLM Operations · fetched 2026-11-18 -->

# Prompt System and LLM Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/api/memobase_server/__init__.py](src/server/api/memobase_server/__init__.py)
- [src/server/api/memobase_server/controllers/__init__.py](src/server/api/memobase_server/controllers/__init__.py)
- [src/server/api/memobase_server/llms/embeddings/jina_embedding.py](src/server/api/memobase_server/llms/embeddings/jina_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/openai_embedding.py](src/server/api/memobase_server/llms/embeddings/openai_embedding.py)
- [src/server/api/memobase_server/models/database.py](src/server/api/memobase_server/models/database.py)
- [src/server/api/memobase_server/prompts/event_tagging.py](src/server/api/memobase_server/prompts/event_tagging.py)
- [src/server/api/memobase_server/prompts/extract_profile.py](src/server/api/memobase_server/prompts/extract_profile.py)
- [src/server/api/memobase_server/prompts/merge_profile.py](src/server/api/memobase_server/prompts/merge_profile.py)
- [src/server/api/memobase_server/prompts/organize_profile.py](src/server/api/memobase_server/prompts/organize_profile.py)
- [src/server/api/memobase_server/prompts/summary_profile.py](src/server/api/memobase_server/prompts/summary_profile.py)
- [src/server/api/memobase_server/prompts/utils.py](src/server/api/memobase_server/prompts/utils.py)
- [src/server/api/memobase_server/prompts/zh_extract_profile.py](src/server/api/memobase_server/prompts/zh_extract_profile.py)
- [src/server/api/memobase_server/prompts/zh_merge_profile.py](src/server/api/memobase_server/prompts/zh_merge_profile.py)

</details>



## Purpose and Scope

This document provides an overview of Memobase's prompt system architecture and LLM operation management. It covers the organization of prompt templates, LLM provider abstraction, response parsing, token management, and embedding generation. The prompt system is the foundation for all AI-powered memory operations in Memobase, converting user data into structured profiles and events.

For detailed information about:
- Specific prompt templates and their content, see [Prompt Templates](#6.1)
- The multi-stage pipeline that uses these prompts, see [Profile Extract and Merge Pipeline](#6.2)
- Language-specific prompt implementations, see [Multi-Language Support](#6.3)
- Event processing specifics, see [Event Tagging and Summarization](#6.4)

## System Architecture

The prompt system is organized into language-specific modules that provide consistent functional interfaces. Each language module contains the same set of prompt operations (extract, merge, organize, summarize, tag) with culturally-appropriate examples and instructions.

**High-Level Prompt System Organization**

```mermaid
graph TB
    subgraph "Prompt Modules"
        EN["English Prompts<br/>extract_profile.py<br/>merge_profile.py<br/>organize_profile.py<br/>summary_profile.py<br/>event_tagging.py"]
        ZH["Chinese Prompts<br/>zh_extract_profile.py<br/>zh_merge_profile.py<br/>zh_organize_profile.py<br/>zh_summary_profile.py<br/>zh_event_tagging.py"]
    end
    
    subgraph "Configuration Layer"
        CONFIG["CONFIG object<br/>language setting<br/>llm_tab_separator<br/>system_prompt override"]
        TopicTemplates["Topic Templates<br/>user_profile_topics.py<br/>zh_user_profile_topics.py"]
    end
    
    subgraph "Prompt Utilities"
        Utils["utils.py<br/>pack_profiles_into_string()<br/>parse_string_into_profiles()<br/>parse_string_into_merge_action()<br/>meaningless_profile_memo()"]
    end
    
    subgraph "LLM Integration"
        Router["Language Router<br/>selects prompt module<br/>based on CONFIG.language"]
        Complete["llm_complete()<br/>provider abstraction<br/>token counting<br/>telemetry"]
    end
    
    CONFIG --> Router
    TopicTemplates --> EN
    TopicTemplates --> ZH
    
    Router --> EN
    Router --> ZH
    
    EN --> Complete
    ZH --> Complete
    
    Complete --> Utils
    Utils --> Complete
```

**Sources:** [src/server/api/memobase_server/prompts/extract_profile.py:1-8](), [src/server/api/memobase_server/prompts/zh_extract_profile.py:1-9](), [src/server/api/memobase_server/prompts/utils.py:1-12]()

## LLM Completion Flow

The `llm_complete` function serves as the central abstraction for all LLM interactions, handling provider selection, token counting, and telemetry in a unified interface.

**Complete LLM Invocation Pipeline**

```mermaid
sequenceDiagram
    participant Caller
    participant llm_complete
    participant Provider["LLM Provider<br/>(OpenAI/Doubao)"]
    participant Billing["project_cost_token_billing"]
    participant Parser["Response Parser<br/>(utils.py)"]
    
    Caller->>llm_complete: prompt, project_id, add_kwargs
    Note over llm_complete: Count input tokens
    
    llm_complete->>Provider: call completion API
    Provider-->>llm_complete: response text
    
    Note over llm_complete: Count output tokens
    
    llm_complete->>Billing: fire_and_forget()
    Note over Billing: Async billing update
    
    llm_complete-->>Caller: response text
    
    Caller->>Parser: parse_string_into_profiles(response)
    Parser->>Parser: validate format<br/>filter meaningless memos
    Parser-->>Caller: AIUserProfiles object
```

**Sources:** [src/server/api/memobase_server/prompts/utils.py:209-214](), [src/server/api/memobase_server/models/database.py:126-150]()

## Prompt Template Structure

All prompt templates follow a consistent structure with four main components:

| Component | Purpose | File Reference |
|-----------|---------|----------------|
| **System Prompt** | Defines the AI's role and responsibility | [src/server/api/memobase_server/prompts/extract_profile.py:39-43]() |
| **Few-Shot Examples** | Provides input-output pairs to guide behavior | [src/server/api/memobase_server/prompts/extract_profile.py:9-37]() |
| **Format Instructions** | Specifies exact output format requirements | [src/server/api/memobase_server/prompts/extract_profile.py:60-81]() |
| **Input Template** | Structured placeholder for runtime data | [src/server/api/memobase_server/prompts/extract_profile.py:110-120]() |

Each prompt module exports three key functions:
- `get_prompt()`: Returns the formatted prompt template string.
- `get_kwargs()`: Returns additional metadata (e.g., `prompt_id`).
- `pack_input()`: Formats the runtime input data (e.g., existing topics and memos).

**Sources:** [src/server/api/memobase_server/prompts/extract_profile.py:127-154](), [src/server/api/memobase_server/prompts/zh_extract_profile.py:134-161]()

### Tab Separator Configuration

The `CONFIG.llm_tab_separator` (default: `" :: "`) is used to delimit structured data fields. This allows the system to parse LLM responses reliably without requiring strict JSON formatting.

**Example Output Format:**
```
- basic_info :: name :: Alice Johnson
- work :: title :: software engineer
```

**Sources:** [src/server/api/memobase_server/prompts/utils.py:149-152](), [src/server/api/memobase_server/prompts/extract_profile.py:73-74]()

## Response Parsing Strategy

Memobase uses string-based parsing with multiple fallback mechanisms to handle non-standard or malformed LLM responses.

**Response Parsing Architecture**

```mermaid
graph TB
    subgraph "Primary Parsers"
        ProfileParser["parse_string_into_profiles()<br/>utils.py:209"]
        MergeParser["parse_string_into_merge_action()<br/>utils.py:153"]
        YoloMergeParser["parse_string_into_merge_yolo_action()<br/>utils.py:168"]
    end
    
    subgraph "Internal Logic"
        JSONExtract["extract_first_complete_json()<br/>utils.py:60"]
        Meaningless["meaningless_profile_memo()<br/>utils.py:199"]
        ValueParser["parse_value()<br/>utils.py:89"]
    end
    
    ProfileParser --> Meaningless
    MergeParser --> JSONExtract
    JSONExtract --> ValueParser
```

**Sources:** [src/server/api/memobase_server/prompts/utils.py:60-147](), [src/server/api/memobase_server/prompts/utils.py:199-214]()

### Meaningless Value Filtering

The parser filters out common placeholder responses produced by LLMs when information is missing.

| Category | Excluded Values |
|----------|-----------------|
| **Chinese** | `无`, `未提及`, `不清楚`, `未知`, `不详` |
| **English** | `none`, `unknown`, `not mentioned`, `unclear`, `n/a` |

**Sources:** [src/server/api/memobase_server/prompts/utils.py:20-51]()

### Merge Action Parsing

Merge operations determine how new information updates existing profiles via `MERGE_ACTION_SPACE`:
- `APPEND`: Directly add new information.
- `UPDATE`: Rewrite the memo to resolve conflicts or simplify.
- `ABORT`: Abandon the merge if information is redundant or valueless.

**Sources:** [src/server/api/memobase_server/prompts/utils.py:15-19](), [src/server/api/memobase_server/prompts/merge_profile.py:14-18]()

## Embedding Operations

Embedding generation is abstracted to support multiple providers (OpenAI, Jina, Ollama, LM Studio).

**Embedding Provider Architecture**

```mermaid
graph TB
    subgraph "Entry Point"
        OpenAI["openai_embedding()<br/>openai_embedding.py"]
        Jina["jina_embedding()<br/>jina_embedding.py"]
    end
    
    subgraph "Validation"
        DimCheck["check_legal_embedding_dim()<br/>database.py:56"]
    end
    
    OpenAI --> DimCheck
    Jina --> DimCheck
```

**Sources:** [src/server/api/memobase_server/llms/embeddings/openai_embedding.py:7-21](), [src/server/api/memobase_server/models/database.py:56-100]()

### Query vs Document Phase

Providers distinguish between `"document"` (storage) and `"query"` (search) phases. For example, OpenAI allows setting the `dimensions` parameter based on `CONFIG.embedding_dim`.

**Sources:** [src/server/api/memobase_server/llms/embeddings/openai_embedding.py:7-16]()

## Token Management and Billing

All LLM interactions are metered. The system uses model-specific token counting and updates the `Billing` table asynchronously.

**Token Tracking Flow**

```mermaid
graph LR
    subgraph "Billing Logic"
        CostCalc["project_cost_token_billing()"]
        BillingModel["Billing Class<br/>usage_left<br/>next_refill_at"]
    end
    
    CostCalc --> BillingModel
```

**Sources:** [src/server/api/memobase_server/models/database.py:126-150]()

## Prompt Operation Types

Memobase defines five core prompt operations:

| Operation | Module | Purpose |
|-----------|--------|---------|
| **Extract** | `extract_profile.py` | Extract structured facts from user memos. |
| **Merge** | `merge_profile.py` | Determine how to combine new facts with old ones. |
| **Organize** | `organize_profile.py` | Consolidate subtopics to keep profiles concise. |
| **Summarize** | `summary_profile.py` | Extract high-level preferences from profiles. |
| **Tag** | `event_tagging.py` | Extract specific tag values (e.g., emotion) from events. |

**Sources:** [src/server/api/memobase_server/prompts/extract_profile.py](), [src/server/api/memobase_server/prompts/merge_profile.py](), [src/server/api/memobase_server/prompts/organize_profile.py](), [src/server/api/memobase_server/prompts/summary_profile.py](), [src/server/api/memobase_server/prompts/event_tagging.py]()

---

