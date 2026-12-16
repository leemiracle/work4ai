<!-- source: DeepWiki mcp.deepwiki.com · repo herdrdev/herdr · page 4 Agent Detection and Integration · fetched 2026-11-19 -->

# Agent Detection and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distribution/agent-detection/claude.toml](distribution/agent-detection/claude.toml)
- [distribution/agent-detection/codex.toml](distribution/agent-detection/codex.toml)
- [distribution/agent-detection/pi.toml](distribution/agent-detection/pi.toml)
- [docs/next/website/src/content/docs/agents.mdx](docs/next/website/src/content/docs/agents.mdx)
- [docs/next/website/src/content/docs/ja/agents.mdx](docs/next/website/src/content/docs/ja/agents.mdx)
- [docs/next/website/src/content/docs/ja/integrations.mdx](docs/next/website/src/content/docs/ja/integrations.mdx)
- [docs/next/website/src/content/docs/zh-cn/agents.mdx](docs/next/website/src/content/docs/zh-cn/agents.mdx)
- [docs/next/website/src/content/docs/zh-cn/integrations.mdx](docs/next/website/src/content/docs/zh-cn/integrations.mdx)
- [docs/versions/0.9.2/website/src/content/docs/agents.mdx](docs/versions/0.9.2/website/src/content/docs/agents.mdx)
- [docs/versions/0.9.2/website/src/content/docs/ja/agents.mdx](docs/versions/0.9.2/website/src/content/docs/ja/agents.mdx)
- [docs/versions/0.9.2/website/src/content/docs/zh-cn/agents.mdx](docs/versions/0.9.2/website/src/content/docs/zh-cn/agents.mdx)
- [src/config/sound.rs](src/config/sound.rs)
- [src/detect/manifest.rs](src/detect/manifest.rs)
- [src/detect/manifest/tests.rs](src/detect/manifest/tests.rs)
- [src/detect/manifests/claude.toml](src/detect/manifests/claude.toml)
- [src/detect/manifests/codex.toml](src/detect/manifests/codex.toml)
- [src/detect/manifests/pi.toml](src/detect/manifests/pi.toml)
- [src/detect/mod.rs](src/detect/mod.rs)

</details>



Herdr is designed to orchestrate multiple AI coding agents simultaneously by tracking their lifecycle and operational state directly within terminal panes. The system identifies which panes contain AI coding agents, monitors their status (`idle`, `working`, or `blocked`), and aggregates this information up to the workspace level. This design enables efficient multi-agent workflows by allowing users to focus on the panes requiring attention rather than manually polling all terminals [docs/next/website/src/content/docs/agents.mdx:6-8]().

Detection and tracking are managed through two complementary mechanisms:

- **Screen Heuristics and Detection Manifests:** Pattern matching against terminal buffer snapshots to infer agent state when official integrations are not present or unavailable [docs/next/website/src/content/docs/agents.mdx:16-45]().
- **Official Agent Integrations:** Lifecycle hooks and metadata reporting APIs, which offer authoritative and higher-fidelity state tracking [docs/next/website/src/content/docs/agents.mdx:46-56]().

This page provides a high-level overview of how Herdr identifies and integrates with AI coding agents. Detailed implementation and usage are delegated to child pages.

---

### Agent State Model

Central to agent tracking is the `AgentState` enum defined in `src/detect/mod.rs`. It classifies the current state of an agent's terminal pane into four possible states:

| State     | Description                                                      |
|-----------|------------------------------------------------------------------|
| `Idle`    | Agent has completed processing; prompt is visible and waiting.  |
| `Working` | Agent is actively processing or working on a task.              |
| `Blocked` | Agent is waiting for human input, blocked on a response.        |
| `Unknown` | Pane is a plain shell or an unrecognized program.               |

These states form the basis for UI notifications, wait conditions, and aggregated workspace status [src/detect/mod.rs:11-20](), [docs/next/website/src/content/docs/agents.mdx:12-13]().

Herdr centralizes agent state arbitration to reconcile potentially conflicting signals from screen heuristics and lifecycle hook integrations. Screen heuristics read the live bottom portion of a terminal pane's buffer and apply TOML manifest rules via `AgentManifest`, while official lifecycle hooks and socket APIs (`pane.report_agent`) provide direct, authoritative status updates [src/detect/manifest.rs:140-151](), [docs/next/website/src/content/docs/zh-cn/agents.mdx:148-154]().

#### Diagram: Agent Detection and Arbitration Flow

Title: Agent Detection and Arbitration Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["UserInteraction"]
        AgentAction["AgentStartsWorkOrBlocks"]
    end

    subgraph "Code Entity Space"
        PTY["PTYBufferLiveBottom"]
        Proc["ForegroundProcessGroup"]

        Manifest["AgentManifestTOML"]
        Heuristics["AgentDetectionLogicSrcDetectModRs"]
        
        Hooks["OfficialLifecycleHooks"]
        API["SocketApiPaneReportAgent"]

        TermState["TerminalStateArbitration"]
        Effective["EffectivePresentationUIState"]
    end

    User --> AgentAction
    AgentAction --> PTY
    AgentAction --> Proc
    
    PTY --> Manifest
    Proc --> Heuristics
    Manifest --> Heuristics
    
    Heuristics -- "AgentDetection" --> TermState
    Hooks -- "HookAuthority" --> TermState
    API -- "AgentMetadataReport" --> TermState
    
    TermState --> Effective
