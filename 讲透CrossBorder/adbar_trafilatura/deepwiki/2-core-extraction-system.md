<!-- source: DeepWiki mcp.deepwiki.com · repo adbar/trafilatura · page 2 Core Extraction System · fetched 2026-11-17 -->

# Core Extraction System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/unit_tests.py](tests/unit_tests.py)
- [trafilatura/core.py](trafilatura/core.py)
- [trafilatura/external.py](trafilatura/external.py)
- [trafilatura/htmlprocessing.py](trafilatura/htmlprocessing.py)
- [trafilatura/main_extractor.py](trafilatura/main_extractor.py)
- [trafilatura/readability_lxml.py](trafilatura/readability_lxml.py)
- [trafilatura/settings.py](trafilatura/settings.py)
- [trafilatura/utils.py](trafilatura/utils.py)
- [trafilatura/xml.py](trafilatura/xml.py)
- [trafilatura/xpaths.py](trafilatura/xpaths.py)

</details>



The Core Extraction System constitutes the foundational engine of Trafilatura. Its purpose is to transform raw HTML content into well-structured, cleaned, and formatted extracted text, optionally including metadata and comments. This system implements a robust and configurable pipeline that balances precision and recall in content extraction through a staged cascade architecture.

It manages the entire lifecycle of extraction: from loading and parsing HTML, through tree cleaning and normalization, main content identification, fallback mechanisms, metadata handling, to final output serialization in various formats.

This page provides a high-level overview of the core extraction engine’s design and workflow. More detailed aspects of the main pipeline, HTML processing, and fallback extraction methods are documented in the respective child pages.

