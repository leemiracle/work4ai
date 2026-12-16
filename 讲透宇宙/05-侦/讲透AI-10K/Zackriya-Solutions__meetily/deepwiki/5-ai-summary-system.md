<!-- source: DeepWiki mcp.deepwiki.com · repo Zackriya-Solutions/meetily · page 5 AI Summary System · fetched 2026-11-19 -->

# AI Summary System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/src/lib.rs](frontend/src-tauri/src/lib.rs)
- [frontend/src-tauri/src/summary/commands.rs](frontend/src-tauri/src/summary/commands.rs)
- [frontend/src-tauri/src/summary/mod.rs](frontend/src-tauri/src/summary/mod.rs)
- [frontend/src-tauri/src/summary/processor.rs](frontend/src-tauri/src/summary/processor.rs)
- [frontend/src-tauri/src/summary/service.rs](frontend/src-tauri/src/summary/service.rs)
- [frontend/src/components/LanguagePickerPopover.tsx](frontend/src/components/LanguagePickerPopover.tsx)
- [frontend/src/components/MeetingDetails/SummaryPanel.tsx](frontend/src/components/MeetingDetails/SummaryPanel.tsx)
- [frontend/src/components/SummaryLanguageSettings.tsx](frontend/src/components/SummaryLanguageSettings.tsx)
- [frontend/src/hooks/meeting-details/useSummaryGeneration.ts](frontend/src/hooks/meeting-details/useSummaryGeneration.ts)
- [frontend/src/hooks/useRecentLanguages.ts](frontend/src/hooks/useRecentLanguages.ts)
- [frontend/src/lib/summary-languages.ts](frontend/src/lib/summary-languages.ts)

</details>



This page documents how Meetily converts a meeting transcript into a formatted AI summary: the processing pipeline, the supported LLM provider backends, the `SummaryProcess` lifecycle, and the mechanism by which the frontend drives and polls generation.

