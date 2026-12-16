<!-- source: DeepWiki mcp.deepwiki.com · repo mattpocock/skills · page 9 Glossary · fetched 2026-12-01 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GLOSSARY.md](GLOSSARY.md)
- [docs/productivity/grilling.md](docs/productivity/grilling.md)
- [skills/engineering/ask-matt/SKILL.md](skills/engineering/ask-matt/SKILL.md)
- [skills/productivity/README.md](skills/productivity/README.md)
- [skills/productivity/grilling/SKILL.md](skills/productivity/grilling/SKILL.md)

</details>



## Purpose and scope

This page defines terms used by the skills repository and its workflows. It focuses on vocabulary established by the supplied repository glossary and skill descriptions; a citation points to the file and lines that support each definition. Where a term is named but its detailed definition is not present in those sources, that limitation is stated rather than inferred. [GLOSSARY.md:1-30](), [skills/engineering/ask-matt/SKILL.md:13-64](), [skills/productivity/grilling/SKILL.md:6-30]()

Sources: [GLOSSARY.md:1-30](), [skills/engineering/ask-matt/SKILL.md:13-64](), [skills/productivity/grilling/SKILL.md:6-30]()

---

## Core Architectural Concepts

These terms are part of the repository’s design and codebase-health vocabulary. The supplied sources identify `codebase-design` as the place to design a chosen deepening opportunity, but do not include its glossary or implementation details. The definitions below therefore distinguish what the available sources establish from details that require consulting that skill. [skills/engineering/ask-matt/SKILL.md:60-65]()

| Term | Definition | Code pointer |
|---|---|---|
| **Deep module** | A design term associated with the `codebase-design` vocabulary layer. The supplied sources do not define its module shape or provide a code example. | [skills/engineering/ask-matt/SKILL.md:62-65]() |
| **Seam** | A term used when describing a missing architectural boundary that makes a bug hard to lock down. The supplied sources do not specify a general seam definition. | [skills/engineering/ask-matt/SKILL.md:50-50]() |
| **Deepening opportunity** | A candidate for improving codebase architecture, surfaced by `/improve-codebase-architecture`. Choosing one generates an idea that can enter the main flow through `/grill-with-docs`; `/codebase-design` is identified as the place to design it. | [skills/engineering/ask-matt/SKILL.md:60-60]() |
| **Deletion test** | The supplied sources do not define this term. | — |

### Code Entity Space: Architectural Relationships

The diagram maps the architectural vocabulary actually connected by the available router description. It does not infer an implementation relationship between a deep module and a seam. [skills/engineering/ask-matt/SKILL.md:50-50](), [skills/engineering/ask-matt/SKILL.md:60-65]()

**Diagram: Architecture vocabulary and named skills**

```mermaid
graph TD
    Improve["/improve-codebase-architecture"] -- "Surfaces" --> Opportunity["Deepening opportunity"]
    Opportunity -- "Generates an idea for" --> Grill["/grill-with-docs"]
    Opportunity -- "Designed with" --> Design["/codebase-design"]
    Bug["Hard-to-lock-down bug"] -- "May indicate missing" --> Seam["Seam"]
```

Sources: [skills/engineering/ask-matt/SKILL.md:50-50](), [skills/engineering/ask-matt/SKILL.md:60-65]()

---

## Skills Framework & Execution

A **skill** is a named capability in the repository. The supplied sources show skills as Markdown files with frontmatter and identify `ask-matt` as a router over skills and flows. A **flow** is a path through skills; the router describes a main idea-to-ship flow, on-ramps that join it, and standalone or vocabulary-layer skills. [skills/engineering/ask-matt/SKILL.md:1-13]()

