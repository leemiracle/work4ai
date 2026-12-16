<!-- source: DeepWiki mcp.deepwiki.com · repo Huanshere/VideoLingo · page 6 Translation System · fetched 2026-11-17 -->

# Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/_4_1_summarize.py](core/_4_1_summarize.py)
- [core/_4_2_translate.py](core/_4_2_translate.py)
- [core/_5_split_sub.py](core/_5_split_sub.py)
- [core/prompts.py](core/prompts.py)
- [core/utils/ask_gpt.py](core/utils/ask_gpt.py)

</details>



The Translation System is a core component of VideoLingo responsible for converting transcribed content from the source language to the target language. It employs a sophisticated two-pass translation strategy that balances faithfulness to the original content with natural expression in the target language, while maintaining contextual understanding and terminology consistency.

For information about video processing and transcription that happens before translation, see [Video Processing and Transcription](#5). For details on how translated content is formatted into subtitles, see [Subtitle Generation and Formatting](#7).

## Translation Process Overview

VideoLingo's translation process follows a sequential pipeline designed to ensure high-quality translations:

```mermaid
flowchart TD
    Input["_3_2_split_meaning.txt"] --> Summary["_4_1_summarize.py\n(Terminology Extraction)"]
    Summary --> TranslateAll["_4_2_translate.py\n(translate_all)"]
    
    subgraph "Two-Pass Translation Strategy"
        TranslateAll --> Faithfulness["get_prompt_faithfulness()"]
        Faithfulness --> Expressiveness["get_prompt_expressiveness()\n(Reflective Translation)"]
    end
    
    Expressiveness --> SplitSub["_5_split_sub.py\n(Length Constraint Check)"]
    SplitSub --> Output["_4_2_translation.xlsx"]
```

Sources:
- [core/_4_2_translate.py:54-57]()
- [core/prompts.py:144-190]()

## Component Architecture

The Translation System consists of several interacting components that bridge natural language requirements with LLM execution:

```mermaid
graph TD
    subgraph "Prompt Engineering Space"
        P_FAITH["get_prompt_faithfulness()"]
        P_EXPR["get_prompt_expressiveness()"]
        P_SUM["get_summary_prompt()"]
        P_ALIGN["get_align_prompt()"]
    end
    
    subgraph "Code Execution Space"
        TRANS_L["translate_lines()"]
        ASK_GPT["ask_gpt()"]
        TRANS_A["translate_all()"]
        SUM_M["get_summary()"]
    end

    subgraph "Data Storage Space"
        LOGS["output/gpt_log/"]
        TERM["_4_1_TERMINOLOGY"]
        CUSTOM["custom_terms.xlsx"]
    end
    
    SUM_M -- "calls" --> P_SUM
    SUM_M -- "writes" --> TERM
    TRANS_A -- "calls" --> TRANS_L
    TRANS_L -- "uses" --> P_FAITH
    TRANS_L -- "uses" --> P_EXPR
    TRANS_L -- "calls" --> ASK_GPT
    ASK_GPT -- "caches to" --> LOGS
    CUSTOM -- "injected into" --> P_SUM
```

Sources:
- [core/prompts.py:53-124]()
- [core/utils/ask_gpt.py:44-87]()
- [core/_4_1_summarize.py:33-69]()
- [core/_4_2_translate.py:42-47]()

## Content Summarization and Terminology Extraction

Before beginning the actual translation process, VideoLingo analyzes the content to understand its context and identify key terminology. This is handled by `_4_1_summarize.py`.

### Summary Generation
The system generates a concise summary to provide context for the LLM. The `combine_chunks()` function merges segmented text up to the `summary_length` limit [core/_4_1_summarize.py:9-15](). This summary is then used in all subsequent translation prompts to maintain thematic consistency.

### Terminology Management
1. **Automatic Extraction**: `get_summary_prompt()` extracts up to 15 professional terms with target translations [core/prompts.py:65-85]().
2. **Custom Injection**: Users can provide specific translations in `custom_terms.xlsx`, which are prioritized and injected into the prompts via `search_things_to_note_in_prompt()` [core/_4_1_summarize.py:17-31]().

For details on the prompt structures, see [Prompt Engineering and Templates](#6.1).

## Two-Pass Translation Strategy

VideoLingo implements a "Translate-Reflect-Adapt" workflow, primarily orchestrated in `translate_lines.py`.

### Pass 1: Faithfulness
The first pass uses `get_prompt_faithfulness()` to focus on semantic accuracy and technical terminology [core/prompts.py:144-187](). It translates the source text line-by-line while adhering to the extracted context and summary.

### Pass 2: Expressiveness (Reflective Translation)
The second pass uses `get_prompt_expressiveness()`. It takes the output of the first pass and performs a "reflection" step, where the LLM evaluates the direct translation for fluency and cultural nuances before producing a final "free translation" [core/prompts.py:190-201]().

For more on the parallel execution of these tasks using `ThreadPoolExecutor`, see [LLM Integration and API Handling](#6.2).

## Subtitle Length Constraint and Alignment

After translation, the system must ensure the text fits within visual constraints (e.g., Netflix standards). This is handled by `_5_split_sub.py`.

1. **Length Calculation**: The `calc_len()` function uses weighted character counts (e.g., 1.75 for CJK, 1.5 for Korean, 1 for English) to estimate visual width [core/_5_split_sub.py:16-31]().
2. **Recursive Splitting**: If a translated line is too long, `split_for_sub_main()` initiates a multi-attempt splitting process [core/_5_split_sub.py:96-126](). It uses `split_align_subs()` to break the source and uses `align_subs()` with a specialized LLM prompt to distribute the translation across the new segments [core/_5_split_sub.py:33-59]().
3. **Natural Breaks**: The system uses the `[br]` tag in prompts (e.g., in `get_split_prompt()`) to instruct the LLM on where to split sentences naturally [core/prompts.py:6-44]().

## LLM Integration and API Handling

All LLM interactions are centralized in `ask_gpt.py`.

- **Caching**: Responses are stored in `output/gpt_log/` using a thread-safe `Lock()` [core/utils/ask_gpt.py:14-27]().
- **Robustness**: The system uses `json_repair` to handle malformed JSON and the `@except_handler` decorator for automatic retries (default 5 times) on API failure [core/utils/ask_gpt.py:43-44]().
- **Validation**: Each response is validated against a `valid_def` schema (e.g., `valid_summary` or `valid_align`) to ensure the LLM hasn't omitted data or changed the expected structure [core/utils/ask_gpt.py:79-84]().

For technical details on API configuration and thread management, see [LLM Integration and API Handling](#6.2).

## Configuration Options

The translation system behavior is controlled by several keys in `config.yaml`:

| Key | Description | File Reference |
| :--- | :--- | :--- |
| `target_language` | The language for final output. | [core/prompts.py:55]() |
| `api.model` | The LLM used (e.g., GPT-4o, Claude). | [core/utils/ask_gpt.py:53]() |
| `subtitle.max_length` | Max visual width before splitting. | [core/_5_split_sub.py:63]() |
| `max_workers` | Concurrency for translation chunks. | [core/_4_2_translate.py:64]() |
| `min_trim_duration` | Threshold to trigger `check_len_then_trim`. | [core/_4_2_translate.py:111]() |

Sources:
- [core/utils/ask_gpt.py:53-60]()
- [core/_4_2_translate.py:57-64]()
- [core/_5_split_sub.py:62-64]()
- [core/_4_2_translate.py:110-112]()

---

