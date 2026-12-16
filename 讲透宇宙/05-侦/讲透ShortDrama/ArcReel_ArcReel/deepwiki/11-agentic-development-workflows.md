<!-- source: DeepWiki mcp.deepwiki.com · repo ArcReel/ArcReel · page 11 Agentic Development Workflows · fetched 2026-11-12 -->

# Agentic Development Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .agents/skills/agent-browser/SKILL.md
- .agents/skills/frontend-design/SKILL.md
- .agents/skills/grilling/SKILL.md
- .agents/skills/handoff/SKILL.md
- .agents/skills/prototype/LOGIC.md
- .agents/skills/prototype/SKILL.md
- .agents/skills/setup-matt-pocock-skills/issue-tracker-github.md
- .agents/skills/setup-matt-pocock-skills/issue-tracker-gitlab.md
- .agents/skills/setup-matt-pocock-skills/issue-tracker-local.md
- .agents/skills/to-tickets/SKILL.md
- .agents/skills/triage/SKILL.md
- .agents/skills/wayfinder/SKILL.md
- .claude/settings.json
- .out-of-scope/per-model-output-token-limits.md
- .worktreeinclude
- skills-lock.json

</details>



This section documents how ArcReel leverages AI-assisted engineering tools and agentic workflows embedded within the repository itself, primarily in the `.agents/` and `.claude/` directories. These workflows define skills, rules, and automation pipelines that enable the AI agents to participate actively in ArcReel's own development process, including code review, issue management, and task execution.

As a **parent page**, this overview introduces the key agentic workflows, their roles, and interactions, while directing readers to detailed child pages for deep dives into workflow mechanics and governance.

---

## Overview of Agentic Development Tooling

The ArcReel repo is augmented by in-repo AI agents configured with specialized "skills" and governed by defined rulesets to automate and augment development tasks. These agents possess capabilities such as creating and triaging tickets, prototyping code, conducting PR reviews, and enforcing repo-specific etiquette and policies.

Agent abilities are codified as:

- **Skills**: Modular behavioral units stored under `.agents/skills/`, each describing a usage pattern or workflow.
- **Rules and Settings**: Configuration in `.claude/` defines agent permissions, environment integrations, and post-processing hooks.
- **Automation Integration**: Scripts and skill invocations automate common devops and codebase maintenance commands.

This agentic infrastructure turns traditional software pipelines into a collaborative human+AI workflow, notably improving iteration speed, code quality, and consistency.

---

## Major Agentic Workflows

### PR AI Review Loop

One of the core agent workflows is the **PR AI Review Loop**, implemented as a skill that continuously polls for PR snapshots and applies layered analysis and reviewer protocols using multiple LLMs and code analyzers.

- Employs polling scripts `poll.sh` and `query.sh` to obtain snapshots.
- Maintains decision indexes and ledgers to track reviewed rounds and consensus.
- Invokes multiple reviewer agents such as CodeRabbit, Gemini, Codex, and static analysis via CodeQL.
- Defines convergence criteria to determine when review consensus is reached.

This loop orchestrates automated, multi-tiered PR inspection resulting in actionable feedback and review decisions.

