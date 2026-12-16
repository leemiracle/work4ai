<!-- source: DeepWiki mcp.deepwiki.com · repo mattpocock/skills · page 4 Implementation Skills · fetched 2026-12-01 -->

# Implementation Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/engineering/implement.md](docs/engineering/implement.md)
- [skills/engineering/diagnosing-bugs/SKILL.md](skills/engineering/diagnosing-bugs/SKILL.md)
- [skills/engineering/implement/SKILL.md](skills/engineering/implement/SKILL.md)
- [skills/engineering/tdd/SKILL.md](skills/engineering/tdd/SKILL.md)
- [skills/productivity/grill-me/SKILL.md](skills/productivity/grill-me/SKILL.md)

</details>



## Purpose and Scope

This page documents the **Implementation Skills** category, which provides AI agent capabilities for the execution phase of software development. These skills govern code writing practices, interface design decisions, test-driven development, bug diagnosis, and code reviews.

Implementation Skills focus on executing code after planning is complete (see Planning and Specification Skills) and before pull requests and retrospectives wrap up the development lifecycle.

This page provides a high-level overview of the implementation skills. For detailed workflows, see the child pages:
- [Implement and Implement-Spec](#4.1) — The implement skill and task-graph execution via implement-spec.
- [Test-Driven Development](#4.2) — The tdd skill's red-green-refactor loop, test style, and mocking.
- [Diagnosing Bugs and Merge Conflicts](#4.3) — The diagnosing-bugs loop and feedback mechanism.
- [Code Review](#4.4) — The code-review skill's two-axis evaluation.
- [Pull Requests and Retrospectives](#4.5) — PR body architecture and session retrospectives.

Sources: [skills/engineering/tdd/SKILL.md:6-11](), [skills/engineering/implement/SKILL.md:1-8]()

---

## Skill Catalog

The Implementation Skills category contains primary skills used for feature implementation, test-driven development, debugging, and review:

| Skill | File Path | Primary Use Case |
|-------|-----------|------------------|
| `implement` | [skills/engineering/implement/SKILL.md:2-3]() | Implement work based on a spec or set of tickets |
| `implement-spec` | `docs/engineering/implement-spec.md` | Orchestrate implementation of a full spec with multiple tickets |
| `tdd` | [skills/engineering/tdd/SKILL.md:2-3]() | Test-driven development with red-green loop |
| `diagnosing-bugs` | [skills/engineering/diagnosing-bugs/SKILL.md:2-3]() | Disciplined loop for diagnosing and fixing bugs |
| `code-review` | `docs/engineering/code-review.md` | Two-axis evaluation of code against standards and spec |
| `pr` | `docs/engineering/pr.md` | Format a pull request body |
| `retro` | `docs/engineering/retro.md` | Retrospective on a coding session to improve the environment |

Sources: [skills/engineering/tdd/SKILL.md:1-4](), [skills/engineering/implement/SKILL.md:1-5](), [skills/engineering/diagnosing-bugs/SKILL.md:1-4]()

---

## Development Lifecycle Integration

### Workflow Position Diagram

```mermaid
flowchart LR
    subgraph "Planning_Phase"
        to_spec["to-spec"]
        to_tickets["to-tickets"]
    end
    
    subgraph "Implementation_Phase"
        implement_spec["implement-spec"]
        implement["implement"]
        tdd["tdd"]
        diagnosing_bugs["diagnosing-bugs"]
    end
    
    subgraph "Quality_Gates_And_Wrap_Up"
        code_review["code-review"]
        pr["pr"]
        retro["retro"]
    end
    
    to_spec --> to_tickets
    to_tickets --> implement_spec
    to_tickets --> implement
    implement_spec --> implement
    implement --> tdd
    implement_spec --> tdd
    implement --> code_review
    implement_spec --> code_review
    diagnosing_bugs --> implement
    code_review --> pr
    pr --> retro
```

This diagram shows how Implementation Skills integrate into the feature development pipeline:

1. **Planning Phase** produces specs and tickets (`to-spec`, `to-tickets`).
2. **Implementation Phase** uses `implement` for single tickets or `implement-spec` for orchestrating a full spec with multiple tickets. Both drive `tdd` at pre-agreed seams [skills/engineering/implement/SKILL.md:11-11](), [skills/engineering/tdd/SKILL.md:6-9](). `diagnosing-bugs` is used for handling hard failures [skills/engineering/diagnosing-bugs/SKILL.md:1-4]().
3. **Quality Gates and Wrap-up** use `code-review` as the closing step for `implement` and `implement-spec` [skills/engineering/implement/SKILL.md:15-15](). `pr` formats the pull request body, and `retro` provides a post-session improvement loop.

Sources: [skills/engineering/implement/SKILL.md:7-17](), [skills/engineering/tdd/SKILL.md:6-11](), [skills/engineering/diagnosing-bugs/SKILL.md:1-4]()

---

## Skill Overview

### 4.1. Implement and Implement-Spec

The `implement` skill acts as the final execution step in the main flow. It consumes a single ticket plus spec in a fresh context window [docs/engineering/implement.md:41-41](). It drives `tdd` at pre-agreed seams [skills/engineering/implement/SKILL.md:11-11]() and initiates `code-review` upon completion before committing [skills/engineering/implement/SKILL.md:15-17](). It never reopens the plan, focusing solely on execution [docs/engineering/implement.md:5-5]().

For larger efforts, `implement-spec` orchestrates the implementation of an entire spec with multiple tickets. It treats tickets as a task graph with blocking edges, allowing it to identify a ready frontier of tickets that can be worked on in parallel by implementer subagents in their own git worktrees, with all work merged onto a single integration branch.

For details, see [Implement and Implement-Spec](#4.1).

Sources: [skills/engineering/implement/SKILL.md:1-17](), [docs/engineering/implement.md:1-48]()

### 4.2. Test-Driven Development

The `tdd` skill implements a strict red-green-refactor loop [skills/engineering/tdd/SKILL.md:8-9](). It emphasizes testing only at pre-agreed seams (public boundaries) rather than internal implementation details [skills/engineering/tdd/SKILL.md:12-22](). It focuses on vertical slices (tracer bullets) to build concrete behavior test-first [skills/engineering/tdd/SKILL.md:32-33]().

For details on writing good tests and mocking at system boundaries, see [Test-Driven Development](#4.2).

Sources: [skills/engineering/tdd/SKILL.md:1-38]()

### 4.3. Diagnosing Bugs and Merge Conflicts

The `diagnosing-bugs` skill provides a disciplined loop for identifying and fixing hard bugs and performance regressions [skills/engineering/diagnosing-bugs/SKILL.md:1-3](). This involves building a feedback loop, reproducing and minimizing the bug, hypothesizing, instrumenting, fixing with a regression test, cleaning up, and conducting a post-mortem. It covers the HITL bash loop template and can hand off to `improve-codebase-architecture` for systemic issues.

For details, see [Diagnosing Bugs and Merge Conflicts](#4.3).

Sources: [skills/engineering/diagnosing-bugs/SKILL.md:1-111]()

### 4.4. Code Review

The `code-review` skill evaluates changes along two axes: adherence to Standards and fulfillment of the Spec. It employs a parallel sub-agent pipeline and uses fixed-point git diffing to assess changes. It includes phases for spec and standards discovery and aggregates non-merged output.

For details, see [Code Review](#4.4).

Sources: `docs/engineering/code-review.md`

### 4.5. Pull Requests and Retrospectives

The `pr` skill defines the structure for a pull request body, including a visual Summary, Evidence of functionality, and a Merge Danger assessment (categorizing changes as one-way door or two-way door and identifying their blast radius). It is a format reference, not a workflow, and does not open the PR itself.

The `retro` skill performs a retrospective on a coding session to suggest improvements to the agent's environment, rather than the code itself. It identifies moments where the agent struggled and proposes fixes such as navigation pointers, automated checks, or updates to standards for the reviewing agent.

For details, see [Pull Requests and Retrospectives](#4.5).

Sources: `docs/engineering/pr.md`, `docs/engineering/retro.md`

---

