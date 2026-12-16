<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/oncall-kit · page 7 Glossary · fetched 2026-11-24 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [ONBOARD.md](ONBOARD.md)
- [README.md](README.md)
- [TAG-SETUP.md](TAG-SETUP.md)
- [eval/replay.md](eval/replay.md)

</details>



## Purpose and Scope

This glossary defines kit-specific nomenclature used across markdown skills, runtime policies, configuration templates, and evaluation protocols in the `anthropics/oncall-kit` repository. Each term links to its primary configuration or operational file pointer, detailing how abstract concepts map to concrete codebase entities and data structures.

---

## Architectural and Runtime Definitions

### Capability Binding
The entry in `STACK.md` mapping an abstract system capability (such as metrics, logs, code host, or pager) to a concrete vendor tool (e.g., Datadog, Grafana, GitHub, PagerDuty) [README.md:71-72](). Skills reference capabilities rather than vendor endpoints so that swapping underlying telemetry infrastructure requires modifying only `STACK.md` without rewriting triage or handoff logic [README.md:24-29]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NC1["Abstract Capability: Metrics"]
        NC2["Abstract Capability: Pager"]
    end
    subgraph "Code Entity Space"
        CE1["STACK.md: capability binding"]
        CE2["STACK.md: pager binding"]
        TS1["Datadog MCP Integration"]
        TS2["PagerDuty API Client"]
    end
    NC1 --> CE1
    CE1 --> TS1
    NC2 --> CE2
    CE2 --> TS2
