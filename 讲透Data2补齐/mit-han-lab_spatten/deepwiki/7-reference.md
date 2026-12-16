<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/spatten · page 7 Reference · fetched 2026-11-22 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This section provides reference materials, external resources, and supplementary information for the SpAtten project. For detailed license terms and citation formats, see [License and Citation](#7.1). For definitions of technical terms and acronyms used throughout the codebase, see [Glossary](#7.2).

## Purpose and Scope

This page serves as a centralized reference hub containing:
- Links to academic publications and presentations
- External resource locations (paper, slides, video content)
- Project attribution and license overview
- Quick-reference tables for accessing SpAtten materials

For build system configuration details, see [Build System](#6.1). For software API documentation, see [API Reference](#3.3).

## Resource Overview

SpAtten is documented across multiple media types, each serving different purposes in understanding the system. The following diagram illustrates how these resources relate to different aspects of the project:

```mermaid
graph TB
    subgraph "Academic Resources"
        PAPER["Paper (arXiv:2012.09852)"]
        CITATION["BibTeX Citation"]
    end
    
    subgraph "Visual Materials"
        SLIDES["Presentation Slides"]
        VIDEO["Video Presentation"]
        WEBSITE["Project Website<br/>hanlab.mit.edu/projects/spatten"]
    end
    
    subgraph "Code Resources"
        REPO["GitHub Repository<br/>mit-han-lab/spatten"]
        README["README.md"]
        LICENSE["LICENSE<br/>MIT License"]
    end
    
    subgraph "Documentation"
        WIKI["Project Wiki"]
        INSTALL["Installation Guide"]
        HWDOCS["Hardware Documentation"]
    end
    
    PAPER --> CITATION
    PAPER --> SLIDES
    PAPER --> VIDEO
    PAPER --> WEBSITE
    
    REPO --> README
    REPO --> LICENSE
    REPO --> WIKI
    
    README --> INSTALL
    README --> HWDOCS
    
    SLIDES --> VIDEO
    WEBSITE --> PAPER
    
    style PAPER fill:#f9f9f9
    style REPO fill:#f9f9f9
    style WIKI fill:#f9f9f9
```

**Sources**: [README.md:5](), [LICENSE:1-22]()

## External Resources Table

The following table provides direct access to SpAtten's published materials and presentations:

| Resource Type | Description | Location |
|---------------|-------------|----------|
| **Paper** | HPCA 2021 publication: "SpAtten: Efficient Sparse Attention Architecture with Cascade Token and Head Pruning" | [arXiv:2012.09852](https://arxiv.org/abs/2012.09852) |
| **Slides** | Conference presentation slides (PDF) | [Dropbox Link](https://www.dropbox.com/s/z189gu92h7uy7yt/SpAtten-for-long-video-no-animation.pdf?dl=0) |
| **Video** | Video presentation and demo | [YouTube](https://www.youtube.com/watch?v=Cln8hFxM9Do) |
| **Website** | Official project website | [hanlab.mit.edu/projects/spatten](https://hanlab.mit.edu/projects/spatten) |
| **Source Code** | GitHub repository | [github.com/mit-han-lab/spatten](https://github.com/mit-han-lab/spatten) |

**Sources**: [README.md:5]()

## Recognition and Awards

SpAtten has received recognition from academic and industry communities:

| Recognition | Organization | Details |
|-------------|--------------|---------|
| **1st Place Award** | DAC University Demo 2023 | SpAtten and SpAtten-Chip |
| **MIT Homepage Spotlight** | MIT Institute | Featured on [MIT Spotlight](http://mit.edu/spotlight/streamlining-sentence-analysis) |
| **MIT News Coverage** | MIT News | Article: "Language Learning Efficiency" (Feb 2021) |

**Sources**: [README.md:14-16]()

## Project Attribution Flow

The following diagram shows the relationship between the academic publication, the software implementation, and the hardware design:

```mermaid
graph LR
    subgraph "Research Publication"
        HPCA["HPCA 2021 Paper<br/>Wang, Zhang, Han"]
        CONCEPTS["Core Concepts:<br/>- Token Pruning<br/>- Head Pruning<br/>- Progressive Quantization"]
    end
    
    subgraph "Software Implementation"
        SPATTEN_LLM["spatten_llm Package<br/>setup.py"]
        RUN_LLAMA["run_spatten_llama.py"]
        ENABLE_FN["enable_spatten_llm()"]
    end
    
    subgraph "Hardware Implementation"
        RTL["RTL Design<br/>SpinalHDL/Scala"]
        CONTROLLER["SpAttenController.scala"]
        TOPK_HW["TopK.scala"]
        MATFETCH["MatrixFetcher.scala"]
    end
    
    subgraph "Simulation"
        RUN_HW["run_spatten_hardware.py"]
        TESTHARNESS["TestSpAtten.scala"]
        VERILATOR["Verilator Simulation"]
    end
    
    HPCA --> CONCEPTS
    CONCEPTS --> SPATTEN_LLM
    CONCEPTS --> RTL
    
    SPATTEN_LLM --> RUN_LLAMA
    RUN_LLAMA --> ENABLE_FN
    
    RTL --> CONTROLLER
    CONTROLLER --> TOPK_HW
    CONTROLLER --> MATFETCH
    
    RTL --> RUN_HW
    RUN_HW --> TESTHARNESS
    TESTHARNESS --> VERILATOR
    
    style HPCA fill:#f9f9f9
    style SPATTEN_LLM fill:#f9f9f9
    style RTL fill:#f9f9f9
```

**Sources**: [README.md:118-123](), [setup.py:1-6](), [run_spatten_llama.py:1-96]()

## Citation Format

When citing SpAtten in academic work, use the following BibTeX entry:

```bibtex
@article{wang2021spatten,
    title={SpAtten: Efficient Sparse Attention Architecture with Cascade Token and Head Pruning},
    author={Wang, Hanrui and Zhang, Zhekai and Han, Song},
    journal={HPCA},
    year={2021}
}
```

For complete citation guidelines and license terms, see [License and Citation](#7.1).

**Sources**: [README.md:117-123]()

## Code Organization Reference

The following table maps high-level system concepts to their primary implementation locations:

| System Component | Implementation Location | Language | Key Files |
|------------------|------------------------|----------|-----------|
| **Software Pruning** | `spatten_llm/` | Python | `spatten_llm/spatten_llama.py` |
| **LLM Integration** | Root directory | Python | `run_spatten_llama.py` |
| **Hardware Controller** | `spatten_hardware/hardware/src/main/scala/spatten/` | Scala | `SpAttenController.scala` |
| **TopK Engine** | `spatten_hardware/hardware/src/main/scala/spatten/` | Scala | `TopK.scala`, `QuickSelect.scala` |
| **Matrix Operations** | `spatten_hardware/hardware/src/main/scala/spatten/` | Scala | `MatrixFetcher.scala`, `DotProduct.scala`, `MultiplyValue.scala` |
| **Buffer Management** | `spatten_hardware/hardware/src/main/scala/spatten/` | Scala | `Buffer.scala`, `BufferManager.scala` |
| **Quantization** | `spatten_hardware/hardware/src/main/scala/spatten/` | Scala | `RequantDecision.scala` |
| **Simulation Harness** | `spatten_hardware/hardware/src/test/scala/` | Scala | `TestSpAtten.scala` |
| **Simulation Driver** | Root directory | Python | `run_spatten_hardware.py` |
| **DRAM Simulator** | `spatten_hardware/hardware/third_party/ramulator2/` | C++ | Ramulator2 library |
| **DPI Bridge** | `spatten_hardware/hardware/dpi/` | SystemVerilog/C++ | `DRAMSimDPIDriver.sv` |

**Sources**: [README.md:96-101](), directory structure analysis

## License Overview

SpAtten is released under the **MIT License** (Copyright 2023 MIT HAN Lab). This is a permissive open-source license that allows:
- Commercial use
- Modification
- Distribution
- Private use

Subject to conditions of attribution and including the license notice in distributions. For the complete license text and legal terms, see [License and Citation](#7.1).

**Sources**: [LICENSE:1-22]()

## Terminology Quick Reference

The following table provides quick access to frequently referenced terms in the codebase:

| Term | Category | Full Expansion | See Also |
|------|----------|----------------|----------|
| **KV** | Algorithm | Key-Value (cache/pairs) | [Glossary](#7.2) |
| **BMR** | Hardware | Broadcast-Multiply-Reduce | [Glossary](#7.2) |
| **TopK** | Algorithm/Hardware | Top-K selection | [Glossary](#7.2) |
| **MSB/LSB** | Quantization | Most/Least Significant Bit | [Glossary](#7.2) |
| **DPI** | Simulation | Direct Programming Interface | [Glossary](#7.2) |
| **AXI4** | Hardware | ARM AMBA AXI4 bus protocol | [Glossary](#7.2) |
| **HBM** | Memory | High Bandwidth Memory | [Glossary](#7.2) |
| **RTL** | Hardware | Register Transfer Level | [Glossary](#7.2) |

For complete definitions and detailed explanations of all terms, see [Glossary](#7.2).

**Sources**: Terminology extracted from [README.md:1-135]()

## Additional Documentation

For information beyond reference materials:

- **Installation instructions**: See [Getting Started](#2)
- **Software API documentation**: See [API Reference](#3.3)
- **Hardware architecture details**: See [Hardware Architecture](#4)
- **Simulation guides**: See [Simulation and Testing](#5)
- **Development resources**: See [Development Guide](#6)

**Sources**: Documentation structure

---

