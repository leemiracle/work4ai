<!-- source: DeepWiki mcp.deepwiki.com · repo eracle/OpenOutreach · page 8 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [crm/migrations/0009_outcome.py](crm/migrations/0009_outcome.py)
- [crm/models/__init__.py](crm/models/__init__.py)
- [crm/models/deal.py](crm/models/deal.py)
- [docs/GDPR_ROADMAP.md](docs/GDPR_ROADMAP.md)
- [linkedin/admin.py](linkedin/admin.py)
- [linkedin/api/client.py](linkedin/api/client.py)
- [linkedin/enums.py](linkedin/enums.py)
- [linkedin/exceptions.py](linkedin/exceptions.py)
- [linkedin/ml/qualifier.py](linkedin/ml/qualifier.py)
- [linkedin/models.py](linkedin/models.py)
- [linkedin/pipeline/search.py](linkedin/pipeline/search.py)
- [linkedin/vendor/__init__.py](linkedin/vendor/__init__.py)
- [linkedin/vendor/mem0/__init__.py](linkedin/vendor/mem0/__init__.py)
- [linkedin/vendor/mem0/configs/__init__.py](linkedin/vendor/mem0/configs/__init__.py)
- [linkedin/vendor/mem0/configs/prompts.py](linkedin/vendor/mem0/configs/prompts.py)
- [linkedin/vendor/mem0/memory/__init__.py](linkedin/vendor/mem0/memory/__init__.py)
- [linkedin/vendor/mem0/memory/utils.py](linkedin/vendor/mem0/memory/utils.py)
- [tests/ml/test_qualifier.py](tests/ml/test_qualifier.py)

</details>



This glossary defines technical terms, domain-specific jargon, and internal code entities used within the OpenOutreach codebase. It serves as a reference for onboarding engineers to understand the mapping between lead generation concepts and their implementation.

## Core Domain Entities

### Lead
A global record representing a unique LinkedIn profile. It stores immutable or long-lived PII such as names and the `public_identifier`.
*   **Implementation**: `crm.models.Lead` [crm/models/lead.py:1-1]()
*   **Key Behavior**: Provides lazy accessors like `get_profile()` (live Voyager scrape) and `get_embedding()` (lazy vector generation). [CLAUDE.md:43-43]()

### Deal
A campaign-specific instance of a relationship with a `Lead`. While a `Lead` is global, a `Deal` tracks the state, outcome, and messaging history for a specific campaign.
*   **Implementation**: `crm.models.Deal` [crm/models/deal.py:19-54]()
*   **State**: Tracked via `ProfileState` (e.g., `QUALIFIED`, `PENDING`, `CONNECTED`). [crm/models/deal.py:31-35]()

### ProfileState
An enumeration defining the lifecycle of a `Deal` within the automation pipeline.
*   **Values**: `NEW` → `QUALIFIED` → `READY_TO_CONNECT` → `PENDING` → `CONNECTED` → `COMPLETED` / `FAILED`. [CLAUDE.md:39-39]()
*   **Implementation**: `linkedin.enums.ProfileState` [linkedin/enums.py:1-1]()

### ActionLog
A persistent audit trail of rate-limited LinkedIn interactions (Connects and Follow-ups) performed by a specific `LinkedInProfile`.
*   **Implementation**: `linkedin.models.ActionLog` [linkedin/models.py:165-190]()
*   **Purpose**: Used by the `can_execute` check to enforce daily limits. [linkedin/models.py:133-138]()

### SiteConfig
A database singleton that stores global application settings, primarily LLM provider credentials and model selections.
*   **Implementation**: `linkedin.models.SiteConfig` [linkedin/models.py:20-56]()
*   **Usage**: Accessed via `SiteConfig.load()` to configure the `pydantic-ai` agents. [linkedin/models.py:53-56]()

---

## Machine Learning & Qualification

### BayesianQualifier
The primary ML engine for lead qualification. It uses a Gaussian Process Regressor (GPR) to model the probability of a lead being a "good fit" based on profile embeddings.
*   **Implementation**: `linkedin.ml.qualifier.BayesianQualifier` [linkedin/ml/qualifier.py:160-190]()
*   **Logic**: It provides an exact closed-form posterior to avoid the "degenerate 0.5" problem in weakly separable data. [linkedin/ml/qualifier.py:164-168]()

### BALD (Bayesian Active Learning by Disagreement)
A scoring mechanism used to select candidates for manual or LLM-based labeling that will most improve the model's accuracy.
*   **Implementation**: `BayesianQualifier.compute_bald()` [linkedin/ml/qualifier.py:245-265]()
*   **Mechanism**: It computes predictive entropy via MC sampling from the GP posterior. [linkedin/ml/qualifier.py:170-172]()

### KitQualifier
A simplified, keyword-based or heuristic qualifier used as a fallback or "starter kit" before the Bayesian model has enough data.
*   **Implementation**: `linkedin.ml.qualifier.KitQualifier` [linkedin/ml/qualifier.py:19-23]()

