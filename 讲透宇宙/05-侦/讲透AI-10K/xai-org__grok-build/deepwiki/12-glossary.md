<!-- source: DeepWiki mcp.deepwiki.com · repo xai-org/grok-build · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)

</details>



This page provides definitions for codebase-specific terminology, abbreviations, and domain concepts used throughout the Grok Build repository. It serves as a technical reference mapping natural language terms to their concrete implementations in the codebase, aiding developers in understanding core concepts and navigating key subsystems.

---

## Core Protocol and Communication

| Term                | Definition                                                                                      | Key Code Entities                                                                                                   |
|---------------------|------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------|
| **ACP**             | **Agent Client Protocol**. A JSON-RPC-over-stdio protocol facilitating communication between the Pager (UI) and the Shell (Agent) processes. It supports request-response and streaming interactions for session and prompt management. | `xai-acp-lib` crate, especially `acp::Agent` trait and `acp_agent.rs` [crates/codegen/xai-grok-shell/src/agent/mvp_agent/acp_agent.rs:70-130]() |
| **MCP**             | **Model Context Protocol**. An HTTP/REST protocol integrating external MCP servers for enhanced model-context integration and OAuth-secured token management. MCP ties memory layers and agent context around external LLM APIs. | `xai-grok-mcp` crate implementing the MCP client and dispatcher [crates/codegen/xai-grok-mcp/src/lib.rs:1-58]() |
| **grok**            | The overarching CLI and terminal UI tool embodying the Grok Build agent system. It hosts the Pager TUI, manages agent runtime, and orchestrates session lifecycles. | Root binary in `xai-grok-pager-bin` crate [crates/codegen/xai-grok-pager-bin/src/main.rs:1-40]() |
| **pager**           | The terminal user interface (TUI) application rendering conversation scrollback, prompt input, and dialogs. Responsible for user event dispatch, rendering, and effect execution asynchronous to agent communication. | `xai-grok-pager` crate (notably `AppView` struct) [crates/codegen/xai-grok-pager/src/app/app_view.rs:1-160]() |

### Protocol Data Flow: From User Input to Agent

```mermaid
graph TD
    A["Pager: PromptWidget"] -->|Action::SendPrompt| B["AppView: dispatch_router"]
    B -->|Effect::SendPrompt| C["AcpAgentTx (ACP Client)"]

    C -->|JSON-RPC over stdio| D["Shell: AcpAgent"]
    D -->|Implements acp::Agent| E["MvpAgent"]
    E -->|Routes message| F["SessionActor"]
```

**Sources:**  
[crates/codegen/xai-grok-pager/src/app/app_view.rs:1-26](),  
[crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:1-124](),  
[crates/codegen/xai-grok-shell/src/agent/mvp_agent/acp_agent.rs:70-130]()

---

## Agent and Session Concepts

| Term          | Definition                                                                                      | Key Code Entities                                                                                                   |
|---------------|------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------|
| **SessionActor** | The core stateful actor managing a conversation session's lifecycle, prompt history, compaction, and interaction with subagents and tools. Supports replay log persistence and multi-client “leader mode”. | `SessionActor` struct [crates/codegen/xai-grok-shell/src/agent/session/session_actor.rs:10-200]() |
| **leader mode** | A multi-client shared session mode where multiple UI clients can view and interact with a single session, coordinated by the `LeaderServer`. | `LeaderServer` in `xai-grok-active-sessions` crate [crates/codegen/xai-grok-active-sessions/src/lib.rs:41-95]() |
| **AttemptId** | A unique 16-byte identifier representing a specific agent execution attempt, used for persistence and correlation of subagent runs. | [crates/codegen/xai-grok-shell/src/agent/subagent/attempt_store/codec.rs:190-200]() |
| **prefire summarization** | A compaction technique to summarize conversation chunks before sending them to LLMs, improving context efficiency. | `xai-grok-compaction` crate utilities [crates/common/xai-grok-compaction/src/lib.rs:10-82]() |
| **compaction** | The process of shrinking or summarizing conversation history to maintain context budget, using two-pass strategies and sticky suppression. | `build_compacted_history` function in `xai-grok-compaction` [crates/common/xai-grok-compaction/src/lib.rs:50-82]() |

