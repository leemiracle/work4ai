<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/THUOCL · page 3 Integration with THULAC · fetched 2026-11-19 -->

# Integration with THULAC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers how to use THUOCL lexicon files as supplementary vocabulary input for the THULAC Chinese lexical analyzer, and the recommended workflow for selecting and loading domain lexicons to improve segmentation quality. For information about the lexicon file format itself, see [Lexicon File Format](#1.1). For a reference of all available domain lexicons and their entry counts, see [Lexicon Domains](#2).

---

## Background

THUOCL's primary stated purpose is to improve Chinese word segmentation in domain-specific contexts [README.md:21](). It is designed to be loaded into the [THULAC](http://thulac.thunlp.org/) toolkit as supplementary vocabulary. THULAC is the word segmentation and part-of-speech tagging toolkit developed by the same research group (Tsinghua University NLP Lab) that produces THUOCL.

The core problem that this integration addresses: general-purpose Chinese word segmenters are trained on broad corpora and frequently mis-segment specialized terms. A compound like `东风本田` (a vehicle brand), `冬虫夏草` (a medical herb), or `更上一层楼` (a classical idiom) may be split incorrectly because the characters appear independently in training data. Loading a domain-specific THUOCL file tells THULAC to treat those sequences as atomic tokens.

---

## How Supplementary Vocabulary Works in THULAC

THULAC supports a user-supplied vocabulary file that is consulted during segmentation. When a term from the supplementary vocabulary appears in the input text, the segmenter will prefer to emit it as a single token rather than splitting it by character-level or n-gram patterns.

**Integration data flow:**

**Diagram: THUOCL Files as THULAC Supplementary Vocabulary**

```mermaid
flowchart LR
    subgraph "THUOCL Repository"
        F1["data/THUOCL_IT.txt"]
        F2["data/THUOCL_medical.txt"]
        F3["data/THUOCL_diming.txt"]
        FN["data/THUOCL_*.txt"]
    end

    subgraph "THULAC Toolkit (thulac.thunlp.org)"
        UV["user_dict parameter\n(supplementary vocabulary)"]
        SEG["word segmentation model"]
        POS["POS tagger"]
    end

    INPUT["raw Chinese text"]
    OUTPUT["segmented + tagged tokens"]

    F1 -->|"selected domain file"| UV
    F2 -->|"selected domain file"| UV
    F3 -->|"selected domain file"| UV
    FN -->|"selected domain file"| UV

    UV --> SEG
    INPUT --> SEG
    SEG --> POS
    POS --> OUTPUT
```

Sources: [README.md:21]()

---

## Lexicon File Compatibility

Every file in `data/` uses the same two-column, tab-delimited format. THULAC's user dictionary loader expects one term per line. The THUOCL format provides the term in the first column; the DF value in the second column is ignored by the segmenter but is useful for pre-filtering.

**Diagram: THUOCL File Format Mapping to THULAC Input**

```mermaid
flowchart LR
    subgraph "data/THUOCL_*.txt line"
        TERM["Chinese term\ne.g. 冬虫夏草"]
        TAB["TAB '\\t'"]
        DF["DF integer\ne.g. 48231"]
        TERM --> TAB --> DF
    end

    subgraph "THULAC user_dict processing"
        EXTRACT["extract column 1\n(term only)"]
        DICT["internal vocabulary\ntrie / hash structure"]
    end

    TERM -->|"consumed"| EXTRACT
    DF -->|"ignored by segmenter\n(available for pre-filtering)"| EXTRACT
    EXTRACT --> DICT
```

Sources: [README.md:25]()

---

## Recommended Workflow

### Step 1 — Select the domain lexicon

