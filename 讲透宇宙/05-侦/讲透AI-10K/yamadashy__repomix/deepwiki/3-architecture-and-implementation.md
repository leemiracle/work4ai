<!-- source: DeepWiki mcp.deepwiki.com · repo yamadashy/repomix · page 3 Architecture and Implementation · fetched 2026-11-19 -->

# Architecture and Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/metrics/calculateMetrics.ts](src/core/metrics/calculateMetrics.ts)
- [src/core/output/outputGeneratorTypes.ts](src/core/output/outputGeneratorTypes.ts)
- [src/core/packager.ts](src/core/packager.ts)
- [tests/core/metrics/calculateMetrics.test.ts](tests/core/metrics/calculateMetrics.test.ts)
- [tests/core/metrics/diffTokenCount.test.ts](tests/core/metrics/diffTokenCount.test.ts)
- [tests/core/output/diffsInOutput.test.ts](tests/core/output/diffsInOutput.test.ts)
- [tests/core/output/outputGenerateDiffs.test.ts](tests/core/output/outputGenerateDiffs.test.ts)
- [tests/core/packager.test.ts](tests/core/packager.test.ts)
- [tests/core/packager/diffsFunctionality.test.ts](tests/core/packager/diffsFunctionality.test.ts)
- [tests/integration-tests/packager.test.ts](tests/integration-tests/packager.test.ts)

</details>



This page provides a high-level overview of Repomix's internal architecture, design patterns, and core subsystems. Repomix is structured as a modular TypeScript engine designed to discover, process, validate, and package codebases into AI-friendly representations.

For detailed technical dives into individual components, refer to the child pages linked throughout this document.

