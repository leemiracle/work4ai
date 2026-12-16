<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/gastown · page 6 Agent Communication and Session Management · fetched 2026-11-19 -->

# Agent Communication and Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/beads/beads_queue_test.go](internal/beads/beads_queue_test.go)
- [internal/cmd/deacon.go](internal/cmd/deacon.go)
- [internal/cmd/mail.go](internal/cmd/mail.go)
- [internal/cmd/mail_check.go](internal/cmd/mail_check.go)
- [internal/cmd/mail_check_inject_test.go](internal/cmd/mail_check_inject_test.go)
- [internal/cmd/mail_inbox.go](internal/cmd/mail_inbox.go)
- [internal/cmd/mail_inbox_test.go](internal/cmd/mail_inbox_test.go)
- [internal/cmd/mail_queue.go](internal/cmd/mail_queue.go)
- [internal/cmd/mail_send.go](internal/cmd/mail_send.go)
- [internal/cmd/mail_send_test.go](internal/cmd/mail_send_test.go)
- [internal/cmd/mail_test.go](internal/cmd/mail_test.go)
- [internal/crew/manager.go](internal/crew/manager.go)
- [internal/daemon/daemon.go](internal/daemon/daemon.go)
- [internal/daemon/lifecycle.go](internal/daemon/lifecycle.go)
- [internal/daemon/polecat_health_test.go](internal/daemon/polecat_health_test.go)
- [internal/deacon/manager.go](internal/deacon/manager.go)
- [internal/deacon/manager_test.go](internal/deacon/manager_test.go)
- [internal/mail/delivery.go](internal/mail/delivery.go)
- [internal/mail/delivery_test.go](internal/mail/delivery_test.go)
- [internal/mail/mailbox.go](internal/mail/mailbox.go)
- [internal/mail/mailbox_test.go](internal/mail/mailbox_test.go)
- [internal/mail/resolve.go](internal/mail/resolve.go)
- [internal/mail/resolve_test.go](internal/mail/resolve_test.go)
- [internal/mail/router.go](internal/mail/router.go)
- [internal/mail/router_test.go](internal/mail/router_test.go)
- [internal/mail/store.go](internal/mail/store.go)
- [internal/mail/types.go](internal/mail/types.go)
- [internal/mail/types_test.go](internal/mail/types_test.go)
- [internal/polecat/session_manager.go](internal/polecat/session_manager.go)
- [internal/polecat/session_manager_test.go](internal/polecat/session_manager_test.go)
- [internal/refinery/manager.go](internal/refinery/manager.go)
- [internal/tmux/tmux.go](internal/tmux/tmux.go)
- [internal/tmux/tmux_test.go](internal/tmux/tmux_test.go)
- [internal/witness/manager.go](internal/witness/manager.go)

</details>



This section provides an overview of how Gas Town agents interact with each other and how their execution environments are managed. Gas Town uses a combination of a persistent messaging system built on `beads` and a robust execution substrate leveraging `tmux`.

## Inter-Agent Communication

Agents in Gas Town do not communicate via direct RPC or sockets. Instead, they use an asynchronous, persistent mail system. This allows for decoupled operations where an agent can send a task to another agent without requiring the recipient to be online or idle at that exact moment.

### The Mail System
The mail system is the primary coordination mechanism for the Swarm. It supports direct addressing, mailing lists, and task queues.
- **Persistence**: Messages are stored as `beads` (issues) with a specific `gt:message` label [internal/mail/mailbox.go:164-166]().
- **Addressing**: Agents are addressed by their identity (e.g., `rig/polecat` or `mayor/`) [internal/cmd/mail.go:83-88]().
- **Routing**: The `Router` handles delivery by resolving addresses to specific beads databases based on the target identity [internal/mail/router.go:37-41]().
- **Wisp vs. Permanent**: "Wisp" messages are transient and stored only in the local beads database, while permanent messages are synced via git [internal/mail/mailbox.go:120-122]().
- **E-Stop**: A global emergency stop mechanism that agents check via the mail system to immediately cease operations [internal/estop/estop.go:1-20]().
- **Identity Variants**: The system supports multiple identity formats (e.g., `rig/polecat`, `rig/polecats/name`) and resolves them to the correct mailbox [internal/mail/mailbox.go:68-78]().

