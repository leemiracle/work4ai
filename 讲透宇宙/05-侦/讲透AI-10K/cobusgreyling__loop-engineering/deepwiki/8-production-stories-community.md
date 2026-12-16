<!-- source: DeepWiki mcp.deepwiki.com · repo cobusgreyling/loop-engineering · page 8 Production Stories & Community · fetched 2026-11-19 -->

# Production Stories & Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/create-good-first-issues.sh](scripts/create-good-first-issues.sh)
- [scripts/issue-bodies/adopters-row.md](scripts/issue-bodies/adopters-row.md)
- [scripts/issue-bodies/aider-appendix.md](scripts/issue-bodies/aider-appendix.md)
- [scripts/issue-bodies/continue-dev-matrix.md](scripts/issue-bodies/continue-dev-matrix.md)
- [scripts/issue-bodies/cursor-constraints.md](scripts/issue-bodies/cursor-constraints.md)
- [scripts/issue-bodies/cursor-daily-triage.md](scripts/issue-bodies/cursor-daily-triage.md)
- [scripts/issue-bodies/daily-triage-story.md](scripts/issue-bodies/daily-triage-story.md)
- [scripts/issue-bodies/examples-cursor-windsurf-columns.md](scripts/issue-bodies/examples-cursor-windsurf-columns.md)
- [stories/README.md](stories/README.md)
- [stories/quant-loop-out-of-time.md](stories/quant-loop-out-of-time.md)
- [stories/quant-loop-the-verifier-problem.md](stories/quant-loop-the-verifier-problem.md)

</details>



This section serves as the repository of real-world experience and the gateway for community participation. While the rest of the documentation focuses on the "how-to" of loop engineering, this section documents the "what happened" when these patterns were deployed in production environments. It bridges the gap between theoretical pattern design and the messy reality of autonomous agents interacting with live codebases.

## Production Stories

The `stories/` directory contains a collection of case studies that document the lifecycle of various loops, from initial setup to eventual success or decommission [stories/README.md:1-3](). These stories are essential for understanding the practical risks of loop engineering, such as token burn, state rot, and parallel collisions.

Each story follows a standardized template to ensure technical clarity [stories/README.md:20-27]():
- **Setup**: The initial configuration and goals.
- **What Worked**: Successful outcomes and validated patterns.
- **What Broke**: Honest reports of failures, surprises, or over-reach.
- **Metrics**: Quantitative data on performance or cost.
- **Lesson**: The core takeaway for other engineers.

Key stories include the canonical failure of the **CI Sweeper**, which highlights the necessity of budget caps and kill switches [stories/README.md:9-9](), and the **Quant Loop** series, which demonstrates why numerical checkers must replace LLM-as-verifier in high-stakes domains [stories/quant-loop-the-verifier-problem.md:41-43]().

