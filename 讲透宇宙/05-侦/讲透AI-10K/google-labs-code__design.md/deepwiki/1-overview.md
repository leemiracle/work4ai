<!-- source: DeepWiki mcp.deepwiki.com · repo google-labs-code/design.md · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [PHILOSOPHY.md](PHILOSOPHY.md)
- [README.md](README.md)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/commands/export-exit-code.test.ts](packages/cli/src/commands/export-exit-code.test.ts)

</details>



The `design.md` project provides a format specification and a set of tools designed to describe visual identities to coding agents. It bridges the gap between human design rationale and machine-executable design tokens by combining YAML frontmatter with Markdown prose [README.md:1-10]().

## Purpose and Scope

The core philosophy of `design.md` is to provide agents with a persistent, structured understanding of a design system. While design tokens (YAML) provide exact values for colors, typography, and spacing, the prose (Markdown) explains the "why" behind those values, guiding the agent in how to apply them correctly across a UI [README.md:7-10]().

The project prioritizes clarity of intent over raw precision; a specific design reference (e.g., "A 1970s graduate lecture handout") carries more useful architectural information for an LLM than a list of adjectives [PHILOSOPHY.md:48-53]().

### The Dual-Structure Document

A standard `DESIGN.md` file is divided into two layers:
1.  **YAML Frontmatter**: Machine-readable tokens including `colors`, `typography`, `rounded`, `spacing`, and `components` [README.md:102-119](). It also supports an `omitted` key to explicitly skip standard sections [README.md:116]().
2.  **Markdown Body**: Human-readable rationale organized into canonical `##` sections (Overview, Colors, Typography, Layout, etc.) [README.md:130-143]().

For a detailed breakdown of the format, see [The DESIGN.md Format](#2).

Sources: [README.md:1-15](), [PHILOSOPHY.md:1-18](), [README.md:112-128]()

## System Architecture

The project is built as a monorepo containing the CLI tool, specification documentation, and examples. The following diagram illustrates how the CLI interacts with a `DESIGN.md` file to produce various outputs.

**Diagram: design.md Processing Pipeline**

```mermaid
graph TD
    subgraph "Natural Language & Design Space"
        Doc["DESIGN.md File"]
        Prose["Markdown Prose (Rationale)"]
    end

    subgraph "Code Entity Space (@google/design.md CLI)"
        CLI["packages/cli/src/index.ts"]
        Lint["lint command"]
        Diff["diff command"]
        Export["export command"]
        Spec["spec command"]
    end

    subgraph "Output Space"
        Findings["JSON Findings (WCAG/Structure)"]
        Tailwind["Tailwind JSON/CSS (v3 & v4)"]
        DTCG["W3C DTCG tokens.json"]
        CSSVars["CSS Variables (:root)"]
        Regressions["Regression Report"]
    end

    Doc --> CLI
    CLI --> Lint
    CLI --> Diff
    CLI --> Export
    CLI --> Spec

    Lint --> Findings
    Diff --> Regressions
    Export --> Tailwind
    Export --> DTCG
    Export --> CSSVars
```

Sources: [packages/cli/package.json:25-38](), [README.md:52-88](), [packages/cli/src/commands/export-exit-code.test.ts:35-45]()

## Monorepo Organization

The project uses a monorepo structure managed by `Turbo` and `Bun` (version ≥ 1.3.9) [package.json:4-19]().

| Directory | Description |
| :--- | :--- |
| `packages/cli` | The primary `@google/design.md` package containing the linter, exporter, and CLI binary. Supports `design.md` and `designmd` bin aliases [packages/cli/package.json:1-28](). |
| `docs/` | Contains the generated format specification (`spec.md`) [README.md:99](). |
| `examples/` | Sample design systems (e.g., Atmospheric Glass, Paws and Paths) used for testing and demonstration [README.md:11-48](). |
| `.agents/` | Skill definitions and DX rubrics for AI agents interacting with the codebase. |

**Diagram: Monorepo Dependency Graph**

```mermaid
graph LR
    subgraph "Root Workspace [design-monorepo]"
        Root["package.json"]
        Turbo["turbo.json"]
    end

    subgraph "Packages"
        CLI["@google/design.md (packages/cli)"]
        Linter["linter/ (Internal API)"]
    end

    subgraph "Runtimes & Distribution"
        Bun["Bun (Runtime/Test/Build)"]
        Node["Node.js >= 18.0.0"]
        NPM["NPM Registry"]
    end

    Root --> CLI
    Turbo --> CLI
    CLI --> Bun
    CLI --> Node
    CLI --> NPM
```

For a deeper dive into the folder structure and build pipeline, see [Repository Structure](#1.2).

Sources: [package.json:1-19](), [packages/cli/package.json:1-40](), [bun.lock:1-41]()

## Key Capabilities

The `design.md` toolset provides four primary commands accessible via the CLI:

*   **`lint`**: Validates structural correctness, catches broken token references, and checks WCAG contrast ratios. It returns a non-zero exit code if errors are found [README.md:56-71](), [packages/cli/src/commands/export-exit-code.test.ts:41-44]().
*   **`diff`**: Compares two versions of a design system to detect token-level changes and findings regressions [README.md:75-95]().
*   **`export`**: Transforms tokens into formats like Tailwind (v3/v4), W3C DTCG, or CSS Variables. Export succeeds (exit code 0) even if lint findings are present, provided the output can be generated [packages/cli/src/commands/export-exit-code.test.ts:35-39]().
*   **`spec`**: Outputs the format specification or the active linting rules table for use in agent prompts [README.md:200-210]().

For installation and quick-start instructions, see [Getting Started](#1.1).

Sources: [packages/cli/package.json:25-38](), [README.md:52-88](), [packages/cli/src/commands/export-exit-code.test.ts:1-45]()

---

