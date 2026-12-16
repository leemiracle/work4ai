<!-- source: DeepWiki mcp.deepwiki.com · repo mattpocock/skills · page 7 Productivity Skills · fetched 2026-12-01 -->

# Productivity Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/engineering/to-spec.md](docs/engineering/to-spec.md)
- [docs/productivity/handoff.md](docs/productivity/handoff.md)
- [skills/engineering/ask-matt/SKILL.md](skills/engineering/ask-matt/SKILL.md)
- [skills/productivity/README.md](skills/productivity/README.md)
- [skills/productivity/handoff/SKILL.md](skills/productivity/handoff/SKILL.md)

</details>



## Purpose and Scope

The **Productivity** bucket contains general workflow tools rather than code-specific capabilities. Its skills support moving work between sessions, learning across sessions, getting decisions from others, and repairing communication when a message does not land. This page introduces the bucket; for details, see [Handoff](#7.1), [Teach](#7.2), and [To-Questionnaire and Wait-What](#7.3). [skills/productivity/README.md:1-13]()

Sources: [skills/productivity/README.md:1-13]()

## High-Level Workflow Overview

The README classifies `handoff`, `teach`, `to-questionnaire`, and `wait-what` as user-invoked skills: they are reached when explicitly requested, rather than selected implicitly by the model. It also lists `grilling` and `writing-for-agents` as model-invoked skills in this bucket. [skills/productivity/README.md:5-20]()

The four skills covered here address different workflow needs: `handoff` makes active work portable, `teach` supports multi-session learning, `to-questionnaire` structures a decision for someone else to answer, and `wait-what` re-pitches a message in plain English using `GLOSSARY.md` vocabulary. [skills/productivity/README.md:10-13]()

Sources: [skills/productivity/README.md:5-20]()

### Communication and State Management

- **`handoff`** creates a portable document for another agent. It writes to the OS temporary directory, includes suggested skills for the next agent, and references existing artifacts rather than duplicating them. [skills/productivity/handoff/SKILL.md:8-16]()
- **`wait-what`** re-pitches a message in plain English using `GLOSSARY.md` vocabulary when the message does not land. [skills/productivity/README.md:13]()
- **`teach`** uses the current directory as a stateful teaching workspace across multiple sessions. [skills/productivity/README.md:11]()
- **`to-questionnaire`** turns a decision the user cannot answer alone into a Markdown questionnaire for async or meeting-based completion. [skills/productivity/README.md:12]()

Sources: [skills/productivity/README.md:10-13](), [skills/productivity/handoff/SKILL.md:8-16]()

### Planning and Skill Development

The productivity bucket also lists `grill-me`, a user-invoked interview for resolving a plan or design, and `grilling`, its model-invoked counterpart. `writing-for-agents` is a model-invoked skill for writing documents consumed by agents. [skills/productivity/README.md:9,19-20]()

Sources: [skills/productivity/README.md:9,19-20]()

### Mapping Productivity Skills to Code Entities

This diagram connects common user intents to the skill identifiers and files that implement them. [skills/productivity/README.md:5-13](), [skills/productivity/handoff/SKILL.md:8-16]()

**Productivity Intents and Skill Files**
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        HandoffIntent["Move work to another session or harness"]
        TeachIntent["Learn a concept across sessions"]
        QuestionnaireIntent["Ask someone else to decide"]
        WaitWhatIntent["A message did not land"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        HandoffSkill["handoff"]
        TeachSkill["teach"]
        QuestionnaireSkill["to-questionnaire"]
        WaitWhatSkill["wait-what"]
        HandoffFile["skills/productivity/handoff/SKILL.md"]
    end
    HandoffIntent --> HandoffSkill
    TeachIntent --> TeachSkill
    QuestionnaireIntent --> QuestionnaireSkill
    WaitWhatIntent --> WaitWhatSkill
    HandoffSkill --> HandoffFile
```
Sources: [skills/productivity/README.md:10-13](), [skills/productivity/handoff/SKILL.md:8-16]()

### Invocation Taxonomy and Flow

The README describes the productivity bucket’s user-invoked skills as explicitly requested, and its model-invoked skills as reachable by the model or user. `handoff` provides a concrete example: its frontmatter sets `disable-model-invocation: true`, and its instructions say to write a handoff document. [skills/productivity/README.md:5-20](), [skills/productivity/handoff/SKILL.md:1-8]()

**Invocation Rules and Handoff Behavior**
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ExplicitRequest["User explicitly requests handoff"]
        ModelSelection["Model selects a model-invoked skill"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        HandoffFrontmatter["handoff SKILL.md frontmatter"]
        HandoffInstruction["handoff instructions"]
        ModelSkills["grilling and writing-for-agents"]
    end
    subgraph Outcome["Outcome"]
        HandoffDocument["Document in OS temporary directory"]
    end
    ExplicitRequest --> HandoffFrontmatter
    HandoffFrontmatter --> HandoffInstruction
    HandoffInstruction --> HandoffDocument
    ModelSelection --> ModelSkills
```
Sources: [skills/productivity/README.md:5-20](), [skills/productivity/handoff/SKILL.md:1-10]()

---

## 7.1 [Handoff](#7.1)

`handoff` writes a summary of the current conversation to the OS temporary directory so a fresh agent can continue the work. It includes a suggested-skills section, references existing artifacts instead of copying them, and redacts sensitive information. [skills/productivity/handoff/SKILL.md:8-16]()

Use it when work needs to travel to another session or destination. It is distinct from `/compact`: the handoff documentation recommends `/compact` for ordinary same-session phase changes and describes `handoff` as useful when work must move to a new harness, directory, colleague, or parallel side task. For details, see [Handoff](#7.1). [docs/productivity/handoff.md:3-5](), [docs/productivity/handoff.md:20-28]()

Sources: [skills/productivity/handoff/SKILL.md:8-16](), [docs/productivity/handoff.md:3-5](), [docs/productivity/handoff.md:20-28]()

---

## 7.2 [Teach](#7.2)

`teach` is a user-invoked skill for teaching a new skill or concept over multiple sessions, using the current directory as a stateful teaching workspace. [skills/productivity/README.md:5-11]()

For the workspace files, learning records, and multi-session learning process, see [Teach](#7.2).

Sources: [skills/productivity/README.md:5-11]()

---

## 7.3 [To-Questionnaire and Wait-What](#7.3)

These user-invoked skills address two distinct communication needs: getting an answer from someone else and making a message easier to understand. [skills/productivity/README.md:5-13]()

### To-Questionnaire

`to-questionnaire` turns a decision the user cannot answer alone into a Markdown questionnaire for async completion or a meeting. For details, see [To-Questionnaire and Wait-What](#7.3). [skills/productivity/README.md:12]()

### Wait-What

`wait-what` re-pitches a message in plain English using `GLOSSARY.md` vocabulary when the message does not land. For details, see [To-Questionnaire and Wait-What](#7.3). [skills/productivity/README.md:13]()

Sources: [skills/productivity/README.md:5-13]()

---

