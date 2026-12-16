<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-seclab/cpu_rec · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/portability.yml](.github/workflows/portability.yml)
- [README.md](README.md)
- [cpu_rec.c](cpu_rec.c)
- [cpu_rec.py](cpu_rec.py)
- [doc/cpu_rec_sstic_english.md](doc/cpu_rec_sstic_english.md)

</details>



## Purpose and Scope

This page provides formal technical definitions, implementation details, and code pointers for core terms, classes, data structures, and algorithms used across the `cpu_rec` codebase. It serves as a reference manual for developers and security analysts inspecting the statistical recognition pipeline, corpus management tools, and native engine components.

Sources: `cpu_rec.py:1-70`, `cpu_rec.c:1-143`, `doc/cpu_rec_sstic_english.md:1-54`

---

## 1. Core Statistical & Algorithmic Terms

### ISA (Instruction Set Architecture)
The abstract model of a computer processor defining its instruction set, registers, and memory addressing modes. In `cpu_rec`, the ISA represents the target of statistical classification [doc/cpu_rec_sstic_english.md:6-13].

### Bigram / Trigram
Sequences of 2 or 3 consecutive bytes extracted from a binary stream. The recognition engine counts occurrences of these byte tuples to build frequency tables (`m2` and `m3`) that capture instruction decoding patterns [doc/cpu_rec_sstic_english.md:43-44, cpu_rec.c:25-32].

### KL Divergence (Kullback-Leibler Divergence)
An asymmetric statistical measure of how one probability distribution (the target binary `P`) diverges from a second expected probability distribution (the corpus reference `Q`). Computed in `KLdivergence()` to score architectural similarity [doc/cpu_rec_sstic_english.md:35-37, cpu_rec.c:118-126].

### Cross-Entropy
A measure derived from the divergence between distributions, used by `MarkovCrossEntropy` models to evaluate how well a reference corpus model predicts the byte sequences observed in an unknown sample [doc/cpu_rec_sstic_english.md:35-37].

### Base_Count Smoothing (`base_count`)
A frequency smoothing parameter added to ngram counts (e.g., `base` in `make_frequencies`) to avoid zero-probability divisions and manage sparse training data across underrepresented architectures [doc/cpu_rec_sstic_english.md:44, cpu_rec.c:62-80].

### Shannon Entropy
A measure of the randomness (information density) of data in a given block or sliding window, calculated to flag encrypted or compressed regions (typically where entropy > 0.9) [README.md:101-145].

### Heuristic
Rule-based logic implemented in file analysis and chunk deduction to filter out false positives, resolve conflicting bigram/trigram agreements, and select the largest valid execution chunk [README.md:37-43].

Sources: `cpu_rec.py:1-90`, `cpu_rec.c:18-126`, `doc/cpu_rec_sstic_english.md:6-47`

---

## 2. Architecture & Data Structures

### Corpus
A collection of reference binary samples or compiled instruction extracts categorized by architecture name, stored on disk to train the statistical model [README.md:78-84].

### `.corpus.xz`
The compressed file format used for individual architecture reference signatures within the `cpu_rec_corpus/` directory, compressed using XZ/LZMA [README.md:80-81].

### `eb` / `el` Suffixes
Corpus naming suffixes designating Endianness: `eb` denotes Big-Endian (e.g., `PPCeb`), and `el` denotes Little-Endian (e.g., `PPCel`) [README.md:96, 131].

### `M2` / `M3`
Python data structures (dictionaries or sparse arrays) maintaining frequency counts and probabilities for bigrams and trigrams respectively [doc/cpu_rec_sstic_english.md:43-44].

### `M2C` / `M3C`
Native C preprocessor constants defining the total addressable space for second-order ($256^2 = 65,536$) and third-order ($256^3 = 16,777,216$) n-grams [cpu_rec.c:17-18].

### `BASEDIR`
Macro definition in the native C engine pointing to the uncompressed corpus location (`/tmp/cpu_rec_corpus`) used by `read_corpus()` [cpu_rec.c:5, 82-89].

### `stats.pick`
The serialized Python pickle cache file storing precomputed training statistics to accelerate subsequent analyzer initializations [cpu_rec.py:73].

Sources: `cpu_rec.py:72-90`, `cpu_rec.c:16-116`, `README.md:78-90`

---

## 3. Code Architecture & Classes

### `TrainingData`
Class responsible for managing training corpus entries (`archs`, `files`, `data`), unpacking container formats, extracting specific sections, and dumping raw corpus files [cpu_rec.py:91-141].

### `MarkovCrossEntropy`
Statistical model class that processes byte streams, computes bigram and trigram frequency tables, applies smoothing, and performs predictions using Kullback-Leibler divergence.

