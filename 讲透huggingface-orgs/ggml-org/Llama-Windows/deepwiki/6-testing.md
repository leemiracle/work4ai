<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/Llama-Windows · page 6 Testing · fetched 2026-11-18 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Fit/fit.svg](Assets/Fit/fit.svg)
- [Assets/Fit/might-fit.svg](Assets/Fit/might-fit.svg)
- [Assets/Fit/no-way.svg](Assets/Fit/no-way.svg)
- [LlamaApp.Common/DraftHeads.cs](LlamaApp.Common/DraftHeads.cs)
- [LlamaApp.HuggingFace/Properties/AssemblyInfo.cs](LlamaApp.HuggingFace/Properties/AssemblyInfo.cs)
- [LlamaApp.LlamaCpp.Tests/DraftHeadsTests.cs](LlamaApp.LlamaCpp.Tests/DraftHeadsTests.cs)
- [LlamaApp.LlamaCpp.Tests/LlamaApp.LlamaCpp.Tests.csproj](LlamaApp.LlamaCpp.Tests/LlamaApp.LlamaCpp.Tests.csproj)
- [LlamaApp.Tests/HardwareFitPresentationTests.cs](LlamaApp.Tests/HardwareFitPresentationTests.cs)
- [LlamaApp.Tests/LlamaApp.Tests.csproj](LlamaApp.Tests/LlamaApp.Tests.csproj)

</details>



## Purpose and Scope

The `Llama for Windows` test suite is structured around a strict pure-function testing philosophy that decouples verifiable business logic, parsers, and presentation helpers from heavy UI frameworks and operating system hooks. By isolating platform-dependent components, the codebase enables comprehensive unit testing of core systems—such as server protocol parsing, hardware fit calculations, and speculative decoding head detection—without requiring instantiated WinUI 3 windows or active hardware accelerators. 

Testing is partitioned into two dedicated test projects:
- `LlamaApp.LlamaCpp.Tests`: Validates runtime behaviors, API schemas, server management protocols, and model metadata heuristics [LlamaApp.LlamaCpp.Tests/LlamaApp.LlamaCpp.Tests.csproj:1-25]().
- `LlamaApp.Tests`: Exercises presentation logic, view-model state machines, and formatting helpers [LlamaApp.Tests/LlamaApp.Tests.csproj:1-49]().

```mermaid
graph TD
    sub5[""Natural Language Space'']
    sub6[""Code Entity Space'']

    sub5 -->|"Runtime & Protocol Testing"| A[""LlamaApp.LlamaCpp.Tests""]
    sub5 -->|"Presentation & Logic Testing"| B[""LlamaApp.Tests""]

    A --> C[""HardwareFitHeuristicTests.cs""]
    A --> D[""DraftHeadsTests.cs""]
    A --> E[""HubRepoFilesTests.cs""]

    B --> F[""HardwareFitPresentationTests.cs""]

    style A fill:#none
    style B fill:#none
    style C fill:#none
    style D fill:#none
    style E fill:#none
    style F fill:#none
```
Sources: `LlamaApp.Tests/LlamaApp.Tests.csproj:1-49`, `LlamaApp.LlamaCpp.Tests/LlamaApp.LlamaCpp.Tests.csproj:1-25`, `LlamaApp.Tests/HardwareFitPresentationTests.cs:1-63`, `LlamaApp.LlamaCpp.Tests/DraftHeadsTests.cs:1-121`

---

## 6.1 Runtime and Protocol Tests

The runtime test assembly (`LlamaApp.LlamaCpp.Tests`) exercises background components that interact with system files, REST interfaces, and server processes. Because classes like `HubClient` and `HardwareFitHeuristic` are designed around pure functions or replaceable handlers, tests can evaluate complex edge cases—such as malformed repository trees, spec-type mappings, and hardware budget classifications—entirely in memory.

