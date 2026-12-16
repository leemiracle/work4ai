<!-- source: DeepWiki mcp.deepwiki.com · repo marcosd4h/DeepExtractIDA · page 5 Batch Automation · fetched 2026-11-16 -->

# Batch Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headless_batch_extractor.ps1](headless_batch_extractor.ps1)

</details>



## Purpose and Scope

The batch automation subsystem provides large-scale headless orchestration for processing Portable Executable (PE) binaries via IDA Pro. Driven primarily by the `headless_batch_extractor.ps1` script [headless_batch_extractor.ps1:1-78] and coordinated with incremental state checking and AI runtime integrations, this layer enables automated parallel analysis of directories, file lists, or active process IDs.

For deep technical details, parameter definitions, symbol configuration, and runtime hooks, refer to the child pages:
- [headless_batch_extractor.ps1 Reference](#5.1)
- [Symbols and Incremental State Tracking](#5.2)
- [AI Runtime Integration](#5.3)

---

## 5.1 Headless Batch Orchestration Reference

The PowerShell orchestration engine manages parallel IDA Pro processes, argument validation, process pooling, timeout handling, and aggregated reporting [headless_batch_extractor.ps1:1-151]. It exposes multiple parameter sets (`Directory`, `FileList`, and `Pid`) allowing operators to target flat directories, recursive directory structures, text-based file lists, or live memory spaces [headless_batch_extractor.ps1:80-108].

```mermaid
graph TD
    sub51["Batch Orchestration Subsystem"]
    sub51 --> ParamSet["Parameter Sets: Directory, FileList, Pid" [headless_batch_extractor.ps1:80-108]]
    sub51 --> ProcPool["Process Pool: MaxConcurrentProcesses" [headless_batch_extractor.ps1:121-123]]
    sub51 --> TimeoutMgr["Timeout & Health: TimeoutHours" [headless_batch_extractor.ps1:125-127]]
    sub51 --> ReportGen["Reporting: extraction_report.json"]

    style sub51 fill:#none,stroke:#333,stroke-width:2px
```
*Figure 5.1: High-level structure of the batch execution pipeline.*

For complete details on parameter configurations, concurrency limits, IDA path auto-detection, process pooling logic, exit codes, and the final extraction report structure, see [headless_batch_extractor.ps1 Reference](#5.1).

Sources: `headless_batch_extractor.ps1` [headless_batch_extractor.ps1:1-151]

---

## 5.2 Symbols and Incremental State Tracking

Large-scale extraction campaigns require robust symbol resolution and state deduplication to avoid redundant analysis of previously processed binaries. The automation framework integrates with Windows SDK debugging tools (`symchk.exe`), manages `_NT_SYMBOL_PATH` environments, and consults SQLite-backed tracking databases to determine skip states.

```mermaid
graph TD
    sub52["Symbol & State Engine"]
    sub52 --> SymChk["Symbol Retrieval: symchk.exe & SymbolStorePath" [headless_batch_extractor.ps1:49-56]]
    sub52 --> SkipLogic["Incremental Skip: analyzed_files.db & check_analyzed_files.py"]
    sub52 --> IdbCache["Cache Layer: IDB Cache Management" [headless_batch_extractor.ps1:26-26]]

    style sub52 fill:#none,stroke:#333,stroke-width:2px
```
*Figure 5.2: Integration of symbol resolution and incremental skipping mechanisms.*

For details on `symchk`-based PDB downloading, environment variable configuration, `analyzed_files.db` skip logic, and IDB caching strategies, see [Symbols and Incremental State Tracking](#5.2).

Sources: `headless_batch_extractor.ps1` [headless_batch_extractor.ps1:46-57]

---

## 5.3 AI Runtime Integration

To bridge traditional binary analysis outputs with modern large language model (LLM) agents, the batch system supports AI runtime flags (such as `-EnableAI` / `--enable-ai`). These options populate context files, define agent rules and slash commands, and format extracted databases for consumption by Model Context Protocol (MCP) servers or LangGraph pipelines.

```mermaid
graph TD
    sub53["AI Runtime Subsystem"]
    sub53 --> FlagHandler["CLI Flag: -EnableAI / --enable-ai"]
    sub53 --> AgentRules["Context Files: CLAUDE.md & Agent Rules"]
    sub53 --> PipelineConsumers["Downstream Consumers: MCP / LangGraph Integration"]

    style sub53 fill:#none,stroke:#333,stroke-width:2px
```
*Figure 5.3: Flow from AI enablement flags to downstream agent runtime consumers.*

For full instructions on configuring runtime flags, generating rules, and connecting outputs to AI agent orchestration frameworks, see [AI Runtime Integration](#5.3).

Sources: `headless_batch_extractor.ps1` [headless_batch_extractor.ps1:1-151]

---

