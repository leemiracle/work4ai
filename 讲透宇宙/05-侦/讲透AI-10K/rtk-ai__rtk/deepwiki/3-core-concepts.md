<!-- source: DeepWiki mcp.deepwiki.com · repo rtk-ai/rtk · page 3 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/TECHNICAL.md](docs/contributing/TECHNICAL.md)
- [src/core/args_utils.rs](src/core/args_utils.rs)
- [src/core/mod.rs](src/core/mod.rs)
- [src/discover/README.md](src/discover/README.md)
- [src/discover/lexer.rs](src/discover/lexer.rs)
- [src/discover/registry.rs](src/discover/registry.rs)
- [src/discover/rules.rs](src/discover/rules.rs)
- [src/main.rs](src/main.rs)

</details>



This page provides a high-level deep dive into fundamental RTK concepts and design patterns that apply across all commands. RTK acts as an intelligent command-line proxy designed to reduce LLM agent token consumption by 60–90% while maintaining absolute fidelity to native CLI behavior, exit codes, and output contracts.

For detailed information on specific subsystems, refer to the respective child pages linked below.

---

## Natural Language Space to Code Entity Space: Command Dispatch

To understand how RTK transitions from natural language terminal inputs to specific Rust code entities, the following mapping illustrates the path from user execution to module routing.

```mermaid
graph TD
    UserCommand[""Natural Language: rtk git status""] --> EntryFn[""Code Entity: rtk::entry() in src/main.rs""]
    EntryFn --> ParseClap[""Code Entity: clap::Parser::parse() in src/main.rs""]
    ParseClap --> RouteEnum[""Code Entity: Commands enum in src/main.rs""]
    RouteEnum --> ModuleDispatch[""Code Entity: cmds::git::git_cmd::run() in src/cmds/git/""]
```
Sources: [`src/main.rs:1-4](), [`src/discover/registry.rs:19-32]()

---

## 3.1. Command Dispatch System

RTK routes all incoming invocations through `src/main.rs` and `src/lib.rs`, leveraging `clap` for argument parsing and routing via the `Commands` enum. The system implements a dispatch-to-module pattern where each command variant delegates execution to its corresponding ecosystem module (`src/cmds/`). If a command is unrecognized or encounters an unhandled execution path, it falls back to transparent proxy or passthrough modes via `run_fallback`.

For details, see [Command Dispatch System](#3.1).

Sources: [`src/main.rs:1-4](), [`src/discover/registry.rs:19-32]()

---

## Natural Language Space to Code Entity Space: Command Rewrite Pipeline

The command rewrite pipeline bridges the natural language shell history of an LLM agent with RTK's static rule engine and lexer.

```mermaid
graph TD
    AgentShell[""Natural Language: Agent Command String""] --> Tokenizer[""Code Entity: discover::lexer::tokenize() in src/discover/lexer.rs""]
    Tokenizer --> Classify[""Code Entity: discover::registry::classify_command() in src/discover/registry.rs""]
    Classify --> RuleMatcher[""Code Entity: discover::rules::RULES in src/discover/rules.rs""]
    RuleMatcher --> PipelineGuard[""Code Entity: PipelineSafety enum in src/discover/rules.rs""]
```
Sources: [`src/discover/registry.rs:19-32](), [`src/discover/rules.rs:4-20]()

---

## 3.2. Token Optimization Strategies

RTK applies specialized filtering strategies depending on the command category and output format. Key techniques include stats extraction, failure focus for test suites, repeating-line grouping, JSON parsing/projection, deduplication, truncation with tail hints, and language-aware code stripping. 

For details, see [Token Optimization Strategies](#3.2).

Sources: [`src/core/mod.rs:1-45]()

---

## 3.3. Tracking and Metrics

Command execution telemetry is managed via `TimedExecution` wrappers that capture execution duration, raw byte length, and estimated token counts (calculated via a `bytes / 4` heuristic). Metrics are persisted in a local SQLite database adhering to a 90-day retention policy, with table schemas tracking `commands`, `parse_failures`, `hook_decisions`, and `attribution`.

For details, see [Tracking and Metrics](#3.3).

Sources: [`src/core/mod.rs:1-45]()

---

## 3.4. Exit Code Preservation and Output Guards

RTK guarantees strict exit-code fidelity for CI/CD environments by forwarding underlying process exit codes via `std::process::exit`. Additionally, the `never_worse` output guard implemented in `src/core/guard.rs` checks that filtered outputs never exceed the byte size of raw outputs, automatically falling back to raw streaming if filtering expands the payload.

For details, see [Exit Code Preservation and Output Guards](#3.4).

Sources: [`src/core/mod.rs:1-45]()

---

## 3.5. Command Rewrite System

The rewrite system matches shell command strings against registered rule sets in `src/discover/rules.rs` and `src/discover/registry.rs`. Using the `Classification` enum (`Supported`, `Unsupported`, `Ignored`), the engine tokenizes inputs via lexer rules, respects pipeline safety boundaries (`PipelineSafety`), handles transparent prefixes, and supports compound commands and fish-script wrapping.

For details, see [Command Rewrite System](#3.5).

Sources: [`src/discover/registry.rs:19-32](), [`src/discover/rules.rs:4-20]()

---

## 3.6. Argument Tokenizer

Argument parsing and dialect normalization are handled by `src/core/arg_tokenizer.rs`. It supports multiple CLI dialects including Posix, MSBuild, CommonsCli, and GoFlag, producing a unified stream of `Token` and `TokenKind` structures equipped with flag inspection helpers and verified through differential and frozen grammar tests.

For details, see [Argument Tokenizer](#3.6).

Sources: [`src/core/args_utils.rs:1-42]()

---

