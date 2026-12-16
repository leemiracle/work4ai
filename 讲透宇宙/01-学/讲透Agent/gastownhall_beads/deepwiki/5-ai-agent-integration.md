<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/beads · page 5 AI Agent Integration · fetched 2026-11-13 -->

# AI Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agent/workflows/resolve-beads-conflict.md](.agent/workflows/resolve-beads-conflict.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/scripts/proxied-cmd-test-shards.txt](.github/scripts/proxied-cmd-test-shards.txt)
- [AGENTS.md](AGENTS.md)
- [AGENT_INSTRUCTIONS.md](AGENT_INSTRUCTIONS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [PR_MAINTAINER_GUIDELINES.md](PR_MAINTAINER_GUIDELINES.md)
- [README.md](README.md)
- [cmd/bd/direct_mode.go](cmd/bd/direct_mode.go)
- [cmd/bd/onboard.go](cmd/bd/onboard.go)
- [cmd/bd/onboard_test.go](cmd/bd/onboard_test.go)
- [cmd/bd/prime.go](cmd/bd/prime.go)
- [cmd/bd/prime_proxied_integration_test.go](cmd/bd/prime_proxied_integration_test.go)
- [cmd/bd/prime_proxied_server.go](cmd/bd/prime_proxied_server.go)
- [cmd/bd/prime_test.go](cmd/bd/prime_test.go)
- [cmd/bd/swarm.go](cmd/bd/swarm.go)
- [cmd/bd/swarm_proxied_integration_test.go](cmd/bd/swarm_proxied_integration_test.go)
- [cmd/bd/swarm_proxied_server.go](cmd/bd/swarm_proxied_server.go)
- [cmd/bd/swarm_ready_fronts_test.go](cmd/bd/swarm_ready_fronts_test.go)

</details>



This parent wiki page provides an overview of how Beads is designed for AI-native development. It covers the Prime Single Source of Truth (SSOT) pattern, the Model Context Protocol (MCP) server, the recipe-based setup system, and multi-agent coordination patterns [README.md:15-25](), [AGENTS.md:121-160](). 

Beads treats AI agents as first-class citizens, providing structured JSON output, atomic claim mechanisms to prevent race conditions during parallel execution, and session completion protocols to guarantee work is tracked and pushed [README.md:15-25](), [AGENTS.md:121-160]().

For detailed instructions, architecture, and implementation specifics, refer to the child pages:
- [MCP Server (beads-mcp)](#5.1)
- [Agent Setup Recipes](#5.2)
- [Multi-Agent Coordination Patterns](#5.3)
- [Plugin System (Claude Code and Codex)](#5.4)

Sources: [README.md:15-25](), [AGENTS.md:121-160]()

---

## Prime SSOT Pattern

The `bd prime` command is the central mechanism for maintaining agent context [cmd/bd/prime.go:85-90](). It outputs essential Beads workflow context in an AI-optimized Markdown format tailored for AI agents and their task workflows [cmd/bd/prime.go:85-90]().

- **Adaptive Output**: Automatically detects MCP server presence (`isMCPActive()`) to provide either brief workflow reminders (~50 tokens in MCP mode) or a full CLI command reference (~1-2k tokens in standalone CLI mode) [cmd/bd/prime.go:91-94](), [cmd/bd/prime.go:156-162]().
- **Memory Injection**: Injects project-wide persistent memories stored via `bd remember "insight"`. Supports caps on the number or size of memories (`--max-memories`, `--max-memory-chars`) to stay within context length budgets [cmd/bd/prime.go:78-79](), [cmd/bd/prime.go:114-123]().
- **Stealth Mode**: Omits git commands from session close instructions when the `no-git-ops` configuration is enabled (`primeStealthMode`) [cmd/bd/prime.go:99-102](), [cmd/bd/prime.go:164-164]().
- **Custom Overrides**: Supports a `.beads/PRIME.md` file (`readCustomPrimeContent()`) to override the default workflow text while retaining memory injections [cmd/bd/prime.go:108-110](), [cmd/bd/prime.go:189-198]().

### Diagram: Prime SSOT Data Flow

Figure: Prime context assembly data flow involving detection, profiles, and memory formatting.

```mermaid
graph TD
    User["User/Agent Request"] --> Agent["AI Agent Context Window"]
    Agent -- "Triggers" --> PrimeCmd["cmd/bd/prime.go: primeCmd"]
    PrimeCmd --> MCPDetect["isMCPActive()"]
    PrimeCmd --> ProfileCfg["config.AgentProfile"]
    PrimeCmd --> CustomPrime["readCustomPrimeContent()"]
    PrimeCmd --> MemoryFetch["formatMemoriesForPrime()"]
    PrimeCmd --> OutputGen["outputPrimeContextWithOptions()"]
    OutputGen -- "Injected Into" --> Agent
```

Sources: [cmd/bd/prime.go:85-208]()

---

## MCP Server (`beads-mcp`)

The Model Context Protocol (MCP) Server is a Python-based service (`beads-mcp`) that enables AI models—such as Claude—to interact directly with the Beads issue database, providing a native, API-based interface to query, create, update, and claim issues without manual CLI steps [README.md:11]().

- **Tool Integration**: MCP exposes Beads operations as tools for AI agents, enabling workflow automation with real-time context sync.
- **Client Architecture**: MCP clients (`bd_client` and `bd_daemon_client`) coordinate between the MCP server and the `bd` CLI binary, ensuring state consistency.
- **Workspace Auto-Detection**: Automatically detects the active Beads workspace and repository context for accurate scoping.

For full installation instructions, configuration for Claude Desktop and VS Code, supported tools, and client architecture details, see **[MCP Server (beads-mcp)](#5.1)**.

Sources: [README.md:11]()

---

## Agent Setup Recipes

Beads features a recipe-based setup system via the `bd setup` command, injecting workflow instructions, hooks, and policy profiles into AI coding tools [README.md:38-41]().

- **Marker-Based Injection**: Uses integration markers (`<!-- BEGIN BEADS INTEGRATION -->`) to safely insert or update managed sections within agent instruction files like `AGENTS.md` or `CLAUDE.md` [AGENTS.md:160-161]().
- **Tool-Specific Recipes**: Supports a range of AI coding agents—including Claude Code, Cursor, Aider, Codex, Factory—with tailored setup instructions and lifecycle hook configurations [README.md:45-47]().
- **Profile Management**: Provides profiles (`conservative`, `minimal`, `team-maintainer`) configured via `config.AgentProfile` to control agent authority over git operations [cmd/bd/prime.go:102-106]().

### Diagram: Setup Recipe Workflow

Figure: Setup orchestration pipeline translating user configuration goals into agent instructions.

```mermaid
graph TD
    Goal["User Intent: Configure Agent Tools"] --> SetupCmd["cmd/bd/setup.go: setupCmd"]
    SetupCmd --> AgentsFile["config.AgentsFile()"]
    SetupCmd --> PrimeCmd["cmd/bd/prime.go: primeCmd"]
    SetupCmd --> InitCmd["cmd/bd/init.go: initCmd"]
```

For detailed recipes, supported tools, hook lifecycle management, and `bd prime`/`bd onboard` usage, see **[Agent Setup Recipes](#5.2)**.

Sources: [README.md:38-47](), [AGENTS.md:160-161](), [cmd/bd/prime.go:102-106](), [cmd/bd/onboard.go:58-60]()

---

## Multi-Agent Coordination Patterns

Beads supports coordination of multiple AI agents working concurrently across repositories and shared tasks [README.md:75-75](), [cmd/bd/swarm.go:22-27]().

- **Work Claiming**: The atomic `bd update <id> --claim` command allows one agent to claim a task, updating assignee and status in one step to prevent race conditions [README.md:75-75]().
- **Swarm Molecules**: Grouping agents into swarm molecules (`types.MolTypeSwarm`) enables distributed task swarm coordination [cmd/bd/swarm.go:22-27](), [cmd/bd/swarm.go:90-92]().
- **Ready Fronts**: The `bd swarm validate` command (`swarmValidateCmd`) analyzes dependency graphs to identify "waves" of parallel work (`ReadyFront`) that can be executed concurrently [cmd/bd/swarm.go:35-35](), [cmd/bd/swarm.go:135-155]().
- **Repo Context Routing**: Guarantees that AI agents operate on the correct Beads database across multi-repo environments.

For comprehensive patterns, claims management, leases, and multi-repo routing, see **[Multi-Agent Coordination Patterns](#5.3)**.

Sources: [README.md:75-75](), [cmd/bd/swarm.go:22-92](), [cmd/bd/swarm.go:135-155]()

---

## Plugin System (Claude Code and Codex)

Beads provides a shared plugin package (`plugins/beads`) allowing deep integration with AI coding environments [README.md:38-39]().

- **Shared Skill Tree**: Unified skill tree for Claude Code and Codex, reusing common commands and logic.
- **Lifecycle Hooks**: Integration with session events (`SessionStart`, `PreCompact`) to trigger `bd prime` context injections [cmd/bd/prime.go:95-96]().
- **`bd codex-hook` Command**: Dedicated CLI tool managing Codex-specific lifecycle interactions.
- **Project Assets**: Manages `.claude/` project assets and marketplace integration.

For full details on plugin architecture, lifecycle hook usage, and marketplace setup, see **[Plugin System (Claude Code and Codex)](#5.4)**.

Sources: [README.md:38-39](), [cmd/bd/prime.go:95-96]()

---

### Child Pages

- **[MCP Server (beads-mcp)](#5.1)** — The Python MCP server: installation, client configuration, available tools, bd_client architecture, workspace auto-detection.
- **[Agent Setup Recipes](#5.2)** — The recipe-based `bd setup` system injecting Beads instructions into AI coding tools; marker-based injection, profiles, `bd prime`, `bd onboard`, rules audit.
- **[Multi-Agent Coordination Patterns](#5.3)** — Work claiming, swarm molecules, leases/reclaim, agent beads and rigs, memory/context commands, cross-repo routing for multi-agent towns.
- **[Plugin System (Claude Code and Codex)](#5.4)** — The shared `plugins/beads` package: skill tree, Codex lifecycle hooks, `bd codex-hook`, marketplace entry, and `.claude/` project assets.

Sources:
- [README.md:1-130]()
- [AGENTS.md:1-162]()
- [cmd/bd/prime.go:85-208]()
- [cmd/bd/swarm.go:19-155]()
- [cmd/bd/onboard.go:41-107]()

---

