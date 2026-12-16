<!-- source: DeepWiki mcp.deepwiki.com · repo waooAI/waoowaoo · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules.json
- docs/architecture/modules/durable-execution.md

</details>



This page provides a high-level overview of the core architectural pillars of the waoowaoo platform. These pillars ensure the system's reliability, scalability, and maintainability, particularly in handling complex AI-driven creative production workflows. We will introduce the Prisma data model, Temporal durable execution, the Operations layer and its plan contract, failure governance mechanisms, and the enforceable architecture contracts.

## Architectural Pillars

The system's robustness and scalability are built upon several key architectural pillars:

1.  **Database Schema (Prisma):** The foundational data model that defines the structure and relationships of all persistent data, including project resources, tasks, agent runs, and billing.
2.  **Durable Execution (Temporal):** A robust system for orchestrating long-running, fault-tolerant workflows and activities, crucial for media processing and AI generation tasks.
3.  **Operations Layer & Plan Contract:** A standardized interface for defining and executing business operations, ensuring consistency, planning, and write authority.
4.  **Failure Governance & Retry:** Comprehensive mechanisms for handling, normalizing, and recovering from failures across various system components and external providers.
5.  **Architecture Contracts & Check Scripts:** An enforceable system of architectural rules and automated checks that maintain code quality, consistency, and adherence to design principles.

## System Interaction Map

The following diagram illustrates how core system components interact, bridging high-level concepts with their corresponding code entities.

### Core System Components
```mermaid
graph TD
    User["User Interaction (Next.js UI)"] --> API["API Routes (Next.js)"]
    API --> OperationsLayer["Operations Layer (src/lib/operations)"]
    OperationsLayer --> DurableExecution["Durable Execution (Temporal)"]
    DurableExecution --> Database["Database (Prisma/MySQL)"]
    DurableExecution --> ExternalProviders["External AI Providers"]
    OperationsLayer --> Database
    FailureGovernance["Failure Governance (src/lib/errors, src/lib/retry)"]
    DurableExecution -- "Reports Failures" --> FailureGovernance
    ExternalProviders -- "Reports Failures" --> FailureGovernance
    ArchitectureContracts["Architecture Contracts (docs/architecture)"]
    Codebase["Codebase"] -- "Enforced by" --> ArchitectureContracts
    ArchitectureContracts -- "Checks" --> Codebase

    subgraph "Core Architecture"
        Database
        DurableExecution
        OperationsLayer
        FailureGovernance
        ArchitectureContracts
    end
```
**Sources:** [docs/architecture/modules.json:26-42](), [docs/architecture/modules.json:60-62](), [docs/architecture/modules.json:97-101]()

### Bridging Natural Language to Code Entities
This diagram shows how key architectural concepts map to specific code directories and files, providing a quick reference for locating relevant implementations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Data Model"
        "Durable Workflows"
        "Business Operations"
        "Error Handling"
        "Architectural Rules"
    end

    subgraph "Code Entity Space"
        PrismaSchema["prisma/schema.prisma"]
        TemporalLib["src/lib/temporal"]
        OperationsLib["src/lib/operations"]
        ErrorsLib["src/lib/errors"]
        ArchitectureDocs["docs/architecture"]
    end

    "Data Model" --> PrismaSchema
    "Durable Workflows" --> TemporalLib
    "Business Operations" --> OperationsLib
    "Error Handling" --> ErrorsLib
    "Architectural Rules" --> ArchitectureDocs
```
**Sources:** [prisma/schema.prisma](), [src/lib/temporal](), [src/lib/operations](), [src/lib/errors](), [docs/architecture]()

## Core Pillars

### Database Schema (Prisma)
The Prisma data model serves as the single source of truth for all persistent data within the system. It defines the structure of critical entities such as projects, workspaces, tasks, agent runs, billing records, and failure logs. The schema is managed through approximately 120 migrations, reflecting the evolving domain and significant cutovers. The `prisma/schema.prisma` file is central to understanding the data relationships.

For details, see [Database Schema (Prisma)](#2.1).

**Sources:** [prisma/schema.prisma](), [docs/architecture/modules.json:118-119]()

### Durable Execution (Temporal)
Temporal provides the persistent execution boundary for long-running and fault-tolerant operations. This includes workflows and activities defined in `src/lib/temporal`, which manage tasks on the `waoowaoo-runtime` task queue. Temporal ensures execution permits, handles recovery from failures, and facilitates cross-system handoffs, particularly for media and production tasks that must continue even if the initiating web or agent process exits. The system adheres to invariants like "Workflow only owns execution permits" (DE-02) and "Activity is at-least-once, side effects are idempotent" (DE-04) [docs/architecture/modules/durable-execution.md:17-25]().

For details, see [Durable Execution (Temporal)](#2.2).

**Sources:** [src/lib/temporal](), [docs/architecture/modules/durable-execution.md:1-61]()

### Operations Layer & Plan Contract
The `src/lib/operations` directory defines the Operations layer, which provides a structured way to declare, plan, and execute business logic. This layer includes `define-operation` for creating operations, a registry for managing them, and domain-specific operations. A key aspect is the "operation-plan contract," which involves planning, snapshotting, and revalidation, ensuring that operations are well-defined and their execution is authorized. This layer also handles write-authority, durable dispatch, mutation receipts, and exposes production tool schemas to the agent runtime.

For details, see [Operations Layer & Plan Contract](#2.3).

**Sources:** [src/lib/operations](), [docs/architecture/modules.json:61-62]()

### Failure Governance & Retry
Failure governance is critical for a robust distributed system. This pillar encompasses `src/lib/errors` for standardized error handling, `src/lib/retry` for retry policies, and mechanisms for normalizing provider failures. The system uses a `FailureRecord v2` for detailed failure logging and supports replay adjudication. Diagnostic scripts like `diagnose-project`, `task-error-stats`, and `check-failure-governance` aid in understanding and resolving issues. A key invariant is "Provider results are unknown, do not automatically retry" (DE-09) [docs/architecture/modules/durable-execution.md:34-35]().

For details, see [Failure Governance & Retry](#2.4).

**Sources:** [src/lib/errors](), [src/lib/retry](), [docs/architecture/modules/durable-execution.md:34-35]()

### Architecture Contracts & Check Scripts
The enforceable architecture contract system, documented in `docs/architecture`, ensures that the codebase adheres to predefined architectural principles. The `modules.json` file defines the routing for these architectural modules. Commands like `npm run architecture:impact` help assess changes, while various check scripts (e.g., `pricing-catalog`, `capability-catalog`, `model-config-contract`) are wired into pre-commit/pre-push hooks and CI pipelines to enforce contracts like `durable-kernel-budget` (DE-20) [docs/architecture/modules/durable-execution.md:52-54]().

For details, see [Architecture Contracts & Check Scripts](#2.5).

**Sources:** [docs/architecture/modules.json:1-178](), [docs/architecture/modules/durable-execution.md:52-54]()

---

