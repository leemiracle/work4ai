<!-- source: DeepWiki mcp.deepwiki.com · repo Col-E/Recaf · page 7 Analysis Tools · fetched 2026-11-16 -->

# Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/ClassPathNodeProvider.java](recaf-core/src/main/java/software/coley/recaf/services/inheritance/ClassPathNodeProvider.java)
- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java](recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java)
- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java](recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java)
- [recaf-core/src/main/java/software/coley/recaf/services/search/CancellableSearchFeedback.java](recaf-core/src/main/java/software/coley/recaf/services/search/CancellableSearchFeedback.java)
- [recaf-core/src/main/java/software/coley/recaf/services/search/SearchFeedback.java](recaf-core/src/main/java/software/coley/recaf/services/search/SearchFeedback.java)
- [recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java](recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/CancellableTransformationFeedback.java](recaf-core/src/main/java/software/coley/recaf/services/transform/CancellableTransformationFeedback.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationFeedback.java](recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationFeedback.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/Workspace.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/Workspace.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/AgentServerRemoteVmResource.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/AgentServerRemoteVmResource.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/BasicWorkspaceFileResource.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/BasicWorkspaceFileResource.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceDirectoryResourceBuilder.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceDirectoryResourceBuilder.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceFileResourceBuilder.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceFileResourceBuilder.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResource.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/resource/WorkspaceResource.java)
- [recaf-core/src/test/java/software/coley/recaf/workspace/model/WorkspaceModelTest.java](recaf-core/src/test/java/software/coley/recaf/workspace/model/WorkspaceModelTest.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/info/summary/builtin/EntryPointSummarizer.java](recaf-ui/src/main/java/software/coley/recaf/services/info/summary/builtin/EntryPointSummarizer.java)
- [recaf-ui/src/test/java/software/coley/recaf/services/script/ScriptRunControllerTest.java](recaf-ui/src/test/java/software/coley/recaf/services/script/ScriptRunControllerTest.java)

</details>



The Analysis Tools in Recaf provide high-level capabilities for exploring, examining, and understanding code within a loaded workspace. These tools bridge the gap between raw bytecode and structural understanding, offering insights into class hierarchies, method call flows, and content discovery.

## Overview

Recaf's analysis suite is composed of several specialized services that index and query workspace content. These services are globally accessible via CDI and maintain internal state synchronized with the active workspace.

1.  **[Call Graph Analysis](#7.1)** — Visualizes method call relationships and program flow.
2.  **[Navigation and Search](#7.2)** — Provides the infrastructure for finding specific content via queries.
3.  **[Decompiler System](#7.3)** — Manages the translation of bytecode back into high-level Java source.
4.  **[Inheritance Graph](#7.4)** — Models the class hierarchy to support type-hierarchy lookups and mapping.

### System Interaction Map

The following diagram illustrates how the core analysis services interact with the workspace model and each other.

```mermaid
graph TD
    subgraph "Core Workspace"
        W["Workspace"]
        WR["WorkspaceResource"]
        W --> WR
    end

    subgraph "Analysis Services"
        IG["InheritanceGraph"]
        SS["SearchService"]
        DM["DecompilerManager"]
        CG["CallGraph"]
    end

    W --> IG
    W --> SS
    W --> CG
    
    IG -->|Provides Hierarchy| CG
    IG -->|Resolves Types| DM
    SS -->|Scans| WR
    DM -->|Analyzes| WR
```

Sources:
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/Workspace.java:44-114]()
- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java:43-79]()
- [recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java:56-148]()

---

## Call Graph Analysis {#7.1}

The Call Graph system builds a directional graph of method calls within the workspace. It allows users to visualize "who calls this method" (inbound) and "what does this method call" (outbound).

*   **Key Classes**: `CallGraph`, `CallGraphUpdater`, `MethodVertex`.
*   **Behavior**: It listens for workspace changes to incrementally update the graph, ensuring that method references remain accurate even after class modifications.
*   **For details, see [Call Graph Analysis](#7.1)** (Child Page).

---

## Navigation and Search {#7.2}

The `SearchService` is the primary entry point for discovering data within a workspace. It abstracts the complexity of iterating over multiple resources, bundles, and class types.

*   **Queries**: Supports `StringQuery`, `NumberQuery`, `ReferenceQuery`, and `DeclarationQuery` [recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java:18-25]().
*   **Feedback**: Uses `SearchFeedback` to allow for early cancellation and result filtering [recaf-core/src/main/java/software/coley/recaf/services/search/SearchFeedback.java:19-77]().
*   **Parallelism**: Search operations are distributed across a thread pool for performance [recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java:137-142]().
*   **For details, see [Navigation and Search](#7.2)** (Child Page).

---

## Decompiler System {#7.3}

The `DecompilerManager` coordinates the decompilation of JVM bytecode into readable Java code. It acts as a facade for multiple backends.

*   **Backends**: Includes integrated support for Vineflower, CFR, and Procyon.
*   **Management**: Handles decompiler selection, configuration, and caching of results to improve UI responsiveness.
*   **For details, see [Decompiler System](#7.3)** (Child Page).

---

## Inheritance Graph {#7.4}

The `InheritanceGraph` represents class inheritance as a navigable graph [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java:39-43](). It is essential for tasks that require knowledge of the type hierarchy, such as finding common supertypes or identifying overridden methods.

*   **Vertices**: Each class is represented by an `InheritanceVertex` which caches its parents and children [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java:29-54]().
*   **Lookup**: Uses `ClassPathNodeProvider` to resolve classes from the workspace efficiently [recaf-core/src/main/java/software/coley/recaf/services/inheritance/ClassPathNodeProvider.java:17-57]().
*   **Dynamic Updates**: Automatically refreshes when the primary resource is modified or when mappings are applied [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java:71-89]().
*   **For details, see [Inheritance Graph](#7.4)** (Child Page).

### Inheritance Data Flow

This diagram shows how the `InheritanceGraph` maps `ClassInfo` entities into a navigable structure.

```mermaid
graph LR
    subgraph "Code Entity Space"
        CI["ClassInfo (Jvm/Android)"]
        MB["MethodMember"]
    end

    subgraph "Analysis Space"
        IV["InheritanceVertex"]
        IG["InheritanceGraph"]
    end

    CI -->|Wrapped by| IV
    IV -->|Indexed in| IG
    IG -->|Queries| IV
    IV -->|Checks overrides| MB
```

Sources:
- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceGraph.java:48-79]()
- [recaf-core/src/main/java/software/coley/recaf/services/inheritance/InheritanceVertex.java:104-148]()

---

## Integration with UI

Analysis tools are primarily exposed in the UI through specialized panes and the "Summary" view. For example, the `EntryPointSummarizer` uses workspace scanning to identify `main` methods and Android Activities, presenting them as clickable entry points for the user [recaf-ui/src/main/java/software/coley/recaf/services/info/summary/builtin/EntryPointSummarizer.java:51-121]().

Sources:
- [recaf-ui/src/main/java/software/coley/recaf/services/info/summary/builtin/EntryPointSummarizer.java:83-101]()
- [recaf-core/src/main/java/software/coley/recaf/services/search/SearchService.java:118-142]()

---