For a detailed summary of all ten production stories, see [Production Stories](#8.1).

### Story Mapping: Patterns to Real-World Outcomes

The following diagram maps specific story entities to the code patterns and primitives they exercised, including the Maker/Checker split required for quantitative research.

**Loop Story Entity Map**
```mermaid
graph TD
  subgraph "Code Entity Space (Patterns & Primitives)"
    P1["Pattern: PR Babysitter"]
    P2["Pattern: CI Sweeper"]
    P3["Pattern: Daily Triage"]
    P4["Pattern: Post-Merge Cleanup"]
    P5["Pattern: Quant Research Loop"]
    S1["Skill: loop-verifier"]
    S2["Skill: numerical-checker"]
    ST1["STATE.md / post-merge-state.md"]
  end

  subgraph "Natural Language Space (Production Stories)"
    StoryA["'Why We Killed CI Sweeper'"]
    StoryB["'Post-Merge Cleanup Honest Win'"]
    StoryC["'PR Babysitter Week One'"]
    StoryD["'The Verifier Problem'"]
  end

  StoryA -- "Violated" --> P2
  StoryB -- "Validated" --> P4
  StoryB -- "Uses" --> ST1
  StoryC -- "Requires" --> S1
  StoryC -- "Uses" --> P1
  StoryD -- "Replaces LLM with" --> S2
  StoryD -- "Uses" --> P5
```
Sources: [stories/README.md:5-16](), [stories/quant-loop-the-verifier-problem.md:7-10](), [stories/post-merge-cleanup-honest-win.md:13-16]()

## Contributing & Community

The `loop-engineering` project is a practical engineering reference, not a hype collection [CONTRIBUTING.md:1-3](). Contributions are centered around expanding the pattern registry, sharing new production stories, and improving tool-specific examples in the `examples/` directory [CONTRIBUTING.md:5-14]().

### Contribution Paths
- **New Patterns**: Must include a goal, scheduling commands, state schema, and a failure modes table [CONTRIBUTING.md:29-44]().
- **Production Stories**: Must include at least one failure or surprise to maintain the "engineering over hype" philosophy [CONTRIBUTING.md:46-52]().
- **Adopters Registry**: Users are encouraged to list their projects in `docs/adopters.md` or via the "Add Adopter" issue template to show real-world usage [CONTRIBUTING.md:27-27](), [CONTRIBUTING.md:79-79]().

### Community Interaction
- **GitHub Discussions**: The primary venue for "Show your loop" posts and technical questions [CONTRIBUTING.md:77-79]().
- **Issue Tracking**: Used for pattern requests and "good first issues" (e.g., adding Cursor/Windsurf examples) for those looking to contribute [CONTRIBUTING.md:81-81](), [scripts/create-good-first-issues.sh:22-31]().

For details on contribution guidelines and the self-listing process, see [Contributing & Community](#8.2).

### Contribution Workflow & Infrastructure

This diagram illustrates how community contributions flow into the codebase and are validated by the internal CI infrastructure.

**Contribution Flow to Code Validation**
```mermaid
graph LR
  subgraph "Community Input"
    PR["Pull Request"]
    Story["New Story (.md)"]
    Pattern["New Pattern (.yaml)"]
    Adopter["Adopter Row"]
  end

  subgraph "CI Infrastructure (GitHub Actions)"
    V1["validate-patterns.yml"]
    V2["audit.yml"]
    V3["welcome-contributors.yml"]
  end

  subgraph "Registry & Docs"
    Reg["patterns/registry.yaml"]
    Store["stories/"]
    Wall["docs/adopters.md"]
  end

  PR --> Story
  PR --> Pattern
  PR --> Adopter
  Pattern --> V1
  Story --> Store
  Adopter --> Wall
  PR --> V3
  Pattern --> Reg
  V2 -- "Audit Readiness" --> PR
```
Sources: [CONTRIBUTING.md:7-14](), [CONTRIBUTING.md:74-74](), [stories/README.md:1-3]()

## Summary Table: Production Lessons

| Story | Pattern | Key Code/State Entity | Primary Takeaway |
| :--- | :--- | :--- | :--- |
| **CI Sweeper Failure** | `ci-sweeper` | `loop-budget.md` | Kill switches and budget caps are mandatory for high-cost loops [stories/README.md:9-9](). |
| **The Verifier Problem** | `quant-research` | `numerical-checker` | LLM-as-verifier fails in domains where the failure mode is overfitting [stories/quant-loop-the-verifier-problem.md:29-32](). |
| **Post-Merge Win** | `post-merge-cleanup` | `post-merge-state.md` | L1 (report-only) provides high value with zero risk of regression [stories/README.md:14-14](). |
| **Dependency Sweeper** | `dependency-sweeper` | `SKILL.md` | The `loop-verifier` must use the exact same environment/path as CI [stories/README.md:10-10](). |
| **Multi-Loop Collision** | Multi-loop | Branch Locks | Multiple loops require explicit coordination to avoid state corruption [stories/README.md:11-11](). |

Sources: [stories/README.md:5-16](), [stories/quant-loop-the-verifier-problem.md:61-68]()

---

