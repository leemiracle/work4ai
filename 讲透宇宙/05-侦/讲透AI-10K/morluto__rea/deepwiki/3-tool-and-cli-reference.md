<!-- source: DeepWiki mcp.deepwiki.com · repo morluto/rea · page 3 Tool and CLI Reference · fetched 2026-11-19 -->

# Tool and CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/application/CallPathTracing.ts](src/application/CallPathTracing.ts)
- [src/application/EnhancedTools.ts](src/application/EnhancedTools.ts)
- [src/cli/analysisSelector.ts](src/cli/analysisSelector.ts)
- [src/cli/coreAnalysisCommands.ts](src/cli/coreAnalysisCommands.ts)
- [src/cli/coreBinaryCommands.ts](src/cli/coreBinaryCommands.ts)
- [src/cli/coreNativeCommands.ts](src/cli/coreNativeCommands.ts)
- [src/cli/electronCommands.ts](src/cli/electronCommands.ts)
- [src/cli/javascriptApplicationAnalysis.ts](src/cli/javascriptApplicationAnalysis.ts)
- [src/cli/utilityCommands.ts](src/cli/utilityCommands.ts)
- [src/contracts/enhancedInputs.ts](src/contracts/enhancedInputs.ts)
- [src/contracts/enhancedToolContracts.ts](src/contracts/enhancedToolContracts.ts)
- [src/contracts/sessionToolContracts.ts](src/contracts/sessionToolContracts.ts)
- [src/contracts/toolOutputSchemaGroups.ts](src/contracts/toolOutputSchemaGroups.ts)
- [src/domain/analysisView/batchDecompileView.ts](src/domain/analysisView/batchDecompileView.ts)
- [src/domain/evidenceCompletionLedger.test.ts](src/domain/evidenceCompletionLedger.test.ts)
- [src/domain/native/batchDecompile.ts](src/domain/native/batchDecompile.ts)
- [src/server/ToolResultDelivery.ts](src/server/ToolResultDelivery.ts)
- [tests/boundary/cli/analysisSelectorCli.test.ts](tests/boundary/cli/analysisSelectorCli.test.ts)
- [tests/boundary/cli/analyzeAppBundlePathCli.test.ts](tests/boundary/cli/analyzeAppBundlePathCli.test.ts)
- [tests/boundary/cli/cliInputSchemaRequired.test.ts](tests/boundary/cli/cliInputSchemaRequired.test.ts)
- [tests/boundary/cli/cliJavaScriptResourceClose.test.ts](tests/boundary/cli/cliJavaScriptResourceClose.test.ts)
- [tests/boundary/cli/cliOptionAliases.test.ts](tests/boundary/cli/cliOptionAliases.test.ts)
- [tests/boundary/cli/electronCli.test.ts](tests/boundary/cli/electronCli.test.ts)
- [tests/boundary/cli/javascriptApplicationPathAdmission.test.ts](tests/boundary/cli/javascriptApplicationPathAdmission.test.ts)
- [tests/boundary/cli/referenceSourceSummary.test.ts](tests/boundary/cli/referenceSourceSummary.test.ts)
- [tests/boundary/javascript/javascriptSelectedPathEvidence.test.ts](tests/boundary/javascript/javascriptSelectedPathEvidence.test.ts)
- [tests/boundary/mcp/artifactMcp.inlineInventory.test.ts](tests/boundary/mcp/artifactMcp.inlineInventory.test.ts)
- [tests/boundary/mcp/batchDecompileViewsMcp.test.ts](tests/boundary/mcp/batchDecompileViewsMcp.test.ts)
- [tests/boundary/mcp/enhancedTools.03-returns-typed-graph-failures-and.test.ts](tests/boundary/mcp/enhancedTools.03-returns-typed-graph-failures-and.test.ts)
- [tests/boundary/mcp/enhancedTools.04-uses-complete-inventories-inline.test.ts](tests/boundary/mcp/enhancedTools.04-uses-complete-inventories-inline.test.ts)
- [tests/boundary/mcp/enhancedTools.06-rejects-incomplete-function-dossiers-at.test.ts](tests/boundary/mcp/enhancedTools.06-rejects-incomplete-function-dossiers-at.test.ts)
- [tests/boundary/mcp/enhancedTools.callPathsAndBatches.test.ts](tests/boundary/mcp/enhancedTools.callPathsAndBatches.test.ts)
- [tests/boundary/mcp/enhancedTools.inputValidation.test.ts](tests/boundary/mcp/enhancedTools.inputValidation.test.ts)
- [tests/boundary/mcp/enhancedToolsHarness.ts](tests/boundary/mcp/enhancedToolsHarness.ts)
- [tests/boundary/mcp/ghidraRoutingMcp.test.ts](tests/boundary/mcp/ghidraRoutingMcp.test.ts)
- [tests/boundary/mcp/officialTools.test.ts](tests/boundary/mcp/officialTools.test.ts)
- [tests/boundary/providers/kuna/kunaBatchDecompileMcp.test.ts](tests/boundary/providers/kuna/kunaBatchDecompileMcp.test.ts)
- [tests/composition/callPathGraphOracle.test.ts](tests/composition/callPathGraphOracle.test.ts)

