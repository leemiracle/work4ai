<!-- source: DeepWiki mcp.deepwiki.com · repo gsd-build/get-shit-done · page 6 Agent Reference · fetched 2026-11-19 -->

# Agent Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gsd-codebase-mapper.md](agents/gsd-codebase-mapper.md)
- [agents/gsd-debugger.md](agents/gsd-debugger.md)
- [agents/gsd-executor.md](agents/gsd-executor.md)
- [agents/gsd-integration-checker.md](agents/gsd-integration-checker.md)
- [agents/gsd-phase-researcher.md](agents/gsd-phase-researcher.md)
- [agents/gsd-plan-checker.md](agents/gsd-plan-checker.md)
- [agents/gsd-planner.md](agents/gsd-planner.md)
- [agents/gsd-project-researcher.md](agents/gsd-project-researcher.md)
- [agents/gsd-research-synthesizer.md](agents/gsd-research-synthesizer.md)
- [agents/gsd-roadmapper.md](agents/gsd-roadmapper.md)
- [agents/gsd-verifier.md](agents/gsd-verifier.md)
- [commands/gsd/map-codebase.md](commands/gsd/map-codebase.md)
- [get-shit-done/templates/discussion-log.md](get-shit-done/templates/discussion-log.md)
- [get-shit-done/workflows/map-codebase.md](get-shit-done/workflows/map-codebase.md)
- [get-shit-done/workflows/verify-phase.md](get-shit-done/workflows/verify-phase.md)
- [tests/agent-frontmatter.test.cjs](tests/agent-frontmatter.test.cjs)

</details>



## Purpose and Scope

This document provides a technical reference for GSD's specialized AI agents. Agents are autonomous subprocesses spawned by workflows to perform specific tasks with fresh context windows. Each agent has a defined role, tool access permissions, and structured input/output contracts.

