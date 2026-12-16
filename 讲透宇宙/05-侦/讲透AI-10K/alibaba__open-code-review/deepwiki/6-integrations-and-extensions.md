<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/open-code-review · page 6 Integrations and Extensions · fetched 2026-11-19 -->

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

