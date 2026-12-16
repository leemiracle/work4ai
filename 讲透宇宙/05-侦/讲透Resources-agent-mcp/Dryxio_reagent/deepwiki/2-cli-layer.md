<!-- source: DeepWiki mcp.deepwiki.com · repo Dryxio/reagent · page 2 CLI Layer · fetched 2026-11-16 -->

# CLI Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/cli/__init__.py](src/re_agent/cli/__init__.py)
- [src/re_agent/cli/main.py](src/re_agent/cli/main.py)
- [tests/test_cli/test_main.py](tests/test_cli/test_main.py)

</details>



## Purpose and Scope

The CLI layer provides the primary command-line interface for the `re-agent` autonomous reverse engineering framework. It exposes commands for environment diagnostics, target planning, token estimation, evidence packaging, function reversal, parity checking, and benchmarking. 

The entry point and argument routing logic are defined in `src/re_agent/cli/main.py:1-135` [src/re_agent/cli/main.py:1-134](), which parses global options such as `--config` and `--version` [src/re_agent/cli/main.py:8-15]() and delegates execution to dedicated subcommand handlers via lazy imports [src/re_agent/cli/main.py:73-125]().

Sources: [src/re_agent/cli/main.py:1-134]()

---

## Command Dispatch and Parser Architecture

The command-line parser is constructed via `build_parser()` in `src/re_agent/cli/main.py:8-70` [src/re_agent/cli/main.py:8-70](), establishing standard command flags and subparsers. When invoked, `_main()` parses the argument list and routes execution based on `args.command` [src/re_agent/cli/main.py:73-125] [src/re_agent/cli/main.py:73-125](). Top-level exceptions (`ValueError`, `RuntimeError`, `OSError`) are caught by `main()` and printed to `stderr` with a non-zero exit code [src/re_agent/cli/main.py:127-135] [src/re_agent/cli/main.py:127-134]().

```mermaid
graph TD
    User["User Input"] --> Main["main() src/re_agent/cli/main.py:127"]
    Main --> InnerMain["_main() src/re_agent/cli/main.py:73"]
    InnerMain --> Parser["build_parser() src/re_agent/cli/main.py:8"]
    Parser --> Dispatch{args.command}
    
    Dispatch -->|plan| Plan["cmd_plan src/re_agent/cli/cmd_plan.py"]
    Dispatch -->|evidence| Evidence["cmd_evidence src/re_agent/cli/cmd_evidence.py"]
    Dispatch -->|doctor| Doctor["cmd_doctor src/re_agent/cli/cmd_doctor.py"]
    Dispatch -->|estimate| Estimate["cmd_estimate src/re_agent/cli/cmd_estimate.py"]
    Dispatch -->|reverse| Reverse["cmd_reverse src/re_agent/cli/cmd_reverse.py"]
    Dispatch -->|parity| Parity["cmd_parity src/re_agent/cli/cmd_parity.py"]
    Dispatch -->|status| Status["cmd_status src/re_agent/cli/cmd_status.py"]
    Dispatch -->|benchmark| Benchmark["cmd_benchmark src/re_agent/cli/cmd_benchmark.py"]
    Dispatch -->|init| Init["cmd_init src/re_agent/cli/cmd_init.py"]
```
Sources: [src/re_agent/cli/main.py:8-134]()

---

## Sub-Topics and Child Pages

The CLI command surface is divided into two primary operational groupings. Refer to the child pages below for detailed flag descriptions, execution flows, and output formatting:

- **[Planning and Evidence Commands](#2.1)** — Covers diagnostic and planning operations (`plan`, `evidence`, `doctor`, `estimate`) that inspect binaries, export bounded manifests, generate evidence packets, and forecast token consumption without triggering LLM calls.
- **[Reverse, Parity and Status Commands](#2.2)** — Covers active execution commands (`reverse`, `parity`, `status`, `benchmark`) that drive the reverser/checker loops, execute verification gates, inspect progress sessions, and run differential harnesses.

Sources: [src/re_agent/cli/main.py:18-70]()

---