For implementation details, see the [PR AI Review Loop](#11.1) page.

---

### AFK Team Workflow and Repository Rules

The **AFK Team Workflow** skill structures multi-agent collaboration to manage code changes asynchronously and at scale.

- Supports spawn prompts to bootstrap agent roles: implementing, local reviewing, and review looping.
- Coordinates ledger and batch polling to track task status and progress across the agent teams.
- Includes robust recovery and handoff mechanisms to handle failures and agent shifts.
- The `.claude/rules` directory encodes behavioral constraints, command permissions, and settings governing agent conduct and capabilities.

Together, these elements form a resilient backbone ensuring disciplined and effective AI participation within the ArcReel repo development lifecycle.

For in-depth explanations, see the [AFK Team Workflow and Repo Rules](#11.2) page.

---

## Permissions and Automation

Agent permissions and automation hooks configured in `.claude/settings.json` define the commands and tools agents may invoke when operating inside this repo.

- Agents are granted scoped access to essential bash commands (`git`, `pnpm`, `uv`, `pytest`, `ruff`, etc.) enabling them to run tests, lint code, manage Git branches, and perform deployment tasks automatically.
- Several specialized MCP skills (e.g., `commit-commands:commit-push-pr`, `claude-api`, and GitHub API read actions) empower agents with contextual and external platform integration.
- Post-tool-use hooks automatically trigger linters and formatters to maintain code hygiene right after edits or writes.

This meticulous permission and hook design ensure agent operations are safe, auditable, and maintain consistency.

---

## Skills Library Composition

The agentic workflows rely on a rich set of open-source skills managed in `skills-lock.json`.

Among the curated skills are:

- Engineering-focused skills: `code-review`, `triage`, `to-tickets`, `handoff`, `prototype`, `diagnosing-bugs`, `research`, `wayfinder`, and others that provide structured cognitive workflows.
- Productivity and interactive skills: `grilling` (interviewing and probing), `teach`, and `wait-what`.
- Specialized support skills for frontend design, domain modeling, and codebase architecture enhancements.

This library offers a comprehensive palette of skills for the ArcReel agents to perform high-level and low-level dev tasks.

---

## Bridging Natural Language to Code Entities

A cornerstone of agentic development in ArcReel is the mapping from **Natural Language Space** (requirements, specs, and discussions) to **Code Entity Space** (classes, functions, files). This mapping enables agents to connect human intentions with concrete code targets for edits, reviews, and tests.

### Diagram: Natural Language to Code Entity Mapping for AI Review Loop

```mermaid
graph TD
  subgraph "Natural_Language_Space_(Review_Domain)"
    NL1["PR Description & Change Rationale"]
    NL2["Issue and Comment Threads"]
    NL3["Review Decision Criteria"]
  end

  subgraph "Agentic_Workflow_Components"
    SK1["pr-ai-review-loop Skill"]
    PS1["poll.sh / query.sh Scripts"]
    DI1["Decision Index / Ledgers"]
  end

  subgraph "Code_Entity_Space_(repo/.agents)"
    AG1[".agents/skills/pr-ai-review-loop/SKILL.md"]
    SC1[".agents/scripts/poll.sh"]
    SC2[".agents/scripts/query.sh"]
    DS1[".agents/decision-index/*"]
  end

  NL1 --> SK1
  NL2 --> SK1
  NL3 --> SK1
  SK1 --> PS1
  PS1 --> SC1
  PS1 --> SC2
  SK1 --> DI1
  DI1 --> DS1
  AG1 -. documents .-> SK1
```

### Diagram: Natural Language to Code Entity Mapping for AFK Team Workflow

```mermaid
graph TD
  subgraph "Natural_Language_Space_(Team_Workflow)"
    NL4["Agent Role Definitions"]
    NL5["Workflow Rules and Policies"]
    NL6["Task & Ledger Coordination"]
  end

  subgraph "Agentic_Workflow_Components"
    SK2["afk-team-workflow Skill"]
    RU1[".claude/rules"]
    SE1[".claude/settings.json"]
  end

  subgraph "Code_Entity_Space_(repo/.agents_and_.claude)"
    AF1[".agents/skills/afk-team-workflow/SKILL.md"]
    CU1[".claude/rules/*.yaml"]
    CS1[".claude/settings.json"]
  end

  NL4 --> SK2
  NL5 --> RU1
  NL6 --> SK2
  RU1 --> CU1
  SK2 -. documents .-> AF1
  SE1 -. configures .-> CS1
```

---

## Interrelation of Agentic Workflows

The two major workflows—PR AI Review Loop and AFK Team Workflow—integrate tightly:

- The PR AI Review Loop continuously scans the repository for new pull requests and applies multi-agent reviews and analysis.
- The AFK Team Workflow takes the outputs of reviews, spawning implementer and local reviewer roles autonomously, facilitating asynchronous task handoffs.
- Rulesets and credentials configured in `.claude/` govern both workflows to maintain repository integrity and agent discipline.

Together, they form a closed feedback and development automation loop that assists maintainers and developers in continuously improving ArcReel.

---

## Summary

ArcReel's own development is substantially agent-assisted. The multi-agent workflows encoded as skills provide structured, automated, and AI-augmented methods for reviewing code, triaging issues, generating prototypes, and enforcing repository rules.

- The **PR AI Review Loop** skill automates comprehensive code review using multiple LLMs and code analyzers.
- The **AFK Team Workflow** skill orchestrates multi-agent collaboration with defined roles and recovery mechanisms.
- Permissions and post-edit hooks securely integrate these agents into the repository for seamless automation.
- The agent skill library spans many engineering and productivity disciplines to enhance dev workflows.

For detailed operational and technical descriptions, see the linked child pages:

- [PR AI Review Loop](#11.1)  
- [AFK Team Workflow and Repo Rules](#11.2)

---

## References and Sources

- `.claude/settings.json:2-80`  
- `.agents/skills/grilling/SKILL.md:1-29`  
- `.agents/skills/agent-browser/SKILL.md:1-53`  
- `skills-lock.json:1-167`  
- `.agents/skills/to-tickets/SKILL.md:1-106`  
- `.agents/skills/setup-matt-pocock-skills/issue-tracker-local.md:1-31`  
- `.agents/skills/setup-matt-pocock-skills/issue-tracker-github.md:1-46`  
- `.agents/skills/setup-matt-pocock-skills/issue-tracker-gitlab.md:1-47`  

---

This high-level overview serves as the gateway to understanding the integration of AI-assisted workflows in ArcReel's own engineering processes. Deeper operational mechanics and implementation details lie in the subsequent child pages referenced above.

---

