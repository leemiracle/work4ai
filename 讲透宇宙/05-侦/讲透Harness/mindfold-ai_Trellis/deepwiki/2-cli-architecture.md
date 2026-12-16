<!-- source: DeepWiki mcp.deepwiki.com · repo mindfold-ai/Trellis · page 2 CLI Architecture · fetched 2026-11-13 -->

# CLI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/scripts/check-docs-changelog.js](packages/cli/scripts/check-docs-changelog.js)
- [packages/cli/scripts/check-manifest-continuity.js](packages/cli/scripts/check-manifest-continuity.js)
- [packages/cli/scripts/create-manifest.js](packages/cli/scripts/create-manifest.js)
- [packages/cli/src/cli/index.ts](packages/cli/src/cli/index.ts)
- [packages/cli/src/commands/init.ts](packages/cli/src/commands/init.ts)
- [packages/cli/src/commands/update.ts](packages/cli/src/commands/update.ts)
- [packages/cli/src/configurators/codex.ts](packages/cli/src/configurators/codex.ts)
- [packages/cli/src/configurators/index.ts](packages/cli/src/configurators/index.ts)
- [packages/cli/src/configurators/qoder.ts](packages/cli/src/configurators/qoder.ts)
- [packages/cli/src/configurators/shared.ts](packages/cli/src/configurators/shared.ts)
- [packages/cli/src/configurators/zcode.ts](packages/cli/src/configurators/zcode.ts)
- [packages/cli/src/migrations/manifests/0.3.7.json](packages/cli/src/migrations/manifests/0.3.7.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.10.json](packages/cli/src/migrations/manifests/0.5.0-beta.10.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.5.json](packages/cli/src/migrations/manifests/0.5.0-beta.5.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.9.json](packages/cli/src/migrations/manifests/0.5.0-beta.9.json)
- [packages/cli/src/templates/claude/agents/trellis-research.md](packages/cli/src/templates/claude/agents/trellis-research.md)
- [packages/cli/src/templates/codebuddy/agents/trellis-research.md](packages/cli/src/templates/codebuddy/agents/trellis-research.md)
- [packages/cli/src/templates/opencode/package.json](packages/cli/src/templates/opencode/package.json)
- [packages/cli/src/types/ai-tools.ts](packages/cli/src/types/ai-tools.ts)
- [packages/cli/src/utils/template-hash.ts](packages/cli/src/utils/template-hash.ts)
- [packages/cli/test/commands/init-internals.test.ts](packages/cli/test/commands/init-internals.test.ts)
- [packages/cli/test/commands/init.integration.test.ts](packages/cli/test/commands/init.integration.test.ts)
- [packages/cli/test/commands/update.integration.test.ts](packages/cli/test/commands/update.integration.test.ts)
- [packages/cli/test/configurators/index.test.ts](packages/cli/test/configurators/index.test.ts)
- [packages/cli/test/configurators/platforms.test.ts](packages/cli/test/configurators/platforms.test.ts)
- [packages/cli/test/configurators/shared.test.ts](packages/cli/test/configurators/shared.test.ts)
- [packages/cli/test/utils/template-hash.test.ts](packages/cli/test/utils/template-hash.test.ts)
- [packages/core/package.json](packages/core/package.json)

</details>



The Trellis CLI package (`@mindfoldhq/trellis`) is the core command-line interface written in TypeScript that manages AI-assisted development workflows. It orchestrates project lifecycle tasks — from initialization and configuration projection into AI tool directories, to updates and migrations — leveraging a comprehensive type-safe platform registry and template system.

---

## Purpose and Scope

This page provides a high-level overview of the CLI architecture focusing on:

- The CLI package structure and build pipeline.
- Command routing and key commands (`init`, `update`).
- How configurations are projected into directories of supported AI tools via platform configurators.
- The interplay among core CLI subsystems.

Detailed coverage of each major command and subsystem is available on child pages:

- **Init Command**: For details, see [Init Command](#2.1) (covers project type detection, monorepo detection, platform selection, remote template fetching, bootstrap task creation, and Python command detection).
- **Update Command and Migration System**: For details, see [Update Command and Migration System](#2.2) (covers `trellis update`, hash-based change detection, `PROTECTED_PATHS`, update skips, safe file deletions, conflict resolution, backups, versioned migration manifests, `trellis uninstall`, `ablate`, and `restore`).
- **Platform Configurators**: For details, see [Platform Configurators](#2.3) (documents the `PLATFORM_FUNCTIONS` registry, `AI_TOOLS` type system, and platform configuration directory population).
- **Template System**: For details, see [Template System](#2.4) (explains platform-specific templates under `packages/cli/src/templates/`, extraction via `extract.ts` / `index.ts`, and write-time placeholder resolution).

Sources: [packages/cli/package.json:2-11](), [packages/cli/src/cli/index.ts:62-185]()

---

## CLI Package Overview

The CLI is published as the npm package `@mindfoldhq/trellis`, with main entrypoint `bin/trellis.js` supported by a TypeScript codebase under `packages/cli/src/`. The CLI relies on external libraries such as `commander` for command parsing, `inquirer` for interactive prompts, `chalk` for terminal output styling, and `figlet` for ASCII art. The package includes bundled Python scripts and Markdown templates that are installed into projects during initialization and updated thereafter.

| Property | Value |
|---|---|
| Package name | `@mindfoldhq/trellis` |
| Version | `0.6.17` |
| Language | TypeScript |
| Main entrypoint | `bin/trellis.js` |
| Build tools | `tsc` (TypeScript compiler), custom scripts |
| Key dependencies | `commander`, `inquirer`, `chalk`, `figlet`, `zod`, `giget` |

The CLI supports commands such as `init`, `update`, `upgrade`, `uninstall`, and workflow/task management commands. It is carefully versioned with upgrade and file migration flows.

Sources: [packages/cli/package.json:2-15](), [packages/cli/package.json:54-63]()

---

## Build and Distribution Pipeline

The CLI package lives within a pnpm monorepo alongside `@mindfoldhq/trellis-core`. It follows a multi-stage build pipeline structured as follows:

| Stage | Tool / Script | Description |
|---|---|---|
| Compilation | `tsc` | Compiles TypeScript source files in `src/` to JavaScript in `dist/` [packages/cli/package.json:16]() |
| Template bundling | `copy-templates.js` | Copies and bundles embedded Python scripts, Markdown templates, and other assets into `dist/` [packages/cli/package.json:18]() |
| Manifest creation | `create-manifest.js` | Generates JSON manifests for migration support across CLI versions [packages/cli/package.json:38]() |
| Entrypoint | `bin/trellis.js` | Node.js binary linking the compiled CLI code, exposed as `trellis` and `tl` commands [packages/cli/package.json:8-11]() |

This pipeline ensures a single distributable CLI package with embedded assets usable at runtime for initialization and update tasks.

Sources: [packages/cli/package.json:16-18](), [packages/cli/package.json:38](), [packages/cli/package.json:8-11]()

---

## Command Structure and Routing

The CLI commands are registered in the main entrypoint source `packages/cli/src/cli/index.ts`. This uses the `commander` library to define commands with rich options and flags.

### Key Commands

| Command | Description |
|---|---|
| `trellis init` | Initializes Trellis in the current project: detects project type, selects AI platforms, downloads templates, creates scaffolding, detects Python commands [packages/cli/src/cli/index.ts:71-154]() |
| `trellis update` | Updates the project configuration and templates to the latest CLI version including conflict resolution and migrations [packages/cli/src/cli/index.ts:156-175]() |
| `trellis upgrade` | Upgrades the global Trellis CLI package itself [packages/cli/src/cli/index.ts:7]() |
| `trellis uninstall` | Removes Trellis configuration from the project [packages/cli/src/cli/index.ts:8]() |
| `trellis ablate` / `trellis restore` | Experimental commands for cleaning or restoring parts of Trellis [packages/cli/src/cli/index.ts:9]() |
| Workflow and task commands | Includes commands to initiate workflows, run mem store queries, and manage tasks [packages/cli/src/cli/index.ts:10-14]() |

Commands accept typed flags for platform selection (e.g., `--claude`, `--cursor`) and feature toggles (e.g., `--with-statusline`). The handlers implement interactive prompt fallbacks, environment detection, and error handling.

Sources: [packages/cli/src/cli/index.ts:62-185]()

---

## Configuration Projection Model

Trellis centers around a "Single Source of Truth" in the `.trellis/` directory at the project root. This stores the overall spec, task state, and version information and is the immutable backend for AI workflow coordination.

However, AI coding platforms use their own native directory structures and configuration files. Trellis bridges this gap by projecting configuration from `.trellis/` into AI tool directories such as `.claude/`, `.cursor/`, `.codex/`, `.github/copilot/`, and others.

This projection is handled by platform configurators which know how to write the correct files and directory structure expected by each platform.

### Core Components

- **CLI Entrypoint (`bin/trellis.js`)**: Parses user commands and delegates to handlers like `init` (`packages/cli/src/commands/init.ts`) and `update` (`packages/cli/src/commands/update.ts`).
- **`.trellis/` Directory**: Contains immutable project metadata (`spec/`, `tasks/`, `.version`).
- **Platform Configurators (`packages/cli/src/configurators/index.ts`)**: Modules implementing per-platform logic for writing and updating platform-specific directory layouts and templates via `PLATFORM_FUNCTIONS`.
- **Template Registry (`packages/cli/src/templates/`)**: Contains platform-specific command scripts, agents, hooks, and skill templates with placeholder tokens resolved by `resolvePlaceholders()` (`packages/cli/src/configurators/shared.ts`).

Diagram: Configuration Projection Architecture (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    UserSpace["User Terminal Input"] --> CLIEntry["bin/trellis.js"]
    CLIEntry --> InitCmd["packages/cli/src/commands/init.ts::init"]
    CLIEntry --> UpdateCmd["packages/cli/src/commands/update.ts::update"]
    
    InitCmd --> PlatformReg["packages/cli/src/configurators/index.ts::PLATFORM_FUNCTIONS"]
    UpdateCmd --> PlatformReg
    
    PlatformReg --> ClaudeConfig["packages/cli/src/configurators/claude.ts::configureClaude"]
    PlatformReg --> CodexConfig["packages/cli/src/configurators/codex.ts::configureCodex"]
    PlatformReg --> ZcodeConfig["packages/cli/src/configurators/zcode.ts::configureZcode"]
    PlatformReg --> GenericConfig["packages/cli/src/configurators/index.ts::fromTemplates"]

    GenericConfig --> CursorDir[".cursor/"]
    GenericConfig --> CopilotDir[".github/copilot/"]
    GenericConfig --> GeminiDir[".gemini/"]
    GenericConfig --> OpenCodeDir[".opencode/"]
```
Sources: [packages/cli/src/cli/index.ts:62-185](), [packages/cli/src/configurators/index.ts:85-111](), [packages/cli/src/configurators/shared.ts:130-169]()

---

## Platform Configurators and AI Tools Registry

Trellis supports a broad set of AI platforms, each with their own naming conventions, directory structures, and configuration file formats. The CLI maintains a canonical registry and typed interface for AI tools.

### AI Tools Registry (`packages/cli/src/types/ai-tools.ts`)

- Defines supported AI tools as the union type `AITool` (e.g., `"claude-code"`, `"cursor"`, `"codex"`, `"copilot"`, `"gemini"`, etc.) [packages/cli/src/types/ai-tools.ts:10-32]().
- Each tool's `AIToolConfig` specifies display names, configuration directories, supported template directories, CLI flags, Python hook support, and placeholder rendering contexts [packages/cli/src/types/ai-tools.ts:135-168]().
- This registry serves as the single source of truth for platform data and CLI options [packages/cli/src/types/ai-tools.ts:171-180]().

### PLATFORM_FUNCTIONS Registry (`packages/cli/src/configurators/index.ts`)

- Maps each AI tool to platform-specific configurator functions (`configure` and `collectTemplates`) [packages/cli/src/configurators/index.ts:59-64]().
- Uses `fromTemplates()` to wrap standard file set collectors, ensuring `trellis init` and `trellis update` never disagree on file layouts [packages/cli/src/configurators/index.ts:76-83]().
- Specialized configurators handle complex behaviors like Claude's opt-in statusline, Codex's model key preservation, and ZCode setup hints [packages/cli/src/commands/update.ts:61-64]().

Diagram: Command Routing and Platform Configuration Registry (Natural Language Space to Code Entity Space)

```mermaid
graph LR
    subgraph "CLI Entry"
        CliIndex["packages/cli/src/cli/index.ts"] --> InitFn["packages/cli/src/commands/init.ts::init"]
        CliIndex --> UpdateFn["packages/cli/src/commands/update.ts::update"]
    end

    subgraph "Type Definitions"
        InitFn --> AIToolType["packages/cli/src/types/ai-tools.ts::AITool"]
        UpdateFn --> AIToolsObj["packages/cli/src/types/ai-tools.ts::AI_TOOLS"]
    end

    subgraph "Configurator Layer"
        AIToolsObj --> PlatformFuncs["packages/cli/src/configurators/index.ts::PLATFORM_FUNCTIONS"]
        PlatformFuncs --> ConfigureClaude["packages/cli/src/configurators/claude.ts::configureClaude"]
        PlatformFuncs --> ConfigureCodex["packages/cli/src/configurators/codex.ts::configureCodex"]
        PlatformFuncs --> FromTemplates["packages/cli/src/configurators/index.ts::fromTemplates"]
    end
```
Sources: [packages/cli/src/types/ai-tools.ts:10-180](), [packages/cli/src/configurators/index.ts:59-111]()

---

## Template System and Python Command Resolution

The CLI leverages a comprehensive set of templates composed of Bash scripts, Python hook scripts, Markdown skill files, and configuration files.

### Placeholder Resolution

Placeholders are resolved at write time by `resolvePlaceholders()` in `packages/cli/src/configurators/shared.ts`:
- `{{PYTHON_CMD}}`: Resolved via `getPythonCommandForPlatform()` (`packages/cli/src/configurators/shared.ts:57-65`) [packages/cli/src/configurators/shared.ts:134-135]().
- `{{CLI_FLAG}}`: Substituted with the platform's CLI flag [packages/cli/src/configurators/shared.ts:147]().
- Conditional blocks (`{{#AGENT_CAPABLE}}`, `{{#HAS_HOOKS}}`) that toggle features per platform capabilities [packages/cli/src/configurators/shared.ts:150-164]().

### Python Command Resolution

Windows and Unix diverge in naming and availability of Python executables. Trellis detects a working Python ≥ 3.9 during `trellis init` by probing candidates (`python`, `python3`, `py -3`) and caching the result via `setResolvedPythonCommand()` (`packages/cli/src/configurators/shared.ts:39-42`) [packages/cli/src/commands/init.ts:174-205]().

### Migration Manifests and Safe Templates

The CLI uses migration manifests to manage safe renames, deletions, and file updates on version upgrades. It tracks template hashes (`packages/cli/src/utils/template-hash.ts`) to identify user-modified files and avoid overwriting user customizations. Protected paths (`PROTECTED_PATHS` in `packages/cli/src/commands/update.ts:126-132`) are never overwritten or deleted.

Sources: [packages/cli/src/configurators/shared.ts:39-169](), [packages/cli/src/commands/init.ts:174-205](), [packages/cli/src/commands/update.ts:126-132]()

---

## Summary of Major Child Pages

| Section | Topic | Description |
|---|---|---|
| 2.1 | Init Command | Deep dive into `trellis init`: detection, platform selection, template fetching, bootstrap task creation, and Python command detection |
| 2.2 | Update Command and Migration System | Details on `trellis update`: hash-based change detection, protected paths, skip options, conflict resolution, safe deletion, backups, and migration manifests. Also uninstall, ablate, restore commands |
| 2.3 | Platform Configurators | Documentation of the `PLATFORM_FUNCTIONS` registry, AI tools types, and how each supported platform projects configuration directories |
| 2.4 | Template System | Explains platform-specific templates storage, the extraction mechanism, placeholder resolution, and template hashing |

For detailed technical information, see the respective child pages above.

Sources: [packages/cli/src/cli/index.ts:62-185](), [packages/cli/src/configurators/index.ts:85-111]()

---