- For complete details of the main workflow, see [Main Extraction Pipeline](#2.1).
- For tree cleaning and HTML preparatory processing, see [HTML Processing and Cleaning](#2.2).
- For fallback and default extraction algorithms used when primary extraction yields insufficient content, see [Fallback Extraction Methods](#2.3).

---

## Core Engine Workflow Overview

The extraction process follows a cascade of steps carefully orchestrated for reliability and configurability:

```mermaid
flowchart TD
    rawInput["Raw Input: HTML"] --> load["Load and Parse HTML (`load_html`)"]
    load --> clean["Clean HTML Tree (`tree_cleaning`, `convert_tags`)"]
    clean --> meta["Extract Metadata (`extract_metadata`) (optional)"]
    meta --> extract["Main Content Extraction Cascade (`trafilatura_sequence`)"]
    extract --> fallback["Fallback Extraction (if needed)"]
    fallback --> format["Format Final Content (`determine_returnstring`)"]
    format --> output["Return Output (string or Document)"]
```

1. **Load and Parse HTML**: Accepts various input types—raw HTML string, byte content, or parsed lxml tree—and produces a normalized and reparsed HTML tree. Encoding detection and repair of malformed HTML is performed during this stage.

2. **Tree Cleaning**: Unwanted nodes like ads, navigation, and share buttons are pruned. Elements may be stripped or deleted based on rules and configuration parameters (e.g. preserving tables or images). Tags are converted or normalized for downstream processing.

3. **Metadata Extraction**: Optionally, metadata such as title, author, date, etc, are extracted early for use in filtering or enriching content outputs.

4. **Main Extraction Cascade**: The core content extraction uses a multi-stage cascade:
   - Trafilatura’s own main extractor attempts to find and extract meaningful textual content from the cleaned tree.
   - If configured and needed, external extractors such as Readability (via `readability_lxml`) and JusText act as secondary methods to rescue or improve extraction.
   - For very poor or small extractions, the baseline extraction method is run on the original, uncleaned tree as a fallback.

5. **Output Formatting**: The raw extracted content (and metadata if enabled) is serialized to the chosen output format: plaintext, markdown, JSON, CSV, XML, or XML-TEI. The output strings are normalized for encoding and cleanliness.

This architecture allows Trafilatura to adapt to a wide range of HTML structures and site designs, achieving a balance between precision (avoiding noise and boilerplate) and recall (maximizing content recovered).

Sources: [trafilatura/core.py:100-130](), [trafilatura/core.py:131-347](), [trafilatura/htmlprocessing.py:47-82](), [trafilatura/xpaths.py:60-110]()

---

## Extraction Configuration via `Extractor`

All extraction parameters are encapsulated into the `Extractor` class, a centralized configuration object controlling algorithmic choices and filters. This class supports a modular interface to:

- Choose output format (`txt`, `markdown`, `json`, `xml`, `xmltei`, etc.)
- Select extraction focus mode:
  - **precision**: favor strict filtering to reduce noise
  - **recall**: favor including more content, less filtering
  - **balanced**: default moderation between the two
- Enable/disable extraction of comments, links, formatting, images, tables, and deduplication
- Provide language filters to select content by language
- Set custom thresholds for minimum extracted size, deduplication limits, and others
- Pass URL and source identification for logging and blacklisting

| Configuration Param | Description                                            | Typical Default       |
|---------------------|--------------------------------------------------------|-----------------------|
| `format`            | Output format                                          | `"txt"`               |
| `fast`              | Enable fast heuristics, skip backup recall extraction | `False`               |
| `focus`             | Extraction focus mode: `"precision"`, `"recall"`, or `"balanced"` | `"balanced"`          |
| `comments`          | Whether to extract comments                            | `True`                |
| `formatting`        | Include inline formatting (e.g., markdown)             | `False` unless markdown format |
| `links`             | Preserve links                                         | `False`               |
| `images`            | Preserve images                                       | `False`               |
| `tables`            | Preserve tables                                       | `True`                |
| `dedup`             | Perform deduplication checks                           | `False`               |
| `lang`              | Target language for filtered extraction               | `None`                |

The class loads default values from the included `settings.cfg` file but allows for overriding with user configs or function parameters.

Sources: [trafilatura/settings.py:69-187](), [trafilatura/core.py:131-191]()

---

## Main Extraction Cascade Architecture

The centerpiece of Trafilatura’s system is the cascade implemented in `trafilatura_sequence()`. This function attempts extraction in staged passes:

```mermaid
flowchart TD
    cleanedTree["Cleaned Tree"]
    cleanedTree --> mainExt["Trafilatura Main Extractor (`extract_content`)"]
    mainExt -->|extraction| checkExt["Compare External Extractors (`compare_extraction`)"]
    checkExt --> decision{"Extraction Length Suitable?"}
    decision -->|Yes| done["Extraction Result"]
    decision -->|No| baseline["Baseline Extraction (`baseline`) On Original Tree"]
    baseline --> done
```

- Stage 1 uses the primary extractor based on internal heuristics, content scoring, and pruning. 
- Stage 2, optionally, tries external algorithms such as Readability and JusText to check if they provide better extractions.
- Stage 3 acts as a fallback: if the extracted text is too short and the extraction mode is not `"precision"`, it runs a baseline method on the uncleaned original tree to rescue additional content.

This staged logic improves robustness, allowing Trafilatura to handle a diverse spectrum of web pages with varying cleanliness and structure.

The cascade also implements a recall escalation retry for short extractions by rerunning the early stages in recall mode, increasing coverage for complex or unusual pages.

Sources: [trafilatura/core.py:102-128](), [trafilatura/core.py:165-190](), [trafilatura/main_extractor.py:1-1026]()

---

## HTML Processing and Tree Cleaning

Before extraction, raw input HTML is processed to prepare a clean and consistent document tree:

```mermaid
flowchart TD
    rawTree["Raw HTML Tree"]
    rawTree --> cleaning["Tree Cleaning (`tree_cleaning`)"]
    cleaning --> pruning["Prune Empty and Unwanted Elements (`prune_html`)"]
    pruning --> conversion["Convert Tags and Repair Tree (`convert_tags`)"]
    conversion --> cleanTree["Cleaned and Converted HTML Tree"]
```

The cleaning step removes elements unlikely to contain main content, such as:

- Social media sharing buttons
- Navigation panels
- Newsletters and cookie notices
- Advertisements and paywalls

These node removals are controlled by XPath expressions and manual lists customizable via settings.

Pruning removes empty elements or those that fail heuristics such as the link-density test, which detects link farms and boilerplate sidebars.

Tag conversion consolidates styling tags to standard `<hi rend='#b'>`-style markup for structured formatting preservation.

This preprocessing stage reduces noise and normalizes input for the subsequent content extraction cascade.

Sources: [trafilatura/htmlprocessing.py:47-82](), [trafilatura/htmlprocessing.py:190-283](), [trafilatura/xpaths.py:150-160]()

---

## Fallback and External Extraction

When Trafilatura’s main extractor produces too small or unsatisfactory output, fallback methods activate:

- The external extraction method `compare_extraction()` evaluates extraction candidates from:
  - Trafilatura’s main extractor
  - The Readability algorithm (via `readability_lxml`)
  - JusText fallback extraction
- It compares output lengths and structural clues to select the best candidate.
- When these external methods fail or are insufficient, the fallback baseline extractor attempts extraction on the raw, uncleaned document.

For challenging pages, this multi-algorithm fallback rescue system improves recall at the cost of some precision.

```mermaid
flowchart TD
    mainExt["Main Extractor Output"]
    externalCompare["External extractors (Readability, JusText)"]
    baselineFallback["Baseline extractor on raw HTML"]
    
    mainExt --> externalCompare
    externalCompare --> baselineFallback
    baselineFallback --> final["Best extraction output"]
```

Additionally, a forum thread detector recognizes pages where comments are primary content, which alters comment pruning behavior accordingly.

Sources: [trafilatura/external.py:35-122](), [trafilatura/core.py:135-156](), [trafilatura/core.py:102-131]()

---

## Output Serialization and Formatting

Once extracted, the system converts the content and metadata into the user-specified output format:

| Output Format | Serialization Method          | Notes                              |
|---------------|------------------------------|----------------------------------|
| `txt`/`markdown` | `xmltotxt()` with optional Markdown syntax | Plain or formatted text output |
| `json`        | `build_json_output()`           | JSON with content and metadata   |
| `csv`         | `xmltocsv()`                   | Tabular with selected fields     |
| `html`        | `build_html_output()`           | Simplified HTML                   |
| `xml`         | `build_xml_output()`            | XML including metadata and body  |
| `xmltei`      | `build_tei_output()`            | TEI-XML format with optional validation |

Metadata (title, author, date, etc.) may be prepended as YAML front-matter in text formats or embedded in XML/JSON outputs.

Final Unicode normalization (default NFC) ensures consistent encoding.

```mermaid
flowchart LR
    document["Document with body and metadata"]
    document --> serializer{"Format choice? (Extractor.format)"}
    serializer -->|txt/markdown| textOut["Text output with formatting"]
    serializer -->|json| jsonOut["JSON output"]
    serializer -->|csv| csvOut["CSV output"]
    serializer -->|html| htmlOut["HTML output"]
    serializer -->|xml| xmlOut["XML output"]
    serializer -->|xmltei| teiOut["XML-TEI output"]
    outputs --> normalize["Unicode normalization"]
    normalize --> finalOut["Ready output string"]
```

Sources: [trafilatura/core.py:75-133](), [trafilatura/xml.py:154-210]()

---

## Linking Terminology with Code Entities

### Cascade Architecture: Natural Language to Code Links

```mermaid
graph LR
    LoadHTML["Load HTML - `load_html()` (utils.py)"]
    CleanTree["Tree Cleaning - `tree_cleaning()` (htmlprocessing.py)"]
    ConvertTags["Tag Conversion - `convert_tags()` (htmlprocessing.py)"]
    ExtractMain["Main Extractor - `extract_content()` (main_extractor.py)"]
    CompareExt["Compare Extraction - `compare_extraction()` (external.py)"]
    BaselineExtract["Baseline Extraction - `baseline()` (baseline.py)"]
    FormatOut["Output Formatting - `determine_returnstring()` (core.py)"]

    LoadHTML --> CleanTree --> ConvertTags --> ExtractMain --> CompareExt --> BaselineExtract --> FormatOut
```

### Trafilatura `core.py` Extraction Interface Flow

```mermaid
graph TD
    Extract["`extract()` (core.py:350-443)"]
    BareExtract["`bare_extraction()` (core.py:131-347)"]
    ExtractMeta["`extract_with_metadata()` (core.py:446-529)"]
    Sequence["`trafilatura_sequence()` (core.py:102-128)"]
    DetermineReturn["`determine_returnstring()` (core.py:78-133)"]

    Extract --> BareExtract
    ExtractMeta --> BareExtract
    BareExtract --> Sequence
    Sequence --> DetermineReturn
```

---

## Summary

The Core Extraction System is the robust engine at the heart of Trafilatura, designed for reliable extraction of the main textual content from diverse HTML documents. Its multi-stage cascade architecture effectively blends its own heuristics with external rescues and fallbacks to maximize content recovery while filtering noise.

Configurability via the `Extractor` class allows fine-tuning to favor precision, recall, or a balanced approach, controlling inclusion of comments, formatting, media, and language filtering.

The modular cleaning and processing pipeline prepares the document tree for extraction, ensuring input complexity is handled with systematic pruning and normalization steps.

Finally, flexible output formatting supports various serialization needs, from plain text to rich XML-TEI documents.

For detailed technical coverage, consult these child pages:

- [Main Extraction Pipeline](#2.1)
- [HTML Processing and Cleaning](#2.2)
- [Fallback Extraction Methods](#2.3)

---

**Sources:**  
- [trafilatura/core.py:1-190,131-347,350-443,446-529]()  
- [trafilatura/htmlprocessing.py:40-82]()  
- [trafilatura/xpaths.py:60-115]()  
- [trafilatura/settings.py:69-187]()  
- [trafilatura/main_extractor.py:1-1026]()  
- [trafilatura/external.py:30-122]()  
- [trafilatura/utils.py:220-263]()  
- [trafilatura/xml.py:154-210]()

---

