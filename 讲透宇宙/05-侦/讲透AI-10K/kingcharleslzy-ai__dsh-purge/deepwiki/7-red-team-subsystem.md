<!-- source: DeepWiki mcp.deepwiki.com · repo kingcharleslzy-ai/dsh-purge · page 7 Red Team Subsystem · fetched 2026-11-19 -->

# Red Team Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/redteam/index.js](lib/redteam/index.js)
- [lib/redteam/store-core.js](lib/redteam/store-core.js)
- [lib/redteam/tools.js](lib/redteam/tools.js)
- [presets/redteam/agent.cordis.yml](presets/redteam/agent.cordis.yml)

</details>



## Purpose and Scope

The Red Team Subsystem within `dsh-purge-community` provides an integrated, SQLite-backed penetration testing and offensive security framework for the DeepSeek Harness (DSH) environment. It equips agents with specialized combat roles, structured toolsets for reconnaissance and exploitation, engagement workspaces, and an evidence ledger to track findings. 

As a parent page, this document outlines the high-level architecture, engagement model, and integration of the red team subsystem with the DSH agent framework. For deep technical details, refer to the child pages:
- [Red Team Store, Tools, and Evidence Ledger](#7.1)
- [Red Team Skills and Preset Configuration](#7.2)

Sources: [lib/redteam/index.js:34-36](), [lib/redteam/store-core.js:4-9]()

---

## Subsystem Architecture

The subsystem bridges host-level infrastructure management with agent-plane execution. It is structured around four primary pillars: the SQLite-backed asset and vulnerability store, the agent tool definitions, the user interface (purge panel integration), and the skill execution engine.

```mermaid
graph TD
    subgraph "Host Plane"
        A["dsh-purge-redteam<br/>lib/redteam/index.js"] --> B["RedteamStore<br/>lib/redteam/store-core.js"]
        A --> C["Setup and Skills Bootstrap<br/>lib/redteam/index.js"]
    end
    subgraph "Agent Plane"
        D["dsh-purge-redteam-tools<br/>lib/redteam/tools.js"] --> E["Agent Preset<br/>presets/redteam/agent.cordis.yml"]
        E --> F["Combat Roles<br/>recon, assess, vuln-scan, exploit, internal"]
    end
    B -.-> D
    C -.-> E
```
*Figure 1: Red Team Subsystem Architecture mapping natural language components to code entities.*

Sources: [lib/redteam/index.js:34-53](), [lib/redteam/store-core.js:4-10](), [lib/redteam/tools.js:95-99](), [presets/redteam/agent.cordis.yml:1-15]()

---

## Engagement Model and DSH Framework Integration

The subsystem coordinates multi-agent engagements through strict root session isolation and concurrency controls. Rather than relying on global variables that risk cross-contamination between parallel targets, agents derive their engagement workspace via root session ancestry [lib/redteam/tools.js:10-15]().

```mermaid
graph TD
    SR["resolveRootSession<br/>lib/redteam/tools.js:154"] --> BS["bindings Map<br/>lib/redteam/tools.js:101"]
    BS --> EN["engagementId Workspace<br/>lib/redteam/store-core.js:7-8"]
    MA["maxAgentsNow<br/>lib/redteam/tools.js:123"] --> SL["redteam_agent_slot<br/>lib/redteam/tools.js:58-60"]
    SL --> CB["Subagent Concurrency Cap <= 3<br/>presets/redteam/agent.cordis.yml:58-60"]
```
*Figure 2: Execution and Dispatch Flow mapping session resolution and concurrency rules.*

### Core Integration Principles
- **Root Session Binding**: Child agents inspect their parent header chain (`session.header.parentSession`) to inherit the correct engagement context, ensuring parallel engagements do not corrupt each other's state [lib/redteam/tools.js:132-153]().
- **Concurrency Enforcement**: Concurrency is hardware-enforced via `maxAgentsNow()`, limiting active execution slots per target workspace to a maximum of 3 concurrent subagents [lib/redteam/tools.js:123-126](), [presets/redteam/agent.cordis.yml:58-60]().
- **Combat Roles**: The command agent delegates tasks across five distinct specialist roles (`recon`, `assess`, `vuln-scan`, `exploit`, and `internal`), each governed by specialized prompt instructions [presets/redteam/agent.cordis.yml:62-71]().

Sources: [lib/redteam/tools.js:10-172](), [presets/redteam/agent.cordis.yml:45-71]()

---

## Child Page References

For comprehensive technical specifications, explore the child pages:
- **[Red Team Store, Tools, and Evidence Ledger](#7.1)**: Covers `RedteamStore` SQLite architecture, engagement workspaces, vulnerability categorization, scoring rules, `dsh-purge-redteam-tools` implementation, `EvidenceLedger` semantic hashing (`ev_id`), and report export pipelines.
- **[Red Team Skills and Preset Configuration](#7.2)**: Covers the 23 red team skill definitions in `skills/redteam/`, combat role assignments, `agent.cordis.yml` preset composition, subagent concurrency limits, anchor-gate bootstrapping, and self-healing initialization workflows.

Sources: [lib/redteam/store-core.js:1-50](), [lib/redteam/tools.js:20-35](), [lib/redteam/index.js:16-32]()

---