| Term | Definition | Code pointer |
|---|---|---|
| **Skill** | A named capability represented here by a `SKILL.md` file; for example, the `ask-matt` file has `name` and `description` frontmatter fields. | [skills/engineering/ask-matt/SKILL.md:1-7]() |
| **Flow** | A path through skills. The router distinguishes the main flow, on-ramps, standalone skills, and vocabulary layers. | [skills/engineering/ask-matt/SKILL.md:13-13]() |
| **Bucket** | A repository grouping used to organize skills. The supplied repository glossary describes skills as organized into buckets, but the provided excerpt does not enumerate the bucket names. | [GLOSSARY.md:1-3]() |
| **Promoted / non-promoted** | These labels are requested repository vocabulary, but their distribution rules are not defined in the supplied files. | — |
| **User-invoked vs model-invoked** | The productivity README distinguishes user-invoked skills, reachable when typed, from model-invoked skills, reachable by the model or user. It gives `disable-model-invocation: true` and Codex’s `policy.allow_implicit_invocation: false` as user-invocation controls. | [skills/productivity/README.md:5-19]() |
| **Smart zone** | The approximate context-window region—about 150k tokens on state-of-the-art models—in which the router says the model still reasons sharply. | [skills/engineering/ask-matt/SKILL.md:36-40]() |
| **Phase boundary** | A point at which a workflow can be compacted and continued. The router says to use the nearest phase boundary if a session approaches the smart-zone limit before `/to-tickets`; it does not define a complete list of boundaries in the supplied excerpt. | [skills/engineering/ask-matt/SKILL.md:38-40]() |
| **Handoff** | A workflow step used to carry learning between an original idea thread and a prototype in its own directory. The supplied source does not specify the handoff document format. | [skills/engineering/ask-matt/SKILL.md:20-23]() |

### Code Entity Space: Router and Invocation

The diagram connects repository terms to the skill files and named workflow steps that appear in the supplied sources. [skills/engineering/ask-matt/SKILL.md:1-4](), [skills/engineering/ask-matt/SKILL.md:13-40](), [skills/productivity/README.md:5-19]()

**Diagram: Skill invocation and flow routing**

```mermaid
graph TD
    AskMatt["skills/engineering/ask-matt/SKILL.md"] -- "Routes through" --> Flow["Flow"]
    Flow -- "Includes" --> GrillWithDocs["/grill-with-docs"]
    Flow -- "May branch to" --> Prototype["/prototype"]
    Flow -- "May continue to" --> ToSpec["/to-spec"]
    ToSpec -- "Continues to" --> ToTickets["/to-tickets"]
    ToTickets -- "Leads to" --> Implement["/implement"]
    UserInvoked["User-invoked skill"] -- "Requires explicit user reachability" --> DisableFlag["disable-model-invocation: true"]
    UserInvoked -- "Codex policy example" --> OpenAIYaml["policy.allow_implicit_invocation: false"]
    ModelInvoked["Model-invoked skill"] -- "Example" --> Grilling["skills/productivity/grilling/SKILL.md"]
```

Sources: [skills/engineering/ask-matt/SKILL.md:1-4](), [skills/engineering/ask-matt/SKILL.md:13-40](), [skills/productivity/README.md:5-19]()

---

## Grilling & Planning Primitives

`grilling` is an interview loop for reaching shared understanding before acting. It models a subject as a design tree, asks questions from the current frontier in rounds, and separates fact-finding from decisions for the user. The session is not complete merely because the frontier is empty: the user must confirm shared understanding before the agent acts. [skills/productivity/grilling/SKILL.md:6-30](), [docs/productivity/grilling.md:3-5](), [docs/productivity/grilling.md:21-31]()

