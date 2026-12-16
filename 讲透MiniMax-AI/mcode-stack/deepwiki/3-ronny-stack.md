<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/mcode-stack · page 3 Ronny Stack · fetched 2026-12-14 -->

# Ronny Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stacks/ronny/NOTICE.md](stacks/ronny/NOTICE.md)
- [stacks/ronny/README.md](stacks/ronny/README.md)
- [stacks/ronny/WORKFLOW.md](stacks/ronny/WORKFLOW.md)
- [stacks/ronny/icon.png](stacks/ronny/icon.png)

</details>



## Purpose and Scope

The **Ronny Stack** is the primary R&D lead stack in `mcode-stack`, embodying the workflows, self-check skills, and engineering practices used by Ronny, the R&D lead of MiniMax Code [stacks/ronny/README.md:1-6](). It packages daily operational routines, agent oversight protocols, harness experiment patterns, and Google-derived engineering practices into runnable plugin skills [stacks/ronny/README.md:3-63](). 

As a parent page, this document provides a high-level overview of the Ronny stack architecture, workflow mappings, and licensing framework. For deep technical details, plain-text checklists, and step-by-step executions, consult the respective child pages.

Sources: `stacks/ronny/README.md:1-6`, `stacks/ronny/README.md:3-63`

---

## Installation and Workflow Mapping

The stack can be installed across multiple agent runtimes using marketplace plugin commands or direct file copying [stacks/ronny/README.md:7-38](). For Claude Code, installation is performed via CLI or in-session plugin commands referencing the MiniMax repository [stacks/ronny/README.md:10-26](). Codex and MiniMax Code runtime integrations follow analogous marketplace additions or local skill directory deployments [stacks/ronny/README.md:28-37]().

The core value of the Ronny stack lies in its structured mapping of daily engineering moments to specific agent skills [stacks/ronny/WORKFLOW.md:1-20](). 

```mermaid
graph TD
    NL_Split["Before splitting work across agents"] --> Code_Split["stacks/ronny/skills/subagent-split-check/SKILL.md"]
    NL_Review["After agent finishes change"] --> Code_Review["stacks/ronny/skills/independent-review/SKILL.md"]
    NL_Harness["Before/after harness change"] --> Code_Harness["stacks/ronny/skills/harness-experiment/SKILL.md"]
    NL_Audit["Auditing agent design & tool costs"] --> Code_Audit["stacks/ronny/skills/tool-budget-audit/SKILL.md"]
    
    subgraph "Natural Language Space"
        NL_Split
        NL_Review
        NL_Harness
        NL_Audit
    end
    
    subgraph "Code Entity Space"
        Code_Split
        Code_Review
        Code_Harness
        Code_Audit
    end
```
*Diagram 1: Bridging natural language workflow moments to operational skill paths.*

Sources: `stacks/ronny/README.md:7-38`, `stacks/ronny/WORKFLOW.md:1-20`

---

## Skill Catalog Overview

The Ronny stack catalogs thirteen primary engineering leadership skills and six everyday engineering practice skills [stacks/ronny/README.md:39-71](). Plain-text checklists accompanying these skills are maintained under the stack's `checklists/` directory [stacks/ronny/README.md:73]().

```mermaid
graph TD
    RonnyRoot["stacks/ronny/README.md"] --> Oversight["Agent Oversight Skills (#3.1)"]
    RonnyRoot --> ContextTools["Context, Tools & Harness Skills (#3.2)"]
    RonnyRoot --> SessionCmd["Session & Command Management (#3.3)"]
    RonnyRoot --> EngPrac["Engineering Practice Skills (#3.4)"]

    Oversight --> S1["independent-review, evidence-first-review, trajectory-review"]
    ContextTools --> S2["context-tax-audit, tool-budget-audit, harness-experiment"]
    SessionCmd --> S3["long-session-check, long-command-check, handoff-doc"]
    EngPrac --> S4["engineering-code-review, engineering-small-prs"]

    subgraph "Natural Language Space"
        RonnyRoot
        Oversight
        ContextTools
        SessionCmd
        EngPrac
    end

    subgraph "Code Entity Space"
        S1
        S2
        S3
        S4
    end
```
*Diagram 2: Architectural mapping of Ronny stack categories to underlying skill sub-components.*

Sources: `stacks/ronny/README.md:39-74`

---

## 3.1 Agent Oversight Skills

Agent oversight skills provide rigorous review loops to verify agent output independently of the generation trajectory. These skills address the risk of confirmation bias, unverified assumptions, and unchecked task delegation. 

For detailed definitions of `independent-review`, `evidence-first-review`, `review-capacity-check`, `trajectory-review`, `agent-brief`, and `taste-to-checks`, see [Agent Oversight Skills](#3.1).

Sources: `stacks/ronny/README.md:43-55`, `stacks/ronny/WORKFLOW.md:5-13`

---

## 3.2 Context, Tools, and Harness Skills

Context, tools, and harness skills manage prompt efficiency, token economy, and prompt cache invalidation risks. They evaluate tool cost overheads, prefix caching behavior, and structured harness experiments.

For implementation checklists and audit guides concerning `context-tax-audit`, `tool-budget-audit`, `harness-experiment`, and prefix cache optimizations, see [Context, Tools, and Harness Skills](#3.2).

Sources: `stacks/ronny/README.md:45-50`, `stacks/ronny/WORKFLOW.md:18-19`

---

## 3.3 Session and Command Management Skills

Session and command management skills prevent context drift, long-running shell command failures, and subagent bloat. They provide frameworks for state handoffs, compaction decisions, and subagent consolidation.

For operational checklists covering `long-session-check`, `long-command-check`, `handoff-doc`, and `subagent-split-check`, see [Session and Command Management Skills](#3.3).

Sources: `stacks/ronny/README.md:44-49`, `stacks/ronny/WORKFLOW.md:7-17`

---

## 3.4 Everyday Engineering Practice Skills

Everyday engineering practice skills adapt Google Engineering Practices (CC-BY 3.0) into structured agent-executable guidelines [stacks/ronny/NOTICE.md:1-15](). These cover rigorous code reviews, severity-labeled review comments, review feedback handling, small PR creation, change descriptions, and emergency change management [stacks/ronny/README.md:66-71](). 

Attribution, licensing notes, and the combined MIT / CC-BY 3.0 terms are detailed in `NOTICE.md` [stacks/ronny/NOTICE.md:1-40](). For full specifications, see [Everyday Engineering Practice Skills](#3.4).

Sources: `stacks/ronny/README.md:64-74`, `stacks/ronny/NOTICE.md:1-41`

---

