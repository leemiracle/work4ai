<!-- source: DeepWiki mcp.deepwiki.com · repo google/langextract · page 8 Benchmarking · fetched 2026-11-19 -->

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [benchmarks/benchmark.py](benchmarks/benchmark.py)
- [benchmarks/config.py](benchmarks/config.py)
- [benchmarks/plotting.py](benchmarks/plotting.py)
- [benchmarks/utils.py](benchmarks/utils.py)
- [docs/examples/japanese_extraction.md](docs/examples/japanese_extraction.md)

</details>



The LangExtract benchmarking system provides performance and quality validation for tokenization and extraction across multiple languages, text types, and LLM providers. It measures tokenization throughput, extraction quality via grounding success rates, and provides specialized benchmarking for fuzzy alignment algorithms.

## Purpose and Scope

The benchmark suite serves four primary purposes:

1.  **Tokenization Performance**: Measures throughput (tokens/second) at various text sizes to detect performance regressions in `RegexTokenizer` and `UnicodeTokenizer` [benchmarks/benchmark.py:94-138]().
2.  **Extraction Quality**: Tests entity extraction grounding across diverse text types (English, Japanese, French, Spanish) using Project Gutenberg texts [benchmarks/benchmark.py:140-153]().
3.  **Fuzzy Alignment Benchmarking**: Measures wall-time and correctness of the `WordAligner`'s fuzzy matching logic across realistic and stress-test input sizes [benchmarks/fuzzy_benchmark.py:16-27]().
4.  **Result Visualization**: Generates comparative plots and HTML reports to track performance trends and extraction grounding success [benchmarks/plotting.py:36-81]().

Sources: [benchmarks/benchmark.py:16-37](), [benchmarks/fuzzy_benchmark.py:16-27](), [benchmarks/utils.py:77-93]()

## System Architecture

The following diagram bridges the high-level benchmarking requirements to the specific code entities responsible for execution and analysis.

### Benchmarking Orchestration and Data Flow

```mermaid
graph TB
    subgraph "Benchmark Orchestration"
        BR["BenchmarkRunner (benchmarks/benchmark.py)"]
        FB["Fuzzy Benchmark (benchmarks/fuzzy_benchmark.py)"]
    end
    
    subgraph "Text Retrieval & Processing"
        GTFG["get_text_from_gutenberg() (benchmarks/utils.py)"]
        DLT["download_text()"]
        ETC["extract_text_content()"]
        GOTS["get_optimal_text_size()"]
    end
    
    subgraph "Core Components Under Test"
        TOK["Tokenizer (langextract.core.tokenizer)"]
        EXT["lx.extract() (langextract)"]
        WA["WordAligner (langextract.resolver)"]
    end
    
    subgraph "Analysis & Visualization"
        AT["analyze_tokenization() (benchmarks/utils.py)"]
        CDP["create_diverse_plots() (benchmarks/plotting.py)"]
        LXV["lx.visualize() (langextract.visualize)"]
    end
    
    BR --> GTFG
    GTFG --> DLT
    GTFG --> ETC
    BR --> GOTS
    BR --> TOK
    BR --> EXT
    
    FB --> WA
    FB --> TOK
    
    BR --> AT
    BR --> CDP
    BR --> LXV
    
    subgraph "Output Artifacts"
        JSON["benchmark_*.json"]
        PNG["benchmark_*.png"]
        HTML["*.html (Grounding Visualization)"]
    end
    
    CDP --> PNG
    LXV --> HTML
    BR --> JSON
```

Sources: [benchmarks/benchmark.py:66-74](), [benchmarks/utils.py:15-24](), [benchmarks/plotting.py:15-34]()

## Tokenization Benchmarking

The `BenchmarkRunner` measures tokenization throughput by generating synthetic text and averaging multiple timed runs [benchmarks/benchmark.py:94-138]().

### Performance Metrics
The system tracks the following metrics for both `RegexTokenizer` and `UnicodeTokenizer`:
*   **Throughput**: Tokens per second [benchmarks/benchmark.py:120-120]().
*   **Latency**: Average milliseconds per request [benchmarks/benchmark.py:118-118]().
*   **Density**: Tokens per character for different languages [benchmarks/plotting.py:125-168]().

### Tokenizer Comparison
| Tokenizer | Command Flag | Characteristics |
| :--- | :--- | :--- |
| `RegexTokenizer` | `--tokenizer regex` | Fast, space-based splitting [benchmarks/benchmark.py:81-82](). |
| `UnicodeTokenizer` | `--tokenizer unicode` | Grapheme-aware, required for Japanese [benchmarks/benchmark.py:77-78](). |

