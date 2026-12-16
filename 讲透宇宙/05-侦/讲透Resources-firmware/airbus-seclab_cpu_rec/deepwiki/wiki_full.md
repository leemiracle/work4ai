# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cpu_rec.py](cpu_rec.py)

</details>



`cpu_rec` is a statistical CPU architecture recognition tool designed to identify instruction sets within arbitrary binary blobs [README.md:2-3, cpu_rec.py:4-5]. Developed by Airbus [cpu_rec.py:8], it evaluates statistical properties of instruction byte sequences using Markov cross-entropy and Kullback-Leibler (KL) divergence against a pre-trained corpus of known architectures. It operates as a standalone command-line tool, a Python module via `which_arch()`, or an integrated plugin for `binwalk` [README.md:2-5, cpu_rec.py:6,63-65].

## Repository Layout

The repository is structured into core implementation scripts, the signature corpus, documentation, and CI automation pipelines.

```mermaid
graph TD
    Repo["cpu_rec Repository Root"] --> PyModule["cpu_rec.py"]
    Repo --> CEngine["cpu_rec.c"]
    Repo --> CorpusDir["cpu_rec_corpus/"]
    Repo --> DocDir["doc/"]
    Repo --> GitDir[".github/"]
    
    PyModule --> TData["TrainingData"]
    PyModule --> MCE["MarkovCrossEntropy"]
    PyModule --> FA["FileAnalysis"]
    PyModule --> BinMod["CPUStatisticalDiscovery"]
    
    CEngine --> CNgrams["count_ngrams"]
    CEngine --> CMain["main"]
    
    CorpusDir --> CorpusFiles["85 .corpus.xz Signatures"]
    DocDir --> SSTIC["cpu_rec_sstic_english.md"]
    GitDir --> Workflows["portability.yml & codeql.yml"]
```
Sources: `cpu_rec.py:1-965`, `README.md:1-156`

The primary components of the repository include:
- **`cpu_rec.py`**: The core Python implementation containing the training data parser (`TrainingData`), statistical model (`MarkovCrossEntropy`), sliding-window file analyzer (`FileAnalysis`), and `binwalk` integration module (`CPUStatisticalDiscovery`) [cpu_rec.py:91-965].
- **`cpu_rec.c`**: A high-performance native C implementation of the recognition engine offering faster signature generation and analysis [cpu_rec.c:1-250].
- **`cpu_rec_corpus/`**: A collection of 85 compressed (`.corpus.xz`) and raw signature files representing various instruction set architectures, endianness variants, and control profiles [README.md:78-80].
- **`doc/`**: Research materials, including the SSTIC 2017 presentation paper and slide decks detailing the methodology and evaluation [README.md:155-156].
- **`.github/`**: Continuous integration workflows, including CodeQL static analysis and multi-platform portability tests.

## High-Level Processing Pipeline

The architectural flow of the Python recognition engine chains data extraction, windowing, and probabilistic matching:

```mermaid
graph LR
    Input["Binary Blob / Executable"] --> Unpack["TrainingData.unpack_file()"]
    Unpack --> Window["FileAnalysis.sliding_window()"]
    Window --> Engine["MarkovCrossEntropy.compute_KL()"]
    Engine --> Deduce["FileAnalysis.deduce()"]
    Deduce --> Report["Architecture & Offset Output"]
```
Sources: `cpu_rec.py:108-163`, `cpu_rec.py:350-450`

## Child Pages

For detailed information on specific subsystems, consult the following child pages:

