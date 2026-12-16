<!-- source: DeepWiki mcp.deepwiki.com · repo Fission-AI/OpenSpec · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/customize/project-config.md](docs-lab/customize/project-config.md)
- [docs-lab/reference/configuration/change-metadata.md](docs-lab/reference/configuration/change-metadata.md)
- [docs-lab/reference/configuration/config-json.md](docs-lab/reference/configuration/config-json.md)
- [docs-lab/reference/configuration/config-yaml.md](docs-lab/reference/configuration/config-yaml.md)
- [docs-lab/reference/configuration/index.md](docs-lab/reference/configuration/index.md)
- [docs-lab/reference/glossary.md](docs-lab/reference/glossary.md)
- [docs/README.md](docs/README.md)
- [docs/concepts.md](docs/concepts.md)
- [docs/examples.md](docs/examples.md)
- [docs/explore.md](docs/explore.md)
- [docs/faq.md](docs/faq.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/glossary.md](docs/glossary.md)
- [docs/migration-guide.md](docs/migration-guide.md)
- [docs/opsx.md](docs/opsx.md)
- [docs/overview.md](docs/overview.md)
- [docs/workflows.md](docs/workflows.md)
- [openspec/specs/config-loading/spec.md](openspec/specs/config-loading/spec.md)
- [src/core/config-prompts.ts](src/core/config-prompts.ts)
- [src/core/project-config.ts](src/core/project-config.ts)
- [src/utils/change-metadata.ts](src/utils/change-metadata.ts)
- [src/utils/change-utils.ts](src/utils/change-utils.ts)
- [src/utils/index.ts](src/utils/index.ts)
- [test/commands/validate-unparseable-config.test.ts](test/commands/validate-unparseable-config.test.ts)
- [test/core/config-prompts.test.ts](test/core/config-prompts.test.ts)
- [test/core/project-config.test.ts](test/core/project-config.test.ts)
- [test/core/validation.unknown-metadata-keys.test.ts](test/core/validation.unknown-metadata-keys.test.ts)
- [test/explore-docs-claims.test.ts](test/explore-docs-claims.test.ts)
- [test/utils/change-metadata.test.ts](test/utils/change-metadata.test.ts)
- [test/utils/change-utils.test.ts](test/utils/change-utils.test.ts)

</details>



## Purpose and Scope
This wiki page defines codebase-specific terms, jargon, abbreviations, and architectural concepts used throughout the OpenSpec codebase (`https://github.com/Fission-AI/OpenSpec`). It bridges the gap between natural language workflow descriptions and concrete implementation files, classes, and functions.

---

## Core Architectural Terms

### OPSX (OpenSpec eXperience)
The action-based workflow system that replaces legacy rigid phase-locked workflows with fluid, incremental commands driven by AI slash commands and skills [docs/opsx.md:5-10]().
- **Philosophy:** Instead of a linear progression (Plan → Implement → Done), OPSX promotes actions like proposing, applying, updating, syncing, and archiving that can be executed in any supported order [docs/opsx.md:48-55]().
- **Implementation:** Workflows and profiles are defined in core configuration and shared constants [docs/opsx.md:68]().
- **Runtime Logic:** Utilizes an artifact graph engine that tracks dependencies and states of change artifacts (`proposal.md`, `specs/`, `design.md`, `tasks.md`) to compute readiness [docs/opsx.md:52-54]().

Sources: [docs/opsx.md:5-55](), [docs/workflows.md:5-28]()

### Artifact Graph & State Machine
The dependency graph engine responsible for parsing change contexts, evaluating artifact statuses, performing topological sorting, and determining unlock detection for progressive task execution [docs/opsx.md:52-54]().
- **States:** Artifacts and requirements transition through lifecycle states determining readiness.
- **Usage:** Drives sequencing in workflows, verifying prerequisites before operations proceed.

Sources: [docs/opsx.md:52-54]()

### Skill vs. Command
- **Skill:** A higher-level AI capability encapsulated as a skill file (`SKILL.md`), including prompt templates and YAML frontmatter [docs/migration-guide.md:50](). Cross-editor compatible agent capabilities.
- **Command:** Tool-specific slash commands or prompt files (`.md`, `.prompt`, `.toml`) tailored to specific AI assistant interfaces [docs/migration-guide.md:42-51]().
- **Command Adapter:** The interface and registry system managing generation and adaptation of commands across supported AI tools [docs/migration-guide.md:44-51]().

Sources: [docs/migration-guide.md:42-51]()

### Delta Spec
A partial specification file containing only additions, modifications, removals, or renamings relative to main system specs [docs/concepts.md:24](). Delta specs reside within a change folder's `specs/` directory and are merged into main specs during archiving [docs/workflows.md:85-94]().

Sources: [docs/concepts.md:24](), [docs/workflows.md:85-94]()

### Change Metadata (`.openspec.yaml`)
Structured YAML configuration stored in each change directory [src/utils/change-metadata.ts:13-14](). It defines the workflow `schema`, creation date, `initiative` links, `skip_specs` flags, and arbitrary tool/team `x-*` extension keys [src/utils/change-metadata.ts:18-26](). Unrecognized keys are stripped by Zod schemas or trigger warnings during validation [src/utils/change-metadata.ts:33-46]().

Sources: [src/utils/change-metadata.ts:13-46]()

