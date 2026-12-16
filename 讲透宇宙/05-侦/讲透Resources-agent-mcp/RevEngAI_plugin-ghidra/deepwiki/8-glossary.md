<!-- source: DeepWiki mcp.deepwiki.com · repo RevEngAI/plugin-ghidra · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java)
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AbstractFunctionMatchingDialog.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AbstractFunctionMatchingDialog.java)
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/BinaryLevelFunctionMatchingDialog.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/BinaryLevelFunctionMatchingDialog.java)
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/FunctionLevelFunctionMatchingDialog.java](src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/FunctionLevelFunctionMatchingDialog.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/AIDecompilationStatus.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/AIDecompilationStatus.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionMatch.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/types/FunctionMatch.java)
- [src/test/java/ai/reveng/AIDecompilerComponentTest.java](src/test/java/ai/reveng/AIDecompilerComponentTest.java)
- [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java](src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java)

</details>



This page serves as a comprehensive reference for codebase-specific terms, types, data structures, architectures, and conventions used throughout the RevEng.AI Ghidra plugin. Each term includes a technical explanation of its implementation, data flow, and code pointers.

---

## 1. Core Domain Identifiers & Types

### AnalysisID
- **Definition**: A boxed record type wrapping an integer `id` that represents a specific analysis instance on the RevEng.AI portal. 
- **Implementation**: Defined as `record AnalysisID(int id) {}` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:40](). Enforces type-safety at compile time, guaranteeing that an integer is explicitly an analysis identifier and implying read access.
- **Data Flow**: Passed into backend requests via `TypedApiInterface` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:32]() and stored in Ghidra program options via `GhidraRevengService` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:58]().

### FunctionID
- **Definition**: A boxed record type wrapping a `long value` representing a unique function identifier within an analysis on the RevEng.AI server.
- **Implementation**: Defined as `record FunctionID(long value){}` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:35](). Used to isolate server-side identifiers from local Ghidra memory addresses.
- **Usage**: Referenced in API contracts for fetching function signatures, triggering AI decompilation, and similarity lookups [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:35-36]().

### BinaryHash
- **Definition**: A boxed record containing the SHA-256 string hash of an uploaded binary, proving its existence on the remote server.
- **Implementation**: Defined as `record BinaryHash(String sha256) {}` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:45]().
- **Data Flow**: Returned by the binary upload endpoint and used to query existing analyses or search history [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:44-46]().

---

## 2. Program State & Mapping Structures

### AnalysedProgram & ProgramWithID
- **Definition**: Domain wrappers linking a local Ghidra `Program` instance to its remote RevEng.AI identifiers (`AnalysisID` and `BinaryHash`).
- **Implementation**: Managed within `GhidraRevengService` to bridge local Ghidra session state with remote analysis sessions [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:143-149]().
- **Data Flow**: Retrieved via program options when a binary is opened or attached, enabling services to look up function IDs from Ghidra `Function` objects.

### Property Maps
- **Definition**: Ghidra program storage mechanisms (`LongPropertyMap` and `StringPropertyMap`) used to persist mapping data across save states.
- **Implementation**: `GhidraRevengService` utilizes maps like `RevEngAI_FunctionID_Map` and `RevEngAI_FunctionMangledNames_Map` to link local functions to server IDs [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:75-76]().
- **Data Flow**: Allows the plugin to survive Ghidra workspace restarts without querying the server for address-to-ID mappings.

```mermaid
graph TD
    A["Ghidra Program Open"] --> B["GhidraRevengService"]
    B --> C["LongPropertyMap: RevEngAI_FunctionID_Map"]
    B --> D["StringPropertyMap: RevEngAI_FunctionMangledNames_Maps"]
    C --> E["Local Ghidra Function"]
    D --> E
    E --> F["Server FunctionID"]

    sub5["Sources"]
    style sub5 fill:#f9f,stroke:#333,stroke-width:2px
    sub5 --- S1["src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:75-76"]
```

---

## 3. Synchronization & State Management