---

## Sampling and Model Layer

| Term          | Definition                                                                                      | Key Code Entities                                                                                                   |
|---------------|------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------|
| **sampler**   | The LLM sampling actor responsible for managing model completions. It handles HTTP SSE streaming from LLM backends, retry logic, doom-loop detection, and idle timeouts. | `xai-grok-sampler` crate, `GrokSampler` actor [crates/codegen/xai-grok-sampler/src/lib.rs:10-60]() |
| **YOLO mode** | Shortcut "You Only Live Once" mode to auto-approve all tool requests bypassing permission checks, often used in developer or trusted environments. | Described in permissions and safety system code in `xai-grok-pager`, see permission handling [crates/codegen/xai-grok-pager/src/app/dispatch/permissions.rs:20-80]() |
| **gboom**     | Internal acronym for the core event dispatch and background task scheduler managing effects and interjection handling in the TUI. | `xai-grok-gboom` crate [crates/codegen/xai-grok-gboom/src/lib.rs:1-80]() |

---

## Terminal UI Concepts

| Term           | Definition                                                                                      | Key Code Entities                                                                                                   |
|----------------|------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------|
| **interjection** | An asynchronous interruption in the prompt flow, such as user feedback prompts or system notifications, handled specially in the state machine to enqueue or preempt normal input. | `xai-interjection-core` crate [crates/common/xai-interjection-core/src/lib.rs:10]() |
| **PromptWidget** | The UI component in the pager responsible for receiving, rendering, and sending prompt inputs. Supports chip suggestions and slash commands. | `PromptWidget` struct [crates/codegen/xai-grok-pager/src/app/prompt/prompt_widget.rs:10-80]() |
| **slash commands** | Special commands triggered within the prompt input prefixed by `/`, providing quick access to internal functions and tooling. Managed by a registry pattern. | `SlashController`, `SlashRegistry` [crates/codegen/xai-grok-pager/src/app/prompt/slash_registry.rs:20-110]() |
| **AppView**    | The main frontend UI state container, owning scrollback, prompt, modal state, and routing user events to effects and commands. | `AppView` struct [crates/codegen/xai-grok-pager/src/app/app_view.rs:20-160]() |

---

## Workspace and Filesystem

| Term            | Definition                                                                                      | Key Code Entities                                                                                                   |
|-----------------|------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------|
| **worktree**    | A Git feature supported by the workspace layer allowing multiple independent checkouts of branches in separate directories. Managed via the workspace worktree pool. | `WorktreeMode` enum and `NewWorktreeDialogState` [crates/codegen/xai-grok-pager/src/app/app_view.rs:140-160]() |
| **hunk**       | A contiguous region of a file representing a unit of change (diff) tracked by the hunk tracker, enabling attribution to agents and undo/diff display. | `xai-hunk-tracker` crate [crates/codegen/xai-hunk-tracker/src/lib.rs:10-23]() |
| **sandbox**   | OS-level containment environment applied to subagent or tool child processes to enforce filesystem, network, and capability restrictions. | Sandbox management code in `xai-grok-sandbox` [crates/codegen/xai-grok-sandbox/src/lib.rs:1-170]() |

### Workspace Git Workflow

```mermaid
graph LR
    W["WorktreePool"]
    W -->|Create/Manage| WT["Worktree"]
    WT -->|Git Operations| GIT["Git CLI Wrapper"]
    GIT -.->|Handles credential scrubbing and locks| ShellAgent["SessionActor / Agent Runtime"]
```

