<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/THUOCL · page 1 Overview · fetched 2026-11-19 -->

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

