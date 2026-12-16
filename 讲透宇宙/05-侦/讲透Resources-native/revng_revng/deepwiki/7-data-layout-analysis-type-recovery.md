<!-- source: DeepWiki mcp.deepwiki.com · repo revng/revng · page 7 Data Layout Analysis (Type Recovery) · fetched 2026-11-16 -->

# Data Layout Analysis (Type Recovery)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/DataLayoutAnalysis/DLATypeSystem.h](include/revng/DataLayoutAnalysis/DLATypeSystem.h)
- [lib/DataLayoutAnalysis/CMakeLists.txt](lib/DataLayoutAnalysis/CMakeLists.txt)
- [lib/DataLayoutAnalysis/DLATypeSystem.cpp](lib/DataLayoutAnalysis/DLATypeSystem.cpp)
- [lib/DataLayoutAnalysis/Middleend/ArrangeAccessesHierarchically.cpp](lib/DataLayoutAnalysis/Middleend/ArrangeAccessesHierarchically.cpp)
- [lib/DataLayoutAnalysis/Middleend/CollapseSCC.cpp](lib/DataLayoutAnalysis/Middleend/CollapseSCC.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLACollapseSingleChild.cpp](lib/DataLayoutAnalysis/Middleend/DLACollapseSingleChild.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAComputeNonInterferingComponents.cpp](lib/DataLayoutAnalysis/Middleend/DLAComputeNonInterferingComponents.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAComputeUpperMemberAccess.cpp](lib/DataLayoutAnalysis/Middleend/DLAComputeUpperMemberAccess.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAPruneLayoutNodesWithoutLayout.cpp](lib/DataLayoutAnalysis/Middleend/DLAPruneLayoutNodesWithoutLayout.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAStep.cpp](lib/DataLayoutAnalysis/Middleend/DLAStep.cpp)
- [lib/DataLayoutAnalysis/Middleend/DLAStep.h](lib/DataLayoutAnalysis/Middleend/DLAStep.h)
- [lib/DataLayoutAnalysis/Middleend/RemoveBackedges.cpp](lib/DataLayoutAnalysis/Middleend/RemoveBackedges.cpp)
- [lib/DataLayoutAnalysis/Middleend/RemoveBackedges.h](lib/DataLayoutAnalysis/Middleend/RemoveBackedges.h)
- [tests/unit/DLASteps.cpp](tests/unit/DLASteps.cpp)

</details>



## Purpose and Scope

The Data Layout Analysis (DLA) subsystem is responsible for recovering high-level type information—such as structures, arrays, pointers, and scalar types—from low-level memory accesses in LLVM IR. By analyzing Scalar Evolution (`SCEV`) expressions, pointer arithmetic, and load/store instruction patterns across functions, DLA builds an abstract type system graph (`LayoutTypeSystem`) and refines it through a modular pipeline of middle-end transformation steps (`Step`). Finally, the recovered types are written back into the central binary model (`model::Binary`).

This page acts as a high-level parent overview of the DLA subsystem. For deep technical details, refer to the child pages:
- [DLA Frontend and Type System Graph](#7.1)
- [DLA Middleend Steps](#7.2)
- [DLA Backend and Model Update](#7.3)

Sources: [lib/DataLayoutAnalysis/CMakeLists.txt:4-33]()

---

## Architecture and Pipeline Overview

The DLA subsystem processes LLVM modules to construct, optimize, and export data types. The pipeline flows from the frontend builder, which inspects IR instructions and SCEV expressions, through an iterative optimization middle-end using `StepManager`, and down to the backend model integration.

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputIR["LLVM IR Module"]
        Frontend["DLA Frontend"]
        TypeGraph["LayoutTypeSystem Graph"]
        Middleend["DLAStep Optimization Pipeline"]
        Backend["DLA Backend"]
        BinaryModel["model::Binary Type Models"]
    end

    subgraph "Code Entity Space"
        InputIR --> Frontend
        Frontend -->|"DLATypeSystemBuilder / SCEVBaseAddressExplorer"| TypeGraph
        TypeGraph --> Middleend
        Middleend -->|"StepManager / CollapseEqualitySCC / ArrangeAccessesHierarchically"| TypeGraph
        TypeGraph --> Backend
        Backend -->|"DLAMakeModelTypes / DLAUpdateModelTypes"| BinaryModel
    end
```
Sources: [lib/DataLayoutAnalysis/CMakeLists.txt:4-33](), [lib/DataLayoutAnalysis/DLATypeSystem.cpp:106-212](), [lib/DataLayoutAnalysis/Middleend/DLAStep.cpp:74-140]()

---

## 7.1 DLA Frontend and Type System Graph

The DLA frontend initializes the type-recovery process by inspecting LLVM IR instructions and exploring memory access patterns. It translates memory operations into nodes and edges within a `LayoutTypeSystem` graph (`dla::LayoutTypeSystemNode`), where edges represent relationships such as equality (`LK_Equality`), instance containment (`LK_Instance`), and pointer indirection (`LK_Pointer`).

Key components include `DLATypeSystemBuilder`, which coordinates intra-procedural and inter-procedural type creation, and `SCEVBaseAddressExplorer`, which uses Scalar Evolution to track down base pointers and offsets of memory accesses.

For details, see [DLA Frontend and Type System Graph](#7.1).

Sources: [lib/DataLayoutAnalysis/CMakeLists.txt:4-33](), [include/revng/DataLayoutAnalysis/DLATypeSystem.h:33-211]()

---

## 7.2 DLA Middleend Steps

Once the initial type graph is constructed, the DLA middleend executes a series of discrete optimization steps orchestrated by `StepManager` (`dla::StepManager`). Each step implements the `dla::Step` interface to analyze, mutate, or simplify the `LayoutTypeSystem`.

The pipeline executes passes such as strongly connected component (SCC) collapsing (`CollapseEqualitySCC`, `CollapseInstanceAtOffset0SCC`), backedge removal (`RemoveBackedges.cpp`), hierarchical access arrangement (`ArrangeAccessesHierarchically.cpp`), array compaction, and union resolution.

For details, see [DLA Middleend Steps](#7.2).

Sources: [lib/DataLayoutAnalysis/Middleend/DLAStep.h:26-228](), [lib/DataLayoutAnalysis/Middleend/DLAStep.cpp:74-140](), [lib/DataLayoutAnalysis/Middleend/CollapseSCC.cpp:40-192]()

---

## 7.3 DLA Backend and Model Update

After the middleend pipeline has finalized the `LayoutTypeSystem` graph and resolved all structural ambiguities, the DLA backend translates the recovered layout nodes back into concrete types compatible with revng's central model system.

The backend components `DLAMakeModelTypes` and `DLAUpdateModelTypes` map layout nodes and field offsets to `model::Type` instances, updating the `model::Binary` representation so that subsequent decompilation stages and the C backend can emit accurate struct and array definitions.

For details, see [DLA Backend and Model Update](#7.3).

Sources: [lib/DataLayoutAnalysis/CMakeLists.txt:4-33]()

---

