<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/open-code-review · extra page ACP Adapter, Transport, and Presentation · fetched 2026-11-19 -->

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

