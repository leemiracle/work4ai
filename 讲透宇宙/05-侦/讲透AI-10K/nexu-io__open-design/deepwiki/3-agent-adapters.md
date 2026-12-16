<!-- source: DeepWiki mcp.deepwiki.com · repo nexu-io/open-design · page 3 Agent Adapters · fetched 2026-11-19 -->

# Agent Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/agent-session-resume.ts](apps/daemon/src/agent-session-resume.ts)
- [apps/daemon/src/agents.ts](apps/daemon/src/agents.ts)
- [apps/daemon/src/analytics.ts](apps/daemon/src/analytics.ts)
- [apps/daemon/src/observability/run-terminal-lifecycle.ts](apps/daemon/src/observability/run-terminal-lifecycle.ts)
- [apps/daemon/src/run-retry-policy.ts](apps/daemon/src/run-retry-policy.ts)
- [apps/daemon/src/runtimes/defs/atomcode.ts](apps/daemon/src/runtimes/defs/atomcode.ts)
- [apps/daemon/src/runtimes/defs/grok-build.ts](apps/daemon/src/runtimes/defs/grok-build.ts)
- [apps/daemon/src/runtimes/env.ts](apps/daemon/src/runtimes/env.ts)
- [apps/daemon/src/runtimes/executables.ts](apps/daemon/src/runtimes/executables.ts)
- [apps/daemon/src/runtimes/launch.ts](apps/daemon/src/runtimes/launch.ts)
- [apps/daemon/src/runtimes/metadata.ts](apps/daemon/src/runtimes/metadata.ts)
- [apps/daemon/src/runtimes/prompt-budget.ts](apps/daemon/src/runtimes/prompt-budget.ts)
- [apps/daemon/src/runtimes/prompt-file.ts](apps/daemon/src/runtimes/prompt-file.ts)
- [apps/daemon/src/runtimes/registry.ts](apps/daemon/src/runtimes/registry.ts)
- [apps/daemon/src/runtimes/terminal-control.ts](apps/daemon/src/runtimes/terminal-control.ts)
- [apps/daemon/tests/agent-session-resume.test.ts](apps/daemon/tests/agent-session-resume.test.ts)
- [apps/daemon/tests/amr-session-resume.test.ts](apps/daemon/tests/amr-session-resume.test.ts)
- [apps/daemon/tests/analytics-env.test.ts](apps/daemon/tests/analytics-env.test.ts)
- [apps/daemon/tests/fixtures/fake-vela-continuation.ts](apps/daemon/tests/fixtures/fake-vela-continuation.ts)
- [apps/daemon/tests/observability/run-terminal-lifecycle.test.ts](apps/daemon/tests/observability/run-terminal-lifecycle.test.ts)
- [apps/daemon/tests/run-retry-policy.test.ts](apps/daemon/tests/run-retry-policy.test.ts)
- [apps/daemon/tests/runtimes/atomcode.test.ts](apps/daemon/tests/runtimes/atomcode.test.ts)
- [apps/daemon/tests/runtimes/env-and-detection.test.ts](apps/daemon/tests/runtimes/env-and-detection.test.ts)
- [apps/daemon/tests/runtimes/executables.test.ts](apps/daemon/tests/runtimes/executables.test.ts)
- [apps/daemon/tests/runtimes/helpers/test-helpers.ts](apps/daemon/tests/runtimes/helpers/test-helpers.ts)
- [apps/daemon/tests/runtimes/launch.test.ts](apps/daemon/tests/runtimes/launch.test.ts)
- [apps/daemon/tests/runtimes/open-design-amr-trace-env.test.ts](apps/daemon/tests/runtimes/open-design-amr-trace-env.test.ts)
- [apps/daemon/tests/runtimes/prompt-budget.test.ts](apps/daemon/tests/runtimes/prompt-budget.test.ts)
- [apps/daemon/tests/runtimes/prompt-file.test.ts](apps/daemon/tests/runtimes/prompt-file.test.ts)
- [apps/daemon/tests/runtimes/terminal-control.test.ts](apps/daemon/tests/runtimes/terminal-control.test.ts)
- [docs/agent-adapters.md](docs/agent-adapters.md)

</details>



The Agent Adapter layer is the core abstraction that allows Open Design (OD) to remain agent-agnostic. Instead of implementing an internal agentic loop, OD delegates the **entire agent loop**—model calls, tool use, context management, permission handling, and file operations—to external CLI tools installed on the user's machine. This delegation is managed primarily through the `apps/daemon/src/agents.ts` module [apps/daemon/src/agents.ts:2-15]().

