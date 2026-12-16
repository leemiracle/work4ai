<!-- source: DeepWiki mcp.deepwiki.com · repo cobusgreyling/loop-engineering · page 2 The Six Primitives · fetched 2026-11-19 -->

# The Six Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [docs/adopters.md](docs/adopters.md)
- [docs/primitives-matrix.md](docs/primitives-matrix.md)
- [docs/primitives.md](docs/primitives.md)
- [examples/grok/daily-triage.md](examples/grok/daily-triage.md)
- [examples/hermes/daily-triage.md](examples/hermes/daily-triage.md)
- [resources/sources.md](resources/sources.md)
- [templates/SKILL.md.loop-triage](templates/SKILL.md.loop-triage)

</details>



This page provides a high-level overview of the six fundamental building blocks used to engineer autonomous loops. In loop engineering, we move away from manual prompting and instead design systems that compose these primitives into a "minimal viable loop" [docs/primitives.md:89-91]().

A standard loop follows a predictable anatomy: it triggers on a **Schedule**, uses a **Triage Skill** to discover work, records its progress in **State**, isolates its environment via **Worktrees**, executes tasks using **Sub-agents** (Maker/Checker split), and interacts with external tools via **Plugins/Connectors** [docs/primitives.md:89-96]().

### From Natural Language to Code Entities

The following diagrams bridge conceptual loop design to the specific code symbols and commands found in the repository.

**Diagram: Anatomy of a Loop Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        ["Schedule"]
        ["Intent/Skills"]
        ["Memory"]
        ["Execution"]
    end

    subgraph "Code Entity Space"
        ["Schedule"] --> ["/loop 1d"]
        ["Schedule"] --> ["scheduler_create"]
        ["Schedule"] --> ["hermes cron"]
        
        ["Intent/Skills"] --> ["SKILL.md"]
        ["Intent/Skills"] --> ["loop-triage"]
        
        ["Memory"] --> ["STATE.md"]
        ["Memory"] --> ["loop-run-log.md"]
        
        ["Execution"] --> ["isolation: worktree"]
        ["Execution"] --> ["Task tool"]
        ["Execution"] --> ["delegate_task"]
    end
```
Sources: [docs/primitives.md:5-86](), [docs/primitives-matrix.md:5-13](), [examples/grok/daily-triage.md:7-9](), [examples/hermes/daily-triage.md:3-5]()

**Diagram: Tool-Specific Primitive Implementation**
```mermaid
graph LR
    subgraph "Grok"
        G1["/loop"]
        G2[".grok/skills/"]
        G3["Task tool"]
    end

    subgraph "Hermes"
        H1["hermes cron"]
        H2[".hermes/skills/"]
        H3["delegate_task"]
    end

    subgraph "Common File Substrate"
        F1["STATE.md"]
        F2["SKILL.md"]
        F3["LOOP.md"]
    end

    G1 & H1 --> F3
    G2 & H2 --> F2
    G3 & H3 --> F1
