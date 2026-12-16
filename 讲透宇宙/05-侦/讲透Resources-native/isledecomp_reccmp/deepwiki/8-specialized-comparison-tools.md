<!-- source: DeepWiki mcp.deepwiki.com · repo isledecomp/reccmp · page 8 Specialized Comparison Tools · fetched 2026-11-16 -->

# Specialized Comparison Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/tools/datacmp.py](reccmp/tools/datacmp.py)
- [reccmp/tools/roadmap.py](reccmp/tools/roadmap.py)
- [reccmp/tools/stackcmp.py](reccmp/tools/stackcmp.py)
- [reccmp/tools/vtable.py](reccmp/tools/vtable.py)

</details>



While the core of `reccmp` focuses on assembly-level function matching, the project includes several specialized diagnostic tools to verify non-code entities and environmental consistency. These tools allow developers to validate global data structures, stack frame layouts, vtable integrity, and the overall link order of the project.

### Tooling Ecosystem Overview

The specialized tools extend the `Compare` engine to handle specific binary artifacts that assembly comparison alone cannot fully validate.

| Tool | Purpose | Primary Code Entity |
| :--- | :--- | :--- |
| `reccmp-datacmp` | Validates global variables and data structures. | `VariableComparator` |
| `reccmp-stackcmp` | Correlates stack offsets and local variables. | `StackRegisterOffset` |
| `reccmp-vtable` | Compares virtual method tables and thunks. | `Compare.compare_vtables()` |
| `reccmp-roadmap` | Analyzes module placement and link order. | `ModuleMap` |

**Diagnostic Data Flow**
This diagram shows how specialized tools leverage the `Compare` engine and PDB information to produce targeted reports.

```mermaid
graph TD
    subgraph "Comparison Engine Space"
        COMP["Compare"]
        EDB["EntityDb"]
    end

    subgraph "Specialized Tools"
        DC["datacmp"]
        SC["stackcmp"]
        VT["vtable"]
        RM["roadmap"]
    end

    COMP --> EDB
    DC -->|"uses"| COMP
    SC -->|"uses"| COMP
    VT -->|"uses"| COMP
    RM -->|"uses"| COMP

    DC -->|"Data Diff Report"| Report1["DataReport"]
    SC -->|"Stack Alignment Map"| Report2["StackReport"]
    VT -->|"Vtable Slot Diff"| Report3["VtableReport"]
    RM -->|"Link Order Suggestions"| Report4["RoadmapReport"]
```
Sources: [reccmp/tools/datacmp.py:10-16](), [reccmp/tools/stackcmp.py:11-17](), [reccmp/tools/vtable.py:7-15](), [reccmp/tools/roadmap.py:16-20]()

---

### Data and Variable Comparison

The `reccmp-datacmp` tool provides a type-aware comparison of global variables. Unlike a raw byte diff, it uses the `VariableComparator` to unpack structures based on PDB type information. This allows it to identify specific fields that differ within a struct and handle pointer values that may legitimately differ in absolute address but point to equivalent entities.

For details, see [Data and Variable Comparison](#8.1).

**Code Entity Mapping: Data Comparison**
```mermaid
graph LR
    subgraph "Logic Space"
        VC["VariableComparator"]
        CI["ComparisonItem"]
        CO["ComparedOffset"]
    end

    subgraph "Code Entity Space"
        VC_C["reccmp.compare.variables.VariableComparator"]
        CI_C["reccmp.compare.variables.ComparisonItem"]
        CO_C["reccmp.compare.variables.ComparedOffset"]
    end

    VC --> VC_C
    CI --> CI_C
    CO --> CO_C
```
Sources: [reccmp/tools/datacmp.py:11-16](), [reccmp/tools/datacmp.py:74-97]()

---

### Stack, Vtable, and Roadmap Tools

These tools address structural and organizational differences between the original and recompiled binaries:

*   **Stack Comparison (`stackcmp`)**: Correlates `S_BPREL32` symbols from the PDB with assembly instructions to ensure local variables are allocated at the same offsets relative to the base pointer (`ebp`/`esp`).
*   **Vtable Validation (`vtable`)**: Performs field-by-field comparison of virtual tables. It also validates "adjuster thunks" (e.g., `vtordisp`), which are critical for correct behavior in complex inheritance hierarchies.
*   **Roadmap Analysis (`roadmap`)**: Maps binary addresses back to source modules (`.obj` files) and libraries. It uses `ModuleMap` to calculate the displacement of symbols and suggests the optimal link order for `CMakeLists.txt` to match the original binary's layout.

For details, see [Stack, Vtable, and Roadmap Tools](#8.2).

**Roadmap Logic Flow**
```mermaid
graph TD
    PDB["PDBFile"] --> MM["ModuleMap"]
    BIN["PEImage"] --> MM
    MM --> DC["DeltaCollector"]
    DC --> SO["suggest_order"]
    SO --> LinkOrder["CMakeLinkOrder"]
```
Sources: [reccmp/tools/stackcmp.py:186-203](), [reccmp/tools/vtable.py:66-105](), [reccmp/tools/roadmap.py:44-62](), [reccmp/tools/roadmap.py:173-193]()

---

### Related Child Pages
*   [Data and Variable Comparison](#8.1)
*   [Stack, Vtable, and Roadmap Tools](#8.2)

---

