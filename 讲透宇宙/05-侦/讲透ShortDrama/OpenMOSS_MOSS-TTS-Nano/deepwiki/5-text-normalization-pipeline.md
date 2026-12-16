<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS-Nano · page 5 Text Normalization Pipeline · fetched 2026-11-12 -->

# Text Normalization Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- text_normalization_pipeline.py
- tts_robust_normalizer_single_script.py

</details>



The **Text Normalization (TN)** pipeline in MOSS-TTS-Nano is a multi-stage system designed to transform raw, potentially "noisy" input text into a clean, phonetically predictable format suitable for the TTS model. It combines a custom **Robust Normalizer** for non-semantic cleaning with the **WeTextProcessing** library for semantic expansions (e.g., converting "100$" to "one hundred dollars").

## Pipeline Overview

The normalization process follows a "sandwich" architecture where the robust cleaning layer wraps around the semantic processing layer. This ensures that technical tokens (like URLs or file paths) are protected before semantic expansion and that the final output adheres to strict punctuation and spacing rules.

### The Three-Stage Workflow

1.  **Robust Pre-processing (`robust_pre`)**: Initial cleaning, Markdown removal, and protection of technical tokens (URLs, emails, etc.) using `normalize_tts_text` [text_normalization_pipeline.py:214-222]().
2.  **Semantic Normalization (`wetext`)**: Language-specific expansion of numbers, dates, and units using `WeTextProcessingManager.normalize()`. This stage also includes specialized hyphen handling for Chinese to prevent misreading "-" as "minus" (`减`) [text_normalization_pipeline.py:141-190, 233-248]().
3.  **Robust Post-processing (`robust_post`)**: Final punctuation enforcement and whitespace refinement via a second pass of `normalize_tts_text` [text_normalization_pipeline.py:250-261]().

### Data Flow and Code Entity Mapping

The following diagram illustrates how raw text transitions through the pipeline stages and which code entities manage each transition.

**Diagram: Text Normalization Logic Flow**
```mermaid
graph TD
    Input["Raw Input Text"] --> Pre["robust_pre Stage"]
    
    subgraph "Stage 1: Robust Pre-processing"
        Pre --> RN1["normalize_tts_text()"]
        RN1 --> Prot["_protect_spans()"]
    end

    Prot --> LangDet["resolve_text_normalization_language()"]
    
    subgraph "Stage 2: Semantic Expansion"
        LangDet --> WTM["WeTextProcessingManager.normalize()"]
        WTM --> Hyphen["_rewrite_hyphens_before_zh_wetext()"]
        Hyphen --> ZH["tn.chinese.normalizer.Normalizer"]
        WTM --> EN["tn.english.normalizer.Normalizer"]
    end

    ZH --> Post["robust_post Stage"]
    EN --> Post["robust_post Stage"]

    subgraph "Stage 3: Final Refinement"
        Post --> RN2["normalize_tts_text()"]
        RN2 --> Punct["_ensure_terminal_punctuation_by_line()"]
    end

    Punct --> Output["Final TTS-Ready Text"]
```
**Sources:** [text_normalization_pipeline.py:193-261](), [tts_robust_normalizer_single_script.py:98-113]()

---

## Pipeline Orchestration

The orchestration is handled by `prepare_tts_request_texts()`, which coordinates the interaction between the static robust normalizer and the stateful `WeTextProcessingManager`.

### Key Components

*   **`prepare_tts_request_texts()`**: The main entry point that executes the three-stage pipeline and returns a dictionary containing normalized text and metadata [text_normalization_pipeline.py:193-201]().
*   **`resolve_text_normalization_language()`**: Detects whether to use Chinese (`zh`) or English (`en`) normalization based on CJK character presence, Latin alphabet presence, or a set of known `ENGLISH_VOICES` [text_normalization_pipeline.py:11, 131-138]().
*   **`WeTextProcessingManager`**: Manages the lifecycle of heavy `WeTextProcessing` resource loading. It uses a state machine (`pending` -> `running` -> `ready` / `failed`) to handle asynchronous initialization [text_normalization_pipeline.py:29-55]().

For implementation details on the state machine and language detection, see **[Pipeline Orchestration (text_normalization_pipeline.py)](#5.1)**.

**Sources:** [text_normalization_pipeline.py:29-138, 193-261]()

---

## Robust Normalizer

The `tts_robust_normalizer_single_script.py` module provides a non-semantic cleaning layer. Its primary goal is "Robustness Cleaning" rather than deciding how a word should be read.

### Primary Functions

*   **Token Protection**: Uses regex to identify and shield high-risk tokens like `_URL_RE`, `_FILELIKE_RE`, or `_DOT_TOKEN_RE` from being mangled by subsequent processing [tts_robust_normalizer_single_script.py:65-84, 159-178]().
*   **Structural Conversion**: Converts brackets (e.g., `【】`, `[]`, `{}`) into quotes via `_normalize_structural_punctuation` and collapses repeated punctuation (e.g., `......` becomes `。`) [tts_robust_normalizer_single_script.py:107-108, 232-236]().
*   **Script-Aware Spacing**: Implements rules for CJK/Latin boundaries in `_normalize_spaces`, ensuring appropriate spacing for mixed-language synthesis [tts_robust_normalizer_single_script.py:203-229]().

For details on specific regex patterns and cleaning rules, see **[Robust Normalizer (tts_robust_normalizer_single_script.py)](#5.2)**.

**Sources:** [tts_robust_normalizer_single_script.py:5-46, 98-113, 159-178, 203-236]()

---

## Resource Management

Because `WeTextProcessing` involves loading large finite-state transducer (FST) graphs, the system manages these resources lazily and thread-safely.

**Diagram: WeTextProcessing Resource Lifecycle**
```mermaid
sequenceDiagram
    participant App as "app.py / cli.py"
    participant WTM as "WeTextProcessingManager"
    participant TN as "WeTextProcessing Library"

    App->>WTM: "start()"
    Note over WTM: "Spawns 'wetext-preload' thread"
    WTM->>TN: "_ensure_normalizers_loaded()"
    Note right of TN: "Loads 'zh' and 'en' FST graphs"
    TN-->>WTM: "ZhNormalizer / EnNormalizer"
    WTM-->>App: "state = 'ready'"
    
    rect rgb(240, 240, 240)
    Note over App, TN: "During Inference"
    App->>WTM: "normalize(text, language)"
    WTM->>TN: "normalizer.normalize(text)"
    TN-->>WTM: "expanded_text"
    WTM-->>App: "normalized_text"
    end
```
**Sources:** [text_normalization_pipeline.py:57-74, 95-128]()

### Configuration Summary

| Feature | Component | Purpose |
| :--- | :--- | :--- |
| **Markdown Cleaning** | `_normalize_markdown_and_lines` | Removes `#`, `>`, and converts `text` to `text url` [tts_robust_normalizer_single_script.py:132-156](). |
| **Number Expansion** | `WeTextProcessing` | Converts `123` to `one hundred and twenty three` [text_normalization_pipeline.py:100-113](). |
| **CJK/Latin Spacing** | `_normalize_spaces` | Adds spaces between Chinese and English characters for clarity [tts_robust_normalizer_single_script.py:214-216](). |
| **Terminal Punctuation** | `_ensure_terminal_punctuation_by_line` | Ensures every line ends with a valid stop (e.g., `.`, `!`, `?`, `。`) [tts_robust_normalizer_single_script.py:113](). |

**Sources:** [tts_robust_normalizer_single_script.py:113, 132-156, 214-216](), [text_normalization_pipeline.py:100-113]()

---

