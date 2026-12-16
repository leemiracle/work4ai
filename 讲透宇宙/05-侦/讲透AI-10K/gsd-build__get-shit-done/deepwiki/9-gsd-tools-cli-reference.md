<!-- source: DeepWiki mcp.deepwiki.com · repo gsd-build/get-shit-done · page 9 gsd-tools CLI Reference · fetched 2026-11-19 -->

# gsd-tools CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/gentle-birds-caper.md](.changeset/gentle-birds-caper.md)
- [.changeset/kind-foxes-click.md](.changeset/kind-foxes-click.md)
- [commands/gsd/stats.md](commands/gsd/stats.md)
- [docs/CLI-TOOLS.md](docs/CLI-TOOLS.md)
- [docs/adr/0001-dispatch-policy-module.md](docs/adr/0001-dispatch-policy-module.md)
- [get-shit-done/bin/gsd-tools.cjs](get-shit-done/bin/gsd-tools.cjs)
- [get-shit-done/bin/lib/commands.cjs](get-shit-done/bin/lib/commands.cjs)
- [get-shit-done/bin/lib/core.cjs](get-shit-done/bin/lib/core.cjs)
- [get-shit-done/bin/lib/init.cjs](get-shit-done/bin/lib/init.cjs)
- [get-shit-done/bin/lib/phase.cjs](get-shit-done/bin/lib/phase.cjs)
- [get-shit-done/bin/lib/roadmap.cjs](get-shit-done/bin/lib/roadmap.cjs)
- [get-shit-done/bin/lib/state.cjs](get-shit-done/bin/lib/state.cjs)
- [get-shit-done/bin/lib/verify.cjs](get-shit-done/bin/lib/verify.cjs)
- [get-shit-done/workflows/stats.md](get-shit-done/workflows/stats.md)
- [sdk/src/query/QUERY-HANDLERS.md](sdk/src/query/QUERY-HANDLERS.md)
- [sdk/src/query/commit.test.ts](sdk/src/query/commit.test.ts)
- [sdk/src/query/commit.ts](sdk/src/query/commit.ts)
- [tests/commands.test.cjs](tests/commands.test.cjs)
- [tests/core.test.cjs](tests/core.test.cjs)
- [tests/init.test.cjs](tests/init.test.cjs)
- [tests/phase.test.cjs](tests/phase.test.cjs)
- [tests/state.test.cjs](tests/state.test.cjs)

</details>



`gsd-tools.cjs` is the centralized CLI utility that provides programmatic interfaces for GSD workflow operations. It replaces repetitive inline bash patterns across ~50 GSD command, workflow, and agent files with a unified set of atomic operations and compound initializers. This tool is invoked by workflows and agents to perform state management, phase operations, verification, template filling, and other low-level operations. [get-shit-done/bin/gsd-tools.cjs:1-11]()

