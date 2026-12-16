<!-- source: DeepWiki mcp.deepwiki.com · repo MG1937/ASC · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/asc_client/apk_handler.py](src/asc_client/apk_handler.py)
- [src/asc_client/gui/runtime.py](src/asc_client/gui/runtime.py)
- [src/asc_core/core/dex/dex_builder.py](src/asc_core/core/dex/dex_builder.py)
- [src/asc_core/findrefs/locator/insn_locator.py](src/asc_core/findrefs/locator/insn_locator.py)

</details>



## Purpose and Scope
This section provides definitions for fundamental mobile engineering and compilation concepts (such as DEX, Dalvik, ZIP, and R8) alongside project-specific architecture terms used throughout the Droid ASC codebase. Each entry maps high-level concepts directly to their implementing classes, modules, and functions within `src/asc_client` and `src/asc_core`.

---

## 1. Fundamental Formats and Compilation Standards

### DEX (Dalvik Executable)
The compiled bytecode format executed by the Android Runtime (ART) and Dalvik. In Droid ASC, DEX files are extracted from ZIP/APK containers via memory-mapped input/output and parsed into minimal in-memory structures using `DEX.parse` [src/asc_client/gui/runtime.py:157]() before being rebuilt dynamically by `DexBuilder` [src/asc_core/core/dex/dex_builder.py:11]().

Sources: [src/asc_client/gui/runtime.py:157-161](), [src/asc_core/core/dex/dex_builder.py:11-17]()

### Dalvik Bytecode & DVM
The register-based instruction set executed by Android virtual machines. Droid ASC models Dalvik opcodes, operand lengths, and formatting tables via `models.dvm_opcode` [src/asc_core/findrefs/locator/insn_locator.py:49]() to facilitate regex-based bytecode scanning and disassembly interpretation.

Sources: [src/asc_core/findrefs/locator/insn_locator.py:46-58]()

### ZIP & APK Archive Structure
The container format for Android applications. Droid ASC avoids full inflation by scanning the Central Directory (`_parse_cd_dex_entries`) and End of Central Directory (`_find_eocd`) directly within a memory-mapped file view (`mmap.mmap`), extracting only relevant Deflate-compressed streams on demand [src/asc_client/apk_handler.py:108-182]().

Sources: [src/asc_client/apk_handler.py:108-182]()

### R8 Optimizer
Google's shrinking, obfuscation, and desugaring compiler. Droid ASC weaponizes R8 layout determinism—specifically constant relocation and instruction deduplication—to map raw bytecode offsets back to methods in $O(1)$ time using dense bucketing [README.md:6](), [src/asc_core/findrefs/locator/insn_locator.py:29-41]().

Sources: [README.md:1-8](), [src/asc_core/findrefs/locator/insn_locator.py:29-41]()

---

## 2. Project-Specific Architecture Terms

### GuiDexStore
The core GUI state manager defined in `src/asc_client/gui/runtime.py` [src/asc_client/gui/runtime.py:117](). It coordinates APK loading via `mmap`, parallel task execution (`ThreadPoolExecutor`), package index construction, source caching, and search pipelines [src/asc_client/gui/runtime.py:117-197]().

Sources: [src/asc_client/gui/runtime.py:117-197]()

### FindRefManager
The orchestrator for reference queries across DEX files. It coordinates specialized locators (`InsnLocator`, string/type/method/field locators) and opcode regex scanners to resolve target references without heavyweight global database indexing [src/asc_client/gui/runtime.py:172]().

Sources: [src/asc_client/gui/runtime.py:170-175]()

### InsnLocator
An $O(1)$ instruction-to-method resolution primitive (`InsnLocator`) that utilizes a 16-byte dense bucket table to map bytecode offsets to method indices, handling R8 instruction deduplication where multiple methods share identical instruction bodies [src/asc_core/findrefs/locator/insn_locator.py:29-86]().

Sources: [src/asc_core/findrefs/locator/insn_locator.py:29-86]()

### Minimal DEX Reconstruction Pipeline
A three-stage modular pipeline consisting of `DexHollower` (class/code item extraction) [src/asc_core/core/dex/dex_builder.py:7](), `DexIndexMapper` (string/type/proto/field/method index restructuring) [src/asc_core/core/dex/dex_builder.py:6](), and `DexBuilder` (binary serialization and checksum patching) [src/asc_core/core/dex/dex_builder.py:11]() that builds self-consistent in-memory DEX files on demand.

Sources: [src/asc_core/core/dex/dex_builder.py:1-17]()

---

## 3. Natural Language to Code Entity Space Mappings

The following diagrams bridge high-level conceptual terms to their concrete implementations within the codebase.

Diagram: "Concept-to-Code Entity Mapping: Core Analysis Engine"
```mermaid
graph TD
    A["R8 Layout Determinism"] -->|Informs| B["InsnLocator"]
    B -->|DefinedIn| C["src/asc_core/findrefs/locator/insn_locator.py"]
    
    D["Minimal DEX Reconstruction"] -->|CoordinatedBy| E["DexBuilder"]
    E -->|DefinedIn| F["src/asc_core/core/dex/dex_builder.py"]
    
    G["Zero-Index Stateless Querying"] -->|ManagedBy| H["FindRefManager"]
    H -->|InitializedIn| I["src/asc_client/gui/runtime.py"]
```
Sources: [src/asc_core/findrefs/locator/insn_locator.py:29-41](), [src/asc_core/core/dex/dex_builder.py:11-17](), [src/asc_client/gui/runtime.py:117-175]()

Diagram: "Concept-to-Code Entity Mapping: Client & Archive Handling"
```mermaid
graph TD
    J["APK / ZIP Memory Mapping"] -->|ParsedBy| K["_parse_cd_dex_entries"]
    K -->|DefinedIn| L["src/asc_client/apk_handler.py"]
    
    M["Runtime GUI Store"] -->|MaintainedBy| N["GuiDexStore"]
    N -->|DefinedIn| O["src/asc_client/gui/runtime.py"]
    
    P["Deflate Bitstream Probing"] -->|ImplementedBy| Q["_inflate_deflate_chunks"]
    Q -->|DefinedIn| R["src/asc_client/apk_handler.py"]
```
Sources: [src/asc_client/apk_handler.py:108-182](), [src/asc_client/gui/runtime.py:117-197](), [src/asc_client/apk_handler.py:219-230]()