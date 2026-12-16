<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gstack · page 5 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/skills.md](docs/skills.md)
- [setup](setup)

</details>



This section provides guidance for developers who want to contribute to, modify, or extend gstack. It covers the development environment setup, build processes, testing strategies, and codebase organization. gstack is designed for rapid iteration, featuring a symlink-based dev mode that allows skill changes to take effect instantly within AI agents like Claude Code [CONTRIBUTING.md:7-15]().

For installation and usage instructions, see [Getting Started](#2). For technical details of the browse infrastructure, see [Browse Infrastructure](#4).

## Prerequisites

gstack requires **Bun >=1.0.0** as both the runtime and package manager [package.json:11-63](). The project uses Bun for dependency management, test execution, development mode execution, and binary compilation [package.json:11-50]().

```bash
# Install Bun if not already installed
curl -fsSL https://bun.sh/install | bash

# Verify Bun version
bun --version  # Should be >= 1.0.0
```

**Sources:** [package.json:11-63](), [CLAUDE.md:6]()

## Development Environment Overview

The development environment centers around TypeScript source files under `browse/src/` for the fallback browser CLI, a Bun-based build system handling incremental builds and binary compilation, and a multi-tiered testing suite for rapid and thorough validation. It supports interpreted execution via `bun run dev` for fast iteration alongside compiled binaries for production deployment [package.json:12-21]().

### Development Environment Architecture

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        SKILL_PROMPT["Skill_Definitions (.tmpl files)"]
        DOC_SPEC["Documentation & Skill Specs"]
    end

    subgraph "Code_Entity_Space"
        CLI_TS["browse/src/cli.ts"]
        SERVER_TS["browse/src/server.ts"]
        SKILL_GEN["scripts/gen-skill-docs.ts"]
        COMMANDS_REG["browse/src/commands.ts"]
    end
    
    subgraph "Development_Commands"
        BUN_INSTALL["bun install"]
        BUN_DEV["bun run dev"]
        BUN_TEST["bun test"]
        BUN_EVAL["bun run test:evals"]
        BUN_BUILD["bun run build"]
    end
    
    subgraph "Build_Artifacts"
        DIST_BIN["browse/dist/browse (binary)"]
        GEN_SKILLS["**/SKILL.md (generated skills)"]
        VERSION_FILE["browse/dist/.version"]
    end
    
    SKILL_PROMPT --> SKILL_GEN
    SKILL_GEN --> GEN_SKILLS
    
    CLI_TS --> BUN_DEV
    CLI_TS --> BUN_BUILD
    
    BUN_BUILD --> DIST_BIN
    BUN_BUILD --> VERSION_FILE
    
    BUN_TEST --> COMMANDS_REG
    BUN_EVAL --> SERVER_TS
```

This architecture illustrates the flow from human-readable skill templates and docs through automated code generation to the compiled browser binary and test runners that verify code quality and functionality.

**Sources:** [package.json:11-50](), [CLAUDE.md:3-25](), [CLAUDE.md:84-114]()

## Common Development Tasks

| Command              | Purpose                              | Execution Time | Description                                  |
|----------------------|------------------------------------|----------------|----------------------------------------------|
| `bun install`        | Install dependencies                | ~2-5s          | Initial setup of Bun packages and deps [CLAUDE.md:6]() |
| `bun run dev`         | Run CLI in development mode         | ~1-2s          | Hot reload of the browser CLI for quick iteration [package.json:19]() |
| `bun test`            | Run free test suite                 | <2s            | Lightweight static and integration tests before commits [CLAUDE.md:76]() |
| `bun run test:e2e`    | Execute E2E tests                   | ~5-10 minutes  | Full functional tests via agent SDK, using Claude prompts [CLAUDE.md:12]() |
| `bun run test:evals`  | Run paid eval suite (LLM judge + E2E) | ~10 minutes | Quality audits with LLM feedback; cost-associated tests [CLAUDE.md:8]() |
| `bun run build`       | Build docs and compile binaries    | ~10s           | Generates SKILL.md docs, compiles the browse binary [package.json:12]() |
| `bun run gen:skill-docs` | Generate skill docs from templates | ~2s            | Regenerates `SKILL.md` files after `.tmpl` edits [package.json:17]() |
| `bun run skill:check` | Show skill health dashboard        | <5s            | Verifies all skills are valid and consistent [package.json:34]() |

These commands encapsulate typical workflows during development, testing, and deployment preparation.

**Sources:** [package.json:11-50](), [CLAUDE.md:3-25](), [CLAUDE.md:73-82]()

## Developer Workflow Overview

gstack development revolves around editing Markdown skill templates (`.tmpl` files), generating host-specific skills from them, and validating changes through a tiered test system. Modifications to templates propagate immediately in dev mode through symlinks, allowing seamless real-time testing inside AI agent sessions like Claude Code [CONTRIBUTING.md:7-15]().

### Code Change to Pull Request Flow

```mermaid
graph TB
    subgraph "Setup Phase"
        FORK["Fork & Clone gstack Repo"]
        INSTALL["Install dependencies (`bun install`)"]
        DEV_SETUP["Activate dev mode (`bin/dev-setup`)"]
    end

    subgraph "Iteration Phase"
        EDIT_TMPL["Edit `.tmpl` files"]
        GEN_DOCS["Run `bun run gen:skill-docs` to regen SKILL.md"]
        DEV_SKILL["Run `bun run dev:skill` (watch mode)"]
    end

    subgraph "Verification Phase"
        FREE_TEST["Run `bun test` (free tests)"]
        EVAL_SELECT["Run `bun run eval:select` (select tests based on diff)"]
        PAID_EVAL["Run `bun run test:evals` (paid evals & LLM judging)"]
    end

    subgraph "Supporting Entities"
        RESOLVERS["Template resolver modules (`scripts/resolvers/*.ts`)"]
        TOUCHFILES["Touchfile dependencies (`test/helpers/touchfiles.ts`)"]
    end

    FORK --> INSTALL --> DEV_SETUP --> EDIT_TMPL --> GEN_DOCS --> DEV_SKILL
    DEV_SKILL --> FREE_TEST --> EVAL_SELECT --> PAID_EVAL

    RESOLVERS -.-> GEN_DOCS
    TOUCHFILES -.-> EVAL_SELECT
```

This workflow highlights the tight integration between templates, code generation, and automated test selection via touchfiles, enabling efficient changes and confidence in upgrades.

**Sources:** [CLAUDE.md:3-25](), [CONTRIBUTING.md:7-15](), [package.json:11-50]()

## Testing Tiers Overview

gstack employs a layered testing strategy balancing speed, cost, and coverage. Tests are classified by tiers and gated in CI accordingly [CLAUDE.md:73-82](), [CONTRIBUTING.md:125-153]().

| Tier        | Description                                 | Invocation Example         | Cost & Speed                     |
|-------------|---------------------------------------------|---------------------------|---------------------------------|
| Tier 1: Free Validation | Runs frequently on every commit; static checks and lightweight integration tests | `bun test`                 | Fast (<2s), no cost              |
| Tier 2: E2E Agent SDK  | End-to-end tests using agent processes (claude -p), validating runtime workflows | `bun run test:e2e`         | ~5-10m per run, costs approx $3.85 |
| Tier 3: Paid Eval + LLM Judge | In-depth evals scored by LLM judges, diff-based selection, full quality audits | `bun run test:evals`       | ~10m or more; costs approx $4.35 |

Tests are classified as either `gate` (blocking on PRs, run in CI) or `periodic` (executed weekly, manual) to optimize cost and coverage. Diff-based test selection uses `test/helpers/touchfiles.ts` to run only the necessary tests per code change.

**Sources:** [package.json:21-33](), [CLAUDE.md:27-72](), [CONTRIBUTING.md:125-153](), [test/helpers/touchfiles.ts:1-43]()

## Key Development Files and Directories

| File/Directory                | Purpose                                                             | Relevant Code/Function/Entity           |
|------------------------------|---------------------------------------------------------------------|-----------------------------------------|
| `browse/src/commands.ts`      | Central registry of all CLI commands and their implementations     | `COMMAND_REGISTRY` [CLAUDE.md:90]()    |
| `scripts/gen-skill-docs.ts`  | Generates skill Markdown files (`SKILL.md`) from `.tmpl` templates   | CLI command `gen:skill-docs`            |
| `browse/src/server.ts`        | Server process for browse fallback daemon interacting with Chromium | `Bun.serve()` HTTP server [package.json:20]() |
| `test/helpers/touchfiles.ts` | Touchfile definitions controlling test selection based on code diff | `E2E_TOUCHFILES` sets test dependencies |
| `scripts/resolvers/`          | Template resolvers for handling placeholders, preambles, and host transforms | Skills rendering core                  |

These files form the backbone of the development environment and build/test processes.

**Sources:** [package.json:1-50](), [CLAUDE.md:84-132](), [CONTRIBUTING.md:125-153](), [test/helpers/touchfiles.ts:1-43]()

## Relationship Between Natural Language Concepts and Code Components

### Diagram: System Mapping from Skill Concepts to Code Entities

```mermaid
graph LR
    NL_SkillTemplates["Skill Templates (.tmpl)"]
    NL_Docs["SKILL.md Documentation"]
    NL_Commands["Skill Commands (/browse, /review, /ship, etc.)"]

    CE_SkillGen["scripts/gen-skill-docs.ts"]
    CE_SkillDocs["Generated SKILL.md files"]
    CE_BrowseCLI["browse/src/cli.ts"]
    CE_CommandsReg["browse/src/commands.ts"]
    CE_Server["browse/src/server.ts"]

    NL_SkillTemplates --> CE_SkillGen
    CE_SkillGen --> CE_SkillDocs
    NL_Commands --> CE_BrowseCLI
    CE_BrowseCLI --> CE_CommandsReg
    CE_BrowseCLI --> CE_Server
```

This visualization clarifies how human-friendly skill descriptions (templates and docs) correspond to generated Markdown docs and executable CLI code, providing a direct trace from concept to implementation.

**Sources:** [scripts/gen-skill-docs.ts:1-17](), [browse/src/cli.ts:1-100](), [browse/src/commands.ts:1-50](), [browse/src/server.ts:1-100]()

### Diagram: Development Workflow Connecting Editing to Test Execution

```mermaid
graph LR
    Edit["Edit .tmpl files & source code"]
    GenDocs["Generate SKILL.md docs (`gen-skill-docs.ts`)"]
    DevRun["Run with `bun run dev` for hot reload"]
    FreeTests["Run `bun test` (static + integration)"]
    PaidEvals["Run `bun run test:evals` (LLM judge + E2E)"]
    CI["CI Workflow (runs gate tests)"]

    Edit --> GenDocs --> DevRun
    DevRun --> FreeTests --> PaidEvals
    PaidEvals --> CI
```

This end-to-end flow connects code editing and doc generation with local and CI test executions, highlighting the feedback loops for fast iteration and high confidence.

**Sources:** [CONTRIBUTING.md:7-15](), [CLAUDE.md:73-82](), [package.json:11-50]()

## Next Steps

To dive deeper into development topics, consult these child pages:

- **[Development Workflow](#5.1)** — Environment setup, dev mode activation (`bin/dev-setup`), live skill reloading, and developer manuals [bin/dev-setup:1-128](), [CONTRIBUTING.md:7-15]().

- **[Build System](#5.2)** — Build processes: shell scripts like `scripts/build.sh`, `build-cso.sh`, compiled browse/design/pdf/diagram binaries, Playwright installation, and font management [package.json:11-50]().

- **[Testing](#5.3)** — Testing strategy details: four-tier test system, sharded runners, diff-based selection, skill validation, and CI integration [test/helpers/touchfiles.ts:1-43]().

- **[Project Structure](#5.4)** — Codebase layout including skill directories, browse CLI, libraries, scripts, hosts, tests, and Chrome extension [CLAUDE.md:84-132]().

- **[Skill Template System](#5.5)** — Template pipeline, RESOLVERS logic, host-specific rendering, carved skill generation, and integrity guards [scripts/gen-skill-docs.ts:1-17]().

- **[Shared Libraries (lib/)](#5.6)** — Description of reusable TypeScript helper modules (jsonl-store, context-bill, claude-code integration, etc.).

By exploring these pages, developers gain a complete understanding of how to effectively contribute to and extend gstack.

---

**Sources:**  
[CONTRIBUTING.md:7-15](), [CLAUDE.md:3-132](), [package.json:1-63](), [scripts/gen-skill-docs.ts:1-17](), [test/helpers/touchfiles.ts:1-43](), [browse/src/cli.ts:1-100](), [browse/src/commands.ts:1-50](), [browse/src/server.ts:1-100]()

---