### `FileAnalysis`
Core analysis class implementing sliding window algorithms (`sliding_window()`), chunk merging (`merge()`), and heuristic architecture deduction across binary files [README.md:37-43].

### `CPUStatisticalDiscovery`
The integration module class registered with Binwalk, enabling `cpu_rec` to operate as a third-party plugin invoked via the `-%` command-line flag [cpu_rec.py:34-42].

### `which_arch`
Top-level Python API function that accepts a byte string, initializes training data on first invocation, and returns the recognized architecture name or `None` [cpu_rec.py:63-69].

### `load_training`
Initialization function responsible for reading corpus files, invoking caching mechanisms (`stats.pick`), and preparing frequency models.

### `build_default_corpus`
Utility function and pipeline definition used to generate default architecture signatures by extracting `.text` sections from reference binaries [README.md:14-15].

Sources: `cpu_rec.py:34-141`, `README.md:14-68`

---

## 4. Parsing & Integration Entities

### Sliding Window
An analysis technique where `FileAnalysis` steps a fixed-size window across a binary file to compute local n-gram statistics and identify contiguous instruction blocks [doc/cpu_rec_sstic_english.md:14-19].

### Merge / Other Score
Scoring logic used to combine adjacent sliding window detections of the same architecture and evaluate alternative hypotheses ("Other" scores) when no single architecture dominates [README.md:37-43].

### Intel HEX
A file format that conveys binary machine code in ASCII text using hexadecimal values, parsed by `TrainingData.unpack_ihex()` [cpu_rec.py:143-163].

### C-Kermit HEX
An ASCII hexadecimal file transfer and storage format supported alongside Intel HEX during input unpacking [cpu_rec.py].

### `elfesteem`
An external Python library (supporting Python 2 and specific forks like LRGH/elfesteem) used to parse container formats (ELF, PE, Mach-O, COFF) and extract executable text sections [cpu_rec.py:51-56].

### `lief`
A modern multi-format binary parsing library (Python 3) utilized as an alternative to `elfesteem` for extracting text sections from ELF, PE, and Mach-O containers [cpu_rec.py:57-59].

### Binwalk Module
The plugin integration layer that hooks into Binwalk's scanning framework via `CPUStatisticalDiscovery`, reporting block offsets, sizes, Shannon entropy, and detected ISAs [cpu_rec.py:6-42].

### Text Section (`.text`)
The designated executable segment within compiled binary containers (ELF, PE, Mach-O) containing CPU instruction byte streams, targeted for precise corpus extraction [doc/cpu_rec_sstic_english.md:10, 52-54].

Sources: `cpu_rec.py:34-62, 143-163`, `README.md:4-59`, `doc/cpu_rec_sstic_english.md:10-19`

---

## 5. System-to-Code Architecture Mappings

The following diagrams bridge natural language system concepts to their concrete Python and C code entities.

Title: "Natural Language Concepts to Python Code Entities"
```mermaid
graph TD
    A["NaturalLanguage:TrainingCorpus"] -->|ImplementedBy| B["cpu_rec.py:TrainingData"]
    C["NaturalLanguage:StatisticalModel"] -->|ImplementedBy| D["cpu_rec.py:MarkovCrossEntropy"]
    E["NaturalLanguage:SlidingWindowAnalysis"] -->|ImplementedBy| F["cpu_rec.py:FileAnalysis"]
    G["NaturalLanguage:ArchitectureQueryAPI"] -->|ImplementedBy| H["cpu_rec.py:which_arch"]
    I["NaturalLanguage:TrainingLoader"] -->|ImplementedBy| J["cpu_rec.py:load_training"]
    
    style B fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style J fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `cpu_rec.py:63-141`

Title: "Parsers and Integration Modules to Code Entities"
```mermaid
graph TD
    A["SystemConcept:BinwalkPlugin"] -->|ImplementedBy| B["cpu_rec.py:CPUStatisticalDiscovery"]
    C["SystemConcept:IntelHEXParser"] -->|ImplementedBy| D["cpu_rec.py:TrainingData.unpack_ihex"]
    E["SystemConcept:ContainerExtractorElfesteem"] -->|ImplementedBy| F["cpu_rec.py:TrainingData.extract_section_elfesteem"]
    G["SystemConcept:NativeEngineCounter"] -->|ImplementedBy| H["cpu_rec.c:count_ngrams"]
    I["SystemConcept:NativeKLDiv"] -->|ImplementedBy| J["cpu_rec.c:KLdivergence"]

    style B fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style J fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `cpu_rec.py:34-163`, `cpu_rec.c:34-126`