### SyncSummary
- **Definition**: An aggregation report returned during synchronization processes detailing items pushed, pulled, conflicts encountered, and skipped elements.
- **Usage**: Used by local edit sync services and name reconciliation loops to provide feedback to users on synchronization outcomes.

### TypePushOutcome
- **Definition**: Represents the result of pushing local data types or function signatures to the remote RevEng.AI portal (e.g., success, validation error, conflict).
- **Data Flow**: Handled by `AnalysisDataTypesService` and `FunctionSignatureService` during bi-directional synchronization.

### Auto-Unstrip
- **Definition**: An automated background service (`AutoUnstripSyncService`) that polls analysis progress and automatically applies known function names, signatures, and symbols from matching portal data back into the local Ghidra program listing.
- **Data Flow**: Interacts with `GhidraRevengService` to reconcile canonical names when analysis states transition to `Complete`.

---

## 4. AI Decompilation & Matching Features

### AI Decompilation Tokens
- **Definition**: A tokenised view of AI decompilation text where renameable identifiers are replaced by stable tokens rather than raw strings.
- **Implementation**: Exposed via `GetTokensResponse` and `applyAIDecompilationOverrides` in `TypedApiInterface` [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:117-127]().
- **Data Flow**: Allows users to rename variables in the UI without breaking server-side semantic mappings; the display name resolves back to the stable token, which is sent via upsert overrides [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:117-127]().

```mermaid
sequenceDiagram
    participant UI as "AIDecompilationdWindow"
    participant API as "TypedApiInterface"
    participant SVR as "RevEng.AI Server"

    UI->>API: getAIDecompilationTokens(FunctionID)
    API->>SVR: GET /v3/ai-decompilation/tokens
    SVR-->>API: GetTokensResponse (Tokens + Overrides)
    API-->>UI: Render Model with Stable Tokens
    UI->>API: applyAIDecompilationOverrides(FunctionID, Map)
    API->>SVR: POST /v3/ai-decompilation/overrides
    SVR-->>UI: Re-rendered Decompilation Text

    sub5["Sources"]
    style sub5 fill:#f9f,stroke:#333,stroke-width:2px
    sub5 --- S1["src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:117-127"]
    sub5 --- S2["src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java:46-72"]
```

### MatchingProgress
- **Definition**: A normalised record containing status strings, steps, indices, totals, and error messages during binary or function similarity searches.
- **Implementation**: Defined inside `AbstractFunctionMatchingDialog` as `protected record MatchingProgress(String status, String step, Long stepIndex, Long stepsTotal, String errorMessage) {}` [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AbstractFunctionMatchingDialog.java:112]().
- **Data Flow**: Updated during background polling loops to drive indeterminate or progress-tracked UI components [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AbstractFunctionMatchingDialog.java:123-146]().

### Analysis Scope
- **Definition**: A configuration parameter (`AnalysisCreateRequest`) specifying the depth or profile of binary analysis requested on the portal (e.g., standard vs. deep analysis) [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java:116-117]().

---

## 5. Ghidra Internals & Build Tooling

### Sleigh / slaspec
- **Definition**: Ghidra's internal language specification framework for processor semantics. While not directly implemented by the plugin code, the plugin interfaces with Ghidra program listings compiled and decompiled via Sleigh architectures.

### buildExtension
- **Definition**: A custom Gradle task provided by the Ghidra Gradle plugin that packages compiled classes, dependencies, `Module.manifest`, and resources into a zip archive installable directly into Ghidra.
- **Usage**: Configured within the root `build.gradle` and executed via CI/CD workflows for release distribution.

### Conventional Commits
- **Definition**: A specification for adding human and machine-readable meaning to commit messages (e.g., `feat:`, `fix:`, `chore:`).
- **Usage**: Enforced across CI workflows and SDK bump automation to govern semantic versioning and changelog generation.

---

Sources:
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:58-76]()
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:32-46]()
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/aidecompiler/AIDecompilationdWindow.java:46-72]()
- [src/main/java/ai/reveng/toolkit/ghidra/binarysimilarity/ui/functionmatching/AbstractFunctionMatchingDialog.java:112-146]()
- [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java:116-117]()