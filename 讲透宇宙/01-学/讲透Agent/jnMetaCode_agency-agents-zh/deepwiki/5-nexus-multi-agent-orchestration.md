<!-- source: DeepWiki mcp.deepwiki.com · repo jnMetaCode/agency-agents-zh · page 5 NEXUS Multi-Agent Orchestration · fetched 2026-11-13 -->

# NEXUS Multi-Agent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [specialized/agents-orchestrator.md](specialized/agents-orchestrator.md)
- [strategy/QUICKSTART.md](strategy/QUICKSTART.md)
- [strategy/nexus-strategy.md](strategy/nexus-strategy.md)
- [strategy/playbooks/phase-5-launch.md](strategy/playbooks/phase-5-launch.md)
- [strategy/playbooks/phase-6-operate.md](strategy/playbooks/phase-6-operate.md)
- [strategy/runbooks/scenario-enterprise-feature.md](strategy/runbooks/scenario-enterprise-feature.md)
- [support/support-support-responder.md](support/support-support-responder.md)
- [testing/testing-api-tester.md](testing/testing-api-tester.md)
- [testing/testing-reality-checker.md](testing/testing-reality-checker.md)

</details>



NEXUS (Network of EXperts, Unified in Strategy) is the framework used to coordinate the 193 specialized agents in the `agency-agents-zh` library into a synchronized intelligent network [strategy/nexus-strategy.md:1-5](). It moves beyond simple prompt collections to provide a structured deployment methodology for complex projects, ensuring that agents do not produce contradictory decisions or suffer from context loss during handoffs [strategy/nexus-strategy.md:31-37]().

## Core Coordination Framework

NEXUS is built on a "Pipeline Integrity" principle where no phase can advance without passing specific quality gates [strategy/nexus-strategy.md:48-50](). It uses a hierarchical command structure led by the `AgentsOrchestrator` to manage the end-to-end workflow [strategy/nexus-strategy.md:95-115]().

### The NEXUS Hierarchy
The following diagram illustrates how high-level orchestrators manage departmental agents across the lifecycle.

**NEXUS Command Structure**
```mermaid
graph TD
    subgraph "Orchestration Layer"
        ORC["AgentsOrchestrator [specialized/agents-orchestrator.md]"]
    end

    subgraph "Management Layer"
        ORC --> PM_S["project-manager-senior"]
        ORC --> SHEP["Project Shepherd"]
        ORC --> PROD["Studio Producer"]
    end

    subgraph "Execution Layer (Departments)"
        PM_S --> ENG["Engineering Agents"]
        PM_S --> DES["Design Agents"]
        PM_S --> MKT["Marketing Agents"]
        PM_S --> QA["Testing/QA Agents"]
    end

    subgraph "Quality Control"
        QA --> REAL["TestingRealityChecker [testing/testing-reality-checker.md]"]
        REAL -- "Feedback Loop" --> ENG
    end
```
Sources: [strategy/nexus-strategy.md:95-115](), [specialized/agents-orchestrator.md:7-15](), [testing/testing-reality-checker.md:7-15]()

## Activation Modes

NEXUS provides three deployment configurations tailored to project scale and urgency [strategy/nexus-strategy.md:117-125]():

| Mode | Active Agents | Use Case | Timeline |
| :--- | :--- | :--- | :--- |
| **NEXUS-Full** | All (190+) | Enterprise product launches, full lifecycle | 12-24 Weeks |
| **NEXUS-Sprint** | 15-25 | Feature development, MVP builds | 2-6 Weeks |
| **NEXUS-Micro** | 5-10 | Bug fixes, content campaigns, single deliverables | 1-5 Days |