For orchestration workflows that spawn these agents, see [Workflows Deep Dive](#5). For detailed implementation of individual agents, see subsections [gsd-planner](#6.1) through [Other Agents](#6.6).

---

## Agent Architecture Overview

GSD implements a **thin orchestrator pattern** where command workflows maintain minimal context and spawn specialized subagents with fresh 200k token contexts for heavy operations [docs/ARCHITECTURE.md:72-75](). This architecture prevents context rot and enables focused task execution.

**Core Agent Design**
- Each agent is defined by a Markdown file with YAML frontmatter specifying metadata, tools, and behavior [agents/gsd-planner.md:1-12]().
- Agents are spawned via `subagent_type` in Claude Code or runtime-equivalent mechanisms [agents/gsd-executor.md:17-18]().
- Fresh context per spawn ensures peak reasoning performance and eliminates contamination [docs/ARCHITECTURE.md:72-75]().
- Agents load context via initialization JSON and project state files (STATE.md) [agents/gsd-executor.md:65-82]().
- **Quality Degradation Curve**: GSD agents are instructed to target <50% context usage for peak performance; quality drops significantly above 70% [agents/gsd-planner.md:142-150]().

Sources: [docs/ARCHITECTURE.md:72-84](), [agents/gsd-planner.md:1-12](), [agents/gsd-planner.md:141-150]()

---

## Agent Execution Flow

```mermaid
graph TB
    Workflow["Workflow Orchestrator<br/>(execute-phase.md, plan-phase.md)"]
    
    Workflow -->|"subagent_type='gsd-phase-researcher'"| ResearcherSpawn["Spawn gsd-phase-researcher"]
    ResearcherSpawn -->|"Fresh 200k context"| Researcher["gsd-phase-researcher<br/>Tools: Read,Write,Bash,WebSearch,Context7"]
    Researcher -->|"RESEARCH.md created"| WorkflowReturn1["Return to Workflow"]
    
    Workflow -->|"subagent_type='gsd-planner'"| PlannerSpawn["Spawn gsd-planner"]
    PlannerSpawn -->|"Fresh 200k context"| Planner["gsd-planner<br/>Tools: Read,Write,Bash,Grep,Context7"]
    Planner -->|"PLAN.md files created"| WorkflowReturn2["Return to Workflow"]
    
    Workflow -->|"subagent_type='gsd-plan-checker'"| CheckerSpawn["Spawn gsd-plan-checker"]
    CheckerSpawn -->|"Fresh 200k context"| Checker["gsd-plan-checker<br/>Tools: Read,Bash,Grep (read-only)"]
    Checker -->|"Issues found"| Planner
    Checker -->|"Verification passed"| WorkflowReturn3["Return to Workflow"]
    
    Workflow -->|"subagent_type='gsd-executor' (parallel)"| ExecutorSpawn["Spawn gsd-executor"]
    ExecutorSpawn -->|"Fresh 200k context"| Executor["gsd-executor<br/>Tools: Read,Write,Edit,Bash"]
    Executor -->|"SUMMARY.md + commits"| WorkflowReturn4["Return to Workflow"]
    
    Workflow -->|"subagent_type='gsd-verifier'"| VerifierSpawn["Spawn gsd-verifier"]
    VerifierSpawn -->|"Fresh 200k context"| Verifier["gsd-verifier<br/>Tools: Read,Write,Bash,Grep"]
    Verifier -->|"VERIFICATION.md created"| WorkflowReturn5["Return to Workflow"]
    
    style Workflow fill:#f9f9f9
```

**Agent Execution Flow** - Shows how workflows spawn agents with fresh contexts and receive structured results.

Sources: [agents/gsd-planner.md:14-35](), [agents/gsd-executor.md:14-22](), [agents/gsd-plan-checker.md:8-27](), [agents/gsd-phase-researcher.md:14-34](), [agents/gsd-verifier.md:14-23]()

---

## Core Agent Catalog

GSD ships with over 30 specialized agents [docs/INVENTORY.md:13]().

### Primary Execution Agents

| Agent | Purpose | Spawned By | Input | Output | Write Access |
|-------|---------|------------|-------|--------|--------------|
| **gsd-planner** | Creates executable phase plans with task breakdown and dependency graphs | `/gsd:plan-phase` | CONTEXT.md, RESEARCH.md | PLAN.md files | Yes |
| **gsd-plan-checker** | Verifies plans WILL achieve phase goal before execution (9 dimensions) | `/gsd:plan-phase` | PLAN.md files, ROADMAP.md | Issues YAML | No |
| **gsd-executor** | Executes PLAN.md tasks atomically with commits and deviation handling | `/gsd:execute-phase` | PLAN.md, STATE.md | SUMMARY.md + commits | Yes |
| **gsd-verifier** | Verifies code DID achieve phase goal through goal-backward analysis | `/gsd:verify-work` | PLAN.md, codebase | VERIFICATION.md | Yes |
| **gsd-phase-researcher** | Investigates phase technical domain before planning | `/gsd:plan-phase` | Phase description, CONTEXT.md | RESEARCH.md | Yes |

Sources: [docs/INVENTORY.md:17-31](), [agents/gsd-planner.md:1-12](), [agents/gsd-executor.md:1-13](), [agents/gsd-plan-checker.md:1-6](), [agents/gsd-verifier.md:1-12]()

### Specialized Support Agents

| Agent | Purpose | Spawned By | Output |
|-------|---------|------------|--------|
| **gsd-project-researcher** | Researches domain during project initialization | `/gsd:new-project` | .planning/research/ |
| **gsd-codebase-mapper** | Maps existing codebase for brownfield projects | `/gsd:map-codebase` | .planning/codebase/ |
| **gsd-roadmapper** | Creates project roadmaps with phase breakdown | `/gsd:new-project` | ROADMAP.md, STATE.md |
| **gsd-debugger** | Systematic bug investigation using scientific method | `/gsd:debug` | Root cause findings |
| **gsd-code-reviewer** | Analyzes source files for quality and security issues | `/gsd:code-review` | REVIEW.md |

Sources: [docs/INVENTORY.md:19-42](), [agents/gsd-debugger.md:1-13](), [agents/gsd-roadmapper.md:1-13](), [agents/gsd-codebase-mapper.md:1-13]()

---

## Agent Lifecycle Protocol

```mermaid
sequenceDiagram
    participant W as Workflow
    participant A as Agent
    participant FS as File System
    participant G as Git
    
    W->>A: Task(subagent_type="gsd-executor")
    
    Note over A: Load Context
    A->>FS: Read STATE.md, PLAN.md, CONTEXT.md
    
    Note over A: Execute Tasks
    loop for each task
        A->>FS: Write/Edit implementation files
        A->>G: git commit -m "task description"
    end
    
    Note over A: Completion
    A->>FS: Write SUMMARY.md
    A->>W: Return structured result
```

**Agent Lifecycle Protocol** - Mandatory load → execute → return pattern.

Sources: [agents/gsd-executor.md:65-135](), [agents/gsd-planner.md:25-35](), [agents/gsd-verifier.md:79-185]()

---

## Tool Access Model

Agents have explicit tool permissions defined in frontmatter to ensure security and role focus [agents/gsd-planner.md:4]().

### Tool Permission Matrix

| Tool | Purpose | gsd-planner | gsd-checker | gsd-executor | gsd-verifier | gsd-researcher |
|------|---------|-------------|-------------|--------------|--------------|----------------|
| **Read** | Read file contents | ✓ | ✓ | ✓ | ✓ | ✓ |
| **Write** | Create new files | ✓ | ✗ | ✓ | ✓ | ✓ |
| **Edit** | Modify existing files | ✗ | ✗ | ✓ | ✗ | ✗ |
| **Bash** | Execute shell commands | ✓ | ✓ | ✓ | ✓ | ✓ |
| **WebSearch** | Search the web | ✗ | ✗ | ✗ | ✗ | ✓ |
| **Context7** | Library documentation lookup | ✓ | ✗ | ✓ | ✗ | ✓ |

Sources: [agents/gsd-planner.md:4](), [agents/gsd-executor.md:4](), [agents/gsd-plan-checker.md:4](), [agents/gsd-verifier.md:4](), [agents/gsd-phase-researcher.md:4]()

---

## Agent Specialization Patterns

### Goal-Backward Methodology
Two agents use goal-backward verification at different stages to ensure requirements traceability [agents/gsd-verifier.md:62-69]():
- **gsd-plan-checker**: Verifies plans WILL achieve goals by checking requirement coverage, task completeness, and dependency correctness [agents/gsd-plan-checker.md:95-184]().
- **gsd-verifier**: Verifies code DID achieve goals by establishing "must-haves" (truths, artifacts, key links) and verifying them against the actual codebase [agents/gsd-verifier.md:42-53]().

### Deviation Handling
**gsd-executor** implements 4 deviation rules to handle discoveries during execution [agents/gsd-executor.md:137-185]():
1. **Rule 1: Auto-fix bugs** (broken behavior, errors, incorrect output) [agents/gsd-executor.md:146-152]().
2. **Rule 2: Auto-add critical functionality** (security, validation, error handling) [agents/gsd-executor.md:154-164]().
3. **Rule 3: Auto-fix blocking issues** (dependencies, imports, build config) [agents/gsd-executor.md:166-172]().
4. **Rule 4: Ask about architectural changes** (structural modifications, new tables) [agents/gsd-executor.md:174-184]().

### Scientific Debugging
**gsd-debugger** follows a falsifiable hypothesis testing framework to isolate root causes [agents/gsd-debugger.md:49-65](). It uses binary search techniques to isolate failure points in large codebases [agents/gsd-debugger.md:169-179]().

### Codebase Mapping
**gsd-codebase-mapper** performs domain-specific scans (tech, arch, quality, concerns) to produce documentation in `.planning/codebase/` [agents/gsd-codebase-mapper.md:17-22](). It supports an incremental-remap mode via the `--paths` hint to refresh specific subtrees [agents/gsd-codebase-mapper.md:98-105]().

---

## Project Context Discovery

All agents follow a standard discovery protocol to ensure alignment with project conventions [agents/gsd-planner.md:41-49]():
1. **Project instructions**: Read `./CLAUDE.md` for guidelines and conventions [agents/gsd-executor.md:54]().
2. **Project skills**: Check `.claude/skills/` or `.agents/skills/` for patterns and library rules [agents/gsd-plan-checker.md:56-64]().
3. **User Decisions**: Honor locked decisions from `CONTEXT.md` produced during discussion [agents/gsd-planner.md:52-73]().

Sources: [agents/gsd-planner.md:41-49](), [agents/gsd-executor.md:51-61](), [agents/gsd-verifier.md:47-55]()

---

## Agent-to-Agent Communication

Agents communicate through file artifacts produced in the `.planning/` directory, maintaining a persistent audit trail.

| Artifact | Producer | Consumer | Purpose |
|----------|----------|----------|---------|
| `RESEARCH.md` | gsd-phase-researcher | gsd-planner | Technical domain investigation [agents/gsd-phase-researcher.md:83-98]() |
| `PLAN.md` | gsd-planner | gsd-executor, gsd-plan-checker | Executable task breakdown [agents/gsd-planner.md:23-35]() |
| `SUMMARY.md` | gsd-executor | gsd-verifier | Execution results and commit history [agents/gsd-executor.md:15]() |
| `VERIFICATION.md` | gsd-verifier | gsd-planner (gap mode) | Goal achievement report [agents/gsd-verifier.md:3-4]() |

Sources: [agents/gsd-phase-researcher.md:83-98](), [agents/gsd-planner.md:23-35](), [agents/gsd-executor.md:15-22](), [agents/gsd-verifier.md:3-23]()

---

## Child Pages

- [gsd-planner](#6.1) — Document the planner agent's responsibilities, planning philosophy, task breakdown, dependency graphs, and must-haves derivation
- [gsd-plan-checker](#6.2) — Document the plan checker's 9 verification dimensions, revision loop, and validation criteria
- [gsd-executor](#6.3) — Document the executor's task execution flow, deviation rules, checkpoint protocols, TDD support, and atomic commits
- [gsd-verifier](#6.4) — Document the verifier's goal-backward methodology, three-level verification (truths/artifacts/key-links), and gap structure
- [gsd-phase-researcher](#6.5) — Document the researcher's investigation strategies, web search integration, and RESEARCH.md output format
- [Other Agents](#6.6) — Document additional agents: gsd-debugger, gsd-roadmapper, gsd-codebase-mapper, gsd-project-researcher, gsd-research-synthesizer, gsd-integration-checker, gsd-nyquist-auditor, gsd-ui-researcher, gsd-ui-checker, gsd-ui-auditor, gsd-user-profiler, gsd-assumptions-analyzer, gsd-advisor-researcher, gsd-indexer, gsd-entity-generator, gsd-code-reviewer, gsd-code-fixer, gsd-doc-classifier, gsd-doc-synthesizer, gsd-doc-writer, gsd-doc-verifier, gsd-pattern-mapper, gsd-intel-updater, gsd-security-auditor, gsd-framework-selector, gsd-ai-researcher, gsd-domain-researcher, gsd-eval-planner, gsd-eval-auditor, gsd-debug-session-manager

---

