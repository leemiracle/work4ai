<!-- source: DeepWiki mcp.deepwiki.com · repo RevEngAI/plugin-ghidra · page 5 Binary Similarity Features · fetched 2026-11-16 -->

# Binary Similarity Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java](src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java)

</details>



The Binary Similarity Features module provides core code comparison, function matching, AI-assisted decompilation, and similarity-driven auto-renaming capabilities within the RevEng.AI Ghidra plugin. Centered around the `BinarySimilarityPlugin` class (`[src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:49-59]()`), this feature set bridges local Ghidra program analyses with RevEng.AI portal intelligence via the `GhidraRevengService` API client.

This page serves as a high-level parent overview of the binary similarity subsystem. Detailed technical breakdowns are maintained in dedicated child pages.

Similarity Feature Subsystem Component Architecture
```mermaid
graph TD
    BSP["BinarySimilarityPlugin"] --> AIDW["AIDecompilationdWindow"]
    BSP --> SFW["SimilarFunctionsWindow"]
    BSP --> BLFMD["BinaryLevelFunctionMatchingDialog"]
    BSP --> FLFMD["FunctionLevelFunctionMatchingDialog"]
    BSP --> GRS["GhidraRevengService"]
```
Sources: `[src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:59-67]()`

---

## 5.1 Function Matching Dialogs

The plugin provides comprehensive function matching interfaces built on top of a shared polling and rendering architecture. Users can execute binary-level comparisons using `BinaryLevelFunctionMatchingDialog` (`[src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:137-138]()`) or inspect specific functions using function-level subclasses. These dialogs handle similarity filtering, side-by-side assembly diff rendering, and score normalization. 

For detailed technical descriptions of the underlying polling architecture, filters, and diff engines, see [Function Matching Dialogs](#5.1).

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:19-21](), [src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:137-138]()`

---

## 5.2 Applying Matches and Renaming

To accelerate reverse engineering, matched functions and signatures can be applied directly to Ghidra's program database. The `SimilarFunctionsWindow` (`[src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:61](), [src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:107-108]()`) tracks active locations and surfaces similar functions in real time, while `ApplyMatchCmd` executes batch renaming and signature applications safely within Ghidra transaction boundaries. 

For details on batch renaming execution, command structures, and data classes, see [Applying Matches and Renaming](#5.2).

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:61](), [src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:107-108]()`

---

## 5.3 AI Decompilation Window

The `AIDecompilationdWindow` (`[src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:60](), [src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:104-105]()`) offers an advanced AI-driven decompilation environment. It coordinates asynchronous job polling via `AIDecompilationStatus`, renders clean decompiled views, supports inline commenting, handles token-level overrides, and captures user feedback ratings. 

For deep technical details on its rendering pipeline and status polling lifecycle, see [AI Decompilation Window](#5.3).

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:60](), [src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:104-105]()`

---

## 5.4 Shared UI Components

Various dialogs and windows across the binary similarity feature set leverage a robust collection of reusable UI components. These include generalized selection panels, autocomplete input fields, standardized dialog base classes, and integrated help/about components. 

For documentation on these reusable widgets and UI utilities, see [Shared UI Components](#5.4).

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:41-59]()`

---

## Interaction Overview

Plugin Event Flow and Location Tracking
```mermaid
sequenceDiagram
    participant GhidraTool as "PluginTool"
    participant Plugin as "BinarySimilarityPlugin"
    participant API as "GhidraRevengService"
    participant AIWin as "AIDecompilationdWindow"
    participant SimWin as "SimilarFunctionsWindow"

    GhidraTool->>Plugin: "locationChanged(ProgramLocation loc)"
    Plugin->>API: "getAnalysedProgram(program)"
    API-->>Plugin: "Optional<AnalysedProgram>"
    Plugin->>AIWin: "locationChanged(loc)"
    Plugin->>SimWin: "locationChanged(loc)"
```
Sources: `[src/main/java/ai/reveng/toolkit/ghidra/plugins/BinarySimilarityPlugin.java:69-91]()`

---

