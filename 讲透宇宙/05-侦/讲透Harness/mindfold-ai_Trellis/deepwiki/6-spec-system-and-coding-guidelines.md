<!-- source: DeepWiki mcp.deepwiki.com · repo mindfold-ai/Trellis · page 6 Spec System and Coding Guidelines · fetched 2026-11-13 -->

# Spec System and Coding Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trellis/spec/cli/backend/commands-ablate.md](.trellis/spec/cli/backend/commands-ablate.md)
- [.trellis/spec/cli/backend/commands-uninstall.md](.trellis/spec/cli/backend/commands-uninstall.md)
- [.trellis/spec/cli/backend/index.md](.trellis/spec/cli/backend/index.md)
- [.trellis/spec/cli/backend/uninstall-scrubbers.md](.trellis/spec/cli/backend/uninstall-scrubbers.md)
- [.trellis/spec/guides/cross-platform-thinking-guide.md](.trellis/spec/guides/cross-platform-thinking-guide.md)
- [.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/check.jsonl](.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/check.jsonl)
- [.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/design.md](.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/design.md)
- [.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/implement.jsonl](.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/implement.jsonl)
- [.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/implement.md](.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/implement.md)
- [.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/prd.md](.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/prd.md)
- [.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/research/castforge-comparison.md](.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/research/castforge-comparison.md)
- [.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/research/final-review.md](.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/research/final-review.md)
- [packages/cli/src/configurators/opencode.ts](packages/cli/src/configurators/opencode.ts)
- [packages/cli/src/templates/markdown/spec/guides/cross-platform-thinking-guide.md.txt](packages/cli/src/templates/markdown/spec/guides/cross-platform-thinking-guide.md.txt)

</details>



The Trellis Spec System is a curated collection of machine-readable and human-readable markdown files under the `.trellis/spec/` directory. These specs define project-specific coding standards, architectural conventions, and workflows, serving as the **Single Source of Truth** (SSOT) for AI-assisted development within the codebase [.trellis/spec/cli/backend/index.md:9-10](). They are dynamically aggregated and auto-injected into AI coding sessions, ensuring the AI agent and developers share a common understanding of conventions and quality expectations.

