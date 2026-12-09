<!-- source: DeepWiki mcp.deepwiki.com · repo yetone/magpie · page 5 Agent Integration · fetched 2026-11-28 -->

# Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/reference.md](docs/reference.md)
- [docs/subsystems/agent-wiring.md](docs/subsystems/agent-wiring.md)
- [internal/agent/agent.go](internal/agent/agent.go)
- [internal/agent/agents.go](internal/agent/agents.go)
- [internal/agent/applied.go](internal/agent/applied.go)
- [internal/agent/claude.go](internal/agent/claude.go)
- [internal/agent/codex.go](internal/agent/codex.go)
- [internal/agent/wsl.go](internal/agent/wsl.go)
- [internal/agent/wsl_more_test.go](internal/agent/wsl_more_test.go)
- [internal/agentenv/agentenv.go](internal/agentenv/agentenv.go)
- [site/i18n.js](site/i18n.js)
- [site/public/docs/ja/privacy.html](site/public/docs/ja/privacy.html)
- [site/public/docs/ja/start.html](site/public/docs/ja/start.html)
- [site/public/docs/privacy.html](site/public/docs/privacy.html)
- [site/public/docs/start.html](site/public/docs/start.html)
- [site/public/docs/zh/privacy.html](site/public/docs/zh/privacy.html)
- [site/public/docs/zh/start.html](site/public/docs/zh/start.html)
- [site/public/index.html](site/public/index.html)
- [site/stable.test.mjs](site/stable.test.mjs)
- [site/worker.js](site/worker.js)
- [site/worker.test.mjs](site/worker.test.mjs)
- [site/wrangler.jsonc](site/wrangler.jsonc)

</details>



This page outlines how magpie discovers, inspects, and reconfigures AI coding agents across the host machine, routes them through the local gateway, and manages multi-agent snapshots via profiles. Magpie connects a coding agent to its gateway by editing the agent's own configuration file, setting the endpoint, the key `magpie-<agent>`, and the model in the agent's native format [docs/subsystems/agent-wiring.md:3-6]().