**Sources:**  
[crates/codegen/xai-grok-pager/src/app/app_view.rs:140-160](),  
[crates/codegen/xai-hunk-tracker/src/lib.rs:10-23](),  
[crates/codegen/xai-grok-sandbox/src/lib.rs:1-170](),  
[crates/codegen/xai-grok-workspace/src/session/git.rs:10-150]()

---

## Terminology Bridging Natural Language to Code Entities

### System Names to Code Entity Mapping

```mermaid
flowchart TB
  subgraph "Natural Language Space"
    NACP["ACP (Agent Client Protocol)"]
    NMCP["MCP (Model Context Protocol)"]
    NGROK["grok CLI"]
    NPAGER["Pager (TUI)"]
    NSAMPLER["Sampler (LLM Actor)"]
    NHL["Hunk & Workspace"]
  end

  subgraph "Code Entity Space"
    CA["xai-acp-lib::acp::Agent"]
    CM["xai-grok-mcp::client"]
    CG["xai-grok-pager-bin::main"]
    CP["xai-grok-pager::AppView / PromptWidget"]
    CS["xai-grok-sampler::GrokSampler"]
    CW["xai-hunk-tracker::HunkTracker / WorktreePool"]
  end

  NACP --> CA
  NMCP --> CM
  NGROK --> CG
  NPAGER --> CP
  NSAMPLER --> CS
  NHL --> CW
```

---

# Detailed Term Explanations with Code Pointers

### ACP (Agent Client Protocol)

ACP implements JSON-RPC-over-stdio communication between the Pager UI client and the Shell agent process. All requests and notifications are modeled and marshaled through the `xai-acp-lib` crate. The `acp::Agent` trait is implemented by the `AcpAgent` struct within the shell, which routes calls on to the core `MvpAgent` representing the running agent. This stack supports message streaming and update events (e.g., session/prompt updates) with message normalization and concurrency-safe channel abstractions.

- Key types/functions:
  - `acp::Agent` trait: interface for agent message handling.
  - `AcpAgent::initialize()`: bootstraps the agent environment and subagent coordinators.
  - `SessionActor`: processes routed prompts and events per user session.

**Code:** [crates/codegen/xai-grok-shell/src/agent/mvp_agent/acp_agent.rs:70-130]()  
**Code:** [crates/codegen/xai-grok-pager/src/app/app_view.rs:1-26]()  

---

### MCP (Model Context Protocol)

MCP is a secure integration layer for external model context providers. The protocol manages OAuth authentication and liveness probes for accessing external LLM APIs supporting context injection. The `xai-grok-mcp` crate contains HTTP clients with retry logic and token refreshers. The MCP dispatcher integrates with the agent layer, offering context enrichment services to conversation models.

**Code:** [crates/codegen/xai-grok-mcp/src/lib.rs:1-58]()  

---

### grok

The name "grok" refers both to the CLI binary and the entire software system—a terminal AI coding agent that understands and edits codebases interactively via terminal UI, headless scripting, or editor integration. The binary executable is built via the `xai-grok-pager-bin` crate, which composes the TUI, agent lifecycle management, and subagents.

**Code:** [crates/codegen/xai-grok-pager-bin/src/main.rs:1-40]()  

---

### pager

The pager is the interactive terminal UI layer presented to the user. It holds the application state in the `AppView` struct, orchestrates scrollback rendering, input prompt handling via the `PromptWidget`, slash command processing, and effect dispatch. It communicates asynchronously with the agent via ACP, rendering Markdown, Mermaid diagrams, and manages modal dialogs and multi-agent views (leader mode).

**Code:**  
- `AppView` [crates/codegen/xai-grok-pager/src/app/app_view.rs:1-160]()  
- `PromptWidget` [crates/codegen/xai-grok-pager/src/app/prompt/prompt_widget.rs:10-80]()  
- Slash command registry [crates/codegen/xai-grok-pager/src/app/prompt/slash_registry.rs:20-110]()

---

### leader mode

