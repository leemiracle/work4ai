<!-- source: DeepWiki mcp.deepwiki.com · repo extremecoders-re/bnpy · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin.json](plugin.json)

</details>



`bnpy` is a Binary Ninja architecture plugin designed to disassemble raw Python 2.7 bytecode (`README.md:1-3`). Because Binary Ninja typically targets compiled native binaries (such as ELF or PE executables), `bnpy` bridges the gap by registering a custom architecture (`plugin.json:2-4`) that interprets Python stack-machine opcodes. This allows reverse engineers to inspect Python applications using Binary Ninja's graph and linear views (`README.md:77-83`).

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["Python27Bytecode"] --> B["BinaryNinjaPlugin"]
    B --> C["GraphAndLinearViews"]
    end

    subgraph "Code Entity Space"
    D["plugin.json"] --> E["architecture"]
    F["README.md"] --> G["marshal.load"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
    C -.-> G
```
*Figure 1: High-level mapping between natural language architecture concepts and repository code entities.*

Sources: `README.md:1-86`, `plugin.json:1-19`

---

## 1.1. Installation and Plugin Manifest

The plugin configuration is defined in `plugin.json`, which specifies the plugin's metadata, architecture type, and compatibility requirements (`plugin.json:1-19`). Installation involves cloning the repository directly into the Binary Ninja plugins directory (`README.md:5-11`). 

For full details on manifest properties (such as `api: python2` and `minimumBinaryNinjaVersion`) and directory setup, see [Installation and Plugin Manifest](#1.1).

Sources: `README.md:5-11`, `plugin.json:1-19`

---

## 1.2. Usage Workflow: Extracting Bytecode from .pyc

Compiled Python files (`.pyc`) contain a header (magic number and timestamp) followed by a marshaled code object (`README.md:15-28`). To analyze bytecode in Binary Ninja, analysts must use Python's `marshal` module to extract the `co_code` attribute and write it to a raw binary file (`README.md:15-32`). For nested code objects contained within `co_consts`, a recursive traversal script is required (`README.md:36-62`).

```mermaid
graph TD
    subgraph "Natural Language Space"
    H["CompiledPycFile"] --> I["MarshalExtraction"]
    I --> J["NestedCodeObjects"]
    J --> K["BinaryNinjaAnalysis"]
    end

    subgraph "Code Entity Space"
    L["example.pyc"] --> M["marshal.load"]
    M --> N["co_code"]
    N --> O["types.CodeType"]
    end

    H -.-> L
    I -.-> M
    I -.-> N
    J -.-> O
```
*Figure 2: Extraction workflow bridging pyc processing concepts to internal Python types.*

For step-by-step code snippets, script implementations for recursive extraction, and architecture selection instructions (`P`), see [Usage Workflow: Extracting Bytecode from .pyc](#1.2).

Sources: `README.md:13-62`

---

