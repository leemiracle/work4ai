<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-seclab/cpu_rec · page 3 Corpus (cpu_rec_corpus/) · fetched 2026-11-16 -->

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

