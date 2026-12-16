<!-- source: DeepWiki mcp.deepwiki.com · repo eracle/OpenOutreach · page 3 Architecture · fetched 2026-11-17 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CLAUDE.md](CLAUDE.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/configuration.md](docs/configuration.md)
- [docs/follow_up_agent.md](docs/follow_up_agent.md)
- [docs/testing.md](docs/testing.md)

</details>



## Purpose and Scope

This document describes the high-level architecture of OpenOutreach, including its layered design, major subsystems, and component interactions. It provides a technical overview of how the system is structured and how its parts work together.

For detailed information on specific subsystems:
- System component interactions: see [System Overview](#3.1)
- Daemon lifecycle and task scheduling: see [Daemon and Lane System](#3.2)
- Profile workflow and state transitions: see [Profile State Machine](#3.3)
- Browser session lifecycle: see [Session Management](#3.4)
- Database and file storage: see [Data Persistence](#3.5)

---

## Architectural Overview

OpenOutreach is built as a modular system that separates concerns across application logic, business rules, automation, machine learning, and data persistence. The system is orchestrated by a daemon process that continuously executes a persistent task queue [linkedin/daemon.py:42-58]().

The core design principles are:

| Principle | Implementation |
|-----------|----------------|
| **Separation of Concerns** | Each layer has a single responsibility; business logic is isolated from browser automation |
| **Resumability** | All state persists to SQLite; daemon can stop/restart without data loss [CLAUDE.md:11-11]() |
| **Self-Contained** | No external dependencies beyond LLM API; all data stored locally in `assets/` [linkedin/conf.py:18-43]() |
| **Fail-Fast** | Unexpected errors crash the daemon; only known recoverable errors are caught [CLAUDE.md:10-10]() |
| **Task-Driven** | Actions are defined as persistent `Task` rows in the database [linkedin/models.py:252-263]() |

The system operates as a continuous loop where:
1. The daemon pops the oldest due `Task` from the database [linkedin/daemon.py:42-58]().
2. The `Task` is dispatched to a specific handler (connect, check_pending, follow_up) [linkedin/daemon.py:23-28]().
3. Browser automation performs LinkedIn actions via the `PlaywrightLinkedinAPI` [linkedin/api/client.py:13-25]().
4. ML qualification selects the best leads to target based on campaign objectives [linkedin/pipeline/qualify.py:12-35]().
5. State transitions persist to the CRM database via `set_profile_state` [linkedin/db/crm_profiles.py:112-135]().

**Sources:** [CLAUDE.md:1-100](), [ARCHITECTURE.md:1-60](), [docs/architecture.md:1-40]()

---

## System Architecture Diagram

The following diagram maps architectural layers to their implementing modules and key classes:

```mermaid
graph TB
    subgraph Layer1["Layer 1: Entry & Management"]
        CLI["manage.py<br/>Entry point"]
        Daemon["daemon.py<br/>Worker Loop"]
        Scheduler["tasks/scheduler.py<br/>reconcile()"]
    end
    
    subgraph Layer2["Layer 2: Tasks & Handlers"]
        Connect["tasks/connect.py<br/>handle_connect"]
        Check["tasks/check_pending.py<br/>handle_check_pending"]
        Follow["tasks/follow_up.py<br/>handle_follow_up"]
    end
    
    subgraph Layer3["Layer 3: Agents & ML"]
        FollowAgent["agents/follow_up.py<br/>run_follow_up_agent"]
        Qualifier["ml/qualifier.py<br/>BayesianQualifier"]
        Embed["ml/embeddings.py<br/>FastEmbed"]
    end
    
    subgraph Layer4["Layer 4: Browser & API"]
        Session["sessions/account.py<br/>AccountSession"]
        Voyager["api/client.py<br/>PlaywrightLinkedinAPI"]
        Nav["navigation/utils.py<br/>goto_page"]
    end
    
    subgraph Layer5["Layer 5: Persistence"]
        CRM["Django ORM<br/>Lead, Deal, Task"]
        ActionLog["ActionLog<br/>Rate Limiting"]
        DuckDB["DuckDB<br/>Embeddings"]
    end
    
    CLI --> Daemon
    Daemon --> Connect
    Daemon --> Check
    Daemon --> Follow
    
    Scheduler --> CRM
    
    Follow --> FollowAgent
    Connect --> Qualifier
    Qualifier --> Embed
    
    Connect --> Voyager
    Follow --> Voyager
    Voyager --> Session
    Session --> Nav
    
    CRM --> Layer5
    ActionLog --> Layer5
    Embed --> DuckDB
```

**Sources:** [ARCHITECTURE.md:47-64](), [docs/architecture.md:42-61](), [linkedin/daemon.py:1-60]()

---

## Major Subsystems

### Core Orchestration

The orchestration layer manages the daemon lifecycle and the persistent task queue.

| Component | File | Key Entities | Purpose |
|-----------|------|----------------------|---------|
| Entry Point | `manage.py` | `rundaemon` command | Django bootstrap and worker loop start [ARCHITECTURE.py:7-20]() |
| Task Queue | `linkedin/models.py` | `Task` model | Persistent storage of scheduled actions [linkedin/models.py:252-263]() |
| Scheduler | `tasks/scheduler.py` | `reconcile()` | Re-plans windows and recovers stale tasks [CLAUDE.md:40-40]() |
| Onboarding | `onboarding.py` | `OnboardConfig` | Interactive setup for credentials and campaigns [ARCHITECTURE.md:28-40]() |

The daemon runs a continuous loop that pauses outside of daily active hours [CLAUDE.md:49-49](). When idle, it calls `reconcile()` to compute the next 24h window of Poisson-spaced task slots [CLAUDE.md:53-53]().

**Sources:** [CLAUDE.md:38-64](), [ARCHITECTURE.md:7-27](), [linkedin/daemon.py:42-58]()

---

### Automation Engine

The automation engine implements LinkedIn interactions through task handlers.

```mermaid
graph TB
    TaskQueue["Task Model<br/>(Database)"]
    
    subgraph Handlers["Task Handlers"]
        HConnect["tasks/connect.py<br/>handle_connect"]
        HCheck["tasks/check_pending.py<br/>handle_check_pending"]
        HFollow["tasks/follow_up.py<br/>handle_follow_up"]
    end
    
    subgraph API["Voyager API"]
        Client["api/client.py<br/>PlaywrightLinkedinAPI"]
        Search["api/search.py<br/>search_people"]
        Message["api/messaging/send.py<br/>send_message"]
    end
    
    TaskQueue -->|"pop oldest"| Handlers
    HConnect --> Client
    HCheck --> Client
    HFollow --> Client
    Client --> Search
    Client --> Message
```

Each handler resolves a concrete target (Lead or Deal) at execution time via eligibility queries [CLAUDE.md:51-51](). For example, `handle_connect` uses `find_candidate()` to pull the highest-ranked qualified lead for a campaign [linkedin/tasks/connect.py:30-45]().

**Sources:** [docs/architecture.md:62-84](), [linkedin/tasks/scheduler.py:1-100](), [linkedin/daemon.py:23-28]()

---

### Machine Learning System

The ML system uses Bayesian active learning to qualify leads based on profile text and campaign objectives.

| Component | File | Key Logic |
|-----------|------|-----------|
| **Embeddings** | `ml/embeddings.py` | Generates 384-dim vectors using `BAAI/bge-small-en-v1.5` [linkedin/conf.py:80-80](). |
| **Qualifier** | `ml/qualifier.py` | `BayesianQualifier` uses Gaussian Process Regression for selection [CLAUDE.md:41-41](). |
| **Active Learning** | `ml/qualifier.py` | BALD (Bayesian Active Learning by Disagreement) scores for exploration [linkedin/conf.py:77-77](). |
| **LLM Decision** | `pipeline/qualify.py` | Final qualification decisions are always made by the LLM [ARCHITECTURE.md:70-70](). |

The system balances exploitation (selecting leads with high predicted probability) and exploration (selecting leads with high uncertainty/BALD score) [CLAUDE.md:69-71]().

**Sources:** [CLAUDE.md:65-74](), [ARCHITECTURE.md:65-74](), [docs/architecture.md:85-90]()

---

### Data Persistence

OpenOutreach uses a dual-database architecture for operational CRM data and high-dimensional vector storage.

| Storage | Path | Purpose |
|----------|------|---------|
| **SQLite (Django)** | `db.sqlite3` | Primary CRM: Leads, Deals, Tasks, ActionLogs [docs/architecture.md:18-18](). |
| **DuckDB** | `assets/data/analytics.duckdb` | Vector storage for profile embeddings and dbt analytics [docs/architecture.md:21-21](). |
| **File System** | `assets/cookies/` | Browser session persistence (JSON cookies) [CLAUDE.md:42-42](). |
| **File System** | `assets/diagnostics/` | HTML snapshots and screenshots of failures [linkedin/daemon.py:23-28](). |

The `Lead` model stores raw profile JSON and lazily computes embeddings, which are then cached as bytes on the row [CLAUDE.md:43-43]().

**Sources:** [CLAUDE.md:42-43](), [ARCHITECTURE.md:83-100](), [docs/architecture.md:16-27]()

---

## Component Interaction Flow

The following sequence shows how a new lead is discovered and moved through the system:

```mermaid
sequenceDiagram
    participant D as Daemon
    participant S as SearchLane
    participant V as Voyager API
    participant CRM as SQLite (Lead)
    participant ML as ML Pipeline
    
    D->>S: Execute Search Task
    S->>V: search_people(keywords)
    V-->>S: List of Public IDs
    S->>CRM: Create Leads (url_only)
    Note over CRM: set_profile_state(QUALIFIED)
    D->>ML: fetch_qualification_candidates()
    ML->>V: scrape_profile(lead)
    V-->>ML: Profile JSON
    ML->>ML: generate_embedding()
    ML->>CRM: Update Lead (enriched)
    ML->>ML: qualify_lead (LLM)
    ML->>CRM: Create Deal (QUALIFIED)
```

**Sources:** [docs/architecture.md:8-14](), [linkedin/pipeline/qualify.py:12-35](), [linkedin/navigation/utils.py:155-170]()

---