```

Sources: [src/detect/mod.rs:24-39](), [src/detect/manifest.rs:140-151](), [docs/next/website/src/content/docs/agents.mdx:41-45]()

---

### Screen Heuristics and Detection Manifests

When lifecycle hooks or explicit state reports are unavailable, Herdr falls back to screen heuristics to detect agent presence and state. This process periodically samples live terminal buffer text and matches it against rules defined in TOML detection manifests parsed by `AgentManifest` [src/detect/manifest.rs:140-151]().

Detection manifests are bundled within Herdr and can be updated automatically from remote sources or overridden locally via the platform config directory (`~/.config/herdr/agent-detection/<agent>.toml`) [docs/next/website/src/content/docs/agents.mdx:84-95](). Active manifests support hot-reloading and immediate server update commands.

For comprehensive technical details, see the child page: [Screen Heuristics and Detection Manifests](#4.1).

Sources: [src/detect/mod.rs:1-7](), [src/detect/manifest.rs:140-151](), [docs/next/website/src/content/docs/agents.mdx:84-95]()

---

### Official Agent Integrations

For a more reliable and feature-rich tracking experience, Herdr supports official integrations with many popular coding agents. These integrations provide lifecycle hooks and scripts (shell, JavaScript, Python, etc.) that interact with Herdr's API, continuously reporting agent state and session identifiers explicitly [docs/next/website/src/content/docs/ja/integrations.mdx:60-67]().

Features include versioned installation commands (`herdr integration install <name>`), support for custom metadata tokens, and state versioning for agents such as Claude, Codex, OpenCode, Pi, Kimi, Hermes, and Grok [docs/next/website/src/content/docs/ja/integrations.mdx:10-34]().

For details on setup, lifecycle hooks, assets, and agent versioning, see the child page: [Official Agent Integrations](#4.2).

Sources: [docs/next/website/src/content/docs/agents.mdx:16-45](), [docs/next/website/src/content/docs/ja/integrations.mdx:1-70]()

---

### Agent Session Resume

Herdr supports restoring agent sessions after server restarts by tracking session identifiers and paths reported by agents or integrations. Agents report `agent_session_id` or `agent_session_path`, which Herdr records in persistence structures to construct an `AgentResumePlan` [docs/next/website/src/content/docs/agents.mdx:46-58]().

This plan generates the exact command-line arguments required to resume the agent in its original conversational context, ensuring seamless restoration when configured via `resume_agents_on_restore` [docs/next/website/src/content/docs/ja/integrations.mdx:60-63]().

#### Diagram: Agent Session Resume Mapping

Title: Agent Session Resume Mapping

```mermaid
graph LR
    subgraph "Code Entity Space"
        Persisted["PersistedAgentSession"]
        SessionRef["AgentSessionRef"]
        Plan["AgentResumePlan"]
        
        Persisted -->|contains| SessionRef
        SessionRef -->|inputs to| Plan
    end

    subgraph "Natural Language Space"
        Claude["claudeResumeArgv"]
        Pi["piSessionArgv"]
        Copilot["copilotResumeArgv"]
    end

    Plan -->|generatesArgv| Claude
    Plan -->|generatesArgv| Pi
    Plan -->|generatesArgv| Copilot
```

Sources: [docs/next/website/src/content/docs/agents.mdx:50-51]()

For more on session tracking structures, validation, and resume argument rules, consult the child page: [Agent Session Resume](#4.3).

---

## Summary and Navigation

The **Agent Detection and Integration** subsystem of Herdr ensures robust identification, monitoring, and lifecycle management of AI coding agents running in real terminal panes. It balances heuristic screen pattern detection against official integration hooks, while enabling session persistence and multi-agent workflows [docs/next/website/src/content/docs/agents.mdx:6-15]().

To dive deeper, explore the following child pages:

- [Screen Heuristics and Detection Manifests](#4.1) — Covers terminal buffer scanning, TOML-based detection manifests, hot-reloading, and manifest update systems [docs/next/website/src/content/docs/agents.mdx:84-95]().
- [Official Agent Integrations](#4.2) — Details lifecycle hooks for major agents, asset management, `pane.report_agent` API usage, and versioning [docs/next/website/src/content/docs/ja/integrations.mdx:1-67]().
- [Agent Session Resume](#4.3) — Explains agent session ID/path tracking, `AgentResumePlan` construction, and restore configuration [docs/next/website/src/content/docs/agents.mdx:58-61]().

---

Sources:  
[src/detect/mod.rs:1-122](), [src/detect/manifest.rs:1-151](), [docs/next/website/src/content/docs/agents.mdx:6-95]()

---

