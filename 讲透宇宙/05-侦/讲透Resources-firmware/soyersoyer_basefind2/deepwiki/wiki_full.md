# Page: Overview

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

# Page: Getting Started & CLI Usage

# Getting Started & CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This page covers the prerequisites, command-line interface (CLI) options, execution syntax, and output interpretation for `basefind2`. `basefind2` is designed to scan flat 32-bit binaries to determine their base address by correlating string differences with pointer differences [README.md:1-7](). 

Sources: `README.md:1-8`()

---

## Prerequisites and Installation
`basefind2` is written in Python and is invoked directly via its primary script, `basefind2.py` [README.md:12-13](). Ensure you have a standard Python 3 environment available to execute the script against target flat binaries.

Sources: `README.md:1-13`()

---

## CLI Argument Reference
The script accepts several command-line options to configure string extraction thresholds, difference calculation windows, and validation sample rates [README.md:13-29]().

| Argument | Flag / Option | Default | Description |
| :--- | :--- | :--- | :--- |
| **File** | `file` (Positional) | *None* | The target flat binary file to scan [README.md:21-22]() |
| **String Length** | `-sl STRLENGTH` | `10` | Minimum length of extracted strings [README.md:25-26]() |
| **Difference Length** | `-dl DIFFLENGTH` | `10` | Length of the differences window used for pattern matching [README.md:27-27]() |
| **Sample Rate** | `-s SAMPLERATE` | `20` | Samplerate utilized during candidate validation [README.md:28-29]() |

Sources: `README.md:13-29`()

---

## Running the Scanner
To view the built-in help menu and verify your environment, run:

```bash
$ ./basefind2.py -h
```[README.md:11-13]()

To execute a basic scan against a binary named `FWSector` with a customized difference length of `40`:

```bash
$ ./basefind2.py FWSector -dl 40
```[README.md:34-34]()

Sources: `README.md:10-34`()

---

## Sample Output Interpretation
When executing `basefind2.py`, the tool reports status stages including string/pointer extraction counts, difference window size, and evaluated candidate offsets alongside confidence scores [README.md:35-43]().

```
scanning binary for strings len>=10...
total strings found: 8672
scanning binary for pointers...
total pointers found: 290797
finding differences of length: 40
possible offset 0x27807fe0 81.64%
possible offset 0x2780791a 03.00%
possible offset 0x27807b2d 03.23%
possible offset 0x2780705c 05.30%
```[README.md:35-43]()

In the output above:
* **String Extraction:** 8,672 strings of length $\ge 10$ (`-sl`) were identified [README.md:35-36]().
* **Pointer Extraction:** 290,797 candidate pointers were located [README.md:37-38]().
* **Difference Scanning:** Differences of length 40 (`-dl`) were evaluated [README.md:39-39]() against pointer differences.
* **Confidence Scoring:** `0x27807fe0` is highlighted as the primary candidate with an 81.64% validation confidence score, correctly representing the base address [README.md:40-50]().

Sources: `README.md:35-51`()

---

## Architectural Mapping Diagrams

### Diagram 1: CLI Argument Mapping to Execution Parameters
This diagram links user-facing command-line interface arguments to internal configuration concepts handled by `basefind2.py`.

```mermaid
graph TD
    A["CLIUserCommand"] -->|"passes file"| B["BinaryTargetInput"]
    A -->|"passes -sl"| C["StringLengthThreshold"]
    A -->|"passes -dl"| D["DifferenceLengthWindow"]
    A -->|"passes -s"| E["ValidationSampleRate"]
    
    B --> F["basefind2.py"]
    C --> F
    D --> F
    E --> F

    subgraph "Natural Language Space"
        A
    end

    subgraph "Code Entity Space"
        F
        B
        C
        D
        E
    end
```
Sources: `README.md:12-29`()

### Diagram 2: Execution Output Pipeline Mapping
This diagram maps the high-level console output milestones to the underlying sequential processing stages performed during execution.

```mermaid
graph TD
    G["ScanBinaryStrings"] -->|"reports total strings"| H["StringCollectionStage"]
    I["ScanBinaryPointers"] -->|"reports total pointers"| J["PointerCollectionStage"]
    K["ComputeDifferences"] -->|"reports diff length"| L["DifferenceMatchingStage"]
    M["ValidateCandidates"] -->|"reports offset percentage"| N["ScoringOutputStage"]

    subgraph "Natural Language Space"
        G
        I
        K
        M
    end

    subgraph "Code Entity Space"
        H
        J
        L
        N
    end
```
Sources: `README.md:35-44`()

