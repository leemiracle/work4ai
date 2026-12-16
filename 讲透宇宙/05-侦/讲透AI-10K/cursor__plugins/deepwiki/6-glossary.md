<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · page 6 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor-plugin/marketplace.json](.cursor-plugin/marketplace.json)
- [README.md](README.md)
- [pstack/agents/poteto-agent.md](pstack/agents/poteto-agent.md)
- [pstack/skills/architect/SKILL.md](pstack/skills/architect/SKILL.md)
- [pstack/skills/arena/SKILL.md](pstack/skills/arena/SKILL.md)
- [pstack/skills/how/SKILL.md](pstack/skills/how/SKILL.md)
- [pstack/skills/interrogate/SKILL.md](pstack/skills/interrogate/SKILL.md)
- [pstack/skills/poteto-mode/SKILL.md](pstack/skills/poteto-mode/SKILL.md)
- [pstack/skills/reflect/SKILL.md](pstack/skills/reflect/SKILL.md)
- [pstack/skills/setup-pstack/SKILL.md](pstack/skills/setup-pstack/SKILL.md)
- [pstack/skills/why/SKILL.md](pstack/skills/why/SKILL.md)
- [third_party/tailscale/.cursor-plugin/plugin.json](third_party/tailscale/.cursor-plugin/plugin.json)
- [third_party/tailscale/CHANGELOG.md](third_party/tailscale/CHANGELOG.md)
- [third_party/tailscale/LICENSE](third_party/tailscale/LICENSE)
- [third_party/tailscale/README.md](third_party/tailscale/README.md)
- [third_party/tailscale/assets/logo.svg](third_party/tailscale/assets/logo.svg)
- [third_party/tailscale/skills/tailscale-setup/SKILL.md](third_party/tailscale/skills/tailscale-setup/SKILL.md)
- [third_party/x/.cursor-plugin/plugin.json](third_party/x/.cursor-plugin/plugin.json)
- [third_party/x/CHANGELOG.md](third_party/x/CHANGELOG.md)
- [third_party/x/LICENSE](third_party/x/LICENSE)
- [third_party/x/README.md](third_party/x/README.md)
- [third_party/x/assets/logo.svg](third_party/x/assets/logo.svg)
- [third_party/x/mcp.json](third_party/x/mcp.json)
- [third_party/x/skills/x-api-mcp-guide/SKILL.md](third_party/x/skills/x-api-mcp-guide/SKILL.md)

</details>



This glossary defines codebase-specific terms, domain concepts, jargon, abbreviations, and architectural patterns used across the Cursor plugins repository (`cursor/plugins`). It provides onboarding engineers with precise definitions, data flow insights, and code pointers.

Sources: [.cursor-plugin/marketplace.json:1-10](), [README.md:1-5]()

## Marketplace & Manifest Terms

### Marketplace Manifest
The central registry file located at `.cursor-plugin/marketplace.json` [.cursor-plugin/marketplace.json:1-10](). It defines the marketplace metadata, owner details, and an array of available official and third-party plugins with their names, source directories, and descriptions [README.md:3-5]().

### Plugin Manifest
A per-plugin metadata file located at `<plugin-dir>/.cursor-plugin/plugin.json` [README.md:3-4](). It declares the plugin name, version, author, category, keywords, and pointers to its component directories (such as `skills/`, `agents/`, and `rules/`) [pstack/.cursor-plugin/plugin.json:1-31]().

### `minClientVersions`
A gating mechanism in plugin manifests or marketplace entries that specifies the minimum required version of client hosts (such as `cursor`, `grokbot`, or `sand`) needed to load or execute specific plugin capabilities or integrations [third_party/tailscale/.cursor-plugin/plugin.json:1-9]().

### Harness Tree
A directory structure mirroring an official plugin tree (such as `pstack`) adapted for alternative agent runners like Claude Code, maintained via synchronization scripts and adapter shims [pstack/skills/poteto-mode/SKILL.md:11-12]().

**Natural Language to Code: Manifest and Registry Indexing**
Title: "Marketplace Loading Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        IDE[""Cursor IDE Startup""]
        CLI[""Plugin Installation""]
    end

    subgraph "Code Entity Space (.cursor-plugin/marketplace.json)"
        IDE -- "reads registry" --> MP[".cursor-plugin/marketplace.json"]
        CLI -- "validates source" --> MP
    end

    subgraph "Code Entity Space (Per-Plugin)"
        MP -- "resolves path" --> PJSON["plugin.json"]
        PJSON -- "loads assets" --> SKILLS["skills/ and agents/"]
    end