For command-line user interfaces, see [Command Reference](#4). For workflow implementation details, see [Workflows Deep Dive](#5). For agent implementation details, see [Agent Reference](#6).

**Scope**: This section documents the `gsd-tools.cjs` CLI utility and its programmatic command API, including all atomic commands, compound initializers, output formats, and module organization.

---

## Architecture Overview

`gsd-tools.cjs` follows a command router pattern that dispatches to specialized modules in the `lib/` directory. Each module encapsulates a domain of operations (state, phase, roadmap, verification, etc.) and exposes command handler functions. [get-shit-done/bin/gsd-tools.cjs:142-145]()

### CLI Router Architecture

The diagram below illustrates how the CLI entry point routes natural language-like commands to specific code entities within the `lib/` directory.

**CLI Command Routing**
```mermaid
graph TB
    Entry["gsd-tools.cjs<br/>CLI Entry Point<br/>#!/usr/bin/env node"]
    Router["main()<br/>Command Router"]
    
    Entry --> Router
    
    Router --> ["state *"] StateModule["lib/state.cjs<br/>cmdStateLoad<br/>cmdStateUpdate<br/>cmdStatePatch<br/>cmdStateSnapshot"]
    Router --> ["phase *"] PhaseModule["lib/phase.cjs<br/>cmdPhasesList<br/>cmdPhaseNextDecimal<br/>cmdPhasePlanIndex"]
    Router --> ["roadmap *"] RoadmapModule["lib/roadmap.cjs<br/>cmdRoadmapGetPhase<br/>cmdRoadmapAnalyze"]
    Router --> ["verify *"] VerifyModule["lib/verify.cjs<br/>cmdVerifySummary<br/>cmdVerifyPlanStructure<br/>cmdValidateConsistency"]
    Router --> ["frontmatter *"] FrontmatterModule["lib/frontmatter.cjs<br/>cmdFrontmatterGet<br/>cmdFrontmatterSet<br/>cmdFrontmatterMerge"]
    Router --> ["template *"] TemplateModule["lib/template.cjs<br/>cmdTemplateSelect<br/>cmdTemplateFill"]
    Router --> ["milestone *"] MilestoneModule["lib/milestone.cjs<br/>cmdMilestoneComplete"]
    Router --> ["init *"] InitModule["lib/init.cjs<br/>cmdInitExecutePhase<br/>cmdInitPlanPhase"]
    Router --> [utilities] CommandsModule["lib/commands.cjs<br/>cmdCommit<br/>cmdGenerateSlug<br/>cmdStats"]
    
    StateModule --> Output["output(result, raw, rawValue)<br/>[get-shit-done/bin/lib/core.cjs:119-142]"]
    PhaseModule --> Output
    RoadmapModule --> Output
    VerifyModule --> Output
```
Sources: [get-shit-done/bin/gsd-tools.cjs:1-15](), [get-shit-done/bin/lib/state.cjs:1-9](), [get-shit-done/bin/lib/core.cjs:119-142]()

### Module Organization

The `lib/` directory contains domain-specific modules that expose command handler functions:

| Module | Responsibilities | Key Functions |
|--------|------------------|---------------|
| `state.cjs` | `STATE.md` read/write, progression engine, frontmatter sync | `cmdStateLoad`, `cmdStateUpdate`, `cmdStatePatch`, `cmdStateSnapshot` |
| `phase.cjs` | Phase directory operations, `ROADMAP.md` phase management | `cmdPhasesList`, `cmdPhaseNextDecimal`, `cmdPhasePlanIndex` |
| `roadmap.cjs` | `ROADMAP.md` parsing, phase extraction, progress tracking | `cmdRoadmapGetPhase`, `cmdRoadmapAnalyze` |
| `frontmatter.cjs` | YAML frontmatter parsing and serialization | `extractFrontmatter`, `reconstructFrontmatter` |
| `init.cjs` | Compound initializers for workflow bootstrapping | `cmdInitExecutePhase`, `cmdInitPlanPhase`, `cmdInitProgress` |
| `core.cjs` | Path resolution, project root detection, output helpers | `findProjectRoot`, `loadConfig`, `output` |

Sources: [get-shit-done/bin/lib/state.cjs:1-10](), [get-shit-done/bin/lib/phase.cjs:1-7](), [get-shit-done/bin/lib/init.cjs:1-8](), [get-shit-done/bin/lib/core.cjs:1-15]()

---

## Command Categories

Commands are organized into functional categories. Each category maps to one or more modules and provides related operations.

### Data Flow: From CLI to File System

This diagram bridges the CLI commands to the physical file entities they manipulate in the `.planning/` directory.

**Command to File Entity Mapping**
```mermaid
graph LR
    subgraph CLI["gsd-tools.cjs"]
        SC["state update"]
        PC["phase add"]
        RC["roadmap analyze"]
        FC["frontmatter set"]
    end

    subgraph Files["Code Entity Space (.planning/)"]
        SFile["STATE.md"]
        RFile["ROADMAP.md"]
        PDir["phases/XX-name/"]
        PlanFile["XX-YY-PLAN.md"]
    end

    SC --> ["updates fields in"] SFile
    PC --> ["creates"] PDir
    PC --> ["appends to"] RFile
    RC --> ["parses"] RFile
    RC --> ["verifies disk in"] PDir
    FC --> ["modifies YAML in"] PlanFile
```
Sources: [get-shit-done/bin/lib/state.cjs:179-210](), [get-shit-done/bin/gsd-tools.cjs:41-46](), [get-shit-done/bin/gsd-tools.cjs:48-52](), [get-shit-done/bin/gsd-tools.cjs:98-106]()

---

## Command Invocation Patterns

### Basic Invocation

```bash
node gsd-tools.cjs <command> [subcommand] [args] [--raw] [--cwd <path>]
```

**Examples:**

```bash
# State operations
gsd-tools state load
gsd-tools state update Status "Executing Plan 1"

# Phase operations
gsd-tools phase next-decimal 03
gsd-tools find-phase 03

# Utility
gsd-tools history-digest
```

Sources: [get-shit-done/bin/gsd-tools.cjs:13-14](), [get-shit-done/bin/gsd-tools.cjs:34]()

### Global Flags

| Flag | Purpose | Example |
|------|---------|---------|
| `--raw` | Output shell-friendly format instead of JSON | `gsd-tools state load --raw` |
| `--cwd <path>` | Override working directory | `gsd-tools state snapshot --cwd /path/to/project` |
| `--pick <field>` | Extract specific field from JSON output | `gsd-tools state json --pick current_phase` |
| `--json-errors` | Emit structured JSON to stderr instead of plain text | `gsd-tools state load --json-errors` |

The CLI handles `--raw` and `--pick` to format output generated by the `output()` helper. [get-shit-done/bin/lib/core.cjs:119-142]()

---

## Output Formats

### JSON Output (Default)

By default, all commands output structured JSON to stdout. Large payloads (over 50KB) are written to a temporary file in `GSD_TEMP_DIR` to avoid buffer limits, and the path is returned prefixed with `@file:`. [get-shit-done/bin/lib/core.cjs:124-136]()

### Raw Output (`--raw`)

The `--raw` flag produces shell-friendly output. For `state load`, it provides `key=value` pairs of configuration and state flags. For other commands, it extracts the primary string value or renders a condensed format. [get-shit-done/bin/lib/state.cjs:59-78]()

---

## State Management Commands

State commands manipulate `STATE.md` fields and sections. For details, see [State Management Commands](#9.2).

| Command | Purpose |
|---------|---------|
| `state load` | Load project config + state status [get-shit-done/bin/lib/state.cjs:41-81]() |
| `state patch` | Batch update multiple STATE.md fields atomically [get-shit-done/bin/lib/state.cjs:145-177]() |
| `state snapshot` | Full structured parse of STATE.md (decisions, blockers, metrics) [get-shit-done/bin/gsd-tools.cjs:36]() |
| `state add-decision` | Append a decision to the STATE.md decision table [get-shit-done/bin/gsd-tools.cjs:133-135]() |

Sources: [get-shit-done/bin/lib/state.cjs:1-10](), [get-shit-done/bin/gsd-tools.cjs:15-23]()

---

## Phase and Roadmap Commands

Phase commands manage phase directories and `ROADMAP.md` phase sections. For details, see [Phase and Roadmap Commands](#9.3).

| Command | Purpose |
|---------|---------|
| `phase next-decimal` | Calculate next available decimal phase number (e.g., 01.1) [get-shit-done/bin/lib/phase.cjs:148-189]() |
| `phase plan-index` | Index plans within a phase including wave assignments [get-shit-done/bin/gsd-tools.cjs:37]() |
| `roadmap get-phase` | Extract a specific phase section from ROADMAP.md [get-shit-done/bin/lib/roadmap.cjs:130-188]() |
| `roadmap analyze` | Full roadmap parse synchronized with disk status [get-shit-done/bin/gsd-tools.cjs:50]() |

Sources: [get-shit-done/bin/gsd-tools.cjs:41-52]()

---

## Verification Commands

Verification commands check the integrity and completeness of planning artifacts. For details, see [Verification Commands](#9.4).

| Command | Purpose |
|---------|---------|
| `verify-summary` | Verify a SUMMARY.md file contains required metadata [get-shit-done/bin/lib/verify.cjs:15-109]() |
| `verify plan-structure` | Check PLAN.md structure, tasks, and frontmatter [get-shit-done/bin/lib/verify.cjs:111-170]() |
| `validate health` | Check `.planning/` directory integrity and repair missing files [get-shit-done/bin/gsd-tools.cjs:65]() |

Sources: [get-shit-done/bin/gsd-tools.cjs:63-67](), [get-shit-done/bin/gsd-tools.cjs:107-116]()

---

## Frontmatter and Template Commands

Frontmatter commands provide CRUD operations on YAML frontmatter blocks. For details, see [Frontmatter and Template Commands](#9.5).

| Command | Purpose |
|---------|---------|
| `frontmatter get` | Extract frontmatter as JSON from any markdown file [get-shit-done/bin/gsd-tools.cjs:99]() |
| `frontmatter set` | Update a single frontmatter field while preserving markdown [get-shit-done/bin/gsd-tools.cjs:100-101]() |
| `template fill plan` | Create a pre-filled PLAN.md with phase/wave context [get-shit-done/bin/gsd-tools.cjs:121-123]() |

Sources: [get-shit-done/bin/gsd-tools.cjs:98-126]()

---

## Init and Utility Commands

Init commands are compound operations that gather all context needed for a workflow to start. For details, see [Init and Utility Commands](#9.6).

| Command | Purpose |
|---------|---------|
| `init execute-phase` | Aggregate context for the execute-phase workflow [get-shit-done/bin/lib/init.cjs:150-234]() |
| `init plan-phase` | Aggregate context for the plan-phase workflow [get-shit-done/bin/lib/init.cjs:236-320]() |
| `history-digest` | Aggregate all SUMMARY.md data into a project history JSON [get-shit-done/bin/lib/commands.cjs:134-201]() |
| `commit` | Commit planning docs with automated message generation [get-shit-done/bin/gsd-tools.cjs:26]() |

Sources: [get-shit-done/bin/gsd-tools.cjs:34](), [get-shit-done/bin/gsd-tools.cjs:142-146]()

---

