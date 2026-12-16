<!-- source: DeepWiki mcp.deepwiki.com · repo blackberry/pe_tree · page 2 Core PE Analysis Engine · fetched 2026-11-16 -->

# Core PE Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [pe_tree/dump_pe.py](pe_tree/dump_pe.py)
- [pe_tree/hash_pe.py](pe_tree/hash_pe.py)
- [pe_tree/tree.py](pe_tree/tree.py)

</details>



## Purpose and Scope

The Core PE Analysis Engine provides the fundamental PE file processing, parsing, and analysis capabilities that form the heart of PE Tree. This engine handles the low-level operations of reading PE files from various sources, parsing their structures, calculating cryptographic hashes, and reconstructing PE files from memory with Import Address Table (IAT) rebuilding.

For GUI components and user interaction features, see [User Interface Framework](#3). For runtime abstraction and platform-specific integrations, see [Runtime System](#4).

## Architecture Overview

The Core PE Analysis Engine consists of three main components that work together to provide comprehensive PE file analysis:

```mermaid
graph TB
    subgraph "Core PE Analysis Engine"
        PETree["PETree Class<br/>(pe_tree/tree.py)"]
        HashPE["PE Hashing Functions<br/>(pe_tree/hash_pe.py)"]
        DumpPE["DumpPEFile Class<br/>(pe_tree/dump_pe.py)"]
    end
    
    subgraph "External Dependencies"
        PEFile["pefile Library"]
        Runtime["Runtime System"]
        QtCore["PyQt5.QtCore"]
    end
    
    subgraph "Data Sources"
        DiskFiles["Disk Files"]
        MemoryImages["Memory Images"]
        DirectData["Direct Data"]
    end
    
    subgraph "Output Products"
        TreeModel["Hierarchical Tree Model"]
        HashResults["Hash Results"]
        ReconstructedPE["Reconstructed PE Files"]
        MapRegions["Memory Map Regions"]
    end
    
    DiskFiles --> PETree
    MemoryImages --> PETree
    DirectData --> PETree
    
    PETree --> HashPE
    PETree --> DumpPE
    
    PEFile --> PETree
    PEFile --> HashPE
    PEFile --> DumpPE
    
    Runtime --> PETree
    Runtime --> DumpPE
    
    QtCore --> PETree
    
    PETree --> TreeModel
    PETree --> MapRegions
    HashPE --> HashResults
    DumpPE --> ReconstructedPE
```

**PE File Processing Data Flow**

The engine processes PE files through a multi-stage pipeline where each component has specific responsibilities:

```mermaid
sequenceDiagram
    participant Input as "PE Input Source"
    participant PETree as "PETree.run()"
    participant HashPE as "hash_pe_file()"
    participant PEFile as "pefile.PE"
    participant DumpPE as "DumpPEFile.dump()"
    participant Output as "Analysis Results"
    
    Input->>PETree: "PE data/filename/image_base"
    PETree->>HashPE: "Calculate hashes"
    HashPE-->>PETree: "Hash results dict"
    PETree->>PEFile: "Parse PE structure"
    PEFile-->>PETree: "Parsed PE object"
    PETree->>PETree: "Build tree hierarchy"
    PETree->>PETree: "Create map regions"
    alt "Memory PE with IAT reconstruction"
        PETree->>DumpPE: "Reconstruct PE"
        DumpPE-->>PETree: "Reconstructed PE data"
    end
    PETree->>Output: "Tree model + regions"
```

Sources: [pe_tree/tree.py:70-124](), [pe_tree/hash_pe.py:46-64](), [pe_tree/dump_pe.py:29-57]()

## PE File Parsing and Tree Construction

The `PETree` class serves as the primary engine for parsing PE files and constructing hierarchical tree representations. It operates as a Qt `QRunnable` to enable background processing without blocking the user interface.

### Core Processing Logic

The `PETree.run()` method implements the main processing pipeline:

| Processing Stage | Function | Purpose |
|-----------------|----------|---------|
| Input Validation | [pe_tree/tree.py:136-138]() | Validates input sources (file, memory, direct data) |
| Data Acquisition | [pe_tree/tree.py:140-172]() | Reads PE data from disk or memory via runtime |
| PE Parsing | [pe_tree/tree.py:158-181]() | Creates `pefile.PE` object from data |
| Hash Calculation | [pe_tree/tree.py:169-194]() | Calculates comprehensive hash sets |
| Tree Construction | [pe_tree/tree.py:214-1148]() | Builds hierarchical tree structure |
| Region Mapping | [pe_tree/tree.py:296-769]() | Creates memory map regions |

### Tree Structure Generation

The engine creates a hierarchical representation of PE structures using specialized `QStandardItem` subclasses:

```mermaid
graph TD
    RootItem["HeaderItem<br/>(filename)"]
    
    subgraph "PE Structure Tree"
        DOSHeader["IMAGE_DOS_HEADER"]
        DOSStub["DOS_STUB"]
        NTHeaders["IMAGE_NT_HEADERS"]
        FileHeader["FILE_HEADER"]
        OptionalHeader["OPTIONAL_HEADER"]
        DataDirectory["DATA_DIRECTORY"]
        Sections["IMAGE_SECTION_HEADER"]
        Imports["IMAGE_IMPORT_DESCRIPTOR"]
        Exports["IMAGE_EXPORT_DESCRIPTOR"]
        Resources["IMAGE_RESOURCE_DIRECTORY"]
        Security["Security Directory"]
        Overlay["Overlay Data"]
    end
    
    RootItem --> DOSHeader
    RootItem --> DOSStub
    RootItem --> NTHeaders
    NTHeaders --> FileHeader
    NTHeaders --> OptionalHeader
    OptionalHeader --> DataDirectory
    RootItem --> Sections
    RootItem --> Imports
    RootItem --> Exports
    RootItem --> Resources
    RootItem --> Security
    RootItem --> Overlay
```

### Key Methods and Data Structures

The `PETree` class provides several critical methods:

- `dump()` method [pe_tree/tree.py:1206-1235](): Converts pefile structures to displayable dictionary format
- `comment_item()` method [pe_tree/tree.py:1236-1251](): Adds structural comments to disassemblers
- `get_offset_from_rva()` method [pe_tree/tree.py:1260-1267](): Converts RVAs to file offsets
- `va_to_rva()` method [pe_tree/tree.py:1252-1259](): Converts virtual addresses to RVAs

Sources: [pe_tree/tree.py:70-124](), [pe_tree/tree.py:125-1235](), [pe_tree/qstandarditems.py]()

## PE File Hashing System

The hashing system provides comprehensive cryptographic analysis of PE file components through the `hash_pe_file()` function and supporting utilities.

### Hash Coverage Matrix

The system calculates hashes for multiple PE components to enable detailed analysis:

| Component | Hash Types | Entropy | Purpose |
|-----------|------------|---------|---------|
| Complete File | MD5, SHA1, SHA256 | ✓ | Overall file identification |
| File (no overlay) | MD5, SHA1, SHA256 | ✓ | Core PE without overlays |
| DOS Stub | MD5, SHA1, SHA256 | ✓ | Stub program analysis |
| Individual Sections | MD5, SHA256 | ✓ | Section-level comparison |
| Resources | MD5, SHA1, SHA256 | ✓ | Resource extraction/analysis |
| Security Directory | MD5, SHA1, SHA256 | ✓ | Certificate analysis |
| Overlay Data | MD5, SHA1, SHA256 | ✓ | Appended data analysis |

### Hash Calculation Architecture

```mermaid
graph LR
    Input["PE File Data"]
    
    subgraph "hash_pe_file() Function"
        Parser["pefile.PE Parser"]
        Hasher["hash_data() Function"]
        EntropyCalc["entropy_H Calculator"]
    end
    
    subgraph "Hash Results"
        FileHashes["File-level Hashes"]
        SectionHashes["Section Hashes"]
        ResourceHashes["Resource Hashes"]
        OverlayHashes["Overlay Hashes"]
    end
    
    Input --> Parser
    Parser --> Hasher
    Hasher --> EntropyCalc
    
    Hasher --> FileHashes
    Hasher --> SectionHashes
    Hasher --> ResourceHashes
    Hasher --> OverlayHashes
```

The `hash_data()` function [pe_tree/hash_pe.py:25-44]() serves as the core hashing primitive, calculating MD5, SHA1, SHA256, and entropy for any data block using consistent algorithms.

### Process Pool Integration

The hashing system supports multiprocess execution for performance:

```python
# Process pool usage pattern from tree.py
if self.form.processpool:
    pe_hashes = json.loads(self.form.processpool.apply_async(
        pe_tree.hash_pe.hash_pe_file, (filename,)
    ).get())
```

Sources: [pe_tree/hash_pe.py:25-145](), [pe_tree/tree.py:189-194]()

## PE File Reconstruction and Dumping

The `DumpPEFile` class handles PE file reconstruction from memory with sophisticated Import Address Table (IAT) rebuilding capabilities.

### IAT Reconstruction Strategies

The dumping system supports multiple IAT reconstruction approaches:

| Strategy | Trigger Condition | Method | Use Case |
|----------|-------------------|--------|----------|
| Existing IAT | `keep_iat_ptrs=True` | Preserve original IAT | Minimal modification needed |
| Directory-based | Default behavior | Use `IMAGE_DIRECTORY_ENTRY_IAT` | Standard PE files |
| Discovery-based | `find_iat_ptrs=True` | Scan for IAT references | Packed/modified PEs |
| Manual Override | `iat_ptrs` provided | Use supplied IAT list | Custom reconstruction |
| RVA Override | `iat_rva`/`iat_size` set | Use specified location | Malware analysis |

### Reconstruction Process Flow

```mermaid
flowchart TD
    StartDump["DumpPEFile.dump()"]
    
    FixSections["Fix Section Pointers<br/>[dump_pe.py:100-114]"]
    
    DecideIAT{"IAT Strategy?"}
    
    FindIAT["Find IAT Pointers<br/>[dump_pe.py:116-118]"]
    UseExisting["Use Existing IAT<br/>[dump_pe.py:120-181]"]
    KeepOriginal["Keep Original IAT"]
    
    BuildModules["Build Module List<br/>[dump_pe.py:186-214]"]
    
    ConstructTables["Construct HNT/IDT<br/>[dump_pe.py:216-272]"]
    
    PatchAddresses["Patch IAT References<br/>[dump_pe.py:276-282]"]
    
    UpdateDirectories["Update Data Directories<br/>[dump_pe.py:284-296]"]
    
    CreateSection["Create .pe_tree Section<br/>[dump_pe.py:324-352]"]
    
    FinalizeHeaders["Update Headers<br/>[dump_pe.py:298-318]"]
    
    OutputPE["Return PE Data"]
    
    StartDump --> FixSections
    FixSections --> DecideIAT
    
    DecideIAT -->|"find_iat_ptrs"| FindIAT
    DecideIAT -->|"keep_iat_ptrs"| KeepOriginal
    DecideIAT -->|"default"| UseExisting
    
    FindIAT --> BuildModules
    UseExisting --> BuildModules
    KeepOriginal --> UpdateDirectories
    
    BuildModules --> ConstructTables
    ConstructTables --> PatchAddresses
    PatchAddresses --> UpdateDirectories
    UpdateDirectories --> CreateSection
    CreateSection --> FinalizeHeaders
    FinalizeHeaders --> OutputPE
```

### Architecture Support

The dumping system handles both 32-bit and 64-bit PE files through architecture-specific configurations:

```python
# Architecture detection and configuration
if pe.FILE_HEADER.Machine == pefile.MACHINE_TYPE["IMAGE_FILE_MACHINE_AMD64"]:
    self.ptr_size = 8
    self.ptr_format = "<Q"
    self.set_word = pe.set_qword_at_rva
    self.get_word = self.runtime.get_qword
else:
    self.ptr_size = 4
    self.ptr_format = "<I"
    self.set_word = pe.set_dword_at_rva
    self.get_word = self.runtime.get_dword
```

The system creates a new `.pe_tree` section to store reconstructed import data, ensuring the dumped PE file maintains proper structure while clearly marking it as reconstructed.

Sources: [pe_tree/dump_pe.py:29-378](), [pe_tree/dump_pe.py:88-365]()

## Integration Architecture

The Core PE Analysis Engine integrates with other PE Tree components through well-defined interfaces:

```mermaid
graph TB
    subgraph "Core Engine Components"
        PETreeClass["PETree Class"]
        HashFunctions["Hash Functions"]
        DumpClass["DumpPEFile Class"]
    end
    
    subgraph "External Interfaces"
        RuntimeSignals["RuntimeSignals"]
        PETreeForm["PETreeForm"]
        QStandardItems["QStandardItem Classes"]
        MapRegions["Map Region Classes"]
    end
    
    subgraph "Signal Flow"
        ProcessFile["process_file Signal"]
        UpdateUI["update_ui Signal"]
        ThreadStop["stop_event"]
    end
    
    PETreeClass -->|"runtime callbacks"| RuntimeSignals
    PETreeClass -->|"tree construction"| QStandardItems
    PETreeClass -->|"region creation"| MapRegions
    PETreeClass -->|"hash calculation"| HashFunctions
    PETreeClass -->|"PE reconstruction"| DumpClass
    
    PETreeForm -->|"configuration"| PETreeClass
    PETreeForm -->|"thread control"| ThreadStop
    
    PETreeClass -->|"progress updates"| ProcessFile
    PETreeClass -->|"completion signal"| UpdateUI
    
    RuntimeSignals -->|"memory access"| DumpClass
```

The engine operates as a background thread through Qt's threading system, communicating with the GUI through signals and providing results through structured tree models and memory map regions.

Sources: [pe_tree/tree.py:65-124](), [pe_tree/form.py](), [pe_tree/runtime.py]()

---