The daemon’s responsibilities center on detecting these agent CLIs, translating OD’s structured prompt stack (consisting of Skills and Design Systems) into a compatible format, injecting required files or environment variables, and parsing the output streams to stream the agent’s response back into the web UI for real-time rendering. This approach leverages existing best-in-class agent implementations rather than reimplementing their complex logic [docs/agent-adapters.md:5-9]().

---

### Delegation Model

OD treats the agent adapter as a collaborative teammate with access to the project’s working directory (filesystem). At the start of a generation turn, the daemon spawns the chosen CLI binary with the current working directory rooted in the artifact folder, where `DESIGN.md`, `SKILL.md`, and associated asset directories reside. This model ensures the agent can read and write files directly, enabling powerful tooling scenarios like surgical edits and skill-based workflows.

#### System-Level Execution Flow

```mermaid
graph TD
    subgraph "Frontend_React"
        UI["UI"] -- "POST /api/runs" --> Daemon["Daemon"]
    end

    subgraph "Daemon_Layer"
        Daemon["Daemon (apps/daemon/src/server.ts)"] -- "detectAgents(), getAgentDef()" --> AgentRegistry["AgentRegistry (apps/daemon/src/runtimes/registry.ts)"]
        AgentRegistry -- "spawnEnvForAgent(), resolveAgentExecutable()" --> Spawn["Spawn (child_process.spawn)"]
        Spawn -- "Runs CLI with cwd -> project artifact dir" --> AgentCLI["AgentCLI (e.g., 'claude', 'codex')"]

        subgraph "Stream_Parsing_And_Protocols"
            AgentCLI -- "Stream output (e.g., 'claude-stream-json')" --> Parser["Parser (e.g., claude-stream.ts)"]
            Parser -- "Parsed AgentEvent objects" --> Daemon
        end

        Daemon -- "SSE events" --> UI
    end

    subgraph "Filesystem_CWD"
        AgentCLI -- "fs:read" --> SkillFiles["SkillFiles (SKILL.md)"]
        AgentCLI -- "fs:read" --> DesignFiles["DesignFiles (DESIGN.md)"]
        AgentCLI -- "fs:write" --> GeneratedArtifacts["GeneratedArtifacts"]
    end
```

Sources: [apps/daemon/src/agents.ts:2-15](), [docs/agent-adapters.md:5-9](), [apps/daemon/src/runtimes/registry.ts:80-82](), [apps/daemon/src/runtimes/env.ts:103-109]()

The above flow reflects how the natural language space (user input, skill prompts) is translated and streamed into code artifacts and filesystem changes—bridging language with code entities. For example, the `getAgentDef` call [apps/daemon/src/runtimes/registry.ts:90-91]() assists in binding the logical agent selection UI to CLI executable location and capabilities.

---

### Detection Strategy

Detecting which code-agent CLIs a user has installed is fundamental to providing a smooth experience. The daemon performs parallel detection runs on startup using the following signals:

1.  **PATH Scan:** Check system `PATH` plus well-known user toolchain directories (`~/.local/bin`, Homebrew, etc.) for known binaries using `resolveOnPath` [apps/daemon/src/runtimes/executables.ts:160-161]().
2.  **Binary Environment Overrides:** Detect explicit binary paths via environment variables such as `CLAUDE_BIN`, `CODEX_BIN`, or `CURSOR_AGENT_BIN` to allow custom binary location overrides [apps/daemon/src/runtimes/executables.ts:16-40]().
3.  **Local Profiles File:** Scan the user’s `~/.open-design/agents.local.json` file for custom agent profiles to enable user-controlled configuration via `readLocalAgentProfileDefs` [apps/daemon/src/runtimes/registry.ts:70-74]().

Detection marks whether the CLI is fully available and authenticated (e.g., presence of config directories and API keys), or if authentication is missing, prompting the user accordingly via specific auth guidance.

#### Detection Process Diagram