</details>



REA provides a comprehensive collection of tools and CLI commands designed to analyze native binaries, managed assemblies, JavaScript and Electron applications, browsers, Android packages, and firmware [docs/cli.md:1-120](). This page provides a high-level overview of the tool and CLI command surface organized by operational family (`direct`, `enhanced`, `native`, `artifact`, `managed`, `firmware`, `android`, `browser`, `electron`, `javascript-runtime`, `application`, `session`), linking to detailed child pages where appropriate.

### Tool Architecture and Contract Mapping

All tools in REA are formally defined using a `ToolContract` inventory [src/contracts/toolContracts.ts:48-94]() that governs tool identity, effects, annotations, and input/output schema groups [src/contracts/toolContracts.ts:97-112]().

#### Diagram: Natural Language to Code Entity Bridge for Tool Execution
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentIntent: \"Decompile function main\""]
    end

    subgraph "CodeEntitySpace"
        B["ToolName: \"procedure_pseudo_code\""]
        C["ToolContract: src/contracts/toolContracts.ts"]
        D["EnhancedTools: src/application/EnhancedTools.ts"]
        E["AnalysisOperationPort: src/application/AnalysisProvider.ts"]
    end

    subgraph "ProviderLayer"
        F["AnalysisExecution"]
        G["HopperProvider / GhidraProvider"]
    end

    A -- "MCP Tool Call" --> B
    B --> C
    C --> D
    D -- "executeValidated" --> E
    E -- "Provider Bridge" --> F
    F --> G
