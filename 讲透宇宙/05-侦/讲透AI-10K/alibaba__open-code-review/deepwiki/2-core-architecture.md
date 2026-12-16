<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/open-code-review · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/opencodereview/review_cmd.go](cmd/opencodereview/review_cmd.go)
- [cmd/opencodereview/scan_cmd.go](cmd/opencodereview/scan_cmd.go)
- [cmd/opencodereview/scan_cmd_test.go](cmd/opencodereview/scan_cmd_test.go)
- [cmd/opencodereview/shared.go](cmd/opencodereview/shared.go)
- [internal/agent/agent.go](internal/agent/agent.go)
- [internal/agent/coverage_test.go](internal/agent/coverage_test.go)
- [pages/src/content/docs/en/architecture.md](pages/src/content/docs/en/architecture.md)
- [pages/src/content/docs/ja/architecture.md](pages/src/content/docs/ja/architecture.md)
- [pages/src/content/docs/ko/architecture.md](pages/src/content/docs/ko/architecture.md)
- [pages/src/content/docs/ru/architecture.md](pages/src/content/docs/ru/architecture.md)
- [pages/src/content/docs/zh/architecture.md](pages/src/content/docs/zh/architecture.md)

</details>



This page provides an overview of the hybrid **Deterministic Engineering × LLM Agent** design underlying Open Code Review (OCR). It explains how the core packages—`agent`, `scan`, `llmloop`, `diff`, `tool`, and `session`—interact to combine deterministic operations with dynamic LLM reasoning, enabling scalable and flexible code reviews.

For technical deep dives on each component, see the linked child pages below.

Sources: [internal/agent/agent.go:55-163](), [internal/scan/agent.go:43-79]()

---

## Hybrid Orchestration Flow

OCR’s core design separates deterministic engineering concerns—like diff retrieval, file filtering, and concurrency control—from dynamic LLM-driven reasoning and tool execution. This layered approach provides robustness and extensibility.

The following diagram bridges **Natural Language Space** (CLI commands, user intent) to **Code Entity Space** (internal packages and types), showing how deterministic bootstrap code sequences into the LLM agent loop:

### Hybrid Orchestration Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["cmd/opencodereview/review_cmd.go:reviewCmd"] -- "ocr review / scan" --> RC["cmd/opencodereview/review_cmd.go:executeReviewContext"]
    end

    subgraph "CodeEntitySpace"
        RC --> LCC["cmd/opencodereview/shared.go:loadCommonContext"]
        LCC --> DP["internal/diff:Provider"]
        DP --> FF["internal/config/rules:FileFilter"]
        FF --> RR["internal/config/rules:Resolver"]
        RR --> AG["internal/agent:Agent"]
    end

    subgraph "LLMAgentLoop"
        AG --> LR["internal/llmloop:Runner"]
        LR --> LC["internal/llm:LLMClient"]
        LC --> TR["internal/tool:Registry"]
        TR --> BT["internal/tool:FileReader"]
        BT --> LR
    end

    LR --> CC["internal/tool:CommentCollector"]
    CC --> SH["internal/session:SessionHistory"]
