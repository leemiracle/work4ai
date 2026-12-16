<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/open-code-review · page 10 Glossary · fetched 2026-11-19 -->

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