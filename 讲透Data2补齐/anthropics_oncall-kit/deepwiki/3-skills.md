<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/oncall-kit · page 3 Skills · fetched 2026-11-22 -->

# Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/handoff/SKILL.md](skills/handoff/SKILL.md)
- [skills/oncall-setup/SKILL.md](skills/oncall-setup/SKILL.md)
- [skills/triage/SKILL.md](skills/triage/SKILL.md)
- [skills/weather/SKILL.md](skills/weather/SKILL.md)

</details>



## Purpose and scope

The `skills/` directory contains declarative `SKILL.md` files that describe the agent’s routines: when a routine applies, what context it reads, and how it proceeds. The skills operate under the standing rules in `CLAUDE.md`; this page introduces the routines and links to child pages for their details. [skills/triage/SKILL.md:15-25]() [skills/handoff/SKILL.md:13-18]() [skills/weather/SKILL.md:14-20]()

Sources: [skills/triage/SKILL.md:15-25]() [skills/handoff/SKILL.md:13-18]() [skills/weather/SKILL.md:14-20]()

## Skills at a glance

| Skill | When it is used | High-level role |
|---|---|---|
| `triage` | An alert fires, a routine detects an anomaly, or someone reports a problem. | Classifies a symptom, checks the relevant context and reference, and posts an evidence-grounded diagnosis with a proposed fix. [skills/triage/SKILL.md:1-9]() |
| `handoff` | The weekly routine runs or someone asks for a handoff or shift summary. | Prepares triage-ready context for the incoming on-call at the shift boundary. [skills/handoff/SKILL.md:1-7]() |
| `weather` | The weather routine runs or someone asks to update the report. | Maintains a standing status report and posts to the channel only when a defined event occurs. [skills/weather/SKILL.md:1-8]() |
| `oncall-setup` | A user wants to bootstrap on-call or has just installed the plugin. | Guides setup through gated phases, stopping at each phase’s gate and requiring sign-off before routines are activated. [skills/oncall-setup/SKILL.md:1-10]() |

Sources: [skills/triage/SKILL.md:1-9]() [skills/handoff/SKILL.md:1-7]() [skills/weather/SKILL.md:1-8]() [skills/oncall-setup/SKILL.md:1-10]()

## From request to routine

The skill descriptions connect natural-language requests or events to named skill entities. For example, reports such as “CI down?” map to `triage`, while “set up on-call” maps to `oncall-setup`. [skills/triage/SKILL.md:1-9]() [skills/oncall-setup/SKILL.md:1-10]()

**Diagram: Natural-language triggers and skill files**

```mermaid
flowchart LR
    A["Alert fires / 'CI down?'"] --> B["triage"]
    B --> C["skills/triage/SKILL.md"]
    D["'handoff' / shift summary"] --> E["handoff"]
    E --> F["skills/handoff/SKILL.md"]
    G["Weather routine / 'update the weather'"] --> H["weather"]
    H --> I["skills/weather/SKILL.md"]
    J["'set up on-call' / bootstrap request"] --> K["oncall-setup"]
    K --> L["skills/oncall-setup/SKILL.md"]
```

Sources: [skills/triage/SKILL.md:1-9]() [skills/handoff/SKILL.md:1-7]() [skills/weather/SKILL.md:1-8]() [skills/oncall-setup/SKILL.md:1-10]()

The routines also relate through their responsibilities: `oncall-setup` establishes the capability bindings and mined references that `triage` uses; `handoff` sweeps signals and incident history for a shift summary; and `weather` provides a separate, event-gated standing report. [skills/oncall-setup/SKILL.md:48-85]() [skills/oncall-setup/SKILL.md:95-131]() [skills/triage/SKILL.md:21-45]() [skills/handoff/SKILL.md:20-34]() [skills/weather/SKILL.md:35-42]()

**Diagram: Setup outputs and operational routines**

```mermaid
flowchart LR
    A["oncall-setup"] --> B["STACK.md"]
    A --> C["ONCALL.md"]
    A --> D["skills/triage/references/"]
    B --> E["triage"]
    C --> E
    D --> E
    F["pager / alert-channels / code / metrics"] --> G["handoff"]
    H["open incidents / build health / merge-queue / deploy lag"] --> I["weather"]
    J["ONCALL.md"] --> I
```

Sources: [skills/oncall-setup/SKILL.md:48-85]() [skills/oncall-setup/SKILL.md:95-131]() [skills/triage/SKILL.md:21-25]() [skills/handoff/SKILL.md:20-34]() [skills/weather/SKILL.md:35-42]() [skills/weather/SKILL.md:61-68]()

## Skill pages

### Triage

`triage` is the diagnosis routine: it loads policy, capability bindings, and known causes; classifies symptoms against available references; and posts a diagnosis with evidence and a proposed fix. For details, see [Triage Skill](#3.1). [skills/triage/SKILL.md:21-45]() [skills/triage/SKILL.md:109-117]()

Sources: [skills/triage/SKILL.md:21-45]() [skills/triage/SKILL.md:109-117]()

#### Triage reference playbooks

The skill identifies default references for test failures, merge queues, runner infrastructure, and deploy rollouts, while noting that setup may replace those defaults. For details, see [Triage Reference Playbooks](#3.1.1). [skills/triage/SKILL.md:27-40]()

Sources: [skills/triage/SKILL.md:27-40]()

### Handoff

`handoff` gathers shift-window information from the configured capabilities and `lessons.md`, then organizes it for the incoming on-call. For details, see [Handoff Skill](#3.2). [skills/handoff/SKILL.md:20-34]()

Sources: [skills/handoff/SKILL.md:20-34]()

### Weather

`weather` maintains a standing report page and applies event gates to decide when to post in the channel. For details, see [Weather Skill](#3.3). [skills/weather/SKILL.md:35-42]()

Sources: [skills/weather/SKILL.md:35-42]()

### Oncall-Setup

`oncall-setup` bootstraps the team’s configuration and routines through a gated setup process. Its phase map names Discover, Mine, Interview, Validate, and Install. For details, see [Oncall-Setup Skill](#3.4). [skills/oncall-setup/SKILL.md:1-10]() [skills/oncall-setup/SKILL.md:23-31]()

Sources: [skills/oncall-setup/SKILL.md:1-10]() [skills/oncall-setup/SKILL.md:23-31]()

---

