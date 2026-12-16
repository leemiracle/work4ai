<!-- source: DeepWiki mcp.deepwiki.com · repo google/langextract · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/batch_api_example.md](docs/examples/batch_api_example.md)
- [langextract/core/data.py](langextract/core/data.py)
- [langextract/extraction.py](langextract/extraction.py)
- [langextract/factory.py](langextract/factory.py)
- [langextract/progress.py](langextract/progress.py)
- [langextract/providers/gemini_batch.py](langextract/providers/gemini_batch.py)
- [langextract/providers/patterns.py](langextract/providers/patterns.py)
- [langextract/resolver.py](langextract/resolver.py)
- [skills/langextract-usage/references/providers.md](skills/langextract-usage/references/providers.md)
- [tests/data_lib_test.py](tests/data_lib_test.py)
- [tests/extract_precedence_test.py](tests/extract_precedence_test.py)
- [tests/factory_test.py](tests/factory_test.py)
- [tests/registry_test.py](tests/registry_test.py)
- [tests/test_gemini_batch_api.py](tests/test_gemini_batch_api.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout LangExtract. It is intended to help onboarding engineers navigate the extraction pipeline, provider system, and data structures.

## Core Extraction Terminology

Terms related to the primary function of the library: extracting structured data from unstructured text.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AnnotatedDocument** | The final output container of an extraction task, containing the original text and a list of `Extraction` objects. | [langextract/core/data.py:206-211]() |
| **Extraction** | A single unit of information (e.g., a "medication" or "date") identified in the source text, including its class, text, and attributes. | [langextract/core/data.py:64-96]() |
| **Extraction Pass** | A sequential iteration over the text. Multiple passes can improve recall by asking the LLM to find entities missed in previous passes. | [langextract/extraction.py:64-64]() |
| **Source Grounding** | The process of mapping an LLM's text output back to specific character offsets in the original input document. | [README.md:39-39]() |
| **ExampleData** | Few-shot examples provided in the prompt to guide the LLM's extraction behavior and schema adherence. | [langextract/core/data.py:236-244]() |
| **TextChunk** | A segment of a document, typically split by sentences, used to fit within LLM context windows. | [langextract/chunking.py:40-49]() |

**Sources:** [langextract/core/data.py:64-244](), [langextract/extraction.py:45-75](), [README.md:33-47](), [langextract/chunking.py:40-49]()

---

## Provider System Concepts

LangExtract uses a plugin-based architecture to support multiple LLM backends (Gemini, OpenAI, Ollama).

### Provider Discovery and Routing
The system uses a "lazy" registration pattern where providers are only loaded when a matching `model_id` is requested.

*   **Registry**: A runtime mapping of model ID regex patterns to provider classes. [langextract/providers/router.py:15-19]()
*   **Entry Points**: A Python mechanism used to discover third-party provider plugins installed as separate packages under the `langextract.providers` group. [tests/provider_plugin_test.py:53-55]()
*   **Priority**: A numeric value used to resolve conflicts when multiple providers match the same `model_id` pattern. [langextract/providers/router.py:46-46]()

### Provider Data Flow
The following diagram bridges the **Natural Language Space** (Model IDs and Patterns) to the **Code Entity Space** (Classes and Methods).

**Diagram: Provider Resolution and Inference**
```mermaid
graph TD
    subgraph "Natural Language Space"
        ID["model_id (e.g. 'gemini-3.5-flash')"]
        PAT["Regex Pattern (e.g. '^gemini-.*')"]
    end

    subgraph "Code Entity Space"
        Router["router.resolve(model_id)"]
        Factory["factory.create_model()"]
        Base["BaseLanguageModel (Interface)"]
        Impl["GeminiLanguageModel (Implementation)"]
        
        Router -- "matches" --> PAT
        Factory -- "calls" --> Router
        Router -- "returns" --> Impl
        Impl -- "implements" --> Base
        Impl -- "executes" --> Infer["infer(batch_prompts)"]
    end

    ID --> Router
```

**Sources:** [langextract/providers/router.py:139-166](), [langextract/core/base_model.py:32-51](), [tests/provider_plugin_test.py:73-110]()

---

## Alignment and Tokenization

Alignment ensures that every extraction is linked to its exact location in the source text.

*   **CharInterval**: A data structure representing the `start_pos` (inclusive) and `end_pos` (exclusive) of a string in the source text. [langextract/core/data.py:51-60]()
*   **TokenInterval**: Represents an interval over tokens (start/end indices) in tokenized text. [langextract/core/tokenizer.py:79-88]()
*   **AlignmentStatus**: An enum describing the quality of the match between the LLM output and source text (e.g., `MATCH_EXACT`, `MATCH_FUZZY`, `MATCH_LESSER`). [langextract/core/data.py:43-47]()
*   **Fuzzy Alignment**: A fallback mechanism using algorithms like Longest Common Subsequence (LCS) to find matches when the LLM slightly paraphrases the source text. [langextract/resolver.py:158-171]()

**Sources:** [langextract/core/data.py:43-126](), [langextract/core/tokenizer.py:79-131](), [langextract/resolver.py:158-205]()

---

## CI/CD and Configuration Terms

*   **Resolver Params**: A dictionary passed to `lx.extract()` to tune alignment behavior, such as `enable_fuzzy_alignment` or `fuzzy_alignment_threshold`. [langextract/extraction.py:130-146]()
*   **Fenced Output**: LLM output wrapped in Markdown code blocks (e.g., ` ```json `). The `AbstractResolver` can be configured to expect or strip these via `fence_output`. [langextract/resolver.py:94-115]()
*   **Schema Constraints**: Forcing the LLM to output valid JSON/YAML that follows a specific structure, often implemented via `BaseLanguageModel.apply_output_schema`. [langextract/core/base_model.py:68-77]()
*   **Output Schema**: A `JsonSchema` defining the raw output envelope, enabling structured output modes in supported models. [langextract/extraction.py:69-69]()

**Diagram: Configuration to Execution**
```mermaid
graph LR
    subgraph "Configuration Objects"
        RC["resolver_params (dict)"]
        MC["ModelConfig (class)"]
        AS["AlignmentStatus (enum)"]
    end

    subgraph "Execution Logic"
        Ext["lx.extract()"]
        Res["Resolver.align()"]
        Tok["RegexTokenizer.tokenize()"]
    end

    RC --> Res
    MC --> Ext
    AS --> Res
    Ext -- "uses" --> Tok
    Ext -- "delegates to" --> Res
```

**Sources:** [langextract/extraction.py:45-75](), [langextract/resolver.py:77-85](), [langextract/core/base_model.py:116-152]()

---

## Batch Processing

Terms related to processing multiple prompts or documents in a single, often asynchronous, operation.

*   **BatchConfig**: A dataclass defining parameters for batch inference, such as `enabled`, `threshold`, `poll_interval`, and `enable_caching`. [langextract/providers/gemini_batch.py:79-103]()
*   **Batch Job**: An asynchronous task submitted to a language model provider (e.g., Vertex AI Batch Prediction) to process a large number of prompts. [tests/test_gemini_batch_api.py:37-46]()
*   **Threshold**: The minimum number of prompts required to trigger batch processing instead of real-time inference. [langextract/providers/gemini_batch.py:108-109]()
*   **Caching**: Storing batch inference results in a persistent storage (like GCS) to avoid re-processing identical prompts, controlled by `enable_caching` and `retention_days`. [langextract/providers/gemini_batch.py:90-92]()

**Diagram: Batch Processing Workflow**
```mermaid
graph TD
    subgraph "User Interaction"
        A[("lx.extract() call")]
    end

    subgraph "LangExtract Internal Logic"
        B{{"Check BatchConfig.enabled"}}
        C{{"Check prompt count >= BatchConfig.threshold"}}
        D["factory.create_model()"]
        E["GeminiLanguageModel.infer()"]
        F["_submit_batch_job()"]
        G["_poll_batch_job()"]
        H["_download_and_parse_results()"]
        I["AnnotatedDocument output"]
    end

    A --> B
    B -- "True" --> C
    C -- "True" --> D
    D --> E
    E -- "Batch Mode" --> F
    F --> G
    G -- "Job Succeeded" --> H
    H --> I
    C -- "False" --> E
    E -- "Real-time Mode" --> I

    subgraph "External Services"
        J["GCS Bucket (Input/Output/Cache)"]
        K["Vertex AI Batch Prediction API"]
    end

    F --> K
    G --> K
    H --> J
```

**Sources:** [langextract/providers/gemini_batch.py:79-103](), [langextract/providers/gemini_batch.py:108-109](), [langextract/providers/gemini_batch.py:90-92](), [tests/test_gemini_batch_api.py:37-46](), [docs/examples/batch_api_example.md:52-62]()

---

## Technical Jargon Summary Table

| Abbreviation / Term | Full Name | Context |
| :--- | :--- | :--- |
| **LCS** | Longest Common Subsequence | Default algorithm for fuzzy alignment. [langextract/resolver.py:59-61]() |
| **DP** | Dynamic Programming | Default algorithm for exact alignment. [langextract/resolver.py:66-68]() |
| **JSONL** | JSON Lines | The standard format for saving multiple annotated documents. [README.md:123-125]() |
| **Prompt Alignment** | N/A | A state where few-shot examples match their provided source text verbatim. [README.md:92-92]() |
| **NFC** | Normalization Form C | Unicode normalization; `UnicodeTokenizer` avoids this to preserve indices. [langextract/core/tokenizer.py:139-140]() |

**Sources:** [langextract/resolver.py:59-72](), [langextract/core/tokenizer.py:139-145](), [README.md:92-125]()