For the transcription system that produces the raw text fed into this pipeline, see [Transcription Engines](#4). For the database schema of the `summary_processes` table, see [Data Layer](#6). For the detailed summary generation flow from a frontend perspective, see [Summary Generation Flow](#5.1). For the built-in AI sidecar in depth, see [Built-in AI and llama-helper Sidecar](#5.2). For external provider configuration, see [LLM Provider Integrations](#5.3).

---

## Module Structure

All summary logic lives under `frontend/src-tauri/src/summary/`. The module is divided into focused sub-modules.

| Sub-module | File | Role |
|---|---|---|
| `commands` | `summary/commands.rs` | Tauri command handlers (`api_process_transcript`, `api_get_summary`, etc.) |
| `llm_client` | `summary/llm_client.rs` | Provider-agnostic `generate_summary` function and `LLMProvider` enum |
| `processor` | `summary/processor.rs` | Text chunking, multi-pass summarization, and English normalization |
| `service` | `summary/service.rs` | `SummaryService` — background task orchestration and result caching |
| `templates` | `summary/templates.rs` | Template loading, `to_markdown_structure`, `to_section_instructions` |
| `language_detection`| `summary/language_detection.rs` | Logic for detecting the dominant language of a transcript |
| `metadata` | `summary/metadata.rs` | Reading/writing language preferences to meeting `metadata.json` |

Sources: [frontend/src-tauri/src/summary/mod.rs:1-78](), [frontend/src-tauri/src/summary/commands.rs:1-65]()

---

## End-to-End Pipeline

The summary generation process is asynchronous. The frontend initiates the request via a Tauri command, which spawns a background task. The frontend then polls for status updates until completion.

**AI Summary Generation Pipeline**

```mermaid
flowchart TD
    FE["useSummaryGeneration.ts\n(Frontend Hook)"] -->|"invoke api_process_transcript"| CMD["commands::api_process_transcript\n(Tauri command)"]

    CMD --> RESET["SummaryProcessesRepository\ncreate_or_reset_process()\nstatus = 'PENDING'"]
    CMD --> SPAWN["tokio::spawn\nSummaryService::process_transcript_background()"]

    SPAWN --> LANG["resolve_summary_language()\n(Auto-detect or Metadata)"]
    SPAWN --> PROC["processor::generate_meeting_summary()"]
    
    PROC --> LLM["llm_client::generate_summary()\nroutes to provider"]
    
    LLM --> NORM["processor::resolve_final_language_action()\n(English Normalization or Translation)"]
    
    NORM --> RESULT["(final_markdown, english_cache)"]

    RESULT -->|"success"| COMPLETE["SummaryProcessesRepository\nupdate_process_completed()\nstatus = 'completed'"]
    RESULT -->|"cancelled"| CANCEL["update_process_cancelled()\nstatus = 'cancelled'"]
    RESULT -->|"error"| FAIL["update_process_failed()\nstatus = 'failed'"]

    COMPLETE --> DB[("SQLite\nsummary_processes table")]
    CANCEL --> DB
    FAIL --> DB

    DB -->|"frontend polls api_get_summary"| SIDEBAR["SidebarProvider.tsx\nstartSummaryPolling()"]
    SIDEBAR --> PANEL["SummaryPanel.tsx\n(BlockNote editor)"]
```

Sources: [frontend/src-tauri/src/summary/service.rs:192-358](), [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:100-160](), [frontend/src-tauri/src/summary/processor.rs:36-47]()

---

## LLM Provider Routing

The `LLMProvider` enum in `summary/llm_client.rs` is the central discriminator for routing generation requests. All providers share the same call signature through `generate_summary`.

**LLMProvider Routing and Data Structures**

```mermaid
flowchart LR
    GS["generate_summary()\nllm_client.rs"] --> ENUM{"LLMProvider\nenum"}

    ENUM -->|"BuiltInAI"| BIA["BuiltInAIClient\n→ llama-helper sidecar"]
    ENUM -->|"Ollama"| OLL["OllamaClient\n(OpenAI-compatible)"]
    ENUM -->|"OpenAI"| OAI["OpenAIClient\n(api.openai.com)"]
    ENUM -->|"Anthropic"| ANT["AnthropicClient\n(api.anthropic.com)"]
    ENUM -->|"CustomOpenAI"| CUS["CustomOpenAIClient\n(CustomOpenAIConfig)"]

    subgraph Config ["Code Entity Space"]
        direction TB
        COC["CustomOpenAIConfig struct"]
        MC["ModelConfig (Frontend)"]
    end

    CUS -.-> COC
    FE_UI["SummaryPanel.tsx"] -.-> MC
```

Sources: [frontend/src-tauri/src/summary/llm_client.rs:67-92](), [frontend/src-tauri/src/summary/mod.rs:15-31](), [frontend/src-tauri/src/summary/processor.rs:1-5]()

---

## Language Handling and English Normalization

Meetily implements a "English-first" internal pipeline. Summaries are initially generated in English to maximize LLM reasoning performance, then normalized or translated based on user preference.

| Action | Logic |
|---|---|
| **Auto-Detection** | `detect_summary_language` analyzes transcript chunks to determine the dominant language. |
| **English Normalization** | If the target is English, `english_normalization_system_prompt` is used to clean the Markdown. |
| **Translation Pass** | If a specific language is requested (e.g., Spanish), a second LLM pass uses `translation_system_prompt`. |
| **Caching** | `EnglishSummaryCache` stores the intermediate English version to allow instant translation switching without re-summarizing. |

Sources: [frontend/src-tauri/src/summary/processor.rs:49-58](), [frontend/src-tauri/src/summary/processor.rs:124-135](), [frontend/src-tauri/src/summary/service.rs:74-79](), [frontend/src-tauri/src/summary/language_detection.rs:10-25]()

---

## Text Chunking Strategy

The `processor::generate_meeting_summary` function manages context window limitations by chunking long transcripts.

| Strategy | Description |
|---|---|
| **Single-pass** | Entire transcript sent as one request. Used when transcript is below `token_threshold`. |
| **Recursive** | Transcript is split via `chunk_text`. Chunks are summarized via `build_chunk_summary_user_prompt`, then combined via `build_combine_summary_user_prompt`. |

Token estimation uses `rough_token_count` (character count based) to avoid the overhead of full BPE tokenization in the Rust core.

Sources: [frontend/src-tauri/src/summary/processor.rs:137-147](), [frontend/src-tauri/src/summary/processor.rs:175-177](), [frontend/src-tauri/src/summary/processor.rs:200-250]()

---

## Summary Process Lifecycle

Each summary generation creates or resets a row in the `summary_processes` table. The `SummaryProcess` database model tracks all state for a single generation attempt, including backups for regeneration safety.

**SummaryProcess Status Transitions**

```mermaid
stateDiagram-v2
    [*] --> PENDING : "api_process_transcript\nBacks up 'result' to 'result_backup'"
    PENDING --> completed : "SummaryService success\nClears backup"
    PENDING --> failed : "SummaryService error\nRestores from 'result_backup'"
    PENDING --> cancelled : "api_cancel_summary\nRestores from 'result_backup'"
    completed --> PENDING : "User triggers Regeneration"
```

Sources: [frontend/src-tauri/src/summary/service.rs:196-204](), [frontend/src-tauri/src/database/repositories/summary.rs:85-119](), [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:166-193]()

---

## Cancellation and Polling

`SummaryService` maintains a global `CANCELLATION_REGISTRY`. Each active generation is registered before the background task starts. 

1. **Cancellation**: `api_cancel_summary` signals the `CancellationToken`. The `processor` and `llm_client` check this token at chunk boundaries to halt execution immediately.
2. **Polling**: `useSummaryGeneration` utilizes `startSummaryPolling` from `SidebarProvider.tsx`. It invokes `api_get_summary` every 5 seconds until the status reaches a terminal state (`completed`, `failed`, or `cancelled`).

Sources: [frontend/src-tauri/src/summary/service.rs:29-30](), [frontend/src-tauri/src/summary/service.rs:207-215](), [frontend/src/hooks/meeting-details/useSummaryGeneration.ts:166-170](), [frontend/src/components/Sidebar/SidebarProvider.tsx:188-267]()

---

## Output Post-Processing

After generation, the system performs cleanup to ensure the result is valid Markdown for the [BlockNote](https://www.blocknotejs.org/) editor:

- **Thinking Tags**: `THINKING_TAG_REGEX` strips `<think>` or `<thinking>` blocks often produced by "reasoning" models (e.g., DeepSeek).
- **Title Stripping**: `strip_title_if_present` removes the leading `# ` H1 if the frontend already displays the meeting title separately.
- **Meeting Name**: `extract_meeting_name_from_markdown` suggests a new meeting title based on the LLM's first H1.

Sources: [frontend/src-tauri/src/summary/processor.rs:11-13](), [frontend/src-tauri/src/summary/service.rs:33-54](), [frontend/src-tauri/src/summary/processor.rs:341-355]()

---

