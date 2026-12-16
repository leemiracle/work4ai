<!-- source: DeepWiki mcp.deepwiki.com · repo Fission-AI/OpenSpec · page 7 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/customize/project-config.md](docs-lab/customize/project-config.md)
- [docs-lab/reference/configuration/config-json.md](docs-lab/reference/configuration/config-json.md)
- [docs-lab/reference/configuration/config-yaml.md](docs-lab/reference/configuration/config-yaml.md)
- [docs-lab/reference/configuration/index.md](docs-lab/reference/configuration/index.md)
- [docs-lab/reference/glossary.md](docs-lab/reference/glossary.md)
- [openspec/changes/archive/2025-12-20-add-global-config-dir/design.md](openspec/changes/archive/2025-12-20-add-global-config-dir/design.md)
- [openspec/changes/archive/2025-12-20-add-global-config-dir/proposal.md](openspec/changes/archive/2025-12-20-add-global-config-dir/proposal.md)
- [openspec/changes/archive/2025-12-20-add-global-config-dir/specs/global-config/spec.md](openspec/changes/archive/2025-12-20-add-global-config-dir/specs/global-config/spec.md)
- [openspec/changes/archive/2025-12-20-add-global-config-dir/tasks.md](openspec/changes/archive/2025-12-20-add-global-config-dir/tasks.md)
- [openspec/specs/config-loading/spec.md](openspec/specs/config-loading/spec.md)
- [src/core/config-prompts.ts](src/core/config-prompts.ts)
- [src/core/global-config.ts](src/core/global-config.ts)
- [src/core/index.ts](src/core/index.ts)
- [src/core/project-config.ts](src/core/project-config.ts)
- [test/commands/validate-unparseable-config.test.ts](test/commands/validate-unparseable-config.test.ts)
- [test/core/config-prompts.test.ts](test/core/config-prompts.test.ts)
- [test/core/global-config.test.ts](test/core/global-config.test.ts)
- [test/core/project-config.test.ts](test/core/project-config.test.ts)

</details>



This document covers OpenSpec's two-tier configuration system: global user preferences (`config.json`) and project-level team conventions (`config.yaml`). It outlines the profile system, delivery modes, schema resolution hierarchy, migration paths, and multi-language support.