---

# Page: License and Project Metadata

# License and Project Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This page details the licensing terms, copyright attribution, and legal implications governing the usage, distribution, and contribution workflow of the `basefind2` codebase (`soyersoyer/basefind2`). The project is distributed under the permissive MIT License, which dictates how the source code, including `basefind2.py` and accompanying documentation, may be integrated, modified, or re-distributed by downstream consumers.

```mermaid
graph TD
    ProjectRoot[""Repository Root (soyersoyer/basefind2)""] --> License[""License File (LICENSE:1-22)""]
    ProjectRoot --> MainScript[""Execution Entrypoint (basefind2.py)""]
    License -->|"Defines Terms For"| MainScript
```
*Sources: [LICENSE:1-22]*

---

## MIT License Terms and Copyright Attribution

The repository is protected by copyright held by `soyer` (2022) [LICENSE:3-3]. The complete legal text of the MIT License is embedded at the root of the repository and applies to all software and documentation files contained within the distribution [LICENSE:1-2].

### Core Permissions
The license grants any person obtaining a copy of the software explicit, royalty-free permission to deal in the software without restriction [LICENSE:5-7]. Permitted operations include:
* Using and executing the code.
* Copying, modifying, merging, publishing, and distributing copies [LICENSE:8-9].
* Sublicensing and selling copies of the software [LICENSE:8-9].

### Conditions and Obligations
The primary condition for exercising the rights granted by the MIT License is the inclusion of the original copyright notice and permission notice in all copies or substantial portions of the software [LICENSE:10-13].

```mermaid
graph TD
    Consumer[""Downstream Consumer""] -->|"Acquires Source"| LicenseTerms[""MIT License Terms (LICENSE:1-21)""]
    LicenseTerms -->|"Requires"| Notice[""Retain Copyright Notice & Permission Notice (LICENSE:12-13)""]
    LicenseTerms -->|"Grants"| Permissions[""Commercial/Non-Commercial Use, Modification, Distribution (LICENSE:5-10)""]
    LicenseTerms -->|"Enforces"| Limitation[""Absolute Limitation of Liability / AS-IS (LICENSE:15-21)""]
```
*Sources: [LICENSE:1-21]*

---

## Contribution and Warranty Implications

### Absence of Warranty
The software is provided **"AS IS"**, without warranty of any kind, express or implied, including but not limited to the warranties of merchantability, fitness for a particular purpose, and non-infringement [LICENSE:15-17]. 

### Limitation of Liability
In no event shall the authors or copyright holders (`soyer`) be liable for any claim, damages, or other liability—whether in an action of contract, tort, or otherwise—arising from, out of, or in connection with the software or the use or other dealings in the software [LICENSE:17-21]. This protects maintainers from legal recourse arising from binary analysis errors, incorrect base address calculations, or data corruption resulting from the execution of `basefind2.py`.

*Sources: [LICENSE:15-21]*

---

# Page: Algorithm and Implementation

# Algorithm and Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [basefind2.py](basefind2.py)

</details>



This page provides an overview of the detection pipeline implemented in `basefind2.py`, which is designed to discover the base address of flat 32-bit binaries. The core mechanism correlates differences between string offsets and pointer offsets using fast pattern matching, bypassing the need to exhaustively brute-force all possible base addresses. 

