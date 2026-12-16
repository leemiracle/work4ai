<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/oncall-kit · page 2 Agent Operating Rules · fetched 2026-11-22 -->

# Agent Operating Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)

</details>



## Purpose and scope

`CLAUDE.md` is the standing policy layer for on-call sessions: its rules apply to interactive requests, scheduled routines, and setup phases, and take precedence over convenience. This parent page summarizes how that policy governs the agent and its repo-backed artifacts; the child pages cover the read-only boundary and evidence and logging rules in detail. [CLAUDE.md:59-64]()

Sources: [CLAUDE.md:59-64]()

## Policy at a glance

The policy frames the agent’s role as investigation, diagnosis, recommendation, verification, and communication—not taking action in monitored systems. It also specifies how decisions and claims should be grounded, logged, and handled when uncertain. [CLAUDE.md:66-77]()

The first-run instructions establish an explicit consent gate: when `STACK.md` is absent, the agent explains the setup and waits for the user’s approval before probing connections or beginning Phase 0. [CLAUDE.md:17-57]()

Sources: [CLAUDE.md:17-57](), [CLAUDE.md:66-77]()

## From operating rules to code entities

This diagram connects the policy concepts to the files and artifacts named by `CLAUDE.md`. [CLAUDE.md:17-29](), [CLAUDE.md:61-77]()

**Policy concepts and named entities**

```mermaid
flowchart LR
    Rules["Standing rules"] --> Policy["CLAUDE.md"]
    FirstRun["First-run consent"] --> Stack["STACK.md"]
    FirstRun --> Phase0["Phase 0: Discover"]
    ReadOnly["Read-only outputs"] --> Lessons["lessons.md"]
    ReadOnly --> Paging["paging-log.md"]
    ReadOnly --> Shadow["eval/shadow-log.md"]
    ReadOnly --> PRs["Proposed diffs as PRs"]
    ReadOnly --> Weather["Bound weather report page"]
```

Sources: [CLAUDE.md:17-29](), [CLAUDE.md:61-77]()

## Artifacts and their policy role

The rules name repo files as sources of operational context and as destinations for specific outputs. `ONCALL.md` records policy and opt-ins; `STACK.md` is checked during first-run setup and is among the files to read at the start of an investigation. The listed log artifacts include `lessons.md`, `paging-log.md`, and `eval/shadow-log.md`. [CLAUDE.md:17-20](), [CLAUDE.md:73-85](), [CLAUDE.md:96-102](), [CLAUDE.md:126-127]()

**Inputs, decisions, and recorded outputs**

```mermaid
flowchart TD
    Oncall["ONCALL.md"] --> Decision["On-call decision"]
    Stack["STACK.md"] --> Investigation["Investigation"]
    Lessons["lessons.md"] --> Investigation
    Investigation --> Claims["Diagnosis and recommendation"]
    Decision --> Paging["paging-log.md"]
    Claims --> Lessons
    Claims --> Shadow["eval/shadow-log.md"]
    Decision --> PR["Proposed diffs as PRs"]
```

Sources: [CLAUDE.md:73-85](), [CLAUDE.md:96-102](), [CLAUDE.md:126-127]()

## Child pages

The rules establish the broad operating contract; the child pages explain its two key areas. **Read-Only Guarantee and Escalation Boundaries** covers the propose-don’t-act principle, the narrowly scoped alert-editor exception, degraded mode, tier ambiguity, and audit-trail expectations. For details, see [Read-Only Guarantee and Escalation Boundaries](#2.1).

**Evidence, Logging and Closed Gates** covers how the agent distinguishes linked evidence from hypotheses, handles flagged judgments and signal gaps, and records decisions and lessons. For details, see [Evidence, Logging and Closed Gates](#2.2). [CLAUDE.md:66-102]()

Sources: [CLAUDE.md:66-102]()

---

