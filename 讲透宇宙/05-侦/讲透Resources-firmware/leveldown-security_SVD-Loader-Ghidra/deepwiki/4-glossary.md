<!-- source: DeepWiki mcp.deepwiki.com · repo leveldown-security/SVD-Loader-Ghidra · page 4 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SVD-Loader.py](SVD-Loader.py)
- [cmsis_svd/model.py](cmsis_svd/model.py)
- [cmsis_svd/parser.py](cmsis_svd/parser.py)

</details>



This page provides formal technical definitions for core industry standards, reverse engineering frameworks, and internal codebase entities utilized throughout the SVD-Loader-Ghidra project. Each entry details its conceptual role and maps the term to its concrete implementation and code pointers.

---

## 1. External Standards and Frameworks

### CMSIS-SVD (Cortex Microcontroller Software Interface Standard - System View Description)
An XML-based standard defined by ARM that describes the memory layout, peripheral registers, fields, and interrupts of ARM Cortex-M microcontrollers. 
- **Code Reference**: Parsed via `SVDParser` in `[cmsis_svd/parser.py:67-73]()` and instantiated into Python object models in `[cmsis_svd/model.py:1-188]()`.

### Ghidra
An open-source software reverse engineering (SRE) suite developed by the National Security Agency (NSA). Ghidra provides program analysis, disassembly, and decompiler engines, exposed to extension scripts via a Java/Jython API.
- **Code Reference**: Interacted with via Ghidra API imports in `[SVD-Loader.py:14-19]()` using runtime environment handles like `currentProgram`.

Sources: `[SVD-Loader.py:14-19](), [cmsis_svd/parser.py:67-73](), [cmsis_svd/model.py:1-188]()`

---

## 2. Codebase Entities and Data Structures

### MemoryRegion
A helper class defined to represent a continuous block of memory assigned to one or more peripherals. Because certain SVD specifications contain overlapping peripheral address definitions, `MemoryRegion` tracks start and end offsets and provides routines for combining overlapping regions (`combine_with`, `combine_from`, `overlaps`) prior to Ghidra block creation.
- **Code Reference**: Defined at `[SVD-Loader.py:21-61]()`, with reduction logic implemented in `[SVD-Loader.py:63-74]()`.

### SVDParser
The primary entrypoint class for reading and mapping SVD XML files into hierarchical Python object trees. It implements class methods such as `for_xml_file` to initialize `ElementTree` parses and delegates child node extraction (e.g., registers, fields, enumerations) to internal parser methods.
- **Code Reference**: Defined at `[cmsis_svd/parser.py:67-110]()` and parsing methods through `[cmsis_svd/parser.py:111-166]()`.

### SVDElement and Derived Models
The base class for all parsed SVD elements (`SVDDevice`, `SVDPeripheral`, `SVDRegister`, `SVDField`, etc.). It implements attribute lookup inheritance (`_lookup_possibly_derived_attribute`) to handle the SVD `derivedFrom` property, allowing child elements to inherit properties from parent or prototype definitions.
- **Code Reference**: `SVDElement` is defined at `[cmsis_svd/model.py:67-125]()`, with specialized subclasses like `SVDField` at `[cmsis_svd/model.py:136-172]()`.

### Peripherals Namespace
A dedicated symbol namespace created inside the Ghidra program's symbol table to scope all generated peripheral labels, preventing collisions with global program symbols.
- **Code Reference**: Initialized in `[SVD-Loader.py:113-116]()` and applied to peripheral symbol creation at `[SVD-Loader.py:195-198]()`.

### StructureDataType
A Ghidra data type model used to dynamically construct complex C-like structures representing the memory map of peripheral registers. Peripheral sizes are computed via `calculate_peripheral_size`, and individual registers are injected using `replaceAtOffset`.
- **Code Reference**: Structure creation and population logic resides in `[SVD-Loader.py:76-81]()` and `[SVD-Loader.py:168-189]()`.

Sources: `[SVD-Loader.py:21-81](), [SVD-Loader.py:113-116](), [SVD-Loader.py:168-198](), [cmsis_svd/parser.py:67-166](), [cmsis_svd/model.py:67-172]()`

---

## 3. Architecture Mapping Diagrams

The following diagrams bridge natural language domain concepts to their exact code symbols, classes, and file locations within the codebase.

### Diagram 1: Parsing and Object Model Mapping
```mermaid
graph TD
    A["CMSIS-SVD XML File"] -->| "Parsed by" | B["SVDParser (cmsis_svd/parser.py:67)" ]
    B -->| "Instantiates" | C["SVDDevice (cmsis_svd/model.py)" ]
    C -->| "Contains" | D["SVDPeripheral (cmsis_svd/model.py)" ]
    D -->| "Contains" | E["SVDRegister (cmsis_svd/model.py)" ]
    E -->| "Contains" | F["SVDField (cmsis_svd/model.py:136)" ]
    C -.->| "Inheritance resolution" | G["SVDElement._lookup_possibly_derived_attribute (cmsis_svd/model.py:73)" ]
```
Sources: `[cmsis_svd/parser.py:67-73](), [cmsis_svd/model.py:67-136]()`

### Diagram 2: Ghidra Integration and Memory Mapping
```mermaid
graph TD
    H["SVDPeripheral List"] -->| "Checked via calculate_peripheral_size" | I["SVD-Loader.py:76"]
    I -->| "Mapped to" | J["MemoryRegion (SVD-Loader.py:21)"]
    J -->| "Reduced by" | K["reduce_memory_regions (SVD-Loader.py:63)"]
    K -->| "Creates uninitialized block" | L["currentProgram.memory.createUninitializedBlock (SVD-Loader.py:139)"]
    H -->| "Generates structure" | M["StructureDataType (SVD-Loader.py:169)"]
    M -->| "Added to DTM and Symbol Table" | N["Peripherals Namespace (SVD-Loader.py:113)"]
```
Sources: `[SVD-Loader.py:21-81](), [SVD-Loader.py:113-169]()`