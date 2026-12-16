<!-- source: DeepWiki mcp.deepwiki.com · repo morluto/rea · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/reverse-engineer-anything/SKILL.md](.agents/skills/reverse-engineer-anything/SKILL.md)
- [.agents/skills/reverse-engineer-anything/references/native-and-artifacts.md](.agents/skills/reverse-engineer-anything/references/native-and-artifacts.md)
- [docs/.vitepress/config.ts](docs/.vitepress/config.ts)
- [docs/guides/native/ntfs-metadata.md](docs/guides/native/ntfs-metadata.md)
- [docs/index.md](docs/index.md)
- [docs/specs/native/ntfs-mft/plan.md](docs/specs/native/ntfs-mft/plan.md)
- [docs/specs/native/ntfs-mft/spec.md](docs/specs/native/ntfs-mft/spec.md)
- [docs/specs/native/ntfs-mft/tasks.md](docs/specs/native/ntfs-mft/tasks.md)
- [docs/user-visible-errors.csv](docs/user-visible-errors.csv)
- [docs/verification/ntfs-journal-paging-2026-11-11.md](docs/verification/ntfs-journal-paging-2026-11-11.md)
- [docs/verification/ntfs-metadata-2026-11-11.md](docs/verification/ntfs-metadata-2026-11-11.md)
- [install.sh](install.sh)
- [scripts/lib/catalog-builders.mjs](scripts/lib/catalog-builders.mjs)
- [scripts/lib/catalog-core.mjs](scripts/lib/catalog-core.mjs)
- [src/application/CapabilityInventory.test.ts](src/application/CapabilityInventory.test.ts)
- [src/application/CapabilityInventory.ts](src/application/CapabilityInventory.ts)
- [src/application/binary/BinarySessionPort.ts](src/application/binary/BinarySessionPort.ts)
- [src/application/ntfs/NtfsJournalCache.ts](src/application/ntfs/NtfsJournalCache.ts)
- [src/application/ntfs/NtfsJournalPaging.test.ts](src/application/ntfs/NtfsJournalPaging.test.ts)
- [src/application/ntfs/NtfsJournalService.test.ts](src/application/ntfs/NtfsJournalService.test.ts)
- [src/application/ntfs/NtfsJournalService.ts](src/application/ntfs/NtfsJournalService.ts)
- [src/artifacts/NtfsMftArtifactReader.test.ts](src/artifacts/NtfsMftArtifactReader.test.ts)
- [src/artifacts/NtfsMftArtifactReader.ts](src/artifacts/NtfsMftArtifactReader.ts)
- [src/artifacts/artifactFormats.test.ts](src/artifacts/artifactFormats.test.ts)
- [src/artifacts/artifactFormats.ts](src/artifacts/artifactFormats.ts)
- [src/catalogIdentity.ts](src/catalogIdentity.ts)
- [src/cli/ntfsJournalCommand.ts](src/cli/ntfsJournalCommand.ts)
- [src/cliCommandNames.ts](src/cliCommandNames.ts)
- [src/contracts/ntfsJournalToolContracts.ts](src/contracts/ntfsJournalToolContracts.ts)
- [src/contracts/toolContracts.ts](src/contracts/toolContracts.ts)
- [src/contracts/toolEffects.test.ts](src/contracts/toolEffects.test.ts)
- [src/contracts/toolEffects.ts](src/contracts/toolEffects.ts)
- [src/domain/analysisErrorBase.ts](src/domain/analysisErrorBase.ts)
- [src/domain/analysisErrorCore.ts](src/domain/analysisErrorCore.ts)
- [src/domain/analysisErrorPresentation.ts](src/domain/analysisErrorPresentation.ts)
- [src/domain/analysisErrorProjection.test.ts](src/domain/analysisErrorProjection.test.ts)
- [src/domain/analysisErrorProjection.ts](src/domain/analysisErrorProjection.ts)
- [src/domain/artifactFormatMetadata.ts](src/domain/artifactFormatMetadata.ts)
- [src/domain/artifactOperationError.ts](src/domain/artifactOperationError.ts)
- [src/domain/evidenceErrors.ts](src/domain/evidenceErrors.ts)
- [src/domain/explicitSensitiveFailure.test.ts](src/domain/explicitSensitiveFailure.test.ts)
- [src/domain/explicitSensitiveFailure.ts](src/domain/explicitSensitiveFailure.ts)
- [src/domain/runtimeVersion.test.ts](src/domain/runtimeVersion.test.ts)
- [src/domain/runtimeVersion.ts](src/domain/runtimeVersion.ts)
- [src/domain/windows/ntfsJournalCorrelation.test.ts](src/domain/windows/ntfsJournalCorrelation.test.ts)
- [src/domain/windows/ntfsJournalCorrelation.ts](src/domain/windows/ntfsJournalCorrelation.ts)
- [src/domain/windows/ntfsJournalQuery.ts](src/domain/windows/ntfsJournalQuery.ts)
- [src/domain/windows/ntfsJournalTimeline.test.ts](src/domain/windows/ntfsJournalTimeline.test.ts)
- [src/domain/windows/ntfsJournalTimeline.ts](src/domain/windows/ntfsJournalTimeline.ts)
- [src/domain/windows/ntfsMft.test.ts](src/domain/windows/ntfsMft.test.ts)
- [src/domain/windows/ntfsMft.ts](src/domain/windows/ntfsMft.ts)
- [src/domain/windows/ntfsMftAttributes.test.ts](src/domain/windows/ntfsMftAttributes.test.ts)
- [src/domain/windows/ntfsMftAttributes.ts](src/domain/windows/ntfsMftAttributes.ts)
- [src/domain/windows/ntfsMftExtensions.test.ts](src/domain/windows/ntfsMftExtensions.test.ts)
- [src/domain/windows/ntfsUsnJournal.test.ts](src/domain/windows/ntfsUsnJournal.test.ts)
- [src/domain/windows/ntfsUsnJournal.ts](src/domain/windows/ntfsUsnJournal.ts)
- [src/providers/AnalysisClientFailure.test.ts](src/providers/AnalysisClientFailure.test.ts)
- [src/providers/AnalysisClientFailure.ts](src/providers/AnalysisClientFailure.ts)
- [src/server/createServer.ts](src/server/createServer.ts)
- [src/server/mcpClientMetadata.ts](src/server/mcpClientMetadata.ts)
- [src/server/registerSessionStatusTool.ts](src/server/registerSessionStatusTool.ts)
- [src/server/registerSessionTools.ts](src/server/registerSessionTools.ts)
- [src/server/sessionAvailabilityPolicy.ts](src/server/sessionAvailabilityPolicy.ts)
- [tests/boundary/filesystem/installScript.test.ts](tests/boundary/filesystem/installScript.test.ts)
- [tests/boundary/mcp/clientCapabilities.test.ts](tests/boundary/mcp/clientCapabilities.test.ts)
- [tests/boundary/mcp/ntfsJournal.test.ts](tests/boundary/mcp/ntfsJournal.test.ts)
- [tests/boundary/mcp/ntfsMftAdmission.test.ts](tests/boundary/mcp/ntfsMftAdmission.test.ts)
- [tests/boundary/mcp/serverIdentity.test.ts](tests/boundary/mcp/serverIdentity.test.ts)
- [tests/boundary/mcp/sessionMcp.test.ts](tests/boundary/mcp/sessionMcp.test.ts)
- [tests/fixtures/ntfsMftExtension.ts](tests/fixtures/ntfsMftExtension.ts)