```
Sources: [cmd/opencodereview/review_cmd.go:58-224](), [internal/agent/agent.go:55-163]()

- **Natural Language Space** begins with CLI commands (`ocr review`, `ocr scan`) parsing user flags [cmd/opencodereview/review_cmd.go:58-108]().
- The **Deterministic Engineering** phase performs repository and diff setup: loading git diffs via `diff.Provider`, applying file filters and rules (`FileFilter`, `Resolver`), and instantiating the `agent.Agent` that orchestrates the review at a high level [internal/agent/agent.go:55-163]().
- The **LLM Agent Loop**, managed by `llmloop.Runner`, interacts with the configured LLM client (`llm.LLMClient`), and runs registered tools (`tool.Registry`) such as file readers and code search agents [internal/scan/agent.go:139-156]().
- Comments collected via LLM tool calls funnel into persistent sessions (`session.SessionHistory`) [internal/agent/agent.go:111-139]().

Sources: [cmd/opencodereview/review_cmd.go:58-224](), [internal/agent/agent.go:55-163]()

---

## Major Internal Packages

OCR is modularized into specific packages focused on distinct concerns, fostering clear separation of responsibilities:

| Package | Role | Key Entities |
|---|---|---|
| `agent` | Orchestrates the diff-based review pipeline: loading diffs, filtering, dispatching subtasks concurrently across Plan, Main, and Filter phases. | `agent.Agent`, `agent.Args` [internal/agent/agent.go:55-163]() |
| `scan` | Handles full-file scan mode: enumerates files, applies token budgets, batches by language/directory, and generates project-level summaries. | `scan.Agent`, `scan.Args` [internal/scan/agent.go:43-79]() |
| `llmloop` | Executes the iterative tool-use loop with memory compression, call dispatch, concurrency control, and token usage aggregation. | `llmloop.Runner`, `llmloop.CommentWorkerPool` [internal/scan/agent.go:139-156]() |
| `llm` | Provides an abstraction interface over multiple LLM providers and protocols (Anthropic, OpenAI, etc.). | `llm.LLMClient`, `llm.ToolDef` [internal/agent/agent.go:81-89]() |
| `tool` | Defines the tool registry pattern and built-in tools (FileRead, FileFind, CodeSearch, CodeComment, etc.). Enforces safety rules and manages comment collection. | `tool.Registry`, `tool.CommentCollector`, `tool.FileReader` [internal/agent/agent.go:85-111]() |
| `rules` | Implements a multi-tier file inclusion/exclusion rule engine based on glob matching, config files, and allowlists. | `rules.Resolver`, `rules.FileFilter` [internal/agent/agent.go:75-79]() |
| `session` | Provides persistent session history, streaming review events and metadata into JSONL for resumability and replay. | `session.SessionHistory`, `session.ResumeState` [internal/agent/agent.go:133-142]() |

Sources: [internal/agent/agent.go:55-163](), [internal/scan/agent.go:43-79]()

---

## Code Entity Interaction

The following diagram bridges system-level repository structures to internal execution components, mapping configuration resolution and state flow across packages:

### Context Resolution Diagram
```mermaid
graph LR
    subgraph "GitRepositoryLayer"
        RepoDir["internal/gitcmd:Runner"]
    end

    subgraph "AgentLayer"
        AG["agent.Agent"]
        ARGS["agent.Args"]
    end

    subgraph "RulesLayer"
        SR["rules.Resolver"]
        FF["rules.FileFilter"]
    end

    subgraph "ToolLayer"
        TR["tool.Registry"]
        CC["tool.CommentCollector"]
        FR["tool.FileReader"]
    end

    subgraph "LLMLoopLayer"
        LR["llmloop.Runner"]
        CWP["llmloop.CommentWorkerPool"]
    end

    AG --> SR
    AG --> FF
    AG --> LR
    LR --> CWP
    AG --> FR
    FR --> RepoDir
