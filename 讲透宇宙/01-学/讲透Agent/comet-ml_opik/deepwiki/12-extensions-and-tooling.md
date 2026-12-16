<!-- source: DeepWiki mcp.deepwiki.com · repo comet-ml/opik · page 12 Extensions and Tooling · fetched 2026-11-13 -->

# Extensions and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/cursor/.vscodeignore](extensions/cursor/.vscodeignore)
- [extensions/cursor/package-lock.json](extensions/cursor/package-lock.json)
- [extensions/cursor/package.json](extensions/cursor/package.json)
- [extensions/cursor/scripts/verify-usage.js](extensions/cursor/scripts/verify-usage.js)
- [extensions/cursor/src/cursor/cursorService.ts](extensions/cursor/src/cursor/cursorService.ts)
- [extensions/cursor/src/cursor/sessionManager.ts](extensions/cursor/src/cursor/sessionManager.ts)
- [extensions/cursor/src/cursor/sqlite.ts](extensions/cursor/src/cursor/sqlite.ts)
- [extensions/cursor/src/cursor/usage.ts](extensions/cursor/src/cursor/usage.ts)
- [extensions/cursor/src/extension.ts](extensions/cursor/src/extension.ts)
- [extensions/cursor/src/interface.ts](extensions/cursor/src/interface.ts)
- [extensions/cursor/src/mcp/mcpService.ts](extensions/cursor/src/mcp/mcpService.ts)
- [extensions/cursor/src/opik.ts](extensions/cursor/src/opik.ts)
- [extensions/cursor/src/sentry.ts](extensions/cursor/src/sentry.ts)
- [extensions/cursor/src/state.ts](extensions/cursor/src/state.ts)
- [extensions/cursor/src/ui.ts](extensions/cursor/src/ui.ts)
- [extensions/cursor/src/utils.ts](extensions/cursor/src/utils.ts)

</details>



This section provides a high-level overview of the additional tooling and extensions that complement the core Opik platform. These tools enhance development workflows, improve integration with popular IDEs such as VSCode (via the Cursor extension), simplify SDK configuration, facilitate load testing, and enable AI-assisted development via specialized agent skills. Each of these components contributes to a more productive and seamless user experience in building, testing, and maintaining LLM applications using Opik.

---

## 12.1 Cursor IDE Extension

The Opik Cursor extension is a VSCode plugin designed to automatically capture and upload Cursor chat sessions to the Opik backend for traceability and observability. It acts as a bridge between the user’s Cursor conversations and the Opik platform, letting developers easily keep a log of chat histories that can be reviewed and shared within their team.

### Key Features

- **Automatic sync:** The extension periodically reads Cursor conversation data from the local SQLite database used by Cursor and converts these conversations into Opik trace formats. It intelligently tracks upload progress per session via `CursorService` and `SessionManager` to avoid duplicate uploads [extensions/cursor/src/cursor/cursorService.ts:78-101]().
- **Session management:** Each Cursor "composer" session is tracked individually, preserving upload state such as last uploaded message ID and timestamp to synchronize incrementally [extensions/cursor/src/state.ts:6-16](). The `RequestLedger` [extensions/cursor/src/interface.ts:106-125]() ensures durable identity and delivery state for each logical Cursor request.
- **MCP server integration:** The extension includes an `MCPService` to register a dedicated Model Context Protocol (MCP) server with Cursor, providing enhanced context during chats [extensions/cursor/src/mcp/mcpService.ts:15-51]().
- **Configuration:** The extension is configured via VSCode settings or a local `~/.opik.config` file, supporting `opik.apiKey`, `opik.apiUrl`, `opik.workspace`, and `opik.projectName` [extensions/cursor/package.json:37-58]().

For detailed technical information about the Cursor extension's architecture and operation, see [Cursor IDE Extension](#12.1).

### Diagram: Cursor Extension Data Flow
This diagram illustrates how the extension bridges the local Cursor IDE state (Natural Language Space) to the Opik Backend (Code Entity Space).

```mermaid
flowchart TB
  subgraph "Cursor IDE (Local)"
    A["Cursor SQLite DB"] --> B["sessionManager.ts::findAndReturnNewTraces()"]
    B --> C["cursorService.ts::processCursorTraces()"]
    D["extension.ts (Main Loop)"] --> C
    E["state.ts (Global State)"]
    C -- "Updates" --> E
  end

  subgraph "Opik Platform (Remote)"
    C -->|opik.ts::logTracesToOpik()| F["Opik Client (SDK)"]
    F -->|REST API (traces/spans)| G["Opik Backend"]
  end

  subgraph "Configuration"
    H[".opik.config"] --> D
    I["vscode.workspace.onDidChangeConfiguration"] --> D
    J["package.json (VSCode Settings)"] --> D
  end

  note over A,C
    Reads local chat history and 
    maps to Trace/Span entities
  end
```

