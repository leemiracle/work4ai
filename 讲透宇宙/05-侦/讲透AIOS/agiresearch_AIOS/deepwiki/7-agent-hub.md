<!-- source: DeepWiki mcp.deepwiki.com · repo agiresearch/AIOS · page 7 Agent Hub · fetched 2026-11-16 -->

# Agent Hub

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [scripts/README.md](scripts/README.md)
- [scripts/list_agents.py](scripts/list_agents.py)

</details>



This page covers the Agent Hub web frontend located in the `agenthub/` directory of the repository. Its purpose is to provide a browser-based interface to the AIOS Foundation agent marketplace, allowing users to browse, discover, and manage agents. For information about the programmatic agent discovery and management APIs used by the kernel, see **Agent Discovery and Management**. For agent execution and submission, see **Agent Execution**.

---

## Overview

The Agent Hub is a **Next.js** web application that serves as the frontend layer for the AIOS agent ecosystem. It communicates with the AIOS Foundation backend at `https://app.aios.foundation/` to list and surface available agents. The same foundation URL is used by the `AgentManager` class in the Cerebrum SDK when listing or downloading agents programmatically [scripts/list_agents.py:85-86]().

The frontend is separate from the AIOS kernel process. The kernel manages agent execution; the Agent Hub manages agent discovery and presentation [README.md:12-23]().

**Agent Hub relationship diagram:**

```mermaid
flowchart TD
    browser["Browser (User)"]
    agenthub["agenthub/ (Next.js App)"]
    foundation["app.aios.foundation (AIOS Foundation Server)"]
    agentmanager["AgentManager (cerebrum.manager.agent)"]
    kernel["AIOS Kernel (runtime/launch.py)"]
    cache["User Cache (~/.cache/cerebrum/)"]

    browser --> agenthub
    agenthub --> foundation
    agentmanager --> foundation
    agentmanager --> cache
    kernel --> agentmanager
```

Sources: [scripts/list_agents.py:85-98](), [README.md:12-23]()

---

## Technology Stack

The Agent Hub frontend uses a modern web stack designed for responsive agent visualization and marketplace interactions.

| Component | Detail |
|-----------|--------|
| Framework | Next.js |
| Language | TypeScript (`.ts`, `.tsx`) |
| SDK Integration | Cerebrum (AIOS SDK) |
| Registry | AIOS Foundation Marketplace |

The system distinguishes between the **AHM (Agent Hub Machine)**, which hosts the marketplace, and the **AUM (Agent UI Machine)**, which provides the interface for interacting with agents [README.md:63-64]().

---

## Pages and UI Components

The Agent Hub frontend is organized around two primary pages:

| Page | Purpose |
|------|---------|
| **Hero** | Landing/marketing page introducing the AIOS agent platform and its dual-component model (Kernel + SDK) [README.md:12-20](). |
| **Products** | Browsable catalog of agents available on the AIOS Foundation marketplace, categorized by author and version [scripts/list_agents.py:87-94](). |

These pages are implemented as Next.js page components within the `agenthub/` directory.

---

## Relationship to AIOS Foundation

The AIOS Foundation (`https://app.aios.foundation/`) is the central registry for agents. The Agent Hub frontend is the visual interface to this registry.

The same registry is queried programmatically via `AgentManager` in two contexts:

1. **CLI**: `aios agents list` (via `scripts/list_agents.py`) calls `AgentManager("https://app.aios.foundation/")` and invokes `list_available_agents()` to display available agents in the terminal [scripts/list_agents.py:85-86]().
2. **Agent Hub UI**: The Next.js frontend queries the same foundation server to render agent listings in the browser.

**Agent listing data flow:**

```mermaid
sequenceDiagram
    participant CLI as "aios agents list (scripts/list_agents.py)"
    participant AgentHub as "agenthub/ (Next.js)"
    participant AM as "AgentManager (cerebrum.manager.agent)"
    participant Foundation as "app.aios.foundation"
    participant Cache as "platformdirs.user_cache_dir('cerebrum')"

    CLI->>AM: "AgentManager(url).list_available_agents()"
    AM->>Foundation: "HTTP GET request"
    Foundation-->>AM: "agent list (agent_info['agent'])"
    AM-->>CLI: "online_agents dict"

    CLI->>Cache: "scan for .agent files via Path.glob()"
    Cache-->>CLI: "offline_agents versions"

    AgentHub->>Foundation: "HTTP request (direct)"
    Foundation-->>AgentHub: "agent catalog JSON"
```

Sources: [scripts/list_agents.py:23-72](), [scripts/list_agents.py:74-103]()

---

## Agent Identifier Format

Agents in the AIOS ecosystem are identified by a path-based naming convention visible in both the Agent Hub and the CLI tooling:

```
<author>/<agent-name>/<version>
```

For example, a listing from the foundation returns entries where `agent_info["agent"]` is a full path like `example/my-agent/0.0.1`. The `AgentManager` parses this by splitting on the last `/` to separate the agent path from the version [scripts/list_agents.py:88-94]().

Locally cached agents (Offline Agents) are stored under the user cache directory using `platformdirs` [scripts/list_agents.py:56]():

```
~/.cache/cerebrum/<author>/<agent-name>/agent_<version>.agent
```

The function `parse_version_from_filename` is used to extract the version string from these local `.agent` files [scripts/list_agents.py:12-21]().

---

## Separation of Concerns

The Agent Hub is purely a **discovery and presentation** layer. It does not submit or execute agents directly; that responsibility belongs to the AIOS kernel endpoints.

```mermaid
flowchart LR
    subgraph "Agent Hub (agenthub/)"
        hero["Hero Page"]
        products["Products Page"]
    end
    subgraph "AIOS Kernel (runtime/launch.py)"
        submit["/agents/submit"]
        status["/agents/{id}/status"]
    end
    subgraph "Cerebrum SDK"
        agentmanager["AgentManager"]
        cache["Local .agent cache"]
    end
    foundation["app.aios.foundation"]

    products --> foundation
    agentmanager --> foundation
    agentmanager --> cache
    submit -.-> agentmanager
```

The `AgentManager` class bridges discovery (from the foundation or local cache) and the agent factory used at execution time. The Kernel's `/agents/submit` endpoint leverages these managers to instantiate the requested agent version before scheduling it for execution [scripts/list_agents.py:1-10]().

Sources: [scripts/list_agents.py:1-10](), [README.md:63-65]()

---

