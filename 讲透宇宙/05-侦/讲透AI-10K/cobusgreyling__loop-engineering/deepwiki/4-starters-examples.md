<!-- source: DeepWiki mcp.deepwiki.com · repo cobusgreyling/loop-engineering · page 4 Starters & Examples · fetched 2026-11-19 -->

# Starters & Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/cursor/daily-triage.md](examples/cursor/daily-triage.md)
- [examples/windsurf/README.md](examples/windsurf/README.md)
- [examples/windsurf/daily-triage.md](examples/windsurf/daily-triage.md)
- [patterns/README.md](patterns/README.md)
- [patterns/registry.yaml](patterns/registry.yaml)
- [starters/README.md](starters/README.md)

</details>



The `loop-engineering` repository provides a collection of ready-to-use scaffolds and cross-tool examples designed to accelerate the deployment of autonomous control loops. These resources bridge the gap between abstract patterns and concrete implementations in specific agent environments like Grok, Claude Code, and Codex.

## Starters: Copy-and-Run Scaffolds

The `starters/` directory contains "clone-and-run" scaffolds for various Readiness Levels (L1-L2). These are structured to be copied directly into a project root or initialized via the `loop-init` CLI tool [starters/README.md:1-8]().

### Minimal Loop Starters (L1)
The minimal starters focus on **Daily Triage**, the recommended entry point for any project. They establish a "report-only" (L1) cadence where the agent identifies issues and updates a `STATE.md` file without making code changes [starters/README.md:10-18]().

| Tool | Starter Directory | Key Components |
| :--- | :--- | :--- |
| **Grok** | `starters/minimal-loop/` | `.grok/skills/loop-triage`, `STATE.md`, `LOOP.md` |
| **Claude** | `starters/minimal-loop-claude/` | `.claude/skills/`, `.claude/agents/` |
| **Codex** | `starters/minimal-loop-codex/` | `.codex/skills/`, `.codex/agents/` |
| **Opencode** | `starters/minimal-loop-opencode/` | `skills/`, `AGENTS.md` |

### L2 Assisted Patterns
For teams ready to graduate to automated fixes, the repository provides starters for complex patterns. These include multi-tool skills and defined state schemas for tracking attempts and failures [starters/README.md:19-35]().

*   **PR Babysitter**: Automates PR triage and assisted fixes [starters/pr-babysitter/]() / [starters/pr-babysitter-opencode/]().
*   **CI Sweeper**: Reacts to CI failures with a defined "Flake Policy" [starters/ci-sweeper/]() / [starters/ci-sweeper-opencode/]().
*   **Dependency Sweeper**: Handles safe, patch-only updates [starters/dependency-sweeper/]().
*   **Post-Merge Cleanup**: Manages technical debt follow-ups [starters/post-merge-cleanup/]().
*   **Changelog Drafter**: Scans merged PRs to draft release notes [starters/changelog-drafter/]().

For details on how to use these scaffolds, see [Starters: Copy-and-Run Scaffolds](#4.1).

### From Natural Language Intent to Code Scaffolds
The following diagram illustrates how a user's intent to start a specific loop pattern maps to the files provided in the `starters/` directory.

**Intent-to-Scaffold Mapping**
```mermaid
graph TD
    subgraph "Natural Language Intent"
        A["'I want to triage issues daily'"]
        B["'I want to fix CI failures'"]
    end

    subgraph "Code Entity Space (starters/)"
        direction TB
        S1["minimal-loop/STATE.md"]
        S2["minimal-loop/.grok/skills/loop-triage/SKILL.md"]
        S3["ci-sweeper/ci-sweeper-state.md"]
        S4["ci-sweeper/.grok/skills/ci-triage/SKILL.md"]
    end

    A --> S1
    A --> S2
    B --> S3
    B --> S4
```
Sources: [starters/README.md:10-35](), [patterns/registry.yaml:26-67]()

---

## Examples by Tool

The `examples/` directory demonstrates how the same architectural patterns are implemented across different tool surfaces. While the core logic (skills and state schemas) remains consistent, the orchestration (scheduling and invocation) varies by tool [examples/README.md:1-3]().

### The Primitives Matrix
The `primitives-matrix.md` serves as the Rosetta Stone for tool-specific implementations, mapping capabilities like "Scheduling" or "Sub-agents" to specific tool commands like `/loop` (Grok/Claude) or "Automations" (Codex).

### Cross-Tool Coverage
The repository provides implementation examples for all major patterns across various surfaces, including IDE-based tools like Cursor and Windsurf [examples/README.md:5-15]().

| Pattern | Grok | Claude | Codex | Windsurf | Cursor | Opencode | GH Actions |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Daily Triage** | [grok/](./examples/grok/daily-triage.md) | [claude-code/](./examples/claude-code/daily-triage.md) | [codex/](./examples/codex/daily-triage.md) | [windsurf/](./examples/windsurf/daily-triage.md) | [cursor/](./examples/cursor/daily-triage.md) | [opencode/](./examples/opencode/daily-triage.md) | [github-actions/](./examples/github-actions/daily-triage.yml) |

For details on tool-specific configurations and the MCP cookbook, see [Examples by Tool: Grok, Claude Code, Codex, Opencode, OpenClaw & GitHub Actions](#4.2).

### Tool Surface Mapping
This diagram bridges the conceptual "Loop" to the specific code entities used to invoke them across different platforms.

**Tool Invocation Mapping**
```mermaid
graph LR
    subgraph "Logical Loop"
        L["Daily Triage Pattern"]
    end

    subgraph "Tool Surface (Code Entities)"
        G["Grok/Claude: /loop 1d"]
        X["Codex: Automations Tab"]
        W["Windsurf: .windsurf/workflows/daily-triage.md"]
        C["Cursor: .cursor/rules/loop-triage/"]
        A["GHA: .github/workflows/daily-triage.yml"]
    end

    L --> G
    L --> X
    L --> W
    L --> C
    L --> A
```
Sources: [examples/README.md:21-29](), [examples/windsurf/daily-triage.md:5-11](), [examples/cursor/daily-triage.md:5-12]()

---

## Usage Workflow

The recommended path for utilizing these resources involves a three-step process:

1.  **Initialize**: Use `loop-init` to scaffold a pattern [starters/README.md:3-8]().
    ```bash
    npx @cobusgreyling/loop-init . --pattern daily-triage --tool grok
    ```
2.  **Audit**: Run `loop-audit` to ensure the project meets the readiness criteria for that pattern [starters/README.md:39-41]().
    ```bash
    npx @cobusgreyling/loop-audit . --suggest
    ```
3.  **Learn**: Reference the `patterns/` directory to understand the goals and risks associated with specific patterns [patterns/README.md:1-24]().

Sources: [starters/README.md:1-42](), [examples/README.md:1-42](), [patterns/README.md:1-37](), [patterns/registry.yaml:1-151]()

---

