<!-- source: DeepWiki mcp.deepwiki.com · repo rtk-ai/rtk · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/contributing/ARCHITECTURE.md](docs/contributing/ARCHITECTURE.md)
- [docs/contributing/CODING_PRACTICES.md](docs/contributing/CODING_PRACTICES.md)
- [docs/guide/getting-started/configuration.md](docs/guide/getting-started/configuration.md)
- [docs/usage/FEATURES.md](docs/usage/FEATURES.md)
- [src/cmds/README.md](src/cmds/README.md)
- [src/cmds/git/README.md](src/cmds/git/README.md)
- [src/core/README.md](src/core/README.md)
- [src/core/arg_tokenizer/differential.rs](src/core/arg_tokenizer/differential.rs)
- [src/core/arg_tokenizer/frozen.rs](src/core/arg_tokenizer/frozen.rs)
- [src/core/config.rs](src/core/config.rs)
- [src/discover/fish_script.rs](src/discover/fish_script.rs)
- [tests/fish_wrap_test.rs](tests/fish_wrap_test.rs)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts used within the RTK (Rust Token Killer) project. It is intended to help onboarding engineers understand the technical vocabulary and implementation patterns used to achieve 60–90% token reduction in LLM contexts.

Sources: [README.md:1-46](), [CLAUDE.md:5-15](), [docs/usage/FEATURES.md:1-20]()

---

## Core Domain Concepts & Architecture Terms

### Proxy Pattern
RTK operates as a **CLI Proxy**. Instead of the LLM (or a coding agent like Claude Code) executing a command like `git status` directly, the command is intercepted or explicitly routed through RTK. RTK executes the underlying tool, captures the output, applies filters, and returns a compressed version to the LLM. 
*   **Implementation**: CLI routing is handled in `src/main.rs` via a Clap `Commands` enum dispatched to specialized filter modules in `src/cmds/*/`.
*   Sources: [CLAUDE.md:67-70](), [docs/usage/FEATURES.md:42-45]()

### Editions (`rtk`, `rtk-oss`, `rtk-proxy`)
RTK ships as three distinct download artifacts with different licensing and capabilities:
*   `rtk`: Dual-licensed under Apache-2.0 and BUSL-1.1; contains the hook core, all command filters, and the compression engine.
*   `rtk-oss`: Licensed under Apache-2.0 only; contains the hook core and command filters without the proprietary compression engine.
*   `rtk-proxy`: Licensed under BUSL-1.1; a separate proxy daemon workspace that intercepts provider API traffic to align prompt caches and compress payloads.
*   Sources: [README.md:96-138](), [CLAUDE.md:105-112]()

### Token Estimation (`bytes / 4`)
RTK uses a fast heuristic of 4 characters per token (`bytes / 4`) rather than bundling a heavy tokenizer library. This keeps startup overhead under 10ms while providing reliable relative percentages for savings dashboards (`rtk gain`).
*   **Implementation**: Implemented via `count_tokens` utilities and recorded in the tracking database.
*   Sources: [README.md:70-78](), [src/core/README.md:128-142]()

### Filtering Strategies
RTK applies four core strategies depending on the command type:
1.  **Smart Filtering**: Removes boilerplate, comments, and excessive whitespace (e.g., `rtk ls` turning into a compact tree).
2.  **Grouping**: Aggregates items by directory, error type, or rule (e.g., tests grouped by file).
3.  **Truncation**: Keeps relevant context while cutting redundancy (e.g., condensed diffs).
4.  **Deduplication**: Collapses repeated log lines with counters (`error x42`).
*   Sources: [docs/usage/FEATURES.md:46-52]()

### `never_worse` Output Guard
A safety guarantee implemented in `src/core/guard.rs` that ensures filtered output is never larger than raw output. If a filter produces more data than the original command (or if the filtered size exceeds raw size), RTK falls back to printing the raw output unmodified.
*   **Implementation**: `guard::never_worse(raw, filtered)` evaluated before output emission.
*   Sources: [CONTRIBUTING.md:46-53](), [docs/contributing/TECHNICAL.md:1-20]()

---

## Rewrite System & Argument Parsing Jargon

### Classification
The result of analyzing a raw command string through the rewrite discovery engine. A command is classified as `Supported` (rewritten to an `rtk` subcommand), `Unsupported` (passed through normally), or `Ignored`.
*   **Implementation**: Defined in `src/discover/registry.rs`.
*   Sources: [src/discover/registry.rs:1-31]()