| Term | Definition | Code pointer |
|---|---|---|
| **Grilling** | An interview that stress-tests a plan, decision, or idea before action. The model-invoked `grilling` skill is commonly run by wrapper skills. | [docs/productivity/grilling.md:3-19]() |
| **Design tree** | A model of the subject in which each decision can have dependent decisions branching from it. | [skills/productivity/grilling/SKILL.md:6-6]() |
| **Frontier** | The decisions whose prerequisites are settled and can therefore be asked without guessing at unresolved answers. | [skills/productivity/grilling/SKILL.md:8-8]() |
| **Round** | One pass that asks the whole frontier. Questions that depend on one another belong in different rounds. | [skills/productivity/grilling/SKILL.md:8-8](), [skills/productivity/grilling/SKILL.md:24-26]() |
| **Confirmation gate** | The requirement to wait for the user to confirm shared understanding after the frontier is empty, before acting on the result. | [skills/productivity/grilling/SKILL.md:30-30]() |
| **Decision ticket** | A `wayfinder` unit: a child issue of a `wayfinder:map` containing a question whose resolution is a decision, not an implementation slice. | [GLOSSARY.md:15-16]() |
| **Tracer-bullet ticket** | The router says `/to-tickets` splits a spec into tracer-bullet tickets, each declaring blocking edges. The supplied sources do not define the ticket’s implementation shape. | [skills/engineering/ask-matt/SKILL.md:24-30]() |
| **Task graph** | The representation `/implement-spec` uses for tickets and their dependencies. Implementer subagents work across the ready frontier. | [skills/engineering/ask-matt/SKILL.md:24-30]() |
| **Integration branch** | The branch on which `/implement-spec` lands work from its parallel implementer subagents. | [skills/engineering/ask-matt/SKILL.md:27-30]() |
| **Spec** | A plan produced by `/to-spec` from a settled thread for a multi-session build, before `/to-tickets` splits it into tickets. | [skills/engineering/ask-matt/SKILL.md:24-27]() |

Facts needed to answer a grilling question are the agent’s responsibility: the skill directs it to dispatch a sub-agent for environmental fact-finding rather than asking the user. Decisions remain with the user. The skill’s documented question format numbers each question and presents a recommendation; the user answers before the next round. [skills/productivity/grilling/SKILL.md:10-28](), [docs/productivity/grilling.md:21-31]()

Sources: [skills/productivity/grilling/SKILL.md:6-30](), [docs/productivity/grilling.md:3-31](), [skills/engineering/ask-matt/SKILL.md:24-30](), [GLOSSARY.md:15-16]()

---

## Documentation & Repository Lifecycle

The repository’s `GLOSSARY.md` establishes terms for its own domain vocabulary. The supplied glossary excerpt defines issue-tracking language and explicitly distinguishes a decision ticket from an implementation unit. Other requested documentation and release terms are not defined in the supplied excerpts. [GLOSSARY.md:1-30]()

| Term | Definition | Code pointer |
|---|---|---|
| **GLOSSARY.md** | The repository-level glossary file. Its supplied contents define terms such as `Issue tracker`, `Issue`, `Decision ticket`, and `Triage role`. | [GLOSSARY.md:1-20]() |
| **GLOSSARY-MAP.md** | The supplied sources do not define this file or its role. | — |
| **ADR (Architectural Decision Record)** | The router says `/grill-with-docs` retains what it learns in ADRs, but the supplied files do not define the ADR format or creation rules. | [skills/engineering/ask-matt/SKILL.md:19-19]() |
| **Primary vs secondary source** | The supplied sources do not define this distinction. | — |
| **Out-of-scope record** | The supplied sources distinguish triage as handling issues not created by the workflow, but do not describe an out-of-scope record format or storage location. | [skills/engineering/ask-matt/SKILL.md:46-48]() |
| **Changeset** | The supplied sources do not define changesets or the release process. | — |
| **Graduation** | The router describes `/implement-spec` as having moved from an in-progress context only indirectly? No graduation lifecycle is defined in the supplied sources. | — |

The repository glossary also defines the terms below. These are domain terms, not substitutes for the related artifacts: an issue tracker hosts issues, and a decision ticket is a specific kind of issue associated with a `wayfinder:map`. [GLOSSARY.md:7-25]()

| Term | Definition | Code pointer |
|---|---|---|
| **Issue tracker** | The tool that hosts a repository’s issues; the glossary gives GitHub Issues, Linear, and local `.scratch/` Markdown as examples. Skills such as `to-tickets`, `to-spec`, and `triage` read from and write to it. | [GLOSSARY.md:7-9]() |
| **Issue** | A single tracked unit of work in an issue tracker, such as a bug, task, spec, or slice produced by `to-tickets`. | [GLOSSARY.md:11-13]() |
| **Triage role** | A canonical state-machine label applied to an issue during triage; the glossary says each role maps to a real tracker label through `docs/agents/triage-labels.md`. | [GLOSSARY.md:18-19]() |

**Diagram: Issue vocabulary and workflow artifacts**

