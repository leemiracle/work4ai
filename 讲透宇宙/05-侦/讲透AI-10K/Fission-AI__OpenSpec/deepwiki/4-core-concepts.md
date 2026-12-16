<!-- source: DeepWiki mcp.deepwiki.com · repo Fission-AI/OpenSpec · page 4 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/reference/configuration/change-metadata.md](docs-lab/reference/configuration/change-metadata.md)
- [docs/concepts.md](docs/concepts.md)
- [src/utils/change-metadata.ts](src/utils/change-metadata.ts)
- [src/utils/change-utils.ts](src/utils/change-utils.ts)
- [src/utils/index.ts](src/utils/index.ts)
- [test/core/validation.unknown-metadata-keys.test.ts](test/core/validation.unknown-metadata-keys.test.ts)
- [test/utils/change-metadata.test.ts](test/utils/change-metadata.test.ts)
- [test/utils/change-utils.test.ts](test/utils/change-utils.test.ts)

</details>



This document covers the fundamental data structures, file formats, and processes that form the foundation of OpenSpec. It explains directory conventions, document formats, lifecycle states, and architectural patterns.

For practical usage patterns, see [OPSX Workflow System](#3). For AI tool integration details, see [AI Tool Integration](#5). For validation rules and schemas, see [Architecture](#8).

---

## 4.1 Directory Structure

OpenSpec organizes all project artifacts under a single `openspec/` directory at the repository root [docs/concepts.md:31-44](). It cleanly separates system specifications (`specs/`) from proposed changes (`changes/`), enabling non-conflicting parallel workflows [docs/concepts.md:28-51](). Custom workflows are optionally supported via `schemas/`, and project settings are governed by `config.yaml` [schemas/spec-driven/schema.yaml:1-4]().

For details, see [Directory Structure](#4.1).

Sources: [docs/concepts.md:31-44](), [schemas/spec-driven/schema.yaml:1-4]()

---

## 4.2 Specification Format

Specifications define system behavior using structured requirements and scenarios rather than implementation plans [docs/concepts.md:52-78](). Each `spec.md` file contains a `## Purpose` section and a `## Requirements` section featuring normative statements (using `SHALL` or `MUST`) accompanied by executable scenarios (`#### Scenario:`) [docs/concepts.md:80-121]().

For details, see [Specification Format](#4.2).

Sources: [docs/concepts.md:52-121](), [test/core/validation.test.ts:198-207]()

---

## 4.3 Change Proposal Format

Changes are developed inside isolated directories under `openspec/changes/<change-name>/` [docs-lab/reference/schemas/spec-driven/index.md:33-46](). They encapsulate change metadata (`.openspec.yaml`), motivational intent (`proposal.md`), delta specifications (`specs/`), technical design (`design.md`), and an implementation checklist (`tasks.md`) [docs-lab/reference/schemas/spec-driven/index.md:7-17](). Metadata fields are strictly parsed via `ChangeMetadataSchema` [src/utils/change-metadata.ts:4-8]() and validated via `writeChangeMetadata` [src/utils/change-metadata.ts:145-176]().

For details, see [Change Proposal Format](#4.3).

Sources: [docs-lab/reference/schemas/spec-driven/index.md:7-46](), [src/utils/change-metadata.ts:4-8](), [src/utils/change-metadata.ts:145-176]()

---

## 4.4 Change Lifecycle

The change lifecycle tracks a proposal from initial scaffolding (`/opsx:new`) through incremental planning (`/opsx:continue`, `/opsx:ff`), task implementation (`/opsx:apply`), validation, and final archival into `changes/archive/` [docs-lab/reference/schemas/spec-driven/index.md:20-27]().

Title: Change Lifecycle State Machine
```mermaid
stateDiagram-v2
    [*] --> Created: "/opsx:new"
    Created --> Planning: "/opsx:continue or /opsx:ff"
    Planning --> Implementing: "/opsx:apply"
    Implementing --> ReadyForArchive: "Validation passes"
    ReadyForArchive --> Archived: "/opsx:archive"
    Archived --> [*]
```
*Sources: [docs-lab/reference/schemas/spec-driven/index.md:20-27](), [docs/concepts.md:173-176]()*

For details, see [Change Lifecycle](#4.4).

Sources: [docs-lab/reference/schemas/spec-driven/index.md:20-27](), [docs/concepts.md:173-176]()

---

## 4.5 Delta Operations

Delta specifications capture modifications to existing behaviors using specific delta sections (`ADDED`, `MODIFIED`, `REMOVED`, `RENAMED`) [docs-lab/reference/schemas/spec-driven/index.md:138-144](). During archival, these deltas are applied in a strict deterministic order (`RENAMED` $\rightarrow$ `REMOVED` $\rightarrow$ `MODIFIED` $\rightarrow$ `ADDED`) to ensure consistency [src/core/parsers/markdown-parser.ts:204-211]().

For details, see [Delta Operations](#4.5).

Sources: [docs-lab/reference/schemas/spec-driven/index.md:138-144](), [src/core/parsers/markdown-parser.ts:204-211]()

---

## 4.6 Schema-Driven Workflows

Workflows are governed by declarative schema definitions (`schema.yaml`) that specify required artifacts, generation patterns, and agent instructions [schemas/spec-driven/schema.yaml:1-11](). Schemas establish a flexible framework where custom artifacts and validation rules can be plugged in seamlessly, verified via `validateSchemaName` [src/utils/change-metadata.ts:119-130]().

For details, see [Schema-Driven Workflows](#4.6).

Sources: [schemas/spec-driven/schema.yaml:1-11](), [src/utils/change-metadata.ts:119-130]()

---

## 4.7 Task Progress Tracking

Implementation tracking relies on `tasks.md`, which contains markdown checkboxes parsed by the engine to compute completion ratios (`- [ ]` vs `- [x]`) [schemas/spec-driven/index.md:15-16](). Archiving checks require all task items to be marked complete [schemas/spec-driven/index.md:15-16]().

For details, see [Task Progress Tracking](#4.7).

Sources: [schemas/spec-driven/index.md:15-16]()

---

## 4.8 Artifact Graph System

OpenSpec coordinates artifact readiness and dependencies via an artifact graph engine [docs/customization.md:163-178](). It manages state machines, topological sorting, and dependency resolution to determine which planning or implementation artifacts are ready for generation [docs/customization.md:163-178]().

For details, see [Artifact Graph System](#4.8).

Sources: [docs/customization.md:163-178]()

---

## Linking Natural Language to Code Entities

### 1. Mapping Change Proposals to Files and Artifacts

Title: Natural Language to Code Entity Space - Change Proposals
```mermaid
graph LR
    subgraph "Natural Language Space"
        ChangeName["\"Change: 'add-user-auth'\""]
        ProposalText["\"proposal.md: Why and What Changes\""]
        SpecDeltaContent["\"Delta specs: ADDED Authentication Requirements\""]
        TaskList["\"tasks.md: Implementation checklist\""]
    end

    subgraph "Code Entity Space"
        ChangeDir["\"openspec/changes/add-user-auth/\""]
        ProposalFile["\"proposal.md\""]
        SpecsDir["\"specs/\""]
        DeltaSpecFile["\"specs/user-auth/spec.md\""]
        TasksFile["\"tasks.md\""]
    end

    ChangeName --> ChangeDir
    ChangeDir --> ProposalFile
    ChangeDir --> SpecsDir
    SpecsDir --> DeltaSpecFile
    ChangeDir --> TasksFile
    ProposalText --> ProposalFile
    SpecDeltaContent --> DeltaSpecFile
    TaskList --> TasksFile
```
*Sources: [docs-lab/reference/schemas/spec-driven/index.md:33-46](), [src/core/parsers/change-parser.ts:49-51]()*

### 2. Mapping Main Specs to Domain Behaviors

Title: Natural Language to Code Entity Space - Main Specs
```mermaid
graph LR
    subgraph "Natural Language Space"
        SystemBehavior["\"System behavior domains\""]
        AuthBehavior["\"Authentication Domain\""]
        PaymentsBehavior["\"Payments Domain\""]
    end

    subgraph "Code Entity Space"
        SpecsRoot["\"openspec/specs/\""]
        AuthSpecDir["\"auth/\""]
        AuthSpecFile["\"spec.md\""]
        PaymentsSpecDir["\"payments/\""]
        PaymentsSpecFile["\"spec.md\""]
    end

    SystemBehavior --> AuthBehavior --> AuthSpecDir --> AuthSpecFile
    SystemBehavior --> PaymentsBehavior --> PaymentsSpecDir --> PaymentsSpecFile
    SpecsRoot --> AuthSpecDir
    SpecsRoot --> PaymentsSpecDir
```
*Sources: [docs/concepts.md:58-68](), [schemas/spec-driven/schema.yaml:16-18]()*

---

# Child Documentation Links

For deep dives, follow these child pages:

- [Directory Structure](#4.1) — Standard `openspec/` layout: `specs/`, `changes/`, `changes/archive/`, `schemas/`, `config.yaml`
- [Specification Format](#4.2) — Spec file format: overview, requirements, scenarios, validation
- [Change Proposal Format](#4.3) — Change folder structure and artifact composition
- [Change Lifecycle](#4.4) — Stepwise states from creation to archival
- [Delta Operations](#4.5) — ADDED/MODIFIED/REMOVED/RENAMED sections and merging
- [Schema-Driven Workflows](#4.6) — How `schema.yaml` defines workflows and artifacts
- [Task Progress Tracking](#4.7) — Parsing `tasks.md` checkboxes and completion tracking
- [Artifact Graph System](#4.8) — Dependency graph engine, state machine, and readiness logic

---

## Sources

- [docs/concepts.md:28-121]()
- [schemas/spec-driven/schema.yaml:1-11]()
- [docs-lab/reference/schemas/spec-driven/index.md:7-46]()
- [src/core/parsers/markdown-parser.ts:204-211]()
- [src/core/parsers/change-parser.ts:49-51]()
- [src/utils/change-metadata.ts:4-8]()
- [src/utils/change-metadata.ts:119-176]()
- [test/core/validation.test.ts:198-207]()
- [docs/customization.md:163-178]()

---