### Project Configuration (`openspec/config.yaml`)
Project-level configuration validated via `ProjectConfigSchema` [src/core/project-config.ts:34-88](). Defines project defaults, custom schemas, in-jected `context`, per-artifact rules, and operation-specific guidance [src/core/project-config.ts:34-88](). Unrecognized fields or malformed blocks are parsed resiliently with warnings [src/core/project-config.ts:123-183]().

Sources: [src/core/project-config.ts:34-183]()

### Profile & Delivery Mode
- **Profile:** Defines a named collection of workflows and capabilities installed by `openspec init` (e.g., `core` vs `custom`) [docs/opsx.md:68]().
- **Delivery Mode:** Specifies whether OpenSpec installs workflows as `skills`, `commands`, or `both`.

Sources: [docs/opsx.md:68]()

### Store & Workset
- **Store:** A standalone OpenSpec repository registered globally on a machine, enabling shared specifications and cross-root references.
- **Workset:** A personal, local working copy aggregating specific project roots and changes into a `.code-workspace` file for IDE usage.

Sources: [docs/README.md:92-98]()

---

## Natural Language to Code Entity Mapping

### Diagram 1: Workflow Setup and Execution Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserInit["User runs openspec init"]
        UserUpdate["User runs openspec update"]
        AgentSlash["AI Agent invokes /opsx:propose"]
    end

    subgraph "CodeEntitySpace"
        InitCmd["InitCommand src/core/init.ts"]
        UpdateCmd["UpdateCommand src/core/update.ts"]
        Registry["CommandAdapterRegistry"]
        GenSkills["generateSkillContent"]
        SkillFile["SKILL.md files"]

        UserInit --> InitCmd
        UserUpdate --> UpdateCmd
        InitCmd --> Registry
        UpdateCmd --> Registry
        Registry --> GenSkills
        GenSkills --> SkillFile
        AgentSlash --> SkillFile
    end
```
Sources: [src/utils/index.ts:1-27](), [docs/workflows.md:60-98]()

### Diagram 2: Store and Root Resolution Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Store["Registered OpenSpec Store"]
        LocalRoot["Local OpenSpec Root folder"]
        StoreRef["Store reference in config.yaml"]
    end

    subgraph "CodeEntitySpace"
        ConfigYaml["openspec/config.yaml"]
        ProjectConfig["ProjectConfigSchema src/core/project-config.ts"]
        StorePointer["store key in config.yaml"]

        LocalRoot --> ConfigYaml
        ConfigYaml --> ProjectConfig
        ProjectConfig --> StorePointer
        StoreRef --> ConfigYaml
    end
```
Sources: [src/core/project-config.ts:34-88](), [src/utils/change-metadata.ts:1-20]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Delta Spec** | Spec file fragment inside a change representing delta operations (`ADDED`, `MODIFIED`, `REMOVED`, `RENAMED`). | `src/core/specs-apply.ts` |
| **Profile** | Named configuration setting active workflows (e.g., `core`, `custom`). | `src/core/project-config.ts` |
| **Extension Key** | Top-level metadata key prefixed with `x-` in `.openspec.yaml` reserved for custom tools. | `src/utils/change-metadata.ts:26-30` |
| **Semantic Merge** | Algorithmic integration of delta specs into main specs preserving operation sequence and scenarios. | `src/core/specs-apply.ts` |
| **Kebab ID** | Standardized naming convention enforced for change names and identifiers. | `src/utils/change-utils.ts:67-107` |

Sources: [src/utils/change-metadata.ts:26-46](), [src/utils/change-utils.ts:67-107](), [src/core/project-config.ts:34-88]()

---

## Key Files and Functions

### `readProjectConfig` / `ProjectConfigSchema`
- **Location:** `src/core/project-config.ts:34-88`
- **Responsibilities:** Parses and validates project configuration files (`config.yaml`), enforcing types for schemas, context, rules, and operation guidance using Zod [src/core/project-config.ts:21-34]().

Sources: [src/core/project-config.ts:21-88]()

### `validateChangeName`
- **Location:** `src/utils/change-utils.ts:67-107`
- **Responsibilities:** Validates change names against kebab-case grammatical rules, bounding length and rejecting invalid characters [src/utils/change-utils.ts:67-107]().

Sources: [src/utils/change-utils.ts:67-107]()

### `readChangeMetadata` / `writeChangeMetadata`
- **Location:** `src/utils/change-metadata.ts:145-189`
- **Responsibilities:** Serializes, parses, and validates `.openspec.yaml` change metadata files using `ChangeMetadataSchema` [src/utils/change-metadata.ts:145-189]().

Sources: [src/utils/change-metadata.ts:145-189]()

### `ArchiveCommand`
- **Location:** `src/core/archive.ts`
- **Responsibilities:** Validates task completion checkboxes in `tasks.md`, merges delta specs into main specs, and moves change folders to the archive with date prefixes.

Sources: [docs/workflows.md:81-96]()

### `MarkdownParser`
- **Location:** `src/core/parsers/markdown-parser.ts`
- **Responsibilities:** Parses markdown documents into section trees, extracting requirements, scenarios, and delta blocks while masking code fences.

Sources: [src/utils/index.ts:1-27]()

Sources: [src/utils/change-metadata.ts:1-46](), [src/core/project-config.ts:34-88](), [src/utils/change-utils.ts:67-107]()