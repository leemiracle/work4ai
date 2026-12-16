# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [internal/agent/manifest_integration_test.go](internal/agent/manifest_integration_test.go)
- [pages/src/content/docs/en/faq.md](pages/src/content/docs/en/faq.md)
- [pages/src/content/docs/en/installation.md](pages/src/content/docs/en/installation.md)
- [pages/src/content/docs/en/quickstart.md](pages/src/content/docs/en/quickstart.md)
- [pages/src/content/docs/ja/faq.md](pages/src/content/docs/ja/faq.md)
- [pages/src/content/docs/ja/installation.md](pages/src/content/docs/ja/installation.md)
- [pages/src/content/docs/ja/quickstart.md](pages/src/content/docs/ja/quickstart.md)
- [pages/src/content/docs/ko/faq.md](pages/src/content/docs/ko/faq.md)
- [pages/src/content/docs/ko/installation.md](pages/src/content/docs/ko/installation.md)
- [pages/src/content/docs/ru/faq.md](pages/src/content/docs/ru/faq.md)
- [pages/src/content/docs/ru/installation.md](pages/src/content/docs/ru/installation.md)
- [pages/src/content/docs/zh/faq.md](pages/src/content/docs/zh/faq.md)
- [pages/src/content/docs/zh/installation.md](pages/src/content/docs/zh/installation.md)
- [pages/src/content/docs/zh/quickstart.md](pages/src/content/docs/zh/quickstart.md)

</details>



This page provides a comprehensive technical introduction to installing the Open Code Review (OCR) CLI tool, configuring its connection to supported Large Language Models (LLMs), and verifying end-to-end LLM connectivity with the `ocr llm test` command. It details the underlying installation mechanisms, the Bubble Tea-based terminal UI (TUI) for provider configuration, and the codebase functions responsible for endpoint resolution and connectivity probing.

---

## Installation Architecture

OCR is distributed through multiple packaging channels, wrapping a statically compiled Go binary (`opencodereview`) in distribution scripts, NPM wrappers, and platform-specific binaries.

### Supported Installation Methods

- **NPM (Recommended):**  
  ```bash
  npm install -g @alibaba-group/open-code-review
  ```  
  The NPM package installs a Node.js proxy wrapper (`bin/ocr.js`) that locates the platform-specific native Go binary and handles background version updates.  
  Sources: `[pages/src/content/docs/en/installation.md:9-42]()`, `[pages/src/content/docs/en/quickstart.md:15-25]()`

- **Shell Script (`curl | sh`):**  
  ```bash
  curl -fsSL https://open-codereview.ai/install.sh | sh
  ```  
  A shell wrapper that fetches release binaries and verifies SHA256 checksums. Recognizes `OCR_INSTALL_DIR`, `OCR_VERSION`, and `OCR_GITHUB_MIRROR`.  
  Sources: `[install.sh:1-118]()`, `[pages/src/content/docs/en/installation.md:58-105]()`

- **PowerShell Installer for Windows:**  
  ```powershell
  irm https://open-codereview.ai/install.ps1 | iex
  ```  
  Windows PowerShell script respecting corresponding environment variables with default path `%LOCALAPPDATA%\Programs\ocr`.  
  Sources: `[install.ps1:1-158]`, `[pages/src/content/docs/en/installation.md:96-105]()`

- **GitHub Release Binaries & Source Builds:**  
  Direct downloads or building from source using Go ($\ge 1.26.10$), Git, and Make (`make build`).  
  Sources: `[pages/src/content/docs/en/installation.md:109-183]()`

### Natural Language to Code Entity: Installation and Background Update Pipeline

```mermaid
graph TD
  subgraph NaturalLanguageSpace ["Natural Language Space"]
    UserReview["User CLI Invocation ocr review"]
    BackgroundUpdate["Background Auto-Update Check"]
  end

  subgraph CodeEntitySpace ["Code Entity Space"]
    NodeProxy["Node Proxy bin/ocr.js"]
    PlatformResolver["Platform Resolver scripts/platform.js"]
    NativeBinary["Go Native Binary opencodereview-linux-amd64"]
    UpdateRunner["Update Script scripts/update.js"]
    LockFile["Lock File ~/.opencodereview/update.lock"]
  end

  UserReview -->|Executes| NodeProxy
  NodeProxy -->|Resolves binary| PlatformResolver
  PlatformResolver -->|Launches| NativeBinary
  NodeProxy -.->|Triggers periodically| UpdateRunner
  UpdateRunner -->|Acquires lock| LockFile
```
Sources: `[pages/src/content/docs/en/installation.md:9-42]()`, `[pages/src/content/docs/en/quickstart.md:15-25]()`

---

## Initial Configuration and TUI

OCR persists configuration data in `~/.opencodereview/config.json` with strict `0600` file permissions.

### Interactive Config Provider TUI

Running `ocr config provider` launches an interactive Bubble Tea terminal user interface to select a provider, supply credentials, pick default models, and persist settings.

```bash
ocr config provider
```

### Non-Interactive Configuration

For headless environments and CI pipelines, configuration keys can be written directly without the TUI:

```bash
ocr config set provider anthropic
ocr config set model claude-opus-4-6
ocr config set providers.anthropic.api_key sk-ant-xxxxxxxxxx
```
Sources: `[pages/src/content/docs/en/quickstart.md:31-49]()`, `[pages/src/content/docs/en/installation.md:221-221]()`

---

## Verifying Connectivity with `ocr llm test`

To validate credentials and API connectivity, execute:

```bash
ocr llm test
```

### Under the Hood: Implementation and Data Flow

The connectivity probe is implemented in `cmd/opencodereview/llm_cmd.go` and coordinates configuration loading, endpoint resolution, and tool roundtrip testing.

```mermaid
graph TD
  subgraph NaturalLanguageSpace ["Natural Language Space"]
    TestInvoke["User runs ocr llm test"]
    EndpointResolution["Resolve LLM Endpoint & Credentials"]
    ChatProbe["Send Test Prompt & Evaluate Tool Response"]
  end

  subgraph CodeEntitySpace ["Code Entity Space"]
    CmdEntry["cmd/opencodereview/llm_cmd.go:runLLMTest"]
    LoadConfigFn["cmd/opencodereview/llm_cmd.go:LoadAppConfig"]
    ResolveEpFn["internal/llm:ResolveEndpoint"]
    LoadTestTask["internal/config/testconnection:LoadDefault"]
    ClientInit["internal/llm:NewLLMClient"]
    CompletionsCall["internal/llm:CompletionsWithCtx"]
    ToolRoundtrip["cmd/opencodereview/llm_cmd.go:toolResultMessages"]
  end

  TestInvoke --> CmdEntry
  CmdEntry --> LoadConfigFn
  CmdEntry --> ResolveEpFn
  ResolveEpFn --> LoadTestTask
  LoadTestTask --> ClientInit
  ClientInit --> CompletionsCall
  CompletionsCall --> ToolRoundtrip
  ToolRoundtrip --> CompletionsCall
```
Sources: `[cmd/opencodereview/llm_cmd.go:55-169]()`, `[internal/config/testconnection/testconnection.go:40-59]()`

### Key Functions and Execution Steps (`runLLMTest`)

1. **Configuration Loading:** `LoadAppConfig(configPath)` reads `~/.opencodereview/config.json`. `[cmd/opencodereview/llm_cmd.go:64-67]()`
2. **Endpoint Resolution:** `llm.ResolveEndpoint(configPath)` resolves the active endpoint, API token, and model name, checking environment variables and configuration files in precedence order. `[cmd/opencodereview/llm_cmd.go:69-72]()`
3. **Test Task Setup:** `testconnection.LoadDefault()` loads the default self-test prompt structure and optional tool specification. `[cmd/opencodereview/llm_cmd.go:74-77]()`
4. **Client Initialization:** `llm.NewLLMClient(ep, nil, nil)` instantiates the provider-agnostic HTTP/gRPC client wrapper. `[cmd/opencodereview/llm_cmd.go:94-94]()`
5. **Completions Dispatch & Tool Roundtrip:** Sends the initial message set via `CompletionsWithCtx`. If the model emits a matching tool call (e.g. self-test tool), `toolResultMessages()` formulates the tool response and dispatches a second completion turn to verify bidirectional tool execution. `[cmd/opencodereview/llm_cmd.go:107-137]()`
6. **Result Reporting:** Prints the resolved source, URL/region, model identifier, and response text, outputting `✓ Connection test successful` on success. `[cmd/opencodereview/llm_cmd.go:143-168]()`

Sources: `[cmd/opencodereview/llm_cmd.go:55-169]()`, `[internal/config/testconnection/testconnection.go:40-59]()`

---

## First Run Walkthrough: Running a Review

After verifying connectivity, run code review inside any Git repository:

```bash
# Workspace mode (default): reviews staged, unstaged, and untracked changes
ocr review

# Preview mode: lists candidate files and filter decisions without incurring LLM cost
ocr review --preview

# Machine-readable JSON output for CI or agent pipelines
ocr review --format json --audience agent > review.json
```
Sources: `[pages/src/content/docs/en/quickstart.md:60-92]()`, `[pages/src/content/docs/en/installation.md:199-215]()`

---

## Summary Table of Key Paths and Commands

| Step | Command / Path | Description |
|---|---|---|
| NPM Install | `npm install -g @alibaba-group/open-code-review` | Installs CLI with background auto-updates |
| Shell Install | `curl -fsSL https://open-codereview.ai/install.sh | sh` | Shell script installer with checksum verification |
| PowerShell Install | `irm https://open-codereview.ai/install.ps1 | iex` | Windows installer script |
| Configure TUI | `ocr config provider` | Interactive Bubble Tea setup wizard |
| CI Config Set | `ocr config set provider anthropic` | Non-interactive configuration assignment |
| Test Connectivity | `ocr llm test` | Verifies endpoint reachability and tool roundtrip |
| Workspace Review | `ocr review` | Executes code review on current repository workspace |

Sources: `[pages/src/content/docs/en/installation.md:7-232]()`, `[pages/src/content/docs/en/quickstart.md:7-100]()`, `[install.sh:1-118]()`, `[install.ps1:1-158]()`, `[cmd/opencodereview/llm_cmd.go:18-166]()`, `[internal/config/testconnection/testconnection.go:40-59]()`

---

# Page: CLI Command Reference

# CLI Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/opencodereview/arg_errors.go](cmd/opencodereview/arg_errors.go)
- [cmd/opencodereview/arg_errors_test.go](cmd/opencodereview/arg_errors_test.go)
- [cmd/opencodereview/cli_reference_compare_docs_test.go](cmd/opencodereview/cli_reference_compare_docs_test.go)
- [cmd/opencodereview/color.go](cmd/opencodereview/color.go)
- [cmd/opencodereview/color_test.go](cmd/opencodereview/color_test.go)
- [cmd/opencodereview/main.go](cmd/opencodereview/main.go)
- [cmd/opencodereview/output_color_test.go](cmd/opencodereview/output_color_test.go)
- [cmd/opencodereview/root.go](cmd/opencodereview/root.go)
- [cmd/opencodereview/session_cmd.go](cmd/opencodereview/session_cmd.go)
- [cmd/opencodereview/session_cmd_test.go](cmd/opencodereview/session_cmd_test.go)
- [cmd/opencodereview/session_rm_test.go](cmd/opencodereview/session_rm_test.go)
- [cmd/opencodereview/shared_flags.go](cmd/opencodereview/shared_flags.go)
- [cmd/opencodereview/version.go](cmd/opencodereview/version.go)
- [cmd/opencodereview/zero_args_test.go](cmd/opencodereview/zero_args_test.go)
- [internal/gitcmd/version.go](internal/gitcmd/version.go)
- [internal/gitcmd/version_test.go](internal/gitcmd/version_test.go)
- [internal/llm/embedded_loader.go](internal/llm/embedded_loader.go)
- [internal/llm/embedded_loader_test.go](internal/llm/embedded_loader_test.go)
- [internal/session/compare.go](internal/session/compare.go)
- [internal/session/compare_test.go](internal/session/compare_test.go)
- [internal/session/delete.go](internal/session/delete.go)
- [internal/session/delete_test.go](internal/session/delete_test.go)
- [internal/session/list.go](internal/session/list.go)
- [internal/viewer/handler.go](internal/viewer/handler.go)
- [pages/src/content/docs/en/cli-reference.md](pages/src/content/docs/en/cli-reference.md)
- [pages/src/content/docs/ja/cli-reference.md](pages/src/content/docs/ja/cli-reference.md)
- [pages/src/content/docs/ko/cli-reference.md](pages/src/content/docs/ko/cli-reference.md)
- [pages/src/content/docs/ru/cli-reference.md](pages/src/content/docs/ru/cli-reference.md)
- [pages/src/content/docs/zh/cli-reference.md](pages/src/content/docs/zh/cli-reference.md)

</details>



## Purpose and Scope

This page provides a comprehensive technical reference for all Open Code Review (OCR) CLI subcommands, flags, operation modes, output formats, and their underlying command dispatch and validation mechanisms. The CLI serves as the primary user-facing interface, implemented using the `cobra` package [cmd/opencodereview/root.go:12]() and orchestrated via `rootCmd` [cmd/opencodereview/root.go:15-49]().

Sources: [cmd/opencodereview/main.go:21-32](), [cmd/opencodereview/root.go:15-49]()

---

## Global Usage and Flags

Global flags apply to all subcommands and can be specified either before or after the subcommand name (`ocr --color=never review` and `ocr review --color=never` behave identically). The `PersistentPreRunE` hook validates color modes and checks git version availability across commands that require git interaction [cmd/opencodereview/root.go:28-40]().

| Flag | Default | Description |
|---|---|---|
| `--color <auto\|always\|never>` | `auto` | Controls when to emit ANSI color codes. `auto` only colors output if stdout is a terminal. `always` forces coloring even through pipes (helpful for `\| less -R`). |

When stdout is not a terminal, OCR automatically disables ANSI color codes for clean plain text output, permitting safe piping:

```bash
ocr review --commit HEAD | gh issue comment 123 --body-file -
```

Setting `TERM=dumb` also disables color output.

Sources: [cmd/opencodereview/root.go:28-40](), [pages/src/content/docs/en/cli-reference.md:49-65]()

---

## CLI Command Dispatch and Core Engine Mapping

The following diagrams map natural language subcommands from the user-facing CLI space to their corresponding code entities and execution functions within the internal packages.

### Diagram 1: Core Command Dispatch to Engine Components

```mermaid
graph TD
    OCR_REVIEW["ocr review"] --> EXEC_REVIEW["executeReviewContext()"]
    EXEC_REVIEW --> AGENT_CORE["agent.Agent"]
    OCR_SCAN["ocr scan"] --> SCAN_CMD["scanCmd"]
    SCAN_CMD --> SCAN_AGENT["scan.Agent"]
    OCR_DELEGATE["ocr delegate"] --> DELEGATE_CMD["delegateCmd"]
```

Sources: [cmd/opencodereview/root.go:57-59](), [cmd/opencodereview/main.go:27]()

---

### Diagram 2: Utility and Inspection Commands to Implementation

```mermaid
graph TD
    OCR_SESSION["ocr session"] --> SESSION_CMD["sessionCmd"]
    OCR_LLM_TEST["ocr llm test"] --> RUN_LLM_TEST["runLLMTest()"]
    RUN_LLM_TEST --> LLM_ENDPOINT_RESOLVE["llm.ResolveEndpoint()"]
    OCR_RULES_CHECK["ocr rules check"] --> RULES_CHECK_CMD["rulesCheckCmd()"]
    RULES_CHECK_CMD --> RULES_RESOLVER["rules.Resolver"]
```

Sources: [cmd/opencodereview/root.go:60-64](), [cmd/opencodereview/session_cmd.go:25-33]()

---

## Subcommand: `review` (alias: `r`)

The core command driving OCR. It parses Git diffs, groups changed files semantically, creates concurrent subtasks by group, invokes LLM agents to review each group, and collects review comments [pages/src/content/docs/en/cli-reference.md:92-96]().

### Synopsis

```text
ocr review [flags]
ocr r      [flags]   (alias)
```

### Modes

The review command operates in three mutually exclusive modes validated by `validateDiffMode` [cmd/opencodereview/shared_flags.go:87-105](). Mixing modes or failing to provide matching range flags triggers a validation error.

- **Workspace Mode (default)**: Reviews all staged, unstaged, and untracked changes in the current working repository [pages/src/content/docs/en/cli-reference.md:105-106]().
- **Range Mode** (`--from <ref> --to <ref>`): Reviews the diff range between `from` and `to` using computed merge bases [pages/src/content/docs/en/cli-reference.md:113-114]().
- **Commit Mode** (`--commit <sha>`): Reviews a single commit against its parent [pages/src/content/docs/en/cli-reference.md:115]().

### Flags

| Flag | Short | Default | Description |
|---|---|---|---|
| `--repo <path>` | — | current dir | Path to the Git repository root directory [cmd/opencodereview/shared_flags.go:15-17](). |
| `--from <ref>` | — | — | Source ref to start diff from [cmd/opencodereview/shared_flags.go:23-24](). |
| `--to <ref>` | — | — | Target ref to end diff at [cmd/opencodereview/shared_flags.go:25](). |
| `--commit <sha>` | `-c` | — | Single commit to review compared to its parent [cmd/opencodereview/shared_flags.go:26](). |
| `--preview` | `-p` | `false` | Run the file filtering pipeline but skip LLM invocation [cmd/opencodereview/shared_flags.go:75-77](). |
| `--no-filter` | — | `false` | Skip per-subtask LLM post-filtering; include all generated review comments [pages/src/content/docs/en/cli-reference.md:112](). |
| `--resume <session-id>` | — | — | Resume a previous compatible session by ID [pages/src/content/docs/en/cli-reference.md:113](). |
| `--format <fmt>` | `-f` | `text` | Output format: `text`, `json`, or `sarif` [cmd/opencodereview/shared_flags.go:34-39](). |
| `--output <path>` | `-o` | stdout | Write review results to a UTF-8 file (`-` means stdout) [cmd/opencodereview/shared_flags.go:41-46](). |
| `--audience <who>` | — | `human` | Output audience: `human` streams progress lines, `agent` suppresses progress [cmd/opencodereview/shared_flags.go:34-39](). |
| `--background <text>` | `-b` | — | Optional requirement or business context injected into prompts [cmd/opencodereview/shared_flags.go:29-32](). |
| `--background-file <path>` | `-B` | — | Path to a Markdown file used as review background [cmd/opencodereview/shared_flags.go:29-32](). |
| `--exclude <patterns>` | — | — | Comma-separated gitignore-style patterns merged with rule excludes [cmd/opencodereview/shared_flags.go:48-50](). |
| `--concurrency <n>` | — | `8` | Maximum concurrent subtasks [cmd/opencodereview/shared_flags.go:54-61](). |
| `--timeout <minutes>` | — | `15` | Per-subtask timeout budget including LLM requests and retries [cmd/opencodereview/shared_flags.go:54-61](). |
| `--effort <level>` | — | `medium` | Effort preset controlling review rounds (`low`, `medium`, `high`) [cmd/opencodereview/shared_flags.go:158-162](). |
| `--rule <path>` | — | — | Path to custom JSON review rule file [cmd/opencodereview/shared_flags.go:19-21](). |
| `--max-tools <n>` | — | 0 | Maximum tool call rounds per subtask (minimum promoted to 50) [cmd/opencodereview/shared_flags.go:54-61](). |
| `--max-tokens <n>` | — | 0 | Per-group prompt token ceiling override [cmd/opencodereview/shared_flags.go:54-61](). |
| `--max-tokens-budget <n>` | — | 0 | Cap total token usage across the review run [cmd/opencodereview/shared_flags.go:54-61](). |
| `--provider <name>` | — | — | Override configured LLM provider for this run [cmd/opencodereview/shared_flags.go:67-69](). |
| `--model <name>` | — | — | Override LLM model for this run [cmd/opencodereview/shared_flags.go:63-65](). |
| `--max-git-procs <n>` | — | `16` | Maximum concurrent git subprocesses [cmd/opencodereview/shared_flags.go:54-61](). |
| `--tools <path>` | — | — | Path to custom JSON tools configuration file [cmd/opencodereview/shared_flags.go:71-73](). |

Sources: [cmd/opencodereview/root.go:57](), [cmd/opencodereview/shared_flags.go:15-163](), [pages/src/content/docs/en/cli-reference.md:92-135]()

---

## Subcommand: `scan` (alias: `s`)

The `scan` command performs a full-file scan review of the codebase without requiring a Git diff.

### Synopsis

```text
ocr scan [flags]
ocr s    [flags]  (alias)
```

Enumerates all repository files, applies token budgeting, groups files by language or directory, and executes review phases (`PLAN`, `MAIN`, `DEDUP`, `PROJECT_SUMMARY`).

Sources: [cmd/opencodereview/root.go:58](), [pages/src/content/docs/en/cli-reference.md:70]()

---

## Subcommand: `delegate`

Runs OCR in delegation mode for external host agents, executing deterministic file filtering and rule resolution without calling LLMs.

- `ocr delegate preview [flags]` — Outputs reviewable files, mode, and exclusion lists.
- `ocr delegate rule [flags] <path...>` — Outputs resolved review rules grouped by content for specified file paths.

Sources: [cmd/opencodereview/root.go:59](), [pages/src/content/docs/en/cli-reference.md:67-88]()

---

## Subcommand: `rules`

Inspects and debugs the layered review rule configuration.

- `ocr rules check <file-path>` — Shows which review rule applies to a given file path and its source layer [pages/src/content/docs/en/cli-reference.md:73]().

Sources: [cmd/opencodereview/root.go:64](), [pages/src/content/docs/en/cli-reference.md:73]()

---

## Subcommand: `config`

Manages persistent configuration stored in `~/.opencodereview/config.json` [pages/src/content/docs/en/cli-reference.md:72-76]().

- `ocr config provider` — Interactive TUI for setting up LLM providers [pages/src/content/docs/en/cli-reference.md:76]().
- `ocr config model` — Interactive TUI for model selection [pages/src/content/docs/en/cli-reference.md:77]().
- `ocr config set <key> <value>` — Persists configuration values [pages/src/content/docs/en/cli-reference.md:74]().
- `ocr config unset <key>` — Deletes configuration keys or custom providers [pages/src/content/docs/en/cli-reference.md:75]().

Sources: [cmd/opencodereview/root.go:61](), [pages/src/content/docs/en/cli-reference.md:72-77]()

---

## Subcommand: `llm`

Provides LLM provider utilities and connectivity tests [pages/src/content/docs/en/cli-reference.md:78-79]().

- `ocr llm test` — Sends a test request to verify endpoint connectivity [pages/src/content/docs/en/cli-reference.md:78]().
- `ocr llm providers` — Lists built-in LLM providers [pages/src/content/docs/en/cli-reference.md:79]().

Sources: [cmd/opencodereview/root.go:62](), [pages/src/content/docs/en/cli-reference.md:78-79]()

---

## Subcommand: `session` (aliases: `sessions`)

Manages persisted review sessions stored in `~/.opencodereview/sessions/` [pages/src/content/docs/en/cli-reference.md:80-85]().

- `ocr session list` (`ls`) — Lists recent review sessions [pages/src/content/docs/en/cli-reference.md:80]().
- `ocr session show <id>` — Inspects a session and per-file checkpoints [pages/src/content/docs/en/cli-reference.md:81]().
- `ocr session comments <id>` — Prints recorded review comments [pages/src/content/docs/en/cli-reference.md:82]().
- `ocr session compare <before> <after>` (`diff`) — Compares session findings (new, persisting, resolved, not reviewed) [pages/src/content/docs/en/cli-reference.md:83]().
- `ocr session export [id]` — Exports a session as a self-contained HTML file [pages/src/content/docs/en/cli-reference.md:84]().
- `ocr session rm <id>` (`delete`, `remove`) — Deletes a saved review session [pages/src/content/docs/en/cli-reference.md:85]().

Sources: [cmd/opencodereview/root.go:60](), [pages/src/content/docs/en/cli-reference.md:80-85]()

---

## Subcommand: `viewer` and `version`

- `ocr viewer` — Starts a local HTTP server at `localhost:5483` providing a web UI for past sessions [pages/src/content/docs/en/cli-reference.md:86]().
- `ocr version` — Prints version, git commit, platform, build date, and GitHub URL [cmd/opencodereview/version.go:19-26]().

Sources: [cmd/opencodereview/root.go:64-65](), [cmd/opencodereview/version.go:19-26](), [pages/src/content/docs/en/cli-reference.md:86-87]()

---

## CLI Validation and Argument Error Handling

Positional arguments and command options are validated using custom functions like `validateReviewOptions` and `validateDiffMode` [cmd/opencodereview/shared_flags.go:87-163](). Argument count errors are handled by helper functions (`exactArgs`, `minimumArgs`, `maximumArgs`) that generate actionable error messages incorporating command usage and syntax guidance [cmd/opencodereview/arg_errors.go:23-85]().

Sources: [cmd/opencodereview/arg_errors.go:23-85](), [cmd/opencodereview/shared_flags.go:87-163]()

---

## Command Summary Table

| Command | Alias(es) | Purpose | Reference |
|---|---|---|---|
| `ocr review` | `r` | Main code review command using diffs | [pages/src/content/docs/en/cli-reference.md:71]() |
| `ocr scan` | `s` | Full-file scan mode for broad analysis | [pages/src/content/docs/en/cli-reference.md:70]() |
| `ocr delegate` | — | Delegation mode outputting reviewable files and rules | [cmd/opencodereview/root.go:59]() |
| `ocr rules check` | — | Inspect rule resolution for a file path | [pages/src/content/docs/en/cli-reference.md:73]() |
| `ocr config` | — | Persistent configuration management | [pages/src/content/docs/en/cli-reference.md:72-77]() |
| `ocr llm` | — | LLM provider utilities (test and listing) | [pages/src/content/docs/en/cli-reference.md:78-79]() |
| `ocr session` | `sessions`, `ls` | Manage and inspect persisted review sessions | [pages/src/content/docs/en/cli-reference.md:80-85]() |
| `ocr viewer` | — | Start local web UI to browse sessions | [pages/src/content/docs/en/cli-reference.md:86]() |
| `ocr version` | — | Show version and build info | [cmd/opencodereview/version.go:19-26]() |

Sources: [cmd/opencodereview/root.go:51-66](), [cmd/opencodereview/version.go:19-26](), [pages/src/content/docs/en/cli-reference.md:67-88]()

---

# Page: Core Architecture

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

# Page: Review Agent (ocr review)

# Review Agent (ocr review)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/opencodereview/review_cmd.go](cmd/opencodereview/review_cmd.go)
- [cmd/opencodereview/review_cmd_test.go](cmd/opencodereview/review_cmd_test.go)
- [cmd/opencodereview/review_helpers_test.go](cmd/opencodereview/review_helpers_test.go)
- [cmd/opencodereview/scan_cmd.go](cmd/opencodereview/scan_cmd.go)
- [cmd/opencodereview/scan_cmd_test.go](cmd/opencodereview/scan_cmd_test.go)
- [cmd/opencodereview/scan_helpers_test.go](cmd/opencodereview/scan_helpers_test.go)
- [cmd/opencodereview/shared.go](cmd/opencodereview/shared.go)
- [internal/agent/agent.go](internal/agent/agent.go)
- [internal/agent/coverage_test.go](internal/agent/coverage_test.go)
- [internal/agent/grouping.go](internal/agent/grouping.go)
- [internal/agent/grouping_test.go](internal/agent/grouping_test.go)
- [internal/agent/preview.go](internal/agent/preview.go)
- [internal/agent/preview_run_test.go](internal/agent/preview_run_test.go)
- [internal/config/template/prompts/grouping_task_system.md](internal/config/template/prompts/grouping_task_system.md)
- [internal/config/template/prompts/grouping_task_user.md](internal/config/template/prompts/grouping_task_user.md)
- [internal/gitcmd/runner_test.go](internal/gitcmd/runner_test.go)
- [internal/llmloop/pool.go](internal/llmloop/pool.go)
- [internal/llmloop/pool_test.go](internal/llmloop/pool_test.go)
- [internal/scan/agent_test.go](internal/scan/agent_test.go)
- [internal/scan/preview.go](internal/scan/preview.go)
- [internal/session/manifest.go](internal/session/manifest.go)
- [internal/session/manifest_test.go](internal/session/manifest_test.go)
- [internal/viewer/store_test.go](internal/viewer/store_test.go)

</details>



## Purpose and Scope

The **Review Agent** is the core orchestration component behind the `ocr review` command (`[internal/agent/agent.go:1-167]()`). It implements a structured, diff-based code review pipeline, combining deterministic Git engineering for diff acquisition and user-defined file filtering with an advanced multi-phase prompt strategy for LLM-driven review. The agent processes diffs according to configured rules, partitions files into groups for scalable workload distribution, and dispatches concurrent subtasks that flow through the Plan, Main, and optional Review Filter phases. It integrates tightly with the tool registry and session persistence layers (`[cmd/opencodereview/review_cmd.go:216-224]()`).

Sources: `[internal/agent/agent.go:1-167]`, `[cmd/opencodereview/review_cmd.go:58-224]`

---

## Review Pipeline Orchestration

The primary orchestration type is `agent.Agent`, instantiated using `agent.Args` that encapsulate all runtime dependencies and configuration needed to perform a session (`[internal/agent/agent.go:54-167]()`). The `Agent.Run()` method executes the full review lifecycle, from diff loading to group partitioning to concurrent subtask dispatch.

### High-Level Data Flow and System Architecture

The following diagram bridges the **Natural Language Space**—which includes prompts, background context, and rules—to the **Code Entity Space**, made up of precise code artifacts like diffs, file readers, and Git command runners:

Title: "Review Agent Natural Language to Code Entity Orchestration"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Background["agent.Args.Background"]
        Template["template.Template"]
        Rules["rules.Resolver"]
    end

    subgraph "CodeEntitySpace"
        DiffProvider["diff.Provider"]
        GitRunner["gitcmd.Runner"]
        DiffSet["model.Diff"]
        FileFilter["rules.FileFilter"]
        FileReader["tool.FileReader"]
        CommentCollector["tool.CommentCollector"]
        LLMPool["llmloop.CommentWorkerPool"]
    end

    CLI["review_cmd.go"] -->|"constructs Args"| AGENT["agent.Agent"]

    AGENT -->|"calls loadDiffs"| DiffProvider
    DiffProvider -->|"runs git commands"| GitRunner
    DiffProvider --> DiffSet
    DiffSet -->|"filtered"| FileFilter

    AGENT -->|"groups diffs"| Grouping["groupDiffs()"]
    AGENT -->|"dispatch subtasks concurrently"| Subtasks["dispatchSubtasks()"]

    Subtasks -->|"plan phase"| PlanPhase["PlanTask"]
    Subtasks -->|"main phase"| MainPhase["llmloop.Runner"]

    MainPhase -->|"calls tool.CodeComment"| CommentCollector
    CommentCollector -->|"async processing"| LLMPool

    AGENT -->|"final pass"| FilterPhase["ReviewFilterTask"]
```
Sources: `[internal/agent/agent.go:55-167]`, `[cmd/opencodereview/review_cmd.go:58-224]`

This flow emphasizes how the agent integrates Git-level data with LLM prompt engineering and tool interaction to produce granular review comments (`[internal/agent/agent.go:55-167]`, `[cmd/opencodereview/review_cmd.go:216-224]`).

Sources: `[internal/agent/agent.go:55-167]`, `[cmd/opencodereview/review_cmd.go:58-224]`

---

## Diff Loading and File Filtering

When the review session starts, the agent acquires diffs that represent code changes to be reviewed:

- **Review Modes** supported include:
  - **Workspace mode**: All staged, unstaged, and untracked changes (`[internal/agent/agent.go:66-70]()`).
  - **Range mode**: The diff between two git refs (`From` and `To`) (`[internal/agent/agent.go:59-62]()`).
  - **Commit mode**: The changes introduced by a single commit hash (`[internal/agent/agent.go:63-65]()`).

The agent retrieves these diffs by invoking `loadDiffs`, which utilizes `diff.Provider` and spawns controlled git subprocesses via `gitcmd.Runner` to ensure concurrency limits (`[internal/agent/agent.go:130-136]()`).

### File Filtering Pipeline

Before review dispatch, the diffs are filtered to exclude files not worth reviewing:

1. **Binary Files**: Files detected as binary via heuristics are skipped (`[internal/agent/preview.go:137-140]()`).
2. **User-defined Excludes**: Patterns from configuration (`FileFilter`) exclude files or directories (`[internal/agent/coverage_test.go:154-159]()`).
3. **Explicit Include Paths**: User includes override some excludes (`[internal/agent/preview.go:90-100]()`).
4. **Default Excludes/Extensions**: Files not matching allowed extensions are excluded (`[internal/agent/preview.go:74-95]()`).
5. **Deleted Files**: Files marked deleted are handled specially with exclusion reasons (`[internal/agent/preview.go:141-144]()`).

The filtering state is captured in an exclusion reason map associating each file to an exclusion reason if any. This pipeline ensures that only relevant and reviewable diffs progress to the next phases.

Title: "File Filtering Pipeline and Natural Language Rules Integration"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RuleJson["rules.NewResolver"]
        UserExcludesConfig["Args.FileFilter"]
    end

    subgraph "CodeEntitySpace"
        DiffProviderCall["diff.Provider.GetDiffSet"]
        DiffSetModel["model.Diff"]
        BinaryCheckCode["IsBinary"]
        FileFilterPipeline["rules.FileFilter"]
        FileReaderInst["tool.FileReader"]
    end

    DiffProviderCall -->|"returns"| DiffSetModel
    DiffSetModel -->|"checks"| BinaryCheckCode
    BinaryCheckCode -->|"applies"| FileFilterPipeline
    FileFilterPipeline -->|"uses"| UserExcludesConfig
    FileFilterPipeline -->|"selects"| FileReaderInst
```
Sources: `[internal/agent/agent.go:66-80]`, `[internal/agent/preview.go:34-127]`, `[internal/agent/coverage_test.go:154-182]`

---

## Semantic Grouping and Partitioning

Once the diffs are filtered, the agent groups related files to efficiently organize review subtasks facilitating scalable concurrency and coherent review context.

### Grouping Strategies

The decision is governed by the template's grouping method (`template.Template`), triggered in `groupDiffs()` (`[internal/agent/agent.go:55-167]()`, `[internal/agent/grouping.go:68-108]()`):

- **GroupingViaLLM**: Use a dedicated LLM prompt to semantically cluster related files based on file metadata and contents.
- **GroupingBundleAll**: Bundle all changed files into one group.
- **GroupingPerFile**: Review files individually, without grouping.

### LLM-Based Grouping Details

- The LLM grouping prompt sends an indexed list of changed files.
- LLM response uses file indices (not paths) in JSON arrays to reduce prompt size.
- The agent enforces:
  - Maximum files per group (`maxFilesPerGroup = 10`) (`[internal/agent/grouping.go:22-22]()`).
  - Token budget constraints to prevent groups that are too large.
- On any grouping failure (e.g., malformed LLM output), it falls back to single-file groups (`[internal/agent/grouping.go:101-104]()`).

### Diagram: Grouping Strategy and Enforcement Flow

Title: "Grouping Strategy and Enforcement Flow"
```mermaid
graph TD
    Diffs["model.Diff Included Set"] --> EvaluateGrouping["template.Template.GroupingPlan"]
    EvaluateGrouping -->|"GroupingViaLLM"| LLMGrouping["groupDiffs() LLM clustering"]

    LLMGrouping -->|"Parse & Enforce limits"| EnforceGroups["Enforce max files, token budget"]
    EvaluateGrouping -->|"GroupingBundleAll"| BundleGroup["Bundle all files into one group"]
    EvaluateGrouping -->|"GroupingPerFile"| PerFileGroups["Per-file isolated groups"]

    EnforceGroups --> FileGroups["FileGroup collection"]

    LLMGrouping -->|"On Error fallback"| PerFileGroups
```
Sources: `[internal/agent/agent.go:55-167]`, `[internal/agent/grouping.go:68-108]`

---

## Execution Phases (Plan, Main, Filter)

The review proceeds by concurrently dispatching subtasks for each file group, bounded by `Args.MaxConcurrency` (`[internal/agent/agent.go:104-105]()`). Each subtask flows sequentially through several distinct LLM phases:

### Phase A: Plan Phase (Optional Guided Pre-Pass)

If `PlanTask` is enabled in the template and churn thresholds indicate the file group is significant enough, the agent sends a planning prompt to the LLM to produce structured review guidance. This plan enriches the context for the main review loop.

### Phase B: Main Review Loop

The central review task is executed by `llmloop.Runner`, which is initialized with the main task prompt and configured with available tools (`[internal/scan/agent.go:139-156]()`).

- **LLM Inference + Tool Calls**:
  - The model produces completions and may invoke registered tools such as `file_read_diff` (`[internal/agent/coverage_test.go:118-135]()`).
  - The `CODE_COMMENT` tool asynchronously processes comments in a separate goroutine pool (`llmloop.CommentWorkerPool`) to prevent blocking the main loop (`[internal/agent/agent.go:94-102]()`).
- The comments generated are aggregated via `tool.CommentCollector` (`[internal/agent/agent.go:111-111]()`).

### Phase C: Review Filter Phase (Optional Final Pass)

If the template defines `REVIEW_FILTER_TASK` and `SkipFilter` is false, the agent performs a final filtering pass (`[internal/agent/agent.go:159-160]()`) to:

- Deduplicate comments across files.
- Suppress hallucinated or irrelevant findings.
- This phase uses the same comment collection structures and parses either JSON arrays or explicit tool calls from the LLM.

### Diagram: Concurrent Subtask Dispatch and LLM Loop Integration

Title: "Concurrent Subtask Dispatch and LLM Loop Integration"
```mermaid
graph TD
    AgentRun["agent.Agent.Run()"] --> GroupDiffs["groupDiffs()"]
    GroupDiffs --> DispatchLoop["dispatchSubtasks()"]

    DispatchLoop -->|"Phase A"| PlanPhase["Plan Task"]
    PlanPhase -->|"provides guidance"| MainPhase["llmloop.Runner Main Task"]

    MainPhase --> LLMClient["llm.LLMClient"]
    LLMClient --> ToolRegistry["tool.Registry"]
    ToolRegistry --> CommentCollector["tool.CommentCollector"]

    CommentCollector --> CommentWorkers["llmloop.CommentWorkerPool"]

    MainPhase --> ReviewFilter["Review Filter Task"]
```
Sources: `[internal/agent/agent.go:94-160]`, `[internal/scan/agent.go:139-156]`, `[internal/agent/coverage_test.go:118-135]`

---

## Resource, Budget, and Manifest Management

The agent includes several important runtime management features:

| Aspect                       | Description                                                  | Code Location                        |
|------------------------------|--------------------------------------------------------------|------------------------------------|
| **Token Budgeting**           | The `MaxTokensBudget` caps total aggregate tokens (input + output) across the run. New subtasks are refused if their cost would exceed the budget. | `[internal/agent/agent.go:154-155]` |
| **Git Subprocess Limiting**   | `gitcmd.Runner` enforces global concurrency limits on spawned git subcommands, preventing system overload. | `[internal/agent/agent.go:135-136]` |
| **Session Persistence**       | `session.SessionHistory` writes task and tool call records as JSONL to disk during execution, enabling retry, resume, and UI-driven inspection. | `[internal/agent/agent.go:138-139]` |
| **Run Manifests**             | The agent produces a manifest summarizing inputs, execution, and coverage, facilitating traceability and partial resume. | `[internal/agent/agent.go:1-167]` |
| **Runtime Configuration Hash** | `RuntimeConfig` captures non-secret allowlisted settings that reproduce run configuration hashes for auditing and manifest verification. | `[internal/agent/agent.go:165-167]` |

These resource controls ensure reliable, auditable CI workflows.

Sources: `[internal/agent/agent.go:130-172]`

---

## References and Sources

- Core Agent orchestration and args: `[internal/agent/agent.go:1-167]`
- CLI command wiring: `[cmd/opencodereview/review_cmd.go:58-224]`
- Diff loading and file filtering: `[internal/agent/agent.go:66-80]`, `[internal/agent/preview.go:34-127]`
- Grouping implementation: `[internal/agent/grouping.go:68-108]`, `[internal/agent/agent.go:55-167]`
- Plan and Main phase LLM loop: `[internal/scan/agent.go:139-156]`, `[internal/agent/agent.go:94-102]`
- Review Filter processing: `[internal/agent/agent.go:159-160]`
- Session and manifest management: `[internal/agent/agent.go:130-172]`

Sources: `[internal/agent/agent.go:1-167]`, `[cmd/opencodereview/review_cmd.go:58-224]`, `[internal/agent/preview.go:34-127]`, `[internal/agent/grouping.go:68-108]`, `[internal/scan/agent.go:139-156]`

---

# Page: Scan Agent (ocr scan)

# Scan Agent (ocr scan)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/opencodereview/budget_output_test.go](cmd/opencodereview/budget_output_test.go)
- [cmd/opencodereview/emit_run_result_test.go](cmd/opencodereview/emit_run_result_test.go)
- [cmd/opencodereview/output.go](cmd/opencodereview/output.go)
- [cmd/opencodereview/output_helpers_test.go](cmd/opencodereview/output_helpers_test.go)
- [cmd/opencodereview/scan_budget_json_test.go](cmd/opencodereview/scan_budget_json_test.go)
- [cmd/opencodereview/scan_prompt_overflow_test.go](cmd/opencodereview/scan_prompt_overflow_test.go)
- [internal/agent/agent_test.go](internal/agent/agent_test.go)
- [internal/llmloop/loop.go](internal/llmloop/loop.go)
- [internal/llmloop/loop_test.go](internal/llmloop/loop_test.go)
- [internal/scan/agent.go](internal/scan/agent.go)
- [internal/scan/budget_exceeded_test.go](internal/scan/budget_exceeded_test.go)
- [internal/scan/coverage_test.go](internal/scan/coverage_test.go)
- [internal/scan/getters_test.go](internal/scan/getters_test.go)
- [internal/scan/prompt_budget_test.go](internal/scan/prompt_budget_test.go)
- [internal/scan/provider.go](internal/scan/provider.go)
- [internal/scan/provider_paths_test.go](internal/scan/provider_paths_test.go)
- [internal/scan/provider_test.go](internal/scan/provider_test.go)

</details>



The **Scan Agent** implements full-file code review mode (`ocr scan`), contrasting with the diff-based incremental review of `ocr review`. It enumerates all source files in a repository via `scan.Provider`, applies rigorous file filtering (include/exclude rules, binary detection via `binarySniffWindow`, size limits up to `DefaultMaxFileSizeBytes`, and secret path detection), manages aggregate token budgets via `MaxTokensBudget`, and orchestrates multi-phase review pipelines (`PLAN`, `MAIN`, `DEDUP`, and `PROJECT_SUMMARY`). Shared LLM tool-use loops and memory compression are delegated to `internal/llmloop`, while scan-specific enumeration and phase logic reside within the `scan` package [internal/scan/provider.go:4-8](), [internal/scan/agent.go:97-111]().

---

## 1. Execution Pipeline and Task Phases

The scan lifecycle managed by `scan.Agent` proceeds through structured execution phases to analyze an entire repository.

### Overview of Task Phases

- **PLAN Phase (Optional)**: If configured via template settings and not suppressed via `SkipPlan`, the agent runs a preliminary plan task for each file [internal/scan/prompt_budget_test.go:71-81](), [internal/scan/agent.go:85-88](). This pass requests structured guidance to steer the subsequent review.
- **MAIN Phase**: The core code review step where each file's content is dispatched through `llmloop.Runner` using the `MainTask` conversation template [internal/scan/prompt_budget_test.go:50-53](), [internal/scan/agent.go:97-99](). Full-file mode uses synthetic views representing complete file contents.
- **DEDUP Phase (Optional)**: After individual file reviews finish, duplicate or overlapping findings across files or partitions are deduplicated into canonical comments [internal/scan/prompt_budget_test.go:71-81](), [internal/scan/agent.go:89-92]().
- **PROJECT_SUMMARY Phase (Optional)**: Aggregates all reviewer findings into a high-level project-wide Markdown summary stored in session state [internal/scan/prompt_budget_test.go:71-81](), [internal/scan/agent.go:93-96](), [internal/scan/agent.go:113-116]().

### Scan Agent Orchestration Pipeline

```mermaid
graph TD
subgraph "NaturalLanguageSpace"
    A1["User CLI Input ocr scan"]
    A2["Full-File Review Policy"]
end
subgraph "CodeEntitySpace"
    B1["cmd.executeScanContext"] --> B2["scan.Agent"]
    B2 --> B3["gitcmd.Runner"]
    B2 --> B4["scan.Provider"]
    B4 --> B5["model.ScanItem"]
    B2 --> B6["llmloop.Runner"]
end
A1 --> B1
A2 --> B2
```
*Figure: Bridging natural language scan commands to Go code entities in the scan package.*

Sources: [internal/scan/provider.go:4-8](), [internal/scan/prompt_budget_test.go:50-81](), [internal/scan/agent.go:85-116]()

---

## 2. File Enumeration, Preview, and Batching

Full-file scanning begins with high-performance file enumeration through `scan.Provider`.

### File Enumeration and Preview

- **`scan.Provider.Enumerate(ctx)`** uses `git ls-files` with `-z` (NUL-delimited records) via `listFilesViaGit` to ensure pathnames with leading/trailing spaces or special characters are preserved correctly without silent drops [internal/scan/provider.go:100-112](), [internal/scan/provider.go:190-196](), [internal/scan/provider_paths_test.go:28-60]().
- Files exceeding `maxFileSizeBytes` (defaulting to `DefaultMaxFileSizeBytes`, 2 MiB) or identified as binary via initial byte sniffing (`binarySniffWindow` = 8000 bytes) are excluded or recorded as lightweight placeholders (`IsBinary: true`) [internal/scan/provider.go:28-49](), [internal/scan/provider.go:138-156]().
- **`scan.Preview`** enumerates and applies filtering rules without opening session storage or invoking LLM calls, returning a preview structure for CLI preview views.

### File Filtering and Exclusion Reasons

Files are filtered with detailed reason codes defined under `model.ExcludeReason`:
- `ExcludeBinary`: Binary files with empty content placeholders [internal/scan/provider.go:148-155]().
- `ExcludeUserRule`: Globs excluded by user configuration [internal/scan/coverage_test.go:178-182]().
- `ExcludeExtension`: Unsupported file extensions [internal/scan/coverage_test.go:183-187]().
- `ExcludeDefaultPath`: Default patterns (e.g., test fixtures, generated code) [internal/scan/coverage_test.go:205-208]().
- `ExcludeSecret`: Sensitive paths (`.env`, credentials) which cannot be overridden [internal/scan/coverage_test.go:147-150]().
- `ExcludeProviderDirectory`: Unconditional directory skips.
- `ExcludeTooLarge`: Files exceeding size or token limits [internal/scan/provider.go:138-142]().

Sources: [internal/scan/provider.go:28-196](), [internal/scan/provider_paths_test.go:28-60](), [internal/scan/coverage_test.go:165-214]()

---

## 3. Token Budgeting and Memory Management

Repository-wide scans enforce strict token accounting to prevent excessive resource utilization.

### The Budget Gate and Token Accounting

- `scan.Args.MaxTokensBudget` establishes a global ceiling summing prompt and completion tokens across all batched files [internal/scan/agent.go:75-80](), [cmd/opencodereview/scan_budget_json_test.go:51-93]().
- When aggregate token consumption exceeds the budget threshold, the runner sets its internal budget flag, halts further dispatches, issues a `token_budget_reached` warning, and flags `budget_exceeded: true` in JSON outputs [internal/scan/agent.go:110-111](), [cmd/opencodereview/scan_budget_json_test.go:110-137](), [internal/scan/getters_test.go:14-25]().
- Setting `MaxConcurrency=1` serializes subtask execution to make budget threshold trips deterministic during test runs [internal/scan/prompt_budget_test.go:71-75]().
- The method `BudgetExceeded()` returns the live boolean state of the token budget gate [internal/scan/getters_test.go:14-25](), [internal/scan/budget_exceeded_test.go:14-61]().

### Token Budgeting and Flow Control

```mermaid
flowchart TD
subgraph "NaturalLanguageSpace"
    NL1["UserTokenBudgetLimit"]
    NL2["RunTerminationCondition"]
end
subgraph "CodeEntitySpace"
    CE1["scan.Args.MaxTokensBudget"] --> CE2["scan.Agent.Run"]
    CE2 --> CE3{"Runner.TotalTokensUsed"}
    CE3 -->|Exceeded| CE4["agent.budgetExceeded = true"]
    CE3 -->|WithinLimit| CE5["llmloop.Runner"]
    CE5 --> CE6["llm.Client.CompletionsWithCtx"]
end
NL1 --> CE1
NL2 --> CE4
```
*Figure: Flow control governing token budget enforcement in the scan agent loop.*

Sources: [internal/scan/agent.go:75-111](), [internal/scan/prompt_budget_test.go:71-75](), [cmd/opencodereview/scan_budget_json_test.go:51-137](), [internal/scan/getters_test.go:14-25]()

---

## 4. Phase Implementation Details

### Plan Phase

- The optional PLAN pass executes preliminary file analysis when enabled via template settings [internal/scan/agent.go:85-88]().
- Structured guidance requests summaries and checkpoints with line ranges to guide review tasks.

### Main Phase

- Delegates to `llmloop.Runner.RunMainTask`, evaluating the `MainTask` template against each `model.ScanItem` converted via adapter methods [internal/scan/prompt_budget_test.go:50-53](), [internal/scan/agent.go:97-99](), [internal/llmloop/loop.go:67-75]().

### Project Summary Phase

- Compiles file-level findings into an aggregated Markdown overview via project summary tasks when configured and enabled [internal/scan/agent.go:93-96](), [internal/scan/agent.go:113-116]().

Sources: [internal/scan/agent.go:85-116](), [internal/scan/prompt_budget_test.go:50-81](), [internal/llmloop/loop.go:67-75]()

---

# Page: LLM Loop and Tool Execution

# LLM Loop and Tool Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/opencodereview/budget_output_test.go](cmd/opencodereview/budget_output_test.go)
- [cmd/opencodereview/emit_run_result_test.go](cmd/opencodereview/emit_run_result_test.go)
- [cmd/opencodereview/output.go](cmd/opencodereview/output.go)
- [cmd/opencodereview/output_helpers_test.go](cmd/opencodereview/output_helpers_test.go)
- [internal/agent/agent_test.go](internal/agent/agent_test.go)
- [internal/agent/grouping.go](internal/agent/grouping.go)
- [internal/agent/grouping_test.go](internal/agent/grouping_test.go)
- [internal/config/template/prompts/grouping_task_system.md](internal/config/template/prompts/grouping_task_system.md)
- [internal/config/template/prompts/grouping_task_user.md](internal/config/template/prompts/grouping_task_user.md)
- [internal/gitcmd/runner_test.go](internal/gitcmd/runner_test.go)
- [internal/llm/client.go](internal/llm/client.go)
- [internal/llm/client_params_test.go](internal/llm/client_params_test.go)
- [internal/llm/client_test.go](internal/llm/client_test.go)
- [internal/llm/resolver.go](internal/llm/resolver.go)
- [internal/llm/resolver_test.go](internal/llm/resolver_test.go)
- [internal/llm/responses_client.go](internal/llm/responses_client.go)
- [internal/llm/responses_client_test.go](internal/llm/responses_client_test.go)
- [internal/llmloop/compression.go](internal/llmloop/compression.go)
- [internal/llmloop/compression_test.go](internal/llmloop/compression_test.go)
- [internal/llmloop/loop.go](internal/llmloop/loop.go)
- [internal/llmloop/loop_test.go](internal/llmloop/loop_test.go)
- [internal/llmloop/pool.go](internal/llmloop/pool.go)
- [internal/llmloop/pool_test.go](internal/llmloop/pool_test.go)
- [internal/scan/agent.go](internal/scan/agent.go)
- [internal/scan/coverage_test.go](internal/scan/coverage_test.go)
- [internal/viewer/store_test.go](internal/viewer/store_test.go)

</details>



The `llmloop` package provides the core iterative engine that drives conversations between the Review and Scan Agents and Large Language Models (LLMs). It implements a robust tool-use loop, manages multi-turn conversation state, handles token usage accounting, coordinates asynchronous tasks such as line-number resolution and memory compression, and attaches request metadata for retry reporting [internal/llmloop/loop.go:4-14](), [internal/llmloop/loop.go:89-110]().

## Purpose and Scope

This page details the implementation of `llmloop.Runner` and its supporting subsystems. It covers how subtasks execute multi-turn tool interactions via `RunMainTask`, how tool calls are dispatched through the `tool.Registry`, how memory compression prevents context window exhaustion, how asynchronous comment post-processing operates under `CommentWorkerPool`, and how token usage is aggregated across sessions.

Sources: [internal/llmloop/loop.go:4-14](), [internal/llmloop/loop.go:89-110]()

---

## Runner Architecture and Dependencies

The `Runner` is a central component in the `llmloop` package responsible for managing the lifecycle of LLM-driven tasks within a session, such as reviewing a file or scanning multiple files. It maintains token tracking, warnings, tool call counts, tool failure records, and manages concurrency for asynchronous background jobs like memory compression [internal/llmloop/loop.go:98-122]().

### The `Deps` Struct

The `Runner` is constructed with a `Deps` structure that injects all necessary dependencies for task execution. These include the LLM client, model specification, prompt templates, tool registry, session history manager, comment collection mechanisms, and file diff resolvers [internal/llmloop/loop.go:26-75]().

| Dependency | Description |
|------------|-------------|
| `LLMClient` (`llm.LLMClient`) | Interface for sending chat completion requests to configured LLM providers [internal/llmloop/loop.go:30](). |
| `Model` (`string`) | Model name used for LLM calls [internal/llmloop/loop.go:31](). |
| `Template` (`template.Template`) | Prompt template configuration, including token limits and max tool request counts [internal/llmloop/loop.go:32](). |
| `Tools` (`*tool.Registry`) | Registry of available tools to dispatch tool calls [internal/llmloop/loop.go:33](). |
| `MainToolDefs` ([]`llm.ToolDef`) | LLM tool definitions for prompt construction [internal/llmloop/loop.go:34](). |
| `CommentCollector` (`*tool.CommentCollector`) | Aggregates the code review comments generated during tool calls [internal/llmloop/loop.go:35](). |
| `CommentWorkerPool` (`*CommentWorkerPool`) | A worker pool to process comment post-steps asynchronously [internal/llmloop/loop.go:36](). |
| `Session` (`*session.SessionHistory`) | Tracks session history and persists request/response records [internal/llmloop/loop.go:37](). |
| `DiffLookup` (`func`) | Resolves file paths to diffs used for tasks like comment line number resolution [internal/llmloop/loop.go:42](). |
| `AllDiffs` (`func`) | Returns all diffs in the run, used for comment relocation decisions [internal/llmloop/loop.go:51](). |
| `NewRequestMeta` (`func`) | Builds metadata for retry reporting, identifying logical LLM requests [internal/llmloop/loop.go:65](). |
| `MaxTokensBudget` (`int64`) | Aggregate session-level token budget to limit LLM usage concentration [internal/llmloop/loop.go:74](). |

### Key Methods in Runner

- `requestCtx`: Attaches logical request metadata into request contexts for integration with retry reporting and session tracing [internal/llmloop/loop.go:91-96]().
- `NewRunner`: Factory to create a new `Runner` instance with injected dependencies [internal/llmloop/loop.go:139-141]().

Sources: [internal/llmloop/loop.go:26-122](), [internal/llmloop/loop.go:139-141]()

---

## Iterative Tool Execution Loop

The core responsibility of the `Runner` is to drive the iterative LLM tool-use loop for subtasks via `RunMainTask`. The loop proceeds through successive LLM requests, parsing and dispatching tool calls until completion (`task_done`) or budget/request limits are hit.

To incrementally handle unreliable or malformed tool call arguments, it uses robust JSON extraction helpers. Additionally, a `toolFailureStreak` mechanism tracks consecutive failures per `(taskKey, toolName)` pair to prevent infinite error loops [internal/llmloop/loop.go:116]().

### Diagram: Tool Dispatch and Token Usage Boundary Bridge

Title: "Tool Dispatch and Token Usage Boundary Bridge"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL["llm.LLMClient"] -->|"ChatResponse"| TR["llm.ToolCall"]
    end

    subgraph llmloop.Runner
        TR -->|"RunMainTask"| DISP["DispatchToolCall"]
        DISP -->|"Increment Tool Metrics"| MET["Runner.toolCalls map"]
        DISP -->|"Aggregate Tokens"| TKN["Runner.totalInputTokens / totalOutputTokens"]
    end

    subgraph CodeEntitySpace
        DISP -->|"Lookup in Registry"| REG["tool.Registry"]
        REG -->|"Execute Tool"| EXEC["tool.ToolProvider.Execute"]
    end
```
Sources: [internal/llmloop/loop.go:98-122](), [internal/llmloop/loop.go:170-280]()

---

## Three-Zone Memory Compression

LLM conversations can exceed context limits, requiring compression to maintain usable token budgets. The `llmloop` package implements an asynchronous three-zone compression strategy:

- **Frozen Zone**: The first two messages (system prompts and initial user instructions) are kept intact [internal/llmloop/compression.go:129-133]().
- **Compress Zone**: Older intermediate conversation messages are summarized into a compact summary block via a background `MEMORY_COMPRESSION_TASK` [internal/llmloop/compression.go:134-162]().
- **Active Zone**: The most recent complete interaction rounds (assistant message + associated tool outputs) are kept fully detailed [internal/llmloop/compression.go:107-127]().

Compression triggers asynchronously when total tokens reach 60% (`tokenSoftThreshold`) of `MaxTokens`. If usage hits 80% (`tokenWarningThreshold`), synchronous compression is triggered immediately [internal/llmloop/compression.go:20-23](). Coordination among concurrently running subtasks uses a `compressionState` struct with mutex protection [internal/llmloop/compression.go:61-64]().

### Token Budget Partitioning and Round Grouping

The compression logic partitions messages into zones by grouping them into logical rounds of assistant turns followed by zero or more tool results, computing how many recent rounds fit within the active token budget [internal/llmloop/compression.go:83-163]().

Sources: [internal/llmloop/compression.go:19-31](), [internal/llmloop/compression.go:61-64](), [internal/llmloop/compression.go:107-163]()

---

## Asynchronous Comment Processing via Worker Pools

A key part of the tool-use loop is handling code-review comments generated by the `code_comment` tool. To avoid blocking the main iteration loop, `llmloop` uses a `CommentWorkerPool` which manages a fixed pool of goroutines to process comment post-steps in parallel [internal/llmloop/pool.go:34-118]().

### `CommentWorkerPool` Structure and Usage

- `semaphore` channel limits concurrency [internal/llmloop/pool.go:41]().
- Per-key `sync.WaitGroup`s allow callers to await completion of tasks submitted under specific keys (corresponding to files or review groups) without cross-key races [internal/llmloop/pool.go:49-50]().
- Panics in worker goroutines are recovered and logged, preventing process crashes [internal/llmloop/pool.go:104-108]().

Sources: [internal/llmloop/pool.go:34-118]()

### Diagram: Natural Language to Code Entity Space Mapping for Comments

Title: "Natural Language to Code Entity Space Mapping for Comments"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        LLM["llm.ResponseMessage"] -->|"ToolCalls: code_comment"| ARGS["ParsedArguments"]
    end

    subgraph llmloop.Runner
        ARGS -->|"Convert to comment"| LCLM["model.LlmComment"]
        LCLM -->|"SubmitFor(filePath)"| CWP["llmloop.CommentWorkerPool"]
    end

    subgraph CodeEntitySpace
        CWP -->|"Execute asynchronously"| TRK["LineTrackingAndDiffResolution"]
        TRK -->|"Call DiffLookup(filePath)"| DIFF["model.Diff"]
        TRK -->|"Submit resolved comments"| COLL["tool.CommentCollector"]
    end
```
Sources: [internal/llmloop/pool.go:34-118](), [internal/llmloop/loop.go:36-43]()

---

## Token Usage, Telemetry, and Request Metadata

`llmloop.Runner` is the central aggregator for session telemetry and token accounting:

- **Atomic Token Counters:** Maintains atomic counters for total input tokens, output tokens, cache read, and cache write tokens across concurrent goroutines [internal/llmloop/loop.go:98-111]().
- **Warning Collection:** Non-fatal warnings arising during task execution are collected in a thread-safe slice [internal/llmloop/loop.go:108-109]().
- **Tool Call Metrics:** Tracks counts of tool invocations upon successful tool dispatches [internal/llmloop/loop.go:110-111]().
- **Tool Failure Tracking:** Records consecutive tool failure streaks to manage retries [internal/llmloop/loop.go:116]().
- **Request Metadata Propagation:** Maps logical request metadata into request contexts using `NewRequestMeta` for session event joining [internal/llmloop/loop.go:64-96]().

Sources: [internal/llmloop/loop.go:64-110]()

---

# Summary

The `llmloop` package's `Runner` drives the essential iterative conversation loop between the Open Code Review agent and LLMs, resolving tool invocations, managing session state, enforcing token budgets, asynchronously processing comments, and compressing memory to fit within context windows.

---

# References

- `internal/llmloop/loop.go` [4-122](), [64-110](), [170-280]()
- `internal/llmloop/compression.go` [19-31](), [61-64](), [107-163]()
- `internal/llmloop/pool.go` [34-118]()
- `internal/llmloop/tool_failure_streak.go` [73-88]()

---

# Page: Diff Parsing and Git Integration

# Diff Parsing and Git Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/opencodereview/config_dispatch_test.go](cmd/opencodereview/config_dispatch_test.go)
- [cmd/opencodereview/git.go](cmd/opencodereview/git.go)
- [cmd/opencodereview/git_test.go](cmd/opencodereview/git_test.go)
- [internal/config/rules/system_rules.go](internal/config/rules/system_rules.go)
- [internal/diff/git.go](internal/diff/git.go)
- [internal/diff/git_error_test.go](internal/diff/git_error_test.go)
- [internal/diff/git_test.go](internal/diff/git_test.go)
- [internal/diff/gitignore.go](internal/diff/gitignore.go)
- [internal/diff/gitignore_test.go](internal/diff/gitignore_test.go)
- [internal/diff/parser.go](internal/diff/parser.go)
- [internal/diff/parser_git_test.go](internal/diff/parser_git_test.go)
- [internal/diff/parser_test.go](internal/diff/parser_test.go)
- [internal/diff/quotedpath.go](internal/diff/quotedpath.go)
- [internal/diff/quotedpath_test.go](internal/diff/quotedpath_test.go)
- [internal/diff/relocate_across_files_test.go](internal/diff/relocate_across_files_test.go)
- [internal/diff/resolver.go](internal/diff/resolver.go)
- [internal/diff/resolver_test.go](internal/diff/resolver_test.go)
- [internal/diff/workspace_file.go](internal/diff/workspace_file.go)
- [internal/diff/workspace_file_test.go](internal/diff/workspace_file_test.go)
- [internal/model/diff.go](internal/model/diff.go)
- [internal/pathutil/path.go](internal/pathutil/path.go)
- [internal/pathutil/path_test.go](internal/pathutil/path_test.go)
- [internal/tool/response_message.go](internal/tool/response_message.go)

</details>



The `internal/diff` package manages diff retrieval and parsing from Git repositories across Workspace, Range, and Commit modes, abstracting them into structured, normalized data for the review and scan subsystems [internal/diff/git.go:43-50](). This page covers the implementation details of `diff.Provider`, the parsing mechanics of unified diffs in `ParseDiffText`, untracked file handling, comment line resolution and relocation, Git command integration via `gitcmd.Runner`, and security measures ensuring safe interaction with Git repositories [internal/diff/git.go:52-65](), [internal/diff/parser.go:98-147](), [internal/diff/resolver.go:15-139]().

---

## Diff Retrieval Modes and `diff.Provider`

`diff.Provider` is the core type responsible for fetching and preparing git diffs, supporting three operational modes [internal/diff/git.go:43-65]():

| Mode          | Constructor & Reference                         | Description                                                                                          |
| ------------- | --------------------------------------------| ----------------------------------------------------------------------------------------------------|
| Workspace     | `NewWorkspaceProvider(repoDir, runner)` [internal/diff/git.go:119-127]() | Retrieves uncommitted changes in the workspace, including staged, unstaged, and untracked files [46-49]() |
| Commit        | `NewCommitProvider(repoDir, commit, runner)` [internal/diff/git.go:109-117]() | Retrieves changes introduced by a single commit, using first-parent semantics to preserve merge commit context [47-49]() |
| Range         | `NewProvider(repoDir, from, to, runner)` [internal/diff/git.go:98-107]() | Retrieves changes between two references by computing the merge-base to exclude already merged changes [48-49]()        |

### `merge-base` and Input Resolution

In `ModeRange`, the provider computes the merge-base ancestor via `MergeBase(ctx)` rather than performing a naive diff across commits [internal/diff/git.go:197-203](). This ensures the comparison range excludes unrelated history.

The `ResolveInput(ctx)` method freezes immutable commit endpoints into an `InputResolution` struct containing `ResolvedBase`, `ResolvedHead`, and `ExactRange`, shielding the session from transient state mutations [internal/diff/git.go:129-185]().

Sources:
- [internal/diff/git.go:42-185]()

---

## Data Flow: From Git to Code Entities

This diagram bridges natural language expectations and high-level workflows to concrete code entities in `internal/diff` (`ParseDiffText`, `finalizeDiff`, `ResolveLineNumbers`, `RelocateAcrossFiles`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RAW_DIFF["RawUnifiedDiffText"]
        COMMENTS["LLMReviewComments"]
    end

    subgraph "CodeEntitySpace"
        ParseDiff["ParseDiffText"]
        Finalize["finalizeDiff"]
        DiffStruct["model.Diff"]
        LlmComment["model.LlmComment"]
        ResolveLines["ResolveLineNumbers"]
        Relocate["RelocateAcrossFiles"]
    end

    RAW_DIFF -->|"InputText"| ParseDiff
    ParseDiff -->|"ExtractHeadersAndHunks"| DiffStruct
    DiffStruct --> Finalize
    Finalize --> DiffStruct

    DiffStruct -->|"DiffTextAndContent"| ResolveLines
    COMMENTS -->|"ExistingCodeSnippet"| LlmComment
    LlmComment --> ResolveLines
    ResolveLines -->|"UnmatchedComments"| Relocate
    Relocate -->|"UpdatesPathAndLines"| LlmComment
```

Sources:
- [internal/diff/parser.go:98-147]()
- [internal/diff/git.go:42-65]()
- [internal/diff/resolver.go:15-139]()
- [internal/model/diff.go:1-18]()

---

## Diff Parsing and Normalization

### Unified Diff Parsing

The `ParseDiffText` function transforms raw git unified diff output into a slice of `model.Diff` structures [internal/diff/parser.go:98-147]():

- **File Header Identification**: Uses `diffHeaderRe` and `parseQuotedDiffHeader` to locate file boundaries and extract `OldPath` and `NewPath`, handling C-style quoted paths correctly [internal/diff/parser.go:21, 52-57]().
- **Extended Headers**: Parses `new file mode`, `deleted file mode`, `rename from`, and `rename to` to assign boolean indicators (`IsNew`, `IsDeleted`, `IsRenamed`) [internal/diff/parser.go:99-134]().
- **Binary Detection**: Applies an anchored regex `binaryRe` matching `Binary files ` to isolate binary diffs and avoid false positives from file content [internal/diff/parser.go:25, 107-108]().
- **Hunk Tracking**: Uses an `inHunk` flag to differentiate between file-level headers (like `---` and `+++`) and hunk content lines [internal/diff/parser.go:69-75, 99-137]().

### Content Resolution per Diff

The `finalizeDiff` function resolves file content for each diff [internal/diff/parser.go:149-184]():
- For **Commit/Range modes**, it queries `git show <ref>:<NewPath>` using `gitcmd.Runner` with `core.quotepath=false` [internal/diff/parser.go:159-176]().
- For **Workspace mode**, it reads the file directly from disk [internal/diff/parser.go:178-183]().
- Deleted or binary diffs bypass content resolution [internal/diff/parser.go:152-158]().

Sources:
- [internal/diff/parser.go:20-184]()

---

## Comment Resolution and Cross-File Relocation

LLM-generated comments often supply `ExistingCode` snippets without precise line numbers, requiring deterministic alignment against diffs and files [internal/diff/resolver.go:15-140]().

### Line Number Resolution

`ResolveLineNumbers` processes comments against parsed diffs [internal/diff/resolver.go:15-58]():
- **Primary Matching (`resolveFromHunk`)**: Searches for normalized line sequences within new-side hunk lines (context + added) or old-side hunk lines (context + deleted) [internal/diff/resolver.go:151-181]().
- **Fallback Matching (`resolveFromFileContent`)**: Scans full new-file contents for consecutive matching lines if hunks yield no result [internal/diff/resolver.go:54]().

### Cross-File Relocation

When a comment's `ExistingCode` belongs to a file distinct from its target path (e.g., separating header and source file discussions), `RelocateAcrossFiles` scans all loaded diffs for a unique match [internal/diff/resolver.go:100-139](). Upon a unique hit, the comment's `Path`, `StartLine`, and `EndLine` are updated collectively [internal/diff/resolver.go:135-138]().

Sources:
- [internal/diff/resolver.go:15-139]()

---

## File Filtering, Gitignore, and Security

### Built-in Directory Exclusions

The system excludes noise-inducing paths via `providerDirIgnoreDirs` (e.g., `.git/`, `node_modules/`, `vendor/`, `target/`), retaining them in `DiffSet.Excluded` for transparent reporting [internal/diff/git.go:27-41, 67-78]().

### Gitignore Pattern Handling

- Repositories load `.gitignore` rules via `LoadGitignorePatterns`, enforcing negation patterns (`!`) and last-match-wins ordering rules [internal/diff/gitignore_test.go:53-209]().

### Git Command Execution and Safety

- **Concurrency-Controlled Execution**: Subcommands route through `gitcmd.Runner` operating within `-C <repoDir>` [internal/diff/git.go:20-57](), [cmd/opencodereview/git.go:12-16]().
- **Argument Sanitization**: Uses `--end-of-options` to prevent arbitrary references from being parsed as command flags [cmd/opencodereview/git.go:31]().
- **Disabled External Diffs**: Enforces `--no-ext-diff --no-textconv` to prevent side effects from external `.gitattributes` converters [internal/diff/git.go:164-184]().

Sources:
- [internal/diff/git.go:20-41]()
- [internal/diff/parser.go:159-176]()
- [cmd/opencodereview/git.go:12-25]()
- [internal/diff/gitignore_test.go:53-209]()

---

## Git Integration Component Map

This diagram links conceptual git operations and providers to code implementation symbols across `gitcmd` and `diff` packages.

```mermaid
graph LR
    subgraph "GitCommandLayer"
        Runner["gitcmd.Runner"]
        GitCmd["runGitCmd"]
    end

    subgraph "DiffRetrievalAndParsing"
        Provider["diff.Provider"]
        Parser["ParseDiffText"]
        Resolver["ResolveLineNumbers"]
        Relocator["RelocateAcrossFiles"]
    end

    subgraph "ModelLayer"
        DiffModel["model.Diff"]
        InputRes["InputResolution"]
        Comments["model.LlmComment"]
    end

    Runner --> Provider
    GitCmd --> Provider
    Provider --> InputRes
    Provider --> Parser
    Parser --> DiffModel
    DiffModel --> Resolver
    Comments --> Resolver
    Resolver --> Relocator
    Relocator --> Comments
```

Sources:
- [internal/diff/git.go:42-127]()
- [internal/diff/parser.go:98-147]()
- [internal/diff/resolver.go:15-139]()
- [cmd/opencodereview/git.go:12-16]()

---

# Page: Tool Registry and Built-in Tools

# Tool Registry and Built-in Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/opencodereview/output_test.go](cmd/opencodereview/output_test.go)
- [internal/config/rules/rule_docs/starlark.md](internal/config/rules/rule_docs/starlark.md)
- [internal/config/toolsconfig/tools.json](internal/config/toolsconfig/tools.json)
- [internal/gitcmd/runner.go](internal/gitcmd/runner.go)
- [internal/suggestdiff/diff.go](internal/suggestdiff/diff.go)
- [internal/suggestdiff/diff_test.go](internal/suggestdiff/diff_test.go)
- [internal/tool/code_comment.go](internal/tool/code_comment.go)
- [internal/tool/code_comment_test.go](internal/tool/code_comment_test.go)
- [internal/tool/code_search.go](internal/tool/code_search.go)
- [internal/tool/code_search_test.go](internal/tool/code_search_test.go)
- [internal/tool/comment_collector_test.go](internal/tool/comment_collector_test.go)
- [internal/tool/definitions.go](internal/tool/definitions.go)
- [internal/tool/definitions_test.go](internal/tool/definitions_test.go)
- [internal/tool/diffmap_test.go](internal/tool/diffmap_test.go)
- [internal/tool/file_find.go](internal/tool/file_find.go)
- [internal/tool/file_find_test.go](internal/tool/file_find_test.go)
- [internal/tool/file_read.go](internal/tool/file_read.go)
- [internal/tool/file_read_diff.go](internal/tool/file_read_diff.go)
- [internal/tool/file_read_diff_missing_test.go](internal/tool/file_read_diff_missing_test.go)
- [internal/tool/file_read_diff_test.go](internal/tool/file_read_diff_test.go)
- [internal/tool/file_read_test.go](internal/tool/file_read_test.go)
- [internal/tool/filereader.go](internal/tool/filereader.go)
- [internal/tool/filereader_read_test.go](internal/tool/filereader_read_test.go)
- [internal/tool/filereader_test.go](internal/tool/filereader_test.go)
- [internal/tool/stub.go](internal/tool/stub.go)
- [internal/tool/stub_test.go](internal/tool/stub_test.go)
- [pages/src/content/docs/en/tools.md](pages/src/content/docs/en/tools.md)
- [pages/src/content/docs/ja/tools.md](pages/src/content/docs/ja/tools.md)
- [pages/src/content/docs/ko/tools.md](pages/src/content/docs/ko/tools.md)
- [pages/src/content/docs/ru/tools.md](pages/src/content/docs/ru/tools.md)
- [pages/src/content/docs/zh/tools.md](pages/src/content/docs/zh/tools.md)

</details>



Open Code Review (OCR) utilizes a hybrid architecture where an LLM agent interacts with the codebase through a set of deterministic tools. These tools are managed via a centralized registry and provide safe, abstracted access to the filesystem and Git operations.

## Purpose and Scope
This page details the implementation of the `tool.Registry` pattern and all built-in tool providers defined in the codebase. It covers tool registration lifecycles, execution modes, security guardrails (such as git grep safety and path traversal protection), and asynchronous comment collection.

Sources: [internal/tool/definitions.go:1-76]()

---

## Tool Registry Pattern

The `tool.Registry` acts as the central dispatcher for all tool-related operations. It maps tool names (sent by the LLM) to concrete `tool.Provider` implementations [internal/tool/definitions.go:78-101]().

### Registry Lifecycle
1. **Initialization**: A mutable registry is created via `NewRegistry()` [internal/tool/definitions.go:84-87]().
2. **Registration**: Providers are added using `Register(p Provider)`. This method panics if called after the registry is frozen to ensure thread safety during execution [internal/tool/definitions.go:89-95]().
3. **Freezing**: Once all tools are registered, `Freeze()` is called to prevent further mutations [internal/tool/definitions.go:103-106]().
4. **Lookup**: The runner uses `Get(name string)` to retrieve the provider and execute it [internal/tool/definitions.go:97-101]().

### The Provider Interface
Every tool must implement the `Provider` interface [internal/tool/definitions.go:69-76]():
```go
type Provider interface {
    Tool() Tool
    Execute(ctx context.Context, args map[string]any) (string, error)
}
```
[internal/tool/definitions.go:69-76]()

### Tool Identity Space Mapping

The following diagram bridges the Natural Language tool names used by the LLM with the internal Go types and registry logic.

**Title: Tool Registry Entity Mapping**
```mermaid
graph TD
    subgraph Natural_Language_Space_LLM
        LLMToolCall["LLMToolCall"] --> JSONArguments["JSONArguments"]
    end

    subgraph Code_Entity_Space_Go_Subsystem
        Registry["tool.Registry"] -->|Get('code_search')| Provider["tool.Provider"]
        Provider -->|implemented_by| CodeSearchProvider["tool.CodeSearchProvider"]
        CodeSearchProvider -->|identifies_as| CodeSearchTool["tool.CodeSearch"]
    end
```
Sources: [internal/tool/definitions.go:13-35](), [internal/tool/definitions.go:69-101](), [internal/tool/code_search.go:23-29]()

---

## Built-in Tools Implementation

OCR provides a suite of built-in tools defined in `tools.json` [internal/config/toolsconfig/tools.json:1-141]() and implemented in the `internal/tool` package.

### 1. CodeSearch (`code_search`)

This tool enables text search across the repository using `git grep`, supporting exact string or Perl-compatible regular expression matching.

- **Implementation:**
  - The `CodeSearchProvider` wraps a `*FileReader` to obtain context like repository directory and git ref [internal/tool/code_search.go:23-27]().
  - The tool builds `git grep` arguments carefully to sanitize inputs and prevent command injection:
    - Always uses `-e` with the search pattern [internal/tool/code_search.go:86]().
    - Includes `--` separator before pathspecs [internal/tool/code_search.go:100]().
    - Rejects refs starting with `-` as a security measure [internal/tool/code_search.go:89-96]().
  - Supports case-sensitive or insensitive search (`-i` flag) and toggling Perl regex mode (`-P`) vs fixed string (`-F`) [internal/tool/code_search.go:72-79]().
  - Limits results globally to 100 matches (`gitGrepMaxCount`) and sets a 10-second timeout (`gitGrepTimeout`) for `git grep` invocations [internal/tool/code_search.go:17-20]().
  - Handles workspace mode (untracked files included via `--untracked`) and ref-based mode (limits search to specified git ref) [internal/tool/code_search.go:68-70, 87-98]().
  - On non-git directories, falls back to `git grep --no-index`, which respects `.gitignore` and searches the working tree directly [internal/tool/code_search.go:64-67, 150-157]().

- **Data flow:**

**Title: CodeSearch Data Flow**
```mermaid
graph LR
    subgraph CodeSearchProvider_Operation
        InputArgs["Args: search_text, file_patterns, case_sensitive, use_perl_regexp"] --> buildArgs["buildGrepArgs()"]
        buildArgs --> runGrep["runGitGrep()"]
        runGrep --> Output["Returns grep results or error"]
    end

    subgraph git_grep_execution
        runGrep --> git_cli["git grep CLI invocation"]
        git_cli --> ContextTimeout["Timeout enforced (10s)"]
    end
```
Sources: [internal/tool/code_search.go:22-183](), [internal/tool/code_search_test.go:20-201]()

---

### 2. FileRead (`file_read`)

Reads file content depending on the review mode, either directly from the filesystem (workspace mode) or from a specific git ref (commit or range modes).

- **Implementation:**
  - Controlled by `FileReader` struct, which holds repo directory, mode (workspace, range, commit), git ref if applicable, and optional git command runner [internal/tool/filereader.go:57-65]().
  - In workspace mode, reads files directly from disk with path traversal and symlink checks to prevent reading outside the repo root [internal/tool/filereader.go:82-116]().
  - In range or commit mode, reads using `git show <ref>:<path>` with timeout and runner support [internal/tool/filereader.go:118-138]().
  - Supports reading windows/screens of lines (line slices) with `ReadLines`, allowing efficient partial file access for LLM context window management [internal/tool/filereader.go:140-191]().

- **Security:**
  - Lengthy path resolution ensures no directory traversal above repo root [internal/tool/filereader.go:94-116]().
  - Symlinks are evaluated and checked, rejecting paths outside repo [internal/tool/filereader.go:105-115]().
  - Reads with strict context timeouts for git commands [internal/tool/filereader.go:119]().

- **Data flow:**

**Title: FileRead Data Flow**
```mermaid
graph LR
    FileReader["FileReader"] --> ModeCheck["Check ReviewMode"]
    ModeCheck -->|Workspace| ReadDisk["readFromDisk()"]
    ModeCheck -->|Range/Commit| ReadGit["readFromGitShow()"]

    ReadDisk --> PathResolution["resolveWorkspacePath()"]
    PathResolution --> OSFileRead["os.ReadFile()"]

    ReadGit --> GitShowCmd["Execute git show ref:path"]
```
Sources: [internal/tool/filereader.go:57-191](), [internal/tool/file_read_test.go:20-230]()

---

### 3. FileFind (`file_find`)

Locates files by name or pattern in the repository.

- **Implementation:**
  - Uses `git ls-files` or `git ls-tree` depending on the mode to list tracked and untracked files [internal/tool/file_find.go:23-115]().
  - If `git` commands fail (non-git directory and no ref), falls back to walking the directory tree, honoring `.gitignore` and excluding common artifact folders (`.git`, `node_modules`) [internal/tool/file_find.go:129-202]().
  - Performs a two-pass matching:
    1. Against base filename [internal/tool/file_find.go:58-74]().
    2. If no matches, against full relative path [internal/tool/file_find.go:78-91]().
  - Query terms are normalized (Windows backslashes replaced by forward slashes) [internal/tool/file_find.go:38-42]().
  - Enforces a max match count of 100 [internal/tool/file_find.go:19, 71, 87]().
  - Returns a sentinel message `// The file was not found` if no matches [internal/tool/file_find.go:34-36, 93-95]().

- **Data flow:**

**Title: FileFind Data Flow**
```mermaid
graph TD
    InputQuery["Input: query_name, case_sensitive"] --> ListFiles["listGitFiles()"]
    ListFiles --> GitCmd["git ls-files or git ls-tree invocation"]
    GitCmd -->|Fail non-git| WalkDir["Fallback to filepath.WalkDir"]
    ListFiles --> Match["Match files basename then full path"]
    Match --> Output["Matched file paths or not-found message"]
```
Sources: [internal/tool/file_find.go:23-202](), [internal/tool/file_find_test.go:17-217]()

---

### 4. FileReadDiff (`file_read_diff`)

Delivers the diff content for requested files based on an already parsed diff snapshot.

- **Implementation:**
  - Wraps a thread-safe, immutable `DiffMap` snapshot keyed by file path [internal/tool/file_read_diff.go:11-31]().
  - The `FileReadDiffProvider` exposes the tool interface and upon execution, it extracts requested files from argument `path_array` and concatenates diffs with headers for each file [internal/tool/file_read_diff.go:33-74]().
  - Returns a sentinel error message if no valid diffs are found for requested paths [internal/tool/file_read_diff.go:70-72]().

- **Data flow:**

**Title: FileReadDiff Data Flow**
```mermaid
graph LR
    InputPaths["Input: path_array"] --> DiffMapLookup["diffMap.Get path for each requested path"]
    DiffMapLookup --> BuildOutput["Concatenate diffs with header markers"]
    BuildOutput --> Output["Return aggregated diff content"]
```
Sources: [internal/tool/file_read_diff.go:11-74]()

---

### 5. CodeComment (`code_comment`)

Enables the agent to submit structured code review comments attached to code diff lines.

- **Implementation:**
  - Implements the `Provider` interface, uses a `CommentCollector` to store comments asynchronously [internal/tool/code_comment.go:53-77]().
  - Parses incoming JSON or array-encoded comments with fields such as `content`, `existing_code`, `suggestion_code`, `category`, and `severity` [internal/tool/code_comment.go:65-168]().
  - Validates category and severity against pre-defined enums with normalization and fallback (`[bug, security, ...]`, `[critical, high, ...]`) [internal/tool/code_comment.go:32-48, 182-196]().
  - Ignores comments missing required path or content fields [internal/tool/code_comment.go:161-163]().
  - Does not produce output back to LLM except status messages [internal/tool/code_comment.go:76]().

- **Comment Parsing Entity Mapping**

**Title: Comment Parsing Entity Mapping**
```mermaid
graph TD
    subgraph Natural_Language_Space_LLM
        LLMCommentJSONPayload["LLMCommentJSONPayload"] --> ParseFunc["tool.ParseComments"]
    end

    subgraph Code_Entity_Space_Go_Subsystem
        ParseFunc --> LlmCommentStruct["model.LlmComment"]
        LlmCommentStruct --> CommentProv["tool.CodeCommentProvider"]
        CommentProv --> Collector["tool.CommentCollector"]
    end
```
Sources: [internal/tool/code_comment.go:50-162](), [internal/tool/code_comment_test.go:15-245]()

---

### 6. TaskDone (`task_done`)

A control signaling tool to indicate that the agent has completed its task.

- **Implementation:**
  - Defined in `tools.json` as a tool with a `"state"` parameter enum (`DONE`, `FAILED`) to allow ending iteration or indicating failure [internal/config/toolsconfig/tools.json:3-26]().

Sources: [internal/config/toolsconfig/tools.json:1-26]()

---

## Execution Modes and Git Integration

The `FileReader` struct is the foundation for most tools, providing a unified interface for reading data regardless of whether the agent is reviewing a live workspace or a historical commit [internal/tool/filereader.go:57-80]().

**Title: FileReader Data Flow**
```mermaid
graph LR
    subgraph Execution_Context
        ReviewMode["tool.ReviewMode"]
        GitRef["GitRefOrCommitHash"]
    end

    subgraph FileReader_Logic
        Read["tool.FileReader.Read"] --> ReadDisk["tool.FileReader.readFromDisk"]
        Read --> ReadGit["tool.FileReader.readFromGitShow"]
    end

    subgraph External_Space
        OSRead["os.ReadFile"]
        GitRunner["gitcmd.Runner.Output"]
    end

    ReviewMode -->|ModeWorkspace| ReadDisk
    ReviewMode -->|ModeCommit_ModeRange| ReadGit
    ReadDisk -->|path_resolution| OSRead
    ReadGit -->|git_show| GitRunner
```
Sources: [internal/tool/filereader.go:57-80](), [internal/tool/filereader.go:118-138]()

---

## Git Grep Safety Measures

The `CodeSearchProvider` guards against command injection and malformed input through:

- Rejecting refs starting with dash (`-`) in `buildGrepArgs` [internal/tool/code_search.go:89-96]() to avoid passing malicious git options.
- Using `--` to separate command options from positional arguments [internal/tool/code_search.go:100]().
- Validating file patterns to reject path traversal components (`..`) [internal/tool/code_search.go:40-43]().

These measures ensure secure invocation of the `git grep` binary even though search inputs originate from LLM outputs.

Sources: [internal/tool/code_search.go:40-104]()

---

## CommentCollector and Processing

The `CommentCollector` asynchronously accumulates code comments from the `CodeCommentProvider`. This design allows the LLM to report a batch of discovered issues across multiple tool calls without blocking execution.

- Comments are parsed from JSON arrays or string blobs, with fallback repair logic to handle schema inconsistencies [internal/tool/code_comment.go:101-121]().
- Categories and severities are normalized to a known set, defaulting unknown values to `"other"` and `"low"` respectively [internal/tool/code_comment.go:182-196]().
- Comments include contextual fields (`existing_code`, `suggestion_code`, `thinking`) that assist downstream rendering and IDE integration [internal/tool/code_comment.go:139-147]().

**Title: Comment Collection Workflow**

```mermaid
graph TD
    LLMOutput["LLM JSON comments batch"] --> ParseComments["tool.ParseComments(args)"]
    ParseComments --> LlmCommentStructs["model.LlmComment[]"]
    LlmCommentStructs --> CodeCommentProv["tool.CodeCommentProvider.Execute()"]
    CodeCommentProv --> CommentCollector["tool.CommentCollector.Add()"]
    CommentCollector --> Store["Internal storage for rendering in ocr viewer"]
```

Sources: [internal/tool/code_comment.go:50-162](), [internal/tool/code_comment_test.go:15-245]()

---

# Page: MCP Server Integration

# MCP Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/mcp/client.go](internal/mcp/client.go)
- [internal/mcp/client_test.go](internal/mcp/client_test.go)
- [internal/mcp/closeall_stress_test.go](internal/mcp/closeall_stress_test.go)
- [internal/mcp/closeall_test.go](internal/mcp/closeall_test.go)
- [internal/mcp/norace_test.go](internal/mcp/norace_test.go)
- [internal/mcp/race_test.go](internal/mcp/race_test.go)
- [internal/mcp/stdio_test.go](internal/mcp/stdio_test.go)
- [pages/src/content/docs/en/mcp.md](pages/src/content/docs/en/mcp.md)
- [pages/src/content/docs/ja/mcp.md](pages/src/content/docs/ja/mcp.md)
- [pages/src/content/docs/ko/mcp.md](pages/src/content/docs/ko/mcp.md)
- [pages/src/content/docs/ru/mcp.md](pages/src/content/docs/ru/mcp.md)
- [pages/src/content/docs/zh/mcp.md](pages/src/content/docs/zh/mcp.md)

</details>



## Purpose and Scope

Open Code Review (OCR) extends its tool registry via the **Model Context Protocol (MCP)**, allowing external MCP servers to expose additional tools for the review agent beyond the built-in set such as `file_read` and `code_search` [pages/src/content/docs/en/mcp.md:7-10](). This integration enables enriching code reviews with external resources such as issue trackers, documentation, or custom analysis services [pages/src/content/docs/en/mcp.md:17-22]().

This page details the MCP client/provider adapter within OCR, focusing on:

- The MCP client lifecycle and connection management via `NewClient` and `NewRemoteClient` [internal/mcp/client.go:43-135]()
- Tool registry registration, pagination, and conflict detection (`RegisterAll`)
- Conversion of MCP tool schemas to OCR tool definitions (`ToToolDef`)
- Stdio lifecycle management including setup commands and controlled shutdown via `CloseAll` [internal/mcp/client.go:206-208]()

All implementations primarily reside in `internal/mcp/client.go`.

Sources: [pages/src/content/docs/en/mcp.md:7-22](), [internal/mcp/client.go:25-30]()

## Architecture and Lifecycle

OCR manages MCP server interactions through dedicated `Client` instances (`*internal/mcp.Client`), which abstract communication over two main transports [internal/mcp/client.go:26-30]():

- **stdio transport:** launching and communicating with a local MCP server subprocess via standard input/output streams using `mcp.CommandTransport` [internal/mcp/client.go:55]()
- **Streamable HTTP transport:** connecting to a remote MCP server endpoint over HTTP(S) using `mcp.StreamableClientTransport` [internal/mcp/client.go:108-111]()

A client encapsulates its connection session (`*mcp.ClientSession`) and the list of tools published by the server [internal/mcp/client.go:26-30]().

### Initial Connection and Tool Discovery

- `NewClient` creates a new stdio subprocess client. It spawns the process, establishes a session over `mcp.CommandTransport`, and retrieves tools via `listAllTools` [internal/mcp/client.go:43-79]().
- `NewRemoteClient` connects to a remote MCP server over HTTP(S) via `mcp.StreamableClientTransport`. It expands HTTP header environment variables, wraps the HTTP client with `headerTransport`, connects, and lists tools [internal/mcp/client.go:84-135]().

### Diagram: Bridging Natural Language Configuration to Code Entities (Lifecycle)

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["UserConfig: mcp_servers (stdio/remote)"]
    end

    subgraph CodeEntitySpace
        B["NewClient()"]
        C["NewRemoteClient()"]
        D["*Client"]
        E["CloseAll()"]
    end

    A -->|stdio transport config| B
    A -->|remote http config| C
    B -->|spawns subprocess| D
    C -->|connects via HTTP| D
    D -->|graceful shutdown| E
```

Sources: [pages/src/content/docs/en/mcp.md:27-101](), [internal/mcp/client.go:43-135]()

## Tool Registry, Conflict Detection, and Schema Mapping

MCP tools expose their capabilities via JSON schema for tool input parameters. OCR maps these MCP schema definitions into internal representations, allowing MCP tools to register indistinguishably alongside built-in tools in the tool registry.

### Conflict Detection and Resolution

- The tool namespace is shared between MCP and built-in tools.
- Tools named the same as reserved built-in tools (`file_read`, `code_search`, `task_done`, etc.) are **skipped with logged warnings** [pages/src/content/docs/en/mcp.md:116-123]().
- If multiple MCP servers provide a tool of the same name, the **first registered one wins** [pages/src/content/docs/en/mcp.md:116-123]().

### Diagram: Bridging Natural Language Configuration to Code Entities (Tool Registry)

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        F["UserConfig: mcp_servers.tools allowlist"]
    end

    subgraph CodeEntitySpace
        G["*mcp.Tool"]
        H["Client.Tools()"]
        I["tool.Registry"]
        J["listAllTools()"]
    end

    F -->|filters advertised tools| G
    G -->|advertised by server| H
    H -->|pagination handling| J
    J -->|schema translation and registration| I
```

Sources: [pages/src/content/docs/en/mcp.md:111-124](), [internal/mcp/client.go:26-30](), [internal/mcp/client.go:143-152]()

## Configuration and Filtering

OCR’s MCP servers are configured by users in the `mcp_servers` section of the user config file (`~/.opencodereview/config.json`) or via `ocr config set/unset` commands [pages/src/content/docs/en/mcp.md:85-89]().

| Field     | Type        | Required                 | Description                                                                                           |
|-----------|-------------|--------------------------|---------------------------------------------------------------------------------------------------|
| `type`    | string      | No (default: `stdio`)    | Transport type: `stdio` for local subprocess, `remote` for Streamable HTTP                         |
| `command` | string      | If `type=stdio`          | Executable to start MCP subprocess (e.g. `npx`)                                                   |
| `args`    | string[]    | No                       | Arguments passed to `command` (stdio only)                                                        |
| `url`     | string      | If `type=remote`          | HTTP or HTTPS URL of remote MCP server endpoint                                                   |
| `headers` | object      | No (remote only)          | HTTP headers with values expanded from environment variables; empty expansions cause connection failures |
| `tools`   | string[]    | No                       | Allowlist of tool names to register; empty means accept all provided tools                        |
| `setup`   | string      | No (stdio only)           | Setup command run once before subprocess start (timeout 5 minutes)                               |
| `env`     | string[]    | No (stdio only)           | Additional environment variables to pass to the subprocess                                       |

### Tool Filtering Behavior

- By default, all tools advertised by the server are registered.
- Users can restrict tools via the `tools` allowlist to limit agent scope and token usage [pages/src/content/docs/en/mcp.md:108-114]().
- Unknown tool names in the allowlist are ignored with warnings to `stderr` [pages/src/content/docs/en/mcp.md:108-114]().

Sources: [pages/src/content/docs/en/mcp.md:85-114](), [internal/mcp/client.go:84-94]()

## Implementation Details

### Stdio Lifecycle & Setup Command

- If specified, the `setup` shell command runs once before MCP subprocess startup in the repository root directory with a 5-minute timeout [pages/src/content/docs/en/mcp.md:95-99]().
- On failure, OCR logs detailed output and skips that MCP server, continuing the review without its tools [pages/src/content/docs/en/mcp.md:135-136]().

### Subprocess Shutdown and Concurrency

- MCP clients are closed in parallel, bounding each client shutdown stage by `SubprocessTerminateDuration` (~800ms) and escalating uncooperative subprocesses to `SIGKILL` [internal/mcp/client.go:20-22]().
- Errors from all clients are collected into a single joined error message [internal/mcp/closeall_test.go:98-124]().

### Remote HTTP Header Expansion & Authentication

The HTTP header values configured for remote MCP servers support environment variable expansion via `os.Expand` (`$VAR` or `${VAR}`) [internal/mcp/client.go:84-94](). Expansion to empty strings causes immediate connection failure [internal/mcp/client.go:89-93]().

The `headerTransport` type intercepts HTTP responses to explicitly surface `401 Unauthorized` and `403 Forbidden` authentication errors [internal/mcp/client.go:156-182]().

### CallTool Execution Flow

- When the review agent invokes an MCP tool, `Client.CallTool` constructs `mcp.CallToolParams` and executes an RPC call over the active session [internal/mcp/client.go:188-204]().
- Result content is converted to text and returned to the agent loop [internal/mcp/client.go:199-204]().

Sources: [internal/mcp/client.go:20-204](), [internal/mcp/closeall_test.go:98-124]()

---

# Page: LLM Integration Layer

# LLM Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/llm/providers.go](internal/llm/providers.go)
- [internal/llm/providers_test.go](internal/llm/providers_test.go)
- [pages/src/content/docs/en/configuration.md](pages/src/content/docs/en/configuration.md)
- [pages/src/content/docs/ja/configuration.md](pages/src/content/docs/ja/configuration.md)
- [pages/src/content/docs/ko/configuration.md](pages/src/content/docs/ko/configuration.md)
- [pages/src/content/docs/ru/configuration.md](pages/src/content/docs/ru/configuration.md)
- [pages/src/content/docs/zh/configuration.md](pages/src/content/docs/zh/configuration.md)

</details>



The **LLM Integration Layer** provides a unified abstraction over diverse Large Language Model (LLM) providers within Open Code Review (OCR). It decouples the core code review logic from specific API protocols, managing endpoint resolution, credential handling, protocol translation, and token usage accounting across multiple vendors [internal/llm/client.go:90-94]().

For detailed technical references, refer to the child pages:
- [Provider Registry](#3.1) — Static provider registry, supported protocols, model lists, lookup APIs, and shared TypeScript/Kotlin presets [internal/llm/providers.go:5-41]().
- [LLM Client and Endpoint Resolution](#3.2) — Credential chaining via `ResolveEndpoint`, client implementations (`AnthropicClient`, `OpenAIClient`, `OpenAIResponsesClient`, `BedrockClient`), token counting, and retry boundaries [internal/llm/resolver.go:82-147](), [internal/llm/client.go:90-162]().

Sources:  
[internal/llm/client.go:90-94](), [internal/llm/providers.go:5-41](), [internal/llm/resolver.go:82-147]()

---

## Overview

OCR interacts with all underlying LLMs through the `LLMClient` interface defined in [internal/llm/client.go:90-94](). This abstraction enables components such as the review agent and scanning pipelines to request chat completions and invoke tools without depending on the peculiarities of any single LLM provider or protocol.

The integration layer is composed of three primary subsystems:
- **Provider Registry**: A static catalog of LLM providers, canonical protocols (`ProtocolAnthropic`, `ProtocolOpenAIChatCompletions`, `ProtocolOpenAIResponses`, `ProtocolAnthropicBedrock`), default Base URLs, authentication headers, and environment variable fallbacks [internal/llm/providers.go:13-41]().
- **Endpoint and Credential Resolution**: A resolution engine (`ResolveEndpoint`) that determines effective endpoints and credentials by inspecting configuration files, environment variables, and ambient chains [internal/llm/resolver.go:82-147]().
- **Protocol Clients and Adapters**: Concrete implementations of `LLMClient` (`AnthropicClient`, `OpenAIClient`, `OpenAIResponsesClient`, `BedrockClient`) that translate internal chat payloads [internal/llm/client.go:90-162](), [internal/llm/responses_client.go:24-160]().

### LLM Client Initialization Flow

Title: "LLM Client Initialization Flow"

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserPromptOrConfig"] --> B["ResolveEndpoint()"]
        B --> C["tryOCRConfig()"]
        B --> D["tryOCREnv()"]
    end

    subgraph "CodeEntitySpace"
        C --> E["ResolvedEndpoint"]
        D --> E
        E --> F["NewLLMClient()"]
        F --> G["AnthropicClient"]
        F --> H["OpenAIClient"]
        F --> I["OpenAIResponsesClient"]
        F --> J["BedrockClient"]
    end
```

Sources:  
[internal/llm/resolver.go:82-131](), [internal/llm/client.go:90-162](), [internal/llm/responses_client.go:24-160]()

---

## Provider Registry

The **Provider Registry** defines a curated list of supported LLM providers as static presets. Each `Provider` specifies its canonical `Name`, `Protocol`, `BaseURL`, authentication requirements, environment variable fallbacks, and supported model catalogs [internal/llm/providers.go:14-41]().

Registry lookup functions (`LookupProvider`, `ListProviders`) return thread-safe copies of provider structures and model slices to ensure runtime immutability [internal/llm/providers_test.go:12-121](). Code generation targets (`go generate ./internal/llm`) synchronize these definitions into frontend TypeScript and Kotlin plugin metadata [internal/llm/providers.go:5-6]().

For details, see [Provider Registry](#3.1).

Sources:  
[internal/llm/providers.go:5-41](), [internal/llm/providers_test.go:12-121]()

---

## LLM Client and Endpoint Resolution

This subsystem handles dynamic endpoint resolution, credential chaining, and protocol client dispatch:
- **Endpoint Resolution**: Cascades fallbacks from configuration files to environment variables and ambient SDK chains (such as AWS SigV4 for Bedrock) [internal/llm/resolver.go:82-147]().
- **Client Dispatch**: Instantiates protocol-specific clients based on the resolved protocol type [internal/llm/client.go:90-162]().
- **Middleware and Resilience**: Implements token counting, reasoning content extraction, session key tracking, and retry boundaries.

For details, see [LLM Client and Endpoint Resolution](#3.2).

Sources:  
[internal/llm/resolver.go:82-147](), [internal/llm/client.go:90-162](), [internal/llm/responses_client.go:1-160]()

---

## Data Mapping: Natural Language Intent to Protocol Clients

Title: "Data Mapping from Natural Language Intent to Protocol Clients"

```mermaid
classDiagram
    subgraph "NaturalLanguageSpace"
        class UserConversationIntent {
            +String Role
            +String TextContent
        }
    end

    subgraph "CodeEntitySpace"
        class Message {
            +String Role
            +Any Content
            +String ToolCallID
            +ToolCall[] ToolCalls
            +NativeTurn Native
            +String ReasoningContent
        }

        class LLMClient {
            <<interface>>
            +CompletionsWithCtx(context.Context, ChatRequest) : ChatResponse
        }

        class AnthropicClient {
            +CompletionsWithCtx()
        }

        class OpenAIClient {
            +CompletionsWithCtx()
        }

        class OpenAIResponsesClient {
            +CompletionsWithCtx()
        }

        class BedrockClient {
            +CompletionsWithCtx()
        }

        UserConversationIntent --> Message : "Parsed into internal struct"
        Message --> LLMClient : "Passed via ChatRequest"
        LLMClient <|-- AnthropicClient
        LLMClient <|-- OpenAIClient
        LLMClient <|-- OpenAIResponsesClient
        LLMClient <|-- BedrockClient
    end
```

Sources:  
[internal/llm/client.go:80-117](), [internal/llm/providers.go:13-38](), [internal/llm/resolver.go:50-67]()

---

## Summary

The LLM Integration Layer provides vendor abstraction via the `LLMClient` interface, static discovery through the Provider Registry, and robust credential resolution and protocol mapping.

For deeper implementation details, visit the child pages:
- [Provider Registry](#3.1)
- [LLM Client and Endpoint Resolution](#3.2)

Sources:  
[internal/llm/client.go:90-160](), [internal/llm/providers.go:13-228](), [internal/llm/resolver.go:82-147](), [internal/llm/responses_client.go:1-160](), [internal/llm/providers_test.go:12-143]()

---

# Page: Provider Registry

# Provider Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/idea-ext.yml](.github/workflows/idea-ext.yml)
- [AGENTS.md](AGENTS.md)
- [extensions/frontend/src/shared/providers.generated.ts](extensions/frontend/src/shared/providers.generated.ts)
- [extensions/frontend/src/shared/providers.ts](extensions/frontend/src/shared/providers.ts)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ProviderNames.generated.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ProviderNames.generated.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/Providers.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/Providers.kt)
- [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/ProvidersTest.kt](extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/ProvidersTest.kt)
- [internal/llm/providers.go](internal/llm/providers.go)
- [internal/llm/providers_test.go](internal/llm/providers_test.go)
- [pages/public/provider-icons-NOTICE.txt](pages/public/provider-icons-NOTICE.txt)
- [pages/src/assets/providers/anthropic.svg](pages/src/assets/providers/anthropic.svg)
- [pages/src/assets/providers/deepseek.svg](pages/src/assets/providers/deepseek.svg)
- [pages/src/assets/providers/gemini.svg](pages/src/assets/providers/gemini.svg)
- [pages/src/assets/providers/kimi.svg](pages/src/assets/providers/kimi.svg)
- [pages/src/assets/providers/minimax.svg](pages/src/assets/providers/minimax.svg)
- [pages/src/assets/providers/mistral.svg](pages/src/assets/providers/mistral.svg)
- [pages/src/assets/providers/openai.svg](pages/src/assets/providers/openai.svg)
- [pages/src/assets/providers/qwen.svg](pages/src/assets/providers/qwen.svg)
- [pages/src/assets/providers/xai.svg](pages/src/assets/providers/xai.svg)
- [pages/src/assets/providers/zai.svg](pages/src/assets/providers/zai.svg)
- [pages/src/content/docs/en/configuration.md](pages/src/content/docs/en/configuration.md)
- [pages/src/content/docs/ja/configuration.md](pages/src/content/docs/ja/configuration.md)
- [pages/src/content/docs/ko/configuration.md](pages/src/content/docs/ko/configuration.md)
- [pages/src/content/docs/ru/configuration.md](pages/src/content/docs/ru/configuration.md)
- [pages/src/content/docs/zh/configuration.md](pages/src/content/docs/zh/configuration.md)

</details>



The **Provider Registry** is a static and authoritative catalog of supported LLM (Large Language Model) providers integrated into Open Code Review (OCR). It defines the built-in LLM providers, their communication protocols, connection endpoints, supported models, and auxiliary metadata such as environment variable keys for API authentication. This registry bridges the configuration system, the CLI interfaces, and the LLM client implementations by enabling provider lookup and discovery.

Sources: [internal/llm/providers.go:1-41](), [internal/llm/providers.go:45-216]()

---

## Purpose and Scope

The registry serves as a central static source of all built-in LLM providers that OCR supports out of the box. It specifies how OCR should connect to various LLM APIs with correct protocol specifications, base URLs, and model lists. It also maintains the fallback environment variables for API keys and flags indicating credentials sourced from ambient environments (e.g., AWS SigV4 for Bedrock).

This page documents:
- The static data structure used for provider metadata.
- The list of supported providers and their protocols.
- APIs for looking up and listing providers.
- The data flow linking user configuration, CLI, and internal LLM client code.
- Shared TypeScript and Kotlin presets for frontend/editor extensions for consistent UI representation.

Sources: [internal/llm/providers.go:1-41](), [internal/llm/providers.go:45-216]()

---

## Data Structure: `Provider`

The core data structure for the provider registry is the `Provider` struct, defined in the `llm` internal package [internal/llm/providers.go:23-41](). This struct encapsulates all necessary metadata about an LLM provider:

| Field | Type | Description |
| --- | --- | --- |
| `Name` | `string` | Unique internal identifier (e.g., `"dashscope"`). |
| `DisplayName` | `string` | Human-readable name shown in CLI TUI or editor UI. |
| `Protocol` | `string` | Canonical API protocol (e.g., `"anthropic"`, `"openai"`, `"openai-responses"`, `"anthropic-bedrock"`). Determines client implementation. |
| `BaseURL` | `string` | Default Base URL endpoint for API requests. |
| `AuthHeader` | `string` | The HTTP header used for API key authentication (e.g., `"x-api-key"` for Anthropic). |
| `EnvVar` | `string` | Environment variable name fallback for the API key if not configured explicitly. |
| `Models` | `[]string` | List of supported model IDs or names for the provider. |
| `AmbientAuth` | `bool` | True if credentials come from environment (e.g., AWS SigV4) instead of an explicit API key. |

This struct is the foundation for the static registry (`registry`) containing all known providers [internal/llm/providers.go:45-45](). The list is declared statically and augmented with code generation for frontend syncing.

Sources: [internal/llm/providers.go:13-41](), [internal/llm/providers.go:45-45]()

---

## Supported Providers and Protocols

OCR supports canonical protocols for LLM providers:

| Protocol Constant | Canonical Name | Description |
| --- | --- | --- |
| `ProtocolAnthropic` | `"anthropic"` | Uses Anthropic Claude-style Message API |
| `ProtocolOpenAIChatCompletions` | `"openai"` | OpenAI Chat Completions API (`/v1/chat/completions`) |
| `ProtocolOpenAIResponses` | `"openai-responses"` | OpenAI Responses API (`/v1/responses`) for reasoning models |
| `ProtocolAnthropicBedrock` | `"anthropic-bedrock"` | Amazon Bedrock based on Anthropic messages with SigV4 signing |

### Representative Provider Samples

| Provider | Protocol | Base URL / Host Info | Key Models / Notes |
| --- | --- | --- | --- |
| `anthropic` | `anthropic` | `https://api.anthropic.com` | `"claude-opus-5"`, `"claude-sonnet-5"`, others |
| `bedrock` | `anthropic-bedrock` | Host derived from AWS region, no static Base URL | e.g. `"us.anthropic.claude-opus-5"`, `"global.anthropic.claude-sonnet-5"` |
| `openai` | `openai` | `https://api.openai.com/v1` | `"gpt-5.5"`, `"gpt-5.4"`, `"gpt-5.4-mini"` |
| `openai-responses` | `openai-responses` | `https://api.openai.com/v1` | `"gpt-5.6-sol"`, `"gpt-5.6-terra"`, `"gpt-5.6-luna"` |
| `dashscope` | `openai` | `https://dashscope.aliyuncs.com/compatible-mode/v1` | Various Qwen and deepseek models |
| `volcengine` | `openai` | `https://ark.cn-beijing.volces.com/api/v3` | Various doubao-seed models |
| `deepseek` | `openai` | `https://api.deepseek.com` | `"deepseek-v4-pro"`, `"deepseek-flash"` |
| `kimi` | `openai` | `https://api.moonshot.cn/v1` | `"kimi-k2.7-code"`, `"kimi-k2.6"` |
| `z-ai` | `openai` | `https://open.bigmodel.cn/api/paas/v4` | `"glm-5.2"`, `"glm-5.1"`, `"glm-5-turbo"` |

Sources: [internal/llm/providers.go:15-41](), [internal/llm/providers.go:45-216](), [internal/llm/providers_test.go:185-223]()

---

## Provider Lookup and Listing API

To access provider data programmatically, the package offers two main functions:

### LookupProvider

Given a provider name (case-insensitive), `LookupProvider` returns a deep copy of the `Provider` struct if the provider exists, and a boolean indicating success [internal/llm/providers_test.go:12-46](). It carefully clones the `Models` slice to avoid unexpected mutations by consumers [internal/llm/providers_test.go:113-121]().

### ListProviders

`ListProviders` returns a sorted slice containing copies of all registered providers [internal/llm/providers_test.go:87-101](). The result is sorted alphabetically by `Name`, making it suitable for populating selection lists or autocomplete [internal/llm/providers_test.go:146-155]().

Sources: [internal/llm/providers_test.go:12-46](), [internal/llm/providers_test.go:87-101](), [internal/llm/providers_test.go:113-121](), [internal/llm/providers_test.go:146-155]()

---

## Data Flow Diagram: Provider Registry Lookup

This diagram bridges Natural Language Space to Code Entity Space by illustrating how user configuration commands, config files, and CLI interact with the internal registry (`registry`) to resolve provider metadata via `LookupProvider` and `ListProviders` during review session execution.

Title: "Provider Registry Lookup Data Flow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        User["UserConfigCommand"] -->|"ocr config provider"| ConfigFile["config.json"]
        ConfigFile -->|"provider name"| LookupProvider["LookupProvider"]
        User -->|"ocr config model / TUI"| ListProviders["ListProviders"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        registry["registry []Provider"] -->|"Init static slice"| registryMap["registryMap"]
        registryMap -->|"Case-insensitive lookup"| LookupProvider
        LookupProvider -->|"Returns deep copy"| ProviderCopy["Provider struct copy"]
        ListProviders -->|"Returns sorted slice"| ProviderList["Sorted Provider slice"]
    end

    subgraph ExecutionSpace["ExecutionSpace"]
        ProviderCopy -->|"Configures client"| LlmClient["NewLLMClient"]
    end
```

Sources: [internal/llm/providers.go:23-41](), [internal/llm/providers_test.go:12-101]()

---

## Implementation Details

### Initialization and Thread Safety

On package initialization, the static registry slice is copied into a map keyed by lowercased provider names to ensure quick, case-insensitive lookups. This map is immutable after initialization, providing thread-safe concurrent reads in parallel review or session runs.

Sources: [internal/llm/providers.go:45-216]()

### Copying with Immutability Guarantees

Functions such as `LookupProvider` and `ListProviders` return copies, including a fresh copy of the model list slice. This follows the principle that the provider registry is read-only static data — returned copies protect it from accidental mutation by client code.

Unit tests confirm this behavior:
- `TestListProviders_ReturnsCopy` verifies that modifying the returned list does not affect the internal registry [internal/llm/providers_test.go:103-111]().
- `TestLookupProvider_ReturnsCopyOfModels` verifies that modifying the models slice on a returned provider does not mutate the static registry [internal/llm/providers_test.go:113-121]().

Sources: [internal/llm/providers_test.go:103-121]()

### Protocol Specific Considerations

- **AWS Bedrock (`bedrock` provider)**: Uses `AmbientAuth = true` [internal/llm/providers.go:75-79]().
  - No API key needed.
  - The host is dynamically constructed based on configured AWS region and profile.
  - Requests are signed using the AWS SigV4 process with ambient credentials.
  - This provider is not available through the legacy `llm.protocol` environment variable.
- **OpenAI Responses API (`openai-responses` protocol)**:
  - Dedicated to models that require OpenAI Responses API (`/v1/responses`) [internal/llm/providers.go:113-116]().
  - Avoids errors related to using reasoning with tool calls.
  - Example models: `gpt-5.6-sol`, `gpt-5.6-terra`, `gpt-5.6-luna` [internal/llm/providers.go:119-122]().

Sources: [internal/llm/providers.go:75-89](), [internal/llm/providers.go:113-123]()

---

## Shared TypeScript and Kotlin Presets for the Frontend and Editors

Frontend parts of OCR — including VS Code and IntelliJ IDEA extensions — use a mirrored static list of provider presets in TypeScript and Kotlin to represent provider options consistently in UI components. This is generated via `go generate ./internal/llm` [internal/llm/providers.go:6-6]().

### Diagram: Frontend and Go Registry Synchronization

This diagram bridges Natural Language Space to Code Entity Space by showing how code generation directives (`go generate`) propagate provider definitions from Go source structures to generated TypeScript and Kotlin presets (`PROVIDER_PRESETS` and `ProviderNames.generated.kt`) consumed by editor UIs.

Title: "Provider Presets Synchronization Architecture"
```mermaid
graph LR
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        UIUser["EditorOrWebUIUser"] -->|"Select provider preset"| WebUI["Webview UI Components"]
    end

    subgraph TypeScriptSpace["TypeScriptSpace"]
        PROVIDERS_TS["providers.generated.ts"] -->|"Defines PROVIDER_PRESETS"| OcrProviderPreset["OcrProviderPreset"]
        lookupPreset["lookupPreset"] -->|"Client preset lookup"| WebUI
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        registryGo["internal/llm/providers.go"] -->|"go generate ./internal/llm"| PROVIDERS_TS
        registryGo -->|"go generate ./internal/llm"| KotlinGen["ProviderNames.generated.kt"]
        KotlinGen -->|"generatedPresetProviderNames()"| KotlinHost["Providers.kt isPresetProvider"]
    end

    OcrProviderPreset -->|"Mirrors Provider struct"| registryGo
```

Sources: [internal/llm/providers.go:6-6](), [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/Providers.kt:8-16](), [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/ProvidersTest.kt:27-46]()

---

## Summary

- The **Provider Registry** is a static, read-only list of supported LLM providers embedded in OCR.
- It exposes lookup and listing APIs by name.
- Supports multiple protocols (`anthropic`, `openai`, `openai-responses`, `anthropic-bedrock`).
- Enables configuration UI and CLI to present consistent provider choices.
- Supports environment variable fallback and ambient authentication (e.g., AWS Bedrock).
- Registry data is mirrored to TypeScript and Kotlin code in frontend/editor extensions via code generation [internal/llm/providers.go:6-6]().

Sources: [internal/llm/providers.go:1-41](), [internal/llm/providers_test.go:12-33]()

---

# Page: LLM Client and Endpoint Resolution

# LLM Client and Endpoint Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/opencodereview/llm_cmd.go](cmd/opencodereview/llm_cmd.go)
- [cmd/opencodereview/llm_cmd_test.go](cmd/opencodereview/llm_cmd_test.go)
- [cmd/opencodereview/timeout_help_test.go](cmd/opencodereview/timeout_help_test.go)
- [internal/config/testconnection/task.json](internal/config/testconnection/task.json)
- [internal/config/testconnection/testconnection.go](internal/config/testconnection/testconnection.go)
- [internal/config/testconnection/testconnection_test.go](internal/config/testconnection/testconnection_test.go)
- [internal/llm/bedrock_test.go](internal/llm/bedrock_test.go)
- [internal/llm/client.go](internal/llm/client.go)
- [internal/llm/client_params_test.go](internal/llm/client_params_test.go)
- [internal/llm/client_test.go](internal/llm/client_test.go)
- [internal/llm/request_timeout.go](internal/llm/request_timeout.go)
- [internal/llm/request_timeout_test.go](internal/llm/request_timeout_test.go)
- [internal/llm/resolver.go](internal/llm/resolver.go)
- [internal/llm/resolver_keycmd_test.go](internal/llm/resolver_keycmd_test.go)
- [internal/llm/resolver_test.go](internal/llm/resolver_test.go)
- [internal/llm/responses_client.go](internal/llm/responses_client.go)
- [internal/llm/responses_client_test.go](internal/llm/responses_client_test.go)
- [internal/llm/sessionkey.go](internal/llm/sessionkey.go)
- [internal/llm/sessionkey_test.go](internal/llm/sessionkey_test.go)
- [internal/llm/test_stderr_test.go](internal/llm/test_stderr_test.go)
- [internal/llmloop/compression.go](internal/llmloop/compression.go)
- [internal/llmloop/compression_test.go](internal/llmloop/compression_test.go)

</details>



## Purpose and Scope
This page details the LLM integration layer in Open Code Review (OCR). It covers the credential resolution chain (`ResolveEndpoint`), protocol-specific client implementations (`AnthropicClient`, `OpenAIClient`, `OpenAIResponsesClient`, `AnthropicBedrockClient`), ChatGPT OAuth handling, token counting, session keys, reasoning content replay, timeout boundaries, and retry mechanisms.

Sources: [internal/llm/client.go:4-10](), [internal/llm/resolver.go:19-48]()

## Endpoint Resolution Strategy and Credential Chain

The endpoint resolution system transforms configuration files, environment variables, and shell configurations into a unified `ResolvedEndpoint` structure [internal/llm/resolver.go:19-48](). The orchestration function `ResolveEndpointWithOptions` executes strategies in priority order [internal/llm/resolver.go:103-157]().

### Resolution Priority Order and Strategies

1. **OCR Config File**: Resolved via `tryOCRConfig` reading `~/.opencodereview/config.json` [internal/llm/resolver.go:113](). Supports static API keys, `api_key_cmd` executable invocations, and preset overrides. If both a static key and `api_key_cmd` are provided, the static key takes precedence and a warning is logged. Whitespace-only command strings are treated as unset.
2. **OCR Environment Variables**: Uses `OCR_LLM_URL`, `OCR_LLM_TOKEN`, and `OCR_LLM_MODEL` processed in `tryOCREnv` [internal/llm/resolver.go:138]().
3. **Claude Code Environment Variables**: Fallback compatibility layer supporting `ANTHROPIC_BASE_URL`, `ANTHROPIC_AUTH_TOKEN`, and `ANTHROPIC_MODEL` handled by `tryCCEnv` [internal/llm/resolver.go:139]().
4. **Shell RC File**: Scans shell configuration files via `tryShellRC` [internal/llm/resolver.go:140]().

Global environment overrides like `OCR_LLM_TIMEOUT` and `OCR_LLM_EXTRA_HEADERS` are parsed via `parseEnvOverrides` and applied in `finalizeResolvedEndpoint` [internal/llm/resolver.go:113-116,130](). Ambient-auth endpoints (such as AWS Bedrock using SigV4) are validated without requiring explicit URL or token values [internal/llm/resolver.go:42-48,150-151]().

### Diagram: Natural Language Space to Code Entity Space — Endpoint Resolution Chain

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_CFG["ConfigFileConfig"]
        NL_ENV["OCREnvironmentVariables"]
        NL_CC["ClaudeCodeEnvironment"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RE_OPT["ResolveEndpointWithOptions"]
        OCR_CFG["tryOCRConfig"]
        OCR_ENV["tryOCREnv"]
        CC_ENV["tryCCEnv"]
        SHELL_RC["tryShellRC"]
        FIN["finalizeResolvedEndpoint"]
        STRUCT["ResolvedEndpoint"]
    end

    NL_CFG --> RE_OPT
    NL_ENV --> RE_OPT
    NL_CC --> RE_OPT

    RE_OPT --> OCR_CFG
    RE_OPT --> OCR_ENV
    RE_OPT --> CC_ENV
    RE_OPT --> SHELL_RC

    OCR_CFG --> FIN
    OCR_ENV --> FIN
    CC_ENV --> FIN
    SHELL_RC --> FIN
    FIN --> STRUCT
```

Sources: [internal/llm/resolver.go:19-48](), [internal/llm/resolver.go:103-157]()

## LLM Client Architecture and Protocol Implementations

OCR abstracts vendor protocols behind the `LLMClient` interface, which defines completion handling with context [internal/llm/client.go:91-94]().

### Protocol-Specific Clients and ChatGPT OAuth

- **AnthropicClient**: Formats requests for the Anthropic Messages API, applying cache control directives and handling authentication headers (`x-api-key` or `authorization`) [internal/llm/resolver.go:27]().
- **AnthropicBedrockClient**: Routes requests to AWS Bedrock using AWS SigV4 ambient authentication, utilizing AWS profiles and regions without requiring static tokens [internal/llm/resolver.go:42-53]().
- **OpenAIClient**: Communicates with OpenAI Chat Completions endpoints or compatible gateways with URL normalization [internal/llm/client_test.go:24-64]().
- **OpenAIResponsesClient**: Targets the OpenAI Responses API (`/v1/responses`), performing URL normalization, system instruction aggregation into `Instructions`, and function-call output mapping [internal/llm/responses_client.go:30-110](). Supports `ChatGPTPlan` authentication via `chatgptauth` integration to fetch dynamic OAuth access tokens when operating under ChatGPT plan modes [internal/llm/responses_client.go:54-88]().

### Diagram: Natural Language Space to Code Entity Space — Client Abstraction and Protocols

```mermaid
graph TD
    subgraph NaturalLanguageProtocols["Natural Language Protocols"]
        NLP_ANT["AnthropicMessagesProtocol"]
        NLP_BED["AWSBedrockSigV4Protocol"]
        NLP_OAI["OpenAIChatCompletionsProtocol"]
        NLP_RESP["OpenAIResponsesAPIProtocol"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        INTF["LLMClient"]
        AC["AnthropicClient"]
        ABC["NewAnthropicBedrockClient"]
        OAC["OpenAIClient"]
        ORC["OpenAIResponsesClient"]
    end

    NLP_ANT --> AC
    NLP_BED --> ABC
    NLP_OAI --> OAC
    NLP_RESP --> ORC

    AC --> INTF
    ABC --> INTF
    OAC --> INTF
    ORC --> INTF
```

Sources: [internal/llm/client.go:91-94](), [internal/llm/resolver.go:27-53](), [internal/llm/responses_client.go:30-110]()

## Token Counting, Native Reasoning Content, and Session Keys

OCR measures prompt and completion token counts using tokenizers such as `tiktoken` to respect provider limits. For native reasoning items (e.g., DeepSeek or Anthropic thinking blocks), heuristic payload estimation is utilized via `NativeTurn.EstimatedTokens()` [internal/llm/client.go:139-162](). Total message token counts combine visible text and native replay payloads using `CountMessagesTokens` [internal/llmloop/compression.go:75-81]().

- **Session Keys**: Session identifiers generate random or specific session keys via `NewSessionKey()` and dynamically expand templates in extra headers or request bodies [internal/llm/responses_client.go:46-48]().
- **Prompt Caching**: Structured caches optimize repeated queries in iterative agent loops and reduce token overhead.

Sources: [internal/llm/client.go:139-162](), [internal/llmloop/compression.go:75-81](), [internal/llm/responses_client.go:46-48]()

## Retry Boundaries and Timeout Management

Robust error handling and backoff policies govern network interactions:
- **Timeouts**: Per-request timeouts are bounded using `httpClientWithHeaderTimeout`, appending `responseHeaderTimeoutMargin` to prevent premature context deadline races [internal/llm/client.go:58-77](). `bedrockConfigLoadTimeout` caps AWS configuration load steps [internal/llm/client.go:46]().
- **Retry Boundaries**: Requests configure additional retry status codes (`RetryCodes`) within `ResolvedEndpoint` to handle transient network or rate-limit failures via exponential backoff [internal/llm/resolver.go:36]().
- **Retry Observers**: Middleware tracks attempt failures and feeds into `retryCollector` for telemetry reporting [internal/llm/responses_client.go:66-74]().

Sources: [internal/llm/client.go:46-77](), [internal/llm/resolver.go:36](), [internal/llm/responses_client.go:66-74]()

## Key Functions and Classes

| Entity | Location | Role |
| :--- | :--- | :--- |
| `ResolvedEndpoint` | `internal/llm/resolver.go` | Holds configuration data including URL, token, model, protocol, and ambient auth metadata [internal/llm/resolver.go:19-48]() |
| `ResolveEndpointWithOptions` | `internal/llm/resolver.go` | Main entry point for resolving endpoints across priority strategies [internal/llm/resolver.go:103-157]() |
| `OpenAIResponsesClient` | `internal/llm/responses_client.go` | Client adapter for the OpenAI Responses API endpoint with ChatGPT OAuth support [internal/llm/responses_client.go:30-34]() |
| `NativeTurn` | `internal/llm/client.go` | Encapsulates opaque provider replay state and performs token estimation [internal/llm/client.go:123-162]() |
| `httpClientWithHeaderTimeout` | `internal/llm/client.go` | Custom HTTP client factory enforcing response header timeout margins [internal/llm/client.go:58-77]() |

Sources: [internal/llm/resolver.go:19-157](), [internal/llm/responses_client.go:30-34](), [internal/llm/client.go:58-162]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/preview_test.go](internal/agent/preview_test.go)
- [internal/config/allowlist/allowed_ext_test.go](internal/config/allowlist/allowed_ext_test.go)
- [internal/config/allowlist/default_exclude_patterns.json](internal/config/allowlist/default_exclude_patterns.json)
- [internal/config/allowlist/supported_file_types.json](internal/config/allowlist/supported_file_types.json)
- [internal/config/rules/rule_docs/nushell.md](internal/config/rules/rule_docs/nushell.md)
- [internal/config/rules/system_rules.json](internal/config/rules/system_rules.json)
- [internal/config/rules/system_rules_test.go](internal/config/rules/system_rules_test.go)
- [pages/src/content/docs/en/review-rules.md](pages/src/content/docs/en/review-rules.md)
- [pages/src/content/docs/ja/review-rules.md](pages/src/content/docs/ja/review-rules.md)
- [pages/src/content/docs/ko/review-rules.md](pages/src/content/docs/ko/review-rules.md)
- [pages/src/content/docs/ru/review-rules.md](pages/src/content/docs/ru/review-rules.md)
- [pages/src/content/docs/zh/review-rules.md](pages/src/content/docs/zh/review-rules.md)

</details>



Open Code Review (OCR) employs a layered configuration system that balances global user preferences with project- and task-specific customizations [cmd/opencodereview/config_cmd.go:19-42](). This architecture coordinates low-level provider credentials, review rules, prompt templates, and file filtering allowlists [internal/config/rules/system_rules.json:1-58](). 

The configuration sources are organized by a strict precedence hierarchy, enabling flexible overrides while ensuring sensible defaults [cmd/opencodereview/config_cmd.go:101-129](). At runtime, OCR merges these layers to build the effective configuration for review and scan agents [internal/config/rules/system_rules_test.go:59-63]().

Sources: [cmd/opencodereview/config_cmd.go:19-42](), [cmd/opencodereview/config_cmd.go:101-129](), [internal/config/rules/system_rules.json:1-58](), [internal/config/rules/system_rules_test.go:59-63]()

---

## Configuration Hierarchy Overview

OCR resolves configuration and rules across a multi-tier priority chain [cmd/opencodereview/config_cmd.go:19-42]():

| Priority | Configuration Source | Description |
|----------|---------------------|-------------|
| 1 (Highest) | CLI Override (`--rule` flag, `ocr config set`) | Explicit command-line flags or set values that override all other levels [cmd/opencodereview/config_cmd.go:46-54]() |
| 2 | Project Rule File (`<repo>/.opencodereview/rule.json`) | Repository-local rules intended to be safely committed and shared [internal/config/rules/system_rules_test.go:59-63]() |
| 3 | User Global Config (`~/.opencodereview/config.json`) | User-wide preferences, model selections, and provider credentials [cmd/opencodereview/config_cmd.go:92-99]() |
| 4 (Lowest) | Embedded System Defaults (`system_rules.json`) | Built-in language-specific rules shipped directly inside the binary [internal/config/rules/system_rules.json:1-58]() |

The resolution mechanism falls back gracefully: if a higher-priority file is absent, the system checks the next tier without throwing errors [cmd/opencodereview/config_cmd.go:107-110](). Because the system layer is embedded, a baseline rule set is always present [internal/config/rules/system_rules.json:1-58]().

Title: "OCRConfigurationEntityMap"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PR["ProjectRuleJSON"]
        SR["SystemRulesJSON"]
        RD["RuleDocsMarkdown"]
        TT["TaskTemplateJSON"]
    end

    subgraph "CodeEntitySpace"
        CFG["ConfigStruct"]
        RES["SystemRuleResolver"]
        FF["FileFilterPipeline"]
        PE["ProviderEntry"]
        RE["ResolvedEndpoint"]
    end

    PR -- "Overrides" --> RES
    SR -- "ProvidesDefaults" --> RES
    RD -- "LoadedBy" --> RES
    CFG -- "Contains" --> PE
    CFG -- "ResolvesTo" --> RE
    PR -- "Defines" --> FF
    
    RES -- "DeterminesRuleFor" --> Path["FilePath"]
    FF -- "Filters" --> Path
```
Sources: [cmd/opencodereview/config_cmd.go:19-99](), [internal/config/rules/system_rules.json:1-58](), [internal/config/rules/system_rules_test.go:59-63]()

---

## 4.1 User and Provider Configuration

Global user and provider settings reside in `~/.opencodereview/config.json` [cmd/opencodereview/config_cmd.go:92-99](). This file tracks provider selection, API credentials, target models, and token limits [cmd/opencodereview/config_cmd_test.go:39-48](). Management is handled via CLI subcommands like `ocr config set` and interactive Bubble Tea terminal user interfaces (TUI) [cmd/opencodereview/config_cmd.go:46-83](), [cmd/opencodereview/provider_tui.go:13-18](). The codebase enforces secure file permissions (`0600`) and masks sensitive credentials upon output [cmd/opencodereview/provider_cmd_test.go:43-67](), [cmd/opencodereview/config_cmd.go:131-138]().

For details, see [User and Provider Configuration](#4.1).

Sources: [cmd/opencodereview/config_cmd.go:21-99](), [cmd/opencodereview/config_cmd_test.go:39-48](), [cmd/opencodereview/provider_tui.go:13-18](), [cmd/opencodereview/provider_cmd_test.go:43-67]()

---

## 4.2 Review Rules Engine

The review rules engine dictates model focus areas per file path using a four-tier rule resolution chain [internal/config/rules/system_rules.json:1-58](), [internal/config/rules/system_rules_test.go:19-50](). Configuration files declare `include` glob filters, `exclude` patterns, and ordered rule definitions linking paths to prompt directives [internal/config/rules/system_rules.json:1-58](). Glob pattern matching supports brace expansion alongside system rule merging via `merge_system_rule` flags [internal/config/rules/system_rules_test.go:19-50]().

For details, see [Review Rules Engine](#4.2).

Sources: [internal/config/rules/system_rules.json:1-58](), [internal/config/rules/system_rules_test.go:19-50]()

---

## 4.3 Prompt Templates and Task Configuration

Review operations are divided into structured tasks governed by prompt templates [pages/src/content/docs/en/review-rules.md:150-165](). These templates define task types (`MAIN_TASK`, `PLAN_TASK`), execution timeouts, token budgeting limits, and dynamic markdown prompt resolution based on active rules [pages/src/content/docs/en/review-rules.md:150-165]().

For details, see [Prompt Templates and Task Configuration](#4.3).

Sources: [pages/src/content/docs/en/review-rules.md:150-165]()

---

## 4.4 File Allowlist and Filtering

Files are processed through a filtering pipeline enforcing supported extension allowlists, default exclusion patterns, binary file detection, and secret path protections [internal/config/allowlist/supported_file_types.json:1-117](), [internal/config/allowlist/default_exclude_patterns.json:1-105](). Include and exclude override settings provide user customization while maintaining strict security boundaries [pages/src/content/docs/en/review-rules.md:140-165]().

For details, see [File Allowlist and Filtering](#4.4).

Sources: [internal/config/allowlist/supported_file_types.json:1-117](), [internal/config/allowlist/default_exclude_patterns.json:1-105](), [internal/config/allowlist/allowed_ext_test.go:144-227]()

---

### Rule Resolution and Filtering Architecture

Title: "RuleResolutionArchitectureMap"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SJSON["system_rules.json"]
        DEXT["supported_file_types.json"]
        DEXC["default_exclude_patterns.json"]
        DSEC["default_secret_patterns.json"]
    end

    subgraph "CodeEntitySpace"
        LD["LoadDefault()"]
        EX["expandBraces()"]
        SF["IsAllowedExt()"]
        FP["SelectFiles()"]
    end

    SJSON -- "ParsedBy" --> LD
    DEXT -- "EnforcedBy" --> SF
    DEXC -- "CheckedIn" --> FP
    DSEC -- "CheckedIn" --> FP
    LD -- "Uses" --> EX
    SF -- "CalledBy" --> FP
```
Sources: [internal/config/rules/system_rules_test.go:59-63](), [internal/config/allowlist/allowed_ext_test.go:200-248]()

---

For comprehensive guidance and deeper technical details, consult the child pages below:

- [User and Provider Configuration](#4.1) — Configuration file schema, `ocr config` commands, interactive TUI, and secure persistence.
- [Review Rules Engine](#4.2) — Priority chain, glob pattern matching, rule merging logic, and system rules.
- [Prompt Templates and Task Configuration](#4.3) — Task types, timeouts, token limits, and prompt resolution details.
- [File Allowlist and Filtering](#4.4) — Extension allowlists, exclude patterns, secret path detection, and filter pipeline.

---

# Page: User and Provider Configuration

# User and Provider Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/opencodereview/config_cmd.go](cmd/opencodereview/config_cmd.go)
- [cmd/opencodereview/config_cmd_test.go](cmd/opencodereview/config_cmd_test.go)
- [cmd/opencodereview/flags_test.go](cmd/opencodereview/flags_test.go)
- [cmd/opencodereview/provider_cmd.go](cmd/opencodereview/provider_cmd.go)
- [cmd/opencodereview/provider_cmd_test.go](cmd/opencodereview/provider_cmd_test.go)
- [cmd/opencodereview/provider_tui.go](cmd/opencodereview/provider_tui.go)
- [cmd/opencodereview/provider_tui_funcs_test.go](cmd/opencodereview/provider_tui_funcs_test.go)
- [cmd/opencodereview/provider_tui_test.go](cmd/opencodereview/provider_tui_test.go)
- [internal/llm/providers.go](internal/llm/providers.go)
- [internal/llm/providers_test.go](internal/llm/providers_test.go)
- [pages/src/content/docs/en/configuration.md](pages/src/content/docs/en/configuration.md)
- [pages/src/content/docs/ja/configuration.md](pages/src/content/docs/ja/configuration.md)
- [pages/src/content/docs/ko/configuration.md](pages/src/content/docs/ko/configuration.md)
- [pages/src/content/docs/ru/configuration.md](pages/src/content/docs/ru/configuration.md)
- [pages/src/content/docs/zh/configuration.md](pages/src/content/docs/zh/configuration.md)

</details>



## Purpose and Scope
This page documents the user and provider configuration subsystem in Open Code Review (OCR). It details the `config.json` schema, non-interactive management commands (`ocr config set`, `ocr config unset`), the interactive Bubble Tea-based TUI (`ocr config provider`), and secure configuration file persistence with Unix file permission `0o600`.

Sources: [cmd/opencodereview/config_cmd.go:20-74]()

---

## Configuration Storage, Persistence, and Security

### Configuration File Location and Access Control

OCR's global configuration file is stored at the default path:

```
~/.opencodereview/config.json
```

This path is determined by the `defaultConfigPath()` function, which resolves the user's home directory and appends the `.opencodereview/config.json` path [cmd/opencodereview/config_cmd.go:92-98]().

For read-only operations, the configuration path may be overridden by the environment variable `OCR_CONFIG_PATH` via `resolveConfigPath()`. However, write commands such as `ocr config set` strictly enforce using the default config path to avoid credential redirection or accidental damage [cmd/opencodereview/config_cmd.go:100-108]().

### Secure File Persistence

Security best practices are enforced by persisting configuration files with file mode `0o600` (read/write for owner only). This is handled in `saveConfig()`, which ensures creation and atomic writing with correct permissions set on the file. On UNIX-like systems, existing config files with more permissive modes (e.g., `0o644`) are tightened to `0o600` upon saving, preventing unauthorized access to sensitive API keys and tokens [cmd/opencodereview/provider_cmd_test.go:43-124]().

Sources: [cmd/opencodereview/config_cmd.go:92-108](), [cmd/opencodereview/provider_cmd_test.go:43-124]()

---

## Configuration Schema and Data Structures

OCR's configuration supports official preset providers, custom user-defined providers, and MCP servers. The primary structure is a JSON object mapping to the `Config` Go struct. Key fields include:

| Configuration Field          | Go Struct Field / Type                   | Description                                                                |
|-----------------------------|----------------------------------------|----------------------------------------------------------------------------|
| `provider`                  | `Config.Provider` (`string`)            | Active provider name (preset/custom)                                      |
| `model`                     | `Config.Model` (`string`)               | Selected model name for the active provider                              |
| `providers`                 | `Config.Providers` (`map[string]ProviderEntry`) | Preset provider entries with API keys, URLs, protocol details         |
| `custom_providers`          | `Config.CustomProviders` (`map[string]ProviderEntry`) | User-defined custom LLM gateways and models                         |
| `max_tokens`                | `Config.MaxTokens` (`int`)               | Global override for maximum tokens per file prompt                        |
| `effort`                    | `Config.Effort` (`string`)               | Reasoning effort preset - predefined levels like `low`, `medium`, `high` |

### ProviderEntry Structure

Each `ProviderEntry` contains fields for:

- `APIKey`, `APIKeyCmd` — static key or shell command to retrieve it.
- `URL` — base endpoint URL.
- `Protocol` — canonical protocol name (e.g., `anthropic`, `openai`).
- `Model` and a slice of `Models` for allowed models.
- `AuthHeader` — HTTP header name for the key (e.g., `"authorization"` or `"x-api-key"`).
- Additional fields for timeouts, extra headers, or body parameters [cmd/opencodereview/config_cmd_test.go:162-181]().

Sources: [cmd/opencodereview/config_cmd.go:186-224](), [cmd/opencodereview/config_cmd_test.go:39-181]()

---

## Endpoint Resolution and Client Architecture

OCR resolves the effective LLM endpoint and credentials to use upon each run via `internal/llm.ResolveEndpointWithOptions`. This function considers multiple resolution strategies in order:

1. Explicit CLI provider/model override.
2. OCR config file at `~/.opencodereview/config.json`.
3. Environment variables `OCR_LLM_*`.
4. Claude Code environment variables (`ANTHROPIC_*`).
5. Shell RC files (`~/.ocr-rc` or similar).

It selects the first complete endpoint including URL, token, and model, normalizing fields like protocol and auth headers.

Title: "Endpoint Resolution and Client Factory Data Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ConfigJSON["~/.opencodereview/config.json"]
        EnvVars["EnvironmentVariables"]
        CLIOverride["CLIFlags(--provider/--model)"]
    end

    subgraph "CodeEntitySpace"
        Resolve["internal/llm.ResolveEndpointWithOptions"]
        TryConfig["internal/llm.tryOCRConfig"]
        TryEnv["internal/llm.tryOCREnv"]
        ClientFactory["internal/llm.NewLLMClient"]
        AnthropicCl["internal/llm.AnthropicClient"]
        OpenAICl["internal/llm.OpenAIClient"]
    end

    ConfigJSON --> TryConfig
    EnvVars --> TryEnv
    CLIOverride --> Resolve
    TryConfig --> Resolve
    TryEnv --> Resolve
    Resolve --> ClientFactory
    ClientFactory --> AnthropicCl
    ClientFactory --> OpenAICl
```

Sources: [cmd/opencodereview/config_cmd.go:92-99]()

---

## Interactive Provider TUI (Bubble Tea State Machine)

The command `ocr config provider` launches the interactive TUI config wizard using the Bubble Tea framework [cmd/opencodereview/provider_cmd.go:19-36](). 

### TUI Initialization and Entry Point

- Starts with loading the current config from disk [cmd/opencodereview/provider_cmd.go:25-28]().
- Creates a `providerTUIModel` state instance via `newProviderTUI(cfg, configPath)` [cmd/opencodereview/provider_cmd.go:30]().
- Runs the Bubble Tea program loop until the user cancels or confirms [cmd/opencodereview/provider_cmd.go:31-44]().

### UI Structure

The TUI divides interactions across three tabs defined in `providerTab` [cmd/opencodereview/provider_tui.go:28-35]():

- **Official providers tab** (`tabOfficial`) — Select from known preset providers.
- **Custom providers tab** (`tabCustom`) — Manage user-defined gateways.
- **Manual tab** (`tabManual`) — Raw URL, protocol, model, and auth token input.

Within each tab, multi-step forms solicit information:

- Provider selection
- Model selection
- API key or token input

Title: "Navigation State Machine Diagram"
```mermaid
stateDiagram-v2
    [*] --> stepProvider : "ocr config provider"
    
    state stepProvider {
        [*] --> tabOfficial : "Default Tab"
        tabOfficial --> tabCustom : "Right / Tab"
        tabCustom --> tabManual : "Right / Tab"
        tabManual --> tabOfficial : "Tab (wrap)"
    }

    stepProvider --> stepModel : "Enter (Select Provider)"
    stepModel --> stepAPIKey : "Enter (Select Model)"
    stepAPIKey --> Finalize : "Enter (Submit Key)"
    
    stepModel --> stepProvider : "Esc key"
    stepAPIKey --> stepModel : "Esc key"
    
    state Finalize {
        [*] --> SaveConfig : "saveConfig() & 0o600 perm"
        SaveConfig --> TestLLM : "runLLMTest()"
    }
    
    Finalize --> [*] : "Persist to ~/.opencodereview/config.json"
```

Features:

- The TUI supports tab switching with arrow keys or tab key only at the provider selection step [cmd/opencodereview/provider_tui_test.go:48-144]().
- Esc key backs up a step or cancels configuration [cmd/opencodereview/provider_tui_test.go:163-212]().
- On confirmation, applies configuration changes and runs a connectivity test (`runLLMTestPath`) to validate [cmd/opencodereview/provider_cmd.go:148]().

Sources: [cmd/opencodereview/provider_cmd.go:19-57](), [cmd/opencodereview/provider_tui.go:20-56](), [cmd/opencodereview/provider_tui.go:130-190](), [cmd/opencodereview/provider_tui_test.go:49-144]()

---

## Configuration Mutation and Persistence Pipeline

User inputs from CLI or TUI result in setting, unsetting, or deleting configuration fields, followed by persistence to disk [cmd/opencodereview/config_cmd.go:101-118](), [cmd/opencodereview/provider_cmd.go:46-57]().

### Workflow:

1. User sets values via:
   - CLI: `ocr config set <key> <value>` [cmd/opencodereview/config_cmd.go:46-54]()
   - TUI: interactive selection & entry [cmd/opencodereview/provider_cmd.go:19-35]().

2. Internal mutation applies via the function `setConfigValue(cfg, key, value)` which edits the in-memory `Config` struct, normalizing fields (e.g., trimming URLs, validating auth headers) [cmd/opencodereview/config_cmd_test.go:19-37]().

3. The updated `Config` struct is serialized to JSON and saved with `0o600` permissions via `saveConfig()` [cmd/opencodereview/provider_cmd_test.go:43-67]().

4. For interactive provider config (`ocr config provider`), the code branches into applying manual, custom, or official provider config with distinct application logic [cmd/opencodereview/provider_cmd.go:46-57]().

Title: "Configuration Mutation and Persistence Pipeline"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserTUI["InteractiveTUISelection"]
        CLIArgs["CLICommandArguments"]
    end

    subgraph "CodeEntitySpace"
        ConfigCmd["cmd/opencodereview.runConfigSet"]
        ProviderCmd["cmd/opencodereview.runConfigProvider"]
        SetConfig["cmd/opencodereview.setConfigValue"]
        SaveCfg["cmd/opencodereview.saveConfig"]
        ConfigFile["~/.opencodereview/config.json"]
    end

    UserTUI --> ProviderCmd
    CLIArgs --> ConfigCmd
    ProviderCmd --> SaveCfg
    ConfigCmd --> SetConfig
    SetConfig --> SaveCfg
    SaveCfg --> ConfigFile
```

Sources: [cmd/opencodereview/config_cmd.go:101-129](), [cmd/opencodereview/provider_cmd.go:19-230](), [cmd/opencodereview/provider_cmd_test.go:43-124]()

---

## Non-Interactive CLI Management (`ocr config set` & `unset`)

To support scripting and CI/CD use cases, OCR provides non-interactive CLI commands [cmd/opencodereview/config_cmd.go:31-39]():

### `ocr config set <key> <value>`

The handler `runConfigSet(key, value)` [cmd/opencodereview/config_cmd.go:101-129]():

- Loads or creates the configuration [cmd/opencodereview/config_cmd.go:107]().
- Calls `setConfigValue()` to validate and mutate the `Config` object [cmd/opencodereview/config_cmd.go:112]().
- Saves the updated config [cmd/opencodereview/config_cmd.go:116]().
- Masks secret values (like `api_key` or `auth_token`) in CLI output via `shouldMaskConfigValue()` while showing command-line retrieval variants (`api_key_cmd`) unmasked for transparency [cmd/opencodereview/config_cmd.go:120-123](), [cmd/opencodereview/config_cmd_test.go:183-204]().
- Prints a user warning when mixing legacy `llm.*` keys with provider-based config [cmd/opencodereview/config_cmd.go:125-127]().

### `ocr config unset <key>`

The handler `runConfigUnset(key)` supports removal of specific keys [cmd/opencodereview/config_cmd.go:140-169]():

- `provider`: Clears active provider and model bindings [cmd/opencodereview/config_cmd.go:146]().
- `max_tokens`: Resets max tokens override to zero (uses embedded defaults) [cmd/opencodereview/config_cmd.go:149]().
- `effort`: Resets effort preset [cmd/opencodereview/config_cmd.go:152]().
- `custom_providers.<name>`: Deletes named custom providers [cmd/opencodereview/config_cmd.go:162]().
- `mcp_servers.<name>`: Deletes MCP server config entries [cmd/opencodereview/config_cmd.go:164]().

Internally calls specialized unset functions (e.g., `unsetActiveProvider()`, `unsetMaxTokens()`, `unsetEffort()`, `unsetCustomProvider()`) to safely mutate and persist configs [cmd/opencodereview/config_cmd.go:140-234]().

Sources: [cmd/opencodereview/config_cmd.go:101-234](), [cmd/opencodereview/config_cmd_test.go:183-204]()

---

# Page: Review Rules Engine

# Review Rules Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/preview_test.go](internal/agent/preview_test.go)
- [internal/config/allowlist/allowed_ext_test.go](internal/config/allowlist/allowed_ext_test.go)
- [internal/config/allowlist/default_exclude_patterns.json](internal/config/allowlist/default_exclude_patterns.json)
- [internal/config/allowlist/supported_file_types.json](internal/config/allowlist/supported_file_types.json)
- [internal/config/rules/rule_docs/build_gradle.md](internal/config/rules/rule_docs/build_gradle.md)
- [internal/config/rules/rule_docs/c.md](internal/config/rules/rule_docs/c.md)
- [internal/config/rules/rule_docs/cpp.md](internal/config/rules/rule_docs/cpp.md)
- [internal/config/rules/rule_docs/default.md](internal/config/rules/rule_docs/default.md)
- [internal/config/rules/rule_docs/erb.md](internal/config/rules/rule_docs/erb.md)
- [internal/config/rules/rule_docs/haml_slim.md](internal/config/rules/rule_docs/haml_slim.md)
- [internal/config/rules/rule_docs/java.md](internal/config/rules/rule_docs/java.md)
- [internal/config/rules/rule_docs/json.md](internal/config/rules/rule_docs/json.md)
- [internal/config/rules/rule_docs/kotlin.md](internal/config/rules/rule_docs/kotlin.md)
- [internal/config/rules/rule_docs/mapper_dao_xml.md](internal/config/rules/rule_docs/mapper_dao_xml.md)
- [internal/config/rules/rule_docs/nushell.md](internal/config/rules/rule_docs/nushell.md)
- [internal/config/rules/rule_docs/package_json.md](internal/config/rules/rule_docs/package_json.md)
- [internal/config/rules/rule_docs/pom_xml.md](internal/config/rules/rule_docs/pom_xml.md)
- [internal/config/rules/rule_docs/properties.md](internal/config/rules/rule_docs/properties.md)
- [internal/config/rules/system_rules.go](internal/config/rules/system_rules.go)
- [internal/config/rules/system_rules.json](internal/config/rules/system_rules.json)
- [internal/config/rules/system_rules_test.go](internal/config/rules/system_rules_test.go)
- [internal/diff/workspace_file.go](internal/diff/workspace_file.go)
- [internal/diff/workspace_file_test.go](internal/diff/workspace_file_test.go)
- [internal/pathutil/path.go](internal/pathutil/path.go)
- [internal/pathutil/path_test.go](internal/pathutil/path_test.go)
- [pages/src/content/docs/en/review-rules.md](pages/src/content/docs/en/review-rules.md)
- [pages/src/content/docs/ja/review-rules.md](pages/src/content/docs/ja/review-rules.md)
- [pages/src/content/docs/ko/review-rules.md](pages/src/content/docs/ko/review-rules.md)
- [pages/src/content/docs/ru/review-rules.md](pages/src/content/docs/ru/review-rules.md)
- [pages/src/content/docs/zh/review-rules.md](pages/src/content/docs/zh/review-rules.md)

</details>



The Review Rules Engine is a deterministic subsystem in Open Code Review (OCR) that delivers precise review guidance to the LLM agent on a per-file basis. By resolving rules through engineered pattern matching rather than relying on natural language inference, it achieves both stable, reproducible rule application and reduced token consumption compared to pure LLM-driven approaches.

Sources: [internal/config/rules/system_rules.go:1-30]()

---

## Four-Tier Rule Resolution Hierarchy

OCR resolves applicable review rules for files using a four-tier hierarchical priority system. Each tier corresponds to a source of rule configuration with diminishing precedence. The engine tries each layer in order and applies the first matching rule found via implementations of the `Resolver` and `DetailResolver` interfaces.

| Priority | Tier | Source | Scope |
| --- | --- | --- | --- |
| 1 (Highest) | **Custom** | CLI flag `--rule` | Single-run override specified directly on the command line. Always wins if present. |
| 2 | **Project** | `<repoDir>/.opencodereview/rule.json` | Per-project rules checked in with the repository for consistent codebase policy. |
| 3 | **Global** | `~/.opencodereview/rule.json` | User-wide preferences across all repositories on a machine or user profile. |
| 4 (Lowest) | **System** | Embedded `system_rules.json` | Built-in, language-aware default rules bundled with the binary for broad coverage. |

The system layer is always present, so some rule is guaranteed to resolve for every file, even if no user configuration is installed.

### Rule Resolution Flow

Upon processing a file path, the engine queries the layers in priority order using `SystemRule.resolveDetail`. For project and global layers with multiple entries, rules are matched in declaration order; the first matching glob pattern wins. The `merge_system_rule` attribute controls if the matching user/project rule should be combined with ازيكم system rule or replace it outright.

Title: Rule Resolution Flow (Natural Language to Code Entity Space)
```mermaid
graph TD
    UserRuleConcept["UserRuleNaturalLanguagePrompt"] --> CustomCheck{"IsCustomRulePresent"}
    CustomCheck -- "Yes" --> ReturnCustom["ReturnCustomRule"]
    CustomCheck -- "No" --> ProjectCheck{"ProjectLayerMatch"}

    ProjectCheck -- "Yes" --> MergeCheck{"MergeSystemRule==true"}
    MergeCheck -- "Yes" --> MergeSystem["SystemRuleResolveAndCombine"]
    MergeCheck -- "No" --> ReturnProject["ReturnProjectRule"]

    ProjectCheck -- "No" --> GlobalCheck{"GlobalLayerMatch"}
    GlobalCheck -- "Yes" --> ReturnGlobal["ReturnGlobalRule"]

    GlobalCheck -- "No" --> SystemMatch{"SystemRuleResolveDetail"}
    SystemMatch -- "Yes" --> ReturnSystem["SystemRule.resolveDetail"]
    SystemMatch -- "No" --> ReturnDefault["ReturnDefaultRule"]

    subgraph CodeEntitySpace
      CustomCheck
      ProjectCheck
      MergeCheck
      GlobalCheck
      SystemMatch
      ReturnSystem
    end
```
Sources: [internal/config/rules/system_rules.go:21-36](), [internal/config/rules/system_rules.go:142-178](), [internal/config/rules/system_rules_test.go:186-218](), [pages/src/content/docs/en/review-rules.md:16-22]()

---

## Pattern Matching, Brace Expansion, and Sniffing

OCR employs the `doublestar` Go library to perform advanced glob pattern matching, supporting typical filesystem wildcards plus recursive directory matching (`**`). These glob patterns are case-insensitive — both pattern and path are normalized to lowercase before matching.

### Brace Expansion

OCR extends glob matching with **brace expansion**, decoding patterns like `**/*.{ts,js,tsx,jsx}` into individual patterns. The `expandBraces` function performs this expansion recursively for simple brace groups `{a,b,c}` found within patterns. If no braces exist or they are unbalanced, the original pattern is returned as-is.

Test cases validate expansion correctness for no braces, single groups, multiple options, and unclosed braces.

### Content Sniffing and Extension Handling

Because certain file extensions (such as `.m` for Objective-C vs MATLAB) require contextual disambiguation, OCR supports specialized content and extension sniffing. The `loadObjCRule` function loads embedded Objective-C rule documentation from `rule_docs/objc.md` when specific conditions or extensions are met.

Title: Natural Language Space to Code Entity Space - Sniffing and Matching
```mermaid
graph TD
    RuleConcept["LanguageRuleConcept"] --> PathInput["PathInputFilePath"]
    PathInput --> CheckExt{"ExtensionIsDotM"}
    CheckExt -- "Yes" --> LoadObjC["loadObjCRule"]
    CheckExt -- "No" --> StandardMatch["doublestar.Match"]
    LoadObjC --> ReturnRule["ReturnResolvedRule"]
    StandardMatch --> ReturnRule

    subgraph CodeEntitySpace
      CheckExt
      LoadObjC
      StandardMatch
    end
```
Sources: [internal/config/rules/system_rules.go:15-15](), [internal/config/rules/system_rules.go:117-125](), [internal/config/rules/system_rules.go:168-204](), [internal/config/rules/system_rules_test.go:19-57]()

---

## MergeSystemRule Behavior

In user project configurations (`rule.json`), each rule entry supports a boolean flag `merge_system_rule` (default `false`). This flag controls how OCR combines user-supplied rules with the embedded system rules:

- When `merge_system_rule` is **false** (default), the project or global rule **replaces** the system rule entirely.
- When `merge_system_rule` is **true**, OCR resolves both the system rule for the file and the user/project rule, then **combines** them into a single prompt for the LLM.

This merging behavior ensures that custom project rules can augment rather than supplant the suite of standard language safety checks and guidelines embedded in the system layer.

Merging is limited to the combination of a user/project rule with the system layer. If multiple user or project rules match the same file, the first match wins entirely (no union of user rules).

Sources: [internal/config/rules/system_rules.go:166-178](), [pages/src/content/docs/en/review-rules.md:47-51]()

---

## System Rules and Built-in Language Support

The embedded `system_rules.json` file enumerates pattern→rule file mappings for over 40 languages and configuration formats, providing foundational review knowledge based on language- and technology-specific best practices.

| Pattern Glob | Rule Document | Key Review Focus(es) |
| --- | --- | --- |
| `**/*.properties` | `properties.md` | Properties file conventions |
| `**/*.java` | `java.md` | Logic error detection, MyBatis SQL injection risks |
| `**/*.go` | `go.md` | Nil pointer dereferences, cancellation, goroutine leaks |
| `**/*.{py,pyi,ipynb}` | `python.md` | Mutable default args, performance implications |
| `**/*.{ts,js,tsx,jsx,mjs,cjs}` | `ts_js_tsx_jsx.md` | React-specific patterns, TypeScript type safety |
| `**/*.kts` | `kotlin.md` | Null safety, idiomatic Kotlin checks |
| `**/*.rs` | `rust.md` | Ownership, lifetime correctness, unsafe code boundaries |
| `**/*.{hs,lhs}` | `haskell.md` | Partial functions, lazy evaluation leaks |
| `**/*.proto` | `protobuf.md` | Wire compatibility, breaking changes |
| `**/*.{tf,hcl,tfvars}` | `terraform.md` | Hardcoded secrets, overly permissive access |
| `**/*.sol` | `solidity.md` | Reentrancy risks, checks-effects-interactions pattern |
| `**/*.rego` | `rego.md` | Default posture, authorization, unsafe variables |

### Data Flow: From JSON to LLM Prompt

The system rules are embedded in the binary filesystem `rulesFS` via Go's `embed.FS`. The `LoadDefault()` function parses this JSON file, then resolves and loads the referenced Markdown files for each pattern rule under `rule_docs/`.

This produces a fully resolved `SystemRule` instance with rule texts ready for matching during review runs.

Title: Data Flow from JSON to LLM Prompt
```mermaid
graph LR
    sysJson["system_rules.json"] -- "Unmarshal" --> systemRuleResolve["SystemRule.Resolve"]
    filePath["FilePath"] -- input --> systemRuleResolve
    systemRuleResolve -- "doublestar.Match" --> loadRuleDoc["rulesFS.ReadFile"]
    rulesFS["embed.FS rulesFS"] -- "read rule_docs/*.md" --> loadRuleDoc
    loadRuleDoc -- "return string" --> llmPrompt["LLMPromptConstruction"]

    subgraph CodeEntitySpace
        sysJson
        systemRuleResolve
        rulesFS
        loadRuleDoc
    end
```
Sources: [internal/config/rules/system_rules.go:89-115](), [internal/config/rules/system_rules.json:1-62]()

---

## Implementation Details

### Ordered JSON Unmarshaling for System Rules

The system rule loader uses a custom `UnmarshalJSON` function on `SystemRule` to parse the `path_rule_map` JSON object with ordered keys, preserving pattern declaration order—critical because the first matching pattern wins during resolution. Order stability is maintained using a streaming `json.Decoder` that reads keys and values sequentially.

### File Filtering Pipeline

Before rules are applied to a file, the OCR agent filters files with a six-gate algorithm implemented in `internal/agent/selection.go` and verified in test suites:

1. **Binary Check**: Exclude true binary files immediately (`IsBinary`).
2. **Secret Paths Exclude**: Exclude files whose old or new paths match built-in sensitive secret path patterns from `default_secret_patterns.json`. This exclusion runs before user rules and supersedes them.
3. **User Exclude**: Exclude files matching any user-supplied glob pattern in `exclude`.
4. **User Include**: If any user `include` patterns are defined, a match here immediately includes the file, bypassing later extension and path exclusions.
5. **Extension Whitelist**: Verify if the file extension is in the allowed list from `supported_file_types.json`; exclude otherwise.
6. **Default Path Exclusions**: Exclude common test files, fixtures, snapshots, generated files, vendor directories, and build output directories as per `default_exclude_patterns.json`.

Filtered files that pass all six gates are handed to the LLM for review input, unless their diffs alone exceed 80% of `max_tokens` for a token budget safeguard.

Sources: [internal/config/rules/system_rules.go:39-87](), [internal/agent/preview_test.go:13-271](), [internal/config/allowlist/default_exclude_patterns.json:1-110](), [internal/config/allowlist/supported_file_types.json:1-125](), [pages/src/content/docs/en/review-rules.md:142-165]()

---

# Page: Prompt Templates and Task Configuration

# Prompt Templates and Task Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/config/template/prompts/main_task_system.md](internal/config/template/prompts/main_task_system.md)
- [internal/config/template/prompts/main_task_user.md](internal/config/template/prompts/main_task_user.md)
- [internal/config/template/prompts/memory_compression_task_system.md](internal/config/template/prompts/memory_compression_task_system.md)
- [internal/config/template/prompts/memory_compression_task_user.md](internal/config/template/prompts/memory_compression_task_user.md)
- [internal/config/template/prompts/plan_task_system.md](internal/config/template/prompts/plan_task_system.md)
- [internal/config/template/prompts/plan_task_user.md](internal/config/template/prompts/plan_task_user.md)
- [internal/config/template/prompts/re_location_task_system.md](internal/config/template/prompts/re_location_task_system.md)
- [internal/config/template/prompts/re_location_task_user.md](internal/config/template/prompts/re_location_task_user.md)
- [internal/config/template/prompts/review_filter_task_system.md](internal/config/template/prompts/review_filter_task_system.md)
- [internal/config/template/prompts/review_filter_task_user.md](internal/config/template/prompts/review_filter_task_user.md)
- [internal/config/template/scan_template.json](internal/config/template/scan_template.json)
- [internal/config/template/task_template.json](internal/config/template/task_template.json)
- [internal/config/template/template.go](internal/config/template/template.go)
- [internal/config/template/template_test.go](internal/config/template/template_test.go)
- [internal/diff/relocation.go](internal/diff/relocation.go)
- [internal/diff/relocation_test.go](internal/diff/relocation_test.go)

</details>



Open Code Review (OCR) utilizes a structured prompt template system encoded in JSON configurations alongside embedded Markdown prompt files. These templates orchestrate LLM interactions across different review and scan tasks by defining messages, timeouts, token limits, and runtime placeholder substitutions. This page details the task types (`MAIN_TASK`, `PLAN_TASK`, `DEDUP_TASK`, etc.), configuration parameters like timeouts and token budgets, threshold-driven adaptive strategies, and how embedded Markdown prompts are resolved at runtime.

Sources: [internal/config/template/template.go:1-52](), [internal/config/template/task_template.json:1-46](), [internal/config/template/scan_template.json:1-53]()

---

## 1. Task Definitions and Template Structures

OCR distinctly separates its review and scan workflows into two principal template configurations defined in Go structs from `internal/config/template/template.go`. These are the `Template` struct for incremental, diff-based review mode (`ocr review`), and the `ScanTemplate` struct for full-file scanning mode (`ocr scan`) [internal/config/template/template.go:16-53]().

### Review Template (`Template`)

This template governs the diff-based review agent's task orchestration, defining these LLM conversation roles:

- **`MAIN_TASK`**: The main LLM interaction loop where the assistant ingests diffs, reasons about code changes, and issues tool invocations or comments [internal/config/template/task_template.json:2-7]().
- **`PLAN_TASK`**: An optional pre-review planning phase invoked conditionally on large or complex changes, producing structured guidance for the main review [internal/config/template/task_template.json:8-13]().
- **`REVIEW_FILTER_TASK`**: Validates candidate review comments against diffs to remove provably false or irrelevant findings [internal/config/template/task_template.json:20-25]().
- **`RE_LOCATION_TASK`**: Invoked when text-based snippet-location matching fails; attempts to relocate comment code snippets using LLM re-interpretation [internal/config/template/task_template.json:26-31]().
- **`GROUPING_TASK`**: Splits large file sets semantically into manageable review groups before main analysis [internal/config/template/task_template.json:32-37]().
- **`MEMORY_COMPRESSION_TASK`**: Summarizes conversation memory when context length is approaching model token limits, enabling iterative tool-use loops without exceeding input constraints [internal/config/template/task_template.json:14-19]().

Configuration scalar parameters like `MAX_TOKENS`, `MAX_COMPLETION_TOKENS`, `MAX_TOOL_REQUEST_TIMES`, and thresholds controlling planning and grouping behavior are part of this template [internal/config/template/task_template.json:38-46]().

Sources: [internal/config/template/template.go:16-31](), [internal/config/template/task_template.json:1-46]()

### Scan Template (`ScanTemplate`)

The scan-based template supports whole-file content reviews with distinct goals and constraints:

- **`MAIN_TASK`**: Engages an LLM analyst on an entire source file at once (no diff context) to locate defects and quality issues [internal/config/template/scan_template.json:2-14]().
- **`PLAN_TASK`**: Produces a review checklist summarizing file risks to guide the main review [internal/config/template/scan_template.json:15-27]().
- **`DEDUP_TASK`**: Consolidates near-duplicate comments across batched scan groups in an efficient merging step [internal/config/template/scan_template.json:28-40]().
- **`PROJECT_SUMMARY_TASK`**: Synthesizes scan-wide findings into global repository summaries [internal/config/template/scan_template.json:41-53]().

Token and size budget fields tailor scan-mode limits: `MAX_FILE_SIZE_BYTES`, `MAX_TOKENS_BUDGET`, and batching parameters like `BATCH_STRATEGY` and `BATCH_SIZE` apply here [internal/config/template/template.go:44-47]().

Sources: [internal/config/template/template.go:33-51](), [internal/config/template/scan_template.json:1-53]()

### Limits and Constraints

To control resource usage and prevent runaway scenarios, both templates expose:

- **`MAX_TOKENS`**: The maximum allowed model context tokens to allocate per request [internal/config/template/template.go:20,41]().
- **`MAX_COMPLETION_TOKENS`**: A safety ceiling on generated output token counts, falling back to `MAX_TOKENS` if unset [internal/config/template/template.go:21,42,139-152]().
- **`MAX_TOOL_REQUEST_TIMES`**: The upper bound on tool invocations during iterative agent execution [internal/config/template/template.go:22,43]().
- **`timeout`**: Task-specific LLM call maximum latency, e.g., 180 seconds for `MAIN_TASK` and 90 seconds for `PLAN_TASK` in scan tasks, defined in `scan_template.json` [internal/config/template/scan_template.json:13,26](). 

These parameters are centrally loaded and accessible via the `Template` and `ScanTemplate` structures in Go code, governing runtime review/scan agent behavior.

Sources: [internal/config/template/template.go:20-22](), [internal/config/template/scan_template.json:13,26]()

---

## 2. Prompt Embedding and Runtime Resolution

OCR employs Go's `embed.FS` functionality to embed task templates and Markdown prompt files into the binary, bridging Natural Language Space (Markdown content) and Code Entity Space (Go structs and LLM client code).

### Embedding and Loading

- The variable `templateFS` (type `embed.FS`) bundles `task_template.json` and all `prompts/*` Markdown files at compile-time [internal/config/template/template.go:154-155]().
- `defaultScanTemplate` embeds the `scan_template.json` file's raw bytes for scan-mode config [internal/config/template/template.go:157-158]().
- At startup or on-demand, `LoadDefault()` reads and unmarshals `task_template.json` into a `Template` struct while `LoadScanDefault()` loads `scan_template.json` into a `ScanTemplate` struct [internal/config/template/template_test.go:11-25](), [internal/config/template/template.go:44-55]().

Sources: [internal/config/template/template.go:154-158](), [internal/config/template/template_test.go:11-25]()

### Prompt Composition and Placeholder Injection

Within each task message (e.g., system or user), the `prompt_file` field references an embedded Markdown prompt template filename (e.g., `main_task_system.md`). These files contain static descriptions and detailed instructions for the assistant. At runtime, OCR reads these templates and performs multi-stage variable interpolation:

- Variables like `{{diffs}}`, `{{change_files}}`, `{{system_rule}}`, and `{{plan_guidance}}` are replaced with live data extracted from the current review context [internal/config/template/prompts/main_task_user.md:1-26]().
- Full rendered message lists are assembled and passed as `llm.Message` slices to the LLM client for completion requests [internal/diff/relocation.go:28-42]().

This decoupling allows prompt content to evolve independently from code, facilitating maintainability and internationalization.

Sources: [internal/config/template/prompts/main_task_user.md:1-26](), [internal/diff/relocation.go:28-42]()

### Diagram: Prompt Resolution Architecture (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    subgraph Natural_Language_Space
        MD1["prompts/main_task_system.md"]
        MD2["prompts/main_task_user.md"]
        MD3["prompts/plan_task_system.md"]
        SCN_SYS["scan_template.json"]
    end

    subgraph Embedded_Filesystem
        EFS["templateFS"]
        DSCT["defaultScanTemplate"]
    end

    subgraph Code_Entity_Space
        LD["LoadDefault"]
        LSD["LoadScanDefault"]
        TSTRUCT["template.Template"]
        STSTRUCT["template.ScanTemplate"]
        AGENT_REVIEW["agent.New"]
        LLM["llm.LLMClient"]
    end

    MD1 -->|"embed"| EFS
    MD2 -->|"embed"| EFS
    MD3 -->|"embed"| EFS
    SCN_SYS -->|"embed"| DSCT

    EFS -->|"reads via LoadDefault"| LD
    DSCT -->|"unmarshals via LoadScanDefault"| LSD

    LD -->|"json.Unmarshal"| TSTRUCT
    LSD -->|"json.Unmarshal"| STSTRUCT

    TSTRUCT -->|"populates"| AGENT_REVIEW
    STSTRUCT -->|"populates"| AGENT_REVIEW

    AGENT_REVIEW -->|"injects diffs and rules"| LLM
```

Sources: [internal/config/template/template.go:154-158](), [internal/config/template/template_test.go:11-25](), [internal/config/template/prompts/main_task_user.md:1-26]()

---

## 3. Thresholds and Adaptive Review Strategies

OCR uses task template scalar thresholds to dynamically adapt review orchestration based on change set characteristics.

### Plan Phase Enablement

The `PlanRequired` method examines if a review group merits a planning phase by analyzing churn at two levels [internal/config/template/template.go:67-79]():

```go
func (t Template) PlanRequired(fileCount int, totalChanged, maxFileChanged int64) bool
```

- **`PLAN_MODE_LINE_THRESHOLD`**: If the largest single file in the group has changed lines exceeding this threshold (default `50` lines), planning is triggered [internal/config/template/template.go:67-72]().
- **`PLAN_MODE_GROUP_LINE_THRESHOLD`**: For multi-file groups, if combined changed lines exceed this threshold (default `100` lines), planning is triggered [internal/config/template/template.go:74-77]().

If these thresholds are disabled (set `<= 0`), the plan phase is unconditional (always on) or disabled respectively [internal/config/template/template.go:67-79](), [internal/config/template/task_template.json:39-40]().

Sources: [internal/config/template/template.go:67-79](), [internal/config/template/task_template.json:39-40]()

### Grouping Strategy Selection

Grouping decides how to partition a multi-file change set to optimize LLM review efficiency and detail [internal/config/template/template.go:82-135]():

```go
func (t Template) GroupingPlan(fileCount int, totalChanged int64) GroupingStrategy
```

Resulting options:

- **`GroupingViaLLM`**: The default when file count exceeds `GROUPING_MIN_FILES` (default `4`). Executes a semantic LLM-powered grouping task to cluster files by relevance or thematic connection [internal/config/template/template.go:127-129]().
- **`GroupingBundleAll`**: Combines all files into one review group if total changed lines are below `GROUPING_BUNDLE_LINE_THRESHOLD` (default `200`), favoring bundling when changes are small [internal/config/template/template.go:131-133]().
- **`GroupingPerFile`**: Assigns each file its own review group if bundling criteria aren't met to avoid overloading a single group [internal/config/template/template.go:134]().

Threshold parameters allow tuning this logic and can be disabled by setting `<= 0` to force unconditional grouping or no bundling [internal/config/template/template.go:127-135](), [internal/config/template/task_template.json:41-42]().

Sources: [internal/config/template/template.go:82-135](), [internal/config/template/task_template.json:41-42]()

---

## 4. Memory Compression and Multi-Language Support

### Memory Compression

To manage LLM context token limits during iterative tool usage and deep conversational reasoning, the `MEMORY_COMPRESSION_TASK` provides instructions and messages for compressing state:

- Summarizes past tool outputs, findings, and pending tasks while preserving crucial data identifiers.
- Enables longer-running review sessions without exceeding LLM input limits.

This task is part of both review and scan pipelines and is loaded from `task_template.json` [internal/config/template/template.go:19](), [internal/config/template/task_template.json:14-19]().

Sources: [internal/config/template/template.go:19](), [internal/config/template/task_template.json:14-19]()

### Multi-Language Prompt Injection

OCR can dynamically inject language directives into prompts to localize LLM replies. The `ApplyLanguage` method modifies system-role messages within all major tasks (`MAIN_TASK`, `PLAN_TASK`, `MEMORY_COMPRESSION_TASK`), inserting instructions like `"Always respond in Spanish."` to redirect the LLM output language dynamically [internal/config/template/template_test.go:27-42]().

Sources: [internal/config/template/template_test.go:27-42]()

---

## 5. Re-location and Comment Management

When review comments' associated code snippets cannot be matched precisely to diffs (e.g., a comment's indicated lines do not appear in the diff), OCR invokes two supplementary tasks from `task_template.json`:

- **`RE_LOCATION_TASK`**: This task builds a prompt to regenerate code snippet locations for comments via the LLM, assisting in aligning comment context to the actual modified code region [internal/config/template/task_template.json:26-31]().

The function `BuildReLocationMessages` composes system and user messages for this task by interpolating the comment's content and diff text into the template [internal/diff/relocation.go:28-42]().

The function `ReLocateComment` sends these messages to the LLM client, extracts fenced code blocks from the response, and retries snippet matching. It tracks telemetry, time, and logs errors if relocation fails [internal/diff/relocation.go:49-95]().

- **`REVIEW_FILTER_TASK`**: This task fact-checks generated review comments by verifying them against diffs, employing two main grounds:
  - **Ground A**: The comment's target code is absent from the diff [internal/config/template/prompts/review_filter_task_user.md:11-18]().
  - **Ground B**: The diff contains lines that literally contradict the comment's claim [internal/config/template/prompts/review_filter_task_user.md:19-28]().

Comments meeting these grounds are marked for removal; others are approved [internal/config/template/prompts/review_filter_task_user.md:52-68]().

Sources: [internal/config/template/task_template.json:26-31](), [internal/diff/relocation.go:28-95](), [internal/config/template/prompts/review_filter_task_user.md:1-85]()

### Diagram: Comment Re-location and Filtering Flow (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph Code_Entity_Space
        LCM["model.LlmComment"]
        DF["model.Diff"]
        BRM["diff.BuildReLocationMessages"]
        RLC["diff.ReLocateComment"]
        RC["diff.ResolveComment"]
        ECB["diff.extractCodeBlock"]
    end

    subgraph Natural_Language_Space
        REL_SYS["re_location_task_system.md"]
        REL_USER["re_location_task_user.md"]
        FLT_SYS["review_filter_task_system.md"]
        FLT_USER["review_filter_task_user.md"]
    end

    subgraph LLM_Execution
        LLM_COMPLETIONS["llm.LLMClient.CompletionsWithCtx"]
    end

    LCM -->|"params"| BRM
    DF -->|"params"| BRM
    REL_SYS -->|"system message"| BRM
    REL_USER -->|"user message"| BRM

    BRM -->|"messages"| RLC
    RLC -->|"calls"| LLM_COMPLETIONS
    LLM_COMPLETIONS -->|"response"| RLC
    RLC -->|"extractCodeBlock"| ECB
    RLC -->|"ResolveComment"| RC

    FLT_SYS -->|"system prompt"| LLM_COMPLETIONS
    FLT_USER -->|"user prompt"| LLM_COMPLETIONS
```

Sources: [internal/config/template/task_template.json:26-31](), [internal/diff/relocation.go:28-95](), [internal/config/template/prompts/review_filter_task_user.md:1-85]()

---

## Summary of Task Configurations

| Task Type | Template Struct Key | Purpose | Source JSON |
|:---|:---|:---|:---|
| `MAIN_TASK` | `MainTask` | Primary review/scan logic and iterative tool usage loop | `task_template.json` [2-7]() |
| `PLAN_TASK` | `PlanTask` | Pre-analysis to scope risks and establish tool strategy | `task_template.json` [8-13]() |
| `DEDUP_TASK` | `DedupTask` | Merge near-duplicate comments in scan batch | `scan_template.json` [28-40]() |
| `REVIEW_FILTER_TASK` | `ReviewFilterTask` | Remove provably incorrect review comments | `task_template.json` [20-25]() |
| `RE_LOCATION_TASK` | `ReLocationTask` | Realign comment snippets to diff locations | `task_template.json` [26-31]() |
| `GROUPING_TASK` | `GroupingTask` | Semantic partitioning of file sets for review grouping | `task_template.json` [32-37]() |
| `MEMORY_COMPRESSION_TASK` | `MemoryCompressionTask` | Summarize conversation memory for long-running tasks | `task_template.json` [14-19]() |
| `PROJECT_SUMMARY_TASK` | `ProjectSummaryTask` | Produces repository-wide project summary after scans | `scan_template.json` [41-53]() |

Sources: [internal/config/template/task_template.json:1-46](), [internal/config/template/scan_template.json:1-53]()

---

## References and Source Files

- `internal/config/template/template.go:16-153` — Core Template and ScanTemplate structs, constants, methods.
- `internal/config/template/task_template.json:1-46` — Review task JSON definitions and parameters.
- `internal/config/template/scan_template.json:1-57` — Scan task JSON definitions and embedded messages.
- `internal/config/template/template_test.go:10-206` — Tests demonstrating template loading, placeholder usage, and threshold logic.
- `internal/config/template/prompts/*.md` — Embedded Markdown prompt files specifying LLM instructions.
- `internal/diff/relocation.go:19-117` — Comment re-location prompt construction and execution functions.
- `internal/config/template/prompts/review_filter_task_user.md` — Review filter instructions to prune invalid comments.

Sources: [internal/config/template/template.go:16-153](), [internal/config/template/task_template.json:1-46](), [internal/config/template/scan_template.json:1-57](), [internal/config/template/template_test.go:10-206](), [internal/diff/relocation.go:19-117](), [internal/config/template/prompts/review_filter_task_user.md:1-85]()

---

# Page: File Allowlist and Filtering

# File Allowlist and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/opencodereview/review_helpers_test.go](cmd/opencodereview/review_helpers_test.go)
- [cmd/opencodereview/scan_helpers_test.go](cmd/opencodereview/scan_helpers_test.go)
- [examples/github_actions/ocr-review.yml](examples/github_actions/ocr-review.yml)
- [examples/gitlab_ci/.gitlab-ci.yml](examples/gitlab_ci/.gitlab-ci.yml)
- [examples/gitlab_ci/README.md](examples/gitlab_ci/README.md)
- [examples/gitlab_ci/post_review.py](examples/gitlab_ci/post_review.py)
- [examples/gitlab_ci/post_review_test.py](examples/gitlab_ci/post_review_test.py)
- [internal/agent/preview.go](internal/agent/preview.go)
- [internal/agent/preview_run_test.go](internal/agent/preview_run_test.go)
- [internal/agent/util.go](internal/agent/util.go)
- [internal/agent/util_test.go](internal/agent/util_test.go)
- [internal/config/allowlist/allowed_ext.go](internal/config/allowlist/allowed_ext.go)
- [internal/config/allowlist/default_secret_patterns.json](internal/config/allowlist/default_secret_patterns.json)
- [internal/config/allowlist/secret_path.go](internal/config/allowlist/secret_path.go)
- [internal/config/allowlist/secret_path_test.go](internal/config/allowlist/secret_path_test.go)
- [internal/scan/agent_test.go](internal/scan/agent_test.go)
- [internal/scan/preview.go](internal/scan/preview.go)

</details>



Open Code Review (OCR) employs a multi-layered filtering pipeline to identify relevant files for review. This selective approach ensures the review process targets meaningful source code changes while avoiding distractions like binaries, generated files, third-party dependencies, and test fixtures. The scope of this section covers supported extension lists, default exclude patterns, secret path detection, binary detection, include/exclude override logic, and the filtering pipeline.

---

## Filtering Overview and the 6-Gate Pipeline

Filtering is applied across three primary stages:
1. **Git Extraction Level**: The diff provider performs initial filtering using hardcoded directory blocklists and `.gitignore` patterns, preventing unwanted files from appearing in the diff [internal/agent/preview.go:114-127]().
2. **Structural Level**: The `allowedext` package filters parsed diffs by applying an extension allowlist and a global exclude glob list [internal/config/allowlist/allowed_ext.go:55-100]().
3. **Agent Preview Level**: The `Agent` combines user-configured include/exclude rules with the structural gates and binary detection to decide final file inclusion status [internal/agent/preview.go:51-109]().

At the heart of this process is a six-gate filtering algorithm implemented in the agent selection logic, which processes each candidate file in the following order:

| Gate Number | Gate Condition | Outcome / Reason Code |
|-------------|----------------|----------------------|
| 1           | Is the file binary? (`binary`) | Exclude with reason `ExcludeBinary` [internal/agent/preview.go:31](). |
| 2           | Does the old or new path match a built-in secret path pattern? (`secret_exclude`) | Exclude with reason `ExcludeSecret` [internal/agent/preview.go:28](). Cannot be overridden by user patterns. |
| 3           | Does the path match any user `exclude` glob pattern? (`user_exclude`) | Exclude with reason `ExcludeUserRule` [internal/agent/preview.go:25](). |
| 4           | If user `include` patterns exist, does the path match? (`user_include`) | Include immediately, bypassing downstream checks, with reason `ExcludeNone` [internal/agent/preview.go:24](). |
| 5           | Is the file extension in the supported extension allowlist? (`unsupported_ext`) | If no, exclude with reason `ExcludeExtension` [internal/agent/preview.go:26](). |
| 6           | Does the path match any built-in default exclude patterns (e.g., tests)? (`default_path`) | Exclude with reason `ExcludeDefaultPath` [internal/agent/preview.go:27](). |

Only files passing all six gates are sent to the LLM for review, except for files whose diff alone exceeds the `max_tokens` budget (excluded with reason `ExcludeTooLarge`) [internal/agent/preview.go:32](). Files deleted in the diff are marked as `ExcludeDeleted` [internal/agent/preview.go:30](). The `ocr review --preview` command displays filtering results without consuming LLM tokens [internal/agent/preview.go:51-53]().

### Diagram: File Filtering Data Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space (User Review Workflow)"]
        "UserInvocation"["UserInvocationOfReviewOrScan"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space (Core Functions)"]
        "GetDiffSet"["diff.Provider.GetDiffSet"]
        "AgentPreview"["agent.Agent.preview"]
        "AgentSelectFiles"["agent.Agent.selectFiles"]
        "IsAllowedExt"["allowedext.IsAllowedExt"]
        "IsExcludedPath"["allowedext.IsExcludedPath"]
    end

    "UserInvocation" --> "GetDiffSet"
    "GetDiffSet" -->|"DiffSet"| "AgentPreview"
    "AgentPreview" -->|"Apply Filters"| "AgentSelectFiles"
    "AgentSelectFiles" -->|"Check Extension Allowlist"| "IsAllowedExt"
    "IsAllowedExt" -->|"Check Default Exclude"| "IsExcludedPath"
```

Sources: [internal/agent/preview.go:23-127](), [internal/config/allowlist/allowed_ext.go:39-100]()

---

## Extension Allowlist

OCR restricts reviews to recognized source code file types to conserve tokens and focus on source logic instead of documentation or configuration files unless explicitly requested.

- **Supported Extensions**: Over 100 file extensions are supported, embedded via `supported_file_types.json`, covering languages like Java, Go, Python, TypeScript, Rust, F#, Scala, Kotlin, Swift, Solidity, Terraform, SQL, Haskell, OCaml, Julia, and Nim [internal/config/allowlist/allowed_ext.go:39-40]().
- **Case-Insensitive Matching**: Extensions are normalized and compared in lowercase regardless of original casing [internal/config/allowlist/allowed_ext.go:55-64]().
- **Implementation Details**: Functions such as `allowedext.IsAllowedExt(ext string) bool` evaluate input extensions against the parsed allowlist map [internal/config/allowlist/allowed_ext.go:75-80]().

Sources: [internal/config/allowlist/allowed_ext.go:39-80]()

---

## Exclude Patterns and Glob Matching

Besides extensions, OCR filters files based on path patterns to exclude tests, generated code, snapshots, and vendored dependencies.

### Default Exclude Patterns
OCR includes a built-in global exclude pattern list (`default_exclude_patterns.json`) containing globs covering test files, fixtures, snapshots, generated code, and build/dependency directories like `node_modules`, `vendor`, and `target` [internal/config/allowlist/allowed_ext.go:42-43]() [internal/config/allowlist/allowed_ext.go:66-73]().

### Pattern Matching Logic
- OCR leverages the `doublestar` library (`github.com/bmatcuk/doublestar/v4`) to support extended glob syntax [internal/config/allowlist/allowed_ext.go:36]():
  - `*`: Matches any character within a single path segment [internal/config/allowlist/allowed_ext.go:13-14]().
  - `**`: Matches zero or more path segments recursively [internal/config/allowlist/allowed_ext.go:16-17]().
  - `{a,b,c}`: Brace expansion matching alternatives [internal/config/allowlist/allowed_ext.go:19-20]().
- Matching ignores case by converting paths to lowercase prior to evaluation [internal/config/allowlist/allowed_ext.go:91-99]().
- User-defined `exclude` patterns use the same glob matching scheme and take precedence over default excludes [internal/config/allowlist/allowed_ext.go:91-100]().

Sources: [internal/config/allowlist/allowed_ext.go:30-100]()

---

## Secret Path and Binary Detection

To ensure security and input safety, OCR enforces strict checks on binary and secret-holding paths.

- **Secret Path Detection**: Secret path patterns are evaluated unconditionally. Matching paths are assigned the reason code `ExcludeSecret` to prevent accidental credential leakage into LLM payloads [internal/agent/preview.go:28]().
- **Binary Detection**: Binary files are identified during diff parsing or flagged via the `IsBinary` field on `model.Diff` structures [internal/agent/preview.go:31](). Files flagged as binary receive the reason `ExcludeBinary` and are omitted regardless of user inclusion rules [internal/agent/preview.go:31]().

Sources: [internal/agent/preview.go:23-33]()

---

## Include/Exclude Override Logic and Pipeline

User-defined filters support flexible inclusion and exclusion overrides:
- **Exclude Patterns**: User-defined `exclude` globs have high user priority and drop matching files immediately (`ExcludeUserRule`) [internal/agent/preview.go:25]().
- **Include Patterns**: User-defined `include` globs are additive. If a file matches any include pattern, it is kept immediately (`ExcludeNone`), bypassing the extension allowlist and default exclude pattern gates [internal/agent/preview.go:24]().

### Diagram: Rule Resolution and Sniffing Data Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space (Rule Definition)"]
        "UserRuleJSON"["UserOrGlobalRuleJSON"]
        "SystemRulesJSON"["EmbeddedSystemRulesJSON"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space (Implementation Entities)"]
        "LoadDefault"["rules.LoadDefault"]
        "ExpandBraces"["rules.expandBraces"]
        "TestResolve"["rules.TestResolve_DefaultRules"]
    end

    "UserRuleJSON" --> "LoadDefault"
    "SystemRulesJSON" --> "LoadDefault"
    "LoadDefault" -->|"Resolve Path Rules"| "ExpandBraces"
    "ExpandBraces" --> "TestResolve"
```

Sources: [internal/agent/preview.go:23-109](), [internal/config/allowlist/allowed_ext.go:75-100]()

---

# Page: Session Persistence and Viewer

# Session Persistence and Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/opencodereview/shared_llmruntime_test.go](cmd/opencodereview/shared_llmruntime_test.go)
- [internal/llmloop/runner_test.go](internal/llmloop/runner_test.go)
- [internal/session/history.go](internal/session/history.go)
- [internal/session/history_test.go](internal/session/history_test.go)
- [internal/session/persist.go](internal/session/persist.go)
- [internal/session/persist_test.go](internal/session/persist_test.go)
- [internal/viewer/store.go](internal/viewer/store.go)

</details>



The **Session Persistence and Viewer** subsystem manages the full lifecycle of code review session data, covering both the real-time recording of LLM interactions during runs and the subsequent browsing and auditing of session history through a local web interface [internal/session/history.go:4-7](), [internal/viewer/store.go:4-7](). Each code review produces a structured log that captures the review's progress, including reasoning steps, tool invocations, and token usage.

---

## Overview of Session Management

Open Code Review (OCR) organizes review data hierarchically to track progress across individual files and subtasks during the review process [internal/session/history.go:4-7](). This structure, combined with robust write-ahead persistence, enables reliable data capture even if the review process is interrupted.

Review data corresponds to three key levels defined in the `internal/session/history.go` package:
1. `SessionHistory` — Represents the entire code review run, tracking global metadata like `RepoDir`, `GitBranch`, `Model`, and `ReviewMode` [internal/session/history.go:41-56]().
2. `FileSession` — Captures activities and record collections related to a single file subtask in the review [internal/session/history.go:84-89]().
3. `TaskRecord` — Records a single LLM request-response cycle, including request messages, LLM responses (`ResponseRecord`), and tool call results (`ToolResultRecord`) [internal/session/history.go:92-101]().

The session writes out these records incrementally as JSONL logs via a thread-safe `jsonlWriter`, ensuring consistent, append-only persistence that accurately reflects session progress [internal/session/persist.go:26-42]().

Persistence Architecture Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        RL["ReviewSession"]
        RF["FileReviewSubtask"]
        LI["LLMInteraction"]
    end

    subgraph "Code Entity Space (internal/session)"
        SH["SessionHistory"]
        FS["FileSession"]
        TR["TaskRecord"]
        JW["jsonlWriter"]
    end

    RL -->|"represented by"| SH
    RF -->|"represented by"| FS
    LI -->|"represented by"| TR

    SH -->|"contains"| FS
    FS -->|"contains"| TR
    TR -->|"persisted via"| JW
    JW -->|"writes"| JSONL["session.jsonl files"]
```
Sources: [internal/session/history.go:41-101](), [internal/session/persist.go:26-42]()

For details, see [Session History and JSONL Persistence](#5.1).

Sources: [internal/session/history.go:4-101](), [internal/session/persist.go:26-42]()

---

## Web Viewer (`ocr viewer`)

The `ocr viewer` command launches a local HTTP server that displays the recorded session data through a read-only web interface [internal/viewer/store.go:4-7](). It illuminates the LLM's reasoning, tool calls, and suggestions by scanning session JSONL logs under the user's home directory.

Key operations provided by the viewer layer include:
- Discovering repositories using `DiscoverRepos` [internal/viewer/store.go:44-85]()
- Listing session summaries via `ListSessions` [internal/viewer/store.go:113-149]()
- Reconstructing full session state from JSONL logs via `peekSession` [internal/viewer/store.go:153-217]()

Viewer Architecture Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        R["RepositoryExplorer"]
        S["SessionViewer"]
    end

    subgraph "Code Entity Space (internal/viewer)"
        SR["SessionsRoot"]
        DS["DiscoverRepos"]
        LS["ListSessions"]
        PS["peekSession"]
        SS["StartServer"]
    end

    R -->|"invokes"| DS
    S -->|"invokes"| LS
    DS -->|"scans"| SR
    LS -->|"reads"| SR
    SS -->|"serves via"| PS
```
Sources: [internal/viewer/store.go:28-85](), [internal/viewer/store.go:113-217]()

For details, see [Web Viewer (ocr viewer)](#5.2).

Sources: [internal/viewer/store.go:4-149]()

---

## Summary Table: Persistence vs. Viewer

| Aspect | Persistence Layer (`internal/session`) | Viewer Layer (`internal/viewer`) |
|---|---|---|
| **Goal** | Real-time recording of LLM review steps and tool calls | Retrospective browsing and auditing of review data |
| **Thread Safety** | Uses `sync.Mutex` for concurrent access protection [internal/session/history.go:42]() | Handles concurrent HTTP requests via standard HTTP multiplexers [internal/viewer/store.go:28-35]() |
| **Data Format** | Write-ahead JSON Lines (`.jsonl` files, append-only) | Reconstructed in-memory structs rendered by templates [internal/viewer/store.go:153-217]() |
| **Primary Code Symbol** | `jsonlWriter` for JSONL persistence [internal/session/persist.go:26-42]() | `StartServer()` serving HTTP with host guards |
| **Security** | POSIX file permissions for data protection (`0600` files, `0700` dirs) [internal/session/persist.go:112-117]() | Host-header allowlist validation to mitigate DNS rebinding |

Sources: [internal/session/history.go:42](), [internal/session/persist.go:26-117](), [internal/viewer/store.go:28-217]()

---

## Child Pages
- [Session History and JSONL Persistence](#5.1) — Detailed design of `SessionHistory`, `FileSession`, and `TaskRecord`; write-ahead persistent streaming to JSONL files, repo path encoding, resume logic, and concurrency guarantees.
- [Web Viewer (ocr viewer)](#5.2) — In-depth description of the local HTTP viewer: repository and session discovery, session loading, HTML templates and script assets, security via host-header allowlist, and session export/reconstruction.

---

# Page: Session History and JSONL Persistence

# Session History and JSONL Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/opencodereview/cli_reference_compare_docs_test.go](cmd/opencodereview/cli_reference_compare_docs_test.go)
- [cmd/opencodereview/review_cmd_test.go](cmd/opencodereview/review_cmd_test.go)
- [cmd/opencodereview/session_cmd.go](cmd/opencodereview/session_cmd.go)
- [cmd/opencodereview/session_cmd_test.go](cmd/opencodereview/session_cmd_test.go)
- [cmd/opencodereview/session_rm_test.go](cmd/opencodereview/session_rm_test.go)
- [cmd/opencodereview/shared_llmruntime_test.go](cmd/opencodereview/shared_llmruntime_test.go)
- [internal/llmloop/runner_test.go](internal/llmloop/runner_test.go)
- [internal/session/compare.go](internal/session/compare.go)
- [internal/session/compare_test.go](internal/session/compare_test.go)
- [internal/session/delete.go](internal/session/delete.go)
- [internal/session/delete_test.go](internal/session/delete_test.go)
- [internal/session/history.go](internal/session/history.go)
- [internal/session/history_test.go](internal/session/history_test.go)
- [internal/session/list.go](internal/session/list.go)
- [internal/session/manifest.go](internal/session/manifest.go)
- [internal/session/manifest_test.go](internal/session/manifest_test.go)
- [internal/session/persist.go](internal/session/persist.go)
- [internal/session/persist_test.go](internal/session/persist_test.go)
- [internal/session/resume.go](internal/session/resume.go)
- [internal/session/resume_test.go](internal/session/resume_test.go)
- [internal/viewer/handler.go](internal/viewer/handler.go)
- [internal/viewer/store.go](internal/viewer/store.go)

</details>



## Purpose and Scope

This page covers the session history and persistence subsystem of Open Code Review (OCR), implemented in the `internal/session` package [internal/session/history.go:4-7](), `internal/session/persist.go:1-25](), and `internal/session/resume.go:1-48](). It details the in-memory type hierarchy (`SessionHistory`, `FileSession`, `TaskRecord`), the write-ahead JSON Lines (JSONL) streaming engine (`jsonlWriter`), repository path normalization (`encodeRepoPath`), session resumption, comparative evaluation (`session.Compare`), and the CLI management command suite [cmd/opencodereview/session_cmd.go:25-143]().

Sources: [internal/session/history.go:4-7](), [internal/session/persist.go:1-25](), [internal/session/resume.go:1-48](), [cmd/opencodereview/session_cmd.go:25-143]()

---

## Data Hierarchy and Core Structs

OCR organizes session execution data across a structured three-tier hierarchy backed by thread-safe synchronization primitives [internal/session/history.go:39-101]().

| Level | Struct Name | Responsibility |
|---|---|---|
| **Session** | `SessionHistory` | Top-level container for an entire CLI run, maintaining global metadata (`SessionID`, `RepoDir`, `GitBranch`, `Model`, `ReviewMode`), timing counters, file session maps, and run coverage manifests [internal/session/history.go:41-81](). |
| **File** | `FileSession` | Encapsulates conversation records and LLM subtasks for a single file subtask, keyed by `TaskType` [internal/session/history.go:83-90](). |
| **Task** | `TaskRecord` | Captures a single LLM request-response cycle, including request messages, parsed responses, tool executions, durations, and error states [internal/session/history.go:92-101](). |

### Task Types

Individual LLM interactions within a `FileSession` are categorized by `TaskType` constants [internal/session/history.go:23-30]():
- `PlanTask`: Initial planning and contextual analysis (`plan_task`) [internal/session/history.go:24]().
- `MainTask`: Primary code review execution (`main_task`) [internal/session/history.go:25]().
- `MemoryCompressionTask`: Context summarization to manage token budget limits (`memory_compression_task`) [internal/session/history.go:26]().
- `ReLocationTask`: Tracking code relocation post edits (`re_location_task`) [internal/session/history.go:27]().
- `ReviewFilterTask`: Deduplication and filtering of redundant review findings (`review_filter_task`) [internal/session/history.go:28]().
- `GroupingTask`: Grouping related files or project-level context (`grouping_task`) [internal/session/history.go:29]().

### Entity Mapping from Session Concepts to Code Entities

The diagram below maps abstract session concepts to their concrete Go types and methods in the codebase (`internal/session.SessionHistory`, `internal/session.FileSession`, `internal/session.TaskRecord`).

**Diagram: Entity Mapping from Session Concepts to Code Entities**
```mermaid
classDiagram
    class SessionHistory {
        +string SessionID
        +string RepoDir
        +string Model
        +map FileSessions
        +jsonlWriter persist
        +ManifestBuilder manifest
        +GetOrCreateFileSession(string) *FileSession
        +Finalize() error
    }
    class FileSession {
        +string FilePath
        +map TaskRecords
        +AppendTaskRecord(TaskType, []llm.Message) *TaskRecord
    }
    class TaskRecord {
        +TaskType Type
        +int RequestNo
        +[]llm.Message RequestMessages
        +ResponseRecord Response
        +[]ToolResultRecord ToolResults
        +SetResponse(*llm.ChatResponse, time.Duration)
        +SetError(error, time.Duration)
    }
    SessionHistory "1" *-- "many" FileSession : "contains"
    FileSession "1" *-- "many" TaskRecord : "contains"
    TaskRecord "1" --> "1" ResponseRecord : "produces"
    TaskRecord "1" --> "many" ToolResultRecord : "calls"
```
Sources: [internal/session/history.go:38-101](), [internal/session/history.go:157-192]()

---

## JSONL Persistence Layer and Repository Path Encoding

OCR streams run events to disk in real-time via `jsonlWriter` [internal/session/persist.go:26-42](), preventing memory bloat and ensuring auditability in case of unexpected termination.

### Storage Location

Persisted logs are stored in the user home directory [internal/viewer/store.go:29-35]():
```text
$HOME/.opencodereview/sessions/<encoded-repo-path>/<session-id>.jsonl
```

### Repository Path Encoding (`encodeRepoPath`)

The `encodeRepoPath` function normalizes repository paths for safe filesystem storage across operating systems [internal/session/persist.go:78-103]():
- Strips Windows volume names and replaces colons (`:`) with underscores (`_`).
- Trims leading path separators (`/` or `\`).
- Replaces interior path separators with dashes (`-`).
- Returns `"empty"` for empty or root-only paths.

| Input Path | Encoded Output |
|---|---|
| `/home/user/project` | `home-user-project` |
| `C:\Users\Admin\Proj` | `C_Users-Admin-Proj` |
| `relative/path/to/repo` | `relative-path-to-repo` |

Sources: [internal/session/persist.go:78-103](), [internal/viewer/store.go:29-35]()

### Persistence Flow and Write-Ahead Architecture

The sequence diagram below illustrates how `SessionHistory` dispatches write operations through `jsonlWriter` methods (`newJSONLWriter`, `WriteSessionStart`, `WriteLLMRequest`, `writeReviewItemRecord`, `writeRecordLocked`) to the underlying storage file.

**Diagram: Persistence Flow and Call Sequence**
```mermaid
sequenceDiagram
    participant SessionHistory as "SessionHistory"
    participant jsonlWriter as "jsonlWriter"
    participant File as "os.File"

    SessionHistory->>jsonlWriter: newJSONLWriter(sessionID, repoDir, ...)
    jsonlWriter->>File: os.OpenFile(..., os.O_CREATE|os.O_WRONLY|os.O_TRUNC, 0600)
    jsonlWriter->>jsonlWriter: WriteSessionStart(startTime)
    
    SessionHistory->>jsonlWriter: WriteLLMRequest(filePath, taskType, messages)
    jsonlWriter->>jsonlWriter: writeRecordLocked(rec)
    jsonlWriter->>File: writer.Flush()

    SessionHistory->>jsonlWriter: WriteReviewItemDone(...)
    jsonlWriter->>jsonlWriter: writeReviewItemRecord("review_item_done", ...)
    jsonlWriter->>jsonlWriter: writeRecordLocked(rec)
    jsonlWriter->>File: writer.Flush()

    SessionHistory->>jsonlWriter: Finalize()
    jsonlWriter->>jsonlWriter: flushAndClose()
    jsonlWriter->>File: file.Close()
```
Sources: [internal/session/persist.go:45-125](), [internal/session/persist.go:137-226]()

### Thread-Safety and Security

- **Mutex Protection:** `SessionHistory` and `jsonlWriter` synchronize internal state and output streams using `sync.Mutex` (`mu`), ensuring thread safety when multiple worker goroutines execute concurrently [internal/session/history.go:42](), [internal/session/persist.go:27]().
- **File Permissions:** Session directories are initialized with `0700` permissions via `os.MkdirAll`, and JSONL files are created with strict `0600` permissions using `os.OpenFile` [internal/session/persist.go:110-117]().
- **Record Chaining:** Every emitted JSON record contains a `uuid` and `parentUuid` reference to establish an immutable event graph [internal/session/persist.go:41](), [internal/session/persist.go:139-140]().

Sources: [internal/session/history.go:41-81](), [internal/session/persist.go:26-42](), [internal/session/persist.go:110-117]()

---

## Token Usage Tracking

OCR tracks token consumption per request cycle using the `TokenUsage` struct [internal/session/history.go:106-111]():
- `PromptTokens`: Input tokens sent in the request [internal/session/history.go:107]().
- `CompletionTokens`: Output tokens generated in response [internal/session/history.go:108]().
- `CacheReadTokens`: Tokens retrieved from provider-side prompt caching [internal/session/history.go:109]().
- `CacheWriteTokens`: Tokens written to provider-side prompt caching [internal/session/history.go:110]().

Sources: [internal/session/history.go:106-111]()

---

## Session Resumption, CLI Commands, and Comparison

Persisted session JSONL logs enable session resumption, historical review, and comparative analysis across CLI subcommands [cmd/opencodereview/session_cmd.go:25-143]().

### Resumption via `ResumeState`

- `LoadResumeState` and `LoadReviewResumeState` parse historical JSONL files into a read-only index of file-level checkpoints (`ResumeItem`) keyed by diff fingerprint hashes [internal/session/resume.go:20-109]().
- Interrupted runs skip already-completed subtasks if code diff fingerprints match existing records [internal/session/resume.go:50-57]().

### Session Comparison (`ocr session compare`)

- The `session.Compare` function evaluates findings from two sessions (`before` and `after`) across four distinct categories [internal/session/compare.go:13-23]():
  - **New**: Findings appearing exclusively in the later session [internal/session/compare.go:17]().
  - **Persisting**: Findings present in both sessions (surviving line shifts via snippet normalization) [internal/session/compare.go:18]().
  - **Resolved**: Findings present in the earlier session whose files were successfully reviewed in the later session [internal/session/compare.go:19-22]().
  - **Not Reviewed**: Findings from the earlier session whose files were omitted from the later run [internal/session/compare.go:20-22]().

Sources: [internal/session/resume.go:20-48](), [internal/session/compare.go:13-76](), [cmd/opencodereview/session_cmd.go:25-143]()

---

# Page: Web Viewer (ocr viewer)

# Web Viewer (ocr viewer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/viewer/compare_test.go](internal/viewer/compare_test.go)
- [internal/viewer/export.go](internal/viewer/export.go)
- [internal/viewer/export_test.go](internal/viewer/export_test.go)
- [internal/viewer/handler_test.go](internal/viewer/handler_test.go)
- [internal/viewer/hostguard.go](internal/viewer/hostguard.go)
- [internal/viewer/hostguard_test.go](internal/viewer/hostguard_test.go)
- [internal/viewer/server.go](internal/viewer/server.go)
- [internal/viewer/server_extra_test.go](internal/viewer/server_extra_test.go)
- [internal/viewer/server_startserver_test.go](internal/viewer/server_startserver_test.go)
- [internal/viewer/static/a11y.js](internal/viewer/static/a11y.js)
- [internal/viewer/static/icons/NOTICE](internal/viewer/static/icons/NOTICE)
- [internal/viewer/static/icons/chevron-down.svg](internal/viewer/static/icons/chevron-down.svg)
- [internal/viewer/static/icons/chevron-left.svg](internal/viewer/static/icons/chevron-left.svg)
- [internal/viewer/static/icons/chevron-right.svg](internal/viewer/static/icons/chevron-right.svg)
- [internal/viewer/static/icons/file.svg](internal/viewer/static/icons/file.svg)
- [internal/viewer/static/icons/logo.svg](internal/viewer/static/icons/logo.svg)
- [internal/viewer/static/icons/search.svg](internal/viewer/static/icons/search.svg)
- [internal/viewer/static/icons/settings.svg](internal/viewer/static/icons/settings.svg)
- [internal/viewer/static/pager.js](internal/viewer/static/pager.js)
- [internal/viewer/static/repos.js](internal/viewer/static/repos.js)
- [internal/viewer/static/session.js](internal/viewer/static/session.js)
- [internal/viewer/static/sessions.js](internal/viewer/static/sessions.js)
- [internal/viewer/static/style.css](internal/viewer/static/style.css)
- [internal/viewer/store_load_test.go](internal/viewer/store_load_test.go)
- [internal/viewer/templates/app-header.html](internal/viewer/templates/app-header.html)
- [internal/viewer/templates/compare.html](internal/viewer/templates/compare.html)
- [internal/viewer/templates/repos.html](internal/viewer/templates/repos.html)
- [internal/viewer/templates/session.html](internal/viewer/templates/session.html)
- [internal/viewer/templates/sessions.html](internal/viewer/templates/sessions.html)
- [pages/src/content/docs/en/viewer.md](pages/src/content/docs/en/viewer.md)
- [pages/src/content/docs/ja/viewer.md](pages/src/content/docs/ja/viewer.md)
- [pages/src/content/docs/ko/viewer.md](pages/src/content/docs/ko/viewer.md)
- [pages/src/content/docs/ru/viewer.md](pages/src/content/docs/ru/viewer.md)
- [pages/src/content/docs/zh/viewer.md](pages/src/content/docs/zh/viewer.md)

</details>



The Web Viewer (`ocr viewer`) is a local embedded HTTP server that provides a read-only, browser-based interface to explore past review sessions produced by Open Code Review [internal/viewer/server.go:18-25](), [pages/src/content/docs/en/viewer.md:7-10](). It reads session data directly from append-only JSONL files written to disk during reviews, eliminating external databases [internal/viewer/server.go:18-25](), [pages/src/content/docs/en/viewer.md:7-10]().

Sources: [internal/viewer/server.go:18-25](), [pages/src/content/docs/en/viewer.md:7-10]()

---

## Core Pipeline: DiscoverRepos, ListSessions, and LoadSession

The viewing pipeline scans and parses the session storage directory, resolved to the user's home path `~/.opencodereview/sessions/` [internal/viewer/server.go:46-49](), [internal/viewer/store_load_test.go:52-62](). Three primary functions map raw JSONL records to typed runtime objects:

1. **`DiscoverRepos`**: Scans the root sessions directory to identify all repositories containing recorded review sessions, returning metadata including encoded paths and session counts [internal/viewer/server.go:120-122]().
2. **`ListSessions`**: Lists all review sessions stored for a given repository, returning `SessionSummary` objects containing session IDs, branch names, review modes, model identifiers, file counts, timestamps, and status [internal/viewer/server.go:123-130]().
3. **`LoadSession`**: Parses a single session JSONL file via `readJSONLLines`, translating raw event logs (`session_start`, `llm_request`, `llm_response`, `tool_call`, `session_end`) into strongly typed Go data structures such as `ViewSession`, `FileGroup`, `TaskCard`, and `ReviewComment` [internal/viewer/server.go:141-149](), [internal/viewer/store_load_test.go:36-50](), [internal/viewer/store_load_test.go:64-84]().

### Session Reconstruction Data Flow

This diagram bridges Natural Language Space (disk-resident JSONL log events) to Code Entity Space (`internal/viewer` structs and parser functions):

```mermaid
graph TD
    subgraph Natural_Language_Space_Disk_JSONL["Natural Language Space (Disk JSONL Files)"]
        direction TB
        FileStart["session_start.jsonl"]
        FileReq["llm_request.jsonl"]
        FileResp["llm_response.jsonl"]
        FileTool["tool_call.jsonl"]
        FileEnd["session_end.jsonl"]
    end

    subgraph Code_Entity_Space_Internal_Viewer["Code Entity Space (internal/viewer Parser & Structs)"]
        direction TB
        Handler["handleSession()"]
        LoadSess["LoadSession()"]
        ViewSess["ViewSession struct"]
        FileGrp["FileGroup struct"]
        TaskCd["TaskCard struct"]
        TokenSum["TokenUsageSummary struct"]
    end

    FileReq -->|"parsed_by"| LoadSess
    FileResp -->|"parsed_by"| LoadSess
    FileTool -->|"parsed_by"| LoadSess
    FileStart -->|"parsed_by"| LoadSess
    FileEnd -->|"parsed_by"| LoadSess

    LoadSess -->|"populates"| ViewSess
    Handler -->|"calls"| LoadSess
    ViewSess -->|"contains"| FileGrp
    ViewSess -->|"contains"| TokenSum
    FileGrp -->|"maps_TaskType_to"| TaskCd
```
Sources: [internal/viewer/server.go:120-149](), [internal/viewer/store_load_test.go:64-84](), [internal/viewer/templates/session.html:12-34]()

---

## Local HTTP Server, Routing, and Startup

### Server Startup

`StartServer(addr string, openMode string) error` initializes the HTTP listener and binds it to the specified TCP address [internal/viewer/server.go:45-104](). The `openMode` parameter (`auto`, `always`, or `never`) determines browser auto-opening behavior evaluated via `shouldAutoOpen` and `shouldAutoOpenEnv` [internal/viewer/server.go:89-101](), [internal/viewer/server_startserver_test.go:123-164](). The server initialization pipeline consists of:
- Constructing an `http.ServeMux` via `newMux()` [internal/viewer/server.go:51-51]().
- Wrapping the mux with a host-header allowlist middleware (`hostGuard`) to prevent DNS rebinding [internal/viewer/server.go:57-58]().
- Applying defense-in-depth HTTP security headers via `securityHeaders()` [internal/viewer/server.go:60-61]().

Sources: [internal/viewer/server.go:45-104](), [internal/viewer/server_startserver_test.go:123-164]()

### HTTP API Routes and Routing Data Flow

This diagram associates incoming HTTP request patterns (Client Request Space) with server router methods and template renderers (Code Entity Space):

```mermaid
graph TD
    subgraph Client_Request_Space["Client Request Space (HTTP Endpoints)"]
        direction TB
        ReqRoot["GET /"]
        ReqRepo["GET /r/{repo}"]
        ReqSession["GET /r/{repo}/{sessionID}"]
        ReqCompare["GET /r/{repo}/compare"]
    end

    subgraph Code_Entity_Space_Handlers["Code Entity Space (Handlers & Templates)"]
        direction TB
        HRepos["handleRepos()"]
        HSessions["handleSessions()"]
        HSession["handleSession()"]
        HCompare["handleCompare()"]
        
        TRepos["repos.html"]
        TSessions["sessions.html"]
        TSession["session.html"]
        TCompare["compare.html"]
    end

    ReqRoot -->|"dispatches"| HRepos
    ReqRepo -->|"dispatches"| HSessions
    ReqSession -->|"dispatches"| HSession
    ReqCompare -->|"dispatches"| HCompare

    HRepos -->|"renders"| TRepos
    HSessions -->|"renders"| TSessions
    HSession -->|"renders"| TSession
    HCompare -->|"renders"| TCompare
```
Sources: [internal/viewer/server.go:113-152](), [pages/src/content/docs/en/viewer.md:65-76]()

| Route | Handler Function | Purpose |
|---|---|---|
| `GET /{$}` | `handleRepos` | Lists all repositories containing session records [internal/viewer/server.go:120-122]() |
| `GET /r/{repo}` | `handleSessions` | Lists all review sessions for a specific repository [internal/viewer/server.go:123-130]() |
| `GET /r/{repo}/{sessionID}` | `handleSession` | Displays detailed execution analysis for a single session [internal/viewer/server.go:141-149]() |
| `GET /r/{repo}/compare` | `handleCompare` | Compares finding deltas across two repository sessions [internal/viewer/server.go:133-140]() |
| `GET /static/` | `http.StripPrefix` | Serves embedded CSS and JavaScript assets [internal/viewer/server.go:117-117]() |

Path segments are validated using `unsafeSegment` to protect against path traversal and separator injection attacks [internal/viewer/server.go:113-152](), [internal/viewer/server.go:176-178]().

Sources: [internal/viewer/server.go:113-152](), [internal/viewer/server.go:176-178]()

---

## Security: Host-Header Allowlist and Defense-in-Depth

To prevent DNS rebinding attacks from disclosing sensitive local session transcripts (source code snippets and LLM interactions), the server enforces strict host validation [internal/viewer/server.go:53-61](), [internal/viewer/hostguard.go]():
- **Allowed Hosts:** Automatically trust loopback endpoints (`localhost`, `127.0.0.1`, `::1`) [internal/viewer/server.go:57-58]().
- **Bind Host Integration:** Explicit bind addresses (e.g., `--addr 192.168.1.10:5483`) are added to the whitelist automatically [pages/src/content/docs/en/viewer.md:24-30]().
- **Wildcard Binds:** Wildcard configurations (`:3000`, `0.0.0.0`) do not whitelist external hostnames by default; external host headers receive an HTTP 403 response unless `OCR_VIEWER_ALLOWED_HOSTS` is configured [pages/src/content/docs/en/viewer.md:27-34]().
- **Security Headers:** All responses incorporate protective headers including `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and strict Content Security Policies [internal/viewer/server.go:60-61]().

Sources: [internal/viewer/server.go:53-62](), [internal/viewer/hostguard.go](), [pages/src/content/docs/en/viewer.md:24-34]()

---

## Templates, Static Assets, and Client-Side State

### Embedded Assets

The binary embeds all HTML templates and static resources using Go's `embed` package [internal/viewer/server.go:19-20]():
- **Templates:** `repos.html`, `sessions.html`, `session.html`, and `compare.html` [internal/viewer/server.go:19-19](), [internal/viewer/server_extra_test.go:18-46]().
- **Stylesheets:** `style.css` provides theme definitions and responsive layouts [internal/viewer/static/style.css](), [internal/viewer/server.go:19-19]().
- **Client Scripts:** `repos.js`, `sessions.js`, `session.js`, `pager.js`, and `a11y.js` manage pagination, search filtering, and accessibility [internal/viewer/server.go:19-19](), [internal/viewer/templates/sessions.html:42-44]().

### Template Rendering

The server dynamically renders HTML by injecting structured session domain models into templates using `renderTemplate` [internal/viewer/server.go:19-40](), [internal/viewer/server_extra_test.go:127-148](), [internal/viewer/templates/session.html:1-119](). SVGs are embedded safely via `inlineIcon` [internal/viewer/server.go:27-40]().

### Client-Side State Management (Comment Marks)

User interactions such as annotating findings as **Fixed**, **Ignored**, or clearing statuses are persisted entirely within the browser's `localStorage` scoped per session. The backend remains strictly read-only [pages/src/content/docs/en/viewer.md:141-160]().

Sources: [internal/viewer/server.go:19-40](), [internal/viewer/static/style.css](), [internal/viewer/server_extra_test.go:127-148](), [internal/viewer/templates/session.html:1-119](), [pages/src/content/docs/en/viewer.md:141-160]()

---

## Session Comparison and Data Models

The viewer supports comparing two sessions from the same repository by classifying review comments into New, Persisting, Resolved, or Not reviewed buckets via `handleCompare` [internal/viewer/server.go:133-140](), [internal/viewer/compare_test.go:159-180](). Helper functions such as `toLlmComments` and `modeWarning` format comment structures and check review mode divergence [internal/viewer/compare_test.go:78-157]().

### Data Structures

```mermaid
classDiagram
    class ViewSession {
        +SessionSummary Summary
        +TokenUsageSummary TokenUsage
        +FileGroup[] Files
        +ReviewComment[] Comments
    }

    class SessionSummary {
        +string SessionID
        +string GitBranch
        +string ReviewMode
        +int FileCount
        +bool Aborted
        +string TerminalState
        +int SelectedCount
        +int CompletedCount
    }

    class TaskCard {
        +int RequestNo
        +string Model
        +string ResponseContent
        +int PromptTokens
        +int CompletionTokens
        +ToolCallRecord[] ToolCalls
    }

    class ReviewComment {
        +string FilePath
        +int StartLine
        +int EndLine
        +string Severity
        +string Category
        +string Content
    }

    ViewSession "1" *-- "1" SessionSummary
    ViewSession "1" *-- "many" ReviewComment
    ViewSession "1" *-- "many" FileGroup
    FileGroup "1" *-- "many" TaskCard : "Grouped by TaskType"
```
Sources: [internal/viewer/server.go:133-140](), [internal/viewer/compare_test.go:78-180](), [internal/viewer/templates/compare.html:28-67]()

---

# Summary

The Web Viewer (`ocr viewer`) provides a secure, self-contained HTTP interface for navigating Open Code Review session archives. Key subsystems include dynamic repository discovery, robust JSONL parsing, strict host validation against DNS rebinding, embedded static assets, and read-only client state management.

Sources: [internal/viewer/server.go:18-104](), [internal/viewer/server.go:113-170]()

---

# Page: Integrations and Extensions

# Integrations and Extensions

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
- [examples/README.md](examples/README.md)
- [examples/bitbucket_pipelines/README.md](examples/bitbucket_pipelines/README.md)
- [examples/bitbucket_pipelines/bitbucket-pipelines.yml](examples/bitbucket_pipelines/bitbucket-pipelines.yml)
- [examples/gerrit_ci/Jenkinsfile](examples/gerrit_ci/Jenkinsfile)
- [examples/gerrit_ci/README.md](examples/gerrit_ci/README.md)
- [examples/gerrit_ci/post_review.py](examples/gerrit_ci/post_review.py)
- [examples/gerrit_ci/post_review_test.py](examples/gerrit_ci/post_review_test.py)
- [plugins/open-code-review/README.md](plugins/open-code-review/README.md)
- [plugins/open-code-review/kimi-code/commands/delegate-review.md](plugins/open-code-review/kimi-code/commands/delegate-review.md)
- [plugins/open-code-review/kimi-code/commands/review.md](plugins/open-code-review/kimi-code/commands/review.md)

</details>



Open Code Review (OCR) operates as an integrated component of the modern development lifecycle, bridging local developer workflows, collaborative code review platforms, and AI-native coding environments [README.md:43-47](). OCR exposes its capabilities through four primary integration vectors: CI/CD pipelines, IDE extensions, AI agent plugins, and delegate mode, alongside an experimental Agent Client Protocol (ACP) adapter [ROADMAP.md:12-24](). 

For detailed technical specifications, architecture, and usage guides, refer to the respective child sections below.

Sources: [README.md:43-47](), [ROADMAP.md:12-24]()

---

## 6.1 CI/CD Integration (GitHub Actions and GitLab CI)

OCR integrates natively with major CI/CD platforms to provide automated code quality reviews on pull and merge requests [examples/README.md:1-12](). For GitHub Actions, integration relies on reusable workflows that install the CLI, execute `ocr review`, and post findings back using companion scripts such as `scripts/github-actions/post-review-comments.js` [ROADMAP.md:18-20](). 

Additional platform examples under `examples/` provide implementations for GitLab CI, Bitbucket Pipelines, Jenkins with Gerrit, Codeup, and GitFlic [examples/README.md:1-12]() (e.g., [examples/bitbucket_pipelines/bitbucket-pipelines.yml:1-46](), [examples/bitbucket_pipelines/README.md:1-23]()). These workflows typically run `ocr review --format json` to produce machine-readable outputs that can be transformed into inline review comments via platform APIs.

For comprehensive configuration instructions, see [CI/CD Integration (GitHub Actions and GitLab CI)](#6.1).

Sources: [examples/README.md:1-12](), [examples/bitbucket_pipelines/bitbucket-pipelines.yml:1-46](), [examples/bitbucket_pipelines/README.md:1-23](), [ROADMAP.md:18-20]()

---

## 6.2 VS Code Extension

The official VS Code extension brings OCR capabilities directly into the editor interface, streamlining code reviews alongside daily development [ROADMAP.md:18-18](). Its extension lifecycle is governed by `extension.ts`, initializing core services such as `CliService`, `ConfigService`, and `GitService` [ROADMAP.md:18-18]().

User interactions are structured around components like `SidebarProvider` for webview-based review sidebars, `CommentProvider` for managing inline review threads, and `ConfigPanelProvider` for extension settings [ROADMAP.md:18-18]().

For implementation details and usage guides, see [VS Code Extension](#6.2).

Sources: [ROADMAP.md:18-18]()

---

## 6.3 IntelliJ IDEA Plugin

Implemented in Kotlin and structured via Gradle under `extensions/idea`, the IntelliJ IDEA plugin extends OCR support to JetBrains development environments [ROADMAP.md:39-43](). It declares plugin metadata and action contributions in `plugin.xml`, hosts a JCEF webview frontend, and relies on backend services including `CliService`, `GitService`, and `ConfigService`.

The plugin communicates with the webview using structured host-to-webview message contracts and is backed by a comprehensive Kotlin test suite [ROADMAP.md:39-43]().

For further details, see [IntelliJ IDEA Plugin](#6.3).

Sources: [ROADMAP.md:39-43]()

---

## 6.4 Shared Editor Webview Frontend

Located under `extensions/frontend`, the shared Preact-based webview UI provides a unified interface reused by both the VS Code extension and IntelliJ IDEA plugin. The `shared/` directory establishes common data types and message schemas for host-to-client communication, while the `webview/` directory houses Preact UI components for rendering review sidebars, comment trees, and configuration panels.

This shared architecture ensures design consistency and reduces code duplication across distinct IDE hosts.

For more information, see [Shared Editor Webview Frontend](#6.4).

Sources: [ROADMAP.md:18-43]()

---

## 6.5 AI Agent Plugins (Claude Code, Codex, Cursor, Kimi, QCA)

OCR functions as an installable skill and plugin for AI coding assistants, enabling them to perform deep, structured reviews [plugins/open-code-review/README.md:1-12](). Marketplace manifests configure integration for platforms including Claude Code, Codex, Cursor, Kimi Code, and QCA [plugins/open-code-review/README.md:1-6]().

Users can invoke commands such as `/open-code-review` to trigger the underlying `ocr` CLI with appropriate context and arguments [plugins/open-code-review/README.md:22-34](). Continuous integration checks enforce schema validity across plugin contracts.

For details, see [AI Agent Plugins (Claude Code, Codex, Cursor, Kimi, QCA)](#6.5).

Sources: [plugins/open-code-review/README.md:1-34]()

---

## 6.6 Delegate Mode

Delegate mode allows OCR to act as an offline engineering processor while delegating LLM reasoning to an external host agent or user subscription [plugins/open-code-review/kimi-code/commands/delegate-review.md:1-7](). The `ocr delegate` command provides subcommands like `preview` and `rule` to generate candidate file lists and format review rule groups [plugins/open-code-review/kimi-code/commands/delegate-review.md:9-30]().

Using the `--audience agent` flag tailors command output specifically for consumption by external tooling pipelines without requiring a standalone API key configuration.

For further information, see [Delegate Mode](#6.6).

Sources: [plugins/open-code-review/kimi-code/commands/delegate-review.md:1-30]()

---

## 6.7 ACP Adapter (ocr-acp)

The experimental Agent Client Protocol (ACP) adapter provides a standardized stdio server interface under `acp/` that exposes OCR as a dedicated review agent without modifying the core review engine [ROADMAP.md:30-37](). It handles ACP v1 session and command models, translating natural language prompts into review executions [ROADMAP.md:30-37]().

For details on the adapter layers, see [ACP Adapter (ocr-acp)](#6.7).

### 6.7.1 ACP Adapter, Transport, and Presentation
The adapter sub-package (`acp/internal/adapter`) handles ACP method dispatch, session state tracking, turn cancellation, and protocol connectivity, while presenting findings and progress cards as formatted Markdown output [ROADMAP.md:30-37]().

For details, see [ACP Adapter, Transport, and Presentation](#6.7.1).

### 6.7.2 Intent Parsing and CLI Contract
Located under `acp/internal/intent`, this component parses natural-language prompts through an intent/clarify/reject pipeline, configuring the protocol client and shared CLI contract structures [ROADMAP.md:30-37]().

For details, see [Intent Parsing and CLI Contract](#6.7.2).

### 6.7.3 Orchestrator and Process Lifecycle
Managed by `acp/internal/orchestrator`, this module controls launching the OCR CLI, decoding execution results, handling process groups and job objects, and managing stream cleanup [ROADMAP.md:30-37]().

For details, see [Orchestrator and Process Lifecycle](#6.7.3).

Sources: [ROADMAP.md:30-37]()

---

## System Integration Map

The following diagram bridges the **Natural Language Space** to the **Code Entity Space**, mapping high-level user intents and agent workflows to specific execution entrypoints and code artifacts.

### OCR Integration and Extension Architecture
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        I1[""Review Pull Request""]
        I2[""Analyze Diff in IDE""]
        I3[""Invoke Agent Skill""]
        I4[""Execute ACP Session""]
    end

    subgraph "Code_Entity_Space"
        subgraph "CI_CD_Layer"
            GHA["bitbucket-pipelines.yml"]
            Script["post_review_test.py"]
        end
        subgraph "CLI_Core"
            ReviewCmd["ocr review"]
            DelegateCmd["ocr delegate preview"]
            ACPAdapter["ocr-acp"]
        end
        subgraph "AI_Agent_Plugins"
            ClaudePlugin["README.md"]
            CodexPlugin["kimi-code"]
        end
    end

    I1 --> GHA
    GHA --> Script
    Script --> ReviewCmd
    I3 --> ClaudePlugin
    I3 --> CodexPlugin
    ClaudePlugin --> ReviewCmd
    CodexPlugin --> ReviewCmd
    I3 --> DelegateCmd
    I4 --> ACPAdapter
    ACPAdapter --> ReviewCmd
```
Sources: [examples/bitbucket_pipelines/bitbucket-pipelines.yml:1-46](), [examples/gerrit_ci/post_review_test.py:1-40](), [plugins/open-code-review/README.md:1-34](), [ROADMAP.md:30-37]()

---

## Data Transformation Space

This diagram maps specific operational intents to their underlying code components, CLI subcommands, and extension service classes, bridging the natural language domain to concrete code entities.

### Natural Language to Code Mapping
```mermaid
graph LR
    subgraph "Natural_Language_Space_Intent"
        NL1[""Post comments via action script""]
        NL2[""Run incremental check""]
        NL3[""Delegate to external agent""]
        NL4[""Run Codex skill""]
        NL5[""Run ACP Stdio Server""]
    end

    subgraph "Code_Entity_Space"
        direction TB
        subgraph "CI_CD_Publishing"
            FN1["post_review.py"]
            FN2["ocr review --format json"]
        end
        subgraph "Delegate_Execution"
            MOD1["ocr delegate preview"]
            MOD2["ocr delegate rule"]
            MOD3["delegate-review.md"]
        end
        subgraph "Agent_Plugins"
            PL1["README.md"]
        end
        subgraph "ACP_Adapter_Components"
            ACP1["acp/internal/adapter"]
            ACP2["acp/internal/intent"]
            ACP3["acp/internal/orchestrator"]
        end
    end

    NL1 --> FN1
    FN1 --> FN2
    NL3 --> MOD1
    NL3 --> MOD2
    NL3 --> MOD3
    NL4 --> PL1
    NL5 --> ACP1
    NL5 --> ACP2
    NL5 --> ACP3
```
Sources: [examples/gerrit_ci/post_review.py:1-30](), [plugins/open-code-review/kimi-code/commands/delegate-review.md:1-30](), [plugins/open-code-review/README.md:1-34](), [ROADMAP.md:30-37]()

---

# Page: CI/CD Integration (GitHub Actions and GitLab CI)

# CI/CD Integration (GitHub Actions and GitLab CI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [action.yml](action.yml)
- [examples/README.md](examples/README.md)
- [examples/bitbucket_pipelines/README.md](examples/bitbucket_pipelines/README.md)
- [examples/bitbucket_pipelines/bitbucket-pipelines.yml](examples/bitbucket_pipelines/bitbucket-pipelines.yml)
- [examples/codeup_ci/README.md](examples/codeup_ci/README.md)
- [examples/codeup_ci/codeup-flow.yml](examples/codeup_ci/codeup-flow.yml)
- [examples/codeup_ci/post_review.py](examples/codeup_ci/post_review.py)
- [examples/codeup_ci/post_review_test.py](examples/codeup_ci/post_review_test.py)
- [examples/gerrit_ci/Jenkinsfile](examples/gerrit_ci/Jenkinsfile)
- [examples/gerrit_ci/README.md](examples/gerrit_ci/README.md)
- [examples/gerrit_ci/post_review.py](examples/gerrit_ci/post_review.py)
- [examples/gerrit_ci/post_review_test.py](examples/gerrit_ci/post_review_test.py)
- [examples/gitflic_ci/README.md](examples/gitflic_ci/README.md)
- [examples/gitflic_ci/gitflic-ci.yaml](examples/gitflic_ci/gitflic-ci.yaml)
- [examples/gitflic_ci/post_review.py](examples/gitflic_ci/post_review.py)
- [examples/gitflic_ci/post_review_test.py](examples/gitflic_ci/post_review_test.py)
- [examples/github_actions/README.md](examples/github_actions/README.md)
- [examples/github_actions/ocr-review.yml](examples/github_actions/ocr-review.yml)
- [examples/gitlab_ci/.gitlab-ci.yml](examples/gitlab_ci/.gitlab-ci.yml)
- [examples/gitlab_ci/README.md](examples/gitlab_ci/README.md)
- [examples/gitlab_ci/post_review.py](examples/gitlab_ci/post_review.py)
- [examples/gitlab_ci/post_review_test.py](examples/gitlab_ci/post_review_test.py)
- [internal/agent/util.go](internal/agent/util.go)
- [internal/agent/util_test.go](internal/agent/util_test.go)
- [internal/config/allowlist/allowed_ext.go](internal/config/allowlist/allowed_ext.go)
- [pages/src/content/docs/en/integrations/ci.md](pages/src/content/docs/en/integrations/ci.md)
- [pages/src/content/docs/ja/integrations/ci.md](pages/src/content/docs/ja/integrations/ci.md)
- [pages/src/content/docs/ko/integrations/ci.md](pages/src/content/docs/ko/integrations/ci.md)
- [pages/src/content/docs/ru/integrations/ci.md](pages/src/content/docs/ru/integrations/ci.md)
- [pages/src/content/docs/zh/integrations/ci.md](pages/src/content/docs/zh/integrations/ci.md)
- [scripts/github-actions/action-contract.test.js](scripts/github-actions/action-contract.test.js)
- [scripts/github-actions/post-review-comments.js](scripts/github-actions/post-review-comments.js)
- [scripts/github-actions/post-review-comments.test.js](scripts/github-actions/post-review-comments.test.js)
- [scripts/verify-action-pins.sh](scripts/verify-action-pins.sh)

</details>



## Purpose and Scope
This page details OpenCodeReview (OCR) integration strategies for automated CI/CD pipelines to execute code reviews on diffs and post feedback with inline comments and summaries on supported code hosting platforms. It focuses on the canonical pattern of running `ocr review --format json` [examples/gitlab_ci/.gitlab-ci.yml:114-123]() and feeding the output into platform-specific posting scripts. The primary platforms covered are GitHub Actions and GitLab CI/CD, with references to Bitbucket Pipelines, Gerrit/Jenkins, Codeup CI, and GitFlic CI examples.

Sources: [examples/gitlab_ci/.gitlab-ci.yml:114-123]()

---

## GitHub Actions Integration

The GitHub Actions integration is implemented primarily via:
- A reusable composite action declared in `action.yml` [action.yml:1-158]()
- A sample workflow in `examples/github_actions/ocr-review.yml` [examples/github_actions/ocr-review.yml:1-123]()
- A Node.js script `scripts/github-actions/post-review-comments.js` that parses OCR JSON output and posts inline review comments and a summary comment using the GitHub REST API [scripts/github-actions/post-review-comments.js:1-155]()

It is triggered on pull request events (`pull_request_target`) and on-demand via specific issue comments, ensuring secrets can be securely accessed even for pull requests from forks [examples/github_actions/ocr-review.yml:56-64]().

### Workflow Architecture and Data Flow

1. **Trigger:** The workflow runs on `pull_request_target` events such as `opened`, `synchronize`, and `reopened`, and also on `issue_comment` events when the comment starts with `/open-code-review` or `@open-code-review` [examples/github_actions/ocr-review.yml:56-64]().
2. **Checkout and Setup:** The runner performs a full checkout (`fetch-depth: 0`) and installs the OCR CLI from npm, pinned by the `ocr_version` input [action.yml:84-87]().
3. **LLM Configuration:** The action sets LLM options (`llm.url`, `llm.auth_token`, `llm.model`, and others) via `ocr config set`, based on inputs and secrets [action.yml:10-52]().
4. **Running OCR Review:** It runs `ocr review` in diff-mode with `--format json --audience agent` over the pull request diff range [examples/github_actions/README.md:63-66]().
5. **Posting Comments:** The JSON review result is parsed by `post-review-comments.js`, which:
   - Groups inline comments into batches (default 50 per API call) [scripts/github-actions/post-review-comments.js:34-40]()
   - Posts inline review comments using the GitHub Pull Request Review API (`github.rest.pulls.createReview`) [scripts/github-actions/post-review-comments.test.js:104-150]()
   - Posts a sticky summary comment, updated across runs if enabled [action.yml:130-135]()
   - Handles incremental mode by skipping comments overlapping prior comments based on intersection-over-union threshold [action.yml:136-152]()
   - Supports checkpointing to persist cross-push state and reduce duplicate comments [action.yml:101-141]()
6. **Rate Limiting and Retry:** The script respects GitHub rate limits with exponential backoff and jitter, detects retryable errors (HTTP 429), and handles partial failures with graceful fallback to per-comment submissions [scripts/github-actions/post-review-comments.test.js:15-43]().

### Diagram: GitHub Actions Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural_Language_Space"]
        PRTrigger["PR Created or /open-code-review Comment"] --> CheckoutSetup["Checkout Repo & Install OCR"]
    end

    subgraph CodeEntitySpace ["Code_Entity_Space"]
        CheckoutSetup --> ActionConfig["action.yml (Inputs to ocr config set)"]
        ActionConfig --> OCRReview["ocr_review_subcommand"]
        OCRReview --> JsonOutput["ocr_json_result (/tmp/ocr-result.json)"]
        JsonOutput --> PostComments["runPostReviewComments() in post-review-comments.js"]
        PostComments --> GitHubAPI["github.rest.pulls.createReview"]
    end
```
Sources: [action.yml:1-158](), [examples/github_actions/ocr-review.yml:56-123](), [scripts/github-actions/post-review-comments.js:1-155]()

### Key Functions and Features in `post-review-comments.js`

- **Idempotency Tags:** Generates unique `RUN_TAG`, `REVIEW_TAG`, and `SUMMARY_TAG` HTML comments embedded in each review comment to detect duplication and retries safely [scripts/github-actions/post-review-comments.js:138-146]().

- **Comment Batching:** Uses `DEFAULT_BATCH_SIZE` (default 50) to batch inline comments into API calls to avoid exceeding GitHub limits and reduce requests [scripts/github-actions/post-review-comments.js:34-40]().

- **Incremental Posting:** Implements comment overlap detection with IoU (intersection-over-union) logic and skips comments overlapping with prior bot comments to keep reviews non-destructive and incremental [scripts/github-actions/post-review-comments.js:28-32]().

- **Checkpointing:** Supports cross-push checkpointing to remember prior results and avoid duplicate comments on unchanged lines across pushes [action.yml:101-141]().

- **Rate Limiting:** Handles 429 responses with retry delays computed through `computeRetryDelayMs()`, and monitors remaining API quota proactively to throttle requests [scripts/github-actions/post-review-comments.test.js:15-43]().

- **Suggestion Comments:** Handles various comment categories with labels and controls placement (inline vs summary vs routed) based on severity and category routing policies [scripts/github-actions/post-review-comments.js:40-115]().

Sources: [scripts/github-actions/post-review-comments.js:1-155](), [action.yml:101-141](), [scripts/github-actions/post-review-comments.test.js:15-43]()

---

## GitLab CI Integration

GitLab CI integration uses a fully scripted approach in Python in `examples/gitlab_ci/post_review.py` paired with a `.gitlab-ci.yml` pipeline configuration [examples/gitlab_ci/.gitlab-ci.yml:1-117](), [examples/gitlab_ci/post_review.py:1-60](). This allows posting inline discussions and summary notes onto Merge Requests using GitLab's Discussions API.

### Pipeline Configuration and Execution

- The pipeline runs on Merge Request events, with full `GIT_DEPTH=0` to enable merge-base computations [examples/gitlab_ci/.gitlab-ci.yml:76-85]().
- In a `node:20` image, it installs the OCR package (`npm install -g`) at the specified version [examples/gitlab_ci/.gitlab-ci.yml:80-92]().
- The OCR CLI `ocr review` command is configured with LLM variables via `ocr config set` (e.g., URL, token, model, Anthropic flag) [examples/gitlab_ci/.gitlab-ci.yml:96-104]().
- OCR runs in diff-mode with `--format json --audience agent`, referencing the merge request commit SHA to support forked repositories [examples/gitlab_ci/.gitlab-ci.yml:114-123]().
- The Python script `post_review.py` parses the JSON output and posts inline discussions and a sticky summary note using the GitLab REST API [examples/gitlab_ci/README.md:10-15]().

### Diagram: GitLab CI Natural Language to Code Entity Space

```mermaid
graph LR
    subgraph NaturalLanguageSpace ["Natural_Language_Space"]
        MRTrigger["MR Created or Updated"] --> CIJob["GitLab CI Pipeline Job"]
    end

    subgraph CodeEntitySpace ["Code_Entity_Space"]
        CIJob --> PipelineYML[".gitlab-ci.yml"]
        PipelineYML --> OCRReview["ocr_review_subcommand"]
        OCRReview --> JsonOutput[".ocr/ocr-result.json"]
        JsonOutput --> PostPython["post_review.py"]
        PostPython --> GitLabPoster["GitLabPoster"]
        GitLabPoster --> GitLabAPI["GitLab Discussions API"]
    end
```
Sources: [examples/gitlab_ci/.gitlab-ci.yml:73-117](), [examples/gitlab_ci/post_review.py:1-60]()

### Key Classes and Functions in `post_review.py`

- **GitLabPoster:** Encapsulates interaction with GitLab API for posting notes and inline discussions, manages listing existing discussions, updating sticky summaries, and retrying on rate limits [examples/gitlab_ci/post_review.py:15-120]().
- **publish():** The main orchestrator function driving partitioning of comments into inline, fallback summary, and routed categories, then posting them with idempotency safeguards, incremental filters, and error handling [examples/gitlab_ci/post_review.py:250-350]().
- **build_badge(comment):** Formats a `[category · severity]` badge prefix for each comment using LLM-provided metadata, matching the GitHub CLI badge style for consistency [examples/gitlab_ci/post_review.py:149-162]().
- **Rate Limiting and Retry Logic:** Implements exponential backoff with jitter, supports `RateLimit-Remaining` handling proactively, parses `Retry-After` headers, and respects configurable retry parameters supplied via CI variables [examples/gitlab_ci/README.md:103-114]().

### Incremental and Sticky Summary Support

- Sticky summary feature updates a single MR note with aggregate results across runs [examples/gitlab_ci/post_review.py:67-88]().
- Incremental mode filters out comments overlapping previous bot discussions by comparing comment ID tags [examples/gitlab_ci/post_review.py:118-122]().
- Both behaviors align closely with those in GitHub integration for consistent user experience [examples/gitlab_ci/post_review.py:24-38]().

Sources: [examples/gitlab_ci/post_review.py:1-90](), [examples/gitlab_ci/post_review.py:149-162](), [examples/gitlab_ci/README.md:103-114]()

---

## Other CI/CD Platform Examples

OpenCodeReview also provides example integration configurations and scripts for additional platforms. While not elaborated here in detail, they follow the same general pattern: run `ocr review --format json` in the CI pipeline, then a glue script parses JSON output and posts review comments and summaries via the platform’s REST API:

| Platform            | Integration Artifacts                            | Highlights                                       |
|---------------------|-------------------------------------------------|-------------------------------------------------|
| Bitbucket Pipelines | `examples/bitbucket_pipelines/bitbucket-pipelines.yml` + Node.js script | Uses native fetch for PR inline comments, fallback summary comments [examples/bitbucket_pipelines/README.md:1-23]() |
| Gerrit + Jenkins    | `examples/gerrit_ci/Jenkinsfile` + Python script | Batched `ReviewInput` posted atomically, strips Gerrit XSSI prefix, and includes bot tags [examples/gerrit_ci/README.md:1-20]() |
| Codeup CI           | `examples/codeup_ci/codeup-flow.yml` + Python post_review.py | Interfaces with Alibaba Codeup review endpoints [examples/codeup_ci/README.md:1-20]() |
| GitFlic CI          | `examples/gitflic_ci/gitflic-ci.yaml` + Python post_review.py | Parses diff anchors, posts discussions on GitFlic platform [examples/gitflic_ci/README.md:1-21]() |

These supplements serve as reference implementations that can be customized for private or niche environments.

Sources: [examples/github_actions/README.md:1-25](), [examples/bitbucket_pipelines/README.md:1-23](), [examples/gerrit_ci/README.md:1-20](), [examples/codeup_ci/README.md:1-20](), [examples/gitflic_ci/README.md:1-21]()

---

## Comparison of Integration Features

| Feature                    | GitHub Actions                         | GitLab CI                           | Bitbucket Pipelines        | GitFlic CI               | Gerrit / Jenkins           |
|----------------------------|--------------------------------------|-----------------------------------|----------------------------|--------------------------|----------------------------|
| **Comment Type**           | Pull Request Review                   | Merge Request Discussions          | Pull Request Comments       | Merge Request Discussions | Gerrit ReviewInput API     |
| **Glue Language**          | JavaScript (Node.js)                  | Python                           | JavaScript (Node.js)        | Python                   | Python                    |
| **Posting API**            | GitHub Pull Request Review API        | GitLab Discussions API             | Bitbucket REST API          | GitFlic API              | Gerrit REST API            |
| **Rate Limiting**          | Exponential backoff & Retry           | Exponential backoff & Retry        | Standard API error handling | Standard API error handling | Standard API error handling |
| **Idempotency / Incremental** | Unique comment IDs, overlap filtering | Thread tagging, overlap filtering | Not implemented             | Not implemented          | Not implemented           |
| **Authentication**         | `GITHUB_TOKEN` automatically provided | `GITLAB_API_TOKEN` or `CI_JOB_TOKEN` fallback | OAuth / Access Token        | `GITFLIC_TOKEN`          | HTTP Password / API Token |
| **Summary Posting**        | Sticky summary comment by default     | Sticky summary note by default     | Summary fallback comment    | Summary fallback comment | Batched ReviewInput       |

Sources: [action.yml:1-158](), [examples/github_actions/README.md:1-25](), [examples/gitlab_ci/README.md:1-15](), [examples/bitbucket_pipelines/README.md:1-23](), [examples/gerrit_ci/README.md:1-20](), [examples/codeup_ci/README.md:1-20](), [examples/gitlab_ci/post_review.py:1-60]()

---

# Page: VS Code Extension

# VS Code Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [extensions/frontend/src/shared/i18n.ts](extensions/frontend/src/shared/i18n.ts)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/CliService.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/CliService.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ConfigService.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ConfigService.kt)
- [extensions/vscode/.eslintrc.json](extensions/vscode/.eslintrc.json)
- [extensions/vscode/.gitignore](extensions/vscode/.gitignore)
- [extensions/vscode/.vscode/launch.json](extensions/vscode/.vscode/launch.json)
- [extensions/vscode/.vscodeignore](extensions/vscode/.vscodeignore)
- [extensions/vscode/LICENSE](extensions/vscode/LICENSE)
- [extensions/vscode/README.ja-JP.md](extensions/vscode/README.ja-JP.md)
- [extensions/vscode/README.ko-KR.md](extensions/vscode/README.ko-KR.md)
- [extensions/vscode/README.md](extensions/vscode/README.md)
- [extensions/vscode/README.ru-RU.md](extensions/vscode/README.ru-RU.md)
- [extensions/vscode/README.zh-CN.md](extensions/vscode/README.zh-CN.md)
- [extensions/vscode/jest.config.js](extensions/vscode/jest.config.js)
- [extensions/vscode/package.json](extensions/vscode/package.json)
- [extensions/vscode/package.nls.ja.json](extensions/vscode/package.nls.ja.json)
- [extensions/vscode/package.nls.ko.json](extensions/vscode/package.nls.ko.json)
- [extensions/vscode/package.nls.ru.json](extensions/vscode/package.nls.ru.json)
- [extensions/vscode/resources/icon.png](extensions/vscode/resources/icon.png)
- [extensions/vscode/src/extension/commands.ts](extensions/vscode/src/extension/commands.ts)
- [extensions/vscode/src/extension/extension.ts](extensions/vscode/src/extension/extension.ts)
- [extensions/vscode/src/extension/providers/CommentProvider.ts](extensions/vscode/src/extension/providers/CommentProvider.ts)
- [extensions/vscode/src/extension/providers/SidebarProvider.ts](extensions/vscode/src/extension/providers/SidebarProvider.ts)
- [extensions/vscode/src/extension/providers/__tests__/commentAnchor.test.ts](extensions/vscode/src/extension/providers/__tests__/commentAnchor.test.ts)
- [extensions/vscode/src/extension/providers/__tests__/lineOffset.test.ts](extensions/vscode/src/extension/providers/__tests__/lineOffset.test.ts)
- [extensions/vscode/src/extension/providers/commentAnchor.ts](extensions/vscode/src/extension/providers/commentAnchor.ts)
- [extensions/vscode/src/extension/services/CliService.ts](extensions/vscode/src/extension/services/CliService.ts)
- [extensions/vscode/src/extension/services/ConfigService.ts](extensions/vscode/src/extension/services/ConfigService.ts)
- [extensions/vscode/src/extension/services/GitService.ts](extensions/vscode/src/extension/services/GitService.ts)
- [extensions/vscode/src/extension/services/__tests__/CliService.cancel.test.ts](extensions/vscode/src/extension/services/__tests__/CliService.cancel.test.ts)
- [extensions/vscode/src/extension/services/__tests__/CliService.test.ts](extensions/vscode/src/extension/services/__tests__/CliService.test.ts)
- [extensions/vscode/src/extension/services/__tests__/GitService.test.ts](extensions/vscode/src/extension/services/__tests__/GitService.test.ts)
- [extensions/vscode/src/extension/services/__tests__/ReviewSession.test.ts](extensions/vscode/src/extension/services/__tests__/ReviewSession.test.ts)
- [extensions/vscode/src/extension/services/__tests__/cliParse.test.ts](extensions/vscode/src/extension/services/__tests__/cliParse.test.ts)
- [extensions/vscode/src/extension/services/__tests__/configDraft.test.ts](extensions/vscode/src/extension/services/__tests__/configDraft.test.ts)
- [extensions/vscode/src/extension/services/__tests__/configParse.test.ts](extensions/vscode/src/extension/services/__tests__/configParse.test.ts)
- [extensions/vscode/src/extension/services/__tests__/gitMap.test.ts](extensions/vscode/src/extension/services/__tests__/gitMap.test.ts)
- [extensions/vscode/src/extension/services/cliParse.ts](extensions/vscode/src/extension/services/cliParse.ts)
- [extensions/vscode/src/extension/services/configDraft.ts](extensions/vscode/src/extension/services/configDraft.ts)
- [extensions/vscode/src/extension/services/gitMap.ts](extensions/vscode/src/extension/services/gitMap.ts)
- [extensions/vscode/yarn.lock](extensions/vscode/yarn.lock)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



The Open Code Review (OCR) VS Code extension provides a fully integrated client interface for invoking, monitoring, and managing OCR CLI operations directly within Visual Studio Code. It orchestrates local subprocess execution, tracks Git repository state, handles secure configuration persistence, and exposes rich UI elements via Activity Bar webviews, configuration panels, and native comment threads.

Sources: [extensions/vscode/package.json:1-133]()

---

## Extension Lifecycle and Core Services

The extension activates upon VS Code startup (`"onStartupFinished"`) [extensions/vscode/package.json:21-23](). Activation instantiates core singleton services that encapsulate backend logic, process management, and VCS interactions.

### CLI Service (`CliService`)

`CliService` manages launching, probing, and communicating with the OCR CLI binary (`ocr`) [extensions/vscode/src/extension/services/CliService.ts:11-16](). 
- **Environment Probing:** Checks availability of `node`, `npm`, and `ocr` via `--version` probes with a 5-minute caching TTL [extensions/vscode/src/extension/services/CliService.ts:13-68]().
- **Process Execution:** Executes raw CLI commands (`runRaw`) with custom environment variables, stdout/stderr streaming, log parsing, and dedicated POSIX process groups for clean cancellation [extensions/vscode/src/extension/services/CliService.ts:108-141]().
- **Global Installation:** Supports installing or upgrading the CLI globally via `npm install -g @alibaba-group/open-code-review` with line-buffered log emission [extensions/vscode/src/extension/services/CliService.ts:71-105]().

Sources: [extensions/vscode/package.json:21-23](), [extensions/vscode/src/extension/services/CliService.ts:11-161]()

### Configuration Service (`ConfigService`)

`ConfigService` manages user configuration stored at `~/.opencodereview/config.json`.
- **Persistence & Security:** Reads and writes configuration data with strict file permissions (`0o600` for files, `0o700` for directories).
- **Custom Provider Management:** Deletes custom providers and cascades cleanup of orphaned properties (`provider`, `model`) when active references are removed.
- **Draft Merging:** Configuration changes are drafted in memory using helper modules like `applyConfigEntries` before writing to disk [extensions/vscode/src/extension/services/configDraft.ts:1-149]().

Sources: [extensions/vscode/src/extension/services/configDraft.ts:1-149]()

### Git Service (`GitService`)

`GitService` bridges VS Code's built-in Git extension API (`vscode.git`) and direct `git` subprocess execution via helper mapping utilities (`gitMap.ts`) [extensions/vscode/src/extension/services/GitService.ts:13-182](), [extensions/vscode/src/extension/services/gitMap.ts:7-175]().
- **Repository Resolution:** Automatically detects repository roots via `pickRepoRoot` and handles nested repositories or missing API instances [extensions/vscode/src/extension/services/GitService.ts:24-68](), [extensions/vscode/src/extension/services/gitMap.ts:90-111]().
- **Workspace State Tracking:** Evaluates workspace review modes by executing fast Git commands (`git diff`, `git ls-files --others`) to list staged, modified, and untracked files [extensions/vscode/src/extension/services/GitService.ts:145-182](), [extensions/vscode/src/extension/services/gitMap.ts:77-83]().
- **State Watchers:** Subscribes to VS Code Git state change events with debounced refresh triggers (`WORKSPACE_REFRESH_DEBOUNCE_MS`) [extensions/vscode/src/extension/services/GitService.ts:98-143]().

Sources: [extensions/vscode/src/extension/services/GitService.ts:13-182](), [extensions/vscode/src/extension/services/gitMap.ts:7-175]()

---

## Extension Activation and Component Wiring

The extension wiring connects the lifecycle activation hook to the core services and UI providers.

### Architecture and Service Wiring Diagram

```mermaid
graph TD
    Activation["activate"] --> CliService["CliService"]
    Activation --> ConfigService["ConfigService"]
    Activation --> GitService["GitService"]
    Activation --> SidebarProvider["SidebarProvider"]
    Activation --> CommentProvider["CommentProvider"]
    Activation --> ConfigPanelProvider["ConfigPanelProvider"]
    
    SidebarProvider -->|uses| CliService
    SidebarProvider -->|uses| ConfigService
    SidebarProvider -->|uses| GitService
    SidebarProvider -->|uses| CommentProvider
    
    SidebarProvider -->|registerWebviewViewProvider| SidebarView["VSCodeView ocr.sidebar"]
    ConfigPanelProvider -->|createWebviewPanel| PanelView["VSCodePanel ocr.configPanel"]
```
Sources: [extensions/vscode/package.json:21-42](), [extensions/vscode/src/extension/services/CliService.ts:11-161](), [extensions/vscode/src/extension/services/GitService.ts:13-182]()

---

## UI Components: Webviews and Providers

The extension leverages Preact-backed webviews hosted inside VS Code view containers and editor panels.

### SidebarProvider

`SidebarProvider` implements `vscode.WebviewViewProvider` to host the primary review dashboard under the activity bar container view id `"ocr.sidebar"` [extensions/vscode/package.json:25-42](). It acts as the central messaging bridge between the Preact frontend and backend services (`CliService`, `ConfigService`, `GitService`), streaming review output, managing review execution, and handling state transitions.

Sources: [extensions/vscode/package.json:21-42]()

### ConfigPanelProvider

`ConfigPanelProvider` provisions a dedicated `vscode.WebviewPanel` for managing advanced settings, LLM providers, and API keys. It interfaces with configuration services for persistence and `CliService` for verifying LLM connection status [extensions/vscode/src/extension/services/CliService.ts:148-161]().

Sources: [extensions/vscode/src/extension/services/CliService.ts:148-161]()

---

## Comment Integration and Threads

`CommentProvider` integrates OCR review feedback with VS Code's native comment controller (`commentController == ocr-review`) [extensions/vscode/package.json:54-82]().
- **Thread Management:** Maps LLM review findings to inline editor comment threads with specific metadata states (`pending`, resolved, false positive).
- **Interactive Actions:** Registers command contributions in `package.json` for thread operations:
  - `ocr.comment.apply`: Applies suggested changes inline.
  - `ocr.comment.discard`: Discards the suggestion thread.
  - `ocr.comment.falsePositive`: Marks the finding as a false positive.

Sources: [extensions/vscode/package.json:43-83]()

---

## Code Entity and Concept Mapping

To map high-level capabilities to their implementing codebase entities:

### Natural Language to Code Entity Space Mapping (Part 1)

```mermaid
graph TB
    subgraph NaturalLanguageSpace
        NL_PROCESS["CLI Subprocess Management & Installation"]
        NL_CONFIG["Secure Configuration & Testing"]
        NL_VCS["Git Workspace & Diff Scanning"]
    end

    subgraph CodeEntitySpace
        CE_CLI["CliService.runRaw(), CliService.install(), CliService.cancel()"]
        CE_CFG["applyConfigEntries()"]
        CE_GIT["GitService.getState(), GitService.watchWorkspaceChanges(), GitService.repoRootFast(), buildWorkspaceFiles()"]
    end

    NL_PROCESS --> CE_CLI
    NL_CONFIG --> CE_CFG
    NL_VCS --> CE_GIT
```
Sources: [extensions/vscode/src/extension/services/CliService.ts:11-161](), [extensions/vscode/src/extension/services/configDraft.ts:1-149](), [extensions/vscode/src/extension/services/GitService.ts:13-182](), [extensions/vscode/src/extension/services/gitMap.ts:77-83]()

### Natural Language to Code Entity Space Mapping (Part 2)

```mermaid
graph TB
    subgraph NaturalLanguageSpace
        NL_SIDEBAR["Activity Bar Sidebar UI"]
        NL_PANEL["Dedicated Configuration Panel"]
        NL_COMMENTS["Inline Review Comment Threads"]
    end

    subgraph CodeEntitySpace
        CE_SIDEBAR["SidebarProvider (vscode.WebviewViewProvider)"]
        CE_PANEL["ConfigPanelProvider (vscode.WebviewPanel)"]
        CE_COMMENTS["CommentProvider (vscode.CommentController & Threads)"]
    end

    NL_SIDEBAR --> CE_SIDEBAR
    NL_PANEL --> CE_PANEL
    NL_COMMENTS --> CE_COMMENTS
```
Sources: [extensions/vscode/package.json:21-83]()

---

# Page: IntelliJ IDEA Plugin

# IntelliJ IDEA Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [extensions/idea/build.gradle.kts](extensions/idea/build.gradle.kts)
- [extensions/idea/gradle.properties](extensions/idea/gradle.properties)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/jcef/IdeaTheme.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/jcef/IdeaTheme.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/jcef/JcefConfigPanelHost.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/jcef/JcefConfigPanelHost.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/jcef/JcefReviewPanel.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/jcef/JcefReviewPanel.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/jcef/OcrWebview.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/jcef/OcrWebview.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/jcef/WebviewHtml.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/jcef/WebviewHtml.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/messages/HostMessages.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/messages/HostMessages.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/messages/WebviewMessages.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/messages/WebviewMessages.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/model/HostStrings.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/model/HostStrings.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/model/Locale.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/model/Locale.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/model/Types.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/model/Types.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/providers/CommentAnchor.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/providers/CommentAnchor.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/providers/CommentService.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/providers/CommentService.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/review/ConfigPanelHost.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/review/ConfigPanelHost.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/CliParse.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/CliParse.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ConfigParse.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ConfigParse.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ConfigUtils.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ConfigUtils.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/GitMap.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/GitMap.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/GitService.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/GitService.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ReviewSession.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ReviewSession.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ShellEnv.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ShellEnv.kt)
- [extensions/idea/src/main/resources/META-INF/plugin.xml](extensions/idea/src/main/resources/META-INF/plugin.xml)
- [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/FrontendSources.kt](extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/FrontendSources.kt)
- [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/OcrBundleTest.kt](extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/OcrBundleTest.kt)
- [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/jcef/IdeaThemeTest.kt](extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/jcef/IdeaThemeTest.kt)
- [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/jcef/WebviewHtmlTest.kt](extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/jcef/WebviewHtmlTest.kt)
- [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/messages/HostMessagesTest.kt](extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/messages/HostMessagesTest.kt)
- [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/messages/MessageContractTest.kt](extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/messages/MessageContractTest.kt)
- [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/messages/WebviewMessagesTest.kt](extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/messages/WebviewMessagesTest.kt)
- [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/model/HostStringsTest.kt](extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/model/HostStringsTest.kt)
- [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/providers/CommentAnchorTest.kt](extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/providers/CommentAnchorTest.kt)
- [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/CliParseTest.kt](extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/CliParseTest.kt)
- [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/CliServiceTreeKillTest.kt](extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/CliServiceTreeKillTest.kt)
- [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/GitMapTest.kt](extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/GitMapTest.kt)
- [internal/llm/keycmd.go](internal/llm/keycmd.go)
- [internal/llm/keycmd_test.go](internal/llm/keycmd_test.go)
- [scripts/verify-english-only.go](scripts/verify-english-only.go)

</details>



The IntelliJ IDEA plugin for Open Code Review (OCR) is located under `extensions/idea` [extensions/idea/gradle.properties:1-17](). It provides an integrated, Kotlin/Gradle-based implementation that embeds OCR functionality directly into the IntelliJ IDEA IDE. This page covers its implementation details, including `plugin.xml` contributions, JCEF webview hosting, service architectures (`CliService`, `GitService`, `ConfigService`), host/webview message contracts, comment synchronization, and the Kotlin test suite.

---

## Plugin Configuration and Contributions

The plugin's foundational metadata and extension declarations reside in the `plugin.xml` file under `extensions/idea/src/main/resources/META-INF/plugin.xml` [extensions/idea/src/main/resources/META-INF/plugin.xml:1-86](). This file defines:

- The plugin ID `com.alibaba.open-code-review-idea`, versioning, and platform module dependencies on `com.intellij.modules.platform` and optional `com.intellij.modules.jcef` [extensions/idea/src/main/resources/META-INF/plugin.xml:4-58]().
- A tool window named "Open Code Review", anchored to the right side and instanced by `com.alibaba.opencodereview.idea.toolwindow.OcrToolWindowFactory` [extensions/idea/src/main/resources/META-INF/plugin.xml:68-72]().
- A notification group for `BALLOON`-style status and error popups [extensions/idea/src/main/resources/META-INF/plugin.xml:76-77]().
- An action registered as `OpenCodeReview.OpenToolWindow` in the `ToolsMenu` group [extensions/idea/src/main/resources/META-INF/plugin.xml:80-84]().

Internationalization keys are loaded via the resource bundle `messages.OcrBundle` [extensions/idea/src/main/resources/META-INF/plugin.xml:64](), complementing native UI string definitions in host-side Kotlin classes such as `HostStrings` [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/model/HostStrings.kt:11-79](). Gradle configurations are managed in `extensions/idea/gradle.properties` [extensions/idea/gradle.properties:1-17]().

Sources: `extensions/idea/src/main/resources/META-INF/plugin.xml:1-86](), [extensions/idea/gradle.properties:1-17](), [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/model/HostStrings.kt:11-79]()`

---

## JCEF Webview Hosting

The plugin uses the **Java Chromium Embedded Framework (JCEF)** to host the shared Preact UI frontend (`extensions/frontend`). The hosting layer consists of:

- `OcrWebview`: Manages the JCEF browser lifecycle, coordinates communication channels, and injects JavaScript execution commands.
- `WebviewHtml`: Generates the HTML wrapper content loaded into JCEF instances.
- `IdeaTheme`: Inspects native IntelliJ IDE UI colors and translates them into CSS variables supporting light, dark, and high-contrast environments.

```mermaid
graph TD
    UserAction["Open Tool Window Action"] --> OcrToolWindowFactory["OcrToolWindowFactory"]
    OcrToolWindowFactory --> OcrWebview["OcrWebview"]
    OcrWebview --> WebviewHtml["WebviewHtml"]
    OcrWebview --> IdeaTheme["IdeaTheme"]
    WebviewHtml --> PreactFrontend["extensions/frontend UI"]
```
*Figure 1: Code-Entity Space Mapping for JCEF Webview Initialization.*

Sources: `extensions/idea/gradle.properties:1-17](), [extensions/idea/src/main/resources/META-INF/plugin.xml:1-86]()`

---

## Services Layer

Core logic is encapsulated in Kotlin services interacting with CLI processes, Git repositories, and JSON configuration files.

### `CliService`, `ReviewSession`, and Process Execution

`CliService` executes CLI subcommands (`review`, `scan`, `config`) using environment mapping from `ShellEnv` [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ShellEnv.kt:22-67](). `ReviewSession` manages the asynchronous review lifecycle, mapping outputs to IDE states (`RUNNING`, `DONE`, `CANCELLED`, `FAILED`) [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ReviewSession.kt:20-91](). It delegates argument building via `buildReviewArgs` and parses CLI output streams through parsing utilities like `parseCliResult` [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/CliParse.kt:58-156]().

```mermaid
graph TD
    ReviewSession["ReviewSession"] -->|invokes| CliService["CliService"]
    CliService --> ShellEnvEnv["ShellEnv.env"]
    CliService --> ShellEnvResolve["ShellEnv.resolveBin"]
    ReviewSession --> ResultToState["resultToState"]
    ReviewSession --> Cancellation["CliCancellation"]
```
*Figure 2: Code-Entity Space Mapping for CLI Execution and Session Bridge.*

Sources: `extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ReviewSession.kt:20-91](), [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ShellEnv.kt:22-67](), [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/CliParse.kt:58-156]()`

### `GitService` and `GitMap`

`GitService` directly invokes CLI `git` commands with `-c core.quotepath=false` [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/GitService.kt:38-40]() to maintain repository states across `WORKSPACE`, `BRANCH`, and `COMMIT` modes [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/GitService.kt:90-111](). Pure functions in `GitMap` parse porcelain outputs via `parsePorcelain`, untracked lists via `parseUntrackedList`, and build workspace files via `buildWorkspaceFiles` [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/GitMap.kt:13-90]().

Sources: `extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/GitService.kt:38-111](), [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/GitMap.kt:13-150]()`

### Configuration Services (`ConfigService`, `ConfigParse`, `ConfigUtils`)

Configuration management handles parsing configuration files via `parseConfig`, translating snake_case JSON schemas (`~/.opencodereview/config.json`) to internal camelCase models (`OcrConfig`) [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ConfigParse.kt:15-73](), and verifying environment readiness via `isConfigReady` [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ConfigUtils.kt:18-41]().

Sources: `extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ConfigParse.kt:15-73](), [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ConfigUtils.kt:18-41]()`

---

## Comment Anchoring and Synchronization

`CommentService` and `CommentAnchor` coordinate mounting findings onto open editors. `CommentAnchor` applies line bounds validation, sliding-window search (`findLinesByExistingCode`) for relocated lines, and binary file checks [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/providers/CommentAnchor.kt:14-164](). `CommentService` manages editor inlays, highlighters, and synchronization states across review modes [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/providers/CommentService.kt:68-156]().

Sources: `extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/providers/CommentAnchor.kt:14-164](), [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/providers/CommentService.kt:68-156]()`

---

## Host/Webview Message Contracts

Bi-directional communication is enforced via typed message contracts defined in `HostMessages.kt` and `WebviewMessages.kt`, ensuring schema conformity during JCEF JSON serializations. Host-side strings and localizations are managed in `HostStrings` [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/model/HostStrings.kt:11-79]().

Sources: `extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/model/HostStrings.kt:11-79]()`

---

## Kotlin Test Suite

The module contains extensive test suites under `extensions/idea/src/test/kotlin` covering parser logic, git utilities (`GitMapTest` [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/GitMapTest.kt:16-36]()), configuration handling, message serialization, and JCEF UI integration.

Sources: `extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/GitMapTest.kt:16-36]()`

---

## Summary Diagram: IntelliJ Plugin Overview

```mermaid
graph TD
    PluginXml["plugin.xml"] --> OcrWebview["OcrWebview"]
    OcrWebview --> WebviewHtml["WebviewHtml"]
    OcrWebview --> HostMessages["HostMessages"]
    OcrWebview --> WebviewMessages["WebviewMessages"]
    CliService["CliService"] --> ShellEnv["ShellEnv"]
    ReviewSession["ReviewSession"] --> CliService
    ReviewSession --> GitService["GitService"]
    GitService --> GitMap["GitMap"]
    ConfigService["ConfigService"] --> ConfigParse["parseConfig"]
    CommentService["CommentService"] --> CommentAnchor["CommentAnchor"]
```
*Figure 3: Comprehensive IntelliJ IDEA Plugin Component Relations.*

Sources: `extensions/idea/src/main/resources/META-INF/plugin.xml:1-86](), [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/GitService.kt:38-111]()`

---

# Page: Shared Editor Webview Frontend

# Shared Editor Webview Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/idea-ext.yml](.github/workflows/idea-ext.yml)
- [AGENTS.md](AGENTS.md)
- [cmd/opencodereview/main_test.go](cmd/opencodereview/main_test.go)
- [cmd/opencodereview/provider_tui_persist_test.go](cmd/opencodereview/provider_tui_persist_test.go)
- [cmd/opencodereview/testmain_test.go](cmd/opencodereview/testmain_test.go)
- [extensions/frontend/src/shared/__tests__/providers.test.ts](extensions/frontend/src/shared/__tests__/providers.test.ts)
- [extensions/frontend/src/shared/configUtils.ts](extensions/frontend/src/shared/configUtils.ts)
- [extensions/frontend/src/shared/providers.generated.ts](extensions/frontend/src/shared/providers.generated.ts)
- [extensions/frontend/src/shared/providers.ts](extensions/frontend/src/shared/providers.ts)
- [extensions/frontend/src/webview/views/ConfigView.tsx](extensions/frontend/src/webview/views/ConfigView.tsx)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ConfigDraft.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ConfigDraft.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ProviderNames.generated.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ProviderNames.generated.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/Providers.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/Providers.kt)
- [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/ConfigDraftTest.kt](extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/ConfigDraftTest.kt)
- [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/ProvidersTest.kt](extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/ProvidersTest.kt)

</details>



This page details the shared frontend codebase located in `extensions/frontend`, which provides the user interface for both the VS Code extension and the IntelliJ IDEA plugin. This shared component leverages Preact to build a consistent webview UI, handling common types, messaging protocols, and build processes for cross-editor compatibility.

## Purpose and Scope

The `extensions/frontend` directory houses the core webview UI embedded within the VS Code and IntelliJ IDEA editor extensions. Its primary purpose is to provide a unified and consistent user experience across different host environments for Open Code Review functionalities such as:

- Display of review comments, diffs, logs, and configuration panels.
- Interactive controls for users to manage review comments (apply, dismiss, false positive).
- Configuration UI for managing LLM providers and models (`ConfigView`) [extensions/frontend/src/webview/views/ConfigView.tsx:55-174]().

The frontend is implemented using Preact, a lightweight React alternative, to minimize size yet retain a modern reactive UI framework. It communicates with the host editor via a well-defined two-way messaging protocol using structured JSON messages. This page covers the shared TypeScript types and messaging contracts (`shared/`), the webview UI components (`webview/`), and the build and packaging setup that supports reuse by both VS Code and IntelliJ IDEA hosts.

Sources:
- [extensions/frontend/src/webview/views/ConfigView.tsx:55-174]()

## Architecture Overview

The shared frontend runs as an embedded webview inside the editor hosts and communicates bidirectionally with the host extension code. It centralizes UI concerns into a single codebase, allowing both VS Code and IDEA plugins to leverage the same Preact components and messaging protocols.

### Host-Frontend Communication

**Host to Webview:**  
The host editor sends updates, commands, and state changes as JSON messages to the webview. These include review state updates, file lists, configuration data, logs, and commands to update or refresh the UI.

**Webview to Host:**  
The webview sends JSON messages back to the host to signal user actions, e.g., starting/canceling a review, applying or discarding comments, opening diffs, changing configuration, or logging user interaction events.

All messages conform to shared TypeScript interfaces to maintain type safety and consistency across host platforms [extensions/frontend/src/webview/views/ConfigView.tsx:8-10]().

### Diagram: Host, Webview, and Messaging Relationship

```mermaid
graph TD
    HostEditor["VsCodeExtensionHost_or_IdeaHostService"] -->|"PostMessage"| WebviewJS["SharedPreactWebview"]
    WebviewJS -->|"PostMessage"| HostEditor
    WebviewJS --> SharedTypes["SharedTsTypes"]
    HostEditor --> SharedTypes

    click HostEditor href "extensions/frontend/src/webview/views/ConfigView.tsx:1-43" _blank
    click WebviewJS href "extensions/frontend/src/webview/views/ConfigView.tsx:55-78" _blank
    click SharedTypes href "extensions/frontend/src/shared/providers.ts:1-49" _blank
```

Sources:  
- [extensions/frontend/src/shared/providers.ts:1-48]()  
- [AGENTS.md:47-54]()  
- [extensions/frontend/src/webview/views/ConfigView.tsx:1-174]()

## Shared TypeScript Types and Preset Synchronization

The `shared/` folder contains the shared message and data model interfaces:

- `types.ts`: Defines core types such as review comments, configuration (`OcrConfig`), logs, Git states, and enums [extensions/frontend/src/webview/views/ConfigView.tsx:8-10]().
- `configUtils.ts`: Provides utility functions for config validation, tab detection (`detectInitialTab`), and entry builder functions (`buildOfficialSaveEntries`, `buildCustomCreateSaveEntries`, `buildCustomUpdateSaveEntries`) [extensions/frontend/src/shared/configUtils.ts:1-174]().
- `providers.ts` + `providers.generated.ts`: Provide preset LLM provider descriptions, authentication schemes, and models [extensions/frontend/src/shared/providers.ts:9-18](), [extensions/frontend/src/shared/providers.generated.ts:9-40]().

The codebase generates provider preset metadata (`extensions/frontend/src/shared/providers.generated.ts`) and its Kotlin counterpart (`extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ProviderNames.generated.kt`) via Go `go generate` tooling from the main `internal/llm` package [AGENTS.md:47-54](). These presets are validated across host boundaries using consistency tests [extensions/frontend/src/shared/__tests__/providers.test.ts:4-36](), [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/ProvidersTest.kt:27-46]().

Sources:  
- [extensions/frontend/src/shared/configUtils.ts:1-174]()  
- [extensions/frontend/src/shared/providers.generated.ts:9-40]()  
- [extensions/frontend/src/shared/__tests__/providers.test.ts:1-81]()  
- [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/ProvidersTest.kt:27-46]()

## Webview Components

The core UI components are located under `extensions/frontend/src/webview/`. They are implemented in Preact using functional components and hooks and designed to be modular and reusable across both VS Code and IDEA. The components handle:

- Review state rendering: listing files, showing comments with apply/discard/false positive controls.
- Configuration panels for managing LLM providers, models, and API keys (`ConfigView`) [extensions/frontend/src/webview/views/ConfigView.tsx:55-174]().
- Log streaming and environment diagnostics displays [extensions/frontend/src/webview/views/ConfigView.tsx:16-36]().
- Common UI controls such as selects, buttons, password inputs, and custom provider editors [extensions/frontend/src/webview/views/ConfigView.tsx:10-14]().

Component state is generally driven by props obtained from host messages, and user events are dispatched upward as messages to the host. Internationalization (i18n) is provided through the shared `I18nProvider` module [extensions/frontend/src/webview/views/ConfigView.tsx:14]().

Sources:  
- [extensions/frontend/src/webview/views/ConfigView.tsx:1-578]()  

## Build Wiring and Packaging

The frontend is built separately from the extension hosts but integrates tightly into their build pipelines.

### VS Code Extension Build
- The VS Code extension uses `package.json` scripts to invoke the frontend build.
- The `build:webview` npm script runs inside the `extensions/frontend` directory with the `OCR_TARGET=vscode` environment variable.
- This builds a production-optimized bundle from the shared source into `extensions/vscode/out/webview/`.
- The VS Code plugin loads this bundle into the WebView panel inside VS Code at runtime.

### IntelliJ IDEA Plugin Build
- The IntelliJ IDEA plugin uses Gradle (`build.gradle.kts`) to manage the frontend build [.github/workflows/idea-ext.yml:1-53]().
- The `frontendInstall` task ensures npm dependencies are installed.
- The `frontendBuild` task depends on `frontendInstall` and sets `OCR_TARGET=idea` before running the build, producing optimized output inside `extensions/idea/src/main/resources/webview/`.
- The Gradle `processResources` task depends on `frontendBuild` to include the frontend bundle inside the plugin JAR.
- At runtime, the IDEA plugin loads these resources into a JCEF webview.

Sources:  
- [AGENTS.md:47-54]()
- [.github/workflows/idea-ext.yml:1-53]()

## Detailed Messaging Flow for IDEA Host and Webview

```mermaid
graph LR
  HostServices["IdeaHostService"] -->|"HostMessages"| OcrWebview["OcrWebviewJcefWrapper"]
  OcrWebview -->|"I18nMessagingBridge"| WebviewUI["ConfigViewPreactComponent"]
  WebviewUI -->|"WebviewMessages"| HostServices

  click HostServices href "extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/ConfigDraftTest.kt:1-25" _blank
  click OcrWebview href "extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/ProvidersTest.kt:1-24" _blank
  click WebviewUI href "extensions/frontend/src/webview/views/ConfigView.tsx:55-78" _blank
```

Sources:  
- [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/ProvidersTest.kt:1-58]()  
- [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/ConfigDraftTest.kt:1-50]()

## Diagram: Bridging Natural Language Space and Code Entities (Config and Providers)

```mermaid
graph LR
  NLS["UserConfigurationIntent"] --> UI["ConfigView.tsx"]
  UI --> Utils["configUtils.ts"]
  Utils -->|buildOfficialSaveEntries| Entries["ConfigEntry[]"]
  Entries --> Draft["ConfigDraft.kt"]
  Draft --> Raw["RawConfig_toPrettyJson"]

  click NLS href "extensions/frontend/src/webview/views/ConfigView.tsx:1-43" _blank
  click UI href "extensions/frontend/src/webview/views/ConfigView.tsx:55-174" _blank
  click Utils href "extensions/frontend/src/shared/configUtils.ts:101-115" _blank
  click Draft href "extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ConfigDraft.kt:1-50" _blank
```

This diagram maps user configuration tasks (Natural Language Space) directly to concrete Preact components (`ConfigView.tsx`), shared configuration utility functions (`configUtils.ts`), and host-side JSON draft manipulation logic (`ConfigDraft.kt`) [extensions/frontend/src/webview/views/ConfigView.tsx:55-174](), [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ConfigDraft.kt:1-50]().

Sources:  
- [extensions/frontend/src/webview/views/ConfigView.tsx:1-174]()  
- [extensions/frontend/src/shared/configUtils.ts:101-170]()  
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ConfigDraft.kt:1-50]()

## Diagram: Bridging Preset Providers Space to Code Entities

```mermaid
graph LR
  Catalog["LLMProviderCatalog"] --> Gen["providers.generated.ts"]
  Gen --> FrontendTest["providers.test.ts"]
  Gen --> HostService["Providers.kt"]
  HostService --> HostTest["ProvidersTest.kt"]

  click Catalog href "extensions/frontend/src/shared/providers.generated.ts:1-40" _blank
  click Gen href "extensions/frontend/src/shared/providers.generated.ts:9-40" _blank
  click FrontendTest href "extensions/frontend/src/shared/__tests__/providers.test.ts:1-36" _blank
  click HostService href "extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/Providers.kt:1-16" _blank
  click HostTest href "extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/ProvidersTest.kt:1-46" _blank
```

This diagram associates provider specification definitions with generated TypeScript/Kotlin provider preset files and consistency test suites across both the webview frontend and the IDEA host services [extensions/frontend/src/shared/providers.generated.ts:9-40](), [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/ProvidersTest.kt:27-46]().

Sources:  
- [extensions/frontend/src/shared/providers.generated.ts:9-40]()  
- [extensions/frontend/src/shared/__tests__/providers.test.ts:1-36]()  
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/Providers.kt:1-16]()  
- [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/ProvidersTest.kt:1-46]()

---

# Page: AI Agent Plugins (Claude Code, Codex, Cursor, Kimi, QCA)

# AI Agent Plugins (Claude Code, Codex, Cursor, Kimi, QCA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [pages/src/content/docs/en/integrations/claude-code.md](pages/src/content/docs/en/integrations/claude-code.md)
- [pages/src/content/docs/ja/integrations/agent-skill.md](pages/src/content/docs/ja/integrations/agent-skill.md)
- [pages/src/content/docs/ja/integrations/claude-code.md](pages/src/content/docs/ja/integrations/claude-code.md)
- [pages/src/content/docs/zh/integrations/claude-code.md](pages/src/content/docs/zh/integrations/claude-code.md)
- [plugins/open-code-review/.codex-plugin/plugin.json](plugins/open-code-review/.codex-plugin/plugin.json)
- [plugins/open-code-review/CODEX.ko-KR.md](plugins/open-code-review/CODEX.ko-KR.md)
- [plugins/open-code-review/claude-code/.claude-plugin/plugin.json](plugins/open-code-review/claude-code/.claude-plugin/plugin.json)
- [plugins/open-code-review/opencode/.gitignore](plugins/open-code-review/opencode/.gitignore)
- [plugins/open-code-review/opencode/README.md](plugins/open-code-review/opencode/README.md)
- [plugins/open-code-review/opencode/open-code-review.ts](plugins/open-code-review/opencode/open-code-review.ts)
- [plugins/open-code-review/opencode/package-lock.json](plugins/open-code-review/opencode/package-lock.json)
- [plugins/open-code-review/opencode/package.json](plugins/open-code-review/opencode/package.json)
- [plugins/open-code-review/opencode/test/open-code-review.test.mjs](plugins/open-code-review/opencode/test/open-code-review.test.mjs)
- [plugins/open-code-review/skills/open-code-review/SKILL.md](plugins/open-code-review/skills/open-code-review/SKILL.md)
- [skills/open-code-review/SKILL.md](skills/open-code-review/SKILL.md)

</details>



Open Code Review (OCR) functions as a core skill and plugin integrated into top-tier AI coding agents, including Claude Code, Codex, Cursor, Kimi, and QCA. In this architecture, these agents act as high-level orchestrators translating natural language review requests into structured CLI invocations, while OCR acts as the deterministic engineering backend parsing Git diffs, enforcing rulesets, and returning machine-readable JSON review findings [skills/open-code-review/SKILL.md:4-25](), [plugins/open-code-review/opencode/README.md:1-10]().

Sources:
[skills/open-code-review/SKILL.md:4-25](),
[plugins/open-code-review/opencode/README.md:1-10]()

---

## Overview of Plugin Architecture and Marketplace Manifests

OCR’s agent integrations rely on standardized manifest declarations for agent marketplaces and skill definition files (`SKILL.md`) that dictate invocation patterns, argument handling, and output expectations [skills/open-code-review/SKILL.md:1-21](), [.claude-plugin/marketplace.json:1-16](). 

To ensure consistent programmatic consumption by AI orchestrators, all automated invocations pass the `--audience agent` flag, which suppresses interactive progress UIs and emits structured JSON outputs [skills/open-code-review/SKILL.md:35-66](), [plugins/open-code-review/opencode/open-code-review.ts:99-102]().

Marketplace manifests define command entries, skill paths, and metadata for platforms like Claude Code (`.claude-plugin/marketplace.json`) and Codex (`.agents/plugins/marketplace.json`) [.claude-plugin/marketplace.json:1-16]().

### Natural Language to Code Entity Space Mapping

```mermaid
graph TD
    title ["Natural Language to Code Entity Space: Execution Flow"]
    NaturalLanguageSpace["NaturalLanguageRequest: 'Review my changes with context'"] --> AgentOrchestrator["AI Agent Orchestrator"]
    AgentOrchestrator --> SkillDefinition["SKILL.md Interface"]
    SkillDefinition --> CliInvocation["ocr review --audience agent --format json"]
    
    subgraph CodeEntitySpace ["OCR Engine Core & Adapters"]
        CliInvocation --> OpenCodeAdapter["OpenCodeReviewPlugin() in open-code-review.ts"]
        OpenCodeAdapter --> BuildArgs["buildReviewArgs()"]
        BuildArgs --> TempBg["withTemporaryBackgroundFile()"]
        TempBg --> RunOcr["runOcr() spawn()"]
        RunOcr --> AgentRun["internal/agent/Agent.Run()"]
        AgentRun --> DiffProvider["internal/diff/Provider"]
        AgentRun --> ToolRegistry["internal/tool/Registry"]
    end

    DiffProvider --> AgentRun
    ToolRegistry --> AgentRun
    AgentRun --> AgentOrchestrator
    AgentOrchestrator --> StructuredFindings["Structured JSON Review Comments"]
```
Sources:
[skills/open-code-review/SKILL.md:35-70](),
[plugins/open-code-review/opencode/open-code-review.ts:79-183](),
[plugins/open-code-review/opencode/README.md:95-106]()

---

## SKILL.md Interface and Slash Commands

The `SKILL.md` files establish the contractual prompt boundary between AI agents and OCR:
- **Metadata**: Declares skill name, version, Apache-2.0 license, and compatibility parameters [skills/open-code-review/SKILL.md:1-21]().
- **Invocation Guidelines**: Advises agents to omit pre-installation checks on `ocr`, execute directly, and pass flags such as `--commit`, `--from`/`--to`, `--concurrency`, and `--background` [skills/open-code-review/SKILL.md:35-68]().
- **Structured Findings**: Mandates parsing comment outputs containing file paths, line ranges (`start_line`/`end_line`), severity levels (`critical`, `high`, `medium`, `low`), and categories (`bug`, `security`, `performance`, etc.) [skills/open-code-review/SKILL.md:91-105]().

The canonical skill definition at `skills/open-code-review/SKILL.md` is mirrored in platform-specific subtrees such as `plugins/open-code-review/skills/open-code-review/SKILL.md` [plugins/open-code-review/skills/open-code-review/SKILL.md:24-28]().

Sources:
[skills/open-code-review/SKILL.md:1-110](),
[plugins/open-code-review/skills/open-code-review/SKILL.md:24-28]()

---

## OpenCode Plugin Adapter Implementation

The OpenCode adapter (`plugins/open-code-review/opencode/open-code-review.ts`) bridges OpenCode's host environment with the `ocr` CLI [plugins/open-code-review/opencode/open-code-review.ts:4-10](), [plugins/open-code-review/opencode/README.md:1-4]().
- **Tools Registered**: `ocr_review` and `ocr_health` [plugins/open-code-review/opencode/README.md:6-12]().
- **Safety Measures**: Spawns `ocr` with `shell: false`, enforces output limits (10 MiB default), and bounds execution with a configurable timeout [plugins/open-code-review/opencode/open-code-review.ts:168-183](), [plugins/open-code-review/opencode/README.md:98-101]().
- **Temporary Background Files**: Large contexts are written to secured temporary directories (`0o700` dir, `0o600` file permissions) via `withTemporaryBackgroundFile` and passed via `--background-file`, ensuring cleanup with retry tolerance against file locks [plugins/open-code-review/opencode/open-code-review.ts:128-152]().
- **Error Handling**: Custom `OcrExecutionError` captures exit codes, signals, stderr, and stdout [plugins/open-code-review/opencode/open-code-review.ts:52-71]().

### Natural Language to Code Entity Space: Adapter Validation & Execution

```mermaid
graph TD
    title ["Natural Language to Code Entity Space: Adapter Validation & Execution"]
    NaturalLanguageInput["NaturalLanguageInput: '/ocr-review current workspace'"] --> OpenCodeTool["OpenCode Tool: ocr_review"]
    OpenCodeTool --> BuildArgsFunc["buildReviewArgs() in open-code-review.ts"]
    
    subgraph CodeEntitySpace ["Adapter Execution & Process Isolation"]
        BuildArgsFunc --> CheckOpts["Validate Input Options & Flags"]
        CheckOpts --> TempFileFunc["withTemporaryBackgroundFile()"]
        TempFileFunc --> SpawnProcess["runOcr() with spawn() and detached group"]
        SpawnProcess --> ProcessStream["Child Process STDOUT / STDERR"]
        ProcessStream --> ErrorHandler["OcrExecutionError Class Handling"]
    end

    ErrorHandler --> OpenCodeTool
    OpenCodeTool --> FormattedOutput["Structured JSON Findings to Agent"]
```
Sources:
[plugins/open-code-review/opencode/open-code-review.ts:15-183](),
[plugins/open-code-review/opencode/README.md:3-12]()

---

## Plugin-Contract CI Check

To protect against broken marketplace declarations or dangling documentation links, integration suites and validation tasks ensure that manifest requirements hold true across all editor and agent plug-ins.

- **In-repo Path Link Verification**: Parses documentation files for raw/blob/tree GitHub links, mapping them to local paths and verifying disk existence.
- **Plugin Packaging Contract Validation**: Asserts that paths declared in plugin and marketplace manifests point to valid directories and that frontmatter properties are properly formatted.

Sources:
[plugins/open-code-review/opencode/README.md:108-114]()

---

## Summary References

| Component | Path / Citation |
| :--- | :--- |
| Canonical Skill Definition | `skills/open-code-review/SKILL.md:1-143` |
| Codex Plugin Skill Mirror | `plugins/open-code-review/skills/open-code-review/SKILL.md:1-140` |
| Claude Code Plugin Manifest | `plugins/open-code-review/claude-code/.claude-plugin/plugin.json:1-6` |
| Marketplace Manifest | `.claude-plugin/marketplace.json:1-16` |
| OpenCode Plugin Adapter | `plugins/open-code-review/opencode/open-code-review.ts:1-183` |

---

# Page: Delegate Mode

# Delegate Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/opencodereview/background_file.go](cmd/opencodereview/background_file.go)
- [cmd/opencodereview/background_file_test.go](cmd/opencodereview/background_file_test.go)
- [cmd/opencodereview/completion.go](cmd/opencodereview/completion.go)
- [cmd/opencodereview/delegate_cmd.go](cmd/opencodereview/delegate_cmd.go)
- [cmd/opencodereview/delegate_exec_test.go](cmd/opencodereview/delegate_exec_test.go)
- [cmd/opencodereview/flag_suggest.go](cmd/opencodereview/flag_suggest.go)
- [cmd/opencodereview/rules_cmd.go](cmd/opencodereview/rules_cmd.go)
- [pages/src/content/docs/en/integrations/delegate.md](pages/src/content/docs/en/integrations/delegate.md)
- [pages/src/content/docs/ja/integrations/delegate.md](pages/src/content/docs/ja/integrations/delegate.md)
- [pages/src/content/docs/ru/integrations/delegate.md](pages/src/content/docs/ru/integrations/delegate.md)
- [pages/src/content/docs/zh/integrations/delegate.md](pages/src/content/docs/zh/integrations/delegate.md)
- [plugins/open-code-review/skills/open-code-review-delegate/SKILL.md](plugins/open-code-review/skills/open-code-review-delegate/SKILL.md)
- [skills/open-code-review-delegate/SKILL.md](skills/open-code-review-delegate/SKILL.md)

</details>



Delegate Mode is a specialized execution path within Open Code Review (OCR) implemented in `[cmd/opencodereview/delegate_cmd.go:1-325]()` where OCR is responsible solely for deterministic engineering tasks—such as git diff parsing, file filtering, and review rule resolution. The actual LLM-based reasoning and review logic are performed externally by a host agent (e.g., Claude Code, Codex, Cursor, or a custom CI/CD pipeline with an embedded AI) `[plugins/open-code-review/skills/open-code-review-delegate/SKILL.md:4-8]()`. This design eliminates the need for OCR to configure or call any LLM backend, enabling seamless reuse of the host agent’s own subscription and inference quota for code review purposes.

Sources: `[cmd/opencodereview/delegate_cmd.go:1-325]()`, `[plugins/open-code-review/skills/open-code-review-delegate/SKILL.md:4-8]()`

---

## Sub-commands and Data Flow

The OCR CLI exposes the `delegate` command via `[cmd/opencodereview/delegate_cmd.go:36-55]()` with two primary sub-commands:
- `preview`: Outputs reviewable file lists with mode and ref metadata (`[cmd/opencodereview/delegate_cmd.go:57-68]()`).
- `rule`: Outputs resolved review rules grouped by content across multiple paths (`[cmd/opencodereview/delegate_cmd.go:70-81]()`).

These commands support structured JSON output (`--format json`) for consumption by external agent pipelines (`[cmd/opencodereview/delegate_cmd.go:173-191]()`, `[plugins/open-code-review/skills/open-code-review-delegate/SKILL.md:29-57]()`).

### External Agent Delegation Flow

```mermaid
sequenceDiagram
    participant HostAgent as "ExternalHostAgent"
    participant OCRDelegate as "ocr delegate"
    participant AgentPreview as "agent.Preview"
    participant GitRunner as "GitRunner"
    participant RulesResolver as "rules.Resolver"
    participant DelegateGroupRules as "delegate.GroupRules"

    HostAgent->>OCRDelegate: "ocr delegate preview --format json"
    Note over OCRDelegate: "loadDelegateContext invokes agent.Preview"
    OCRDelegate->>AgentPreview: "agent.Preview(ctx, agent.Args{...})"
    AgentPreview->>GitRunner: "Git diff and status queries (a.loadPreviewDiffs)"
    GitRunner-->>AgentPreview: "File list and statistics (diff.DiffSet)"
    AgentPreview-->>OCRDelegate: "model.Preview struct"
    OCRDelegate-->>HostAgent: "JSON response (delegatePreviewJSON) with mode, reviewable files, excluded files"

    HostAgent->>OCRDelegate: "ocr delegate rule --format json <file paths>"
    Note over OCRDelegate: "Resolves rules and groups by content"
    OCRDelegate->>RulesResolver: "dc.resolver().ResolveDetail(path)"
    RulesResolver-->>OCRDelegate: "rules.Detail"
    OCRDelegate->>DelegateGroupRules: "delegate.GroupRules(paths, rules.Detail)"
    DelegateGroupRules-->>OCRDelegate: "[]delegate.RuleGroup"
    OCRDelegate-->>HostAgent: "JSON response (delegateRuleJSON) with grouped rule definitions"

    HostAgent->>GitRunner: "git diff <merge_base>..<to> -- <path>"
    GitRunner-->>HostAgent: "Raw plain diff text"

    Note over HostAgent: "HostAgent performs full review using rules and diffs"
```

Sources: `[cmd/opencodereview/delegate_cmd.go:36-81]`, `[cmd/opencodereview/delegate_cmd.go:118-133]`, `[cmd/opencodereview/delegate_cmd.go:161-191]`, `[internal/agent/preview.go:51-127]`, `[plugins/open-code-review/skills/open-code-review-delegate/SKILL.md:27-87]()`

---

## Rule Grouping and Formatting

The `rule` sub-command accepts one or more file paths, resolves matching review rules via `rules.Resolver` (`[cmd/opencodereview/rules_cmd.go:51-61]()`), and groups files sharing identical rule content to reduce redundancy (`[cmd/opencodereview/delegate_cmd.go:70-81]()`). The `delegate.GroupRules` function is responsible for structuring this output.

### Rule Grouping Architecture: Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        Paths_Input["[]string_File_Paths"] --> DR["rules.DetailResolver.ResolveDetail(path)"]
        DR --> GR["delegate.GroupRules(paths, rules.Detail)"]
        GR --> RG["internal/delegate.RuleGroup"]
        RG --> JSON_Output["delegateRuleJSON"]
    end

    subgraph "Natural_Language_Space"
        Files_from_Preview["Reviewable_Files_from_ocr_delegate_preview"] --> ResolveRules["Resolve_Review_Rules_via_rules.Resolver"]
        ResolveRules --> Grouping["Group_by_Source_Pattern_and_Text_Content"]
        Grouping --> Output_Format["Output_Markdown_/_JSON_Formats"]
    end

    JSON_Output --> Output_Format
```

Sources: `[cmd/opencodereview/delegate_cmd.go:70-81]`, `[cmd/opencodereview/rules_cmd.go:56-62]()`

---

## Background Context and Shared Flags

Delegate commands accept optional business or domain context via `resolveBackground` in `[cmd/opencodereview/background_file.go:50-64]()`:
- Specified inline with `--background` (`-b`) (`[cmd/opencodereview/background_file.go:35-37]()`).
- Loaded from a Markdown file with `--background-file` (`-B`), which takes precedence over `-b` (`[cmd/opencodereview/background_file.go:35-45]()`).

This context is sanitized by `sanitizeMarkdown`, stripping control characters and invisible Unicode codepoints (`[cmd/opencodereview/background_file.go:116-136]()`), while enforcing length limits (soft limit: 2000 chars warning, hard limit: 8000 chars failure, max file size: 1 MB) (`[cmd/opencodereview/background_file.go:16-21]`, `[cmd/opencodereview/background_file.go:101-111]()`). The content is wrapped in `<ocr_user_background>` tags (`[cmd/opencodereview/background_file.go:18-19]`, `[cmd/opencodereview/background_file.go:113]()`).

| Flag / Purpose | Code Reference |
|---|---|
| `--from`, `--to` | Ref range for range review mode (`[cmd/opencodereview/delegate_cmd.go:22-23]()`) |
| `--commit` | Single commit review mode (`[cmd/opencodereview/delegate_cmd.go:24]()`) |
| `--exclude` | Comma-separated file exclude patterns (`[cmd/opencodereview/delegate_cmd.go:25]()`) |
| `--rule` | Path to custom rule JSON (`[cmd/opencodereview/delegate_cmd.go:26]()`) |
| `-b, --background` | Inline business or requirement context string (`[cmd/opencodereview/delegate_cmd.go:27]()`) |
| `-B, --background-file` | Path to Markdown file with background context (`[cmd/opencodereview/delegate_cmd.go:28]()`) |
| `--format` | Output format (`text` or `json`) (`[cmd/opencodereview/delegate_cmd.go:30]()`) |

Sources: `[cmd/opencodereview/background_file.go:15-163]`, `[cmd/opencodereview/delegate_cmd.go:20-31]`, `[cmd/opencodereview/delegate_cmd.go:110-114]()`

---

## Implementation Details and Security

### Shared Context: `delegateContext`

The internal struct `delegateContext` holds a fully resolved `commonContext`—which includes the repository root directory (`RepoDir`), Git runner (`GitRunner`), file filters (`FileFilter`), and rules resolver (`Resolver`)—alongside `delegateOptions` (`[cmd/opencodereview/delegate_cmd.go:90-94]()`). This struct standardizes execution for both `preview` and `rule` sub-commands. The `loadDelegateContext` function (`[cmd/opencodereview/delegate_cmd.go:96-117]()`) is responsible for initializing this context.

### Security and Validation

Before executing git commands or processing refs, `loadDelegateContext` validates Git references (`--from`, `--to`, `--commit`) via `validateReviewRefs` to mitigate injection risks (`[cmd/opencodereview/delegate_cmd.go:104-108]()`). It also sanitizes background input files via `loadBackgroundFile` (`[cmd/opencodereview/background_file.go:66-114]()`).

### Delegate Execution Pipeline: Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        CLI_DelegateCmd["cmd/opencodereview.delegateCmd"] --> LoadDelegateCtx["loadDelegateContext"]
        LoadDelegateCtx --> DelegateCtx["delegateContext"]
        DelegateCtx --> CommonCtx["commonContext"]
        CommonCtx --> AgentPreviewFunc["delegateContext.preview()"]
        CommonCtx --> RulesResolverFunc["delegateContext.resolver()"]
        AgentPreviewFunc --> AgentPreviewImpl["agent.Preview"]
        RulesResolverFunc --> RulesResolverImpl["rules.DetailResolver"]
    end

    subgraph "Natural_Language_Space"
        User_CLI_Input["User_CLI_Input"] --> CLI_DelegateCmd
        LoadDelegateCtx --> Validate_Refs_BG["Validate_Git_refs_and_Background_via_validateReviewRefs_and_resolveBackground"]
        AgentPreviewImpl --> JSON_Preview_Output["Structured_JSON_/_Text_Output_for_Preview"]
        RulesResolverImpl --> JSON_Rule_Output["Grouped_Rule_Definitions_Output_for_Rule"]
    end

    Validate_Refs_BG --> AgentPreviewFunc
    Validate_Refs_BG --> RulesResolverFunc
```

Sources: `[cmd/opencodereview/delegate_cmd.go:36-117]`, `[cmd/opencodereview/delegate_cmd.go:124-133]`, `[cmd/opencodereview/delegate_cmd.go:156-159]`, `[cmd/opencodereview/background_file.go:66-114]()`

---

# Page: ACP Adapter (ocr-acp)

# ACP Adapter (ocr-acp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.kimi-plugin/plugin.json](.kimi-plugin/plugin.json)
- [Makefile](Makefile)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/i18n/README.ja-JP.md](docs/i18n/README.ja-JP.md)
- [docs/i18n/README.ko-KR.md](docs/i18n/README.ko-KR.md)
- [docs/i18n/README.ru-RU.md](docs/i18n/README.ru-RU.md)
- [docs/i18n/README.zh-CN.md](docs/i18n/README.zh-CN.md)
- [internal/release/asset_naming_test.go](internal/release/asset_naming_test.go)
- [plugins/open-code-review/README.md](plugins/open-code-review/README.md)
- [plugins/open-code-review/kimi-code/commands/delegate-review.md](plugins/open-code-review/kimi-code/commands/delegate-review.md)
- [plugins/open-code-review/kimi-code/commands/review.md](plugins/open-code-review/kimi-code/commands/review.md)

</details>



## Purpose and Scope

The `ocr-acp` subsystem provides an experimental Agent Client Protocol (ACP) v1 adapter for Open Code Review (OCR). Located in the independent `acp/` module, it exposes OCR as a dedicated review agent via a stdio server (`ocr-acp`), keeping protocol message handling, session state management, and command dispatch completely isolated from the core review engine [ROADMAP.md:30-37](). 

This parent page outlines the high-level architecture of the ACP module, its process wrapping strategy, build workflows, and links to detailed child pages covering specific internal layers.

Sources: [ROADMAP.md:30-37]()

---

## Architecture and Design Principles

The ACP adapter is engineered as a decoupled wrapper standardizing the OCR CLI workflow. By running as an independent Go module, `ocr-acp` avoids entangling ACP protocol specifics with the deterministic review engine or LLM loops residing in `internal/agent` and `internal/llmloop`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["UserReviewPromptOrCommand"]
        AgentClient["ACPv1ClientOrIDEPlugin"]
    end

    subgraph "Code Entity Space"
        StdioServer["ocr-acp-StdioServer"]
        IntentParser["intent.Parser"]
        MethodHandler["adapter.Handler"]
        Orchestrator["orchestrator.Runner"]
        OCRCLI["cmd/opencodereview"]
    end

    UserRequest --> AgentClient
    AgentClient -->|Stdio Stream| StdioServer
    StdioServer --> MethodHandler
    MethodHandler --> IntentParser
    IntentParser --> Orchestrator
    Orchestrator -->|Executes| OCRCLI
```
*Figure 1: ACP Request Dispatch and CLI Wrapping Bridge*

Sources: [ROADMAP.md:30-37]()

---

## Build and Test Workflow

Because `acp/` operates as a standalone Go module, it features an independent compilation and test lifecycle managed through its own directory-scoped Makefile targets. Developers can build and test the ACP server without invoking root-level workspace modules.

```mermaid
graph LR
    subgraph "Natural Language Space"
        BuildCommand["DeveloperBuildCommand"]
        TestCommand["RunProtocolIntegrationTests"]
    end

    subgraph "Code Entity Space"
        MakeTarget["make -C acp build"]
        TestTarget["make -C acp test"]
        BinaryOutput["acp/dist/ocr-acp"]
    end

    BuildCommand --> MakeTarget
    MakeTarget --> BinaryOutput
    TestCommand --> TestTarget
```
*Figure 2: ACP Build and Test Pipeline*

To compile the `ocr-acp` stdio server and execute its internal test suite (including mock CLI test doubles), use the directory-scoped make commands:

```bash
# Build the ocr-acp adapter binary
make -C acp build

# Run unit and protocol tests
make -C acp test
```

Sources: [ROADMAP.md:30-37]()

---

## Child Pages and Subsystem Overview

The ACP module implementation is divided into three focused sub-packages, detailed in the following child pages:

- **6.7.1 [ACP Adapter, Transport, and Presentation](#6.7.1)** — Covers `acp/internal/adapter`, implementing ACP method handlers, session state management, turn cancellation, SDK transport connections, `available_commands_update` discovery, Markdown presentation reports, and workspace safe-file/URL resolution. For details, see [ACP Adapter, Transport, and Presentation](#6.7.1).
- **6.7.2 [Intent Parsing and CLI Contract](#6.7.2)** — Covers `acp/internal/intent` and `contract`, translating natural-language user prompts through an intent/clarify/reject pipeline, managing intent LLM model configurations, and structuring CLI contracts shared with the orchestrator. For details, see [Intent Parsing and CLI Contract](#6.7.2).
- **6.7.3 [Orchestrator and Process Lifecycle](#6.7.3)** — Covers `acp/internal/orchestrator`, managing the execution of the OCR CLI, decoding output results, making execution outcome decisions, handling stream cleanups, platform-specific process grouping (Unix process groups and Windows Job Objects), and testdata doubles (`mock-ocr`, `ocr-stub`). For details, see [Orchestrator and Process Lifecycle](#6.7.3).

Sources: [ROADMAP.md:30-37]()

---

# Page: ACP Adapter, Transport, and Presentation

# ACP Adapter, Transport, and Presentation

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
- [plugins/open-code-review/README.md](plugins/open-code-review/README.md)
- [plugins/open-code-review/kimi-code/commands/delegate-review.md](plugins/open-code-review/kimi-code/commands/delegate-review.md)
- [plugins/open-code-review/kimi-code/commands/review.md](plugins/open-code-review/kimi-code/commands/review.md)

</details>



## Purpose and Scope

This page documents the internal architecture of `acp/internal/adapter` and its associated sub-packages within the experimental Agent Client Protocol (`ocr-acp`) module [ROADMAP.md:30-38](). The ACP adapter exposes Open Code Review (OCR) as an independent stdio-based review agent adhering to the ACP v1 protocol [ROADMAP.md:30-38](). It decouples the protocol communication layer from the core review engine, handling method routing, session states, turn cancellations, transport dispatch, available command discovery, presentation rendering (progress cards and Markdown findings), and secure workspace path/URL resolution [ROADMAP.md:30-38]().

Sources: `[ROADMAP.md:30-38]`, `[README.md:43-50]()`

---

## 1. ACP Method Handlers, Session State, and Turn Cancellation

The adapter package provides method handlers that process incoming ACP protocol requests over the stdio transport channel [ROADMAP.md:30-38](). It maintains active session states and manages asynchronous turn execution with built-in cancellation semantics [ROADMAP.md:30-38]().

### Session State Machine

Each ACP session is tracked via a session manager struct that maintains the lifecycle state of ongoing review or scan tasks [ROADMAP.md:30-38](). The state includes:
- Session identifier and workspace root path [ROADMAP.md:30-38]().
- Active execution context and associated cancellation functions (`context.CancelFunc`) [ROADMAP.md:30-38]().
- Current turn status (`idle`, `running`, `cancelled`, `completed`) [ROADMAP.md:30-38]().

When a client requests a turn cancellation, the session manager intercepts the request, looks up the active session handle, and invokes the associated `context.CancelFunc` to terminate subprocesses gracefully [ROADMAP.md:30-38]().

### Diagram: Session Lifecycle and Cancellation

```mermaid
graph TD
    ClientRequest["ClientRequest"] -->|Calls| AdapterHandler["adapter.MethodHandler"]
    AdapterHandler -->|Spawns| SessionMgr["adapter.SessionManager"]
    SessionMgr -->|CreatesContext| ActiveTurn["ActiveReviewTurn"]
    ClientRequestCancel["ClientCancelRequest"] -->|Triggers| CancelHandler["adapter.CancelHandler"]
    CancelHandler -->|Invokes| CancelFunc["context.CancelFunc"]
    CancelFunc -->|Terminates| ActiveTurn
    
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        ClientRequest
        ClientRequestCancel
    end
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        AdapterHandler
        SessionMgr
        ActiveTurn
        CancelHandler
        CancelFunc
    end
```
Sources: `[ROADMAP.md:30-38]`

---

## 2. Transport Sub-Package

The `transport` sub-package manages the low-level communication mechanics between the ACP server and connected clients [ROADMAP.md:30-38]().

### Key Components

- **SDK Connection Management**: Establishes and maintains the stdio bidirectional communication pipes, decoding JSON-RPC frames into typed protocol messages [ROADMAP.md:30-38]().
- **Dispatch Engine**: Routes incoming method calls (such as initialization, prompt execution, and custom commands) to the appropriate `adapter` handlers [ROADMAP.md:30-38]().
- **`available_commands_update` Discovery**: Dynamically discovers available reviewer commands and capabilities, broadcasting updates to connected clients when review scopes or rule configurations change [ROADMAP.md:30-38]().

### Diagram: Transport Dispatch and Command Routing

```mermaid
graph TD
    StdioInput["StdioStreamInput"] -->|Decodes| TransportConn["transport.Connection"]
    TransportConn -->|DispatchesMessage| Dispatcher["transport.Dispatcher"]
    Dispatcher -->|RoutesCall| MethodRouter["adapter.MethodRouter"]
    MethodRouter -->|Broadcasts| CmdUpdate["transport.AvailableCommandsUpdate"]
    
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        StdioInput
        CmdUpdate
    end
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        TransportConn
        Dispatcher
        MethodRouter
    end
```
Sources: `[ROADMAP.md:30-38]`

---

## 3. Presentation Sub-Package

The `presentation` sub-package translates raw review findings, progress states, and execution logs into structured ACP notification payloads suitable for display in client user interfaces [README.md:43-50]().

### Presentation Formats

- **Progress Cards**: Compact status blocks showing file review progress, chunk counts, and completion percentages [README.md:43-50]().
- **Markdown Findings**: Formatted review comments annotated with severity levels (`High`, `Medium`, `Low`), file paths, and exact line ranges [plugins/open-code-review/README.md:1-106]().
- **Execution Reports**: Summarized metrics including total files scanned, reviewed files, skipped files, and coverage rates [README.md:43-50]().

### Diagram: Presentation Rendering Pipeline

```mermaid
graph TD
    RawFindings["RawReviewFindings"] -->|PassedTo| PresentationEngine["presentation.ReportBuilder"]
    PresentationEngine -->|Generates| ProgressCard["presentation.ProgressCard"]
    PresentationEngine -->|Formats| MarkdownFinding["presentation.MarkdownFinding"]
    MarkdownFinding -->|Renders| ACPNotification["ACPNotificationPayload"]
    
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        RawFindings
        ACPNotification
    end
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        PresentationEngine
        ProgressCard
        MarkdownFinding
    end
```
Sources: `[README.md:43-50]`, `[plugins/open-code-review/README.md:1-107]`

---

## 4. Workspace Safe-File and URL Resolution

To prevent directory traversal vulnerabilities and ensure secure file access during review operations, the adapter implements strict path sanitization and URL resolution checks [ROADMAP.md:30-38]().

### Security Controls

- **Absolute Path Enforcement**: All relative paths provided in review requests are resolved against the validated workspace root [ROADMAP.md:30-38]().
- **Traversal Prevention**: Inputs containing `..` or symbolic link escapes outside the workspace boundary are rejected prior to execution [ROADMAP.md:30-38]().
- **Safe URL Resolution**: Resolves internal resource identifiers and file URIs safely, ensuring that external or unauthorized network locations cannot be accessed by tool handlers [ROADMAP.md:30-38]().

Sources: `[ROADMAP.md:30-38]`

---

# Page: Intent Parsing and CLI Contract

# Intent Parsing and CLI Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/llm/providers.go](internal/llm/providers.go)
- [internal/llm/providers_test.go](internal/llm/providers_test.go)
- [pages/src/content/docs/en/configuration.md](pages/src/content/docs/en/configuration.md)
- [pages/src/content/docs/ja/configuration.md](pages/src/content/docs/ja/configuration.md)
- [pages/src/content/docs/ko/configuration.md](pages/src/content/docs/ko/configuration.md)
- [pages/src/content/docs/ru/configuration.md](pages/src/content/docs/ru/configuration.md)
- [pages/src/content/docs/zh/configuration.md](pages/src/content/docs/zh/configuration.md)

</details>



## Purpose and Scope

This page details the implementation of the intent parsing pipeline (`acp/internal/intent`) and the shared command-line interface contracts (`acp/internal/contract`) within the experimental Agent Client Protocol (ACP) adapter module. It covers how natural-language prompts from client sessions are mapped into deterministic execution intents (review, scan, clarify, or reject), how the intent LLM model and protocol client are configured, and how the resulting CLI contract structures feed into the OCR orchestrator.

---

## 1. Natural-Language Prompt Pipeline (`acp/internal/intent`)

The intent parsing subsystem intercepts unstructured user input received via the ACP v1 protocol layer and resolves it into actionable review parameters without relying on open-ended general agent loops. The pipeline executes three primary phases: **Intent Classification**, **Clarification Generation**, and **Rejection Handling**.

```mermaid
graph TD
    UserPrompt["NaturalLanguageSpace"] --> ParseIntent["acp/internal/intent.ParseIntent"]
    ParseIntent --> DecisionEngine{"IntentType"}
    
    DecisionEngine -->|ReviewRequest| ReviewIntent["acp/internal/intent.ReviewIntent"]
    DecisionEngine -->|ScanRequest| ScanIntent["acp/internal/intent.ScanIntent"]
    DecisionEngine -->|AmbiguousPrompt| Clarify["acp/internal/intent.ClarifyRequest"]
    DecisionEngine -->|OutOfScope| Reject["acp/internal/intent.RejectResponse"]

    ReviewIntent --> ContractGen["acp/internal/contract.BuildCLIArgs"]
    ScanIntent --> ContractGen

    sub-graph "Code Entity Space"
        ParseIntent
        ReviewIntent
        ScanIntent
        Clarify
        Reject
        ContractGen
    end
```
Sources: [cmd/opencodereview/shared_flags.go:87-105]()

### Pipeline Stages
- **`ParseIntent`**: Analyzes the raw prompt string, inspecting workspace context, active git references, and user parameters [cmd/opencodereview/shared_flags.go:87-105](). It invokes a dedicated lightweight LLM call configured specifically for classification.
- **`Clarify`**: Triggered when parameters (such as `--from` and `--to` branch refs or target paths) are underspecified. It constructs a targeted questioning response back to the ACP client.
- **`Reject`**: Invoked when the requested task falls outside OCR's bounded scope (e.g., general code generation or refactoring requests).

Sources: [cmd/opencodereview/shared_flags.go:87-125]()

---

## 2. Intent LLM Model Configuration and Protocol Client

To maintain low latency and deterministic classification, the intent parsing client operates independently from the primary deep-review LLM runner. 

### Configuration Parameters
- **Model Selection**: Uses a fast, cost-effective model instance configured via the ACP environment context or fallback provider settings [internal/llm/providers.go:45-61]().
- **System Prompt Boundaries**: Injects rigid system instructions constraining the LLM output schema to strict JSON representations of `ReviewIntent`, `ScanIntent`, or `ClarifyRequest`.
- **Protocol Client Integration**: Manages retries, token budgeting, and timeout boundaries (defaulting to strict low-second thresholds) to ensure fast turnaround on initial user interaction.

```mermaid
graph LR
    PromptInput["UserInputText"] --> ProtocolClient["acp/internal/intent.ProtocolClient"]
    ProtocolClient --> LLMEndpoint["ConfiguredLLMEndpoint"]
    LLMEndpoint --> JSONParser["acp/internal/intent.ParseJSONResponse"]
    JSONParser --> StructuredOutput["acp/internal/contract.CLICommandSpec"]

    sub-graph "Code Entity Space"
        ProtocolClient
        JSONParser
        StructuredOutput
    end
```
Sources: [internal/llm/providers.go:45-61]()

Sources: [internal/llm/providers.go:45-61]()

---

## 3. CLI Contract Structures (`acp/internal/contract`)

The `contract` sub-package defines the serializable structures and argument-mapping functions shared between the intent parser, the adapter, and the OCR CLI orchestrator. These structures decouple the conversational ACP transport layer from the deterministic command-line execution flags required by `ocr review` and `ocr scan`.

### Core Contract Types
- **`CLICommandSpec`**: Represents the final resolved command parameters, mapping parsed intent fields directly to command-line flags (e.g., `--from`, `--to`, `--commit`, `--path`, `--format json`) [cmd/opencodereview/shared_flags.go:15-74]().
- **`ReviewSpec`**: Encapsulates workspace, branch range, or single-commit parameters.
- **`ScanSpec`**: Encapsulates directory enumeration rules and path filters for full-file audits.

```mermaid
graph TD
    ParsedIntent["acp/internal/intent.ReviewIntent"] --> MapContract["acp/internal/contract.ToCommandSpec"]
    MapContract --> SpecStruct["acp/internal/contract.CLICommandSpec"]
    
    SpecStruct -->|ArgsArray| ArgBuilder["BuildExecArguments"]
    ArgBuilder --> OCRBinary["ocr review / ocr scan CLI Process"]

    sub-graph "Code Entity Space"
        MapContract
        SpecStruct
        ArgBuilder
    end
```
Sources: [cmd/opencodereview/shared_flags.go:15-74]()

---

# Page: Orchestrator and Process Lifecycle

# Orchestrator and Process Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/opencodereview/main.go](cmd/opencodereview/main.go)
- [cmd/opencodereview/version.go](cmd/opencodereview/version.go)
- [cmd/opencodereview/zero_args_test.go](cmd/opencodereview/zero_args_test.go)
- [internal/llm/embedded_loader.go](internal/llm/embedded_loader.go)
- [internal/llm/embedded_loader_test.go](internal/llm/embedded_loader_test.go)

</details>



## Purpose and Scope

This page details the implementation of execution orchestration, process lifecycle management, subprocess spawning, result decoding, and stream cleanup within Open Code Review (OCR). The execution layer manages launching CLI commands, handling process execution through entrypoints, decoding structured results, and ensuring robust cleanup across executions [cmd/opencodereview/main.go:16-32]().

Sources: `cmd/opencodereview/main.go:16-32()`

---

## Orchestrator Architecture and CLI Launch

The orchestrator abstracts the execution of the native binary and CLI entrypoints, translating commands into subprocess invocations. It manages the command lifecycle through context propagation, telemetry initialization, and execution error handling [cmd/opencodereview/main.go:16-32]().

### Architecture Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLIReq["CLIExecutionRequest"]
        SubprocMgmt["SubprocessManagement"]
    end
    subgraph "CodeEntitySpace"
        RunFunc["cmd/opencodereview/main.go:run"] --> RootExec["cmd/opencodereview/main.go:rootCmd.Execute"]
    end
    CLIReq --> RunFunc
    SubprocMgmt --> RootExec
```

*Figure 1: Orchestrator command construction and process dispatch architecture mapping natural language operations to `cmd/opencodereview/main.go` code entities.*

Sources: `cmd/opencodereview/main.go:16-32()`

---

## Process Sub-Package: Unix Process Groups and Windows Job Objects

To prevent runaway subprocesses when an operation is cancelled or interrupted, process management establishes strict execution boundaries and context lifecycles [cmd/opencodereview/main.go:21-32]().

### Context Propagation and Telemetry Integration
The orchestrator initializes execution with a background context (`context.Background()`), wires up telemetry services with a timeout deferral (`telemetry.Init`, `telemetry.ShutdownWithTimeout`), and evaluates command execution results (`rootCmd.Execute`) [cmd/opencodereview/main.go:21-32]().

Sources: `cmd/opencodereview/main.go:21-32()`

---

## Result Decoding and Execution Outcome Decisions

Once a CLI or runner process completes execution, output streams are read and decoded based on the requested command structure and argument validation rules [cmd/opencodereview/zero_args_test.go:13-43]().

### Execution and Decoding Sequence

```mermaid
sequenceDiagram
    participant NLS as "ExecutionResultProcessing"
    participant CES as "cmd/opencodereview/main.go:run"
    participant JSONDec as "cobra.Command.Execute"

    NLS->>CES: "ProcessStreamOutput"
    CES->>JSONDec: "ExecuteRootCommand"
    JSONDec-->>CES: "ExecutionResult"
    CES-->>NLS: "DetermineSuccessAndCleanup"
```

*Figure 2: Execution result decoding and outcome evaluation sequence linking natural language evaluation to `cmd/opencodereview/main.go:run`.*

### Outcome Evaluation Logic
1. **Successful Execution (`Exit Code 0`)**: The command executes successfully without returning an error from `rootCmd.Execute()`, yielding an exit status of `0` [cmd/opencodereview/main.go:27-31]().
2. **Error Propagation**: When `rootCmd.Execute()` encounters an error, it prints the error message to standard error and returns an exit code of `1` [cmd/opencodereview/main.go:27-30]().
3. **Argument Validation**: Zero-argument subcommands (such as `version`, `llm test`, and `session list`) validate positional arguments strictly to reject unexpected inputs before execution begins [cmd/opencodereview/zero_args_test.go:13-43]().

Sources: `cmd/opencodereview/main.go:27-31()`, `cmd/opencodereview/zero_args_test.go:13-43()`

---

## Stream Cleanup and Resource Management

Resource leaks are prevented through explicit deferred cleanup routines and telemetry shutdowns [cmd/opencodereview/main.go:21-25](). The execution engine guarantees that:
- Telemetry resources are shut down with a strict timeout upon completion (`telemetry.ShutdownWithTimeout`) [cmd/opencodereview/main.go:23-25]().
- Standard error streams receive diagnostic error reports when execution fails [cmd/opencodereview/main.go:28-29]().
- Process return codes reflect precise success or failure states (`os.Exit`) [cmd/opencodereview/main.go:18-31]().

Sources: `cmd/opencodereview/main.go:18-31()`

---

## Test Doubles and Mocks

To enable deterministic unit and integration testing of execution flows without requiring live binary installations or external endpoints, test doubles and mock structures validate command argument constraints [cmd/opencodereview/zero_args_test.go:13-43]().

- **`TestZeroArgumentCommands_RejectUnexpectedArgs`**: Validates that subcommands configured for zero arguments properly reject unexpected positional arguments with expected error messages [cmd/opencodereview/zero_args_test.go:13-43]().
- **`versionCmd`**: Provides a deterministic test double and subcommand for inspecting version information during test executions [cmd/opencodereview/version.go:19-26]().

Sources: `cmd/opencodereview/zero_args_test.go:13-43()`, `cmd/opencodereview/version.go:19-26()`

---

# Page: Build, Release, and Distribution

# Build, Release, and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/deploy-pages.yml](.github/workflows/deploy-pages.yml)
- [.github/workflows/frontend-ext.yml](.github/workflows/frontend-ext.yml)
- [.github/workflows/ocr-review.yml](.github/workflows/ocr-review.yml)
- [.github/workflows/pages-ci.yml](.github/workflows/pages-ci.yml)
- [.github/workflows/plugin-contract.yml](.github/workflows/plugin-contract.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/translation-sync.yml](.github/workflows/translation-sync.yml)
- [.github/workflows/vscode-ext.yml](.github/workflows/vscode-ext.yml)
- [Makefile](Makefile)
- [internal/release/asset_naming_test.go](internal/release/asset_naming_test.go)
- [scripts/github-actions/release-contract.test.js](scripts/github-actions/release-contract.test.js)

</details>



Open Code Review (OCR) employs a multi-stage build, test, and distribution pipeline designed to produce statically linked, high-performance binaries across multiple operating systems and architectures. The architecture combines a Go-based core engine with an NPM-based distribution layer and a React-based documentation website.

### System Overview

The build process is orchestrated locally via the `Makefile` [Makefile:1-122]() and automated globally via GitHub Actions workflows [.github/workflows/ci.yml:1-199](), [.github/workflows/release.yml:1-200](). The pipeline validates source integrity, enforces strict test coverage thresholds, builds platform-specific binaries with metadata injection, and publishes packages to GitHub Releases and npm.

#### Build and Distribution Flow

The following diagram bridges natural language concepts to concrete code entities across the build and release subsystems:

**Release Pipeline and Code Entities**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_SRC["Go Source Code"]
        NL_BUILD["Static Compilation"]
        NL_DIST["NPM and GitHub Distribution"]
    end

    subgraph "Code_Entity_Space"
        MAKE["Makefile targets build-all and dist"]
        CI_YML[".github/workflows/ci.yml"]
        REL_YML[".github/workflows/release.yml"]
        CGO_BUILD["CGO_ENABLED=0 go build"]
        LDFLAGS_INJECT["LD_FLAGS (-X main.Version)"]
        BIN_FILE["dist/opencodereview-*"]
        INSTALL_JS["scripts/install.js"]
        OCR_JS["bin/ocr.js"]
    end

    NL_SRC --> MAKE
    NL_SRC --> CI_YML
    NL_BUILD --> REL_YML
    MAKE --> CGO_BUILD
    REL_YML --> LDFLAGS_INJECT
    CGO_BUILD --> BIN_FILE
    LDFLAGS_INJECT --> BIN_FILE
    BIN_FILE --> INSTALL_JS
    INSTALL_JS --> OCR_JS
```
Sources: [.github/workflows/release.yml:1-146](), [Makefile:1-122](), [.github/workflows/ci.yml:25-117](), [internal/release/asset_naming_test.go:1-190](), [bin/ocr.js:1-78]()

---

### Build System and CI Pipeline

OCR's build system is centered around a `Makefile` that defines a range of build, test, and utility targets for local development and CI integration [Makefile:1-122](). Key aspects include cross-compilation with `CGO_ENABLED=0`, linker flag version injection [Makefile:18-23](), and robust CI quality gates [.github/workflows/ci.yml:37-100]() that enforce static analysis, vulnerability scanning via `govulncheck`, and a 90% test coverage threshold.

For a detailed breakdown of Makefile targets, versioning strategies, license checks, and CI pipeline steps, see **[Build System and CI Pipeline](#7.1)**.

Sources: [Makefile:1-122](), [.github/workflows/ci.yml:25-100]()

---

### NPM Distribution and Binary Wrapper

OCR utilizes an NPM-based distribution strategy to offer platform-specific binary packages alongside a Node.js wrapper for transparent CLI proxying. This approach allows easy installation and upgrade using common package managers.

Key components include platform-specific npm optional dependencies [.github/workflows/release.yml:1-200](), the `bin/ocr.js` proxy [bin/ocr.js:1-78](), SHA256 integrity checks in `scripts/install.js`, and update scripts like `scripts/update.js` [scripts/update.js:1-170](). For implementation details on these wrapper scripts, installer logic, and packaging, see **[NPM Distribution and Binary Wrapper](#7.2)**.

Sources: [.github/workflows/release.yml:1-146](), [scripts/update.js:1-170](), [bin/ocr.js:1-78]()

---

### Release Artifacts and Naming Conventions

To maintain consistency across multiple packaging and deployment methods, asset naming standards are strictly enforced:

- Binaries follow the pattern `opencodereview-<GOOS>-<GOARCH>[.exe]`, for example `opencodereview-linux-amd64` or `opencodereview-windows-arm64.exe` [.github/workflows/release.yml:107-118]().
- This naming convention is reflected and tested across GitHub Actions release matrices [.github/workflows/release.yml:105-118](), unit tests in `internal/release/asset_naming_test.go` [internal/release/asset_naming_test.go:1-190](), and configuration entries.

**Artifact-Name to Platform Mapping Table**

| Platform           | GOOS    | GOARCH | Artifact Name                               |
|--------------------|---------|--------|---------------------------------------------|
| Linux AMD64        | linux   | amd64  | `opencodereview-linux-amd64`               |
| Linux ARM64        | linux   | arm64  | `opencodereview-linux-arm64`               |
| macOS Intel        | darwin  | amd64  | `opencodereview-darwin-amd64`              |
| macOS Apple Silicon | darwin  | arm64  | `opencodereview-darwin-arm64`              |
| Windows AMD64      | windows | amd64  | `opencodereview-windows-amd64.exe`         |
| Windows ARM64      | windows | arm64  | `opencodereview-windows-arm64.exe`         |

**Artifact Naming and Validation Mappings**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_PLATFORMS["Supported Platforms Linux macOS Windows"]
        NL_TESTS["Naming and Integrity Tests"]
    end

    subgraph "Code_Entity_Space"
        REL_WFLOW[".github/workflows/release.yml build job matrix"]
        ASSET_TEST["internal/release/asset_naming_test.go"]
        BIN_OUT["opencodereview-<goos>-<goarch>"]
    end

    NL_PLATFORMS --> REL_WFLOW
    REL_WFLOW --> BIN_OUT
    BIN_OUT --> ASSET_TEST
```
Sources: [.github/workflows/release.yml:104-146](), [internal/release/asset_naming_test.go:1-190]()

---

### Documentation Website (`pages/`)

OCR's documentation and marketing site resides in the `pages/` directory as a React application bundled with webpack [.github/workflows/deploy-pages.yml:35-42](). It operates in an isolated Go module (`pages/go.mod`) to segregate Node.js dependencies from the core Go backend. 

Workflows validate static site generation, install script syntax, and deployment to GitHub Pages [.github/workflows/deploy-pages.yml:1-77](). For further details on routing, Markdown rendering, internationalization, and blog content integration, see **[Documentation Website (pages/)](#7.3)**.

Sources: [.github/workflows/deploy-pages.yml:1-77](), [.github/workflows/pages-ci.yml:1-83]()

---

This overview frames the key components and workflows behind OCR's build, release, and distribution systems. For deep dives into each area, please see the dedicated child pages:

- [Build System and CI Pipeline](#7.1)
- [NPM Distribution and Binary Wrapper](#7.2)
- [Documentation Website (pages/)](#7.3)

Sources:  
[Makefile:1-122](), [.github/workflows/ci.yml:1-199](), [.github/workflows/release.yml:1-200](), [scripts/update.js:1-170](), [bin/ocr.js:1-78](), [.github/workflows/deploy-pages.yml:1-77](), [.github/workflows/pages-ci.yml:1-83](), [internal/release/asset_naming_test.go:1-190]()

---

# Page: Build System and CI Pipeline

# Build System and CI Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/action-contract.yml](.github/workflows/action-contract.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/deploy-pages.yml](.github/workflows/deploy-pages.yml)
- [.github/workflows/frontend-ext.yml](.github/workflows/frontend-ext.yml)
- [.github/workflows/ocr-review.yml](.github/workflows/ocr-review.yml)
- [.github/workflows/pages-ci.yml](.github/workflows/pages-ci.yml)
- [.github/workflows/plugin-contract.yml](.github/workflows/plugin-contract.yml)
- [.github/workflows/pr-commit-policy.yml](.github/workflows/pr-commit-policy.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/translation-sync.yml](.github/workflows/translation-sync.yml)
- [.github/workflows/vscode-ext.yml](.github/workflows/vscode-ext.yml)
- [Makefile](Makefile)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/model/HostStrings.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/model/HostStrings.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/providers/CommentAnchor.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/providers/CommentAnchor.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/providers/CommentService.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/providers/CommentService.kt)
- [internal/release/asset_naming_test.go](internal/release/asset_naming_test.go)
- [package.json](package.json)
- [scripts/github-actions/check-pr-commit-policy.test.js](scripts/github-actions/check-pr-commit-policy.test.js)
- [scripts/github-actions/release-contract.test.js](scripts/github-actions/release-contract.test.js)
- [scripts/verify-english-only.go](scripts/verify-english-only.go)

</details>



## Purpose and Scope

This page details the build system, local task orchestration, and continuous integration (CI) pipeline for Open Code Review (OCR). It covers static binary compilation, version injection via linker flags, cross-platform distribution targets, vulnerability scanning (`govulncheck`), code coverage enforcement, and automated repository verification scripts including license, english-only, and action-pin validation.

Sources: [Makefile:1-122](), [.github/workflows/ci.yml:1-200](), [.github/workflows/release.yml:1-200]()

---

## Build System Architecture

The build system relies on a GNU `Makefile` at the repository root to manage local compilation, testing, formatting, and distribution tasks. It generates self-contained binaries across multiple operating systems and architectures.

### Version Injection and LD_FLAGS

OCR injects build-time metadata directly into binaries using Go linker flags (`-ldflags`). This avoids external configuration files at runtime.

- **`GIT_TAG`**: Derived from the latest git tag via `git describe --tags --abbrev=0` [Makefile:13]()
- **`GIT_COMMIT`**: Short commit hash of HEAD via `git rev-parse --short HEAD` [Makefile:14]()
- **`BUILD_DATE`**: UTC ISO 8601 timestamp via `date -u +"%Y-%m-%dT%H:%M:%SZ"` [Makefile:15]()
- **`VERSION`**: Resolves to `GIT_TAG` if present, else falls back to `v0.0.0-$(GIT_COMMIT)` [Makefile:17]()
- **`RELEASE_LD_FLAGS`**: Strips symbol tables and debug information (`-s -w`) alongside package variables [Makefile:19-24]()

```makefile
GIT_TAG     := $(shell git describe --tags --abbrev=0 2>/dev/null || echo "")
GIT_COMMIT  := $(shell git rev-parse --short HEAD)
BUILD_DATE  := $(shell date -u +"%Y-%m-%dT%H:%M:%SZ")

VERSION     ?= $(if $(GIT_TAG),$(GIT_TAG),v0.0.0-$(GIT_COMMIT))

LD_FLAGS    := \
	-X main.Version=$(VERSION) \
	-X main.GitCommit=$(GIT_COMMIT) \
	-X main.BuildDate=$(BUILD_DATE)

RELEASE_LD_FLAGS := -s -w $(LD_FLAGS)
```
Sources: [Makefile:12-24]()

### Static Binaries and CGO_ENABLED=0

To eliminate dynamic C library dependencies and ensure absolute portability across container and host environments, all binaries are built with `CGO_ENABLED=0`. 

The `BUILD_PLATFORM` macro encapsulates this build behavior:
```makefile
define BUILD_PLATFORM
	GOOS=$(1) GOARCH=$(2) CGO_ENABLED=0 $(GO) build -ldflags "$(RELEASE_LD_FLAGS)" \
		-o $(DIST_DIR)/$(BINARY_NAME)-$(1)-$(2)$(3) \
		./cmd/opencodereview
endef
```
Sources: [Makefile:26-30]()

### Makefile Targets

The Makefile defines standard development, testing, and packaging targets:

| Target | Command / Implementation | Description |
| :--- | :--- | :--- |
| `build` | `$(GO) build -ldflags "$(LD_FLAGS)" ...` [Makefile:33-34]() | Builds the local development binary in `dist/`. |
| `test` | `$(GO) test -v -race -count=1 $(PACKAGES)` [Makefile:43-45]() | Runs all unit and integration tests with the race detector enabled. |
| `coverage` | `go tool cover -func=coverage.out` [Makefile:48-57]() | Enforces the 90% test coverage threshold gate. |
| `check` | `license-check english-check go mod tidy` [Makefile:74-78]() | Runs codebase guardrails, formatting, vetting, and license verification. |
| `license-check` | `bash scripts/verify-license.sh` [Makefile:80-81]() | Validates that source files contain correct SPDX headers. |
| `english-check` | `go run scripts/verify-english-only.go` [Makefile:83-84]() | Fails if unapproved non-English text is detected in source code. |
| `build-all` | `build-linux-amd64`, `build-darwin-arm64`, etc. [Makefile:90-108]() | Cross-compiles binaries for all supported platforms. |
| `sha256sum` | `shasum -a 256 $(BINARY_NAME)-*` [Makefile:110-112]() | Generates SHA256 checksums for release distributions. |
| `dist` | `clean build-all sha256sum` [Makefile:114-117]() | Prepares complete release artifacts. |

Sources: [Makefile:1-122]()

---

## Build System Code Mapping

The following diagram bridges the natural language build concepts to the exact Makefile targets, shell scripts, and Go compiler entrypoints (`cmd/opencodereview`).

```mermaid
graph TD
    MakeFile["Makefile"] -->|"target: build"| GoBuild["cmd/opencodereview"]
    MakeFile -->|"target: test"| GoTest["go test -v -race -count=1"]
    MakeFile -->|"target: coverage"| GoCover["go tool cover -func=coverage.out"]
    MakeFile -->|"target: check"| Guardrails["scripts/verify-english-only.go"]
    MakeFile -->|"macro: BUILD_PLATFORM"| StaticBin["dist/opencodereview-goos-goarch"]

    classDef file fill:none,stroke:black,stroke-width:2px;
    class MakeFile file;
```
Sources: [Makefile:12-117](), [scripts/verify-english-only.go:1-60]()

---

## Continuous Integration (CI) Pipeline

The CI workflow [.github/workflows/ci.yml]() executes on pushes and pull requests to `main`. It enforces strict code health, security, and quality gates across multiple jobs (`test`, `windows`, `cross-compile`).

### Pipeline Execution Steps

1. **Provider Preset Verification**: Runs `go run ./internal/llm/gen -check` to verify TypeScript and Kotlin provider bindings [[.github/workflows/ci.yml:37-39]]().
2. **License Header Check**: Executes `scripts/verify-license.sh` [[.github/workflows/ci.yml:40-42]]().
3. **Action Pin Check**: Executes `scripts/verify-action-pins.sh` to ensure GitHub Actions use immutable SHA pins [[.github/workflows/ci.yml:43-45]]().
4. **English-Only Source Verification**: Executes `go run scripts/verify-english-only.go` to inspect source files for unapproved non-English strings [[.github/workflows/ci.yml:46-48]](), [scripts/verify-english-only.go:1-153]().
5. **Formatting and Line Endings**: Verifies `gofmt -s -l .` cleanliness and enforces LF line endings [[.github/workflows/ci.yml:49-67]]().
6. **Go Module Tidiness**: Runs `go mod tidy` and asserts no changes to `go.mod` or `go.sum` [[.github/workflows/ci.yml:68-75]]().
7. **Static Analysis (Vet)**: Executes `go vet ./...` [[.github/workflows/ci.yml:76-78]]().
8. **Vulnerability Scanning (`govulncheck`)**: Installs and runs `govulncheck ./...` from `golang.org/x/vuln/cmd/govulncheck` to detect vulnerable dependencies [[.github/workflows/ci.yml:79-83]]().
9. **Coverage Gate (90%)**: Executes `go test -v -race -count=1 -coverprofile=coverage.out ./...` and evaluates total coverage against the 90% threshold [[.github/workflows/ci.yml:84-100]]().
10. **Build and Smoke Test**: Compiles `./cmd/opencodereview` and validates CLI commands (`--version`, `--help`, subcommands) [[.github/workflows/ci.yml:101-120]]().

Sources: [.github/workflows/ci.yml:1-120](), [scripts/verify-english-only.go:1-153]()

---

## CI Pipeline Validation Flow

The diagram below connects CI workflow validation steps in [.github/workflows/ci.yml]() to their concrete script and binary execution entities.

```mermaid
graph TD
    Trigger["Push or Pull Request"] --> Checkout["actions/checkout"]
    Checkout --> PresetVerify["internal/llm/gen"]
    PresetVerify --> LicenseCheck["scripts/verify-license.sh"]
    LicenseCheck --> ActionPins["scripts/verify-action-pins.sh"]
    ActionPins --> EnglishOnly["scripts/verify-english-only.go"]
    EnglishOnly --> GofmtCheck["gofmt -s -l ."]
    GofmtCheck --> LineEndings["git add --renormalize ."]
    LineEndings --> ModTidy["go mod tidy"]
    ModTidy --> GoVet["go vet ./..."]
    GoVet --> Govulncheck["govulncheck"]
    Govulncheck --> RaceTests["go test -race"]
    RaceTests --> CoverageGate["go tool cover"]
    CoverageGate --> BuildCLI["cmd/opencodereview"]
    BuildCLI --> SmokeTest["opencodereview --version"]

    classDef wf fill:none,stroke:black,stroke-width:2px;
    class Trigger wf;
```
Sources: [.github/workflows/ci.yml:37-120]()

---

## Release, Distribution, and Asset Management

The release workflow [.github/workflows/release.yml]() triggers on `v*` tags or manual dispatch.

- **Trusted Publishing Verification**: Verifies OIDC token claims against npm registry requirements before cutting releases [[.github/workflows/release.yml:15-96]]().
- **Matrix Cross-Compilation**: Builds static binaries (`CGO_ENABLED=0`) across operating system and architecture combinations [[.github/workflows/release.yml:97-146]]().
- **Linker Flag Injection**: Injects version, commit hash, and build date into `main.Version`, `main.GitCommit`, and `main.BuildDate` [[.github/workflows/release.yml:131-139]]().
- **Checksum Generation & Attestation**: Computes SHA256 sums and attaches build provenance via GitHub Actions attestations [[.github/workflows/release.yml:147-160]]().
- **NPM Packaging**: Reorganizes binaries into platform-specific npm packages for distribution.

Sources: [.github/workflows/release.yml:1-200]()

---

## Maintenance, Dependabot, and Translation Sync

### Dependabot Configuration

Dependabot is configured in `.github/dependabot.yml` to perform automated updates across package ecosystems including Go modules and GitHub Actions [.github/workflows/ci.yml:1]().

### Translation-Sync Workflow

The translation-sync pipeline [.github/workflows/translation-sync.yml]() guards documentation consistency:
- **README Translation Structure Check**: Parses all localized `README*.md` files and asserts identical level-2 (`##`) header structures [[.github/workflows/translation-sync.yml:40-44]](), using `scripts/github-actions/check-translation-sync.js` [[.github/workflows/translation-sync.yml:1-15]]().
- **Documentation Sync Warning**: Emits non-blocking warnings when English documentation pages under `pages/src/content/docs/en/**` change without corresponding updates to localized files [[.github/workflows/translation-sync.yml:45-57]]().

Sources: [.github/workflows/translation-sync.yml:1-56](), [scripts/verify-english-only.go:1-153]()

---

# Page: NPM Distribution and Binary Wrapper

# NPM Distribution and Binary Wrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.npmignore](.npmignore)
- [bin/ocr.js](bin/ocr.js)
- [bin/ocr.test.js](bin/ocr.test.js)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [npm/darwin-arm64/package.json](npm/darwin-arm64/package.json)
- [npm/darwin-x64/package.json](npm/darwin-x64/package.json)
- [npm/linux-arm64/package.json](npm/linux-arm64/package.json)
- [npm/linux-x64/package.json](npm/linux-x64/package.json)
- [npm/win32-arm64/package.json](npm/win32-arm64/package.json)
- [npm/win32-x64/package.json](npm/win32-x64/package.json)
- [scripts/install.js](scripts/install.js)
- [scripts/platform.js](scripts/platform.js)
- [scripts/publish/.env.example](scripts/publish/.env.example)
- [scripts/publish/_common.sh](scripts/publish/_common.sh)
- [scripts/publish/publish-platform.sh](scripts/publish/publish-platform.sh)
- [scripts/publish/publish.sh](scripts/publish/publish.sh)
- [scripts/update.js](scripts/update.js)

</details>



This section covers the NPM distribution architecture and binary wrapper system of Open Code Review (OCR). OCR is distributed primarily via NPM as a hybrid package consisting of a Node.js proxy entry point and platform-specific Go binaries [package.json:1-45](). This hybrid model allows users to install OCR using standard Node.js package managers (`npm`, `pnpm`, `yarn`) while running a compiled, statically linked Go core for maximum performance and portability.

---

## Distribution Architecture and Package Layout

The distribution ecosystem is structured around a main Node.js proxy package (`@alibaba-group/open-code-review`) and six platform-specific optional dependency packages located under `npm/` [package.json:2-40]().

| Component | Description |
|---|---|
| Main Proxy Package | Declares CLI entry point (`bin/ocr.js`), included files, postinstall script, and binary URLs [package.json:5-15](). |
| Platform-Specific Packages | Optional dependencies each shipping a Go binary for OS/architecture combinations [package.json:33-40](). |

### Platform-Specific Packages

| OS-Arch | Package Name | Description |
|---|---|---|
| darwin-arm64 | `@alibaba-group/ocr-darwin-arm64` | macOS ARM64 executable [package.json:34]() |
| darwin-x64 | `@alibaba-group/ocr-darwin-x64` | macOS x64 executable [package.json:35]() |
| linux-arm64 | `@alibaba-group/ocr-linux-arm64` | Linux ARM64 executable [package.json:36]() |
| linux-x64 | `@alibaba-group/ocr-linux-x64` | Linux x64 executable [package.json:37]() |
| win32-arm64 | `@alibaba-group/ocr-win32-arm64` | Windows ARM64 executable [package.json:38]() |
| win32-x64 | `@alibaba-group/ocr-win32-x64` | Windows x64 executable [package.json:39]() |

The version of these packages is `"0.0.0"` as a placeholder in `package.json`, synchronized with the main package's version in build and release pipelines [package.json:3-39]().

### Binary Resolution Logic (`resolveNativeBinary`)

When running the `ocr` CLI, the executable binary to run is resolved by `scripts/platform.js` through the function `resolveNativeBinary()`, which performs:

- Checking if a platform-specific package is installed by scanning optional dependencies, resolving its path, and checking the executable binary at `bin/opencodereview` (or `.exe` for Windows) [scripts/platform.js:21-47]().
- Falling back to the legacy monolithic binary under the main package's `bin/` directory upon failure [scripts/platform.js:55-58]().

Sources: [package.json:1-45](), [scripts/platform.js:1-69]()

---

## CLI Proxy and Execution Flow

The CLI starts with the Node.js launcher proxy `bin/ocr.js` which delegates to the resolved native binary. It also manages version update hints and asynchronous background update checks.

Title: "CLI Proxy Execution Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserInvokes["User invokes CLI command: ocr <args>"]
    end

    subgraph "Code Entity Space"
        OCRJS["bin/ocr.js\n(Node.js Entrypoint)"] --> ResolveNative["scripts/platform.js:resolveNativeBinary()"]
        ResolveNative --> CheckPkg["Check optionalDependencies / PLATFORM_PKG"]
        CheckPkg -- "Found" --> NativeBin["Native Binary: npm/<os>-<arch>/bin/opencodereview"]
        CheckPkg -- "Not Found" --> LegacyBin["Fallback: bin/opencodereview"]
        OCRJS --> UpdateScript["scripts/update.js\n(background detached process)"]
        OCRJS --> SpawnBinary["child_process.spawn(binaryPath, process.argv)"]
        SpawnBinary --> GoCore["Go Core executable"]
        GoCore --> ExitStatus["Exit code propagated via launcherExitCode"]
    end

    UserInvokes --> OCRJS
```

Sources: [bin/ocr.js:1-141](), [scripts/platform.js:13-69](), [package.json:5-7]()

---

## CLI Proxy Implementation (`bin/ocr.js`)

`bin/ocr.js` is a Node.js launcher wrapping the platform-specific Go binary, with the following responsibilities:

### Exit Code Handling

- **`launcherExitCode(result)`**: Converts child process results into valid shell exit codes. If the child was terminated by a signal, it returns `128 + signal_number` for correct pipeline semantics; otherwise, it returns the child's exit status or falls back to 1 on error [bin/ocr.js:21-26]().

### Signal Forwarding

- Properly forwards `SIGINT` and `SIGTERM` to the Go binary child process on POSIX platforms [bin/ocr.js:47-51]().
- On Windows, `SIGINT` forwarding is skipped to avoid abrupt process termination, since the Windows console already delivers Ctrl+C to both processes [bin/ocr.js:42-46]().

### Update Hint Display

- On startup, reads an update hint file (`~/.opencodereview/update-available`). If a newer npm version is available, prints a non-fatal upgrade suggestion message to `stderr` [bin/ocr.js:76-87]().

### Background Updater Invocation

- Checks the last update check timestamp and spawns a detached background Node.js process (`scripts/update.js`) that runs separately without blocking CLI startup [bin/ocr.js:89-110]().

Sources: [bin/ocr.js:1-141]()

---

## Installation and Integrity Verification (`scripts/install.js`)

The `postinstall` npm script triggers `scripts/install.js` to ensure the correct binary is downloaded and installed during `npm install` [package.json:16-17]().

### Key Steps in Installation Flow

1. **Platform Detection (`detectPlatform`)**: Maps `process.platform` and `process.arch` to `os` and `arch` identifiers compatible with distribution patterns (`linux`, `darwin`, `windows`, `amd64`, `arm64`) [scripts/install.js:31-62]().
2. **Version Resolution**: Uses pinned `OCR_VERSION` environment variable if set, otherwise falls back to version in `package.json` [scripts/install.js:75-85]().
3. **Download URL Construction**: Substitutes `{version}`, `{os}`, and `{arch}` in the configured `urlPattern` from `package.json` [scripts/install.js:87-93](), [package.json:29-32]().
4. **Binary Download**: Fetches the platform binary to `bin/opencodereview` (or `.exe` on Windows) with HTTP redirection support and HTTPS enforced [scripts/install.js:94-116, 194-196]().
5. **Checksum Verification**: Downloads `sha256sum.txt`, computes SHA256 digest of the binary, compares it against the expected entry matching the current platform, and deletes the binary and throws an error on mismatch [scripts/install.js:146-154, 201-230]().
6. **Permission Fix**: On non-Windows platforms, sets executable bits `0o755` for the binary and proxy JS script [scripts/install.js:178-187, 197-199]().

### Shell and PowerShell Standalone Installers

For users preferring no Node environment, official platform-neutral scripts facilitate direct installation:

- **`install.sh`**: POSIX shell script using `curl`, `awk`, and `shasum`/`sha256sum` utilities. Supports environment overrides like `OCR_INSTALL_DIR` (default `/usr/local/bin`), `OCR_VERSION`, and `OCR_GITHUB_MIRROR` [install.sh:1-118]().
- **`install.ps1`**: PowerShell script for Windows supporting similar overrides (`OCR_INSTALL_DIR`, `OCR_VERSION`, `OCR_GITHUB_MIRROR`) and performs download verification with `Invoke-WebRequest` and `Get-FileHash` [install.ps1:1-158]().

Sources: [scripts/install.js:1-272](), [install.sh:1-118](), [install.ps1:1-158]()

---

## Background Updater (`scripts/update.js`)

The background updater launched asynchronously by `bin/ocr.js` helps keep installed OCR versions current without manual user intervention.

Title: "Background Update and Installation Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRun["User installs or runs ocr"]
    end

    subgraph "Code Entity Space"
        InstallScript["scripts/install.js or install.sh/install.ps1"]
        DetectPlatform["detectPlatform() / Get-OcrArch"]
        ResolveVersion["resolveVersion(pkg)"]
        DownloadBin["downloadBinary() or Invoke-WebRequest"]
        ComputeSha["computeChecksum() / Get-FileHash"]
        CheckSumMatch["Compare SHA256 against sha256sum.txt"]
        CleanupFail["Mismatch -> fs.unlinkSync() & throw error"]
        WriteBin["Checksum match -> write binary with exec perms"]
        LauncherStart["bin/ocr.js startup"]
        SpawnUpdater["Spawn detached: scripts/update.js"]
        LockUpdate["acquireLock() -> update.lock with PID"]
        FetchLatest["fetchLatestVersion() from npm registry"]
        CompareVer["semverGt() new vs installed"]
        UpgradeNpm["npm i -g <package>@<version>"]
        WriteHint["writeHint() ~/.opencodereview/update-available"]

        UserRun --> InstallScript
        InstallScript --> DetectPlatform --> ResolveVersion --> DownloadBin --> ComputeSha --> CheckSumMatch
        CheckSumMatch -- fail --> CleanupFail
        CheckSumMatch -- pass --> WriteBin --> LauncherStart

        LauncherStart --> SpawnUpdater
        SpawnUpdater --> LockUpdate --> FetchLatest --> CompareVer
        CompareVer -- new version --> UpgradeNpm
        UpgradeNpm -- fail --> WriteHint
    end
```

### Update Check Workflow

- **Rate Limiting:** Uses a timestamp file `~/.opencodereview/last-update-check` and an update interval defaulting to 18 minutes (configurable via `OCR_UPDATE_INTERVAL`) [bin/ocr.js:91-93](), [scripts/update.js:25-33]().
- **Locking:** Creates an exclusive lock file `update.lock` in the state directory to ensure one update process runs at a time, recovering stale locks by verifying process IDs [scripts/update.js:35-56]().
- **Version Fetch & Comparison:** Downloads the latest published NPM version from the registry API and compares semver ordering against the installed Go binary version [scripts/update.js:64-75, 77-115, 141-150]().
- **Upgrade Attempt:** Runs `npm i -g <pkg>@<version>` for a global upgrade in a synchronous child process, writing an update hint file `~/.opencodereview/update-available` on failure [scripts/update.js:117-121, 153-165]().

Sources: [scripts/update.js:1-172](), [bin/ocr.js:76-110]()

---

## Release Pipeline and Publishing Scripts

Binary release and NPM publishing is automated using shell scripts under `scripts/publish/`.

### Publish Orchestrator (`publish.sh`)

- **Pre-flight Checks:** Ensures required tools (`go`, `jq`, `npm`, `git`, `shasum`) are present and the git working tree is clean [scripts/publish/publish.sh:65-89]().
- **Version Resolution:** Uses a git tag or environment override to set the release version and derived NPM version [scripts/publish/publish.sh:48-55]().
- **Build & Upload:** Runs `make dist` to cross-compile static binaries, invokes `publish-platform.sh` to publish individual platform packages, and optionally uploads binaries and checksum manifests to a git release repository [scripts/publish/publish.sh:99-183]().

### Platform Package Publishing (`publish-platform.sh`)

- Operates on a manifest array mapping platform directories to dist binary names and target filenames [scripts/publish/publish-platform.sh:24-31]().
- Copies built binaries, patches each platform package's `package.json` with version/scope overrides using `jq`, checks existing versions via `npm view`, and publishes each platform package individually with `npm publish` [scripts/publish/publish-platform.sh:70-111]().

Sources: [scripts/publish/publish.sh:1-287](), [scripts/publish/publish-platform.sh:1-119]()

---

## Summary Table of Key Files

| File | Purpose |
|---|---|
| `package.json` | Main package metadata, entry point, and dependencies [package.json:1-45]() |
| `bin/ocr.js` | Node.js CLI proxy launcher [bin/ocr.js:1-141]() |
| `scripts/platform.js` | Platform package and binary resolution logic [scripts/platform.js:1-69]() |
| `scripts/install.js` | Postinstall binary download and SHA256 verification [scripts/install.js:1-272]() |
| `scripts/update.js` | Background updater checking for newer versions [scripts/update.js:1-172]() |
| `install.sh` | Shell installer script for Unix-like systems [install.sh:1-118]() |
| `install.ps1` | PowerShell installer script for Windows [install.ps1:1-158]() |
| `scripts/publish/publish.sh` | Main release and publish pipeline script [scripts/publish/publish.sh:1-287]() |
| `scripts/publish/publish-platform.sh` | Platform-specific NPM package publish script [scripts/publish/publish-platform.sh:1-119]() |

Sources: [package.json:1-45](), [bin/ocr.js:1-141](), [scripts/platform.js:1-69](), [scripts/install.js:1-272](), [scripts/update.js:1-172](), [install.sh:1-118](), [install.ps1:1-158](), [scripts/publish/publish.sh:1-287](), [scripts/publish/publish-platform.sh:1-119]()

---

# Page: Documentation Website (pages/)

# Documentation Website (pages/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imgs/benchmark-en.png](imgs/benchmark-en.png)
- [imgs/benchmark-ja.png](imgs/benchmark-ja.png)
- [imgs/benchmark-ru.png](imgs/benchmark-ru.png)
- [imgs/benchmark-zh.png](imgs/benchmark-zh.png)
- [imgs/highlights-en.png](imgs/highlights-en.png)
- [imgs/highlights-ja.png](imgs/highlights-ja.png)
- [imgs/highlights-ru.png](imgs/highlights-ru.png)
- [imgs/highlights-zh.png](imgs/highlights-zh.png)
- [pages/README.md](pages/README.md)
- [pages/eslint.config.js](pages/eslint.config.js)
- [pages/index.html](pages/index.html)
- [pages/package.json](pages/package.json)
- [pages/postcss.config.cjs](pages/postcss.config.cjs)
- [pages/public/images/blog/introducing-ocr-blog/demo.png](pages/public/images/blog/introducing-ocr-blog/demo.png)
- [pages/public/og-image.png](pages/public/og-image.png)
- [pages/public/robots.txt](pages/public/robots.txt)
- [pages/src/App.tsx](pages/src/App.tsx)
- [pages/src/components/BenchmarkSection.tsx](pages/src/components/BenchmarkSection.tsx)
- [pages/src/components/FeaturesSection.tsx](pages/src/components/FeaturesSection.tsx)
- [pages/src/components/Footer.tsx](pages/src/components/Footer.tsx)
- [pages/src/components/HeroSection.test.tsx](pages/src/components/HeroSection.test.tsx)
- [pages/src/components/HeroSection.tsx](pages/src/components/HeroSection.tsx)
- [pages/src/components/HighlightsSection.tsx](pages/src/components/HighlightsSection.tsx)
- [pages/src/components/LandingPage.tsx](pages/src/components/LandingPage.tsx)
- [pages/src/components/MarkdownRenderer.test.tsx](pages/src/components/MarkdownRenderer.test.tsx)
- [pages/src/components/MarkdownRenderer.tsx](pages/src/components/MarkdownRenderer.tsx)
- [pages/src/components/Navbar.tsx](pages/src/components/Navbar.tsx)
- [pages/src/components/QuickStartSection.tsx](pages/src/components/QuickStartSection.tsx)
- [pages/src/components/SearchTrigger.tsx](pages/src/components/SearchTrigger.tsx)
- [pages/src/content/blog/en/introducing-ocr-blog.md](pages/src/content/blog/en/introducing-ocr-blog.md)
- [pages/src/content/blog/en/oss-two-month-retrospective.md](pages/src/content/blog/en/oss-two-month-retrospective.md)
- [pages/src/content/blog/index.ts](pages/src/content/blog/index.ts)
- [pages/src/content/blog/ja/introducing-ocr-blog.md](pages/src/content/blog/ja/introducing-ocr-blog.md)
- [pages/src/content/blog/ja/oss-two-month-retrospective.md](pages/src/content/blog/ja/oss-two-month-retrospective.md)
- [pages/src/content/blog/zh/introducing-ocr-blog.md](pages/src/content/blog/zh/introducing-ocr-blog.md)
- [pages/src/content/blog/zh/oss-two-month-retrospective.md](pages/src/content/blog/zh/oss-two-month-retrospective.md)
- [pages/src/content/docs/index.ts](pages/src/content/docs/index.ts)
- [pages/src/content/docs/ko/quickstart.md](pages/src/content/docs/ko/quickstart.md)
- [pages/src/content/docs/ru/integrations/agent-skill.md](pages/src/content/docs/ru/integrations/agent-skill.md)
- [pages/src/content/docs/ru/integrations/claude-code.md](pages/src/content/docs/ru/integrations/claude-code.md)
- [pages/src/hooks/useCommandSearch.ts](pages/src/hooks/useCommandSearch.ts)
- [pages/src/hooks/useCopyToast.ts](pages/src/hooks/useCopyToast.ts)
- [pages/src/i18n/context.tsx](pages/src/i18n/context.tsx)
- [pages/src/i18n/en.ts](pages/src/i18n/en.ts)
- [pages/src/i18n/ja.ts](pages/src/i18n/ja.ts)
- [pages/src/i18n/ko.ts](pages/src/i18n/ko.ts)
- [pages/src/i18n/ru.ts](pages/src/i18n/ru.ts)
- [pages/src/i18n/types.ts](pages/src/i18n/types.ts)
- [pages/src/i18n/zh.ts](pages/src/i18n/zh.ts)
- [pages/src/index.html.test.ts](pages/src/index.html.test.ts)
- [pages/src/pages/BlogPage.tsx](pages/src/pages/BlogPage.tsx)
- [pages/src/pages/DocsPage.tsx](pages/src/pages/DocsPage.tsx)
- [pages/src/pages/FeaturesRoutePage.tsx](pages/src/pages/FeaturesRoutePage.tsx)
- [pages/src/pages/NotFoundPage.test.tsx](pages/src/pages/NotFoundPage.test.tsx)
- [pages/src/styles/docs-markdown.css](pages/src/styles/docs-markdown.css)
- [pages/src/styles/index.css](pages/src/styles/index.css)
- [pages/src/utils/extractHeadings.ts](pages/src/utils/extractHeadings.ts)
- [pages/src/utils/headingId.test.ts](pages/src/utils/headingId.test.ts)
- [pages/src/utils/headingId.ts](pages/src/utils/headingId.ts)
- [pages/tailwind.config.cjs](pages/tailwind.config.cjs)
- [scripts/github-actions/check-translation-sync.js](scripts/github-actions/check-translation-sync.js)
- [scripts/github-actions/check-translation-sync.test.js](scripts/github-actions/check-translation-sync.test.js)

</details>



## Purpose and Scope

The `pages/` directory implements the Open Code Review (OCR) marketing and documentation website as a single-page application (SPA) built with React and webpack. Its core responsibilities include marketing presentation (hero, features, benchmarks, quick start), markdown-based documentation viewing with table of contents and slug-based routing, multi-locale internationalization (i18n), blog post distribution, and optimized client-side navigation.

Sources: [pages/src/App.tsx:1-104](), [pages/src/pages/DocsPage.tsx:1-163]()

---

## Application Routing and SPA Architecture

Application routing is driven by `react-router-dom` inside `pages/src/App.tsx` [pages/src/App.tsx:4-5](). The root component defines top-level routes using `<Routes>` and `<Route>` elements [pages/src/App.tsx:87-97](). Dynamic routing handles documentation slugs (`/docs/:slug`) and blog entries (`/blog/:slug`), while heavy components are lazily loaded via `React.lazy` and webpack chunk names (`webpackChunkName`) to optimize bundle size [pages/src/App.tsx:14-17]().

To prevent jarring visual transitions during chunk loading, `useTransitionedLocation` maintains the previous screen state until the target route's chunk resolves [pages/src/App.tsx:80](). The `ErrorBoundary` component catches runtime errors, presenting a recovery UI via `RouteErrorFallback` [pages/src/App.tsx:26-72](), [pages/src/App.tsx:85]().

Title: "RoutingArchitectureMapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLApp["App Routing Engine"] --> NLFeatures["Landing and Features Routing"]
        NLApp --> NLDocs["Documentation Slug Viewer"]
        NLApp --> NLBlog["Blog Post Reader"]
    end

    subgraph "CodeEntitySpace"
        CEAppTsx["App.tsx"] --> CELandingPage["LandingPage"]
        CEAppTsx --> CEDocsPage["DocsPage"]
        CEAppTsx --> CEBlogPage["BlogPage"]
        CEDocsPage --> CEMarkdownRenderer["MarkdownRenderer.tsx"]
    end

    NLApp -.-> CEAppTsx
    NLFeatures -.-> CELandingPage
    NLDocs -.-> CEDocsPage
    NLBlog -.-> CEBlogPage
```
Sources: [pages/src/App.tsx:74-104](), [pages/src/pages/DocsPage.tsx:139-163]()

---

## Documentation Page (`DocsPage`) and Navigation

The documentation viewer is implemented in `pages/src/pages/DocsPage.tsx` [pages/src/pages/DocsPage.tsx:141-163](). It processes route parameters (`slugParam`), validates them against a predefined set of valid documentation slugs (`DocSlug`), and loads the appropriate localized markdown content via `getDocContent` from `pages/src/content/docs/index.ts` [pages/src/pages/DocsPage.tsx:142-147](), [pages/src/content/docs/index.ts:1-126]().

Key mechanisms in `DocsPage`:
- **Sidebar Tree Management**: Constructs navigation groups and items from `sidebarTree`, tracking expanded state for nested categories [pages/src/pages/DocsPage.tsx:64-99]().
- **Slug Verification**: Validates route parameters at runtime and triggers build-time/dev-time duplicate slug checks [pages/src/pages/DocsPage.tsx:131-139]().
- **Fragment Scrolling**: Coordinates smooth scrolling to heading anchors using `scrollToFragmentWhenReady` across animation frames [pages/src/pages/DocsPage.tsx:32-49]().

Title: "DocumentationContentFlowAndInteraction"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserRequest["User requests doc slug"] --> SidebarTreeNav["sidebarTree Navigation"]
        SidebarTreeNav --> MDDocContent["Markdown Doc Content"]
        URLFragment["URL fragment hash"] --> ScrollHandler["scrollToFragmentWhenReady"]
    end

    subgraph "CodeEntitySpace"
        RouterParams["useParams"] --> DocsPageTsx["DocsPage.tsx"]
        DocsPageTsx --> GetDocContent["getDocContent"]
        GetDocContent --> MarkdownRendererTsx["MarkdownRenderer.tsx"]
        MarkdownRendererTsx --> DOMPurify["DOMPurify.sanitize"]
        MarkdownRendererTsx --> MermaidLib["loadMermaid"]
    end

    UserRequest -.-> RouterParams
    MDDocContent -.-> GetDocContent
    URLFragment -.-> ScrollHandler
```
Sources: [pages/src/pages/DocsPage.tsx:51-164](), [pages/src/content/docs/index.ts:1-196](), [pages/src/components/MarkdownRenderer.tsx:1-152]()

---

## `MarkdownRenderer` and Client-Side Mermaid Rendering

Markdown transformation is encapsulated in `pages/src/components/MarkdownRenderer.tsx` [pages/src/components/MarkdownRenderer.tsx:67-98](). It converts raw markdown strings into safe HTML using the `marked` library, sanitizes output via `DOMPurify`, and executes post-processing effects:
- Injects clipboard copy buttons into all `<pre><code>` blocks (excluding Mermaid blocks) [pages/src/components/MarkdownRenderer.tsx:106-121]().
- Lazily loads and renders Mermaid diagrams within `code.language-mermaid` blocks as sanitized SVGs using `loadMermaid` [pages/src/components/MarkdownRenderer.tsx:17-56](), [pages/src/components/MarkdownRenderer.tsx:124-150]().

Title: "MarkdownRendererDataFlow"
```mermaid
flowchart TD
    MarkdownString["Raw Markdown String"] --> MarkedParsing["marked.parse"]
    MarkedParsing --> HTMLContent["Raw HTML Output"]
    HTMLContent --> DOMPurifySanitize["DOMPurify.sanitize"]
    DOMPurifySanitize --> RenderedHTML["Safe HTML inserted"]
    RenderedHTML --> EffectHook["useEffect post-processing"]
    EffectHook --> CodeBlocks["Find pre code blocks"]
    CodeBlocks --> CopyButtons["Inject copy buttons"]
    EffectHook --> MermaidBlocks["Find language-mermaid blocks"]
    MermaidBlocks --> MermaidLibLoad["Load mermaid library"]
    MermaidLibLoad --> RenderSVG["mermaid.render"]
    RenderSVG --> ReplacePreWithSVG["Replace pre with SVG"]
```
Sources: [pages/src/components/MarkdownRenderer.tsx:1-152]()

---

## Internationalization (i18n) and Dictionaries

The i18n subsystem provides multi-language translations across English (`en.ts`), Chinese (`zh.ts`), Japanese (`ja.ts`), Russian (`ru.ts`), and Korean (`ko.ts`).
- Translation dictionaries implement the `TranslationKeys` type interface mapping key identifiers to localized strings [pages/src/i18n/zh.ts:4-6](), [pages/src/i18n/en.ts:4-4](), [pages/src/i18n/ja.ts:4-6]().
- The `useTranslation` hook exposes active language states and translation lookup functions to React components.
- CSS adjustments handle locale-specific layout properties, such as `word-break: keep-all` for Korean text rendering [pages/src/styles/index.css:39-42]().

Sources: [pages/src/i18n/en.ts:1-124](), [pages/src/i18n/zh.ts:1-170](), [pages/src/i18n/ja.ts:1-156](), [pages/src/i18n/ru.ts:1-120](), [pages/src/styles/index.css:39-42]()

---

## Landing Sections and Feature Components

The marketing homepage aggregates modular React components representing distinct narrative sections:
- **HeroSection**: Renders the value proposition, terminal mockups with colored syntax output [pages/src/components/HeroSection.tsx:31-127](), and multi-channel installation dropdowns [pages/src/components/HeroSection.tsx:137-147]() with clipboard copying logic [pages/src/components/HeroSection.tsx:183-191]().
- **BenchmarkSection**: Displays interactive comparative benchmarking tables with sortable metrics (`f1`, `precision`, `recall`) [pages/src/components/BenchmarkSection.tsx:39-85]() and medal rankings.

Sources: [pages/src/components/HeroSection.tsx:1-191](), [pages/src/components/BenchmarkSection.tsx:1-86]()

---

## Blog Content Management

Blog posts are managed similarly to documentation markdown files, aggregated via `pages/src/content/blog/index.ts` and rendered using slug-based routing (`/blog/:slug`) handled in `pages/src/pages/BlogPage.tsx` [pages/src/App.tsx:94-95](). They support multi-locale markdown rendering and chronological listing.

Sources: [pages/src/App.tsx:94-95](), [pages/src/content/blog/index.ts:1-1]()

---

## HTML Shell, Critical CSS, and Build/Deployment Configuration

The application entry point is defined in `pages/index.html`, which includes critical inlined CSS for initial paint stability (`#root:empty::after` boot indicators) and asynchronous font loading [pages/index.html:30-73](). Packaging, linting, type-checking, and static deployment workflows orchestrate building and deployment to GitHub Pages (`deploy-pages`).

Sources: [pages/index.html:1-78](), [pages/package.json]()

---

## Summary Table

| Feature / Subsystem | Code Location / Files | Role & Implementation Summary |
|---|---|---|
| **App Routing** | `pages/src/App.tsx` | SPA route declarations, lazy loading, and error boundaries. |
| **Docs Viewer** | `pages/src/pages/DocsPage.tsx` | Markdown navigation, TOC extraction, and slug routing. |
| **Markdown Renderer** | `pages/src/components/MarkdownRenderer.tsx` | `marked` parsing, `DOMPurify` sanitization, Mermaid rendering. |
| **i18n Dictionaries** | `pages/src/i18n/` | Multi-locale translation strings and context providers. |
| **HTML Shell** | `pages/index.html` | Critical paint CSS, boot loaders, and metadata. |

Sources: [pages/src/App.tsx:1-104](), [pages/src/pages/DocsPage.tsx:1-163](), [pages/src/components/MarkdownRenderer.tsx:1-152](), [pages/src/content/docs/index.ts:1-196](), [pages/index.html:1-78]()

---

# Page: Observability and Telemetry

# Observability and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/config/toolsconfig/toolsconfig_test.go](internal/config/toolsconfig/toolsconfig_test.go)
- [internal/model/model_test.go](internal/model/model_test.go)
- [internal/model/preview.go](internal/model/preview.go)
- [internal/stdout/stdout_test.go](internal/stdout/stdout_test.go)
- [internal/telemetry/config_test.go](internal/telemetry/config_test.go)
- [internal/telemetry/events.go](internal/telemetry/events.go)
- [internal/telemetry/events_test.go](internal/telemetry/events_test.go)
- [internal/telemetry/metrics_test.go](internal/telemetry/metrics_test.go)
- [internal/telemetry/provider_test.go](internal/telemetry/provider_test.go)
- [internal/telemetry/shutdown_test.go](internal/telemetry/shutdown_test.go)
- [internal/telemetry/span_test.go](internal/telemetry/span_test.go)

</details>



Open Code Review (OCR) implements a robust observability stack built on **OpenTelemetry (OTel)** alongside structured CLI output rendering and telemetry reporting. This section provides an overview of how OCR tracks review execution, aggregates metrics, and reports progress [internal/telemetry/events_test.go:26-48]().

The telemetry system is designed to be opt-in and lightweight when disabled—minimizing overhead during normal runs. When enabled, it supports both local console exporters for debugging and remote OTLP exporters for centralized telemetry systems [internal/telemetry/provider_test.go:134-169]().

### Telemetry Architecture and Flow

OCR’s telemetry package (`internal/telemetry`) acts as a bridge between high-level review operations and OpenTelemetry’s tracing and metrics providers [internal/telemetry/events.go:23-50](). The core operations include starting/ending spans for pipeline phases, tools, and LLM calls, recording metrics on durations/counts, and emitting telemetry data to configured exporters [internal/telemetry/span_test.go:43-177]().

Title: "Telemetry Architecture and Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        RSession["ReviewSession"]
        ToolExec["ToolExecution"]
        LLMUsage["LLMUsage"]
        TraceProp["TracePropagation"]
    end

    subgraph "Code Entity Space (internal/telemetry)"
        StartSpan["StartSpan() / EndSpan()"]
        StartToolSpan["StartToolSpan()"]
        RecordLLMResult["RecordLLMResult()"]
        InitShutdown["Init()"]
        ContextWithTraceParent["ContextWithTraceParentFromEnv()"]
        AnyToAttr["AnyToAttr()"]
    end

    subgraph "OTel SDK & Export"
        TracerProvider["tracerProvider"]
        MeterProvider["meterProvider"]
        Exporter["OTLP or Console Exporter"]
    end

    RSession --> StartSpan
    ToolExec --> StartToolSpan
    LLMUsage --> RecordLLMResult
    TraceProp --> ContextWithTraceParent

    StartSpan & StartToolSpan & RecordLLMResult & ContextWithTraceParent & AnyToAttr --> TracerProvider & MeterProvider
    InitShutdown --> TracerProvider & MeterProvider
    TracerProvider & MeterProvider --> Exporter
```
Sources: [internal/telemetry/events.go:23-50](), [internal/telemetry/span_test.go:43-177](), [internal/telemetry/provider_test.go:134-169]()

---

## 8.1 Telemetry Configuration and Providers

Telemetry initialization is controlled by the `Init` function in the telemetry package. Initialization occurs once per run and allocates global tracer and meter providers, configured either via persistent OCR configuration files or environment variables [internal/telemetry/provider_test.go:134-169]().

Console versus OTLP exporters, graceful shutdown handlers, and endpoint parsing ensure flexible connectivity with gRPC or HTTP endpoints [internal/telemetry/events_test.go:26-48]().

For detailed configuration keys, environment variable usage, and lifecycle management, see [Telemetry Configuration and Providers](#8.1).  
Sources: [internal/telemetry/events_test.go:26-48](), [internal/telemetry/provider_test.go:134-169]()

---

## 8.2 Spans, Metrics, and Events

OCR structures telemetry into distributed traces and quantitative metrics [internal/telemetry/events.go:23-64]().

Primary span APIs (`StartSpan`, `EndSpan`, `StartToolSpan`, `StartLLMSpan`) and metric recording helpers track operations across agent loops [internal/telemetry/span_test.go:43-177](). Attributes are safely mapped using helper functions like `AnyToAttr` [internal/telemetry/span_test.go:19-41]().

Title: "LLM Usage Tracking Sequence"
```mermaid
sequenceDiagram
    participant Runner as "llmloop.Runner"
    participant Telemetry as "telemetry.StartLLMSpan"
    participant Usage as "llm.resolveUsage"
    participant Recorder as "telemetry.RecordLLMResult"

    Runner->>Telemetry: Start span for model
    Note over Runner: Execute LLM API Call
    Runner->>Usage: resolveUsage(rawResponse)
    Usage-->>Runner: UsageInfo (tokens, cache)
    Runner->>Recorder: RecordLLMResult(duration, totalTokens, err)
    Recorder->>Recorder: SetAttr llm.total_tokens
```
Sources: [internal/telemetry/span_test.go:148-177](), [internal/telemetry/events.go:23-64]()

For technical details on span naming, structure, and metrics, see [Spans, Metrics, and Events](#8.2).  
Sources: [internal/telemetry/events.go:23-64](), [internal/telemetry/span_test.go:43-177]()

---

## 8.3 CLI Output Formats and Retry Reporting

OCR provides user-facing terminal output and stream management via the `stdout` package [internal/stdout/stdout_test.go:13-72]().

ANSI color handling, text/JSON/SARIF renderers, lazy file writers, and quiet progress streams coordinate terminal presentation [internal/stdout/stdout_test.go:20-34](). Additionally, retry reporting handles robust execution bounds.

Title: "CLI Output and Stream Routing"
```mermaid
graph TD
    subgraph "Natural Language Space"
        TerminalOutput["TerminalOutput"]
        QuietStream["QuietProgressStream"]
        StreamSwap["StreamInterception"]
    end

    subgraph "Code Entity Space (internal/stdout)"
        DefaultWriter["Writer()"]
        QuietFunc["Quiet()"]
        SwapFunc["Swap()"]
    end

    subgraph "Target Streams"
        StdoutTarget["os.Stdout"]
        DiscardTarget["io.Discard"]
        BufferTarget["bytes.Buffer"]
    end

    TerminalOutput --> DefaultWriter
    QuietStream --> QuietFunc
    StreamSwap --> SwapFunc

    DefaultWriter --> StdoutTarget
    QuietFunc --> DiscardTarget
    SwapFunc --> BufferTarget
```
Sources: [internal/stdout/stdout_test.go:13-72]()

### Output and Stream Control Fields

| Field / Function     | Description                                  | Code Reference                             |
|----------------------|----------------------------------------------|--------------------------------------------|
| `Writer()`           | Returns the current stdout writer            | [internal/stdout/stdout_test.go:13-18]()   |
| `Quiet()`            | Replaces stdout with `io.Discard` temporarily| [internal/stdout/stdout_test.go:20-34]()   |
| `Swap()`             | Swaps stdout with replacement stream         | [internal/stdout/stdout_test.go:36-52]()   |

Sources: [internal/stdout/stdout_test.go:13-72]()

For comprehensive details on formats, ANSI colorization, lazy writer patterns, and retry collector behavior, see [CLI Output Formats and Retry Reporting](#8.3).
Sources: [internal/stdout/stdout_test.go:13-72]()

---

For detailed usage, configuration, and API references, explore the child pages:
- [Telemetry Configuration and Providers](#8.1)
- [Spans, Metrics, and Events](#8.2)
- [CLI Output Formats and Retry Reporting](#8.3)

Sources:  
- [internal/telemetry/events_test.go:26-48]()
- [internal/telemetry/events.go:23-64]()
- [internal/telemetry/span_test.go:19-177]()
- [internal/telemetry/provider_test.go:134-169]()
- [internal/stdout/stdout_test.go:13-72]()

---

# Page: Telemetry Configuration and Providers

# Telemetry Configuration and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/diff/crlf_test.go](internal/diff/crlf_test.go)
- [internal/diff/hunk.go](internal/diff/hunk.go)
- [internal/llm/usage_resolver.go](internal/llm/usage_resolver.go)
- [internal/llm/usage_resolver_test.go](internal/llm/usage_resolver_test.go)
- [internal/stdout/stdout.go](internal/stdout/stdout.go)
- [internal/telemetry/exporter.go](internal/telemetry/exporter.go)
- [internal/telemetry/exporter_test.go](internal/telemetry/exporter_test.go)
- [internal/telemetry/metrics.go](internal/telemetry/metrics.go)
- [internal/telemetry/provider.go](internal/telemetry/provider.go)
- [internal/telemetry/span.go](internal/telemetry/span.go)
- [pages/src/content/docs/en/telemetry.md](pages/src/content/docs/en/telemetry.md)
- [pages/src/content/docs/ja/telemetry.md](pages/src/content/docs/ja/telemetry.md)
- [pages/src/content/docs/ko/telemetry.md](pages/src/content/docs/ko/telemetry.md)
- [pages/src/content/docs/ru/telemetry.md](pages/src/content/docs/ru/telemetry.md)
- [pages/src/content/docs/zh/telemetry.md](pages/src/content/docs/zh/telemetry.md)

</details>



Open Code Review (OCR) integrates deeply with **OpenTelemetry** (OTel) to capture structured telemetry data, including spans, metrics, and events during code review executions. This subsystem provides visibility into agent performance, token consumption, model latencies, tool execution behaviors, and failure modes.

## Purpose and Scope

This page covers the architectural design and implementation of OCR's telemetry configuration layer, OpenTelemetry provider initialization (`tracerProvider` and `meterProvider`), exporter selection (`console` vs `OTLP`), endpoint parsing logic, signal URL construction, and the graceful shutdown lifecycle.

Sources: [pages/src/content/docs/en/telemetry.md:7-10](), [internal/telemetry/exporter.go:86-165]()

## Configuration Resolution and Precedence

OCR evaluates telemetry configuration using a layered precedence model:

1. **Environment Variables**: Highest precedence. Keys include `OCR_ENABLE_TELEMETRY`, `OTEL_EXPORTER_OTLP_ENDPOINT`, `OTEL_EXPORTER_OTLP_PROTOCOL`, and `OTEL_SERVICE_NAME` [pages/src/content/docs/en/telemetry.md:60-68]().
2. **Persistent JSON Config**: User configuration files (`~/.opencodereview/config.json`) specify a `telemetry` JSON object containing keys such as `enabled`, `exporter`, `otlp_endpoint`, and `content_logging` [pages/src/content/docs/en/telemetry.md:47-57]().
3. **Defaults**: Telemetry defaults to disabled (`enabled=false`) unless explicitly opted in [pages/src/content/docs/en/telemetry.md:14]().

| Configuration Parameter | Environment Variable | Description |
|-------------------------|---------------------|-------------|
| `enabled` | `OCR_ENABLE_TELEMETRY=1` | Master flag activating or deactivating telemetry export [pages/src/content/docs/en/telemetry.md:62]() |
| `exporter` | Derived from config/env | Exporter target: `"console"` for stdout formatting or `"otlp"` for collectors [pages/src/content/docs/en/telemetry.md:28-31]() |
| `otlp_endpoint` | `OTEL_EXPORTER_OTLP_ENDPOINT` | OTLP collector destination address (`host:port` or URL with scheme) [pages/src/content/docs/en/telemetry.md:63]() |
| `otlp_protocol` | `OTEL_EXPORTER_OTLP_PROTOCOL` | Transport protocol: `"grpc"` (default), `"http/protobuf"`, or `"http/json"` [pages/src/content/docs/en/telemetry.md:64-66]() |
| `content_logging` | `OCR_CONTENT_LOGGING=1` | Reserved flag (currently a no-op) governing prompt and response payload inspection [pages/src/content/docs/en/telemetry.md:67]() |

Sources: [pages/src/content/docs/en/telemetry.md:33-68]()

## Initialization and Provider Selection

The telemetry subsystem reads effective configuration values and initializes global OpenTelemetry providers (`tracerProvider` and `meterProvider`) [internal/telemetry/exporter.go:86-165]().

### Telemetry Provider Initialization Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserEnv["UserEnvironmentVariables"] --> ParseCfg["LoadConfigAndParse"]
        ParseCfg --> CheckEnabled["IsTelemetryEnabled"]
    end

    subgraph "CodeEntitySpace"
        CheckEnabled -- "No" --> Exit["ReturnFalse"]
        CheckEnabled -- "Yes" --> Init["InitCtx"]
        Init --> ExporterCheck{"cfg.Exporter == otlp"}

        ExporterCheck -- "Yes" --> InitOTLP["internal/telemetry.initOTLPProviders"]
        ExporterCheck -- "No" --> InitConsole["internal/telemetry.initConsoleProviders"]

        InitOTLP --> ProtocolRoute{"cfg.OTLPProtocol"}
        ProtocolRoute -- "http/protobuf / http/json" --> InitHTTP["internal/telemetry.initOTLPHTTPProviders"]
        ProtocolRoute -- "grpc / default" --> InitGRPC["internal/telemetry.initOTLPGRPCProviders"]

        InitGRPC --> TraceGRPC["otlptracegrpc.New"]
        InitGRPC --> MetricGRPC["otlpmetricgrpc.New"]

        InitHTTP --> TraceHTTP["otlptracehttp.New"]
        InitHTTP --> MetricHTTP["otlpmetrichttp.New"]

        InitConsole --> TraceStdout["internal/telemetry.newStdoutTraceExporter"]
        InitConsole --> MetricStdout["internal/telemetry.newStdoutMetricExporter"]

        TraceStdout --> SDKTrace["sdktrace.NewTracerProvider"]
        MetricStdout --> SDKMetric["sdkmetric.NewMeterProvider"]
    end
```
*Figure 1: Telemetry initialization flow bridging natural language configuration requirements to concrete OTel SDK provider functions.*

Sources: [internal/telemetry/exporter.go:86-165]()

### Exporter Implementation Details

- **Console Exporter**:  
  - Instantiated via `newStdoutTraceExporter()` and `newStdoutMetricExporter()` [internal/telemetry/exporter.go:25-32]().  
  - Pretty-prints spans and metrics to stdout for local debugging [pages/src/content/docs/en/telemetry.md:30]().

- **OTLP Exporter**:  
  - `initOTLPProviders` routes between gRPC and HTTP clients based on `cfg.OTLPProtocol` [internal/telemetry/exporter.go:86-96]().  
  - Unsupported or unknown protocols log a warning to stderr and fall back to gRPC [internal/telemetry/exporter.go:92-95]().  
  - Endpoint parsing is handled by `parseOTLPEndpoint`, which strips `http://` or `https://` schemes, trims trailing slashes, and decides TLS requirements (plaintext vs secure) [internal/telemetry/exporter.go:41-50](). Bare `host:port` endpoints default to TLS [pages/src/content/docs/en/telemetry.md:76-78]().

- **Signal URL Construction**:  
  - For HTTP OTLP exporters, base URLs (e.g., `http://collector:3000/api/public/otel`) are appended with signal-specific paths like `/v1/traces` via `otlpSignalURL` [internal/telemetry/exporter.go:69-83]().

Sources: [internal/telemetry/exporter.go:1-210]()

## Global State and Graceful Shutdown

The telemetry package manages global variables to hold provider references and cleanup handles:

- `tracerProvider` (`sdktrace.TracerProvider`): Global tracer provider instance [internal/telemetry/exporter.go:116]().
- `meterProvider` (`sdkmetric.MeterProvider`): Global meter provider instance [internal/telemetry/exporter.go:133]().
- `shutdownFuncs` (`[]func(context.Context) error`): Registered cleanup functions accumulated during provider initialization [internal/telemetry/exporter.go:117]().

### Graceful Shutdown Lifecycle

During application termination, buffered spans and metrics must be flushed and connections closed cleanly:

- `Shutdown(ctx)` iterates over all registered functions in `shutdownFuncs`, executing them sequentially [internal/telemetry/exporter.go:1-210]().
- Any error encountered during shutdown is captured and returned.

Sources: [internal/telemetry/exporter.go:1-210]()

## Instrumentation API and Token Usage Resolution

Spans, metrics, and events are emitted via helper methods defined in the telemetry package [pages/src/content/docs/en/telemetry.md:16-24](). LLM token usage metrics are extracted from disparate API response payloads using `resolveUsage(raw []byte)` [internal/llm/usage_resolver.go:76-115]().

### Telemetry Data Flow Architecture

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ReviewExec["ReviewExecutionPipeline"] --> RecordTelemetry["RecordTelemetryAndMetrics"]
    end

    subgraph "CodeEntitySpace"
        RecordTelemetry --> StartSpan["internal/telemetry.StartSpan"]
        RecordTelemetry --> RecordReq["internal/telemetry.RecordLLMRequest"]
        RecordTelemetry --> RecordTool["internal/telemetry.RecordToolCall"]

        StartSpan --> TracerInstance["tracerProvider"]
        RecordReq --> MeterInstance["meterProvider"]
        RecordTool --> MeterInstance

        RecordReq --> ResolveUsage["internal/llm.resolveUsage"]
        ResolveUsage --> Probe["internal/llm.probePathIndex"]
    end
```
*Figure 2: Data flow architecture from high-level review execution events down to metric/tracer provider instrumentation and response token usage resolution.*

Sources: [internal/telemetry/metrics.go:77-145](), [internal/telemetry/span.go:25-130](), [internal/llm/usage_resolver.go:76-152]()

---

# Summary

- Telemetry is disabled by default; activate using `OCR_ENABLE_TELEMETRY=1` or persistent configuration [pages/src/content/docs/en/telemetry.md:14]().
- Exporters support `console` for local debugging and `otlp` for collectors via gRPC or HTTP [pages/src/content/docs/en/telemetry.md:28-31]().
- OTLP endpoint parsing handles protocol schemes, base paths, and TLS security defaults [internal/telemetry/exporter.go:41-83]().
- Provider initialization registers cleanup hooks for graceful flushing upon shutdown [internal/telemetry/exporter.go:117]().
- Instrumentation APIs record structured spans, metrics, and events while avoiding prompt content logging [pages/src/content/docs/en/telemetry.md:151-159]().

---

### References and Sources

- Configuration overview: [pages/src/content/docs/en/telemetry.md:1-178]()
- Exporter initialization and protocol routing: [internal/telemetry/exporter.go:1-165]()
- Metrics instrumentation: [internal/telemetry/metrics.go:1-145]()
- LLM token usage resolution: [internal/llm/usage_resolver.go:1-152]()

---

# Page: Spans, Metrics, and Events

# Spans, Metrics, and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/config/toolsconfig/toolsconfig_test.go](internal/config/toolsconfig/toolsconfig_test.go)
- [internal/diff/crlf_test.go](internal/diff/crlf_test.go)
- [internal/diff/hunk.go](internal/diff/hunk.go)
- [internal/llm/usage_resolver.go](internal/llm/usage_resolver.go)
- [internal/llm/usage_resolver_test.go](internal/llm/usage_resolver_test.go)
- [internal/model/model_test.go](internal/model/model_test.go)
- [internal/model/preview.go](internal/model/preview.go)
- [internal/stdout/stdout.go](internal/stdout/stdout.go)
- [internal/stdout/stdout_test.go](internal/stdout/stdout_test.go)
- [internal/telemetry/config_test.go](internal/telemetry/config_test.go)
- [internal/telemetry/events.go](internal/telemetry/events.go)
- [internal/telemetry/events_test.go](internal/telemetry/events_test.go)
- [internal/telemetry/exporter.go](internal/telemetry/exporter.go)
- [internal/telemetry/exporter_test.go](internal/telemetry/exporter_test.go)
- [internal/telemetry/metrics.go](internal/telemetry/metrics.go)
- [internal/telemetry/metrics_test.go](internal/telemetry/metrics_test.go)
- [internal/telemetry/provider.go](internal/telemetry/provider.go)
- [internal/telemetry/provider_test.go](internal/telemetry/provider_test.go)
- [internal/telemetry/shutdown_test.go](internal/telemetry/shutdown_test.go)
- [internal/telemetry/span.go](internal/telemetry/span.go)
- [internal/telemetry/span_test.go](internal/telemetry/span_test.go)

</details>



This section provides an in-depth technical overview of the observability and telemetry instrumentation in Open Code Review (OCR). It covers how OCR leverages OpenTelemetry (OTel) concepts such as spans, metrics, and events to track execution lifecycles, measure usage statistics, and record structured logs related to review sessions, tool invocations, and LLM requests [internal/telemetry/span_test.go:43-101]().

Sources: [internal/telemetry/span_test.go:43-101]()

## Span Management

Spans represent units of work within a distributed trace and provide timing and error information. OCR uses spans extensively to measure phases in the code review process as well as discrete tool and LLM operations.

### StartSpan and EndSpan

- **`StartSpan`** is the primary entry point to create spans [internal/telemetry/events.go:23-31](). It takes a `context.Context`, a span name, and optional tracing options. If telemetry is disabled (checked via `IsEnabled()`), it returns the original context and a no-op span, thus avoiding unnecessary overhead [internal/telemetry/events.go:24-28]().

- **`EndSpan`** ends a span and, if an error is provided, marks the span’s status as error and records the error details before ending it [internal/telemetry/events.go:39-50](). This ensures error conditions are captured in telemetry.

Sources: [internal/telemetry/events.go:23-50]()

### Tool and LLM Instrumentation

- **`StartToolSpan`** specifically creates spans for tool executions with standard attributes [internal/telemetry/span_test.go:91-102](). Tool calls are a critical part of OCR’s LLM loop. These spans are named with a `"tool.execute."` prefix plus the tool name.

- **`RecordToolResult`** annotates the tool span with the duration, success status, and any error encountered during execution [internal/telemetry/span_test.go:129-147]().

- Similarly, **`StartLLMSpan`** and **`RecordLLMResult`** manage spans that track interactions with LLM providers, recording latency and token consumption [internal/telemetry/span_test.go:148-177]().

Sources: [internal/telemetry/span_test.go:91-177]()

### Span Lifecycle Data Flow

The following sequence diagram illustrates the lifecycle of a tool execution span in the telemetry package, bridging runtime execution and the OpenTelemetry SDK:

```mermaid
sequenceDiagram
    participant Runner as "llmloop.Runner"
    participant Telemetry as "internal/telemetry"
    participant OTelSDK as "OpenTelemetrySDK"

    Runner->>Telemetry: "StartToolSpan(ctx, toolName)"
    Telemetry->>OTelSDK: "Tracer.Start(\"tool.execute.\" + toolName)"
    OTelSDK-->>Telemetry: "SpanContext"
    Telemetry-->>Runner: "ctx, Span"

    Note over Runner: "Tool execution work"

    Runner->>Telemetry: "RecordToolResult(span, toolName, durationMs, err)"
    Telemetry->>OTelSDK: "Span.SetAttributes(tool.status, tool.duration_ms)"

    Runner->>Telemetry: "EndSpan(span, err)"
    Telemetry->>OTelSDK: "Span.SetStatus(codes.Error, err.Error())"
    Telemetry->>OTelSDK: "Span.RecordError(err)"
    Telemetry->>OTelSDK: "Span.End()"
```

Sources: [internal/telemetry/span_test.go:91-177]()

## Metrics Collection

OCR collects quantitative metrics during review sessions, such as counts and durations, using OTel’s metrics API. Metrics are lazily initialized on first use via `ensureMetrics()` to optimize startup time [internal/telemetry/metrics.go:32-71]().

### Key Metrics and Recording Functions

The telemetry package provides enumerated functions to record key metrics:

| Metric                   | Recording Function          | Description                                          |
|--------------------------|----------------------------|------------------------------------------------------|
| Review Duration          | `RecordReviewDuration(ctx, dur)`       | Total elapsed time for a review session [internal/telemetry/metrics.go:77-85](). |
| Files Reviewed           | `RecordFilesReviewed(ctx, count)`      | Count of files processed during the session [internal/telemetry/metrics.go:87-95](). |
| Comments Generated       | `RecordCommentsGenerated(ctx, count)`  | Number of review comments produced [internal/telemetry/metrics.go:97-105](). |
| LLM Requests             | `RecordLLMRequest(ctx, model, dur, totalTokens, status)` | Details about each LLM invocation including model name, latency, token count, and result status [internal/telemetry/metrics.go:107-125](). |
| Tool Calls               | `RecordToolCall(ctx, name, dur, ok)`         | Tracks each tool call's execution time and success/failure status [internal/telemetry/metrics.go:127-145](). |

These metric functions are no-ops when telemetry is disabled, ensuring zero runtime cost without configuration [internal/telemetry/metrics.go:78-80]().

Sources: [internal/telemetry/metrics.go:32-145]()

## Events and Error Events

Events in OCR provide discrete telemetry points, modeled as immediate, self-terminating spans or error records.

### Structured Event Types

- **`Event(ctx, name, attrs...)`** emits a basic event with arbitrary key-value attributes as an immediate span [internal/telemetry/events.go:23-31]().
- **`Eventf(ctx, name, msg, attrs...)`** is similar but includes a formatted string message attribute [internal/telemetry/events.go:34-36]().
- **`ErrorEvent(ctx, name, err, extraAttrs...)`** emits an error event storing error details as attributes, and sets the span’s status to error [internal/telemetry/events.go:39-50]().
- **`PhaseEvent(ctx, phase, filePath, dur, err)`** logs completion of review phases (such as scan or main) with timing and optional errors [internal/telemetry/events.go:53-64]().

Sources: [internal/telemetry/events.go:23-64]()

### Console Output for Telemetry Events

For real-time visibility and post-run summaries, OCR also logs human-readable telemetry output via the `stdout` package [internal/stdout/stdout.go:12-22]().

- **`PrintTraceSummary`** prints a single-line summary with files reviewed, comments generated, token counts (including cache token usage), duration elapsed, and optionally the session ID [internal/telemetry/events.go:86-102]().
- **`PrintToolCallStarted`** shows when a tool call begins, with an argument summary if available [internal/telemetry/events.go:107-114]().
- **`PrintToolCallFinished`** outputs tool successful completion including elapsed time [internal/telemetry/events.go:118-120]().
- **`PrintToolCallError`** displays error messages to standard error with tool call failure reasons [internal/telemetry/events.go:124-126]().

Sources: [internal/telemetry/events.go:86-126](), [internal/stdout/stdout.go:12-22]()

### Bridge Diagram: Console Output to Code Entities

The following diagram bridges the Natural Language Space (console output streams) to the Code Entity Space (`internal/telemetry` functions):

```mermaid
graph LR
    subgraph NaturalLanguageSpaceConsoleOutput
        SummaryOutput[""[ocr] Summary: 5 file(s) reviewed...""]
        ToolStartLog[""[ocr] ▶ file_read \"main.go\"""]
        ToolErrorLog[""[ocr] ✘ file_read failed: permission denied""]
    end

    subgraph CodeEntitySpaceInternalTelemetry
        PrintSummary["PrintTraceSummary(TraceSummary)"]
        PrintToolStart["PrintToolCallStarted(toolName, args)"]
        PrintToolFinish["PrintToolCallFinished(toolName, dur)"]
        PrintToolError["PrintToolCallError(toolName, err)"]
    end

    PrintSummary --> SummaryOutput
    PrintToolStart --> ToolStartLog
    PrintToolFinish --> ToolStartLog
    PrintToolError --> ToolErrorLog
```

Sources: [internal/telemetry/events.go:86-126](), [internal/stdout/stdout.go:12-22]()

## Utility Functions

### AnyToAttr

Converting Go native types to OpenTelemetry attribute types is handled by `AnyToAttr` [internal/telemetry/span_test.go:19-41](). This allows generic telemetry recording without losing type information.

Supported type mappings:

| Go Type    | OTel Attribute Type         |
|------------|-----------------------------|
| `string`   | `attribute.String` [internal/telemetry/span_test.go:26-26]() |
| `int`      | `attribute.Int64` [internal/telemetry/span_test.go:27-27]()  |
| `int64`    | `attribute.Int64` [internal/telemetry/span_test.go:28-28]()  |
| `bool`     | `attribute.Bool` [internal/telemetry/span_test.go:29-29]()   |
| `float64`  | `attribute.Float64` [internal/telemetry/span_test.go:30-30]() |
| other      | `attribute.String` (via `fmt.Sprintf("%v", v)`) [internal/telemetry/span_test.go:31-31]() |

Tests validate behavior across common types and fallback to string representations for unknown types [internal/telemetry/span_test.go:19-41]().

Sources: [internal/telemetry/span_test.go:19-41]()

### summarizeArgs

For console logging of tool calls, `summarizeArgs` extracts concise summaries from tool argument maps to show essential info [internal/telemetry/events.go:130-149]().

- If argument contains `"path"` key, returns the quoted file path [internal/telemetry/events.go:135-136]().
- Else if contains keys `"search"`, `"query"`, or `"pattern"`, returns the quoted search string [internal/telemetry/events.go:137-138]().
- Otherwise, concatenates short `key=value` pairs with string length ≤ 50 [internal/telemetry/events.go:140-143]().
- If no suitable field found, returns an empty string [internal/telemetry/events.go:145-148]().

Sources: [internal/telemetry/events.go:130-149]()

### Trace Context Propagation

OCR supports joining distributed traces via the W3C `TRACEPARENT` header propagated through the environment variable `TRACEPARENT` [internal/telemetry/span_test.go:183-207](). When enabled, `ContextWithTraceParentFromEnv` extracts the trace context for downstream span creation, ensuring correlation with CI or upstream systems [internal/telemetry/span_test.go:183-207]().

Sources: [internal/telemetry/span_test.go:183-207]()

### Bridge Diagram: Environment Trace Context to Code Propagation

The bridge between telemetry configuration contexts and downstream context extraction from the natural language environment is depicted below:

```mermaid
graph TD
    subgraph NaturalLanguageSpaceEnvironment
        EnvVar["TRACEPARENT environment variable"]
    end

    subgraph CodeEntitySpaceInternalTelemetry
        ExtractFunc["ContextWithTraceParentFromEnv(ctx)"]
        Propagator["propagation.TraceContext"]
        SpanStart["StartSpan(ctx, name)"]
    end

    EnvVar -->|"Read via os.Getenv"| ExtractFunc
    ExtractFunc -->|"Uses"| Propagator
    Propagator -->|"Extracts SpanContext"| SpanStart
```

Sources: [internal/telemetry/span_test.go:183-207]()

---

# Page: CLI Output Formats and Retry Reporting

# CLI Output Formats and Retry Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/opencodereview/budget_output_test.go](cmd/opencodereview/budget_output_test.go)
- [cmd/opencodereview/color.go](cmd/opencodereview/color.go)
- [cmd/opencodereview/color_test.go](cmd/opencodereview/color_test.go)
- [cmd/opencodereview/emit_run_result_test.go](cmd/opencodereview/emit_run_result_test.go)
- [cmd/opencodereview/manual_e2e_retry_test.go](cmd/opencodereview/manual_e2e_retry_test.go)
- [cmd/opencodereview/output.go](cmd/opencodereview/output.go)
- [cmd/opencodereview/output_color_test.go](cmd/opencodereview/output_color_test.go)
- [cmd/opencodereview/output_helpers_test.go](cmd/opencodereview/output_helpers_test.go)
- [cmd/opencodereview/retry_fake_llm_test.go](cmd/opencodereview/retry_fake_llm_test.go)
- [cmd/opencodereview/retry_report_e2e_test.go](cmd/opencodereview/retry_report_e2e_test.go)
- [cmd/opencodereview/retry_report_render_test.go](cmd/opencodereview/retry_report_render_test.go)
- [cmd/opencodereview/root.go](cmd/opencodereview/root.go)
- [internal/agent/agent_test.go](internal/agent/agent_test.go)
- [internal/gitcmd/version.go](internal/gitcmd/version.go)
- [internal/gitcmd/version_test.go](internal/gitcmd/version_test.go)
- [internal/llmloop/loop.go](internal/llmloop/loop.go)
- [internal/llmloop/loop_test.go](internal/llmloop/loop_test.go)
- [internal/llmloop/retry_background_test.go](internal/llmloop/retry_background_test.go)
- [internal/scan/agent.go](internal/scan/agent.go)
- [internal/scan/coverage_test.go](internal/scan/coverage_test.go)

</details>



This page details how Open Code Review (OCR) renders its command-line interface (CLI) output across various formats (text, JSON, SARIF), handles ANSI color mapping, manages lazy file writers, routes quiet progress streams, integrates background context files, records LLM retry semantics via the `RetryCollector`, and handles signal interrupts.

---

## Purpose and Scope

The CLI Output and Reporting subsystem bridges raw review outcomes, token metrics, warning states, and retry diagnostics from core runners (`internal/llmloop/loop.go` [internal/llmloop/loop.go:29-75]()) and agent pipelines into human-readable terminal streams or machine-parseable artifacts (`cmd/opencodereview/output.go` [cmd/opencodereview/output.go:26-199]()). This page documents formatting pipelines, color control, lazy file persistence, progress multiplexing, and robust error/retry reporting.

Sources:
- internal/llmloop/loop.go:29-75
- cmd/opencodereview/output.go:26-199

---

## Text Output Rendering and ANSI Color Handling

OCR provides structured, human-readable terminal output for review comments, metadata badges, and warning streams orchestrated in `cmd/opencodereview/output.go`. The two central functions handling text output are:

- `outputText(comments []model.LlmComment)` which prints review comments when no manifest or warnings are involved [cmd/opencodereview/output.go:26-34]().
- `outputTextWithWarnings(comments []model.LlmComment, warnings []agent.AgentWarning, manifest *session.RunManifest, out io.Writer)` which adds handling for agent warnings and manifests, printing structured messages for error conditions or successful no-comment cases [cmd/opencodereview/output.go:85-111]().

The detail rendering of each comment is delegated to `renderComment(comment model.LlmComment, out io.Writer)`:

- Each comment prints a file path range header colored dim [cmd/opencodereview/output.go:119]().
- If present, a badge `[category · severity]` is prepended and colorized depending on severity [cmd/opencodereview/output.go:121-136]().
- Comment content is word-wrapped respecting rune width [cmd/opencodereview/output.go:129]().
- If a suggested code diff exists (`ExistingCode` and `SuggestionCode`), it is rendered line-by-line with colored prefixes for additions, deletions, and context lines [cmd/opencodereview/output.go:139-150]().
- Colorized output respects `colorOn()` state, defaulting to no color when disabled for terminal compatibility [cmd/opencodereview/output.go:194-199]().

Severity colors are mapped by `severityColor(severity string) string` with distinct ANSI colors [cmd/opencodereview/output.go:175-188]():
- `critical`: bold bright red [cmd/opencodereview/output.go:177-178]()
- `high`: bright red [cmd/opencodereview/output.go:179-180]()
- `medium`: bright yellow [cmd/opencodereview/output.go:181-182]()
- `low`: bright blue [cmd/opencodereview/output.go:183-184]()
- default: dim gray [cmd/opencodereview/output.go:185-186]()

Warnings are filtered to exclude low-level subtask diagnostic errors when a run manifest is present (`warningsForOutput`) to avoid duplicated output or leaking provider raw errors [cmd/opencodereview/output.go:50-64]().

### Security and Sanitization

To prevent terminal injection and control-character abuse:
- `sanitizeTerminal()` strips any Unicode control characters and disallows specifically dangerous sequences from appearing in terminal output such as CSI or OSC sequences that might execute terminal codes.
- This sanitization is applied to all paths, content, and warning messages before printing [cmd/opencodereview/output.go:109](), [cmd/opencodereview/output.go:119](), [cmd/opencodereview/output.go:123]().

Diagram: Text Output Pipeline Bridge
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        TextOutput["Text Review Output"]
        CommentRendering["Render Review Comments"]
        Colorize["Colorize Severities & Diffs"]
        TextOutput --> CommentRendering --> Colorize
    end
    subgraph CodeEntitySpace
        outputText["outputText"]
        outputTextWithWarnings["outputTextWithWarnings"]
        renderComment["renderComment"]
        severityColor["severityColor"]
        printDiffLine["printDiffLine"]
        sanitizeTerminal["sanitizeTerminal"]

        outputText --> renderComment
        outputTextWithWarnings --> renderComment
        renderComment --> severityColor
        renderComment --> printDiffLine
        renderComment --> sanitizeTerminal
    end
    TextOutput -.-> outputText
    TextOutput -.-> outputTextWithWarnings
    CommentRendering -.-> renderComment
    Colorize -.-> severityColor
    Colorize -.-> printDiffLine
```
**Diagram 1: Text Output Pipeline Bridge**

Sources:  
- cmd/opencodereview/output.go:26-34  
- cmd/opencodereview/output.go:50-64  
- cmd/opencodereview/output.go:85-111  
- cmd/opencodereview/output.go:113-153  
- cmd/opencodereview/output.go:175-188  
- cmd/opencodereview/output.go:194-199  

---

## JSON and SARIF Output Rendering

OCR supports machine-readable output formats tailored for automated tooling or integration layers:

- **JSON Output**: Managed mainly by `emitRunResult` which packages review comments, token usage, warnings, run manifests, tool call statistics, and LLM identity information into a richly structured JSON object. The JSON includes fields like `comments`, `status`, `warnings`, `summary`, `manifest`, `retry_report`, and more [cmd/opencodereview/emit_run_result_test.go:95-114]().
- **SARIF Output**: OCR translates review comments with code location and rule metadata into SARIF results objects. The `outputSARIF` function converts internal model findings into SARIF `Result` entries with rule IDs, severity levels, and suggested fixes.

Both output renderers carefully exclude sensitive information like API tokens or raw error messages [cmd/opencodereview/retry_report_e2e_test.go:162-167]().

Diagram: Machine-Readable Output Pipeline Bridge
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        MachineOutput["Machine Output Request"]
        JSONBuild["Build Structured JSON"]
        SARIFGenerate["Generate SARIF Report"]
        MachineOutput --> JSONBuild --> SARIFGenerate
    end
    subgraph CodeEntitySpace
        emitRunResult["emitRunResult"]
        outputJSON["outputJSON"]
        outputSARIF["outputSARIF"]
        emitRunResult --> outputJSON
        emitRunResult --> outputSARIF
    end
    MachineOutput -.-> emitRunResult
    JSONBuild -.-> outputJSON
    SARIFGenerate -.-> outputSARIF
```
**Diagram 2: Machine-Readable Output Pipeline Bridge**

Sources:  
- cmd/opencodereview/emit_run_result_test.go:95-114  
- cmd/opencodereview/retry_report_e2e_test.go:162-167  

---

## Lazy File Writers and Quiet Progress Streams

### LazyFileWriter

OCR implements a `lazyFileWriter` to defer file creation or truncation until actual data is written. This is crucial for avoiding output file corruption or creation when a review process is aborted early (e.g., preview runs or failures).

- The `lazyFileWriter` wraps an `io.WriteCloser` with:
  - write caching logic that delays opening the target file.
  - file creation triggered only on the first non-empty write.
  - seekable flushing and closure.

This strategy ensures output files are not created empty or overwritten unnecessarily.

### Quiet Progress Streams

OCR uses "quiet" streams to manage CLI progress reporting unobtrusively when emitting JSON, SARIF, or other structured outputs.

- In these modes for human operators, progress lines prefixed by `[ocr]` go to `os.Stderr` while `os.Stdout` is reserved for clean machine-readable output [cmd/opencodereview/output.go:109]().
- For textual output, progress and comments share the same standard output.
- The system dynamically swaps and restores output writers via the `stdout.Swap()` mechanism, ensuring thread safety and accurate output routing during runtime [internal/agent/coverage_test.go:152-154]().

Diagram: Lazy Writer and Progress Routing
```mermaid
graph TD
    lazyFileWriter["lazyFileWriter"]
    QuietProgressStream["Quiet Progress Stream"]
    stdoutSwap["stdout.Swap"]
    lazyFileWriter --> stdoutSwap --> QuietProgressStream
```
**Diagram 3: Lazy Writer and Progress Routing**

Sources:  
- internal/agent/coverage_test.go:152-154  
- cmd/opencodereview/output.go:109  

---

## Background Files Integration

Clients may provide additional context to support LLM reasoning during review via `--background-file`:

- OCR resolves paths relative to the repository root using `resolveBackgroundFilePath`.
- It sanitizes Markdown content of control characters to prevent terminal injection (`sanitizeMarkdown`).
- The content is wrapped inside dedicated XML-style tags:

```xml
<ocr-background>
... sanitized markdown content ...
</ocr-background>
```

These tags isolate the background content in the LLM prompt and aid downstream processors.

Sources:  
- cmd/opencodereview/output.go:771-784  

---

## Retry Reporting and `RetryCollector`

OCR includes robust observability and retry reporting for LLM calls via the `RetryCollector` component:

- The `RetryCollector` tracks all LLM requests, their retry attempts, errors, rate limits, and outcomes.
- Each attempt is recorded as an `AttemptRecord` with enumeration, status codes, error classes, and timings [cmd/opencodereview/retry_report_render_test.go:40-44]().
- A `RequestReport` aggregates the attempts for a logical request [cmd/opencodereview/retry_report_render_test.go:32-45]().
- When the run completes or is frozen, the collector produces a `RetryReport` summarizing [cmd/opencodereview/retry_report_render_test.go:24-31]():
  - Total requests
  - Retried requests
  - Total retries
  - Recoveries after retry
  - Failures and cancellations
  - Per-request and per-attempt details

### RetryCollector Data Flow

Diagram: RetryCollector Architecture
```mermaid
graph TD
    Runner["llmloop.Runner"] -->|Initialize| RC["RetryCollector"]
    RC -->|Observe Calls| LLM["LLMClient Completions"]
    LLM -->|Record Attempts| Attempt["AttemptRecord"]
    Attempt -->|Aggregate| ReqReport["RequestReport"]
    ReqReport -->|Freeze sessionID| RetryRep["RetryReport"]
    RetryRep -->|Render| ReportOut["JSON / Text Summary Output"]
```
**Diagram 4: RetryCollector Architecture**

### Text Report Rendering

- The retry text report groups requests by task type, lists failed, recovered, retried, and cancelled requests [cmd/opencodereview/retry_report_render_test.go:68](), [cmd/opencodereview/retry_report_render_test.go:166](), [cmd/opencodereview/retry_report_render_test.go:192]().
- It uses pluralization rules and omits sensitive data such as API keys, raw provider error text, and retry tokens [cmd/opencodereview/retry_report_render_test.go:103-138](), [cmd/opencodereview/retry_report_e2e_test.go:162-167]().
- Example snippets show user-friendly status chains like:

```
- payment.go: rate limited (HTTP 429) -> provider overloaded (HTTP 529) -> succeeded
- config.go: rejected by provider (HTTP 402) -> failed
```
[cmd/opencodereview/retry_report_render_test.go:69-70]()

### JSON Retry Report

- The retry report is included inside the structured JSON output with the `retry_report` field [cmd/opencodereview/retry_report_e2e_test.go:71-74]().
- This facilitates automated CI/CD parsing of retry diagnostics or dashboards.

Sources:  
- cmd/opencodereview/retry_report_render_test.go:24-174  
- cmd/opencodereview/retry_report_e2e_test.go:67-74  
- cmd/opencodereview/retry_report_e2e_test.go:161-167  

---

## Interrupt Handling and Signal Management

OCR gracefully handles OS interrupt signals (e.g., `SIGINT`, `SIGTERM`) to allow clean shutdown while preserving partial work:

- The function `interruptContextWithForcedExit()` returns a context that cancels on first signal, allowing observers to finalize work [cmd/opencodereview/interrupt.go:19-21]().
- A second signal immediately terminates the process with `os.Exit(1)` to prevent hanging during cleanup [cmd/opencodereview/interrupt.go:42-100]().
- Interrupt handlers flush the current session state as a JSONL file, finalize telemetry spans, close MCP clients, and shutdown workers.
- This mechanism ensures responsive exit behavior while preserving observability and data integrity.

Diagram: Interrupt Handling Flow
```mermaid
graph TD
    SIG["User sends SIGINT/SIGTERM"] --> FirstSig{"First Signal?"}
    FirstSig -- "Yes" --> CancelCtx["Cancel Context (Graceful Shutdown)"]
    CancelCtx --> Flush["Flush Reports, Persist Session, Close MCP Clients"]
    Flush --> ExitNormal["Exit (0 or 1 based on run status)"]
    FirstSig -- "No (Second Signal)" --> ForceExit["Immediate Exit (os.Exit(1))"]
```
**Diagram 5: Interrupt Handling Flow**

Sources:  
- cmd/opencodereview/interrupt.go:19-21  
- cmd/opencodereview/interrupt.go:42-100  

---

## Summary Table of Key Components

| Feature                    | Key Classes / Functions                          | Files                                    |
|----------------------------|-------------------------------------------------|------------------------------------------|
| Text Output Rendering      | `outputText`, `renderComment`, `severityColor` | `cmd/opencodereview/output.go`           |
| JSON Output Rendering      | `emitRunResult`, `outputJSON`                | `cmd/opencodereview/emit_run_result_test.go`, `cmd/opencodereview/output_helpers_test.go` |
| SARIF Output              | `outputSARIF`                                   | `cmd/opencodereview/sarif.go`            |
| Lazy File Output           | `lazyFileWriter`                                  | `cmd/opencodereview/output_file_test.go` |
| Quiet Progress Stream      | `stdout.Swap`, `newQuietHandle`               | `cmd/opencodereview/delegate_helpers_test.go` |
| Background Files           | `resolveBackgroundFilePath`, `sanitizeMarkdown` | `cmd/opencodereview/output.go`           |
| RetryCollector             | `RetryCollector`, `Freeze`, `RetryReport`      | `internal/llm/retry_collector.go`        |
| Interrupt Handling         | `interruptContextWithForcedExit`, signal handlers | `cmd/opencodereview/interrupt.go`        |

Sources:
- cmd/opencodereview/output.go:1-214
- cmd/opencodereview/emit_run_result_test.go:90-177
- cmd/opencodereview/retry_report_render_test.go:20-192
- cmd/opencodereview/interrupt.go:1-110

---

# Page: Contributing and Community

# Contributing and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/i18n/CONTRIBUTING.ja-JP.md](docs/i18n/CONTRIBUTING.ja-JP.md)
- [docs/i18n/CONTRIBUTING.ko-KR.md](docs/i18n/CONTRIBUTING.ko-KR.md)
- [docs/i18n/CONTRIBUTING.ru-RU.md](docs/i18n/CONTRIBUTING.ru-RU.md)
- [docs/i18n/CONTRIBUTING.zh-CN.md](docs/i18n/CONTRIBUTING.zh-CN.md)
- [pages/src/content/docs/en/contributing.md](pages/src/content/docs/en/contributing.md)
- [pages/src/content/docs/ja/contributing.md](pages/src/content/docs/ja/contributing.md)
- [pages/src/content/docs/ko/contributing.md](pages/src/content/docs/ko/contributing.md)
- [pages/src/content/docs/ru/contributing.md](pages/src/content/docs/ru/contributing.md)
- [pages/src/content/docs/zh/contributing.md](pages/src/content/docs/zh/contributing.md)

</details>



Open Code Review (`ocr`) is an open-source project hosted by Alibaba, developed under the **Apache License 2.0** [CONTRIBUTING.md:1-5](). We welcome community contributions across bug reports, feature suggestions, documentation enhancements, and direct code changes [CONTRIBUTING.md:11-20]().

This page provides a high-level overview of community guidelines, development standards, the pull request lifecycle, and project governance. For granular technical instructions regarding environment setup, workflow helpers, and security protocols, refer to the child pages.

Sources: [CONTRIBUTING.md:1-20]()

## Community Guidelines

By participating in this project, all contributors agree to maintain a respectful, inclusive, and constructive environment [CONTRIBUTING.md:7-10](). 

### Communication Channels

- **Bug Reports**: Use GitHub Issues with reproduction steps and version info (`ocr version`) to report failures [CONTRIBUTING.md:15-15]().
- **Feature Ideas**: Start a discussion in GitHub Discussions or open a Feature Request issue [CONTRIBUTING.md:16-16]().
- **Documentation**: Improve explanations, fix typos, or add examples [CONTRIBUTING.md:17-17]().
- **Pull Requests**: Review code from other contributors to help reduce maintainer load [CONTRIBUTING.md:18-18]().
- **Security Disclosures**: Report vulnerabilities securely following the guidelines detailed in child page **[Security Policy and Governance](#9.2)**.

Sources: [CONTRIBUTING.md:7-19]()

---

## Development Setup and Workflow

Contributing code requires **Go 1.26.10+**, **Git**, and **GNU Make** [CONTRIBUTING.md:23-28](). The repository is organized modularly with the CLI entrypoint in `cmd/opencodereview/` and core packages under `internal/` [CONTRIBUTING.md:141-165]().

### Quick Start

```bash
# 1. Fork and clone the repository
git clone https://github.com/<your-username>/open-code-review.git
cd open-code-review

# 2. Add upstream remote to sync updates
git remote add upstream https://github.com/alibaba/open-code-review.git

# 3. Build the program
make build

# 4. Run tests with race detection
make test
```

Contributors must execute checks prior to commits, which automatically formats code, validates static analysis, and verifies SPDX license headers [CONTRIBUTING.md:111-134](). AI-assisted coding is permitted provided contributors disclose usage, thoroughly review all generated content, and understand every line [CONTRIBUTING.md:173-179]().

### Contribution Impact Mapping: Natural Language to Code Entities

Title: Contribution Impact Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AddNewLLMProvider"]
        B["FixReviewLogic"]
        C["UpdateWebUI"]
        D["AddBuiltinTool"]
        E["UpdateCLIConfigTUI"]
    end

    subgraph "CodeEntitySpace"
        A --> LLM["internal/llm/"]
        B --> AGENT["internal/agent/"]
        C --> VIEWER["internal/viewer/ & pages/"]
        D --> TOOL["internal/tool/"]
        E --> CONFIG["internal/config/"]
    end

    subgraph "ExecutionEntrypoints"
        LLM --> CLI["cmd/opencodereview/"]
        AGENT --> CLI
        VIEWER --> CLI
        TOOL --> CLI
        CONFIG --> CLI
    end
```

Sources: [CONTRIBUTING.md:23-48](), [CONTRIBUTING.md:111-171]()

For comprehensive details on prerequisites, build options, test coverage thresholds, and workflow helpers, see **[Development Setup and Workflow](#9.1)**.

---

## Pull Request Process and Contribution Standards

OCR uses a fork-and-pull request workflow. Submissions must adhere to strict code standards:

- **Branching**: Create feature branches from `main` using standard prefixes (`feat/`, `fix/`, `docs/`, `refactor/`, `test/`, `chore/`) [CONTRIBUTING.md:64-84]().
- **Commit Messages**: Follow [Conventional Commits](https://www.conventionalcommits.org/) format (`<type>(<scope>): <summary>`) [CONTRIBUTING.md:85-101]().
- **License Headers**: Every source file must contain an SPDX license header; run `make license-add` to insert them automatically [CONTRIBUTING.md:111-119]().
- **Code Quality**: Verify code with `make check`, `make test`, and `make build` before submitting [CONTRIBUTING.md:121-134]().

### AI-Assisted Development Rules

When utilizing AI/LLM tools:
1. Disclose tool and model usage in the initial issue or pull request description [CONTRIBUTING.md:173-179]().
2. Maintain complete comprehension of every line of code submitted [CONTRIBUTING.md:173-179]().
3. Answer reviewer questions based on your own understanding rather than AI-generated replies [CONTRIBUTING.md:173-179]().
4. Avoid iterative commit cycles (`AI generated -> fixed -> fixed`) without proper human code review [CONTRIBUTING.md:173-179]().
5. Do not attribute commits to AI via "Assisted-by" or similar trailers [CONTRIBUTING.md:173-179]().

Sources: [CONTRIBUTING.md:62-179]()

---

## Governance and Project Values

Technical governance relies on collaborative, transparent discussions via GitHub issues and pull requests. Maintainers oversee repository access, review PRs, and drive official releases. The project values open development, compatibility awareness, security first, component ownership with cross-project accountability, and documentation/implementation alignment [CONTRIBUTING.md:11-20]().

### Architectural Governance Mapping: Natural Language to Code Entities

Title: Architectural Governance Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        G1["AddSecurityCheckRule"]
        G2["ConfigureTelemetryExporter"]
        G3["ManageReviewSessionPersistence"]
    end

    subgraph "CodeEntitySpace"
        G1 --> RULES["internal/config/rules/"]
        G2 --> TELEM["internal/telemetry/"]
        G3 --> SESS["internal/session/"]
    end

    subgraph "ExecutionEntrypoints"
        RULES --> MAIN["cmd/opencodereview/"]
        TELEM --> MAIN
        SESS --> MAIN
    end
```

Sources: [CONTRIBUTING.md:136-165]()

---

## Security Policy

Security is a fundamental design requirement, enforcing hard boundaries between untrusted inputs and secure subsystems. The project prioritizes security, and changes affecting credentials, API keys, or execution safety require extra scrutiny [CONTRIBUTING.md:7-10]().

For full details on security disclosure policies (`SECURITY.md`), code of conduct, governance structures, assurance cases, and issue templates, see **[Security Policy and Governance](#9.2)**.

Sources: [CONTRIBUTING.md:1-10]()

---

## Project Roadmap

The OCR roadmap tracks planned architectural improvements, feature expansions, and ecosystem integrations managed publicly through community issues and project milestones. Significant changes (new features, architectural changes, breaking changes) should be proposed via a GitHub Issue before implementation to allow community discussion [CONTRIBUTING.md:11-20]().

Sources: [CONTRIBUTING.md:11-20]()

---

## Child Pages

- **[Development Setup and Workflow](#9.1)** — Prerequisites, source compilation, race detection, coverage requirements, `.claude/commands` helpers, and development conventions.
- **[Security Policy and Governance](#9.2)** — Vulnerability reporting (`SECURITY.md`), code of conduct, governance model, assurance cases, and issue templates.

---

_End of Contributing and Community page._

---

# Page: Development Setup and Workflow

# Development Setup and Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/commit.md](.claude/commands/commit.md)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/idea-ext.yml](.github/workflows/idea-ext.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/i18n/CONTRIBUTING.ja-JP.md](docs/i18n/CONTRIBUTING.ja-JP.md)
- [docs/i18n/CONTRIBUTING.ko-KR.md](docs/i18n/CONTRIBUTING.ko-KR.md)
- [docs/i18n/CONTRIBUTING.ru-RU.md](docs/i18n/CONTRIBUTING.ru-RU.md)
- [docs/i18n/CONTRIBUTING.zh-CN.md](docs/i18n/CONTRIBUTING.zh-CN.md)
- [extensions/frontend/src/shared/providers.generated.ts](extensions/frontend/src/shared/providers.generated.ts)
- [extensions/frontend/src/shared/providers.ts](extensions/frontend/src/shared/providers.ts)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ProviderNames.generated.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ProviderNames.generated.kt)
- [extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/Providers.kt](extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/Providers.kt)
- [extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/ProvidersTest.kt](extensions/idea/src/test/kotlin/com/alibaba/opencodereview/idea/services/ProvidersTest.kt)
- [internal/agent/testmain_test.go](internal/agent/testmain_test.go)
- [internal/llmloop/test_home_test.go](internal/llmloop/test_home_test.go)
- [internal/llmloop/testmain_test.go](internal/llmloop/testmain_test.go)
- [internal/scan/testmain_test.go](internal/scan/testmain_test.go)
- [internal/session/testmain_test.go](internal/session/testmain_test.go)
- [pages/src/content/docs/en/contributing.md](pages/src/content/docs/en/contributing.md)
- [pages/src/content/docs/ja/contributing.md](pages/src/content/docs/ja/contributing.md)
- [pages/src/content/docs/ko/contributing.md](pages/src/content/docs/ko/contributing.md)
- [pages/src/content/docs/ru/contributing.md](pages/src/content/docs/ru/contributing.md)
- [pages/src/content/docs/zh/contributing.md](pages/src/content/docs/zh/contributing.md)

</details>



This page provides technical guidance for setting up a local development environment for Open Code Review (`ocr`), building binaries from source, managing provider code-generation dependencies, enforcing quality and coverage gates, utilizing `.claude/commands` workflow helpers, and adhering to `AGENTS.md` and `CLAUDE.md` development conventions.

---

## Purpose and Scope

The scope of this document covers the full developer lifecycle for the `open-code-review` codebase: initial repository cloning, building static binaries, orchestrating cross-platform targets, executing race-enabled test suites, enforcing strict static analysis and English-only text gates, and following established AI-assisted coding conventions.

Sources: `[CONTRIBUTING.md:1-28]`, `[AGENTS.md:1-21]`

---

## Prerequisites and Local Environment Setup

To develop `ocr` locally, ensure the core development dependencies are installed:
- **Go ≥ 1.26.10**: Required as the core runtime environment `[CONTRIBUTING.md:25-25]`, `[pages/src/content/docs/en/contributing.md:31-31]()`.
- **Git**: Provides version control and line normalization support `[CONTRIBUTING.md:26-26]`, `[pages/src/content/docs/en/contributing.md:32-32]()`.
- **Make**: Orchestrates build, test, linting, and quality verification targets `[CONTRIBUTING.md:27-27]`, `[pages/src/content/docs/en/contributing.md:33-33]()`.

Clone the repository and configure the upstream remote to track main updates while pushing commits to your fork:

```bash
git clone https://github.com/<your-username>/open-code-review.git
cd open-code-review
git remote add upstream https://github.com/alibaba/open-code-review.git
```
`[CONTRIBUTING.md:32-40]()`

Sources: `[CONTRIBUTING.md:23-40]`, `[pages/src/content/docs/en/contributing.md:29-41]`

---

## Building from Source and Cross-Compilation

The root `Makefile` orchestrates compilation of the CLI entry point located at `cmd/opencodereview/` `[CONTRIBUTING.md:141-141]()`.

### Build Mechanics and Version Injection
- **Static Linking:** The `CGO_ENABLED=0` environment variable disables cgo to generate portable static binaries `[Makefile:26-27]()`.
- **Version Metadata:** Linker flags specified in `LD_FLAGS` inject version tags, Git commit hashes, and build timestamps into the binary `[Makefile:18-22]()`.

### Provider Catalog Code Generation
When modifying built-in provider metadata or model lists in `internal/llm/providers.go`, contributors must execute:

```bash
go generate ./internal/llm
```

from the repository root `[AGENTS.md:47-48]()`. This automatically updates cross-platform frontend and IDEA plugin presets which must be committed alongside the Go registry modification:
- `extensions/frontend/src/shared/providers.generated.ts` `[AGENTS.md:52-52]()`
- `extensions/idea/src/main/kotlin/com/alibaba/opencodereview/idea/services/ProviderNames.generated.kt` `[AGENTS.md:53-53]()`

### Cross-Compilation Targets
The Makefile provides platform-specific cross-compilation targets `[CONTRIBUTING.md:65-72]()`. `make build-all` builds all six binaries, and `make dist` runs `clean → build-all → sha256sum` to generate `sha256sum.txt` for release integrity `[CONTRIBUTING.md:71-73]`, `[pages/src/content/docs/en/contributing.md:71-73]()`.

Sources: `[Makefile:18-29]`, `[AGENTS.md:47-54]`, `[CONTRIBUTING.md:65-73]`

---

## Testing, Race Detection, and Coverage Requirements

The project enforces strict quality standards via race-enabled tests, formatting checks, linting, and static analysis gates.

### Testing and Race Detection
Run all unit tests using:
```bash
make test
```
This executes `go test -v -race -count=1 ./...` with the race detector enabled and sets `LC_ALL=C` to enforce English git output `[pages/src/content/docs/en/contributing.md:44-44]()`, `[AGENTS.md:57-58]()`.

### Code Quality and Verification Checks
The `make check` target executes formatting (`gofmt -s -w .`), dependency tidying (`go mod tidy`), static checks (`go vet`), license header verification (`make license-check`), and English-only enforcement (`make english-check`) `[Makefile:68-84]()`.
- **English-Only Enforcement:** `scripts/verify-english-only.go` scans all source files to block non-ASCII characters outside marked `allow-non-english` comments or exempted prefixes `[AGENTS.md:41-43]()`, `[scripts/verify-english-only.go:38-144]()`.
- **License Headers:** SPDX headers are enforced on source files (`.go`, `.js`, `.mjs`, `.ts`, `.tsx`, `.kt`, `.kts`, `.sh`, `.py`, `.css`) and are added automatically via `make license-add` `[AGENTS.md:33-34]()`.
- **Line Endings:** LF line endings are enforced via `.gitattributes`; developers must configure Git or run `git add --renormalize .` `[AGENTS.md:29-29]()`.

### Test Coverage Gate
A minimum of **90% code coverage** is required and validated via `make coverage` `[AGENTS.md:59-59]()`.

Title: "Development Validation and Code Quality Pipeline"
```mermaid
graph TD
    subgraph "DeveloperWorkspace"
        code_changes["CodeChanges"] --> git_add["git add"]
        git_add --> git_commit["git commit"]
        git_commit --> git_push["git push"]
    end

    subgraph "LocalChecks"
        make_check["make check"] --> gofmt["gofmt -s -w ."]
        make_check --> go_mod["go mod tidy"]
        make_check --> go_vet["go vet"]
        make_check --> license_check["make license-check"]
        make_check --> english_check["make english-check"]
        english_check --> verify_english["scripts/verify-english-only.go"]
        make_test["make test"] --> go_test["go test -v -race -count=1"]
        make_coverage["make coverage"] --> go_cover["go test -count=1 -coverprofile=coverage.out"]
        go_cover --> cover_check{"Coverage >= 90%?"}
    end

    subgraph "CIPipeline"
        ci_system["CISystem"] --> ci_check["Run make check"]
        ci_system --> ci_test["Run make test"]
        ci_system --> ci_cover["Run make coverage"]
        ci_system --> ci_build["Run make build"]
    end

    git_push --> ci_check
    git_push --> ci_test
    git_push --> ci_cover
    git_push --> ci_build

    gofmt --> make_check
    go_mod --> make_check
    go_vet --> make_check
    license_check --> make_check
    verify_english --> english_check
    go_test --> make_test
    cover_check --> make_coverage

    cover_check -- "FAIL (<90%)" --> exit_fail["Exit 1"]
    cover_check -- "PASS (>=90%)" --> exit_pass["Continue"]
```
Sources: `[AGENTS.md:33-60]`, `[Makefile:44-84]`, `[scripts/verify-english-only.go:1-278]`

---

## Workflow Helpers and AI-Assisted Development Conventions

Local development workflows leverage `.claude/commands` YAML helpers and adhere to the guidelines specified in `AGENTS.md` and `CLAUDE.md`.

### AI Coding Assistant Guidelines
- **Disclosure:** AI/LLM usage must be explicitly declared in initial issues or PRs `[AGENTS.md:9-9]()`.
- **Understanding:** Developers must understand every line of code generated by AI `[AGENTS.md:10-11]()`.
- **Pre-Commit Review:** Run an AI-driven review command before committing:
  ```bash
  ocr review --audience agent --background "briefly summarize the background requirements"
  ```
  `[AGENTS.md:24-27]()`.
- **Commit Standards:** Write concise English commit messages without attributing commits to AI tools via trailers `[AGENTS.md:15-15, 28-28]()`.

### `.claude/commands` and Governance
- Contains helper instructions (e.g., `commit.md`) to standardize AI-assisted commit messages `[.claude/commands/commit.md:1-4]()`.
- `AGENTS.md` and `CLAUDE.md` define the collaborative governance and operational rules `[AGENTS.md:1-67]`, `[CLAUDE.md:1-1]()`.

Sources: `[AGENTS.md:1-30]`, `[CLAUDE.md:1-1]`, `[.claude/commands/commit.md:1-4]`

---

## Subsystem Code Entity Mappings

The following diagrams bridge natural language tasks to underlying Go code entities and package locations.

Title: "Build and Verification Natural Language to Code Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        nl_build["Build CLI Binary"]
        nl_test["Run Unit Tests with Race Detector"]
        nl_check["Verify Code Style and English Only"]
    end

    subgraph "CodeEntitySpace"
        subgraph "cmd/opencodereview"
            main_go["cmd/opencodereview/main.go"]
        end
        subgraph "internal/llm"
            llm_providers["internal/llm/providers.go"]
        end
        subgraph "scripts"
            verify_english["scripts/verify-english-only.go"]
        end
        subgraph "Root Workspace"
            makefile["Makefile"]
        end
    end

    nl_build --> makefile
    makefile --> main_go
    nl_test --> makefile
    nl_check --> makefile
    makefile --> verify_english
    llm_providers --> main_go
```
Sources: `[Makefile:18-84]`, `[scripts/verify-english-only.go:1-278]`, `[cmd/opencodereview/main.go:1-50]`

Title: "Review Execution Natural Language to Code Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        nl_review["Execute AI Code Review"]
        nl_tools["Dispatch Builtin Tools"]
        nl_diff["Parse Git Diffs"]
    end

    subgraph "CodeEntitySpace"
        subgraph "internal/agent"
            agent_run["agent.Agent.Run()"]
        end
        subgraph "internal/llmloop"
            llm_runner["llmloop.Runner"]
        end
        subgraph "internal/tool"
            tool_reg["tool.Registry"]
            tool_fileread["tool.FileRead"]
            tool_codesearch["tool.CodeSearch"]
        end
        subgraph "internal/diff"
            diff_prov["diff.Provider"]
        end
    end

    nl_review --> agent_run
    agent_run --> llm_runner
    nl_tools --> tool_reg
    tool_reg --> tool_fileread
    tool_reg --> tool_codesearch
    nl_diff --> diff_prov
    agent_run --> diff_prov
```
Sources: `[internal/agent/agent.go:1-100]`, `[internal/llmloop/runner.go:1-80]`, `[internal/tool/registry.go:1-60]`, `[internal/diff/diff.go:1-50]`

---

# Page: Security Policy and Governance

# Security Policy and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/tag.md](.claude/commands/tag.md)
- [.github/SECURITY.md](.github/SECURITY.md)
- [ASSURANCE_CASE.md](ASSURANCE_CASE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [cmd/opencodereview/smallfiles_test.go](cmd/opencodereview/smallfiles_test.go)
- [cmd/opencodereview/viewer_cmd.go](cmd/opencodereview/viewer_cmd.go)
- [internal/viewer/browser.go](internal/viewer/browser.go)
- [internal/viewer/browser_exec_test.go](internal/viewer/browser_exec_test.go)
- [internal/viewer/browser_test.go](internal/viewer/browser_test.go)

</details>



## Purpose and Scope

This page outlines the security framework, vulnerability disclosure policies, governance models, community conduct guidelines, issue templates, and technical assurance cases for Open Code Review (OCR). It establishes the security-sensitive design decisions, threat mitigations, and operational boundaries governing the codebase `[ASSURANCE_CASE.md:1-3]`, `[GOVERNANCE.md:20-30]`, `[.github/SECURITY.md:1-3]`.

---

## 1. Security Vulnerability Disclosure (`SECURITY.md`)

Open Code Review maintains a proactive security posture focused on protecting user credentials, API keys, and local file system integrity during LLM-driven code analysis `[.github/SECURITY.md:1-3]`.

### Supported Versions

Only the **Latest** released version receives security updates. Users are strongly encouraged to upgrade promptly `[.github/SECURITY.md:5-10]()`.

| Version   | Supported          |
|-----------|--------------------|
| Latest    | ✓ (supported)      |
| < Latest  | ✗ (unsupported)    |

### AI Usage in Security Research

Researchers may use AI or LLM tools during vulnerability investigations, provided they treat model output as unverified drafts. Reports must disclose where and how AI was used, including prompts to reproduce reasoning, and should be succinct `[.github/SECURITY.md:12-17]()`.

### Reporting a Vulnerability

Security vulnerabilities must **never** be reported via public GitHub issues `[.github/SECURITY.md:18-20]()`. Instead, submit reports via **GitHub Private Vulnerability Reporting** on the Security Advisories page `[.github/SECURITY.md:21-23]()`.

**Response Timeline:**

| Activity           | Timeframe            |
|--------------------|----------------------|
| Acknowledgment     | Within 3 business days `[.github/SECURITY.md:31-33]()` |
| Initial Assessment | Within 7 business days `[.github/SECURITY.md:34]()`     |
| Fix & Disclosure   | Within 14 days for critical/high severity `[.github/SECURITY.md:35-36]()` |

### Scope and Release Integrity

In-scope items include:
- Remote code execution or command injection via crafted diffs, configs, or LLM responses `[.github/SECURITY.md:41]()`.
- Credential or API key leakage through logs, telemetry, or output files `[.github/SECURITY.md:42]()`.
- Path traversal allowing unauthorized file system access outside the working directory `[.github/SECURITY.md:43]()`.
- Vulnerabilities in dependencies exploitable through OCR `[.github/SECURITY.md:44]()`.

Out of scope:
- Issues in third-party LLM providers or APIs `[.github/SECURITY.md:48]()`.
- Denial-of-service attacks requiring local access `[.github/SECURITY.md:49]()`.
- Social engineering attacks `[.github/SECURITY.md:50]()`.

Release binaries and checksums are signed with keyless Sigstore provenance via GitHub Actions OIDC, and version tags are GPG-signed using SSH keys (`git tag -s`) `[.github/SECURITY.md:37-67]`.

Sources: `[.github/SECURITY.md:1-70]`

---

## 2. Governance Model and Contribution Policies

The project follows an open development model balancing community contributions with stringent maintainer oversight for security-critical components `[GOVERNANCE.md:1-18]`.

### Roles and Responsibilities

| Role           | Description                                                                                                    | Code/Docs References                                   |
|----------------|---------------------------------------------------------------------------------------------------------------|-------------------------------------------------------|
| Contributors   | Anyone participating by opening issues, discussions, PRs, or improving docs/tests. Must follow conduct rules and security docs. | `[GOVERNANCE.md:50-64]`, `[CODE_OF_CONDUCT.md]`       |
| Maintainers    | Trusted contributors with write access, owning code areas, ensuring quality/security, conducting reviews and coordination. | `[GOVERNANCE.md:65-83]`                               |
| Project Lead   | Provides overall direction and final decision-making authority. Current lead: @lizhengfeng101 | `[GOVERNANCE.md:85-89]`                               |

### Code of Conduct (`CODE_OF_CONDUCT.md`)

OCR commits to a welcoming, safe, and inclusive community. Expected behaviors include respecting others, constructive feedback, and adherence to project guidelines. Unacceptable behaviors such as harassment, publishing private info, or disruptive acts lead to enforcement actions like warnings or bans `[CODE_OF_CONDUCT.md:1-34]`.

### Decision Making and Continuity

- Day-to-day changes proceed via pull requests reviewed by maintainers, with a lazy consensus approach `[GOVERNANCE.md:93-106]`, `[GOVERNANCE.md:126-133]()`.
- Significant architectural or security-sensitive changes require broad review of all affected subsystems `[GOVERNANCE.md:107-118]()`.
- The project is hosted under the Alibaba GitHub organization with multiple maintainers to avoid single points of failure `[GOVERNANCE.md:165-181]()`.

### Contribution Workflow

Title: "Contribution Workflow Pipeline"
```mermaid
flowchart TD
    Issue["OpenIssue"] --> PR["SubmitPullRequest"]
    PR --> CI["PassAutomatedChecks"]
    CI --> Review["MaintainerReview"]
    Review --> Feedback["AddressFeedback"]
    Feedback --> Merge["MergeOnceApproved"]
```
Sources: `[GOVERNANCE.md:1-191]`, `[CODE_OF_CONDUCT.md:1-34]`, `[.github/pull_request_template.md:1-37]`

---

## 3. Security Assurance Case and Threat Model

The security assurance case provides a detailed threat model, enumerates trust boundaries, and maps threats to mitigation strategies `[ASSURANCE_CASE.md:1-68]`.

### System Description and Trust Boundaries

Title: "Trust Boundaries and Component Data Flow"
```mermaid
graph TD
    subgraph TrustedZone ["User Machine"]
        GitRepo["GitRepo"] --> OCRCLI["Agent.Run"]
        OCRCLI --> LocalFile["LocalFileOutput"]
        Browser["WebBrowser"] --> ViewerHTTP["viewer.StartServer"]
    end

    subgraph ExternalUntrusted ["External Network"]
        OCRCLI --> LLMAPI["LLMProviderAPI"]
    end
```
Sources: `[ASSURANCE_CASE.md:7-56]`

### Threat Summary and Countermeasures (Code Entity Mapping)

Title: "Threat Countermeasures and Code Entity Mapping"
```mermaid
graph TD
    T1["T1:CommandInjection"] --> GitSubprocess["exec.Command_git"]
    T2["T2:APIKeyLeakage"] --> SaveConfig["saveConfig_Perm0600"]
    T3["T3:PathTraversal"] --> PathUtil["pathutil.WithinBase"]
    T4["T4:DNSRebinding"] --> HostGuard["internal/viewer/hostguard.go"]
    T5["T5:MITMAPI"] --> NetHTTP["net/http_TLS1.2+"]
    T6["T6:MaliciousLLM"] --> SchemaVal["Agent_JSONSchemaValidation"]
    T7["T7:Dependencies"] --> Govulncheck["CI_govulncheck"]
```
Sources: `[ASSURANCE_CASE.md:57-68]`, `[internal/tool/filereader.go:98]`, `[internal/pathutil/path.go]`

### Secure Design Principles

OCR implements Saltzer & Schroeder's design principles, ensuring least privilege (`CGO_ENABLED=0`), fail-safe defaults, complete mediation (`pathutil.WithinBase`, host guards), and strict file permission enforcement (`0600` for credential storage) `[ASSURANCE_CASE.md:79-93]`.

### File Path Validation and Viewer Execution Flow

Title: "File Path Validation Execution Flow"
```mermaid
sequenceDiagram
    participant Agent as "FileReader"
    participant PathUtil as "WithinBase"
    participant FS as "OS File System"

    Agent->>PathUtil: WithinBase(requestedPath, repoRoot)
    Note over PathUtil: Eval symlinks via filepath.EvalSymlinks
    PathUtil-->>Agent: Error if outside repoRoot
    alt Valid Path
        Agent->>FS: Open(validatedPath)
    else Invalid Path
        Agent-->>Agent: Return traversal error
    end
```
Sources: `[ASSURANCE_CASE.md:63]`, `[internal/tool/filereader.go:98]`, `[internal/pathutil/path.go]`

Title: "Viewer Auto-Open Decision and Launch Flow"
```mermaid
graph TD
    StartServer["viewer.StartServer"] --> ValidateOpenMode["viewer.ValidateOpenMode"]
    ValidateOpenMode --> ShouldAutoOpen["shouldAutoOpenEnv"]
    ShouldAutoOpen --> CheckMode{ModeCheck}
    CheckMode -- "never" --> ReturnFalse["SuppressBrowserOpen"]
    CheckMode -- "always" --> ReturnTrue["ForceBrowserOpen"]
    CheckMode -- "auto" --> CheckTTY["term.IsTerminal"]
    CheckTTY -- "false" --> ReturnFalseTTY["SuppressNotTTY"]
    CheckTTY -- "true" --> CheckDisplay["DisplayOrSSHCheck"]
    CheckDisplay --> Candidates["browserCandidates"]
    Candidates --> RunCmd["runBrowserCmd"]
```
Sources: `[internal/viewer/browser.go:30-187]`, `[cmd/opencodereview/viewer_cmd.go:28-34]`, `[internal/viewer/browser_test.go:12-58]`, `[internal/viewer/browser_exec_test.go:131-197]`

---

## 4. Issue Templates and Community Reporting

The repository includes structured issue templates under `.github/ISSUE_TEMPLATE/` to streamline bug reports, configuration issues, and feature requests while routing security vulnerabilities to private channels `[.github/ISSUE_TEMPLATE/bug_report.yml:1-111]`.

Sources: `[.github/ISSUE_TEMPLATE/bug_report.yml:1-111]`, `[.github/pull_request_template.md:1-37]`, `[.claude/commands/commit.md:1-5]`, `[.claude/commands/tag.md:1-32]`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.kimi-plugin/plugin.json](.kimi-plugin/plugin.json)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [cmd/opencodereview/review_cmd.go](cmd/opencodereview/review_cmd.go)
- [cmd/opencodereview/scan_cmd.go](cmd/opencodereview/scan_cmd.go)
- [cmd/opencodereview/scan_cmd_test.go](cmd/opencodereview/scan_cmd_test.go)
- [cmd/opencodereview/shared.go](cmd/opencodereview/shared.go)
- [docs/i18n/README.ja-JP.md](docs/i18n/README.ja-JP.md)
- [docs/i18n/README.ko-KR.md](docs/i18n/README.ko-KR.md)
- [docs/i18n/README.ru-RU.md](docs/i18n/README.ru-RU.md)
- [docs/i18n/README.zh-CN.md](docs/i18n/README.zh-CN.md)
- [internal/agent/agent.go](internal/agent/agent.go)
- [internal/agent/coverage_test.go](internal/agent/coverage_test.go)
- [internal/agent/preview_test.go](internal/agent/preview_test.go)
- [internal/config/allowlist/allowed_ext_test.go](internal/config/allowlist/allowed_ext_test.go)
- [internal/config/allowlist/default_exclude_patterns.json](internal/config/allowlist/default_exclude_patterns.json)
- [internal/config/allowlist/supported_file_types.json](internal/config/allowlist/supported_file_types.json)
- [internal/config/rules/rule_docs/nushell.md](internal/config/rules/rule_docs/nushell.md)
- [internal/config/rules/system_rules.json](internal/config/rules/system_rules.json)
- [internal/config/rules/system_rules_test.go](internal/config/rules/system_rules_test.go)
- [pages/src/content/docs/en/review-rules.md](pages/src/content/docs/en/review-rules.md)
- [pages/src/content/docs/ja/review-rules.md](pages/src/content/docs/ja/review-rules.md)
- [pages/src/content/docs/ko/review-rules.md](pages/src/content/docs/ko/review-rules.md)
- [pages/src/content/docs/ru/review-rules.md](pages/src/content/docs/ru/review-rules.md)
- [pages/src/content/docs/zh/review-rules.md](pages/src/content/docs/zh/review-rules.md)
- [plugins/open-code-review/README.md](plugins/open-code-review/README.md)
- [plugins/open-code-review/kimi-code/commands/delegate-review.md](plugins/open-code-review/kimi-code/commands/delegate-review.md)
- [plugins/open-code-review/kimi-code/commands/review.md](plugins/open-code-review/kimi-code/commands/review.md)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts used throughout the Open Code Review (OCR) project. It serves as a comprehensive technical reference for engineering contributors, showing the connections between user-facing concepts and their software implementations, including experimental Agent Client Protocol (ACP) adapter terms.

---

## Core Domain Concepts

### Agent

The **Agent** is the main orchestrator of the diff-based code review process. It implements the hybrid "Deterministic Engineering × LLM Agent" architecture [README.md:83-86](), blending precise engineering logic to enforce review correctness with an LLM agent that provides powerful reasoning and code context querying capabilities.

- **Role:** Implements stages like Plan, Main, Filter phases that drive how diffs are analyzed, split into subtasks, and reviewed concurrently [README.md:91-93]().
- **Implementation:** Defined as the `Agent` struct in `internal/agent/agent.go` [internal/agent/agent.go:54-167]().
- **Key Function:** The core review execution function `Agent.Run` drives coordinated LLM calls, tool invocation, and session recording [internal/agent/agent.go:1-173]().

**Data Flow Highlights:**

1. Receives diffs or commits via configured range [internal/agent/agent.go:59-64]().
2. Applies filters and rules to select relevant files [internal/agent/agent.go:74-79]().
3. Bundles files for grouped review subtasks [README.md:91-93]().
4. Dispatches concurrent review subtasks managed by an LLM loop [internal/agent/agent.go:104-108]().
5. Aggregates review comments asynchronously [internal/agent/agent.go:94-111]().
6. Persists session history for viewing and resumption [internal/agent/agent.go:138-142]().

Sources: [README.md:83-93](), [internal/agent/agent.go:54-167]()

---

### Review Mode

OCR supports several "Review Modes" corresponding to different Git revision inputs or scanning scenarios:

| Mode       | Description                                                                               | Code Representation                                       |
|------------|-------------------------------------------------------------------------------------------|-----------------------------------------------------------|
| **Workspace** | Reviews uncommitted changes in the current Git working directory (staged + unstaged + untracked) | `Args.ReviewMode = "workspace"` [internal/agent/agent.go:66-69]() |
| **Range**      | Reviews changes between two Git references, e.g., `main..feature-branch`           | `Args.From` and `Args.To` set [internal/agent/agent.go:59-61]() |
| **Commit**     | Reviews a single Git commit compared to its parent commit                        | `Args.Commit` set [internal/agent/agent.go:63-64]()          |
| **Scan**       | Full-file scan mode reviewing files directly without diff context (used by `ocr scan` tool) [README.md:47-48]()  | Implemented separately in `internal/scan/agent.go`          |

Sources: [README.md:47-48](), [internal/agent/agent.go:59-69]()

---

### LLM Loop (Tool-Use Loop)

OCR’s LLM interaction is built around an iterative loop called the **LLM Loop**, using a flexible tool registry to extend LLM capabilities. This loop:

- Registers domain-specific tools such as `FileRead`, `CodeSearch`, `CodeComment` [internal/agent/agent.go:84-85]().
- Allows multiple tool calls within a session to augment context [internal/agent/agent.go:91-92]().
- Drives incremental reasoning and final response generation.
- Runs asynchronously with concurrency controls [internal/agent/agent.go:104-108]().

**Implementation Details:**

- Managed by the `llmloop.Runner` type, which controls the iterative chat flow, tool dispatching, token usage, and concurrency [internal/agent/agent.go:31]().

Sources: [internal/agent/agent.go:31-108]()

---

### Rule Resolution and Filtering

OCR uses a **Four-Layer Priority Chain** to evaluate which review rules apply for each file path [pages/src/content/docs/en/review-rules.md:11-28]():

| Priority | Source                                  | Path                                                           | Notes                                             |
|----------|---------------------------------------|----------------------------------------------------------------|---------------------------------------------------|
| 1 (highest) | `--rule` CLI argument                 | User-supplied on command line                                  | Overrides all, always wins [pages/src/content/docs/en/review-rules.md:16-18]() |
| 2          | Project configuration                 | `<repoDir>/.opencodereview/rule.json`                         | Rules committed to the project [pages/src/content/docs/en/review-rules.md:19]() |
| 3          | Global configuration                  | `~/.opencodereview/rule.json`                                 | User-level preferences [pages/src/content/docs/en/review-rules.md:20]() |
| 4 (lowest) | System default (embedded)             | Embedded `system_rules.json` in the binary                    | Built-in language-specific rules [pages/src/content/docs/en/review-rules.md:21]() |

- The first matching pattern found in the highest priority layer is used to select the review prompt template [pages/src/content/docs/en/review-rules.md:13-14]().
- System default rules are guaranteed to always exist, ensuring fallback coverage [pages/src/content/docs/en/review-rules.md:27-28]().
- User rules may merge with system rules if `merge_system_rule` is `true` [pages/src/content/docs/en/review-rules.md:64-67]().

**Filtering Pipeline:** A six-gate algorithm sequentially filters files to be reviewed [pages/src/content/docs/en/review-rules.md:142-165]():

1. **Binary Exclusion:** Skips binary files [pages/src/content/docs/en/review-rules.md:146]().
2. **Secret Path Exclusion:** Excludes files matching enforced secret/global exclude patterns (cannot be overridden by includes) [pages/src/content/docs/en/review-rules.md:147-150]().
3. **User Exclude:** Applies user-defined exclude glob filters [pages/src/content/docs/en/review-rules.md:152-153]().
4. **User Include:** If user-defined includes exist and match, file is explicitly kept [pages/src/content/docs/en/review-rules.md:154-156]().
5. **Unsupported Extension:** Excludes files with extensions not on the allowed list [pages/src/content/docs/en/review-rules.md:157-159]().
6. **Default Path Exclusion:** Excludes test files, fixtures, snapshots, and noisy directories by default [pages/src/content/docs/en/review-rules.md:160-164]().

Files passing this filtering and token budget constraints proceed to the LLM for review [pages/src/content/docs/en/review-rules.md:166-170]().

Sources: [pages/src/content/docs/en/review-rules.md:11-170]()

---

### File Allowlist

OCR supports a wide range of programming languages and file types. File extensions are whitelisted in `internal/config/allowlist/supported_file_types.json` [internal/config/allowlist/supported_file_types.json:1-125]().

Example allowed extensions include `.go`, `.java`, `.ts`, `.tsx`, `.py`, `.php`, `.kt`, `.rs`, `.json`, `.yaml`, `.yml`, `.tf` [internal/config/allowlist/supported_file_types.json:1-125](). Test files, generated code, snapshot files, and common noisy directories are excluded by default [pages/src/content/docs/en/review-rules.md:160-164]().

Sources: [internal/config/allowlist/supported_file_types.json:1-125](), [pages/src/content/docs/en/review-rules.md:160-164]()

---

### CommentCollector & CommentWorkerPool

- **CommentCollector:** A thread-safe structure collecting review comments during tool invocation (specifically by the `code_comment` tool) to aggregate LLM-generated feedback off the critical path [internal/agent/agent.go:110-111]().
- **CommentWorkerPool:** A goroutine pool running asynchronous post-processing tasks such as reflection and suggestion validation off the main LLM request flow [internal/agent/agent.go:94-102]().

These abstractions allow efficient concurrent processing and incremental UI updates [internal/agent/agent.go:94-111]().

Sources: [internal/agent/agent.go:94-111]()

---

## Technical Terms & Abbreviations

| Term                 | Definition                                                                                           | Code Pointer                         |
|----------------------|----------------------------------------------------------------------------------------------------|------------------------------------|
| **OCR**              | Open Code Review, the AI-powered code review CLI tool.                                             | [README.md:5-6]()                  |
| **LLM**              | Large Language Model used as the core reasoning engine (Anthropic, OpenAI, etc.)                    | [internal/llm/client.go:1-10]()    |
| **Provider**         | A configured LLM service endpoint profile (e.g., `anthropic`, `openai`) with credentials and model | [internal/llm/providers.go:13-41]()|
| **Protocol**         | The specific API communication standard used by a provider (e.g., `anthropic`, `openai-responses`)  | [internal/llm/providers.go:15-20]()|
| **Resolver**         | The rule resolver matching file paths to review instructions/prompt templates based on globs        | [internal/agent/agent.go:74-76]()  |
| **ToolDef**          | The definition description of a tool made available to LLM function calls                           | [internal/agent/agent.go:88-92]()  |
| **Background**       | Business or requirement context injected into LLM prompts via template variables                     | [internal/agent/agent.go:113-115]()|
| **RuntimeConfig**    | Non-secret runtime settings identifying LLM and configuration for audit and traceability            | [internal/agent/agent.go:169-176]()|
| **SessionHistory**   | Persistent JSONL session log recording conversation and review progress for later viewing           | [internal/agent/agent.go:138-139]()|
| **MCP**              | Model Context Protocol, protocol extending tool registry via external servers and adapters          | [internal/agent/agent.go:84-85]()  |
| **ACP**              | Agent Client Protocol, experimental adapter package wrapping OCR CLI operations via stdio server    | `acp/`                             |
| **Intent**           | Natural-language prompt parsing and clarification pipeline in the ACP adapter layer                  | `acp/internal/intent/`             |
| **Orchestrator**     | Process management subsystem launching the OCR CLI and decoding results in the ACP adapter           | `acp/internal/orchestrator/`       |

Sources: [README.md:5-6](), [internal/llm/client.go:1-10](), [internal/llm/providers.go:13-41](), [internal/agent/agent.go:74-176]()

---

## Architecture Diagrams

### Diagram 1: Review Pipeline (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["User CLI Review Command"] --> ReviewIntent["Review Request & Scope"]
    end

    subgraph "CodeEntitySpace"
        ReviewCmd["cmd.ReviewCmd"] --> CC["cmd.CommonContext"]
        CC --> AgentNew["agent.New()"]
        AgentNew --> AgentRun["agent.Agent.Run()"]
        AgentRun --> Runner["llmloop.Runner"]
        Runner --> LLMClient["llm.LLMClient"]
        Runner --> ToolReg["tool.Registry"]
    end

    UserPrompt --> ReviewCmd
    ReviewIntent --> CC
```
Sources: [internal/agent/agent.go:54-167]()

### Diagram 2: Provider Configuration to LLM Client (Natural Language Space to Code Entity Space)

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ConfigDesc["User Configuration / Preset"] --> ProviderName["Provider Name (e.g. anthropic)"]
    end

    subgraph "CodeEntitySpace"
        ConfigFile["config.json / Env Vars"] --> LookupAPI["llm.LookupProvider()"]
        LookupAPI --> Registry["llm.registry"]
        Registry --> ResolveEndpoint["llm.ResolveEndpoint()"]
        ResolveEndpoint --> ClientFactory["llm.NewAnthropicClient() / NewOpenAIClient()"]
        ClientFactory --> LLMClientInterface["llm.LLMClient"]
    end

    ConfigDesc --> ConfigFile
    ProviderName --> LookupAPI
```
Sources: [internal/llm/providers.go:13-41]()

---

## Summary Tables

### Rule Layer Priority Table

| Priority | Layer Description  | File Location or Source                     | Comments                        |
|----------|--------------------|--------------------------------------------|--------------------------------|
| 1        | CLI `--rule` flag  | Command line argument                        | Immediate override [pages/src/content/docs/en/review-rules.md:16-18]() |
| 2        | Project config     | `<repoDir>/.opencodereview/rule.json`      | Safe to commit [pages/src/content/docs/en/review-rules.md:19]() |
| 3        | Global config      | `~/.opencodereview/rule.json`               | User preferences [pages/src/content/docs/en/review-rules.md:20]() |
| 4        | System default     | Embedded binary JSON `system_rules.json`    | Covers common languages [pages/src/content/docs/en/review-rules.md:21]() |

Sources: [pages/src/content/docs/en/review-rules.md:16-21]()

### File Filtering Stages

| Gate             | Description                                              | Behavior                                             |
|------------------|----------------------------------------------------------|-----------------------------------------------------|
| `binary`         | Binary file detection                                    | Exclude if binary [pages/src/content/docs/en/review-rules.md:146]() |
| `secret_exclude` | Path matches built-in secret or sensitive file patterns | Exclude with no override allowed [pages/src/content/docs/en/review-rules.md:147-150]() |
| `user_exclude`   | User-configured exclude globs                            | Exclude [pages/src/content/docs/en/review-rules.md:152-153]() |
| `user_include`   | User-configured include globs                            | Immediately keep (bypasses later gates) [pages/src/content/docs/en/review-rules.md:154-156]() |
| `unsupported_ext`| File extension whitelist                                 | Exclude if extension not in allowed list [pages/src/content/docs/en/review-rules.md:157-159]() |
| `default_path`   | Test files, fixtures, generated code                     | Exclude [pages/src/content/docs/en/review-rules.md:160-164]() |

Sources: [pages/src/content/docs/en/review-rules.md:146-164]()

---

## Important Notes on Prompts and Rules

- Rules define the prompt instructions OCR sends to the LLM for a file [pages/src/content/docs/en/review-rules.md:7-10]().
- User-defined rules optionally merge with system rules using `merge_system_rule: true` [pages/src/content/docs/en/review-rules.md:64-67]().
- This merging applies only between user and system layers, never between multiple user rules [pages/src/content/docs/en/review-rules.md:119-122]().
- Glob matching is case-insensitive and supports brace expansions like `**/*.{ts,js,tsx,jsx}` [pages/src/content/docs/en/review-rules.md:130-138]().
- See `internal/config/rules/system_rules.json` for system rule mappings from path patterns to markdown prompt files [internal/config/rules/system_rules.json:1-69]().

Sources: [pages/src/content/docs/en/review-rules.md:7-138](), [internal/config/rules/system_rules.json:1-69]()