</details>



## Purpose and Scope
This page defines the technical terms, abbreviations, and domain concepts used throughout the REA codebase. It serves as a comprehensive reference for engineers to understand how high-level reverse engineering abstractions map to specific modules, classes, and data flows within the codebase.

## Core System Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **REA** | Reverse Engineer Anything. The overarching project name, a local-only CLI + MCP server for analyzing native binaries, managed assemblies, JavaScript/Electron apps, browsers, Android packages, and firmware. | `[package.json:1-10]()` |
| **MCP** | Model Context Protocol. The standard REA uses to expose its tools and resources to AI coding agents like Claude Code, Cursor, and Codex. | `[package.json:20-30]`, `[src/server/createServer.ts:1-50]()` |
| **Evidence** | Structured data representing observations, inferences, and limitations from an analysis session. Core part of REA's epistemic verification model. | `[src/domain/analysisErrorBase.ts:125-146]()` |
| **Unknown** | A specific record or classification indicating an epistemic gap in knowledge, missing symbol, or unresolvable aspect of a target analysis. | `[src/domain/analysisErrorProjection.test.ts:121-138]()` |
| **BYO provider** | "Bring Your Own" provider model where REA interacts with user-supplied external analysis engines (e.g., Ghidra, IDA, JADX, Binwalk, Unblob) via dedicated bridges. | `[src/application/CapabilityInventory.ts:45-56]()` |
| **ToolContract** | The formal definition of an MCP tool, declaring its schema metadata, operations, input parameters, and output groups. | `[src/contracts/toolContracts.ts:1-30]()` |
| **ToolEffects** | Annotations and side-effect declarations on `ToolContract` definitions specifying whether an operation mutates state, executes processes, or requires sessions. | `[src/contracts/toolEffects.ts:1-22]()` |
| **BinaryTarget** | A validated local file path (Executable, Mach-O, ELF, PE) or database container that REA targets for session analysis. | `[src/application/CapabilityInventory.ts:60-68]()` |
| **AnalysisSnapshot** | A cached representation or persistent snapshot of analysis results for a binary target, enabling rapid retrieval and comparison across runs. | `[src/domain/analysisErrorBase.ts:7-8]()` |
| **Obligation Ledger** | A record tracking outstanding verification tasks, required implementations, or claim coverage during reconstruction and differential analysis. | `[src/application/CapabilityInventory.ts:48-52]()` |
| **CDP** | Chrome DevTools Protocol. Used by REA for browser observation, DOM inspection, storage analysis, and dynamic web application instrumentation. | `[src/server/createServer.ts:64-74]()` |
| **ASAR** | Atom Shell Archive. A simple concatenative archive format used by Electron applications to bundle application JavaScript and assets. | `[.agents/skills/reverse-engineer-anything/SKILL.md:86-87]()` |
| **CIL/PE** | Common Intermediate Language (CIL) bytecode inside Portable Executable (PE) containers for .NET applications analyzed by REA's managed providers. | `[src/server/createServer.ts:27-31]()` |
| **NativeAOT** | Native Ahead-of-Time compilation for .NET assemblies compiling CIL directly to native machine code, analyzed via native-managed boundaries. | `[src/server/createServer.ts:41-43]()` |
| **JADX** | A DEX-to-Java decompiler engine integrated via bytecode bridges for static analysis of Android APK packages. | `[src/server/createServer.ts:87-94]()` |
| **Binwalk/Unblob** | Command-line extraction and scanning tools integrated for firmware image unpacking and embedded filesystem region identification. | `[src/application/CapabilityInventory.ts:88-90]()` |
| **$MFT / USN journal** | NTFS Master File Table and Update Sequence Number journal parsers for offline Windows filesystem forensics and metadata extraction. | `[src/domain/windows/ntfsMft.ts:1-45]()`, `[src/artifacts/NtfsMftArtifactReader.ts:1-10]()` |
| **Conformance Trust Gate** | Testing framework verification mechanism ensuring analysis engine output consistency against a corpus of known conformance binaries. | `[src/application/CapabilityInventory.ts:45-52]()` |
| **Skill** | Packaged agent workflow instructions and capabilities supplied to coding agents to guide interaction with REA tools. | `[.agents/skills/reverse-engineer-anything/SKILL.md:1-10]()` |
| **Product Catalog Digest** | A cryptographic hash or identifier generated from the active MCP tool catalog, used for version verification and client capability caching. | `[src/server/createServer.ts:51-53]()` |
| **Agent Environment** | Packaged state bundle (`AgentEnv`) built from network captures or browser scenarios used to serve tool calls and agent evaluation environments. | `[.agents/skills/reverse-engineer-anything/SKILL.md:3-5]()` |