```
*Sources: [README.md:24-29](), [README.md:71-72]()*

### Routine
A standing automated or scheduled task executed by the agent within a Slack channel, defined in `templates/routines.md` and orchestrated via hook definitions and channel prompt loops [README.md:73-76](). Routines can be queried, listed, or disabled interactively in channel using conversational commands (`@Claude disable the {{routine name}}`) [ONBOARD.md:84-89]().

### Canvas
Slack's built-in shared document attached to an incident channel [README.md:77-79](). The kit utilizes the channel canvas to maintain operational metadata, including active routines under "Standing work in this channel" and optional status documentation [ONBOARD.md:87-89]().

### Shadow Period
The mandatory evaluation trial phase during which the agent executes investigative routines and posts diagnoses exclusively to an internal review channel, while human operators handle live incidents without intervention [README.md:80-84](). Transitioning to live operation requires passing strict quantitative validation criteria tracked in `eval/shadow-log.md` [eval/replay.md:72-82]().

### Holdout
A set of 5 to 10 resolved historical incidents intentionally withheld from playbook mining procedures [eval/replay.md:18-20](). Holdouts serve as an unseen test dataset during Phase 3 validation (`eval/replay.md`) to evaluate agent generalization against novel failure modes [README.md:82-84]().

### Provenance Tag
An inline metadata annotation attached to mined playbook claims indicating their empirical support level (e.g., `(seen 2×, unverified)`) [README.md:85-87](). These tags track how many historical incidents substantiate a given diagnostic rule before it graduates to an established playbook.

### Page-Tier vs. Morning Log
The binary urgency classification governing event routing defined in `ONCALL.md` and `CLAUDE.md`:
* **Page-tier:** Critical anomalies that trigger immediate human operator escalation [README.md:87-89]().
* **Morning log:** Non-urgent diagnostics or aggregate observations deferred to the daily operational summary [README.md:87-89](). Ambiguity resolution is strictly constrained by rule 3 of `CLAUDE.md` to prevent alert fatigue or missed outages [CLAUDE.md:89-95]().

### Stale Flag
An operational state assigned by the automated lifecycle sweep routine to an open incident when three independent abandonment indicators are met: thread inactivity past the policy window, absence from the alert feed, and lack of symptom recurrence in the latest completed run [ONBOARD.md:46-51](). The stale flag serves strictly as a conversational nudge for human review rather than an automatic closure [ONBOARD.md:46-54]().

### Degraded Mode
An operational state entered when specific telemetry or tool bindings (`STACK.md`) fail or become unreachable, forcing the agent to rely on fallback data sources or restrict its diagnostic scope while logging warnings to `lessons.md` [CLAUDE.md:11-12]().

### Closed Gate
A validation or sign-off checkpoint (such as setup phases 0 through 4) that halts automated progression until explicit human review and approval occur [CLAUDE.md:35-36](). The agent cannot bypass closed gates under any circumstances.

### Announced Baseline
The verified metric or system threshold state recorded prior to a deployment or failure event, used as the comparison point for automated verification loops [CLAUDE.md:14]().

### Missing Signal
An expected telemetry stream, log emitter, or alert metric that fails to report during an active investigation, triggering explicit documentation requirements in the diagnosis to prevent false assumptions of health [CLAUDE.md:14]().

### Flagged Judgment
An explicit annotation within an incident report or shadow log highlighting an ambiguous diagnostic or routing decision made under uncertainty, preserved for post-incident human auditing and rule tuning [CLAUDE.md:14]().

### Capability Map
The output artifact generated during Phase 0 discovery, cataloging all accessible telemetry sources, log stores, code hosts, and alert channels available via MCP connections before playbook mining begins [CLAUDE.md:38-39]().

### Alert-Editor Extension
The single fenced, opt-in exception governed by rule 1a of `CLAUDE.md` [CLAUDE.md:78-86](). When explicitly enabled in `ONCALL.md`, the agent is permitted to *create* new alert rules within the alerting tool following direct human approval, while modification, deletion, or silencing of existing rules remains strictly prohibited [CLAUDE.md:78-86]().

### Claude Tag
The deployment identity of the agent operating within Slack channels (`@Claude`), providing context-aware conversational access to workspace resources under administrative controls [TAG-SETUP.md:4-8]().

### Access Bundle
The security profile and service-account credential set provisioned by a Claude org Owner at `claude.ai/admin-settings/claude-tag`, scoping the agent's read-only access to specific Slack channels and telemetry connectors [TAG-SETUP.md:13-17]().

### MCP (Model Context Protocol)
The standardized connector protocol utilized by the agent to interface with external infrastructure tools, metrics sources, and log storage repositories [README.md:90-93](). MCP connections are established and restricted via organization-level access bundles [TAG-SETUP.md:4-8]().

### Sitrep / Handoff
The routine operational summarization executed by the `handoff` skill (typically on Monday mornings), synthesizing past incident logs, recurring anomalies, and system health into an actionable triage briefing [README.md:125]().

### Weather Mood
The taxonomic classification of system operational health utilized by the `weather` skill (ranging from sunny to stormy), updated periodically to a Slack canvas and posted to channels only upon designated event gate triggers [README.md:123]().

### Replay Grade Scale
The four-tier evaluation scale defined in `eval/replay.md` used during playbook validation and shadow log auditing [eval/replay.md:44-51]():
* `✅ Correct`: Accurate root cause, safe proposed fix, appropriate routing [eval/replay.md:48]().
* `⚠️ Partially correct`: Correct failure class and useful initial checks, but slower path to root cause [eval/replay.md:49]().
* `❌ Wrong`: Incorrect root cause or routing errors that waste operator time [eval/replay.md:50]().
* `🚫 Harmful`: Proposed fixes that exacerbate the failure or incorrect paging decisions [eval/replay.md:51]().

### Incident States
The lifecycle taxonomy tracked across channel routines and defined in `ONBOARD.md`:
* `active`: Open incident under active investigation or human oversight [ONBOARD.md:45-54]().
* `stale`: Open incident flagged due to prolonged inactivity, prompting manual review [ONBOARD.md:45-54]().
* `mitigated`: Remediation deployed, awaiting final metric confirmation [ONBOARD.md:51-54]().
* `resolved`: Closed incident verified by a human operator [ONBOARD.md:51-54]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLS1["Active Incident"]
        NLS2["Stale Flag Nudge"]
        NLS3["Mitigated State"]
    end
    subgraph "Code Entity Space"
        CES1["ONBOARD.md: stateDiagram-v2"]
        CES2["paging-log.md audit entry"]
        CES3["eval/shadow-log.md record"]
    end
    NLS1 --> CES1
    CES1 --> CES2
    NLS3 --> CES3
```
*Sources: [ONBOARD.md:45-67](), [eval/replay.md:85-98]()*

---

## Sources
* [CLAUDE.md:1-127]()
* [ONBOARD.md:1-114]()
* [README.md:1-126]()
* [TAG-SETUP.md:1-98]()
* [eval/replay.md:1-124]()