```
Sources: [.cursor-plugin/marketplace.json:1-10](), [README.md:1-5](), [pstack/.cursor-plugin/plugin.json:1-31](), [third_party/tailscale/.cursor-plugin/plugin.json:1-9]()

---

## Core Agent Systems & Protocols

### MCP (Model Context Protocol)
A standardized protocol used to connect coding agents and LLMs to external tools, databases, and third-party SaaS APIs via structured JSON-RPC messages over stdio or HTTP endpoints [third_party/x/mcp.json:1-10]().

### Hosted Placement
An architecture where the Model Context Protocol server is hosted remotely by a provider (e.g., `https://api.x.com/mcp`) rather than requiring a local bridge or local runtime installation [third_party/x/CHANGELOG.md:24-33](). This term is used interchangeably with "Hosted MCP".

### Dynamic Client Registration
An OAuth-based onboarding pattern where a plugin registers its client identity and callback URLs dynamically with a third-party service during initial connection to mint API credentials securely without hardcoded keys.

### Ralph Loop
An iterative, self-referential AI loop inspired by the "Ralph Wiggum technique" where an agent repeatedly evaluates a prompt or script via stop hooks until a defined completion promise or condition is met [README.md:14-14](). The `ralph-loop` plugin implements this.

### Andon
An operational control mechanism (derived from lean manufacturing) implemented within orchestration workflows to halt parallel execution immediately when a failure or blocker is detected, preventing downstream slop propagation. This is a core feature of the `orchestrate` plugin.

### Advisor Checkpoint
A structured intervention point managed by the `advisor` plugin where an agent pauses before major decisions, when encountering blockers, or prior to declaring completion to consult a higher-tier reasoning model [README.md:22-22](). The state of this checkpoint is stored in `.cursor/advisor/state.json`.

### The Algorithm (dyl-stack)
A core principle within the `dyl-stack` plugin, emphasizing root-cause analysis over symptom patches and a rigorous, verified delivery process [README.md:23-23](). It guides the agent's approach to problem-solving and code generation.

### Origin Native vs Mirror Repos
A distinction within the Cursor Origin API, where a "native" repository is created directly on Origin and has full read/write capabilities, while a "mirror" repository is a GitHub mirror with limited functionality (e.g., most write operations return `403`) [origin-apps/skills/origin-api/SKILL.md:34-39]().

Sources: [README.md:14-23](), [third_party/x/mcp.json:1-10](), [third_party/x/CHANGELOG.md:24-33](), [origin-apps/skills/origin-api/SKILL.md:34-39]()

---

## pstack Domain Concepts

### `poteto-mode`
The primary high-rigor orchestration skill in the `pstack` plugin [pstack/README.md:31-33](). It functions as a persistent sticky mode across chat turns, enforcing non-negotiable engineering rules, initializing todolists, and selecting matching playbooks [pstack/skills/poteto-mode/SKILL.md:1-36]().

### Playbook
A pre-defined sequence of operational steps for a specific task category (e.g., `bug-fix`, `refactoring`, `prototype`, `autonomous-run`) [pstack/README.md:52-78](). Playbooks are copied verbatim into the agent's task state upon invocation [pstack/README.md:83-86](). The `poteto-mode` skill selects the appropriate playbook based on the user's request.

### Arena
A design and code bakeoff runner managed by the `arena` skill [pstack/skills/architect/SKILL.md:31-33](). It spawns multiple distinct model runner instances in parallel to explore alternative architectural sketches and synthesizes their outputs into a single robust design package [pstack/skills/architect/SKILL.md:29-41](). The `architect` skill utilizes `arena` for design exploration.

### Swarm Verification
A parallel execution pattern enabled by the `swarm` skill where multiple subagents test hypotheses, run coverage matrices, or explore partitioned solution spaces concurrently [pstack/skills/poteto-mode/SKILL.md:23-23]().

### Statechart / TLA+ / TLC
Formal verification tooling integrated into `pstack` where agents author TLA+ specifications and run TLC model checkers (via Java runtime environments) to prove system invariants and explore state transitions.

### Code Judo
A design philosophy emphasizing leveraging existing framework primitives and type systems rather than writing custom wrappers or procedural boilerplate code. This is a principle within `pstack`.

### 1k-Line Rule
A harsh code-quality and maintainability threshold enforced by review subagents that flags overly complex modules or monolithic functions exceeding size and complexity limits. This is a principle within `thermos` and `pstack`.

