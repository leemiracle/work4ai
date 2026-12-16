<!-- source: DeepWiki mcp.deepwiki.com · repo 2akouwu/reverify · page 3 Agent Integration · fetched 2026-11-16 -->

# Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverify/agent.py](reverify/agent.py)
- [reverify/backends.py](reverify/backends.py)
- [reverify/cli.py](reverify/cli.py)
- [reverify/ledger.py](reverify/ledger.py)
- [reverify/mcp_server.py](reverify/mcp_server.py)
- [reverify/tests/test_exebench.py](reverify/tests/test_exebench.py)

</details>



This page covers how Large Language Model (LLM) agents consume `reverify` to safely perform binary reverse engineering without hallucinating structure or mechanics. The integration layer spans command-line entrypoints, standard Model Context Protocol (MCP) servers, closed-loop reconstruction agents, and durable file-backed ledgers that survive context windows and compaction events.

For deep technical details, see the child pages:
- [Command-Line Interface](#3.1) — cli.py main() dispatch and every subcommand (auto, parse, disasm, strings, verify, reconstruct, functions, ledger, rollover, equiv, audit-boundary, gen-hook, emulate...), input loading and exit codes.
- [MCP Server and Tools](#3.2) — mcp_server.py transport, exposed tools (re_verify_claim, re_ledger, re_semantic, re_checkpoint, re_parse, re_backends) and reverify://ledger resources.
- [Ledger and Negative Memory](#3.3) — Content-keyed .reverify/ledger/<sha256>.json store, verified/observed/proved/refuted records, known-false memory, context rendering and hook_config.
- [Reconstruction Agent and Orchestrator](#3.4) — ReconstructionAgent closed loop (propose -> verify -> score -> ground), budget exhaustion, and multi-session Orchestrator hand-offs.

Sources: `reverify/cli.py:1-50()`, `reverify/mcp_server.py:1-45()`, `reverify/agent.py:1-35()`, `reverify/ledger.py:1-32()`

## 3.1 Command-Line Interface

The command-line interface serves as the primary terminal gateway for human operators and script harnesses, built around `reverify/cli.py`. The `main()` function parses global options and dispatches execution to various domain subcommands including `auto` triage, binary parsing (`parse`), disassembly (`disasm`), string extraction (`strings`), claim verification (`verify`), iterative reconstruction (`reconstruct`), semantic queries (`functions`), ledger state management (`ledger`), rollover orchestration (`rollover`), and security audits (`audit-boundary`). 

Input loading transparently handles raw hex streams or files with offset and length slicing [reverify/cli.py:51-64](). Exit codes reflect execution status, allowing wrapping frameworks to detect tool failures and refutations deterministically.

For complete documentation on subcommand parameters, input loading logic, and exit code semantics, see [Command-Line Interface](#3.1).

Title: CLI Natural Language to Code Entity Mapping
```mermaid
graph TD
    CLI["User / Agent Command"] --> Main["reverify/cli.py:main()"]
    Main --> SubAuto["auto_triage()"]
    Main --> SubParse["cmd_parse_pe()"]
    Main --> SubDisasm["cmd_disasm()"]
    Main --> SubVerify["Verifier.verify()"]
    Main --> SubLedger["Ledger methods"]
    SubAuto --> Binary["reverify/binary.py:parse_binary()"]
    SubParse --> PE["reverify/pe_parser.py:PEParser"]
    SubDisasm --> Dis["reverify/disasm.py:Disassembler"]
    SubVerify --> Ver["reverify/verifier.py:Verifier"]
    SubLedger --> Led["reverify/ledger.py:Ledger"]
```
Sources: `reverify/cli.py:1-160()`, `reverify/ledger.py:1-50()`

## 3.2 MCP Server and Tools

The Model Context Protocol (MCP) server implemented in `reverify/mcp_server.py` offers a standard JSON-RPC 2.0 stdio transport [reverify/mcp_server.py:1-17](). It exposes a suite of high-level tools directly to AI coding environments (such as Claude Code, OpenCode, Cursor, and VS Code extensions) without requiring manual command construction.

Exposed tool functions include `re_verify_claim` for checking hypotheses against deterministic backend tools, `re_ledger` for context restoration, `re_semantic` for function boundary and cross-reference queries, `re_checkpoint`, `re_parse`, and `re_backends` [reverify/mcp_server.py:46-153](). Additionally, it publishes `reverify://ledger` URI resources to feed verified evidence directly back into agent contexts.

For detailed wire formats, server transport handling, and available tool parameters, see [MCP Server and Tools](#3.2).

Title: MCP Server Tool to Code Entity Mapping
```mermaid
graph TD
    Host["LLM Host Environment"] --> Transport["reverify/mcp_server.py:JSON-RPC stdio"]
    Transport --> ToolVerify["re_verify_claim"]
    Transport --> ToolLedger["re_ledger"]
    Transport --> ToolSemantic["re_semantic"]
    Transport --> ToolParse["re_parse"]
    Transport --> ToolBackends["re_backends"]
    
    ToolVerify --> VerifierCore["reverify/verifier.py:Verifier"]
    ToolLedger --> LedgerStore["reverify/ledger.py:Ledger"]
    ToolSemantic --> SemanticEngine["reverify/semantic.py:semantic_view"]
    ToolParse --> BinaryParser["reverify/binary.py:parse_binary"]
    ToolBackends --> BackendRep["reverify/backends.py:backend_report"]
```
Sources: `reverify/mcp_server.py:1-153()`, `reverify/ledger.py:1-50()`

## 3.3 Ledger and Negative Memory

To survive context window compaction, summarization, or process restarts, `reverify/ledger.py` implements a durable, content-keyed storage backend [reverify/ledger.py:1-32](). Stored under `.reverify/ledger/<sha256>.json` (overridden via `REVERIFY_LEDGER_DIR`), the ledger records verified, observed, proved, and refuted claims atomically [reverify/ledger.py:20-25]().

By maintaining negative memory (refuted claims and their concrete counterexamples or mismatch details), the ledger prevents agents from re-proposing known-false hypotheses after a context reset [reverify/ledger.py:10-18](). Proof-grade and tested facts are pinned in the bounded context projection, ensuring critical structural anchors are never paged out [reverify/ledger.py:24-29]().

For detailed schema definitions, negative memory filtering rules, and context rendering behavior, see [Ledger and Negative Memory](#3.3).

Sources: `reverify/ledger.py:1-77()`

## 3.4 Reconstruction Agent and Orchestrator

The `ReconstructionAgent` in `reverify/agent.py` automates the closed verification loop: the model proposes structured claims, the verifier grades them, and iterative refinement proceeds until reconstruction goals are met or budget constraints are exhausted [reverify/agent.py:1-34](). 

To prevent model gaming, prompts are structured around keyed fact sheets rather than raw bytes, information-weighted scoring penalizes restatements or trivial echoes, and multi-sample proposals select the strongest verified outputs [reverify/agent.py:11-23](). Multi-session orchestration manages session hand-offs and state persistence across boundaries [reverify/cli.py:30-31]().

For deep architectural details on the proposal-verification loop, scoring mechanics, and orchestrator session management, see [Reconstruction Agent and Orchestrator](#3.4).

Sources: `reverify/agent.py:1-34()`, `reverify/cli.py:30-48()`

---
Sources for this page: `reverify/cli.py:1-160()`, `reverify/agent.py:1-34()`, `reverify/mcp_server.py:1-153()`, `reverify/ledger.py:1-77()`, `reverify/backends.py:1-80()`

---

