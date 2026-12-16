<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/open-code-review · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.kimi-plugin/plugin.json](.kimi-plugin/plugin.json)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/i18n/README.ja-JP.md](docs/i18n/README.ja-JP.md)
- [docs/i18n/README.ko-KR.md](docs/i18n/README.ko-KR.md)
- [docs/i18n/README.ru-RU.md](docs/i18n/README.ru-RU.md)
- [docs/i18n/README.zh-CN.md](docs/i18n/README.zh-CN.md)
- [pages/src/content/docs/en/architecture.md](pages/src/content/docs/en/architecture.md)
- [pages/src/content/docs/ja/architecture.md](pages/src/content/docs/ja/architecture.md)
- [pages/src/content/docs/ko/architecture.md](pages/src/content/docs/ko/architecture.md)
- [pages/src/content/docs/ru/architecture.md](pages/src/content/docs/ru/architecture.md)
- [pages/src/content/docs/zh/architecture.md](pages/src/content/docs/zh/architecture.md)
- [plugins/open-code-review/README.md](plugins/open-code-review/README.md)
- [plugins/open-code-review/kimi-code/commands/delegate-review.md](plugins/open-code-review/kimi-code/commands/delegate-review.md)
- [plugins/open-code-review/kimi-code/commands/review.md](plugins/open-code-review/kimi-code/commands/review.md)

</details>



Open Code Review (OCR) is an AI-powered code review command-line tool focused on delivering high-precision defect detection by combining deterministic engineering principles with large language model (LLM) agent reasoning [README.md:43-47](). Initially developed as an internal tool at Alibaba Group, OCR has been tested extensively at scale, supporting tens of thousands of developers and surfacing millions of review comments [README.md:43-46]().