### Rewrite Registry and Rules
The rule-matching engine (`src/discover/rules.rs` and `src/discover/registry.rs`) that maps raw shell command patterns (e.g., `git status`) to their corresponding RTK proxy handlers (`rtk git status`).
*   Sources: [src/discover/rules.rs:1-60](), [src/discover/registry.rs:32-104]()

### Transparent Prefixes
Command prefixes like `docker exec mycontainer`, `direnv exec .`, `poetry run`, `bundle exec`, or environment variable assignments (`VAR=val`) that sit in front of a command. RTK transparently strips them during classification, routes the inner command to the correct filter, and re-prepends the prefix on the rewritten command.
*   **Implementation**: Configured via `hooks.transparent_prefixes` in `config.toml`.
*   Sources: [src/core/config.rs:125-146](), [src/discover/registry.rs:56-88]()

### Argument Tokenizer & Dialects
A shared classifier located in `src/core/arg_tokenizer.rs` that tokenizes command arguments while respecting flag semantics. It supports multiple CLI parsing **Dialects** (`Posix`, `MSBuild`, `CommonsCli`, `GoFlag`) to correctly distinguish flags, attached values (`--flag=val`), short clusters (`-rn`), and positionals past `--`.
*   **Implementation**: `src/core/arg_tokenizer.rs` with differential and frozen grammar test suites.
*   Sources: [src/core/README.md:143-150]()

---

## Hook & Agent Integration Jargon

### Hook
A shell script, TypeScript/Python plugin, or host configuration integration that intercepts tool executions in coding agents (Claude Code, Cursor, Copilot, Gemini, etc.) to perform automatic command rewriting before execution.
*   **Implementation**: Managed by `src/hooks/` and `rtk init`.
*   Sources: [src/main.rs:3](), [src/hooks/permissions.rs:1-25]()

### HookDecision
The recorded outcome of a `PreToolUse` hook invocation for a single tool call, capturing whether a command was rewritten, allowed, denied, or bypassed, which is subsequently written to the SQLite tracking database.
*   Sources: [src/core/README.md:63-87]()

### PermissionVerdict
The evaluated security outcome when checking a command against an agent's configuration rules (precedence: `Deny` > `Ask` > `Allow` > `Default`).
*   **Implementation**: Loaded and evaluated in `src/hooks/permissions.rs`.
*   Sources: [src/hooks/permissions.rs:14-35]()

### Awareness Level
Controls how much instruction text `rtk init` writes into the agent's system instructions file (`~/.claude/RTK.md`, `~/.gemini/GEMINI.md`, etc.).
*   `default`: Output contract only; agent remains unaware of RTK.
*   `high`: Adds metadata commands (`rtk gain`, `rtk bypass`, `RTK_DISABLED=1`).
*   `full`: Adds instructions to prefix every command with `rtk` (automatically forced for agents without native hooks).
*   Sources: [docs/guide/getting-started/configuration.md:67-88](), [src/core/config.rs:36-50]()

### Fish-Script Wrapping (`rtk run --shell fish`)
A specialized transformation in `src/discover/fish_script.rs` that wraps unambiguously-fish shell scripts (`if … end`, `; and`) into `rtk run --shell fish -c '<script>'` so that host layers parsing commands with a POSIX/zsh mindset do not choke on fish-only syntax before RTK executes.
*   **Implementation**: Controlled by `hooks.wrap_fish_scripts` in `config.toml`.
*   Sources: [src/discover/fish_script.rs:1-49](), [tests/fish_wrap_test.rs:1-45]()

---

## Storage & Retrieval Jargon

### Recall Hash & Recall Store
A content-addressed SQLite retrieval system (`src/core/retriever.rs`) that stores full raw command outputs (compressed losslessly with gzip blobs) when a filter trims output or a command fails. It prints a compact recall hint to allow agents or users to pull the full output on demand via `rtk recall <hash>`.
*   Sources: [docs/guide/getting-started/configuration.md:103-128]()

### Tee Hint
A recovery message printed alongside truncated or filtered output (e.g., `[full output: rtk recall 36365b69eda6c4f1]`) directing the assistant or user to the persisted raw output store.
*   Sources: [docs/guide/getting-started/configuration.md:103-115]()

