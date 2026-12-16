<!-- source: DeepWiki mcp.deepwiki.com · repo FireRedTeam/FireRedTTS3 · page 5 Text Frontend Pipeline · fetched 2026-11-12 -->

# Text Frontend Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fireredtts3/utils/text_normalize.py
- fireredtts3/utils/text_tokenizer.py

</details>



The **Text Frontend Pipeline** is responsible for transforming raw, noisy user input into a standardized, segmented format suitable for the LLM-based speech synthesis backbone. It handles character-level sanitization, multi-lingual text normalization (TN), and intelligent paragraph segmentation to ensure the audio output is natural and consistent.

The entry point for this pipeline is typically the `_apply_frontend` method within the core API classes [fireredtts3/core.py:108-142]().

### Pipeline Overview

The pipeline consists of three primary stages that process text sequentially:

1.  **Basic Cleaning**: Removal of zero-width characters, Markdown artifacts, and emojis [fireredtts3/utils/text_normalize.py:153-176]().
2.  **Text Normalization (TN)**: Converting non-standard words (numbers, dates, abbreviations) into their spoken forms. This is handled by two distinct systems:
    *   **Rule-based (WeText)**: Used for Chinese and English [fireredtts3/utils/llm_tn/text_normalizer.py:270-281]().
    *   **LLM-based**: Used for 22 other languages or complex cases where rules fail [fireredtts3/utils/llm_tn/text_normalizer.py:284-307]().
3.  **Segmentation**: Breaking long paragraphs into manageable "utterances" based on punctuation and token length constraints to prevent LLM context overflow [fireredtts3/utils/text_normalize.py:193-255]().

### Data Flow and Entity Mapping

The following diagram illustrates how raw text moves through the system components, mapping logical stages to their implementing code entities.

**Text Processing Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw User Text"]
        Cleaned["Sanitized Text"]
        Normalized["Spoken-Form Text"]
        Segments["Utterance List"]
    end

    subgraph "Code Entity Space (fireredtts3/utils/)"
        TN_PY["text_normalize.py"]
        LLM_TN["llm_tn/text_normalizer.py"]
        TOKENIZER["text_tokenizer.py"]
    end

    Input -->|"preprocess_text()"| TN_PY
    TN_PY -->|"clean_markdown()"| TN_PY
    TN_PY -->|"TextNormalizer.normalize()"| LLM_TN
    LLM_TN -->|"build_wetext_normalizer()"| LLM_TN
    LLM_TN -->|"clean_tn_spaces()"| TN_PY
    TN_PY -->|"split_paragraph()"| TN_PY
    Segments -->|"load_text_tokenizer()"| TOKENIZER

    TN_PY -.-> Cleaned
    LLM_TN -.-> Normalized
    TN_PY -.-> Segments
```
**Sources:** [fireredtts3/utils/text_normalize.py:21-44](), [fireredtts3/utils/text_normalize.py:153-176](), [fireredtts3/utils/llm_tn/text_normalizer.py:161-226]().

### Component Breakdown

#### 1. Text Cleaning and Segmentation
This stage focuses on structural sanitization. It removes non-printable characters and Markdown syntax that would otherwise result in "hallucinated" speech or silence from the LLM. It also implements a sophisticated splitting algorithm that protects decimal points (e.g., "1.2") while breaking text at appropriate semantic boundaries.

For details, see [Text Cleaning and Segmentation](#5.1).

**Sources:** [fireredtts3/utils/text_normalize.py:50-73](), [fireredtts3/utils/text_normalize.py:182-190]().

#### 2. LLM-Based Text Normalization
For languages beyond Chinese and English, FireRedTTS3 utilizes a tiered normalization strategy. It first attempts to detect the locale using script statistics and FastText, then applies an LLM-based normalization process using few-shot templates. This ensures that symbols like "€100" are correctly expanded to "one hundred euros" or "一百欧元" depending on the context.

For details, see [LLM-Based Text Normalization](#5.2).

**Sources:** [fireredtts3/utils/llm_tn/text_normalizer.py:75-127](), [fireredtts3/utils/llm_tn/text_normalizer.py:228-267]().

#### 3. LLM TN Language Templates
The LLM-based normalizer relies on a library of per-locale JSON templates. These templates provide the system prompts and few-shot examples (Input/Output pairs) that guide the LLM in converting text to its phonetic representation without introducing Chain-of-Thought (CoT) noise.

For details, see [LLM TN Language Templates](#5.3).

**Sources:** [fireredtts3/utils/llm_tn/text_normalizer.py:46-73]().

#### 4. Rule-Based Normalizer and Tokenizer
For high-resource languages (ZH, EN), the system uses the `wetext` library for efficient, deterministic normalization. Finally, the text is converted into model-specific tokens using a specialized tokenizer that includes language tags (e.g., `<|Chinese|>`), dialect tags, and control tokens for multimodal interleaving.

For details, see [WeText Rule-Based Normalizer and Tokenizer](#5.4).

**Sources:** [fireredtts3/utils/text_tokenizer.py:5-24](), [fireredtts3/utils/text_tokenizer.py:27-48]().

### Frontend Execution Logic

The interaction between the `TextNormalizer` and the cleaning utilities is orchestrated to ensure that the LLM receives the cleanest possible input for inference.

**Normalizer Selection Logic**
```mermaid
graph TD
    Start["Input Text"] --> Check["needs_normalization()"]
    Check -- "False" --> Raw["Return Cleaned Raw Text"]
    Check -- "True" --> Detect["Locale Detection"]
    
    Detect --> Lang{Language?}
    Lang -- "zh / en" --> WeText["Rule-based: wetext"]
    Lang -- "Other (22 Locales)" --> LLM["LLM-based: few-shot JSON"]
    
    WeText --> Post["clean_tn_spaces()"]
    LLM --> Post
    Post --> End["Final Normalized String"]
```
**Sources:** [fireredtts3/utils/llm_tn/text_normalizer.py:161-226](), [fireredtts3/utils/text_normalize.py:91-103]().

---