For activation prompts for each mode, see [NEXUS Strategy & Core Concepts](#5.1).
Sources: [strategy/nexus-strategy.md:121-125](), [strategy/QUICKSTART.md:11-18]()

## The Seven-Phase Lifecycle

The framework operates through a standardized seven-phase pipeline, each with specific "Active Agents" and "Quality Gates" [strategy/nexus-strategy.md:75-92]().

1.  **Phase 0: Discovery** — Market and user intelligence gathering [strategy/nexus-strategy.md:129-132]().
2.  **Phase 1: Strategy & Architecture** — Defining the "What" and "How" before coding [strategy/nexus-strategy.md:180-182]().
3.  **Phase 2: Foundation & Scaffolding** — Setting up technical and operational skeletons.
4.  **Phase 3: Build & Iterate** — Parallel execution of engineering and marketing tracks.
5.  **Phase 4: Hardening** — Final quality assurance and evidence collection.
6.  **Phase 5: Launch & Growth** — Coordinated market entry and scaling [strategy/playbooks/phase-5-launch.md:1-9]().
7.  **Phase 6: Operate & Evolve** — Continuous maintenance and optimization [strategy/playbooks/phase-6-operate.md:1-9]().

For detailed requirements of each phase, see [Phase Playbooks (Phases 0–6)](#5.2).
Sources: [strategy/nexus-strategy.md:75-92](), [strategy/playbooks/phase-5-launch.md:1-9](), [strategy/playbooks/phase-6-operate.md:1-9]()

## Quality Gates & Dev-Test Loop

The "Evidence Over Words" principle dictates that all quality assessments must be backed by data or visual proof, such as screenshots or test logs [strategy/nexus-strategy.md:48-54](). 

### The Dev-Test Loop (Phase 3)
Within the build phase, agents operate in a strict loop managed by the `AgentsOrchestrator` [specialized/agents-orchestrator.md:77-94]():

**Dev-QA Evidence Loop**
```mermaid
sequenceDiagram
    participant ORC as AgentsOrchestrator
    participant DEV as Frontend/Backend Agent
    participant QA as EvidenceQA/API Tester
    participant REAL as TestingRealityChecker

    ORC->>DEV: Assign Task from tasklist.md
    DEV->>DEV: Implement Code
    DEV-->>ORC: Mark Task Complete
    ORC->>QA: Request Verification with Evidence
    QA->>QA: Run qa-playwright-capture.sh
    QA-->>ORC: PASS/FAIL + Screenshots
    alt FAIL
        ORC->>DEV: Retry with QA Feedback (Max 3)
    else PASS
        ORC->>REAL: Final Integration Check
        REAL-->>ORC: Reality Certification
    end
```
Sources: [specialized/agents-orchestrator.md:77-94](), [testing/testing-reality-checker.md:39-54](), [testing/testing-api-tester.md:195-220]()

## Scenario Runbooks

NEXUS includes pre-built runbooks for common business scenarios, providing a "cheat sheet" for agent selection and timing [strategy/QUICKSTART.md:137-140]().

*   **Startup MVP**: Focuses on speed and rapid prototyping (4-6 weeks).
*   **Enterprise Feature**: Emphasizes compliance, security, and integration [strategy/runbooks/scenario-enterprise-feature.md:1-9]().
*   **Marketing Campaign**: Coordinates content creators and social media strategists.
*   **Incident Response**: Standardized protocols for P0-P3 severity levels [strategy/playbooks/phase-6-operate.md:111-122]().

For implementation details, see [Scenario Runbooks](#5.3).
Sources: [strategy/runbooks/scenario-enterprise-feature.md:1-9](), [strategy/playbooks/phase-6-operate.md:111-122](), [strategy/QUICKSTART.md:137-140]()

---

## Child Pages

- [NEXUS Strategy & Core Concepts](#5.1) — Master documents including the `nexus-strategy.md` and the `QUICKSTART.md` activation prompts.
- [Phase Playbooks (Phases 0–6)](#5.2) — Detailed reference for the seven NEXUS phases and their specific quality gate requirements.
- [Scenario Runbooks](#5.3) — Application of NEXUS to specific contexts like Enterprise Features or Incident Response.
- [Agent Coordination & Handoff Templates](#5.4) — Standardized templates for transferring context between agents to prevent "cold starts."

---