For detailed reference and usage, see the child pages:  
- [openspec/config.yaml](#7.1) — Document project configuration: schema, context, rules, references fields, size limits, and resilient Zod parsing
- [Global Configuration and Profiles](#7.2) — Document global config location, profile types, delivery modes, workflows array, and config drift detection
- [Schema Resolution](#7.3) — Explain the resolution hierarchy (CLI flag → change metadata → project config → default) and search paths
- [Migration and Legacy Cleanup](#7.4) — Document one-time migration, legacy artifact detection, cleanup process, profile inference, and upgrade path
- [Multi-Language Support](#7.5) — Document generating artifacts in languages other than English via the context field and `--language` flag

---

## Overview

OpenSpec organizes configuration into hierarchical layers to balance user preferences and project conventions:

1. **Global User Configuration**  
   Managed via `src/core/global-config.ts` [src/core/global-config.ts:1-190]() and stored in platform-appropriate directories following the XDG specification. It configures user profiles (`core` vs `custom`), delivery modes, installed workflows, and telemetry settings [src/core/global-config.ts:25-43]().

2. **Project-Level Configuration**  
   Parsed via `src/core/project-config.ts` [src/core/project-config.ts:1-122]() using `ProjectConfigSchema` [src/core/project-config.ts:34-88](). Stored as `openspec/config.yaml`, it defines project workflows, technical context, per-artifact rules, and store references.

3. **Change-Level Metadata**  
   Stored in `.openspec.yaml` inside individual change folders, allowing per-change workflow overrides.

### Diagram: Configuration Layers to Code Entities

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        GlobalPrefs["Global User Preferences"]
        ProjectConventions["Project Team Conventions"]
        ChangeOverrides["Per-Change Overrides"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        GlobalConfigFn["getGlobalConfig src/core/global-config.ts"] --> GlobalConfigObj["GlobalConfig interface"]
        ProjectConfigFn["readProjectConfig src/core/project-config.ts"] --> ProjectSchema["ProjectConfigSchema Zod"]
        ChangeMetaFn["loadChangeContext src/core/artifact-graph.ts"] --> ChangeSchema["ChangeSchema"]
    end

    GlobalPrefs --> GlobalConfigFn
    ProjectConventions --> ProjectConfigFn
    ChangeOverrides --> ChangeMetaFn
```
**Sources:** [src/core/global-config.ts:25-43](), [src/core/project-config.ts:34-88]()

---

## openspec/config.yaml

Project configuration is anchored by `openspec/config.yaml`, which sets team-wide defaults. It is parsed resiliently using Zod (`ProjectConfigSchema`) so that malformed fields generate non-fatal warnings while preserving valid options [src/core/project-config.ts:34-88](), [test/core/project-config.test.ts:27-124]().

For detailed fields, size limits, and Zod parsing rules, see [openspec/config.yaml](#7.1).

### Diagram: Project Configuration Parsing

```mermaid
graph TD
    Title["Project Config Parsing Flow"] --> ReadFile["readFileSync openspec/config.yaml"]
    ReadFile --> ZodParse["ProjectConfigSchema safeParse src/core/project-config.ts"]
    ZodParse -- "Success" --> ValidConfig["Return ProjectConfig object"]
    ZodParse -- "Validation Warning" --> Fallback["Log warning, preserve valid fields"]
```
**Sources:** [src/core/project-config.ts:34-88](), [test/core/project-config.test.ts:27-124]()

---

## Global Configuration and Profiles

Global user configuration is stored as `config.json` inside the platform configuration directory (`getGlobalConfigDir()`) [src/core/global-config.ts:58-79](). It defines profiles (`core` or `custom`), workflow arrays, delivery modes (`both`, `skills`, or `commands`), and fallback stores [src/core/global-config.ts:25-43]().

For detailed global config location, profile types, delivery modes, and drift detection, see [Global Configuration and Profiles](#7.2).

### Diagram: Global Configuration Resolution

```mermaid
graph LR
    UserFile["config.json"] -->|Loaded by| GlobalLoader["getGlobalConfig src/core/global-config.ts"]
    GlobalLoader -->|Defaults applied| ConfigOutput["GlobalConfig object"]
    ConfigOutput --> ProfileCheck["profile core or custom"]
    ConfigOutput --> DeliveryCheck["delivery both skills commands"]
```
**Sources:** [src/core/global-config.ts:25-47](), [src/core/global-config.ts:143-190]()

---

## Schema Resolution

OpenSpec determines the active workflow schema using a strict precedence hierarchy: CLI flags take highest precedence, followed by change metadata (`.openspec.yaml`), project configuration (`openspec/config.yaml`), and finally the built-in default (`spec-driven`) [src/core/project-config.ts:34-39]().

For details on resolution order and search paths, see [Schema Resolution](#7.3).

### Diagram: Schema Resolution Hierarchy

```mermaid
graph TD
    Start["Determine Schema"] --> CLI["1. CLI Flag schema"]
    CLI -- "Missing" --> Change["2. Change Metadata .openspec.yaml"]
    Change -- "Missing" --> Project["3. Project Config openspec/config.yaml"]
    Project -- "Missing" --> Default["4. Default spec-driven"]
```
**Sources:** [src/core/project-config.ts:34-39]()

---

## Migration and Legacy Cleanup

OpenSpec automatically detects legacy artifact structures, outdated configuration files, and profile drift during `init` and `update` commands [src/core/global-config.ts:173-181](). It handles one-time data migrations and cleans up deprecated file markers safely.

For details on cleanup processes and upgrade paths, see [Migration and Legacy Cleanup](#7.4).

**Sources:** [src/core/global-config.ts:173-181]()

---

## Multi-Language Support

OpenSpec supports artifact generation in languages other than English via the `context` field in `openspec/config.yaml` or dynamically through CLI flags [src/core/project-config.ts:43-46](). This enables localized specifications without altering underlying schemas.

For implementation instructions, see [Multi-Language Support](#7.5).

**Sources:** [src/core/project-config.ts:43-46]()

---

# References to Child Pages

- **[openspec/config.yaml (#7.1)]** — Project-level configuration details.
- **[Global Configuration and Profiles (#7.2)]** — User preferences and profiles.
- **[Schema Resolution (#7.3)]** — Precedence hierarchy and search paths.
- **[Migration and Legacy Cleanup (#7.4)]** — Upgrade and cleanup mechanisms.
- **[Multi-Language Support (#7.5)]** — Localization and language flags.

# End of Configuration System

**Sources:**  
[src/core/global-config.ts:1-190](),  
[src/core/project-config.ts:1-122](),  
[test/core/project-config.test.ts:27-124]()

---

