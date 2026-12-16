<!-- source: DeepWiki mcp.deepwiki.com · repo mattpocock/skills · page 3 Planning and Specification Skills · fetched 2026-12-01 -->

# Planning and Specification Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/productivity/grilling.md](docs/productivity/grilling.md)
- [skills/engineering/ask-matt/SKILL.md](skills/engineering/ask-matt/SKILL.md)
- [skills/productivity/README.md](skills/productivity/README.md)
- [skills/productivity/grilling/SKILL.md](skills/productivity/grilling/SKILL.md)

</details>



## Purpose and Scope

This section covers the planning skills that turn an idea into agreed written work: interviewing to clarify decisions, mapping large efforts, exploring questions that need a runnable answer, researching open questions, and converting settled thinking into specifications and tickets. The skills fit together as a flow, with different entry points depending on how much uncertainty and scope the work has. [skills/engineering/ask-matt/SKILL.md:13-27]()

For details on each topic, see [The Grilling Primitive](#3.1), [Grill-With-Docs and Grill-Me](#3.2), [Wayfinder: Mapping Large Efforts](#3.3), [To-Spec and To-Tickets](#3.4), [Prototyping](#3.5), and [Research](#3.6).

Sources: [skills/engineering/ask-matt/SKILL.md:13-27]()

---

## Planning Pipeline and Code Entity Mapping

The planning flow connects a natural-language idea to named skills and written artifacts. The paths below show the flow at a high level; for the skill mechanisms and artifacts, see the linked child pages. [skills/engineering/ask-matt/SKILL.md:15-27]()

**Diagram: Planning Flow from Natural Language to Code Entities**

```mermaid
graph TD
    Idea["Loose idea"] --> GrillWithDocs["/grill-with-docs"]
    Idea --> GrillMe["/grill-me"]
    GrillWithDocs --> Grilling["/grilling"]
    GrillMe --> Grilling
    Grilling --> Decisions["Agreed decisions"]
    Decisions --> Wayfinder["/wayfinder"]
    Decisions --> ToSpec["/to-spec"]
    Wayfinder --> ToSpec
    ToSpec --> ToTickets["/to-tickets"]
    ToTickets --> ScratchIssues[".scratch/<feature>/issues/"]
    ToTickets --> Tracker["Issue tracker"]
```

Sources: [skills/engineering/ask-matt/SKILL.md:19-27]()

---

## The Grilling Primitive

`grilling` is the shared interview mechanism for stress-testing a plan, decision, or idea. It models decisions as a design tree and asks questions in rounds: each round covers the current frontier of decisions whose prerequisites are settled. The agent finds facts, including through sub-agents when needed; the user makes decisions. [skills/productivity/grilling/SKILL.md:6-8](), [skills/productivity/grilling/SKILL.md:24-30]()

Questions use `❓` and recommendations use `➡️`; the session should not move to action until the user confirms that the understanding is shared. The primitive is used directly or through wrapper skills such as `grill-with-docs`, `grill-me`, and `wayfinder`. For details, see [The Grilling Primitive](#3.1). [skills/productivity/grilling/SKILL.md:10-30](), [docs/productivity/grilling.md:9-19]()

Sources: [skills/productivity/grilling/SKILL.md:6-30](), [docs/productivity/grilling.md:9-19]()

---

## Grill-With-Docs and Grill-Me

The wrapper choice depends on whether the conversation has a working directory and should leave a persistent record. `grill-with-docs` is the stateful option for work in a repository; `grill-me` provides the interview without that repository-based record. Both use the `grilling` primitive. [skills/engineering/ask-matt/SKILL.md:19-19](), [docs/productivity/grilling.md:13-19]()

For details on vocabulary, ADRs, multi-context repositories, and downstream handoffs, see [Grill-With-Docs and Grill-Me](#3.2).

Sources: [skills/engineering/ask-matt/SKILL.md:19-19](), [docs/productivity/grilling.md:13-19]()

---

## Wayfinder: Mapping Large Efforts

`wayfinder` is an on-ramp for efforts too large or uncertain to hold in one session. It charts a shared map of decision tickets and resolves them to make the route forward clearer. When the map clears, the flow hands off to `/to-spec` rather than directly building from the map. [skills/engineering/ask-matt/SKILL.md:52-54]()

For details on map structure, ticket types, map state, and handoff, see [Wayfinder: Mapping Large Efforts](#3.3).

Sources: [skills/engineering/ask-matt/SKILL.md:52-54]()

---

## Ticket and Specification Mapping to Code Space

The map-to-specification path turns decisions into a buildable plan, then divides that plan into tickets. Local tickets live under `.scratch/<feature>/issues/`; real trackers can represent blocking relationships as native links. [skills/engineering/ask-matt/SKILL.md:25-27]()

**Diagram: Wayfinder and Ticket Pipeline Entities**

```mermaid
graph TD
    DecisionTickets["/wayfinder decision tickets"] --> ToSpec["/to-spec"]
    ToSpec --> Spec["Specification"]
    Spec --> ToTickets["/to-tickets"]
    ToTickets --> LocalIssues[".scratch/<feature>/issues/"]
    ToTickets --> TrackerLinks["Issue tracker blocking links"]
```

Sources: [skills/engineering/ask-matt/SKILL.md:25-27]()

---

## To-Spec and To-Tickets

For multi-session builds, `/to-spec` turns the settled conversation into a specification, and `/to-tickets` splits that work into tracer-bullet tickets with blocking edges. Tickets can be worked individually with `/implement` or as a task graph with `/implement-spec`. [skills/engineering/ask-matt/SKILL.md:24-30]()

For details on specification issues, ticket structure, and local `.scratch/` versus tracker workflows, see [To-Spec and To-Tickets](#3.4).

Sources: [skills/engineering/ask-matt/SKILL.md:24-30]()

---

## Prototyping

When conversation cannot settle a question that needs a runnable answer—such as a question about state, business logic, or a UI—the main flow can detour through `/prototype`. The router describes this as throwaway code, with `/handoff` carrying context into and back out of the prototype work. [skills/engineering/ask-matt/SKILL.md:19-23](), [docs/productivity/grilling.md:13-19]()

For details on prototype branches, walkthroughs, and how findings feed back into planning, see [Prototyping](#3.5).

Sources: [skills/engineering/ask-matt/SKILL.md:19-23](), [docs/productivity/grilling.md:13-19]()

---

## Research

Research is covered as a planning skill alongside wayfinding and prototyping. For details on its delegation model, cited output, shelf-life considerations, and relationship to wayfinder tickets, see [Research](#3.6).

Sources: [skills/engineering/ask-matt/SKILL.md:52-54]()

---