```mermaid
graph LR
    subgraph "Daemon_Detection_Logic (apps/daemon/src/runtimes/detection.ts)"
        Detect["detectAgents()"] -- "Checks PATH (process.env.PATH)" --> PathScan["resolveOnPath() (apps/daemon/src/runtimes/executables.ts)"]
        PathScan -- "CLI binaries found" --> AgentRegistry["AGENT_DEFS (apps/daemon/src/runtimes/registry.ts)"]
        Detect -- "Checks Environment Variables" --> EnvOverride["agentBinEnvKey() (apps/daemon/src/runtimes/executables.ts)"]
        Detect -- "Checks Local Profiles" --> LocalProfiles["readLocalAgentProfileDefs() (apps/daemon/src/runtimes/registry.ts)"]
    end

    EnvOverride -- "Overrides PATH lookup for specific agent" --> AgentRegistry
    LocalProfiles -- "Adds user-defined RuntimeAgentDef" --> AgentRegistry

    AgentRegistry -- "Provides RuntimeAgentDef" --> DetectedAgentDefs["DetectedAgentDefs (apps/daemon/src/runtimes/types.ts)"]
```

Sources: [apps/daemon/src/agents.ts:7-12](), [apps/daemon/src/runtimes/registry.ts:70-74](), [docs/agent-adapters.md:109-125](), [apps/daemon/src/runtimes/executables.ts:16-40](), [apps/daemon/src/runtimes/executables.ts:160-161]()

---

### Capability-Driven UI Degradation Model

Each agent adapter declares its feature capabilities via the `RuntimeAgentDef` data spec [docs/agent-adapters.md:34-67](), enabling the OD UI and daemon to adapt gracefully:

| Capability | Description | UI / Behavior Impact |
| :--- | :--- | :--- |
| `promptViaStdin` | Supports receiving the prompt through standard input [docs/agent-adapters.md:56]() | Enables multi-turn tool result injection without respawning |
| `promptViaFile` | Reads the composed prompt from a daemon-created temp file [docs/agent-adapters.md:57]() | Avoids OS-level `ARG_MAX` command line length limits |
| `streamFormat` | Declares the wire format (e.g., `claude-stream-json`, `acp-json-rpc`) [docs/agent-adapters.md:53]() | Determines which stream parser is attached to the process |
| `listModels` | Provides a command to discover available models dynamically [docs/agent-adapters.md:63]() | Populates the "Model" dropdown in Settings with live options |
| `authProbe` | Commands to check if the agent is logged in [docs/agent-adapters.md:62]() | Triggers "Login Required" UI states with specific guidance |

This infrastructure supports adapting the daemon-agent interaction and frontend rendering dynamically based on which CLI and adapter is active. For example, `spawnEnvForAgent` [apps/daemon/src/runtimes/env.ts:103-109]() ensures that environment-specific requirements (like Trae CLI cache directories or Claude Code API keys) are correctly injected into the child process.

Sources: [docs/agent-adapters.md:34-67](), [apps/daemon/src/runtimes/env.ts:103-109](), [apps/daemon/tests/runtimes/env-and-detection.test.ts:17-70]()

---

### Child Pages

For in-depth details on specific agent adapters and related components, see:

-   **[Adapter Catalog & Detection](#3.1)** — Runtime definitions in `apps/daemon/src/runtimes/defs/` (claude, codex, opencode, byok-opencode, cursor-agent, amr/vela, kimi, trae-cli, antigravity, grok-build, atomcode, pi, deepseek-harness, etc.), registry, executables/PATH detection, version policy, buildArgs, launch env, prompt budget.
-   **[Stream Protocols & Session Resume](#3.2)** — claude-stream-json parsing, structured stream tests, ACP JSON-RPC session handling and stdio MCP, agent session resume and stall/timeout classification, run diagnostics, and the web SSE provider.
-   **[Artifact Linting (Anti-Slop) & Craft Rules](#3.3)** — The grep-style anti-AI-slop linter and the craft/ reference library (typography, color, animation discipline, state coverage, accessibility baseline, RTL) and how skills opt in via od.craft.requires.
-   **[Mock Agents & Replay Harness](#3.4)** — The mocks/ replay-based mock CLI corpus: mock-agent.mjs, bin/ shims per agent, golden recordings, format libs, smoke and contract-check scripts, OD_MOCKS_TRACE, and use in daemon tests and local dev.

Sources: [apps/daemon/src/agents.ts:1-31](), [docs/agent-adapters.md:1-125](), [apps/daemon/src/runtimes/registry.ts:1-82](), [apps/daemon/src/runtimes/env.ts:1-400](), [apps/daemon/src/agent-session-resume.ts:1-528](), [apps/daemon/tests/agent-session-resume.test.ts:1-834](), [apps/daemon/src/run-retry-policy.ts:1-280](), [apps/daemon/tests/run-retry-policy.test.ts:1-516]()

---