Sources: [benchmarks/benchmark.py:75-83](), [benchmarks/benchmark.py:94-138](), [benchmarks/utils.py:167-191]()

## Fuzzy Alignment Benchmarking

A specialized tool, `benchmarks/fuzzy_benchmark.py`, focuses on the performance and correctness of the alignment logic in `resolver.py`.

### Alignment Logic and Testing

```mermaid
graph LR
    subgraph "Test Case Generation"
        BC["_build_cases() (benchmarks/fuzzy_benchmark.py)"]
        PC["planted_contiguous"]
        PF["planted_fuzzy"]
        PG["planted_gapped"]
        PS["perf_1k / stress"]
    end

    subgraph "Algorithm Execution"
        LCS["_lcs_fuzzy_align_extraction() (langextract.resolver)"]
        LEG["_fuzzy_align_extraction() (Legacy)"]
    end

    subgraph "Validation Oracles"
        CT["Correctness: expect_token_interval"]
        CC["Correctness: expect_char_interval"]
        WT["Performance: Wall-time"]
    end

    BC --> PC & PF & PG & PS
    PC & PF & PG & PS --> LCS & LEG
    LCS & LEG --> CT & CC & WT
```

### Benchmark Cases
The system uses "planted spans" where target text is inserted into a random word pool at known positions to verify the aligner's accuracy [benchmarks/fuzzy_benchmark.py:143-227]().
*   **Contiguous**: Exact match [benchmarks/fuzzy_benchmark.py:152-161]().
*   **Fuzzy**: Stemming variations (e.g., "metformin" vs "metformins") [benchmarks/fuzzy_benchmark.py:164-172]().
*   **Gapped**: Target tokens separated by noise [benchmarks/fuzzy_benchmark.py:175-192]().

Sources: [benchmarks/fuzzy_benchmark.py:16-27](), [benchmarks/fuzzy_benchmark.py:143-227](), [tests/fuzzy_alignment_cases_test.py:15-20]()

## Extraction Quality and Grounding

Extraction quality is measured by running `lx.extract()` against real-world texts from Project Gutenberg [benchmarks/benchmark.py:158-164]().

### Text Sources
| Language | Source Text | URL |
| :--- | :--- | :--- |
| English | Alice's Adventures in Wonderland | [benchmarks/config.py:63-65]() |
| Japanese | Rashomon | [benchmarks/config.py:66-68]() |
| French | Alice (French translation) | [benchmarks/config.py:69-71]() |
| Spanish | El clavo | [benchmarks/config.py:72-74]() |

### Grounding Metrics
The benchmark analyzes the `AnnotatedDocument` returned by `lx.extract()` to determine:
*   **Grounded Entities**: Extractions successfully mapped to a `CharInterval` [benchmarks/benchmark.py:240-250]().
*   **Ungrounded Entities**: Extractions where alignment failed [benchmarks/benchmark.py:246-247]().
*   **Processing Speed**: Normalized by character count [benchmarks/plotting.py:220-227]().

Sources: [benchmarks/benchmark.py:140-274](), [benchmarks/config.py:52-75](), [benchmarks/utils.py:77-93]()

## Prompt Validation Benchmarking

The `prompt_validation` module ensures that few-shot examples provided in prompts are themselves correctly alignable.

### Validation Workflow
1.  **Alignment Check**: Every example in `data.ExampleData` is passed to `validate_prompt_alignment()` [langextract/prompt_validation.py:130-147]().
2.  **Issue Categorization**: Issues are flagged as `FAILED` (no match) or `NON_EXACT` (fuzzy/lesser match) [langextract/prompt_validation.py:56-62]().
3.  **Policy Enforcement**: The `AlignmentPolicy` determines if fuzzy matches are acceptable for prompt examples [langextract/prompt_validation.py:111-122]().

Sources: [langextract/prompt_validation.py:48-106](), [langextract/prompt_validation.py:130-205](), [tests/prompt_validation_test.py:27-60]()

## Result Visualization

The system generates a multi-panel PNG dashboard for every run using `benchmarks/plotting.py` [benchmarks/plotting.py:36-81]().

### Dashboard Components
*   **Tokenization Throughput**: Log-scale plot of tokens/sec vs text size [benchmarks/plotting.py:84-123]().
*   **Tokenization Rate**: Bar chart of tokens per character by language [benchmarks/plotting.py:125-168]().
*   **Extraction Density**: Entities found per 1,000 characters [benchmarks/plotting.py:170-218]().
*   **Summary Table**: Tabular view of git metadata and aggregate stats [benchmarks/plotting.py:255-300]().

Sources: [benchmarks/plotting.py:36-81](), [benchmarks/plotting.py:84-123](), [benchmarks/plotting.py:170-218]()

---

