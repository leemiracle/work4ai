<!-- source: DeepWiki mcp.deepwiki.com · repo Fission-AI/OpenSpec · page 8 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/reference/cli.md](docs-lab/reference/cli.md)
- [openspec/specs/cli-version/spec.md](openspec/specs/cli-version/spec.md)
- [src/cli/index.ts](src/cli/index.ts)
- [src/core/completions/command-registry.ts](src/core/completions/command-registry.ts)
- [src/core/version-check.ts](src/core/version-check.ts)
- [test/cli-e2e/basic.test.ts](test/cli-e2e/basic.test.ts)
- [test/core/version-check.test.ts](test/core/version-check.test.ts)

</details>



This page provides a deep dive into OpenSpec's internal architecture, design patterns, and implementation details. It covers the execution model, core subsystems, algorithms, and data structures that power the CLI, workflow engine, AI tool integration, and their interplay.

For detailed workflows and usage, see [OPSX Workflow System](#3). For complete CLI command documentation, see [CLI Reference](#6).

---

## System Layers

OpenSpec is architected as a layered system with well-defined responsibilities at each level. These layers interconnect to support extensible AI tool integration, robust command handling, and semantic specification workflows.

### System Overview Diagram

```mermaid
graph TB
    subgraph "UserInterfaceLayer"
        CLI["src/cli/index.ts"]
        AISkills["AISkills"]
    end
    
    subgraph "CommandLayer"
        CommandHandlers["src/commands/"]
        ExecutionHooks["preAction"]
    end
    
    subgraph "CoreEngineLayer"
        ArtifactGraph["ArtifactGraph"]
        Validator["Validator"]
        DeltaApplication["DeltaApplication"]
    end
    
    subgraph "AdapterLayer"
        Registry["CommandAdapterRegistry"]
    end
    
    subgraph "DataLayer"
        MarkdownParser["MarkdownParser"]
        Schemas["Schemas"]
        FileUtilities["FileUtilities"]
    end
    
    subgraph "ConfigurationLayer"
        GlobalConfig["GlobalConfig"]
        ProjectConfig["ProjectConfig"]
    end
    
    CLI -->|invokes| CommandHandlers
    AISkills -->|providePrompts| CLI
    CommandHandlers -->|hooks| ExecutionHooks
    ExecutionHooks -->|invoke| ArtifactGraph
    ExecutionHooks -->|invoke| Validator
    ExecutionHooks -->|invoke| DeltaApplication
    
    CommandHandlers --> Registry
    Validator --> Schemas
    Validator --> MarkdownParser
    DeltaApplication --> MarkdownParser
    
    ArtifactGraph --> FileUtilities
    CommandHandlers --> FileUtilities
```

For details, see [System Overview](#8.1).

Sources: [src/cli/index.ts:1-51](), [src/core/config.ts:6-10]()

---

## Command Execution Flow

OpenSpec’s CLI uses the Commander.js library to parse commands and options [src/cli/index.ts:1-4]. The architecture includes preAction and postAction hooks for global concerns such as environment variable application, telemetry tracking, and error handling [src/cli/index.ts:43-69].

### Execution Pipeline Sequence

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "src/cli/index.ts"
    participant PreHook as "preAction"
    participant CommandHandler as "CommandHandler"
    participant Telemetry as "Telemetry"
    
    User->>CLI: "enterCommand"
    CLI->>PreHook: "runHooks"
    PreHook->>Telemetry: "trackCommand"
    PreHook->>CommandHandler: "execute"
    CommandHandler->>User: "response"
```

For details, see [Command Execution Flow](#8.2).

Sources: [src/cli/index.ts:43-92](), [src/cli/index.ts:109-123]()

---

## Registry Pattern

OpenSpec maintains a static registry pattern for AI tool command adapters using the `AI_TOOLS` constant and `CommandAdapterRegistry`. This design provides static initialization, lookup, tool ID aliases, and eager loading rationale [src/cli/index.ts:6-8], [src/core/completions/command-registry.ts:1-5].

For details, see [Registry Pattern](#8.3).

Sources: [src/cli/index.ts:6-8](), [src/core/completions/command-registry.ts:1-5]()

---

## Parsing and Conversion

The `MarkdownParser` is responsible for reading and interpreting OpenSpec Markdown files. It builds a hierarchical section tree representing headers and their nested content, handles requirement and scenario extraction, delta parsing, code fence masking, and JSON conversion.

For details, see [Parsing and Conversion](#8.4).

Sources: [src/core/completions/command-registry.ts:85-113]()

---

## Validation System

OpenSpec validation consists of two complementary tiers: schema validation using Zod schemas and business rules validation. It enforces domain-specific constraints and produces validation reports.

For details, see [Validation System](#8.5).

Sources: [src/cli/index.ts:25-29](), [src/core/completions/command-registry.ts:122-161]()

---

## Data Model and Schemas

OpenSpec models specifications, changes, requirements, scenarios, and deltas using Zod schemas to guarantee structural validity across all serialization boundaries.

For details, see [Data Model and Schemas](#8.6).

Sources: [src/core/config.ts:6-8]()

---

## Template System

The template architecture combines skill templates, command templates, and a three-layer instruction assembly pipeline with parity hashes and enrichment.

For details, see [Template System](#8.7).

Sources: [src/core/version-check.ts:1-15]()

---

## File System Operations

OpenSpec includes file system utilities for safe operations, `moveDirectory` fallbacks, recursive copy, atomic writes, line endings, and path containment.

For details, see [File System Operations](#8.8).

Sources: [src/core/version-check.ts:10-13]()

---

## Delta Application Algorithm

During the archival process, OpenSpec applies delta specs back onto main specs using a semantic merge algorithm that respects strict operation order (`RENAMED` → `REMOVED` → `MODIFIED` → `ADDED`), header normalization, and scenario-loss detection.

For details, see [Delta Application Algorithm](#8.9).

Sources: [src/core/version-check.ts:1-12]()

---

## Artifact Graph Engine

The Artifact Graph Engine underpins dynamic workflow progression, dependency resolution, topological sorting, state machine execution, and unlock detection.

For details, see [Artifact Graph Engine](#8.10).

Sources: [src/core/version-check.ts:30-45]()

---

## Interactive Mode System

Handles interactive capability detection, TTY/CI checks, `--no-interactive` handling, prompt components, and graceful degradation.

For details, see [Interactive Mode System](#8.11).

Sources: [src/cli/index.ts:143-145]()

---

## Profile Sync and Drift Detection

Detects mismatches between global configuration and installed artifacts, managing smart updates and drift resolution.

For details, see [Profile Sync and Drift Detection](#8.12).

Sources: [src/cli/index.ts:150-170]()

---

## Telemetry and Version Checking

Manages PostHog telemetry events, opt-out flags (`OPENSPEC_NO_UPDATE_CHECK`, `DO_NOT_TRACK`), first-run notices, JSON suppression, and version checking mechanisms (`checkForCliUpdate`, `getCliInstallInfo`) [src/core/version-check.ts:8-13].

For details, see [Telemetry and Version Checking](#8.13).

Sources: [src/cli/index.ts:156-176](), [src/core/version-check.ts:1-110]()

---

## Bridging Natural Language to Code Entity Spaces

### Diagram: AI Tool Integration and Command Adapters

```mermaid
graph LR
    NL["NaturalLanguageSpace"]
    CLI["src/cli/index.ts"]
    Registry["CommandAdapterRegistry"]
    AI_TOOLS["AI_TOOLS"]
    Adapter["ToolCommandAdapter"]

    NL --> CLI
    CLI --> Registry
    Registry --> AI_TOOLS
    Registry --> Adapter
```

Sources: [src/cli/index.ts:1-10](), [src/core/config.ts:6-12]()

### Diagram: Spec Parsing to Validation Flow

```mermaid
graph TB
    InputMD["InputMarkdown"]
    MarkdownParser["MarkdownParser"]
    JSONModel["JSONDataModel"]
    ZodSchemas["ZodSchemas"]
    Validator["Validator"]

    InputMD --> MarkdownParser
    MarkdownParser --> JSONModel
    JSONModel --> ZodSchemas
    ZodSchemas --> Validator
```

Sources: [src/core/completions/command-registry.ts:85-161]()

---

### Child Pages

- [System Overview](#8.1)
- [Command Execution Flow](#8.2)
- [Registry Pattern](#8.3)
- [Parsing and Conversion](#8.4)
- [Validation System](#8.5)
- [Data Model and Schemas](#8.6)
- [Template System](#8.7)
- [File System Operations](#8.8)
- [Delta Application Algorithm](#8.9)
- [Artifact Graph Engine](#8.10)
- [Interactive Mode System](#8.11)
- [Profile Sync and Drift Detection](#8.12)
- [Telemetry and Version Checking](#8.13)

---

# Summary

OpenSpec's internal architecture is designed for extensible AI integration, reliable specification parsing and validation, and robust incremental workflows. The CLI leverages Commander.js with global hooks for environment setup and telemetry. A registry pattern centralizes AI tool adapters. An artifact graph engine manages workflow state. Semantic merge delta algorithms keep specs consistent, all supported by strong schema-driven validation and resilient file system operations.

Sources: [src/cli/index.ts:1-179](), [docs-lab/reference/cli.md:1-172](), [src/core/completions/command-registry.ts:1-235](), [src/core/version-check.ts:1-100]()

---

