<!-- source: DeepWiki mcp.deepwiki.com · repo obra/superpowers · page 6 Development Workflows · fetched 2026-11-19 -->

# Development Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/brainstorming/visual-companion.md](skills/brainstorming/visual-companion.md)
- [skills/executing-plans/SKILL.md](skills/executing-plans/SKILL.md)
- [skills/writing-skills/SKILL.md](skills/writing-skills/SKILL.md)

</details>



This wiki page provides a comprehensive guide to the structured development process enforced by Superpowers. It outlines the end-to-end pipeline from initial brainstorming and design to isolated worktree execution, subagent-driven or native task execution, review loops, and final branch completion. 

Superpowers replaces ad-hoc coding agent interactions with a rigorous methodology based on composable skills [README.md:3-5](). Rather than diving straight into code, agents step back, clarify intent, produce tested implementation plans, and execute them under strict quality controls [README.md:33-46]().

For deep dives into each phase, refer to the child pages linked below:
- [Complete Workflow Pipeline](#6.1) — Overview of the pipeline: brainstorming → writing-plans → subagent-driven or native execution → review → finishing
- [Brainstorming and Design](#6.2) — Detail the brainstorming skill's spike/bounded/architectural classification, HARD-GATE, spec review loop, and design documentation
- [Visual Brainstorming Companion](#6.3) — Explain the browser-based visual companion, events-file architecture, and non-blocking interaction model from the agent's perspective
- [Using Git Worktrees](#6.4) — Document the worktree isolation requirement, directory selection policy, safety verification, and clean baseline setup
- [Writing Implementation Plans](#6.5) — Explain the writing-plans skill, file structure mapping, task right-sizing, Review Focus section, and plan review loops
- [Subagent-Driven Development](#6.6) — Comprehensive documentation of the SDD workflow: plan-scoped workspace, ledger, dispatching, rulings, task-scoped review, fix loop, model selection, status protocol
- [Native Execution with executing-plans](#6.7) — Document the executing-plans skill: sequential inline task execution, task-start/task-done scripts, ledger, and whole-branch final review
- [Code Review Process](#6.8) — Explain requesting-code-review and receiving-code-review: spec compliance vs code quality, reviewer prompt, BASE_SHA/HEAD_SHA protocol
- [Finishing Development Branches](#6.9) — Document the finishing-a-development-branch skill: test verification, safe worktree removal, integration options, cleanup

Sources: [README.md:3-5](), [README.md:33-46]()

---

## 6.1 Complete Workflow Pipeline

The Superpowers development pipeline guides software construction through sequential, gated phases. Each phase ensures that ambiguity is eliminated before code is written, and that execution follows precise, testable increments [README.md:36-46](). 

The pipeline transitions from natural language requirements through design and planning into autonomous or native execution, concluding with comprehensive code review and branch integration. For detailed coverage of the pipeline stages, see [Complete Workflow Pipeline](#6.1).

**Workflow Pipeline: Skill Sequence**

```mermaid
flowchart TD
    Start["User describes task"] --> MetaSkill["using-superpowers\nskills/using-superpowers/SKILL.md"]
    MetaSkill --> Brainstorm["brainstorming\nskills/brainstorming/SKILL.md"]
    Brainstorm --> HumanDesign["⬡ Human approves design\n(HARD-GATE)"]
    HumanDesign --> Worktree["using-git-worktrees\nskills/using-git-worktrees/SKILL.md"]
    Worktree --> Plan["writing-plans\nskills/writing-plans/SKILL.md"]
    Plan --> HumanPlan["⬡ Human approves plan\n(Execution choice)"]
    HumanPlan --> ExecChoice{"Execution mode?"}
    ExecChoice -->|"Subagent-Driven"| SDD["subagent-driven-development\nskills/subagent-driven-development/SKILL.md"]
    ExecChoice -->|"Native Execution"| EP["executing-plans\nskills/executing-plans/SKILL.md"]
    SDD --> TaskReview["Task-scoped Review\nskills/subagent-driven-development/prompts/task-reviewer-prompt.md"]
    EP --> TaskExecution["Sequential Task Execution\nskills/executing-plans/SKILL.md"]
    TaskReview --> MoreTasks{"More tasks remain?"}
    TaskExecution --> MoreTasks
    MoreTasks -->|"yes"| SDD
    MoreTasks -->|"no"| FinalReview["Final Code Review\nskills/requesting-code-review/SKILL.md"]
    FinalReview --> Finish["finishing-a-development-branch\nskills/finishing-a-development-branch/SKILL.md"]
    Finish --> End["Branch finalized"]
```

Sources: [README.md:36-46](), [skills/brainstorming/SKILL.md:26-36](), [skills/subagent-driven-development/SKILL.md:1-20](), [skills/executing-plans/SKILL.md:1-15]()

---

## 6.2 Brainstorming and Design

Before any creative work, building of components, or feature design begins, the `brainstorming` skill activates to uncover user intent and establish a precise specification [skills/brainstorming/SKILL.md:1-4](). It classifies the work into spikes, bounded tasks, or architectural changes, and enforces a strict `<HARD-GATE>` preventing implementation until design docs are signed off [skills/brainstorming/SKILL.md:26-36]().

For comprehensive details on classification paths, design sections, and the spec review loop, see [Brainstorming and Design](#6.2).

Sources: [skills/brainstorming/SKILL.md:1-36]()

---

## 6.3 Visual Brainstorming Companion

For tasks involving UI mockups, layout structures, architectural diagrams, or visual comparisons, Superpowers provides a browser-based visual companion [skills/brainstorming/visual-companion.md:1-16](). The server watches a session directory for HTML content fragments, serving them to a secure, key-authenticated browser session while feeding user interactions back via an events JSONL file [skills/brainstorming/visual-companion.md:27-55]().

For information on server startup, non-blocking background execution across harnesses, and event integration, see [Visual Brainstorming Companion](#6.3).

**Visual Companion Architecture: Natural Language to Code Entities**

```mermaid
flowchart TD
    UserReq["Visual UI Mockup Requirement"] --> Launcher["start-server.sh\nskills/brainstorming/scripts/start-server.sh"]
    Launcher --> ServerCore["Node HTTP/WS Server\nskills/brainstorming/server/server.js"]
    ServerCore --> ScreenDir["Screen Content Fragment\n.superpowers/brainstorm/content/"]
    ScreenDir --> Browser["Browser Session\nhttp://localhost:port/?key=token"]
    Browser --> Events["Events JSONL Feedback Loop\n.superpowers/brainstorm/state/events"]
    Events --> AgentTurn["Agent Reads Events Next Turn"]
```

Sources: [skills/brainstorming/visual-companion.md:27-56](), [skills/brainstorming/SKILL.md:1-10]()

---

## 6.4 Using Git Worktrees

To prevent polluting the main repository baseline and to guarantee a clean test environment, development occurs within isolated git worktrees [skills/writing-plans/SKILL.md:14](). The `using-git-worktrees` skill handles directory selection, safety verification, and baseline setup before any implementation plans are written or executed.

For details on worktree isolation requirements, safety checks, and cleanup procedures, see [Using Git Worktrees](#6.4).

Sources: [skills/writing-plans/SKILL.md:14]()

---

## 6.5 Writing Implementation Plans

Once design approval is secured, the `writing-plans` skill translates specifications into granular, bite-sized tasks saved under `docs/superpowers/plans/` [skills/writing-plans/SKILL.md:16](). Plans emphasize true Red-Green-Refactor TDD, exact file paths, explicit function interfaces, and a dedicated Review Focus section for edge cases [skills/writing-plans/SKILL.md:10-88]().

For details on plan headers, file structure mapping, and task right-sizing, see [Writing Implementation Plans](#6.5).

Sources: [skills/writing-plans/SKILL.md:10-88]()

---

## 6.6 Subagent-Driven Development

Subagent-Driven Development (SDD) is the primary execution workflow, dispatching fresh implementer subagents for each task in the plan [README.md:44-46](). Each task goes through plan-scoped workspaces, structured ledgers, task-scoped reviews, fix loops, and model tier selection.

For detailed breakdowns of helper scripts, workspaces, prompt templates, and the status contract, see [Subagent-Driven Development](#6.6).

Sources: [README.md:44-46]()

---

## 6.7 Native Execution with executing-plans

When subagent overhead is unnecessary or unsupported by the current AI harness, the `executing-plans` skill provides native, sequential inline task execution [skills/executing-plans/SKILL.md:8-10](). It maintains progress through plan checkboxes and task scripts, concluding with a whole-branch final review [skills/executing-plans/SKILL.md:74-88]().

For complete documentation on sequential inline execution and ledger tracking, see [Native Execution with executing-plans](#6.7).

Sources: [skills/executing-plans/SKILL.md:1-88]()

---

## 6.8 Code Review Process

Superpowers enforces rigorous quality control through requesting and receiving code reviews. Reviews evaluate both spec compliance and code quality, utilizing specialized reviewer prompts and `BASE_SHA`/`HEAD_SHA` diff protocols.

For instructions on reviewer prompts, finding classification, and adjudication protocols, see [Code Review Process](#6.8).

Sources: [README.md:44-46]()

---

## 6.9 Finishing Development Branches

The `finishing-a-development-branch` skill concludes the development workflow. It verifies test suites across the final branch state, safely removes git worktrees, and handles merging, pull request creation, or branch cleanup.

For step-by-step guidance on verification and integration options, see [Finishing Development Branches](#6.9).

Sources: [README.md:44-46]()

---

