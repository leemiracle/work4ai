<!-- source: DeepWiki mcp.deepwiki.com · repo cloudflare/security-audit-skill · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [skills/security-audit/SKILL.md](skills/security-audit/SKILL.md)

</details>



The `security-audit` skill is a specialized coding-agent package that transforms a standard coding agent into an autonomous, rigorous security auditor [README.md:1-3](). It orchestrates isolated agents through a structured six-phase pipeline—spanning reconnaissance, coverage-led hunting, candidate validation, structured output, independent record verification, and target-neutral reporting—turning high-level user intents into reproducible, source-grounded security findings [README.md:3-17]().

Rather than executing generic, static checklist scans, the skill prioritizes **exploit-only reporting** [README.md:92-96]() and bounded local execution within an OS-enforced sandbox [SKILL.md:33-41]().

## System Architecture

The skill bridges natural language user requests to concrete code entity operations, orchestrating specialized sub-agents and enforcing strict output schemas and validators.

### From Natural Language to Code Entity Space

The following diagram illustrates how natural language prompts are processed into structured code artifacts and validated against machine-readable schemas.

**Workflow: Intent to Artifacts**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
    User["UserRequest: 'security audit this codebase'"]
    Trigger["TriggerDetection: SKILL.md"]
    end

    subgraph "Agent_Orchestration"
    ResearchAgent["researchAgent: RECONNAISSANCE.md"]
    GeneralAgent["generalAgent: HUNTING.md"]
    ValidatorAgent["adversarialValidator: VALIDATION-AND-REPORTING.md"]
    end

    subgraph "Code_Entity_Space"
    Files["SourceFiles: Target Codebase"]
    ArchMD["architecture.md: RECONNAISSANCE.md"]
    LedgerJSON["coverage-ledger.json: Validation"]
    FindingsJSON["findings.json: report-schema.json"]
    ValidateJS["validate-findings.cjs: Validator"]
    end

    User --> Trigger
    Trigger --> ResearchAgent
    ResearchAgent -- "maps" --> Files
    ResearchAgent -- "writes" --> ArchMD
    ArchMD -- "seeds" --> LedgerJSON
    LedgerJSON --> GeneralAgent
    GeneralAgent -- "proposes" --> ValidatorAgent
    ValidatorAgent -- "emits" --> FindingsJSON
    FindingsJSON -- "checkedBy" --> ValidateJS
```
**Sources:** [README.md:9-16](), [README.md:67-84](), [SKILL.md:12-28]()

### Code-Level Integration Map

The skill integrates with external runtimes, agent delegation platforms, and CLI tooling as detailed below.

**Integration Topology**
```mermaid
graph LR
    subgraph "Agent_Tooling"
    SkillsCLI["SkillsCLI: npx_skills"]
    TaskTool["TaskTool: platform_subagent"]
    end

    subgraph "Security_Audit_Skill"
    SkillMD["SKILL.md: security-audit"]
    AttackClasses["ATTACK-CLASSES.md"]
    ReconMD["RECONNAISSANCE.md"]
    end

    subgraph "External_Requirements"
    NodeJS["NodeJS: validate-findings.cjs"]
    Sandbox["OS_Sandbox: isolation"]
    end

    SkillsCLI --> SkillMD
    SkillMD --> AttackClasses
    SkillMD --> ReconMD
    SkillMD --> TaskTool
    SkillMD -- "requires" --> NodeJS
    SkillMD -- "requires" --> Sandbox
```
**Sources:** [README.md:24-47](), [SKILL.md:21-41]()

## Child Pages Overview

The following child pages contain the detailed technical specifications for operating, configuring, and extending the security-audit skill.

### 1.1. Getting Started
The getting started guide details the installation process using the `Skills CLI`, operating modes (guidance mode versus full audit mode triggers), system requirements, output directory structures, and the additive multi-run behavior that accumulates audit coverage across multiple invocations [README.md:49-90](), [SKILL.md:10-53](). 
For details, see [Getting Started](#1.1).

### 1.2. Design Principles
This section outlines the foundational philosophy of the skill: source-first and exploit-only reporting, mandatory adversarial validation where findings are checked by a fresh agent, verdict classifications (`confirmed` vs `needs_validation` vs `rejected`), impact-based severity anchors, and explicit audit anti-patterns [README.md:92-99](), [SKILL.md:8-10]().
For details, see [Design Principles](#1.2).

### 1.3. Run Profiles, Budgets & Execution Safety
Covers the execution parameters including quick, standard, and deep run profiles, cost budgets and reserves, the strict OS-enforced sandbox requirements for target-controlled processes, write isolation boundaries, and the parent-side artifact promotion procedure [SKILL.md:32-76]().
For details, see [Run Profiles, Budgets & Execution Safety](#1.3).

**Sources:** [README.md:1-106](), [SKILL.md:1-94]()

---

