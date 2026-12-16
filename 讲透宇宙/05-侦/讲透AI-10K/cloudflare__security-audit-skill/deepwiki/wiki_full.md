# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/security-audit/SKILL.md](skills/security-audit/SKILL.md)

</details>



## Purpose and Scope

This page covers the initial setup, execution prerequisites, operating modes, output directory layout, write isolation mechanisms, and additive multi-run behaviors of the `security-audit` skill. It bridges natural language intent into deterministic code execution, establishing how coding agents transition from general assistance to a sandboxed security audit harness [README.md:1-5](), [skills/security-audit/SKILL.md:10-18]().

Sources: [README.md:1-5](), [skills/security-audit/SKILL.md:10-18]()

## Installation

The skill is installed via the [Skills CLI](https://skills.sh), allowing integration into local project repositories or global user environments [README.md:49-51]().

To install the skill locally within a specific project:
```bash
npx skills add https://github.com/cloudflare/security-audit-skill \
  --skill security-audit
```

To perform a user-level global installation:
```bash
npx skills add https://github.com/cloudflare/security-audit-skill \
  --skill security-audit \
  --global
```

Sources: [README.md:49-67]()

## Operating Modes and Triggers

The skill supports two distinct operating modes determined by the user's natural language request [skills/security-audit/SKILL.md:10-18]().

- **Guidance Mode**: Default operational state. Activated for security questions, targeted vulnerability research, or methodology triage. The agent performs analysis without initializing full pipeline phases, creating output directories, or writing audit artifacts [skills/security-audit/SKILL.md:14]().
- **Full Audit Mode**: Activated when the user explicitly requests an audit, penetration test, comprehensive security review, or report artifacts. Executes all six audit phases and writes structured files [README.md:84](), [skills/security-audit/SKILL.md:15]().

### Diagram: Trigger Resolution to Operating Modes

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["User Input: 'audit codebase' or 'is this function safe?'"]
    end

    subgraph "Code Entity Space"
        SKILL["SKILL.md Mode Evaluator"]
        GM["Guidance Mode (Read-Only / No Artifacts)"]
        FAM["Full Audit Mode (6-Phase Pipeline)"]
    end

    NL -->|"Parses Intent"| SKILL
    SKILL -->|"Question / Focused Review"| GM
    SKILL -->|"Explicit Audit / Pen-Test Request"| FAM
```
Sources: [README.md:84](), [skills/security-audit/SKILL.md:10-18]()

## System Requirements and Sandbox Execution

Executing target code, builds, tests, or fuzzers requires strict isolation [README.md:86-91](), [skills/security-audit/SKILL.md:31-43]().

- **Coding Agent**: A model supporting tool use (function calling) and parallel sub-agent delegation [README.md:88]().
- **Node.js**: Required to execute zero-dependency validation utilities (`validate-findings.cjs`, `validate-coverage-ledger.cjs`) [README.md:89]().
- **OS-Enforced Sandbox**: Target execution must occur within a constrained environment providing:
  - Disconnected external networking (isolated loopback allowed for local client/server traffic) [skills/security-audit/SKILL.md:35]().
  - Sanitized allowlisted environment variables with scratch-local `HOME` and temporary caches [skills/security-audit/SKILL.md:36]().
  - Read-only target source paths, with target-controlled processes restricted to writing exclusively within assigned `scratch/` directories [skills/security-audit/SKILL.md:37]().
  - Explicit resource bounds on CPU, memory, process counts, file sizes, and wall-clock execution time [skills/security-audit/SKILL.md:38]().

Sources: [README.md:86-91](), [skills/security-audit/SKILL.md:31-43]()

## Output Directory Layout, Write Isolation, and Promotion

In full audit mode, the orchestrator resolves an output directory defaulting to `~/security-audit-skill/<repo-name>/run-<N>` [README.md:84](), [skills/security-audit/SKILL.md:51](). 

The parent agent retains exclusive write permissions over shared run files (`run-metadata.json`, `architecture.md`, `coverage-ledger.json`, `findings.json`, `REPORT.md`, `FINDINGS-DETAIL.md`, `NEEDS-VALIDATION.md`) [skills/security-audit/SKILL.md:56-65](). Sub-agents execute within isolated roots under `<output-dir>/agents/<agent-id>/`, holding distinct `scratch/` and `artifacts/` directories [skills/security-audit/SKILL.md:66]().

### Diagram: Write Isolation and Parent-Side Promotion Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        Req["User Request: 'do a security review, output to ~/audits/my-project'"]
    end

    subgraph "Code Entity Space"
        Parent["Parent Orchestrator (SKILL.md)"]
        Scratch["Agent scratch/ (Sandbox Writable)"]
        Promo["Parent-Side Promotion Procedure"]
        Artifacts["Parent-Owned retained artifacts/"]
    end

    Req -->|"Resolves Output Path"| Parent
    Parent -->|"Spawns Agent"| Scratch
    Scratch -->|"Produces Candidate Output"| Promo
    Promo -->|"Validates file descriptors, fstat, byte limits"| Artifacts
```
Sources: [README.md:84](), [skills/security-audit/SKILL.md:46-76]()

Sources: [README.md:84](), [skills/security-audit/SKILL.md:46-76]()

## Additive Multi-Run Behavior

Audit runs against the same repository are additive [README.md:22](). When prior ledgers or findings exist in the output path, subsequent runs leverage them to:
- Skip fully verified or addressed coverage units, optimizing execution budgets [README.md:22]().
- Revalidate modified source code areas while maintaining current-source evidence chains [README.md:22]().
- Resolve stale leads, unverified claims, or conflicting previous verdicts [README.md:22]().

Sources: [README.md:22]()

---

# Page: Design Principles

# Design Principles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/ATTACK-CLASSES.md](skills/security-audit/ATTACK-CLASSES.md)
- [skills/security-audit/SKILL.md](skills/security-audit/SKILL.md)

</details>



This page defines the core design principles of the `security-audit-skill` (`[skills/security-audit/SKILL.md:1-4]()`). The skill is built on a philosophy of adversarial engineering and defensive, source-first evaluation. Rather than acting as a static analysis tool that flags theoretical "code smells" or checklist deviations, it operates as an active security researcher that prioritizes exploitable impact, strict agent independence, rigorous verdict categorization, and repeatable multi-run execution.

---

## 1. Source-First, Exploit-Only Reporting

The skill enforces a strict defensive workflow where every reported vulnerability must be grounded in concrete source evidence and an actionable exploit scenario (`[skills/security-audit/SKILL.md:8-9]()`). Candidates lacking an identified affected principal, resource, or security outcome are automatically rejected (`[skills/security-audit/SKILL.md:8-9]()`). 

* **Source-First**: Analysis begins with architecture mapping and source inspection (`[skills/security-audit/SKILL.md:33-37]()`). Static findings must point to specific lines and code constructs.
* **Exploit-Only**: Theoretical risks or missing defense-in-depth layers without an active trust boundary violation are classified as hardening suggestions rather than findings (`[skills/security-audit/SKILL.md:8-9]()`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["SKILL.md: Source Inspection"] --> B["ATTACK-CLASSES.md: Sink Analysis"]
        B --> C["coverage-ledger.json: Unit Tracking"]
        C --> D["findings.json: Candidate Record"]
    end

    subgraph "Natural Language Space"
        E["Raw Code Pattern"] --> F["Identify Trust Boundary"]
        F --> G["Establish Exploit Scenario"]
        G --> H["Confirmed Finding"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H

    style A stroke-width:2px
    style D stroke-width:2px
```
Title: "Source-First Finding Derivation"
**Sources:** `[skills/security-audit/SKILL.md:8-9](), [skills/security-audit/ATTACK-CLASSES.md:5-7]()`

---

## 2. Adversarial Validation and Agent Independence

The execution architecture enforces a strict separation of duties between the hunting phase and the validation phase. Agents are assigned distinct operational roles (`[skills/security-audit/SKILL.md:21-29]`).

* **Role Separation**: The `general` or hunter agent discovers potential vulnerabilities and constructs candidate records, while independent `research` agents act as adversarial verifiers (`[skills/security-audit/SKILL.md:25-27]()`).
* **Disprove-First Mandate**: Validation agents are tasked with actively attempting to *disprove* candidate findings, eliminating false positives, environmental assumptions, and benign patterns before any record is finalized in shared state (`[skills/security-audit/SKILL.md:25-27]()`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        SF["research agent: Exploration"] --> CL["coverage-ledger.json: Ledger State"]
        CL --> GA["general agent: Hunter Wave"]
        GA --> CF["findings.json: Candidate Record"]
        CF --> VF["research agent: Validator"]
    end

    subgraph "Natural Language Space"
        N1["Map Codebase & Sinks"] --> N2["Execute Coverage Hunting"]
        N2 --> N3["Propose Candidate Finding"]
        N3 --> N4["Adversarial Disproof Challenge"]
    end

    SF -.-> N1
    GA -.-> N2
    CF -.-> N3
    VF -.-> N4

    style CF stroke-width:2px
    style VF stroke-width:2px
```
Title: "Adversarial Validation Workflow and Agent Roles"
**Sources:** `[skills/security-audit/SKILL.md:21-29]()`

---

## 3. Confirmed vs. Needs Validation vs. Rejected Verdicts

Candidate findings flow through a rigorous verdict taxonomy stored in the structured output schema (`[skills/security-audit/SKILL.md:8-9]`, `[skills/security-audit/SKILL.md:40-43]()`). Every finding must resolve to one of three canonical states:

* **`confirmed`**: Source evidence and bounded local validation or sandboxed execution establish the full boundary violation and meaningful security impact (`[skills/security-audit/SKILL.md:8-9]()`).
* **`needs_validation`**: The decisive fact, deployment context, provider configuration, or platform identity required to prove or disprove the finding lies outside the local source or sandboxed fixture (`[skills/security-audit/SKILL.md:40-43]()`). The record must state the missing fact and the safe owner-observed check required to resolve it (`[skills/security-audit/SKILL.md:40-43]()`).
* **`rejected`**: The candidate was disproven during validation, lacks a concrete affected principal/resource, or represents an expected defense-in-depth trade-off (`[skills/security-audit/SKILL.md:8-9]()`). Retaining rejected findings prevents redundant hunter loops in subsequent runs.

```mermaid
graph TD
    Candidate["Candidate Finding Record"] --> CheckEvidence{"Source Evidence & Sandbox Check"}
    
    CheckEvidence -- "Full Boundary Violated" --> Confirmed["confirmed Verdict"]
    CheckEvidence -- "External Fact Missing" --> NeedsVal["needs_validation Verdict"]
    CheckEvidence -- "Disproven / Benign" --> Rejected["rejected Verdict"]

    style Confirmed stroke-width:2px
    style NeedsVal stroke-width:2px
    style Rejected stroke-width:2px
```
Title: "Verdict Decision Tree"
**Sources:** `[skills/security-audit/SKILL.md:8-9](), [skills/security-audit/SKILL.md:40-43]()`

---

## 4. Impact-Based Severity Anchors

Severity ratings are derived strictly from the intersection of exploitability and damage magnitude rather than checklist adherence (`[skills/security-audit/SKILL.md:8-9]()`). 

* **Critical**: Unauthenticated remote code execution, complete data exfiltration of sensitive stores, or full administrative compromise without prerequisites (`[skills/security-audit/SKILL.md:8-9]()`).
* **High**: Authenticated remote code execution, complete RBAC or permission model defeat for consequential actions, or unauthorized data modification (`[skills/security-audit/SKILL.md:8-9]()`).
* **Medium**: Targeted cross-site scripting, logic bypasses with restricted blast radius, or conditional leaks of non-public application data (`[skills/security-audit/SKILL.md:8-9]()`).
* **Low**: Hardening gaps, missing secondary defense layers where primary boundaries hold, or disclosure of non-sensitive public configuration metadata (`[skills/security-audit/SKILL.md:8-9]()`).

**Sources:** `[skills/security-audit/SKILL.md:8-9]()`

---

## 5. Audit Anti-Patterns

The framework explicitly guards against common automated auditing anti-patterns that introduce noise and hallucination:

| Anti-Pattern | Description | Skill Correction |
| :--- | :--- | :--- |
| **OWASP Checklist Obsession** | Flagging every nominal deviation from the OWASP Top 10 without context. | Restricts focus to real trust boundary violations defined in Phase 1 reconnaissance (`[skills/security-audit/SKILL.md:8-9]()`). |
| **Inflated Severity** | Rating missing defense-in-depth layers or hardening gaps as `HIGH` or `CRITICAL`. | Relegates secondary missing controls to non-finding hardening notes (`[skills/security-audit/SKILL.md:8-9]()`). |
| **Theoretical RCE** | Reporting remote code execution without tracing an untrusted source to a dangerous sink. | Enforces a complete execution trace and sandboxed reproduction path (`[skills/security-audit/SKILL.md:8-9]()`). |
| **Environment Blindness** | Flagging issues already mitigated by upstream CDNs, firewalls, or runtime wrappers. | Mandates platform and deployment context analysis during reconnaissance (`[skills/security-audit/SKILL.md:40-43]()`). |
| **Noise Duplication** | Reporting the exact same underlying logic flaw across dozens of individual files. | Consolidates related code patterns into single structured findings during validation (`[skills/security-audit/SKILL.md:8-9]()`). |

**Sources:** `[skills/security-audit/SKILL.md:8-9](), [skills/security-audit/SKILL.md:40-43]()`

---

# Page: Run Profiles, Budgets & Execution Safety

# Run Profiles, Budgets & Execution Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/HUNTING.md](skills/security-audit/HUNTING.md)
- [skills/security-audit/SKILL.md](skills/security-audit/SKILL.md)
- [skills/security-audit/VALIDATION-AND-REPORTING.md](skills/security-audit/VALIDATION-AND-REPORTING.md)

</details>



## Purpose and Scope

This page details the operational boundaries, resource constraints, OS-enforced sandbox specifications, write isolation mechanics, and the trusted parent-side artifact promotion procedure required during a security audit run. These controls ensure that target-controlled processes operate within strict containment, preventing host contamination, credential leakage, or unauthorized modification of shared repository state and audit artifacts.

Sources: `skills/security-audit/SKILL.md:31-76`, `skills/security-audit/HUNTING.md:5-10`

---

## Run Profiles, Cost Budgets, and Reserves

The security audit skill governs resource consumption through structured assignment rules and budget allocations. When profiles or cost budgets cap agent counts or execution depth, units are prioritized deterministically [skills/security-audit/HUNTING.md:5-8]. 

Key budget and reservation constraints include:
- **Unit Ranking**: Units are ranked by entry surface trust (unauthenticated/lowest-trust first), resource value (credentials, cross-tenant data, code execution), prior gaps/changed source, and historical yield [skills/security-audit/HUNTING.md:7]. Ties break lexicographically by canonical `coverage_id` [skills/security-audit/HUNTING.md:8].
- **Budget Exhaustion**: Units that exceed resource boundaries or cannot reserve critics and validation are explicitly marked as `deferred` with the reason `budget_cannot_reserve_critics_and_validation` [skills/security-audit/HUNTING.md:5].
- **Deterministic Assignment**: The parent coordinates runs by assigning units to specific delegated roles (`research` or `general` agents) while ensuring budgets reserve adequate capacity for independent validation waves [skills/security-audit/HUNTING.md:5, SKILL.md:21-28].

Sources: `skills/security-audit/SKILL.md:21-28`, `skills/security-audit/HUNTING.md:5-8`

---

## OS-Enforced Sandbox Requirements

Source inspection is read-only [skills/security-audit/SKILL.md:33]. Any target-controlled builds, tests, processes, browsers, emulators, fuzzers, and fixture processing must execute entirely within an OS-enforced sandbox that enforces the following controls simultaneously [skills/security-audit/HUNTING.md:71-76]:

- **Network Isolation**: No external network access is permitted; an isolated loopback namespace is restricted exclusively to local client/server fixture testing [skills/security-audit/SKILL.md:35, HUNTING.md:76].
- **Environment Sanitation**: Execution starts from an empty environment populated solely from an explicit allowlist of safe, non-secret variables, using scratch-local `HOME`, temporary directories, and caches [skills/security-audit/SKILL.md:36].
- **Read-Only Targets & Toolchains**: Target source and toolchains are mounted read-only, with the target-controlled process constrained to write only within its assigned `scratch/` directory [skills/security-audit/SKILL.md:37].
- **Resource Bounds**: Explicit low limits are enforced on CPU, memory, process count, file size, disk usage, and wall-clock time [skills/security-audit/SKILL.md:38].
- **Fallback Rule**: If any required sandbox control is unavailable, execution of target code must be skipped entirely, reporting the missing capability as a `needs_validation` blocker alongside a safe validation plan [skills/security-audit/SKILL.md:40, HUNTING.md:77].

```mermaid
graph TD
    ParentProcess["ParentProcess"] -->|Spawns| SandboxBoundary["SandboxBoundary"]
    SandboxBoundary -->|Isolates| TargetProcess["TargetProcess"]
    TargetProcess -->|RestrictedWrites| ScratchDir["scratch/"]
    TargetProcess -->|Read-Only| TargetSource["TargetSource"]
    SandboxBoundary -->|Blocks| ExternalNetwork["ExternalNetwork"]
    SandboxBoundary -->|Sanitizes| Environment["EnvironmentAllowlist"]

    subgraph OS-Enforced Sandbox
      SandboxBoundary
      TargetProcess
      ScratchDir
      TargetSource
    end
```
*Figure 1: OS-Enforced Sandbox Isolation Boundary mapping runtime constraints to container execution.*

Sources: `skills/security-audit/SKILL.md:31-43`, `skills/security-audit/HUNTING.md:71-80`

---

## Write Isolation and Agent Boundaries

Write isolation prevents delegated agents and target code from tampering with shared state, source files, or peer directories. 

- **Parent-Owned Shared State**: The parent agent is the exclusive writer for core audit files, including `run-metadata.json`, `architecture.md`, `coverage-ledger.json`, `findings.json`, `REPORT.md`, `FINDINGS-DETAIL.md`, and `NEEDS-VALIDATION.md` [skills/security-audit/SKILL.md:56-65].
- **Agent Scratch Roots**: Each hunter or verifier operates within a unique directory root at `<output-dir>/agents/<agent-id>/`, containing isolated `scratch/` and `artifacts/` subdirectories [skills/security-audit/SKILL.md:66].
- **Agent ID Constraints**: Canonical agent IDs must match the regex `^[a-z0-9][a-z0-9_-]{0,63}$` and are strictly lowercased to prevent case-fold collisions. They must not match Windows device names (`con`, `prn`, `aux`, `nul`, `com1`-`com9`, `lpt1`-`lpt9`) [skills/security-audit/SKILL.md:66].
- **Restricted Access**: Agents and target processes may write exclusively to their assigned `scratch/` directory. Retained `artifacts/` directories are never exposed to the sandbox and remain writable only by trusted parent-side code [skills/security-audit/SKILL.md:66].

Sources: `skills/security-audit/SKILL.md:54-67`, `skills/security-audit/HUNTING.md:9`

---

## Parent-Side Artifact Promotion Procedure

Because target-controlled processes run inside scratch directories with untrusted outputs, moving files to the permanent, shared `artifacts/` directory requires a strict, race-safe promotion procedure executed exclusively by trusted parent-side code [skills/security-audit/SKILL.md:68-76].

### The 11-Step Promotion Algorithm

1. **Path Validation**: Validate the declared relative path, rejecting absolute paths, empty components, `.`, `..`, or symlinked components [skills/security-audit/SKILL.md:71, VALIDATION-AND-REPORTING.md:61].
2. **Scratch Component Walk**: Walk each parent component from the retained scratch-root descriptor using no-follow directory-relative operations without reopening by path [skills/security-audit/SKILL.md:72, VALIDATION-AND-REPORTING.md:63].
3. **Leaf Open**: Open the leaf with no-follow and non-blocking flags [skills/security-audit/SKILL.md:73, VALIDATION-AND-REPORTING.md:65].
4. **Initial Stat Verification**: Verify via `fstat` that the target is a regular file with a link count of exactly one and remains within declared per-file and cumulative byte limits [skills/security-audit/SKILL.md:74, VALIDATION-AND-REPORTING.md:66].
5. **Read Enforcement**: Enforce byte limits continuously while reading from the file descriptor [skills/security-audit/SKILL.md:75, VALIDATION-AND-REPORTING.md:68].
6. **Post-Read Verification**: Copy exactly the verified size, re-run `fstat`, and reject any identity, type, link count, or size discrepancies [skills/security-audit/SKILL.md:75, VALIDATION-AND-REPORTING.md:69].
7. **Artifact Destination Walk**: Walk destination parent components from the retained artifacts-root descriptor using no-follow operations, verifying existing components are real directories and exclusively creating missing ones before verification [skills/security-audit/SKILL.md:76, VALIDATION-AND-REPORTING.md:71].
8. **Exclusive Leaf Creation**: Create the leaf exclusively without following links, verify the opened destination is a regular file with a link count of one, and copy data from the verified source descriptor without reopening [skills/security-audit/SKILL.md:76, VALIDATION-AND-REPORTING.md:75].
9. **Platform Equivalents**: Use equivalent race-safe APIs on non-POSIX systems [skills/security-audit/SKILL.md:76, VALIDATION-AND-REPORTING.md:78].
10. **Strict Rejections**: Never recursively copy or glob scratch, extract archives into artifacts, or open/promote symlinks, FIFOs, sockets, devices, directories, hard links, changing files, or files exceeding bounds [skills/security-audit/SKILL.md:76, VALIDATION-AND-REPORTING.md:79].
11. **Failure Handling**: If any check fails, discard the scratch entry. If decisive evidence is affected, retain `needs_validation` accompanied by the exact promotion blocker [skills/security-audit/SKILL.md:76, VALIDATION-AND-REPORTING.md:82].

```mermaid
graph TD
    ParentPromotion["ParentPromotionProcess"] -->|1. Validate Path| PathCheck["CheckRelativePath"]
    PathCheck -->|2. Walk Scratch| ScratchWalk["NoFollowScratchWalk"]
    ScratchWalk -->|3-4. Open & Fstat| FstatCheck["VerifyRegularFileAndLinks"]
    FstatCheck -->|5-6. Read & Re-verify| ReadVerify["EnforceByteLimitsAndRecheck"]
    ReadVerify -->|7. Walk Artifacts| ArtifactWalk["NoFollowArtifactsWalk"]
    ArtifactWalk -->|8. Exclusive Copy| ExclusiveCopy["PromoteToArtifactsRoot"]
    ExclusiveCopy -->|Success| RetainedArtifacts["RetainedArtifacts"]
    ExclusiveCopy -->|Failure| DiscardOrBlock["DiscardOrMarkNeedsValidation"]

    subgraph Trusted Parent Domain
      ParentPromotion
      PathCheck
      ScratchWalk
      FstatCheck
      ReadVerify
      ArtifactWalk
      ExclusiveCopy
    end
```
*Figure 2: Trusted Parent-Side Artifact Promotion Procedure data flow and security validation checkpoints.*

Sources: `skills/security-audit/SKILL.md:68-76`, `skills/security-audit/VALIDATION-AND-REPORTING.md:50-85`

---

# Page: Six-Phase Audit Pipeline

# Six-Phase Audit Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/security-audit/SKILL.md](skills/security-audit/SKILL.md)

</details>



The `security-audit-skill` operates through a structured, six-phase pipeline designed to transform a raw codebase into a verified set of security findings. This pipeline moves from high-level architectural mapping and deterministic coverage setup to coverage-led hunting, independent candidate validation, structured schema enforcement, independent record verification, and target-neutral reporting [README.md:9-16]().

The orchestration follows a strict sequence to ensure that findings are grounded in actual trust boundaries and data flows of the application [skills/security-audit/SKILL.md:77-87]().

### Pipeline Architecture Overview

The following diagram maps the logical pipeline phases to concrete file artifacts and execution components across the codebase.

**Pipeline Data Flow and Code Entity Mapping**
```mermaid
graph TD
    subgraph "Phase1:Recon"
        A["RECONNAISSANCE.md"] --> B["architecture.md"]
        A --> C["coverage-ledger.json"]
    end

    subgraph "Phase2:Hunt"
        C --> D["HUNTING.md"]
        E["ATTACK-CLASSES.md"] --> D
        D --> F["coverage-critic"]
    end

    subgraph "Phase3:Validation"
        F --> G["CandidateValidation"]
    end

    subgraph "Phase4to6:OutputAndVerification"
        G --> H["findings.json"]
        H --> I["validate-findings.cjs"]
        I --> J["REPORT.md"]
        I --> K["FINDINGS-DETAIL.md"]
        I --> L["NEEDS-VALIDATION.md"]
    end

    style B stroke-width:2px
    style C stroke-width:2px
    style H stroke-width:2px
    style I stroke-width:2px
```
**Sources:** [README.md:9-16](), [skills/security-audit/SKILL.md:77-87]()

---

## Phase 1: Reconnaissance

The pipeline begins by deploying parallel `research` agents to map architecture, trust boundaries, input surfaces, and prior evidence [README.md:11](). This phase populates `architecture.md` and initializes `coverage-ledger.json` [README.md:11]().

For details, see [Phase 1: Reconnaissance](#2.1).

**Sources:** [README.md:9-11](), [skills/security-audit/RECONNAISSANCE.md:1-44]()

---

## Phase 2: Coverage-Led Vulnerability Hunting

In Phase 2, isolated `general` agents are assigned specific coverage units from `coverage-ledger.json` [README.md:12](). Hunters execute checks against code paths, record their results, and interact with coverage critics to identify unexamined gaps [README.md:12]().

For details, see [Phase 2: Coverage-Led Vulnerability Hunting](#2.2).

### Coverage Ledger Model

The coverage ledger (`coverage-ledger.json`) tracks units of work, canonical coverage IDs, execution statuses, local checks, and state invariants [README.md:11]().

For details, see [Coverage Ledger Model](#2.2.1).

**Sources:** [README.md:12](), [skills/security-audit/HUNTING.md:1-108]()

---

## Phase 3: Candidate Validation

Every discovered candidate is routed to a fresh, independent verifier [README.md:13](). Verifiers apply a disprove-first mandate, utilizing sandboxed reproduction to test exploitability before records are written [README.md:13]().

For details, see [Phase 3: Candidate Validation](#2.3).

**Sources:** [README.md:13](), [skills/security-audit/VALIDATION-AND-REPORTING.md:3-30]()

---

## Phases 4–6: Structured Output, Record Verification & Reporting

The final stages enforce machine-readable output schemas (`findings.json` validated via `validate-findings.cjs`), perform fresh-eyes independent record verification with replacement re-verification, and derive target-neutral reports (`REPORT.md`, `FINDINGS-DETAIL.md`, `NEEDS-VALIDATION.md`) [README.md:14-16]().

For details, see [Phases 4–6: Structured Output, Record Verification & Reporting](#2.4).

**Sources:** [README.md:14-16](), [skills/security-audit/VALIDATION-AND-REPORTING.md:31-108]()

---

### System Entity Mapping

The following sequence diagram illustrates how parent orchestration interacts with delegated agent roles and validation scripts during pipeline execution.

**Execution Sequence and Component Interaction Map**
```mermaid
sequenceDiagram
    participant Parent as "ParentAgent"
    participant ResearchAgent as "researchAgent"
    participant GeneralAgent as "generalAgent"
    participant Validator as "validate-findings.cjs"
    participant FS as "Filesystem"

    Parent->>ResearchAgent: "Execute Phase 1 Reconnaissance"
    ResearchAgent-->>FS: "Write architecture.md & coverage-ledger.json"
    Parent->>GeneralAgent: "Execute Phase 2 Coverage-Led Hunting"
    GeneralAgent-->>FS: "Update coverage-ledger.json & write results"
    Parent->>ResearchAgent: "Execute Phase 3 Candidate Validation"
    ResearchAgent-->>FS: "Validate or reject candidates"
    Parent->>FS: "Write findings.json (Phase 4)"
    Parent->>Validator: "Run validate-findings.cjs"
    Validator-->>Parent: "Schema & semantic pass/fail"
    Parent->>ResearchAgent: "Execute Phase 5 Independent Record Verification"
    ResearchAgent-->>FS: "Verify or replace records"
    Parent->>FS: "Derive REPORT.md & FINDINGS-DETAIL.md (Phase 6)"
```
**Sources:** [README.md:9-18](), [skills/security-audit/SKILL.md:21-28]()

---

# Page: Phase 1: Reconnaissance

# Phase 1: Reconnaissance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/RECONNAISSANCE.md](skills/security-audit/RECONNAISSANCE.md)
- [skills/security-audit/SKILL.md](skills/security-audit/SKILL.md)

</details>



The Reconnaissance phase is the foundational stage of the security audit workflow. Its purpose is to transition from an unknown codebase to a structured understanding of the application's architecture, trust boundaries, input surfaces, execution limits, and prior historical evidence. This phase utilizes parallel `research` agents to gather source-grounded facts, which the parent process synthesizes into `architecture.md` and initializes the shared `coverage-ledger.json` before any vulnerability hunting begins.

Sources: [skills/security-audit/RECONNAISSANCE.md:1-7](), [skills/security-audit/SKILL.md:46-53]()

## Parallel Research Strategy

Rather than executing a linear code crawl, Phase 1 launches specialized `research` agents in parallel. Each agent focuses on a distinct architectural and security dimension of the repository. These agents return structured facts to the parent and do not write files directly.

### Agent 1a: Product, Stack, and Local Operation
This agent examines the target to identify the software type, intended users, operators, trust-sensitive actions, languages, frameworks, build systems, runtimes, and locally visible deployment models [skills/security-audit/RECONNAISSANCE.md:9-17](). It determines repository-relative entry points, subsystem boundaries, and offline build/test commands [skills/security-audit/RECONNAISSANCE.md:13-16](). It also identifies comparable mainstream software from local documentation and dependencies to establish a security baseline [skills/security-audit/RECONNAISSANCE.md:17]().

### Agent 1b: Principals, Authority, and Controls
This agent inspects all source code establishing identity, authorization, isolation, and privilege [skills/security-audit/RECONNAISSANCE.md:24-25](). It maps lower-trust principals and their design-time actions, authentication or peer identity mechanisms at entry surfaces, per-resource authorization, tenant/owner scopes, process/workload/plugin/local-IPC authority, and privilege changes or recovery paths [skills/security-audit/RECONNAISSANCE.md:25-30]().

### Agent 1c: Entry Surfaces, Copies, and Sinks
This agent inventories every source-visible location where external or lower-trust input enters the application [skills/security-audit/RECONNAISSANCE.md:35-39](). It tracks input streams across HTTP/browser traffic, RPC/messaging protocols, file/archive parsers, CLI/env/config loaders, plugins/dependencies/CI hooks, cloud events/IAM selectors, model context/tool arguments, mobile/deep-link/webview handlers, and local IPC [skills/security-audit/RECONNAISSANCE.md:39](). It follows major data transformations, stored or derived copies, and security-relevant sinks [skills/security-audit/RECONNAISSANCE.md:40]().

### Agent 1d: Local Execution and Deployment Visibility
This agent reads tests, build definitions, manifests, packaging specifications, and environment overlays [skills/security-audit/RECONNAISSANCE.md:46-47](). It identifies small offline tests or existing fixtures capable of validating trust boundaries with dummy data inside an OS-enforced sandbox, determines processes usable with an isolated loopback network namespace, and flags prohibited commands that fetch dependencies or contact paid APIs [skills/security-audit/RECONNAISSANCE.md:48-50](). It also verifies whether the local platform can enforce required sandbox constraints and secure artifact promotion controls [skills/security-audit/RECONNAISSANCE.md:53-54]().

Sources: [skills/security-audit/RECONNAISSANCE.md:7-55]()

### Reconnaissance Mapping Diagram

The following diagram bridges natural language recon concepts to concrete code entities across the repository structure, illustrating how parallel agents analyze specific file patterns.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["package.json / go.mod / Cargo.toml"]
        B["src/main.ts / cmd/server/main.go"]
        C["src/middleware/auth.ts / auth/verifier.go"]
        D["src/routes/ / api/v1/controllers/"]
        E["src/db/client.ts / utils/exec.go"]
    end

    subgraph "Research Agents (Natural Language Space)"
        R1["Agent 1a: Product & Stack"]
        R2["Agent 1b: Principals & Controls"]
        R3["Agent 1c: Entry Surfaces & Sinks"]
        R4["Agent 1d: Execution & Deployment"]
    end

    subgraph "Output Artifacts"
        Arch["architecture.md"]
        Ledger["coverage-ledger.json"]
    end

    A --> R1
    B --> R1
    C --> R2
    D --> R3
    E --> R3
    A --> R4
    B --> R4

    R1 --> Arch
    R2 --> Arch
    R3 --> Arch
    R4 --> Ledger
```

Sources: [skills/security-audit/RECONNAISSANCE.md:7-55](), [skills/security-audit/SKILL.md:56-65]()

## Prior-Run Input Integration

Before selecting work units for the current audit run, the parent inspects every available prior `coverage-ledger.json` and `findings.json` associated with the repository [skills/security-audit/RECONNAISSANCE.md:59-61]().

| Prior State | Revalidation Strategy | Ledger & Hunting Consequence |
| :--- | :--- | :--- |
| **Unchanged Confirmed** | Compare source locations, controls, and identity against current source [skills/security-audit/RECONNAISSANCE.md:63]. | Carry prior `confirmed` record into current candidate set with same fingerprint. Link to a planned unit with `prior_status: "prior_confirmed_same_source"` and put root cause on hunter exclusion list [skills/security-audit/RECONNAISSANCE.md:64]. |
| **Changed Source** | Detect changes in relevant source code or qualifying conditions [skills/security-audit/RECONNAISSANCE.md:65]. | Build a current planned `prior_confirmed_changed_source` revalidation unit. Do not exclude root cause from hunting [skills/security-audit/RECONNAISSANCE.md:65]. |
| **Needs Validation / Blocked** | Verify if current source still supports the trace for blocked records [skills/security-audit/RECONNAISSANCE.md:67]. | Carry still-blocked record with same fingerprint under `prior_status: "prior_needs_validation"`. Treat as high-priority work unit [skills/security-audit/RECONNAISSANCE.md:66-67]. |
| **Rejected** | Check if current evidence alters the failed trace or missing conditions [skills/security-audit/RECONNAISSANCE.md:68]. | Treat as stale claims unless current evidence changes the failure mode. Unchanged rejection suppresses only that exact claim [skills/security-audit/RECONNAISSANCE.md:68]. |

Sources: [skills/security-audit/RECONNAISSANCE.md:59-70]()

### Prior-Run Ledger Ingestion Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
        PriorLedger["coverage-ledger.json (Prior)"]
        PriorFindings["findings.json (Prior)"]
        CurrentSource["Repository Source Files"]
    end

    subgraph "Parent Processing Space"
        Compare["Compare Source & Fingerprints"]
        Gate{"Source Changed?"}
    end

    subgraph "New Coverage Units"
        U1["prior_confirmed_same_source"]
        U2["prior_confirmed_changed_source"]
        U3["prior_needs_validation"]
        U4["Fresh Audit Units"]
    end

    PriorLedger --> Compare
    PriorFindings --> Compare
    CurrentSource --> Compare
    Compare --> Gate
    
    Gate -- "Unchanged" --> U1
    Gate -- "Modified" --> U2
    Gate -- "Blocked/Needs Validation" --> U3
    Gate -- "New Surface" --> U4

    U1 --> Exclude["Hunter Exclusion List"]
    U2 --> Hunt["Active Hunter Wave"]
    U3 --> Verify["Assigned Verifier Re-check"]
    U4 --> Hunt
```

Sources: [skills/security-audit/RECONNAISSANCE.md:59-70]()

## Synthesis of Output Artifacts

Once parallel research agents return their structural findings and prior run states are factored in, the parent process constructs the initial operational artifacts for the run.

1. **`run-metadata.json`**: Records the stable repository identifier, absolute target path, selected source ref, worktree status, run profile, and timestamps [skills/security-audit/SKILL.md:46-53]().
2. **`architecture.md`**: Synthesizes product overview, principals, normal authority, protected resources, comparable software baselines, technology stacks, deployment paths, and offline build/test limits, capped at approximately 1,000 words [skills/security-audit/RECONNAISSANCE.md:73-79]().
3. **`coverage-ledger.json`**: Initialized with coverage units mapped from entry surfaces, input sinks, trust boundaries, and carried prior-run records [skills/security-audit/RECONNAISSANCE.md:59-70]().

Sources: [skills/security-audit/RECONNAISSANCE.md:71-79](), [skills/security-audit/SKILL.md:46-65]()

---

# Page: Phase 2: Coverage-Led Vulnerability Hunting

# Phase 2: Coverage-Led Vulnerability Hunting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/ATTACK-CLASSES.md](skills/security-audit/ATTACK-CLASSES.md)
- [skills/security-audit/HUNTING.md](skills/security-audit/HUNTING.md)

</details>



Phase 2 serves as the execution engine of the security audit skill. Moving beyond passive reconnaissance, this phase orchestrates parallel `general` agents to systematically hunt for source-grounded security invariant failures using a coverage-led ledger model [HUNTING.md:3-5](). For detailed specifications on the underlying ledger schema, canonical coverage IDs, unit statuses, and state invariants, see [Coverage Ledger Model](#2.2.1).

### Hunter Wave Orchestration and Unit Prioritization

The parent orchestrator assigns `planned` ledger units to `general` agents in structured waves [HUNTING.md:5](). Units are sized and grouped to cover distinct boundaries without combining unrelated subsystems. When budgets or agent-count caps restrict parallelism, the skill prioritizes units deterministically based on specific risk and coverage criteria [HUNTING.md:7]():

1. **Entry Surface Trust**: Unauthenticated or lowest-trust entry surfaces are prioritized over authenticated interfaces [HUNTING.md:7]().
2. **Resource Criticality**: Boundaries protecting high-value assets (credentials, cross-tenant data, code execution paths, release authority) take precedence [HUNTING.md:7]().
3. **Historical and Delta Gaps**: Prior-run gaps, revalidation targets, and modified source files are scheduled before re-passing stable source [HUNTING.md:7]().
4. **Historical Yield**: Units belonging to attack classes that historically yield confirmed findings for the target type are prioritized over speculative targets [HUNTING.md:7]().

Ties are broken lexicographically by `coverage_id` to guarantee deterministic runs [HUNTING.md:7](). Before launch, the parent updates assigned units to `in_progress`, sets a canonical lowercase `agent_id`, and provisions isolated `scratch/` directories [HUNTING.md:9]().

**Hunter Wave Orchestration Flow**
```mermaid
graph TD
    Parent["ParentOrchestrator"] -->|"Reads architecture"| Arch["architecture.md"]
    Parent -->|"Prioritizes & Assigns"| Ledger["coverage-ledger.json"]
    Ledger -->|"Spawns Task"| Hunter["GeneralAgent"]
    Hunter -->|"Reads Prompt Contract"| PromptConfig["HUNTING.md"]
    Hunter -->|"Executes Bounded Checks"| Sandbox["SandboxEnvironment"]
```
Sources: [HUNTING.md:5-10]()

### The Required Hunter Prompt Contract

Every hunter agent is initialized with a strict prompt contract defined in `HUNTING.md` [HUNTING.md:11-13](). Prompts must follow a strict nine-part sequence to maintain isolation, prevent duplication, and enforce rigorous bounds:

1. **Role Preamble**: A two-sentence role definition establishing the goal of finding source-grounded invariant failures and returning a single structured JSON result [HUNTING.md:15]().
2. **Architectural Context**: The `architecture.md` file provided verbatim [HUNTING.md:16]().
3. **Assigned Units**: Assigned coverage IDs, subsystem names, boundaries, starting paths, and assignment blocks from `coverage-ledger.json` [HUNTING.md:17]().
4. **Selected Attack Blocks**: Verbatim copies of ordinary attack-class blocks or companion disciplinary blocks (`ATTACK-CLASSES.md`), including core disciplines, universal moves, and validation rules [HUNTING.md:18]().
5. **Explicit Exclusions**: List of ordinary and companion blocks explicitly excluded from the prompt, with justifications [HUNTING.md:19]().
6. **Core Hunting Method**: The defense vulnerability-finding method and promotion procedures [HUNTING.md:20]().
7. **Core Validation Rules**: Mandatory validation criteria that every candidate must clear [HUNTING.md:21]().
8. **Prior Exclusions & Peer Constraints**: Carried same-source prior confirmed exclusions and peer-owned coverage IDs that must not be duplicated [HUNTING.md:22]().
9. **Environment & Schema Constraints**: Unique scratch/artifact paths, safe agent IDs, predeclared promotion allowlists, byte limits, and the structured result contract (`report-schema.json` branches) [HUNTING.md:23-24]().

Sources: [HUNTING.md:11-24]()

### Defensive Vulnerability-Finding Method

Hunters operate under strict defensive constraints. They stay within local source review and bounded local execution, strictly forbidding outbound network calls to deployed endpoints, external APIs, registries, or shared services [HUNTING.md:30-35](). 

Hunters trace assigned inputs through parsing, identity, authorization, normalization, state transitions, derived copies, and dangerous sinks [HUNTING.md:37-41](). When a candidate vulnerability is identified, agents must execute the narrowest local check possible within an OS-enforced sandbox [HUNTING.md:72-76]().

**Coverage-Critic Loop and Stop Conditions**
```mermaid
graph TD
    AgentExecution["GeneralAgentExecution"] -->|"Returns Structured JSON"| CriticEvaluation["CoverageCriticLoop"]
    CriticEvaluation -->|"Uncovered / Blocked"| UpdateLedger["Update coverage-ledger.json"]
    CriticEvaluation -->|"Confirmed Finding"| WriteFindings["Write findings.json"]
    UpdateLedger -->|"Next Wave"| ParentOrchestration["HunterWaveOrchestration"]
    WriteFindings -->|"Record Verification"| PhaseThree["Phase 3: Candidate Validation"]
```
Sources: [HUNTING.md:25-26](), [HUNTING.md:52-56]()

### Stop Conditions and Result Reporting

A hunter stops investigating a line of inquiry as soon as an invariant is settled, recording the outcome (`covered`, `candidate`, `blocked`, or an `uncovered` entry for unexpected boundaries) in its structured output [HUNTING.md:52-56](). Hunters return their findings exclusively via the structured result JSON through the `Task` tool [HUNTING.md:9](). They never write retained artifacts directly or edit target source files, `architecture.md`, `coverage-ledger.json`, or `findings.json` [HUNTING.md:9](). All state modifications are performed strictly by trusted parent-side orchestration routines.

Sources: [HUNTING.md:5-10](), [HUNTING.md:52-56]()

---

# Page: Coverage Ledger Model

# Coverage Ledger Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/HUNTING.md](skills/security-audit/HUNTING.md)
- [skills/security-audit/validate-coverage-ledger.cjs](skills/security-audit/validate-coverage-ledger.cjs)

</details>



## Purpose and Scope

The coverage ledger model defines the structure, constraints, and validation rules for `coverage-ledger.json`, the central tracking artifact produced during Phase 1 (Reconnaissance) and mutated throughout Phase 2 (Coverage-Led Vulnerability Hunting) [skills/security-audit/HUNTING.md:3-10] and `skills/security-audit/validate-coverage-ledger.cjs:1-6]`. It manages the state of individual coverage units, canonical coverage identifiers, execution statuses, hunter attempts, local validation checks, and structural invariants enforced by the ledger validation engine.

Sources: [skills/security-audit/HUNTING.md:3-10](), [skills/security-audit/validate-coverage-ledger.cjs:1-6]()

---

## Structure of `coverage-ledger.json`

The ledger is structured as a top-level JSON array containing individual coverage unit objects. Each unit represents a discrete boundary, attack class, and starting path combination assigned to hunter agents. 

The validation engine enforces strict requirements on input size and property keys. The conservative bounds applied to input bytes, total units, collection items, object fields, nesting depth, preflight values, and validation errors are defined in the ledger limits object [skills/security-audit/validate-coverage-ledger.cjs:13-21].

Every unit object must contain the exact set of required fields defined by the schema validator [skills/security-audit/validate-coverage-ledger.cjs:26-46]:

```json
{
  "coverage_id": "string",
  "canonical_refs": [],
  "surface": "string",
  "boundary": "string",
  "subsystem": "string",
  "attack_class": "string",
  "starting_paths": [],
  "ordinary_attack_class_block": "string",
  "selected_companion_blocks": [],
  "excluded_blocks": [],
  "prior_status": "string",
  "attempts": [],
  "wave": 1,
  "status": "string",
  "agent_id": "string",
  "reviewed_paths": [],
  "local_checks": [],
  "result_fingerprints": [],
  "unresolved": []
}
```

Sources: [skills/security-audit/validate-coverage-ledger.cjs:13-46]()

---

## Canonical Coverage IDs and Reference Fields

Coverage units are tracked using canonical identifiers and classification metadata. The reference fields (`REF_FIELDS`) categorize each unit across four distinct architectural dimensions [skills/security-audit/validate-coverage-ledger.cjs:47-47]:
* `surface`: The entry point or interaction medium (e.g., HTTP, IPC, CLI).
* `boundary`: The trust boundary or privilege separation line being crossed.
* `subsystem`: The logical component or module name within the target codebase.
* `attack_class`: The category of security invariant failure being evaluated (referencing `ATTACK-CLASSES.md`).

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL_Surface[""Untrusted HTTP Input Surface""]
    NL_Boundary[""Authentication Boundary""]
    NL_Subsystem[""Auth Module subsystem""]
  end

  subgraph "Code Entity Space"
    CE_RefFields[""REF_FIELDS: surface, boundary, subsystem, attack_class""]
    CE_Validator[""validate-coverage-ledger.cjs:REF_FIELDS""]
    CE_StartingPaths[""starting_paths: src/auth/jwt.js""]
  end

  NL_Surface --> CE_RefFields
  NL_Boundary --> CE_RefFields
  NL_Subsystem --> CE_RefFields
  CE_RefFields --> CE_Validator
  CE_Validator --> CE_StartingPaths
```
*Figure 1: Mapping natural language audit dimensions to code entity verification fields.*

Sources: [skills/security-audit/validate-coverage-ledger.cjs:47-47]()

---

## Statuses, Prior Statuses, and Attempt History

Coverage units transition through strict lifecycle statuses managed by the parent orchestrator and executed by hunter agents [skills/security-audit/HUNTING.md:5-10]. 

The valid unit statuses (`STATUSES`) include [skills/security-audit/validate-coverage-ledger.cjs:48-57]:
* `planned`: Initialized during recon and awaiting wave assignment.
* `not_applicable`: Evaluated as irrelevant to the target implementation.
* `out_of_scope`: Explicitly excluded from audit execution scope.
* `in_progress`: Assigned to an active `general` agent in the current hunting wave.
* `covered`: Successfully reviewed with no invariant violations found.
* `candidate`: Yielded a potential security finding requiring verification.
* `blocked`: Execution halted due to missing dependencies, environment limits, or preconditions.
* `deferred`: Omitted from the current wave due to budget caps or resource limits.

Attempt records capture historical execution data under `ATTEMPT_FIELDS` [skills/security-audit/validate-coverage-ledger.cjs:59-68] and restrict attempt statuses (`ATTEMPT_STATUSES`) to `covered`, `candidate`, and `blocked` [skills/security-audit/validate-coverage-ledger.cjs:58-58]. 

Prior statuses (`PRIOR_STATUSES`) track multi-run progression, recording prior findings, changed or unchanged source code states, and carried-over exclusions [skills/security-audit/validate-coverage-ledger.cjs:69-81].

```mermaid
graph TD
  Planned[""planned""] -->|ParentAssigns| InProgress[""in_progress""]
  InProgress -->|NoInvariantViolation| Covered[""covered""]
  InProgress -->|FindingDiscovered| Candidate[""candidate""]
  InProgress -->|EnvironmentBlocker| Blocked[""blocked""]
  InProgress -->|BudgetExceeded| Deferred[""deferred""]
  Planned -->|OutOfScope| OutOfScope[""out_of_scope""]
  Planned -->|NotApplicable| NotApplicable[""not_applicable""]
```
*Figure 2: Lifecycle state transitions for individual coverage units.*

Sources: [skills/security-audit/HUNTING.md:5-10](), [skills/security-audit/validate-coverage-ledger.cjs:48-81]()

---

## Local Checks and Agent State Execution

During hunting waves, `general` agents execute bounded checks associated with specific ledger units. These local checks record the execution parameters, commands, and minimum verifiable results within the sandbox [skills/security-audit/HUNTING.md:74-87].

Agents operate under strict isolation rules:
* Agents receive a canonical lowercase `agent_id` matching `AGENT_ID_PATTERN` (`/^[a-z0-9][a-z0-9_-]{0,63}$/`) [skills/security-audit/validate-coverage-ledger.cjs:83-83].
* Windows-reserved agent identifiers (`WINDOWS_RESERVED_AGENT_ID`) are explicitly rejected to maintain cross-platform path safety [skills/security-audit/validate-coverage-ledger.cjs:84-84].
* Agents write exclusively to their dedicated `scratch/` directories, leaving parent artifacts and target source code untouched [skills/security-audit/HUNTING.md:9-10].

Sources: [skills/security-audit/HUNTING.md:9-10](), [skills/security-audit/validate-coverage-ledger.cjs:83-84]()

---

## State Invariants, Limits, and Preflight Validation

Before parsing or processing ledger documents, the validation utility `validate-coverage-ledger.cjs` executes conservative preflight checks (`preflightJsonText`) to prevent denial-of-service vectors, excessive nesting depths, and memory exhaustion [skills/security-audit/validate-coverage-ledger.cjs:13-21, 141-213].

Key structural invariants enforced by the preflight and validation passes include:
* **Input Size Limits**: Raw payloads are capped by `MAX_INPUT_BYTES` (5 MB) [skills/security-audit/validate-coverage-ledger.cjs:13-14].
* **Collection Limits**: Top-level units are capped at `MAX_UNITS` (10,000), collection items at 1,000, object fields at 1,000, and nesting depth at 64 [skills/security-audit/validate-coverage-ledger.cjs:13-21].
* **Fingerprint Formatting**: Result fingerprints must adhere to `FINGERPRINT_PATTERN` (`/^[A-Za-z0-9][A-Za-z0-9._:/@+-]*$/`) [skills/security-audit/validate-coverage-ledger.cjs:82-82].
* **Error Sanitization**: Diagnostic strings are filtered using `escapeUnsafeDiagnosticCharacters` to neutralize control characters, private use areas, and formatting exploits [skills/security-audit/validate-coverage-ledger.cjs:97-104].

Sources: [skills/security-audit/validate-coverage-ledger.cjs:13-21](), [skills/security-audit/validate-coverage-ledger.cjs:82-104](), [skills/security-audit/validate-coverage-ledger.cjs:141-213]()

---

# Page: Phase 3: Candidate Validation

# Phase 3: Candidate Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/VALIDATION-AND-REPORTING.md](skills/security-audit/VALIDATION-AND-REPORTING.md)

</details>



## Purpose and Scope
Phase 3 executes candidate validation by taking raw vulnerability candidates discovered during Phase 2 hunting waves and subjecting them to rigorous, independent adversarial scrutiny [skills/security-audit/VALIDATION-AND-REPORTING.md:3-5](). Its core mandate is a "disprove-first" approach: fresh verification agents attempt to refute every proposed finding using source code and bounded local execution before any record is finalized or written to the persistent findings ledger [skills/security-audit/VALIDATION-AND-REPORTING.md:5-7]().

---

## Consolidation and Verifier Assignment
After the coverage-critic pass or an explicitly recorded early stop, the orchestrator consolidates all Phase 2 candidates and any carried same-source prior confirmations by stable fingerprint and root cause [skills/security-audit/VALIDATION-AND-REPORTING.md:5-5](). 

Each unique candidate is assigned to a fresh `general` verifier agent that did not participate in hunting that specific vulnerability [skills/security-audit/VALIDATION-AND-REPORTING.md:5-5](). Carried prior confirmations follow this exact same verification pipeline even though hunters exclude unchanged root causes [skills/security-audit/VALIDATION-AND-REPORTING.md:5-5](). 

Each verifier is allocated:
* A canonical lowercase unique ID [skills/security-audit/VALIDATION-AND-REPORTING.md:7-7]().
* A private scratch directory rooted at `<output-dir>/agents/<verifier-id>/scratch/` [skills/security-audit/VALIDATION-AND-REPORTING.md:7-7]().
* Parent-owned `artifacts/` directories (write-isolated from the agent) [skills/security-audit/VALIDATION-AND-REPORTING.md:7-7]().

Verifiers receive only the candidate metadata, linked coverage-unit checks, artifact paths, necessary architecture facts, companion validation blocks, the promotion procedure, local execution boundaries, verbatim `report-schema.json` verdict branches (`confirmed`, `needs_validation`, `rejected`), and prior records sharing the same fingerprint [skills/security-audit/VALIDATION-AND-REPORTING.md:7-8](). Verifiers never receive another verifier's conclusions [skills/security-audit/VALIDATION-AND-REPORTING.md:8-8]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        PHASE2_CAND["Phase 2 Hunter Candidates"]
        CONSOL_PROC["Consolidation by Fingerprint"]
        GEN_VERIFIER["general Verifier Agent"]
        SCRATCH_DIR["<output-dir>/agents/<verifier-id>/scratch/"]
    end

    subgraph "Natural Language Space"
        DISPROVE_MANDATE["Disprove-First Mandate"]
        VERDICT_DECISION["Decision: Confirmed / Needs Validation / Rejected"]
    end

    PHASE2_CAND --> CONSOL_PROC
    CONSOL_PROC -->|"assigns unique fingerprint"| GEN_VERIFIER
    GEN_VERIFIER -->|"writes only to"| SCRATCH_DIR
    GEN_VERIFIER -->|"executes"| DISPROVE_MANDATE
    DISPROVE_MANDATE --> VERDICT_DECISION
```
*Sources: [skills/security-audit/VALIDATION-AND-REPORTING.md:5-8]()*

---

## The Disprove-First Mandate and Sandbox Constraints
Verifiers operate under strict operational boundaries to prevent lateral network movement, target corruption, or uncontained code execution [skills/security-audit/VALIDATION-AND-REPORTING.md:9-17](). 

Target-controlled code runs exclusively inside an OS-enforced sandbox characterized by:
* Zero external network access [skills/security-audit/VALIDATION-AND-REPORTING.md:14-15]().
* Empty, allowlisted environment variables [skills/security-audit/VALIDATION-AND-REPORTING.md:15-15]().
* Read-only target source and tool distributions [skills/security-audit/VALIDATION-AND-REPORTING.md:15-15]().
* Scratch-only write permissions [skills/security-audit/VALIDATION-AND-REPORTING.md:15-15]().
* Strict low resource and wall-clock time bounds [skills/security-audit/VALIDATION-AND-REPORTING.md:15-17]().

If any sandbox control is unavailable, execution must abort, and the missing capability is recorded as a `needs_validation` blocker [skills/security-audit/VALIDATION-AND-REPORTING.md:17-17](). Every entry in `scratch/` is treated as untrusted and target-controlled after execution [skills/security-audit/VALIDATION-AND-REPORTING.md:17-19]().

*Sources: [skills/security-audit/VALIDATION-AND-REPORTING.md:9-22]*

---

## Verifier Workflow and Candidate Gate Rules
During verification, the agent evaluates the candidate through six strict analytical steps before rendering a JSON verdict [skills/security-audit/VALIDATION-AND-REPORTING.md:24-46]():

1. **Trace Verification**: Verify every trace file, positive line number, scope, and description. Ensure the first entry represents a lower-trust entrypoint and the final entry maps to the claimed sink or boundary effect [skills/security-audit/VALIDATION-AND-REPORTING.md:24-26]().
2. **Control Reconstruction**: Reconstruct the strongest source-visible validation, identity, authorization, normalization, lifecycle, and containment controls along the data flow [skills/security-audit/VALIDATION-AND-REPORTING.md:27-30]().
3. **Targeted Reproduction**: For proposed `confirmed` candidates, independently reproduce the minimum observed result (inputs, interface shape, dummy principal/resource) without inferring broader impact or continuing execution post-exploitation [skills/security-audit/VALIDATION-AND-REPORTING.md:31-33]().
4. **Attribute Calibration**: Validate that likelihood, impact, confidence, and source fix recommendations align precisely with established evidence [skills/security-audit/VALIDATION-AND-REPORTING.md:34-35]().
5. **Blocker Analysis**: For `needs_validation` candidates, determine if the blocker truly lies outside source/local observation. Source refutation demands immediate rejection; otherwise, retain `needs_validation` with precise, non-destructive validation plans [skills/security-audit/VALIDATION-AND-REPORTING.md:36-39]().
6. **Fingerprint Preservation**: Maintain stable fingerprints for identical source-derived root causes across states [skills/security-audit/VALIDATION-AND-REPORTING.md:40-40]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        VERIF_PROMPT["Verifier Prompt Contract"]
        JSON_OUTPUT["JSON Object: decision & record"]
    end

    subgraph "Verification Pipeline"
        STEP_ONE["1. Verify Trace & Entry/Sink"]
        STEP_TWO["2. Reconstruct Controls"]
        STEP_THREE["3. Reproduce Minimum Result"]
        STEP_FOUR["4. Calibrate Attributes"]
        STEP_FIVE["5. Evaluate Blockers"]
        STEP_SIX["6. Preserve Fingerprint"]
    end

    VERIF_PROMPT --> STEP_ONE
    STEP_ONE --> STEP_TWO
    STEP_TWO --> STEP_THREE
    STEP_THREE --> STEP_FOUR
    STEP_FOUR --> STEP_FIVE
    STEP_FIVE --> STEP_SIX
    STEP_SIX --> JSON_OUTPUT
```
*Sources: [skills/security-audit/VALIDATION-AND-REPORTING.md:24-46]*

### Gate Rules and Verdict Transitions
* **`confirmed`**: Requires independent reproduction of the complete path and observed result [skills/security-audit/VALIDATION-AND-REPORTING.md:87-87]().
* **`needs_validation`**: Applied when specific deployment or runtime facts are unknown. It is never used as a parking space for speculative ideas [skills/security-audit/VALIDATION-AND-REPORTING.md:87-87]().
* **`rejected`**: Used when source code, local behavior, visible controls, missing impact, or impossible prerequisites refute the claim [skills/security-audit/VALIDATION-AND-REPORTING.md:87-87]().

*Sources: [skills/security-audit/VALIDATION-AND-REPORTING.md:87-88]*

---

## Parent-Side Artifact Promotion Procedure
Verifiers and sandboxed code never write retained artifacts directly [skills/security-audit/VALIDATION-AND-REPORTING.md:18-22](). Once all sandbox processes terminate, trusted parent-side code executes a rigorous promotion sequence for any allowlisted scratch file [skills/security-audit/VALIDATION-AND-REPORTING.md:51-58]():

```mermaid
graph TD
    subgraph "Code Entity Space"
        PARENT_CODE["Trusted Parent Process"]
        SCRATCH_ROOT["agent scratch/ root"]
        ARTIFACTS_ROOT["parent artifacts/ root"]
    end

    subgraph "Promotion Logic"
        VAL_PATH["1-2. Validate & Walk No-Follow Path"]
        FSTAT_CHECK["3-6. fstat & Byte Limit Enforcement"]
        SECURE_COPY["7-9. Exclusive Destination Creation & Copy"]
        DISCARD_RULE["10-11. Strict Rejection & Cleanup"]
    end

    PARENT_CODE --> SCRATCH_ROOT
    PARENT_CODE --> ARTIFACTS_ROOT
    SCRATCH_ROOT --> VAL_PATH
    VAL_PATH --> FSTAT_CHECK
    FSTAT_CHECK --> SECURE_COPY
    SECURE_COPY -->|"failure or violation"| DISCARD_RULE
```
*Sources: [skills/security-audit/VALIDATION-AND-REPORTING.md:51-85]*

### Promotion Steps Enforced by Parent Code:
1. **Path Validation**: Reject absolute paths, empty components, `.`, `..`, or symlinked components [skills/security-audit/VALIDATION-AND-REPORTING.md:57-61]().
2. **No-Follow Traversal**: Walk each parent component from the retained scratch root descriptor using directory-relative, no-follow operations [skills/security-audit/VALIDATION-AND-REPORTING.md:62-64]().
3. **Descriptor Opening**: Open the leaf descriptor with no-follow and non-blocking flags [skills/security-audit/VALIDATION-AND-REPORTING.md:65-65]().
4. **Identity Verification**: Use `fstat` to verify the file is a regular file with a link count of exactly one, bounded by per-file and cumulative byte limits [skills/security-audit/VALIDATION-AND-REPORTING.md:66-68]().
5. **Secure Copying**: Enforce limits during reading, repeat `fstat` to detect identity changes, and copy to the destination using exclusive non-following creation APIs [skills/security-audit/VALIDATION-AND-REPORTING.md:68-81]().
6. **Failure Action**: If any check fails, the scratch entry is discarded; if decisive, it retains `needs_validation` status with the promotion blocker recorded [skills/security-audit/VALIDATION-AND-REPORTING.md:82-85]().

*Sources: [skills/security-audit/VALIDATION-AND-REPORTING.md:51-85]*

---

## Reconciliation and Record Writing
The parent orchestrator verifies that each verifier returned a consistent fingerprint unless a genuinely different root cause was identified [skills/security-audit/VALIDATION-AND-REPORTING.md:88-89](). It merges corrections, records decisions across linked coverage units, and enforces a strict one-record-per-fingerprint invariant [skills/security-audit/VALIDATION-AND-REPORTING.md:89-89](). Malformed or prose-wrapped verifier outputs are discarded without repair; if budget permits, the candidate is re-run with a fresh verifier, otherwise it remains an unvalidated ledger candidate subject to incomplete-run rules [skills/security-audit/VALIDATION-AND-REPORTING.md:89-90]().

*Sources: [skills/security-audit/VALIDATION-AND-REPORTING.md:87-90]*

---

# Page: Phases 4–6: Structured Output, Record Verification & Reporting

# Phases 4–6: Structured Output, Record Verification & Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/VALIDATION-AND-REPORTING.md](skills/security-audit/VALIDATION-AND-REPORTING.md)
- [skills/security-audit/report-schema.json](skills/security-audit/report-schema.json)

</details>



### Purpose and Scope

This page covers the implementation and execution details of Phases 4 through 6 of the security audit pipeline: **Structured Output Generation (Phase 4)**, **Fresh-Eyes Record Verification with Replacement Re-Verification (Phase 5)**, and **Target-Neutral Reporting (Phase 6)**. These phases transform raw hunter discoveries and coverage ledgers into validated, machine-readable vulnerability records (`findings.json`) governed by rigid JSON schema contracts, subject them to independent verification under strict OS-enforced isolation, and derive human-readable target-neutral reports (`REPORT.md`, `FINDINGS-DETAIL.md`, `NEEDS-VALIDATION.md`).

Sources: `skills/security-audit/VALIDATION-AND-REPORTING.md:1-90` [skills/security-audit/VALIDATION-AND-REPORTING.md:1-90](), `skills/security-audit/report-schema.json:1-203` [skills/security-audit/report-schema.json:1-203]()

---

## 1. Phase 4: Structured Output & Schema Enforcement

Once candidate findings are consolidated from coverage-led hunting waves, they must conform strictly to the machine-readable contract defined in `report-schema.json`. Phase 4 ensures that every candidate is structured with stable source-derived fingerprints, complete execution traces, evidence blocks, and severity breakdowns before verification begins.

The schema uses a top-level array where each item must match one of three `oneOf` branches: `confirmed`, `needs_validation`, or `rejected` [skills/security-audit/report-schema.json:1-13](). 

```mermaid
title "Structured Output Validation Pipeline"

graph TD
    "HunterOutput" ["Hunter Candidate Findings"] --> "ValidateSchema" ["validate-findings.cjs"]
    "ReportSchema" ["report-schema.json"] --> "ValidateSchema"
    "ValidateSchema" --> "BranchDecision" {"Verdict Type"}
    "BranchDecision" -->|"Confirmed"| "ConfirmedBranch" ["Confirmed Finding Schema"]
    "BranchDecision" -->|"Needs Validation"| "NeedsValidationBranch" ["Needs Validation Schema"]
    "BranchDecision" -->|"Rejected"| "RejectedBranch" ["Rejected Finding Schema"]

    subCode ["Code Entities: report-schema.json, validate-findings.cjs"]
```
Sources: `skills/security-audit/report-schema.json:1-13` [skills/security-audit/report-schema.json:1-13](), `skills/security-audit/VALIDATION-AND-REPORTING.md:1-46` [skills/security-audit/VALIDATION-AND-REPORTING.md:1-46]()

---

## 2. Phase 5: Fresh-Eyes Record Verification & Replacement Re-Verification

In Phase 5, every proposed `confirmed` and `needs_validation` candidate, along with any carried-forward same-source prior confirmations, is assigned to a fresh `general` verifier agent that did not participate in the hunting phase [skills/security-audit/VALIDATION-AND-REPORTING.md:3-5]().

### Verifier Isolation & Prompt Contract

The verifier receives a strictly bounded context: the candidate, its linked coverage-unit checks, architecture facts, relevant companion validation blocks, and the verbatim `report-schema.json` branches [skills/security-audit/VALIDATION-AND-REPORTING.md:5-7](). Verifiers operate under a strict "disprove-first" mandate [skills/security-audit/VALIDATION-AND-REPORTING.md:3-5]().

```mermaid
title "Verification and Artifact Promotion Flow"

graph TD
    "ParentProcess" ["Parent Process Coordinator"] -->|"Assigns Candidate"| "VerifierAgent" ["General Verifier Agent"]
    "VerifierAgent" -->|"Writes Scratch Only"| "ScratchDir" ["<output-dir>/agents/<verifier-id>/scratch/"]
    "VerifierAgent" -->|"Outputs JSON"| "DecisionOutput" ["{\"decision\": \"confirmed|needs_validation|rejected\", \"record\": {...}}"]
    "DecisionOutput" -->|"Parent Promotion"| "PromotionProc" ["Artifact Promotion Procedure"]
    "PromotionProc" -->|"Validates fstat & link count"| "ArtifactsDir" ["parent-owned artifacts/"]

    subCode ["Code Entities: VALIDATION-AND-REPORTING.md, findings.json"]
```
Sources: `skills/security-audit/VALIDATION-AND-REPORTING.md:3-85` [skills/security-audit/VALIDATION-AND-REPORTING.md:3-85]()

### Artifact Promotion Security Controls

Verifiers never write directly to persistent storage. All target-controlled execution and artifact generation occurs within `scratch/`. The parent-side artifact promotion procedure enforces strict safety invariants:
1. Opens and retains trusted directory descriptors for `scratch/` and `artifacts/` [skills/security-audit/VALIDATION-AND-REPORTING.md:52-55]().
2. Validates relative paths to reject absolute paths, `..`, and symlinks [skills/security-audit/VALIDATION-AND-REPORTING.md:57-58]().
3. Uses no-follow directory-relative operations (`fstat`) to ensure target files have a link count of exactly one and remain within byte limits [skills/security-audit/VALIDATION-AND-REPORTING.md:65-68]().
4. Discards scratch entries if any verification or promotion check fails [skills/security-audit/VALIDATION-AND-REPORTING.md:80-84]().

Sources: `skills/security-audit/VALIDATION-AND-REPORTING.md:48-85` [skills/security-audit/VALIDATION-AND-REPORTING.md:48-85]()

---

## 3. Phase 6: Target-Neutral Reporting

Phase 6 compiles the finalized `findings.json` and `coverage-ledger.json` into human-readable, target-neutral output artifacts. These reports abstract away environment-specific noise, presenting findings sorted by severity, fingerprint, and verifiable root cause.

### Output Artifact Relationships

```mermaid
title "Target-Neutral Reporting Generation"

graph TD
    "FindingsJSON" ["findings.json"] --> "ReportGenerator" ["Parent Reporting Coordinator"]
    "CoverageLedger" ["coverage-ledger.json"] --> "ReportGenerator"
    "ReportGenerator" --> "ReportMD" ["REPORT.md (Executive Summary)"]
    "ReportGenerator" --> "FindingsDetail" ["FINDINGS-DETAIL.md (Technical Breakdown)"]
    "ReportGenerator" --> "NeedsValidationMD" ["NEEDS-VALIDATION.md (Unresolved Blockers)"]
    "ReportGenerator" --> "MetadataJSON" ["run-metadata.json (Execution Statistics)"]

    subCode ["Code Entities: findings.json, coverage-ledger.json, REPORT.md"]
```
Sources: `skills/security-audit/VALIDATION-AND-REPORTING.md:85-90` [skills/security-audit/VALIDATION-AND-REPORTING.md:85-90](), `skills/security-audit/report-schema.json:1-203` [skills/security-audit/report-schema.json:1-203]()

---

# Page: Attack Class Library

# Attack Class Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/ATTACK-CLASSES.md](skills/security-audit/ATTACK-CLASSES.md)

</details>



This page provides an overview of how `skills/security-audit/ATTACK-CLASSES.md` routes application profiles to domain-specific hunting modules during Phase 2 [skills/security-audit/ATTACK-CLASSES.md:3-27](). As a parent page, it introduces the high-level taxonomy and routing logic, deferring deep technical specifications, edge cases, and module-specific validation rules to the dedicated child pages.

## Routing and Architecture Overview

The security audit skill does not apply every attack class uniformly [skills/security-audit/ATTACK-CLASSES.md:3-5](). Instead, Phase 1 reconnaissance outputs determine which attack classes and target-specific modules are activated [skills/security-audit/ATTACK-CLASSES.md:3-5](). The orchestrator routes execution paths to specialized domain modules based on application traits such as binary targets, AI agents, web protocols, or infrastructure components [skills/security-audit/ATTACK-CLASSES.md:9-27]().

The following diagram bridges natural language attack categories to specific codebase entities and routing targets:

**Natural Language to Code Entity Routing**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1[""Memory Safety & Binaries""]
        NL2[""Web Protocols & Auth""]
        NL3[""AI & LLM Agents""]
    end

    subgraph "CodeEntitySpace"
        CE1[""unsafe fn", "ffi_call()", "RawFd""]
        CE2[""req.cookies", "jwt.verify()", "passport.authenticate()""]
        CE3[""prompt_template", "mcp_client", "tool_schema""]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```
Sources: [skills/security-audit/ATTACK-CLASSES.md:9-15]()

---

## 3.1 Core Attack Classes

The core attack classes cover foundational vulnerability types applicable across general-purpose software components, web applications, and services. These include injection vectors, access control enforcement, resource and file handling, cryptography and secrets management, business logic flaws, feature abuse, chained trust boundaries, and baseline checks [skills/security-audit/ATTACK-CLASSES.md:29-70](). 

Subagents operate under the `general` subagent type to trace untrusted inputs, verify permission models, inspect cryptographic primitive usage, and uncover complex state machine violations [skills/security-audit/ATTACK-CLASSES.md:29-70](). For detailed analysis, prompt templates, and validation rules regarding core classes, see Core Attack Classes (#3.1).

**Core Attack Class Code Mapping**
```mermaid
graph LR
    subgraph "CodebaseEntities"
        DB[""db.query() / ORM""]
        AUTH[""middleware/auth.js""]
        FS[""fs.readFile()""]
    end

    subgraph "CoreClasses"
        INJ[""Injection""]
        ACC[""Access Control""]
        RES[""Resource Handling""]
    end

    DB --> INJ
    AUTH --> ACC
    FS --> RES
```
Sources: [skills/security-audit/ATTACK-CLASSES.md:29-55]()

Sources: [skills/security-audit/ATTACK-CLASSES.md:29-70]()

---

## 3.2 Web, Auth & Client-Side Modules

Web, authentication, and client-side targets involve complex state management, protocol framing, browser storage, and identity federation [skills/security-audit/ATTACK-CLASSES.md:13-15](). These modules handle HTTP framing, session handling, OAuth/OIDC/SAML, MFA, DOM XSS, service workers, and cross-window messaging trust.

For comprehensive coverage of web protocols, authentication flows, and client-side attack surfaces, see Web, Auth & Client-Side Modules (#3.2).

Sources: [skills/security-audit/ATTACK-CLASSES.md:13-15]()

---

## 3.3 Memory Safety & Binary Module

Native, binary, and kernel targets—including C/C++/Rust unsafe code, kernel modules, parsers, decoders, FFI boundaries, binary loaders, and JIT compilers—require specialized low-level analysis [skills/security-audit/ATTACK-CLASSES.md:9-9](). This module addresses bounds checking, integer overflows, lifetime/type/concurrency issues, and sanitizer-backed validation rules.

For deep technical criteria on memory safety and binary targets, see Memory Safety & Binary Module (#3.3).

Sources: [skills/security-audit/ATTACK-CLASSES.md:9-10]()

---

## 3.4 AI, LLM & Agent Module

AI and LLM targets involve non-deterministic inputs, persistent memory, tool-calling agents, Model Context Protocol (MCP) servers/clients, and prompt assembly pipelines [skills/security-audit/ATTACK-CLASSES.md:11-12](). Hunting modules in this domain focus on indirect injection, memory poisoning, tool-argument injection, excessive agency, and output disclosure disciplines.

For detailed hunting prompts and validation standards for AI systems, see AI, LLM & Agent Module (#3.4).

Sources: [skills/security-audit/ATTACK-CLASSES.md:11-12]()

---

## 3.5 Infrastructure, Supply-Chain & Platform Modules

Cloud infrastructure, supply-chain dependencies, custom RPC protocols, resource availability, data lifecycle stores, and local IPC mechanisms govern the broader platform ecosystem [skills/security-audit/ATTACK-CLASSES.md:17-27](). These modules evaluate IAM policies, container/Kubernetes configurations, dependency resolution, Protobuf/gRPC contracts, denial-of-service vectors, multi-tenant isolation, and local daemon sockets.

For complete coverage across infrastructure and platform domains, see Infrastructure, Supply-Chain & Platform Modules (#3.5).

Sources: [skills/security-audit/ATTACK-CLASSES.md:17-27]()

---

# Page: Core Attack Classes

# Core Attack Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/ATTACK-CLASSES.md](skills/security-audit/ATTACK-CLASSES.md)

</details>



This page details the foundational vulnerability classes categorized under `general` subagent execution within the security-audit skill. These core classes handle universal application-layer bugs—spanning injection, authorization flaws, resource management errors, cryptographic misconfigurations, business logic violations, and trust boundary failures—as defined in `[skills/security-audit/ATTACK-CLASSES.md:29-70]()`.

---

## 1. Injection and Data Flow Sinks

Injection vulnerabilities occur when untrusted input is processed by a dangerous sink without adequate validation, sanitization, or context-aware escaping. 

### Implementation & Data Flow Patterns
Hunters trace untrusted data from entry points (HTTP parameters, file reads, environment variables, message queues) through intermediate transformations to dangerous sinks. The definition of a dangerous sink varies by architecture:
- **Web Applications:** SQL query builders, template engines, shell execution utilities, unvalidated HTTP redirects, and insecure deserialization routines `[skills/security-audit/ATTACK-CLASSES.md:31-31]()`.
- **Libraries:** Raw buffer operations, format string functions, or parsers processing caller-supplied payloads without bounds checking `[skills/security-audit/ATTACK-CLASSES.md:32-32]()`.
- **CLI Tools & Services:** Shell command construction, log injection vectors, and LDAP/XPath query builders `[skills/security-audit/ATTACK-CLASSES.md:33-34]()`.

Hunters must look beyond direct paths to identify *indirect injection* (data stored safely, retrieved later, and executed in a dangerous context) as well as header/metadata injection `[skills/security-audit/ATTACK-CLASSES.md:37-37]()`.

```mermaid
graph TD
    EntryPoint["EntryPoint"] -->|UntrustedInput| Transform["DataTransformation"]
    Transform -->|Storage| Datastore["PersistentDatastore"]
    Datastore -->|SecondaryRetrieval| SecondaryContext["SecondaryContext"]
    SecondaryContext -->|UnescapedValue| DangerousSink["DangerousSink"]

    classDef default stroke:#000,fill:none;
```
*Sources: [skills/security-audit/ATTACK-CLASSES.md:29-38]()*

---

## 2. Access Control and Authority Boundaries

Access control vulnerabilities manifest when a caller performs operations outside their authorized boundaries. The audit framework mandates verifying that authorization checks evaluate the *right* permission for the *right* resource via the *right* mechanism `[skills/security-audit/ATTACK-CLASSES.md:39-40]`.

### Key Verification Vectors
- **Asymmetric Paths:** Identifying alternate code paths to the same state change that enforce weaker permission checks `[skills/security-audit/ATTACK-CLASSES.md:41-41]()`.
- **Parameter Tampering:** Determining if request body fields can override internal permission scopes `[skills/security-audit/ATTACK-CLASSES.md:42-42]()`.
- **Authentication vs. Authorization:** Pinpointing endpoints that validate authentication tokens but omit role or resource-level authorization checks `[skills/security-audit/ATTACK-CLASSES.md:43-43]()`.
- **Bulk Operations:** Checking if batch, import, or export APIs enforce granular per-item permissions `[skills/security-audit/ATTACK-CLASSES.md:45-45]()`.

```mermaid
graph TD
    Request["APIRequest"] --> AuthCheck{"AuthenticationCheck"}
    AuthCheck -->|ValidToken| ResourceLookup["ResourceLookup"]
    ResourceLookup --> AuthorizeGate{"AuthorizationGate"}
    AuthorizeGate -->|WeakCheck| PrivilegeEscalation["StateMutation"]
    AuthorizeGate -->|CorrectCheck| AuthorizedAction["AuthorizedMutation"]

    classDef default stroke:#000000,fill:none;
```
*Sources: [skills/security-audit/ATTACK-CLASSES.md:39-48]()*

---

## 3. Resource and File Handling

Resource and file handling classes encompass systemic flaws in how applications interact with local filesystems, external network entities, and memory buffers `[skills/security-audit/ATTACK-CLASSES.md:49-55]()`.

### Core Sub-Classes
- **Path Traversal:** Unvalidated paths allowing reads/writes outside target directories, including symlink traversal, encoded sequences, and null bytes `[skills/security-audit/ATTACK-CLASSES.md:50-50]()`.
- **Server-Side Request Forgery (SSRF):** Fetching attacker-controlled URLs via redirects, DNS rebinding, and URL parser discrepancies `[skills/security-audit/ATTACK-CLASSES.md:51-51]()`.
- **Unsafe Deserialization & Extraction:** Archive extraction vulnerabilities (Zip Slip), insecure temp file creation, and memory corruption primitives in native runtimes `[skills/security-audit/ATTACK-CLASSES.md:52-54]()`.
- **Race Conditions (TOCTOU):** Time-of-check to time-of-use flaws in file or state operations `[skills/security-audit/ATTACK-CLASSES.md:54-54]()`.

*Sources: [skills/security-audit/ATTACK-CLASSES.md:49-55]()*

---

## 4. Cryptography, Secrets, and Randomness

Cryptographic and secret management auditing focuses on implementation errors rather than algorithmic strength `[skills/security-audit/ATTACK-CLASSES.md:56-63]()`.

### Audit Rules
- **Randomness:** Identifying weak pseudo-random number generators used for security tokens, keys, and nonces `[skills/security-audit/ATTACK-CLASSES.md:57-57]()`.
- **Secret Hygiene:** Locating hardcoded secrets, API keys in logs, error traces, or client-visible responses `[skills/security-audit/ATTACK-CLASSES.md:58-58]()`.
- **Primitive Misuse:** Detecting ECB mode, unauthenticated encryption, static IVs, broken key derivations, and missing HMAC validations `[skills/security-audit/ATTACK-CLASSES.md:59-61]()`.
- **Error Handling:** Inspecting crypto failure paths to ensure they do not bypass security controls or fall back to unencrypted states `[skills/security-audit/ATTACK-CLASSES.md:62-62]()`.

*Sources: [skills/security-audit/ATTACK-CLASSES.md:56-63]()*

---

## 5. Business Logic and State Machine Violations

Business logic flaws bypass standard automated scanners and require manual code analysis of workflows and state transitions `[skills/security-audit/ATTACK-CLASSES.md:64-70]()`.

```mermaid
graph TD
    WorkflowStart["WorkflowStart"] --> StepOne["ExecuteStepOne"]
    StepOne --> StateCheck{"StateCheckValid?"}
    StateCheck -->|Bypassed| InvalidState["InvalidStateReached"]
    StateCheck -->|Passed| StepTwo["ExecuteStepTwo"]
    StepTwo --> CheckThenAct{"CheckThenActRace"}
    CheckThenAct -->|ConcurrentMutation| DoubleSpend["StateCorruption"]

    classDef default stroke:#000000,fill:none;
```
*Sources: [skills/security-audit/ATTACK-CLASSES.md:64-70]()*

### Logic Verification Vectors
- **State Machine Violations:** Skipping workflow steps, reversing sequences, replaying completed flows, or partial failure rollbacks `[skills/security-audit/ATTACK-CLASSES.md:66-66]()`.
- **Race Conditions with Business Impact:** Check-then-act non-atomic operations leading to double-spends or lost updates `[skills/security-audit/ATTACK-CLASSES.md:67-67]()`.
- **Numeric & Quantity Manipulation:** Negative amounts, overflow conditions, precision loss, and type coercion vulnerabilities `[skills/security-audit/ATTACK-CLASSES.md:68-68]()`.
- **Implicit Trust Assumptions:** Treating internal data or stored database records as safe without re-validation `[skills/security-audit/ATTACK-CLASSES.md:70-70]()`.

*Sources: [skills/security-audit/ATTACK-CLASSES.md:64-70]()*

---

## 6. Feature Abuse, Data Leakage, Chained Trust & Obvious Things

Beyond the core categories, auditors evaluate broad system behaviors where features are repurposed maliciously or trust boundaries are incorrectly aggregated.

### Supplementary Core Classes
- **Feature Abuse:** Using legitimate application functionality (e.g., webhook testing, bulk notifications, PDF generation) to consume resources or exfiltrate data.
- **Data Leakage:** Unintended exposure of sensitive telemetry, internal headers, debug stack traces, or tenant-isolated records.
- **Chained Trust Boundaries:** Scenarios where two or more partially secure components combine to create a critical escalation path.
- **Wildcard & Obvious Things:** Catch-all evaluations for glaring misconfigurations, missing default-deny policies, and unauthenticated administrative interfaces.

*Sources: [skills/security-audit/ATTACK-CLASSES.md:1-28]()*

---

# Page: Web, Auth & Client-Side Modules

# Web, Auth & Client-Side Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/CLIENT-SIDE.md](skills/security-audit/CLIENT-SIDE.md)
- [skills/security-audit/WEB-PROTOCOL-AND-AUTH.md](skills/security-audit/WEB-PROTOCOL-AND-AUTH.md)

</details>



## Purpose and Scope

This page covers the domain-specific security audit modules defined in `WEB-PROTOCOL-AND-AUTH.md` and `CLIENT-SIDE.md`. These guidelines instruct auditing agents on how to evaluate HTTP protocol parsing, reverse-proxy behavior, caching semantics, session lifecycles, federated identity protocols (OAuth, OIDC, SAML), multi-factor authentication (MFA), client-side DOM manipulation, cross-origin messaging, service-worker architectures, browser storage persistence, XS-leaks, and UI-redress mechanisms. 

The scope spans both server-side transport/identity boundaries and client-side browser execution contexts where untrusted data or complex state transitions govern security decisions `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:1-8]`, `[skills/security-audit/CLIENT-SIDE.md:1-8]`.

---

## 1. HTTP Protocol, Framing, Caching & Session Lifecycle

The HTTP protocol and session management module governs how proxies, CDNs, custom servers, and application routers parse raw byte streams, cache responses, and maintain principal sessions `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:1-8]`.

### Core Discipline and Verification Rules
- **Framing and Desynchronization:** Findings require contrasting frontend and backend interpretations of request lengths or header normalization `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:12]`, `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:19-22]`. Reviewers must analyze multiple `Content-Length` headers, `Transfer-Encoding` chunking variants, HTTP/2 to HTTP/1.1 downgrade paths, and CR/LF handling `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:22]`.
- **Cache Poisoning & Deception:** Unkeyed inputs that alter cached responses or security headers constitute vulnerabilities when omitted from the cache key `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:24-25]`. Cache deception occurs when private dynamic routes are treated as public static assets due to path-parameter normalization mismatches `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:28]`.
- **Session Lifecycles & CSRF:** Ambient cookie authentication requires robust anti-CSRF token binding, strict `SameSite` attributes, or explicit `Origin`/`Referer` validation on state-changing endpoints `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:38-39]`. Session identifiers must undergo complete rotation upon login, account switches, or privilege escalations, and must be explicitly invalidated upon logout and revocation `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:42]`.

### Summary of Protocol & Session Attack Classes

| Attack Class | Primary Focus Area | Key Code Inspection Target |
| :--- | :--- | :--- |
| **Request Framing** | HTTP parsing & normalization | `Content-Length`, `Transfer-Encoding`, connection downgrade handlers `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:22]` |
| **Cache Poisoning** | Unkeyed inputs & response variants | Cache key generators, forwarded headers, query normalization `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:24-25]` |
| **Cache Deception** | Path normalization & private routes | Edge proxy rules, router path matching, response cache directives `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:28]` |
| **Ordinary CSRF** | Cookie authentication & mutations | State-changing routes, token verification middleware, `SameSite` configurations `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:38-39]` |
| **Session Fixation** | Identifier rotation & revocation | Login handlers, logout endpoints, token invalidation stores `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:42]` |

```mermaid
graph TD
    Req[IncomingHTTPRequest] --> FrontEnd[FrontendProxyParser]
    FrontEnd -->|Normalized Headers & Framing| BackEnd[BackEndApplicationServer]
    BackEnd --> RouteEval{RouteMatching}
    RouteEval -->|Unkeyed Input| CacheKey[CacheKeyEvaluation]
    RouteEval -->|Ambient Cookies| SessionCheck[SessionStateAndCSRFValidation]
    
    subgraph "Audit Verification Targets"
        FrontEnd
        BackEnd
        CacheKey
        SessionCheck
    end
```
*Sources: [skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:1-46]()*, *[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:71-105]()*

---

## 2. Federated Identity, OAuth, OIDC, SAML & MFA Binding

Identity federation and multi-factor authentication modules evaluate how tokens are verified, how cryptographic keys are managed, and how step-up challenges bind to active sessions `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:5-7]`.

### Core Discipline and Verification Rules
- **JWT Verification & Claims:** Assess signature validation routines, server-pinned algorithm policies, key source handling (`kid`, `jku`, `x5u`), and mandatory claim checks (`exp`, `nbf`, `aud`, `iss`) `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:52]`. Decode-without-verify paths or unpinned public keys represent critical flaws `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:52]`.
- **OAuth/OIDC & SAML Binding:** Relying parties must enforce exact `redirect_uri` ownership, cryptographically bound `state` parameters, PKCE verification, and strict ID-token validation `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:55]`. SAML implementations must verify that the signed XML element matches the element processed as the identity assertion, utilizing safe XML parsers resistant to canonicalization discrepancies `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:58]`.
- **MFA & Step-Up Authentication:** Enrollment, recovery-code generation, and credential replacements require validation of prior assurance levels `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:63]`. Step-up authentication challenges must be cryptographically bound to the specific principal, active session, target operation, and expiration time to prevent bypass via alternate API routes `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:66]`.

```mermaid
graph TD
    Token[IncomingAuthToken] --> AlgCheck{AlgorithmPinned?}
    AlgCheck -->|No / None| VulnJWT[JWTVerificationFailure]
    AlgCheck -->|Yes| SigVerify[CryptographicSignatureCheck]
    SigVerify --> ClaimEval[ValidateExpAudIssClaims]
    ClaimEval --> BindingCheck{SessionAndPrincipalBound?}
    BindingCheck -->|Unbound| VulnBinding[IdentityOrStepUpBypass]
    BindingCheck -->|Valid| AuthSuccess[AuthenticatedRequestProcessor]

    subgraph "Code Entity Inspection Space"
        AlgCheck
        SigVerify
        ClaimEval
        BindingCheck
    end
```
*Sources: [skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:47-68]()*

---

## 3. DOM, Object-State & Cross-Origin Messaging

The client-side module (`CLIENT-SIDE.md`) addresses vulnerabilities arising in single-page applications, browser extensions, embedded webviews, and service workers where untrusted browser inputs reach sinks `[skills/security-audit/CLIENT-SIDE.md:1-8]`.

### Core Discipline and Verification Rules
- **Controllable Sources & Executing Sinks:** Auditors must trace attacker-influenceable sources (`location` fields, `document.referrer`, `window.name`, `postMessage` payloads, and local storage) to executing or disclosing sinks (`innerHTML`, `outerHTML`, `document.write`, or eval-based APIs) `[skills/security-audit/CLIENT-SIDE.md:12]`, `[skills/security-audit/CLIENT-SIDE.md:22]`. Self-injection and disclosure of an attacker's own data are excluded from findings `[skills/security-audit/CLIENT-SIDE.md:13]`.
- **DOM Clobbering:** Identify markup paths where attacker-injected `id` or `name` attributes shadow global variables, form properties, or configuration objects consumed by security-critical application logic `[skills/security-audit/CLIENT-SIDE.md:25]`.
- **Prototype Pollution:** Trace attacker-controlled keys reaching recursive write operations (e.g., deep merges or path assignments) to modify prototype objects, coupled with a reachable gadget that consumes the polluted property `[skills/security-audit/CLIENT-SIDE.md:28]`.
- **`postMessage` Trust:** Handlers processing `event.data` must enforce exact origin allowlists and verify `event.source` references when multiple frames share an origin `[skills/security-audit/CLIENT-SIDE.md:33]`. Substring, prefix, or unanchored regex checks are invalid origin validators `[skills/security-audit/CLIENT-SIDE.md:33]`.

### Summary of Client-Side Attack Classes

| Attack Class | Source Vector | Executing / Disclosing Sink |
| :--- | :--- | :--- |
| **DOM-based XSS** | `location`, `window.name`, `postMessage` | `innerHTML`, `eval()`, jQuery HTML APIs `[skills/security-audit/CLIENT-SIDE.md:22]` |
| **DOM Clobbering** | Injected HTML `id`/`name` attributes | Global window properties, initialization flags `[skills/security-audit/CLIENT-SIDE.md:25]` |
| **Prototype Pollution** | Attacker-controlled JSON/keys | Deep merge functions, property accessor gadgets `[skills/security-audit/CLIENT-SIDE.md:28]` |
| **`postMessage` Abuse** | Cross-frame messaging payloads | Unvalidated message handlers, `*` target windows `[skills/security-audit/CLIENT-SIDE.md:33]` |
| **WebSocket Hijacking** | Cross-origin upgrade requests | Ambient cookie acceptance without `Origin` checks `[skills/security-audit/CLIENT-SIDE.md:36]` |

```mermaid
graph TD
    BrowserSource[WindowLocationOrMessageSource] -->|Untrusted Data| SanitizerCheck{FrameworkSanitizationOrEscape}
    SanitizerCheck -->|Bypassed / Raw| DOMSink[DOMSinkInnerHTMLEval]
    SanitizerCheck -->|Escaped| SafeRender[SecureRendering]
    StorageState[BrowserStorageLocalStorageIndexedDB] -->|Stale Auth / Token| ReaderCheck[LessTrustedReaderComponent]

    subgraph "Client-Side Code Inspection"
        SanitizerCheck
        DOMSink
        ReaderCheck
    end
```
*Sources: [skills/security-audit/CLIENT-SIDE.md:9-54]()*

---

## 4. Service Workers, Storage & Cross-Site Information Leaks

Client-side persistence layers and background worker execution environments present unique authorization and identity confusion risks `[skills/security-audit/CLIENT-SIDE.md:41-62]`.

### Core Discipline and Verification Rules
- **Service Worker Scope & Script Integrity:** Verify that registered worker scripts cannot be injected via attacker-influenceable content, over-broad `Service-Worker-Allowed` headers, or unvalidated import scripts `[skills/security-audit/CLIENT-SIDE.md:44]`.
- **Cache & Storage Identity Confusion:** Service worker fetch-event handlers caching personalized responses must include tenant, account, authorization state, or request modes in their cache keys to prevent serving stale private responses across user sessions or account switches `[skills/security-audit/CLIENT-SIDE.md:47]`.
- **Browser Storage Disclosure:** Review `localStorage`, `sessionStorage`, IndexedDB, and Cache Storage for sensitive tokens or private data readable by less-trusted sibling components or unrevoked after logout `[skills/security-audit/CLIENT-SIDE.md:50]`.
- **XS-Leaks & State Oracles:** Evaluate whether cross-origin resource load/error events, timing variations, frame state, or response sizes allow an attacker page to infer confidential protected state while victim credentials are attached `[skills/security-audit/CLIENT-SIDE.md:58]`.

---

## 5. UI Redress & Navigation Controls

The final domain boundary addresses visual spoofing and navigation integrity `[skills/security-audit/CLIENT-SIDE.md:63-70]`.

### Core Discipline and Verification Rules
- **Clickjacking:** Verify that state-changing actions enforce effective `frame-ancestors` Content Security Policy headers or `X-Frame-Options` configurations `[skills/security-audit/CLIENT-SIDE.md:66]`. Missing headers on read-only pages are categorized as hardening notes rather than exploitable findings `[skills/security-audit/CLIENT-SIDE.md:66]`.
- **Client-Side Navigation:** Audit redirect and navigation handlers that consume untrusted parameters for scheme and destination policies, ensuring executable `javascript:` or `data:` URIs are blocked `[skills/security-audit/CLIENT-SIDE.md:69]`. Reverse tabnabbing is evaluated where code retains `window.opener` or invokes `window.open` without explicit isolation headers `[skills/security-audit/CLIENT-SIDE.md:69]`.

---

Sources:
- `[skills/security-audit/WEB-PROTOCOL-AND-AUTH.md:1-105]()`
- `[skills/security-audit/CLIENT-SIDE.md:1-83]()`

---

# Page: Memory Safety & Binary Module

# Memory Safety & Binary Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md](skills/security-audit/MEMORY-SAFETY-AND-BINARY.md)

</details>



### Purpose and Scope

This page defines the security-audit skill module for memory safety, binary modules, and privileged interfaces [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:1-6]. It governs the auditing of codebases processing untrusted bytes in memory-unsafe or privileged contexts—including C, C++, Objective-C, Rust `unsafe` blocks, Foreign Function Interfaces (FFI), kernel modules and drivers, parsers, decoders, network daemons, firmware, binary loaders, language runtimes, and JIT compilers [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:5]. 

When executing an audit, targets should be split across parsers, allocators/lifetimes, FFI boundaries, concurrency models, loaders, runtimes, and privileged interfaces before hunter wave assignment [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:7].

Sources: `[skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:1-8]()`

---

## Core Discipline & Sanitizer-Backed Validation

Auditors and subagents operating in the memory-safety domain must adhere to strict validation and analysis contracts [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:9-17]. Unlike high-level web applications where logic flaws predominate, binary and memory safety defects require concrete execution evidence under sanitizers.

```
- Re-derive every bound and lifetime from attacker-controlled inputs and all callers. Validate against the worst accepted case, not a typical test vector.
- A panic, sanitizer finding, or crash proves a defect only when a realistic untrusted input reaches it. Do not infer memory corruption, code execution, or shared availability impact from a label alone.
- Validate in a local harness with sanitizers, deterministic concurrency tests, existing fuzz targets, and debugger-assisted fault classification. Stop after proving the violated invariant and observable impact; do not develop post-corruption techniques.
- Assembly, JIT code, custom allocators, intra-object accesses, and foreign libraries can escape sanitizer coverage. Identify which relevant instructions are instrumented.
- Classify as `confirmed` only after source evidence and bounded local validation establish the defect and effect. Use `needs_validation` when ABI, allocator, architecture, feature, deployment, or reachability facts remain unknown.
```

### Validation Pipeline Diagram

The following diagram bridges natural language security concepts to code entities and validation harnesses used during memory-safety assessments.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["UntrustedInputBytes"] --> B["ParserOrFFIBoundary"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B --> C["unsafeBlockOrFFICall"]
        C --> D["CustomAllocatorOrBuffer"]
        D --> E["SanitizerHarnessASAN_TSAN"]
        E --> F["FaultClassificationDebugger"]
    end

    F -->|ConfirmedDefect| G["findingsJsonConfirmed"]
    F -->|UnknownABIOrReachability| H["findingsJsonNeedsValidation"]
```
*Figure 1: Bridging memory safety concepts to validation harnesses and structured finding outputs.*

Sources: `[skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:9-17]()`

---

## Bounds, Integer, and Representation Attack Classes

Subagents assigned with `subagent_type: general` must systematically evaluate bounds, arithmetic, and data representation across all ingestion points [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:19].

### Out-of-Bounds Read or Write
Occurs when a length, offset, index, or terminator reaches a fixed or allocated buffer without correct bounds enforcement [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:21-22]. Auditors must recalculate available headroom after accounting for prefixes, alignment, padding, and terminators, checking both source and destination capacity [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:22].

### Integer Overflow, Underflow, Truncation, and Signedness
Attacker-controlled arithmetic must be reviewed prior to allocation, copy, loop execution, indexing, and pointer manipulation [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:24-25]. High-risk patterns include:
* Subtraction expressions `a - b` where `b > a` [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:25].
* Multiplication expressions `count * element_size` resulting in overflow [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:25].
* Additions near type maximums, negative values cast to unsigned, 64-bit lengths narrowed to 32-bit fields, and sentinel values such as `-1` cast to large sizes [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:25].

### Unit and Pointer-Depth Confusion
Code frequently mixes bytes, elements, code units, pages, words, wire units, or nested pointer element sizes [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:27-28]. Auditors verify that the unit used at parse time matches validation, allocation, API boundaries, and copy operations [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:28].

### Uninitialized or Partially Initialized Data
Buffers, padding, struct fields, or vector capacities returned, compared, hashed, serialized, or passed across trust boundaries before complete initialization represent potential information disclosure [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:30-31]. An observable consumer and realistic output length are required; raw stack allocation alone does not constitute disclosure [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:31].

Sources: `[skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:19-32]()`

---

## Lifetime, Type, and Concurrency Attack Classes

Memory corruption often manifests through broken ownership models, stale references, and race conditions [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:33-49].

| Attack Class | Description | Key Audit Focus |
| :--- | :--- | :--- |
| **Use-After-Free & Double Free** | Owners released while callbacks, wait queues, timers, iterators, or cached raw pointers remain active [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:35-36]. | Error, cancellation, close, and realloc paths; notification anchor observer draining [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:36]. |
| **Type Confusion & Downcast** | Tag, vtable, union discriminator, or object kind checked differently than read [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:38-39]. | Unchecked dynamic casts, stale tags after object reuse, serialized type validation [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:39]. |
| **Reference-Count Races** | Non-atomic retain/release or check-then-act sequences across threads [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:41-42]. | Fast, error, shutdown, and compatibility path lock consistency [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:42]. |
| **Shared-State & TOCTOU** | Concurrent parser streams, global caches, lazy initialization, and signal handlers invalidating bounds [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:44-45]. | Thread sanitizer validation and repeatable local schedule verification [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:45]. |
| **Lock-Order & Deadlock** | Inconsistent locking order or holding locks across blocking I/O and callbacks [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:47-48]. | Bounded input progress disruption under availability analysis [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:48]. |

Sources: `[skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:33-49]()`

---

## FFI, ABI, and Foreign Runtime Boundaries

Interoperability layers bridge memory-safe or language-managed environments with native binaries, introducing distinct contract risks [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:50-60].

### Pointer-Length and Ownership Contract Mismatch
Callers and callees often disagree on allocation, deallocation, pinning, buffer mutation, pointer longevity, or unit representations (bytes vs. elements) [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:52-53]. Auditors trace both sides of `extern` declarations, CGo, JNI, Python C extensions, and native bindings, specifically testing null pointers, zero lengths, aliasing, and callback retention [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:53].

### Layout, Alignment, and Enum Disagreement
Foreign code receiving structs, bitfields, packed records, callback signatures, integer widths, enums, or calling conventions that vary by architecture or build flags [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:55-56]. Auditors review `repr` attributes, struct packing, alignment constraints, and endianness [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:56].

### Unwind, Exception, and Thread-Affinity Violations
Exceptions or panics crossing ABI boundaries that forbid unwinding, callbacks executing post-teardown, or single-threaded runtime APIs invoked from foreign threads [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:58-59]. Error conversion paths and cancellation routines must be audited to determine whether process abortion or state corruption occurs [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:59].

Sources: `[skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:50-60]()`

---

## Binary Loading, JIT, and Kernel Interfaces

The final category of memory-safety and binary hunting addresses runtime environment initialization, code generation, and low-level kernel boundaries [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:61-72].

### Loader and Execution Flow Diagram

```mermaid
graph TD
    subgraph SystemArchitecture ["System Architecture Space"]
        H["PrivilegedProcessLoader"] --> I["PluginSearchPathResolver"]
        I --> J["BinaryMetadataParser"]
        J --> K["JITCodeGeneratorCache"]
    end

    subgraph BinarySecurityValidation ["Binary Security Validation Space"]
        I --> L["LibraryHijackCheck"]
        J --> M["RelocationRangeValidator"]
        K --> N["W_X_MemoryProtectionVerify"]
    end

    L --> O["ConfirmedFindingOrNeedsValidation"]
    M --> O
    N --> O
```
*Figure 2: Binary loading and runtime verification mapping code entities to security checks.*

### Library, Plugin, and Executable Search-Order Trust
Privileged processes loading libraries, plugins, runtime images, or helpers from paths writable by less-trusted principals, or resolving bare names through attacker-influenced working directories or environment variables [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:63-64]. 

### Missing Artifact Identity or Signature Binding
Loaders that verify one file or metadata record but map a different image because path resolution, file replacement, architecture slices, or embedded resources are decoupled from the verification check [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:66-67].

### Malformed Binary Metadata and Relocation Handling
Offsets, counts, sections, relocations, symbols, bytecode, or debug metadata trusted prior to range, overlap, and representation checks [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:69-70]. Parsers must be tested with bounded local fixtures and sanitizers to distinguish memory corruption from safely rejected malformed inputs [skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:70].

Sources: `[skills/security-audit/MEMORY-SAFETY-AND-BINARY.md:61-72]()`

---

# Page: AI, LLM & Agent Module

# AI, LLM & Agent Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/AI-AND-LLM.md](skills/security-audit/AI-AND-LLM.md)

</details>



## Purpose and Scope

The AI, LLM, and Agent Module (`skills/security-audit/AI-AND-LLM.md`) governs security analysis when language models, agentic loops, retrieval systems, memory stores, and Model Context Protocol (MCP) servers participate in trust-sensitive decisions. It focuses on the model-specific delegation layer where untrusted content flows through models or memory into operational capabilities, authorities, or sinks [skills/security-audit/AI-AND-LLM.md:1-8].

Sources: [skills/security-audit/AI-AND-LLM.md:1-8]()

---

## Core Discipline and Boundary-Failure Rules

When auditing model-integrated components, findings must never rely on prompt injection assertions alone. Every candidate vulnerability must demonstrate a concrete code-level boundary failure [skills/security-audit/AI-AND-LLM.md:9-18]:

* **Prompt Injection Constraint**: Prompt injection alone is not a finding. It requires content reaching another principal's context, invoking unauthorized authority, disclosing unreadable data, or driving an inaccessible sink [skills/security-audit/AI-AND-LLM.md:12]().
* **Untrusted Inputs**: Model output, memory entries, tool descriptions, and MCP responses are strictly untrusted inputs. Auditors must identify the exact code granting authority, trusting output, writing durable state, or feeding a sink [skills/security-audit/AI-AND-LLM.md:13]().
* **Guardrails vs. Controls**: A guardrail prompt is not a security boundary. Only deterministic checks, resource-scoped authorization, isolation, binding, and constrained credentials constitute valid security controls [skills/security-audit/AI-AND-LLM.md:14]().
* **Impact & Identity**: Findings must state the attacker, affected principal, effective execution identity, resource, exact action, authority used, and observable impact [skills/security-audit/AI-AND-LLM.md:15]().
* **Action Binding**: Authorization and action binding are distinct controls. Attacker-controlled content causing an action under a valid principal's authority without intentional request or approval is an action-binding failure [skills/security-audit/AI-AND-LLM.md:16]().
* **Verdict Classification**: Classify candidates as `confirmed` only after source evidence and bounded local validation establish the boundary failure. Use `needs_validation` when provider, deployment, model, renderer, or identity behaviors are not locally observable [skills/security-audit/AI-AND-LLM.md:17]().

Sources: [skills/security-audit/AI-AND-LLM.md:9-18]()

---

## Context, Retrieval, and Memory Attack Classes

This domain covers vulnerabilities where state, memory, or retrieved documents influence prompt composition and downstream execution [skills/security-audit/AI-AND-LLM.md:20-33].

```mermaid
graph TD
    "UntrustedSource"["UntrustedInput"] -->|"RAGIngestionPipeline"| "VectorStore"
    "VectorStore" -->|"PromptAssembler"| "LLMContext"
    "LLMContext" -->|"MemoryManager"| "DurableMemory"
    
    subgraph "NaturalLanguageSpace"
        "UntrustedSource"
        "LLMContext"
    end
    
    subgraph "CodeEntitySpace"
        "RAGIngestionPipeline"
        "VectorStore"
        "PromptAssembler"
        "MemoryManager"
        "DurableMemory"
    end
```
*Figure 1: Retrieval and Memory Data Flow from Natural Language Space to Code Entity Space.*

Sources: [skills/security-audit/AI-AND-LLM.md:20-33]()

### Indirect Injection via Retrieved or Ingested Content
Attackers write malicious text into RAG documents, indexed pages, files, emails, issue bodies, tool responses, or metadata that enters another principal's model context. Auditors must trace write access, retrieval scoping, session consumption, and target capabilities [skills/security-audit/AI-AND-LLM.md:22-23]().

### Cross-Session or Cross-Tenant Context Bleed
Conversation history, embeddings, retrieval results, or prompt caches keyed too broadly. Verification requires inspecting tenant and ACL filters in queries and cache keys. A tenant field stored on an object is insufficient if alternative queries, shared caches, or batch paths omit it [skills/security-audit/AI-AND-LLM.md:25-26]().

### Persistent Memory Poisoning
Attacker-controlled content or model summaries written into memory that subsequently shapes other tasks, users, or privileged sessions. Review creation, update, merge, and delete controls, provenance, tenant scoping, and whether low-trust observations become durable instructions [skills/security-audit/AI-AND-LLM.md:28-29]().

### Prompt Role and Provenance Confusion
Prompt assembly allowing untrusted text to impersonate system messages, prior turns, tool results, policies, or memory records. Look for string concatenation, untyped history, caller-controlled role fields, and serialization round-trips losing source labels [skills/security-audit/AI-AND-LLM.md:31-32]().

Sources: [skills/security-audit/AI-AND-LLM.md:20-33]()

---

## Tool and Action Attack Classes

Tool execution layers translate model intent into system operations, introducing risks around parameter validation, privilege delegation, and approval binding [skills/security-audit/AI-AND-LLM.md:34-50].

```mermaid
graph TD
    "ModelOutput"["ModelOutput"] -->|"SchemaValidator"| "ToolDispatcher"
    "ToolDispatcher" -->|"AuthorizationCheck"| "DownstreamSink"
    
    subgraph "NaturalLanguageSpace"
        "ModelOutput"
    end
    
    subgraph "CodeEntitySpace"
        "SchemaValidator"
        "ToolDispatcher"
        "AuthorizationCheck"
        "DownstreamSink"
    end
```
*Figure 2: Tool Dispatch and Action Execution Binding from Natural Language Space to Code Entity Space.*

Sources: [skills/security-audit/AI-AND-LLM.md:34-50]()

### Tool-Argument Injection into a Downstream Sink
Model-produced arguments reaching SQL, shell, file, URL-fetch, or privileged APIs without handler-side validation. Structured output narrows shape but does not establish authorization, safe paths, URLs, or query semantics [skills/security-audit/AI-AND-LLM.md:36-37]().

### Excessive Agency and Confused-Deputy Authority
Agents operating with service identities or broad credentials while tool handlers fail to re-check requesting principal permissions on named resources. Verify effective identities and whether callers could perform operations through standard product interfaces [skills/security-audit/AI-AND-LLM.md:39-40]().

### Action-Confirmation and Approval Binding
Discrepancies where a user approves one described action, but execution uses modified arguments, different resources, altered principals, or later model turns. Review normalization of tool names, complete argument objects, requesters, targets, amounts, expiries, and batch memberships [skills/security-audit/AI-AND-LLM.md:42-43]().

### Tool-Schema and Disgraced Dispatcher Disagreement
Schemas accepting aliases, extra fields, duplicate keys, coercions, nested free-form objects, or out-of-range values interpreted differently by dispatchers or handlers [skills/security-audit/AI-AND-LLM.md:45-46]().

### Unbounded Delegated Action Loops
Requests capable of enqueuing repeated spend, send, mutation, or external API work without per-request budgets, per-action authorization, cancellation, or idempotency controls [skills/security-audit/AI-AND-LLM.md:48-49]().

Sources: [skills/security-audit/AI-AND-LLM.md:34-50]()

---

## MCP and Sub-Agent Trust Classes

Model Context Protocol (MCP) integrations and multi-agent hierarchies present unique trust inheritance and identity routing challenges [skills/security-audit/AI-AND-LLM.md:51-60].

### Sub-Agent and MCP Trust Inheritance
Delegated tasks inheriting full sessions, credentials, memory, or capabilities rather than least authority. Verify principal and tenant carriage, capability narrowing, credential audiences, and untrusted return-value handling [skills/security-audit/AI-AND-LLM.md:53-54]().

### MCP Server and Tool Identity Confusion
Routing calls or results via attacker-influenceable server names, tool names, request IDs, resource URIs, or model-selected aliases rather than authenticated connections and outstanding requests [skills/security-audit/AI-AND-LLM.md:56-57]().

### MCP Metadata and Schema as Policy
Treating tool descriptions, resource metadata, prompts, completion hints, or schemas supplied by MCP peers as security policy or authorization. Ensure deterministic allowlists, server identity checks, and handler authorizations remain authoritative [skills/security-audit/AI-AND-LLM.md:59-60]().

Sources: [skills/security-audit/AI-AND-LLM.md:51-60]()

---

# Page: Infrastructure, Supply-Chain & Platform Modules

# Infrastructure, Supply-Chain & Platform Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/CLOUD-AND-DEPLOYMENT.md](skills/security-audit/CLOUD-AND-DEPLOYMENT.md)
- [skills/security-audit/DATA-ISOLATION-AND-LIFECYCLE.md](skills/security-audit/DATA-ISOLATION-AND-LIFECYCLE.md)
- [skills/security-audit/DESKTOP-MOBILE-AND-LOCAL-IPC.md](skills/security-audit/DESKTOP-MOBILE-AND-LOCAL-IPC.md)
- [skills/security-audit/PROTOCOLS-RPC-AND-MESSAGING.md](skills/security-audit/PROTOCOLS-RPC-AND-MESSAGING.md)
- [skills/security-audit/RESOURCE-EXHAUSTION-AND-AVAILABILITY.md](skills/security-audit/RESOURCE-EXHAUSTION-AND-AVAILABILITY.md)
- [skills/security-audit/SUPPLY-CHAIN-AND-RELEASE.md](skills/security-audit/SUPPLY-CHAIN-AND-RELEASE.md)

</details>



## Purpose and Scope

This page covers the infrastructure, supply-chain, and platform-level hunting modules of the `security-audit` skill. These modules target vulnerabilities that extend beyond application-level HTTP endpoints into cloud configurations, build pipelines, binary and message protocols, resource management, multi-tenant data lifecycles, and local IPC/desktop boundaries. 

The scope spans six dedicated domain files:
1. `CLOUD-AND-DEPLOYMENT.md` [skills/security-audit/CLOUD-AND-DEPLOYMENT.md:1-86]()
2. `SUPPLY-CHAIN-AND-RELEASE.md` [skills/security-audit/SUPPLY-CHAIN-AND-RELEASE.md:1-73]()
3. `PROTOCOLS-RPC-AND-MESSAGING.md` [skills/security-audit/PROTOCOLS-RPC-AND-MESSAGING.md:1-81]()
4. `RESOURCE-EXHAUSTION-AND-AVAILABILITY.md` [skills/security-audit/RESOURCE-EXHAUSTION-AND-AVAILABILITY.md:1-78]()
5. `DATA-ISOLATION-AND-LIFECYCLE.md` [skills/security-audit/DATA-ISOLATION-AND-LIFECYCLE.md:1-84]()
6. `DESKTOP-MOBILE-AND-LOCAL-IPC.md` [skills/security-audit/DESKTOP-MOBILE-AND-LOCAL-IPC.md:1-89]()

---

## 1. Cloud and Deployment Module (`CLOUD-AND-DEPLOYMENT.md`)

The Cloud and Deployment module evaluates how infrastructure definitions, container manifests, service meshes, serverless runtimes, and cloud IAM policies enforce operational boundaries [skills/security-audit/CLOUD-AND-DEPLOYMENT.md:1-5].

### Key Attack Classes
* **Workload Identity Overreach:** Workloads, pods, or edge workers possessing cloud IAM privileges or permissions that exceed their operational mandate, permitting privilege escalation via untrusted input [skills/security-audit/CLOUD-AND-DEPLOYMENT.md:19-22].
* **Unexpected Service Reachability:** Ingress rules, security groups, or port bindings exposing internal control planes, metrics, or debug interfaces to untrusted networks [skills/security-audit/CLOUD-AND-DEPLOYMENT.md:30-34].
* **Security-Control Precedence Drift:** Divergence between development defaults, environment variables, feature gates, and production configurations that disables transport security, authentication, or audit logging [skills/security-audit/CLOUD-AND-DEPLOYMENT.md:52-56].

### Diagram: Cloud Workload Authorization Flow
```mermaid
graph TD
    "UntrustedRequest" --> ["IngressGateway"]
    ["IngressGateway"] --> ["ServiceMeshProxy"]
    ["ServiceMeshProxy"] --> ["WorkloadHandler"]
    ["WorkloadHandler"] --> |"CloudMetadataService"| "IAMRoleToken"
    "IAMRoleToken" --> |"CloudControlPlane"| "ManagedStorage"
```
Sources: [skills/security-audit/CLOUD-AND-DEPLOYMENT.md:28-40]()

---

## 2. Supply Chain and Release Module (`SUPPLY-CHAIN-AND-RELEASE.md`)

This module covers dependency resolution, CI/CD automation pipelines, artifact generation, cryptographic signing, and release promotion trust chains [skills/security-audit/SUPPLY-CHAIN-AND-RELEASE.md:1-7].

### Key Attack Classes
* **Dependency Source & Namespace Confusion:** Package managers resolving dependencies from unintended public registries or alternate namespaces due to misconfigured priority or floating lockfile entries [skills/security-audit/SUPPLY-CHAIN-AND-RELEASE.md:19-22].
* **Untrusted Code in Privileged Workflows:** Pull requests, issue comments, or fork events executing untrusted code within workflows that possess deployment secrets or write tokens [skills/security-audit/SUPPLY-CHAIN-AND-RELEASE.md:33-36].
* **Build-to-Promotion Substitution:** Releasing artifacts or tags that reference mutable names instead of immutable digests verified during the build and test phase [skills/security-audit/SUPPLY-CHAIN-AND-RELEASE.md:47-50].

Sources: [skills/security-audit/SUPPLY-CHAIN-AND-RELEASE.md:1-73]()

---

## 3. Protocols, RPC and Messaging Module (`PROTOCOLS-RPC-AND-MESSAGING.md`)

This module addresses structured binary protocols, gRPC, GraphQL, messaging brokers, queues, pub/sub channels, and event-driven architectures [skills/security-audit/PROTOCOLS-RPC-AND-MESSAGING.md:1-6].

### Key Attack Classes
* **Message Boundary & Canonicalization Disagreement:** Divergence between gateways, custom parsers, and language bindings regarding compression, unknown fields, field widths, or delimiter conventions [skills/security-audit/PROTOCOLS-RPC-AND-MESSAGING.md:19-22].
* **Peer Identity to Application-Principal Confusion:** Authenticating a transport channel via mTLS or broker credentials while relying on caller-controlled body fields to determine the application-level tenant or user [skills/security-audit/PROTOCOLS-RPC-AND-MESSAGING.md:35-37].
* **Topic & Routing-Key Scope Gaps:** Publishers or subscribers selecting arbitrary tenant topics, consumer groups, or dead-letter routes without broker or application isolation enforcement [skills/security-audit/PROTOCOLS-RPC-AND-MESSAGING.md:44-47].

### Diagram: RPC Message Processing & Identity Mapping
```mermaid
graph TD
    "NetworkPeer" --> ["TransportLayerTLS"]
    ["TransportLayerTLS"] --> ["RPCInterceptor"]
    ["RPCInterceptor"] --> |"ExtractPeerIdentity"| ["AuthorizationPolicy"]
    ["AuthorizationPolicy"] --> ["MessageDispatcher"]
    ["MessageDispatcher"] --> ["ApplicationHandler"]
```
Sources: [skills/security-audit/PROTOCOLS-RPC-AND-MESSAGING.md:30-43]()

---

## 4. Resource Exhaustion and Availability Module (`RESOURCE-EXHAUSTION-AND-AVAILABILITY.md`)

This domain governs computational complexity, memory limits, connection pooling, rate limiting, and failure recovery across shared services [skills/security-audit/RESOURCE-EXHAUSTION-AND-AVAILABILITY.md:1-6].

### Key Attack Classes
* **Superlinear Parsing & Evaluation:** Small inputs triggering catastrophic regex backtracking, deep recursion, pathological graph traversals, or unoptimized database joins [skills/security-audit/RESOURCE-EXHAUSTION-AND-AVAILABILITY.md:19-22].
* **Unbounded Buffering & Cardinality:** Accumulation of streams, sessions, cache keys, metrics labels, or queued jobs without per-item and aggregate bounds [skills/security-audit/RESOURCE-EXHAUSTION-AND-AVAILABILITY.md:30-33].
* **Reachable Fatal Error & Deadlock:** Untrusted inputs reaching unhandled exceptions, process assertions, lock cycles, or infinite loops that compromise shared availability [skills/security-audit/RESOURCE-EXHAUSTION-AND-AVAILABILITY.md:52-55].

Sources: [skills/security-audit/RESOURCE-EXHAUSTION-AND-AVAILABILITY.md:1-78]()

---

## 5. Data Isolation and Lifecycle Module (`DATA-ISOLATION-AND-LIFECYCLE.md`)

This module tracks multi-tenant data items through primary storage, caches, search indices, analytics, exports, backups, and deletion workflows [skills/security-audit/DATA-ISOLATION-AND-LIFECYCLE.md:1-6].

### Key Attack Classes
* **Missing Tenant or Owner Enforcement:** Read, update, delete, or bulk queries identifying objects without binding them to the authenticated tenant context [skills/security-audit/DATA-ISOLATION-AND-LIFECYCLE.md:19-22].
* **Search, Cache, and Index ACL Drift:** Primary record ACL or lifecycle updates occurring without invalidating search documents, cached views, embeddings, or preview copies [skills/security-audit/DATA-ISOLATION-AND-LIFECYCLE.md:33-36].
* **Soft-Delete and Tombstone Bypass:** Direct lookups, background processors, or relationship traversals ignoring lifecycle predicates to access soft-deleted or revoked records [skills/security-audit/DATA-ISOLATION-AND-LIFECYCLE.md:58-61].

Sources: [skills/security-audit/DATA-ISOLATION-AND-LIFECYCLE.md:1-84]()

---

## 6. Desktop, Mobile and Local IPC Module (`DESKTOP-MOBILE-AND-LOCAL-IPC.md`)

This module targets desktop and mobile applications, local daemons, updaters, webview hosts, deep-link handlers, and local IPC mechanisms [skills/security-audit/DESKTOP-MOBILE-AND-LOCAL-IPC.md:1-6].

### Key Attack Classes
* **Navigation-Origin to Bridge Confusion:** Remote or untrusted webview frames reaching JavaScript-to-native communication bridges intended exclusively for packaged content [skills/security-audit/DESKTOP-MOBILE-AND-LOCAL-IPC.md:30-33].
* **IPC Peer-Authentication Gaps:** Unix sockets, named pipes, XPC, D-Bus, or loopback endpoints accepting lower-trust peers without validating OS credentials or process code identity [skills/security-audit/DESKTOP-MOBILE-AND-LOCAL-IPC.md:41-44].
* **Privileged Helper as Confused Deputy:** Low-privilege callers selecting privileged commands or file operations via helpers that fail to independently validate normalized arguments [skills/security-audit/DESKTOP-MOBILE-AND-LOCAL-IPC.md:55-58].

Sources: [skills/security-audit/DESKTOP-MOBILE-AND-LOCAL-IPC.md:1-89]()

---

# Page: Structured Output: Schemas & Validators

# Structured Output: Schemas & Validators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/report-schema.json](skills/security-audit/report-schema.json)
- [skills/security-audit/validate-findings.cjs](skills/security-audit/validate-findings.cjs)

</details>



The `security-audit-skill` produces machine-readable artifacts, primarily `findings.json` and `coverage-ledger.json`. These structured outputs ensure that discoveries and audit progression can be integrated into downstream security workflows, tracking systems, or automated remediation pipelines without manual parsing of natural language reports. Two zero-dependency Node.js validators enforce strict syntactic and semantic adherence to these contracts.

### High-Level Architecture & Data Flow

The following diagram maps the transition of audit findings from natural language exploration into code-level schema entities enforced by validation scripts.

**Diagram: Audit Logic to Structured Schema Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Hunt["VulnerabilityHuntingPhase2"] -- "Identifies bug" --> NL_Val["AdversarialValidationPhase3"]
        NL_Val -- "Success" --> NL_Draft["DraftFindingObject"]
    end

    subgraph "CodeEntitySpace"
        NL_Draft -- "Mapped to" --> CE_Schema["report-schema.json"]
        CE_Schema -- "Enforces" --> CE_Branch["oneOfConfirableBranch"]
        CE_Branch -- "Requires" --> CE_Trace["trace: kind entrypoint -> sink"]
    end
```
**Sources:** [skills/security-audit/report-schema.json:1-12](), [skills/security-audit/validate-findings.cjs:7-17]()

---

### findings.json Schema Reference

The `report-schema.json` file serves as the single source of truth for the structure of `findings.json`. It utilizes a strict `oneOf` pattern to categorize reporting branches into confirmed vulnerabilities, findings needing validation, and rejected hypotheses [skills/security-audit/report-schema.json:4-12](). 

Confirmed findings require extensive metadata including remediation strategies, likelihood and impact scores, and structured data-flow traces [skills/security-audit/report-schema.json:40-182]().

For a full breakdown of required fields, enum values, and trace/evidence shapes, see [findings.json Schema Reference](#4.1).

**Sources:** [skills/security-audit/report-schema.json:1-203]()

---

### validate-findings.cjs

To ensure output integrity, the skill includes the dependency-free script `validate-findings.cjs`. This utility performs safe file ingestion, enforces text size limits, interprets a subset of JSON Schema, and validates complex semantic rules such as fingerprint sorting and entrypoint-to-sink trace ordering [skills/security-audit/validate-findings.cjs:7-49]().

For CLI usage, export APIs, and interpreter details, see [validate-findings.cjs](#4.2).

**Sources:** [skills/security-audit/validate-findings.cjs:7-50]()

---

### validate-coverage-ledger.cjs

The ledger validator ensures that audit coverage tracking remains consistent across runs. It enforces limits, preflight file scanning, canonical coverage ID formatting, and unit/attempt state invariants within `coverage-ledger.json` [skills/security-audit/validate-coverage-ledger.cjs:1-50]().

For details on ledger internals and sanitization rules, see [validate-coverage-ledger.cjs](#4.3).

**Sources:** [skills/security-audit/validate-coverage-ledger.cjs:1-60]()

---

### Validator Test Suites

Both validators are backed by robust test suites (`validate-findings.test.cjs` and `validate-coverage-ledger.test.cjs`) that exercise valid and invalid fixtures, input size limits, and edge cases. 

For instructions on running the test suites and fixture structures, see [Validator Test Suites](#4.4).

**Sources:** [skills/security-audit/validate-findings.cjs:1-50]()

---

### Dual Validator Pipeline Architecture

The validation pipeline coordinates multiple verification passes over serialized JSON artifacts to protect downstream tools from malformed data.

**Diagram: Dual Validator Pipeline Architecture**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Artifacts["AgentRunArtifacts"] -- "Raw JSON text" --> Code_Ingest["FileIngestionAndLimitsCheck"]
    end

    subgraph "CodeEntitySpace"
        Code_Ingest --> Val_Find["validate-findings.cjs"]
        Code_Ingest --> Val_Ledger["validate-coverage-ledger.cjs"]
        Val_Find -- "Validates" --> Schema_Report["report-schema.json"]
        Val_Ledger -- "Enforces" --> Ledger_Limits["LIMITS & Preflight Checks"]
    end
```
**Sources:** [skills/security-audit/validate-findings.cjs:42-49](), [skills/security-audit/validate-coverage-ledger.cjs:1-50]()

---

# Page: findings.json Schema Reference

# findings.json Schema Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/report-schema.json](skills/security-audit/report-schema.json)

</details>



This page provides a technical reference for the `findings.json` schema, defined in `skills/security-audit/report-schema.json`. This schema serves as the single source of truth for the machine-readable output of the security audit skill, ensuring that all confirmed vulnerabilities, needs-validation leads, and rejected findings follow a strict, verifiable format.

## Schema Architecture Overview

The schema is structured around a `oneOf` polymorphism [skills/security-audit/report-schema.json:4-5](). This allows the `findings.json` file to contain a list of objects representing different adjudication states: **confirmed vulnerabilities**, **needs_validation** leads, or **rejected** items. The `verdict` field acts as the discriminator across these branches.

### Branch Discriminators and Purposes

| Branch | Verdict | Purpose | Key Requirements |
| :--- | :--- | :--- | :--- |
| **Confirmed** | `confirmed` | Validated vulnerabilities with a demonstrated exploit path [skills/security-audit/report-schema.json:8-12](). | `trace`, `evidence`, `execution`, `remediation`, `severity` [skills/security-audit/report-schema.json:40-182]() |
| **Needs Validation** | `needs_validation` | Findings requiring further independent verification or dynamic testing. | Pending validation criteria and partial trace shapes |
| **Rejected** | `rejected` | Investigated leads proved non-exploitable or invalid. | `verdict`, `title`, `description` |

### Data Flow and Validation

The schema is enforced by `skills/security-audit/validate-findings.cjs` during Phase 5 (Structured Output) and Phase 6 (Independent Verification) of the audit pipeline.

Title: "FindingValidationFlow"
```mermaid
graph TD
    subgraph "Phase 4 Reporting"
        A["FINDINGS-DETAIL.md"]
    end
    subgraph "Phase 5 Structured Output"
        A --> B["findings.json"]
    end
    subgraph "Phase 6 Verification"
        B --> C["validate-findings.cjs"]
        D["report-schema.json"] -- "SchemaContract" --> C
        C -- "Valid" --> E["PromotedArtifacts"]
        C -- "Invalid" --> F["ValidationError"]
    end
```
Sources: [skills/security-audit/report-schema.json:1-12]()

---

## Confirmed Vulnerability Reference

When `verdict` is set to `confirmed` [skills/security-audit/report-schema.json:11](), the object must provide a complete, source-grounded report meeting rigorous structural and semantic standards.

### Core Identification Fields
*   **`fingerprint`**: A stable source-derived identifier (`string`, pattern `^[A-Za-z0-9][A-Za-z0-9._:/@+-]*$`) that remains invariant across validation states [skills/security-audit/report-schema.json:14-19]().
*   **`title`**: Concise summary of the vulnerability [skills/security-audit/report-schema.json:20-24]().
*   **`description`**: Comprehensive explanation detailing reproduction context [skills/security-audit/report-schema.json:25-29]().
*   **`root_cause`**: A single-sentence string identifying the precise structural failure [skills/security-audit/report-schema.json:30-34]().
*   **`intended_behavior`**: Documentation of original developer design intent [skills/security-audit/report-schema.json:35-39]().

### Data Flow Trace Shape (`trace`)
The `trace` field is a non-empty array of unique objects mapping the propagation path from untrusted input to an unsafe sink [skills/security-audit/report-schema.json:40-73]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `kind` | Enum | Must be one of `entrypoint`, `propagation`, or `sink` [skills/security-audit/report-schema.json:47-50](). |
| `file` | String | Repository-relative file path [skills/security-audit/report-schema.json:51-54](). |
| `line` | Integer | Source code line number (minimum `1`) [skills/security-audit/report-schema.json:55-58](). |
| `scope` | String | Bare function or method name [skills/security-audit/report-schema.json:59-63](). |
| `description`| String | Explanation of state change or data flow [skills/security-audit/report-schema.json:64-68](). |

### Evidence Shape (`evidence`)
The `evidence` array provides concrete code references supporting the finding [skills/security-audit/report-schema.json:74-98](). Each item requires:
*   `file` (`string`) [skills/security-audit/report-schema.json:81-84]()
*   `line` (`integer`, minimum `1`) [skills/security-audit/report-schema.json:85-88]()
*   `description` (`string`) [skills/security-audit/report-schema.json:89-93]()

### Execution and Remediation
*   **`execution`**: Contains target-neutral reproduction steps including `attacker_perspective`, `payloads`, `instructions`, and `observed_result` [skills/security-audit/report-schema.json:119-153]().
*   **`remediation`**: Outlines mitigation `strategy` and optional `code_changes` with `file_name` and `fixed_code` [skills/security-audit/report-schema.json:154-182]().

Sources: [skills/security-audit/report-schema.json:10-182]()

---

## Needs Validation & Rejected Branches

Leads that lack complete empirical proof or require secondary review utilize alternative branches within the `oneOf` construct.

### Needs Validation Branch
*   **Purpose**: Captures hypotheses that are structurally suspicious but lack complete execution proof or require environment-specific verification.
*   **Enforcement**: Validates partial trace data and pending verification criteria before promotion to `confirmed`.

### Rejected Branch
*   **Purpose**: Documents investigated leads that were proven false or mitigated by compensating controls, preventing redundant analysis in subsequent audit runs.
*   **Enforcement**: Requires metadata describing why the lead was dismissed.

Sources: [skills/security-audit/report-schema.json:4-12]()

---

## Validator Integration & Code Mapping

The schema is directly evaluated by `skills/security-audit/validate-findings.cjs` to ensure strict conformance.

Title: "SchemaToCodeMapping"
```mermaid
classDiagram
    class reportSchema {
        +oneOf confirmed_branch
        +oneOf needs_validation_branch
        +oneOf rejected_branch
    }
    class validateFindingsCjs {
        +validateFindingsJson()
        +checkFingerprintSort()
        +verifyTraceOrder()
    }
    class TraceStep {
        +String kind
        +String file
        +Int line
        +String scope
    }

    validateFindingsCjs --> reportSchema : "readsSchema"
    reportSchema "1" --> "*" TraceStep : "definesTrace"
```
Sources: [skills/security-audit/report-schema.json:1-203]()

---

# Page: validate-findings.cjs

# validate-findings.cjs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/validate-findings.cjs](skills/security-audit/validate-findings.cjs)

</details>



The `validate-findings.cjs` utility is a zero-dependency Node.js interpreter and validator script that checks `findings.json` outputs against the `report-schema.json` specification [skills/security-audit/validate-findings.cjs:1-10](). It enforces both structural schema constraints and domain-specific semantic invariants before findings are promoted or consumed downstream.

Sources:
- [skills/security-audit/validate-findings.cjs:1-10]()

## CLI Usage and Safe File Ingestion

The validator is executed via the command line, accepting a path to a findings file [skills/security-audit/validate-findings.cjs:4-6](). Prior to parsing the JSON text, the utility enforces rigorous safety limits on file size and character encoding using strict byte buffers and `TextDecoder` settings [skills/security-audit/validate-findings.cjs:42-53]().

```bash
node validate-findings.cjs <path-to-findings.json>
```

The script defines strict limits in the `LIMITS` constant object [skills/security-audit/validate-findings.cjs:42-49]():
- `inputBytes`: 5 MB maximum input size [skills/security-audit/validate-findings.cjs:43]()
- `nestingDepth`: 64 levels maximum [skills/security-audit/validate-findings.cjs:44]()
- `arrayItems`: 1,000 items maximum per array [skills/security-audit/validate-findings.cjs:45]()
- `canonicalKeyBytes`: 1 MB key length limit [skills/security-audit/validate-findings.cjs:46Ref]()
- `validationErrors`: 100 error limit before aborting collection [skills/security-audit/validate-findings.cjs:48]()

Sources:
- [skills/security-audit/validate-findings.cjs:4-6]()
- [skills/security-audit/validate-findings.cjs:42-53]()

### Ingestion and Validation Pipeline

```mermaid
graph TD
    CLI["cliArguments"] -->|"process.argv[2]"| READ["fs.readFileSync"]
    READ --> DECODE["UTF8_DECODER.decode"]
    DECODE --> PARSE["JSON.parse"]
    PARSE --> LIMITS_CHECK["collectDataLimitErrors"]
    LIMITS_CHECK -->|Pass| SCHEMA_VAL["validate()"]
    SCHEMA_VAL --> SEMANTIC_VAL["semanticRulesCheck"]
    SEMANTIC_VAL -->|Zero Errors| EXIT_0["process.exit(0)"]
    SEMANTIC_VAL -->|Errors Found| EXIT_1["process.exit(1)"]
```

Sources:
- [skills/security-audit/validate-findings.cjs:42-53]()

## Supported JSON Schema Subset

Rather than depending on external libraries, `validate-findings.cjs` implements an internal interpreter for a specific subset of JSON Schema keywords defined in `SUPPORTED_KEYWORDS` [skills/security-audit/validate-findings.cjs:7-34]().

Supported validation keywords include:
- `$comment`, `description`, `const`, `enum` [skills/security-audit/validate-findings.cjs:18-22]()
- `type`, `properties`, `required`, `additionalProperties` [skills/security-audit/validate-findings.cjs:19-31]()
- `items`, `minItems`, `minimum`, `minLength`, `pattern` [skills/security-audit/validate-findings.cjs:23-30]()
- `oneOf`, `uniqueItems`, `visibleContent` [skills/security-audit/validate-findings.cjs:27-33]()

The validator uses `findDiscriminator` to locate `const` properties inside `oneOf` branches [skills/security-audit/validate-findings.cjs:62-70](). This allows precise error reporting when validating discriminated unions such as `confirmed` versus `rejected` findings.

Sources:
- [skills/security-audit/validate-findings.cjs:7-34]()
- [skills/security-audit/validate-findings.cjs:62-70]()

### Schema Interpreter Architecture

```mermaid
classDiagram
    class "validate-findings.cjs" {
        +SUPPORTED_KEYWORDS Set
        +LIMITS Object
        +findDiscriminator()
        +validate()
        +canonicalKey()
        +collectDataLimitErrors()
    }
    class "JsonStructureError" {
        +Error subclass
    }
    class "SafeInputError" {
        +Error subclass
    }
    
    "validate-findings.cjs" --> "JsonStructureError" : throws
    "validate-findings.cjs" --> "SafeInputError" : throws
```

Sources:
- [skills/security-audit/validate-findings.cjs:17-58]()

## Semantic Rules & Data Flow

After structural schema validation passes, the script applies semantic checks that cannot be easily expressed in standard JSON Schema [skills/security-audit/validate-findings.cjs:12-14]().

Key semantic checks include:
1. **Trace Ordering:** For findings with a `verdict` of `confirmed`, the `trace` array must start with an element where `kind: "entrypoint"` and terminate with an element where `kind: "sink"`.
2. **Fingerprint Sorting & Uniqueness:** Fingerprints must be deterministic and structurally sound.
3. **Verdict Field Bans:** Mutually exclusive fields associated with specific verdicts (e.g., rejection reasons on confirmed findings) are strictly forbidden.

Sources:
- [skills/security-audit/validate-findings.cjs:12-14]()

## Exports and CLI Entrypoint

The script functions both as a standalone executable CLI script and as an exported module providing validation helpers for test suites and parent-side orchestration [skills/security-audit/validate-findings.cjs:1-10]().

Sources:
- [skills/security-audit/validate-findings.cjs:1-10]()

---

# Page: validate-coverage-ledger.cjs

# validate-coverage-ledger.cjs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/validate-coverage-ledger.cjs](skills/security-audit/validate-coverage-ledger.cjs)

</details>



## Purpose and Scope

`validate-coverage-ledger.cjs` is a zero-dependency Node.js CLI script and module designed to validate `coverage-ledger.json` files produced during security-audit runs [skills/security-audit/validate-coverage-ledger.cjs:1-11](). It enforces strict structural limits, preflight scanning rules, canonical coverage ID formats, unit and attempt state invariants, safe file path constraints, and diagnostic error sanitization before any ledger is ingested by downstream processes or parent agents.

Sources: [skills/security-audit/validate-coverage-ledger.cjs:1-11]()

---

## 1. Conservative Bounds and Configuration Limits

The ledger validator establishes strict resource boundaries via the frozen `LIMITS` object to prevent denial-of-service or memory exhaustion attacks when processing untrusted JSON ledgers [skills/security-audit/validate-coverage-ledger.cjs:12-21]().

```javascript
const LIMITS = Object.freeze({
  inputBytes: 5 * 1024 * 1024,
  units: 10000,
  collectionItems: 1000,
  objectFields: 1000,
  nestingDepth: 64,
  preflightValues: 500000,
  validationErrors: 100,
});
```
*(Source: [skills/security-audit/validate-coverage-ledger.cjs:13-21]())*

- `inputBytes`: Restricts input file size to a maximum of 5MB.
- `units`: Limits top-level coverage units in the ledger array to 10,000.
- `collectionItems`: Caps collection items (e.g., lists within objects) at 1,000.
- `objectFields`: Restricts object keys per object to 1,000.
- `nestingDepth`: Restricts JSON nesting depth to 64 levels.
- `preflightValues`: Limits total parsed primitive values to 500,000.
- `validationErrors`: Collects up to 100 validation errors before aborting reporting.

Sources: [skills/security-audit/validate-coverage-ledger.cjs:12-21]()

---

## 2. Preflight Scanning & Structural Invalidation

Before running full JSON parsing or semantic validation, `preflightJsonText` performs a lightweight token-stream scan over raw input bytes [skills/security-audit/validate-coverage-ledger.cjs:141-213](). This catches malformed structures, depth overflow, and value count explosions early.

```mermaid
graph TD
  A["RawInputBytes"] --> B["preflightJsonText"]
  B --> C{"CheckInputSize"}
  C -->|Exceeds 5MB| D["JsonStructureError"]
  C -->|Valid| E["StreamTokens"]
  E --> F{"CheckLimits"}
  F -->|NestingDepth > 64| D
  F -->|TotalValues > 500000| D
  F -->|ObjectFields > 1000| D
  F -->|Valid Structure| G["JSON.parse"]
```
*Diagram: Preflight Scanning Data Flow to Code Entities*

Sources: [skills/security-audit/validate-coverage-ledger.cjs:12-21](), [skills/security-audit/validate-coverage-ledger.cjs:141-213]()

---

## 3. Canonical Coverage IDs and Required Fields

Every coverage unit in the ledger must contain a mandatory set of fields defined in `REQUIRED_FIELDS` [skills/security-audit/validate-coverage-ledger.cjs:26-46](). The validation engine checks that keys such as `coverage_id`, `canonical_refs`, `surface`, `boundary`, `subsystem`, and `attack_class` conform to expected types and patterns.

The reference fields (`surface`, `boundary`, `subsystem`, `attack_class`) form the components of the canonical coverage ID [skills/security-audit/validate-coverage-ledger.cjs:26-47]().

```mermaid
graph LR
  A["coverage_id"] --> B["canonical_refs"]
  B --> C["surface"]
  B --> D["boundary"]
  B --> E["subsystem"]
  B --> F["attack_class"]
  C --> G["REQUIRED_FIELDS"]
  D --> G
  E --> G
  F --> G
```
*Diagram: Canonical Coverage Reference Structure*

Sources: [skills/security-audit/validate-coverage-ledger.cjs:26-47]()

---

## 4. Unit and Attempt Invariants

Coverage units track historical progression through `attempts`, `wave`, `status`, and `prior_status` [skills/security-audit/validate-coverage-ledger.cjs:37-68](). 

- `STATUSES`: Set of permitted unit statuses including `planned`, `not_applicable`, `out_of_scope`, `in_progress`, `covered`, `candidate`, `blocked`, and `deferred` [skills/security-audit/validate-coverage-ledger.cjs:48-57]().
- `ATTEMPT_STATUSES`: Restricted set for individual execution attempts (`covered`, `candidate`, `blocked`) [skills/security-audit/validate-coverage-ledger.cjs:58]().
- `ATTEMPT_FIELDS`: Required fields for each entry in the `attempts` array, including `wave`, `status`, `agent_id`, `reviewed_paths`, `local_checks`, `result_fingerprints`, `unresolved`, and `reassignment_reason` [skills/security-audit/validate-coverage-ledger.cjs:59-68]().
- `PRIOR_STATUSES`: Validates prior state transitions such as `new`, `prior_confirmed_same_source`, `prior_needs_validation`, and `prior_rejected_claim_changed` [skills/security-audit/validate-coverage-ledger.cjs:69-81]().

Sources: [skills/security-audit/validate-coverage-ledger.cjs:37-81]()

---

## 5. Safe Path and Agent-ID Checks

Validators enforce strict formatting and security checks on agent identifiers and reviewed file paths to prevent directory traversal and injection attacks.

- `AGENT_ID_PATTERN`: Regex `/^[a-z0-9][a-z0-9_-]{0,63}$/` enforces lowercase alphanumeric agent IDs with hyphens/underscores [skills/security-audit/validate-coverage-ledger.cjs:83]().
- `WINDOWS_RESERVED_AGENT_ID`: Blocks reserved Windows device names (e.g., `con`, `prn`, `aux`, `nul`, `com1-9`, `lpt1-9`) [skills/security-audit/validate-coverage-ledger.cjs:84]().
- Path validation checks against control characters (`PATH_FORBIDDEN_CHARACTER`) and reserved Windows path components (`WINDOWS_RESERVED_COMPONENT`) [skills/security-audit/validate-coverage-ledger.cjs:86-87]().

Sources: [skills/security-audit/validate-coverage-ledger.cjs:82-87]()

---

## 6. Error Sanitization and Diagnostic Output

To prevent malformed or malicious ledger contents from polluting logs or terminal outputs with control characters, errors are sanitized through `escapeUnsafeDiagnosticCharacters` and `safeQuote` [skills/security-audit/validate-coverage-ledger.cjs:97-121]().

```mermaid
graph TD
  A["ValidationError"] --> B["createErrorList"]
  B --> C["escapeUnsafeDiagnosticCharacters"]
  C --> D["safeQuote"]
  D --> E["SanitizedOutputMessage"]
```
*Diagram: Error Sanitization Pipeline*

- `escapeUnsafeDiagnosticCharacters`: Replaces control characters, zero-width spaces, and surrogate characters with explicit unicode escape sequences [skills/security-audit/validate-coverage-ledger.cjs:97-104]().
- `safeQuote`: Clips excessively long strings to `MAX_DIAGNOSTIC_STRING_LENGTH` (256 characters) before JSON serialization [skills/security-audit/validate-coverage-ledger.cjs:106-121]().
- `createErrorList`: Factory function returning an error accumulator array capped at `LIMITS.validationErrors` (100 errors) [skills/security-audit/validate-coverage-ledger.cjs:123-135]().

Sources: [skills/security-audit/validate-coverage-ledger.cjs:97-135]()

---

# Page: Validator Test Suites

# Validator Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/validate-coverage-ledger.test.cjs](skills/security-audit/validate-coverage-ledger.test.cjs)
- [skills/security-audit/validate-findings.test.cjs](skills/security-audit/validate-findings.test.cjs)

</details>



This page details the implementation, architecture, and execution mechanics of the validator test suites: `validate-findings.test.cjs` and `validate-coverage-ledger.test.cjs`. These test suites exercise the zero-dependency Node.js validators that enforce the structural, semantic, and security contracts of `findings.json` and `coverage-ledger.json`.

---

## 1. Test Suite Architecture & Execution Model

Both test suites are built using Node.js native testing modules (`node:test` and `node:assert/strict`) and make heavy use of synchronous child process spawning (`node:child_process.spawnSync`) to validate both programmatic module exports and Command Line Interface (CLI) error handling.

The test suites verify that the validators correctly reject malformed structures, enforce cardinality limits against denial-of-service vectors, and sanitize untrusted inputs before schema parsing.

```mermaid
graph TD
    subgraph "Test Suite Architecture"
        A["node:test"] -->|Executes| B["validate-findings.test.cjs"]
        A -->|Executes| C["validate-coverage-ledger.test.cjs"]
        B -->|Requires| D["validate-findings.cjs"]
        C -->|Requires| E["validate-coverage-ledger.cjs"]
        D -->|Validates Against| F["report-schema.json"]
        B -->|Spawns CLI| G["spawnSync(validatorPath, findingsPath)"]
        C -->|Spawns CLI| H["spawnSync(validatorPath, ledgerPath)"]
    end
```

Sources: [skills/security-audit/validate-coverage-ledger.test.cjs:1-17](), [skills/security-audit/validate-findings.test.cjs:1-15]()

---

## 2. `validate-coverage-ledger.test.cjs` Internals

`validate-coverage-ledger.test.cjs` exercises `skills/security-audit/validate-coverage-ledger.cjs` across complete units, edge cases, hostile inputs, and preflight constraints.

### Fixture Generation and Unit Factory
The test suite defines helper functions like `unit()`, `sourceCheck()`, `localCheck()`, and `archivedAttempt()` to construct valid coverage unit objects [skills/security-audit/validate-coverage-ledger.test.cjs:25-127](). 

- `unit(overrides)` constructs a standard coverage unit containing canonical references (`canonical_refs`), surface descriptions, boundaries, subsystems, and attempt arrays [skills/security-audit/validate-coverage-ledger.test.cjs:25-54]().
- `runCli(contents, options)` writes ledger contents to a temporary directory created via `fs.mkdtempSync` and invokes the validator CLI via `spawnSync` [skills/security-audit/validate-coverage-ledger.test.cjs:60-73]().

### Preflight Text Scanning and Cardinality Limits
The tests verify that `preflightJsonText` successfully ignores structural characters and escape sequences inside string literals while enforcing strict cardinality boundaries [skills/security-audit/validate-coverage-ledger.test.cjs:152-192](). Specifically, tests assert that:
- Nesting depth limits (`LIMITS.nestingDepth`) throw errors when exceeded [skills/security-audit/validate-coverage-ledger.test.cjs:169-175]().
- Top-level unit limits (`LIMITS.units`) cap execution at 10,000 units [skills/security-audit/validate-coverage-ledger.test.cjs:177-178]().
- Collection item limits (`LIMITS.collectionItems`) and object field limits (`LIMITS.objectFields`) prevent resource exhaustion [skills/security-audit/validate-coverage-ledger.test.cjs:180-187]().

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
        NL1["Coverage Unit Factory"] -->|Invokes| C1["unit(overrides)"]
        NL2["CLI Execution Helper"] -->|Spawns| C2["runCli(contents, options)"]
        NL3["Preflight Text Guard"] -->|Calls| C3["preflightJsonText(contents)"]
        NL4["Cardinality Limits"] -->|Enforces| C4["LIMITS.nestingDepth / LIMITS.units"]
        C1 --> C5["canonicalCoverageId(canonicalRefs)"]
        C3 --> C6["validateDocument(value)"]
    end
```

Sources: [skills/security-audit/validate-coverage-ledger.test.cjs:25-193]()

---

## 3. `validate-findings.test.cjs` Internals

`validate-findings.test.cjs` exercises `skills/security-audit/validate-findings.cjs` and validates the `report-schema.json` contract [skills/security-audit/validate-findings.test.cjs:1-176]().

### Verdict Branches and Schema Compliance
The test suite ensures that `report-schema.json` is structured as a top-level array with exactly three `oneOf` branches corresponding to the core verdicts: `confirmed`, `needs_validation`, and `rejected` [skills/security-audit/validate-findings.test.cjs:151-162]().

- `confirmed()` generates a fully populated finding object adhering to the `confirmed` schema branch [skills/security-audit/validate-findings.test.cjs:40-65]().
- `needsValidation()` generates an unverified hypothesis object adhering to the `needs_validation` branch [skills/security-audit/validate-findings.test.cjs:67-82]().
- `rejected()` generates a refuted candidate object adhering to the `rejected` branch [skills/security-audit/validate-findings.test.cjs:84-95]().
- `producerShapedFindings()` constructs a comprehensive array combining all three verdict types with complex payloads, conditions, and code changes to ensure the validator accepts realistic producer outputs [skills/security-audit/validate-findings.test.cjs:127-143]().

```mermaid
graph TD
    subgraph "Findings Test Verification Flow"
        F1["confirmed()"] -->|Validates against| S["report-schema.json oneOf[0]"]
        F2["needsValidation()"] -->|Validates against| S1["report-schema.json oneOf[1]"]
        F3["rejected()"] -->|Validates against| S2["report-schema.json oneOf[2]"]
        S --> V["errorsFor(value)"]
        S1 --> V
        S2 --> V
        V -->|Calls| RC["collectSchemaErrors(value, schema)"]
    end
```

Sources: [skills/security-audit/validate-findings.test.cjs:40-162]()

---

## 4. Running the Validator Test Suites

Both test suites can be executed directly using Node.js test runner integration or package scripts. They check for safe input open capabilities (`HAS_SAFE_INPUT_OPEN`) using OS-level constants (`fs.constants.O_NOFOLLOW` and `fs.constants.O_NONBLOCK`) to ensure secure file ingestion during CLI spawning [skills/security-audit/validate-coverage-ledger.test.cjs:18-24](), [skills/security-audit/validate-findings.test.cjs:18-21]().

### Terminal Control and Security Assertions
The test suites include explicit checks (`assertNoInjectedControlBytes`) to ensure that error messages and CLI outputs do not leak raw terminal control bytes or ANSI escape sequences when processing hostile or malformed payloads [skills/security-audit/validate-coverage-ledger.test.cjs:79-92](), [skills/security-audit/validate-findings.test.cjs:22-30]() [skills/security-audit/validate-findings.test.cjs:120-125]().

Sources: [skills/security-audit/validate-coverage-ledger.test.cjs:18-92](), [skills/security-audit/validate-findings.test.cjs:18-30]()

---

# Page: Agent Roles & Output Artifacts

# Agent Roles & Output Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/security-audit/SKILL.md](skills/security-audit/SKILL.md)

</details>



This page provides a high-level overview of the multi-agent orchestration model and the durable output artifacts produced during a security audit run. The skill decomposes the audit workflow into distinct agent roles (`parent`, `research`, and `general`) operating within strict write-isolation boundaries, and generates structured machine-readable and human-readable artifacts that track progress and findings [skills/security-audit/SKILL.md:21-30]().

For deep technical specifications, refer to the child pages:
- [Agent Types and Independence Boundaries](#5.1)
- [Multi-Run Coverage Strategy](#5.2)
- [Output Artifacts Reference](#5.3)

## Agent Specialization & Independence Boundaries

The security audit framework relies on an agent-neutral multi-agent model orchestrated by a `parent` coordinator [skills/security-audit/SKILL.md:21-30](). Work is delegated to specialized sub-agents: `research` agents for focused source exploration and factual verification, and `general` agents (hunters) for broad investigation and bounded local execution [skills/security-audit/SKILL.md:23-28](). To prevent cross-contamination and ensure adversarial integrity, every agent operates within a dedicated scratch directory (`scratch/`), and validation roles are strictly segregated from discovery roles [skills/security-audit/SKILL.md:66-76]().

For details on agent types, scratch/artifacts roots, and why validators must never be hunters, see [Agent Types and Independence Boundaries](#5.1).

### Multi-Agent Orchestration Diagram
```mermaid
graph TD
    Parent["ParentOrchestrator"] -->|"Delegates Recon"| ResearchAgent["ResearchAgent"]
    Parent -->|"Delegates Hunting"| GeneralAgent["GeneralAgent"]
    GeneralAgent -->|"Spawns Sub-Agent"| SubResearch["SubResearchAgent"]
    GeneralAgent -->|"Produces Findings"| Validation["IndependentVerifier"]
```
**Sources:** [skills/security-audit/SKILL.md:21-30]()

## Multi-Run Coverage Strategy

Because a single audit run is bounded by context window limits and time constraints, the skill supports additive multi-run executions [README.md:22-23](). Subsequent runs consume prior ledgers (`coverage-ledger.json`) and findings (`findings.json`) to skip fully covered units, revalidate changed source files, and resolve stale leads or conflicting verdicts [README.md:22-23]().

For details on how prior runs steer subsequent execution, see [Multi-Run Coverage Strategy](#5.2).

## Output Artifacts Reference

Each audit run produces a standardized suite of markdown and JSON artifacts that record system architecture, code coverage, validated vulnerabilities, and final summaries [README.md:10-16](). These include `architecture.md`, `coverage-ledger.json`, `findings.json`, `REPORT.md`, `FINDINGS-DETAIL.md`, `NEEDS-VALIDATION.md`, and `run-metadata.json` [README.md:10-16](), [skills/security-audit/SKILL.md:58-64](). Parent-side code handles promotion from sandbox scratch to durable artifacts under strict size and path constraints [skills/security-audit/SKILL.md:40-41](), [skills/security-audit/SKILL.md:68-76]().

For details on the exact schema requirements and relationships between these files, see [Output Artifacts Reference](#5.3).

### Agent Roles to Code Entities Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ParentConcept["Parent Coordination"]
        ResearchConcept["Factual Exploration"]
        HunterConcept["Vulnerability Hunting"]
    end

    subgraph "CodeEntitySpace"
        SkillFile["SKILL.md"]
        ReconFile["RECONNAISSANCE.md"]
        HuntingFile["HUNTING.md"]
        LedgerFile["coverage-ledger.json"]
    end

    ParentConcept -->|"Governed by"| SkillFile
    ResearchConcept -->|"Guided by"| ReconFile
    HunterConcept -->|"Orchestrated by"| HuntingFile
    HunterConcept -->|"Updates"| LedgerFile
```
**Sources:** [README.md:28-30](), [skills/security-audit/SKILL.md:21-30]()

---
**Child Pages:**
- [Agent Types and Independence Boundaries](#5.1)
- [Multi-Run Coverage Strategy](#5.2)
- [Output Artifacts Reference](#5.3)

---

# Page: Agent Types and Independence Boundaries

# Agent Types and Independence Boundaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/HUNTING.md](skills/security-audit/HUNTING.md)
- [skills/security-audit/SKILL.md](skills/security-audit/SKILL.md)

</details>



## Purpose and Scope
This page details the multi-agent architecture of the security-audit skill, covering the operational distinction between `research` and `general` agents, parent-owned state management, per-agent isolated scratch and artifact roots, the secure promotion protocol, and the architectural requirement that candidate validators must remain strictly independent from vulnerability hunters.

Sources: `skills/security-audit/SKILL.md:21-76](), `skills/security-audit/HUNTING.md:5-10`()

## Agent Types: Research vs. General Agents
The skill uses an agent-neutral multi-agent model where different roles are assigned to specialized agents to balance broad exploration with deep factual verification [SKILL.md:21-29]().

### Research Agents
`research` agents are delegated agents optimized for focused codebase exploration and factual verification [SKILL.md:25-25](). 
* **Role**: Act as exploratory units to verify specific parser behaviors, data flows, or dependency attributes when a hunter encounters complex logic [HUNTING.md:5-5]().
* **State**: Stateless regarding retained artifacts; they return their findings directly to the orchestrator or calling agent via the Task tool [SKILL.md:33-33]().
* **Execution**: Run with restricted read-only access to target source and write strictly within their assigned scratch path [SKILL.md:33-40]().

### General Agents
`general` agents act as the broad investigators and vulnerability hunters of the pipeline [SKILL.md:26-26]().
* **Role**: Take assigned coverage units from `coverage-ledger.json`, apply attack classes from `ATTACK-CLASSES.md`, and trace vulnerabilities across system boundaries [HUNTING.md:5-10]().
* **Delegation**: Can spawn sub-agents (specifically `research` agents via the platform's Task tool) to handle deep-dives without exhausting their context window [SKILL.md:24-27]().
* **Output**: Return structured JSON results containing confirmed findings or validation needs, but never write directly to shared ledger files or retained artifacts [SKILL.md:66-67]().

| Feature | Research Agent (`subagent_type: research`) | General Agent (`subagent_type: general`) |
| :--- | :--- | :--- |
| **Primary Goal** | Deep-dive exploration & factual verification | Broad vulnerability hunting & orchestration |
| **Can Spawn Sub-agents?** | No | Yes (delegates to `research` agents) |
| **Context Scope** | Narrow, focused subsystem inquiry | Broad, architectural attack-surface review |
| **Typical Phase** | Phase 1 (Recon) & Phase 6 (Verification) | Phase 2 (Coverage-Led Hunting) |

Sources: `skills/security-audit/SKILL.md:21-29](), `skills/security-audit/HUNTING.md:5-10`()

## Parent-Owned State and Write Isolation
The orchestrator (the parent agent) coordinates the audit run and maintains exclusive authority over shared run state and retained artifacts [SKILL.md:23-23](). 

### Shared State Files
To prevent race conditions, corruption, or bias, only the parent agent creates and modifies shared run files:
* `run-metadata.json` [SKILL.md:58-58]()
* `architecture.md` [SKILL.md:59-59]()
* `coverage-ledger.json` [SKILL.md:60-60]()
* `findings.json` [SKILL.md:61-61]()
* `REPORT.md`, `FINDINGS-DETAIL.md`, `NEEDS-VALIDATION.md` [SKILL.md:62-64]()

Sub-agents (hunters and verifiers) are strictly prohibited from modifying shared files, target source code, retained artifacts, or other agents' directories [SKILL.md:66-67]().

Sources: `skills/security-audit/SKILL.md:23-23](), `skills/security-audit/SKILL.md:56-67`()

## Per-Agent Scratch and Artifacts Roots
Each hunter or verifier operates inside a unique isolated root directory assigned under the output directory [SKILL.md:66-66]().

### Directory Structure & Isolation
* **Path Pattern**: `<output-dir>/agents/<agent-id>/`, where canonical agent IDs match `^[a-z0-9][a-z0-9_-]{0,63}$` and avoid reserved Windows device names [SKILL.md:66-66]().
* **Scratch Space**: Separate `scratch/` directory where the agent and target-controlled test processes are permitted to write [SKILL.md:66-67]().
* **Artifacts Root**: Retained `artifacts/` is parent-owned, never exposed to the sandboxed execution environment, and writable exclusively by trusted parent-side code during artifact promotion [SKILL.md:66-68]().

### Parent-Side Artifact Promotion Procedure
Before execution, the parent opens trusted non-inheritable directory descriptors for the agent's scratch and artifacts roots, recording byte limits and expected file allowlists [SKILL.md:68-68](). Once the sandbox terminates, trusted parent code promotes allowlisted files through strict validation steps:
1. Validate relative path integrity (rejecting absolute paths, empty components, `..`, or symlinks) [SKILL.md:69-70]().
2. Walk parent components from the retained scratch-root descriptor using no-follow directory-relative operations [SKILL.md:71-71]().
3. Open the leaf file non-blocking and verify via `fstat` that it is a regular file with link count equal to one and within size limits [SKILL.md:72-74]().
4. Copy the verified contents to the destination directory walked securely from the artifacts-root descriptor [SKILL.md:75-76]().

Sources: `skills/security-audit/SKILL.md:66-76]()`

## Why Validators Must Never Be Hunters
Phase 3 mandates fresh independent verifiers to review vulnerability candidates with a disprove-first mindset. Validators must never act as hunters for the same candidate due to key architectural constraints:
* **Confirmation Bias Mitigation**: A hunter naturally seeks to prove their hypothesis and establish a defect; a validator must operate with a fresh perspective to rigorously attempt disproof.
* **Independence Boundary**: Allowing a hunter to validate its own findings would invalidate the adversarial verification gate required before writing to `findings.json`.
* **Segregation of Duties**: Hunters focus on broad invariant hunting and code tracing under time and scope constraints, whereas validators focus on strict sandboxed reproduction, boundary enforcement checks, and verdict finalization (`confirmed` vs `needs_validation` vs `rejected`).

Sources: `skills/security-audit/SKILL.md:21-29](), `skills/security-audit/HUNTING.md:5-10`()`

## Architectural Mapping: Natural Language to Code Entities

The following diagrams map conceptual multi-agent roles and workflow concepts to concrete code entities and functions within the codebase.

### Diagram: Agent Delegation and State Flow
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        [OrchestrationStrategy] --> |"Coordinates"| PARENT["parent_coordinator"]
        PARENT --> |"Spawns"| GA["general_agent_hunter"]
        GA --> |"Delegates_Deep_Dive"| RA["research_agent"]
    end

    subgraph "Code_Entity_Space"
        PARENT --> |"Updates"| LEDGER["coverage-ledger.json"]
        GA --> |"Writes_Scratch"| SCR["agents/<agent-id>/scratch/"]
        RA --> |"Explores_Source"| SRC["target_repository_files"]
        PARENT --> |"Promotes_Artifacts"| ART["agents/<agent-id>/artifacts/"]
        PARENT --> |"Validates"| VLD["validate-findings.cjs"]
    end

    GA -.-> |"Returns_JSON"| PARENT
    VLD --> |"Writes"| FIN["findings.json"]
```
Sources: `skills/security-audit/SKILL.md:54-76](), `skills/security-audit/HUNTING.md:5-10`()

### Diagram: Sandbox and Promotion Boundary
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        [ExecutionSafety] --> |"Enforces_Isolation"| SANDBOX["os_enforced_sandbox"]
        [AdversarialValidation] --> |"Separates_Roles"| VALIDATOR["independent_verifier"]
    end

    subgraph "Code_Entity_Space"
        SANDBOX --> |"Restricts_Process"| PROC["target_controlled_process"]
        PROC --> |"Writes_Only"| SCR["scratch_directory"]
        SCR --> |"Secure_Promotion"| PROMO["parent_side_promotion_logic"]
        PROMO --> |"Populates"| ARTIFACTS["retained_artifacts"]
        VALIDATOR --> |"Consumes"| FIN["findings.json"]
    end

    PROC -.-> |"Terminates"| PROMO
```
Sources: `skills/security-audit/SKILL.md:31-76](), `skills/security-audit/HUNTING.md:71-87`()

---

# Page: Multi-Run Coverage Strategy

# Multi-Run Coverage Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/security-audit/RECONNAISSANCE.md](skills/security-audit/RECONNAISSANCE.md)

</details>



The security audit skill operates as an iterative discovery engine. Because a single multi-agent execution pass cannot explore every code path, trust boundary, or state permutation, the system treats multiple runs against the same repository as additive [README.md:22-22](). Empirical testing indicates that a single audit run uncovers approximately 50% of the vulnerabilities found across repeated cumulative runs [README.md:98-98](). 

This page details the implementation of multi-run execution: how prior ledgers (`coverage-ledger.json`) and finding records (`findings.json`) steer subsequent runs, how the workflow skips fully covered units, handles changed source files, and resolves stale leads or conflicting verdicts [README.md:22-22]().

Sources: [README.md:22-22](), [README.md:98-98]()

## Core Rationale and State Ingestion

Before selecting work or launching reconnaissance agents, the parent orchestrator inspects prior run directories. It reads every available historical `coverage-ledger.json` and `findings.json` associated with the target repository [skills/security-audit/RECONNAISSANCE.md:61-61](). 

Instead of treating prior runs as point-in-time snapshots that must be re-run from scratch, the system performs a differential mapping against the current codebase state [skills/security-audit/RECONNAISSANCE.md:63-63]().

### Natural Language to Code Entity Bridge: Prior-Run Ingestion

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_READ[""Review Prior Findings""]
        NL_DIFF[""Compare Code State""]
    end

    subgraph "Code Entity Space"
        subgroups[""filesystem""]
        FL_FINDINGS[""findings.json""]
        FL_LEDGER[""coverage-ledger.json""]
        RC_MODULE[""skills/security-audit/RECONNAISSANCE.md""]
        ARCH_OUT[""architecture.md""]
    end

    NL_READ --> FL_FINDINGS
    NL_READ --> FL_LEDGER
    FL_FINDINGS --> RC_MODULE
    FL_LEDGER --> RC_MODULE
    NL_DIFF --> RC_MODULE
    RC_MODULE --> ARCH_OUT
```
Sources: [README.md:22-22](), [skills/security-audit/RECONNAISSANCE.md:59-71]()

## Prior-Run Ledger & Findings Integration Rules

The orchestrator evaluates historical records during Phase 1 reconnaissance and structures the current run's coverage units accordingly [skills/security-audit/RECONNAISSANCE.md:61-69](). 

### 1. Unchanged Confirmed Records (`prior_confirmed_same_source`)
When a prior record's relevant source lines, security controls, conditions, and source-derived identity remain identical to the current code, the record is carried forward into the current candidate set under the same fingerprint [skills/security-audit/RECONNAISSANCE.md:64-64](). 
* The unit is linked in the new ledger as a planned unit with `prior_status: "prior_confirmed_same_source"` [skills/security-audit/RECONNAISSANCE.md:64-64]().
* The root cause is placed on the hunter exclusion list to prevent redundant exploration [skills/security-audit/RECONNAISSANCE.md:64-64]().
* The Phase 3 verifier assigned to re-verify the carried record acts as the unit's assignment owner; its source re-check serves as the unit's first check, transitioning the unit to `candidate` state with the carried fingerprint [skills/security-audit/RECONNAISSANCE.md:64-64]().

### 2. Changed Source Revalidation (`prior_confirmed_changed_source`)
If any relevant source context, control implementation, or environment condition has changed since the prior run, the system constructs a current planned `prior_confirmed_changed_source` revalidation unit [skills/security-audit/RECONNAISSANCE.md:65-65](). 
* The root cause is *not* excluded from hunting [skills/security-audit/RECONNAISSANCE.md:65-65]().
* The system does not assume the prior verdict remains valid, forcing hunters and verifiers to evaluate the updated implementation [skills/security-audit/RECONNAISSANCE.md:65-65]().

### 3. Unresolved and Blocked Units
Prior states such as `needs_validation`, `deferred`, `blocked`, `out_of_scope`, and changed-source units are treated as high-priority input items rather than deduplication keys [skills/security-audit/RECONNAISSANCE.md:66-66]().
* A still-blocked prior `needs_validation` record with an matching fingerprint is carried forward only when the current source continues to support its trace [skills/security-audit/RECONNAISSANCE.md:67-67]().
* These units are linked with `prior_status: "prior_needs_validation"`, retaining their exact unresolved blockers for subsequent verification [skills/security-audit/RECONNAISSANCE.md:67-67]().

### 4. Rejected Records and Stale Claims
Prior `rejected` records are treated as stale claims unless current source evidence alters the previously failed trace or addresses the missing condition [skills/security-audit/RECONNAISSANCE.md:68-68](). An unchanged rejection suppresses only that specific historical claim, rather than blocking broader review of the enclosing coverage unit [skills/security-audit/RECONNAISSANCE.md:68-68](). Missing or incompatible ledgers are recorded explicitly rather than being assumed empty [skills/security-audit/RECONNAISSANCE.md:69-69]().

Sources: [skills/security-audit/RECONNAISSANCE.md:59-70]()

## State Transition and Steering Flow

The multi-run workflow transitions historical artifacts into active execution parameters through structured synthesis into `architecture.md` and `coverage-ledger.json`.

### Natural Language to Code Entity Bridge: Multi-Run Steering Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_TARGET[""Target Coverage Gaps""]
        NL_REVALIDATE[""Revalidate Changed Code""]
    end

    subgraph "Code Entity Space"
        HIST_FINDINGS[""findings.json (Prior)""]
        HIST_LEDGER[""coverage-ledger.json (Prior)""]
        PARENT_ORCH[""RECONNAISSANCE.md""]
        CURR_ARCH[""architecture.md""]
        CURR_LEDGER[""coverage-ledger.json (Current)""]
        HUNT_PHASE[""HUNTING.md""]
    end

    HIST_FINDINGS --> PARENT_ORCH
    HIST_LEDGER --> PARENT_ORCH
    PARENT_ORCH -- "Builds Unit Matrix" --> CURR_LEDGER
    PARENT_ORCH -- "Synthesizes Context" --> CURR_ARCH
    NL_TARGET --> CURR_LEDGER
    NL_REVALIDATE --> CURR_LEDGER
    CURR_ARCH -- "Injected Into Prompt" --> HUNT_PHASE
    CURR_LEDGER -- "Assigns Units" --> HUNT_PHASE
```
Sources: [README.md:22-22](), [skills/security-audit/RECONNAISSANCE.md:59-73]()

## Implementation in Phase 2 Orchestration

Once the parent orchestrator ingests prior ledgers and updates the current `coverage-ledger.json` and `architecture.md`, the data drives Phase 2 hunting behavior [README.md:11-12](), [skills/security-audit/RECONNAISSANCE.md:73-75]().

1. **Prompt Injection**: The synthesized `architecture.md` file (capped at approximately 1,000 words) is injected into the prompt context of every Phase 2 hunter and critic agent [skills/security-audit/RECONNAISSANCE.md:75-75](). This ensures agents are immediately aware of prior findings, known edge cases, and areas requiring revalidation.
2. **Ledger Unit Allocation**: Hunters receive discrete coverage units from `coverage-ledger.json`. Units marked as covered with unchanged source are skipped; units marked as `prior_confirmed_changed_source` or `prior_needs_validation` are prioritized for deep inspection.
3. **Conflict Resolution**: When conflicting verdicts appear across historical runs (e.g., a candidate rejected in Run 1 but confirmed under modified conditions in Run 2), the current run assigns a fresh verifier to execute sandboxed reproduction and break the tie [README.md:13-13](), [README.md:22-22]().

Sources: [README.md:11-22](), [README.md:98-98](), [skills/security-audit/RECONNAISSANCE.md:59-75]()

---

# Page: Output Artifacts Reference

# Output Artifacts Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/RECONNAISSANCE.md](skills/security-audit/RECONNAISSANCE.md)
- [skills/security-audit/VALIDATION-AND-REPORTING.md](skills/security-audit/VALIDATION-AND-REPORTING.md)

</details>



## Purpose and Scope

This page provides a technical reference for the complete suite of artifacts produced during a security audit run. Every audit cycle generates a standardized directory layout containing architectural maps, machine-readable coverage ledgers, structured findings, human-readable executive/technical reports, and execution metadata. These files serve as the persistent state connecting the multi-agent pipeline phases—from reconnaissance and hunting to independent validation and final reporting [skills/security-audit/RECONNAISSANCE.md:5-8](), [skills/security-audit/VALIDATION-AND-REPORTING.md:3-89]().

Sources: [skills/security-audit/RECONNAISSANCE.md:5-8](), [skills/security-audit/VALIDATION-AND-REPORTING.md:3-89]()

---

## Artifact Suite Overview & Directory Layout

The audit skill writes all outputs to a deterministic output directory structure (defaulting to `~/security-audit-skill/<repo-name>/run-<N>`), ensuring additive multi-run behavior and run isolation.

### Core Artifacts Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["architecture.md"] -->|Context| B["Hunter Waves"]
        C["REPORT.md"] -->|Executive Summary| D["Security Stakeholders"]
        E["FINDINGS-DETAIL.md"] -->|Technical Traces| F["Developers"]
        G["NEEDS-VALIDATION.md"] -->|Blockers & Plans| H["Security Reviewers"]
    end

    subgraph "CodeEntitySpace"
        I["coverage-ledger.json"] -->|Tracks Units| J["validate-coverage-ledger.cjs"]
        K["findings.json"] -->|Validated Schema| L["validate-findings.cjs"]
        M["run-metadata.json"] -->|Execution Metrics| N["Parent Controller"]
    end

    A -.-> I
    I -.-> K
    K -.-> C
    K -.-> E
```
Sources: [skills/security-audit/RECONNAISSANCE.md:61-72](), [skills/security-audit/VALIDATION-AND-REPORTING.md:53-90]()

---

## architecture.md

The `architecture.md` file is synthesized during Phase 1 (Reconnaissance) by parallel `research` agents and finalized by the parent controller [skills/security-audit/RECONNAISSANCE.md:7-9](), [skills/security-audit/RECONNAISSANCE.md:73-75](). It has a strict length cap of approximately 1,000 words and provides foundational context injected into subsequent hunter and verifier prompts [skills/security-audit/RECONNAISSANCE.md:73-75]().

### Content Requirements
1. **Product, Principals, and Authority**: Identifies users, operators, trust-sensitive actions, and security boundaries [skills/security-audit/RECONNAISSANCE.md:76-77]().
2. **Comparable-Software Baseline**: When source-grounded, documents comparable software baselines and accepted security trade-offs to calibrate severity without dismissing demonstrated defects [skills/security-audit/RECONNAISSANCE.md:78-79]().
3. **Tech Stack and Build Limits**: Records languages, frameworks, offline build/test limits, and execution boundaries [skills/security-audit/RECONNAISSANCE.md:79-80]().

Sources: [skills/security-audit/RECONNAISSANCE.md:7-9](), [skills/security-audit/RECONNAISSANCE.md:73-80]()

---

## coverage-ledger.json

The `coverage-ledger.json` artifact tracks the progress, status, and verification state of every coverage unit across the audit lifecycle.

### State Transitions and Data Flow

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        A["planned"] -->|Hunter Execution| B["candidate"]
        B -->|Independent Verifier| C["confirmed"]
        B -->|Independent Verifier| D["rejected"]
        A -->|Unresolved Blockers| E["needs_validation"]
        A -->|Budget Exhaustion| F["deferred"]
    end
```
Sources: [skills/security-audit/RECONNAISSance.md:61-70](), [skills/security-audit/VALIDATION-AND-REPORTING.md:5-89]()

- **Coverage Units**: Mapped to canonical coverage IDs representing entrypoints, sinks, or component boundaries.
- **Ledger Invariants**: Validated via `validate-coverage-ledger.cjs`, ensuring safe path representations, agent ID checks, and attempt counters [skills/security-audit/RECONNAISSANCE.md:61-70]().

Sources: [skills/security-audit/RECONNAISSANCE.md:61-70](), [skills/security-audit/VALIDATION-AND-REPORTING.md:5-89]()

---

## findings.json

The `findings.json` file contains the machine-readable vulnerabilities and rejected claims produced by the audit. It is strictly governed by `report-schema.json` and checked by `validate-findings.cjs` [skills/security-audit/VALIDATION-AND-REPORTING.md:53-56]().

### Code Entity to JSON Schema Mapping

```mermaid
classDiagram
    class "CodeEntitySpace" {
        +function parseRequest()
        +string filePath
        +int lineNumber
        +string httpRoute
        +string dataSink
    }

    class "findings.json" {
        +string title
        +string root_cause
        +array trace
        +object execution
        +object remediation
    }

    "CodeEntitySpace" --> "findings.json" : "maps function to root_cause"
    "CodeEntitySpace" --> "findings.json" : "maps filePath and lineNumber to trace"
    "CodeEntitySpace" --> "findings.json" : "maps httpRoute to execution.payloads"
```
Sources: [skills/security-audit/VALIDATION-AND-REPORTING.md:42-46](), [skills/security-audit/VALIDATION-AND-REPORTING.md:53-66]()

- **Schema Branches**: Supports `confirmed`, `needs_validation`, and `rejected` oneOf branches [skills/security-audit/VALIDATION-AND-REPORTING.md:43-46]().
- **Trace Integrity**: The `trace` array requires an entrypoint as its first element and a sink or boundary effect as its final element [skills/security-audit/VALIDATION-AND-REPORTING.md:24-27]()

Sources: [skills/security-audit/VALIDATION-AND-REPORTING.md:24-27](), [skills/security-audit/VALIDATION-AND-REPORTING.md:42-66]()

---

## REPORT.md, FINDINGS-DETAIL.md, and NEEDS-VALIDATION.md

These human-readable Markdown reports present the audit outcomes tailored for different stakeholders.

- **`REPORT.md`**: Provides the executive summary, methodology overview, findings summary table, and positive security patterns identified in the codebase [skills/security-audit/VALIDATION-AND-REPORTING.md:37-43]().
- **`FINDINGS-DETAIL.md`**: Delivers step-by-step data-flow traces, reproduction steps, and technical evidence for all findings rated **MEDIUM** or higher [skills/security-audit/VALIDATION-AND-REPORTING.md:45-50]().
- **`NEEDS-VALIDATION.md`**: Gathers all items requiring environment-specific or owner-observed verification that could not be resolved purely through static source analysis or sandboxed local execution [skills/security-audit/VALIDATION-AND-REPORTING.md:36-40]().

Sources: [skills/security-audit/VALIDATION-AND-REPORTING.md:36-50]()

---

## run-metadata.json

The `run-metadata.json` file records execution metadata, timestamps, agent scratch roots, budget consumption metrics, and environment provenance [skills/security-audit/RECONNAISSANCE.md:5](). It is initialized by the parent controller prior to running Phase 1 and updated throughout the pipeline to record completion status or budget exhaustion [skills/security-audit/RECONNAISSANCE.md:5]().

Sources: [skills/security-audit/RECONNAISSANCE.md:5]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/HUNTING.md](skills/security-audit/HUNTING.md)
- [skills/security-audit/SKILL.md](skills/security-audit/SKILL.md)
- [skills/security-audit/report-schema.json](skills/security-audit/report-schema.json)

</details>



This page provides technical definitions for codebase-specific terms, jargon, data structures, and operational flows used within the `security-audit-skill`. It maps natural language terminology used in prompts and documentation to specific implementation details, data schemas, and code entities.

## Core Jargon & Operational Concepts

### Coverage Unit & Canonical Coverage IDs
*   **Coverage Unit**: A discrete, assignable unit of work representing a specific trust boundary, input surface, or attack class scope within the codebase ledger (`coverage-ledger.json`). Units track execution attempts, local checks, and verification states.
*   **Canonical Coverage ID**: A stable, unique identifier assigned to each coverage unit (e.g., matching structured patterns in ledger validation) used to track progress and prevent duplicate work across hunter waves [SKILL.md:60-60]().

### Fingerprint
*   **Fingerprint**: A stable, source-derived identifier (`[A-Za-z0-9][A-Za-z0-9._:/@+-]*`) assigned to a finding. It remains invariant across different validation states, re-runs, and report generations, enabling multi-run tracking and deduplication [report-schema.json:14-19]().

### Hunter Wave
*   **Hunter Wave**: An orchestrated execution phase (Phase 2) where the parent assigns planned ledger units to delegated `general` agents. Hunters operate concurrently or sequentially within strict scope bounds, returning structured results without violating independence boundaries [HUNTING.md:3-10]().

### Coverage Critic
*   **Coverage Critic**: The evaluation mechanism and feedback loop (or agent role) that reviews coverage ledger progress, evaluates stop conditions, determines whether remaining units are `deferred` due to budget constraints, and ensures exhaustive exploration before candidate validation [SKILL.md:60-60]().

### Artifact Promotion
*   **Artifact Promotion**: The secure, parent-side procedure that ingests raw files from an agent's untrusted `scratch/` directory into the retained `artifacts/` directory. It enforces strict path validation (rejecting absolute/relative path traversal), regular file verification (`fstat` link count = 1), and explicit byte limits before copying [SKILL.md:68-76]().

```mermaid
sequenceDiagram
    participant A as "Agent / Sandbox"
    participant S as "scratch/ directory"
    participant P as "Parent Promotion Code [SKILL.md:68]"
    participant R as "artifacts/ directory"

    A->>S: "Writes output file"
    P->>S: "Walks path no-follow & checks fstat [SKILL.md:72-74]"
    Note over P: "Verifies regular file, link count = 1, byte limits"
    P->>R: "Creates missing directories exclusively [SKILL.md:77]"
    P->>R: "Copies verified bytes & re-verifies fstat [SKILL.md:75-76]"
```
**Sources:** [SKILL.md:68-76]()

### Verdicts
*   **Verdict**: The final adjudication state of a finding record in `findings.json`. Validated branches include `confirmed`, `needs_validation`, and `rejected`, each governed by strict schema rules [report-schema.json:5-13]().

### Profiles
*   **Run Profiles**: Execution configurations (`quick`, `standard`, `deep`) that govern cost budgets, critique depth, agent concurrency limits, and resource constraints for an audit run [SKILL.md:10-15]().

### Sinks
*   **Sink**: A dangerous function, API, or system boundary where untrusted input can cause security invariant failures or execution harm (e.g., SQL execution, command evaluation, memory writes) [report-schema.json:49-49]().

---

## Terminology Reference Table

| Term | Technical Definition | Code Pointer |
| :--- | :--- | :--- |
| **Coverage Unit** | Discrete inspectable code boundary or input surface tracked in the ledger. | [SKILL.md:60-60]() |
| **Fingerprint** | Stable source-derived identifier persisting across validation states. | [report-schema.json:14-19]() |
| **Hunter Wave** | Orchestrated assignment of ledger units to delegated `general` agents. | [HUNTING.md:3-10]() |
| **Coverage Critic** | Ledger evaluation loop managing stop conditions and budget deferrals. | [SKILL.md:60-60]() |
| **Artifact Promotion** | Secure parent-side ingestion of scratch files with fstat and byte-limit checks. | [SKILL.md:68-76]() |
| **Verdict** | Adjudication status (`confirmed`, `needs_validation`, `rejected`) in findings. | [report-schema.json:5-13]() |
| **Run Profile** | Configuration (`quick`, `standard`, `deep`) controlling budgets and depth. | [SKILL.md:10-15]() |
| **Sink** | Dangerous operational endpoint where untrusted data impacts security. | [report-schema.json:49-49]() |

**Sources:** [SKILL.md:60-76](), [HUNTING.md:3-10](), [report-schema.json:5-49]().

---

## Technical Architecture Diagrams

### Natural Language to Code Entity Mapping: Glossary & Pipeline
This diagram bridges conceptual glossary terms and phase names to their corresponding code modules, schemas, and validators.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_CU["Coverage Unit"]
        NL_AP["Artifact Promotion"]
        NL_VD["Verdict / Finding"]
    end

    subgraph "Code Entity Space"
        LEDGER["coverage-ledger.json"]
        SKILL_MD["SKILL.md"]
        REPORT_SCHEMA["report-schema.json"]
        VALIDATOR["validate-findings.cjs"]
    end

    NL_CU --> LEDGER
    NL_AP --> SKILL_MD
    NL_VD --> REPORT_SCHEMA
    REPORT_SCHEMA --> VALIDATOR
```
**Sources:** [SKILL.md:60-76](), [report-schema.json:1-15]()

### Data Flow: Finding Lifecycle & Validation
This diagram traces a finding from initial hunter discovery through sandboxed execution, artifact promotion, and strict schema validation.

```mermaid
sequenceDiagram
    participant G as "general agent [SKILL.md:26]"
    participant S as "scratch/ directory [SKILL.md:37]"
    participant P as "Parent Promotion [SKILL.md:68]"
    participant V as "validate-findings.cjs [SKILL.md:79]"

    G->>S: "Writes candidate output"
    P->>S: "Validates fstat & link count [SKILL.md:72-74]"
    P->>P: "Promotes to artifacts/ findings.json [SKILL.md:77]"
    P->>V: "Invokes validator check"
    V->>V: "Enforces report-schema.json [report-schema.json:1-13]"
```
**Sources:** [SKILL.md:26-77](), [report-schema.json:1-13]()