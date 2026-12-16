<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/oncall-kit · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/hero.svg](assets/hero.svg)

</details>



## Purpose and scope

On-Call Kit is a reference implementation for using Claude as an on-call assistant in a team incident channel. It is designed to investigate alerts, post evidence-linked first-pass diagnoses, propose fixes, verify recovery, and record lessons; humans decide what to do and when. The repository includes markdown skills, playbooks, templates, and a guided setup that drafts playbooks from a team’s incident history. [README.md:8-20]()

This page introduces the kit’s incident loop, the main repository artifacts, and its license. It links to pages on packaging and installation, Slack provisioning, and engineer onboarding; those pages cover their topics in detail.

Sources: [README.md:8-20]()

## The on-call loop

Claude is not the detector: existing alerting remains primary, and page-worthy alerts reach humans directly. Claude investigates alerts, shares grounded findings and proposed fixes, and watches for recovery. A human decides on mitigation and closes the incident; lessons from resolved incidents feed into later investigations. [README.md:63-65] [README.md:94-112] [README.md:118-125]()

**Diagram: From alert to learned lesson**

```mermaid
sequenceDiagram
    participant AlertChannel as "Watched alert channel"
    participant Triage as "triage skill"
    participant Human as "Human on-call"
    participant Lessons as "lessons.md"

    AlertChannel->>Triage: "Alert fires"
    Triage->>Triage: "Classify symptom and check context"
    Triage->>Human: "Post diagnosis with evidence links and proposed fix"
    Human->>Human: "Decide on mitigation and deploy"
    Triage->>Human: "Verify metrics return to baseline"
    Human->>Human: "Close incident"
    Triage->>Lessons: "Append what was learned"
    Lessons-->>Triage: "Inform a future investigation"
```

Sources: [README.md:94-112] [README.md:118-125]()

The loop’s natural-language stages map to named repository artifacts: `triage` handles diagnosis, `lessons.md` stores learning, and `handoff` produces the Monday-morning handoff. The optional `weather` routine provides standing status; `STACK.md` maps abstract capabilities to the tools available to a channel. [README.md:24-33] [README.md:118-125]()

**Diagram: On-call concepts and repository entities**

```mermaid
flowchart LR
    Alert as "Alert in watched channel"
    Diagnosis as "Grounded diagnosis"
    Triage as "triage skill"
    Playbooks as "Reference files"
    Lessons as "lessons.md"
    Handoff as "Monday-morning handoff"
    HandoffSkill as "handoff skill"
    Status as "Optional standing status"
    Weather as "weather skill"
    Bindings as "Tool capability mapping"
    Stack as "STACK.md"

    Alert --> Triage
    Triage --> Playbooks
    Triage --> Diagnosis
    Lessons --> Triage
    Lessons --> "Future investigation"
    Handoff --> HandoffSkill
    Status --> Weather
    Bindings --> Stack
```

Sources: [README.md:24-33] [README.md:118-125]()

## Repository map

The README describes the kit’s main concepts and routines, while the repository’s named artifacts include `CLAUDE.md`, `STACK.md`, `lessons.md`, and `templates/routines.md`. Skills are markdown instruction files that tell Claude how to perform a job; playbooks and templates provide reusable procedures and scaffolding. [README.md:18-20] [README.md:27-33] [README.md:63-65] [README.md:71-79] [README.md:118-125]()

| Area | Role in the kit |
|---|---|
| `CLAUDE.md` | States the division of labor: Claude gathers evidence, proposes, verifies, and communicates; humans decide on mitigation and timing. [README.md:63-65]() |
| `STACK.md` | Maps capabilities such as metrics, logs, paging, and code hosting to the tools connected to a channel. [README.md:24-29]() |
| `triage` and reference playbooks | Guide symptom classification, investigation, and evidence-linked diagnosis. [README.md:118-120]() |
| `lessons.md` | Accumulates lessons from resolved incidents for future investigations. [README.md:59-60] [README.md:124]() |
| `handoff` and `weather` | Support a Monday-morning handoff and optional standing status reporting. [README.md:122-125]() |
| `templates/routines.md` | Provides paste-ready routine definitions; routines can be scheduled or triggered. [README.md:71-79]() |

For details on how the kit is packaged and loaded, see [Plugin Packaging and Installation](#1.1). For owner-level Claude Tag and Slack setup, see [Claude Tag / Slack Provisioning](#1.2). For how engineers interact with `@Claude` in channel, see [Onboarding for Engineers](#1.3).

Sources: [README.md:18-20] [README.md:24-33] [README.md:59-65] [README.md:71-79] [README.md:118-125]()

## License and project status

The repository identifies itself as a reference implementation and says it is not maintained and is not accepting contributions. It includes an Apache License, Version 2.0. [README.md:13-14] [LICENSE:2-6]()

Sources: [README.md:13-14] [LICENSE:2-6]()

---

