<!-- source: DeepWiki mcp.deepwiki.com · repo Unstructured-IO/unstructured · page 6 Text Classification and NLP · fetched 2026-11-19 -->

# Text Classification and NLP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_unstructured/__init__.py](test_unstructured/__init__.py)
- [test_unstructured/cleaners/test_core.py](test_unstructured/cleaners/test_core.py)
- [test_unstructured/cleaners/test_extract.py](test_unstructured/cleaners/test_extract.py)
- [test_unstructured/nlp/__init__.py](test_unstructured/nlp/__init__.py)
- [test_unstructured/nlp/test_partition.py](test_unstructured/nlp/test_partition.py)
- [test_unstructured/nlp/test_tokenize.py](test_unstructured/nlp/test_tokenize.py)
- [test_unstructured/partition/test_text_type.py](test_unstructured/partition/test_text_type.py)
- [unstructured/cleaners/core.py](unstructured/cleaners/core.py)
- [unstructured/cleaners/extract.py](unstructured/cleaners/extract.py)
- [unstructured/cleaners/translate.py](unstructured/cleaners/translate.py)
- [unstructured/nlp/english-words.txt](unstructured/nlp/english-words.txt)
- [unstructured/nlp/english_words.py](unstructured/nlp/english_words.py)
- [unstructured/nlp/partition.py](unstructured/nlp/partition.py)
- [unstructured/nlp/patterns.py](unstructured/nlp/patterns.py)
- [unstructured/nlp/tokenize.py](unstructured/nlp/tokenize.py)
- [unstructured/partition/text_type.py](unstructured/partition/text_type.py)

</details>



## Purpose and Scope

This document describes the text classification and natural language processing (NLP) functions used throughout the `unstructured` library to determine element types during document partitioning. The module provides heuristic-based classifiers that distinguish between narrative text, titles, bulleted lists, and other text patterns using statistical analysis, linguistic features, and pattern matching.

These functions are primarily consumed during the partitioning process to assign appropriate element types (`Title`, `NarrativeText`, `ListItem`) to text segments extracted from documents. The system relies on a combination of regular expressions, dictionary lookups, and spaCy-based NLP processing.

**Sources:** [unstructured/partition/text_type.py:1-322](), [unstructured/nlp/tokenize.py:1-174]()

---

## System Overview

The text classification system operates as a filter pipeline where text segments pass through multiple heuristic checks. Each classifier function returns a boolean indicating whether the text matches specific characteristics. The system emphasizes precision over recall—when uncertain, it defaults to more conservative classifications.

### Classification Architecture

The following diagram illustrates the relationship between high-level classification functions and the underlying NLP infrastructure.

**Text Classification Flow**
```mermaid
graph TB
    subgraph "Input Text Segment"
        TEXT["Text String<br/>from Document"]
    end
    
    subgraph "Primary Classifiers [unstructured/partition/text_type.py]"
        NARRATIVE["is_possible_narrative_text()"]
        TITLE["is_possible_title()"]
        BULLET["is_bulleted_text()"]
    end
    
    subgraph "NLP Infrastructure [unstructured/nlp/tokenize.py]"
        SPACY["spaCy Model<br/>en_core_web_sm"]
        POS["pos_tag()"]
        SENT["sent_tokenize()"]
        WORD["word_tokenize()"]
    end
    
    subgraph "Pattern Detectors [unstructured/nlp/patterns.py]"
        RE_BULLET["UNICODE_BULLETS_RE"]
        RE_PHONE["US_PHONE_NUMBERS_RE"]
        RE_EMAIL["EMAIL_ADDRESS_PATTERN_RE"]
    end
    
    TEXT --> NARRATIVE
    TEXT --> TITLE
    TEXT --> BULLET
    
    NARRATIVE --> POS
    NARRATIVE --> SENT
    
    TITLE --> SENT
    TITLE --> WORD
    
    BULLET --> RE_BULLET
    
    POS --> SPACY
    SENT --> SPACY
    WORD --> SPACY
```

**Sources:** [unstructured/partition/text_type.py:27-167](), [unstructured/nlp/tokenize.py:151-174](), [unstructured/nlp/patterns.py:55-111]()

---

## NLP Infrastructure and Tokenization

The library uses **spaCy** as its primary NLP engine for tokenization and part-of-speech (POS) tagging.