### Principles Index
A structured set of foundational engineering constraints in `pstack` (e.g., Laziness Protocol, Foundational Thinking, Boundary Discipline) that agents must evaluate and cite when making architectural decisions [pstack/skills/poteto-mode/SKILL.md:37-60](). These principles are defined in individual `SKILL.md` files like `principle-laziness-protocol`.

**Natural Language to Code: pstack Mode Execution Flow**
Title: "pstack Execution and Playbook Routing"
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ[""/poteto-mode fix regression""]
        DESK[""Architect this module""]
    end

    subgraph "Code Entity Space (pstack/skills/poteto-mode/SKILL.md)"
        REQ -- "activates" --> MODE["Poteto Mode Skill"]
        MODE -- "selects playbook" --> PB["playbooks/bug-fix.md"]
    end

    subgraph "Code Entity Space (pstack/skills/architect/SKILL.md)"
        DESK -- "invokes" --> ARCH["Architect Skill"]
        ARCH -- "spawns runners" --> ARENA["Arena Skill"]
        ARENA -- "parallel eval" --> SUB["Task subagents"]
    end
```
Sources: [pstack/README.md:31-85](), [pstack/skills/poteto-mode/SKILL.md:1-60](), [pstack/skills/architect/SKILL.md:29-41]()

---

## Third-Party Integration Concepts

### Connection Code
A short-lived, single-use code provided by a third-party service (e.g., `x-money`) that a user enters into the Cursor client to authorize a connection, often part of an OAuth 2.1 + PKCE flow [third_party/x/skills/x-api-mcp-guide/SKILL.md:1-10]().

### Confirmation Token
A unique, time-sensitive token used in two-phase confirmation protocols, particularly for sensitive operations like financial transactions (e.g., in `eToro Trading`), requiring explicit user approval before execution.

### Idempotency Key
A unique value included in API requests to ensure that a request is processed only once, even if it is sent multiple times due to network issues or retries. This is crucial for transactional safety in integrations like `x-money`.

### Dynamic Client Registration
An OAuth-based onboarding pattern where a plugin registers its client identity and callback URLs dynamically with a third-party service during initial connection to mint API credentials securely without hardcoded keys.

### Entra ID
Microsoft Entra ID (formerly Azure Active Directory), an identity and access management service used for authenticating and authorizing users and applications, particularly for Microsoft 365 integrations (e.g., Outlook, OneDrive, SharePoint). OAuth flows for these integrations often leverage Entra ID.

### Tailnet
A private Tailscale mesh network connecting devices and MCP servers securely, configured via ACL grants, node attributes like `custom:grokbot`, and device postures [third_party/tailscale/README.md:1-10]().

### Owned-Data Discount
A commercial and architectural term referring to automatic developer tier pricing or starter credit grants applied when connecting proprietary platform MCPs (such as developer tool integrations).

### Credit Balance Mechanics
The real-time runtime monitoring pattern used by integrations like `x` to query endpoint usage credits (`get_usage_credits`) prior to executing expensive operations, preventing unauthorized billing or failures [third_party/x/skills/x-api-mcp-guide/SKILL.md:32-50]().

**Natural Language to Code: X MCP Credit Check Flow**
Title: "X MCP Credit Check Flow"
```mermaid
graph TD
    USER_ACTION[""User initiates X action""] --> AGENT[""Agent (e.g., GrokBot)""]
    AGENT -- "Calls get_usage_credits()" --> X_MCP_GUIDE[""third_party/x/skills/x-api-mcp-guide/SKILL.md""]
    X_MCP_GUIDE -- "Invokes GET /2/usage/credits" --> X_API[""X API (https://api.x.com/mcp)""]
    X_API -- "Returns {total_balance}" --> X_MCP_GUIDE
    X_MCP_GUIDE -- "Caches {credits}" --> AGENT
    AGENT -- "Checks {credits} vs. job cost" --> DECISION{""Is there enough credit?"}
    DECISION -- "Yes" --> EXECUTE_X_CALL[""Execute X API call""]
    DECISION -- "No" --> NOTIFY_USER[""Notify user: 'You have $0.00 in credits.'"""]
    NOTIFY_USER -- "Suggests console.x.com" --> USER_ACTION
```
Sources: [third_party/x/skills/x-api-mcp-guide/SKILL.md:32-50](), [third_party/x/CHANGELOG.md:5-10](), [third_party/tailscale/README.md:1-10]()