Sources:  
- [extensions/cursor/src/extension.ts:12-100]()  
- [extensions/cursor/package.json:1-114]()  
- [extensions/cursor/src/cursor/cursorService.ts:1-50]()  
- [extensions/cursor/src/cursor/sessionManager.ts:42-89]()
- [extensions/cursor/src/opik.ts:18-36]()
- [extensions/cursor/src/state.ts:6-16]()

---

## 12.2 Developer Tooling and AI Agent Skills

Opik provides a suite of developer-focused tooling to streamline SDK integration, improve code quality, automate repetitive tasks, and facilitate load testing of traced applications.

### AI Agent Skills and `.agents/` Directory

Opik leverages AI agent skills, orchestrated by Cursor/Claude, to automate development workflows. These skills are declaratively defined under the `.agents/` directory and use Model Context Protocol (MCP) to interact with external services:

- **PR Management:** `cursor create-pr` automates branch validation, quality checks (Maven/NPM), and PR template pre-filling [ .agents/commands/comet/create-pr.md:1-42]().
- **Comment Addressing:** `cursor address-github-pr-comments` fetches unaddressed feedback across inline review comments and PR-level review bodies using the GitHub MCP [ .agents/commands/comet/address-github-pr-comments.md:1-20]().
- **Jira Workflow:** `cursor work-on-jira-ticket` fetches ticket context and suggests implementation plans [ .agents/commands/comet/work-on-jira-ticket.md:1-45](). It is supported by `cursor create-jira-ticket` which enforces a "WHY/WHAT" description structure [ .agents/commands/comet/create-jira-ticket.md:45-93]().
- **Slack Integration:** `cursor send-code-review-slack` generates and sends formatted notifications to the `#code-review` channel using a custom Slack MCP server [ .agents/commands/comet/send-code-review-slack.md:1-21]().

### Developer Productivity Tools

- **CLI Configuration:** The Python SDK provides an `opik configure` CLI to set up API keys and workspaces [sdks/python/src/opik/config.py:1-50]().
- **Load Testing Utilities:** The `tests_load/` directory contains scripts for benchmarking the platform's performance, ensuring the backend can handle high-concurrency trace ingestion from multiple SDK instances.
- **Repository Maintenance:** The root `CONTRIBUTING.md` defines scripts like `make cursor`, `make codex`, and `make claude` to synchronize agent rules across different AI editors [CONTRIBUTING.md:90-94]().

For detailed technical information about the agent skills and testing utilities, see [Developer Tooling and AI Agent Skills](#12.2).

### Diagram: AI Agent Skill Architecture
This diagram shows how agent skills bridge developer intent (Natural Language) to GitHub/Jira/Slack APIs (Code Entities).

```mermaid
flowchart LR
  subgraph "Agent Runtime (Cursor/Claude)"
    Skill[".agents/commands/*.md"]
    MCP[MCP Client]
  end

  subgraph "External Services"
    GitHub["gh api / GitHub MCP"]
    Jira["mcp__Jira__home___jira_create_issue"]
    Slack["slack-mcp-server"]
  end

  Skill -->|Instructions| MCP
  MCP -->|auth & request| GitHub
  MCP -->|auth & request| Jira
  MCP -->|auth & request| Slack

  subgraph "Local Workspace"
    Skill -->|git checkout| Branch["Feature Branch"]
    Skill -->|mvn test / npm lint| Checks["Quality Checks"]
  end
```

Sources:  
- `.agents/commands/comet/create-pr.md:1-150`  
- `.agents/commands/comet/address-github-pr-comments.md:1-100`  
- `.agents/commands/comet/work-on-jira-ticket.md:1-140`  
- `.agents/commands/comet/send-code-review-slack.md:1-70`  
- `.agents/commands/comet/create-jira-ticket.md:1-110`  
- `CONTRIBUTING.md:1-95`  

---

## Summary

The Extensions and Tooling ecosystem in Opik enhances the core platform by providing:

- **Real-time capture** of developer conversations within the Cursor IDE.
- **CLI automation** for rapid SDK configuration and environment setup.
- **AI-native workflows** for PR management, Jira tracking, and team communication via the `.agents/` skill definitions.
- **Performance validation** via load testing utilities.

For details, see the child pages:
- [Cursor IDE Extension](#12.1)
- [Developer Tooling and AI Agent Skills](#12.2)

---