### spaCy Model Management
The system automatically manages the installation of the `en_core_web_sm` model (version 3.8.0). It uses a `FileLock` at `_INSTALL_LOCK_PATH` (a path in the system temp directory) to prevent race conditions during multi-process installations [unstructured/nlp/tokenize.py:23-36, 127](). The installation process uses the `installer` library to handle the pinned spaCy model wheel [unstructured/nlp/tokenize.py:52-57]().

### Core Tokenization Functions
The following functions in `unstructured/nlp/tokenize.py` provide cached wrappers around spaCy:

| Function | spaCy Implementation | Caching |
|----------|----------------------|---------|
| `sent_tokenize(text)` | `doc.sents` via `_tokenize_for_cache` | `lru_cache(maxsize=128)` |
| `word_tokenize(text)` | `[token.text for token in doc]` | `lru_cache(maxsize=128)` |
| `pos_tag(text)` | `[(token.text, token.tag_) for token in doc]` | `lru_cache(maxsize=128)` |

**Note on Truncation:** To avoid spaCy's `ValueError E088` for extremely long strings, the `_process` function truncates input text if it exceeds `nlp.max_length`, attempting to cut at the last whitespace within the budget [unstructured/nlp/tokenize.py:151-167]().

**Sources:** [unstructured/nlp/tokenize.py:151-185]()

---

## Primary Classification Functions

### is_possible_narrative_text()
Determines if a text segment is "narrative" (prose). It applies sequential checks and returns `False` if any disqualify the text [unstructured/partition/text_type.py:27-33]().

| Check | Implementation / Logic |
|-------|------------------------|
| **Empty/Numeric** | Returns `False` if `len(text) == 0` or `text.isnumeric()` [unstructured/partition/text_type.py:58-64]() |
| **English Word** | If `language_checks` is True, requires at least one word from `ENGLISH_WORDS` [unstructured/partition/text_type.py:66-67]() |
| **Cap Ratio** | Disqualified if `exceeds_cap_ratio()` is True (default threshold 0.5) [unstructured/partition/text_type.py:74-76]() |
| **Alpha Ratio** | Disqualified if `under_non_alpha_ratio()` is True (default threshold 0.5) [unstructured/partition/text_type.py:81-82]() |
| **Verb Check** | Requires a verb if `sentence_count < 2` [unstructured/partition/text_type.py:84-86]() |

**Sources:** [unstructured/partition/text_type.py:27-88]()

### is_possible_title()
Identifies text likely to be a title or heading. Titles are generally short and do not end in terminal punctuation if they are all-caps [unstructured/partition/text_type.py:91-98]().

| Check | Implementation / Logic |
|-------|------------------------|
| **Length** | Returns `False` if word count > `title_max_word_length` (default 12) [unstructured/partition/text_type.py:133-134]() |
| **Punctuation** | Returns `False` if `isupper()` and ends in punctuation (via `ENDS_IN_PUNCT_RE`) [unstructured/partition/text_type.py:125-126]() |
| **Salutations** | Returns `False` if text ends with a comma [unstructured/partition/text_type.py:143-144]() |
| **Sentence Count**| Returns `False` if `sentence_count > 1` (using `sentence_min_length` threshold) [unstructured/partition/text_type.py:156-160]() |

**Sources:** [unstructured/partition/text_type.py:91-162]()

---

## Linguistic Analysis Helpers

### POS Tagging and Verb Detection
The `contains_verb()` function uses `pos_tag()` to check for specific Penn Treebank tags: `VB`, `VBG`, `VBD`, `VBN`, `VBP`, `VBZ` [unstructured/partition/text_type.py:22](). If the text is all uppercase, it is lowercased before tagging to improve accuracy [unstructured/partition/text_type.py:183-184]().

### English Word Validation
`contains_english_word()` splits text using `ENGLISH_WORD_SPLIT_RE` (`[\s\-,.!?_\/]+`) and checks if any token exists in the `ENGLISH_WORDS` set [unstructured/partition/text_type.py:23, 190-205](). The `ENGLISH_WORDS` set is derived from `english-words.txt` based on the NLTK corpus [unstructured/nlp/english_words.py:6-17]().

### Statistical Ratios
*   **`exceeds_cap_ratio()`**: Calculates the ratio of capitalized words to total alphabetic tokens. If text is all uppercase, it returns `True` [unstructured/partition/text_type.py:264-299]().
*   **`under_non_alpha_ratio()`**: Calculates the ratio of alphabetic characters to total non-whitespace characters [unstructured/partition/text_type.py:237-261]().

**Sources:** [unstructured/partition/text_type.py:180-299](), [unstructured/nlp/english_words.py:1-18]()

---