- **[Getting Started and Usage Modes](#1.1)** — Covers installation instructions, corpus placement, command-line interface flags (`-v`, `-f`, `-l`, `-d`), `binwalk` module setup under `$HOME/.config/binwalk/modules`, the Python `which_arch()` API, and expected performance and RAM utilization [README.md:7-76, cpu_rec.py:24-69].
- **[Interpreting Results and Limitations](#1.2)** — Details how to read offset, size, entropy, and architecture analysis outputs, the entropy threshold caveat (`entropy > 0.9` for encrypted or compressed blocks), Mach-O FAT multi-architecture handling, and known false positives such as OCaml bytecode or IA-64 chunks [README.md:92-152].

Sources: `README.md:1-156`, `cpu_rec.py:1-90`

---

# Page: Getting Started and Usage Modes

# Getting Started and Usage Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cpu_rec.py](cpu_rec.py)

</details>



## Purpose and Scope
This page details the installation procedures, corpus placement requirements, command-line interface (CLI) flags, binwalk integration mechanisms, and the programmatic Python application programming interface (`which_arch()`) provided by `cpu_rec`. It also outlines performance and RAM expectations during signature creation and binary analysis.

Sources: `[cpu_rec.py:24-70]`, `[README.md:1-68]()`

---

## Installation and Corpus Placement

`cpu_rec` operates either as a standalone script, a programmatic Python module, or a plugin module for binwalk `[cpu_rec.py:4-6]`, `[README.md:2-5]()`.

### Standalone and Python Module Installation
1. Copy `cpu_rec.py` and the `cpu_rec_corpus` directory into a shared working path `[cpu_rec.py:25-26]`, `[README.md:9-9]()`.
2. If the Python environment lacks the `lzma` module (supported on Python 3 or Python >= 2.4), decompress the `.corpus.xz` files using `unxz` inside `cpu_rec_corpus/` `[cpu_rec.py:27-29]`, `[README.md:10-12]()`.

### Binwalk Module Installation
When integrating into binwalk, the files must reside within the binwalk configuration directory structure `[cpu_rec.py:34-36]`, `[README.md:17-19]()`:
* Target directory: `~/.config/binwalk/modules`
* Prerequisite: A binwalk release containing the patch referenced in binwalk pull request #241 `[cpu_rec.py:37-38]`, `[README.md:21-22]()`.

```mermaid
graph TD
    User["User Environment"] -->|Standalone| StandaloneDir["cpu_rec.py + cpu_rec_corpus/"]
    User -->|Binwalk Plugin| BinwalkDir["~/.config/binwalk/modules/"]
    BinwalkDir --> BinwalkMod["CPUStatisticalDiscovery"]
    StandaloneDir --> StandaloneCore["cpu_rec.py"]
```
Sources: `[cpu_rec.py:24-39]`, `[README.md:7-23]()`

---

## Command-Line Interface (CLI) Flags and Execution Modes

When executed from the shell, `cpu_rec.py` accepts target binaries as positional arguments `[cpu_rec.py:43-44]`, `[README.md:36-37]()`.

| Flag / Argument | Scope | Description |
|-----------------|-------|-------------|
| `-[` / `-%` | Binwalk integration | Registers and triggers `CPUStatisticalDiscovery` during binwalk execution [README.md:26]() |
| `-v` (cumulative) | Standalone / CLI | Increases logging verbosity. Prepending twice (`-v -v`) enables detailed block-level scoring useful for debugging corpus additions [cpu_rec.py:48-50]`, `[README.md:45-48]()` |
| `-l` | Standalone / CLI | Gives priority to `lief` over `elfesteem` for section extraction when `lief` is available under Python 3 [README.md:56-58]() |
| `-d <dir>` | Standalone / CLI | Dumps the compiled training corpus into `<dir>`, allowing reconstruction of the default corpus layout [cpu_rec.py:60-61]`, `[README.md:60-61]()` |

```mermaid
graph TD
    CLI["cpu_rec.py CLI"] -->|"-v -v"| VerboseLog["logging.getLogger('cpu_rec')"]
    CLI -->|"-l"| LiefParser["lief section extractor"]
    CLI -->|"-d <dir>"| CorpusDump["TrainingData.dump()"]
    CLI -->|Binary Files| AnalysisPipeline["FileAnalysis.sliding_window()"]
```
Sources: `[cpu_rec.py:43-62]`, `[README.md:36-62]()`

---

## Python API: `which_arch()`

The programmatic interface exposes the `which_arch()` function to query architecture identification directly from Python code `[cpu_rec.py:63-66]`, `[README.md:63-65]()`.

### API Usage Pattern
```python
from cpu_rec import which_arch

# Precompute training signatures
which_arch()

# Analyze a raw bytestring or file buffer
arch_name = which_arch(b'\x48\x89\xe5...')
print(arch_name)  # Output: 'X86-64' or None
```

### Lifecycle Implementation
1. **Lazy Loading**: Training data is parsed and loaded into memory only on the initial invocation of `which_arch()` `[cpu_rec.py:67-68]`, `[README.md:66-67]()`.
2. **Precomputation Trigger**: Invoking `which_arch()` with no arguments forces corpus compilation and caching before processing inputs `[cpu_rec.py:67-68]`, `[README.md:66-67]()`.

Sources: `[cpu_rec.py:63-69]`, `[README.md:63-76]()`

---

## Performance and Resource Expectations

Memory and CPU profiles scale with the number of active corpus signatures and the size of the target binary stream `[README.md:28-34]()`.

* **Initialization Footprint**: Constructing statistical models for approximately 70 architecture signatures requires around 25 seconds and ~1 GB of RAM on standard host hardware `[README.md:28-30]()`.
* **Throughput**: Binary analysis speed averages approximately 1 minute per megabyte of input data `[README.md:31]()`.
* **Optimization**: Users targeting embedded firmware containing known subsets can prune unused architecture files from `cpu_rec_corpus/` (e.g., removing mainframe or obsolete vector sets like Cray or MMIX) to reduce startup overhead `[README.md:32-34]()`.

Sources: `[README.md:28-34]()`

---

# Page: Interpreting Results and Limitations

# Interpreting Results and Limitations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/cpu_rec_sstic_english.md](doc/cpu_rec_sstic_english.md)

</details>



## Purpose and Scope

This page details how to read, interpret, and validate the output generated by `cpu_rec` (both in standalone mode and as a binwalk module via `-%`) [README.md:26-43](). It covers the structural meaning of output fields (decimal/hex offsets, chunk sizes, architectures, and Shannon entropy values), crucial operational caveats such as the `> 0.9` entropy threshold for encrypted or compressed data [README.md:140-146](), handling multi-architecture files like Mach-O FAT binaries [README.md:150-151](), and known false positives involving specific architectures and pseudo-targets (such as OCaml, IA-64, and ALPHA chunks) [README.md:114-124,147-149]().

Sources: `README.md:26-152`, `doc/cpu_rec_sstic_english.md:46-54`

---

## Output Format and Fields

When `cpu_rec` executes within binwalk or analyzes a file, it divides the input binary into sliding windows and evaluates statistical signatures using bigram and trigram Kullback-Leibler Divergence (KLD) [doc/cpu_rec_sstic_english.md:35-46](). The reported output format uses a structured table displaying chunk offsets, sizes, recognized architectures, and calculated Shannon entropy [README.md:99-138]().

```
DECIMAL       HEXADECIMAL     DESCRIPTION
--------------------------------------------------------------------------------
0             0x0             None (size=0x5800, entropy=0.620536)
22528         0x5800          PPCel (size=0x4c800, entropy=0.737337)
335872        0x52000         None (size=0x23800, entropy=0.731620)
```

### Field Breakdown

| Field | Description | Code / Analytical Significance |
| :--- | :--- | :--- |
| `DECIMAL` | Byte offset from the start of the file (base 10). | Indicates the exact starting boundary of the analyzed chunk. |
| `HEXADECIMAL` | Byte offset from the start of the file (base 16). | Aligns with memory maps and disassembler base addresses. |
| `DESCRIPTION` | Recognized architecture name or `None`, alongside `size` and `entropy`. | Combines the classification result from `FileAnalysis` with local Shannon entropy metrics. |
| `size` | Length of the contiguous block assigned to the architecture or `None` (in hex bytes). | Denotes the extent of the detected instruction stream or unclassified region. |
| `entropy` | Local Shannon entropy calculated over the sliding window block. | Measures randomness ($0.0$ to $1.0$); values approaching $1.0$ signify high randomness. |

Sources: `README.md:92-138`, `doc/cpu_rec_sstic_english.md:35-46`

---

## Entropy Analysis and the 0.9 Caveat

Before relying on architecture classifications, `cpu_rec` requires an evaluation of local Shannon entropy [README.md:140-143](). Because `cpu_rec` relies on the statistical structure of instruction decoders and opcode distribution [doc/cpu_rec_sstic_english.md:16-20](), it assumes that the underlying stream consists of structured machine code.

```mermaid
graph TD
    InputData["Input Binary Block"] --> EntropyCheck{"Shannon Entropy > 0.9?"}
    EntropyCheck -- "Yes" --> EncryptedOrCompressed["Encrypted or Compressed Data (Meaningless Results)"]
    EntropyCheck -- "No" --> StatAnalysis["KLD N-Gram Statistical Analysis"]
    StatAnalysis --> OutputMatch["Classified Architecture or None"]

    subgraph CodeSpace
    EntropyCheck --> CPUStatDisc["CPUStatisticalDiscovery"]
    StatAnalysis --> FileAn[FileAnalysis.sliding_window]
    end
```
*Figure 1: Entropy evaluation data flow bridging natural language inspection concepts to `CPUStatisticalDiscovery` and `FileAnalysis` components.*

Sources: `README.md:140-146`, `doc/cpu_rec_sstic_english.md:16-20`

### The 0.9 Threshold Rule
* **Entropy $\le 0.9$**: The data contains sufficient redundancy and non-uniform byte distributions to perform meaningful n-gram frequency analysis.
* **Entropy $> 0.9$**: The block is highly likely to be compressed (e.g., zlib, lzma) or encrypted (e.g., AES, RC4). Statistical recognition will yield false or meaningless architectural matches because encrypted or compressed byte streams approximate a uniform random distribution [README.md:144-146]().

Sources: `README.md:140-146`

---

## Multi-Architecture Containers (Mach-O FAT)

Complex container formats such as Mach-O FAT (universal binaries) bundle machine code for multiple distinct CPU architectures within a single file [README.md:150-151]() (e.g., combining PowerPC and x86 executables in `Mach-O/OSXII`) [README.md:125-138]().

```mermaid
graph TD
    MachOFile["Mach-O FAT Universal Binary"] --> ChunkPPC["Offset 0x1800: PPCeb (size=0x1b800)"]
    MachOFile --> ChunkGap1["Offset 0x1D000: None (size=0xd000)"]
    MachOFile --> ChunkX86["Offset 0x2A000: X86 (size=0x2000)"]
    MachOFile --> ChunkX64["Offset 0x2C800: X86-64 (size=0x800)"]

    subgraph CodeEntitySpace
        ChunkPPC --> FileAnalysisMatch["FileAnalysis.merge()"]
        ChunkX86 --> FileAnalysisMatch
        ChunkX64 --> FileAnalysisMatch
    end
```
*Figure 2: Multi-architecture container parsing mapping physical offsets to `FileAnalysis` merge logic.*

When scanning such files, `cpu_rec` detects transitions between different instruction sets by evaluating sliding window agreement across boundaries [README.md:130-138](). Analysts must inspect intermediate `None` chunks separating valid code regions to identify padding, headers, or resource sections.

Sources: `README.md:125-138,150-151`

---

## Known False Positives and Artifacts

Because `cpu_rec` is a heuristic classifier operating on bigram and trigram frequency distributions [doc/cpu_rec_sstic_english.md:35-46](), certain code structures and pseudo-targets are prone to misclassification or spurious detections.

### 1. Small Chunk Misclassifications (ALPHA / VAX / Other RISC)
During the analysis of specific binaries (such as `ALPHA/NTDLL.DLL`), small internal chunks are occasionally misidentified as alternate architectures (e.g., fleetingly registering as `VAX` or unrelated instruction sets for brief window sizes) [README.md:114-124,147-149](). These isolated short-span outputs should be treated as noise and ignored unless supported by larger contiguous blocks [README.md:147-149]().

### 2. Bytecode and Compiler Variance (OCaml, WASM, cc65)
Virtual machine bytecodes and heavily constrained compilers alter standard instruction frequencies:
* **OCaml / WASM**: Stack-based or register-virtualized bytecodes exhibit statistical profiles that may collide with embedded or vintage architectures.
* **Compiler-Specific Variants**: Code generated by specialized toolchains (e.g., `#6502#cc65`) diverges significantly from standard native assembly profiles, occasionally reducing classification confidence.

### 3. IA-64 and VLIW Padding
Explicitly bundled architectures like Intel Itanium (IA-64) utilize fixed-template instruction bundles containing extensive stop-bits and alignment padding, which can trigger ambiguous bigram/trigram agreement checks if the sliding window spans bundle boundaries.

Sources: `README.md:114-124,140-149`, `doc/cpu_rec_sstic_english.md:46-54`

---

# Page: Recognition Engine (cpu_rec.py)

# Recognition Engine (cpu_rec.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpu_rec.py](cpu_rec.py)

</details>



The core recognition engine of `cpu_rec` is implemented in `cpu_rec.py`. It provides statistical CPU architecture recognition for arbitrary binary blobs, operating either as a standalone CLI utility, a Python library via `which_arch()`, or as a plugin module for `binwalk` [cpu_rec.py:1-70](). The engine leverages n-gram frequency analysis and Kullback-Leibler (KL) divergence against a precompiled training corpus to identify machine instructions without relying on traditional disassemblers or header metadata [cpu_rec.py:43-55]().

Sources: `[cpu_rec.py:1-70]()`

## End-to-End Pipeline Overview

The pipeline coordinates container parsing, sliding window chunking, statistical profiling, and heuristic refinement. When an input file or byte stream is provided, `TrainingData` unpacks and extracts relevant text sections [cpu_rec.py:108-141](). The recognition engine then scans the data using `FileAnalysis` over variable window sizes, applying `MarkovCrossEntropy` models to compute cross-entropy scores against known architectures [cpu_rec.py:43-55]().

```mermaid
graph TD
    subgraph "Container Layer"
        A["Raw Binary / File"] --> B["TrainingData.unpack_file()"]
        B --> C["TrainingData.extract_section_elfesteem()"]
    end
    subgraph "Analysis Layer"
        C --> D["FileAnalysis.sliding_window()"]
        D --> E["MarkovCrossEntropy.predict()"]
    end
    subgraph "Decision Layer"
        E --> F["FileAnalysis.deduce()"]
        F --> G["which_arch() / CPUStatisticalDiscovery"]
    end
```
Sources: `[cpu_rec.py:43-55]`, `[cpu_rec.py:91-141]()`

## 2.1 Statistical Model: N-grams and KL Divergence

The statistical backend evaluates instruction byte patterns using bigram and trigram frequency distributions. By smoothing frequency counts with a base parameter (`base_count`), the model computes Kullback-Leibler divergence and cross-entropy against trained corpus profiles to score candidate instruction sets robustly against noise and varying operand structures.

For details, see [Statistical Model: N-grams and KL Divergence](#2.1).

Sources: `[cpu_rec.py:1-70]()`

## 2.2 File Analysis: Sliding Window, Heuristics, Merging

To handle mixed files, firmware images, and binaries with data sections, `FileAnalysis` employs sliding windows ranging from `0x40` to `0x1000` bytes. It combines bigram and trigram agreement checks with architecture-specific heuristics to merge adjacent scoring blocks and isolate valid executable code chunks.

For details, see [File Analysis: Sliding Window, Heuristics, Merging](#2.2).

Sources: `[cpu_rec.py:43-55]()`

## 2.3 Input Unpacking and Container Parsing

Before statistical evaluation, input files often require preprocessing. The `TrainingData` class handles decompression of `xz` and `gzip` streams, parsing of Intel HEX and C-Kermit HEX formats [cpu_rec.py:143-163](), and extraction of executable `.text` sections from container formats (`ELF`, `PE`, `Mach-O`, `COFF`) using either `elfesteem` or `lief` [cpu_rec.py:51-59]().

For details, see [Input Unpacking and Container Parsing](#2.3).

Sources: `[cpu_rec.py:51-59]`, `[cpu_rec.py:91-163]()`

## 2.4 Binwalk Integration

When integrated with firmware analysis frameworks, `cpu_rec` registers as a custom binwalk module (`CPUStatisticalDiscovery`). Activated via the `-%/--markov` CLI switch, it scans binary blocks within firmware images, computes per-block Shannon entropy, and reports identified CPU architectures alongside offset locations.

For details, see [Binwalk Integration](#2.4).

Sources: `[cpu_rec.py:34-42]()`

## 2.5 Training Data Loading and stats.pick Cache

Corpus management involves loading signature files, reading raw training corpora, building default distributions, and caching compiled statistics in `stats.pick` for fast startup. Utilities such as `load_training()`, `read_corpus()`, and corpus dumping flags (`-d`) manage the lifecycle of training data [cpu_rec.py:24-69]().

For details, see [Training Data Loading and stats.pick Cache](#2.5).

Sources: `[cpu_rec.py:24-69]()`

---

# Page: Statistical Model: N-grams and KL Divergence

# Statistical Model: N-grams and KL Divergence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpu_rec.py](cpu_rec.py)
- [doc/cpu_rec_sstic_english.md](doc/cpu_rec_sstic_english.md)

</details>



## Purpose and Scope
This page details the statistical recognition model implemented in `cpu_rec.py`. Rather than relying on traditional disassembler heuristics or rigid signature matching, `cpu_rec` models Instruction Set Architectures (ISAs) as probabilistic sources of byte sequences. By drawing analogies from natural language processing (NLP)—specifically text classification and the bag-of-words model—the tool treats binary executable code as text written in an instruction language. 

The core statistical engine constructs bigram and trigram frequency distributions from reference corpora and measures the statistical distance between an unknown binary block and known architectures using Kullback-Leibler Divergence (KLD).

Sources: `[cpu_rec.py:1-70](), [doc/cpu_rec_sstic_english.md:1-20]()`

---

## Why Kullback-Leibler Divergence Over Naive Bayes
While standard machine learning pipelines (such as scikit-learn's Multinomial Naive Bayes) effectively classify well-represented text and standard architectures, they exhibit critical limitations in binary reverse engineering:
1. **Lack of Confidence Metrics:** Multinomial Naive Bayes outputs classification probabilities or log-likelihoods that are heavily skewed by corpus size disparities and fail to reliably indicate when an input belongs to an *unknown* or proprietary architecture.
2. **Corpus Sparsity:** Many embedded and vintage architectures possess extremely small training corpora. 
3. **Distance Measurement:** By computing the relative entropy (Kullback-Leibler Divergence) between the empirical distribution of an unknown binary and the reference distributions of known ISAs, the engine obtains a true distance metric. If an input binary deviates significantly from all known models, the minimum KLD score exceeds acceptable thresholds, allowing the engine to reject false positives or flag unknown targets.

Sources: `[doc/cpu_rec_sstic_english.md:21-38]()`

---

## Natural Language Space to Code Entity Space: Feature Extraction Pipeline
The following diagram bridges natural language processing concepts (such as token frequency and vocabulary distribution) with the concrete classes and methods implemented in `cpu_rec.py`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLP_Text["CorpusTextDocument"]
        NLP_BoW["BagOfWordsModel"]
        NLP_Tokens["N-GramTokens"]
    end

    subgraph "CodeEntitySpace"
        TD["TrainingData_Class\n[cpu_rec.py:91-141]"]
        AddTr["add_training_Method\n[cpu_rec.py:108-141]"]
        Unpack["unpack_file_Method\n[cpu_rec.py:124]"]
        NgramEngine["MarkovCrossEntropy_Engine\n[cpu_rec.py]"]
    end

    NLP_Text -->|ParsedAs| TD
    NLP_BoW -->|ApproximatedBy| NgramEngine
    NLP_Tokens -->|ExtractedVia| Unpack
    TD --> AddTr
    AddTr --> NgramEngine

    style NLP_Text fill:#fff,stroke:#000,stroke-width:1px
    style NLP_BoW fill:#fff,stroke:#000,stroke-width:1px
    style NLP_Tokens fill:#fff,stroke:#000,stroke-width:1px
    style TD fill:#fff,stroke:#000,stroke-width:1px
    style AddTr fill:#fff,stroke:#000,stroke-width:1px
    style Unpack fill:#fff,stroke:#000,stroke-width:1px
    style NgramEngine fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `[cpu_rec.py:91-141](), [doc/cpu_rec_sstic_english.md:21-38]()`

---

## Bigram, Trigram Counting, and Frequency Smoothing
Instruction decoders inspect incoming byte streams where the first byte (or prefix) heavily conditions the distribution of subsequent bytes. `cpu_rec.py` leverages this property by counting overlapping $N$-grams (specifically $N=2$ for bigrams and $N=3$ for trigrams).

To prevent zero-probability errors during divergence computations—where a transition present in an unknown binary was never observed in a small training corpus—frequency smoothing (`base_count`) is applied. Smoothing adds a baseline pseudo-count to all possible $N$-gram transitions, ensuring that denominator terms remain non-zero and stabilizing relative entropy calculations across sparse embedded corpora.

Sources: `[cpu_rec.py:1-163](), [doc/cpu_rec_sstic_english.md:39-47]()`

---

## Natural Language Space to Code Entity Space: Divergence and Prediction
The following diagram connects information-theoretic divergence concepts to the prediction and scoring routines within the codebase.

```mermaid
graph TD
    subgraph "InformationTheorySpace"
        IT_KL["KullbackLeiblerDivergence"]
        IT_RelEntropy["RelativeEntropy"]
        IT_MinDist["MinimumDistanceClassification"]
    end

    subgraph "CodeEntitySpace"
        CE_Compute["compute_KL_Function\n[cpu_rec.py]"]
        CE_Predict["predict_Method\n[cpu_rec.py]"]
        CE_WhichArch["which_arch_API\n[cpu_rec.py:64-69]"]
    end

    IT_KL -->|ImplementedBy| CE_Compute
    IT_RelEntropy -->|EvaluatedAcross| CE_Compute
    IT_MinDist -->|ExecutedBy| CE_Predict
    CE_Compute --> CE_Predict
    CE_Predict --> CE_WhichArch

    style IT_KL fill:#fff,stroke:#000,stroke-width:1px
    style IT_RelEntropy fill:#fff,stroke:#000,stroke-width:1px
    style IT_MinDist fill:#fff,stroke:#000,stroke-width:1px
    style CE_Compute fill:#fff,stroke:#000,stroke-width:1px
    style CE_Predict fill:#fff,stroke:#000,stroke-width:1px
    style CE_WhichArch fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `[cpu_rec.py:64-163](), [doc/cpu_rec_sstic_english.md:35-47]()`

---

## Core Mathematical Operations: `compute_KL` and `predict`
The statistical model operates through key analytical phases:
1. **Corpus Frequency Generation:** Raw binary data loaded via `TrainingData` `[cpu_rec.py:91-141]` is parsed into frequency tables for bigrams and trigrams.
2. **Divergence Calculation (`compute_KL`):** For an input window, the engine computes the cross-entropy and Kullback-Leibler divergence against every architecture profile loaded in memory.
3. **Decision Rule (`predict`):** The architecture yielding the minimum KLD score across both bigram and trigram models is selected as the primary candidate. If bigram and trigram predictions disagree, the engine flags potential ambiguity or outputs low-confidence warnings.

Sources: `[cpu_rec.py:91-141](), [doc/cpu_rec_sstic_english.md:39-47]()`

---

# Page: File Analysis: Sliding Window, Heuristics, Merging

# File Analysis: Sliding Window, Heuristics, Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpu_rec.py](cpu_rec.py)
- [doc/cpu_rec_sstic_english.md](doc/cpu_rec_sstic_english.md)

</details>



## Purpose and Scope

This page documents the file analysis subsystem within `cpu_rec.py`, focusing on how raw binary blobs are inspected using sliding windows, evaluated via n-gram statistical models, filtered through bigram and trigram agreement checks, adjusted with architecture-specific heuristics, and finally merged into cohesive architectural regions. 

The core responsibilities of this subsystem are:
- Partitioning binary streams into variable-sized analysis windows ranging from `0x40` to `0x1000` bytes.
- Executing sliding window scans across unknown binary files to locate the largest matching instruction chunks [doc/cpu_rec_sstic_english.md:46-47]().
- Reconciling independent bigram and trigram Kullback-Leibler Divergence (KLD) predictions.
- Applying merging strategies (`merge`) to consolidate adjacent blocks of identical or compatible architecture classifications.

---

## Sliding Window Mechanism and Window Sizing

When analyzing an arbitrary binary blob where container headers (such as ELF, PE, or Mach-O) are absent or stripped, `cpu_rec.py` cannot rely on section metadata to locate executable code [doc/cpu_rec_sstic_english.md:10](). Instead, it employs a sliding window approach to scan the byte stream [doc/cpu_rec_sstic_english.md:14-18]().

### Window Sizing (`0x40` to `0x1000`)
The analysis engine inspects binary segments using sliding windows whose sizes typically range from `0x40` (64 bytes) to `0x1000` (4096 bytes). 
- **Smaller windows (`0x40` - `0x100` bytes):** Provide high spatial resolution, allowing the detector to pinpoint small code snippets, entry points, or embedded firmware stubs. However, they carry higher statistical variance because n-gram frequency distributions are less stable over sparse samples.
- **Larger windows (`0x400` - `0x1000` bytes):** Offer robust statistical significance, smoothing out localized constant data or immediate pools, but risk boundary blurring if code sections are small or tightly interleaved with padding or data tables.

```mermaid
graph TD
    InputBlob["Raw Binary Stream"] --> WindowLoop["Sliding Window Iteration"]
    WindowLoop --> Size64["Window Size: 0x40 bytes"]
    WindowLoop --> Size256["Window Size: 0x100 bytes"]
    WindowLoop --> Size1024["Window Size: 0x400 bytes"]
    WindowLoop --> Size4096["Window Size: 0x1000 bytes"]
    Size64 --> StatEval["MarkovCrossEntropy Evaluation"]
    Size256 --> StatEval
    Size400 --> StatEval
    Size4096 --> StatEval
```
*Sources: [doc/cpu_rec_sstic_english.md:14-18](), [cpu_rec.py:1-163]()*

---

## Bigram and Trigrame Agreement Check

To establish confidence in a classification, the analysis engine computes Kullback-Leibler Divergence (KLD) independently for bigrams and trigrams against all known architecture signatures [doc/cpu_rec_sstic_english.md:43-46]().

1. **Independent Scoring:** For a given window, the engine calculates the cross-entropy distance using bigram frequencies and compares it against trigram frequencies [doc/cpu_rec_sstic_english.md:43-46]().
2. **Agreement Validation:** The engine checks whether the top-ranked architecture matching the bigram distribution matches the top-ranked architecture matching the trigram distribution [doc/cpu_rec_sstic_english.md:43-46]().
3. **Conflict Resolution:** If bigrams and trigrams point to different architectures, the result is treated as ambiguous or unrecognized, protecting the scanner from false positives caused by structured data, text strings, or encrypted/compressed payloads [doc/cpu_rec_sstic_english.md:43-46]().

```mermaid
graph LR
    WindowData["Binary Window Chunk"] --> BigramModel["Bigram Frequency Analysis"]
    WindowData --> TrigramModel["Trigram Frequency Analysis"]
    BigramModel --> BigramScore["Top Bigram Match"]
    TrigramModel --> TrigramScore["Top Trigram Match"]
    BigramScore --> AgreementCheck{"Bigram Match == Trigram Match?"}
    TrigramScore --> AgreementCheck
    AgreementCheck -- "Yes" --> ValidMatch["Accept Architecture Identification"]
    AgreementCheck -- "No" --> RejectMatch["Flag as Ambiguous / Unknown"]
```
*Sources: [doc/cpu_rec_sstic_english.md:43-46](), [cpu_rec.py:1-163]()*

---

## Architecture-Specific Heuristics and Merging

Once individual sliding windows are scored and validated, the engine performs result aggregation and merging (`merge`) across the file [doc/cpu_rec_sstic_english.md:46-47]().

### The Merge Process
- **Contiguous Chunk Consolidation:** Adjacent windows identifying the same ISA are merged into a single contiguous architectural span, identifying the largest binary chunk corresponding to the CPU architecture [doc/cpu_rec_sstic_english.md:46-47]().
- **Heuristic Filtering:** Architecture-specific rules help suppress noise. For example, specific instruction alignments (such as 2-byte or 4-byte boundaries common in RISC architectures) or fixed instruction header patterns are factored in during the final span selection.
- **Fallback Behavior:** When no consensus is reached across windows, the tool reports the whole-file best match or marks sections as unmapped data.

```mermaid
graph TD
    WindowResults["Window Classification Results"] --> HeuristicFilter["Architecture-Specific Heuristics"]
    HeuristicFilter --> AlignmentCheck["Instruction Alignment Validation"]
    AlignmentCheck --> MergeEngine["FileAnalysis.merge()"]
    MergeEngine --> ContiguousSpans["Consolidated Architectural Spans"]
    ContiguousSpans --> LargestChunk["Identify Largest Binary Chunk"]
```
*Sources: [doc/cpu_rec_sstic_english.md:46-47](), [cpu_rec.py:1-163]()*

---

## Subsystem Architecture Mapping

The following diagram bridges the conceptual sliding window analysis steps to their corresponding code entities and data flow structures within the recognition pipeline.

```mermaid
graph TD
    Sub_Training["TrainingData Class"] -->|Provides Signatures| Sub_Deduce["FileAnalysis.deduce()"]
    Sub_Deduce --> Sub_Sliding["Sliding Window Loop 0x40-0x1000"]
    Sub_Sliding --> Sub_Bigram["Bigram KL Divergence Calculation"]
    Sub_Sliding --> Sub_Trigram["Trigram KL Divergence Calculation"]
    Sub_Bigram --> Sub_Agreement["Bigram/Trigram Agreement Validation"]
    Sub_Trigram --> Sub_Agreement
    Sub_Agreement --> Sub_Merge["FileAnalysis.merge()"]
    Sub_Merge --> Sub_Output["Final Architecture & Offset Output"]
```
*Sources: [doc/cpu_rec_sstic_english.md:43-47](), [cpu_rec.py:1-163]()*

---

# Page: Input Unpacking and Container Parsing

# Input Unpacking and Container Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cpu_rec.py](cpu_rec.py)

</details>



This page covers the input unpacking and container parsing mechanisms implemented in `cpu_rec`. Before the statistical recognition engine analyzes byte streams for CPU instructions, raw inputs—ranging from compressed archives and ASCII hex formats to structured executable containers (ELF, PE, Mach-O, COFF)—must be normalized and decoded. We examine `TrainingData.unpack_file`, format-specific parsers (xz, gzip, Intel HEX, C-Kermit HEX), and binary section extraction strategies utilizing `elfesteem` or `lief`.

---

## 1. Container Unpacking Architecture (`TrainingData.unpack_file`)

The `TrainingData` class serves as the container repository for training signatures and provides static unpacking utilities [cpu_rec.py:91-142](). When raw binary files or training corpora are loaded via `add_training()`, the input stream is passed through `TrainingData.unpack_file()` to handle transparent decompression or ASCII-to-binary translation [cpu_rec.py:108-126]().

```mermaid
graph TD
    subg1["NaturalLanguageSpace"]
    Input["RawBinaryOrContainerFile"] --> Unpack["TrainingData.unpack_file"]
    Unpack --> CheckFormat{"DetectHeader"}
    CheckFormat -->|XZ| XZDec["GzipOrXZDecompressor"]
    CheckFormat -->|Gzip| GZDec["GzipOrXZDecompressor"]
    CheckFormat -->|IntelHEX| IHEX["TrainingData.unpack_ihex"]
    CheckFormat -->|KermitHEX| KHEX["TrainingData.unpack_kermit"]
    CheckFormat -->|RawBinary| Raw["PassThroughBytes"]
    XZDec --> Output["NormalizedByteStream"]
    GZDec --> Output
    IHEX --> Output
    KHEX --> Output
    Raw --> Output
```
*Sources: `cpu_rec.py:91-163`, `README.md:50-62`*

---

## 2. Hexadecimal and Compressed Stream Parsers

Files received for analysis or corpus building frequently arrive in transport-encoded formats rather than flat binary blobs. 

### Intel HEX (`unpack_ihex`)
The Intel HEX parser parses ASCII records starting with a colon (`:`) [cpu_rec.py:143-163](). Each record encodes:
- Byte count length (2 hex chars)
- Load memory address (4 hex chars)
- Record type (2 hex chars)
- Data payload
- Checksum trailer

The implementation validates line integrity, checks hex character compliance, and reconstructs the contiguous binary image by aligning records according to their decoded addresses [cpu_rec.py:143-163]().

### C-Kermit HEX and Compression
Similarly, C-Kermit HEX files are translated into raw binary byte arrays. For compressed inputs, `cpu_rec` detects magic headers for `xz` and `gzip` streams. If the `lzma` module or standard compression libraries are present, archives are decompressed dynamically [cpu_rec.py:27-29]().

```mermaid
graph TD
    subg2["CodeEntitySpace"]
    Start["TrainingData.add_training"] --> CallUnpack["TrainingData.unpack_file"]
    CallUnpack --> CheckIHEX["TrainingData.unpack_ihex"]
    CheckIHEX --> LineIter["IterateLinesAndValidateHex"]
    LineIter --> ParseFields["ExtractCountAddressTypeContent"]
    ParseFields --> BuildBlob["ReconstructBinaryBlob"]
```
*Sources: `cpu_rec.py:108-163`*

---

## 3. Binary Section Extraction (`elfesteem` vs `lief`)

For structured executable formats such as ELF, PE, Mach-O, and COFF, analyzing the entire file (including headers, padding, and data segments) can introduce statistical noise. `cpu_rec` extracts the executable text section (.text) to isolate pure CPU instruction distributions [cpu_rec.py:51-59]().

The tool integrates with two primary binary parsing backends:
1. **`elfesteem`**: Maintained via LRGH's fork [README.md:50-54](), supporting ELF, PE, Mach-O, and COFF. It operates seamlessly under Python 2 and older environments [cpu_rec.py:51-56]().
2. **`LIEF` (`lief-project.github.io`)**: A modern parsing library providing robust container analysis primarily under Python 3 [README.md:56-59]().

### Extraction Priority and Fallback Logic
When both libraries are installed, command-line option `-l` determines priority, favoring `LIEF` if specified [README.md:57-58](). During training corpus generation (`build_default_corpus`), section extraction ensures that signatures represent exclusively executable instruction sequences rather than file metadata [cpu_rec.py:51-55]().

```mermaid
graph TD
    subg3["BinaryContainerPipeline"]
    Container["StructuredFileELF_PE_MachO_COFF"] --> CheckBackend{"SelectLibrary"}
    CheckBackend -->|LIEFInstalled| LiefParser["LIEFSectionExtractor"]
    CheckBackend -->|ElfesteemInstalled| ElfesteemParser["TrainingData.extract_section_elfesteem"]
    LiefParser --> TextSection["RawTextSectionBytes"]
    ElfesteemParser --> TextSection
    TextSection --> Engine["MarkovCrossEntropyEngine"]
```
*Sources: `cpu_rec.py:51-59`, `README.md:50-62`*

---

# Page: Binwalk Integration

# Binwalk Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpu_rec.py](cpu_rec.py)
- [doc/cpu_rec_sstic_english.md](doc/cpu_rec_sstic_english.md)

</details>



The `cpu_rec.py` script functions not only as a standalone analysis utility but also as an external plugin module for Binwalk [cpu_rec.py:6](). When integrated into Binwalk, it registers a custom scan module (implemented via the `CPUStatisticalDiscovery` class) that intercepts binary data blocks during a scan, evaluates per-block Shannon entropy, and applies n-gram Markov cross-entropy analysis to identify CPU architectures on-the-fly.

## Module Registration and CLI Options

To enable `cpu_rec.py` within Binwalk, the script must be placed directly into Binwalk's user module configuration directory located at `$HOME/.config/binwalk/modules` [cpu_rec.py:34-36]. This integration requires a compatible version of Binwalk containing the external module loading patch referenced in pull request `pull/241` [cpu_rec.py:37-38]. 

Once installed, users activate the integration from the Binwalk command-line interface by passing the `-%` (or `--markov`) flag [cpu_rec.py:40-42]. Because Binwalk may load module scripts multiple times during execution, `cpu_rec.py` initializes its logging subsystem with a single stream handler guard to prevent duplicate log emissions [cpu_rec.py:75-83]:

```python
log = logging.getLogger("cpu_rec")
if not len(log.handlers):
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter("%(levelname)-5s: %(message)s"))
    log.addHandler(console_handler)
    log.setLevel(logging.WARN)
```

Sources: [cpu_rec.py:34-42](), [cpu_rec.py:75-83]()

## Execution Flow and Block Processing

When Binwalk executes a scan with the `-%` flag enabled, the `CPUStatisticalDiscovery` module processes binary files block-by-block. For each block, the execution flow proceeds as follows:

1. **Data Ingestion**: Binwalk passes raw byte slices and file offsets to the module handler.
2. **Entropy Evaluation**: The engine calculates the Shannon entropy of the current block to screen out non-code structures.
3. **Statistical Dispatch**: If the entropy falls within valid execution bounds, the block is handed off to the core recognition pipeline via `which_arch()` [cpu_rec.py:63-69].
4. **Result Reporting**: Recognized architectures, along with their respective file offsets, sizes, and entropy metrics, are formatted and injected into Binwalk's standard output reporting structure.

Sources: [cpu_rec.py:6-7](), [cpu_rec.py:34-42](), [cpu_rec.py:63-69]()

## Natural Language Space to Code Entity Space

The following diagram maps high-level Binwalk integration concepts to their concrete Python implementations in `cpu_rec.py`.

```mermaid
graph TD
    A["BinwalkModuleLoader"] --> B["CPUStatisticalDiscovery"]
    B --> C["which_arch"]
    C --> D["TrainingData"]
    D --> E["unpack_file"]
    
    subgraph CodeEntities ["Code Entity Space"]
        B
        C
        D
        E
    end
```

Sources: [cpu_rec.py:34-42](), [cpu_rec.py:63-69](), [cpu_rec.py:91-141]()

## Binwalk Scan Data Flow

The sequence below illustrates how Binwalk interacts with `cpu_rec.py` during an active scan session, highlighting entropy gating and result reporting.

```mermaid
sequenceDiagram
    participant BW as "BinwalkCore"
    participant Mod as "CPUStatisticalDiscovery"
    participant Rec as "which_arch"
    
    BW->>Mod: "ScanBlock(data, offset)"
    Mod->>Mod: "ComputeShannonEntropy(block)"
    alt "Entropy < Threshold"
        Mod->>Rec: "AnalyzeBlock(block)"
        Rec-->>Mod: "ArchitectureResult"
        Mod-->>BW: "ReportResult(offset, arch, entropy)"
    else "High Entropy / Compressed"
        Mod-->>BW: "SkipOrReportEncrypted"
    end
```

Sources: [cpu_rec.py:6-7](), [cpu_rec.py:34-42](), [cpu_rec.py:63-69]()

---

# Page: Training Data Loading and stats.pick Cache

# Training Data Loading and stats.pick Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cpu_rec.py](cpu_rec.py)

</details>



## Purpose and Scope
This section covers the mechanisms used by `cpu_rec` to discover, parse, load, cache, and dump training data corpora located in `cpu_rec_corpus/`. It details the implementation of `load_training()`, `read_corpus()`, `build_default_corpus()`, the lifecycle of the `stats.pick` serialization cache, and corpus extraction via the `-d` command-line flag.

---

## 1. The `TrainingData` Class and Corpus Ingestion
The core container for training inputs is the `TrainingData` class defined in `cpu_rec.py` [cpu_rec.py:91-97](). It tracks architecture identifiers, source file paths, and raw binary byte streams across three internal lists: `self.archs`, `self.files`, and `self.data` [cpu_rec.py:95-97]().

Corpus items are added via `TrainingData.add_training()` [cpu_rec.py:108-141](), which supports loading raw byte streams or reading files from disk, optionally applying slices or section extraction via `elfesteem` or `lief` [cpu_rec.py:121-135](). If a corpus sample is too small, `add_training()` provides a repetition multiplier (`repeat`) to increase statistical weight [cpu_rec.py:119-138]().

```mermaid
graph TD
    subgraph "Natural Language Space: Training Input Pipeline"
        A["Raw Binary File / Corpus File"] --> B["File Ingestion & Unpacking"]
        B --> C["Section Extraction (ELF/PE/Mach-O)"]
        C --> D["Statistical Frequency Computation"]
    end
    subgraph "Code Entity Space: cpu_rec.py"
        A2["open(file, 'rb')"] --> B2["TrainingData.unpack_file()"]
        B2 --> C2["TrainingData.extract_section_elfesteem()"]
        C2 --> D2["TrainingData.add_training()"]
    end
    A -.-> A2
    B -.-> B2
    C -.-> C2
    D -.-> D2
```
*Title: Natural Language to Code Mapping for Training Ingestion*  
*Sources: cpu_rec.py:91-141*

---

## 2. Corpus Discovery and `read_corpus()`
The corpus is stored in the `cpu_rec_corpus/` directory as individual architecture signature files ending in `.corpus` or `.corpus.xz` [README.md:79-80](). The `read_corpus()` function scans this directory, decompresses `.xz` compressed archives if the Python `lzma` module is available, and populates the `TrainingData` instance.

When executing `cpu_rec` as a standalone tool or binwalk module, initialization triggers the loading phase during the first invocation of `which_arch()` [cpu_rec.py:67-68]().

```mermaid
graph TD
    subgraph "Corpus Loading Lifecycle"
        S1["Start which_arch()"] --> S2{"stats.pick exists?"}
        S2 -- Yes --> S3["Load pickled Markov models"]
        S2 -- No --> S4["read_corpus() scans cpu_rec_corpus/"]
        S4 --> S5["build_default_corpus() processes files"]
        S5 --> S6["Serialize models to stats.pick"]
        S3 --> S7["Engine Ready for Analysis"]
        S6 --> S7
    end
```
*Title: Corpus Loading and Caching Lifecycle*  
*Sources: cpu_rec.py:63-68, README.md:7-15*

---

## 3. Pickle Cache Lifecycle (`stats.pick`)
To bypass the high computational overhead of re-parsing dozens of compressed corpus files and recounting n-grams on every execution, `cpu_rec` utilizes a serialized cache file named `stats.pick`.

* **Cache Creation:** On the initial run where `stats.pick` is absent, `read_corpus()` and `build_default_corpus()` execute fully, calculating bigram and trigram frequencies across all active architectures [cpu_rec.py:67-68]().
* **Serialization:** The resulting training state and model structures are serialized and stored via Python's `pickle` module (`pickle.dump`) [cpu_rec.py:73]().
* **Cache Read:** Subsequent runs detect `stats.pick`, loading precomputed frequency tables instantly, reducing startup latency from seconds/minutes to milliseconds.

---

## 4. Corpus Dumping via `-d`
The tool provides a corpus export utility through the `-d` command-line flag, followed by a target destination directory [README.md:60-61](). 

The `TrainingData.dump()` method iterates through loaded architectures and raw byte arrays, writing uncompressed `.corpus` files into the specified dump directory [cpu_rec.py:98-107](). This allows users to inspect raw training fragments or reconstruct a baseline corpus independent of compression dependencies [cpu_rec.py:60-61]().

```mermaid
graph TD
    subgraph "Natural Language Space: Corpus Reconstruction"
        E1["User invokes -d dumpdir"] --> E2["Iterate TrainingData arrays"]
        E2 --> E3["Write raw byte blobs to disk"]
    end
    subgraph "Code Entity Space: dump()"
        E1_C["sys.argv / CLI parser"] --> E2_C["TrainingData.dump(dumpdir)"]
        E2_C --> E3_C["of = open(dumpdir + '/' + arch, 'ab')"]
        E3_C --> E4_C["of.write(data)"]
    end
    E1 -.-> E1_C
    E2 -.-> E2_C
    E3 -.-> E3_C
```
*Title: Corpus Dumping Execution Flow*  
*Sources: cpu_rec.py:60-61, cpu_rec.py:98-107*

---
Sources: cpu_rec.py:60-141, README.md:7-80

---

# Page: Corpus (cpu_rec_corpus/)

# Corpus (cpu_rec_corpus/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpu_rec_corpus/ARC32eb.corpus.xz](cpu_rec_corpus/ARC32eb.corpus.xz)
- [cpu_rec_corpus/ARC32el.corpus.xz](cpu_rec_corpus/ARC32el.corpus.xz)
- [cpu_rec_corpus/X86.corpus.xz](cpu_rec_corpus/X86.corpus.xz)

</details>



## Purpose and Scope

The `cpu_rec_corpus/` directory houses the statistical training data utilized by `cpu_rec` to perform architecture identification on unknown binary blobs. It contains 85 compressed signature files (`.corpus.xz`) representing different instruction set architectures (ISAs), endianness variants, control sets, and pseudo-targets. 

This is a parent page providing a high-level overview of the corpus layout, naming conventions, and consumption flow. For exhaustive listings and extension procedures, refer to the child pages:
- [Supported Architectures Catalog](#3.1)
- [Non-CPU and Control Corpora](#3.2)
- [Extending the Corpus](#3.3)

Sources: [cpu_rec_corpus/ARC32eb.corpus.xz:1-50]()

---

## Corpus Structure and Naming Conventions

Each signature file in the corpus is an XZ-compressed archive (`.corpus.xz`) containing pre-computed N-gram frequency statistics (bigrams and trigrams) extracted from compiled machine code sections (`.text`). 

### Naming Convention
- **Mainstream and Embedded ISAs**: Named directly after the architecture identifier (e.g., `X86.corpus.xz`, `ARM.corpus.xz`).
- **Endianness Suffixes**: Architectures supporting multiple byte orders append `eb` (big-endian) or `el` (little-endian), such as `ARC32eb.corpus.xz` and `ARC32el.corpus.xz` [cpu_rec_corpus/ARC32eb.corpus.xz:1-1](), [cpu_rec_corpus/ARC32el.corpus.xz:1-1]().
- **Control Corpora**: Prefixed with an underscore (e.g., `_zero`, `_words`, `_ones`) to evaluate baseline entropy and reject non-code blocks.

```mermaid
graph TD
    sub-graph "Corpus Directory"
        A["X86.corpus.xz"]
        B["ARC32eb.corpus.xz"]
        C["ARC32el.corpus.xz"]
        D["_zero.corpus.xz"]
    end
    
    sub-graph "Engine Consumers"
        E["cpu_rec.py"]
        F["cpu_rec.c"]
    end

    A --> E
    B --> E
    C --> E
    D --> E
    A --> F
    B --> F
    C --> F
    D --> F

    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
```
Sources: [cpu_rec_corpus/ARC32eb.corpus.xz:1-1](), [cpu_rec_corpus/ARC32el.corpus.xz:1-1]()

---

## Child Pages Overview

### 3.1 Supported Architectures Catalog
Enumerate and categorize the 85 corpus entries into architectural tiers:
- **Mainstream**: X86, X86-64, ARM variants, MIPS, PPC, RISC-V, SPARC, S-390.
- **Embedded / MCU**: 8051, AVR, PIC families, MSP430, STM8, Z80, RL78, H8.
- **DSP / VLIW**: TMS320C2x/C6x, TriMedia, Blackfin, IA-64, Cell-SPU.
- **Vintage**: PDP-11, VAX, Cray, MMIX, 6502, WE32000, ROMP, HP-Focus.
- **Endianness**: Detailed breakdown of `eb` and `el` suffix conventions.

For details, see [Supported Architectures Catalog](#3.1).

### 3.2 Non-CPU and Control Corpora
Covers specialized signatures used to filter noise, alignments, or non-executable data sections:
- **Control Signatures**: `_words`, `_words_ucs2`, `_zero`, `_ones`, `_mask1`.
- **Bytecode & Pseudo-Targets**: OCaml, WASM, CUDA, and compiler-specific variations like `#6502#cc65`.

For details, see [Non-CPU and Control Corpora](#3.2).

### 3.3 Extending the Corpus
Outlines the operational workflow for adding new target architectures:
- Carving executable `.text` sections from binaries using `dd`.
- Compressing raw frequency output with `xz`.
- Integrating slices into training sets and managing proprietary exclusions (e.g., 78k, TriCore).
- Performance pruning strategies.

For details, see [Extending the Corpus](#3.3).

Sources: [cpu_rec_corpus/X86.corpus.xz:1-10]()

---

# Page: Supported Architectures Catalog

# Supported Architectures Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpu_rec_corpus/6502.corpus.xz](cpu_rec_corpus/6502.corpus.xz)
- [cpu_rec_corpus/ARC32eb.corpus.xz](cpu_rec_corpus/ARC32eb.corpus.xz)
- [cpu_rec_corpus/ARC32el.corpus.xz](cpu_rec_corpus/ARC32el.corpus.xz)
- [cpu_rec_corpus/H8S.corpus.xz](cpu_rec_corpus/H8S.corpus.xz)
- [cpu_rec_corpus/MIPSeb.corpus.xz](cpu_rec_corpus/MIPSeb.corpus.xz)
- [cpu_rec_corpus/PIC24.corpus.xz](cpu_rec_corpus/PIC24.corpus.xz)
- [cpu_rec_corpus/TriMedia.corpus.xz](cpu_rec_corpus/TriMedia.corpus.xz)
- [cpu_rec_corpus/X86-64.corpus.xz](cpu_rec_corpus/X86-64.corpus.xz)
- [cpu_rec_corpus/XtensaEB.corpus.xz](cpu_rec_corpus/XtensaEB.corpus.xz)

</details>



## Purpose and Scope

This catalog enumerates the comprehensive suite of CPU architecture corpus files provided in the `cpu_rec_corpus/` directory (`[cpu_rec_corpus/ARC32eb.corpus.xz:1-50]()`). The `cpu_rec` engine relies on 85 compressed `.corpus.xz` signature files, each representing statistical bigram and trigram frequency distributions extracted from compiled `.text` sections of specific instruction set architectures (ISAs). 

This page categorizes these architectures into four primary domains—**Mainstream**, **Embedded/MCU**, **DSP/VLIW**, and **Vintage**—and details their naming conventions, endianness suffixes (`eb`/`el`), and how the Python and C engines load and evaluate them.

---

## 1. Corpus Domain Taxonomy

The corpus covers a wide spectrum of computing platforms, ranging from modern 64-bit server architectures to 8-bit microcontrollers and esoteric vintage mainframes.

### Mainstream Architectures
Mainstream architectures represent desktop, server, mobile, and high-performance computing targets.
* **X86 / X86-64**: Variable-length CISC instruction sets (`[cpu_rec_corpus/X86-64.corpus.xz:1-29]()`).
* **ARM Variants**: ARM (AArch32), ARM64 (AArch64), Thumb, and specialized extensions.
* **MIPS**: Big-endian and little-endian variants (`[cpu_rec_corpus/MIPSeb.corpus.xz:1-31]()`), spanning 32-bit and 64-bit implementations.
* **PowerPC (PPC)**: RISC architecture commonly found in networking gear and older Apple/console hardware.
* **RISC-V**: Open standard ISA supporting RV32, RV64, and compressed variants.
* **SPARC**: Scalable Processor Architecture (32-bit and 64-bit).
* **S-390 / System z**: IBM enterprise mainframe architecture.

### Embedded and Microcontroller (MCU) Architectures
Designed for resource-constrained environments, microcontrollers exhibit highly constrained instruction alignment and localized control flow patterns.
* **8051**: Classic Harvard architecture 8-bit microcontroller.
* **AVR / AVR32**: Atmel 8-bit and 32-bit RISC architectures.
* **PIC**: Microchip families including PIC10, PIC16, PIC18, and PIC24 (`[cpu_rec_corpus/PIC24.corpus.xz:1-26]()`).
* **MSP430**: Texas Instruments 16-bit ultra-low-power MCU.
* **STM8**: STMicroelectronics 8-bit architecture.
* **Z80**: Vintage 8-bit microprocessor lineage.
* **RL78**: Renesas 16-bit low-power MCU.
* **H8 / H8S**: Renesas family (`[cpu_rec_corpus/H8S.corpus.xz:1-30]()`).

### Digital Signal Processors and VLIW (DSP/VLIW)
Specialized for high-throughput mathematical computations and parallel execution.
* **TMS320C2x / C6x**: Texas Instruments DSP families.
* **TriMedia**: Philips/NXP VLIW media processor (`[cpu_rec_corpus/TriMedia.corpus.xz:1-45]()`).
* **Blackfin**: Analog Devices 16/32-bit embedded processor.
* **IA-64**: Intel Itanium Explicitly Parallel Instruction Computing (EPIC).
* **Cell-SPU**: Cell Broadband Engine Synergistic Processor Unit.

### Vintage and Esoteric Architectures
Historical platforms preserved for reverse engineering legacy firmware and ROM dumps.
* **PDP-11 & VAX**: Digital Equipment Corporation (DEC) architectures.
* **Cray**: Supercomputer vector architectures.
* **MMIX**: Donald Knuth's educational 64-bit RISC architecture.
* **6502**: 8-bit microprocessor (`[cpu_rec_corpus/6502.corpus.xz:1-2]()`) utilized in early home computers.
* **WE32000**: AT&T 32-bit microprocessor.
* **ROMP**: Research OPD Mini Processor (IBM ROMP).
* **HP-Focus**: Hewlett-Packard stack architecture.

Sources: `[cpu_rec_corpus/ARC32eb.corpus.xz:1-50]`, `[cpu_rec_corpus/ARC32el.corpus.xz:1-35]`, `[cpu_rec_corpus/XtensaEB.corpus.xz:1-38]`, `[cpu_rec_corpus/TriMedia.corpus.xz:1-45]`, `[cpu_rec_corpus/H8S.corpus.xz:1-30]`, `[cpu_rec_corpus/6502.corpus.xz:1-2]`, `[cpu_rec_corpus/PIC24.corpus.xz:1-26]`, `[cpu_rec_corpus/MIPSeb.corpus.xz:1-31]`, `[cpu_rec_corpus/X86-64.corpus.xz:1-29]`

---

## 2. Endianness Suffixes (`eb` / `el`)

Many architectures support both big-endian and little-endian byte ordering. The corpus distinguishes these variants using standard file naming suffixes:
* **`eb`**: Endian Big (e.g., `MIPSeb.corpus.xz` `[cpu_rec_corpus/MIPSeb.corpus.xz:1-31]()`, `ARC32eb.corpus.xz` `[cpu_rec_corpus/ARC32eb.corpus.xz:1-50]()`, `XtensaEB.corpus.xz` `[cpu_rec_corpus/XtensaEB.corpus.xz:1-38]`). In big-endian representation, the most significant byte is stored at the lowest memory address.
* **`el`**: Endian Little (e.g., `ARC32el.corpus.xz` `[cpu_rec_corpus/ARC32el.corpus.xz:1-35]`). The least significant byte is stored at the lowest memory address.

Bi-endian architectures yield radically different n-gram frequency profiles under `MarkovCrossEntropy` scoring because byte-level sliding windows capture instruction opcodes and immediate values in reversed order. Consequently, maintaining separate `eb` and `el` corpus files is essential for precise classification.

Sources: `[cpu_rec_corpus/ARC32eb.corpus.xz:1-50]`, `[cpu_rec_corpus/ARC32el.corpus.xz:1-35]`, `[cpu_rec_corpus/XtensaEB.corpus.xz:1-38]`, `[cpu_rec_corpus/MIPSeb.corpus.xz:1-31]`

---

## 3. Architecture Catalog Mapping

The following diagram bridges the natural language categorization of architectures to the concrete corpus files and Python/C loading functions that ingest them.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ML["Mainstream\n(X86-64, MIPS, ARM)"]
        EM["Embedded/MCU\n(8051, PIC24, H8S)"]
        DS["DSP/VLIW\n(TriMedia, C6x)"]
        VT["Vintage\n(6502, PDP-11)"]
    end

    subgraph "CorpusFilesSpace"
        CF1["X86-64.corpus.xz"]
        CF2["MIPSeb.corpus.xz"]
        CF3["PIC24.corpus.xz"]
        CF4["H8S.corpus.xz"]
        CF5["TriMedia.corpus.xz"]
        CF6["6502.corpus.xz"]
    end

    subgraph "CodeEntitySpace"
        RC["read_corpus()"]
        LT["load_training()"]
        MC["MarkovCrossEntropy"]
    end

    ML --> CF1
    ML --> CF2
    EM --> CF3
    EM --> CF4
    DS --> CF5
    VT --> CF6

    CF1 --> RC
    CF2 --> RC
    CF3 --> RC
    CF4 --> RC
    CF5 --> RC
    CF6 --> RC

    RC --> LT
    LT --> MC
```

Sources: `[cpu_rec_corpus/ARC32eb.corpus.xz:1-50]`, `[cpu_rec_corpus/MIPSeb.corpus.xz:1-31]`, `[cpu_rec_corpus/H8S.corpus.xz:1-30]`, `[cpu_rec_corpus/6502.corpus.xz:1-2]`

---

## 4. Corpus Processing and Parsing Pipeline

When the recognition engine starts, it decompresses the `.corpus.xz` files using Python's `lzma` module or native C decompression bindings, populating the frequency tables utilized by the Kullback-Leibler (KL) divergence classifier.

```mermaid
graph LR
    CC["CompressedCorpus\n(*.corpus.xz)"] -->|LZMAUnpack| UC["UncompressedBytes"]
    UC -->|ParseFrequencies| NG["N-GramTable\n(Bigram/Trigram)"]
    NG -->|ComputeProbabilities| KLD["MarkovCrossEntropy\nScoring Engine"]
    
    subgraph "CorpusFileExamples"
        E1["ARC32eb.corpus.xz"]
        E2["X86-64.corpus.xz"]
        E3["TriMedia.corpus.xz"]
    end

    E1 -.-> CC
    E2 -.-> CC
    E3 -.-> CC
```

Sources: `[cpu_rec_corpus/ARC32eb.corpus.xz:1-50]`, `[cpu_rec_corpus/TriMedia.corpus.xz:1-45]`, `[cpu_rec_corpus/X86-64.corpus.xz:1-29]`

---

## 5. Summary Table of Representative Corpus Entries

| Architecture Class | Target Architecture | Endianness | Representative File |
| :--- | :--- | :--- | :--- |
| **Mainstream** | X86-64 | Little | `X86-64.corpus.xz` `[cpu_rec_corpus/X86-64.corpus.xz:1-29]()` |
| **Mainstream** | MIPS | Big | `MIPSeb.corpus.xz` `[cpu_rec_corpus/MIPSeb.corpus.xz:1-31]()` |
| **Mainstream** | ARC32 | Big / Little | `ARC32eb.corpus.xz` `[cpu_rec_corpus/ARC32eb.corpus.xz:1-50]()`, `ARC32el.corpus.xz` `[cpu_rec_corpus/ARC32el.corpus.xz:1-35]()` |
| **Embedded/MCU** | Microchip PIC24 | Little | `PIC24.corpus.xz` `[cpu_rec_corpus/PIC24.corpus.xz:1-26]()` |
| **Embedded/MCU** | Renesas H8S | Big | `H8S.corpus.xz` `[cpu_rec_corpus/H8S.corpus.xz:1-30]()` |
| **DSP/VLIW** | Philips TriMedia | Little/Config | `TriMedia.corpus.xz` `[cpu_rec_corpus/TriMedia.corpus.xz:1-45]()` |
| **Vintage** | MOS Technology 6502 | Little | `6502.corpus.xz` `[cpu_rec_corpus/6502.corpus.xz:1-2]()` |
| **Embedded/MCU** | Tensilica Xtensa | Big | `XtensaEB.corpus.xz` `[cpu_rec_corpus/XtensaEB.corpus.xz:1-38]()` |

Sources: `[cpu_rec_corpus/ARC32eb.corpus.xz:1-50]`, `[cpu_rec_corpus/ARC32el.corpus.xz:1-35]`, `[cpu_rec_corpus/XtensaEB.corpus.xz:1-38]`, `[cpu_rec_corpus/TriMedia.corpus.xz:1-45]`, `[cpu_rec_corpus/H8S.corpus.xz:1-30]`, `[cpu_rec_corpus/6502.corpus.xz:1-2]`, `[cpu_rec_corpus/PIC24.corpus.xz:1-26]`, `[cpu_rec_corpus/MIPSeb.corpus.xz:1-31]`, `[cpu_rec_corpus/X86-64.corpus.xz:1-29]`

---

# Page: Non-CPU and Control Corpora

# Non-CPU and Control Corpora

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpu_rec_corpus/#6502#cc65.corpus.xz](cpu_rec_corpus/#6502#cc65.corpus.xz)
- [cpu_rec_corpus/CUDA.corpus.xz](cpu_rec_corpus/CUDA.corpus.xz)
- [cpu_rec_corpus/OCaml.corpus.xz](cpu_rec_corpus/OCaml.corpus.xz)
- [cpu_rec_corpus/WASM.corpus.xz](cpu_rec_corpus/WASM.corpus.xz)
- [cpu_rec_corpus/_mask1.corpus.xz](cpu_rec_corpus/_mask1.corpus.xz)
- [cpu_rec_corpus/_ones.corpus.xz](cpu_rec_corpus/_ones.corpus.xz)
- [cpu_rec_corpus/_words.corpus.xz](cpu_rec_corpus/_words.corpus.xz)
- [cpu_rec_corpus/_words_ucs2.corpus.xz](cpu_rec_corpus/_words_ucs2.corpus.xz)
- [cpu_rec_corpus/_zero.corpus.xz](cpu_rec_corpus/_zero.corpus.xz)

</details>



## Purpose and Scope
This section details the special-purpose control, padding, text-rejection, and pseudo-target corpora stored in `cpu_rec_corpus/`. These entries do not represent physical, native Central Processing Units (CPUs). Instead, they provide critical statistical baselines used by the recognition engine to reject non-code data (such as uninitialized memory, padding bytes, and natural language text), identify virtual machine bytecodes, recognize GPU or accelerator intermediate representations, and account for specific compiler toolchain signatures.

Sources: `cpu_rec_corpus/_words.corpus.xz` [cpu_rec_corpus/_words.corpus.xz:1-24]()

---

## Non-Code Rejection and Padding Corpora
To prevent false-positive architecture identifications on non-code regions of binary files (such as section padding, string tables, or raw data blocks), `cpu_rec` relies on specialized control corpora. These files model the frequency distribution of non-instruction byte patterns:

*   **`_words.corpus.xz`**: Models ASCII text frequency distributions, preventing standard English or configuration strings from being misidentified as rare RISC or CISC instruction sets [cpu_rec_corpus/_words.corpus.xz:1-24]().
*   **`_words_ucs2.corpus.xz`**: Models UTF-16 / UCS-2 wide character strings commonly found in Windows PE resources and localized string tables [cpu_rec_corpus/_words_ucs2.corpus.xz:1-32]().
*   **`_zero.corpus.xz`**: Captures zero-byte padding regions (`0x00`), which are common in section alignment spaces and uninitialized BSS segments [cpu_rec_corpus/_zero.corpus.xz:1-1]().
*   **`_ones.corpus.xz`**: Models `0xFF` padding blocks typically produced by erased Flash memory regions in microcontroller firmware images [cpu_rec_corpus/_ones.corpus.xz:1-1]().
*   **`_mask1.corpus.xz`**: Represents alternating bitmask or repeating pattern structures encountered in raw binary dumps and debugging markers [cpu_rec_corpus/_mask1.corpus.xz:1-1]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace"] -->|ASCII_Text| node1["_words.corpus.xz"]
    sub6["WideStringSpace"] -->|UCS2_Encoding| node2["_words_ucs2.corpus.xz"]
    sub7["NullPaddingSpace"] -->|Zero_Bytes| node3["_zero.corpus.xz"]
    sub8["FlashMemorySpace"] -->|Ones_Bytes| node4["_ones.corpus.xz"]
    sub9["BitmaskSpace"] -->|Repeating_Masks| node5["_mask1.corpus.xz"]
    
    node1 -->|RejectMatch| engine["RejectionPipeline"]
    node2 -->|RejectMatch| engine
    node3 -->|RejectMatch| engine
    node4 -->|RejectMatch| engine
    node5 -->|RejectMatch| engine
```
*Sources: `cpu_rec_corpus/_words.corpus.xz` [cpu_rec_corpus/_words.corpus.xz:1-24](), `cpu_rec_corpus/_words_ucs2.corpus.xz` [cpu_rec_corpus/_words_ucs2.corpus.xz:1-32](), `cpu_rec_corpus/_zero.corpus.xz` [cpu_rec_corpus/_zero.corpus.xz:1-1](), `cpu_rec_corpus/_ones.corpus.xz` [cpu_rec_corpus/_ones.corpus.xz:1-1](), `cpu_rec_corpus/_mask1.corpus.xz` [cpu_rec_corpus/_mask1.corpus.xz:1-1]()`

---

## Virtual Machine, Bytecode, and Accelerator Targets
Modern binary analysis frequently encounters stack-based virtual machines, intermediate representations, and heterogeneous compute architectures. `cpu_rec` includes dedicated statistical profiles for these targets:

*   **`OCaml.corpus.xz`**: Models OCaml bytecode distributions, which exhibit unique opcode frequencies distinct from native machine code [cpu_rec_corpus/OCaml.corpus.xz:1-35]().
*   **`WASM.corpus.xz`**: Captures WebAssembly binary module signatures and instruction distributions (`.wasm`), allowing the engine to correctly classify portable stack-bytecode files [cpu_rec_corpus/WASM.corpus.xz:1-17]().
*   **`CUDA.corpus.xz`**: Models NVIDIA CUDA compiled GPU kernel binaries (PTX/SASS-derived patterns), identifying accelerator-specific instruction streams embedded within fat binaries [cpu_rec_corpus/CUDA.corpus.xz:1-4]().

```mermaid
graph TD
    sub1["BytecodeSpace"] -->|OCaml_VM| node1["OCaml.corpus.xz"]
    sub2["PortableBinarySpace"] -->|WASM_Stack| node2["WASM.corpus.xz"]
    sub3["GPUAccelerationSpace"] -->|CUDA_Kernel| node3["CUDA.corpus.xz"]
    
    node1 -->|ClassifyTarget| engine["StatisticalEngine"]
    node2 -->|ClassifyTarget| engine
    node3 -->|ClassifyTarget| engine
```
*Sources: `cpu_rec_corpus/OCaml.corpus.xz` [cpu_rec_corpus/OCaml.corpus.xz:1-35](), `cpu_rec_corpus/WASM.corpus.xz` [cpu_rec_corpus/WASM.corpus.xz:1-17](), `cpu_rec_corpus/CUDA.corpus.xz` [cpu_rec_corpus/CUDA.corpus.xz:1-4]()`

---

## Compiler-Specific Artifacts
Certain toolchains produce highly specific calling conventions, runtime preludes, or instruction weighting profiles that diverge significantly from generic architectures:

*   **`#6502#cc65.corpus.xz`**: Targets code generated specifically by the `cc65` C compiler suite for the 6502 microprocessor family [cpu_rec_corpus/#6502#cc65.corpus.xz:1-27](). Because `cc65` utilizes a software stack and specialized zero-page pointer conventions, its bigram and trigram frequency distribution differs substantially from hand-written assembly or code produced by competing toolchains (like LLVM-MOS).

Sources: `cpu_rec_corpus/#6502#cc65.corpus.xz` [cpu_rec_corpus/#6502#cc65.corpus.xz:1-27]()

---

## Integration and Data Flow
During analysis, control and non-CPU corpora participate in the exact same Kullback-Leibler (KL) divergence evaluation pipeline as native ISAs. If a sliding window matches a control corpus (`_zero` or `_words`) with a lower cross-entropy score than any physical CPU architecture, the recognition engine classifies the block as non-code or text rather than generating a false positive.

```mermaid
graph TD
    sub1["InputBuffer"] -->|SlidingWindow| window["WindowBlock"]
    window -->|ComputeKL| engine["MarkovCrossEntropy"]
    
    engine -->|ScoreComparison| choice{LowestDivergence}
    
    choice -->|MatchZeroOrOnes| res1["Classification: Padding / Uninitialized"]
    choice -->|MatchWords| res2["Classification: Plain Text / Unicode"]
    choice -->|MatchWASMOrOCaml| res3["Classification: Bytecode Target"]
    choice -->|MatchNativeCPU| res4["Classification: Architecture ISA"]
```
*Sources: `cpu_rec_corpus/_zero.corpus.xz` [cpu_rec_corpus/_zero.corpus.xz:1-1](), `cpu_rec_corpus/_words.corpus.xz` [cpu_rec_corpus/_words.corpus.xz:1-24](), `cpu_rec_corpus/WASM.corpus.xz` [cpu_rec_corpus/WASM.corpus.xz:1-17]()`

---

# Page: Extending the Corpus

# Extending the Corpus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/cpu_rec_sstic_english.md](doc/cpu_rec_sstic_english.md)

</details>



## Purpose and Scope
This page details the methodology and operational workflow for adding new target architectures to the `cpu_rec` recognition engine. It covers corpus file naming conventions, raw binary carving using `dd`, automated text-section extraction via container parsers, handling proprietary or restricted instruction sets (such as `78k` and `TriCore`), and pruning the corpus to optimize execution speed and RAM utilization.

Sources: [README.md:78-90](), [README.md:13-35]()

---

## Corpus File Structure and Compression
Architecture signatures within `cpu_rec` are stored as flat byte streams inside the `cpu_rec_corpus/` directory. Each file represents the training data for a distinct Instruction Set Architecture (ISA) or specific endianness variant (`eb` for big-endian, `el` for little-endian).

- **Naming Convention**: Files must end with the `.corpus` extension (e.g., `Nec78k.corpus`), which can optionally be compressed using `xz` (`Nec78k.corpus.xz`).
- **Data Content**: The file must contain raw executable instructions extracted from valid binaries, representing the representative byte distribution of the target architecture.
- **Python and C Consumption**: The Python implementation (`cpu_rec.py`) loads these files via `read_corpus()` and `load_training()`, handling decompression automatically if the Python `lzma` module or system `unxz` utilities are available. The C native engine (`cpu_rec.c`) reads uncompressed `.corpus` files from `BASEDIR` (`/tmp/cpu_rec_corpus`).

```mermaid
graph TD
    A["RawBinaryBlob"] -->| "CarveCode" | B["CorpusFile[.corpus]" ]
    B -->| "XzCompression" | C["CompressedCorpus[.corpus.xz]" ]
    C -->| "read_corpus" | D["TrainingDataLoad" ]
    D -->| "MarkovCrossEntropy" | E["ModelSignatures" ]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Corpus packaging workflow from raw binary input to internal statistical representation using `read_corpus`.*

Sources: [README.md:7-15](), [README.md:78-85]()

---

## Carving and Extracting Code Sections
To train the statistical model accurately, non-code artifacts (such as headers, data sections, and padding) must be stripped from binaries. Code extraction can be performed manually via carving tools or programmatically through container parsers.

### Manual Carving with `dd`
When analyzing embedded firmware or raw dumps where container headers are absent, target instruction boundaries must be identified manually and carved using `dd`. For instance, extracting a `78k` code section from a Nikon firmware image is performed via:

```bash
dd if=MB50AF1_NikonV12.bin of=Nec78k.corpus bs=1 skip=0x2ba count=0x7d5a
```

### Automated Section Slicing via `elfesteem` and `lief`
For structured container formats (ELF, PE, Mach-O, COFF), `cpu_rec` uses parsing libraries to automatically extract executable text sections (`.text`). 
- If `elfesteem` or `lief` is available in the Python environment, `TrainingData.unpack_file` processes standard binaries and slices out code sections to populate the training database.
- Developers can inspect `build_default_corpus` in `cpu_rec.py` to review programmatic corpus generation routines.

```mermaid
graph TD
    F["ContainerFile(ELF/PE/Mach-O)"] -->| "ContainerParsing" | G["ParserLibrary(elfesteem/lief)"]
    G -->| "ExtractTextSection" | H["TrainingData.unpack_file"]
    H -->| "BuildSignatures" | I["build_default_corpus"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Automated extraction pipeline linking container parsers to `TrainingData.unpack_file` and `build_default_corpus`.*

Sources: [README.md:50-62](), [README.md:78-90](), [doc/cpu_rec_sstic_english.md:10-14]()

---

## Proprietary and Excluded Architectures
Certain architectures present challenges due to proprietary distribution constraints, lack of open toolchains, or insufficient training samples.

- **Excluded Proprietary Architectures**: Architectures such as `78k` and `TriCore` often lack accessible public corpora or standard ELF compilation pipelines. Consequently, signatures for these architectures must be hand-carved from specific vendor firmware updates or specialized SDK binaries.
- **Data Quality Considerations**: As noted in statistical evaluations, adding low-quality or insufficiently sized training corpora introduces perturbations into the bigram and trigram frequency distribution, leading to false positives or classification drift. Developers must validate new additions by checking Kullback-Leibler Divergence (KLD) metrics against neighboring instruction sets.

Sources: [README.md:78-90](), [doc/cpu_rec_sstic_english.md:27-32]()

---

## Corpus Pruning for Performance Optimization
Loading and evaluating a comprehensive corpus with over 70 architectures impacts both initialization time and memory consumption. 

- **Performance Profile**: On standard hardware, corpus initialization requires approximately 25 seconds and 1 GB of RAM in Python, while the C native engine consumes up to 8 GB of RAM due to dense data structures. Analysis throughput operates at roughly one minute per megabyte of binary data.
- **Targeted Pruning**: For specific analysis tasks (such as firmware auditing where exotic ISAs like `Cray` or `MMIX` will never appear), developers should delete unused `.corpus` or `.corpus.xz` files from `cpu_rec_corpus/`. Pruning extraneous signatures reduces memory overhead and accelerates KL divergence evaluations across sliding windows.

Sources: [README.md:28-35](), [doc/cpu_rec_sstic_english.md:40-42]()

---

# Page: C Implementation and CI

# C Implementation and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/portability.yml](.github/workflows/portability.yml)
- [cpu_rec.c](cpu_rec.c)

</details>



This section provides an overview of the high-performance native C implementation of the recognition engine (`cpu_rec.c`) and the automated continuous integration (CI) and static analysis pipelines that validate portability across operating systems, runtime environments, and architectures. 

For comprehensive deep dives into each component, refer to the dedicated child pages linked below.

Sources: [`cpu_rec.c:1-143`]()

---

## 4.1 Native C Engine Overview

The native C engine (`cpu_rec.c`) provides a high-speed alternative to the Python recognition pipeline, delivering roughly a 4x performance increase [cpu_rec.c:1-3](). It reads uncompressed corpus signature files from a designated base directory (`/tmp/cpu_rec_corpus`), computes bigram (`M2C`) and trigram (`M3C`) occurrence counts, normalizes them into frequency distributions, and computes the Kullback-Leibler (KL) divergence against target binary files [cpu_rec.c:4-143]().

Unlike the Python implementation, the native engine operates on whole files without sliding window heuristics or container unpacking [cpu_rec.c:1-6](). 

For full technical details on buffer sizing (`BUFSIZE`), memory allocation strategies, and command-line usage, see [cpu_rec.c Native Engine](#4.1).

Sources: [`cpu_rec.c:1-143`]()

---

## 4.2 Portability and Testing Workflows

Automated testing across diverse operating systems and interpreter versions is defined in the GitHub Actions workflow [`.github/workflows/portability.yml:1-150](). The test matrix covers Ubuntu and macOS environments alongside multiple Python runtimes including standard CPython, PyPy, GraalPy, and legacy Python 2.4.6 [`.github/workflows/portability.yml:1-16`, `96-114](). 

The workflow validates core functionalities such as:
- Corpus uncompression under constrained environments [`.github/workflows/portability.yml:27-31`]()
- Integration and testing with multiple `elfesteem` forks via `PYTHONPATH` [`.github/workflows/portability.yml:38-61`]()
- Optional `lief` and `binwalk` module integration [`.github/workflows/portability.yml:62-95`]()
- Compilation and execution of the native C engine in the `test-C` job [`.github/workflows/portability.yml:132-150`]()

For details on the matrix configuration and legacy compatibility steps, see [Portability Workflow](#4.2).

Sources: [`.github/workflows/portability.yml:1-150]()

---

## 4.3 CodeQL Static Analysis

Static code analysis is integrated to maintain code security and quality standards across the repository. Automated workflows trigger analysis scans using GitHub's security-and-quality query suites, ensuring that both Python and C code contributions adhere to safety guidelines.

For configuration triggers, permissions, and build steps, see [CodeQL Static Analysis](#4.3).

---

## Architecture and CI Pipeline Overview

The following diagram illustrates the relationship between the CI testing matrix, static analysis workflows, and the native C compilation pipeline:

```mermaid
graph TD
    subgraph CI_Workflows ["CI Workflows"]
        portability["portability.yml"] --> matrixTest["Matrix OS: Ubuntu/macOS"]
        portability --> pythonVersions["Runtimes: CPython/PyPy/GraalPy/Py2.4"]
        portability --> testCJob["test-C Job"]
        codeql["codeql.yml"] --> securitySuite["Security and Quality Suite"]
    end

    subgraph Native_C_Engine ["Native C Engine"]
        gccBuild["gcc -O3 -o cpu_rec cpu_rec.c -lm"] --> cBinary["cpu_rec Executable"]
        cBinary --> parseCorpus["read_corpus() /tmp/cpu_rec_corpus"]
        parseCorpus --> computeStats["count_ngrams() & KLdivergence()"]
    end

    testCJob --> gccBuild
```
Sources: [`.github/workflows/portability.yml:1-150](), [`cpu_rec.c:1-143`]()

---

# Page: cpu_rec.c Native Engine

# cpu_rec.c Native Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/portability.yml](.github/workflows/portability.yml)
- [cpu_rec.c](cpu_rec.c)

</details>



## Purpose and Scope
`cpu_rec.c` is the high-performance native C implementation of the statistical CPU recognition engine [cpu_rec.c:1-6](). It provides approximately a 4x execution speedup over the primary Python pipeline (`cpu_rec.py`) [cpu_rec.c:1-3]() by operating directly on raw byte streams. However, it is designed as a specialized standalone tool rather than a drop-in replacement: it performs whole-file-only analysis (omitting the sliding-window heuristic and container unpacking via `elfesteem` or `lief`) and incurs a heavy memory footprint due to non-sparse allocation models [cpu_rec.c:1-6]().

Sources: `cpu_rec.c:1-6`

---

## Data Structures and Memory Layout
The native engine maps statistical n-gram distributions into fixed-size, dense arrays [cpu_rec.c:1-6](). Because it does not use sparse dictionaries, memory allocation scales directly with the alphabet permutations for bigrams and trigrams.

Constants and structures are defined as follows:
* `BUFSIZE`: Fixed buffer chunk size of `80` bytes for file streaming [cpu_rec.c:16]().
* `M2C`: Bigram matrix dimension size equal to $256 \times 256 = 65,536$ elements [cpu_rec.c:17]().
* `M3C`: Trigram tensor dimension size equal to $256 \times 256 \times 256 = 16,777,216$ elements [cpu_rec.c:18]().
* `fp_t`: Floating-point type defined as `double` to maintain precision during divergence calculations [cpu_rec.c:19]().
* `struct stats`: Core data container holding pointers to the bigram array (`m2`), trigram array (`m3`), and the architecture name string (`arch`) [cpu_rec.c:20-23]().

### Diagram: Natural Language Space to Code Entity Space (Data Models)
The following diagram connects high-level statistical concepts to their concrete data structures in `cpu_rec.c`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Bigram Probability Distribution"]
        B["Trigram Probability Distribution"]
        C["Target Architecture Identity"]
    end

    subgraph "Code Entity Space"
        D["fp_t *m2"]
        E["fp_t *m3"]
        F["char *arch"]
    end

    A -->|"Allocated via M2C (65536 entries)"| D
    B -->|"Allocated via M3C (16777216 entries)"| E
    C -->|"Stored via strndup()"| F

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `cpu_rec.c:16-23`

---

## Core Engine Functions (`count_ngrams` and `make_frequencies`)
Byte frequency analysis is driven by `count_ngrams()` and normalized by `make_frequencies()` [cpu_rec.c:25-80]().

* `increment()`: Iterates across an input byte buffer starting from index 2, updating bigram counts (`buffer[i] + 256*buffer[i-1]`) and trigram counts (`buffer[i] + 256*buffer[i-1] + 256*256*buffer[i-2]`) [cpu_rec.c:25-32]().
* `count_ngrams()`: Opens a target file in binary read mode (`"rb"`), allocates 128+ megabytes for `m2` and `m3` via `malloc()`, streams data in chunks using `BUFSIZE`, handles rolling buffer boundaries across chunk reads, and returns a populated `struct stats` [cpu_rec.c:34-60]().
* `make_frequencies()`: Applies additive smoothing using a specified `base` parameter (e.g., `0.01` for corpus models, `0` for test files), accumulates the total sum of frequencies, and normalizes all array elements into probability distributions [cpu_rec.c:62-80]().

Sources: `cpu_rec.c:25-80`

---

## Corpus Loading and KL Divergence (`read_corpus` and `KLdivergence`)
The engine discovers signature profiles from an uncompressed corpus directory and computes information-theoretic divergence [cpu_rec.c:82-126]().

* `BASEDIR`: Hardcoded directory path pointing to `"/tmp/cpu_rec_corpus"` [cpu_rec.c:6,82]().
* `read_corpus()`: Opens `BASEDIR` via `opendir()`, iterates through directory entries using `readdir()`, filters for files terminating with the `.corpus` extension, extracts architecture names via `strndup()`, invokes `count_ngrams()`, and applies corpus smoothing (`0.01`) via `make_frequencies()` [cpu_rec.c:84-116]().
* `KLdivergence()`: Computes the Kullback-Leibler divergence $D_{KL}(P \parallel Q)$ between a target sample probability distribution `P` and a reference corpus model distribution `Q` over a given size `sz` [cpu_rec.c:118-126]().

Sources: `cpu_rec.c:82-126`

---

## Execution Flow and Pipeline (`main`)
The program's entry point orchestrates corpus loading and evaluates each command-line argument against all loaded architecture profiles [cpu_rec.c:128-143]().

### Diagram: Natural Language Space to Code Entity Space (Execution Pipeline)
This diagram maps end-to-end corpus reading and similarity scoring execution phases to their respective C functions and variables.

```mermaid
graph TD
    subgraph "Natural Language Space"
        LP["Corpus Signature Discovery"]
        FS["Binary Target File Analysis"]
        SC["Cross-Entropy / Divergence Ranking"]
    end

    subgraph "Code Entity Space"
        FN1["read_corpus()"]
        FN2["count_ngrams()"]
        FN3["KLdivergence()"]
        VAR1["struct stats *corpus"]
        VAR2["struct stats c"]
    end

    LP -->|"Scans /tmp/cpu_rec_corpus"| FN1
    FN1 -->|"Returns array"| VAR1
    FS -->|"Processes argv[i]"| FN2
    FN2 -->|"Populates struct"| VAR2
    SC -->|"Compares c vs corpus[h]"| FN3

    style LP fill:#fff,stroke:#000,stroke-width:1px
    style FS fill:#fff,stroke:#000,stroke-width:1px
    style SC fill:#fff,stroke:#000,stroke-width:1px
    style FN1 fill:#fff,stroke:#000,stroke-width:1px
    style FN2 fill:#fff,stroke:#000,stroke-width:1px
    style FN3 fill:#fff,stroke:#000,stroke-width:1px
    style VAR1 fill:#fff,stroke:#000,stroke-width:1px
    style VAR2 fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `cpu_rec.c:128-143`

---

## Performance, Limitations, and CI Integration
While `cpu_rec.c` offers a ~4x execution speedup [cpu_rec.c:1-3](), its architectural trade-offs restrict its use cases:
1. **Whole-File Limitation**: Unlike `cpu_rec.py`, it does not implement a sliding window or container section extraction (`.text` parsing) [cpu_rec.c:1-3](). Feeding a containerized binary (such as an ELF executable containing multiple sections or metadata) computes statistics across the entire file indiscriminately.
2. **Memory Overhead**: Dense allocation of bigram (`M2C`) and trigram (`M3C`) structures for every corpus entry requires substantial RAM [cpu_rec.c:4-6]().
3. **CI Compilation**: The test suite validates the C engine under the `test-C` job in `.github/workflows/portability.yml`, where corpus files are uncompressed to `/tmp/cpu_rec_corpus` and compiled using `gcc -O3 -o cpu_rec cpu_rec.c -lm` [.github/workflows/portability.yml:132-149]().

Sources: `cpu_rec.c:1-6`, `.github/workflows/portability.yml:132-150`

---

# Page: Portability Workflow

# Portability Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/portability.yml](.github/workflows/portability.yml)
- [cpu_rec.c](cpu_rec.c)

</details>



The portability workflow is defined in [.github/workflows/portability.yml]() and ensures that `cpu_rec` runs reliably across a wide spectrum of operating systems, Python interpreter implementations (CPython, PyPy, GraalPy, and legacy Python 2.4.6), binary parsing backends (`elfesteem` forks and `lief`), and integration layers (`binwalk`). Additionally, it validates native C performance and correctness via `cpu_rec.c`.

Sources: [.github/workflows/portability.yml:1-149]()

---

## 1. CI Matrix and Environment Strategy

The primary test job, designated as `test`, executes a build matrix combining multiple operating systems (`ubuntu-20.04`, `ubuntu-latest`, and `macos-latest`) with diverse Python runtime versions (`3.10`, `pypy2.7`, `pypy3.9`, and `graalpy-22.3`) [is defined in .github/workflows/portability.yml:10-16](). 

Each runner initializes the repository via `actions/checkout@v4` [is defined in .github/workflows/portability.yml:18](), configures the target Python interpreter using `actions/setup-python@v5` [is defined in .github/workflows/portability.yml:20-22](), and computes the major version number to conditionalize step execution [is defined in .github/workflows/portability.yml:23-26](). For `pypy2.7` environments lacking a native `lzma` module, the corpus archives are pre-extracted using system `xz-utils` [is defined in .github/workflows/portability.yml:27-31]().

```mermaid
graph TD
    A["GitHubPushOrPR"] --> B["testMatrixJob"]
    B --> C["Ubuntu2004/Latest"]
    B --> D["MacosLatest"]
    C --> E["CPython310"]
    C --> F["PyPy27/PyPy39"]
    C --> G["GraalPy223"]
    E --> H["cpu_rec.pyExecution"]
    F --> H
    G --> H

    sub-section-sources
    Sources: [.github/workflows/portability.yml:1-17]()
```

Sources: [.github/workflows/portability.yml:1-31]()

---

## 2. Parsing Backend Flexibility: `elfesteem` Forks

To verify compatibility with various forks and historical iterations of the ELF/Mach-O/PE parsing library `elfesteem`, the workflow clones three distinct repositories and injects them into the execution path via the `PYTHONPATH` environment variable [is defined in .github/workflows/portability.yml:38-61]():

1. **`LRGH` fork**: Cloned into `elfesteem.LRGH` and tested across general execution contexts [is defined in .github/workflows/portability.yml:38-49]().
2. **`airbus-seclab` fork**: Cloned into `elfesteem.seclab` and tested on Python 2 environments on Linux [is defined in .github/workflows/portability.yml:42-55]().
3. **`serpilliere` fork**: Cloned into `elfesteem.serpi` and validated similarly under Linux Python 2 [is defined in .github/workflows/portability.yml:44-61]().

```mermaid
graph TD
    sub-section-mapping["Mapping: Natural Language to Code Entities"]
    CLI["cpu_rec.py CLI"] -->|Imports| Parser["elfesteem Module"]
    Parser -->|Overridden By| LRGH["elfesteem.LRGH"]
    Parser -->|Overridden By| Seclab["elfesteem.seclab"]
    Parser -->|Overridden By| Serpi["elfesteem.serpi"]

    sub-section-sources
    Sources: [.github/workflows/portability.yml:38-61]()
```

Sources: [.github/workflows/portability.yml:38-61]()

---

## 3. Lief and Binwalk Integration

For Python 3 environments (excluding macOS GraalPy configurations), the workflow installs `lief` via `pip` to test alternative deep binary structure parsing [is defined in .github/workflows/portability.yml:62-70](). It also validates usage of `cpu_rec` as a standard Python module via direct function invocation [is defined in .github/workflows/portability.yml:71-73]().

Binwalk integration is tested by cloning the official `binwalk` repository, installing it locally, and registering `cpu_rec.py` and `cpu_rec_corpus` inside the user configuration directory (`~/.config/binwalk/modules`) [is defined in .github/workflows/portability.yml:74-95](). This allows binwalk to invoke the statistical CPU recognition engine using the `-%` or `--markov` options.

Sources: [.github/workflows/portability.yml:62-95]()

---

## 4. Legacy Python 2.4.6 Pipeline

To guarantee support for legacy environments, a dedicated `python24` job runs on `ubuntu-latest` [is defined in .github/workflows/portability.yml:96-100](). It downloads the official CPython 2.4.6 source distribution, compiles it from source via `./configure` and `make`, and links it to `/usr/local/bin/python` [is defined in .github/workflows/portability.yml:101-110](). 

Because Python 2.4 lacks a built-in `lzma` module, the corpus files are uncompressed beforehand [is defined in .github/workflows/portability.yml:115-117](). The workflow then executes `cpu_rec.py` against `/bin/sh` using both raw corpus files and pre-cached statistical data, followed by validation with the `LRGH` `elfesteem` fork [is defined in .github/workflows/portability.yml:118-131]().

Sources: [.github/workflows/portability.yml:96-131]()

---

## 5. Native C Implementation and Testing (`test-C`)

The workflow includes a `test-C` job that runs on both Ubuntu and macOS runners to compile and test the high-performance C engine defined in `cpu_rec.c` [is defined in .github/workflows/portability.yml:132-137]() [is defined in cpu_rec.c:1-143]().

```mermaid
graph TD
    sub-section-mapping["Mapping: CI Job Steps to C Engine Entities"]
    StepCheckout["actions/checkout@v4"] --> StepUncompress["Copy and Uncompress corpus to /tmp"]
    StepUncompress --> StepCompile["gcc -O3 -o cpu_rec cpu_rec.c -lm"]
    StepCompile --> StepExecute["./cpu_rec /bin/sh"]
    StepExecute -->|Calls| FnRead["read_corpus() in cpu_rec.c"]
    FnRead -->|Calls| FnCount["count_ngrams() in cpu_rec.c"]
    FnCount -->|Computes| FnKL["KLdivergence() in cpu_rec.c"]

    sub-section-sources
    Sources: [.github/workflows/portability.yml:132-149](), [cpu_rec.c:1-143]()
```

The compilation step optimizes the binary using `-O3` and links the math library (`-lm`) [is defined in .github/workflows/portability.yml:144-146](). The native executable reads uncompressed corpus files located in `BASEDIR` (`/tmp/cpu_rec_corpus`) [is defined in cpu_rec.c:82-116](), computes bigram and trigram frequency distributions (`M2C` and `M3C`) [is defined in cpu_rec.c:16-32](), and outputs Kullback-Leibler divergence metrics for target binaries [is defined in cpu_rec.c:118-143]().

Sources: [.github/workflows/portability.yml:132-149](), [cpu_rec.c:1-143]()

---

# Page: CodeQL Static Analysis

# CodeQL Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)

</details>



## Purpose and Scope

The `.github/workflows/codeql.yml` file defines the automated Continuous Integration (CI) static analysis pipeline for the `cpu_rec` codebase. Its primary function is to integrate GitHub's CodeQL security engine to scan the Python source files for potential vulnerabilities, security bugs, and code quality issues whenever changes are introduced via pushes or pull requests.

Sources: [.github/workflows/codeql.yml:1-39]()

---

## Workflow Triggers and Execution Strategy

The analysis workflow is configured to execute automatically under specific Git events and runs within a managed virtual environment using a build matrix.

- **Trigger Events**: The pipeline is initiated on any `push` event targeting the `master` branch as well as any `pull_request` targeting `master` [mathfrak][.github/workflows/codeql.yml:3-8]().
- **Runner Environment**: The job executes on the `ubuntu-latest` GitHub-hosted runner instance `[.github/workflows/codeql.yml:9-12]()`.
- **Strategy Matrix**: A non-failing-fast strategy matrix is defined with a single language target (`python`), allowing for clean expansion if additional language analyzers are integrated later `[.github/workflows/codeql.yml:18-22]()`.

```mermaid
graph TD
    Trigger["Git Events"] -->|Push / PR to master| Job["analyze Job"]
    Job --> Runner["ubuntu-latest Runner"]
    Runner --> Matrix["Strategy Matrix: python"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

Sources: [.github/workflows/codeql.yml:3-22]()

---

## Job Permissions

To interact with the GitHub Security API and upload SARIF analysis reports, the `analyze` job explicitly declares a fine-grained permissions block:

- `actions: read`: Grants permission to read metadata about workflow actions.
- `contents: read`: Grants permission to check out and read repository contents.
- `security-events: write`: Required to upload CodeQL analysis results and display security alerts in the GitHub security tab.

```mermaid
graph TD
    JobAnalyze["analyze Job"] --> PermActions["actions: read"]
    JobAnalyze --> PermContents["contents: read"]
    JobAnalyze --> PermSecurity["security-events: write"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

Sources: [.github/workflows/codeql.yml:9-17]()

---

## CodeQL Initialization and Query Suites

The analysis setup proceeds through distinct workflow steps. The initialization phase configures the CodeQL database for the target language and selects the query suites to execute against the codebase.

- **Checkout**: The repository files are retrieved using `actions/checkout@v4` `[.github/workflows/codeql.yml:23-26]()`.
- **Initialization**: The `github/codeql-action/init@v3` action prepares the environment for Python analysis `[.github/workflows/codeql.yml:27-32]()`.
- **Query Selection**: The `queries` parameter is set to `+security-and-quality`, ensuring that both security vulnerability queries and code maintainability/quality rules are executed against the repository `[.github/workflows/codeql.yml:31-31]`.

Sources: [.github/workflows/codeql.yml:23-32]()

---

## Build and Analysis Pipeline

Because `cpu_rec` contains a mix of Python scripts and a native C engine (`cpu_rec.c`), the pipeline utilizes automated build detection followed by result uploading.

- **Autobuild**: The `github/codeql-action/autobuild@v3` step attempts to automatically detect and compile any build systems present in the repository (such as the native C compilation routines) `[.github/workflows/codeql.yml:33-35]()`.
- **Perform Analysis**: The `github/codeql-action/analyze@v3` step executes the selected query suite against the generated CodeQL database and uploads the findings, categorizing results by language (`/language:python`) `[.github/workflows/codeql.yml:36-39]()`.

```mermaid
graph TD
    StepCheckout["Checkout Step"] --> StepInit["Initialize CodeQL"]
    StepInit --> StepAutobuild["Autobuild"]
    StepAutobuild --> StepAnalyze["Perform CodeQL Analysis"]
    StepAnalyze --> SARIF["Upload SARIF Results"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

Sources: [.github/workflows/codeql.yml:23-39]()

---

# Page: Documentation and Licensing

# Documentation and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENCE](LICENCE)
- [doc/cpu_rec_sstic_english.md](doc/cpu_rec_sstic_english.md)

</details>



## Purpose and Scope
This page provides a high-level overview of the research documentation, academic publications, and licensing terms associated with the `cpu_rec` repository. The project includes extensive design documentation detailing the statistical recognition engine, as well as open-source licensing terms governing software distribution. 

For comprehensive technical analysis and deeper context, please refer to the child pages:
- [SSTIC Paper and Slides](#5.1)
- [Licence and Redistribution Constraints](#5.2)

---

## 5.1 SSTIC Paper and Slides

The project documentation includes a comprehensive scientific paper and accompanying presentation materials detailing the theoretical foundations of statistical CPU architecture recognition [doc/cpu_rec_sstic_english.md:1-54](). 

The research paper outlines the primary motivation behind `cpu_rec`: reverse-engineering binary blobs and embedded firmware where standard container headers (such as ELF, PE, or Mach-O `text` sections) are missing or stripped [doc/cpu_rec_sstic_english.md:4-10](). To solve this without brute-forcing every instruction set architecture (ISA) in a disassembler, the engine leverages statistical properties of instruction decoders using bigrams, trigrams, and Kullback-Leibler Divergence (KLD) [doc/cpu_rec_sstic_english.md:14-37]().

```mermaid
graph TD
    A[""ResearchMotivation""] -->|"MissingHeaders"| B[""doc/cpu_rec_sstic_english.md""]
    B -->|"StatisticalAnalysis"| C[""MarkovCrossEntropy""]
    B -->|"KLDivergence"| D[""cpu_rec.py""]
    C -->|"BigramsTrigrams"| E[""cpu_rec_corpus/""]
```
*Sources: [doc/cpu_rec_sstic_english.md:4-54]()*

For details on corpus construction, performance comparisons against `scikit-learn`, and evaluation metrics, see [SSTIC Paper and Slides](#5.1).

Sources: `[doc/cpu_rec_sstic_english.md:1-54]()`

---

## 5.2 Licence and Redistribution Constraints

The codebase and associated tools are made available under open-source terms, permitting modification, commercial use, and redistribution under specific compliance guidelines [LICENCE:1-125]().

The project is governed by the Apache License Version 2.0 [LICENCE:1-3](). However, users must be aware that while the source code and standard corpus files (`.corpus.xz`) are freely distributable, certain architecture training sets derived from proprietary toolchains or third-party binaries carry specific redistribution constraints or copyright restrictions. 

```mermaid
graph TD
    A[""ProjectLicensing""] -->|"Apache2.0"| B[""LICENCE""]
    A -->|"CorpusFiles"| C[""cpu_rec_corpus/""]
    B -->|"SourceAndObject"| D[""cpu_rec.py""]
    C -->|"ProprietaryLimits"| E[""ExcludedArchitectures""]
```
*Sources: [LICENCE:1-125]()*

For a complete breakdown of licensing terms, copyright notices, and details on restricted corpus files, see [Licence and Redistribution Constraints](#5.2).

Sources: `[LICENCE:1-125]()`

---

# Page: SSTIC Paper and Slides

# SSTic Paper and Slides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/cpu_rec_slides.pdf](doc/cpu_rec_slides.pdf)
- [doc/cpu_rec_slides_english.pdf](doc/cpu_rec_slides_english.pdf)
- [doc/cpu_rec_sstic_english.md](doc/cpu_rec_sstic_english.md)

</details>



## Purpose and Scope

This page summarizes the core research, design motivations, methodology, and performance evaluations presented in the Airbus SSTIC paper (`doc/cpu_rec_sstic_english.md`) and the accompanying French and English slide decks (`doc/cpu_rec_slides.pdf`, `doc/cpu_rec_slides_english.pdf`). It bridges the conceptual design choices—such as the transition from natural language processing models to instruction set architecture (ISA) recognition—with the concrete implementations in `cpu_rec.py` and `cpu_rec.c`.

---

## Motivation and Problem Statement

During security audits and reverse engineering of embedded systems, analysts frequently encounter raw binary blobs, firmware dumps, or non-standard container formats that lack metadata, symbol tables, or headers (such as ELF, PE, Mach-O, or COFF) specifying the target CPU architecture `[doc/cpu_rec_sstic_english.md:4-10]()`. 

Traditionally, analysts must resort to trial-and-error using disassemblers like IDA Pro, iteratively testing every known architecture to inspect whether the generated instruction stream is semantically valid `[doc/cpu_rec_sstic_english.md:11-12]()`. `cpu_rec` automates this discovery phase by statistically identifying the Instruction Set Architecture (ISA) and locating executable code sections (`.text`) within arbitrary binary files `[doc/cpu_rec_sstic_english.md:12]()`.

```mermaid
graph TD
    A["RawBinaryBlob"] --> B["FileAnalysisdeduce"]
    B --> C["WindowExtraction"]
    C --> D["MarkovCrossEntropycompute_KL"]
    D --> E["ISAIdentification"]

    subgraph "NaturalLanguageSpace"
        F["BagOfWordsModel"] --> G["NGramFrequencies"]
    end

    subgraph "CodeEntitySpace"
        H["cpu_rec.py"] --> I["MarkovCrossEntropy"]
        I --> J["TrainingData"]
    end

    F -.-> H
    G -.-> I
```

Sources: `doc/cpu_rec_sstic_english.md:4-13]`, `doc/cpu_rec_sstic_english.md:21-25]()`

---

## Statistical Methodology and Model Selection

### The Bag-of-Words Model for Machine Code
`cpu_rec` treats binary code as a sequence of bytes, extending the **bag-of-words model** originally developed for natural language processing to computer instructions `[doc/cpu_rec_sstic_english.md:21-24]()`. Because every CPU contains an instruction decoder that processes incoming byte streams to route execution to arithmetic logic units, the distribution of bytes following an opcode is non-uniform and characteristic of a specific ISA `[doc/cpu_rec_sstic_english.md:17-19]()`. These statistical signatures are further shaped by compiler idioms, function prologues/epilogues, and embedded constants `[doc/cpu_rec_sstic_english.md:19]()`.

### From Multinomial Naive Bayes to Kullback-Leibler Divergence
Initial experiments using `scikit-learn` tested standard machine learning algorithms, specifically Multinomial Naive Bayes on n-grams `[doc/cpu_rec_sstic_english.md:21-28]`. However, Multinomial Naive Bayes fails to provide a reliable measure of classification confidence, making it difficult to detect unknown or unsupported architectures and filter noisy training data `[doc/cpu_rec_sstic_english.md:28-32]()`.

To resolve this, `cpu_rec` uses **Kullback-Leibler Divergence (KLD)** (relative entropy) as a distance metric between the n-gram distribution of an unknown binary window and the reference signatures of known architectures in the corpus `[doc/cpu_rec_sstic_english.md:33-37]()`. A KLD classifier provides a continuous confidence score, allowing the engine to quantify proximity to known ISAs `[doc/cpu_rec_sstic_english.md:37]()`.

```mermaid
graph TD
    A["BinaryByteStream"] --> B["SlidingWindow0x40To0x1000"]
    B --> C["BigramTrigramExtraction"]
    C --> D["MarkovCrossEntropycompute_KL"]
    D --> E["KLDivergenceScoring"]
    E --> F{"BigramTrigramAgreement"}
    F -->|Match| G["RecognizedISA"]
    F -->|Mismatch| H["UnknownOrLowConfidence"]

    subgraph "CodeEntities"
        I["MarkovCrossEntropy"]
        J["FileAnalysisdeduce"]
    end

    D -.-> I
    B -.-> J
```

Sources: `doc/cpu_rec_sstic_english.md:14-38]()`

---

## Implementation Trade-offs and Performance

To eliminate external dependencies like `scikit-learn` and optimize performance for sparse data structures, the author implemented a custom inference engine in `cpu_rec.py` alongside a high-performance native counterpart in `cpu_rec.c` `[doc/cpu_rec_sstic_english.md:39-40]()`.

### Performance Benchmarks
* **`cpu_rec.py` (Python with sparse structures)**: ~25 seconds and 1 GB RAM to build signatures for 70 architectures; analysis throughput runs at approximately 60 seconds per megabyte of binary data `[doc/cpu_rec_sstic_english.md:40-41]()`.
* **`scikit-learn` baseline**: ~90 seconds and 1 GB RAM for signature creation `[doc/cpu_rec_sstic_english.md:40]()`.
* **`cpu_rec.c` (Native C implementation)**: ~10 seconds and 8 GB RAM (due to dense matrix allocation rather than sparse structures) `[doc/cpu_rec_sstic_english.md:40]()`.

Sources: `doc/cpu_rec_sstic_english.md:39-41]()`

---

## Validation and Confidence Metrics

Because the corpus quality across rare or vintage architectures varies significantly, `cpu_rec` restricts its primary feature set to bigrams and trigrams (`n=2, 3`), as higher-order n-grams suffer from data sparsity in smaller training corpora `[doc/cpu_rec_sstic_english.md:43-44]()`.

To validate recognition accuracy, the engine computes independent KLD scores for bigrams and trigrams `[doc/cpu_rec_sstic_english.md:46]()`. If the top-matching architecture for bigrams diverges from the top-matching architecture for trigrams, the tool flags a potential recognition failure `[doc/cpu_rec_sstic_english.md:46]()`. Detailed debug output exposes all KLD vectors, aiding developers in verifying that new corpus additions do not pollute the decision boundaries of existing architectures `[doc/cpu_rec_sstic_english.md:46-47]()`.

Sources: `doc/cpu_rec_sstic_english.md:43-47]()`

---

# Page: Licence and Redistribution Constraints

# Licence and Redistribution Constraints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENCE](LICENCE)
- [README.md](README.md)

</details>



## Purpose and Scope
This page details the licensing framework governing the `cpu_rec` codebase and explains the legal and technical constraints surrounding the redistribution of specific architecture training corpora. While the source code components of `cpu_rec` are distributed under open-source terms, the binary corpora used for statistical CPU recognition present unique redistribution challenges due to copyright laws, proprietary firmware containment, and third-party intellectual property.

Sources: `LICENCE:1-202` [LICENCE](), `README.md:1-125` [README.md]()

---

## Apache 2.0 License Framework
The core software components—including the Python recognition engine (`cpu_rec.py`), the native C engine (`cpu_rec.c`), and project documentation—are licensed under the **Apache License, Version 2.0**. 

Under `LICENCE`, recipients are granted a perpetual, worldwide, non-exclusive, no-charge, royalty-free copyright and patent license to:
* Reproduce and distribute copies of the Work or Derivative Works in Source or Object form (`LICENCE:66-72` [LICENCE]()).
* Prepare derivative works, publicly display, perform, and sublicense the software (`LICENCE:66-72` [LICENCE]()).

However, redistribution requires adherence to specific conditions:
1. Providing a copy of the Apache 2.0 license with any redistribution (`LICENCE:94-95` [LICENCE]()).
2. Retaining copyright, patent, trademark, and attribution notices in source forms (`LICENCE:100-104` [LICENCE]()).
3. Including prominent notices if any source files are modified (`LICENCE:97-99` [LICENCE]()).

```mermaid
graph TD
    A["UserWork"] -->|"SubjectTo"| B["Apache20License"]
    B --> C["CopyrightGrant"]
    B --> D["PatentGrant"]
    B --> E["RedistributionConditions"]
    E --> F["IncludeLICENCE"]
    E --> G["RetainNotices"]
    E --> H["StateModifications"]

    sub5["Code Entities"]
    sub5 -.-> I["cpu_rec.py"]
    sub5 -.-> J["cpu_rec.c"]
    sub5 -.-> K["LICENCE"]
```
*Figure 1: Mapping Apache 2.0 License Terms to Code Entities (`cpu_rec.py`, `cpu_rec.c`, `LICENCE`).*

Sources: `LICENCE:1-202` [LICENCE]()

---

## Corpus Redistribution Constraints and Proprietary Code
The `cpu_rec_corpus/` directory relies on signature files representing various instruction set architectures (ISAs). While many standard architectures are derived from open-source toolchains, Linux kernel builds, or freely available public domain toolchains, certain specialized or embedded architectures cannot be bundled or redistributed within the public repository.

### Proprietary Firmware Carving
As documented in `README.md`, building training data for proprietary or closed-source architectures often requires carving `.text` sections directly from vendor-supplied binary blobs or firmware updates [README.md:78-89](). For instance, extracting training data for architectures like the NEC 78k from proprietary firmware involves precise byte-offset slicing:
```bash
dd if=MB50AF1_NikonV12.bin of=Nec78k.corpus bs=1 skip=0x2ba count=0x7d5a
```
*Source: `README.md:86-89` [README.md]()*

### Legal Implications of Binary Corpora
1. **Copyrighted Machine Code:** Machine instructions extracted from proprietary commercial binaries remain the intellectual property of their respective vendors. Distributing these raw instruction byte sequences in `.corpus` files can violate copyright law.
2. **Excluded Architectures:** Certain architectures (such as proprietary automotive or microcontroller variants like 78k and TriCore) are explicitly excluded from the default distribution bundle to mitigate legal liability regarding trade secrets and unauthorized redistribution of proprietary object code [README.md:32-34, 78-89]().
3. **User Responsibility:** Users wishing to train `cpu_rec` on proprietary, vendor-specific, or non-redistributable ISAs must locally carve their own training data using `build_default_corpus` or utility extraction scripts rather than distributing the resulting corpus files publicly [README.md:13-15, 78-89]().

```mermaid
graph TD
    A["VendorBinaryBlob"] -->|"ProprietaryFirmware"| B["BinaryExtraction"]
    B -->|"ddSkipCount"| C["LocalCorpusFile"]
    C -->|"RedistributionBlocked"| D["ExclusionFromRepo"]
    
    sub6["Code & Corpus Entities"]
    sub6 -.-> E["build_default_corpus"]
    sub6 -.-> F["cpu_rec_corpus/"]
    sub6 -.-> G["README.md"]
```
*Figure 2: Data Flow from Proprietary Binary Blobs to Local Corpus Sourcing, highlighting exclusion constraints.*

Sources: `README.md:13-15`, `README.md:32-34`, `README.md:78-89` [README.md]()

---

## Summary of Compliance Practices
To maintain compliance with the Apache 2.0 license while respecting third-party intellectual property boundaries, developers and users must adhere to the following workflow:
* **Engine Code:** Freely modifiable, forkable, and redistributable under `LICENCE` terms.
* **Corpus Data:** Treated as modular training sets. Users can extend local corpora (`README.md:13-15` [README.md]()) but must ensure that raw binary fragments extracted from proprietary firmware remain out of public distribution channels.

Sources: `LICENCE:1-202` [LICENCE](), `README.md:1-125` [README.md]()

---

# Page: Glossary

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