For details on schema and SSE parsing, PID file supervision, path resolution, preset INI injection, deep links, secret protection, and zombie artifact handling, see [Runtime and Protocol Tests](#6.1).

```mermaid
graph TD
    sub1[""Natural Language Space'']
    sub2[""Code Entity Space'']

    sub1 -->|"Draft Head Detection"| G[""DraftHeads.cs""]
    sub1 -->|"Repo File Parsing"| H[""HubClient.cs""]
    sub1 -->|"Hardware Fit Heuristic"| I[""HardwareFitHeuristic.cs""]

    G -->|"Tested By"| J[""DraftHeadsTests.cs""]
    H -->|"Tested By"| K[""HubRepoFilesTests.cs""]
    I -->|"Tested By"| L[""HardwareFitHeuristicTests.cs""]

    style G fill:#none
    style H fill:#none
    style I fill:#none
    style J fill:#none
    style K fill:#none
    style L fill:#none
```
Sources: `LlamaApp.Common/DraftHeads.cs:1-117`, `LlamaApp.LlamaCpp/HardwareFitHeuristic.cs:1-155`, `LlamaApp.LlamaCpp.Tests/DraftHeadsTests.cs:1-121`, `LlamaApp.LlamaCpp.Tests/HubRepoFilesTests.cs:1-99`, `LlamaApp.LlamaCpp.Tests/HardwareFitHeuristicTests.cs:1-174`

### Key Runtime Test Coverage Areas

| Sub-System | Target Code Entity | Test Coverage Focus |
| :--- | :--- | :--- |
| **Draft Head Detection** | `DraftHeads` [LlamaApp.Common/DraftHeads.cs:43-117]() | Sidecar prefix priority (`dspark` > `dflash` > `mtp`), case insensitivity, embedded MTP tag parsing [LlamaApp.LlamaCpp.Tests/DraftHeadsTests.cs:17-120](). |
| **Hub API Integration** | `HubClient` [LlamaApp.LlamaCpp.Tests/HubRepoFilesTests.cs:13-99]() | Tree listing payload resilience, malformed JSON handling, and root slash preservation in requests [LlamaApp.LlamaCpp.Tests/HubRepoFilesTests.cs:16-64](). |
| **Hardware Budgeting** | `HardwareFitHeuristic` [LlamaApp.LlamaCpp.Tests/HardwareFitHeuristicTests.cs:13-173]() | VRAM + RAM budget splitting, comfort/optimism band boundaries (`Classify`), and fail-open behaviors for unknown estimators [LlamaApp.LlamaCpp.Tests/HardwareFitHeuristicTests.cs:35-172](). |

Sources: `LlamaApp.Common/DraftHeads.cs:43-117`, `LlamaApp.LlamaCpp/HardwareFitHeuristic.cs:1-155`, `LlamaApp.LlamaCpp.Tests/DraftHeadsTests.cs:17-120`, `LlamaApp.LlamaCpp.Tests/HubRepoFilesTests.cs:13-99`, `LlamaApp.LlamaCpp.Tests/HardwareFitHeuristicTests.cs:13-174`

---

## 6.2 Presentation Logic Tests

The presentation test assembly (`LlamaApp.Tests`) verifies the correctness of UI-bound formatting logic, color derivations, and view-model state rules without spinning up XAML windows or requiring the Windows App SDK runtime [LlamaApp.Tests/LlamaApp.Tests.csproj:4-16]. The test project runs as an unpackaged .NET host with specific properties coercing platform resolution to match the MSIX-packaged app [LlamaApp.Tests/LlamaApp.Tests.csproj:22-45].

For details on presentation helpers (download progress, server/device status, hub rows, empty state), settings serialization, log sanitization, and user agent strings, see [Presentation Logic Tests](#6.2).

```mermaid
graph TD
    sub3[""Natural Language Space'']
    sub4[""Code Entity Space'']

    sub3 -->|"Fit Presentation Logic"| M[""HardwareFitPresentation.cs""]
    sub3 -->|"Test Assembly Configuration"| N[""LlamaApp.Tests.csproj""]

    M -->|"Tested By"| O[""HardwareFitPresentationTests.cs""]
    N -->|"Disables App SDK Bootstrapper"| O

    style M fill:#none
    style N fill:#none
    style O fill:#none
```
Sources: `LlamaApp.Tests/LlamaApp.Tests.csproj:1-49`, `LlamaApp.Tests/HardwareFitPresentationTests.cs:7-63`

### Presentation Test Characteristics
- **Platform Agnosticism**: XAML objects and visual trees are omitted from unit tests, allowing verification of view-model calculations on non-Windows build agents or standard CI runners [LlamaApp.Tests/LlamaApp.Tests.csproj:4-6], [LlamaApp.Tests/HardwareFitPresentationTests.cs:12-16]().
- **Color and Label Mapping**: Verifies that enum values like `HardwareFitLevel` correctly map to distinct visual states, distinct color channel distributions, and human-readable tooltips [LlamaApp.Tests/HardwareFitPresentationTests.cs:20-62]().

Sources: `LlamaApp.Tests/LlamaApp.Tests.csproj:1-49`, `LlamaApp.Tests/HardwareFitPresentationTests.cs:20-62`

---

