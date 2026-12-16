# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes the THUOCL repository — its purpose, structure, and design. It covers the repository layout, the eleven domain lexicon files, file format, source corpora, and the intended downstream use with THULAC. For per-domain detail, see [Lexicon Domains](#2). For integration instructions, see [Integration with THULAC](#3).

---

## What is THUOCL?

**THUOCL** (THU Open Chinese Lexicon / 清华大学开放中文词库) is a curated collection of Chinese-language domain lexicons produced by the Natural Language Processing and Social Humanities Computing Laboratory at Tsinghua University ([README.md:13]()).

The project is a static data repository — there is no executable code. It consists of eleven tab-delimited text files in the `data/` directory, each covering a distinct semantic domain. Every file pairs Chinese terms with a Document Frequency (DF) value computed against a domain-matched corpus.

Its primary intended use is as supplementary vocabulary for the [THULAC](http://thulac.thunlp.org/) Chinese word segmentation toolkit, improving segmentation accuracy in domain-specific text ([README.md:21]()).

---

## Key Design Features

| Feature | Description |
|---|---|
| **DF values** | Every entry includes a document frequency count from a large domain-matched corpus, enabling users to apply frequency-based filtering. |
| **Manual curation** | Each lexicon undergoes multiple rounds of human screening to ensure accuracy ([README.md:17]()). |
| **Domain coverage** | Eleven distinct domains spanning IT, finance, law, medicine, food, place names, and more. |
| **Open update cycle** | Lexicons are updated periodically; new domains are added over time ([README.md:19]()). |
| **MIT license** | Free for research and commercial use ([LICENSE]()). |

---

## Repository Layout

**Diagram: Repository file structure**

```mermaid
graph TD
    REPO["github.com/thunlp/THUOCL"]
    REPO --> README["README.md"]
    REPO --> LICENSE["LICENSE (MIT)"]
    REPO --> DATA["data/"]
    DATA --> IT["THUOCL_IT.txt (16,000 entries)"]
    DATA --> CAI["THUOCL_caijing.txt (3,830 entries)"]
    DATA --> CHE["THUOCL_chengyu.txt (8,519 entries)"]
    DATA --> DIM["THUOCL_diming.txt (44,805 entries)"]
    DATA --> LIS["THUOCL_lishimingren.txt (13,658 entries)"]
    DATA --> POE["THUOCL_poem.txt (13,703 entries)"]
    DATA --> MED["THUOCL_medical.txt (18,749 entries)"]
    DATA --> FOO["THUOCL_food.txt (8,974 entries)"]
    DATA --> LAW["THUOCL_law.txt (9,896 entries)"]
    DATA --> CAR["THUOCL_car.txt (1,752 entries)"]
    DATA --> ANI["THUOCL_animal.txt (17,287 entries)"]
```

Sources: [README.md:33-132]()

---

## Lexicon Summary

The table below lists all eleven lexicons, their entry counts, and the corpus used to compute DF values.

| File | Domain | Entries | Source Corpus |
|---|---|---|---|
| `THUOCL_IT.txt` | IT / Technology | 16,000 | CSDN Blog |
| `THUOCL_caijing.txt` | Finance | 3,830 | Sina News |
| `THUOCL_chengyu.txt` | Idioms (成语) | 8,519 | Sina News |
| `THUOCL_diming.txt` | Place Names | 44,805 | Sogou Corpus |
| `THUOCL_lishimingren.txt` | Historical Figures | 13,658 | Sina News |
| `THUOCL_poem.txt` | Poetry / Classical Literature | 13,703 | Sina News |
| `THUOCL_medical.txt` | Medicine | 18,749 | Sina News |
| `THUOCL_food.txt` | Food & Diet | 8,974 | Sogou Corpus |
| `THUOCL_law.txt` | Law | 9,896 | Sogou Corpus |
| `THUOCL_car.txt` | Automotive | 1,752 | Sogou Corpus |
| `THUOCL_animal.txt` | Animals | 17,287 | Sogou Corpus |

Sources: [README.md:33-132]()

---

## Lexicon File Format

Each file in `data/` is UTF-8 encoded and follows the same two-field format with no header row:

```
<Chinese term><TAB><DF integer>
```

Example lines from `data/THUOCL_IT.txt`:

```
文件备份	84521
虚拟地址	43209
C++编程	29873
```

The DF value represents the number of documents in the source corpus that contain the term. For full format details, see [Lexicon File Format](#1.1).

**Diagram: Single-line anatomy of a `THUOCL_*.txt` entry**

```mermaid
flowchart LR
    TERM["Chinese term\ne.g. 轿车"]
    TAB["TAB separator\n'\\t'"]
    DF["DF integer\ne.g. 1424796"]
    TERM --> TAB --> DF
```

Sources: [README.md:25-26]()

---

## Source Corpora and Corpus-to-Domain Mapping

DF values in each lexicon were computed against a corpus chosen for domain relevance. Three corpora were used ([README.md:28-32]()):

| Corpus | Period | Document Count |
|---|---|---|
| CSDN Blog (CSDN博客) | Jul 2014 – Jul 2016 | 3,785,976 |
| Sina News (新浪新闻) | Jan 2008 – Nov 2016 | 8,421,097 |
| Sogou Corpus (搜狗语料) | — | 729,008,561 |

**Diagram: Corpus-to-lexicon-file mapping**

```mermaid
graph LR
    CSDN["CSDN Blog\n3,785,976 docs"]
    SINA["Sina News\n8,421,097 docs"]
    SOGOU["Sogou Corpus\n729,008,561 docs"]

    CSDN --> IT["THUOCL_IT.txt"]

    SINA --> CAI["THUOCL_caijing.txt"]
    SINA --> CHE["THUOCL_chengyu.txt"]
    SINA --> LIS["THUOCL_lishimingren.txt"]
    SINA --> POE["THUOCL_poem.txt"]
    SINA --> MED["THUOCL_medical.txt"]

    SOGOU --> DIM["THUOCL_diming.txt"]
    SOGOU --> FOO["THUOCL_food.txt"]
    SOGOU --> LAW["THUOCL_law.txt"]
    SOGOU --> CAR["THUOCL_car.txt"]
    SOGOU --> ANI["THUOCL_animal.txt"]
```

Sources: [README.md:28-132]()

For a detailed description of each corpus, see [Source Corpora](#1.2).

---

## Intended Use: Integration with THULAC

THUOCL lexicon files are designed to be loaded as supplementary vocabulary into the THULAC Chinese lexical analyzer. This enriches the segmenter's vocabulary with domain-specific terms, improving tokenization quality on specialized text.

**Diagram: THUOCL data flow into THULAC**

```mermaid
flowchart LR
    subgraph "data/"
        FILES["THUOCL_*.txt\n(11 files)"]
    end

    subgraph "THULAC toolkit"
        SEG["Chinese word segmenter\nthulac.thunlp.org"]
    end

    RAWTEXT["Raw Chinese text"]
    OUTPUT["Domain-aware segmented tokens"]

    FILES -->|"supplementary vocabulary input"| SEG
    RAWTEXT --> SEG
    SEG --> OUTPUT
```

Sources: [README.md:21]()

See [Integration with THULAC](#3) for a step-by-step workflow.

---

## Attribution

When publishing work that uses THUOCL, the README specifies the following citation format ([README.md:138-146]()):

> **Chinese:** 韩世依, 张钰晖, 马云山, 涂存超, 郭志芃, 刘知远, 孙茂松. THUOCL：清华大学开放中文词库. 2016.
>
> **English:** Shiyi Han, Yuhui Zhang, Yunshan Ma, Cunchao Tu, Zhipeng Guo, Zhiyuan Liu, Maosong Sun. THUOCL: Tsinghua Open Chinese Lexicon. 2016.

Contact for contributions and feedback: `thunlp@gmail.com` ([README.md:19]()). For license terms, see [Contributing and License](#4).

---

# Page: Lexicon File Format

# Lexicon File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes the on-disk format shared by every file in the `data/` directory of THUOCL. It covers the field layout, encoding, separator character, and the semantics of the DF value. For background on what THUOCL is and why these files exist, see the Overview ([§1](#1)). For information on which corpus was used to compute DF values for each domain, see Source Corpora ([§1.2](#1.2)).

---

## Purpose and Scope

All eleven lexicon files (`data/THUOCL_*.txt`) are plain-text data files. They share an identical two-field structure. No code or executable logic exists in the repository — the files are consumed by downstream tools such as THULAC (see [§3](#3)).

Sources: [README.md:25-25]()

---

## File Format Overview

Each file is a newline-delimited list of entries. Every line represents one lexicon entry and contains exactly two fields separated by a single tab character (`\t`).

**Structure of one line:**

```
<Chinese term><TAB><DF value>
```

**Concrete examples from the lexicons:**

| Chinese Term | TAB | DF Value |
|---|---|---|
| `轿车` | `\t` | `1424796` |
| `文件备份` | `\t` | `83432` |
| `冬虫夏草` | `\t` | `91254` |
| `诸葛亮` | `\t` | `2109871` |

There are no header rows, no blank lines, no comment lines, and no trailing fields. Every line is a valid entry.

Sources: [README.md:25-25]()

---

## Field Definitions

### Field 1 — Chinese Term

- A Chinese-language word or phrase.
- Terms can be a single character, a multi-character word, or a longer phrase (e.g., idioms and poetic lines can be many characters long).
- No quoting, no escaping. The term ends at the first `\t` on the line.

### Field 2 — DF Value (Document Frequency)

- A non-negative integer.
- Represents the number of documents in the domain-matched source corpus in which the term appears at least once.
- A higher value indicates the term appeared in more documents — it is a measure of how broadly distributed the term is across the corpus, not how many total times it appears.
- The specific numeric range depends on the corpus used. Corpora range from ~3.8 million documents (CSDN Blog) to ~729 million documents (Sogou), so DF values for Sogou-derived lexicons will generally be much larger in absolute terms.

The DF value allows downstream consumers to apply a frequency threshold — for example, discarding entries below a minimum DF — to tune vocabulary coverage vs. precision.

Sources: [README.md:15-15](), [README.md:25-25](), [README.md:28-31]()

---

## Encoding

All files use **UTF-8** encoding. Chinese characters require multi-byte sequences in UTF-8; parsers must handle this correctly and must not process files as single-byte encodings.

Line endings follow Unix convention (`\n`). The tab separator is a standard ASCII horizontal tab (`0x09`).

---

## File Format Diagram

**Diagram: Anatomy of a single THUOCL_*.txt line**

```mermaid
flowchart LR
    subgraph "One line in data/THUOCL_*.txt"
        F1["Field 1\nChinese term\n(UTF-8 encoded text)"]
        SEP["Separator\nASCII TAB 0x09"]
        F2["Field 2\nDF value\n(non-negative integer)"]
        NL["Line ending\nLF 0x0A"]
        F1 --> SEP --> F2 --> NL
    end
```

Sources: [README.md:25-25]()

---

## Mapping: File Names to Domains

**Diagram: data/ file names and their domain associations**

```mermaid
graph TD
    DIR["data/"]
    DIR --> IT["THUOCL_IT.txt\n16,000 entries"]
    DIR --> CAI["THUOCL_caijing.txt\n3,830 entries"]
    DIR --> CHE["THUOCL_chengyu.txt\n8,519 entries"]
    DIR --> DIM["THUOCL_diming.txt\n44,805 entries"]
    DIR --> LIS["THUOCL_lishimingren.txt\n13,658 entries"]
    DIR --> POE["THUOCL_poem.txt\n13,703 entries"]
    DIR --> MED["THUOCL_medical.txt\n18,749 entries"]
    DIR --> FOO["THUOCL_food.txt\n8,974 entries"]
    DIR --> LAW["THUOCL_law.txt\n9,896 entries"]
    DIR --> CAR["THUOCL_car.txt\n1,752 entries"]
    DIR --> ANI["THUOCL_animal.txt\n17,287 entries"]
```

All eleven files listed above follow the identical format described on this page. For details on each domain, see Lexicon Domains ([§2](#2)).

Sources: [README.md:33-132]()

---

## Parsing a File

The format is straightforward to parse in any language. The general procedure is:

1. Open the file with a UTF-8-aware reader.
2. Read lines one at a time.
3. Split each line on the first `\t` character.
4. Field 1 (index 0) is the term string.
5. Field 2 (index 1) is the DF integer — parse it with an integer parser; values can be large (up to nine digits for Sogou-backed lexicons).
6. There are no headers to skip and no blank lines to guard against.

**Diagram: Parse flow for a THUOCL_*.txt file**

```mermaid
flowchart TD
    OPEN["Open file\nencoding=UTF-8"]
    READLINE["Read next line"]
    EOF{"End of file?"}
    SPLIT["Split on first TAB (0x09)"]
    TERM["parts[0] → term string"]
    DF["parts[1] → int(df_value)"]
    EMIT["Emit (term, df_value) record"]
    DONE["Done"]

    OPEN --> READLINE
    READLINE --> EOF
    EOF -- "No" --> SPLIT
    EOF -- "Yes" --> DONE
    SPLIT --> TERM
    SPLIT --> DF
    TERM --> EMIT
    DF --> EMIT
    EMIT --> READLINE
```

Sources: [README.md:25-25]()

---

## Field Summary Table

| Property | Value |
|---|---|
| File encoding | UTF-8 |
| Line ending | LF (`\n`) |
| Field separator | Horizontal tab (`\t`, `0x09`) |
| Fields per line | 2 |
| Field 1 type | UTF-8 string (Chinese term) |
| Field 2 type | Non-negative integer (DF count) |
| Header row | None |
| Comment syntax | None |
| Minimum DF value | 1 (term appears in at least one document) |
| Maximum DF value | Up to ~729 million (bounded by corpus size) |

Sources: [README.md:15-15](), [README.md:25-31]()

---

# Page: Source Corpora

# Source Corpora

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the three text corpora used to compute the document frequency (DF) values stored in every THUOCL lexicon file. Each corpus was selected to match the domain of the lexicons it serves.

For details on how DF values are encoded in lexicon files, see [Lexicon File Format](#1.1). For the full pipeline from raw vocabulary candidates to a published file, see [Lexicon Production Pipeline](#1.3).

---

## The Three Corpora

DF values across all eleven lexicons in `data/` were drawn from exactly three source corpora. No lexicon uses more than one corpus.

| Corpus | Chinese Name | Time Period | Document Count |
|---|---|---|---|
| CSDN Blog | CSDN博客 | Jul 2014 – Jul 2016 | 3,785,976 |
| Sina News | 新浪新闻 | Jan 2008 – Nov 2016 | 8,421,097 |
| Sogou Corpus | 搜狗语料 | Not specified | 729,008,561 |

The Sogou Corpus is approximately **86× larger** than Sina News and approximately **193× larger** than CSDN Blog.

Sources: [README.md:27-31]()

---

## Corpus-to-Lexicon Mapping

Each lexicon file in `data/` is associated with exactly one corpus. The mapping reflects domain relevance: a corpus was chosen for each lexicon based on how well its content aligns with that lexicon's subject matter.

**Corpus and file assignment:**

```mermaid
graph LR
    CSDN["CSDN Blog\n3,785,976 docs\n2014.07 - 2016.07"]
    SINA["Sina News\n8,421,097 docs\n2008.01 - 2016.11"]
    SOGOU["Sogou Corpus\n729,008,561 docs"]

    CSDN --> IT["data/THUOCL_IT.txt"]

    SINA --> CAI["data/THUOCL_caijing.txt"]
    SINA --> CHE["data/THUOCL_chengyu.txt"]
    SINA --> LIS["data/THUOCL_lishimingren.txt"]
    SINA --> POE["data/THUOCL_poem.txt"]
    SINA --> MED["data/THUOCL_medical.txt"]

    SOGOU --> DIM["data/THUOCL_diming.txt"]
    SOGOU --> FOO["data/THUOCL_food.txt"]
    SOGOU --> LAW["data/THUOCL_law.txt"]
    SOGOU --> CAR["data/THUOCL_car.txt"]
    SOGOU --> ANI["data/THUOCL_animal.txt"]
```

Sources: [README.md:35-132]()

---

## Corpus Details

### CSDN Blog

- **Document count:** 3,785,976
- **Time period:** July 2014 – July 2016
- **Lexicon served:** `data/THUOCL_IT.txt` (16,000 entries)

CSDN (China Software Developer Network) is a major Chinese platform for software developer blogs and technical articles. Its content is highly domain-specific to programming, systems, and software topics, making it the appropriate corpus for computing DF values for IT vocabulary.

Sources: [README.md:29](), [README.md:39]()

---

### Sina News

- **Document count:** 8,421,097
- **Time period:** January 2008 – November 2016
- **Lexicons served:**

| File | Domain | Entry Count |
|---|---|---|
| `data/THUOCL_caijing.txt` | Finance | 3,830 |
| `data/THUOCL_chengyu.txt` | Idioms | 8,519 |
| `data/THUOCL_lishimingren.txt` | Historical Figures | 13,658 |
| `data/THUOCL_poem.txt` | Poetry | 13,703 |
| `data/THUOCL_medical.txt` | Medical | 18,749 |

Sina News provides broad coverage of current events, culture, economics, and society. This general-purpose but editorial news corpus is well-suited for domains where term frequency reflects real-world usage in formal Chinese writing (finance, culture, medicine, historical references).

Sources: [README.md:30](), [README.md:44-96]()

---

### Sogou Corpus

- **Document count:** 729,008,561
- **Time period:** Not specified in source material
- **Lexicons served:**

| File | Domain | Entry Count |
|---|---|---|
| `data/THUOCL_diming.txt` | Place Names | 44,805 |
| `data/THUOCL_food.txt` | Food | 8,974 |
| `data/THUOCL_law.txt` | Law | 9,896 |
| `data/THUOCL_car.txt` | Automotive | 1,752 |
| `data/THUOCL_animal.txt` | Animals | 17,287 |

The Sogou Corpus is by far the largest of the three, providing statistical coverage wide enough to assign meaningful DF values to highly specific or rare terms. Lexicons covering broad, enumerable vocabularies — such as place names (44,805 entries, the largest lexicon in the collection) and animals — benefit from this scale because even infrequent terms are likely to appear in a corpus of 729 million documents.

Sources: [README.md:31](), [README.md:62-132]()

---

## Corpus Size vs. Lexicon Scale

The following diagram maps each corpus to the total number of lexicon entries it underpins, illustrating how corpus scale relates to combined lexicon coverage.

**Corpus document count vs. total entries covered:**

```mermaid
graph TD
    subgraph "CSDN Blog (3,785,976 docs)"
        C1["data/THUOCL_IT.txt\n16,000 entries"]
    end

    subgraph "Sina News (8,421,097 docs)"
        S1["data/THUOCL_caijing.txt\n3,830 entries"]
        S2["data/THUOCL_chengyu.txt\n8,519 entries"]
        S3["data/THUOCL_lishimingren.txt\n13,658 entries"]
        S4["data/THUOCL_poem.txt\n13,703 entries"]
        S5["data/THUOCL_medical.txt\n18,749 entries"]
    end

    subgraph "Sogou Corpus (729,008,561 docs)"
        G1["data/THUOCL_diming.txt\n44,805 entries"]
        G2["data/THUOCL_food.txt\n8,974 entries"]
        G3["data/THUOCL_law.txt\n9,896 entries"]
        G4["data/THUOCL_car.txt\n1,752 entries"]
        G5["data/THUOCL_animal.txt\n17,287 entries"]
    end
```

Sources: [README.md:27-132]()

---

## Role of Corpus Selection in DF Values

A DF value in a lexicon file — for example, a line in `data/THUOCL_IT.txt` — records how many documents in the **matched corpus** contained that term. Because each corpus covers a different domain and scale:

- **Absolute DF values are not comparable across lexicons backed by different corpora.** A DF of 50,000 in `THUOCL_IT.txt` (CSDN, ~3.8M docs) represents a much higher relative frequency than a DF of 50,000 in `THUOCL_diming.txt` (Sogou, ~729M docs).
- **Within a single lexicon**, DF values rank terms by how widely they appeared across documents in that corpus, giving users a principled basis for filtering vocabulary by frequency threshold.

For how these DF values are formatted in the files themselves, see [Lexicon File Format](#1.1).

Sources: [README.md:25-31]()

---

# Page: Lexicon Production Pipeline

# Lexicon Production Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes the end-to-end process by which THUOCL lexicon files are created and maintained — from gathering raw vocabulary candidates to publishing the final tab-delimited files in the `data/` directory. For details on the output format of those files, see [Lexicon File Format](#1.1). For documentation of the corpora used in DF computation, see [Source Corpora](#1.2).

---

## Overview

THUOCL lexicons are not derived from a single automated process. Each file is the product of a multi-stage pipeline involving candidate aggregation, statistical scoring against a domain-matched corpus, and human review. The pipeline is described in [README.md:13-19]().

**Pipeline stages at a glance:**

| # | Stage | Method |
|---|-------|--------|
| 1 | Candidate collection | Social tags, search hot words, input method lexicons |
| 2 | DF value computation | Count across a domain-matched corpus (CSDN / Sina News / Sogou) |
| 3 | Manual screening | Multiple rounds of human review |
| 4 | Publication | Committed to `data/THUOCL_*.txt` on GitHub |
| 5 | Update cycle | Ongoing; new entries and new domains added over time |

---

## Pipeline Diagram

**Figure 1 — Full Lexicon Production Pipeline**

```mermaid
flowchart TD
    S1["Social tags\n(mainstream websites)"]
    S2["Search hot words"]
    S3["Input method lexicons"]

    S1 & S2 & S3 --> COLLECT["Candidate word pool\n(raw, unscored)"]

    COLLECT --> CORPUSMATCH["Domain-corpus matching\n(see Source Corpora page)"]

    CORPUSMATCH --> CSDN["CSDN Blog Corpus\n3,785,976 docs\n→ IT domain"]
    CORPUSMATCH --> SINA["Sina News Corpus\n8,421,097 docs\n→ Finance, Idioms, History,\nPoetry, Medical"]
    CORPUSMATCH --> SOGOU["Sogou Corpus\n729,008,561 docs\n→ Place Names, Food,\nLaw, Automotive, Animals"]

    CSDN & SINA & SOGOU --> DF["DF value computation\n(document frequency per term)"]

    DF --> SCREEN["Multi-round manual screening\n(accuracy verification)"]

    SCREEN --> FILE["data/THUOCL_*.txt\nword TAB df_value"]

    FILE --> GITHUB["Published on GitHub\nthunlp/THUOCL"]

    GITHUB -->|"ongoing update cycle"| COLLECT
```

Sources: [README.md:13-19](), [README.md:29-31]()

---

## Stage 1 — Candidate Collection

Raw word candidates are drawn from three types of sources, as described in [README.md:13]():

| Source type | Description |
|---|---|
| **Social tags** | Tags applied by users on mainstream Chinese websites (e.g., tech forums, news portals) |
| **Search hot words** | Terms appearing as trending or high-frequency queries on major search engines |
| **Input method lexicons** | Vocabulary lists bundled with Chinese input method editors (IMEs), which are typically maintained by large Chinese technology companies |

These sources are chosen because they reflect current, domain-relevant natural language use rather than purely formal or curated vocabulary lists. No single authoritative source list is cited; the diversity of sources is intentional to maximize coverage.

Sources: [README.md:13]()

---

## Stage 2 — DF Value Computation

Each candidate term is scored by computing its **Document Frequency (DF)** — the number of documents in the reference corpus in which the term appears. This is a simple presence-based count, not a weighted frequency.

The corpus used for scoring is selected based on domain relevance. The mapping is:

| Corpus | Size (documents) | Time period | Assigned domains |
|---|---|---|---|
| CSDN Blog | 3,785,976 | Jul 2014 – Jul 2016 | IT |
| Sina News | 8,421,097 | Jan 2008 – Nov 2016 | Finance, Idioms, Historical Figures, Poetry, Medical |
| Sogou Corpus | 729,008,561 | (not specified) | Place Names, Food, Law, Automotive, Animals |

The DF score attached to each entry in the final `.txt` file comes from this step. It allows downstream users to filter or weight entries by corpus prevalence.

Sources: [README.md:25-31]()

---

## Stage 3 — Manual Screening

After statistical scoring, each candidate list undergoes multiple rounds of human review ([README.md:17]()). The goal is to remove:

- Terms that are not genuinely domain-specific
- Noise introduced by IME lexicons or trending-but-ephemeral search terms
- Duplicates or misspellings

The README states this screening is performed to ensure 收录的准确性 — the accuracy of the entries that are accepted. The number of screening rounds is described as "multiple" (多轮) but is not quantified precisely.

Each lexicon credits specific named contributors, suggesting that human reviewers are domain-aware individuals assigned per-lexicon. For example, [README.md:41-42]() lists three contributors for the IT lexicon, and [README.md:104]() lists four contributors for the Food lexicon.

Sources: [README.md:17](), [README.md:41-42](), [README.md:104]()

---

## Stage 4 — Publication

The finalized lexicon is written to a plain-text file under `data/` and committed to the GitHub repository. Each file follows the format:

```
<Chinese term>\t<DF integer>
```

**Figure 2 — From Pipeline Output to Repository File**

```mermaid
flowchart LR
    subgraph "Pipeline output"
        ENTRY["Screened term\n+ DF value"]
    end

    subgraph "data/"
        IT["THUOCL_IT.txt"]
        CAI["THUOCL_caijing.txt"]
        CHE["THUOCL_chengyu.txt"]
        DIM["THUOCL_diming.txt"]
        LIS["THUOCL_lishimingren.txt"]
        POE["THUOCL_poem.txt"]
        MED["THUOCL_medical.txt"]
        FOO["THUOCL_food.txt"]
        LAW["THUOCL_law.txt"]
        CAR["THUOCL_car.txt"]
        ANI["THUOCL_animal.txt"]
    end

    ENTRY -->|"one line per term"| IT & CAI & CHE & DIM & LIS & POE & MED & FOO & LAW & CAR & ANI
```

Each file has a recorded update date, as listed in the README. File sizes vary considerably by domain:

| File | Entries | Last updated |
|---|---|---|
| `THUOCL_diming.txt` | 44,805 | 2017-06-01 |
| `THUOCL_medical.txt` | 18,749 | 2017-01-20 |
| `THUOCL_animal.txt` | 17,287 | 2017-06-01 |
| `THUOCL_IT.txt` | 16,000 | 2016-12-24 |
| `THUOCL_poem.txt` | 13,703 | 2017-01-20 |
| `THUOCL_lishimingren.txt` | 13,658 | 2016-12-24 |
| `THUOCL_law.txt` | 9,896 | 2017-04-28 |
| `THUOCL_food.txt` | 8,974 | 2017-04-20 |
| `THUOCL_chengyu.txt` | 8,519 | 2016-12-24 |
| `THUOCL_caijing.txt` | 3,830 | 2016-12-24 |
| `THUOCL_car.txt` | 1,752 | 2017-05-15 |

Sources: [README.md:35-133]()

---

## Stage 5 — Ongoing Update Cycle

THUOCL is described as an open, evolving resource ([README.md:18-19]()):

- Existing lexicons are updated as new data becomes available.
- New domain categories will be added over time.
- External contributors are invited to participate (contact: `thunlp@gmail.com`).

The update cycle feeds back into Stage 1: new candidate terms are collected, scored, screened, and committed as revisions to existing files or as entirely new `THUOCL_*.txt` files.

**Figure 3 — Contributor and Update Flow**

```mermaid
flowchart TD
    EXT["External contributors\nthunlp@gmail.com"]
    TEAM["Core team\n(Tsinghua NLP Lab)"]

    EXT -->|"new domain proposals\nor corrections"| REVIEW["Review and integration"]
    TEAM --> REVIEW

    REVIEW --> NEWTERMS["New/revised term candidates"]
    NEWTERMS --> SCREEN["Manual screening"]
    SCREEN --> COMMIT["Commit to data/THUOCL_*.txt"]
    COMMIT --> GITHUB["GitHub: thunlp/THUOCL"]
```

Sources: [README.md:18-19](), [README.md:137]()

---

# Page: Lexicon Domains

# Lexicon Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page summarizes all eleven domain-specific lexicons included in THUOCL, providing a consolidated reference for entry counts, source corpora, file locations, and example terms. It covers the scope and rationale of the domain breakdown.

For details on the file format shared by all lexicons, see [Lexicon File Format](#1.1). For the corpora used to compute DF values, see [Source Corpora](#1.2). For integration with the THULAC segmenter, see [Integration with THULAC](#3).

---

## Domain Reference Table

The following table lists every lexicon in the `data/` directory with its key attributes.

| Domain | File | Entries | Corpus | Last Updated |
|---|---|---|---|---|
| IT | `data/THUOCL_IT.txt` | 16,000 | CSDN Blog | 2016-12-24 |
| Finance | `data/THUOCL_caijing.txt` | 3,830 | Sina News | 2016-12-24 |
| Idioms | `data/THUOCL_chengyu.txt` | 8,519 | Sina News | 2016-12-24 |
| Place Names | `data/THUOCL_diming.txt` | 44,805 | Sogou | 2017-06-01 |
| Historical Figures | `data/THUOCL_lishimingren.txt` | 13,658 | Sina News | 2016-12-24 |
| Poetry | `data/THUOCL_poem.txt` | 13,703 | Sina News | 2017-01-20 |
| Medical | `data/THUOCL_medical.txt` | 18,749 | Sina News | 2017-01-20 |
| Food | `data/THUOCL_food.txt` | 8,974 | Sogou | 2017-04-20 |
| Law | `data/THUOCL_law.txt` | 9,896 | Sogou | 2017-04-28 |
| Automotive | `data/THUOCL_car.txt` | 1,752 | Sogou | 2017-05-15 |
| Animals | `data/THUOCL_animal.txt` | 17,287 | Sogou | 2017-06-01 |

Sources: [README.md:33-132]()

---

## Domain Size Distribution

**Diagram: Entry Count by Lexicon File**

```mermaid
bar
    title "Entry Count per Lexicon File"
    x-axis ["THUOCL_IT.txt", "THUOCL_caijing.txt", "THUOCL_chengyu.txt", "THUOCL_diming.txt", "THUOCL_lishimingren.txt", "THUOCL_poem.txt", "THUOCL_medical.txt", "THUOCL_food.txt", "THUOCL_law.txt", "THUOCL_car.txt", "THUOCL_animal.txt"]
    y-axis "Entry Count" 0 --> 50000
    bar [16000, 3830, 8519, 44805, 13658, 13703, 18749, 8974, 9896, 1752, 17287]
```

Sources: [README.md:33-132]()

---

## Corpus-to-Domain Mapping

Each lexicon's DF values are computed against a corpus chosen to match that domain's typical publication context. The corpus assignment affects the magnitude and comparability of DF values between lexicons.

**Diagram: Corpus Assignment per Lexicon File**

```mermaid
graph LR
    CSDN["CSDN Blog\n3,785,976 docs\n2014.07–2016.07"]
    SINA["Sina News\n8,421,097 docs\n2008.01–2016.11"]
    SOGOU["Sogou Corpus\n729,008,561 docs"]

    CSDN --> IT["data/THUOCL_IT.txt\n16,000 entries"]

    SINA --> CAI["data/THUOCL_caijing.txt\n3,830 entries"]
    SINA --> CHE["data/THUOCL_chengyu.txt\n8,519 entries"]
    SINA --> LIS["data/THUOCL_lishimingren.txt\n13,658 entries"]
    SINA --> POE["data/THUOCL_poem.txt\n13,703 entries"]
    SINA --> MED["data/THUOCL_medical.txt\n18,749 entries"]

    SOGOU --> DIM["data/THUOCL_diming.txt\n44,805 entries"]
    SOGOU --> FOO["data/THUOCL_food.txt\n8,974 entries"]
    SOGOU --> LAW["data/THUOCL_law.txt\n9,896 entries"]
    SOGOU --> CAR["data/THUOCL_car.txt\n1,752 entries"]
    SOGOU --> ANI["data/THUOCL_animal.txt\n17,287 entries"]
```

Sources: [README.md:28-132]()

> **Note on DF comparability:** DF values within a single file are internally consistent, but values from files backed by different corpora are not directly comparable in magnitude. `THUOCL_IT.txt` DF values come from a 3.8M-document corpus, while `THUOCL_diming.txt` DF values come from a 729M-document corpus — roughly 193× larger.

---

## Domain Summaries

Each domain below maps to a dedicated child page. The table below provides example terms drawn from the README for quick orientation.

**Diagram: Domain, File, and Example Terms**

```mermaid
graph TD
    DATA["data/"]

    DATA --> IT["THUOCL_IT.txt"]
    DATA --> CAI["THUOCL_caijing.txt"]
    DATA --> CHE["THUOCL_chengyu.txt"]
    DATA --> DIM["THUOCL_diming.txt"]
    DATA --> LIS["THUOCL_lishimingren.txt"]
    DATA --> POE["THUOCL_poem.txt"]
    DATA --> MED["THUOCL_medical.txt"]
    DATA --> FOO["THUOCL_food.txt"]
    DATA --> LAW["THUOCL_law.txt"]
    DATA --> CAR["THUOCL_car.txt"]
    DATA --> ANI["THUOCL_animal.txt"]

    IT --> IT_EX["e.g. 文件备份, C++编程, 虚拟地址"]
    CAI --> CAI_EX["e.g. 全面收购, 调整方案, 差价"]
    CHE --> CHE_EX["e.g. 故作高深, 因地制宜, 用之不竭"]
    DIM --> DIM_EX["e.g. 浙江, 澳大利亚, 珠穆朗玛峰"]
    LIS --> LIS_EX["e.g. 诸葛亮, 陆游, 孙权"]
    POE --> POE_EX["e.g. 更上一层楼, 路漫漫其修远兮"]
    MED --> MED_EX["e.g. 充血, 皮疹, 冬虫夏草"]
    FOO --> FOO_EX["e.g. 土豆, 火锅, 意大利面"]
    LAW --> LAW_EX["e.g. 版权, 有限责任公司"]
    CAR --> CAR_EX["e.g. 轿车, 车展, 前挡风玻璃"]
    ANI --> ANI_EX["e.g. 信鸽, 梅花鹿, 斑尾林鸽"]
```

Sources: [README.md:35-132]()

| Domain | File | Sample Terms | Detail Page |
|---|---|---|---|
| IT | `THUOCL_IT.txt` | 文件备份, 虚拟地址, C++编程 | [IT Lexicon](#2.1) |
| Finance | `THUOCL_caijing.txt` | 全面收购, 调整方案, 差价 | [Finance Lexicon](#2.2) |
| Idioms | `THUOCL_chengyu.txt` | 故作高深, 因地制宜, 求贤若渴 | [Idioms Lexicon](#2.3) |
| Place Names | `THUOCL_diming.txt` | 浙江, 澳大利亚, 珠穆朗玛峰 | [Place Names Lexicon](#2.4) |
| Historical Figures | `THUOCL_lishimingren.txt` | 诸葛亮, 陆游, 张伯伦 | [Historical Figures Lexicon](#2.5) |
| Poetry | `THUOCL_poem.txt` | 更上一层楼, 路漫漫其修远兮 | [Poetry Lexicon](#2.6) |
| Medical | `THUOCL_medical.txt` | 充血, 皮疹, 冬虫夏草 | [Medical Lexicon](#2.7) |
| Food | `THUOCL_food.txt` | 土豆, 火锅, 意大利面 | [Food Lexicon](#2.8) |
| Law | `THUOCL_law.txt` | 版权, 有限责任公司 | [Law Lexicon](#2.9) |
| Automotive | `THUOCL_car.txt` | 轿车, 车展, 前挡风玻璃 | [Automotive Lexicon](#2.10) |
| Animals | `THUOCL_animal.txt` | 信鸽, 梅花鹿, 斑尾林鸽 | [Animals Lexicon](#2.11) |

Sources: [README.md:35-132]()

---

## Rationale for Domain Selection

The eleven domains were selected to cover vocabulary clusters that are most commonly underserved by general-purpose Chinese word segmenters. Several considerations drove the choices:

- **High term density in specific corpora.** IT jargon is dense in CSDN blogs; medical terminology appears heavily in news but with distinct vocabulary not covered by general lexicons.
- **Proper noun coverage.** Place names (`THUOCL_diming.txt`, 44,805 entries — the largest file) and historical figures (`THUOCL_lishimingren.txt`) are categories where standard segmenters frequently err.
- **Classical and literary language.** Idioms (`THUOCL_chengyu.txt`) and poetry phrases (`THUOCL_poem.txt`) use multi-character fixed expressions that behave differently from standard compound words.
- **Ongoing expansion.** The README explicitly states the collection is open to new categories. See [Contributing and License](#4) for details.

Sources: [README.md:11-21](), [README.md:134-137]()

---

# Page: IT Lexicon

# IT Lexicon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/THUOCL_IT.txt](data/THUOCL_IT.txt)

</details>



This page documents the IT domain lexicon file (`data/THUOCL_IT.txt`) — its contents, format, source corpus, and intended use. For a general explanation of the file format shared by all lexicons, see [1.1](#1.1). For an overview of all eleven lexicons, see [2](#2). For instructions on integrating this file into a word segmentation workflow, see [3](#3).

---

## Summary

| Property | Value |
|---|---|
| File | `data/THUOCL_IT.txt` |
| Domain | Information Technology |
| Entry count | 16,000 |
| Source corpus | CSDN Blog |
| Corpus time range | July 2014 – July 2016 |
| Corpus document count | 3,785,976 |
| Last updated | 2016-12-24 |
| Contributors | 马云山 (Yunshan Ma), 韩世依 (Shiyi Han), 张钰晖 (Yuhui Zhang) |

Sources: [README.md:35-42]()

---

## File Location and Structure

The IT lexicon is stored at `data/THUOCL_IT.txt`. Like every other file in the `data/` directory, it uses a flat, two-field, tab-delimited format with no header row. Each line encodes one term and its document frequency (DF) value from the CSDN Blog corpus.

**File: `data/THUOCL_IT.txt` — line format:**

```
<Chinese term>\t<DF integer>
```

**Example lines (illustrative):**

| Chinese term | DF value |
|---|---|
| 文件备份 | (integer) |
| 虚拟地址 | (integer) |
| C++编程 | (integer) |
| 事务调度 | (integer) |
| 强连通缩点 | (integer) |

The DF value counts the number of documents in the CSDN Blog corpus in which the term appears. Higher DF values indicate more frequently occurring terms across the corpus.

Sources: [README.md:25-26](), [README.md:36-38]()

---

## Position in the Repository

**Diagram: IT Lexicon in repository layout**

```mermaid
graph TD
    REPO["github.com/thunlp/THUOCL"]
    DATA["data/"]
    IT["data/THUOCL_IT.txt\n16,000 entries"]
    OTHER["data/THUOCL_*.txt\n(10 other domain files)"]

    REPO --> DATA
    DATA --> IT
    DATA --> OTHER

    IT --> CORP["CSDN Blog corpus\n3,785,976 docs\nJul 2014 - Jul 2016"]
    IT --> USE["Supplementary vocabulary\nfor THULAC segmenter"]
```

Sources: [README.md:35-42]()

---

## Source Corpus: CSDN Blog

The IT lexicon is the **only** THUOCL lexicon whose DF values were computed against the CSDN Blog corpus. All other lexicons use either Sina News or the Sogou Corpus. This corpus selection reflects a deliberate domain match: CSDN is a major Chinese developer community platform, making its blog content highly representative of professional Chinese-language IT writing.

| Corpus | Documents | Period | Used by |
|---|---|---|---|
| CSDN Blog | 3,785,976 | Jul 2014 – Jul 2016 | `THUOCL_IT.txt` only |
| Sina News | 8,421,097 | Jan 2008 – Nov 2016 | 5 other lexicons |
| Sogou Corpus | 729,008,561 | — | 5 other lexicons |

The CSDN corpus is the smallest of the three, but it is the most domain-concentrated, which makes DF values within it more discriminative for IT-specific vocabulary.

Sources: [README.md:29-31](), [README.md:39]()

---

## Term Categories

The README lists sample terms that illustrate the range of concepts covered. The lexicon spans multiple sub-domains of computing and software engineering.

**Diagram: IT lexicon `data/THUOCL_IT.txt` term category mapping**

```mermaid
graph LR
    FILE["data/THUOCL_IT.txt\n16,000 entries"]

    FILE --> SYS["Systems / OS concepts\ne.g. 虚拟地址, 文件备份"]
    FILE --> PROG["Programming / algorithms\ne.g. C++编程, 强连通缩点, 事务调度"]
    FILE --> NET["Networking / infrastructure"]
    FILE --> SW["Software engineering\nterminology"]
```

Representative sample terms from [README.md:37]():

| Sample term | Approximate meaning |
|---|---|
| 文件备份 | file backup |
| 虚拟地址 | virtual address |
| C++编程 | C++ programming |
| 事务调度 | transaction scheduling |
| 强连通缩点 | strongly connected component contraction |

These examples span operating system concepts, programming language terms, algorithmic graph theory, and database/systems concepts — indicating broad coverage across computing sub-disciplines.

Sources: [README.md:36-42]()

---

## Production Pipeline for This Lexicon

The IT lexicon was produced by the same general pipeline described in [1.3](#1.3), with CSDN Blog as the corpus at the DF-computation stage.

**Diagram: IT lexicon production pipeline referencing `data/THUOCL_IT.txt`**

```mermaid
flowchart TD
    S1["Social tags from mainstream tech sites"]
    S2["Search hot words\n(IT-related queries)"]
    S3["Input method lexicons\n(IT vocabulary)"]

    S1 & S2 & S3 --> COLL["Candidate word collection"]
    COLL --> DF["DF calculation\nagainst CSDN Blog corpus\n3,785,976 docs\nJul 2014 - Jul 2016"]
    DF --> SCREEN["Multi-round manual screening\nby 马云山, 韩世依, 张钰晖"]
    SCREEN --> OUT["data/THUOCL_IT.txt\n16,000 entries\nword TAB df_value"]
    OUT --> GH["Published on GitHub\n2016-12-24"]
    GH -->|"ongoing update cycle"| COLL
```

Sources: [README.md:13-19](), [README.md:35-42]()

---

## Parsing the File

To consume `data/THUOCL_IT.txt`, split each line on the tab character (`\t`) and parse the second field as an integer. The file is UTF-8 encoded with no header row.

Pseudocode pattern:

```
for line in open("data/THUOCL_IT.txt", encoding="utf-8"):
    term, df = line.rstrip("\n").split("\t")
    df = int(df)
```

The DF value can be used to filter terms by frequency — for example, discarding terms that appeared in fewer than a threshold number of documents. For full format details, see [1.1](#1.1).

Sources: [README.md:25-26]()

---

## Download

The file is available directly from the repository at:

`data/THUOCL_IT.txt`

[README.md:42]()

---

# Page: Finance Lexicon

# Finance Lexicon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/THUOCL_caijing.txt](data/THUOCL_caijing.txt)

</details>



This page documents `data/THUOCL_caijing.txt`, the finance and economics domain lexicon in THUOCL. It covers the file's entry count, source corpus, semantic categories, and DF value characteristics.

For the tab-delimited file format shared by all THUOCL lexicons, see [1.1](#1.1). For the Sina News corpus used to compute DF values in this file, see [1.2](#1.2). For the full comparison table of all eleven domain lexicons, see [2](#2).

---

## Properties

| Property | Value |
|---|---|
| File | `data/THUOCL_caijing.txt` |
| Entry count | 3,830 |
| Source corpus | Sina News (新浪新闻) |
| Corpus period | Jan 2008 – Nov 2016 |
| Corpus size | 8,421,097 documents |
| Last updated | 2016-12-24 |
| Contributors | 韩世依, 张钰晖, 马云山 |

Sources: [README.md:44-51]()

---

## File Structure

Each line in `data/THUOCL_caijing.txt` is a tab-delimited pair: a Chinese term followed by its integer document frequency (DF) value. There is no header row. The file ends with a blank line after the final entry.

Representative lines spanning the DF range:

| Line | Term | DF Value | Notes |
|---|---|---|---|
| 1 | `发展` | 1,934,814 | highest DF in file |
| 45 | `金融` | 387,290 | core domain term |
| 48 | `银行` | 379,949 | banking |
| 255 | `股票` | 57,149 | equities |
| 382 | `债券` | 32,695 | bonds |
| 483 | `期货` | 21,635 | futures |
| 971 | `期权` | 3,338 | options |
| 3,830 | `资本运作` | 1 | lowest DF in file |

Sources: [data/THUOCL_caijing.txt:1-5](), [data/THUOCL_caijing.txt:45](), [data/THUOCL_caijing.txt:48](), [data/THUOCL_caijing.txt:255](), [data/THUOCL_caijing.txt:382](), [data/THUOCL_caijing.txt:483](), [data/THUOCL_caijing.txt:3828-3830]()

---

## Semantic Categories

The 3,830 entries in `THUOCL_caijing.txt` span seven identifiable semantic groups. The sample terms and DF values below are drawn directly from the file.

### Regulatory Bodies and Government Institutions

Terms naming Chinese financial regulators, ministries, and state-linked bodies.

| Term | DF Value | Translation |
|---|---|---|
| `国务院` | 401,496 | State Council |
| `财政部` | 74,243 | Ministry of Finance |
| `发改委` | 51,662 | NDRC |
| `央行` | 48,921 | Central bank (PBoC) |
| `工商局` | 46,251 | SAIC |
| `证监会` | 22,393 | CSRC |
| `银监会` | 12,620 | CBRC |
| `税务局` | 9,780 | Tax bureau |
| `保监会` | 5,443 | CIRC |
| `国家外汇管理局` | 3,167 | SAFE |

Sources: [data/THUOCL_caijing.txt:43](), [data/THUOCL_caijing.txt:223](), [data/THUOCL_caijing.txt:275](), [data/THUOCL_caijing.txt:292](), [data/THUOCL_caijing.txt:303](), [data/THUOCL_caijing.txt:473](), [data/THUOCL_caijing.txt:613](), [data/THUOCL_caijing.txt:834](), [data/THUOCL_caijing.txt:991]()

### Market and Trading Terms

Terms describing securities market activity, price movements, and trading behavior.

| Term | DF Value | Translation |
|---|---|---|
| `市场` | 1,053,266 | market |
| `交易` | 258,370 | transaction / trading |
| `上涨` | 180,105 | price rise |
| `下跌` | 66,515 | price decline |
| `涨幅` | 66,023 | gain / increase |
| `板块` | 66,615 | market sector |
| `成交量` | 28,913 | trading volume |
| `大盘` | 17,275 | broad market / index |
| `牛市` | 5,832 | bull market |
| `熊市` | 2,243 | bear market |

Sources: [data/THUOCL_caijing.txt:8](), [data/THUOCL_caijing.txt:79](), [data/THUOCL_caijing.txt:111](), [data/THUOCL_caijing.txt:235](), [data/THUOCL_caijing.txt:238-239](), [data/THUOCL_caijing.txt:412](), [data/THUOCL_caijing.txt:540](), [data/THUOCL_caijing.txt:814](), [data/THUOCL_caijing.txt:1078]()

### Financial Instruments

Terms for specific financial products and contracts.

| Term | DF Value | Translation |
|---|---|---|
| `证券` | 76,141 | securities |
| `股票` | 57,149 | stocks / shares |
| `理财` | 149,719 | wealth management products |
| `债券` | 32,695 | bonds |
| `期货` | 21,635 | futures |
| `票据` | 21,637 | bills / notes |
| `期权` | 3,338 | options |
| `汇票` | 2,464 | draft / bill of exchange |
| `信用证` | 1,162 | letter of credit |

Sources: [data/THUOCL_caijing.txt:125](), [data/THUOCL_caijing.txt:214](), [data/THUOCL_caijing.txt:255](), [data/THUOCL_caijing.txt:382](), [data/THUOCL_caijing.txt:481](), [data/THUOCL_caijing.txt:483](), [data/THUOCL_caijing.txt:971](), [data/THUOCL_caijing.txt:1050](), [data/THUOCL_caijing.txt:1230]()

### Currencies and Foreign Exchange

| Term | DF Value | Translation |
|---|---|---|
| `美元` | 309,822 | US dollar |
| `欧元` | 51,614 | Euro |
| `英镑` | 29,915 | British pound |
| `日元` | 28,792 | Japanese yen |
| `港元` | 17,665 | Hong Kong dollar |
| `汇率` | 30,539 | exchange rate |
| `外汇` | 26,022 | foreign exchange |
| `升值` | 25,183 | currency appreciation |
| `贬值` | 19,771 | currency depreciation |
| `澳元` | 7,393 | Australian dollar |

Sources: [data/THUOCL_caijing.txt:64](), [data/THUOCL_caijing.txt:277](), [data/THUOCL_caijing.txt:400](), [data/THUOCL_caijing.txt:408](), [data/THUOCL_caijing.txt:413](), [data/THUOCL_caijing.txt:432](), [data/THUOCL_caijing.txt:444](), [data/THUOCL_caijing.txt:497](), [data/THUOCL_caijing.txt:532](), [data/THUOCL_caijing.txt:744]()

### Macroeconomic Concepts

| Term | DF Value | Translation |
|---|---|---|
| `利率` | 53,477 | interest rate |
| `宏观调控` | 25,619 | macroeconomic regulation |
| `失业率` | 25,782 | unemployment rate |
| `国民经济` | 42,025 | national economy |
| `通货膨胀` | 12,930 | inflation |
| `财政赤字` | 5,934 | fiscal deficit |
| `国民收入` | 5,272 | national income |
| `通胀率` | 3,934 | inflation rate |
| `通货紧缩` | 1,341 | deflation |

Sources: [data/THUOCL_caijing.txt:265](), [data/THUOCL_caijing.txt:321](), [data/THUOCL_caijing.txt:435](), [data/THUOCL_caijing.txt:440](), [data/THUOCL_caijing.txt:541](), [data/THUOCL_caijing.txt:606](), [data/THUOCL_caijing.txt:808](), [data/THUOCL_caijing.txt:844](), [data/THUOCL_caijing.txt:929](), [data/THUOCL_caijing.txt:1200]()

### Banking and Lending

| Term | DF Value | Translation |
|---|---|---|
| `银行` | 379,949 | bank |
| `贷款` | 157,760 | loan |
| `资产` | 152,477 | assets |
| `理财` | 149,719 | financial management |
| `存款` | 61,000 | deposit |
| `信贷` | 48,283 | credit |
| `银行卡` | 48,277 | bank card |
| `信用卡` | 30,305 | credit card |
| `利息` | 42,302 | interest |
| `储蓄` | 18,268 | savings |
| `加息` | 10,293 | interest rate hike |

Sources: [data/THUOCL_caijing.txt:48](), [data/THUOCL_caijing.txt:121](), [data/THUOCL_caijing.txt:122](), [data/THUOCL_caijing.txt:248](), [data/THUOCL_caijing.txt:296-297](), [data/THUOCL_caijing.txt:319](), [data/THUOCL_caijing.txt:403](), [data/THUOCL_caijing.txt:521](), [data/THUOCL_caijing.txt:657]()

### Corporate Finance

| Term | DF Value | Translation |
|---|---|---|
| `融资` | 121,957 | financing |
| `上市` | 164,509 | IPO / listing |
| `资本` | 164,069 | capital |
| `收购` | 80,160 | acquisition |
| `股东` | 50,247 | shareholder |
| `董事会` | 23,269 | board of directors |
| `负债` | 17,374 | liabilities |
| `净利润` | 13,024 | net profit |
| `资产负债表` | 2,516 | balance sheet |

Sources: [data/THUOCL_caijing.txt:119-120](), [data/THUOCL_caijing.txt:154](), [data/THUOCL_caijing.txt:206](), [data/THUOCL_caijing.txt:287](), [data/THUOCL_caijing.txt:463](), [data/THUOCL_caijing.txt:538](), [data/THUOCL_caijing.txt:604](), [data/THUOCL_caijing.txt:1047]()

---

## DF Value Distribution

`THUOCL_caijing.txt` spans a DF range of approximately six orders of magnitude. Very high-DF terms (>100,000) tend to be broad economic vocabulary that appears across all news genres; low-DF terms (<100) tend to be highly domain-specific instruments, niche company names, or specialist jargon.

| DF Range | Example Terms from File |
|---|---|
| > 1,000,000 | `发展` (1,934,814), `部门` (1,709,250), `政府` (1,617,499) |
| 100,000 – 1,000,000 | `经济`, `市场`, `银行`, `融资`, `上市` |
| 10,000 – 100,000 | `股票`, `证券`, `利率`, `外汇`, `贷款` |
| 1,000 – 10,000 | `债券`, `期货`, `通货膨胀`, `牛市`, `加息` |
| 100 – 1,000 | `期权`, `市盈率`, `精算师`, `高息揽存` |
| 1 – 99 | `资本运作`, `资产负债表`, `通货紧缩`, specific company tickers |

Sources: [data/THUOCL_caijing.txt:1-3830]()

---

## Diagrams

**Diagram 1: Semantic categories mapped to entries in `THUOCL_caijing.txt`**

```mermaid
graph TD
    FILE["data/THUOCL_caijing.txt\n(3,830 entries, tab-delimited)"]

    FILE --> REG["Regulatory Bodies"]
    FILE --> MKT["Market & Trading"]
    FILE --> INS["Financial Instruments"]
    FILE --> FX["Currencies & Forex"]
    FILE --> MAC["Macroeconomics"]
    FILE --> BNK["Banking & Lending"]
    FILE --> CORP["Corporate Finance"]

    REG --> r1["国务院 : 401496"]
    REG --> r2["证监会 : 22393"]
    REG --> r3["央行 : 48921"]

    MKT --> m1["市场 : 1053266"]
    MKT --> m2["牛市 : 5832"]
    MKT --> m3["成交量 : 28913"]

    INS --> i1["股票 : 57149"]
    INS --> i2["债券 : 32695"]
    INS --> i3["期货 : 21635"]

    FX --> x1["美元 : 309822"]
    FX --> x2["汇率 : 30539"]
    FX --> x3["贬值 : 19771"]

    MAC --> a1["通货膨胀 : 12930"]
    MAC --> a2["利率 : 53477"]
    MAC --> a3["失业率 : 25782"]

    BNK --> b1["银行 : 379949"]
    BNK --> b2["贷款 : 157760"]
    BNK --> b3["信用卡 : 30305"]

    CORP --> c1["融资 : 121957"]
    CORP --> c2["上市 : 164509"]
    CORP --> c3["资产负债表 : 2516"]
```

Sources: [data/THUOCL_caijing.txt:1-3830](), [README.md:44-51]()

---

**Diagram 2: Corpus-to-file pipeline for `THUOCL_caijing.txt`**

```mermaid
flowchart LR
    SN["Sina News Corpus\n(新浪新闻)\nJan 2008 to Nov 2016\n8421097 documents"]

    SN --> DF["DF value computation\nper candidate term"]

    DF --> HIGH["High-DF output\n发展: 1934814\n政府: 1617499\n银行: 379949"]
    DF --> MID["Mid-DF output\n股票: 57149\n债券: 32695\n期货: 21635"]
    DF --> LOW["Low-DF output\n期权: 3338\n资本运作: 1"]

    HIGH & MID & LOW --> SCR["Multi-round manual screening\n(domain relevance filter)"]

    SCR --> OUT["data/THUOCL_caijing.txt\n3830 entries\nword TAB df-value"]
```

Sources: [README.md:28-31](), [README.md:44-51](), [data/THUOCL_caijing.txt:1](), [data/THUOCL_caijing.txt:255](), [data/THUOCL_caijing.txt:382](), [data/THUOCL_caijing.txt:3830]()

---

**Diagram 3: Position of `THUOCL_caijing.txt` among Sina News-sourced lexicons by entry count**

```mermaid
graph LR
    SN["Sina News Corpus\n8421097 docs"]

    SN --> MED["THUOCL_medical.txt\n18749 entries"]
    SN --> POE["THUOCL_poem.txt\n13703 entries"]
    SN --> LIS["THUOCL_lishimingren.txt\n13658 entries"]
    SN --> CHE["THUOCL_chengyu.txt\n8519 entries"]
    SN --> CAI["THUOCL_caijing.txt\n3830 entries\n(smallest of Sina News group)"]
```

Sources: [README.md:36-87]()

---

## Obtaining the File

The file is stored in the repository at `data/THUOCL_caijing.txt`. The README points to:

```
https://github.com/thunlp/THUOCL/blob/master/data/THUOCL_caijing.txt
```

Sources: [README.md:51]()

---

## Usage Notes

- `THUOCL_caijing.txt` is the **smallest** of the five Sina News-sourced lexicons (3,830 entries vs. 18,749 for `THUOCL_medical.txt`).
- It is the **second smallest** lexicon overall; only `THUOCL_car.txt` (1,752 entries) is smaller.
- DF values come from a general news corpus (Sina News) that covers all topics. Finance terms that also appear heavily in political or social news will carry elevated DF values that may not reflect usage within strictly financial text.
- The lexicon is intended to be loaded as supplementary vocabulary into the THULAC segmenter to improve tokenization of Chinese finance and economics documents. See [3](#3) for integration details.

Sources: [README.md:21](), [README.md:44-51]()

---

# Page: Idioms Lexicon

# Idioms Lexicon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/THUOCL_chengyu.txt](data/THUOCL_chengyu.txt)

</details>



This page documents the Chinese idioms (成语, *chengyu*) lexicon: its file, entry count, source corpus, format, and intended use. For a full listing of all eleven domain lexicons and their comparative statistics, see [Lexicon Domains](#2). For details on how the tab-delimited file format works in general, see [Lexicon File Format](#1.1).

---

## Overview

The idioms lexicon covers Chinese *chengyu* — fixed, idiomatic expressions that appear frequently in formal writing, news media, and classical-influenced prose. It is the third-largest of the Sina News–backed lexicons in THUOCL.

| Property | Value |
|---|---|
| File | `data/THUOCL_chengyu.txt` |
| Entry count | 8,519 |
| Source corpus | Sina News (新浪新闻) |
| Corpus size | 8,421,097 documents |
| Corpus time range | January 2008 – November 2016 |
| Last updated | 2016-12-24 |
| Contributors | 韩世依 (Han Shiyi), 张钰晖 (Zhang Yuhui), 马云山 (Ma Yunshan) |

Sources: [README.md:53-60]()

---

## What Is a Chengyu?

A *chengyu* (成语) is a class of Chinese idiomatic phrase with the following structural properties:

- **Fixed length**: almost always exactly four Chinese characters
- **Non-compositional meaning**: the phrase meaning cannot be reliably derived by reading each character independently
- **Classical origin**: most chengyu trace back to historical events, classical literature, or ancient fables
- **Formal register**: they appear frequently in news, essays, and literary writing — exactly the register covered by the Sina News source corpus

Because chengyu are multi-character units with fixed forms, a general-purpose segmenter that lacks a chengyu vocabulary may incorrectly split them into unintended sub-word tokens. This lexicon addresses that problem directly.

---

## Sample Entries

The following are representative entries drawn from the lexicon, as listed in the README:

| Chengyu | Literal gloss | Idiomatic meaning |
|---|---|---|
| 故作高深 | deliberately-act-profound | to feign profundity |
| 有理有据 | have-reason-have-basis | well-reasoned and evidence-backed |
| 用之不竭 | use-it-not-exhausted | inexhaustible |
| 人微言轻 | person-minor-word-light | a person of low standing carries little weight |
| 因地制宜 | according-to-place-control-fitting | adapt measures to local conditions |
| 求贤若渴 | seek-talent-like-thirsty | to eagerly seek talented people |

Sources: [README.md:55-56]()

---

## File Format

`THUOCL_chengyu.txt` uses the same two-field tab-delimited format as every other THUOCL lexicon file.

**File path:** `data/THUOCL_chengyu.txt`

Each line contains:

```
<chengyu>\t<df_value>
```

- `<chengyu>` — the Chinese idiomatic expression (UTF-8)
- `<df_value>` — an integer Document Frequency: the number of documents in the Sina News corpus in which this term appears

**Example lines (illustrative):**

```
因地制宜	45231
求贤若渴	28904
用之不竭	12760
```

The DF value reflects how commonly each chengyu appears across 8.4 million Sina News articles, giving users a quantitative basis for filtering entries by frequency of real-world usage.

---

## Corpus Relationship

**Diagram: Corpus-to-file mapping for the chengyu lexicon**

```mermaid
flowchart LR
    SINA["Sina News Corpus\n2008.01 – 2016.11\n8,421,097 documents"]
    CHENGYU["data/THUOCL_chengyu.txt\n8,519 entries"]
    SINA -->|"DF value computation"| CHENGYU
```

Sources: [README.md:27-31](), [README.md:53-60]()

The Sina News corpus was selected as the DF source because news text in Chinese makes heavy use of chengyu, particularly in headlines, opinion pieces, and formal reporting. This makes the DF values directly meaningful for news-domain NLP tasks.

---

## Production Pipeline

**Diagram: How `THUOCL_chengyu.txt` was produced**

```mermaid
flowchart TD
    S1["Social tags\n(mainstream websites)"]
    S2["Search hot words"]
    S3["Input method lexicons"]

    S1 & S2 & S3 --> COLLECT["Candidate chengyu collection"]

    COLLECT --> DF["DF calculation\nagainst Sina News corpus\n(8,421,097 docs)"]

    DF --> SCREEN["Multi-round manual screening\nby Han Shiyi, Zhang Yuhui, Ma Yunshan"]

    SCREEN --> FILE["data/THUOCL_chengyu.txt\n8,519 entries\nword TAB df_value"]

    FILE --> GH["Published on GitHub\n(2016-12-24)"]

    GH -->|"ongoing update cycle"| COLLECT
```

Sources: [README.md:13-19](), [README.md:53-60]()

---

## Relation to Word Segmentation

Because chengyu are multi-character strings that do not decompose meaningfully at the character level, they are a well-known challenge for Chinese word segmenters. Loading `THUOCL_chengyu.txt` as supplementary vocabulary into a segmenter like THULAC ensures that the segmenter recognizes each chengyu as a single token rather than splitting it.

**Diagram: Role of `THUOCL_chengyu.txt` in a segmentation pipeline**

```mermaid
flowchart LR
    subgraph THUOCL["THUOCL"]
        FILE["data/THUOCL_chengyu.txt"]
    end

    subgraph THULAC["THULAC toolkit"]
        SEG["Chinese word segmenter"]
    end

    TEXT["Raw Chinese text\ne.g. 领导因地制宜地解决了问题"]
    OUT["Segmented output\n领导 / 因地制宜 / 地 / 解决 / 了 / 问题"]

    FILE -->|"loaded as supplementary vocabulary"| SEG
    TEXT --> SEG
    SEG --> OUT
```

Sources: [README.md:21]()

Without this lexicon loaded, a segmenter may tokenize 因地制宜 as 因 / 地制 / 宜 or similar incorrect splits. The DF values can also be used to filter which entries are loaded — for example, keeping only chengyu with DF above a threshold to restrict to commonly attested expressions.

For full guidance on integrating any THUOCL file with THULAC, see [Integration with THULAC](#3).

---

## Statistics at a Glance

The table below places `THUOCL_chengyu.txt` in context among the Sina News–backed lexicons:

| File | Domain | Entry Count | Corpus |
|---|---|---|---|
| `THUOCL_caijing.txt` | Finance | 3,830 | Sina News |
| **`THUOCL_chengyu.txt`** | **Idioms** | **8,519** | **Sina News** |
| `THUOCL_lishimingren.txt` | Historical Figures | 13,658 | Sina News |
| `THUOCL_poem.txt` | Poetry | 13,703 | Sina News |
| `THUOCL_medical.txt` | Medicine | 18,749 | Sina News |

Sources: [README.md:44-96]()

---

# Page: Place Names Lexicon

# Place Names Lexicon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/THUOCL_diming.txt](data/THUOCL_diming.txt)

</details>



This page documents the geographical place names lexicon (`THUOCL_diming.txt`), including its size, entry format, source corpus, and representative content. This is the largest lexicon in the THUOCL collection. For a side-by-side comparison of all eleven domain lexicons, see [Lexicon Domains](#2). For details on how to load this file into a segmentation pipeline, see [Integration with THULAC](#3).

---

## Overview

| Property | Value |
|---|---|
| File | `data/THUOCL_diming.txt` |
| Entry count | 44,805 |
| Rank by size | Largest of all eleven THUOCL lexicons |
| Source corpus | Sogou Corpus |
| Corpus size | 729,008,561 documents |
| Last updated | 2017-06-01 |
| Contributors | 韩世依 (Shiyi Han), 张钰晖 (Yuhui Zhang), 马云山 (Yunshan Ma) |

Sources: [README.md:62-69]()

---

## Position Among All Lexicons

The place names lexicon is the largest file in the `data/` directory by entry count, nearly three times larger than the next closest lexicon (the medical lexicon at 18,749 entries). Its entry count reflects the breadth of named geographical entities — from provincial-level regions to township-level localities and international place names.

**Diagram: THUOCL_diming.txt size in context of all lexicon files**

```mermaid
bar
    title "Entry Counts by Lexicon File"
    "THUOCL_diming.txt" : 44805
    "THUOCL_animal.txt" : 17287
    "THUOCL_medical.txt" : 18749
    "THUOCL_IT.txt" : 16000
    "THUOCL_lishimingren.txt" : 13658
    "THUOCL_poem.txt" : 13703
    "THUOCL_law.txt" : 9896
    "THUOCL_food.txt" : 8974
    "THUOCL_chengyu.txt" : 8519
    "THUOCL_caijing.txt" : 3830
    "THUOCL_car.txt" : 1752
```

Sources: [README.md:33-133]()

---

## File Format

`data/THUOCL_diming.txt` follows the standard THUOCL format shared by all lexicon files. Each line contains one place name, a tab character, and an integer DF (Document Frequency) value. There is no header row and no metadata embedded in the file.

**Diagram: Line structure inside THUOCL_diming.txt**

```mermaid
flowchart LR
    subgraph "One line in data/THUOCL_diming.txt"
        direction LR
        TERM["Chinese place name\ne.g. 浙江"]
        TAB["TAB\n'\\t'"]
        DF["DF value\n(count of Sogou Corpus\ndocuments containing this term)"]
        TERM --> TAB --> DF
    end
```

Sources: [README.md:25-26]()

A sample of representative entries from the file, as listed in the README:

| Chinese Term | Romanization / Translation |
|---|---|
| 浙江 | Zhejiang (province) |
| 上海 | Shanghai (municipality) |
| 澳大利亚 | Australia (country) |
| 珠穆朗玛峰 | Mount Everest |
| 湘潭县 | Xiangtan County |
| 大甲镇 | Dajia Township |

This selection illustrates that the lexicon spans multiple geographic granularities: national-level entities, provincial regions, counties, and townships, as well as international place names.

Sources: [README.md:63-64]()

---

## Source Corpus

DF values in `THUOCL_diming.txt` were computed against the **Sogou Corpus**, the largest of the three corpora used across THUOCL. This corpus covers 729,008,561 documents with no stated time boundary, making it approximately 86 times larger than the Sina News corpus used for other lexicons.

**Diagram: Corpus-to-file mapping for Sogou-backed lexicons**

```mermaid
graph LR
    SOGOU["Sogou Corpus\n729,008,561 documents"]
    DIM["data/THUOCL_diming.txt\n44,805 place names"]
    FOO["data/THUOCL_food.txt\n8,974 entries"]
    LAW["data/THUOCL_law.txt\n9,896 entries"]
    CAR["data/THUOCL_car.txt\n1,752 entries"]
    ANI["data/THUOCL_animal.txt\n17,287 entries"]

    SOGOU --> DIM
    SOGOU --> FOO
    SOGOU --> LAW
    SOGOU --> CAR
    SOGOU --> ANI
```

Sources: [README.md:27-32](), [README.md:62-69]()

The Sogou Corpus was selected for this domain because geographically relevant terms appear at high frequency across general web text. A larger corpus produces more reliable and discriminative DF values for place names, which range from extremely common (省级地名, provincial names) to rare township and village designations.

For a complete description of all three corpora and their selection criteria, see [Source Corpora](#1.2).

---

## Entry Scope

The sample entries in the README confirm that `THUOCL_diming.txt` covers at least the following categories of geographical entities:

| Category | Example |
|---|---|
| Chinese province / municipality | 浙江, 上海 |
| International country | 澳大利亚 |
| Mountain / natural landmark | 珠穆朗玛峰 |
| County-level division | 湘潭县 |
| Township / town | 大甲镇 |

Because the lexicon was compiled from social tags, search hot words, and input method lexicons (see [Lexicon Production Pipeline](#1.3)), the coverage skews toward names that appear frequently in user-generated and news text, rather than exhaustive administrative enumerations.

Sources: [README.md:62-69](), [README.md:11-19]()

---

## Relationship to THULAC Integration

**Diagram: Data flow from THUOCL_diming.txt to segmentation output**

```mermaid
flowchart TD
    FILE["data/THUOCL_diming.txt\n44,805 place-name entries\ntab-delimited term + DF"]
    LOAD["Loaded as supplementary vocabulary\ninto THULAC segmenter\n(thulac.thunlp.org)"]
    INPUT["Raw Chinese text\ne.g. 他去了湘潭县参观珠穆朗玛峰展览"]
    OUTPUT["Tokenized output\nwith place names\nrecognized as single tokens"]

    FILE --> LOAD
    INPUT --> LOAD
    LOAD --> OUTPUT
```

Sources: [README.md:21-22]()

Without a domain lexicon, a general-purpose segmenter may split multi-character place names into incorrect sub-word fragments. Loading `THUOCL_diming.txt` as supplementary vocabulary allows the segmenter to treat recognized place names as single tokens. The DF values provide a frequency signal that can be used by the segmenter to rank competing segmentation hypotheses.

---

# Page: Historical Figures Lexicon

# Historical Figures Lexicon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/THUOCL_lishimingren.txt](data/THUOCL_lishimingren.txt)

</details>



This page documents `THUOCL_lishimingren.txt`, the historical figures domain lexicon in the THUOCL collection. It covers the file's entry count, source corpus, file format, and intended use for named entity recognition and word segmentation tasks involving proper names of historical persons.

For background on the shared file format and DF values, see [Lexicon File Format](#1.1). For an overview of all eleven domain lexicons, see [Lexicon Domains](#2). For how to load this file into the THULAC segmenter, see [Integration with THULAC](#3).

---

## Summary

| Property | Value |
|---|---|
| **File** | `data/THUOCL_lishimingren.txt` |
| **Domain** | Historical figures (历史名人) |
| **Entry count** | 13,658 |
| **Source corpus** | Sina News (新浪新闻) |
| **Corpus period** | January 2008 – November 2016 |
| **Corpus document count** | 8,421,097 |
| **Last updated** | 2016-12-24 |
| **Contributors** | Shiyi Han (韩世依), Yuhui Zhang (张钰晖), Yunshan Ma (马云山) |

Sources: [README.md:71-78]()

---

## Scope and Purpose

This lexicon contains names of historical figures — persons from history who appear frequently in news and reference text. The entries include individuals from Chinese dynastic history as well as notable foreign historical persons whose names are rendered in Chinese characters.

The primary use case is supplementing a word segmenter with a vocabulary that allows it to correctly tokenize multi-character historical proper names that a general-purpose segmenter might incorrectly split. For example, a segmenter without this vocabulary may split 诸葛亮 into 诸葛 + 亮 or fail to recognize 荀彧 as a single token.

### Sample Entries

The following examples are drawn from the README [README.md:73]():

| Chinese Term | Romanization | Historical Context |
|---|---|---|
| 陆游 | Lù Yóu | Song dynasty poet |
| 荀彧 | Xún Yù | Three Kingdoms–era strategist |
| 诸葛亮 | Zhūgě Liàng | Three Kingdoms–era chancellor |
| 孙权 | Sūn Quán | Three Kingdoms–era ruler of Wu |
| 张伯伦 | Zhāng Bólún | Western historical figure (Chamberlain) |

These examples illustrate that the lexicon spans multiple eras of Chinese history and includes transliterated names of non-Chinese historical persons.

Sources: [README.md:71-78]()

---

## File Format

The file follows the standard THUOCL tab-delimited format. Each line is a single entry with two fields.

**File format diagram**

```mermaid
flowchart LR
    subgraph "One line in THUOCL_lishimingren.txt"
        direction LR
        T["Chinese name\ne.g. 诸葛亮"]
        TAB["TAB character\n'\\t'"]
        D["DF value\n(integer document frequency\nfrom Sina News corpus)"]
        T --> TAB --> D
    end
```

Sources: [README.md:25-26]()

**Example lines** (illustrative, based on the stated format):

```
诸葛亮	<df_value>
陆游	<df_value>
荀彧	<df_value>
```

- **Encoding:** UTF-8
- **Delimiter:** a single tab character (`\t`)
- **DF value:** the number of documents in the Sina News corpus (8,421,097 total) that contain the term

A higher DF value indicates the name appears in more news documents and is therefore more commonly referenced in modern text. Consumers can use the DF threshold to filter entries — for example, retaining only names that appear in more than a given number of documents.

Sources: [README.md:25-26](), [README.md:71-78]()

---

## Source Corpus

DF values in this file were computed against the **Sina News corpus**, the same corpus used for the Finance, Idioms, Poetry, and Medical lexicons.

**Corpus assignment diagram**

```mermaid
graph TD
    SINACORPUS["Sina News Corpus\n(新浪新闻)\n2008-01 to 2016-11\n8,421,097 documents"]

    SINACORPUS --> LISHI["data/THUOCL_lishimingren.txt\n13,658 entries"]
    SINACORPUS --> CAIJING["data/THUOCL_caijing.txt\n3,830 entries"]
    SINACORPUS --> CHENGYU["data/THUOCL_chengyu.txt\n8,519 entries"]
    SINACORPUS --> POEM["data/THUOCL_poem.txt\n13,703 entries"]
    SINACORPUS --> MEDICAL["data/THUOCL_medical.txt\n18,749 entries"]
```

Sources: [README.md:27-31](), [README.md:71-78]()

The Sina News corpus is a broad general-news corpus spanning nearly nine years. Historical figures appear in news text as references in opinion pieces, historical retrospectives, and cultural commentary, which makes a news corpus a reasonable source for computing the relative prominence of historical names in contemporary Chinese writing.

---

## Position in the THUOCL Collection

**Lexicon file relationships diagram**

```mermaid
graph TD
    REPO["github.com/thunlp/THUOCL\ndata/"]

    REPO --> LISHI["THUOCL_lishimingren.txt\n13,658 entries\nSina News corpus"]
    REPO --> IT["THUOCL_IT.txt\n16,000 entries"]
    REPO --> CAIJING["THUOCL_caijing.txt\n3,830 entries"]
    REPO --> CHENGYU["THUOCL_chengyu.txt\n8,519 entries"]
    REPO --> DIMING["THUOCL_diming.txt\n44,805 entries"]
    REPO --> POEM["THUOCL_poem.txt\n13,703 entries"]
    REPO --> MEDICAL["THUOCL_medical.txt\n18,749 entries"]
    REPO --> FOOD["THUOCL_food.txt\n8,974 entries"]
    REPO --> LAW["THUOCL_law.txt\n9,896 entries"]
    REPO --> CAR["THUOCL_car.txt\n1,752 entries"]
    REPO --> ANIMAL["THUOCL_animal.txt\n17,287 entries"]

    style LISHI stroke-width:2px
```

Sources: [README.md:33-132]()

At 13,658 entries, this lexicon is mid-sized relative to the full collection. The largest lexicon is the place names file (`THUOCL_diming.txt` at 44,805 entries; see [Place Names Lexicon](#2.4)), while the smallest is the automotive file (`THUOCL_car.txt` at 1,752 entries; see [Automotive Lexicon](#2.10)).

---

## Accessing the File

The file is located in the repository at:

[data/THUOCL_lishimingren.txt]()

It can be downloaded directly from GitHub at the path shown in the README [README.md:78]().

---

## Production Pipeline

This lexicon was produced using the standard THUOCL pipeline. See [Lexicon Production Pipeline](#1.3) for a full description. The key steps as applied to this domain are:

1. **Candidate collection** — Names gathered from social tags, search hot words, and input method lexicons on mainstream Chinese websites.
2. **DF computation** — Each candidate name's document frequency was computed against the Sina News corpus.
3. **Manual screening** — Multiple rounds of human review to exclude non-historical figures, variant romanizations stored in Chinese characters, or incorrectly identified entries.
4. **Publication** — The finalized file was committed to `data/THUOCL_lishimingren.txt` and is subject to the ongoing update cycle.

Sources: [README.md:11-21](), [README.md:71-78]()

---

# Page: Poetry Lexicon

# Poetry Lexicon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/THUOCL_poem.txt](data/THUOCL_poem.txt)

</details>



This page documents the poetry and classical literature lexicon (`THUOCL_poem.txt`) — one of the eleven domain lexicons in the THUOCL collection. It covers the file's scope, entry structure, source corpus, and representative vocabulary. For a general introduction to THUOCL and its shared file format, see [Overview](#1) and [Lexicon File Format](#1.1). For the full list of all eleven domains, see [Lexicon Domains](#2).

---

## Overview

`THUOCL_poem.txt` is a lexicon of well-known poetic phrases and classical Chinese literary expressions. Its primary purpose is to allow a word segmenter to correctly recognize multi-character poetic phrases as single tokens, rather than splitting them into individual characters or shorter substrings that would lose the original meaning.

| Property | Value |
|---|---|
| File | `data/THUOCL_poem.txt` |
| Entry count | 13,703 |
| Source corpus | Sina News (新浪新闻) |
| Corpus date range | 2008-01 – 2016-11 |
| Corpus document count | 8,421,097 |
| Last updated | 2017-01-20 |
| Contributors | 张钰晖、韩世依、马云山 |

Sources: [README.md:80-87]()

---

## Vocabulary Scope

The lexicon focuses on **verbatim poetic phrases** — multi-character strings that are quoted directly from classical or modern Chinese poetry and are frequently encountered in contemporary Chinese news and online text. These are not single-character poetic words but whole quoted lines or sub-lines that carry fixed, recognizable meaning.

Sample entries listed in the README:

| Entry (Chinese) | Approximate English rendering | Origin |
|---|---|---|
| 更上一层楼 | "climb yet one more flight" | Wang Zhihuan, Tang dynasty |
| 犹抱琵琶半遮面 | "still holding the pipa, half-hiding her face" | Bai Juyi, *Pipa Xing* |
| 路漫漫其修远兮 | "the road ahead is long and far" | Qu Yuan, *Li Sao* |
| 任尔东西南北风 | "let the wind blow from any direction" | Zheng Banqiao, Qing dynasty |

These examples illustrate that the lexicon covers classical Chinese poetry across multiple dynasties and literary traditions, reflecting the breadth of quotations that appear in modern Chinese journalism and online writing.

Sources: [README.md:80-88]()

---

## File Format

`THUOCL_poem.txt` follows the same two-field, tab-delimited format used by all THUOCL lexicon files.

**Format per line:**

```
<Chinese phrase>\t<DF value>
```

**Example lines (illustrative):**

```
更上一层楼	142873
路漫漫其修远兮	38510
```

- **Field 1:** A UTF-8 encoded Chinese phrase (the poetic expression).
- **Field 2:** An integer Document Frequency (DF) value — the number of documents in the Sina News corpus (8,421,097 total) that contain this phrase.
- **Separator:** A single ASCII tab character (`\t`).
- There is no header row.

For full parsing details, see [Lexicon File Format](#1.1).

Sources: [README.md:24-31](), [README.md:80-88]()

---

## Source Corpus

DF values in `THUOCL_poem.txt` were computed against the **Sina News corpus**, which was also used for the Finance, Idioms, Historical Figures, and Medical lexicons. This corpus reflects how frequently poetic phrases appear in mainstream Chinese news reporting — a domain where classical allusions and poetic quotations are common rhetorical devices.

**Corpus mapping diagram:**

```mermaid
graph LR
    SINA["\"Sina News Corpus\n2008-01 to 2016-11\n8,421,097 docs\""]
    POE["\"THUOCL_poem.txt\n13,703 entries\""]
    CAI["\"THUOCL_caijing.txt\""]
    CHE["\"THUOCL_chengyu.txt\""]
    LIS["\"THUOCL_lishimingren.txt\""]
    MED["\"THUOCL_medical.txt\""]
    SINA --> POE
    SINA --> CAI
    SINA --> CHE
    SINA --> LIS
    SINA --> MED
```

*Sina News corpus is shared across five lexicons, including the poetry domain.*

The choice of a news corpus is significant: poetic phrases in `THUOCL_poem.txt` are ranked by how commonly they are quoted in journalism, which tends to surface the most culturally prominent and widely recognized lines rather than obscure literary references.

Sources: [README.md:27-32](), [README.md:80-88]()

---

## Position Among All Lexicons

```mermaid
graph TD
    subgraph "data/"
        IT["\"THUOCL_IT.txt\n16,000\""]
        CAI["\"THUOCL_caijing.txt\n3,830\""]
        CHE["\"THUOCL_chengyu.txt\n8,519\""]
        DIM["\"THUOCL_diming.txt\n44,805\""]
        LIS["\"THUOCL_lishimingren.txt\n13,658\""]
        POE["\"THUOCL_poem.txt\n13,703\""]
        MED["\"THUOCL_medical.txt\n18,749\""]
        FOO["\"THUOCL_food.txt\n8,974\""]
        LAW["\"THUOCL_law.txt\n9,896\""]
        CAR["\"THUOCL_car.txt\n1,752\""]
        ANI["\"THUOCL_animal.txt\n17,287\""]
    end
```

With 13,703 entries, `THUOCL_poem.txt` is a mid-size lexicon — larger than Finance (3,830), Idioms (8,519), Food (8,974), Law (9,896), and Automotive (1,752), and comparable in size to Historical Figures (13,658).

Sources: [README.md:35-132]()

---

## Relationship to Word Segmentation

Poetic phrases present a particular challenge for general-purpose Chinese word segmenters because they are fixed multi-character sequences that should not be split. For example, a segmenter without this lexicon might tokenize `路漫漫其修远兮` into several shorter, unrelated tokens, losing the idiomatic meaning.

**Downstream usage diagram:**

```mermaid
flowchart LR
    subgraph "THUOCL"
        POEMFILE["\"data/THUOCL_poem.txt\""]
    end
    subgraph "THULAC toolkit"
        SEG["\"Chinese word segmenter\n(thulac.thunlp.org)\""]
    end
    RAW["\"Raw Chinese text\n(containing poetic phrases)\""]
    OUT["\"Correctly segmented tokens\n(e.g. 更上一层楼 as one token)\""]

    POEMFILE -->|"supplementary vocabulary"| SEG
    RAW --> SEG
    SEG --> OUT
```

For integration instructions, see [Integration with THULAC](#3).

Sources: [README.md:20-22](), [README.md:80-88]()

---

## Download

The file is available directly in the repository:

`data/THUOCL_poem.txt`

See [README.md:87]() for the canonical download reference.

---

# Page: Medical Lexicon

# Medical Lexicon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/THUOCL_medical.txt](data/THUOCL_medical.txt)

</details>



This page documents `data/THUOCL_medical.txt`, the medical terminology lexicon in the THUOCL collection. It covers the file's contents, entry count, source corpus, term categories, and how to use it. For general information about the shared file format and DF values, see [1.1](#1.1). For the production pipeline that created this file, see [1.3](#1.3).

---

## Overview

| Property | Value |
|---|---|
| File | `data/THUOCL_medical.txt` |
| Entry count | 18,749 |
| Source corpus | Sina News (新浪新闻) |
| Corpus size | 8,421,097 documents |
| Corpus time span | 2008-01 – 2016-11 |
| Last updated | 2017-01-20 |
| Contributors | 张钰晖 (Yuhui Zhang), 韩世依 (Shiyi Han), 马云山 (Yunshan Ma) |

With 18,749 entries, `THUOCL_medical.txt` is the second-largest lexicon in the THUOCL collection, behind only the Place Names lexicon (`THUOCL_diming.txt` at 44,805 entries). For comparison with other lexicons, see [2](#2).

Sources: [README.md:89-96]()

---

## File Format

Each line in `data/THUOCL_medical.txt` follows the standard THUOCL format: a Chinese medical term, a tab character, and an integer DF value indicating how many documents in the Sina News corpus contain that term.

**Example lines** (representative samples from the README):

```
患者	<DF value>
充血	<DF value>
皮疹	<DF value>
冬虫夏草	<DF value>
```

The DF values reflect term frequency across the Sina News corpus and can be used to filter or weight terms by commonality. Higher DF values indicate terms that appear across a broader range of documents.

Sources: [README.md:25-26](), [README.md:89-96]()

---

## Source Corpus

**Lexicon-to-corpus mapping:**

```mermaid
flowchart LR
    SinaNR["\"Sina News Corpus\n2008.01 - 2016.11\n8,421,097 docs\""]
    MED["\"data/THUOCL_medical.txt\n18,749 entries\""]
    SinaNR -->|"DF computed from"| MED
```

The medical lexicon uses the Sina News corpus rather than the larger Sogou corpus. News media regularly covers medical topics — disease outbreaks, clinical research, public health policy — making Sina News a well-matched source for computing realistic DF values for medical vocabulary in general Chinese text.

Sources: [README.md:29-31](), [README.md:92-93]()

---

## Term Categories

The README lists four sample terms that illustrate the breadth of the lexicon [README.md:91]():

| Sample Term | Pinyin | Meaning | Category |
|---|---|---|---|
| 患者 | huànzhě | patient | Clinical / patient-facing |
| 充血 | chōngxuè | congestion / hyperemia | Symptoms & signs |
| 皮疹 | pízhěn | rash / skin eruption | Symptoms & dermatology |
| 冬虫夏草 | dōngchóng xiàcǎo | cordyceps | Traditional Chinese medicine |

These examples indicate that the lexicon spans at least four distinct semantic areas. Given the entry count of 18,749, the full lexicon covers a wide range of medical subfields.

**Inferred term categories based on sample vocabulary:**

```mermaid
graph TD
    MED["\"data/THUOCL_medical.txt\""]

    MED --> CAT1["\"Clinical terms\n(e.g. 患者 — patient)\""]
    MED --> CAT2["\"Symptoms & signs\n(e.g. 充血 — congestion\n皮疹 — rash)\""]
    MED --> CAT3["\"Traditional Chinese medicine\n(e.g. 冬虫夏草 — cordyceps)\""]
    MED --> CAT4["\"Anatomy\""]
    MED --> CAT5["\"Diseases & conditions\""]
    MED --> CAT6["\"Medical procedures\""]
```

> **Note:** Categories other than those directly illustrated by the sample terms (anatomy, diseases, procedures) are inferred from the domain scope described in the README as "大量医学类词汇" (a large number of medical terms). The file itself is the authoritative source.

Sources: [README.md:89-91]()

---

## Position in the THUOCL Collection

**Medical lexicon size relative to all lexicons:**

```mermaid
graph LR
    subgraph "data/"
        IT["\"THUOCL_IT.txt\n16,000\""]
        CAI["\"THUOCL_caijing.txt\n3,830\""]
        CHE["\"THUOCL_chengyu.txt\n8,519\""]
        DIM["\"THUOCL_diming.txt\n44,805\""]
        LIS["\"THUOCL_lishimingren.txt\n13,658\""]
        POE["\"THUOCL_poem.txt\n13,703\""]
        MED["\"THUOCL_medical.txt\n18,749 ◀ THIS FILE\""]
        FOO["\"THUOCL_food.txt\n8,974\""]
        LAW["\"THUOCL_law.txt\n9,896\""]
        CAR["\"THUOCL_car.txt\n1,752\""]
        ANI["\"THUOCL_animal.txt\n17,287\""]
    end
```

Sources: [README.md:35-132]()

---

## Downstream Use

Like all THUOCL lexicons, `THUOCL_medical.txt` is designed to be loaded into the THULAC word segmentation toolkit as supplementary vocabulary. Loading this file allows THULAC to correctly segment multi-character medical terms — such as `冬虫夏草` — that a general-purpose segmenter might otherwise split incorrectly. For full integration instructions, see [3](#3).

Sources: [README.md:21]()

---

## Download

The file is located in the repository at:

[data/THUOCL_medical.txt]()

Sources: [README.md:96]()

---

# Page: Food Lexicon

# Food Lexicon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/THUOCL_food.txt](data/THUOCL_food.txt)

</details>



This page documents the food and diet domain lexicon (`THUOCL_food.txt`): its contents, file format, corpus source, and how to use it. For a general description of the shared file format and DF value semantics, see [Lexicon File Format](#1.1). For the full list of all eleven lexicons, see [Lexicon Domains](#2).

---

## Overview

`data/THUOCL_food.txt` is a domain lexicon covering food and diet vocabulary in Chinese. It contains **8,974 entries**, each paired with a document frequency (DF) value derived from the Sogou Corpus.

| Property | Value |
|---|---|
| File | `data/THUOCL_food.txt` |
| Domain | Food and diet (饮食) |
| Entry count | 8,974 |
| Source corpus | Sogou Corpus (729,008,561 docs) |
| Last updated | 2017-04-20 |
| Contributors | 王盟源, 吴佼玉, 黄伟杰, 林永天 |

---

## File Format

Every line in `data/THUOCL_food.txt` follows the shared THUOCL tab-delimited format: a Chinese term, a tab character, and an integer DF value. There is no header row.

**File format diagram**

```mermaid
flowchart LR
    subgraph "data/THUOCL_food.txt — one line"
        T["Chinese food term\ne.g. 火锅"]
        TAB["TAB '\\t'"]
        DF["Integer DF value\ne.g. 2305648"]
        T --> TAB --> DF
    end
```

Sources: [README.md:25-25](), [README.md:98-105]()

**Sample entries** (illustrative, drawn from the README):

| Chinese Term | Meaning | DF Value (example) |
|---|---|---|
| `土豆` | Potato | — |
| `火锅` | Hot pot | — |
| `意大利面` | Spaghetti/pasta | — |
| `果佳` | A brand/fruit product name | — |
| `猴头菇` | Lion's mane mushroom | — |

Sources: [README.md:100-100]()

The DF values in the file were computed from the Sogou Corpus. A higher DF value indicates the term appeared in more documents within that corpus. Consumers can use DF as a relevance filter, accepting only terms above a chosen threshold.

---

## Source Corpus

DF values in this lexicon were computed against the **Sogou Corpus**, the largest of the three corpora used across the THUOCL collection. This corpus was selected for food vocabulary because its scale provides reliable frequency statistics for the broad range of food-related terms found in general-purpose web content.

**Corpus assignment diagram**

```mermaid
graph LR
    SOGOU["Sogou Corpus\n729,008,561 docs"]
    FOO["data/THUOCL_food.txt\n8,974 entries"]
    LAW["data/THUOCL_law.txt"]
    CAR["data/THUOCL_car.txt"]
    ANI["data/THUOCL_animal.txt"]
    DIM["data/THUOCL_diming.txt"]

    SOGOU -->|"DF computation"| FOO
    SOGOU -->|"DF computation"| LAW
    SOGOU -->|"DF computation"| CAR
    SOGOU -->|"DF computation"| ANI
    SOGOU -->|"DF computation"| DIM
```

Sources: [README.md:31-31](), [README.md:102-102]()

For the full description of all three corpora and their domain assignments, see [Source Corpora](#1.2).

---

## Vocabulary Coverage

The lexicon description in the README states it covers **大部分饮食类词汇** ("the majority of food and diet vocabulary"). Based on the sample terms, the file includes:

- **Staple and common foods** — e.g., 土豆 (potato)
- **Prepared dishes** — e.g., 火锅 (hot pot)
- **International foods** — e.g., 意大利面 (Italian pasta)
- **Fungi and specialty ingredients** — e.g., 猴头菇 (lion's mane mushroom)
- **Brand and product names** — e.g., 果佳

The lexicon spans everyday ingredients, named dishes, cooking terms, and food-related brand names, making it appropriate for NLP tasks that encounter food mentions across broad web text.

Sources: [README.md:99-105]()

---

## Size Comparison Across Lexicons

The food lexicon is a mid-sized entry in the THUOCL collection.

```mermaid
bar
    title "Entry counts by lexicon file"
    "THUOCL_diming.txt" : 44805
    "THUOCL_animal.txt" : 17287
    "THUOCL_medical.txt" : 18749
    "THUOCL_IT.txt" : 16000
    "THUOCL_lishimingren.txt" : 13658
    "THUOCL_poem.txt" : 13703
    "THUOCL_law.txt" : 9896
    "THUOCL_food.txt" : 8974
    "THUOCL_chengyu.txt" : 8519
    "THUOCL_caijing.txt" : 3830
    "THUOCL_car.txt" : 1752
```

Sources: [README.md:35-132]()

---

## Production Pipeline

`THUOCL_food.txt` was created through the standard THUOCL pipeline. See [Lexicon Production Pipeline](#1.3) for the full description.

**Pipeline diagram for `THUOCL_food.txt`**

```mermaid
flowchart TD
    S1["Social tags from food websites"]
    S2["Food-related search hot words"]
    S3["Input method lexicons"]

    S1 & S2 & S3 --> COLLECT["Candidate word collection"]

    COLLECT --> DF["DF computation\nagainst Sogou Corpus\n(729,008,561 docs)"]

    DF --> SCREEN["Multi-round manual screening\nby Wang Mengyuan, Wu Jiaoyu,\nHuang Weijie, Lin Yongtian"]

    SCREEN --> FILE["data/THUOCL_food.txt\nword TAB df_value\n8,974 entries"]

    FILE --> GH["Published on GitHub\n(updated 2017-04-20)"]
    GH -->|"ongoing update cycle"| COLLECT
```

Sources: [README.md:13-19](), [README.md:98-105]()

---

## Intended Use

The food lexicon is designed to be loaded as supplementary vocabulary into the THULAC Chinese word segmenter, enabling it to correctly segment food-domain terms that the base segmenter may split incorrectly. For example, a term like `猴头菇` (lion's mane mushroom) could be mis-segmented without domain vocabulary support.

```mermaid
flowchart LR
    FOOD["data/THUOCL_food.txt"]
    THULAC["THULAC segmenter\nthulac.thunlp.org"]
    INPUT["Raw Chinese text\n(food domain)"]
    OUTPUT["Correctly segmented tokens\ne.g. 猴头菇 / 火锅 intact"]

    FOOD -->|"loaded as supplementary vocab"| THULAC
    INPUT --> THULAC --> OUTPUT
```

Sources: [README.md:21-21]()

For integration instructions, see [Integration with THULAC](#3).

---

## Download

The file is available in the repository at:

[data/THUOCL_food.txt]()

Sources: [README.md:105-105]()

---

# Page: Law Lexicon

# Law Lexicon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/THUOCL_law.txt](data/THUOCL_law.txt)

</details>



This page documents `data/THUOCL_law.txt`, the legal terminology lexicon in the THUOCL collection. It covers the file's contents, entry count, source corpus, file format, and representative term categories. For a comparison with all other domain lexicons side by side, see [Lexicon Domains](#2). For a description of the shared tab-delimited format used by every THUOCL file, see [Lexicon File Format](#1.1).

---

## Overview

`THUOCL_law.txt` contains **9,896 entries** covering vocabulary from the legal domain, including statutory instruments, judicial terminology, corporate and contract law, administrative law, and comparative legal concepts. DF values were computed against the Sogou Corpus.

| Property | Value |
|---|---|
| File | `data/THUOCL_law.txt` |
| Entry count | 9,896 |
| Source corpus | Sogou Corpus |
| Corpus size | 729,008,561 documents |
| Last updated | 2017-04-28 |
| Contributors | 王盟源、吴佼玉、黄伟杰、林永天 |

Sources: [README.md:107-114]()

---

## File Format

Each line in `THUOCL_law.txt` follows the same format shared by all THUOCL lexicons: a Chinese term, a tab character, and an integer DF value. There is no header row.

**File format diagram**

```mermaid
flowchart LR
    subgraph "THUOCL_law.txt — one line"
        T["Chinese legal term\ne.g. 有限责任公司"]
        SEP["TAB character\n'\\t'"]
        D["DF value\n(integer count of\ndocuments in Sogou\ncontaining the term)"]
        T --> SEP --> D
    end
```

Sources: [README.md:25-26]()

**Sample entries** drawn from the README:

| Chinese Term | Approximate English Gloss | Term Category |
|---|---|---|
| 版权 | copyright | Intellectual property |
| 有关部门 | relevant authorities | Administrative law |
| 有限责任公司 | limited liability company | Corporate law |
| 土地审裁处法官 | land tribunal judge | Judiciary / courts |
| 日本庄园制度 | Japanese manor system | Comparative / historical law |

Sources: [README.md:109]()

---

## Source Corpus

`THUOCL_law.txt` uses the **Sogou Corpus** for all DF calculations. The Sogou Corpus is the largest of the three corpora used across THUOCL, making it well-suited to domains where rare but legitimate technical terms need a non-zero DF signal.

**Corpus assignment diagram**

```mermaid
graph LR
    SOGOU["Sogou Corpus\n729,008,561 documents"]
    LAW["THUOCL_law.txt\n9,896 entries"]
    FOO["THUOCL_food.txt\n8,974 entries"]
    CAR["THUOCL_car.txt\n1,752 entries"]
    ANI["THUOCL_animal.txt\n17,287 entries"]
    DIM["THUOCL_diming.txt\n44,805 entries"]

    SOGOU --> LAW
    SOGOU --> FOO
    SOGOU --> CAR
    SOGOU --> ANI
    SOGOU --> DIM
```

Sources: [README.md:27-32](), [README.md:107-114]()

---

## Term Categories

The lexicon covers a broad range of legal subdomains. The sample terms suggest the following category breakdown, which is consistent with a general-purpose legal vocabulary assembled from social tags, search hot words, and input method data.

| Category | Representative Examples |
|---|---|
| Intellectual property | 版权 (copyright) |
| Corporate and contract law | 有限责任公司 (limited liability company) |
| Administrative law | 有关部门 (relevant authorities) |
| Judiciary and courts | 土地审裁处法官 (land tribunal judge) |
| Comparative and historical law | 日本庄园制度 (Japanese manor system) |

Sources: [README.md:108-109]()

---

## Position in the THUOCL Collection

The diagram below maps the law lexicon to its concrete file path and shows how it relates to the production pipeline that generated it.

**Law lexicon in the THUOCL pipeline**

```mermaid
flowchart TD
    S1["Social tags\n(mainstream websites)"]
    S2["Search hot words"]
    S3["Input method lexicons"]

    S1 & S2 & S3 --> COLLECT["Word candidate collection"]

    COLLECT --> DF["DF calculation\nagainst Sogou Corpus\n(729,008,561 docs)"]

    DF --> SCREEN["Multi-round manual screening"]

    SCREEN --> FILE["data/THUOCL_law.txt\n9,896 entries\nword TAB df_value"]

    FILE --> THULAC["THULAC segmenter\n(supplementary vocabulary input)"]
```

Sources: [README.md:107-114](), [README.md:13-21]()

---

## Accessing the File

The lexicon file is located at `data/THUOCL_law.txt` in the repository root. A simple parser reads each line, splits on `\t`, and treats the first field as the term and the second as the integer DF value.

```
data/THUOCL_law.txt
```

For integration instructions with the THULAC toolkit, see [Integration with THULAC](#3). For the production pipeline that created this file, see [Lexicon Production Pipeline](#1.3).

Sources: [README.md:114]()

---

# Page: Automotive Lexicon

# Automotive Lexicon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/THUOCL_car.txt](data/THUOCL_car.txt)

</details>



This page documents the automotive domain lexicon (`data/THUOCL_car.txt`), the smallest of the eleven THUOCL domain files. It covers the file's contents, semantic organization, and DF value characteristics. For general information about the shared file format, see [Lexicon File Format](#1.1). For a comparison of all eleven lexicons, see [Lexicon Domains](#2).

---

## File Overview

| Property | Value |
|---|---|
| File path | `data/THUOCL_car.txt` |
| Entry count | 1,752 |
| Source corpus | Sogou Corpus (729,008,561 documents) |
| Last updated | 2017-05-15 |
| Contributors | 王盟源, 吴佼玉, 黄伟杰, 林永天 |
| Download | [data/THUOCL_car.txt](data/THUOCL_car.txt) |

At 1,752 entries, this is the smallest lexicon in the THUOCL collection. Its DF values are computed against the Sogou Corpus, the same large-scale corpus used for the food, law, place names, and animals lexicons. See [Source Corpora](#1.2) for corpus details.

Sources: [README.md:116-123](), [data/THUOCL_car.txt:1-10]()

---

## Semantic Categories

The entries in `THUOCL_car.txt` span six identifiable semantic groups. The table below lists each category, representative entries from the file, and approximate line ranges where examples appear.

| Category | Chinese examples | English gloss | Approx. lines |
|---|---|---|---|
| Vehicle types | 轿车, 越野车, 摩托车, 二手车, 计程车, 拖车, 清障车, 旅行轿车 | sedan, SUV, motorcycle, used car, taxi, tow truck, recovery truck, station wagon | [data/THUOCL_car.txt:1-35]() |
| Brands & joint ventures | 奥迪, 马自达, 比亚迪, 铃木, 雷诺, 斯巴鲁, 梅赛德斯, 东风本田, 东风日产, 北京现代, 一汽马自达 | Audi, Mazda, BYD, Suzuki, Renault, Subaru, Mercedes, Dongfeng Honda, Dongfeng Nissan, Beijing Hyundai, FAW Mazda | [data/THUOCL_car.txt:14-103]() |
| Mechanical components | 发动机, 变速箱, 制动, 扭矩, 零部件, 挡风玻璃, 仪表台, 电瓶, 轮距, 悬架 | engine, gearbox, braking system, torque, parts, windshield, instrument panel, battery, wheelbase, suspension | [data/THUOCL_car.txt:8-400]() |
| Automotive events | 车展, 试驾, 巴黎车展, 北京国际汽车展览会, 日内瓦国际汽车展, 重庆国际车展 | auto show, test drive, Paris Motor Show, Beijing International Auto Show, Geneva International Motor Show, Chongqing Int'l Auto Show | [data/THUOCL_car.txt:7-309]() |
| Motorsport | 格兰披治大赛, 勒芒耐力赛, 马来西亚大奖赛, 巴林大奖赛, 铃鹿赛道, 纽博格林赛道 | Grand Prix, Le Mans Endurance Race, Malaysian Grand Prix, Bahrain Grand Prix, Suzuka Circuit, Nürburgring | [data/THUOCL_car.txt:520-800]() |
| Safety & regulations | 牵引力控制系统, 被动安全, 预紧式安全带, 防抱制动系统, 汽车排放标准, 排放量 | traction control, passive safety, pre-tensioner seatbelt, ABS, emission standard, emission volume | [data/THUOCL_car.txt:59-250]() |

Sources: [data/THUOCL_car.txt:1-1752]()

---

## DF Value Distribution

Each line in `data/THUOCL_car.txt` follows the format `<term>\t<df_value>`. DF values here reflect document frequency within the Sogou Corpus.

**Parsing a line:**

```
轿车\t1424796
二手车\t1112665
新车\t824358
```

The distribution is heavily skewed. A small number of common terms have very high DF values, while the majority of specialized terms cluster near the low end.

| DF range | Representative terms | Characterization |
|---|---|---|
| > 500,000 | 轿车, 二手车, 新车, 摩托车 | Core everyday automotive vocabulary |
| 100,000–500,000 | 奥迪, 越野车, 试驾, 比亚迪, 雷诺 | Mainstream brands and common activities |
| 10,000–100,000 | 斯柯达, 英菲尼迪, 动力转向, 恒温空调 | Less-common brands and technical terms |
| 1,000–10,000 | 制动液, 点火线圈, 预紧式安全带, 阿斯顿马丁 | Specialist components and rare brands |
| < 1,000 | 四轮定位仪, 膜片弹簧离合器, 偏心轴位置传感器 | Highly technical parts and rare terminology |

Note: Line 59 (`排放量\t841`) departs from the otherwise monotonically decreasing DF sequence, which reflects the multi-source nature of the vocabulary candidates prior to manual screening.

Sources: [data/THUOCL_car.txt:1-1752](), [README.md:25-26]()

---

## Diagram: Semantic Category Map

**`THUOCL_car.txt` — Semantic Category Breakdown**

```mermaid
graph TD
    CAR["data/THUOCL_car.txt\n1,752 entries"]

    CAR --> VT["Vehicle Types"]
    CAR --> BR["Brands & Joint Ventures"]
    CAR --> MC["Mechanical Components"]
    CAR --> EV["Events & Activities"]
    CAR --> MS["Motorsport"]
    CAR --> SF["Safety & Regulations"]

    VT --> VT1["轿车 (sedan)"]
    VT --> VT2["越野车 (SUV)"]
    VT --> VT3["计程车 (taxi)"]
    VT --> VT4["摩托车 (motorcycle)"]

    BR --> BR1["奥迪 (Audi)"]
    BR --> BR2["东风本田 (Dongfeng Honda)"]
    BR --> BR3["北京现代 (Beijing Hyundai)"]
    BR --> BR4["一汽马自达 (FAW Mazda)"]

    MC --> MC1["挡风玻璃 (windshield)"]
    MC --> MC2["仪表台 (instrument panel)"]
    MC --> MC3["牵引力控制系统 (TCS)"]
    MC --> MC4["自动变速箱 (auto gearbox)"]

    EV --> EV1["车展 (auto show)"]
    EV --> EV2["试驾 (test drive)"]
    EV --> EV3["驾校 (driving school)"]

    MS --> MS1["勒芒耐力赛 (Le Mans)"]
    MS --> MS2["铃鹿赛道 (Suzuka)"]
    MS --> MS3["纽博格林赛道 (Nürburgring)"]

    SF --> SF1["防抱制动系统 (ABS)"]
    SF --> SF2["预紧式安全带 (pre-tensioner)"]
    SF --> SF3["汽车排放标准 (emission standard)"]
```

Sources: [data/THUOCL_car.txt:1-1752]()

---

## Diagram: File Structure and Downstream Use

**`THUOCL_car.txt` — Format and Integration Path**

```mermaid
flowchart LR
    subgraph "data/THUOCL_car.txt"
        L1["轿车 TAB 1424796"]
        L2["车展 TAB 520508"]
        L3["东风本田 TAB 34937"]
        L4["前挡风玻璃 TAB 10058"]
        L5["四川丰田 TAB 1240"]
        DOTS["... 1,747 more lines ..."]
    end

    SOGOU["Sogou Corpus\n729,008,561 docs\n(DF source)"]
    SOGOU -->|"document frequency\ncomputed against"| L1

    subgraph "THULAC toolkit"
        SEG["Chinese word segmenter\n(thulac.thunlp.org)"]
    end

    L1 & L2 & L3 & L4 & L5 -->|"loaded as\nsupplementary vocabulary"| SEG
    RAW["Raw Chinese automotive text"] --> SEG
    SEG --> OUT["Domain-aware\nsegmented tokens"]
```

Sources: [data/THUOCL_car.txt:1-5](), [data/THUOCL_car.txt:168](), [data/THUOCL_car.txt:80](), [data/THUOCL_car.txt:428](), [README.md:21-22](), [README.md:29-31]()

---

## Notable Entry Patterns

Several entry patterns in `THUOCL_car.txt` are worth noting for users building automotive NLP pipelines:

- **Joint venture brand names** are entered as full multi-word strings: `东风悦达起亚` [data/THUOCL_car.txt:82](), `长安马自达` [data/THUOCL_car.txt:181](), `上海大众斯柯达` [data/THUOCL_car.txt:195](). These are not decomposable into their component brand names by a general-purpose segmenter, so their presence in the lexicon is essential for correct segmentation.

- **Compound technical terms** include multi-character strings that a base segmenter would likely split incorrectly: `牵引力控制系统` (traction control system) [data/THUOCL_car.txt:180](), `电子制动力分配系统` [data/THUOCL_car.txt:249](), `无钥匙启动系统` [data/THUOCL_car.txt:481]().

- **Race circuit names** are transliterations: `纽博格林赛道` (Nürburgring) [data/THUOCL_car.txt:483](), `铃鹿赛道` (Suzuka Circuit) [data/THUOCL_car.txt:452](), `霍根海姆赛道` (Hockenheimring) [data/THUOCL_car.txt:378]().

- **Low-DF tail entries** (DF = 1–5, lines approximately [data/THUOCL_car.txt:1507-1752]()) include highly specific part designations such as `偏心轴位置传感器`, `骆驼电瓶`, and `牙嵌式自锁差速器`. These are retained after manual screening as domain-valid terms even though they appear rarely in the corpus.

Sources: [data/THUOCL_car.txt:80-200](), [data/THUOCL_car.txt:1507-1752](), [README.md:117-122]()

---

# Page: Animals Lexicon

# Animals Lexicon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/THUOCL_animal.txt](data/THUOCL_animal.txt)

</details>



This page documents `THUOCL_animal.txt`, the animals domain lexicon in the THUOCL collection. It covers the file's contents, format, entry scope, source corpus, and how it fits into the broader THUOCL collection. For a general description of the shared file format and DF values used across all lexicons, see [1.1](#1.1). For the full list of all eleven domain lexicons and their statistics, see [2](#2).

---

## Overview

`THUOCL_animal.txt` is a flat, tab-delimited text file containing **17,287** Chinese animal-related vocabulary entries, each paired with a document frequency (DF) value computed against the Sogou Corpus.

| Property | Value |
|---|---|
| File | `data/THUOCL_animal.txt` |
| Entry count | 17,287 |
| Source corpus | Sogou Corpus |
| Corpus size | 729,008,561 documents |
| Last updated | 2017-06-01 |
| Contributors | 王盟源、吴佼玉、黄伟杰、林永天 |

Sources: [README.md:125-132]()

---

## File Format

Every line in `data/THUOCL_animal.txt` follows the same two-field format used by all THUOCL lexicon files:

```
<Chinese term>\t<DF value>
```

- **Chinese term**: A single animal-related word or phrase in Chinese.
- **TAB** (`\t`): The sole field delimiter.
- **DF value**: An integer representing the number of documents in the Sogou Corpus in which the term appears.

There is no header row, no metadata, and no additional fields.

**Example entries from the file** (as listed in the README):

| Chinese Term | Romanization / Meaning |
|---|---|
| 信鸽 | Homing pigeon |
| 梅花鹿 | Sika deer |
| 街鸽 | Street pigeon / feral pigeon |
| 四方藤 | (a vine species) |
| 斑尾林鸽 | Speckled wood pigeon |

Sources: [README.md:125-132]()

---

## Entry Scope

The lexicon is described as covering "大部分动物类词汇" — the majority of animal-related vocabulary. The sample terms indicate that the scope includes:

- **Common animals**: domesticated and wild species
- **Bird varieties**: multiple species of pigeons and other birds visible in the sample terms
- **Named species**: both common names and specific taxonomic-level designations
- **Flora entries adjacent to fauna**: the sample includes 四方藤 (a vine), suggesting the lexicon may include organisms used in close association with animals or in zoological/botanical contexts

The 17,287-entry count makes this one of the larger lexicons in the THUOCL collection, second only to the Medical (18,749), IT (16,000 — slightly smaller), and Place Names (44,805) lexicons.

Sources: [README.md:125-132]()

---

## Position Within the THUOCL Collection

**Diagram: THUOCL_animal.txt relative to all lexicons by entry count**

```mermaid
bar
    title "THUOCL Lexicon Entry Counts"
    x-axis ["THUOCL_car.txt", "THUOCL_caijing.txt", "THUOCL_food.txt", "THUOCL_law.txt", "THUOCL_chengyu.txt", "THUOCL_lishimingren.txt", "THUOCL_poem.txt", "THUOCL_IT.txt", "THUOCL_animal.txt", "THUOCL_medical.txt", "THUOCL_diming.txt"]
    y-axis "Entry Count" 0 --> 45000
    bar [1752, 3830, 8974, 9896, 8519, 13658, 13703, 16000, 17287, 18749, 44805]
```

Sources: [README.md:35-132]()

---

## Source Corpus: Sogou

`THUOCL_animal.txt` uses DF values computed from the **Sogou Corpus**, the largest of the three corpora used across THUOCL. This corpus was selected for the animal domain — along with `THUOCL_diming.txt`, `THUOCL_food.txt`, `THUOCL_law.txt`, and `THUOCL_car.txt`.

**Diagram: Corpus-to-file mapping for Sogou-based lexicons**

```mermaid
graph TD
    SOGOU["\"Sogou Corpus\n729,008,561 docs\""]
    ANI["\"data/THUOCL_animal.txt\n17,287 entries\""]
    DIM["\"data/THUOCL_diming.txt\n44,805 entries\""]
    FOO["\"data/THUOCL_food.txt\n8,974 entries\""]
    LAW["\"data/THUOCL_law.txt\n9,896 entries\""]
    CAR["\"data/THUOCL_car.txt\n1,752 entries\""]

    SOGOU --> ANI
    SOGOU --> DIM
    SOGOU --> FOO
    SOGOU --> LAW
    SOGOU --> CAR
```

The Sogou Corpus is roughly 86× larger than the Sina News corpus used for other lexicons. Higher-frequency animal terms in this file will therefore reflect DF values drawn from a much larger document pool, making raw DF comparisons meaningful only within Sogou-based lexicons.

Sources: [README.md:27-32](), [README.md:125-132]()

---

## Production Pipeline

Like all THUOCL lexicons, `THUOCL_animal.txt` was produced through the following staged process:

**Diagram: Production pipeline for THUOCL_animal.txt**

```mermaid
flowchart TD
    S1["\"Social tags\n(mainstream websites)\""]
    S2["\"Search hot words\""]
    S3["\"Input method lexicons\""]

    S1 & S2 & S3 --> COL["\"Candidate word collection\""]
    COL --> DF["\"DF value computation\nagainst Sogou Corpus\n(729,008,561 docs)\""]
    DF --> SCR["\"Multi-round manual screening\""]
    SCR --> FILE["\"data/THUOCL_animal.txt\npublished on GitHub\""]
    FILE -->|"\"ongoing update cycle\""| COL
```

Sources: [README.md:11-21](), [README.md:125-132]()

---

## Downstream Use

`THUOCL_animal.txt` is intended to be loaded as a supplementary vocabulary file into the THULAC Chinese word segmentation toolkit. Loading this lexicon improves the segmenter's ability to correctly identify multi-character animal names that would otherwise be split into their component characters.

**Diagram: Data flow from file to segmentation output**

```mermaid
flowchart LR
    FILE["\"data/THUOCL_animal.txt\""]
    THULAC["\"THULAC segmenter\n(thulac.thunlp.org)\""]
    INPUT["\"Raw Chinese text\n(含动物名称)\""]
    OUTPUT["\"Segmented tokens\n(animal terms preserved)\""]

    FILE -->|"\"supplementary vocabulary\""| THULAC
    INPUT --> THULAC
    THULAC --> OUTPUT
```

For full integration instructions, see [3](#3).

Sources: [README.md:21]()

---

# Page: Integration with THULAC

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

# Page: Contributing and License

# Contributing and License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page covers how external contributors can participate in THUOCL, the terms under which the lexicon data is released, and the citation requirements for academic use. For a description of the lexicon contents and file formats, see [Overview](#1). For domain-specific lexicon details, see [Lexicon Domains](#2).

---

## License

THUOCL is released under the **MIT License**. The full license text is in [LICENSE:1-21]().

| Field | Value |
|---|---|
| License type | MIT |
| Copyright holder | THUNLP |
| Copyright year | 2018 |
| Permitted uses | Research and commercial use, freely |
| Conditions | Copyright and permission notice must be included in all copies or substantial portions |
| Warranty | None (provided "AS IS") |

The MIT License grants any person or organization the right to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the data, subject to retaining the copyright notice in [LICENSE:3]().

**MIT License Permissions and Conditions**

```mermaid
flowchart LR
    LIC["LICENSE\n(MIT, 2018 THUNLP)"]

    subgraph "Granted"
        P1["Use"]
        P2["Copy"]
        P3["Modify"]
        P4["Distribute"]
        P5["Sublicense"]
        P6["Sell"]
    end

    subgraph "Conditions"
        C1["Retain copyright notice\nin all copies"]
        C2["Include permission notice\nin all copies"]
    end

    subgraph "Exclusions"
        E1["No warranty\n(AS IS)"]
        E2["No liability\nfor damages"]
    end

    LIC --> P1 & P2 & P3 & P4 & P5 & P6
    LIC --> C1 & C2
    LIC --> E1 & E2
```

Sources: [LICENSE:1-21]()

---

## Academic Citation

If THUOCL is used in published research or reported scientific results, the README requires an explicit acknowledgment [README.md:138-146]().

**Required acknowledgment statement:** "使用了清华大学开放中文词库" (Used Tsinghua University Open Chinese Lexicon)

**Citation formats:**

> **Chinese:**
> 韩世依, 张钰晖, 马云山, 涂存超, 郭志芃, 刘知远, 孙茂松. THUOCL：清华大学开放中文词库. 2016.

> **English:**
> Shiyi Han, Yuhui Zhang, Yunshan Ma, Cunchao Tu, Zhipeng Guo, Zhiyuan Liu, Maosong Sun. THUOCL: Tsinghua Open Chinese Lexicon. 2016.

Sources: [README.md:138-146]()

---

## Contributing

### Contact

Contributions are welcomed via email:

| Purpose | Contact |
|---|---|
| Joining the open lexicon collaborative effort | thunlp@gmail.com |
| Feedback, suggestions, and bug reports | thunlp@gmail.com |

This is stated directly in [README.md:19]() and [README.md:137]().

### Scope of Contributions

THUOCL operates on an **open update cycle**: existing lexicons are revised over time and new domain categories are added. As described in [README.md:19](), the project explicitly welcomes domain specialists to collaborate.

There are two categories of contribution in scope:

| Contribution type | Description |
|---|---|
| Updating existing lexicons | Adding, removing, or correcting entries in any file under `data/` |
| New domain categories | Proposing and building entirely new `THUOCL_*.txt` files for domains not yet covered |

For the production pipeline that new or updated entries must go through (candidate collection, DF computation, manual screening), see [Lexicon Production Pipeline](#1.3).

**Contributing Path: Contact to Published File**

```mermaid
flowchart TD
    EMAIL["thunlp@gmail.com\n(contact point)"]
    COORD["Coordination with\nTHUNLP team"]

    subgraph "Contribution types"
        U["Update existing\ndata/THUOCL_*.txt"]
        N["New domain file\ndata/THUOCL_[domain].txt"]
    end

    subgraph "Pipeline (README.md lines 13-21)"
        CAND["Candidate word collection\n(social tags, hot words,\ninput method lexicons)"]
        DF["DF value computation\nagainst matched corpus"]
        SCREEN["Multi-round manual screening"]
        PUB["Publish to data/"]
    end

    EMAIL --> COORD
    COORD --> U & N
    U & N --> CAND --> DF --> SCREEN --> PUB
```

Sources: [README.md:19](), [README.md:137]()

---

## Authors

The initial authors and supervisors are listed in [README.md:150-152]().

**Contributors**

```mermaid
graph TD
    subgraph "Contributors"
        HAN["Shiyi Han\n韩世依\nBeihang University"]
        ZHA["Yuhui Zhang\n张钰晖\nTsinghua University"]
        MA["Yunshan Ma\n马云山"]
        TU["Cunchao Tu\n涂存超\nTsinghua University PhD"]
        GUO["Zhipeng Guo\n郭志芃\nTsinghua University"]
    end

    subgraph "Supervisors"
        LIU["Zhiyuan Liu\n刘知远\nAssistant Professor, Tsinghua"]
        SUN["Maosong Sun\n孙茂松\nProfessor, Tsinghua"]
    end

    subgraph "Lab"
        THUNLP["THUNLP\nNLP and Social Humanities\nComputing Lab, Tsinghua"]
    end

    HAN & ZHA & MA & TU & GUO --> THUNLP
    LIU & SUN --> THUNLP
```

Individual lexicon files in `data/` also carry per-file contributor credits recorded in [README.md:41-131](), listing the specific people responsible for each domain.

Sources: [README.md:148-152]()

---

## Repository File Reference

| File | Role |
|---|---|
| `LICENSE` | Full MIT license text |
| `README.md` | Citation requirements, contributor list, contact info |
| `data/THUOCL_*.txt` | The lexicon data files themselves (the licensed content) |

Sources: [LICENSE:1-21](), [README.md:1-152]()