Leader mode enables multiple pager clients to concurrently connect to and interact with a single shared session. Coordination is implemented by the `LeaderServer` type in the `xai-grok-active-sessions` crate. This server multiplexes input, manages view state synchronization, and tracks client presence and session changes.

**Code:** [crates/codegen/xai-grok-active-sessions/src/lib.rs:40-95]()  

---

### compaction

To preserve context budget when interacting with LLMs, conversation compaction applies a two-pass strategy with intermediate prefire summarization and sticky suppression of redundant utterances. The relevant utilities are implemented in `xai-grok-compaction` and `xai-compaction-transcript`. The `build_compacted_history` function reconstructs compressed conversation history for use in prompts.

**Code:** [crates/common/xai-grok-compaction/src/lib.rs:10-82]()  

---

### hunk

A hunk represents a contiguous block of file changes tracked during a session. The `xai-hunk-tracker` crate monitors edits made by agents, associates changes with their authoring agent, and supports rewind and diff rendering in the Pager. Hunks enable understanding granular file modifications for undo or attribution.

**Code:** [crates/codegen/xai-hunk-tracker/src/lib.rs:10-23]()  

---

### worktree

Worktrees correspond to Git's multiple checkout support allowing parallel independent branches in distinct directories. The Pager supports user preferences to create and manage worktrees to isolate agent edits or sandbox changes. The `WorktreeMode` enum and dialog UI abstract this choice in the Pager.

**Code:** [crates/codegen/xai-grok-pager/src/app/app_view.rs:140-160]()  

---

### YOLO

"YOLO" (You Only Live Once) is a permission mode shortcut that disables approval prompts and auto-approves all tool requests and file edits, used mostly for testing or trusted environments. It bypasses normal multi-stage safety checks in the permission system.

**Code:** Implemented in permission checks in the Pager dispatch layers, e.g. [crates/codegen/xai-grok-pager/src/app/dispatch/permissions.rs:20-80]()  

---

### gboom

gboom is the internal background event and effect scheduler architecture powering asynchronous commands, interjection handling, and task orchestration within the Pager. It processes side effects emitted by the UI state machine and routes them orderly, managing concurrency and cancellations.

**Code:** [crates/codegen/xai-grok-gboom/src/lib.rs:1-80]()  

---

### interjection

Interjections are asynchronous user or system interruptions injected into the prompt flow, for example to confirm actions or notify. The `xai-interjection-core` crate models this with interjection contexts, queues, and resolution logic, integrating with the primary message dispatch path.

**Code:** [crates/common/xai-interjection-core/src/lib.rs:10]()  

---

### sampler

The sampler actor encapsulates model inference calls. It manages long-running HTTP SSE streams, retry policies, and LLM streaming response conversion. The sampler actor exposes APIs to submit prompts and receive incremental partial completions, integrating tightly with message replay and doom-loop detection.

**Code:** [crates/codegen/xai-grok-sampler/src/lib.rs:10-60]()  

---

# Summary Table of Key Terms and Their Code Locations

| Term             | Crate / File Path                                                   | Location Description                                |
|------------------|--------------------------------------------------------------------|----------------------------------------------------|
| ACP              | `xai-grok-shell/src/agent/mvp_agent/acp_agent.rs`                  | ACP agent IPC handler, `AcpAgent` implementation   |
| MCP              | `xai-grok-mcp/src/lib.rs`                                          | MCP HTTP client and dispatcher                      |
| grok (CLI)       | `xai-grok-pager-bin/src/main.rs`                                  | Main CLI binary entrypoint                          |
| pager            | `xai-grok-pager/src/app/app_view.rs`                              | Pager UI state container and routing                |
| leader mode      | `xai-grok-active-sessions/src/lib.rs`                             | LeaderServer multi-client session coordination      |
| compaction       | `xai-grok-compaction/src/lib.rs`                                  | Conversation compaction utilities                    |
| hunk             | `xai-hunk-tracker/src/lib.rs`                                     | File change tracking                                 |
| worktree         | `xai-grok-pager/src/app/app_view.rs`                              | Worktree dialog and mode enum                        |
| YOLO             | `xai-grok-pager/src/app/dispatch/permissions.rs`                  | Permission bypass mode logic                         |
| gboom            | `xai-grok-gboom/src/lib.rs`                                       | Background event scheduler                           |
| interjection     | `xai-interjection-core/src/lib.rs`                                | Interjection queue and preemption model             |
| sampler          | `xai-grok-sampler/src/lib.rs`                                     | LLM completion sampler actor                         |

