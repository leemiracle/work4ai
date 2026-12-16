<!-- source: DeepWiki mcp.deepwiki.com · repo google-labs-code/design.md · page 3 CLI Reference · fetched 2026-11-19 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [packages/cli/src/commands/export-exit-code.test.ts](packages/cli/src/commands/export-exit-code.test.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/linter/spec-gen/spec-helpers.ts](packages/cli/src/linter/spec-gen/spec-helpers.ts)
- [packages/cli/src/version.test.ts](packages/cli/src/version.test.ts)
- [packages/cli/src/version.ts](packages/cli/src/version.ts)

</details>



The `@google/design.md` CLI is an agent-first tool designed to act as the "hands and eyes" for design system work within a codebase [packages/cli/src/index.ts:27-27](). It provides a suite of commands to validate, compare, and transform `DESIGN.md` files into machine-readable formats like Tailwind configurations, CSS Variables, or W3C Design Tokens.

The CLI is built using the `citty` framework and supports standard I/O conventions, including reading from `stdin` and outputting structured JSON or Markdown [packages/cli/src/index.ts:16-16]().

### Command Architecture
The CLI is organized into four primary sub-commands, each handling a specific stage of the design system lifecycle.

| Command | Purpose | Primary Output |
| :--- | :--- | :--- |
| `lint` | Validates `DESIGN.md` against the specification and design best practices. | JSON Finding Report |
| `diff` | Compares two design systems to identify added, removed, or modified tokens. | Change Delta (JSON/Text) |
| `export` | Transforms the design system into platform-specific configurations. | Tailwind / CSS / DTCG |
| `spec` | Provides introspection into the `DESIGN.md` format and active rules. | Markdown/JSON Spec |

**Sources:** [packages/cli/src/index.ts:23-35](), [README.md:52-95]()

---

### Shared Conventions

#### Installation and Windows Aliasing
The CLI is published as `@google/design.md`. On Windows, the `.md` suffix can conflict with file associations. Users should use the `designmd` alias when running via `npx` to ensure reliable execution [README.md:185-214]().

```bash
# Cross-platform safe execution
npx -p @google/design.md designmd lint DESIGN.md
```

#### Input Handling
All commands that require a file path (e.g., `lint`, `diff`, `export`) support reading from `stdin` by passing `-` as the file argument. If a file cannot be read, the CLI exits with code `2`.

#### Output Formats and Exit Codes
The CLI defaults to JSON output to ensure compatibility with LLM agents and automated pipelines. 
- **Success:** Commands return exit code `0`. Notably, `export` returns `0` even if the source file has lint findings, provided the transformation itself succeeds [packages/cli/src/commands/export-exit-code.test.ts:35-39]().
- **Validation Failure:** `lint` returns `1` if any errors are found [packages/cli/src/commands/export-exit-code.test.ts:41-44]().
- **Regression:** `diff` returns `1` if the `--regression` flag is used and findings have worsened [README.md:76-95]().

**Sources:** [README.md:203-214](), [packages/cli/src/commands/export-exit-code.test.ts:27-45]()

---

### Sub-Commands

#### lint
The `lint` command parses a `DESIGN.md` file and runs it through the internal rule runner. It checks for broken references, missing required sections, and accessibility issues like contrast ratios [README.md:52-71](). For details, see [lint command](#3.1).

#### diff
The `diff` command calculates the delta between two `DESIGN.md` states. It identifies changes in colors, typography, spacing, and shapes, outputting a summary of added, removed, or modified tokens [README.md:73-95](). For details, see [diff command](#3.2).

#### export
The `export` command converts the resolved design system into downstream formats. Supported formats include `--format tailwind` (v3 JSON), `--format css-tailwind` (v4 CSS), `--format dtcg` (W3C tokens.json), and `--format css-vars` (CSS custom properties) [README.md:169-172](). For details, see [export command](#3.3).

#### spec
The `spec` command serves as a self-documenting interface. It can print the full format specification or a table of the currently active linting rules by appending the `--rules` flag [packages/cli/src/linter/spec-gen/spec-helpers.ts:73-82](). For details, see [spec command](#3.4).

**Sources:** [packages/cli/src/index.ts:18-21](), [packages/cli/src/linter/spec-gen/spec-helpers.ts:34-71]()

---

### Data Flow & Entity Mapping

#### CLI Command Routing
This diagram shows how `citty` routes the `main` entry point to specific command handlers.

```mermaid
graph TD
  subgraph "CLI Entry Space"
    BIN["bin: design.md / designmd"] -- "invokes" --> MAIN["packages/cli/src/index.ts: main"]
  end

  subgraph "Command Entity Space"
    MAIN -- "subCommands" --> LINT["commands/lint.ts: lintCommand"]
    MAIN -- "subCommands" --> DIFF["commands/diff.ts: diffCommand"]
    MAIN -- "subCommands" --> EXPORT["commands/export.ts: exportCommand"]
    MAIN -- "subCommands" --> SPEC["commands/spec.ts: specCommand"]
  end

  subgraph "Internal Logic"
    LINT -- "calls" --> RL["linter/index.ts: lint()"]
    EXPORT -- "uses" --> EMIT["linter/emitters/: EmitterHandlers"]
    SPEC -- "loads" --> HELP["linter/spec-gen/spec-helpers.ts: getSpecContent"]
  end
```
**Sources:** [packages/cli/src/index.ts:23-35](), [packages/cli/src/linter/spec-gen/spec-helpers.ts:34-40]()

#### Version and Spec Resolution
The CLI resolves its own version and the `spec.md` definition using deterministic path strategies to work across development and bundled environments.

```mermaid
graph LR
  subgraph "Natural Language Space"
    VER["CLI Version"]
    SPEC_MD["Format Specification"]
  end

  subgraph "Code Entity Space"
    VERSION_TS["version.ts: VERSION"] -- "reads" --> PKG_JSON["package.json"]
    PKG_JSON --> VER
    
    HELPERS["spec-helpers.ts: getSpecContent"] -- "Strategy 1: Bundled" --> BUNDLE["dist/spec.md"]
    HELPERS -- "Strategy 2: Dev" --> DOCS["docs/spec.md"]
    BUNDLE & DOCS --> SPEC_MD
  end
```
**Sources:** [packages/cli/src/version.ts:31-40](), [packages/cli/src/linter/spec-gen/spec-helpers.ts:34-71]()

---