## Text Cleaning and Extraction

The library provides robust utilities in `unstructured/cleaners/core.py` and `extract.py` to prepare text for classification.

### Paragraph Grouping and Cleaning
*   **`group_broken_paragraphs()`**: Handles text where line breaks were inserted for visual formatting but do not represent semantic paragraph breaks [unstructured/cleaners/core.py:137-184](). It uses `PARAGRAPH_PATTERN_RE` and `DOUBLE_PARAGRAPH_PATTERN_RE` to distinguish between hard and soft breaks [unstructured/nlp/patterns.py:75-78]().
*   **`clean_ligatures()`**: Replaces common typographic ligatures (e.g., "ﬁ", "ﬂ") with their constituent characters [unstructured/cleaners/core.py:76-104]().
*   **`clean_bullets()`**: Removes unicode bullets from the start of a text segment [unstructured/cleaners/core.py:37-49]().

### Pattern Extraction
Specialized extractors use pre-defined regex patterns:

| Target | Regex Pattern | Function |
|--------|---------------|----------|
| **US Phone** | `US_PHONE_NUMBERS_RE` | `extract_us_phone_number()` [unstructured/cleaners/extract.py:87-101]() |
| **Email** | `EMAIL_ADDRESS_PATTERN` | `extract_email_address()` [unstructured/cleaners/extract.py:61-62]() |
| **IP Address** | `IP_ADDRESS_PATTERN_RE` | `extract_ip_address()` [unstructured/cleaners/extract.py:65-66]() |
| **Mapi ID** | `MAPI_ID_PATTERN` | `extract_mapi_id()` [unstructured/cleaners/extract.py:73-76]() |
| **Date/Time** | `EMAIL_DATETIMETZ_PATTERN` | `extract_datetimetz()` [unstructured/cleaners/extract.py:79-84]() |

**Sources:** [unstructured/cleaners/core.py:37-184](), [unstructured/cleaners/extract.py:61-101](), [unstructured/nlp/patterns.py:1-144]()

---

## Translation and Multilingual Support

The library includes utilities for language detection and translation in `unstructured/cleaners/translate.py`.

**Translation Data Flow**
```mermaid
graph LR
    subgraph "Translation Pipeline"
        IN["Input Text"]
        DET["langdetect.detect()"]
        MT["MarianMTModel<br/>(Helsinki-NLP)"]
        TOK["sent_tokenize()"]
        OUT["Translated Text"]
    end

    IN --> DET
    IN --> TOK
    TOK --> MT
    DET --> MT
    MT --> OUT
```

*   **`translate_text()`**: Uses `langdetect` to identify the source language if not provided, then applies Helsinki-NLP `MarianMT` models for translation to the target language (defaulting to English) [unstructured/cleaners/translate.py:24-72]().
*   **Chunking**: Large text is split using `sent_tokenize` and `chunk_by_attention_window` to fit within the translation model's attention window [unstructured/cleaners/translate.py:66]().

**Sources:** [unstructured/cleaners/translate.py:1-88]()

---

## Pattern Reference Table

The following table maps key regex patterns defined in `unstructured/nlp/patterns.py` to their functional roles in the NLP pipeline.

| Constant Name | Purpose | Sample Pattern |
|---------------|---------|----------------|
| `UNICODE_BULLETS` | List of unicode characters used for list detection | `\u2022`, `\u25cb`, `*`, `-` [unstructured/nlp/patterns.py:29-53]() |
| `NUMBERED_LIST_RE` | Matches "1." or "1)" style lists | `^\d+(\.|\))\s(.+)` [unstructured/nlp/patterns.py:142-143]() |
| `EMAIL_DATETIMETZ_PATTERN`| Matches email header date formats | `[A-Za-z]{3},\s\d{1,2}...` [unstructured/nlp/patterns.py:102-105]() |
| `JSON_PATTERN` | Detects JSON structures in text | `(?s)\{(?=.*:).*?(?:\}|$)...` [unstructured/nlp/patterns.py:127]() |
| `IMAGE_URL_PATTERN` | Detects URLs ending in image extensions | `\.(?:jpg|jpeg|png|gif|bmp|heic)` [unstructured/nlp/patterns.py:133-138]() |
| `IP_ADDRESS_PATTERN_RE` | Matches IPv4 and IPv6 addresses | `25[0-5]...` and `[a-z0-9]{4}::...` [unstructured/nlp/patterns.py:90-94]() |

**Sources:** [unstructured/nlp/patterns.py:1-144]()

---

