<!-- source: DeepWiki mcp.deepwiki.com · repo ptresearch/unME11 · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [unME11.py](unME11.py)

</details>



The `unME11` repository is a specialized toolkit implemented in Python 2.7 designed for parsing, unpacking, and analyzing Intel Management Engine (ME) 11.x firmware images [`README.md:1-3`]. Intel ME firmware binaries contain complex nested structures including Flash Partition Tables (FPT), Code Partition Directories (CPD), cryptographic manifests, metadata extensions, and compressed executable modules. `unME11` automates the extraction and structural dissection of these components, enabling static security analysis and reverse engineering.

```mermaid
graph TD
    FirmwareImage["ME_Image_File_Name.bin"] -->|Parsed by| MainScript["unME11.py"]
    MainScript -->|Invokes external binary| LzmaTool["LZMA_decompress"]
    MainScript -->|Decodes huffman streams| HuffModule["HuffDecoder11"]
    MainScript -->|Generates text report| TextReport["ME_Image_File_Name.txt"]
    MainScript -->|Extracts components| OutputDir["ME_Image_File_Name/"]

    subgraph Codebase Entities
        MainScript
        LzmaTool
        HuffModule
    end
```
Sources: [`README.md:1-14`](), [`unME11.py:1-24`]()

---

## 1.1. Getting Started and Usage

`unME11` requires an execution environment with Python 2.7 and expects an external `lzma` command-line utility available on the system `PATH` to handle LZMA-compressed firmware modules [`README.md:3-13`]. The command-line interface processes a target firmware binary, generating a comprehensive text report alongside a dedicated directory containing all extracted partitions, metadata blocks, and raw or decompressed modules [`README.md:5-12`].

For a detailed breakdown of environment prerequisites, CLI invocation options, processing workflows, and the resulting directory tree structure, see [Getting Started and Usage](#1.1).

Sources: [`README.md:1-18`](), [`unME11.py:89-116`]()

---

## 1.2. License and Provenance

The software is provided under a custom permission terms block matching the MIT License format, featuring dual English and Russian text blocks [LICENSE:1-15]. Copyright belongs to Positive Technologies [LICENSE:1,8]. The codebase was authored by Dmitry Sklyarov with contributions from the broader research team including Mark Ermolov and Maxim Goryachy, and is closely associated with advanced public research regarding Intel ME internals and static analysis methodologies [`README.md:25-36`].

For the complete licensing text and related research references, see [License and Provenance](#1.2).

Sources: [`README.md:25-46`](), [`LICENSE:1-15`]()

---