For detailed technical specifications, refer to the child pages:
- [Agent Definitions & Detection](#5.1)
- [Surgical Config Editing](#5.2)
- [Profiles](#5.3)
- [Per-Agent Adapters](#5.4)
- [WSL & Cross-Platform Agent Discovery](#5.5)

---

## 5.1. Agent Definitions & Detection

Magpie models every supported coding agent as an `Agent` struct defined in `[internal/agent/agent.go:122-149]`. Each agent specification defines configuration paths, detection binaries, tunable fields (such as model and reasoning effort), and lifecycle hooks like `Sync`, `Unwire`, and `Join` [docs/subsystems/agent-wiring.md:15](). The central registry in `[internal/agent/agents.go:130-148]` enumerates all known client agents via `All()` and tracks active user agents via `Clients()` [docs/subsystems/agent-wiring.md:17]().

To protect user configurations from external overwrites, magpie maintains an `applied.json` audit ledger (`[internal/agent/applied.go:34-40]`) that tracks the last values explicitly written by magpie. The `Drift()` engine (`[internal/agent/applied.go:166-196]`) compares current on-disk settings with this ledger to detect unwired, replaced, or unreachable states [docs/subsystems/agent-wiring.md:19]().

For details, see [Agent Definitions & Detection](#5.1).

Title: "Agent Registry and Drift Detection Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentRegistry["AgentRegistryService"]
        DriftChecker["DriftAndAuditEngine"]
        AgentConfig["AgentConfigFile"]
    end

    subgraph "Code Entity Space"
        AgentAll["agent.All() in internal/agent/agents.go:130"]
        AgentDrift["agent.Agent.Drift() in internal/agent/applied.go:166"]
        AppliedLoad["agent.appliedLoad() in internal/agent/applied.go:45"]
        FieldGet["agent.Field.Get() in internal/agent/agent.go:104"]
    end

    AgentRegistry --> AgentAll
    DriftChecker --> AgentDrift
    AgentDrift --> AppliedLoad
    AgentConfig --> FieldGet
```

Sources:
- `docs/subsystems/agent-wiring.md:11-23`
- `internal/agent/agent.go:104-149`
- `internal/agent/agents.go:130-148`
- `internal/agent/applied.go:34-196`

---

## 5.2. Surgical Config Editing

To update agent settings without destroying user comments, indentation, or custom configuration blocks, magpie relies on specialized editing primitives located in `internal/edit`. Because agents use diverse configuration formats—including JSON (`.json`, `.jsonc`), TOML (`config.toml`), YAML, and environment files (`.env`)—magpie provides format-aware manipulation functions such as `edit.GetJSON`, `edit.SetJSON`, `edit.GetTOMLTop`, and atomic writing routines [docs/reference.md:43-45]().

When routing an agent through the gateway or resetting it to factory defaults, magpie stashes original configurations in `stash.json` (`[docs/subsystems/agent-wiring.md:20-21]`) and performs atomic writes to ensure configuration files are never left in a corrupted or partially written state.

For details, see [Surgical Config Editing](#5.2).

Title: "Surgical Editing Pipeline"
```mermaid
graph TD
    subgraph "Natural Language Space"
        ConfigEditor["ConfigEditorService"]
        JSONHandler["JSONFileEditor"]
        TOMLHandler["TOMLFileEditor"]
    end

    subgraph "Code Entity Space"
        GetJSONFunc["edit.GetJSON in internal/agent/claude.go:145"]
        SetJSONFunc["edit.SetJSON in internal/agent/claude.go:145"]
        SetTOMLFunc["edit.GetTOMLTop in internal/agent/agents.go:113"]
    end

    ConfigEditor --> JSONHandler
    ConfigEditor --> TOMLHandler
    JSONHandler --> GetJSONFunc
    JSONHandler --> SetJSONFunc
    TOMLHandler --> SetTOMLFunc
```

Sources:
- `docs/subsystems/agent-wiring.md:20-23`
- `docs/reference.md:43-45`
- `internal/agent/agents.go:113-113`
- `internal/agent/claude.go:145-145`

---

## 5.3. Profiles

Magpie supports named snapshots of agent configurations via dedicated profile management logic. A profile maps compound identifiers to specific configuration values across detected agents. 

Users can capture their active multi-agent setup, persist named profiles into ledger files, and restore or switch configurations across all detected agents in a single unified operation [docs/reference.md:81-84]().

For details, see [Profiles](#5.3).

Title: "Profile Snapshot and Application Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        ProfileManager["ProfileManager"]
        Snapshotter["CurrentStateSnapshot"]
        Applier["ProfileApplicationEngine"]
    end

    subgraph "Code Entity Space"
        AgentValues["agent.Agent.Values() in internal/agent/agent.go"]
        AgentApply["agent.Agent.Apply() in internal/agent/applied.go:100"]
    end

    ProfileManager --> Snapshotter
    ProfileManager --> Applier
    Snapshotter --> AgentValues
    Applier --> AgentApply
```

Sources:
- `docs/reference.md:81-84`
- `internal/agent/agent.go:122-149`
- `internal/agent/applied.go:100-130`

---

## 5.4. Per-Agent Adapters

Magpie bundles adapters for a wide catalog of supported agents—including Claude Code, Codex, Gemini CLI, DSH, OMP/FX/Hermes, Goose, Zed, VS Code / GitHub Copilot, Cline, Qoder, Kimi, Droid, ZCode, Hanako, Alma, AGY, Cursor Local, WorkBuddy, and AtomCode [docs/reference.md:88-101](). Each adapter defined in `[internal/agent/agents.go]()` maps configuration options to gateway base URLs, auth tokens, and model identifiers.

For details, see [Per-Agent Adapters](#5.4).

Title: "Per-Agent Adapter Routing"
```mermaid
graph TD
    subgraph "Natural Language Space"
        AdapterDispatcher["AdapterDispatcher"]
        ClaudeAdapter["ClaudeAdapter"]
        CodexAdapter["CodexAdapter"]
    end

    subgraph "Code Entity Space"
        ClaudeFunc["agent.claude() in internal/agent/agents.go:100"]
        CodexFunc["agent.codex() in internal/agent/agents.go:100"]
    end

    AdapterDispatcher --> ClaudeAdapter
    AdapterDispatcher --> CodexAdapter
    ClaudeAdapter --> ClaudeFunc
    CodexAdapter --> CodexFunc
```

Sources:
- `docs/reference.md:88-101`
- `internal/agent/agents.go:1-2079`
- `internal/agent/claude.go:26-40`

---

## 5.5. WSL & Cross-Platform Agent Discovery

For Windows environments utilizing Windows Subsystem for Linux (WSL), magpie provides cross-platform agent discovery (`[internal/agent/wsl.go:34-46]`) via process path lookups, WSL distribution rescanning, and automated path translation between Linux and Windows filesystems (`wslrun`).

For details, see [WSL & Cross-Platform Agent Discovery](#5.5).

Title: "WSL Discovery Pipeline"
```mermaid
graph TD
    subgraph "Natural Language Space"
        WSLDiscovery["WSLDiscoveryService"]
        PathTranslator["WindowsPathTranslator"]
    end

    subgraph "Code Entity Space"
        WslHomes["sessions.WSLHomes in internal/agent/agents.go:40"]
        WslRunning["sessions.WSLRunning in internal/agent/agents.go:41"]
    end

    WSLDiscovery --> WslHomes
    PathTranslator --> WslRunning
```

Sources:
- `internal/agent/agents.go:39-42`
- `internal/agent/wsl.go:34-46`

---