Match your input text domain to the appropriate lexicon file. Refer to [Lexicon Domains](#2) for the full table of files, entry counts, and source corpora.

| Input domain | Lexicon file | Entries |
|---|---|---|
| Software / technology articles | `data/THUOCL_IT.txt` | 16,000 |
| Financial news | `data/THUOCL_caijing.txt` | 3,830 |
| Medical records / health text | `data/THUOCL_medical.txt` | 18,749 |
| Geographic text / travel | `data/THUOCL_diming.txt` | 44,805 |
| Legal documents | `data/THUOCL_law.txt` | 9,896 |
| Classical / literary Chinese | `data/THUOCL_poem.txt` | 13,703 |
| Historical biography text | `data/THUOCL_lishimingren.txt` | 13,658 |
| Food / recipe text | `data/THUOCL_food.txt` | 8,974 |
| Automotive content | `data/THUOCL_car.txt` | 1,752 |
| Animal / biology content | `data/THUOCL_animal.txt` | 17,287 |
| Idiomatic expression processing | `data/THUOCL_chengyu.txt` | 8,519 |

Multiple lexicons can be merged before loading if the input text spans more than one domain (see Step 2b below).

### Step 2a — Load a single lexicon

Pass the path to the chosen `data/THUOCL_*.txt` file as the `user_dict` argument when initializing the THULAC instance.

> **Note:** THULAC accepts one term per line in its user dictionary. The THUOCL files include a DF value on each line separated by a tab. Depending on the THULAC version and language binding, you may need to pre-process the file to strip the DF column before passing it to the segmenter.

### Step 2b — Merge multiple lexicons (optional)

If your text spans multiple domains, extract just the term column from each relevant file and concatenate the results into a single vocabulary file. The DF values can be discarded at this stage since the segmenter does not use them.

### Step 3 — Apply DF-based filtering (optional)

The DF value on each line represents document frequency in the source corpus (see [Source Corpora](#1.2)). Terms with very low DF values may be highly specialized or rare. Filtering out entries below a DF threshold can reduce false-positive over-segmentation:

- **High DF threshold** — keeps only high-frequency, well-attested terms. Lower recall, higher precision.
- **Low DF threshold (or no filtering)** — keeps rare specialized terms. Higher recall for uncommon vocabulary.

**Diagram: DF Filtering Decision**

```mermaid
flowchart TD
    START["data/THUOCL_*.txt"]
    Q1{"apply DF\nthreshold?"}
    FILTER["filter lines where\ncolumn 2 >= threshold"]
    NOFILTER["use all lines\nas-is"]
    EXTRACT["extract column 1\n(term only)"]
    USERDICT["user vocabulary file\nfor THULAC user_dict"]

    START --> Q1
    Q1 -->|"yes"| FILTER
    Q1 -->|"no"| NOFILTER
    FILTER --> EXTRACT
    NOFILTER --> EXTRACT
    EXTRACT --> USERDICT
```

Sources: [README.md:15](), [README.md:25]()

---

## File Encoding

All `data/THUOCL_*.txt` files are UTF-8 encoded. THULAC expects UTF-8 input by default. No encoding conversion is required when using these files on a standard THULAC installation.

---

## Integration Summary

**Diagram: End-to-End Integration Flow**

```mermaid
flowchart TD
    A["identify input text domain"]
    B["select data/THUOCL_*.txt\n(see Lexicon Domains)"]
    C{"multi-domain?"}
    D["merge term columns from\nmultiple data/THUOCL_*.txt files"]
    E{"apply DF\nfilter?"}
    F["strip DF column,\nfilter by threshold"]
    G["strip DF column only"]
    H["pass term list to THULAC\nvia user_dict parameter"]
    I["THULAC segments\ndomain-aware output"]

    A --> B
    B --> C
    C -->|"yes"| D
    C -->|"no"| E
    D --> E
    E -->|"yes"| F
    E -->|"no"| G
    F --> H
    G --> H
    H --> I
```

Sources: [README.md:21](), [README.md:25]()

---

## Reference

| Item | Value |
|---|---|
| THULAC toolkit URL | `http://thulac.thunlp.org/` |
| THUOCL data directory | `data/` |
| File naming pattern | `THUOCL_<domain>.txt` |
| File encoding | UTF-8 |
| Field separator | TAB (`\t`) |
| Column 1 | Chinese term (used by THULAC) |
| Column 2 | DF integer (for optional filtering; not consumed by THULAC) |

Sources: [README.md:21](), [README.md:25-31]()

---