```mermaid
graph TD
    IssueTracker["Issue tracker"] -- "Holds" --> Issue["Issue"]
    Issue -- "Can be a child of wayfinder:map" --> DecisionTicket["Decision ticket"]
    ToTickets["/to-tickets"] -- "Produces slices described as" --> TracerTicket["Tracer-bullet ticket"]
    Issue -- "Carries one at a time" --> TriageRole["Triage role"]
    ToSpec["/to-spec"] -- "Turns settled thread into" --> Spec["Spec"]
    Spec -- "Is split by /to-tickets into" --> TracerTicket
    ToTickets -- "Declares dependencies between tickets as" --> BlockingEdges["Blocking edges"]
    ImplementSpec["/implement-spec"] -- "Executes tickets as a" --> TaskGraph["Task graph"]
    TaskGraph -- "Lands work on" --> IntegrationBranch["Integration branch"]
```

Sources: [GLOSSARY.md:7-25](), [skills/engineering/ask-matt/SKILL.md:24-30]()

---

## Execution, Operational Jargon & Software Factory

The router gives operational meanings for prototypes, context limits, issue workflows, and implementation orchestration. The supplied sources do not include the detailed `wizard` or software-factory skill definitions, so terms specific to those skills are identified without inferred mechanics. [skills/engineering/ask-matt/SKILL.md:20-40](), [skills/engineering/ask-matt/SKILL.md:46-54]()

| Term | Definition | Code pointer |
|---|---|---|
| **Prototype variant** | The supplied router describes a prototype detour for questions that need a runnable answer, but does not define UI variants or a `PrototypeSwitcher`. | [skills/engineering/ask-matt/SKILL.md:20-23]() |
| **Wizard stage** | The supplied sources do not define wizard stages. | — |
| **Merge danger / one-way door / blast radius** | The router says `/pr` includes a one-way or two-way door call. Definitions of merge danger and blast radius are not present in the supplied sources. | [skills/engineering/ask-matt/SKILL.md:32-32]() |
| **Primary vs secondary source** | No definition appears in the supplied sources. | — |
| **Software factory** | The supplied sources do not include the software-factory skill or define its vocabulary. | — |
| **Task / run / runner / orchestrator** | These requested software-factory terms are not defined in the supplied sources. | — |

The `ask-matt` router describes the main path from idea to shipped work: grill an idea, optionally detour through a prototype, create a spec and tickets for multi-session work, implement, test, review, prepare a PR, and run a retrospective. Separate on-ramps cover incoming issues, difficult bugs, and large foggy efforts. [skills/engineering/ask-matt/SKILL.md:15-34](), [skills/engineering/ask-matt/SKILL.md:42-54]()

**Diagram: Natural-language workflow terms mapped to named skills**

```mermaid
graph TD
    Idea["Idea"] --> GrillWithDocs["/grill-with-docs"]
    GrillWithDocs --> PrototypeQuestion{"Runnable answer needed?"}
    PrototypeQuestion -->|"Yes"| HandoffOut["/handoff"]
    HandoffOut --> Prototype["/prototype"]
    Prototype --> HandoffBack["/handoff"]
    PrototypeQuestion -->|"No or resolved"| MultiSession{"Multi-session build?"}
    MultiSession -->|"Yes"| ToSpec["/to-spec"]
    ToSpec --> ToTickets["/to-tickets"]
    ToTickets --> ImplementSpec["/implement-spec"]
    ToTickets --> Implement["/implement"]
    MultiSession -->|"No"| Implement
    Implement --> TDD["/tdd"]
    ImplementSpec --> TDD
    TDD --> CodeReview["/code-review"]
    CodeReview --> PR["/pr"]
    PR --> Retro["/retro"]
    Bugs["Incoming issues"] --> Triage["/triage"]
    Broken["Difficult bug"] --> DiagnosingBugs["/diagnosing-bugs"]
    FoggyEffort["Large foggy effort"] --> Wayfinder["/wayfinder"]
    Wayfinder --> ToSpec
```

Sources: [skills/engineering/ask-matt/SKILL.md:15-34](), [skills/engineering/ask-matt/SKILL.md:42-54]()