```
Sources: [internal/agent/agent.go:55-132](), [cmd/opencodereview/review_cmd.go:188-235](), [internal/scan/agent.go:117-155]()

- The `agent.Agent` orchestrates granularity for diff-based review [internal/agent/agent.go:100-112](), leveraging the file filtering rules via `rules.Resolver` and `rules.FileFilter` [internal/agent/agent.go:75-79]().
- The `tool.Registry` manages available tool implementations [internal/agent/agent.go:85-86](), including `tool.FileReader` which reads file content using `gitcmd.Runner` [internal/agent/agent.go:135-136]().
- The asynchronous comment processing is offloaded to a `llmloop.CommentWorkerPool` [internal/agent/agent.go:94-102]().
- The iterative LLM interaction is conducted via `llmloop.Runner`, which is passed an LLM client from the `llm` package [internal/scan/agent.go:139-142]().

Sources: [internal/agent/agent.go:55-132](), [cmd/opencodereview/review_cmd.go:188-235](), [internal/scan/agent.go:117-155]()

---

## Subsystem Overviews and Child Pages

### 2.1 Review Agent (ocr review) <a id="2.1"></a>

The `agent` package manages the full diff-based review loop. It loads diffs in multiple modes (Workspace, Commit, Range), filters files through five gate checks for binaries, excludes, and allowlists, groups files semantically with an initial LLM call, then dispatches concurrent subtasks running Plan (optional) and Main LLM review loop phases.

This layer orchestrates reading file contents, invoking tools, collecting review comments asynchronously, and maintaining session history.

- For detailed architecture, see [Review Agent (ocr review)](#2.1).

Sources: [internal/agent/agent.go:55-163]()

---

### 2.2 Scan Agent (ocr scan) <a id="2.2"></a>

The `scan` package implements a full-file scan mode that does not rely on diffs. It enumerates target files (whole repo or selected paths), handles token budgeting, batches files by language or directory, and optionally performs phases like PLAN, DEDUP, and PROJECT_SUMMARY.

This agent also uses `llmloop.Runner` for iterative LLM interaction and leverages file filters and tool registries adapted for scan workflows.

- For details, see [Scan Agent (ocr scan)](#2.2).

Sources: [internal/scan/agent.go:43-155]()

---

### 2.3 LLM Loop and Tool Execution <a id="2.3"></a>

The `llmloop` package is responsible for the iterative tool-use loop with multiple safeguards:
- Dispatching tool calls requested by the LLM,
- Managing memory compression asynchronously when token budgets approach defined thresholds,
- Handling concurrent tool call execution with worker pools,
- Aggregating token usage metrics for cost control and billing.

This package isolates direct LLM interaction and tool orchestration from other business logic.

- For details, see [LLM Loop and Tool Execution](#2.3).

Sources: [internal/scan/agent.go:139-156]()

---

### 2.4 Diff Parsing and Git Integration <a id="2.4"></a>

Diff retrieval and parsing is implemented via `diff.Provider` which supports three operational modes that correspond to CLI flags:
- `Workspace`: staged + unstaged + untracked changes (no flags).
- `Commit`: changes introduced by a specific commit SHA (`--commit <sha>`).
- `Range`: changes from merge-base(a,b) to b (`--from <a> --to <b>`).

This package integrates closely with `gitcmd` runner to safely invoke git commands, handles untracked files, applies relocation and rename detection, and enforces security boundaries on references.

- For details, see [Diff Parsing and Git Integration](#2.4).

Sources: [cmd/opencodereview/review_cmd.go:188-196]()

---

### 2.5 Tool Registry and Built-in Tools <a id="2.5"></a>

The `tool` package implements a registry pattern mapping tool aliases to tool implementations. Built-in tools include `FileRead`, `FileFind`, `CodeSearch`, `FileReadDiff`, `CodeComment`, and `TaskDone`.

It also enforces safety for potentially dangerous calls like git grep and provides the `CommentCollector` interface used to collect comments from tool executions.

- For details, see [Tool Registry and Built-in Tools](#2.5).

Sources: [internal/agent/agent.go:85-111]()

---

### 2.6 MCP Server Integration <a id="2.6"></a>

The tool registry is extended dynamically via Model Context Protocol (MCP) server integration, enabling remote tool extensions through client and provider adapters, conflict detection in tool registration, schema mapping from MCP to internal tool definitions, and standard I/O lifecycle management.

- For details, see [MCP Server Integration](#2.6).

Sources: [cmd/opencodereview/review_cmd.go:197-208]()

---

This architectural overview frames OCR as a hybrid system where robust deterministic engineering components prepare and validate code and metadata, and a flexible LLM-driven agent loop conducts deep semantic reasoning, executes code-aware tools, and produces human-quality code reviews.

Sources: [internal/agent/agent.go:55-163](), [internal/scan/agent.go:43-155]()

---