For full technical details on each phase of the pipeline, refer to the following child pages:
- [Extraction: Pointers and Strings](#2.1)
- [Difference Arrays and Pattern Matching](#2.2)
- [Candidate Validation and Scoring](#2.3)
- [Tuning and Performance](#2.4)

---

### Pipeline Overview

The `basefind2.py` script executes a sequential workflow that transforms raw binary data into structured difference sequences, matches delta windows, and scores candidate base addresses.

```mermaid
graph TD
    subgraph "Raw Binary Input"
        A["File Read [basefind2.py:58-59]"]
    end

    subgraph "Extraction Phase"
        A --> B["get_pointers() [basefind2.py:4-11]"]
        A --> C["get_strings() [basefind2.py:13-20]"]
    end

    subgraph "Difference Calculation"
        B --> D["get_differences() [basefind2.py:22-28]"]
        C --> E["get_differences() [basefind2.py:22-28]"]
    end

    subgraph "Pattern Matching & Derivation"
        D --> F["ptr_diffs.tobytes() [basefind2.py:75]"]
        E --> G["str_diffs slice [basefind2.py:83]"]
        G --> H["fastsearch find() [basefind2.py:84]"]
        H --> I["Offset Calculation [basefind2.py:90]"]
    end

    subgraph "Validation"
        I --> J["count_str() [basefind2.py:32-41]"]
    end
```

Sources: [basefind2.py:4-98]()

---

### 2.1 Extraction: Pointers and Strings

The pipeline begins by parsing the raw binary contents to locate candidate 32-bit little-endian pointers and printable ASCII strings. Pointers are extracted by scanning every 4-byte aligned offset, unpacking them via `struct.unpack("<L", ...)`, deduplicating, and sorting the results [basefind2.py:4-11]. Strings are identified using a regular expression that matches sequences of printable characters meeting a configurable minimum length (`str_len`) [basefind2.py:13-20].

For detailed implementation and parsing mechanics, see [Extraction: Pointers and Strings](#2.1).

Sources: [basefind2.py:4-20]()

---

### 2.2 Difference Arrays and Pattern Matching

Once pointers and strings are isolated, `basefind2.py` computes sequential delta (difference) arrays for both sets using `get_differences()` [basefind2.py:22-28]. By converting the pointer differences into a raw byte array (`ptr_diffs_b`), the algorithm leverages Python's optimized `stringlib` `find` routine (a hybrid Boyer-Moore and Horspool implementation) to rapidly locate string difference windows (`str_diffs`) within the pointer differences [basefind2.py:72-84]. Matches yield candidate base offsets [basefind2.py:90].

For an in-depth breakdown of delta array generation and pattern matching, see [Difference Arrays and Pattern Matching](#2.2).

Sources: [basefind2.py:22-28](), [basefind2.py:72-90]()

---

### 2.3 Candidate Validation and Scoring

To filter out false positives among the derived offset candidates, `basefind2.py` invokes `count_str()` [basefind2.py:32-41]. This validation routine samples the identified pointer array at a configurable interval (`samplerate`) to verify how many expected string pointers actually exist at the calculated base offset [basefind2.py:35-41]. The final score is expressed as a confidence percentage relative to the total number of extracted strings [basefind2.py:96].

For details on sampling tradeoffs and confidence metrics, see [Candidate Validation and Scoring](#2.3).

Sources: [basefind2.py:32-41](), [basefind2.py:96-97]()

---

### 2.4 Tuning and Performance

The performance and accuracy of `basefind2.py` depend heavily on command-line arguments: minimum string length (`-sl`), difference window length (`-dl`), and validation sample rate (`-s`) [basefind2.py:48-50]. Lower sample rates increase accuracy at the cost of execution time, while difference window lengths dictate pattern uniqueness and memory overhead during `tobytes()` conversion [basefind2.py:74-75].

For a complete analysis of parameter tuning, runtime complexity, and memory considerations, see [Tuning and Performance](#2.4).

Sources: [basefind2.py:43-56](), [basefind2.py:74-75]()

---

# Page: Extraction: Pointers and Strings

# Extraction: Pointers and Strings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [basefind2.py](basefind2.py)

</details>



## Purpose and Scope

The extraction phase is the initial data-gathering stage in `basefind2`. Its primary responsibility is to ingest raw binary data and extract two distinct collections: potential 32-bit memory addresses (pointers) and printable ASCII string offsets. These extracted collections form the foundation for difference array generation and subsequent base address correlation. 

This document details the implementation of the two core extraction functions: `get_pointers` and `get_strings`, located in [basefind2.py:4-20]().

---

## Pointer Extraction Implementation (`get_pointers`)

The `get_pointers` function scans a raw binary buffer to extract 32-bit unsigned integers, which are treated as potential memory pointers [basefind2.py:4-11](). 

### Algorithm Details

1. **Sliding Window Scan**: The function iterates over the binary content from byte `0` to `len(file) - 4`, advancing in increments of 4 bytes to align with 32-bit boundaries [basefind2.py:6-6]().
2. **Little-Endian Unpacking**: At each 4-byte offset, `struct.unpack` parses the bytes into a 32-bit unsigned integer using the little-endian format specifier (`<L`) [basefind2.py:7-7]().
3. **Deduplication**: Extracted integer values are inserted into a Python `set()` to automatically discard duplicate pointers, significantly reducing the size of the subsequent difference array [basefind2.py:5-5](), [basefind2.py:8-8]().
4. **Sorting**: The unique set of pointers is converted into a Python list and sorted in ascending order [basefind2.py:9-11](). Sorting is a mandatory prerequisite for generating monotonic difference arrays in downstream processing.

```python
def get_pointers(file):
    pointers = set()
    for offset in range(0, len(file) - 4, 4):
        ptr = struct.unpack("<L", file[offset : offset + 4])[0]
        pointers.add(ptr)
    pointers = list(pointers)
    pointers.sort()
    return pointers
```
*Sources: [basefind2.py:4-11]()*

### Pointer Extraction Data Flow

The diagram below maps the conceptual stages of pointer extraction to their concrete code entities in `basefind2.py`.

```mermaid
graph TD
    BinaryBuffer["Binary Buffer (file)"] --> OffsetLoop["Offset Iterator: for offset in range(0, len(file) - 4, 4)"]
    OffsetLoop --> UnpackOp["Little-Endian Unpack: struct.unpack(<L, file[offset : offset + 4])"]
    UnpackOp --> SetCollection["Deduplication Set: pointers.add(ptr)"]
    SetCollection --> ListSort["List Conversion and Sort: pointers.sort()"]
    ListSort --> SortedPointers["Sorted Pointers Array (pointers)"]
```
*Sources: [basefind2.py:4-11]()*

---

## String Extraction Implementation (`get_strings`)

The `get_strings` function scans the binary buffer for contiguous sequences of printable ASCII characters meeting a configurable minimum length threshold [basefind2.py:13-20]().

### Algorithm Details

1. **Regular Expression Construction**: A byte-string regular expression is dynamically constructed using the specified `min_length` (`str_len`): `b"[ -~\\t\\r\\n]{%d,}"` [basefind2.py:14-14](). 
   * `[ -~]` matches all printable ASCII characters (space through tilde).
   * `\\t\\r\\n` includes horizontal tabs, carriage returns, and line feeds.
   * `{%d,}` enforces the minimum length constraint.
2. **Compilation**: The regular expression is compiled via `re.compile` [basefind2.py:15-15]().
3. **Match Iteration**: The `pattern.finditer(file)` method yields match objects across the binary blob without loading all string contents into intermediate memory structures [basefind2.py:18-18]().
4. **Offset Recording**: For each match, the starting byte offset (`m.start()`) is appended to the `strings` list [basefind2.py:19-19](). Storing offsets rather than string contents minimizes memory usage.

```python
def get_strings(file, min_length):
    regexp = b"[ -~\\t\\r\\n]{%d,}" % min_length 
    pattern = re.compile(regexp)

    strings = []
    for m in pattern.finditer(file):
        strings.append(m.start())
    return strings
```
*Sources: [basefind2.py:13-20]()*

### String Extraction Data Flow

The diagram below bridges the conceptual string scanning workflow to its implementation in `basefind2.py`.

```mermaid
graph TD
    BinaryInput["Binary Buffer (file)"] --> RegExCompile["Compiled Pattern: re.compile(b'[ -~\\t\\r\\n]{min_length,}')"]
    RegExCompile --> MatchIter["Match Iterator: pattern.finditer(file)"]
    MatchIter --> RecordOffset["Extract Start Offset: m.start()"]
    RecordOffset --> StringsList["String Offsets Collection (strings)"]
```
*Sources: [basefind2.py:13-20]()*

---

## Integration in Main Pipeline

During execution, the main script reads the target file into memory and invokes both extraction routines sequentially [basefind2.py:58-67]().

| Extraction Function | Input Parameter | Output Type | Primary Purpose |
| :--- | :--- | :--- | :--- |
| `get_pointers` [basefind2.py:4-11]() | Raw binary `bytes` [basefind2.py:58-59]() | Sorted `list` of `int` [basefind2.py:9-11]() | Identifies 32-bit aligned numeric values for pointer delta analysis. |
| `get_strings` [basefind2.py:13-20]() | Raw binary `bytes` and `min_length` [basefind2.py:13-13]() | `list` of `int` offsets [basefind2.py:17-20]() | Identifies valid text segments to correlate against address space. |

*Sources: [basefind2.py:4-20](), [basefind2.py:58-67]*

---

# Page: Difference Arrays and Pattern Matching

# Difference Arrays and Pattern Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [basefind2.py](basefind2.py)

</details>



## Purpose and Scope
This page details the core pattern-matching engine of `basefind2`. Specifically, it covers how consecutive deltas (differences) are computed for both pointers and string offsets using `get_differences`, how these numerical arrays are serialized into byte strings, and how Python's built-in `fastsearch` mechanism (`bytes.find`) is leveraged to locate string difference windows inside pointer difference arrays. Finally, it explains the mathematical derivation of candidate base addresses from these matched windows.

---

## Generating Difference Arrays (`get_differences`)

To identify structural similarities between pointer layouts and string layouts without scanning every potential base address brute-force style, `basefind2` transforms ordered lists of integers into delta arrays. 

The function `get_differences` [basefind2.py:22-28]() accepts a sorted list of integers (`ptrs` or `strs`) and returns an `array.array` of type `"L"` (32-bit unsigned long integers) representing the difference between each consecutive element:

```python
def get_differences(ptrs):
    differences = array.array("L")
    last = 0
    for ptr in ptrs:
        differences.append(ptr - last)
        last = ptr
    return differences
```

When applied to both string positions (`strs`) and pointers (`ptrs`), this yields `str_diffs` and `ptr_diffs` [basefind2.py:69-70](). Because relative distances between strings and the pointers referencing them tend to remain invariant under relocation, these difference arrays serve as stable fingerprints.

Sources: [basefind2.py:22-28](), [basefind2.py:69-70]()

---

## Byte Conversion and Fast Search (`fastsearch`)

To perform rapid substring searching on large numeric sequences, `basefind2` serializes the 32-bit unsigned long difference arrays into raw byte buffers using the `.tobytes()` method [basefind2.py:74-75]():

```python
ptrs_b = array.array("L", ptrs).tobytes()
ptr_diffs_b = ptr_diffs.tobytes()
```

By converting `ptr_diffs` into `ptr_diffs_b`, the script enables the use of Python's highly optimized `stringlib/fastsearch.h` implementation (a hybrid Boyer-Moore and Horspool algorithm) via the standard `bytes.find()` method [basefind2.py:72-74]().

During the main scanning loop, windows of string differences of length `DIFFLENGTH` (`args.dl`) are extracted, converted to bytes, and queried against the pointer difference byte array [basefind2.py:80-84]():

```python
for si in range(0, len(str_diffs) - diff_len):
    str_b = str_diffs[si : si + diff_len].tobytes()
    pi = ptr_diffs_b.find(str_b)
```

Sources: [basefind2.py:72-76](), [basefind2.py:80-84]()

---

## Candidate Offset Derivation

When `bytes.find()` successfully locates a matching window of string differences within the pointer differences, `pi` contains the byte offset of the match. 

1. **Index Scaling**: Because `ptr_diffs_b` is a raw byte representation of a 32-bit integer array (`array.array("L"`), the byte index `pi` must be scaled back to the element index by dividing by the item size [basefind2.py:89]():
   ```python
   pi //= ptr_diffs.itemsize
   ```
2. **Offset Calculation**: The candidate base address offset is then derived by taking the difference between the pointer value at the matched index (`ptrs[pi]`) and the string position at the current sequence index (`strs[si]`) [basefind2.py:90]():
   ```python
   offset = ptrs[pi] - strs[si]
   ```

If the calculated `offset` is negative or has already been evaluated (`offset in found`), it is skipped [basefind2.py:92-93](); otherwise, it proceeds to candidate validation and scoring [basefind2.py:96-98]().

Sources: [basefind2.py:89-98]()

---

## Data Flow and Pattern Matching Architecture

The following diagram illustrates the transformation pipeline from raw extracted offsets through difference array generation, byte serialization, and fastsearch window matching to candidate offset derivation.

```mermaid
graph TD
    subgraph "Extraction Space"
        A["get_strings()"] -->|strs list| C["get_differences()"]
        B["get_pointers()"] -->|ptrs list| D["get_differences()"]
    end

    subgraph "Difference Array Space"
        C --> E["str_diffs array.array"]
        D --> F["ptr_diffs array.array"]
    end

    subgraph "Serialization & Pattern Matching"
        E -->|si : si + diff_len| G["str_b bytes"]
        F -->|tobytes()| H["ptr_diffs_b bytes"]
        G --> I["ptr_diffs_b.find(str_b)"]
        H --> I
    end

    subgraph "Candidate Derivation"
        I -->|byte index pi| J["pi //= ptr_diffs.itemsize"]
        J --> K["offset = ptrs[pi] - strs[si]"]
        K --> L["count_str() Validation"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
    style K fill:none,stroke:#000,stroke-width:1px
    style L fill:none,stroke:#000,stroke-width:1px
```

Sources: [basefind2.py:4-28](), [basefind2.py:69-90]()

---

# Page: Candidate Validation and Scoring

# Candidate Validation and Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [basefind2.py](basefind2.py)

</details>



## Purpose and Scope

Once a potential base address candidate offset is derived from difference matching, `basefind2` must validate how well this candidate fits the entire binary file. This leaf page covers the implementation of the `count_str` validation function, the calculation of the confidence percentage, and the runtime/accuracy tradeoffs associated with the sampling rate (`SAMPLERATE`).

Sources: `[basefind2.py:32-41]()`, `[basefind2.py:96-97]()`

---

## Validation Implementation: `count_str`

To avoid verifying every single string offset against the pointer table—which would be computationally expensive—`basefind2` employs a step-wise sampling validation routine via the `count_str` function.

The function signature and logic are defined as follows:

```python
def count_str(ptrs, strs, offset, samplerate):
    c = 0
    lastptr = 0
    for si in range(0, len(strs), samplerate):
        ptr = ptrs.find(struct.pack("<L", strs[si] + offset), lastptr)
        if ptr == -1:
            continue
        lastptr = ptr
        c += 1
    return c * samplerate
```

### Key Mechanics:
1. **Ordered Traversal**: Since both `ptrs` and `strs` are ordered collections, `count_str` exploits this property by maintaining a `lastptr` index for string/pointer lookups, allowing sequential fast-searching `[basefind2.py:30-40]()`.
2. **Sampling Step**: Instead of checking every string, it steps through the string array using the specified `samplerate` (`range(0, len(strs), samplerate)`) `[basefind2.py:35]()`.
3. **Little-Endian Packing**: For each sampled string offset, it computes the anticipated relocated address (`strs[si] + offset`) and packs it as a 4-byte little-endian unsigned long (`<L`) to match the binary layout `[basefind2.py:36]()`.
4. **Extrapolation**: The number of successful matches (`c`) is multiplied by the `samplerate` to estimate the total matching strings across the entire binary `[basefind2.py:41]()`.

```mermaid
graph TD
    A["Start count_str"] --> B["Loop si in range(0, len(strs), samplerate)"]
    B --> C["Pack predicted ptr: struct.pack('<L', strs[si] + offset)"]
    C --> D["Search in ptrs_b via find(target, lastptr)"]
    D --> E{"Found? (ptr != -1)"}
    E -- "Yes" --> F["Update lastptr = ptr", "Increment c += 1"]
    E -- "No" --> B
    F --> B
    B -- "End of Loop" --> G["Return c * samplerate"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
Sources: `[basefind2.py:30-41]()`

---

## Confidence Percentage and Scoring Output

After a candidate offset is identified and determined to be non-negative and unique (`offset >= 0 and offset not in found`), the validation score is computed as a confidence percentage `[basefind2.py:92-98]()`.

The score represents the ratio of successfully verified string pointers relative to the total number of extracted strings, scaled to a percentage:

$$\text{percent} = \frac{\text{count\_str}(\text{ptrs\_b}, \text{strs}, \text{offset}, \text{samplerate})}{\text{len}(\text{strs})} \times 100$$

This metric is formatted and printed to standard output with two decimal places along with the candidate offset `[basefind2.py:96-97]`:

```python
percent = count_str(ptrs_b, strs, offset, samplerate) / len(strs) * 100
print(f"possible offset 0x{offset:x} {percent:05.2f}%")
```

```mermaid
graph TD
    A["Candidate Offset Discovered"] --> B["Call count_str(ptrs_b, strs, offset, samplerate)"]
    B --> C["Get estimated match count"]
    C --> D["Divide by total len(strs)"]
    D --> E["Multiply by 100 to get percent"]
    E --> F["Print 'possible offset 0x... XX.XX%'"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
Sources: `[basefind2.py:92-98]()`

---

## Samplerate Tradeoffs

The `-s` (`SAMPLERATE`) command-line argument directly controls the density of the validation pass. By default, `samplerate` is set to `20` `[basefind2.py:50]`.

### Tradeoff Analysis:
- **High Samplerate (e.g., larger values like 50 or 100)**:
  - *Pros*: Faster execution time because fewer string lookups are performed during `count_str`.
  - *Cons*: Lower accuracy in confidence scoring due to sparse sampling; potential to miss anomalies or yield less precise percentage metrics.
- **Low Samplerate (e.g., smaller values like 1 or 5)**:
  - *Pros*: High-fidelity validation, checking a larger proportion of pointers, leading to reliable confidence percentages.
  - *Cons*: Slower execution speed, as more iterations of byte-pattern searching are executed.

Sources: `[basefind2.py:32-41]`, `[basefind2.py:50]()`

---

# Page: Tuning and Performance

# Tuning and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [basefind2.py](basefind2.py)

</details>



## Purpose and Scope

This page details the configuration parameters available in `basefind2.py` and their direct impact on runtime efficiency, matching accuracy, and memory consumption. The algorithm relies on correlation between string offsets and pointer differences, making parameter tuning crucial for balancing execution speed against false-positive/false-negative rates on arbitrary flat 32-bit binaries.

Sources: [basefind2.py:43-56](), [README.md:1-8]()

---

## Command-Line Parameters

The command-line interface provides three core tuning parameters handled via `argparse` [basefind2.py:43-52]:

*   `STRLENGTH` (`-sl`, default: `10`): Sets the minimum length for printable string extraction [basefind2.py:48].
*   `DIFFLENGTH` (`-dl`, default: `10`): Sets the number of consecutive difference elements matched via substring searching [basefind2.py:49].
*   `SAMPLERATE` (`-s`, default: `20`): Sets the stride used when validating candidate base addresses [basefind2.py:50].

### Parameter Impact Analysis

| Parameter | Code Variable | Default | Higher Value Effect | Lower Value Effect |
| :--- | :--- | :--- | :--- | :--- |
| `STRLENGTH` | `str_len` [basefind2.py:54] | `10` | Fewer, higher-quality strings; faster initial regex extraction; risks missing short embedded strings. | More strings found; increases memory usage and difference array size; higher noise level. |
| `DIFFLENGTH` | `diff_len` [basefind2.py:55] | `10` | Fewer false positive candidate matches; stricter requirement; can fail if binary diff runs are short. | More candidate matches found; faster individual match success; higher risk of false-positive offsets. |
| `SAMPLERATE` | `samplerate` [basefind2.py:56] | `20` | Faster validation phase (`count_str` steps through fewer elements); coarser confidence percentage resolution. | Slower validation phase; checks every string (`samplerate=1`); maximum precision for confidence scoring. |

```mermaid
graph TD
    CLI["argparse.ArgumentParser"] -->|"args.sl"| get_strings["get_strings()"]
    CLI -->|"args.dl"| DiffMatch["ptr_diffs_b.find()"]
    CLI -->|"args.s"| count_str["count_str()"]
    get_strings -->|"str_diffs"| get_differences["get_differences()"]
    get_differences -->|"str_b"| DiffMatch
    DiffMatch -->|"pi, offset"| count_str
```
*Figure 1: Parameter influence and data flow across detection pipeline functions.*

Sources: [basefind2.py:13-56](), [basefind2.py:79-98]()

---

## Runtime Performance and Algorithm Scaling

The runtime of `basefind2.py` is dominated by three computational steps:
1.  **Regex String Scanning:** `get_strings()` uses `re.compile()` to find matching byte patterns across the entire binary buffer [basefind2.py:13-20].
2.  **Difference Array Search:** The main loop iterates through `str_diffs` and executes Python's internal `fastsearch` via `ptr_diffs_b.find(str_b)` [basefind2.py:80-84]. This implements a Boyer-Moore-Horspool hybrid search over binary blobs [basefind2.py:72-73].
3.  **Validation Sampling:** For each valid difference match, `count_str()` scans through the pointer collection at stride intervals specified by `samplerate` [basefind2.py:32-41].

Increasing `DIFFLENGTH` reduces the frequency of successful `find()` calls inside the main loop, decreasing false candidates but occasionally requiring larger difference windows to uniquely isolate the correct base address. Conversely, reducing `SAMPLERATE` to `1` forces `count_str()` to check every single extracted string against the pointer map, which significantly increases CPU time during the validation phase [basefind2.py:35-41].

Sources: [basefind2.py:32-41](), [basefind2.py:72-84]()

---

## Memory Considerations

`basefind2.py` loads the target binary completely into RAM as a byte string via `f.read()` [basefind2.py:58-59]. In addition to the raw file buffer, several internal data structures are allocated in memory:

*   `pointers`: A Python `set` of 32-bit integers, subsequently converted to a sorted `list` [basefind2.py:4-11].
*   `strs`: A `list` of integer offsets where valid strings begin [basefind2.py:13-20].
*   `str_diffs` / `ptr_diffs`: `array.array("L")` instances storing difference values [basefind2.py:22-28].
*   `ptrs_b` / `ptr_diffs_b`: Raw byte representations (`bytes`) generated via `.tobytes()` to feed the fastsearch engine [basefind2.py:74-75].

```mermaid
graph TD
    File["f.read() file buffer bytes"] --> get_pointers["get_pointers() ptrs set/list"]
    File --> get_strings["get_strings() strs list"]
    get_pointers --> ptr_diffs["get_differences() ptr_diffs array.array"]
    get_strings --> str_diffs["get_differences() str_diffs array.array"]
    ptr_diffs --> ptrs_b["tobytes() ptrs_b bytes"]
    ptr_diffs --> ptr_diffs_b["tobytes() ptr_diffs_b bytes"]
```
*Figure 2: Memory allocation flow from raw file buffer to byte-array search buffers.*

For large firmware binaries (e.g., binaries with hundreds of thousands of pointers and tens of thousands of strings like the `FWSector` example with 290,797 pointers) [README.md:38], these structures consume tens of megabytes of memory. Because Python integer objects and list structures have high memory overhead, lowering `STRLENGTH` drastically increases the count of extracted strings, creating massive `str_diffs` arrays and increasing garbage collection pressure and overall RAM usage.

Sources: [basefind2.py:4-28](), [basefind2.py:58-75](), [README.md:37-38]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [basefind2.py](basefind2.py)

</details>



This page provides formal technical definitions for core concepts, data structures, and functions used across the `basefind2` codebase. It serves as a reference manual linking high-level reverse engineering terminology to concrete Python implementations and functions.

## Core Terminology and Code Mappings

### Flat Binary
A raw, unformatted memory dump, firmware image, or executable binary lacking complex container headers (like ELF or PE headers) where code and data reside at raw physical offsets corresponding directly or linearly to memory layouts.
* Code Context: Scanned directly via file reading routines [basefind2.py:44-59]().

### Base Address
The target memory address loaded into memory where the binary's image mapping begins. It is calculated by subtracting a discovered string offset from a corresponding pointer value (`offset = ptrs[pi] - strs[si]`) [basefind2.py:90]().

### Pointer
A 32-bit unsigned integer value representing a memory address within the binary. Pointers are extracted by scanning the binary in 4-byte increments, unpacking little-endian formats (`<L`), deduplicating, and sorting [basefind2.py:4-11]().
* Implementation: `get_pointers(file)` [basefind2.py:4-11]().

### Difference Array (`get_differences`)
An array containing the mathematical deltas between consecutive sorted elements (either pointers or string offsets). This transforms absolute positions into relative distance profiles, allowing pattern matching invariant of absolute relocations.
* Implementation: `get_differences(ptrs)` [basefind2.py:22-28]().

### Fastsearch
Python’s internal `stringlib` search implementation (a hybrid of Boyer-Moore and Horspool algorithms) accessed via `.find()` on byte arrays (`ptr_diffs_b.find(str_b)`) [basefind2.py:72-84](). It provides high-performance substring searching over binary difference arrays.

### Samplerate (`SAMPLERATE`)
A performance tuning factor (`-s` / `--s`) that determines validation density during candidate scoring [basefind2.py:32-41,50](). Instead of verifying every string match, `count_str` checks every `samplerate`-th element and scales the final score back up [basefind2.py:35-41]().

Sources: [basefind2.py:4-98](), [README.md:1-50]()

---

## Architectural Mapping Diagrams

The following diagrams bridge natural language engineering concepts to their exact code entity locations in `basefind2.py`.

### Diagram 1: Extraction and Delta Generation Pipeline

```mermaid
graph TD
    "RawFile"["Raw File Stream basefind2.py:58"] --> "GetPtrs"["get_pointers basefind2.py:4"]
    "RawFile"["Raw File Stream basefind2.py:58"] --> "GetStrs"["get_strings basefind2.py:13"]
    "GetPtrs" --> "SortPtrs"["Sorted Pointers array basefind2.py:10"]
    "GetStrs" --> "SortStrs"["Sorted String Offsets basefind2.py:18"]
    "SortPtrs" --> "PtrDiffs"["get_differences ptrs basefind2.py:22"]
    "SortStrs" --> "StrDiffs"["get_differences strs basefind2.py:22"]
```
Sources: [basefind2.py:4-28](), [basefind2.py:58-70]()

### Diagram 2: Search, Candidate Derivation, and Validation Flow

```mermaid
graph TD
    "StrDiffsBytes"["str_diffs slice bytes basefind2.py:83"] --> "FastSearch"["ptr_diffs_b.find str_b basefind2.py:84"]
    "PtrDiffsBytes"["ptr_diffs.tobytes basefind2.py:75"] --> "FastSearch"
    "FastSearch" --> "DeriveOffset"["offset = ptrs[pi] - strs[si] basefind2.py:90"]
    "DeriveOffset" --> "Validate"["count_str ptrs_b, strs, offset, samplerate basefind2.py:32"]
    "Validate" --> "ScoreOutput"["Confidence Percentage basefind2.py:96"]
```
Sources: [basefind2.py:32-41](), [basefind2.py:72-98]()