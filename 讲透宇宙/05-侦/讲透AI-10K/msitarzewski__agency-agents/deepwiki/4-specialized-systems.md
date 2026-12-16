<!-- source: DeepWiki mcp.deepwiki.com · repo msitarzewski/agency-agents · page 4 Specialized Systems · fetched 2026-11-19 -->

# Specialized Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [engineering/engineering-codebase-onboarding-engineer.md](engineering/engineering-codebase-onboarding-engineer.md)
- [strategy/QUICKSTART.md](strategy/QUICKSTART.md)
- [strategy/nexus-strategy.md](strategy/nexus-strategy.md)
- [strategy/playbooks/phase-3-build.md](strategy/playbooks/phase-3-build.md)
- [strategy/playbooks/phase-6-operate.md](strategy/playbooks/phase-6-operate.md)

</details>



## Purpose and Scope

This document describes **multi-agent subsystems** within The Agency repository—collections of agents that work together in coordinated workflows to solve complex problems requiring multiple specialized roles. These systems represent pre-designed collaboration patterns where two or more agents form a pipeline, feedback loop, or collaborative workflow.

For documentation of individual agents within these systems, see the respective division pages ([Engineering Division](#3.1), [Sales Division](#3.4), [Marketing Division](#3.3), [Specialized Division](#3.12)). For general agent structure and contribution guidelines, see [Agent File Structure](#5.1).

---

## What Makes a System "Specialized"

A specialized system differs from individual agents in three ways:

| Characteristic | Individual Agent | Specialized System |
|---|---|---|
| **Scope** | Single role or domain | Multi-stage workflow requiring handoffs |
| **Dependencies** | Operates independently | Agents depend on outputs from other agents |
| **Integration** | Used ad-hoc by users | Forms a repeatable pipeline or methodology |

**Criteria for inclusion in this document:**
- System involves 2+ agents from this repository working in sequence or parallel.
- Agents share data structures, identity systems, or workflow state.
- System solves a class of problems requiring coordinated expertise (e.g., entity deduplication + agent authentication, or prospecting + technical validation + proposal writing).
- Workflow is documented as a repeatable process, not one-off collaboration.

Sources: [README.md:12-21](), [strategy/nexus-strategy.md:31-45]()

---

## System Catalog Overview

The Agency contains specialized systems organized into four primary categories. The following diagram bridges high-level system names to the specific code entities (agent files) that implement them.

```mermaid
graph TB
    subgraph "Identity & Knowledge"
        TRUST["Identity & Trust Architecture<br/>(specialized/identity-graph-operator.md)<br/>(specialized/agentic-identity-trust.md)"]
        ZK["Knowledge Management<br/>(specialized/zk-steward.md)"]
        MEM["MCP Memory Integration<br/>(Model Context Protocol)"]
    end
    
    subgraph "Governance & Data"
        AUTO_GOV["Automation Governance<br/>(specialized/automation-governance-architect.md)"]
        DATA_REM["AI Data Remediation<br/>(engineering/engineering-ai-data-remediation-engineer.md)"]
    end
    
    subgraph "Revenue & Production"
        SALES_ENG["Sales Engine<br/>(sales/sales-outbound-strategist.md)<br/>(sales/sales-engineer.md)"]
        CHINESE_MKT["Chinese Marketing Stack<br/>(marketing/marketing-douyin-strategist.md)"]
        CONTENT["Content Production System<br/>(marketing/marketing-book-co-author.md)"]
    end
    
    subgraph "Orchestration & Enterprise"
        NEXUS["NEXUS Framework<br/>(strategy/nexus-strategy.md)<br/>(strategy/QUICKSTART.md)"]
        FEISHU["Feishu/Lark Integration<br/>(engineering/engineering-feishu-integration-developer.md)"]
    end

    NEXUS -.orchestrates.-> SALES_ENG
    NEXUS -.orchestrates.-> DATA_REM
    TRUST -.identity services.-> NEXUS
    MEM -.persistence.-> ZK
```

**Diagram: Specialized Systems and Code Entities**

Sources: [README.md:75-266](), [strategy/nexus-strategy.md:57-69]()

---

## NEXUS Multi-Agent Orchestration

### Overview
NEXUS (Network of EXperts, Unified in Strategy) is the master orchestration framework that turns independent agents into a synchronized pipeline. It defines a 7-phase lifecycle from Discovery to Operations, utilizing "Quality Gates" and "Dev↔QA Loops" to ensure reliability.

For details, see [NEXUS Multi-Agent Orchestration](#4.9).

```mermaid
graph LR
    subgraph "NEXUS Core Pipeline"
        P0["Phase 0: Discovery<br/>(Trend Researcher)"]
        P1["Phase 1: Strategy<br/>(Senior Project Manager)"]
        P2["Phase 2: Foundation<br/>(DevOps Automator)"]
        P3["Phase 3: Build<br/>(Dev ↔ QA Loop)"]
        P4["Phase 4: Harden<br/>(Reality Checker)"]
        P5["Phase 5: Launch<br/>(Growth Hacker)"]
        P6["Phase 6: Operate<br/>(Infrastructure Maintainer)"]
    end

    P0 --> P1 --> P2 --> P3 --> P4 --> P5 --> P6
```

**Diagram: The NEXUS 7-Phase Pipeline**

Sources: [strategy/nexus-strategy.md:73-93](), [strategy/QUICKSTART.md:21-42]()

---

## Identity & Trust Architecture

### Overview
A dual-agent system providing entity resolution and cryptographic agent authentication. It establishes "who is who" via an identity graph and "who did what" via trust scoring and verification.

For details, see [Identity & Trust Architecture](#4.1).

Sources: [README.md:252-253]()

---

## Knowledge Management (ZK Steward)

### Overview
A Zettelkasten-based knowledge network builder. It uses atomic note-taking and domain expert switching (e.g., Feynman, Munger perspectives) to build persistent organizational memory.

For details, see [Knowledge Management (ZK Steward)](#4.2).

Sources: [README.md:260]()

---

## MCP Memory Integration

### Overview
Integrates the Model Context Protocol (MCP) to provide persistent memory across agent sessions. It allows agents to `remember`, `recall`, `search`, and `rollback` context without manual copy-pasting between handoffs.

For details, see [MCP Memory Integration](#4.10).

---

## Automation Governance

### Overview
A governance framework for n8n and other automation workflows. It enforces mandatory evaluation gates, reliability baselines, and re-audit triggers managed by the **Automation Governance Architect**.

For details, see [Automation Governance](#4.3).

Sources: [README.md:263]()

---

## AI Data Remediation

### Overview
A self-healing data pipeline system. It uses semantic anomaly compression and local SLMs for deterministic fix generation, ensuring zero data loss in broken production pipelines.

For details, see [AI Data Remediation](#4.4).

Sources: [engineering/engineering-ai-data-remediation-engineer.md:9-11](), [README.md:105]()

---

## Sales Engine

### Overview
An integrated workflow from signal-based prospecting to technical validation. It coordinates the **Outbound Strategist**, **Sales Engineer**, **Proposal Strategist**, and **Pipeline Analyst**.

For details, see [Sales Engine](#4.5).

Sources: [README.md:128-141]()

---

## Chinese Marketing Stack

### Overview
A complete funnel for the Chinese digital ecosystem, covering Douyin content, livestream commerce, and private domain management (WeCom/WeChat).

For details, see [Chinese Marketing Stack](#4.6).

Sources: [README.md:169-172]()

---

## Content Production System

### Overview
Focuses on long-form narrative development, specifically through the **Book Co-Author** agent, which handles win themes and voice protection for executive ghostwriting.

For details, see [Content Production System](#4.7).

Sources: [README.md:167]()

---

## Enterprise Integration (Feishu/Lark)

### Overview
Patterns for integrating agents into the Feishu/Lark Open Platform for corporate training, compliance, and automated internal workflows.

For details, see [Enterprise Integration (Feishu/Lark)](#4.8).

Sources: [README.md:97](), [README.md:264]()

---

