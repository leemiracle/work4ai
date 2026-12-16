<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-seclab/cpu_rec · page 5 Documentation and Licensing · fetched 2026-11-16 -->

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