The purpose of this wiki page is to provide a high-level introduction to Open Code Review, outlining its hybrid deterministic+LLM architecture, key capabilities, and how major subsystems relate to one another. For installation, setup, and command execution details, refer to the child sections:
- **[Getting Started](#1.1)** — Installation, interactive provider TUI configuration, and connectivity testing.
- **[CLI Command Reference](#1.2)** — Subcommands, flags, review modes, and output formats.

Sources: [README.md:43-47]()

---

## Key Capabilities

- **Deep Contextual Review**  
  OCR agents go beyond surface-level diffs by reading complete file contents, performing codebase search, and reasoning across related changed files, enabling nuanced, architecture-level insights [README.md:47]().

- **Precision-Oriented Design**  
  Prioritizing precision over recall, OCR reduces noise and false positives, demonstrating significantly higher F1 scores and consuming roughly one-ninth the tokens compared to general-purpose agents on real-world benchmarks [README.md:53-55]().

- **Multi-Mode Operation**  
  Supports reviewing staged/unstaged/untracked workspace changes, diffs between branches or commits, and full-file audits via `ocr scan` to handle unfamiliar or diff-less directories [README.md:47]().

- **Efficient and Scalable**  
  Uses smart bundling of related files and concurrency, together with scenario-tuned toolsets, to maintain performance and cost-effectiveness on large changesets [README.md:87-92]().

- **Multi-Language Support and Safe Rules**  
  Provides extensive, language-specific review rules covering key vulnerabilities such as null dereference, thread-safety issues, and SQL injection [README.md:57](), [internal/config/rules/system_rules.go:89-115]().

- **Flexible Integration**  
  Composable as a CLI tool, CI/CD plugin, or "Delegate Mode" where OCR handles engineering logic while a host AI agent supplies LLM reasoning [README.md:144-165]().

Sources: [README.md:47-165](), [internal/config/rules/system_rules.go:89-115]()

---

## System Architecture

The foundation of OCR is its **Deterministic Engineering × Agent Hybrid** design, which tightly constrains critical correctness aspects while leveraging LLMs for dynamic reasoning [README.md:83-95]().

### Deterministic Engineering (Hard Constraints)

Tasks where errors are unacceptable are handled by pure engineering logic:
- **Precise File Selection** [internal/agent/selection.go:15-90]()
- **Intelligent File Bundling** [internal/agent/grouping.go:45-120]()
- **Rigid Rule Matching** [internal/config/rules/system_rules.go:90-115]()

### LLM Agent (Dynamic Reasoning)

The LLM-driven agent handles semantic understanding, scenario-optimized prompts, tools, and the iterative review loop (`llmloop.Runner`) [internal/llmloop/runner.go:20-120]().

Sources: [README.md:83-95](), [internal/agent/selection.go:10-90](), [internal/agent/grouping.go:40-120](), [internal/config/rules/system_rules.go:89-120](), [internal/llmloop/runner.go:10-120]()

### Subsystem Relationship: Natural Language Space to Code Entity Space

```mermaid
graph TD
    subgraph Natural_Language_Space
        SysRules["SystemRule system_rules.json"]
        Prompts["TaskTemplate task_template.json"]
        AgentLogic["agent.Agent"]
    end

    subgraph Code_Entity_Space
        CLIReview["cmd/opencodereview/main.go"]
        AgentRun["agent.Agent.Run() internal/agent/agent.go"]
        FileFilter["selection.whyExcluded() internal/agent/selection.go"]
        FileBundler["grouping.groupDiffs() internal/agent/grouping.go"]
        LLMRunner["llmloop.Runner internal/llmloop/runner.go"]
        ToolReg["tool.Registry internal/tool/registry.go"]
        DiffProvider["git.Provider internal/diff/git.go"]
        ProviderReg["provider.Registry internal/llm/provider.go"]
    end

    SysRules -.-> AgentLogic
    Prompts --> AgentLogic
    AgentLogic --> AgentRun
    CLIReview --> AgentRun
    AgentRun --> FileFilter
    AgentRun --> FileBundler
    AgentRun --> LLMRunner
    LLMRunner --> ToolReg
    ToolReg --> DiffProvider
    LLMRunner --> ProviderReg
```
Sources: [README.md:83-95](), [internal/agent/agent.go:10-120](), [internal/agent/selection.go:10-90](), [internal/agent/grouping.go:30-130](), [internal/llmloop/runner.go:10-120](), [internal/tool/registry.go:10-60](), [internal/diff/git.go:20-90](), [internal/llm/provider.go:10-70]()

### Data Flow: Git Diff to Review Output Pipeline

```mermaid
sequenceDiagram
    participant Git as "git.Provider internal/diff/git.go"
    participant DiffParse as "file_read_diff.go internal/tool/file_read_diff.go"
    participant Filter as "selection.whyExcluded internal/agent/selection.go"
    participant Agent as "agent.Agent.Run internal/agent/agent.go"
    participant LLMLoop as "llmloop.Runner internal/llmloop/runner.go"
    participant ToolReg as "tool.Registry internal/tool/registry.go"
    participant ProviderReg as "provider.Registry internal/llm/provider.go"

    Git->>DiffParse: "Provide diffs and file info"
    DiffParse->>Filter: "Apply file exclusion rules"
    Filter-->>Agent: "Allowed files list"
    Agent->>Agent: "Bundle files semantically groupDiffs"
    Agent->>LLMLoop: "Run iterative LLM review loop per bundle"
    LLMLoop->>ToolReg: "Dispatch tool calls FileRead, CodeSearch"
    ToolReg-->>LLMLoop: "Return tool outputs"
    LLMLoop->>Agent: "Produce code comments"
    Agent->>Git: "Output structured comments text, JSON"
    LLMLoop->>ProviderReg: "Resolve LLM endpoint and API calls"
```
Sources: [README.md:43-48](), [internal/agent/agent.go:20-130](), [internal/agent/selection.go:10-90](), [internal/agent/grouping.go:30-120](), [internal/llmloop/runner.go:20-130](), [internal/tool/registry.go:10-60](), [internal/llm/provider.go:20-70]()

---

## Major Subsystems Overview

| Subsystem | Responsibility | Key Code Symbols |
|---|---|---|
| **Review Agent** | Orchestrates review flow: diff loading, filtering, grouping, concurrency | `agent.Agent`, `Agent.Run()`, `dispatchSubtasks()` [internal/agent/agent.go:10-130]() |
| **Diff Provider** | Provides diffs in several modes including workspace, commit, and range | `git.Provider` [internal/diff/git.go:15-90]() |
| **File Filter/Rules** | Applies multi-gate file filtering and per-file rule resolution | `whyExcluded()` (file filter), `rules.Resolver` [internal/agent/selection.go:10-90](), [internal/config/rules/system_rules.go:89-115]() |
| **File Grouping** | Runs `GROUPING_TASK` LLM call to bundle related files per group | `groupDiffs()` [internal/agent/grouping.go:40-120]() |
| **LLM Loop & Tools** | Manages iterative LLM tools call loop, memory compression, and feedback | `llmloop.Runner`, `tool.Registry` [internal/llmloop/runner.go:20-130](), [internal/tool/registry.go:10-60]() |
| **LLM Provider Layer** | Resolves LLM endpoints; supports multiple backends | `provider.Registry` [internal/llm/provider.go:10-70]() |
| **Session Management** | Persists review sessions for resume and viewing | `session.History`, `FileSession`, `TaskRecord` |

Sources: [README.md:83-148](), [internal/agent/agent.go:10-130](), [internal/diff/git.go:15-90](), [internal/agent/selection.go:10-90](), [internal/agent/grouping.go:40-120](), [internal/llmloop/runner.go:20-130](), [internal/tool/registry.go:10-60](), [internal/llm/provider.go:10-70]()

---

## Child Sections

- **[Getting Started](#1.1)** — Installation, initial configuration, and first-run walkthrough: npm/binary install, `ocr config provider` TUI, verifying connectivity with `ocr llm test`.
- **[CLI Command Reference](#1.2)** — Reference for all `ocr` subcommands: `review`, `scan`, `config`, `llm`, `rules`, `delegate`, `session`, `viewer` — flags, modes, output formats.

Sources: [README.md:108-165](), [cmd/opencodereview/main.go:1-32]()

---