```
Sources: [src/contracts/toolContracts.ts:48-112](), [src/application/EnhancedTools.ts:119-127](), [src/server/createServer.ts:1-112]()

---

### Tool Families Overview

REA's tool capabilities are organized across twelve core operational families, mapping high-level investigation goals down to concrete domain providers and contract definitions [src/contracts/toolContracts.ts:48-94]():

1. **Direct / Official Proxy Tools**: Direct bridge tools operating on individual procedures, symbols, and memory addresses. For details, see [Official Proxy Tools](#3.1).
2. **Enhanced Workflow Tools**: Composed workflows combining multiple direct steps, such as multi-step call analysis and path tracing [src/contracts/toolContracts.ts:38-51](). For details, see [Enhanced Workflow Tools](#3.2).
3. **Native Tools**: Specialized native binary analysis commands including Mach-O inspection, Swift/ObjC metadata, and native value/UI traces [src/contracts/toolContracts.ts:18-18]().
4. **Artifact Tools**: Inspection and extraction utilities for ZIP, ASAR, DMG, and directory archive structures [src/contracts/toolContracts.ts:19-19]().
5. **Managed Tools (.NET)**: PE/CLI metadata inspection, member enumeration, CIL decoding, and managed-native boundary verification [src/contracts/toolContracts.ts:20-28]().
6. **Firmware Tools**: Binwalk and unblob integration for inspecting and extracting firmware regions [src/contracts/toolContracts.ts:21-77]().
7. **Android Tools**: APK package structure, class/method discovery, and resource decoding [src/contracts/toolContracts.ts:22-27]().
8. **Browser Tools**: CDP connection management, target sessions, page capture, and storage fingerprints [src/contracts/toolContracts.ts:29-29]().
9. **Electron Tools**: Electron app inspection, fuse reporting, and scenario hooks [src/contracts/toolContracts.ts:30-30]().
10. **JavaScript Runtime Tools**: Runtime target listing and inspection [src/contracts/toolContracts.ts:31-31]().
11. **Application Tools**: Higher-level application graphing, feature tracing, version comparison, and source-to-bundle reconciliation [src/contracts/toolContracts.ts:32-34]().
12. **Session and Evidence Tools**: Session lifecycle management (`open_binary`, `close_binary`), evidence ledgers, and comparison utilities. For details, see [Session and Evidence Tools](#3.3).

Sources: [docs/cli.md:1-160](), [src/contracts/toolContracts.ts:48-94](), [src/cliCommandNames.ts:1-157]()

---

### Official Proxy Tools

Official proxy tools serve as direct bridges to underlying static analysis providers (such as Hopper and Ghidra), exposing primitive queries like `address_name`, procedure pseudo-code and assembly extraction, listing strings, segments, xrefs, reading raw bytes, setting comments, and managing bookmarks [docs/mcp-contracts.md:14-61]().

For deep technical details, input schemas, and error projection regarding direct proxy operations, see [Official Proxy Tools](#3.1).

Sources: [docs/mcp-contracts.md:14-61](), [src/contracts/toolContracts.ts:37-51]()

---

### Enhanced Workflow Tools

Enhanced workflow tools provide higher-level compositions that chain multiple primitive queries into structured analytical outputs. These include `analyze_function`, binary overviews, batch decompilation, call graph generation, call path tracing, and native value or UI tracing [src/contracts/toolContracts.ts:38-51]().

For detailed coverage of composed workflows, budgeting, and pagination rules, see [Enhanced Workflow Tools](#3.2).

Sources: [docs/mcp-contracts.md:29-40](), [src/contracts/toolContracts.ts:38-51]()

---

### Session and Evidence Tools

Session and evidence commands manage the lifecycle of analysis sessions (`open_binary`, `close_binary`), maintain unknown registries, handle evidence ledgers, and support importing, exporting, and comparing complete evidence bundles [docs/cli.md:3-40]().

For details on session states, unknown tracking, and evidence bundle synchronization, see [Session and Evidence Tools](#3.3).

Sources: [docs/cli.md:3-40](), [src/contracts/toolContracts.ts:38-89]()

---

### CLI Command Surface and Execution Flow

The REA CLI (`scripts/rea.mjs`) serves as an independent execution path that shares application workflows and evidence contracts with the MCP server [docs/cli.md:3-6](). Commands are registered per domain (`core analysis`, `utility`, `artifact`, `managed`, `firmware`, `browser`, `electron`, `android`, `application`, `setup`, `evidence`) and process inputs through explicit CLI argument validation and result projection [src/cliCommandNames.ts:1-157]().

#### Diagram: Natural Language Space to Code Entity Space for CLI Dispatch
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserCommand: \"rea search-bytes --pattern ...\""]
    end

    subgraph "CodeEntitySpace"
        B["DispatcherScript: scripts/rea.mjs"]
        C["CliCommandName: CLI_COMMANDS.searchBytes"]
        D["CommandRegistration: registerCoreNativeCommands"]
        E["DirectAnalysis: runDirectAnalysis"]
        F["ResultProjection: projectCliAnalysisResult"]
    end

    A -- "Shell Execution" --> B
    B -- "Invoke" --> C
    C --> D
    D -- "Execute" --> E
    E -- "Project Output" --> F
```
Sources: [docs/cli.md:3-120](), [src/cli/coreNativeCommands.ts:48-123](), [src/cliCommandNames.ts:1-157]()

For details on command registration across domains, JSON input conventions, and error/status projection, see [CLI Command Surface](#3.4).

Sources: [docs/cli.md:1-160](), [src/cliCommandNames.ts:1-157]()

---