### Tracking Database Schema
An embedded SQLite database (`tracking.db`) managed by `src/core/tracking.rs` that logs historical executions across tables like `commands`, `parse_failures`, `hook_decisions`, and `attribution` with configurable retention periods.
*   Sources: [src/core/README.md:63-89]()

---

## Infrastructure & Pipeline Components

### StreamFilter & BlockHandler
Core traits in `src/core/stream.rs` and `src/core/runner.rs` used by command modules to process output streams either line-by-line (`Streaming` mode) or post-hoc (`CaptureOnly` / `Buffered` modes) while relaying signals and exit codes.
*   Sources: [src/core/README.md:3-7](), [src/cmds/README.md:63-80]()

### OutputParser
A 3-tier parsing framework in `src/parser/` (Full JSON -> Degraded Regex -> Passthrough) utilized by test runners and build tools like Vitest, Playwright, and pnpm to extract diagnostics from structured outputs.
*   Sources: [docs/contributing/TECHNICAL.md:1-25]()

### FilterLevel
An enum controlling the intensity of source-code stripping for file-reading operations (`rtk read`):
*   `None`: Raw, unmodified file content.
*   `Minimal`: Strips comments and excessive whitespace.
*   `Aggressive`: Strips function bodies, retaining only structural signatures and imports.
*   Sources: [docs/usage/FEATURES.md:136-143]()

### Pipeline
A declarative compression pipeline (`pipeline.toml`) processed by the `rtk-engine` crate (`engine/`), combining rules, conditions, directives, tasks, and judges to achieve multi-stage text reduction.
*   Sources: [README.md:96-125](), [docs/contributing/TECHNICAL.md:30-50]()

### Shadow Install
An evaluation feature in `src/core/pipeline_cmd.rs` used to test pipeline compression configurations against real command histories without disrupting production output.
*   Sources: [docs/contributing/TECHNICAL.md:40-60]()

---

## Natural Language Space to Code Entity Mapping

The following diagrams bridge natural language terminology used by agents and users to the exact code entities and file paths in the RTK codebase.

### Diagram 1: CLI Execution & Proxy Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User types 'git status'"]
        NL2["Agent invokes Bash tool"]
    end

    subgraph "Code Entity Space"
        CE1["CLI Entry Point: src/main.rs"] --> CE2["Parser: Clap Commands enum"]
        CE2 --> CE3["Module Dispatch: src/cmds/git/git_cmd.rs"]
        CE3 --> CE4["Execution Wrapper: src/core/runner.rs"]
        CE4 --> CE5["Process Spawn: std::process::Command"]
        CE5 --> CE6["Guard Check: src/core/guard.rs::never_worse()"]
        CE6 --> CE7["Persistence: src/core/tracking.rs"]
    end

    NL1 --> CE1
    NL2 --> CE1

    classDef default stroke:#000,stroke-width:2px,fill:none;
```
Sources: [src/main.rs:1-3](), [src/cmds/git/git_cmd.rs:1-15](), [src/core/runner.rs:1-30](), [src/core/guard.rs:1-20]()

### Diagram 2: Hook Interception & Rule Resolution
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Hook["Agent PreToolUse Hook Event"]
        NL_Config["User Configuration (config.toml)"]
    end

    subgraph "Code Entity Space"
        CE_HookCmd["Hook Subcommand: src/hooks/hook_cmd.rs"] --> CE_Decision["Decision Engine: src/hooks/decision.rs"]
        CE_Config["Config Loader: src/core/config.rs"] --> CE_Decision
        CE_Decision --> CE_Fish["Fish Script Check: src/discover/fish_script.rs"]
        CE_Decision --> CE_Perm["Permission Evaluator: src/hooks/permissions.rs"]
        CE_Perm --> CE_Registry["Rewrite Matcher: src/discover/registry.rs"]
    end

    NL_Hook --> CE_HookCmd
    NL_Config --> CE_Config

    classDef default stroke:#000,stroke-width:2px,fill:none;
```
Sources: [src/hooks/hook_cmd.rs:1-20](), [src/hooks/decision.rs:1-25](), [src/core/config.rs:1-35](), [src/discover/fish_script.rs:1-30](), [src/hooks/permissions.rs:1-20](), [src/discover/registry.rs:1-35]()