For details, see [Mail System: Inter-Agent Messaging](#6.1).

### Natural Language to Code: Messaging
The following diagram maps the conceptual mail flow to the underlying code entities.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"["Natural Language Space"]
    "AgentA"["Agent A"] -- "Sends Mail" --> "AgentB"["Agent B"]
    "AgentB" -- "Checks Inbox" --> "Action"
  end

  subgraph "CodeEntitySpace"["Code Entity Space"]
    direction TB
    "gt_mail_send"["cmd.runMailSend"]
    "Router"["mail.Router"]
    "Mailbox"["mail.Mailbox"]
    "Beads_DB"["(.beads/ Dolt/JSONL)"]
    "Inbox_Command"["cmd.runMailInbox"]

    "gt_mail_send" --> "Router"
    "Router" -- "mail.Router.sendToAddress" --> "Beads_DB"
    "Inbox_Command" --> "Mailbox"
    "Mailbox" -- "mail.Mailbox.List" --> "Beads_DB"
  end

  "AgentA" -.-> "gt_mail_send"
  "Action" -.-> "Inbox_Command"
```
Sources: [internal/mail/router.go:37-44](), [internal/mail/mailbox.go:34-48](), [internal/cmd/mail.go:61-64](), [internal/cmd/mail_send.go:1-50]()

---

## Session Management

Gas Town uses `tmux` as the execution substrate for all agents. This provides several critical features:
1. **Persistence**: Agent processes survive terminal disconnections.
2. **Observability**: Humans can attach to any agent's session to see live logs and interact.
3. **Sandboxing**: Environment variables are strictly controlled per session.

### tmux Integration
The `internal/tmux` package wraps the `tmux` CLI to provide a Go API for session lifecycle management.
- **Health Monitoring**: The `Daemon` and rig managers use `CheckSessionHealth` to detect "zombie" sessions where the tmux session exists but the agent process has crashed [internal/tmux/tmux.go:760-780](), [internal/witness/manager.go:45-54](), [internal/refinery/manager.go:86-89]().
- **Deep Kill**: `KillSessionWithProcesses` ensures that not just the shell, but all descendant processes are terminated, preventing orphan bash processes [internal/tmux/tmux.go:445-460](), [internal/daemon/lifecycle.go:189-192]().
- **Environment Injection**: Every session is primed with specific environment variables (e.g., `GT_TOWN_ROOT`, `BD_ACTOR`) to ensure the agent knows its identity and scope [internal/daemon/daemon.go:181-184]().
- **Nudge Serialization**: Concurrent "nudges" (sending keys to a session) are serialized using `sessionNudgeLocks` to prevent garbled input [internal/tmux/tmux.go:25-30]().

For details, see [tmux Session Management](#6.2).

### Agent Priming
When a session starts, the agent must be "primed." This is handled by the `gt prime` command, which detects the agent's role based on its directory hierarchy and injects the necessary context for the LLM runtime. This initialization is often triggered via a `SessionStart` hook [internal/tmux/tmux.go:192-196]().

For details, see [Agent Priming and Session Initialization](#6.3).

### Natural Language to Code: Session Lifecycle
This diagram bridges the concept of "Starting an Agent" to the specific code managers and tmux operations.

```mermaid
graph LR
  subgraph "NaturalLanguageSpace"["Natural Language Space"]
    "Start_Witness"["Start Witness"]
    "Monitor_Health"["Monitor Health"]
    "Restart_Zombie"["Restart Zombie"]
  end

  subgraph "CodeEntitySpace"["Code Entity Space"]
    "WitnessManager"["witness.Manager"]
    "RefineryManager"["refinery.Manager"]
    "TmuxWrapper"["tmux.Tmux"]
    "Daemon"["daemon.Daemon"]

    "WitnessManager" -- "witness.Manager.Start" --> "TmuxWrapper"
    "RefineryManager" -- "refinery.Manager.Start" --> "TmuxWrapper"
    "Daemon" -- "daemon.Daemon.ProcessLifecycleRequests" --> "TmuxWrapper"
    "TmuxWrapper" -- "tmux.Tmux.NewSessionWithCommand" --> "tmux_binary"["/usr/bin/tmux"]
  end

  "Start_Witness" -.-> "WitnessManager"
  "Monitor_Health" -.-> "Daemon"
  "Restart_Zombie" -.-> "TmuxWrapper"
```
Sources: [internal/witness/manager.go:110-148](), [internal/refinery/manager.go:113-165](), [internal/tmux/tmux.go:183-185](), [internal/daemon/daemon.go:48-52](), [internal/daemon/lifecycle.go:160-212]()

---

## Headless and Sandboxed Execution

For integration with IDEs or execution in restricted environments, Gas Town provides the **Agent Control Protocol (ACP)**.

### Lifecycle Requests
The `Daemon` processes lifecycle requests sent via the mail system to the `deacon/` identity. These requests use a structured JSON body (e.g., `{"action": "cycle"}`) to trigger restarts or shutdowns of specific agent sessions [internal/daemon/lifecycle.go:107-111]().

- **Restart Logic**: The daemon uses a `RestartTracker` with exponential backoff to prevent crash loops when restarting failed agents [internal/daemon/daemon.go:93-94]().
- **Zombie Recovery**: The `mayorZombieCount` tracks consecutive cycles where a session exists but the process is missing, triggering a restart after a debounce period [internal/daemon/daemon.go:114-118]().

For details, see [ACP Proxy: Headless and Sandboxed Agent Execution](#6.4).

---

## Summary Table: Communication & Session Entities

| Entity | Code Package | Responsibility |
| :--- | :--- | :--- |
| **Router** | `mail` | Resolves addresses (lists, queues, identities) and delivers messages to beads [internal/mail/router.go:37-41](). |
| **Mailbox** | `mail` | Manages identity-specific message retrieval and acknowledgment (reading/deleting) [internal/mail/mailbox.go:34-48](). |
| **Tmux** | `tmux` | Low-level wrapper for session creation, health checks, and process signaling [internal/tmux/tmux.go:183-185](). |
| **Daemon** | `daemon` | Background watchdog that processes `LIFECYCLE:` mail requests to restart or shutdown sessions [internal/daemon/lifecycle.go:41-104](). |
| **Witness/Refinery Manager** | `witness`, `refinery` | High-level managers that orchestrate starting agents for specific rig roles within tmux [internal/witness/manager.go:34-36](), [internal/refinery/manager.go:38-42](). |
| **SessionManager** | `polecat` | Handles the specialized lifecycle of polecat workers, including branch naming and worktree management [internal/polecat/session_manager.go:43-47](). |

Sources: [internal/mail/router.go:37-44](), [internal/mail/mailbox.go:34-48](), [internal/tmux/tmux.go:183-185](), [internal/daemon/lifecycle.go:41-104](), [internal/witness/manager.go:34-36](), [internal/refinery/manager.go:38-42](), [internal/polecat/session_manager.go:43-47]()

---