### Poisson Spacing
A scheduling primitive used to distribute automated tasks naturally across a working window to avoid detection.
*   **Implementation**: `poisson_slot_times(now, n, horizon_hours)` [CLAUDE.md:40-40]()
*   **Behavior**: Emits `1 immediate + (n-1)` slots using a uniform order-statistic implementation. [CLAUDE.md:40-40]()

---

## LinkedIn & Browser Automation

### Voyager API
The internal, undocumented API used by the LinkedIn web client. OpenOutreach intercepts and mimics these requests to fetch rich profile data and manage connections.
*   **Client**: `PlaywrightLinkedinAPI` [linkedin/api/client.py:39-49]()
*   **Mechanism**: Uses `page.evaluate` to run `fetch()` inside the browser context, inheriting cookies and headers. [linkedin/api/client.py:79-93]()

### URN (Uniform Resource Name)
LinkedIn's internal unique identifiers for entities (profiles, companies, messages).
*   **Example**: `fsd_profile:ACoAA...`
*   **Usage**: Required for Voyager API calls and message threading. [CLAUDE.md:43-43]()

### public_identifier
The human-readable string in a LinkedIn URL (e.g., `reidhoffman`).
*   **Implementation**: Extracted via `linkedin.url_utils.url_to_public_id`. [linkedin/api/client.py:130-131]()

### conversation_urn
The unique identifier for a chat thread between the user and a lead.
*   **Implementation**: Stored on the `Deal` or `ChatMessage` to track synchronization. [CLAUDE.md:44-44]()

---

## System Operations

### Reconcile
A background process that runs when the daemon is idle. It recovers stale tasks and triggers the planners to refill the task queue.
*   **Function**: `reconcile(session)` [CLAUDE.md:40-40]()
*   **Logic**: Iterates through campaigns and planners to ensure the pending queue is never empty. [CLAUDE.md:40-40]()

### mem0
A vendored memory management library used to build and update summaries of leads and conversations.
*   **Implementation**: `linkedin.vendor.mem0` [CLAUDE.md:44-44]()
*   **Usage**: Powers `reconcile_facts` to apply ADD/UPDATE/DELETE events to chat summaries. [CLAUDE.md:44-44]()

### run_agent_sync
A utility function to execute asynchronous `pydantic-ai` agents in the synchronous Django/Daemon environment.
*   **Implementation**: `linkedin.llm.run_agent_sync` [linkedin/ml/qualifier.py:54-70]()

### Freemium Campaign
A campaign type where the user's own profile is promoted or treated as a "partner" campaign with specific probabilistic gating.
*   **Implementation**: `Campaign.is_freemium` [linkedin/models.py:65-65]()

### Seed Leads
A list of initial LinkedIn public identifiers used to bootstrap a campaign's search and discovery process.
*   **Implementation**: `Campaign.seed_public_ids` [linkedin/models.py:67-67]()

---

## Technical Mapping Diagrams

### Entity Relationship: Code to Natural Language
The following diagram bridges the gap between CRM concepts and the Django models that implement them.

**CRM Concept to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Person["A Person on LinkedIn"]
        Relationship["Relationship in Campaign X"]
        History["History of Messages"]
        Log["Activity Record"]
    end

    subgraph "Code Entity Space (crm/models/)"
        Lead["Lead Model (lead.py)"]
        Deal["Deal Model (deal.py)"]
        ChatMessage["ChatMessage Model"]
        ActionLog["ActionLog Model (linkedin/models.py)"]
    end

    Person -->|"Implemented by"| Lead
    Relationship -->|"Implemented by"| Deal
    History -->|"Stored in"| ChatMessage
    Log -->|"Recorded in"| ActionLog

    Lead ---|"1:N"| Deal
    Deal ---|"1:N"| ChatMessage
    Deal ---|"1:N"| ActionLog
```
**Sources**: [crm/models/lead.py:1-1](), [crm/models/deal.py:19-30](), [linkedin/models.py:165-180]()

### Data Flow: Qualification to Action
This diagram shows how the `BayesianQualifier` interacts with the `Task` system to move a lead through the pipeline.

**Qualification and Task Flow**
```mermaid
graph LR
    subgraph "ML System (linkedin/ml/)"
        BQ["BayesianQualifier"]
        BALD["BALD Score"]
    end

    subgraph "Task System (linkedin/tasks/)"
        Scheduler["scheduler.py: plan_connect_window"]
        TaskQueue["Task Model (PENDING)"]
        Handler["handle_connect"]
    end

    subgraph "LinkedIn Action (linkedin/actions/)"
        API["PlaywrightLinkedinAPI"]
        Connect["send_connection_request"]
    end

    BQ -->|"Ranks Profiles"| BALD
    BALD -->|"Triggers"| Scheduler
    Scheduler -->|"Inserts"| TaskQueue
    TaskQueue -->|"Executed by"| Handler
    Handler -->|"Calls"| Connect
    Connect -->|"Uses"| API
```
**Sources**: [linkedin/ml/qualifier.py:160-175](), [linkedin/models.py:208-220](), [linkedin/api/client.py:39-64](), [CLAUDE.md:40-40]()