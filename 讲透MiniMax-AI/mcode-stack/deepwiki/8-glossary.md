<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/mcode-stack · page 8 Glossary · fetched 2026-12-14 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [notes/05-prefix-cache.md](notes/05-prefix-cache.md)
- [notes/README.md](notes/README.md)
- [stacks/req-tpm/README.md](stacks/req-tpm/README.md)
- [stacks/ronny/README.md](stacks/ronny/README.md)
- [stacks/ronny/checklists/context-tax.md](stacks/ronny/checklists/context-tax.md)
- [stacks/ronny/skills/context-tax-audit/SKILL.md](stacks/ronny/skills/context-tax-audit/SKILL.md)
- [stacks/ronny/skills/harness-experiment/SKILL.md](stacks/ronny/skills/harness-experiment/SKILL.md)

</details>



## Purpose and Scope

This page defines the codebase-specific terminology used across `mcode-stack`. It bridges natural language concepts used by the MiniMax Code team with the corresponding code entities, markdown manifests, registries, and skill implementations found in the repository. 

Sources: `[README.md:14-23]`, `[stacks/ronny/README.md:1-6]`

---

## 8.1 Core Plugin and Distribution Terms

* **Stack**: A cohesive collection of runnable agent skills, workflows, and checklists packaged as a distributable plugin. Defined under directories such as `stacks/ronny/`, `stacks/jiachen/`, and `stacks/req-tpm/`.
* **Skill**: A discrete, self-contained capability module designed to be loaded by an agent runtime. Each skill resides in its own subdirectory containing a `SKILL.md` file.
* **SKILL.md**: The foundational markdown manifest and instruction file for a skill. It features YAML frontmatter defining its `name` and `description`, followed by execution instructions and checklists.
* **Checklist**: A structured, plain-text validation list used by agents and developers to audit operations, such as context hygiene or long-running commands.
* **Workflow**: An orchestration guide defining the operational sequence and conditional branching for a stack of skills.
* **Marketplace**: A distribution registry (`.claude-plugin/marketplace.json`) that aggregates available stacks, mapping plugin names to local source paths and metadata.

```mermaid
graph TD
    Marketplace[".claude-plugin/marketplace.json"] -->|registry entry| Stack["stacks/ronny/"]
    Stack -->|contains subdirectory| Skill["stacks/ronny/skills/context-tax-audit/"]
    Skill -->|manifest file| SkillMd["stacks/ronny/skills/context-tax-audit/SKILL.md"]
    Skill -->|companion list| Checklist["stacks/ronny/checklists/context-tax.md"]
```
Sources: `[.claude-plugin/marketplace.json:1-41]`, `[README.md:31-50]`, `[stacks/ronny/skills/context-tax-audit/SKILL.md:1-16]`

---

## 8.2 Context and Runtime Optimization Terms

* **Context Tax**: The overhead injected into every model request beyond the user's immediate message (system prompt, environment specs, tool definitions, active skills) and its resulting impact on token cost and prefix caching.
* **Prefix Cache**: The underlying LLM caching mechanism that matches prompt prefixes. Volatile data placed near the front of a prompt invalidates this cache on every turn.
* **Compaction**: The process of summarizing, dropping, or archiving long conversation history to prevent context window saturation and token degradation.

```mermaid
graph LR
    Req["Request"] --> Tax["context-tax-audit"]
    Tax -->|evaluates| Cache["Prefix Cache"]
    Cache -->|invalidated by| Volatile["Volatile Environment Data"]
    Req -->|session grows| Compaction["long-session-check"]
    Compaction -->|summarizes / writes| Memory["Handoff Doc / File"]
```
Sources: `[stacks/ronny/skills/context-tax-audit/SKILL.md:1-75]`, `[notes/05-prefix-cache.md:1-14]`, `[stacks/ronny/skills/harness-experiment/SKILL.md:1-68]`

---

## 8.3 Harness and Evaluation Terms

* **Harness Experiment**: A controlled testing methodology for agent scaffolding. It enforces strict baselines, single-variable changes, repeated execution runs, and multi-metric comparisons.
* **Flipped Tasks**: Specific evaluation test cases that transition from passing to failing (regression) or failing to passing (improvement) between a baseline run and a candidate run.
* **Trajectory Review**: An oversight practice that inspects the complete step-by-step execution path and intermediate tool calls of an agent rather than merely evaluating its final output.

```mermaid
graph TD
    Eval["End-to-End Eval"] --> Baseline["Record Baseline"]
    Baseline --> Change["Make Single Change"]
    Change --> Run["Repeated Runs"]
    Run --> Metrics["Measure Metrics"]
    Metrics --> Flipped["Detect Flipped Tasks"]
    Flipped --> Trajectory["trajectory-review"]
```
Sources: `[stacks/ronny/skills/harness-experiment/SKILL.md:1-68]`, `[stacks/ronny/README.md:43-55]`

---

## 8.4 Agent Oversight and Workflow Terms

* **Subagent Split**: The systematic decision-making process to determine whether a task should be delegated to an isolated subagent or retained within the primary execution loop.
* **Agent Brief**: A structured initialization protocol executed prior to delegation, detailing stakes, user hypotheses, scope boundaries, and verification criteria.
* **Evidence-First Review**: A verification standard requiring concrete empirical evidence before accepting an agent's completion claim, actively stress-testing assumptions and silent decisions.
* **Taste-to-Checks**: A methodology for capturing recurring human corrections and codifying them into automated lints, tests, or CI checks.
* **Handoff Doc**: A structured markdown document containing goals, architectural decisions, rejected alternatives, and next steps designed to allow a fresh session to seamlessly resume work.
* **Review Capacity**: An assessment metric evaluating whether completed agent work is accumulating faster than developers can thoroughly review and stand behind it.

```mermaid
graph TD
    Task["Incoming Task"] --> Split["subagent-split-check"]
    Split -->|delegated| Brief["agent-brief"]
    Brief --> Execution["Agent Execution"]
    Execution --> Review["evidence-first-review"]
    Review --> Handoff["handoff-doc"]
    Review --> Capacity["review-capacity-check"]
```
Sources: `[stacks/ronny/README.md:43-55]`, `[stacks/ronny/skills/harness-experiment/SKILL.md:1-68]`

---

## 8.5 Product, Domain, and Integration Terms

* **TPM (Technical Program Manager)**: The operational role assumed jointly by a requirement requester and their agent to drive tracking, documentation, and closure.
* **DDR (Design Decision Record)**: A structured section within requirement templates capturing architectural options, trade-offs, and final decisions.
* **Meegle**: The Feishu Project management tool used for status tracking, work items, and task lifecycle management.
* **Feishu**: The enterprise collaboration suite where detailed requirement documentation is authored and maintained.
* **Xiaohongshu**: A social content platform targeted by the Jiachen stack's automated content generation pipeline for image posts and vertical videos.

```mermaid
graph LR
    Req["Requirement"] --> TPM["req-tpm Stack"]
    TPM --> Feishu["Feishu Doc Template"]
    TPM --> Meegle["Meegle CLI State"]
    Content["Content Pipeline"] --> Xiaohongshu["Xiaohongshu Publishing"]
```
Sources: `[stacks/req-tpm/README.md:1-64]`, `[.claude-plugin/marketplace.json:20-40]`