Sources: `[package.json:1-30]`, `[src/server/createServer.ts:1-112]`, `[.agents/skills/reverse-engineer-anything/SKILL.md:1-10]`, `[src/application/CapabilityInventory.ts:24-118]`, `[src/domain/windows/ntfsMft.ts:1-45]`, `[src/artifacts/NtfsMftArtifactReader.ts:1-10]`

## Technical Concepts & Implementation

### 1. Binary Target Resolution and Natural Language Mapping
To bridge natural language or file path strings supplied by operators/agents to concrete code entities, REA executes target resolution workflows.

Diagram: Natural Language to Code Entity Space - Binary Target Resolution
```mermaid
graph TD
    UserQuery[""AgentNaturalLanguageRequest""] --> CLI[""scripts/rea.mjs""]
    CLI --> Parser[""parseBinaryTarget()""]
    Parser --> Bundle[""resolveAppBundleResourceRoot()""]
    Bundle --> Header[""resolveSessionTarget()""]
    Header --> Target[""BinaryTarget""]

    subgraph "Code Entities"
        CLI["scripts/rea.mjs:1-44"]
        Parser["src/application/BinaryTargetResolver.ts:1-35"]
        Bundle["src/application/AppBundleExecutable.ts:1-30"]
        Header["src/application/binary/BinarySessionOpen.ts:1-45"]
    end
```
Sources: `[src/application/BinaryTargetResolver.ts:1-35]`, `[src/application/AppBundleExecutable.ts:1-30]`, `[src/application/binary/BinarySessionOpen.ts:1-45]`