For information about command-line usage, see [Command Line Interface](#2.1). For web platform details, see [Website Platform](#4).

Sources: [src/core/packager.ts:42-63](), [src/core/packager.ts:76-83]()

## Core Architecture Overview

Repomix centers around a main orchestrator function (`pack`) defined at [src/core/packager.ts:76-83]() that coordinates multiple specialized subsystems through a dependency injection pattern [src/core/packager.ts:42-63](). The system processes repositories through a sequential pipeline with parallel worker-based execution for CPU-intensive tasks.

Title: "Repomix System Architecture"
```mermaid
graph TB
    subgraph "Entry Point"
        [PackFunction]:::code --> ["pack()<br/>src/core/packager.ts"]
    end

    subgraph "Pipeline Stages"
        [Search]:::code --> ["searchFiles()<br/>src/core/packager.ts"]
        [Collect]:::code --> ["collectFiles()<br/>src/core/packager.ts"]
        [Validate]:::code --> ["validateFileSafety()<br/>src/core/packager.ts"]
        [Process]:::code --> ["processFiles()<br/>src/core/packager.ts"]
        [Output]:::code --> ["produceOutput()<br/>src/core/packager.ts"]
        [Metrics]:::code --> ["calculateMetrics()<br/>src/core/metrics/calculateMetrics.ts"]
    end

    subgraph "Parallel Execution Infrastructure"
        [TinypoolMgr]:::code --> ["initTaskRunner()<br/>src/shared/processConcurrency.js"]
        [FileWorker]:::code --> ["fileProcessWorker.js"]
        [SecurityWorker]:::code --> ["securityCheckWorker.js"]
        [MetricsWorker]:::code --> ["calculateMetricsWorker.js"]
    end

    subgraph "Support Systems"
        [Git]:::code --> ["Git Integration<br/>src/core/git/"]
        [Config]:::code --> ["Configuration<br/>src/config/"]
        [TokenCounter]:::code --> ["TokenCounter<br/>src/core/metrics/TokenCounter.js"]
        [SkillGen]:::code --> ["Agent Skills<br/>src/core/skill/packSkill.js"]
    end

    [PackFunction] --> [Search]
    [Search] --> [Collect]
    [Collect] --> [Git]
    [Git] --> [Validate]
    [Validate] --> [Process]
    [Process] --> [Output]
    [Output] --> [Metrics]

    [Process] --> [TinypoolMgr]
    [Validate] --> [TinypoolMgr]
    [Metrics] --> [TinypoolMgr]

    [TinypoolMgr] --> [FileWorker]
    [TinypoolMgr] --> [SecurityWorker]
    [TinypoolMgr] --> [MetricsWorker]

    [Config] --> [PackFunction]
    [Git] --> [PackFunction]
    [TokenCounter] --> [Metrics]
    [SkillGen] --> [PackFunction]

    classDef code font-family:monospace,font-weight:bold;
```

Sources: [src/core/packager.ts:42-83](), [src/shared/processConcurrency.js]()

## Subsystem Architecture and Code Mapping

To bridge natural language concepts to concrete codebase entities, the following diagram illustrates how high-level architectural responsibilities map directly to module paths and primary functions in the repository.

Title: "Subsystem Code Entity Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        [CoreOrchestration]
        [FileOperations]
        [WorkerConcurrency]
        [SecurityScanning]
        [TokenCounting]
        [GitOperations]
        [OutputGeneration]
    end

    subgraph "CodeEntitySpace"
        [pack]:::code --> ["src/core/packager.ts"]
        [searchFiles]:::code --> ["src/core/packager.ts"]
        [initTaskRunner]:::code --> ["src/shared/processConcurrency.js"]
        [validateFileSafety]:::code --> ["src/core/packager.ts"]
        [TokenCounter]:::code --> ["src/core/metrics/TokenCounter.js"]
        [getGitDiffs]:::code --> ["src/core/packager.ts"]
        [produceOutput]:::code --> ["src/core/packager.ts"]
    end

    [CoreOrchestration] --> [pack]
    [FileOperations] --> [searchFiles]
    [WorkerConcurrency] --> [initTaskRunner]
    [SecurityScanning] --> [validateFileSafety]
    [TokenCounting] --> [TokenCounter]
    [GitOperations] --> [getGitDiffs]
    [OutputGeneration] --> [produceOutput]

    classDef code font-family:monospace,font-weight:bold;
```

Sources: [src/core/packager.ts:1-63](), [src/core/packager.ts:76-83](), [src/shared/processConcurrency.js]()

## Core Subsystems and Child Pages

Repomix functionality is organized into specialized subsystems, each detailed in its respective child page:

### 3.1 Core Packager System
The core packager coordinates the execution lifecycle via the `pack()` function [src/core/packager.ts:76-83](). It manages dependency injection through `defaultDeps` [src/core/packager.ts:42-63]() and builds the final `PackResult` structure [src/core/packager.ts:25-40](). For details, see [Core Packager System](#3.1).

Sources: [src/core/packager.ts:25-83]()

### 3.2 File System and Search Operations
Handles directory traversal, glob pattern matching, `.gitignore` parsing, permission checking, and file reading. The `searchFiles` function [src/core/packager.ts:11-11]() is a key entry point for discovering files. For details, see [File System and Search Operations](#3.2).

Sources: [src/core/packager.ts:11-11](), [src/core/packager.ts:103-143]()

### 3.3 Worker-Based Processing Pipeline
Manages worker threads using `Tinypool` via `initTaskRunner` [src/shared/processConcurrency.js]() for parallel file processing, security checks, and metrics calculation. The `createMetricsTaskRunner` function [src/core/metrics/calculateMetrics.ts:79-99]() specifically initializes workers for token counting. For details, see [Worker-Based Processing Pipeline](#3.3).

Sources: [src/shared/processConcurrency.js](), [src/core/metrics/calculateMetrics.ts:79-99]()

### 3.4 Output Generation and Formatting
Responsible for assembling `OutputGeneratorContext` [src/core/output/outputGeneratorTypes.ts:6-14]() and `RenderContext` [src/core/output/outputGeneratorTypes.ts:16-38]() to produce final outputs using Handlebars templates or parsable serializers. The `produceOutput` function [src/core/packager.ts:19-19]() orchestrates this phase. For details, see [Output Generation and Formatting](#3.4).

Sources: [src/core/packager.ts:19-19](), [src/core/output/outputGeneratorTypes.ts:6-38]()

### 3.5 Security and Validation Systems
Integrates Secretlint to scan files and diffs for secrets, validating file safety via `validateFileSafety` [src/core/packager.ts:22-22]() prior to output generation. For details, see [Security and Validation Systems](#3.5).

Sources: [src/core/packager.ts:22-22]()

### 3.6 Git Integration
Extracts Git diffs via `getGitDiffs` [src/core/packager.ts:14-14]() and logs via `getGitLogs` [src/core/packager.ts:15-15](), enabling change-based file sorting and repository metadata inclusion. These results are passed to the `PackResult` [src/core/packager.ts:34-35]() and output contexts. For details, see [Git Integration](#3.6).

Sources: [src/core/packager.ts:14-15](), [src/core/packager.ts:34-35]()

### 3.7 Configuration Loading and Merging
Discovers and loads configuration files using `loadFileConfig`, `jiti` for TypeScript/JavaScript support, JSON5 parsing, schema validation, and priority merging via `mergeConfigs`. For details, see [Configuration Loading and Merging](#3.7).

Sources: [src/config/configSchema.js]()

### 3.8 Code Compression with Tree-sitter
Integrates Tree-sitter to parse source files, extract code signatures, and significantly reduce token counts while preserving code structure. This is part of the file processing worker workflow. For details, see [Code Compression with Tree-sitter](#3.8).

Sources: [src/core/packager.ts:9-10]()

### 3.9 Token Counting and Metrics
Leverages `tiktoken` via `TokenCounter`, alongside persistent caching and fast-path output estimation to calculate accurate token metrics. The `calculateMetrics` function [src/core/metrics/calculateMetrics.ts:149-157]() orchestrates this, including loading and saving the token cache [src/core/packager.ts:17-17](). For details, see [Token Counting and Metrics](#3.9).

Sources: [src/core/packager.ts:17-17](), [src/core/metrics/calculateMetrics.ts:149-157]()

### 3.10 Agent Skills System
Automates the generation of Claude Agent Skills directories (`packSkill` [src/core/packager.ts:59-62]()), detecting tech stacks and generating structured documentation. For details, see [Agent Skills System](#3.10).

Sources: [src/core/packager.ts:59-62]()

### 3.11 Sandbox Mode and Trust Model
Enforces confinement models (`confineToBaseDir` [src/core/packager.ts:73-73]()), remote configuration trust verification, and display sanitization for secure execution. This option is passed to `searchFiles` [src/core/packager.ts:107-107](). For details, see [Sandbox Mode and Trust Model](#3.11).

Sources: [src/core/packager.ts:70-74](), [src/core/packager.ts:107-107]()

---