This is a parent page. Below is a high-level overview of the spec system, its structural organization, and its runtime role. For deep technical details, refer to the child pages: [Backend and Script Conventions](#6.1), [Unit Test Conventions and Thinking Guides](#6.2), and [Docs-Site Spec and Documentation Workflow](#6.3).

Sources: [.trellis/spec/cli/backend/index.md:9-10]()

---

## Overview of `.trellis/spec/`

Specs are organized by package and layer to target distinct concerns and platform domains. This modular organization enables Trellis to selectively include relevant specs into AI context depending on the active package or development phase.

### Spec Directory Structure and Scope

| Directory | Purpose | Representative Files |
|---|---|---|
| `cli/backend/` | Backend Python script standards and CLI logic | `directory-structure.md`, `script-conventions.md`, `migrations.md`, `quality-guidelines.md`, `platform-integration.md` |
| `cli/unit-test/` | Unit and integration test guidelines, mock and assertion patterns | `conventions.md`, `mock-strategies.md`, `integration-patterns.md` |
| `docs-site/` | Documentation site style guide and release workflow | `style-guide.md`, `sync-on-change.md`, `mdx-guidelines.md` |
| `guides/` | Cross-cutting "Thinking Guides" to head off common pitfalls | `cross-platform-thinking-guide.md`, `cross-layer-thinking-guide.md`, `code-reuse-thinking-guide.md` |

The Trellis spec system distinguishes between:

- **Static Specs**: Stable project rules and implementation conventions maintained as markdown artifacts.
- **Thinking Guides**: Dynamic checklists and cross-cutting best practice summaries designed to catch implicit assumptions or lapses in reasoning, notably for cross-platform and code reuse issues.

These are injected into AI sessions to influence prompt construction and decision-making biases.

Sources: [.trellis/spec/cli/backend/index.md:13-37](), [.trellis/spec/guides/cross-platform-thinking-guide.md:1-183]()

---

## Thinking Guides

Thinking Guides in `.trellis/spec/guides/` compile distilled knowledge about recurrent complexities faced by developers and AI agents, aiming to reduce technical debt and defects.

### Key Thinking Guides

- **Cross-Platform Thinking Guide**: Addresses frequent implicit platform assumptions causing bugs. Topics include Python interpreter resolution (`python3` vs `python`), path separator normalization, line endings, and command availability disparities between macOS/Linux and Windows. It enforces usage of `pathlib.Path` in Python and a centralized `toPosix()` utility in TypeScript when logical paths cross OS boundaries or are persisted [.trellis/spec/guides/cross-platform-thinking-guide.md:3-183]().
- **Code Reuse Thinking Guide**: Encourages thorough search for existing logic before adding new code, and adherence to Trellis synchronization rules such as a single registration point for scripts in `packages/cli/src/templates/trellis/index.ts`.
- **Exhaustive Logic Guide**: Enforces exhaustive branching in TypeScript and Python control flow to prevent silent failures or forgotten cases, especially when extending platforms or workflow statuses.
- **Filesystem Safety Guide**: Codifies the Atomic Write paradigm — writing first to a temp file in the target directory and then renaming atomically — to avoid partial writes corrupting durable state [.trellis/spec/cli/backend/filesystem-safety.md:13-20]().
- **Workflow Continuity**: The Workflow-State Contract spec describes `[workflow-state:STATUS]` breadcrumb syntax, lifecycle hooks, and per-turn state handling ensuring robust workflow transitions [.trellis/spec/cli/backend/index.md:27]().

These guides form cognitive scaffolding and AI prompt checklists to improve cross-layer consistency and recall.

Sources: [.trellis/spec/guides/cross-platform-thinking-guide.md:1-183](), [.trellis/spec/cli/backend/filesystem-safety.md:13-20](), [.trellis/spec/cli/backend/index.md:27]()

---

## Script and Backend Conventions

Trellis backs most internal automation and platform integration on Python 3.9+ scripts living under `.trellis/scripts/`. These scripts follow rigorous architectural conventions to remain dependency-free, portable, and standardized [.trellis/spec/cli/backend/index.md:18]().

### Script Architecture Overview

- **Tiered Python Module Design**: Core shared utilities are isolated in `common/` modules (e.g., `common/paths.py`, `common/io.py`) that provide path safety, atomic writes, and task/session management abstractions.
- **Dogfood Twin Sync**: The `.trellis/scripts/` directory containing runtime Python code must be byte-identical to the corresponding `packages/cli/src/templates/trellis/scripts/` copy, ensuring that the implementation shipped by the CLI and run internally remains fully synchronized with the checked-in source.
- **Atomic Write Enforcement**: All durable file writes are performed using the atomic pattern (temp file within target dir + `os.replace`) to guarantee crash-safe updates [.trellis/spec/cli/backend/filesystem-safety.md:13-20]().

### Bridge Between Natural Language Conventions and Code Entities

Natural Language Space to Code Entity Space: Script Architecture
```mermaid
graph TD
    subgraph Natural_Language_Space_Conventions
        AtomicWrite["Atomic Write Rule"]
        SafePath["Path & Name Safety"]
        ScriptSync["Dogfood Twin Sync"]
        PythonStdLib["Python 3.9+ Standard Library Only"]
    end

    subgraph Code_Entity_Space_Scripts
        PythonScriptsDir[".trellis/scripts/"]
        TemplateScriptsDir["packages/cli/src/templates/trellis/scripts/"]
        CommonIO["common/io.py"]
        CommonPaths["common/paths.py"]
        CommonTaskUtils["common/task_utils.py"]
        AddSessionPy["add_session.py"]
        AtomicWriteUtil["writeFileAtomic (TypeScript)"]

        PythonScriptsDir -->|"Byte-identical"| TemplateScriptsDir
        PythonStdLib --> PythonScriptsDir
        AtomicWrite --> CommonIO
        AtomicWrite --> AtomicWriteUtil
        SafePath --> CommonPaths
        SafePath --> CommonTaskUtils
        CommonIO -->|"Used by"| AddSessionPy
    end
```

Sources: [.trellis/spec/cli/backend/script-conventions.md:9-78](), [.trellis/spec/cli/backend/filesystem-safety.md:13-20]()

---

## AI Session Injection of Specs

Specs are not passive documentation but actively injected into developer AI sessions, enabling agents to dynamically adapt their behavior to project conventions.

1. **Platform Detection & Python Command Resolution**: The spec system contains logic to detect the platform context and resolve the correct Python invocation command (`python3`, `python`, or platform-specific executables) dynamically, abstracted via placeholders like `{{PYTHON_CMD}}` in templates [.trellis/spec/guides/cross-platform-thinking-guide.md:45-58]().
2. **Markdown Aggregation**: Scripts like `get_context.py` scan `.trellis/spec/` subdirectories and compile relevant markdown files into the AI prompt context according to current session mode flags (e.g., `--mode packages`).
3. **Placeholder Expansion**: During config provisioning, placeholders in templates are replaced with platform-aware values, ensuring cross-OS correctness and clean runtime execution.
4. **Workflow-State Breadcrumb Injection**: The `[workflow-state:STATUS]` blocks in `.trellis/workflow.md` serve as the canonical state model for Trellis workflows, injected turn-wise by `inject-workflow-state.py`.
5. **Task Context Inclusion**: The `task.py` command can curate implementation and check spec fragments into JSONL manifests (`implement.jsonl`, `check.jsonl`) that are injected as context for sub-agents to specialize behavior.

### Spec to AI Session Injection Flow

Natural Language Space to Code Entity Space: Spec Injection
```mermaid
graph LR
    subgraph Natural_Language_Space_Docs
        SpecMD[".trellis/spec/cli/backend/*.md"]
        GuideMD[".trellis/spec/guides/*.md"]
        WorkflowMD[".trellis/workflow.md"]
        TaskContext["implement.jsonl / check.jsonl"]
    end

    subgraph Code_Entity_Space_Scripts
        CtxPy["get_context.py"]
        WorkflowState["inject-workflow-state.py"]
        TaskPy["task.py"]
        PythonCmdResolver["getPythonCommand()"]
        PlaceholderReplacer["replacePlaceholders()"]
    end

    SpecMD --> CtxPy
    GuideMD --> CtxPy
    WorkflowMD --> WorkflowState
    TaskContext --> TaskPy
    PythonCmdResolver -->|"Determines"| PlaceholderReplacer
    PlaceholderReplacer -->|"Applies to"| CtxPy
    CtxPy --> AISession["AI Session (Claude/Cursor/OpenCode)"]
    WorkflowState --> AISession
    TaskPy --> AISession
```

Sources: [.trellis/spec/guides/cross-platform-thinking-guide.md:45-58]()

---

## Child Pages

For detailed technical coverage of each major aspect of the spec system, see the following child pages:

- **[Backend and Script Conventions](#6.1)** — Details backend spec files: directory-structure, platform-integration, script-conventions, filesystem-safety, migrations, quality-guidelines, and the Python script architecture used by Trellis itself.
- **[Unit Test Conventions and Thinking Guides](#6.2)** — Covers the unit-test spec, the guides/ directory (cross-layer, cross-platform, code-reuse thinking guides), and how guides act as AI checklists.
- **[Docs-Site Spec and Documentation Workflow](#6.3)** — Covers `.trellis/spec/docs-site/` (style guide, release lifecycle, sync-on-change, config/plugin guidelines) and the changelog/docs gating scripts used before release.

Sources: [.trellis/spec/cli/backend/index.md:17-30]()

---