---

# Diagrams Bridging Concepts to Code

### From Natural Language Terms to Code Entities

```mermaid
flowchart LR
  ACP["ACP: JSON-RPC Protocol"] -->|Implemented by| AcpAgent["xai-grok-shell::AcpAgent (acp_agent.rs)"]
  MCP["MCP: Model Context Protocol"] -->|Client| McpClient["xai-grok-mcp::Client"]
  GROK["grok CLI"] -->|Main binary| GrokBin["xai-grok-pager-bin::main.rs"]
  PAGER["Pager (TUI UI)"] -->|State & UI| AppView["xai-grok-pager::AppView"]
  LEADER["Leader Mode"] -->|Multi-client server| LeaderSrv["xai-grok-active-sessions::LeaderServer"]
  COMPACTION["Conversation Compaction"] -->|Utilities| CompactLib["xai-grok-compaction"]
  HUNK["Hunk Tracker"] -->|File diff tracking| HunkTracker["xai-hunk-tracker::HunkTracker"]
  WORKTREE["Worktree management"] -->|UI and modes| WorktreeUI["xai-grok-pager::WorktreeMode"]
  YOLO["YOLO auto-approve mode"] -->|Permission override| PermLogic["xai-grok-pager::permissions"]
  GBOOM["gboom event loop"] -->|Effect scheduler| GboomCore["xai-grok-gboom"]
  INTERJECTION["Interjection model"] -->|Queue| InterjectionCore["xai-interjection-core"]
  SAMPLER["Sampler (LLM interface)"] -->|Actor| SamplerActor["xai-grok-sampler::GrokSampler"]
```

---

### Conversation Flow: User Prompt to Model Completion

```mermaid
sequenceDiagram
    participant User
    participant Pager as Pager (TUI)
    participant ACP as ACP Layer
    participant Agent as SessionActor
    participant Sampler as Sampler Actor
    participant MCP as MCP Provider

    User->>Pager: Enter prompt
    Pager->>ACP: Send prompt (Action::SendPrompt)
    ACP->>Agent: JSON-RPC Request
    Agent->>Sampler: Submit prompt for completion
    Sampler->>MCP: Optional context enrichment
    MCP-->>Sampler: Model context
    Sampler-->>Agent: Streamed completion
    Agent-->>ACP: Update session & partial response
    ACP-->>Pager: Update effects & UI rendering
```

---

**Sources:**  
- [crates/codegen/xai-grok-shell/src/agent/mvp_agent/acp_agent.rs:70-130]()  
- [crates/codegen/xai-grok-pager/src/app/app_view.rs:1-160]()  
- [crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:1-124]()  
- [crates/codegen/xai-grok-mcp/src/lib.rs:1-58]()  
- [crates/codegen/xai-grok-sampler/src/lib.rs:10-60]()  
- [crates/codegen/xai-grok-active-sessions/src/lib.rs:40-95]()  
- [crates/common/xai-grok-compaction/src/lib.rs:10-82]()  
- [crates/codegen/xai-hunk-tracker/src/lib.rs:10-23]()  
- [crates/codegen/xai-grok-pager/src/app/app_view.rs:140-160]()  
- [crates/codegen/xai-grok-pager/src/app/dispatch/permissions.rs:20-80]()  
- [crates/codegen/xai-grok-gboom/src/lib.rs:1-80]()  
- [crates/common/xai-interjection-core/src/lib.rs:10]()