```
Sources: [docs/primitives-matrix.md:7-13](), [examples/hermes/daily-triage.md:3-5](), [examples/grok/daily-triage.md:18-22]()

---

## 1. Scheduling & Automations
The **Schedule** is the "heartbeat" of the loop. Without a recurring trigger, an agent run is merely a one-off session [docs/primitives.md:7-8](). Scheduling can be time-based (e.g., every 5 minutes or daily) or event-driven (e.g., reacting to a CI failure or webhook) [docs/primitives-matrix.md:7](), [examples/hermes/daily-triage.md:99-102]().

Key implementations include:
*   **Grok:** `/loop [interval]` or `scheduler_create` for durable tasks [docs/primitives-matrix.md:7]().
*   **Claude Code:** `/loop` or cron-based hooks [docs/primitives-matrix.md:7]().
*   **Hermes:** `hermes cron create` with optional `--deliver` channels [examples/hermes/daily-triage.md:33-39]().

For details, see [Scheduling & Automations](#2.1).

## 2. Worktrees
**Worktrees** provide parallelism without "merge hell." By using `git worktree` or equivalent isolation, multiple agents can work on the same repository simultaneously without colliding in the same directory [docs/primitives.md:20-22](). 

In tools like Grok, this is often invoked by passing `isolation: "worktree"` to sub-agents [docs/primitives-matrix.md:9](). The loop is responsible for creating these isolated checkouts and cleaning them up once the task is merged or abandoned [docs/primitives.md:26-27]().

## 3. Skills
**Skills** represent the persistent memory of *intent*. A skill is typically defined in a `SKILL.md` file located in tool-specific directories like `.grok/skills/` or `.hermes/skills/` [docs/primitives-matrix.md:10](). 

Skills encode project conventions, build commands, and domain knowledge [docs/primitives.md:32-37](). Without them, a loop re-derives project context from scratch on every run, leading to "intent debt" [docs/primitives.md:39-40]().

For details, see [Skills & State](#2.2).

## 4. Plugins & Connectors (MCP)
**Connectors** allow the loop to reach beyond the local filesystem. Most modern loops utilize the **Model Context Protocol (MCP)** to interact with external services [docs/primitives.md:54-55]().

Common uses include:
*   Reading and updating **Linear** or **Jira** tickets [docs/primitives.md:48]().
*   Creating branches and PRs on **GitHub** [docs/primitives.md:51]().
*   Posting status updates to **Slack**, **Discord**, or **Feishu** [docs/primitives.md:49](), [examples/hermes/daily-triage.md:5-6]().

For details, see [Plugins & Connectors (MCP)](#2.4).

## 5. Sub-agents (Maker/Checker)
The **Maker/Checker split** is the primary safety mechanism for autonomous loops. The agent that writes the code (the Maker) is often a poor judge of its own work; therefore, a separate **Verifier** agent (the Checker) must approve the changes [docs/primitives.md:58-61]().

This is implemented using tools like the `Task` tool in Grok or `delegate_task` in Hermes [docs/primitives-matrix.md:12](), [examples/hermes/daily-triage.md:68-70]().

For details, see [Sub-agents & the Maker/Checker Split](#2.3).

## 6. State & Memory
**State** provides the durable memory that LLMs lack across sessions. Loops must read from and write to a persistent store—usually a `STATE.md` file—to track what was tried, what failed, and what is currently awaiting human intervention [docs/primitives.md:73-82]().

**Diagram: State Flow in a Triage Loop**
```mermaid
graph LR
    A["Triage Skill"] -->|Reads| B["Project Context"]
    A -->|Writes| C["STATE.md"]
    D["Implementer Agent"] -->|Reads| C
    D -->|Updates| C
    C -->|Report| E["Human Engineer"]
```
Sources: [docs/primitives.md:80-86](), [templates/SKILL.md.loop-triage:21-39](), [examples/grok/daily-triage.md:26-44]()

For details, see [Skills & State](#2.2).

---

### Primitive Capability Mapping

| Primitive | Grok Build TUI | Claude Code | Hermes Agent |
| :--- | :--- | :--- | :--- |
| **Scheduling** | `/loop`, `scheduler_create` | `/loop`, cron | `hermes cron` |
| **Worktrees** | `isolation: "worktree"` | `git worktree` | `git worktree` via `--workdir` |
| **Skills** | `.grok/skills/SKILL.md` | `.claude/skills/SKILL.md` | `.hermes/skills/SKILL.md` |
| **Connectors** | `CallMcpTool` | MCP Plugins | `hermes mcp` / Home Channels |
| **Sub-agents** | `Task` tool | `.claude/agents/` | `delegate_task` |
| **State** | `STATE.md` | `AGENTS.md` | `STATE.md` / `hermes memory` |

Sources: [docs/primitives-matrix.md:5-13](), [examples/hermes/daily-triage.md:3-5]()

---

