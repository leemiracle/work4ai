<!-- source: DeepWiki mcp.deepwiki.com · repo soyersoyer/basefind2 · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [basefind2.py](basefind2.py)

</details>



`basefind2` is a lightweight utility designed to scan flat 32-bit binaries and determine their base load addresses `[basefind2.py:43-47]()`. Instead of relying on brute-force iteration over potential address spaces, `basefind2` correlates differences between string offsets and pointer differences, making the detection process significantly faster `[basefind2.py:45-46]`, `[README.md:6-7]()`. 

The core mechanism extracts all valid ASCII strings and 32-bit pointers from the binary, calculates sequential differences for both sets, and leverages Python's built-in substring search (`fastsearch.h`) to find matching delta sequences `[basefind2.py:4-89]()`.

Sources: `[basefind2.py:43-47]`, `[README.md:1-8]()`

---

## 1.1 Getting Started & CLI Usage

Running `basefind2.py` requires Python 3 and a target flat 32-bit binary file `[basefind2.py:1]`, `[README.md:13-22]()`. The command-line interface provides configurable parameters to tune string length minimums (`-sl`), difference pattern lengths (`-dl`), and sampling rates for validation (`-s`) `[basefind2.py:48-50]()`. Output includes progress indicators and percentage confidence scores for discovered base offsets `[basefind2.py:81-97]`, `[README.md:34-48]()`.

For full installation steps, argument specifications, and sample output interpretation, see [Getting Started & CLI Usage](#1.1).

Sources: `[basefind2.py:43-52]`, `[README.md:10-48]()`

---

## 1.2 License and Project Metadata

`basefind2` is built upon principles from earlier tools such as `@mncoppola`'s `basefind.py` and `rbasefind` `[basefind2.py:47]`, `[README.md:3]()`. It is distributed under open-source terms suitable for reverse engineering tasks.

For legal terms, copyright notices, and contribution guidelines, see [License and Project Metadata](#1.2).

Sources: `[basefind2.py:47]`, `[README.md:3]()`

---

## System Architecture

The following diagram illustrates how raw binary data flows through the extraction, difference generation, and correlation functions defined in `basefind2.py`.

Diagram: Core Processing Pipeline in basefind2
```mermaid
graph TD
    BinaryFile["BinaryFile"] -->|read bytes| GetPointers["get_pointers"]
    BinaryFile -->|read bytes| GetStrings["get_strings"]
    GetPointers -->|ptrs list| PtrDiffs["get_differences"]
    GetStrings -->|strs list| StrDiffs["get_differences"]
    PtrDiffs -->|ptr_diffs| FastSearch["fastsearch find"]
    StrDiffs -->|str_diffs| FastSearch
    FastSearch -->|match index| CountStr["count_str"]
    CountStr -->|validation score| BaseCandidates["Candidate Base Addresses"]
```
Sources: `[basefind2.py:4-98]()`

---

## Execution and Argument Flow

The execution framework coordinates command-line arguments to drive the string/pointer scanning and candidate validation phases.

Diagram: CLI and Control Flow
```mermaid
graph LR
    ArgParse["argparse"] -->|arguments| MainScript["basefind2.py"]
    MainScript -->|str_len| GetStrings["get_strings"]
    MainScript -->|file bytes| GetPointers["get_pointers"]
    GetStrings --> StrDiffs["str_diffs"]
    GetPointers --> PtrDiffs["ptr_diffs"]
    StrDiffs & PtrDiffs --> Match["Difference Correlation"]
    Match --> Validate["count_str"]
```
Sources: `[basefind2.py:43-98]()`

---

