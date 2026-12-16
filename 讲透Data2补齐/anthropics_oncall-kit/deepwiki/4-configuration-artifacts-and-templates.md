<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/oncall-kit · page 4 Configuration Artifacts and Templates · fetched 2026-11-22 -->

# Configuration Artifacts and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [templates/ONCALL.md](templates/ONCALL.md)
- [templates/STACK.md](templates/STACK.md)
- [templates/routines.md](templates/routines.md)

</details>



This section provides an overview of the repository-backed state that the agent reads and writes, as well as the template scaffolds in `templates/` that seed them during the setup lifecycle. These artifacts decouple policy and capability wiring from agent code, ensuring that all thresholds, routing trees, and external vendor integrations are explicitly human-defined and controlled through pull requests.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Policy[""StandingOnCallPolicy""]
        Bindings[""CapabilityBindings""]
        Routines[""StandingRoutines""]
    end
    subgraph "CodeEntitySpace"
        F1[""templates/ONCALL.md""]
        F2[""templates/STACK.md""]
        F3[""templates/routines.md""]
        Logs[""lessons.md / paging-log.md""]
    end
    Policy --> F1
    Bindings --> F2
    Routines --> F3
    F1 -.-> Logs
    F2 -.-> Logs
```
Sources: `templates/ONCALL.md:1-142`, `templates/STACK.md:1-38`, `templates/routines.md:1-138`

## 4.1 ONCALL.md — Policy, Thresholds and Routing

`ONCALL.md` serves as the central standing policy file for an on-call rotation [templates/ONCALL.md:1-4]. Distributed as a scaffold in `templates/ONCALL.md`, it is populated during Phase 2 (Interview) of the setup pipeline [templates/ONCALL.md:6-8]. It defines incident lifecycles, paging criteria, severity norms, routing trees, and deploy window exemptions [templates/ONCALL.md:10-142]. Because this file dictates agent behavior and alerting thresholds, changes to it must go strictly through pull requests [templates/ONCALL.md:8].

```mermaid
graph TD
    subgraph "PolicyArtifact"
        ONCALL[""templates/ONCALL.md""]
    end
    subgraph "ExecutionRules"
        Lifecycle[""IncidentLifecycle""]
        Paging[""PagingCriteriaTable""]
        Routing[""RoutingTreeTable""]
    end
    ONCALL --> Lifecycle
    ONCALL --> Paging
    ONCALL --> Routing
```
Sources: `templates/ONCALL.md:1-142`

For details on the precise structure of paging criteria, severity norms, routing tables, and PR-only editing rules, see [ONCALL.md — Policy, Thresholds and Routing](#4.1).

Sources: `templates/ONCALL.md:1-142`

## 4.2 STACK.md — Capability Bindings

`STACK.md` manages the capability-to-vendor mapping for the kit [templates/STACK.md:1-5]. Generated during Phase 0 (Discover), it acts as the single file in the repository that explicitly names external vendor integrations such as Datadog, PagerDuty, GitHub, and Splunk [templates/STACK.md:6-17]. Agent skills reference abstract capabilities (e.g., `metrics`, `logs`, `pager`, `code`), while `STACK.md` resolves them to concrete tooling [templates/STACK.md:4-17].

```mermaid
graph TD
    subgraph "AbstractCapabilities"
        CapMetrics[""metrics""]
        CapPager[""pager""]
        CapCode[""code""]
    end
    subgraph "ConcreteBindings"
        StackFile[""templates/STACK.md""]
        VendorTool[""VendorConnections""]
    end
    CapMetrics --> StackFile
    CapPager --> StackFile
    CapCode --> StackFile
    StackFile --> VendorTool
```
Sources: `templates/STACK.md:1-38`

For details on how abstract capabilities map to concrete vendor tools, access posture restrictions, and how missing integrations are recorded as gaps, see [STACK.md — Capability Bindings](#4.2).

Sources: `templates/STACK.md:1-38`

## 4.3 Living Logs: lessons.md and paging-log.md

The agent maintains append-only living logs in the repository to track observational data and audit paging decisions. `lessons.md` captures log-tier observations, minor anomalies, and insights that do not trip severe paging thresholds, feeding directly into the morning sitrep. Meanwhile, `paging-log.md` records the complete audit trail of paging decisions, acknowledgments, and state transitions, structured with monthly rotation rules.

```mermaid
graph TD
    subgraph "LogArtifacts"
        Lessons[""lessons.md""]
        PagingLog[""paging-log.md""]
    end
    subgraph "ConsumingRoutines"
        Sitrep[""MorningSitrepRoutine""]
        Handoff[""WeeklyHandoff""]
    end
    Lessons --> Sitrep
    PagingLog --> Sitrep
    Sitrep --> Handoff
```
Sources: `templates/ONCALL.md:98-112`, `templates/routines.md:102-112`

For details on tagging conventions, monthly log rotation, and audit requirements, see [Living Logs: lessons.md and paging-log.md](#4.3).

Sources: `templates/ONCALL.md:98-112`, `templates/routines.md:102-112`

## 4.4 Routines Catalog

`templates/routines.md` provides paste-ready standing routine definitions that orchestrate recurring agent procedures within communication channels [templates/routines.md:1-10]. Standing work encompasses weekly handoffs, alert channel watching and triage, morning sitreps, and optional weather reports [templates/routines.md:54-122]. Routines maintain strict separation between schedule/location definitions and core policy logic [templates/routines.md:11-14].

```mermaid
graph TD
    subgraph "RoutineTemplates"
        RoutinesFile[""templates/routines.md""]
    end
    subgraph "StandingWork"
        W1[""WeeklyHandoff""]
        W2[""AlertWatchAndTriage""]
        W3[""MorningSitrep""]
        W4[""WeatherReport""]
    end
    RoutinesFile --> W1
    RoutinesFile --> W2
    RoutinesFile --> W3
    RoutinesFile --> W4
```
Sources: `templates/routines.md:1-138`

For details on scheduling parameters, cost budgeting, shadow period configurations, and disabling procedures, see [Routines Catalog](#4.4).

Sources: `templates/routines.md:1-138`

---

