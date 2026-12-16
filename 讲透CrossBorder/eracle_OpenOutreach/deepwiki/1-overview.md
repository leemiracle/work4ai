<!-- source: DeepWiki mcp.deepwiki.com · repo eracle/OpenOutreach · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CLAUDE.md](CLAUDE.md)
- [LEGAL_NOTICE.md](LEGAL_NOTICE.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/docker.md](docs/docker.md)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to OpenOutreach, covering its purpose as a self-hosted LinkedIn automation platform, core features, and high-level architecture. This overview is intended for developers and technical users who want to understand the system's design before diving into specific components.

For step-by-step setup instructions, see [Getting Started](#2). For detailed architectural deep dives into individual subsystems, see [Architecture](#3). For extending the system, see [Development Guide](#7).

## What is OpenOutreach

OpenOutreach is a **self-hosted, open-source LinkedIn automation tool** designed for B2B lead generation and outreach campaigns. Unlike cloud-based SaaS services or tools that require pre-compiled contact lists, OpenOutreach runs entirely on your own infrastructure and **autonomously discovers** leads based on your product description and target market.

The system automates the complete lead lifecycle:

1. **Autonomous Discovery** - LLM generates LinkedIn search queries from your product description and campaign objective; profiles are also auto-discovered during navigation.
2. **Data Enrichment** - Scrapes comprehensive profile information using LinkedIn's internal Voyager API.
3. **Bayesian Qualification** - A Gaussian Process Regressor on profile embeddings learns which profiles match your ideal customer, using explore/exploit active learning.
4. **Connection Requests** - Sends connection invitations to qualified leads with rate limiting.
5. **Status Detection** - Checks pending connections with exponential backoff.
6. **Follow-up Messaging** - Delivers LLM-personalized messages to accepted connections.
7. **State Tracking** - Maintains persistent workflow state in Django CRM (SQLite) and DuckDB (embeddings/analytics).

OpenOutreach is designed to be **undetectable** by employing Playwright with stealth plugins, randomized delays, and human-like patterns. All operations are **fully resumable** - the daemon can be stopped and restarted at any time without data loss.

**Sources:** [README.md:22-45](), [CLAUDE.md:13-16]()

## Key Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Autonomous Lead Discovery** | No contact lists needed - AI generates search queries | `ml/search_keywords.py` + auto-discovery in `navigation/utils.py` |
| **Bayesian Active Learning** | Gaussian Process model learns ideal customer profile | `linkedin/ml/qualifier.py:BayesianQualifier` |
| **Stealth Browser Automation** | Human-like interactions that evade detection | Playwright + `playwright-stealth` plugins |
| **Voyager API Scraping** | Structured profile data without HTML parsing | `linkedin/api/client.py:PlaywrightLinkedinAPI` |
| **Stateful Pipeline** | Resumable campaigns with Deal stage tracking | `crm/models/deal.py` with `enums.py:ProfileState` |
| **Smart Rate Limiting** | Daily/weekly limits per action type | `linkedin/models.py:LinkedInProfile.can_execute()` |
| **Built-in CRM** | Full data ownership via DjangoCRM | Django Admin UI at `:8000/admin` |
| **Multi-Campaign Support** | Run multiple campaigns with shared resources | `linkedin/daemon.py:run_daemon()` |
| **Dual-Database Architecture** | CRM data in SQLite, embeddings in DuckDB | `db.sqlite3` + `analytics.duckdb` |
| **AI-Powered Messaging** | LLM-generated personalized outreach | Jinja2 templates + `mem0`-style summaries |

**Sources:** [README.md:152-170](), [CLAUDE.md:34-45](), [ARCHITECTURE.md:41-46]()

## System Architecture

### High-Level Component Map

The following diagram maps OpenOutreach's major subsystems to their corresponding code modules and key classes:

```mermaid
graph TB
    subgraph "User_Interface_Layer"
        CLI["manage.py<br/>Entry point"]
        Admin["Django Admin UI<br/>:8000/admin"]
        VNC["VNC Server<br/>:5900 / :6080"]
    end
    
    subgraph "Core_Orchestration"
        Daemon["daemon.py:run_daemon()<br/>Main loop"]
        Onboard["onboarding.py:apply()<br/>Interactive setup"]
        Scheduler["tasks/scheduler.py<br/>Poisson spacing"]
    end
    
    subgraph "Automation_Engine"
        Handlers["tasks/handlers/<br/>handle_connect,<br/>handle_follow_up,<br/>handle_check_pending"]
        Actions["actions/<br/>send_connection_request(),<br/>scrape_profile()"]
        Navigation["navigation/utils.py:goto_page()"]
    end
    
    subgraph "Browser_Automation"
        Session["sessions/account.py:AccountSession<br/>Browser lifecycle"]
        Playwright["Playwright + stealth<br/>Chromium automation"]
        API["api/client.py:PlaywrightLinkedinAPI<br/>Voyager API client"]
    end
    
    subgraph "Machine_Learning"
        Qualify["ml/qualifier.py:BayesianQualifier<br/>PCA + GPR"]
        Embeddings["Lead.get_embedding()<br/>FastEmbed BAAI/bge-small-en-v1.5"]
        Summaries["db/summaries.py<br/>mem0-style JSON facts"]
    end
    
    subgraph "Data_Storage"
        Django_DB[("db.sqlite3<br/>Django SQLite<br/>Lead, Contact, Deal, Task")]
        DuckDB[("analytics.duckdb<br/>profile_embeddings table")]
    end
    
    CLI --> Onboard
    CLI --> Daemon
    Admin --> Django_DB
    VNC --> Playwright
    
    Onboard --> Django_DB
    Daemon --> Handlers
    Daemon --> Scheduler
    
    Handlers --> Actions
    Actions --> Navigation
    Actions --> Session
    
    Session --> Playwright
    Session --> API
    Playwright --> LinkedIn[("linkedin.com")]
    
    Qualify --> Embeddings
    Handlers --> Summaries
    
    Actions --> Django_DB
    Embeddings --> DuckDB
```

**Title:** OpenOutreach System Architecture - Code Entity Map

**Sources:** [CLAUDE.md:34-45](), [ARCHITECTURE.md:5-18](), [ARCHITECTURE.md:47-64]()

### Daemon and Task Execution Flow

OpenOutreach uses a persistent task queue with Poisson-spaced scheduling to mimic human activity windows.

```mermaid
graph TD
    START["manage.py rundaemon"] --> MIGRATE["migrate --no-input"]
    MIGRATE --> SETUP_CRM["setup_crm command"]
    SETUP_CRM --> ONBOARD["onboarding.py:apply()"]
    
    ONBOARD --> DAEMON_INIT["daemon.py:run_daemon()"]
    DAEMON_INIT --> RECONCILE["scheduler.py:reconcile()"]
    
    RECONCILE --> PLANNER["Per-type Planners<br/>plan_connect_window<br/>plan_follow_up_window"]
    PLANNER --> TASK_GEN["Create Task rows<br/>1 immediate + (n-1) Poisson"]
    
    TASK_GEN --> MAIN_LOOP["while True:<br/>Daemon loop"]
    MAIN_LOOP --> ACTIVE_GUARD{"Active Hours?<br/>(conf.py)"}
    
    ACTIVE_GUARD -->|Yes| POP_TASK["Pop oldest due Task"]
    ACTIVE_GUARD -->|No| SLEEP["Sleep until active"]
    
    POP_TASK --> DISPATCH{"Dispatch by type"}
    
    DISPATCH -->|connect| H_CONN["tasks/handle_connect"]
    DISPATCH -->|follow_up| H_FOLLOW["tasks/handle_follow_up"]
    DISPATCH -->|check_pending| H_CHECK["tasks/handle_check_pending"]
    
    H_CONN --> QUAL_CHECK{"QualifyLead LLM"}
    QUAL_CHECK -->|Pass| SEND_CONN["send_connection_request"]
    
    H_FOLLOW --> SUM_GEN["materialize_profile_summary"]
    SUM_GEN --> AGENT["run_follow_up_agent"]
    AGENT --> SEND_MSG["send_follow_up_message"]
    
    SEND_CONN --> RESCHEDULE["reconcile() if queue empty"]
    SEND_MSG --> RESCHEDULE
    RESCHEDULE --> MAIN_LOOP
```

**Title:** Daemon Loop and Task Scheduling Execution Flow

**Sources:** [CLAUDE.md:38-40](), [ARCHITECTURE.md:47-64]()

### Data Model and State Transitions

The system tracks the lifecycle of a target from a raw URL to a completed deal using the `ProfileState` machine.

```mermaid
graph TB
    subgraph "Pre-Deal_Lifecycle"
        URL["Lead (URL only)"]
        ENRICHED["Lead (Enriched)<br/>Voyager scrape"]
        EMBEDDED["Lead (Embedded)<br/>FastEmbed"]
    end
    
    subgraph "CRM_Deal_Stages"
        QUALIFIED["QUALIFIED"]
        READY["READY_TO_CONNECT"]
        PENDING["PENDING"]
        CONNECTED["CONNECTED"]
        COMPLETED["COMPLETED"]
        FAILED["FAILED"]
    end
    
    URL -->|"Lead.get_profile()"| ENRICHED
    ENRICHED -->|"Lead.get_embedding()"| EMBEDDED
    
    EMBEDDED -->|"BayesianQualifier"| QUALIFIED
    QUALIFIED -->|"min_ready_to_connect_prob"| READY
    
    READY -->|"handle_connect"| PENDING
    PENDING -->|"handle_check_pending"| CONNECTED
    CONNECTED -->|"handle_follow_up"| COMPLETED
    
    QUALIFIED -->|LLM Reject| FAILED
    PENDING -->|Timeout/Limit| FAILED
```

**Title:** CRM Data Model and Profile State Machine

**Sources:** [CLAUDE.md:39](), [ARCHITECTURE.md:41-46]()

## Technology Stack

OpenOutreach is built on a modern Python stack with specialized tools for browser automation, machine learning, and CRM data management:

| Category | Technology | Purpose | Key Files |
|----------|-----------|---------|-----------|
| **Language** | Python 3.12+ | Core runtime | [README.md:120]() |
| **Web Framework** | Django 5.x | ORM + Admin UI | [CLAUDE.md:15]() |
| **Browser Automation** | Playwright | Chromium control | [CLAUDE.md:15]() |
| **API Client** | Voyager API | LinkedIn internal data | [linkedin/api/client.py]() |
| **ML Framework** | scikit-learn | Gaussian Process Regressor | [CLAUDE.md:41]() |
| **Embeddings** | FastEmbed | BAAI/bge-small-en-v1.5 | [CLAUDE.md:43]() |
| **CRM Database** | SQLite | Django ORM persistence | [CLAUDE.md:15]() |
| **Analytics Database** | DuckDB | Embeddings + dbt | [CLAUDE.md:42]() |
| **LLM Integration** | PydanticAI | OpenAI/Anthropic/Groq | [CLAUDE.md:42]() |
| **Fact Storage** | mem0 (logic) | Incremental chat summaries | [CLAUDE.md:44]() |

**Sources:** [CLAUDE.md:5-12](), [README.md:152-195]()

## Project Structure

The codebase follows a modular architecture with clear separation of concerns:

```
OpenOutreach/
├── manage.py                        # Entry point (defaults to rundaemon)
├── linkedin/                        # Core package
│   ├── daemon.py                   # Main task loop
│   ├── onboarding.py               # Setup wizard
│   ├── tasks/                      # Scheduling and Handlers
│   │   ├── scheduler.py           # Poisson planning
│   │   └── handlers/              # Task logic
│   ├── actions/                    # Low-level LinkedIn actions
│   ├── ml/                         # Bayesian & LLM logic
│   ├── sessions/                   # Browser/Cookie management
│   ├── api/                        # Voyager API client
│   └── db/                         # Summary & Fact extraction
├── crm/                             # Lead and Deal models
├── chat/                            # ChatMessage persistence
├── analytics/                       # dbt analytics project
├── requirements/                    # Dependency management
├── Dockerfile                      # Playwright + VNC image
└── Makefile                        # Dev commands
```

**Sources:** [CLAUDE.md:34-45](), [ARCHITECTURE.md:75-82]()

## Deployment Options

### Local Python Execution
Recommended for development and contributors.
```bash
make setup    # Install deps, browsers, and migrate
make run      # Start the automation daemon
make admin    # Start the CRM UI at localhost:8000
```
**Sources:** [README.md:113-147](), [Makefile:11-27]()

### Docker Containerized
Recommended for production and 24/7 operation.
```bash
# Run pre-built image
docker run -it -p 5900:5900 -v ~/.openoutreach/data:/app/data ghcr.io/eracle/openoutreach:latest

# Build from source
make up       # Build and start in background
make logs     # Follow automation progress
```
**Sources:** [README.md:61-75](), [docs/docker.md:3-9]()

## Next Steps

- **Setup and Configuration**: See [Getting Started](#2) for installation.
- **Architecture Deep Dive**: See [Architecture](#3) for detailed subsystem documentation.
- **Machine Learning**: See [Machine Learning System](#5) for Bayesian qualification details.

**Sources:** [README.md:1-47]()

---

