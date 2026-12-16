<!-- source: DeepWiki mcp.deepwiki.com · repo adbar/trafilatura · page 7 Advanced Features · fetched 2026-11-17 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/resources/newsettings.cfg](tests/resources/newsettings.cfg)
- [tests/resources/zerolength.cfg](tests/resources/zerolength.cfg)
- [trafilatura/deduplication.py](trafilatura/deduplication.py)
- [trafilatura/settings.cfg](trafilatura/settings.cfg)

</details>



## Overview and Purpose

This page presents an overview of Trafilatura’s advanced features that extend beyond the core extraction pipeline. These include content deduplication to avoid repeated extraction of the same or very similar text, language detection and filtering capabilities to focus on chosen languages, and a comprehensive configuration system to fine-tune extraction and crawling behavior. The advanced features empower users to build customized and efficient extraction workflows suited for large-scale or language-specific web data collection.

For detailed technical explanations and usage instructions, the advanced features are split into three child pages:
- [Deduplication System](#7.1)
- [Language Detection and Filtering](#7.2)
- [Configuration Options](#7.3)

Sources: [trafilatura/settings.cfg:1-51](), [trafilatura/deduplication.py:1-278]()

---

## Configuration System

Trafilatura supports a flexible and extensible configuration system based on an INI-style settings file. These settings control various aspects of the library’s runtime behavior, such as download parameters, extraction thresholds, deduplication controls, and crawling policies.

### Configuration Overview

The configuration file typically contains a `[DEFAULT]` section with key-value pairs specifying parameters. Examples of configurable areas include:

- **Download settings:** timeouts, user agents, cookies, redirect limits
- **Extraction settings:** minimum text sizes, extraction timeouts, maximum tree sizes
- **Deduplication settings:** minimum text length for duplicate checks, maximum repetitions allowed
- **Crawling options:** inclusion of external URLs, politeness delays, etc.

Configuration adjustments can be made either by editing the default settings file or by providing a custom file loaded at runtime. Additionally, many parameters can be overridden programmatically via API arguments or CLI flags.

```mermaid
flowchart TD
    ConfigFile["Configuration File (INI)"] --> Parser["Settings Parser (ConfigParser)"]
    Parser --> ExtractorOpts["Extractor Class Options"]
    ExtractorOpts --> DownloadSettings["Download Parameters"]
    ExtractorOpts --> ExtractionSettings["Extraction Parameters"]
    ExtractorOpts --> DeduplicationSettings["Deduplication Parameters"]
    ExtractorOpts --> CrawlingSettings["Crawling Parameters"]
    CLIArgs["Command Line Arguments"] --> ExtractorOpts
    APIParams["API Parameters"] --> ExtractorOpts
```

### Key Configuration Parameters at a Glance

| Category        | Key Parameters                 | Role                                     |
|-----------------|-------------------------------|------------------------------------------|
| Download        | `DOWNLOAD_TIMEOUT`, `MAX_FILE_SIZE`, `SLEEP_TIME`, `USER_AGENTS`, `COOKIE`, `MAX_REDIRECTS` | Control web download behavior and politeness |
| Extraction      | `MIN_EXTRACTED_SIZE`, `MIN_OUTPUT_SIZE`, `MIN_EXTRACTED_COMM_SIZE`, `MAX_TREE_SIZE`, `EXTRACTION_TIMEOUT`, `EXTENSIVE_DATE_SEARCH` | Filter extraction results and set timeouts |
| Deduplication   | `MIN_DUPLCHECK_SIZE`, `MAX_REPETITIONS`    | Manage when and how duplicate content is identified |
| URLs and Crawling| `EXTERNAL_URLS`                | Control whether to include external URLs in feeds/sitemaps |

For example, the `MAX_TREE_SIZE` parameter restricts the maximum number of HTML elements processed to avoid excessive memory use on huge pages.

Sources: [trafilatura/settings.cfg:1-51](), [tests/resources/zerolength.cfg:33-34]()

---

## Deduplication System

The deduplication subsystem helps prevent the processing and extraction of duplicate or near-duplicate content, which is critical in large-scale crawling scenarios to avoid redundant data.

### Deduplication Workflow Overview

```mermaid
flowchart TD
    HTMLSegment["HTML Segment Text"] --> DuplicateTest["duplicate_test(text)"]
    DuplicateTest --> SizeCheck{"Length > MIN_DUPLCHECK_SIZE?"}
    SizeCheck --> |No| Unique["Not Duplicate"]
    SizeCheck --> |Yes| CacheCheck{"Is in LRU Cache?"}
    CacheCheck --> |No| CacheAdd["Add to LRU Cache with count=1"]
    CacheCheck --> |Yes| CountCheck{"Count > MAX_REPETITIONS?"}
    CountCheck --> |No| IncrementCount["Increment count in cache"]
    CountCheck --> |Yes| Duplicate["Mark as Duplicate"]
    CacheAdd --> Unique
    IncrementCount --> Unique
```

The `duplicate_test` function leverages an LRU cache to record recent content hashes and counts how many times similar content has appeared. When a segment or document is repeated more than the configured `MAX_REPETITIONS`, it is considered duplicate and discarded.

### Content Fingerprinting using Simhash

Similarity between texts is computed using the Simhash algorithm which produces small fingerprints that preserve similarity:

```mermaid
flowchart LR
    InputTextA["Input Text"] --> TokenizerA["sample_tokens()"]
    TokenizerA --> SimhashA["Simhash.create_hash()"]
    SimhashA --> HexA["Hex Hash"]

    InputTextB["Compared Text"] --> TokenizerB["sample_tokens()"]
    TokenizerB --> SimhashB["Simhash.create_hash()"]
    SimhashB --> HexB["Hex Hash"]

    HexA --> Compare["Simhash.similarity()"]
    HexB --> Compare
    Compare --> SimilarityScore["Similarity Score (0.0 - 1.0)"]
```

The tokenization functions tokenize and sample bi-grams from text, including a fallback for languages with non-Latin punctuation (e.g. Mandarin). The Simhash class implements a Charikar hashing approach using hashed token vectors.

### LRU Cache for Duplicate Tracking

Trafilatura maintains a lightweight pure-python LRU cache to track recurring content counts efficiently:

```mermaid
flowchart TD
    NewContentText["New Text Segment"] --> CacheGet["LRU_TEST.get(text)"]
    CacheGet --> CacheHit{"Found?"}
    CacheHit --> |No| CachePutNew["LRU_TEST.put(text, 1)"]
    CacheHit --> |Yes| CountCheck2{"Count > MAX_REPETITIONS?"}
    CountCheck2 --> |No| CacheIncrement["Update count with +1"]
    CountCheck2 --> |Yes| DuplicateFlag["Return True (duplicate)"]
    CachePutNew --> NotDuplicateFlag["Return False (not duplicate)"]
    CacheIncrement --> NotDuplicateFlag
```

The cache is implemented via a circular doubly-linked list for fast updates and automatic removal of least-recently-used entries when reaching maximum size.

### Memory Management

The function `reset_caches()` in `meta.py` exists to clear cached data structures if needed to control memory footprints during long runs.

Sources: [trafilatura/deduplication.py:25-152,155-278]()

---

## Language Detection and Filtering

Trafilatura integrates language detection pipelines to facilitate extraction in specified language(s).

### Language Detection Flow

```mermaid
flowchart TD
    HTMLDoc["HTML Document"] --> CheckLangAttr["Check <html lang> attribute"]
    CheckLangAttr --> MatchLang{"Matches target_language?"}
    MatchLang --> |No| Reject["Reject Document"]
    MatchLang --> |Yes| MainExtract["Perform Text Extraction"]
    MainExtract --> PostDetect["Detect language of extracted text"]
    PostDetect --> MatchDetectedLang{"Is target_language?"}
    MatchDetectedLang --> |No| Reject
    MatchDetectedLang --> |Yes| Accept["Accept Document"]
```

Language detection primarily uses the `py3langid` package if available, or falls back to HTML `lang` attributes and metadata where possible. The filtering can be applied both at the HTML document level and on the extracted text content.

### Language Filtering Usage

- The `target_lang` parameter is propagated through core APIs such as `extract()`, `sitemap_search()`, `find_feed_urls()`, and `focused_crawler()`.
- Language filtering can be strict or permissive and supports multiple target languages.
- This enables building focused crawling and extraction pipelines for multilingual environments.

Sources: [tests/filters_tests.py:20-82]()

---

## Integration of Advanced Features in the Extraction Pipeline

The advanced functionalities integrate seamlessly with the primary extraction workflow to yield an efficient, reliable, and configurable system:

```mermaid
flowchart TD
    URL_or_HTML["Input: URL or HTML"] --> DownloadPrep["Download & Prepare HTML"]
    DownloadPrep --> TreeSizeCheck["Check MAX_TREE_SIZE"]
    TreeSizeCheck --> TreeSizePass{"Tree size OK?"}
    TreeSizePass --> |No| RejectDoc["Reject large document"]
    TreeSizePass --> |Yes| LangCheck["Check HTML Language"]
    LangCheck --> LangMatch{"Matches target_language?"}
    LangMatch --> |No| RejectDoc
    LangMatch --> |Yes| Extraction["Main Extraction Pipeline"]
    Extraction --> ExtractionSucc{"Extraction succeeded?"}
    ExtractionSucc --> |No| BaselineFallback["Baseline/Fallback Extraction"]
    ExtractionSucc --> |Yes| LangContentCheck["Check extracted content language"]
    BaselineFallback --> LangContentCheck
    LangContentCheck --> ContentMatch{"Content language matches?"}
    ContentMatch --> |No| RejectDoc
    ContentMatch --> |Yes| DuplicationCheck["Run duplicate_test()"]
    DuplicationCheck --> DupCheck{"Is duplicate?"}
    DupCheck --> |Yes| RejectDoc
    DupCheck --> |No| FormatOutput["Format and return output"]
    RejectDoc -.-> [*]
    FormatOutput --> [*]
```

This pipeline ensures only relevant, unique, and valuable content is produced, optimizing downstream use such as indexing, NLP, or corpus building.

Sources: [trafilatura/deduplication.py:267-278](), [tests/filters_tests.py:20-52](), [trafilatura/baseline.py:25-101]()

---

## Links to Detailed Child Pages

- **[Deduplication System](#7.1)**: Detailed explanation of the SimHash-based deduplication, tokenization pipeline, LRU caching internals, duplicate testing functions, caching and memory management.

- **[Language Detection and Filtering](#7.2)**: In-depth coverage of language detection algorithms, integration with extraction and crawling, parameter usage for target language filtering, and configuration nuances.

- **[Configuration Options](#7.3)**: Comprehensive documentation of configuration parameters, including download and extraction tuning, deduplication thresholds, runtime adjustments, and usage examples for customizing behavior via files or API.

---

# Summary

Trafilatura’s advanced features provide essential tools for practical large-scale and multilingual web content extraction workflows. The deduplication system prevents redundant extractions, language filtering focuses processing on the desired languages, and the configuration system allows precise behavior tuning for diverse use cases.

To implement effective and performant extraction solutions, users should become familiar with these subsystems and leverage the available configuration options to match their specific needs.

For detailed technical and usage information, consult the respective child pages linked above.

Sources:  
[trafilatura/settings.cfg:1-51](), [trafilatura/deduplication.py:1-278](), [tests/filters_tests.py:20-82]()

---