### 2. Capability Inventory and Tool Classification
REA dynamically constructs capability inventories by evaluating active provider policies against registered tool contracts.

Diagram: Natural Language to Code Entity Space - Capability Inventory Evaluation
```mermaid
graph TD
    CapabilityPolicy[""AvailabilityPolicy""] --> Inventory[""buildCapabilityInventory()""]
    Inventory --> Contracts[""TOOL_CONTRACTS""]
    Contracts --> Server[""createServer()""]
    Server --> MCP[""EvidenceMcpServer""]

    subgraph "Code Entities"
        Inventory["src/application/CapabilityInventory.ts:90-142"]
        Contracts["src/contracts/toolContracts.ts:38-76"]
        Server["src/server/createServer.ts:1-112"]
        MCP["src/server/EvidenceMcpServer.ts:1-50"]
    end
```
Sources: `[src/application/CapabilityInventory.ts:90-142]`, `[src/contracts/toolContracts.ts:38-76]`, `[src/server/createServer.ts:1-112]`, `[src/server/EvidenceMcpServer.ts:1-50]`

## Domain Vocabulary

### Analysis Entities and Procedures
*   **Procedure**: A discrete function or routine identified by analysis providers during native binary parsing. `[src/contracts/toolOutputSchemaGroups.ts:39-41]()`
*   **Xref (Cross-reference)**: A recorded connection between instructions, addresses, or data symbols within a binary layout. `[src/contracts/toolOutputSchemaGroups.ts:36-39]()`
*   **Segment/Section**: Logical subdivisions of binary executables (e.g., text, data, bss) tracked across binary layouts. `[src/contracts/toolOutputSchemaGroups.ts:114-118]()`

### Error Algebra and Validation
*   **AnalysisError**: Structured error representation projected across domain operations for robust client recovery and agent remediation. `[src/domain/analysisErrorBase.ts:162-168]()`
*   **EvidenceIntegrityMismatch**: Validation failure returned when retained evidence references or digests cannot be cryptographically verified against the active session. `[src/domain/analysisErrorProjection.test.ts:140-160]()`

Sources: `[src/contracts/toolOutputSchemaGroups.ts:36-118]`, `[src/domain/analysisErrorBase.ts:162-168]`, `[src/domain/analysisErrorProjection.test.ts:140-160]`