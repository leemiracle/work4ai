# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [docs/docker.md](docs/docker.md)
- [linkedin/browser/registry.py](linkedin/browser/registry.py)
- [linkedin/onboarding.py](linkedin/onboarding.py)
- [manage.py](manage.py)

</details>



This page provides an overview of the initial setup process for OpenOutreach and guides you through launching your first automated LinkedIn outreach campaign. It covers the high-level steps and decision points for new users.

For detailed installation instructions, see [Installation](#2.1). For configuration details, see [Configuration](#2.2). For a step-by-step first campaign walkthrough, see [Running Your First Campaign](#2.3).

---

## Prerequisites

Before starting, ensure you have the following:

| Requirement | Details | Example |
|-------------|---------|---------|
| **LinkedIn Account** | Valid email and password | `your.email@example.com` |
| **LLM API Key** | OpenAI, Anthropic, or OpenAI-compatible endpoint | `sk-proj-...` |
| **Product Description** | Description of what you're selling | "Cloud cost optimization platform for DevOps teams" |
| **Target Market** | Who you want to reach | "VP of Engineering at Series B startups" |
| **System Requirements** | Docker (recommended) OR Python 3.12+ | - |

**Sources:** [README.md:49-57]()

---

## Setup Process Overview

```mermaid
graph TB
    Start["User starts OpenOutreach"] --> CheckInstall{"Installation<br/>method?"}
    
    CheckInstall -->|"Docker"| PullImage["docker run with<br/>ghcr.io/eracle/openoutreach:latest"]
    CheckInstall -->|"Local"| CloneRepo["git clone && make setup"]
    
    PullImage --> FirstRun["Execute manage.py<br/>(no args)"]
    CloneRepo --> FirstRun
    
    FirstRun --> Execute["execute_from_command_line()<br/>Defaults to rundaemon"]
    
    Execute --> Onboard["apply(config)<br/>via onboarding.py"]
    
    Onboard --> CheckCampaign{"Campaign<br/>exists?"}
    CheckCampaign -->|"No"| CreateCampaign["_create_campaign()<br/>Name, Docs, Objective"]
    CheckCampaign -->|"Yes"| CheckProfile{"LinkedInProfile<br/>exists?"}
    
    CreateCampaign --> CheckProfile
    
    CheckProfile -->|"No"| CreateAccount["_create_account()<br/>User + LinkedInProfile"]
    CheckProfile -->|"Yes"| CheckLLM{"SiteConfig<br/>LLM keys set?"}
    
    CreateAccount --> CheckLLM
    
    CheckLLM -->|"No"| PromptLLM["collect_from_wizard()<br/>Prompt for LLM provider/key"]
    CheckLLM -->|"Yes"| CheckSeeds{"Seed URLs<br/>provided?"}
    
    PromptLLM --> CheckSeeds
    
    CheckSeeds -->|"Yes"| CreateSeeds["_create_seed_leads()<br/>Create QUALIFIED leads"]
    CheckSeeds -->|"No"| RunDaemon["Daemon Loop"]
    
    CreateSeeds --> RunDaemon
```

**Diagram: Setup and First Run Flow**

This diagram shows the initialization path. The `manage.py` entrypoint [manage.py:20-24]() defaults to the `rundaemon` command, which triggers the onboarding logic in `linkedin/onboarding.py` if the database is uninitialized.

**Sources:** [manage.py:1-25](), [linkedin/onboarding.py:199-220]()

---

## Quick Start Commands

### Docker (Recommended)

The fastest way to get started. Pre-built images are available on GitHub Container Registry.

```bash
# Pull and run with VNC access on port 6080 (web) or 5900 (client)
docker run --pull always -it -p 5900:5900 -p 6080:6080 \
  -v ~/.openoutreach/data:/app/data \
  ghcr.io/eracle/openoutreach:latest
```

The data volume persists the CRM database, cookies, and ML models across container restarts. Open `http://localhost:6080/vnc.html` to watch the automation live.

**Sources:** [README.md:61-75](), [docs/docker.md:3-9]()

### Local Development

For contributors or users who prefer running directly on their machine.

```bash
# Clone repository
git clone https://github.com/eracle/OpenOutreach.git
cd OpenOutreach

# Install dependencies, Playwright browsers, run migrations, bootstrap CRM
make setup

# Run the daemon (interactive onboarding on first run)
make run
```

**Sources:** [README.md:113-136](), [Makefile:11-17]()

---

## Interactive Onboarding Process

The `onboarding.py` module handles the initial configuration of the environment. It uses `missing_keys()` to determine which database records or configuration values are absent.

```mermaid
graph LR
    MissingKeys["missing_keys()"] --> Check1{"Campaign.objects.exists()?"}
    Check1 -->|"No"| Req1["_CAMPAIGN_KEYS:<br/>name, docs, objective, seeds"]
    
    MissingKeys --> Check2{"LinkedInProfile<br/>active=True?"}
    Check2 -->|"No"| Req2["_ACCOUNT_KEYS:<br/>email, password, limits"]
    
    MissingKeys --> Check3{"SiteConfig<br/>LLM set?"}
    Check3 -->|"No"| Req3["_LLM_KEYS:<br/>provider, api_key, model"]
    
    Req1 & Req2 & Req3 --> Wizard["collect_from_wizard()"]
    Wizard --> Apply["apply(config)"]
```

**Diagram: Onboarding Logic**

The onboarding process is idempotent [linkedin/onboarding.py:200](). It will only prompt for missing information. `apply()` is the single write path that creates the necessary Django models and configuration entries.

**Sources:** [linkedin/onboarding.py:70-93](), [linkedin/onboarding.py:100-121](), [linkedin/onboarding.py:199-220]()

---

## Configuration Artifacts

After successful onboarding, the system creates the following persistent artifacts in the data directory (defaulting to `/app/data` in Docker):

| Artifact | Location | Purpose |
|----------|----------|---------|
| **CRM Database** | `db.sqlite3` | SQLite database containing Campaigns, Profiles, Leads, and Deals. |
| **LinkedIn Cookies** | `cookies/` | Playwright browser session cookies to maintain login. |
| **Analytics DB** | `analytics.duckdb` | DuckDB storage for embeddings and dbt analytics models. |
| **ML Models** | `models/` | Persisted Bayesian qualifier (Gaussian Process) state. |

**Sources:** [README.md:71](), [docs/docker.md:11](), [linkedin/onboarding.py:1-9]()

---

## Accessing the System

Once OpenOutreach is running, you can monitor and manage it through several interfaces:

### Command Line Interface (Daemon)
The daemon logs its scheduling decisions, LinkedIn navigation, and AI classifications to the terminal.
```bash
make run
```
**Sources:** [Makefile:16-17]()

### CRM & Admin UI
OpenOutreach includes a full CRM web interface powered by Django.
```bash
# Start the web server
make admin
```
- **Django Admin:** `http://localhost:8000/admin/` (Requires `python manage.py createsuperuser`)
- **CRM Interface:** Accessible via the admin for managing Leads and Contacts.

**Sources:** [README.md:138-150](), [Makefile:22-28]()

### VNC Browser View
To see exactly what the AI is doing on LinkedIn:
- **Web VNC:** `http://localhost:6080/vnc.html`
- **VNC Client:** `localhost:5900`

**Sources:** [README.md:68-73](), [docs/docker.md:21-28]()

---

## Next Steps

After completing the initial setup and starting the daemon, proceed to:

- **[Installation](#2.1)** — Detailed Docker and local installation instructions.
- **[Configuration](#2.2)** — Advanced configuration options, rate limits, and LLM providers.
- **[Running Your First Campaign](#2.3)** — Understanding the daemon loop, monitoring progress, and interpreting CRM data.

For architectural details, see [Architecture](#3). For information on specific components like the qualification system, see [Machine Learning System](#5).

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [compose/linkedin/Dockerfile](compose/linkedin/Dockerfile)
- [compose/linkedin/entrypoint](compose/linkedin/entrypoint)
- [compose/linkedin/start](compose/linkedin/start)
- [data/.gitkeep](data/.gitkeep)
- [linkedin/llm.py](linkedin/llm.py)
- [linkedin/migrations/0007_siteconfig_llm_provider.py](linkedin/migrations/0007_siteconfig_llm_provider.py)
- [linkedin/pipeline/search_keywords.py](linkedin/pipeline/search_keywords.py)
- [local.yml](local.yml)
- [requirements/base.txt](requirements/base.txt)
- [requirements/production.txt](requirements/production.txt)

</details>



## Purpose and Scope

This page provides comprehensive installation instructions for OpenOutreach, covering both **Docker-based** and **local Python** deployment methods. It includes prerequisite requirements, step-by-step setup procedures, dependency installation, and post-installation verification.

OpenOutreach is designed for Python 3.12+ and utilizes Playwright for browser automation. The system is architected to run as a persistent daemon that manages LinkedIn account lifecycles and campaign orchestration.

---

## Installation Methods Overview

OpenOutreach supports two deployment approaches, each suited to different use cases:

| Method | Use Case | Advantages | Considerations |
|--------|----------|------------|----------------|
| **Docker** | Production use, consistent environments | Isolated dependencies, includes VNC/noVNC stack, one-command setup | Requires Docker/Docker Compose |
| **Local Python** | Development, customization, resource-constrained systems | Direct code access, faster iteration, lighter resource footprint | Manual dependency management (Python 3.12) |

### Installation Decision Flow

```mermaid
flowchart TD
    START["Choose Installation Method"]
    
    DOCKER_Q{"Docker/Docker Compose<br/>installed?"}
    PYTHON_Q{"Python 3.12+<br/>available?"}
    VNC_Q{"Need visual<br/>debugging?"}
    DEV_Q{"Planning to<br/>modify code?"}
    
    DOCKER["Docker Installation"]
    LOCAL["Local Python Installation"]
    INSTALL_DOCKER["Install Docker first"]
    INSTALL_PYTHON["Install Python 3.12 first"]
    
    START --> DOCKER_Q
    DOCKER_Q -->|Yes| VNC_Q
    DOCKER_Q -->|No| PYTHON_Q
    
    VNC_Q -->|Yes| DOCKER
    VNC_Q -->|No| DEV_Q
    
    DEV_Q -->|Yes| LOCAL
    DEV_Q -->|No| DOCKER
    
    PYTHON_Q -->|Yes| LOCAL
    PYTHON_Q -->|No| INSTALL_DOCKER
    
    INSTALL_DOCKER --> DOCKER
    INSTALL_PYTHON --> LOCAL
    
    DOCKER --> CONFIG["Run onboarding<br/>(python manage.py rundaemon)"]
    LOCAL --> CONFIG
    
    CONFIG --> RUN["Run application<br/>(make up or python manage.py rundaemon)"]
```

**Sources:** [compose/linkedin/Dockerfile:2-12](), [local.yml:4-21](), [requirements/base.txt:12-12]()

---

## Docker Installation

Docker installation provides a containerized environment with built-in Xvfb and VNC support for visual debugging. The setup uses Docker Compose orchestrated via `local.yml`.

### Prerequisites

The following tools must be installed on your system:

- **Git** - Version control system for cloning the repository
- **Docker** - Container runtime (version 20.10+ recommended)
- **Docker Compose** - Multi-container orchestration tool (version 2.0+ recommended)
- **Make** - Build automation tool (optional but recommended for convenient commands)

### Installation Steps

#### 1. Clone Repository

```bash
git clone https://github.com/eracle/OpenOutreach.git
cd OpenOutreach
```

#### 2. Build and Start Container

Using Docker Compose:
```bash
docker compose -f local.yml up --build
```

This command:
- Builds the image using [compose/linkedin/Dockerfile:1-48]()
- Installs Python 3.12 and `uv` for package management [compose/linkedin/Dockerfile:2-5]()
- Installs production dependencies from [requirements/production.txt:1-2]()
- Installs Playwright Chromium and system dependencies [compose/linkedin/Dockerfile:21-21]()
- Sets up the VNC stack (Xvfb, x11vnc, noVNC) [compose/linkedin/Dockerfile:24-31]()

#### 3. Data Persistence and Permissions

The container uses volume mounting to persist data between runs. The [local.yml:17-18]() file mounts the current directory to `/app`. 

To prevent file permission issues between the host and container, the entrypoint script [compose/linkedin/entrypoint:4-12]() automatically remaps the internal `ubuntu` user's UID/GID to match your host user (defaulting to 1000).

**Sources:** [local.yml:15-18](), [compose/linkedin/entrypoint:1-18](), [compose/linkedin/Dockerfile:34-34]()

### Docker Container Architecture

```mermaid
graph TB
    subgraph "Docker Container (runtime stage)"
        VNC["x11vnc / noVNC<br/>Port 6080"]
        XVFB["Xvfb :99<br/>1920x1080"]
        DAEMON["Django rundaemon<br/>(manage.py)"]
        PLAYWRIGHT["Playwright<br/>Chromium"]
        
        VNC --> XVFB
        XVFB --> PLAYWRIGHT
        DAEMON --> PLAYWRIGHT
    end
    
    subgraph "Host Machine"
        BROWSER["Web Browser<br/>(noVNC UI)"]
        VOLUMES["Mounted Volumes"]
    end
    
    subgraph "Persistent Storage"
        DATA["/app/data/<br/>SQLite & DuckDB"]
    end
    
    BROWSER -->|"localhost:6080"| VNC
    VOLUMES --> DATA
    DAEMON -->|"writes to"| DATA
```

**Sources:** [compose/linkedin/start:8-18](), [compose/linkedin/Dockerfile:24-31](), [local.yml:17-21]()

### Visual Debugging with noVNC

The Docker setup includes a web-based VNC client (noVNC) accessible via your browser.

1. Ensure `ENABLE_VNC=true` is set in your environment (default in [local.yml:14-14]()).
2. Start the container: `docker compose -f local.yml up`.
3. Open `http://localhost:6080` in your host browser.
4. You can now see the Chromium browser instance managed by Playwright in real-time.

**Sources:** [compose/linkedin/start:15-18](), [local.yml:20-20]()

---

## Local Python Installation

Local installation is preferred for developers who want to run the application directly on their host OS.

### Prerequisites

- **Python 3.12** - OpenOutreach requires Python 3.12 [compose/linkedin/Dockerfile:2-2]()
- **uv** - Recommended for dependency management [compose/linkedin/Dockerfile:5-5]()

### Installation Steps

#### 1. Environment Setup

```bash
# Create and activate virtual environment
python3.12 -m venv .venv
source .venv/bin/activate

# Install uv for faster dependency resolution
pip install uv
```

#### 2. Install Dependencies

OpenOutreach relies on several key libraries for its ML and automation capabilities:

```bash
uv pip install -r requirements/production.txt
```

Key dependencies include:
- `Django`: For CRM and configuration management [requirements/base.txt:12-12]()
- `playwright`: For LinkedIn automation [requirements/base.txt:1-1]()
- `fastembed` & `scikit-learn`: For Bayesian qualification [requirements/base.txt:15-16]()
- `pydantic-ai`: For LLM integration [requirements/base.txt:4-4]()

#### 3. Install Playwright Browsers

```bash
playwright install chromium
```

---

## Data Persistence and Volumes

OpenOutreach centralizes all stateful data in the `data/` directory. When using Docker, it is critical to mount this directory to ensure your CRM data, ML models, and browser cookies persist across container restarts.

### Data Flow and Storage Entities

The following diagram maps the high-level storage concepts to the underlying code entities and file system.

```mermaid
graph LR
    subgraph "Code Entity Space"
        CRM["Django Models<br/>(Lead, Contact, Deal)"]
        ML_MODEL["BayesianQualifier<br/>(GPR State)"]
        EMBED["FastEmbed<br/>(DuckDB)"]
        SESS["AccountSession<br/>(Cookies)"]
    end

    subgraph "File System (data/)"
        DB_SQLITE["db.sqlite3"]
        DB_DUCK["embeddings.duckdb"]
        PKL["qualifier.pkl"]
        JSON["cookies.json"]
    end

    CRM --> DB_SQLITE
    ML_MODEL --> PKL
    EMBED --> DB_DUCK
    SESS --> JSON
```

**Sources:** [compose/linkedin/entrypoint:15-16](), [linkedin/llm.py:158-160](), [requirements/base.txt:12-15]()

### Quick Start Commands

| Action | Docker Command | Local Command |
|--------|----------------|---------------|
| **Install** | `docker compose -f local.yml build` | `uv pip install -r requirements/production.txt` |
| **Run Daemon** | `docker compose -f local.yml up` | `python manage.py rundaemon` |
| **Onboarding** | (Runs automatically on first start) | `python manage.py rundaemon` |
| **Run Tests** | `docker compose -f local.yml run --rm app pytest` | `pytest` |

**Sources:** [compose/linkedin/start:22-22](), [local.yml:4-18]()

---

## Verification

After installation, verify that the LLM integration is functional, as this is a core component for search and qualification.

Run the following check to ensure your LLM provider is correctly configured:

```python
from linkedin.llm import get_llm_model
try:
    model = get_llm_model()
    print(f"LLM Provider {model} initialized successfully.")
except Exception as e:
    print(f"LLM Configuration Error: {e}")
```

**Sources:** [linkedin/llm.py:168-174]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crm/migrations/0010_deal_next_check_pending_at.py](crm/migrations/0010_deal_next_check_pending_at.py)
- [docs/architecture.md](docs/architecture.md)
- [docs/configuration.md](docs/configuration.md)
- [docs/default_campaign.md](docs/default_campaign.md)
- [docs/follow_up_agent.md](docs/follow_up_agent.md)
- [docs/testing.md](docs/testing.md)
- [linkedin/browser/registry.py](linkedin/browser/registry.py)
- [linkedin/conf.py](linkedin/conf.py)
- [linkedin/management/commands/onboard.py](linkedin/management/commands/onboard.py)
- [linkedin/migrations/0008_drop_connect_weekly_limit.py](linkedin/migrations/0008_drop_connect_weekly_limit.py)
- [linkedin/onboarding.py](linkedin/onboarding.py)
- [manage.py](manage.py)

</details>



OpenOutreach uses an interactive onboarding process to configure the system on first run. Configuration is stored in Django models and environment variables, eliminating the need for manual YAML file editing.

This page documents the onboarding flow invoked by `apply()` [linkedin/onboarding.py:199-203](), which collects campaign parameters, LinkedIn credentials, LLM API keys, and legal acceptance.

---

## Configuration System Overview

OpenOutreach configuration is split between persistent database records (Campaign and LinkedInProfile models), site-wide settings (SiteConfig), and environment variables for API keys.

**Configuration Flow During Startup**

```mermaid
graph TB
    Start["manage.py startup"]
    Onboard["onboard management command"]
    CheckKeys["missing_keys()"]
    CheckTTY{"Is TTY available?"}
    
    Wizard["collect_from_wizard()<br/>Interactive prompts"]
    Apply["apply(OnboardConfig)"]
    
    Continue["Continue to rundaemon"]
    
    Start --> Onboard
    Onboard --> CheckKeys
    CheckKeys -->|"Missing Fields"| CheckTTY
    CheckTTY -->|"Yes"| Wizard
    CheckTTY -->|"No"| Fail["Exit: Use --non-interactive"]
    
    Wizard --> Apply
    Apply --> Continue
    CheckKeys -->|"None missing"| Continue
```

**Sources:** [linkedin/onboarding.py:70-93](), [linkedin/onboarding.py:100-120](), [manage.py:1-25]()

---

## Interactive Onboarding Process

The onboarding logic checks for existing configuration and prompts only for missing components [linkedin/onboarding.py:70-93]().

**Implementation Details**

The `missing_keys()` function inspects the database to determine which parts of the `OnboardConfig` dataclass need values [linkedin/onboarding.py:70-93]():

```python
def missing_keys() -> set[str]:
    keys: set[str] = set()
    if not Campaign.objects.exists():
        keys |= _CAMPAIGN_KEYS
    if not LinkedInProfile.objects.filter(active=True).exists():
        keys |= _ACCOUNT_KEYS
    cfg = SiteConfig.load()
    if not cfg.llm_provider:
        keys.add("llm_provider")
    # ... checks for api_key and ai_model
    return keys
```

The `apply()` function then performs an idempotent write to the database [linkedin/onboarding.py:199-213]().

**Sources:** [linkedin/onboarding.py:32-51](), [linkedin/onboarding.py:70-93](), [linkedin/onboarding.py:199-213]()

---

## Campaign Configuration

Campaign configuration defines the target audience, product context, and goals used by the LLM for qualification and messaging.

**Campaign Model Fields**

The `Campaign` object stores the following [linkedin/onboarding.py:38-41](), [docs/configuration.md:24-30]():

| Field | Type | Description |
|-------|------|-------------|
| `name` | CharField | Unique identifier for the campaign. |
| `product_docs` | TextField | Product/service description used for LLM context. |
| `campaign_objective` | TextField | Goal used by LLM qualification and follow-up agents. |
| `booking_link` | URLField | Link included in follow-up messages for meeting suggestions. |
| `is_freemium` | BooleanField | If true, uses `KitQualifier` instead of `BayesianQualifier`. |

**Seed Leads**

During onboarding, users can provide a list of LinkedIn URLs. These are parsed and added to the campaign as `QUALIFIED` leads immediately to kickstart the pipeline [linkedin/onboarding.py:183-193]().

**Sources:** [linkedin/onboarding.py:131-142](), [linkedin/onboarding.py:183-193](), [docs/configuration.md:19-30]()

---

## LinkedIn Profile Configuration

LinkedIn profile configuration captures account credentials and safety limits.

**LinkedInProfile Model Fields**

The created `LinkedInProfile` object stores [linkedin/onboarding.py:48-50](), [docs/configuration.md:37-45]():

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `linkedin_username` | CharField | - | LinkedIn login email. |
| `linkedin_password` | CharField | - | LinkedIn password. |
| `active` | BooleanField | `True` | Whether the daemon should use this account. |
| `connect_daily_limit` | IntegerField | 20 | Max connection requests per 24h. |
| `follow_up_daily_limit` | IntegerField | 25 | Max follow-up messages per 24h. |
| `legal_accepted` | BooleanField | `False` | Tracks if the legal notice was accepted. |

**GDPR Location Detection**

On the first run, the system checks the account's country code via the Voyager API. If the location is within a GDPR-protected jurisdiction (EU/EEA, UK, etc.), the `subscribe_newsletter` flag defaults to an opt-in state; otherwise, it is auto-set to `true` [docs/configuration.md:50-60]().

**Sources:** [linkedin/onboarding.py:145-180](), [docs/configuration.md:32-48](), [docs/configuration.md:50-60]()

---

## LLM API Configuration

OpenOutreach supports OpenAI and OpenAI-compatible providers (e.g., Anthropic via proxy, local LLMs).

**LLM Provider Settings**

Settings are stored in the `SiteConfig` model [linkedin/onboarding.py:82-91]():

| Variable | Description |
|----------|-------------|
| `LLM_API_KEY` | API key for the provider. |
| `AI_MODEL` | Model ID (e.g., `gpt-4o`). |
| `LLM_API_BASE` | Base URL (required for `OPENAI_COMPATIBLE` provider). |
| `LLM_PROVIDER` | Enum: `OPENAI`, `ANTHROPIC`, or `OPENAI_COMPATIBLE`. |

**Sources:** [linkedin/onboarding.py:43-46](), [linkedin/onboarding.py:82-91](), [docs/configuration.md:6-17]()

---

## Hardcoded Defaults

Timing and ML parameters are hardcoded in `linkedin/conf.py` to ensure stable "human-like" behavior without requiring manual tuning [linkedin/conf.py:64-78]().

**CAMPAIGN_CONFIG Constants**

| Key | Value | Description |
|-----|-------|-------------|
| `min_action_interval` | 120s | Minimum time between major LinkedIn actions. |
| `min_ready_to_connect_prob` | 0.9 | GP threshold to promote to `READY_TO_CONNECT`. |
| `burst_min_seconds` | 2700s | Minimum work burst (45 mins). |
| `break_min_seconds` | 600s | Minimum break length (10 mins). |
| `embedding_model` | `bge-small-en-v1.5` | FastEmbed model for profile vectors. |

**Sources:** [linkedin/conf.py:64-78](), [docs/configuration.md:62-80]()

---

## Directory Structure and Paths

The system uses a set of standard paths for diagnostics and caches [linkedin/conf.py:12-23]().

| Constant | Path | Purpose |
|----------|------|---------|
| `ROOT_DIR` | Project Root | Base directory for the installation. |
| `DIAGNOSTICS_DIR` | `/tmp/openoutreach-diagnostics` | Stores browser screenshots and logs. |
| `FASTEMBED_CACHE_DIR` | `.cache/fastembed` | Stores local ML embedding models. |
| `PROMPTS_DIR` | `linkedin/templates/prompts` | Location of Jinja2 system prompts. |

**Sources:** [linkedin/conf.py:12-23]()

---

# Page: Running Your First Campaign

# Running Your First Campaign

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [docs/demo.gif](docs/demo.gif)
- [docs/docker.md](docs/docker.md)
- [linkedin/logging.py](linkedin/logging.py)
- [linkedin/management/commands/rundaemon.py](linkedin/management/commands/rundaemon.py)
- [linkedin/pipeline/freemium_pool.py](linkedin/pipeline/freemium_pool.py)
- [linkedin/setup/freemium.py](linkedin/setup/freemium.py)
- [linkedin/setup/seeds.py](linkedin/setup/seeds.py)

</details>



This document walks through starting the daemon, accessing the web interfaces, monitoring browser activity, and understanding the automated workflow that discovers, qualifies, and contacts LinkedIn profiles.

For installation instructions, see [Installation](#2.1). For configuration setup (interactive onboarding), see [Configuration](#2.2). For detailed architecture of the lane system, see [Daemon and Lane System](#3.2). For the profile state machine, see [Profile State Machine](#3.3).

---

## Prerequisites

Before running your first campaign, ensure you have completed:

1.  **Installation**: Either Docker or local Python environment ([Installation](#2.1)).
2.  **Configuration**: Interactive onboarding creates `Campaign` and `LinkedInProfile` via prompts ([Configuration](#2.2)).
3.  **LLM API Key**: `LLM_API_KEY` configured in the database via onboarding or Django Admin.

No target profile lists are required — the system autonomously discovers profiles via LinkedIn search based on your campaign objective.

Sources: [README.md:49-59](), [linkedin/management/commands/rundaemon.py:38-53](), [linkedin/management/commands/rundaemon.py:55-62]()

---

## Starting the Daemon

### Method 1: Docker (Recommended)

Docker provides an isolated environment with VNC access for live browser monitoring. Pre-built images are published to the GitHub Container Registry.

**Quick Start**:
```bash
docker run --pull always -it -p 5900:5900 -p 6080:6080 -v ~/.openoutreach/data:/app/data ghcr.io/eracle/openoutreach:latest
```

This command:
1.  Pulls the latest image from GHCR.
2.  Maps VNC port 5900 and noVNC port 6080.
3.  Mounts a local directory for data persistence (cookies, databases, ML models).
4.  Starts interactive onboarding on first run, then runs the daemon.

**Visual Debugging**:
-   **noVNC**: Open `http://localhost:6080/vnc.html` in your browser.
-   **Native VNC**: Connect a client to `localhost:5900`.

**Build from Source**:
```bash
make up
```
This executes the `up` target in the [Makefile:42-45](), which uses `docker compose` to build and start the service.

### Method 2: Local Python

For development or systems where Docker is unavailable:

**Run Daemon**:
```bash
make run
```
This triggers `python manage.py rundaemon` as defined in [Makefile:16-17]().

### Daemon Entry Point Flow

The `rundaemon` management command handles the initialization sequence before handing control to the main loop.

```mermaid
flowchart TD
    Command["rundaemon.py: Command.handle()"]
    Logging["_configure_logging()<br/>Print Banner"]
    EnsureDB["_ensure_db()<br/>migrate + setup_crm()"]
    Onboard["_ensure_onboarded()<br/>collect_from_wizard()"]
    CreateSession["_create_session()<br/>get_or_create_session()"]
    Newsletter["_ensure_newsletter()<br/>ensure_newsletter_subscription()"]
    RunDaemon["linkedin.daemon: run_daemon(session)"]
    
    Command --> Logging
    Logging --> EnsureDB
    EnsureDB --> Onboard
    Onboard --> CreateSession
    CreateSession --> Newsletter
    Newsletter --> RunDaemon
```

**Daemon Initialization Sequence**

The entry point at [linkedin/management/commands/rundaemon.py:10-21]() performs the following:

1.  **Logging** — `_configure_logging()` sets the level and prints the bold cyan ASCII banner [linkedin/logging.py:12-30]().
2.  **Database** — `_ensure_db()` runs Django migrations and `setup_crm()` to bootstrap the CRM tables [linkedin/management/commands/rundaemon.py:32-36]().
3.  **Onboarding** — `_ensure_onboarded()` checks for missing configuration keys. If a TTY is available, it runs the interactive wizard [linkedin/management/commands/rundaemon.py:38-53]().
4.  **Session Creation** — `_create_session()` retrieves the first active profile and initializes an `AccountSession` with the selected campaign [linkedin/management/commands/rundaemon.py:55-78]().
5.  **Newsletter** — `_ensure_newsletter()` handles GDPR overrides and ensures the account is subscribed to the system's outreach newsletter [linkedin/management/commands/rundaemon.py:80-95]().
6.  **Daemon Loop** — Calls `run_daemon(session)` to start the lane scheduler.

Sources: [linkedin/management/commands/rundaemon.py:10-95](), [Makefile:16-17](), [README.md:61-75](), [linkedin/logging.py:12-30]()

---

## Accessing the Admin UI and CRM

OpenOutreach includes a full web-based CRM powered by Django. This interface allows you to browse Leads, Contacts, Companies, Deals, and monitor campaign progress.

### Creating a Superuser

Before accessing the Admin UI, create an admin account:
```bash
python manage.py createsuperuser
```

### Starting the Web Server

```bash
make admin
```
This starts the Django development server at `http://localhost:8000/admin/` as defined in [Makefile:22-28]().

### CRM Data Model

The system uses a standard CRM structure to track outreach progress:

| Entity | Code Reference | Purpose |
| :--- | :--- | :--- |
| **Lead** | `crm.models.Lead` | Raw profile data (URL, description, public identifier). |
| **Contact** | `crm.models.Contact` | A Lead that has been qualified and promoted. |
| **Deal** | `crm.models.Deal` | Tracks the outreach lifecycle (Stage, Campaign). |
| **Campaign** | `linkedin.models.Campaign` | Defines product docs, objective, and templates. |
| **ActionLog** | `linkedin.models.ActionLog` | Audit trail of actions (connect, message) for rate limiting. |

Sources: [Makefile:22-28](), [linkedin/setup/freemium.py:42-54](), [linkedin/pipeline/freemium_pool.py:19-30](), [linkedin/setup/seeds.py:39-57]()

---

## Understanding the Initial Workflow

OpenOutreach supports two primary ways to seed your first campaign: **Seed Profiles** and **Autonomous Discovery**.

### 1. Seed Profiles (Manual)
If you have a list of specific profiles you want to target immediately, you can provide their URLs. The system creates `QUALIFIED` deals for these profiles, bypassing the ML qualification step for them.

-   **Function**: `create_seed_leads(campaign, public_ids)` in [linkedin/setup/seeds.py:31-64]().
-   **Logic**: Parses URLs into public identifiers, creates a `Lead`, and initializes a `Deal` in the `QUALIFIED` state [linkedin/setup/seeds.py:43-58]().

### 2. Freemium & Autonomous Discovery
For new campaigns, the system uses a "Freemium" model to bootstrap discovery.
-   **Candidate Selection**: `find_freemium_candidate` [linkedin/pipeline/freemium_pool.py:12-49]() prioritizes seed profiles with qualified deals first, then falls back to undiscovered embedded leads.
-   **Ranking**: The `qualifier.rank_profiles()` function [linkedin/pipeline/freemium_pool.py:62-63]() uses the Bayesian model to select the best candidates from the pool.

### The Pipeline State Machine

Profiles progress through stages tracked in the `crm_deal` table.

```mermaid
stateDiagram-v2
    [*] --> QUALIFIED: "Seed Profile or ML Decision"
    QUALIFIED --> PENDING: "ConnectLane sends request"
    PENDING --> CONNECTED: "CheckPendingLane detects acceptance"
    CONNECTED --> COMPLETED: "FollowUpLane sends message"
    
    QUALIFIED: Stage: NEW
    PENDING: Stage: PENDING
    CONNECTED: Stage: CONNECTED
    COMPLETED: Stage: COMPLETED
```

**Workflow Code Entities**:
-   **ConnectLane**: Sends connection requests to `QUALIFIED` deals.
-   **CheckPendingLane**: Monitors `PENDING` deals for acceptance.
-   **FollowUpLane**: Sends personalized messages to `CONNECTED` deals.
-   **QualifyLane**: Uses the `BayesianQualifier` to evaluate `NEW` leads.

Sources: [linkedin/setup/seeds.py:13-64](), [linkedin/pipeline/freemium_pool.py:12-64](), [linkedin/setup/freemium.py:10-38](), [linkedin/management/commands/rundaemon.py:70-76]()

---

## Monitoring and Logs

The system provides detailed logs and a visual interface for monitoring.

### Console Output
The daemon uses a `ColoredFormatter` [linkedin/logging.py:48-56]() to provide readable console output.
-   `[INF]`: General progress (e.g., "Campaign imported").
-   `[WRN]`: Non-critical issues (e.g., "Skipping invalid LinkedIn URL").
-   `[ERR]`: Critical failures that might stop the daemon.

### VNC Monitoring
Using the VNC access provided by Docker [docs/docker.md:21-28](), you can watch the Playwright browser perform actions like:
-   Navigating to profile URLs.
-   Clicking the "Connect" button.
-   Typing follow-up messages.

### Analytics
Analytics data is stored in DuckDB. You can inspect the `profile_embeddings` and `ml_connection_accepted` tables to see how the Bayesian model is learning from your campaign history.

Sources: [linkedin/logging.py:31-58](), [docs/docker.md:21-28](), [linkedin/setup/freemium.py:35-37]()

---

# Page: Architecture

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

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [linkedin/conf.py](linkedin/conf.py)
- [linkedin/daemon.py](linkedin/daemon.py)
- [linkedin/enums.py](linkedin/enums.py)
- [linkedin/ml/hub.py](linkedin/ml/hub.py)

</details>



This document describes the major subsystems of OpenOutreach and their interactions. It provides a high-level technical map of the codebase architecture, identifying the key modules, classes, and data flows that implement LinkedIn automation with Bayesian machine learning.

For detailed information about specific components:
- Configuration and onboarding flow: see [Configuration](#2.2)
- Lane scheduling mechanics: see [Daemon and Lane System](#3.2)
- Profile lifecycle and state transitions: see [Profile State Machine](#3.3)
- Browser lifecycle management: see [Session Management](#3.4)
- Database schemas and file organization: see [Data Persistence](#3.5)

---

## High-Level Architecture

OpenOutreach implements a multi-layered automation system with five major subsystems that operate continuously through a daemon process. The architecture separates concerns between orchestration, execution, browser control, machine learning, and data persistence.

### System Interaction Diagram

```mermaid
graph TB
    subgraph "Core Orchestration Layer"
        manage["manage.py<br/>Entry Point"]
        daemon["daemon.py<br/>run_daemon()"]
        onboard["onboarding.py<br/>ensure_onboarding()"]
        conf["conf.py<br/>CAMPAIGN_CONFIG"]
    end
    
    subgraph "Automation Engine"
        scheduler["tasks/scheduler.py<br/>reconcile()"]
        handlers["tasks/<br/>connect/follow_up/check_pending"]
        actions["actions/<br/>connect/message/scrape/search"]
    end
    
    subgraph "Browser Automation Layer"
        session["sessions/account.py<br/>AccountSession"]
        registry["sessions/registry.py<br/>AccountSessionRegistry"]
        playwright_api["api/voyager.py<br/>PlaywrightLinkedinAPI"]
    end
    
    subgraph "Machine Learning Subsystem"
        qualifier["ml/qualifier.py<br/>BayesianQualifier"]
        hub["ml/hub.py<br/>fetch_kit()"]
        embeddings_mod["ml/embeddings.py<br/>embed_profile()"]
    end
    
    subgraph "Data Storage Layer"
        django_db[("assets/data/crm.db<br/>Django SQLite")]
        duckdb_store[("assets/data/analytics.duckdb<br/>DuckDB")]
        models_field[("Campaign.model_blob<br/>BinaryField")]
        cookies_dir[("assets/cookies/<br/>handle.json")]
    end
    
    manage --> onboard
    manage --> daemon
    onboard --> conf
    daemon --> scheduler
    daemon --> qualifier
    
    scheduler --> handlers
    handlers --> actions
    actions --> session
    session --> registry
    session --> playwright_api
    
    qualifier --> hub
    qualifier --> embeddings_mod
    
    handlers --> django_db
    session --> cookies_dir
    qualifier --> models_field
    qualifier --> duckdb_store
```

**Sources:** [linkedin/daemon.py:1-40](), [linkedin/conf.py:1-80](), [ARCHITECTURE.md:5-18](), [ARCHITECTURE.md:47-64]()

---

## Core Orchestration

The orchestration layer manages system initialization, configuration, and continuous execution through the daemon loop.

### Entry Point: manage.py

The `manage.py` script serves as the Django management entrypoint. The default command is `rundaemon`, which initiates the following sequence:

1. **Configure logging** — Suppresses noisy third-party loggers (playwright, openai, etc.) [ARCHITECTURE.md:12-12]().
2. **Ensure DB** — Runs migrations and `setup_crm` to bootstrap the CRM [ARCHITECTURE.md:13-13]().
3. **Onboard** — Checks for missing configuration and runs the interactive wizard if needed [ARCHITECTURE.md:14-14]().
4. **Session** — Initializes the `AccountSession` and `LinkedInProfile` [ARCHITECTURE.md:16-16]().
5. **Run** — Executes `run_daemon(session)` [ARCHITECTURE.md:18-18]().

### Daemon Loop: daemon.py

The `run_daemon()` function implements the main control loop. It is designed to mimic human rhythms and respect active-hours windows.

| Component | File Location | Purpose |
|-----------|--------------|---------|
| `Heartbeat` | [linkedin/daemon.py:102-119]() | Logs "alive" status every 5 minutes during idle periods. |
| `_HumanRhythmBreak` | [linkedin/daemon.py:138-175]() | Injects random breaks between work bursts (45-65 min work / 10-20 min break) [linkedin/conf.py:74-77](). |
| `run_daemon()` | [linkedin/daemon.py:223-289]() | Pops tasks from the `Task` model queue, dispatches to handlers, and calls `reconcile()` when idle. |

**Sources:** [linkedin/daemon.py:138-289](), [linkedin/conf.py:49-52](), [ARCHITECTURE.md:49-51]()

### Configuration: conf.py

Configuration is managed via hardcoded defaults in `CAMPAIGN_CONFIG` and environment variables.

| Constant | Value | Purpose |
|----------|-------|---------|
| `ACTIVE_START_HOUR` | 9 | Inclusive local hour for daemon activity [linkedin/conf.py:50-50](). |
| `ACTIVE_END_HOUR` | 19 | Exclusive local hour for daemon activity [linkedin/conf.py:51-51](). |
| `CAMPAIGN_CONFIG` | dict | Timing intervals (e.g., `min_action_interval: 120`) and ML defaults [linkedin/conf.py:64-78](). |
| `BROWSER_SLOW_MO` | 200ms | Artificial delay added to Playwright actions [linkedin/conf.py:31-31](). |

**Sources:** [linkedin/conf.py:1-80]()

---

## Automation Engine

The automation engine implements a persistent task queue backed by the Django `Task` model.

### Task Queue and Scheduler

Tasks are "lazy"—they contain only a campaign ID, and the handler resolves the specific target (e.g., which profile to connect to) at execution time [ARCHITECTURE.md:51-51]().

| Task Type | Handler | Eligibility Logic |
|-----------|---------|-------------------|
| `CONNECT` | `handle_connect` | Finds candidates from the pool based on ML scores [ARCHITECTURE.md:61-61](). |
| `CHECK_PENDING` | `handle_check_pending` | Oldest PENDING deal where `next_check_pending_at <= now` [ARCHITECTURE.md:62-62](). |
| `FOLLOW_UP` | `handle_follow_up` | Oldest CONNECTED deal with no recent outgoing message [ARCHITECTURE.md:63-63](). |

The `reconcile(session)` function in `tasks/scheduler.py` is responsible for planning 24-hour windows using Poisson-spaced task insertion [ARCHITECTURE.md:55-55]().

**Sources:** [linkedin/daemon.py:32-36](), [ARCHITECTURE.md:51-64]()

---

## Machine Learning Subsystem

The ML subsystem powers lead qualification using a Gaussian Process Regressor (GPR) and active learning.

### Bayesian Qualification

The `BayesianQualifier` class manages per-campaign models stored as blobs in the database.

```mermaid
graph LR
    input["384-dim embedding<br/>(FastEmbed)"]
    pca["PCA<br/>Dimensionality reduction"]
    scaler["StandardScaler<br/>Normalization"]
    gpr["GaussianProcessRegressor<br/>RBF Kernel"]
    output["P(qualified) + Uncertainty"]
    
    input --> pca --> scaler --> gpr --> output
```

- **Active Learning**: Uses BALD (Bayesian Active Learning by Disagreement) scores to select profiles for qualification [ARCHITECTURE.md:67-67]().
- **Exploration vs. Exploitation**: The system exploits (selects highest probability) when negatives > positives, otherwise it explores (highest uncertainty) [ARCHITECTURE.md:69-69]().
- **Kit Integration**: For "Freemium" campaigns, pre-trained models and configurations are fetched from HuggingFace via `ml/hub.py` [linkedin/ml/hub.py:23-48]().

**Sources:** [linkedin/ml/qualifier.py:1-366](), [linkedin/ml/hub.py:1-115](), [ARCHITECTURE.md:65-73]()

---

## Data Storage Layer

OpenOutreach utilizes a dual-database strategy for operational and analytical data.

### Database Architecture

| Database | Technology | Primary Content |
|----------|------------|-----------------|
| `crm.db` | SQLite (Django) | Leads, Contacts, Deals, Tasks, ActionLogs, Campaigns [ARCHITECTURE.md:77-82](). |
| `analytics.duckdb` | DuckDB | Profile embeddings, dbt staging models, and ML training sets [ARCHITECTURE.md:73-73](). |

### Profile State Machine

The system tracks leads through a linear state machine defined in `enums.py:ProfileState` [linkedin/enums.py:4-10]().

```mermaid
stateDiagram-v2
    [*] --> NEW: URL Discovered
    NEW --> QUALIFIED: ML/LLM Approved
    QUALIFIED --> READY_TO_CONNECT: P(f > 0.5) > 0.9
    READY_TO_CONNECT --> PENDING: Invite Sent
    PENDING --> CONNECTED: Invite Accepted
    CONNECTED --> COMPLETED: Follow-up Sent
    PENDING --> FAILED: Rejected/Timeout
```

**Sources:** [linkedin/enums.py:1-12](), [ARCHITECTURE.md:41-43](), [ARCHITECTURE.md:71-71]()

---

## Browser Automation Layer

The `AccountSession` manages the Playwright lifecycle and cookie-based authentication.

- **Session Persistence**: Cookies are stored in `assets/cookies/{handle}.json` [ARCHITECTURE.md:55-55]().
- **Voyager API**: The `PlaywrightLinkedinAPI` interacts with LinkedIn's internal endpoints to scrape rich profile data, which is then parsed into structured formats [ARCHITECTURE.md:132-132]().
- **Human Emulation**: Includes randomized typing delays (50-200ms) and navigation timeouts [linkedin/conf.py:32-36]().

**Sources:** [linkedin/conf.py:31-37](), [ARCHITECTURE.md:132-132]()

---

# Page: Daemon and Lane System

# Daemon and Lane System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/daemon.py](linkedin/daemon.py)
- [linkedin/logging.py](linkedin/logging.py)
- [linkedin/management/commands/rundaemon.py](linkedin/management/commands/rundaemon.py)
- [linkedin/ml/hub.py](linkedin/ml/hub.py)
- [linkedin/tasks/check_pending.py](linkedin/tasks/check_pending.py)
- [linkedin/tasks/connect.py](linkedin/tasks/connect.py)
- [linkedin/tasks/follow_up.py](linkedin/tasks/follow_up.py)
- [linkedin/tasks/scheduler.py](linkedin/tasks/scheduler.py)
- [tests/tasks/test_tasks.py](tests/tasks/test_tasks.py)
- [tests/test_reconcile.py](tests/test_reconcile.py)
- [tests/test_schedule.py](tests/test_schedule.py)
- [tests/test_scheduler_advanced.py](tests/test_scheduler_advanced.py)

</details>



This document explains the core orchestration system that powers OpenOutreach's continuous automation. The daemon implements a lazy, Poisson-spaced task scheduler that manages LinkedIn actions across multiple campaigns while respecting human-like pacing and active hours.

## Overview

The daemon is a long-running process that executes a continuous loop, coordinating tasks across multiple campaigns. Unlike traditional job queues that store concrete targets (e.g., "Message User X"), OpenOutreach uses a **Lazy Task System**. Each task row in the database carries only a `task_type` and `campaign_id`. The specific target (Lead or Deal) is resolved at the exact moment of execution via eligibility queries.

The main entry point is the `run_daemon` function in [linkedin/daemon.py:216-335](), which initializes the environment and enters an infinite loop.

**Sources**: [linkedin/daemon.py:216-335]()

## Daemon Architecture

### Main Loop and Human Rhythm

The daemon loop operates with two pacing mechanisms:
1.  **Active Hours**: If `ENABLE_ACTIVE_HOURS` is set, the daemon calculates `seconds_until_active()` and sleeps until the next working window (e.g., 09:00 - 17:00) [linkedin/daemon.py:186-213]().
2.  **Human Rhythm Breaks**: The `_HumanRhythmBreak` class injects random breaks between "bursts" of work [linkedin/daemon.py:138-183](). A burst duration is randomly sampled from `CAMPAIGN_CONFIG` [linkedin/daemon.py:151-157]().

```mermaid
graph TB
    Start[["run_daemon(session)"]] --> Init["Initialize:<br/>- BayesianQualifiers<br/>- KitQualifiers<br/>- Heartbeat & Rhythm"]
    Init --> Loop{{"Infinite Loop"}}
    
    Loop --> ActiveCheck{"Active Hours?"}
    ActiveCheck -->|No| SleepActive["Sleep until ACTIVE_START_HOUR"]
    ActiveCheck -->|Yes| Reconcile["reconcile(session):<br/>Plan 24h windows if empty"]
    
    Reconcile --> FetchTask["Fetch next PENDING Task<br/>ordered by scheduled_at"]
    FetchTask --> TaskCheck{"Task found?"}
    
    TaskCheck -->|No| IdleSleep["Sleep 5m (HEARTBEAT_INTERVAL)"]
    TaskCheck -->|Yes| WaitTask["Wait until scheduled_at"]
    
    WaitTask --> Exec["Execute Task Handler:<br/>handle_connect, handle_follow_up,<br/>or handle_check_pending"]
    Exec --> BreakCheck{"Burst finished?"}
    BreakCheck -->|Yes| TakeBreak["Sleep random break<br/>(break_min_seconds)"]
    BreakCheck -->|No| Loop
    TakeBreak --> Loop
```

**Sources**: [linkedin/daemon.py:236-335](), [linkedin/tasks/scheduler.py:156-195]()

### Lazy Task Execution

Tasks are processed by `_HANDLERS` based on their `TaskType` [linkedin/daemon.py:32-36](). Before execution, the daemon marks the task as `RUNNING` and stamps `started_at` [linkedin/daemon.py:313-317]().

| Task Type | Handler Function | Purpose |
| :--- | :--- | :--- |
| `CONNECT` | `handle_connect` | Resolves a candidate and sends a connection request. |
| `CHECK_PENDING` | `handle_check_pending` | Re-checks status of an overdue PENDING deal. |
| `FOLLOW_UP` | `handle_follow_up` | Runs agentic logic for one CONNECTED deal. |

**Sources**: [linkedin/daemon.py:32-36](), [linkedin/tasks/connect.py:57-130](), [linkedin/tasks/follow_up.py:71-126]()

## Scheduling System

### Poisson-Spaced Planning

The `scheduler.py` module is responsible for populating the `Task` table. It uses a conditional Poisson process to space actions across the working portion of a 24-hour horizon [linkedin/tasks/scheduler.py:94-128]().

1.  **Window Calculation**: It calculates the total working seconds in the next 24 hours, accounting for active hour gaps [linkedin/tasks/scheduler.py:85-92]().
2.  **Order Statistics**: It samples `n` uniform positions in the working time and sorts them. This ensures exactly `n` slots are created without overshoot [linkedin/tasks/scheduler.py:114-128]().
3.  **Cold-Start Mitigation**: When planning a window, the first slot is always scheduled for `now` so the pipeline doesn't sit idle for the first interval [linkedin/tasks/scheduler.py:167-169]().

**Sources**: [linkedin/tasks/scheduler.py:9-28](), [linkedin/tasks/scheduler.py:94-128]()

### Reconciliation

The `reconcile(session)` function is the heartbeat of the scheduler [linkedin/tasks/scheduler.py:255-273](). It is called on daemon startup and whenever the task queue is empty.

*   **Stale Task Recovery**: It resets any tasks stuck in `RUNNING` status back to `PENDING` [linkedin/tasks/scheduler.py:257-262]().
*   **Window Planning**: It iterates through all active campaigns and calls per-type planners (`plan_connect_window`, etc.) if no pending tasks of that type exist [linkedin/tasks/scheduler.py:265-273]().

**Sources**: [linkedin/tasks/scheduler.py:255-273](), [linkedin/management/commands/rundaemon.py:20-21]()

## Task Handlers

### Connect Task (`handle_connect`)

The connect handler resolves a candidate at runtime using a `ConnectStrategy` [linkedin/tasks/connect.py:57-62]().
*   **Strategy Selection**: Freemium campaigns use `find_freemium_candidate`, while regular campaigns use the standard pool [linkedin/tasks/connect.py:34-54]().
*   **Status Verification**: It first calls `get_connection_status`. If the profile is already `CONNECTED` or `PENDING`, it updates the state and exits [linkedin/tasks/connect.py:92-98]().
*   **Action**: If qualified, it calls `send_connection_request` and records the action in `ActionLog` [linkedin/tasks/connect.py:101-118]().

**Sources**: [linkedin/tasks/connect.py:57-130]()

### Follow-Up Task (`handle_follow_up`)

This handler manages agentic messaging for profiles in the `CONNECTED` state.
*   **Nudge Cooldown**: It enforces a silence period between nudges that scales with the number of unanswered messages (e.g., 3 days per unanswered message) [linkedin/tasks/follow_up.py:30-48]().
*   **Agentic Decision**: It runs `run_follow_up_agent` which returns a `FollowUpDecision` (action: `send_message`, `mark_completed`, or `wait`) [linkedin/tasks/follow_up.py:95-96]().
*   **Persistence**: If a message is sent, it triggers `sync_conversation` to update local chat history [linkedin/tasks/follow_up.py:112-116]().

**Sources**: [linkedin/tasks/follow_up.py:71-126]()

### Check Pending Task (`handle_check_pending`)

Re-verifies connection status for profiles waiting in the `PENDING` state.
*   **Exponential Backoff**: If a profile is still pending, it doubles the `backoff_hours` on the `Deal` [linkedin/tasks/check_pending.py:38-43]().
*   **State Hook**: Transitioning back to `PENDING` via `set_profile_state` re-stamps `next_check_pending_at` using the new backoff [linkedin/tasks/check_pending.py:71-78]().

**Sources**: [linkedin/tasks/check_pending.py:46-79]()

## Multi-Campaign and Freemium Support

OpenOutreach supports running multiple campaigns simultaneously. The scheduler plans tasks for each campaign independently [linkedin/tasks/scheduler.py:265-273]().

### Freemium Gating
Freemium (partner) campaigns use a "Kit" downloaded from HuggingFace [linkedin/ml/hub.py:26-48](). Their task volume is throttled by the `action_fraction` defined in the kit's `config.json` [linkedin/tasks/scheduler.py:185-186]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        Daemon["linkedin/daemon.py"]
        Scheduler["linkedin/tasks/scheduler.py"]
        ConnectTask["linkedin/tasks/connect.py"]
        FollowUpTask["linkedin/tasks/follow_up.py"]
        CheckTask["linkedin/tasks/check_pending.py"]
        DB_Task[("Task Model")]
    end

    Daemon -- "calls" --> Reconcile["reconcile()"]
    Reconcile -- "creates" --> DB_Task
    Daemon -- "polls" --> DB_Task
    Daemon -- "dispatches to" --> ConnectTask
    Daemon -- "dispatches to" --> FollowUpTask
    Daemon -- "dispatches to" --> CheckTask
```

**Sources**: [linkedin/tasks/scheduler.py:185-186](), [linkedin/ml/hub.py:51-68](), [linkedin/daemon.py:32-36]()

## Diagnostics and Heartbeat

To ensure the daemon is healthy during long idle periods (e.g., waiting for the next scheduled task), it uses a `Heartbeat` class [linkedin/daemon.py:102-119]().
*   **Heartbeat Interval**: Logs an "alive" message every 5 minutes [linkedin/daemon.py:38]().
*   **Failure Diagnostics**: Task execution is wrapped in `failure_diagnostics`, which captures screenshots and page HTML if a handler raises an exception [linkedin/daemon.py:319-322]().

**Sources**: [linkedin/daemon.py:102-134](), [linkedin/daemon.py:319-322]()

---

# Page: Profile State Machine

# Profile State Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crm/migrations/0004_alter_deal_state.py](crm/migrations/0004_alter_deal_state.py)
- [crm/migrations/0009_outcome.py](crm/migrations/0009_outcome.py)
- [crm/models/__init__.py](crm/models/__init__.py)
- [crm/models/deal.py](crm/models/deal.py)
- [crm/models/lead.py](crm/models/lead.py)
- [docs/GDPR_ROADMAP.md](docs/GDPR_ROADMAP.md)
- [docs/profile_lifecycle.md](docs/profile_lifecycle.md)
- [linkedin/actions/status.py](linkedin/actions/status.py)
- [linkedin/db/deals.py](linkedin/db/deals.py)
- [linkedin/migrations/0004_compress_campaign_model_blob.py](linkedin/migrations/0004_compress_campaign_model_blob.py)
- [linkedin/migrations/0005_remove_task_error.py](linkedin/migrations/0005_remove_task_error.py)
- [linkedin/migrations/0006_update_default_limits.py](linkedin/migrations/0006_update_default_limits.py)
- [linkedin/tz_detect.py](linkedin/tz_detect.py)

</details>



## Purpose and Scope

This page documents the profile state machine that tracks LinkedIn profiles through their lifecycle in OpenOutreach, from initial discovery to completion. The system uses a multi-layered state model: **Lead states** (for discovery and qualification) and **Deal states** (for pipeline execution). 

The state machine is driven by the interaction between the Django-based CRM models (`Lead`, `Deal`) and the LinkedIn automation lanes.

---

## State Machine Overview

The profile lifecycle flows from raw URL discovery through enrichment, Bayesian qualification, and finally into a multi-stage sales pipeline.

### Complete State Diagram

```mermaid
stateDiagram-v2
    [*] --> Discovery: "URL extracted via _extract_in_urls"
    Discovery --> Enriched: "Voyager API scrape + FastEmbed"
    Enriched --> QUALIFIED: "LLM Qualification (Accept)"
    Enriched --> FAILED: "LLM Qualification (Reject)"
    
    QUALIFIED --> READY_TO_CONNECT: "GP Confidence Gate (P > threshold)"
    READY_TO_CONNECT --> PENDING: "send_connection_request()"
    
    PENDING --> CONNECTED: "get_connection_status() -> Accepted"
    PENDING --> PENDING: "Exponential Backoff (Still Pending)"
    
    CONNECTED --> COMPLETED: "Follow-up Agent -> mark_completed"
    CONNECTED --> FAILED: "Follow-up Agent -> Error/Rejection"
    
    FAILED --> [*]
    COMPLETED --> [*]
```

**Sources**: [docs/profile_lifecycle.md:5-11](), [linkedin/enums.py:1-20](), [linkedin/db/deals.py:75-117]()

---

## Lead States (Discovery & Enrichment)

Before a "Deal" is created, profiles exist as `Lead` objects. This phase focuses on data gathering and intelligent filtering.

### 1. Discovery & Enrichment
Every time the browser navigates to a page, `_extract_in_urls` identifies LinkedIn profiles. New URLs trigger `_discover_and_enrich`, which performs an atomic Voyager API scrape and generates a 384-dimensional embedding using FastEmbed.

| State | Entity | Storage |
|-------|--------|---------|
| **Discovered** | `Lead` | `linkedin_url`, `public_identifier` [crm/models/lead.py:16-17]() |
| **Enriched** | `Lead` | `urn`, `embedding` (BinaryField) [crm/models/lead.py:18-19]() |

### 2. Bayesian Qualification
Leads are qualified using a hybrid Bayesian strategy. The system uses a Gaussian Process (GP) regressor to select candidates (Exploit vs Explore) but relies on an LLM for the final decision.

- **Accept**: Creates a `Deal` with state `QUALIFIED`. [linkedin/db/deals.py:188]()
- **Reject**: Creates a `Deal` with state `FAILED` and outcome `WRONG_FIT`. [linkedin/db/deals.py:167]()

**Sources**: [docs/profile_lifecycle.md:26-68](), [crm/models/lead.py:74-94](), [linkedin/db/deals.py:146-173]()

---

## Deal States (The Pipeline)

Once a `Lead` is qualified for a specific `Campaign`, a `Deal` is created. Transitions are managed via `set_profile_state`.

### Deal State Definitions

| Enum Value (`ProfileState`) | Purpose | Trigger Action |
|----------------------------|---------|----------------|
| `QUALIFIED` | Initial state after LLM approval. | `create_freemium_deal` [linkedin/db/deals.py:177]() |
| `READY_TO_CONNECT` | Passed the GP confidence gate (P > 0.9). | `promote_to_ready()` [docs/profile_lifecycle.md:72]() |
| `PENDING` | Invitation sent; awaiting acceptance. | `handle_connect()` [docs/profile_lifecycle.md:83]() |
| `CONNECTED` | Connection confirmed. | `get_connection_status()` [linkedin/actions/status.py:90]() |
| `COMPLETED` | Conversation closed by agent. | `run_follow_up_agent()` [docs/profile_lifecycle.md:119]() |
| `FAILED` | Terminal rejection or error. | `set_profile_state(FAILED)` [linkedin/db/deals.py:75]() |

**Sources**: [crm/models/deal.py:31-35](), [linkedin/db/deals.py:10-17](), [docs/profile_lifecycle.md:70-120]()

---

## State Transitions & Logic

Transitions are driven by specific functions that bridge the "Natural Language" business logic to "Code Entity" operations.

### Transition Trigger Map

```mermaid
flowchart TD
    subgraph "Lead Entity Space"
        L_New["Lead Created"]
        L_Emb["Lead.embed_from_profile()"]
    end

    subgraph "Deal Entity Space"
        D_Qual["Deal(state=QUALIFIED)"]
        D_Ready["Deal(state=READY_TO_CONNECT)"]
        D_Pend["Deal(state=PENDING)"]
        D_Conn["Deal(state=CONNECTED)"]
        D_Term["Deal(state=COMPLETED/FAILED)"]
    end

    subgraph "Automation Functions"
        F_Enrich["_discover_and_enrich()"]
        F_Qual["run_qualification()"]
        F_Gate["promote_to_ready()"]
        F_Conn["handle_connect()"]
        F_Status["get_connection_status()"]
        F_Agent["run_follow_up_agent()"]
    end

    L_New --> F_Enrich --> L_Emb
    L_Emb --> F_Qual
    F_Qual -->|LLM Accept| D_Qual
    F_Qual -->|LLM Reject| D_Term
    
    D_Qual --> F_Gate --> D_Ready
    D_Ready --> F_Conn --> D_Pend
    
    D_Pend --> F_Status
    F_Status -->|degree == 1| D_Conn
    F_Status -->|Still Pending| D_Pend
    
    D_Conn --> F_Agent --> D_Term
```

**Sources**: [docs/profile_lifecycle.md:15-120](), [linkedin/db/deals.py:75-117](), [linkedin/actions/status.py:90-113]()

### Connection Status Detection (`get_connection_status`)
This function determines if a `PENDING` profile has moved to `CONNECTED`.
1. **API Check**: Calls `_fetch_degree`. If `degree == 1`, state is `CONNECTED`. [linkedin/actions/status.py:107-109]()
2. **UI Fallback**: If API is ambiguous, `_inspect_ui` looks for the "Pending" button or "Connect" button to differentiate between `PENDING` and `QUALIFIED`. [linkedin/actions/status.py:48-72]()

### Exponential Backoff
Profiles in `PENDING` state use the `Deal.backoff_hours` field. The interval starts at `check_pending_recheck_after_hours` (default 24h) and doubles each time the profile is found still pending. [docs/profile_lifecycle.md:109-113]()

---

## Implementation Details

### The `Deal` Model
The `Deal` model tracks the progress of a `Lead` within a `Campaign`.

```python
class Deal(models.Model):
    lead = models.ForeignKey("Lead", on_delete=models.CASCADE)
    state = models.CharField(max_length=20, choices=ProfileState.choices)
    outcome = models.CharField(max_length=20, choices=Outcome.choices)
    connect_attempts = models.IntegerField(default=0)
    backoff_hours = models.IntegerField(default=0)
    next_check_pending_at = models.DateTimeField(null=True)
```
**Sources**: [crm/models/deal.py:19-45]()

### Terminal Outcomes
When a `Deal` reaches `FAILED` or `COMPLETED`, an `Outcome` is assigned to provide analytics data.

| Outcome | Description |
|---------|-------------|
| `converted` | Target reached (e.g., meeting booked). |
| `wrong_fit` | LLM rejected the lead during qualification. |
| `unresponsive` | Lead never accepted or replied. |
| `not_interested` | Lead explicitly declined. |

**Sources**: [crm/models/deal.py:8-16](), [crm/migrations/0009_outcome.py:5-14]()

### State Transition Hook
The function `set_profile_state` in `linkedin/db/deals.py` is the central authority for transitions. It updates the DB and triggers `on_deal_state_entered(deal)`, which handles task scheduling (e.g., enqueuing a follow-up task when a deal becomes `CONNECTED`).

**Sources**: [linkedin/db/deals.py:75-117]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/template-variables.md](docs/template-variables.md)
- [docs/templating.md](docs/templating.md)
- [linkedin/browser/login.py](linkedin/browser/login.py)
- [linkedin/browser/nav.py](linkedin/browser/nav.py)
- [linkedin/browser/registry.py](linkedin/browser/registry.py)
- [linkedin/browser/session.py](linkedin/browser/session.py)
- [linkedin/db/leads.py](linkedin/db/leads.py)
- [linkedin/onboarding.py](linkedin/onboarding.py)
- [linkedin/setup/self_profile.py](linkedin/setup/self_profile.py)
- [manage.py](manage.py)

</details>



## Purpose and Scope

The Session Management subsystem provides the foundational infrastructure for managing isolated LinkedIn account contexts within OpenOutreach. It handles browser lifecycle management, authentication persistence via cookie data, and account-specific configuration. Each session, represented by the `AccountSession` class, encapsulates a complete operating environment for a single LinkedIn profile, including its Playwright browser state and associated Django `Campaign` context.

**Sources:** [linkedin/browser/session.py:1-35](), [linkedin/browser/registry.py:1-18]()

---

## Core Components

### AccountSession: The Core Session Object

The `AccountSession` class encapsulates all state required to operate a LinkedIn account. Unlike previous versions, it is now tightly integrated with the Django ORM, referencing `LinkedInProfile` and `Campaign` models.

```mermaid
graph TB
    subgraph "AccountSession Composition"
        SESSION["AccountSession (linkedin/browser/session.py)"]
        
        PROFILE["linkedin_profile: LinkedInProfile<br/>(Django Model)"]
        
        USER["django_user: User<br/>(Django Model)"]
        
        BROWSER["Browser State<br/>page, context, browser, playwright<br/>(Playwright Objects)"]
        
        CAMPAIGN["campaign: Campaign<br/>(Active Context)"]
    end
    
    SESSION --> PROFILE
    SESSION --> USER
    SESSION --> BROWSER
    SESSION --> CAMPAIGN
```

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `linkedin_profile` | `LinkedInProfile` | Django model instance containing credentials and cookies [linkedin/browser/session.py:25]() |
| `django_user` | `User` | The Django User associated with the profile [linkedin/browser/session.py:26]() |
| `campaign` | `Campaign` | The active campaign being executed by the daemon [linkedin/browser/session.py:29]() |
| `page` | `Page` | Playwright page object for browser interaction [linkedin/browser/session.py:32]() |
| `context` | `BrowserContext` | Playwright context managing cookies and stealth [linkedin/browser/session.py:33]() |

**Sources:** [linkedin/browser/session.py:23-35]()

---

### AccountSessionRegistry: Session Factory

The `AccountSessionRegistry` manages the lifecycle of `AccountSession` instances, ensuring that only one session exists per `LinkedInProfile` primary key.

```mermaid
graph TB
    A["Daemon / CLI Entry"]
    
    B["get_or_create_session(linkedin_profile)<br/>(linkedin/browser/registry.py)"]
    
    C{"PK in _sessions<br/>cache?"}
    
    D["Return Cached<br/>AccountSession"]
    
    E["Create New<br/>AccountSession"]
    
    F["Store in<br/>_sessions[pk]"]
    
    A --> B
    B --> C
    C -->|Yes| D
    C -->|No| E
    E --> F
    F --> D
```

**Registry Interface:**

| Method | Purpose |
|--------|---------|
| `get_or_create_session` | Returns existing or new `AccountSession` for a profile [linkedin/browser/registry.py:11-18]() |
| `resolve_profile` | Finds a `LinkedInProfile` by username or returns the first active one [linkedin/browser/registry.py:28-36]() |
| `cli_session` | Helper for CLI tools to bootstrap a session with a default campaign [linkedin/browser/registry.py:62-74]() |

**Sources:** [linkedin/browser/registry.py:1-75]()

---

## Browser Lifecycle Management

### Browser Initialization and Login

The `ensure_browser()` method implements lazy initialization. If no browser is active, it triggers the `start_browser_session` sequence.

```mermaid
graph TB
    A["Action Requires Browser"]
    
    B["session.ensure_browser()<br/>(linkedin/browser/session.py)"]
    
    C{"page exists<br/>and not closed?"}
    
    D["_maybe_refresh_cookies()"]
    
    E["start_browser_session()<br/>(linkedin/browser/login.py)"]
    
    F["launch_browser()<br/>(Headless=False + Stealth)"]
    
    G{"Has cookie_data<br/>in DB?"}
    
    H["Load storage_state<br/>Navigate to /feed"]
    
    I["playwright_login()<br/>Manual Login Sequence"]
    
    J["_save_cookies()<br/>Persist to Django DB"]
    
    A --> B
    B --> C
    C -->|Yes| D
    C -->|No| E
    E --> F
    F --> G
    G -->|Yes| H
    G -->|No| I
    I --> J
    H --> D
    J --> D
```

**Implementation Details:**

1. **Launch**: `launch_browser()` starts Chromium with `headless=False` and applies `playwright-stealth` [linkedin/browser/login.py:98-107]().
2. **Authentication**:
   - If `LinkedInProfile.cookie_data` exists, it is loaded as the Playwright `storage_state` [linkedin/browser/login.py:123-127]().
   - If missing or invalid, `playwright_login()` performs a fresh login by typing credentials into `https://www.linkedin.com/login` [linkedin/browser/login.py:69-95]().
3. **Persistence**: Successful logins trigger `_save_cookies()`, which serializes the browser state back into the Django database [linkedin/browser/login.py:110-114]().

**Sources:** [linkedin/browser/login.py:69-149](), [linkedin/browser/session.py:43-52]()

---

### Cookie-Based Authentication Persistence

OpenOutreach maintains authentication by storing the entire Playwright `storage_state` (JSON) in the `LinkedInProfile.cookie_data` field.

- **Validation**: On every browser launch, the system navigates to `/feed/` to verify the session [linkedin/browser/login.py:134-142]().
- **Expiration Check**: `_maybe_refresh_cookies()` inspects the `li_at` cookie expiration timestamp. If expired, it triggers `reauthenticate()` [linkedin/browser/session.py:80-95]().
- **Interstitials**: The system automatically detects and clicks the "Agree to comply" interstitial via `dismiss_comply_gate()` [linkedin/browser/login.py:55-66]().

**Sources:** [linkedin/browser/login.py:55-66](), [linkedin/browser/session.py:80-95]()

---

## Data Flow and Profile Discovery

### Self-Profile Discovery

Upon initial session establishment, the system fetches the authenticated user's own profile data via the Voyager API.

1. **Discovery**: `discover_self_profile()` calls the API with `public_identifier="me"` [linkedin/setup/self_profile.py:24-25]().
2. **Exclusion**: A `Lead` record is created for the user themselves and marked as `disqualified=True` to prevent the automation from accidentally targeting the account owner [linkedin/setup/self_profile.py:33-39]().
3. **Caching**: The profile data is cached in `session.self_profile` for the duration of the session [linkedin/browser/session.py:53-64]().

**Sources:** [linkedin/setup/self_profile.py:10-47](), [linkedin/browser/session.py:53-64]()

### Lead Enrichment Flow

Sessions are used by `discover_and_enrich()` to transform raw URLs into structured `Lead` records.

```mermaid
graph LR
    URL["LinkedIn URL"]
    
    SESSION["AccountSession<br/>(ensure_browser)"]
    
    API["PlaywrightLinkedinAPI<br/>(Voyager)"]
    
    LEAD_DB["create_enriched_lead()<br/>(linkedin/db/leads.py)"]
    
    CRM["crm.Lead<br/>(Django DB)"]
    
    URL --> SESSION
    SESSION --> API
    API --> LEAD_DB
    LEAD_DB --> CRM
```

**Implementation Details:**
- **Voyager Integration**: The session provides the authenticated browser context to `PlaywrightLinkedinAPI` [linkedin/db/leads.py:146-147]().
- **Rate Limiting**: Enrichment includes human-like delays (`random.uniform`) between profile scrapes to avoid detection [linkedin/db/leads.py:168]().

**Sources:** [linkedin/db/leads.py:124-172](), [linkedin/db/leads.py:24-54]()

---

## Session Lifecycle and Cleanup

### Wait and Randomization

The `wait()` method is the primary mechanism for injecting human-like delays. It combines `time.sleep` with Playwright's `wait_for_load_state` to ensure the page is interactive before proceeding.

[linkedin/browser/session.py:66-68]()
```python
def wait(self, min_delay=MIN_DELAY, max_delay=MAX_DELAY):
    random_sleep(min_delay, max_delay)
    self.page.wait_for_load_state("domcontentloaded")
```

### Graceful Shutdown

The `close()` method ensures that browser processes are terminated and Playwright resources are released.

[linkedin/browser/session.py:97-112]()
1. Closes the Playwright `BrowserContext`.
2. Closes the `Browser` instance.
3. Stops the `Playwright` runtime.
4. Resets all internal references to `None`.

**Sources:** [linkedin/browser/session.py:97-121]()

---

# Page: Data Persistence

# Data Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat/migrations/0002_add_linkedin_sync_fields.py](chat/migrations/0002_add_linkedin_sync_fields.py)
- [chat/models.py](chat/models.py)
- [crm/migrations/0001_initial.py](crm/migrations/0001_initial.py)
- [crm/migrations/0005_lead_urn.py](crm/migrations/0005_lead_urn.py)
- [crm/migrations/0006_deal_summaries.py](crm/migrations/0006_deal_summaries.py)
- [crm/migrations/0007_drop_legacy_lead_fields.py](crm/migrations/0007_drop_legacy_lead_fields.py)
- [linkedin/admin.py](linkedin/admin.py)
- [linkedin/diagnostics.py](linkedin/diagnostics.py)
- [linkedin/django_settings.py](linkedin/django_settings.py)
- [linkedin/management/commands/reset_data.py](linkedin/management/commands/reset_data.py)
- [linkedin/migrations/0001_initial.py](linkedin/migrations/0001_initial.py)
- [linkedin/models.py](linkedin/models.py)

</details>



## Purpose and Scope

This document describes OpenOutreach's data persistence layer, which follows a dual-database architecture: a **Django-managed SQLite** database for the CRM, task queue, and configuration, and a **DuckDB**-backed analytics and embedding store. The system also manages file-based assets including session cookies, machine learning model blobs, and diagnostic captures.

For details on the profile lifecycle driven by these databases, see [Profile State Machine (3.3)](). For information on how browser sessions are persisted, see [Session Management (3.4)]().

---

## Database Architecture

OpenOutreach utilizes two primary database engines to balance transactional integrity with analytical performance.

### Dual-Database System

| Database | Engine | Primary Purpose | Location |
| :--- | :--- | :--- | :--- |
| **CRM / Orchestration** | SQLite (Django) | Leads, Deals, Campaigns, Tasks, Action Logs | `data/db.sqlite3` |
| **Embeddings / Analytics** | DuckDB | Profile vector embeddings, dbt models | `data/analytics.duckdb` |

```mermaid
graph TB
    subgraph "Django Persistence (SQLite)"
        CRM_DB["data/db.sqlite3"]
        MODEL_CAMPAIGN["Campaign"]
        MODEL_LEAD["Lead"]
        MODEL_DEAL["Deal"]
        MODEL_TASK["Task"]
        MODEL_LOG["ActionLog"]
    end
    
    subgraph "Analytics & ML (DuckDB)"
        DUCK_DB["data/analytics.duckdb"]
        EMBED_TBL["profile_embeddings"]
        DBT_MODELS["dbt Marts"]
    end

    subgraph "File System Assets"
        ASSET_COOKIES["LinkedInProfile.cookie_data (JSON)"]
        ASSET_MODELS["Campaign.model_blob (Binary)"]
        ASSET_DIAG["diagnostics/ (HTML/PNG)"]
    end

    MODEL_CAMPAIGN -- "ForeignKey" --> MODEL_DEAL
    MODEL_LEAD -- "ForeignKey" --> MODEL_DEAL
    MODEL_LEAD -- "FastEmbed" --> EMBED_TBL
    MODEL_DEAL -- "dbt source" --> DBT_MODELS
```

**Sources:** [linkedin/django_settings.py:65-70](), [linkedin/models.py:59-208]()

---

## Django CRM Schema

The core of the application state is managed via Django models. This layer handles everything from lead qualification status to the rate-limiting logs.

### Core Models

#### `Campaign`
Stores global settings for an outreach effort, including the Bayesian model state.
- `model_blob`: A `BinaryField` storing the serialized Gaussian Process model [linkedin/models.py:68]().
- `seed_public_ids`: Initial profiles used to bootstrap discovery [linkedin/models.py:67]().

#### `Lead` and `Deal`
The CRM logic separates the person (`Lead`) from their status in a specific campaign (`Deal`).
- `Lead.urn`: The unique LinkedIn member identifier used for deduplication [crm/migrations/0005_lead_urn.py:37-41]().
- `Deal.state`: Tracks the progression (e.g., `Qualified`, `Connected`, `Completed`) [crm/migrations/0001_initial.py:70-83]().
- `Deal.chat_summary`: JSON field for LLM-generated conversation insights [crm/migrations/0006_deal_summaries.py:13-17]().

#### `LinkedInProfile`
Manages account-specific data and rate limits.
- `cookie_data`: Stores the Playwright/Voyager session cookies as a `JSONField` [linkedin/models.py:97]().
- `connect_daily_limit`: User-defined cap on daily connection requests [linkedin/models.py:94]().

**Sources:** [linkedin/models.py:20-191](), [crm/migrations/0001_initial.py:17-130]()

---

## Task and Action Persistence

To ensure "human-like" behavior and persistence across restarts, OpenOutreach logs every significant browser action and schedules future work in the database.

### Rate Limiting and Logs
The `ActionLog` model records every `connect` and `follow_up` action [linkedin/models.py:165-181](). The `LinkedInProfile.can_execute` method queries this table to enforce daily limits [linkedin/models.py:104-120]().

### Lane Scheduling
The `Task` model acts as the persistent queue for the Daemon.
- `scheduled_at`: Determines when a lane (e.g., `CheckPending`) should next run [linkedin/models.py:215]().
- `TaskQuerySet.claim_next()`: Retrieves the oldest pending task that is due for execution [linkedin/models.py:197-198]().

**Sources:** [linkedin/models.py:122-138](), [linkedin/models.py:193-218]()

---

## Machine Learning & Embedding Storage

OpenOutreach bridges "Natural Language Space" (profile text) and "Code Entity Space" (Lead IDs) using vector embeddings stored in DuckDB and model blobs in SQLite.

```mermaid
sequenceDiagram
    participant P as Profile Scraper
    participant FE as FastEmbed
    participant DDB as DuckDB (Embeddings)
    participant SQL as SQLite (Campaign)
    
    P->>FE: Profile text (headline, summary)
    FE->>DDB: Generate & Store vector in 'profile_embeddings'
    Note over DDB: Linked by Lead.urn
    
    SQL->>SQL: BayesianQualifier.fit()
    SQL->>SQL: Serialize GPR Model to Binary
    SQL->>SQL: Update Campaign.model_blob
```

### Profile Embeddings
While profile metadata lives in SQLite, high-dimensional vectors (generated via `BAAI/bge-small-en-v1.5`) are stored in DuckDB for efficient similarity searches and qualification [crm/migrations/0001_initial.py:44]().

### Model Persistence
The `BayesianQualifier` uses a Gaussian Process Regressor. To avoid re-training from scratch on every daemon loop, the trained model is pickled and stored in `Campaign.model_blob` [linkedin/models.py:68]().

**Sources:** [linkedin/models.py:68](), [crm/migrations/0001_initial.py:44]()

---

## Diagnostic Persistence

When automation fails, the system captures the browser's state for post-mortem analysis.

### `capture_failure`
The `linkedin/diagnostics.py` module handles emergency persistence:
1. **HTML Snapshot**: Saves `page.content()` to `page.html` [linkedin/diagnostics.py:33]().
2. **Visual Screenshot**: Saves `page.screenshot()` to `screenshot.png` [linkedin/diagnostics.py:38]().
3. **Traceback**: Logs the full Python error stack to `error.txt` [linkedin/diagnostics.py:24]().

These assets are stored in a timestamped folder within the `DIAGNOSTICS_DIR` [linkedin/diagnostics.py:19]().

**Sources:** [linkedin/diagnostics.py:15-42]()

---

## Assets Directory Structure

The `data/` and `media/` directories are the primary volumes for persistence.

```text
/data
├── db.sqlite3           # Django CRM & Orchestration
└── analytics.duckdb     # Embeddings & dbt models
/diagnostics             # Failure captures (HTML/PNG)
/media                   # User-uploaded assets
/staticfiles             # Collected Django static files
```

**Sources:** [linkedin/django_settings.py:68-80](), [linkedin/diagnostics.py:10-19]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/actions/__init__.py](linkedin/actions/__init__.py)
- [linkedin/tasks/__init__.py](linkedin/tasks/__init__.py)

</details>



## Purpose and Scope

This page documents the major functional components that implement LinkedIn automation in OpenOutreach. These components work together to discover, qualify, and contact leads through a coordinated pipeline of actions.

For high-level system architecture and how components interact with external systems, see [Architecture](#3). For specific implementation details of the machine learning qualification system, see [Machine Learning System](#5). For message rendering and AI content generation, see [Message Personalization](#6).

---

## Component Architecture Overview

OpenOutreach's core automation functionality is organized into five major subsystems that work together to execute the lead generation pipeline:

```mermaid
graph TB
    subgraph "Daemon Orchestration"
        Daemon["daemon.py<br/>run_daemon()"]
        LaneSchedule["LaneSchedule<br/>next_run tracking"]
    end
    
    subgraph "Lane System"
        ConnectLane["lanes/connect.py<br/>ConnectLane"]
        FollowUpLane["lanes/follow_up.py<br/>FollowUpLane"]
        CheckPendingLane["lanes/check_pending.py<br/>CheckPendingLane"]
        QualifyLane["lanes/qualify.py<br/>QualifyLane"]
        SearchLane["lanes/search.py<br/>SearchLane"]
    end
    
    subgraph "Action Modules"
        Connect["actions/connect.py<br/>send_connection_request()"]
        Message["actions/message.py<br/>send_follow_up_message()"]
        Status["actions/connection_status.py<br/>get_connection_status()"]
        Scrape["actions/profile.py<br/>scrape_profile()"]
        Search["actions/search.py<br/>search_people()"]
    end
    
    subgraph "Browser & API"
        Session["sessions/account.py<br/>AccountSession"]
        Navigation["navigation/utils.py<br/>goto_page()<br/>auto-discovery"]
        API["api/voyager.py<br/>PlaywrightLinkedinAPI"]
    end
    
    subgraph "Data Layer"
        CRM["db/crm_profiles.py<br/>Lead/Contact/Deal CRUD"]
        Models["models.py<br/>Campaign<br/>LinkedInProfile<br/>ActionLog"]
    end
    
    Daemon --> LaneSchedule
    Daemon --> ConnectLane
    Daemon --> FollowUpLane
    Daemon --> CheckPendingLane
    Daemon --> QualifyLane
    Daemon --> SearchLane
    
    ConnectLane --> Connect
    FollowUpLane --> Message
    CheckPendingLane --> Status
    QualifyLane --> Scrape
    SearchLane --> Search
    
    Connect --> Session
    Message --> Session
    Status --> Session
    Scrape --> Session
    Search --> Session
    
    Session --> Navigation
    Session --> API
    
    Connect --> CRM
    Message --> CRM
    Status --> CRM
    Scrape --> CRM
    
    CRM --> Models
```

**Diagram: Core Component Module Structure**

The components are organized into five layers:

| Layer | Purpose | Key Modules |
|-------|---------|-------------|
| **Daemon Orchestration** | Continuous loop that schedules and executes lanes across multiple campaigns | `daemon.py` |
| **Lane System** | Priority-scheduled action lanes that implement the lead pipeline | `lanes/*.py` (5 lane types) |
| **Action Modules** | Low-level LinkedIn interactions (connect, message, scrape, search) | `actions/*.py` |
| **Browser & API** | Session management, navigation utilities, Voyager API client | `sessions/`, `navigation/`, `api/` |
| **Data Layer** | CRM data model and database operations | `db/crm_profiles.py`, `models.py` |

**Sources:** `daemon.py`, `lanes/connect.py`, `lanes/follow_up.py`, `lanes/check_pending.py`, `lanes/qualify.py`, `lanes/search.py`, `actions/connect.py`, `actions/message.py`, `sessions/account.py`, `db/crm_profiles.py`

---

## Daemon Orchestration

The daemon is the central orchestrator that runs continuously, scheduling and executing lanes across multiple campaigns. It implements a priority-based scheduling system with rate limiting and failure diagnostics.

```mermaid
graph TB
    Start["run_daemon(session)"]
    Init["Initialize:<br/>- Build BayesianQualifier per campaign<br/>- Create LaneSchedule objects<br/>- Setup lane dicts"]
    
    Loop["Main Loop"]
    Time["Get current time"]
    
    CampSelect["For each campaign:<br/>Check action_fraction gating"]
    
    Major["Execute Major Lanes:<br/>1. ConnectLane<br/>2. CheckPendingLane<br/>3. FollowUpLane"]
    
    GapCheck{"Gap-filling<br/>conditions?"}
    GapQualify["QualifyLane.execute()"]
    GapSearch["SearchLane.execute()"]
    
    Reschedule["Reschedule lanes<br/>(add jitter)"]
    Sleep["Sleep 1 second"]
    
    Analytics["Periodic analytics rebuild<br/>(dbt run)"]
    Promo["Log promotional messages<br/>(rotating)"]
    
    Start --> Init
    Init --> Loop
    Loop --> Time
    Time --> CampSelect
    CampSelect --> Major
    Major --> GapCheck
    GapCheck -->|"Time available"| GapQualify
    GapQualify --> GapSearch
    GapCheck -->|"No time"| Reschedule
    GapSearch --> Reschedule
    Reschedule --> Sleep
    Sleep --> Analytics
    Analytics --> Promo
    Promo --> Loop
```

**Diagram: Daemon Main Loop Flow**

### Key Classes and Functions

**`daemon.py:LaneSchedule`**
- Tracks `next_run` timestamp for each major lane (Connect, CheckPending, FollowUp).
- `reschedule()` method adds ±20% random jitter to `min_action_interval` for human-like timing.
- One `LaneSchedule` instance per campaign.

**`daemon.py:run_daemon()`**
Main orchestration function:
1. Builds `BayesianQualifier` instances per campaign via `_build_qualifiers()`.
2. Creates `LaneSchedule` objects for each campaign's three major lanes.
3. Initializes per-campaign dictionaries for `QualifyLane` and `SearchLane`.
4. Enters continuous loop that:
   - Executes scheduled major lanes when `next_run` <= current time.
   - Fills gaps with `QualifyLane` and `SearchLane` when time available.
   - Wraps all lane executions in `failure_diagnostics()` context manager.
   - Rebuilds analytics periodically via `_rebuild_analytics()`.

### Multi-Campaign Support

The daemon supports running multiple campaigns simultaneously with two campaign types:

| Campaign Type | Gating Mechanism | Use Case |
|---------------|------------------|----------|
| **Regular** | Inverse probabilistic gating (skips with probability = `max(partner.action_fraction)`) | Primary campaigns you create |
| **Partner** | Probabilistic gating (executes with probability = `campaign.action_fraction`) | Hub-imported campaigns |

Partner campaigns have `is_partner=True` and use a shared `BayesianQualifier` with no persistent model file. Regular campaigns each get their own persistent model at `assets/models/campaign_{id}_model.joblib`.

For details, see [Campaign Orchestration](#4.1).

**Sources:** `daemon.py`

---

## Lane System

Lanes are independent action modules that execute specific steps in the lead pipeline. The daemon schedules lanes based on priority and timing constraints.

### Lane Types and Priorities

| Priority | Lane | Module | Scheduling | Rate Limit |
|----------|------|--------|------------|------------|
| 1 (Highest) | **Connect** | `lanes/connect.py` | Fixed interval | `connect_daily_limit`, `connect_weekly_limit` |
| 2 | **CheckPending** | `lanes/check_pending.py` | Fixed interval | None (read-only) |
| 3 | **FollowUp** | `lanes/follow_up.py` | Fixed interval | `follow_up_daily_limit` |
| Gap-filler | **Qualify** | `lanes/qualify.py` | When time available | None (internal only) |
| Gap-filler (Lowest) | **Search** | `lanes/search.py` | When qualify idle | None (discovery only) |

### Lane Execution Flow

```mermaid
sequenceDiagram
    participant Daemon as daemon.py
    participant Lane as Lane Instance
    participant Session as AccountSession
    participant Action as Action Module
    participant RateLimit as LinkedInProfile
    participant CRM as crm_profiles.py
    
    Daemon->>Lane: execute(session, campaign)
    Lane->>Session: Set session.campaign
    Lane->>RateLimit: can_execute(action_type)?
    RateLimit-->>Lane: True/False
    
    alt Rate limit OK
        Lane->>Action: Call action function
        Action->>Session: Browser/API operations
        Action-->>Lane: Result
        Lane->>CRM: Update profile state
        Lane->>RateLimit: record_action(action_type, campaign)
    else Rate limit exhausted
        Lane->>RateLimit: mark_exhausted(action_type)
        Lane-->>Daemon: Skip execution
    end
```

**Diagram: Lane Execution Sequence**

For details, see [LinkedIn Actions](#4.2).

**Sources:** `daemon.py`, `lanes/connect.py`, `lanes/follow_up.py`, `lanes/check_pending.py`, `lanes/qualify.py`, `lanes/search.py`

---

## Action Modules

Action modules in `actions/` implement low-level LinkedIn interactions. Each action is a standalone function that receives an `AccountSession` and returns a result.

### Action Module Map

```mermaid
graph LR
    subgraph "actions/"
        connect["connect.py<br/>send_connection_request()"]
        message["message.py<br/>send_follow_up_message()"]
        status["connection_status.py<br/>get_connection_status()"]
        scrape["profile.py<br/>scrape_profile()"]
        search["search.py<br/>search_people()"]
    end
    
    subgraph "Dependencies"
        nav["navigation/utils.py<br/>goto_page()<br/>human_type()"]
        api["api/voyager.py<br/>PlaywrightLinkedinAPI"]
        tmpl["templates/renderer.py<br/>render_template()"]
    end
    
    connect --> nav
    message --> nav
    message --> tmpl
    status --> nav
    scrape --> api
    search --> nav
```

**Diagram: Action Module Dependencies**

### Action Implementation Patterns

**Dual Strategy Pattern** (Connect, Message):
Both `send_connection_request()` and `send_follow_up_message()` implement two strategies with fallback:
1. **Primary strategy** - Direct UI interaction (button clicks).
2. **Fallback strategy** - Alternative path (More menu, direct messaging URL).

**Status Detection Hierarchy**:
1. **Fast path** - Trust `connection_degree == 1` from profile data.
2. **UI text inspection** - Look for "Pending", "1st", "1st degree" in page text.
3. **Button detection** - Presence of "Connect" button → NEW state.

For details, see [LinkedIn Actions](#4.2).

**Sources:** `actions/connect.py`, `actions/message.py`, `actions/connection_status.py`, `actions/profile.py`, `actions/search.py`, `navigation/utils.py`

---

## Navigation & Browser Control

The navigation system provides utilities for browser interaction, URL navigation, and profile discovery. It sits between high-level actions and low-level Playwright operations.

### Core Navigation Utilities

**`goto_page(session, action, expected_url_pattern)`**
Primary navigation function with auto-discovery:
1. Navigate to URL and wait for page load.
2. Extract `/in/` URLs from page content via `_extract_in_urls()`.
3. Enrich discovered profiles via `_enrich_new_urls()` (rate-limited, scrapes via Voyager API, creates Lead records).

**`human_type(locator, text)`**
Types text with human-like delays (random 50-200ms per keystroke) to prevent bot detection.

For details, see [Navigation & Browser Control](#4.3).

**Sources:** `navigation/utils.py`

---

## API Integration

The `PlaywrightLinkedinAPI` class provides structured access to LinkedIn's internal Voyager API, enabling reliable profile data extraction without brittle HTML parsing.

### Voyager API Client

The API client resolves URN references from the `included` array in Voyager responses to build flat dictionaries containing:
- Basic info (name, headline, location).
- Positions and Education history.
- Skills, languages, and certifications.

For details, see [API Integration](#4.4).

**Sources:** `api/voyager.py`, `actions/profile.py`

---

## Database Layer

The database layer provides a clean interface to the Django CRM models, abstracting database operations from business logic.

### Data Model Overview

```mermaid
erDiagram
    Campaign ||--o{ Deal : "tracks"
    Campaign ||--o{ ActionLog : "records"
    LinkedInProfile ||--o{ ActionLog : "executes"
    
    Lead ||--o| Contact : "promotes to"
    Contact ||--|| Deal : "has one"
    
    Lead {
        string website "LinkedIn URL"
        text description "JSON profile data"
        bool disqualified
    }
    
    Deal {
        FK contact_id
        FK stage_id "Maps to ProfileState"
    }
    
    LinkedInProfile {
        int connect_daily_limit
        int follow_up_daily_limit
    }
    
    ActionLog {
        string action_type
        datetime created_at
    }
```

**Diagram: CRM Data Model (Core Tables)**

### Profile State Synthesis

`get_profile()` derives state from multiple sources:
1. **Deal exists** → return Deal stage as state.
2. **No Deal, Lead.disqualified=True** → return FAILED state.
3. **No Deal, Lead exists** → return implicit "enriched" state.

For details, see [Database Layer](#4.5).

**Sources:** `db/crm_profiles.py`, `models.py`

---

# Page: Campaign Orchestration

# Campaign Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/conf.py](linkedin/conf.py)
- [linkedin/daemon.py](linkedin/daemon.py)
- [linkedin/ml/hub.py](linkedin/ml/hub.py)
- [linkedin/pipeline/pools.py](linkedin/pipeline/pools.py)
- [linkedin/pipeline/qualify.py](linkedin/pipeline/qualify.py)
- [linkedin/pipeline/ready_pool.py](linkedin/pipeline/ready_pool.py)
- [tests/test_action_log.py](tests/test_action_log.py)
- [tests/test_pools.py](tests/test_pools.py)
- [tests/test_qualify.py](tests/test_qualify.py)
- [tests/test_ready_pool.py](tests/test_ready_pool.py)

</details>



## Purpose and Scope

Campaign Orchestration in OpenOutreach manages the continuous execution of LinkedIn outreach tasks. Unlike simple script-based automation, the system uses a **lane-based scheduling algorithm** that balances high-priority follow-ups with discovery tasks. The orchestration layer handles rate limiting via an `ActionLog`, implements human-like pacing through `_HumanRhythmBreak`, and uses a Bayesian machine learning loop to intelligently qualify leads before connection.

Key orchestration components include:
- **Daemon Loop**: The primary execution heart that manages active hours and task dispatching.
- **Lane System**: Specialized task generators (Connect, FollowUp, CheckPending, etc.).
- **Probabilistic Gating**: GP-based confidence thresholds for promoting leads.
- **Rate Limiting**: Per-profile daily caps and action exhaustion tracking.

---

## Daemon and Human Rhythm

The `Daemon` class manages the lifecycle of a campaign run, including active-hour scheduling and "human-rhythm" pacing to avoid detection.

### Active Hours and Heartbeats
The daemon respects `ENABLE_ACTIVE_HOURS` and `ACTIVE_TIMEZONE` settings. It enters a sleep state outside the window defined by `ACTIVE_START_HOUR` and `ACTIVE_END_HOUR` [linkedin/conf.py:49-52](). To ensure the system remains responsive, it uses `sleep_with_heartbeat`, which wakes every 60 seconds to log an "alive" status [linkedin/daemon.py:121-132]().

### Human-Rhythm Breaks
To mimic human behavior, the system groups tasks into "bursts". The `_HumanRhythmBreak` class tracks these bursts:
1. **Burst Duration**: A random interval between 45 and 65 minutes [linkedin/conf.py:74-75]().
2. **Break Duration**: After a burst, the daemon sleeps for 10 to 20 minutes [linkedin/conf.py:76-77]().
3. **Reset**: The timer resets after idle gaps (like active-hour pauses) to ensure the burst reflects actual work time [linkedin/daemon.py:158-161]().

**Sources:** [linkedin/daemon.py:138-175](), [linkedin/conf.py:49-78]()

---

## Lane Scheduling Algorithm

The orchestration engine uses a prioritized lane system to decide which action to take next. This prevents "starvation" of critical tasks like follow-ups while ensuring a steady stream of new leads.

**Diagram: Lane Priority and Data Flow**

```mermaid
flowchart TD
    subgraph "High Priority"
        L1["FollowUpLane<br/>(TaskType.FOLLOW_UP)"]
    end
    
    subgraph "Standard Priority"
        L2["CheckPendingLane<br/>(TaskType.CHECK_PENDING)"]
    end
    
    subgraph "Gap Filling (Discovery)"
        L3["ConnectLane<br/>(TaskType.CONNECT)"]
    end

    DB[("Django DB<br/>ActionLog / Deal")] --> L1
    DB --> L2
    DB --> L3

    L1 --> Dispatcher{"Daemon Dispatcher"}
    L2 --> Dispatcher
    L3 --> Dispatcher

    Dispatcher -->|"ActionLog.can_execute?"| Execute["Execute Action"]
    Execute -->|"record_action()"| DB
```

**Sources:** [linkedin/daemon.py:32-36](), [linkedin/models.py:Task.TaskType]()

### Priority Queues
1. **Follow-Up (Highest)**: Profiles in the `CONNECTED` state with pending messages are prioritized to keep conversations warm.
2. **Check Pending**: Verifies if sent connection requests have been accepted. This is capped by `CHECK_PENDING_DAILY_CAP` to avoid excessive profile visits [linkedin/conf.py:59]().
3. **Connect (Gap Filling)**: When no high-priority tasks exist, the system performs new outreach.

---

## Bayesian Qualification Pipeline

The `ConnectLane` does not simply pull from a static list. It uses a chained generator pattern to discover, qualify, and promote leads based on ML confidence.

### The Chained Source Pattern
The system uses three generators in `linkedin/pipeline/pools.py` to manage lead flow:

| Generator | Responsibility | Logic |
|-----------|----------------|-------|
| `search_source` | **Discovery** | Yields keywords from `run_search()` [linkedin/pipeline/pools.py:85-91](). |
| `qualify_source` | **Qualification** | Pulls from search, uses LLM to label leads, and updates the `BayesianQualifier` [linkedin/pipeline/pools.py:94-126](). |
| `ready_source` | **Promotion** | Pulls from qualify; uses the GP model to find leads with $P(ready) > 0.9$ [linkedin/pipeline/ready_pool.py:20-57](). |

### Probabilistic Gating
The `_needs_search` function implements an adaptive threshold for searching. In **exploit mode** (when negative labels > positive labels), it forces more searching if no candidate in the current pool meets the threshold $threshold = \max(0, base - 1/\sqrt{n_{obs}})$ [linkedin/pipeline/pools.py:34-82]().

**Sources:** [linkedin/pipeline/pools.py:1-161](), [linkedin/pipeline/ready_pool.py:20-68]()

---

## Rate Limiting and ActionLog

Rate limiting is enforced via the `ActionLog` model and the `LinkedInProfile` methods. This ensures the bot stays within safe LinkedIn limits.

### Daily Limits
Limits are configured during onboarding and stored in the database [linkedin/conf.py:41-42]().
- `can_execute(action_type)`: Checks if the number of actions in the last 24 hours is below the profile's limit [tests/test_action_log.py:12-24]().
- `mark_exhausted(action_type)`: If a "weekly limit reached" warning is detected from LinkedIn, the daemon marks that action type as exhausted until the next calendar day [tests/test_action_log.py:61-79]().

### Action Logging
Every successful action is recorded via `record_action(action_type, campaign)`. This creates an `ActionLog` entry which is used for both rate limiting and the analytics pipeline [tests/test_action_log.py:110-120]().

**Sources:** [linkedin/models.py:ActionLog](), [tests/test_action_log.py:1-120]()

---

## Partner (Freemium) Campaigns

OpenOutreach supports "Freemium" or partner campaigns via the `linkedin/ml/hub.py` module. These campaigns allow users to import pre-configured outreach kits.

### Kit Orchestration
1. **Download**: The system downloads a "campaign kit" from HuggingFace, containing a `model.joblib` and `config.json` [linkedin/ml/hub.py:26-49]().
2. **Probabilistic Gating**: These kits include an `action_fraction`. The orchestrator uses this to probabilistically decide whether to perform an action, allowing for "freemium" tiers where only a fraction of leads are processed [linkedin/ml/hub.py:57-65]().
3. **Pre-trained Models**: Unlike regular campaigns that start with a "cold" GP model, partner campaigns use the `load_kit_model` to provide immediate intelligent filtering [linkedin/ml/hub.py:71-87]().

**Sources:** [linkedin/ml/hub.py:1-115]()

---

# Page: LinkedIn Actions

# LinkedIn Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/actions/__init__.py](linkedin/actions/__init__.py)
- [linkedin/actions/connect.py](linkedin/actions/connect.py)
- [linkedin/actions/message.py](linkedin/actions/message.py)
- [linkedin/actions/profile.py](linkedin/actions/profile.py)
- [linkedin/actions/search.py](linkedin/actions/search.py)

</details>



## Purpose and Scope

This page provides an overview of the **action modules** that perform specific LinkedIn operations. Actions are the tactical layer of OpenOutreach, executing discrete tasks such as searching for profiles, scraping data, sending connection requests, checking status, and sending messages. Each action is implemented as a standalone function that accepts a session context and profile data, then returns a `ProfileState` indicating the outcome.

For detailed documentation of individual actions, see:
- Profile search: [Profile Search](#4.2.1)
- Profile scraping: [Profile Scraping](#4.2.2)
- Connection requests: [Connection Requests](#4.2.3)
- Connection status detection: [Connection Status Detection](#4.2.4)
- Follow-up messaging: [Follow-up Messaging](#4.2.5)

For information about how actions are orchestrated in campaigns, see [Campaign Orchestration](#4.1). For details on session management, see [Session Management](#3.4).

---

## Action Architecture

Actions are the primary interface between campaign logic and LinkedIn platform operations. They encapsulate all interaction logic—whether browser automation or API calls—and expose a consistent interface to the orchestration layer.

### Action Module Overview

```mermaid
graph TB
    subgraph "linkedin/actions/"
        SEARCH["search.py<br/>search_people()"]
        SCRAPE["profile.py<br/>scrape_profile()"]
        CONNECT["connect.py<br/>send_connection_request()"]
        STATUS["status.py<br/>get_connection_status()"]
        MESSAGE["message.py<br/>send_raw_message()"]
    end
    
    subgraph "Input Layer"
        SESSION_OBJ["AccountSession<br/>(page, self_profile)"]
        PROFILE_DICT["Profile Dict<br/>(url, public_identifier, urn)"]
    end
    
    subgraph "Execution Layer"
        NAV["Navigation Utils<br/>goto_page(), human_type()"]
        API["PlaywrightLinkedinAPI<br/>Voyager client"]
        BROWSER["Playwright Page<br/>Browser automation"]
    end
    
    subgraph "Output Layer"
        STATE["ProfileState Enum<br/>(QUALIFIED, PENDING, CONNECTED, etc)"]
        EXCEPTIONS["Action Exceptions<br/>(SkipProfile, ReachedConnectionLimit)"]
    end
    
    SESSION_OBJ --> SEARCH
    SESSION_OBJ --> SCRAPE
    SESSION_OBJ --> CONNECT
    SESSION_OBJ --> STATUS
    SESSION_OBJ --> MESSAGE
    
    PROFILE_DICT --> SEARCH
    PROFILE_DICT --> SCRAPE
    PROFILE_DICT --> CONNECT
    PROFILE_DICT --> STATUS
    PROFILE_DICT --> MESSAGE
    
    SEARCH --> NAV
    CONNECT --> NAV
    STATUS --> NAV
    MESSAGE --> NAV
    
    SCRAPE --> API
    MESSAGE --> API
    
    NAV --> BROWSER
    API --> BROWSER
    
    SEARCH --> STATE
    SCRAPE --> STATE
    CONNECT --> STATE
    STATUS --> STATE
    MESSAGE --> STATE
    
    CONNECT --> EXCEPTIONS
```

**Sources:** [linkedin/actions/connect.py:37-40](), [linkedin/actions/message.py:66-66](), [linkedin/actions/search.py:98-98](), [linkedin/actions/profile.py:13-13]()

### Common Action Signature Pattern

All actions follow a consistent function signature pattern, typically accepting the active session and a dictionary representing the target profile.

| Component | Type | Purpose |
|-----------|------|---------|
| **Input: `session`** | `AccountSession` | The active browser session and authenticated context |
| **Input: `profile`** | `Dict[str, Any]` | Contains profile data (`url`, `public_identifier`, `urn`, etc.) |
| **Output: Return** | `ProfileState` or `bool` | Indicates resulting state or success/failure |
| **Output: Exceptions** | `SkipProfile`, `ReachedConnectionLimit` | Signals specific stop conditions to the caller |

Example from `send_connection_request`:
[linkedin/actions/connect.py:37-40]()

```python
def send_connection_request(
        session: "AccountSession",
        profile: Dict[str, Any],
) -> ProfileState:
```

**Sources:** [linkedin/actions/connect.py:37-40](), [linkedin/actions/message.py:66-66]()

---

## State Transition Responsibilities

Each action is responsible for transitioning profiles between specific states in the campaign state machine.

```mermaid
stateDiagram-v2
    direction LR
    
    [*] --> QUALIFIED: "Lead qualified by ML"
    
    QUALIFIED --> PENDING: "send_connection_request()<br/>Request sent"
    QUALIFIED --> QUALIFIED: "send_connection_request()<br/>Button not found"
    
    PENDING --> CONNECTED: "get_connection_status()<br/>Accepted"
    PENDING --> PENDING: "get_connection_status()<br/>Still pending"
    
    CONNECTED --> COMPLETED: "send_raw_message()<br/>Success"
    CONNECTED --> CONNECTED: "send_raw_message()<br/>Failed"
    
    COMPLETED --> [*]
```

**State Transition Table:**

| Action | Input State | Success State | Failure/Stay State | Notes |
|--------|---------------|---------------|---------------|-------|
| `scrape_profile` | `DISCOVERED` | `ENRICHED` | - | Uses Voyager API for data extraction |
| `send_connection_request` | `QUALIFIED` | `PENDING` | `QUALIFIED` | Transitions to `PENDING` on click |
| `get_connection_status` | `PENDING` | `CONNECTED` | `PENDING` | Polls profile page for status |
| `send_raw_message` | `CONNECTED` | `COMPLETED` | `CONNECTED` | Terminal state for the outreach loop |

**Sources:** [linkedin/actions/connect.py:49-59](), [linkedin/actions/message.py:66-71]()

---

## Core Action Modules

OpenOutreach implements five primary action categories:

### 1. Profile Search (`search_people`)
**Module:** `linkedin/actions/search.py`

Navigates to LinkedIn People search results using keyword queries. It includes logic for pagination and opportunistic lead discovery via `extract_in_urls`.
- **Key Function:** `search_people(session, keyword, page)` [linkedin/actions/search.py:98-98]()
- **Details:** See [Profile Search](#4.2.1)

### 2. Profile Scraping (`scrape_profile`)
**Module:** `linkedin/actions/profile.py`

Enriches a profile by fetching full structured data through the `PlaywrightLinkedinAPI` (Voyager).
- **Key Function:** `scrape_profile(session, profile)` [linkedin/actions/profile.py:13-13]()
- **Details:** See [Profile Scraping](#4.2.2)

### 3. Connection Requests (`send_connection_request`)
**Module:** `linkedin/actions/connect.py`

Performs the UI automation to click "Connect". It tries direct buttons first, then falls back to the "More" menu.
- **Key Function:** `send_connection_request(session, profile)` [linkedin/actions/connect.py:37-37]()
- **Detection:** Automatically detects weekly invitation limits [linkedin/actions/connect.py:62-65]().
- **Details:** See [Connection Requests](#4.2.3)

### 4. Connection Status (`get_connection_status`)
**Module:** `linkedin/actions/status.py` (referenced as `linkedin.actions.status` in imports)

Determines if a profile is currently `PENDING`, `CONNECTED`, or available to `CONNECT`.
- **Details:** See [Connection Status Detection](#4.2.4)

### 5. Follow-up Messaging (`send_raw_message`)
**Module:** `linkedin/actions/message.py`

Sends messages to 1st-degree connections. It primarily uses a direct URL thread navigation strategy [linkedin/actions/message.py:81-104]() and falls back to the Voyager API [linkedin/actions/message.py:122-140]() if UI automation fails.
- **Key Function:** `send_raw_message(session, profile, message)` [linkedin/actions/message.py:66-66]()
- **Details:** See [Follow-up Messaging](#4.2.5)

---

## Resource Access and Resilience

Actions interact with LinkedIn through the `AccountSession`, which provides the Playwright `page` and authentication context.

### Selector Robustness
The messaging module uses "Selector Fallback Chains" to handle LinkedIn's frequent UI A/B testing and class renaming.
[linkedin/actions/message.py:15-42]()

### Error Handling
Actions use specific exceptions to signal state to the orchestration lanes:
- `ReachedConnectionLimit`: Raised when LinkedIn's weekly popup appears [linkedin/actions/connect.py:65-65]().
- `SkipProfile`: Raised when a specific profile cannot be processed (e.g., error toast on page) [linkedin/actions/connect.py:80-80]().

**Sources:** [linkedin/actions/connect.py:11-34](), [linkedin/actions/message.py:15-42]()

---

## Summary

LinkedIn Actions provide the tactical implementation for the OpenOutreach system. They are designed to be:
1. **Resilient**: Using selector chains and fallback navigation strategies.
2. **Stealthy**: Utilizing `human_type` and `session.wait()` to mimic human behavior.
3. **Dual-Mode**: Combining browser automation (Playwright) with internal API calls (Voyager) where appropriate.

For technical details on any specific action, refer to its respective child page.

**Sources:** [linkedin/actions/connect.py:1-120](), [linkedin/actions/message.py:1-155](), [linkedin/actions/search.py:1-158](), [linkedin/actions/profile.py:1-62]()

---

# Page: Profile Search

# Profile Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/actions/profile.py](linkedin/actions/profile.py)
- [linkedin/actions/search.py](linkedin/actions/search.py)
- [linkedin/api/client.py](linkedin/api/client.py)
- [linkedin/exceptions.py](linkedin/exceptions.py)
- [linkedin/pipeline/search.py](linkedin/pipeline/search.py)
- [linkedin/templates/prompts/search_keywords.j2](linkedin/templates/prompts/search_keywords.j2)

</details>



## Purpose and Scope

This page documents the **Profile Search** subsystem, which discovers new LinkedIn profiles by executing keyword-based searches through LinkedIn's People search interface. The system generates diverse search queries using an LLM, paginates through results, and automatically extracts profile URLs for enrichment.

For profile data extraction after discovery, see [Profile Scraping](#4.2.2). For the qualification process that determines which discovered profiles to contact, see [Bayesian Qualification](#5.1).

---

## Overview

Profile search operates as a **gap-filler lane** — the lowest-priority action in the daemon loop. It fires only when:
1. The qualification lane has no profiles to process.
2. The pipeline needs refilling (insufficient qualified profiles).

The search system maintains a persistent queue of LLM-generated search keywords in the database, cycles through them to discover new profiles, and automatically refills the queue when exhausted. Profile URLs discovered during search navigation are automatically enriched through the auto-discovery mechanism.

**Sources:** [linkedin/pipeline/search.py:13-52](), [linkedin/actions/search.py:98-106]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Daemon Orchestration"
        Daemon["daemon.py<br/>run_daemon()"]
        Schedule["LaneSchedule<br/>gap-filler logic"]
    end
    
    subgraph "Search Lane"
        SearchLane["SearchLane<br/>linkedin/lanes/search.py"]
        RunSearch["run_search()<br/>linkedin/pipeline/search.py"]
    end
    
    subgraph "Search Keyword Management"
        SearchKeywordModel["SearchKeyword<br/>linkedin/models.py"]
        GenerateKW["generate_search_keywords()<br/>linkedin/pipeline/search_keywords.py"]
        Template["search_keywords.j2<br/>linkedin/templates/prompts/"]
        LLM["ChatOpenAI<br/>temperature=0.7"]
    end
    
    subgraph "LinkedIn Search Execution"
        SearchPeople["search_people()<br/>linkedin/actions/search.py"]
        InitSearch["_initiate_search()"]
        Paginate["_paginate_to_next_page()"]
        GotoPage["goto_page()<br/>linkedin/browser/nav.py"]
    end
    
    subgraph "Auto-Discovery"
        ExtractURLs["extract_in_urls()<br/>linkedin/browser/nav.py"]
        DiscoverEnrich["discover_and_enrich()<br/>linkedin/db/leads.py"]
        VoyagerAPI["PlaywrightLinkedinAPI<br/>linkedin/api/client.py"]
    end
    
    subgraph "Data Persistence"
        CRM_DB[("crm.db<br/>SQLite")]
        Keywords_Table["SearchKeyword table<br/>(campaign, keyword, used)"]
    end
    
    Daemon --> Schedule
    Schedule --> SearchLane
    SearchLane --> RunSearch
    
    RunSearch --> SearchKeywordModel
    SearchKeywordModel --> Keywords_Table
    Keywords_Table --> CRM_DB
    
    RunSearch -->|"exhausted"| GenerateKW
    GenerateKW --> Template
    Template --> LLM
    LLM --> RunSearch
    
    RunSearch --> SearchPeople
    SearchPeople --> InitSearch
    InitSearch --> GotoPage
    SearchPeople --> Paginate
    Paginate --> GotoPage
    
    SearchPeople --> ExtractURLs
    ExtractURLs --> DiscoverEnrich
    DiscoverEnrich --> VoyagerAPI
    DiscoverEnrich --> CRM_DB
```

**Sources:** [linkedin/pipeline/search.py:13-52](), [linkedin/actions/search.py:68-106](), [linkedin/api/client.py:39-63]()

---

## Search Execution Logic

The search process is triggered by the `run_search` function within the pipeline layer. It manages the lifecycle of search keywords and delegates the browser interaction to the action layer.

### Execution Flow

```mermaid
flowchart TD
    Start["run_search(session)"] --> CheckKeywords{"Unused keywords<br/>exist in DB?"}
    
    CheckKeywords -->|No| GenerateNew["generate_search_keywords()<br/>exclude used keywords"]
    GenerateNew --> BulkCreate["SearchKeyword.bulk_create()<br/>ignore_conflicts=True"]
    BulkCreate --> FetchKeyword
    
    CheckKeywords -->|Yes| FetchKeyword["Fetch first unused keyword"]
    
    FetchKeyword --> MarkUsed["Mark keyword.used=True<br/>keyword.used_at=now()"]
    MarkUsed --> ExecuteSearch["search_people(keyword, page=1)"]
    
    ExecuteSearch --> Navigate["_initiate_search()<br/>goto_page()"]
    Navigate --> AutoDiscover["extract_in_urls()<br/>Find /in/ URLs on page"]
    AutoDiscover --> DiscoverEnrich["discover_and_enrich()<br/>scrape + create Leads"]
    
    DiscoverEnrich --> End["Return keyword"]
```

**Sources:** [linkedin/pipeline/search.py:13-52](), [linkedin/actions/search.py:98-106]()

---

## LinkedIn People Search

The core search functionality is implemented in `search_people()`, which performs direct navigation to LinkedIn's People search interface using keyword parameters.

### Search URL Construction

The function `_initiate_search` constructs a direct URL to LinkedIn's People search results.

```mermaid
sequenceDiagram
    participant Pipeline as run_search()
    participant Action as search_people()
    participant Init as _initiate_search()
    participant Nav as goto_page()
    
    Pipeline->>Action: keyword="B2B Sales"
    Action->>Init: keyword
    Init->>Init: urlencode keywords & origin
    Init->>Nav: URL: /search/results/people/?keywords=B2B+Sales...
    Nav-->>Init: Page Loaded
    Init-->>Action: Success
    Action->>Action: extract_in_urls(session.page)
    Action->>Action: discover_and_enrich(session, urls)
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `keywords` | Search term | The query string (e.g. "B2B Sales") |
| `origin` | `GLOBAL_SEARCH_HEADER` | LinkedIn tracking parameter |
| Base URL | `https://www.linkedin.com/search/results/people/` | People search endpoint |

**Sources:** [linkedin/actions/search.py:68-79]()

### Pagination

Pagination is handled by the `_paginate_to_next_page` function, which manipulates the `page` query parameter in the current URL.

[linkedin/actions/search.py:82-95]()

```python
def _paginate_to_next_page(session: "AccountSession", page_num: int):
    page = session.page
    current = urlparse(page.url)
    params = parse_qs(current.query)
    params["page"] = [str(page_num)]
    new_url = current._replace(query=urlencode(params, doseq=True)).geturl()

    goto_page(
        session,
        action=lambda: page.goto(new_url),
        expected_url_pattern="/search/results/",
        error_message="Pagination failed"
    )
```

Each page navigation triggers `discover_and_enrich`, ensuring all visible profiles are captured.

**Sources:** [linkedin/actions/search.py:82-95](), [linkedin/actions/search.py:102-106]()

---

## Search Keyword Management

Search keywords are generated dynamically using an LLM (typically via `generate_search_keywords`) to ensure the discovery of diverse prospects matching the campaign's context.

### SearchKeyword Model

Keywords are stored in the Django database via the `SearchKeyword` model.

**Key Fields:**
- `keyword`: The search string.
- `used`: Boolean flag indicating if the search has been performed.
- `used_at`: Timestamp of execution.
- `campaign`: Foreign key to the associated `Campaign`.

**Sources:** [linkedin/pipeline/search.py:17-48]()

### LLM-Based Generation

When the `SearchKeyword` queue for a campaign is empty, the system calls `generate_search_keywords`. This function uses the `search_keywords.j2` prompt template.

**Prompt Inputs:**
- `product_docs`: Context about the product being promoted. [linkedin/templates/prompts/search_keywords.j2:4]()
- `campaign_objective`: The goal of the outreach. [linkedin/templates/prompts/search_keywords.j2:7]()
- `exclude_keywords`: List of previously used keywords to avoid repetition. [linkedin/templates/prompts/search_keywords.j2:19-23]()

**Sources:** [linkedin/pipeline/search.py:21-37](), [linkedin/templates/prompts/search_keywords.j2:1-23]()

---

## Auto-Discovery and Enrichment

Profile discovery is integrated into the search process. Every time a search result page is loaded, the system extracts all LinkedIn profile URLs (`/in/` slugs) and processes them.

### Discovery Pipeline

1. **`extract_in_urls(page)`**: Uses CSS selectors or regex to find all links matching the profile pattern. [linkedin/actions/search.py:105]()
2. **`discover_and_enrich(session, urls)`**: Checks if the URLs are new to the database. If they are, it creates a `Lead` and triggers a scrape. [linkedin/actions/search.py:65]()
3. **`scrape_profile(session, profile)`**: Uses the `PlaywrightLinkedinAPI` to fetch full profile details via the Voyager API. [linkedin/actions/profile.py:13-27]()

### Profile Redirect Handling

LinkedIn occasionally redirects old profile slugs to new ones. The search module includes logic to detect and update these slugs in the database to maintain data integrity.

[linkedin/actions/search.py:37-46]()

```python
def _detect_profile_redirect(session, old_public_id: str) -> str | None:
    new_id = url_to_public_id(unquote(session.page.url))
    if new_id and new_id != old_public_id:
        logger.info("Profile redirect: %s → %s", old_public_id, new_id)
        return new_id
    return None
```

**Sources:** [linkedin/actions/search.py:37-46](), [linkedin/actions/search.py:29-34]()

---

## Simulation of Human Behavior

For specific profile navigation where search simulation is required (to avoid direct URL "footprints"), the `_simulate_human_search` function performs a search for the person's name and attempts to find the specific profile in the results.

[linkedin/actions/search.py:109-157]()

**Workflow:**
1. Reconstruct `full_name` from profile data.
2. Call `_initiate_search` with the name.
3. Iterate through results (up to `max_pages_to_scan`).
4. Look for the `public_identifier` in the `href` of profile links using `SELECTORS["profile_links"]`.
5. If found, it indicates the profile is reachable via search.

**Sources:** [linkedin/actions/search.py:109-157](), [linkedin/actions/search.py:12-15]()

---

## CLI and Testing

The `search.py` and `profile.py` modules can be executed directly for testing individual components of the search and scraping pipeline.

**Search Test:**
```bash
python -m linkedin.actions.search --profile <public_id>
```
*Navigates to the profile and runs discovery on the page.* [linkedin/actions/search.py:161-180]()

**Scrape Test:**
```bash
python -m linkedin.actions.profile --profile <public_id> --save-fixture
```
*Scrapes the profile via API and optionally saves the raw JSON to `fixtures/`.* [linkedin/actions/profile.py:39-62]()

**Sources:** [linkedin/actions/search.py:161-180](), [linkedin/actions/profile.py:39-62]()

---

# Page: Profile Scraping

# Profile Scraping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/actions/profile.py](linkedin/actions/profile.py)
- [linkedin/actions/search.py](linkedin/actions/search.py)
- [linkedin/api/client.py](linkedin/api/client.py)
- [linkedin/api/voyager.py](linkedin/api/voyager.py)
- [linkedin/exceptions.py](linkedin/exceptions.py)
- [linkedin/pipeline/search.py](linkedin/pipeline/search.py)
- [tests/api/test_voyager.py](tests/api/test_voyager.py)
- [tests/db/test_lazy_enrichment.py](tests/db/test_lazy_enrichment.py)

</details>



## Purpose and Scope

This document explains the **profile scraping** subsystem within OpenOutreach, which extracts structured data from LinkedIn profiles using the Voyager API. Profile scraping is the enrichment phase that occurs after profile discovery (see [Profile Search](#4.2.1)) and before qualification or connection actions.

The scraping process transforms a raw LinkedIn profile URL into structured JSON containing:
- Full name, headline, summary, and public identifier.
- Work positions, companies, and education history.
- Connection distance (e.g., `DISTANCE_2`) and numerical degree (e.g., `2`).
- Geographic metadata and industry information.

**Sources:** [linkedin/actions/profile.py:1-27](), [linkedin/api/voyager.py:1-76]()

---

## System Architecture

The profile scraping system consists of three primary layers:

```mermaid
graph TB
    subgraph "Action Layer"
        SCRAPE["scrape_profile()<br/>linkedin/actions/profile.py"]
    end
    
    subgraph "API Client Layer"
        API["PlaywrightLinkedinAPI<br/>linkedin/api/client.py"]
        GET_PROFILE["get_profile()"]
    end
    
    subgraph "Parsing Layer"
        VOYAGER["parse_linkedin_voyager_response()<br/>linkedin/api/voyager.py"]
        DATACLASS["LinkedInProfile<br/>Internal validation"]
    end
    
    subgraph "Session & Browser"
        SESSION["AccountSession"]
        PAGE["Playwright Page"]
    end
    
    subgraph "LinkedIn API"
        ENDPOINT["/voyager/api/identity/dash/profiles<br/>decorationId=FullProfileWithEntities-91"]
    end
    
    SCRAPE --> SESSION
    SCRAPE --> API
    API --> GET_PROFILE
    API --> PAGE
    
    GET_PROFILE --> ENDPOINT
    ENDPOINT --> VOYAGER
    VOYAGER --> DATACLASS
    
    DATACLASS --> SCRAPE
    
    SESSION --> PAGE
```

**Diagram: Profile Scraping Architecture - Code Entity Mapping**

The scraping flow begins when `scrape_profile()` is called with an `AccountSession` and a profile dictionary. The function ensures the browser is ready and instantiates a `PlaywrightLinkedinAPI` client. The client executes a `fetch()` call inside the browser context to LinkedIn's Voyager API endpoint, receives a complex JSON response, and passes it to `parse_linkedin_voyager_response()`.

**Sources:** [linkedin/actions/profile.py:13-27](), [linkedin/api/client.py:39-152](), [linkedin/api/voyager.py:194-211]()

---

## The scrape_profile Function

The primary entry point for profile enrichment is `scrape_profile()` in `linkedin/actions/profile.py`.

### Function Signature

```python
def scrape_profile(session: AccountSession, profile: dict)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `session` | `AccountSession` | The active browser session for the LinkedIn account |
| `profile` | `dict` | Dictionary containing at least a `"url"` key |

**Returns:** Tuple of `(profile, data)` where `profile` is the parsed dictionary and `data` is the raw Voyager JSON.

### Execution Flow

The function performs the following steps:
1. **Browser Check**: Calls `session.ensure_browser()` to confirm the Playwright context is alive [linkedin/actions/profile.py:17]().
2. **Throttling**: Executes `session.wait()` to maintain human-like interaction timing [linkedin/actions/profile.py:18]().
3. **API Client**: Instantiates `PlaywrightLinkedinAPI` using the session [linkedin/actions/profile.py:20]().
4. **Enrichment**: Calls `api.get_profile(profile_url=url)` which handles the network request and initial parsing [linkedin/actions/profile.py:23]().

**Sources:** [linkedin/actions/profile.py:13-27]()

---

## PlaywrightLinkedinAPI Client

The `PlaywrightLinkedinAPI` class in `linkedin/api/client.py` manages HTTP requests to LinkedIn's internal Voyager API by executing them *inside* the browser context.

### Transport Mechanism

Unlike standard HTTP libraries, the client uses `page.evaluate()` to run a `fetch()` command within the LinkedIn page [linkedin/api/client.py:79-93](). This ensures:
- All browser-injected headers (e.g., `x-li-track`, `user-agent`) are included.
- Cookies are automatically handled by the browser.
- The request appears to originate from a real user action.

### Header Construction

The client manually extracts the `JSESSIONID` from the browser context to populate the `csrf-token` header, required for Voyager API validation [linkedin/api/client.py:51-63]().

### get_profile Method

The `get_profile()` method constructs the request to the Voyager identity endpoint:
- **Endpoint**: `https://www.linkedin.com/voyager/api/identity/dash/profiles` [linkedin/api/client.py:144]().
- **Decoration**: `FullProfileWithEntities-91` is used to retrieve comprehensive profile data [linkedin/api/client.py:137]().
- **Retries**: Uses `tenacity` to retry on `IOError` with exponential backoff [linkedin/api/client.py:121-126]().

### Connection Degree Detection

A specialized method `get_connection_degree()` uses a lightweight decoration (`TopCardSupplementary-120`) to specifically fetch the relationship status (1st, 2nd, or 3rd degree) when full profile data is not required [linkedin/api/client.py:154-182]().

**Sources:** [linkedin/api/client.py:39-183]()

---

## Voyager API Response Parsing

The `parse_linkedin_voyager_response()` function in `linkedin/api/voyager.py` transforms LinkedIn's URN-heavy JSON into a clean dictionary.

### Parsing Logic

LinkedIn's Voyager API returns a "normalized" response where entities are stored in an `included` array and referenced by URNs.

1. **Reference Resolution**: `_resolve_references()` builds a map of `urn -> entity` for O(1) lookup [linkedin/api/voyager.py:82-88]().
2. **Dereferencing**: `_resolve_star_field()` resolves fields prefixed with `*` (e.g., `*company`) into their full objects [linkedin/api/voyager.py:91-98]().
3. **Entity Extraction**:
    - **Positions**: `_enrich_position()` resolves company names and URNs [linkedin/api/voyager.py:116-127]().
    - **Education**: `_enrich_education()` resolves school entities [linkedin/api/voyager.py:130-139]().
    - **Relationship**: `_extract_connection_info()` parses the `memberRelationshipUnion` to determine connection distance [linkedin/api/voyager.py:155-168]().

### Data Structures

The parser uses internal dataclasses (`LinkedInProfile`, `Position`, `Education`) to enforce structure before converting to a final JSON-serializable dictionary using `asdict()` [linkedin/api/voyager.py:21-76](), [linkedin/api/voyager.py:258-262]().

**Sources:** [linkedin/api/voyager.py:1-263]()

---

## Error Handling and Redirects

### HTTP Status Handling

The client maps HTTP status codes to specific exceptions in `_check_profile_response()`:
- **401**: `AuthenticationError` (Session expired) [linkedin/api/client.py:109-111]().
- **403/404**: `ProfileInaccessibleError` (Private or deleted profile) [linkedin/api/client.py:112-115]().
- **Other failures**: `IOError` to trigger retries [linkedin/api/client.py:116-119]().

### Profile Redirects

During navigation in `linkedin/actions/search.py`, the system detects if LinkedIn redirects a public ID (slug) to a new one (e.g., if a user changed their URL). `_detect_profile_redirect()` compares the target ID with the current URL and updates the database via `update_lead_slug()` if a mismatch is found [linkedin/actions/search.py:37-46]().

**Sources:** [linkedin/api/client.py:107-120](), [linkedin/actions/search.py:18-46](), [linkedin/exceptions.py:1-25]()

---

## Auto-Enrichment during Navigation

OpenOutreach performs "opportunistic" enrichment. Whenever the browser navigates to a search page or a profile page, the system extracts all visible LinkedIn URLs using `extract_in_urls()` [linkedin/actions/search.py:64-65](). These URLs are passed to `discover_and_enrich()`, which adds new leads to the CRM and attempts to fetch their basic metadata if they are not yet known [linkedin/actions/search.py:105-106]().

**Sources:** [linkedin/actions/search.py:49-66](), [linkedin/actions/search.py:98-107]()

---

## Summary of Key Entities

| Code Entity | Role |
|-------------|------|
| `scrape_profile` | High-level action to enrich a profile dictionary [linkedin/actions/profile.py:13](). |
| `PlaywrightLinkedinAPI` | Client that executes Voyager requests inside the browser [linkedin/api/client.py:39](). |
| `parse_linkedin_voyager_response` | Logic for dereferencing URNs and building the profile dict [linkedin/api/voyager.py:194](). |
| `LinkedInProfile` | Dataclass defining the structured schema for profile data [linkedin/api/voyager.py:54](). |
| `visit_profile` | Navigates to a profile and triggers opportunistic discovery [linkedin/actions/search.py:49](). |

**Sources:** [linkedin/actions/profile.py:1-27](), [linkedin/api/client.py:39-152](), [linkedin/api/voyager.py:1-76](), [linkedin/actions/search.py:49-66]()

---

# Page: Connection Requests

# Connection Requests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/actions/connect.py](linkedin/actions/connect.py)
- [linkedin/actions/message.py](linkedin/actions/message.py)
- [linkedin/tasks/connect.py](linkedin/tasks/connect.py)
- [tests/browser/__init__.py](tests/browser/__init__.py)
- [tests/browser/conftest.py](tests/browser/conftest.py)
- [tests/browser/test_connect_selectors.py](tests/browser/test_connect_selectors.py)

</details>



## Purpose and Scope

This document explains the `send_connection_request` action, which automates sending LinkedIn connection invitations through browser UI interaction. This page covers the UI interaction strategies, button location logic, fallback strategies (`_connect_direct` vs `_connect_via_more`), and weekly invitation limit detection.

For checking whether a connection request has been accepted, see [Connection Status Detection](4.2.4). For messaging already-connected profiles, see [Follow-up Messaging](4.2.5).

**Sources:** [linkedin/actions/connect.py:1-145]()

---

## Overview

The `send_connection_request()` function sends LinkedIn connection invitations **without notes** by simulating button clicks in the browser. The system currently prioritizes speed and safety by avoiding custom messages during connection requests, focusing instead on high-quality follow-up messages once a connection is established.

The function performs the following steps:
1. **Strategy Selection**: Attempts to find a "Connect" button directly on the page.
2. **Fallback Logic**: If no direct button is found, it attempts to locate one within the "More" actions dropdown.
3. **Request Submission**: Clicks the final confirmation button (e.g., "Send now").
4. **Limit Detection**: Monitors the UI for LinkedIn's weekly invitation limit warning.
5. **State Transition**: Returns `ProfileState.PENDING` on success or `ProfileState.QUALIFIED` if no actionable button was found.

**Sources:** [linkedin/actions/connect.py:37-60]()

---

## Connection Request Flow

The following diagram maps the natural language flow of a connection attempt to the specific code entities and functions in `linkedin/actions/connect.py`.

```mermaid
graph TB
    subgraph "Logic: linkedin/actions/connect.py"
        START["send_connection_request()"]
        DIRECT["_connect_direct()"]
        MORE["_connect_via_more()"]
        SEND["_click_without_note()"]
        LIMIT["_check_weekly_invitation_limit()"]
    end

    subgraph "UI Elements: SELECTORS"
        S_DIRECT["invite_to_connect"]
        S_MORE["more_button"]
        S_OPT["connect_option"]
        S_SEND["send_now"]
        S_LIMIT["weekly_limit"]
    end

    START --> DIRECT
    DIRECT -- "Found" --> SEND
    DIRECT -- "Not Found" --> MORE
    
    MORE -- "Found" --> SEND
    MORE -- "Not Found" --> EXIT_QUALIFIED["Return ProfileState.QUALIFIED"]

    SEND --> LIMIT
    
    DIRECT -.-> S_DIRECT
    MORE -.-> S_MORE
    MORE -.-> S_OPT
    SEND -.-> S_SEND
    LIMIT -.-> S_LIMIT

    LIMIT -- "Limit Detected" --> ERR["raise ReachedConnectionLimit"]
    LIMIT -- "Success" --> EXIT_PENDING["Return ProfileState.PENDING"]
```

**Diagram: Connection Request State Flow**

**Sources:** [linkedin/actions/connect.py:37-120]()

---

## UI Interaction Strategies

LinkedIn's profile page layout varies based on connection status and profile type. The system uses two primary button-finding strategies.

### Strategy 1: Direct Connect Button
The `_connect_direct()` function attempts to locate a visible "Connect" button directly in the profile's "top card" section.

**Selector Logic:** [linkedin/actions/connect.py:13-17]()
* `[aria-label*="Invite"][aria-label*="to connect"]:visible`
* `button:has(span:text-is("Connect")):visible`

If an error toast (e.g., "You can't connect with this member") appears after clicking, the system raises a `SkipProfile` exception.

**Sources:** [linkedin/actions/connect.py:68-82]()

### Strategy 2: More Actions Dropdown (Fallback)
If no direct button is visible, `_connect_via_more()` interacts with the "More" overflow menu.

1. **Locate More Button**: Uses selectors like `button[aria-label="More"]:visible` or `button[id*="overflow"]:visible`. [linkedin/actions/connect.py:19-24]()
2. **Find Connect Option**: Once the menu is open, it looks for "Connect" within the dropdown list using ARIA labels and text matches. [linkedin/actions/connect.py:25-32]()

**Sources:** [linkedin/actions/connect.py:85-107]()

---

## Task Handling and Orchestration

Connection requests are managed by the `handle_connect` task. This task interacts with the database to track attempts and manage the lead lifecycle.

```mermaid
graph LR
    TASK["handle_connect()<br/>linkedin/tasks/connect.py"]
    STRAT["ConnectStrategy"]
    API_STATUS["get_connection_status()"]
    API_CONN["send_connection_request()"]
    DB_DEAL["set_profile_state()"]
    DB_LIMIT["mark_exhausted()"]

    TASK --> STRAT
    TASK --> API_STATUS
    API_STATUS -- "Is Already Pending/Connected" --> DB_DEAL
    API_STATUS -- "Is Qualified" --> API_CONN
    
    API_CONN -- "Success" --> DB_DEAL
    API_CONN -- "Limit Reached" --> DB_LIMIT
    API_CONN -- "No Button Found" --> INC["increment_connect_attempts()"]
```

**Diagram: Task Orchestration and Persistence**

### Connection Attempts and Disqualification
The system allows for `MAX_CONNECT_ATTEMPTS = 3`. If `send_connection_request` returns `ProfileState.QUALIFIED` (meaning no button was found) three times, the lead is disqualified with the reason "Unreachable: no Connect button".

**Sources:** [linkedin/tasks/connect.py:24-113]()

---

## Connection Limit Detection

LinkedIn imposes weekly limits. The system detects this via the `_check_weekly_invitation_limit` function which looks for the `ip-fuse-limit-alert__warning` class.

**Behavior when limit is hit:**
1. A `ReachedConnectionLimit` exception is raised. [linkedin/actions/connect.py:65]()
2. The `handle_connect` task catches this and calls `session.linkedin_profile.mark_exhausted(ActionLog.ActionType.CONNECT)`. [linkedin/tasks/connect.py:120-122]()
3. This prevents the daemon from scheduling further connection tasks for that profile until the limit resets.

**Sources:** [linkedin/actions/connect.py:62-66](), [linkedin/tasks/connect.py:120-123]()

---

## Key Selectors and Data Structures

| Selector Key | Target Element | File Reference |
| :--- | :--- | :--- |
| `weekly_limit` | `div[class*="ip-fuse-limit-alert__warning"]` | [linkedin/actions/connect.py:12]() |
| `invite_to_connect` | Direct "Connect" button in top card | [linkedin/actions/connect.py:13]() |
| `more_button` | "More" or "Overflow" button | [linkedin/actions/connect.py:19]() |
| `connect_option` | "Connect" item inside "More" menu | [linkedin/actions/connect.py:25]() |
| `send_now` | Confirmation button ("Send now" / "Send without a note") | [linkedin/actions/connect.py:33]() |

### Profile State Outcomes
The function returns different `ProfileState` values based on the interaction result:
* **`ProfileState.PENDING`**: Request was successfully submitted. [linkedin/actions/connect.py:59]()
* **`ProfileState.QUALIFIED`**: No connect button was found (triggers retry logic). [linkedin/actions/connect.py:53]()

**Sources:** [linkedin/actions/connect.py:11-34](), [linkedin/actions/connect.py:37-60]()

---

## Regression Testing

Selectors are validated against real LinkedIn page snapshots using Playwright. Tests auto-discover HTML fixtures in `tests/fixtures/pages/connect/` to ensure that UI changes by LinkedIn are caught early.

**Key Test Cases:**
* `test_connect_text_in_top_card`: Verifies "Connect" text exists. [tests/browser/test_connect_selectors.py:55]()
* `test_invite_to_connect_selector`: Validates the primary connection selector. [tests/browser/test_connect_selectors.py:63]()
* `test_status_more_dump_has_connect_option`: Validates the fallback dropdown selector. [tests/browser/test_connect_selectors.py:95]()

**Sources:** [tests/browser/test_connect_selectors.py:1-134]()

---

# Page: Connection Status Detection

# Connection Status Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crm/models/lead.py](crm/models/lead.py)
- [linkedin/actions/status.py](linkedin/actions/status.py)
- [linkedin/tasks/check_pending.py](linkedin/tasks/check_pending.py)
- [linkedin/tasks/scheduler.py](linkedin/tasks/scheduler.py)
- [tests/test_reconcile.py](tests/test_reconcile.py)

</details>



## Purpose and Scope

This document describes the connection status detection system, centered around the `get_connection_status` function and the `CheckPendingLane`. The system reliably determines a LinkedIn profile's connection state during campaign execution using a hybrid detection strategy that combines Voyager API data with browser UI inspection. It also implements an exponential backoff strategy for re-checking pending invitations to optimize browser usage and respect rate limits.

---

## Overview

The connection status detection logic is primarily invoked by the `CheckPendingLane` (handled by `handle_check_pending`) when a profile is in the `PENDING` state. The goal is to verify if a previously sent connection invitation has been accepted, remains pending, or has been withdrawn/rejected.

**Key Components:**
- **`get_connection_status`**: The core action function that performs API and UI checks.
- **`handle_check_pending`**: The task handler that orchestrates the check for a specific campaign.
- **Exponential Backoff**: A mechanism to double the wait time between checks if a profile remains in the `PENDING` state.
- **`ProfileState`**: The enumeration used to track the lifecycle (e.g., `PENDING`, `CONNECTED`, `QUALIFIED`).

**Sources:** [linkedin/actions/status.py:90-93](), [linkedin/tasks/check_pending.py:1-8]()

---

## Detection Strategy

The system implements a tiered approach to verify status, prioritizing API efficiency while falling back to UI accuracy.

### 1. API-First Verification
The system first attempts to retrieve the connection degree via the Voyager API. This is handled by `_fetch_degree`, which tries two distinct decorations:
1. **Full Profile Scrape**: Uses `api.get_profile` which performs a `FullProfileWithEntities` request. This also updates the local `profile` dictionary with fresh data [linkedin/actions/status.py:33-37]().
2. **Lightweight Fallback**: If the degree is missing from the full scrape, it calls `api.get_connection_degree` for a `TopCardSupplementary` endpoint lookup [linkedin/actions/status.py:39-41]().

If the API reports `degree == 1`, the status is immediately returned as `ProfileState.CONNECTED` [linkedin/actions/status.py:107-109]().

### 2. UI-Layer Fallback
If the API reports degree 2, 3, or `None`, the system performs a UI inspection via `_inspect_ui`. This involves navigating to the profile page [linkedin/actions/status.py:54-56]().

| Indicator | Detected Element | Resulting State |
| :--- | :--- | :--- |
| **Pending Button** | `[aria-label*="Pending"]` | `ProfileState.PENDING` |
| **Connect Button** | `SELECTORS["invite_to_connect"]` | `ProfileState.QUALIFIED` |
| **More Menu** | `SELECTORS["connect_option"]` inside "More" | `ProfileState.QUALIFIED` |
| **No Indicators** | Absence of both Pending and Connect | `ProfileState.QUALIFIED` |

**Sources:** [linkedin/actions/status.py:12-17](), [linkedin/actions/status.py:48-72]()

---

## Technical Implementation and Data Flow

The following diagram bridges the Natural Language concepts to the specific Code Entities involved in the status detection pipeline.

```mermaid
graph TD
    subgraph "Task Scheduling (Code Entity Space)"
        SCHEDULER["linkedin/tasks/scheduler.py"]
        RECONCILE["reconcile()"]
        PLAN_PENDING["plan_check_pending_window()"]
    end

    subgraph "Execution Layer (Code Entity Space)"
        HANDLER["handle_check_pending()"]
        STATUS_FUNC["get_connection_status()"]
        FETCH_DEGREE["_fetch_degree()"]
        INSPECT_UI["_inspect_ui()"]
    end

    subgraph "Persistence (Code Entity Space)"
        DEAL_MODEL["crm.models.deal.Deal"]
        STATE_SETTER["set_profile_state()"]
    end

    RECONCILE --> PLAN_PENDING
    PLAN_PENDING -- "Creates TaskType.CHECK_PENDING" --> SCHEDULER
    SCHEDULER -- "Daemon triggers" --> HANDLER
    
    HANDLER --> STATUS_FUNC
    STATUS_FUNC --> FETCH_DEGREE
    FETCH_DEGREE -- "Voyager API" --> STATUS_FUNC
    STATUS_FUNC --> INSPECT_UI
    
    INSPECT_UI -- "Playwright Locators" --> STATUS_FUNC
    STATUS_FUNC -- "Returns ProfileState" --> HANDLER
    
    HANDLER -- "If still PENDING" --> BACKOFF["_double_backoff()"]
    BACKOFF --> STATE_SETTER
    STATE_SETTER -- "Updates next_check_pending_at" --> DEAL_MODEL
```
**Diagram: Connection Status Logic Flow**

**Sources:** [linkedin/tasks/scheduler.py:198-218](), [linkedin/tasks/check_pending.py:46-78](), [linkedin/actions/status.py:90-112]()

---

## CheckPendingLane and Backoff Logic

The `CheckPendingLane` does not have a fixed daily cap like Connect or Follow-up lanes; instead, it scales based on the number of "due" deals [linkedin/tasks/scheduler.py:214-216]().

### Exponential Backoff
When a profile is checked and remains in the `PENDING` state, the system applies an exponential backoff to avoid excessive profile visits.

1. **Initial Wait**: Defined by `CAMPAIGN_CONFIG["check_pending_recheck_after_hours"]` (typically 24 hours) [linkedin/tasks/check_pending.py:39-40]().
2. **Doubling**: Every time a check results in `PENDING`, the `backoff_hours` for that specific `Deal` is doubled [linkedin/tasks/check_pending.py:41-42]().
3. **Re-stamping**: The `set_profile_state` function triggers a hook that updates `next_check_pending_at` using the new backoff value [linkedin/tasks/check_pending.py:71-78]().

### Task Handling
The `handle_check_pending` function performs the following steps:
1. Identifies the oldest-due `PENDING` deal for the campaign [linkedin/tasks/check_pending.py:23-35]().
2. Converts the `Lead` to a profile dictionary [linkedin/tasks/check_pending.py:61-62]().
3. Calls `get_connection_status`.
4. If a `SkipProfile` exception occurs (e.g., profile deleted), the state is set to `FAILED` [linkedin/tasks/check_pending.py:66-69]().
5. Updates the profile state in the CRM [linkedin/tasks/check_pending.py:78]().

**Sources:** [linkedin/tasks/check_pending.py:23-78](), [linkedin/tasks/scheduler.py:20-23]()

---

## Summary of State Transitions

The detection logic facilitates the following transitions in the `ProfileState` machine:

| From State | Detection Result | To State | Action Taken |
| :--- | :--- | :--- | :--- |
| `PENDING` | API Degree 1 | `CONNECTED` | Ready for `FollowUpLane` |
| `PENDING` | UI "Pending" | `PENDING` | Double backoff, schedule next check |
| `PENDING` | UI "Connect" | `QUALIFIED` | Invitation was withdrawn/expired; can re-attempt |
| `PENDING` | Profile Missing | `FAILED` | Stop processing this lead |

**Sources:** [linkedin/actions/status.py:107-112](), [linkedin/tasks/check_pending.py:64-78](), [crm/models/lead.py:139-144]()

---

# Page: Follow-up Messaging

# Follow-up Messaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat/migrations/0002_add_linkedin_sync_fields.py](chat/migrations/0002_add_linkedin_sync_fields.py)
- [chat/models.py](chat/models.py)
- [linkedin/actions/connect.py](linkedin/actions/connect.py)
- [linkedin/actions/conversations.py](linkedin/actions/conversations.py)
- [linkedin/actions/message.py](linkedin/actions/message.py)
- [linkedin/api/messaging/__init__.py](linkedin/api/messaging/__init__.py)
- [linkedin/api/messaging/conversations.py](linkedin/api/messaging/conversations.py)
- [linkedin/api/messaging/send.py](linkedin/api/messaging/send.py)
- [linkedin/api/messaging/utils.py](linkedin/api/messaging/utils.py)
- [linkedin/db/chat.py](linkedin/db/chat.py)
- [linkedin/tasks/follow_up.py](linkedin/tasks/follow_up.py)
- [tests/tasks/__init__.py](tests/tasks/__init__.py)
- [tests/tasks/test_tasks.py](tests/tasks/test_tasks.py)

</details>



## Purpose and Scope

This document covers the **follow-up messaging action** in OpenOutreach, which sends personalized messages to LinkedIn profiles that have accepted connection requests. The messaging functionality is implemented in `linkedin/actions/message.py` and `linkedin/tasks/follow_up.py`, providing a robust agentic workflow that manages message persistence, cooldowns, and dual delivery strategies (Direct Thread vs. API Fallback).

For details on message content generation, see [Template System]() and [AI-Powered Content Generation]().

---

## Overview

Follow-up messaging is managed by the `FollowUpLane` (orchestrated via `handle_follow_up`). Unlike initial connection requests, follow-ups are governed by an LLM-based agent that decides whether to send a nudge, wait, or mark the deal as completed based on the conversation history.

### Main Entry Points

| Entity | Role | Source |
|:---|:---|:---|
| `handle_follow_up` | Task handler that selects eligible deals and executes the agent. | [linkedin/tasks/follow_up.py:71-127]() |
| `send_raw_message` | High-level action that attempts delivery via UI or API. | [linkedin/actions/message.py:66-79]() |
| `_send_message` | UI-based delivery via the `/messaging/thread/new/` URL. | [linkedin/actions/message.py:81-120]() |
| `_send_message_via_api` | Fallback delivery using the Voyager Messaging API. | [linkedin/actions/message.py:122-154]() |

**Sources:** [linkedin/tasks/follow_up.py:71-127](), [linkedin/actions/message.py:66-154]()

---

## Messaging Workflow

The system follows a "pull" model where the oldest connected deals are checked for eligibility based on a calculated "nudge cooldown."

### Logical Flow of Follow-up Task

```mermaid
graph TB
    START["handle_follow_up()"] --> LIMIT["Check ActionLog.FOLLOW_UP limit"]
    LIMIT -->|Limit Reached| SKIP_SLOT["Skip Slot"]
    
    LIMIT -->|Available| NEXT_DEAL["_next_followup_deal()"]
    NEXT_DEAL -->|None Eligible| SKIP_SLOT
    
    NEXT_DEAL -->|Found| AGENT["run_follow_up_agent()"]
    AGENT --> DECISION{Agent Decision}
    
    DECISION -->|wait| BUMP["deal.save() (Bumps update_date)"]
    DECISION -->|mark_completed| STATE_COMP["Set ProfileState.COMPLETED"]
    
    DECISION -->|send_message| RAW_SEND["send_raw_message()"]
    RAW_SEND -->|Success| SYNC["sync_conversation()"]
    SYNC --> RECORD["Record ActionLog"]
    
    RAW_SEND -->|Fail| STATE_QUAL["Set ProfileState.QUALIFIED (Retry)"]
```

**Sources:** [linkedin/tasks/follow_up.py:71-127]()

---

## Eligibility and Cooldowns

OpenOutreach prevents spamming by scaling the silence required between messages based on the number of unanswered nudges.

### Nudge Cooldown Logic
The function `_too_soon_to_nudge` calculates the required delay:
- **Formula**: `unanswered_count * 3 days`.
- **1 unanswered nudge**: 3-day wait.
- **3 unanswered nudges**: 9-day wait.

If a lead has replied since the last outgoing message, the `unanswered_count` resets to zero for the purpose of the current sequence.

**Sources:** [linkedin/tasks/follow_up.py:30-49](), [linkedin/tasks/follow_up.py:18-18]()

---

## Messaging Strategies

OpenOutreach implements two strategies for sending LinkedIn messages, providing robustness through fallback behavior. Note that name-based search has been deprecated in favor of URN-based direct navigation.

### Strategy Comparison

| Strategy | Implementation | Method | UI/API Path |
|:---|:---|:---|:---|
| **Direct Thread** | `_send_message` | Playwright UI | `.../messaging/thread/new/?recipient=<URN>` |
| **API Fallback** | `_send_message_via_api` | Voyager API | `voyagerMessagingDashMessengerMessages` |

### Direct Thread Interaction (`_send_message`)
This strategy navigates directly to a new thread for the recipient's URN. It uses `SELECTOR_CHAINS` to find the compose area, which provides resilience against LinkedIn's frequent class name changes.

1. **Navigation**: Uses `encode_urn` to prepare the URL [linkedin/actions/message.py:97-98]().
2. **Typing**: Uses `human_type` with randomized delays (10ms-50ms) to simulate real typing [linkedin/actions/message.py:107-112]().
3. **Submission**: Locates the send button via semantic selectors (e.g., `button[type="submit"]`) [linkedin/actions/message.py:35-41]().

**Sources:** [linkedin/actions/message.py:81-120](), [linkedin/actions/message.py:15-42]()

### API Fallback (`_send_message_via_api`)
If the UI interaction fails, the system attempts to use the internal Voyager API.
1. **Conversation Resolution**: Calls `find_conversation_urn`. If not found in recent history, it uses `find_conversation_urn_via_navigation` to "capture" the URN from network traffic [linkedin/actions/message.py:140-143]().
2. **Payload Construction**: Generates a UUID `originToken` and a hex `trackingId` to satisfy LinkedIn's deduplication logic [linkedin/api/messaging/send.py:39-55]().
3. **Execution**: Sends a POST request to the `createMessage` action [linkedin/api/messaging/send.py:57-60]().

**Sources:** [linkedin/actions/message.py:122-154](), [linkedin/api/messaging/send.py:21-74]()

---

## Message Persistence and Sync

Messages are synchronized between LinkedIn and the local Django database to provide context to the LLM agent.

### Data Flow: Syncing Conversations

```mermaid
graph LR
    subgraph "LinkedIn Code Space"
        API["PlaywrightLinkedinAPI"]
        CONV["find_conversation_urn()"]
        FETCH["fetch_messages()"]
    end

    subgraph "Database Space"
        DB_MSG["ChatMessage (Django Model)"]
        DEAL["Deal.chat_summary (JSON)"]
    end

    API --> CONV
    CONV --> FETCH
    FETCH -- "parse_message_element()" --> DB_MSG
    DB_MSG -- "update_chat_summary()" --> DEAL
```

### ChatMessage Model
Messages are stored in the `ChatMessage` model. The `linkedin_urn` field is used for deduplication, ensuring that messages fetched multiple times do not create duplicate records.

- **`linkedin_urn`**: The `entityUrn` from the Voyager API [chat/models.py:53-57]().
- **`is_outgoing`**: Boolean flag indicating if the message was sent by the user or received from the lead [chat/models.py:58-62]().
- **`creation_date`**: The `deliveredAt` timestamp from LinkedIn [chat/models.py:49-52]().

**Sources:** [linkedin/db/chat.py:17-105](), [chat/models.py:11-62]()

---

## Error Handling

The system treats messaging failures as a signal to reset the profile's state. If `send_raw_message` returns `False`, the deal is moved back to `ProfileState.QUALIFIED`. This allows the system to re-verify the connection status in the next `CheckPending` cycle, effectively "resetting" the profile for a retry if the connection is still valid.

**Sources:** [linkedin/tasks/follow_up.py:101-105]()

---

# Page: Navigation & Browser Control

# Navigation & Browser Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/template-variables.md](docs/template-variables.md)
- [docs/templating.md](docs/templating.md)
- [linkedin/browser/login.py](linkedin/browser/login.py)
- [linkedin/browser/nav.py](linkedin/browser/nav.py)
- [linkedin/browser/session.py](linkedin/browser/session.py)
- [linkedin/conf.py](linkedin/conf.py)
- [linkedin/db/leads.py](linkedin/db/leads.py)
- [linkedin/setup/self_profile.py](linkedin/setup/self_profile.py)

</details>



**Purpose and Scope**: This document covers the navigation layer that manages browser control, page navigation, authentication, and URL handling within OpenOutreach. This layer provides the foundational primitives used by LinkedIn actions to interact with the platform through Playwright. For information about the session lifecycle and browser instance management, see [Session Management (3.4)](). For details about specific LinkedIn actions built on top of this layer, see [LinkedIn Actions (4.2)]().

---

## Overview

The navigation layer serves as the bridge between high-level LinkedIn actions and low-level browser automation. It provides:

- **Validated Navigation**: Ensures pages load correctly with URL pattern matching and error handling.
- **Authentication Management**: Handles login flows and cookie-based session persistence via `li_at` tokens.
- **Robust UI Queries**: Locates elements reliably despite LinkedIn's dynamic layouts using selector fallback strategies.
- **Auto-Discovery & Enrichment**: Extracts profile URLs during navigation and enriches them via the Voyager API.
- **Stealth Capabilities**: Integrates anti-detection mechanisms to mimic human behavior through randomized delays and typing.

**Sources**: [linkedin/browser/nav.py:1-114](), [linkedin/browser/login.py:1-162](), [linkedin/db/leads.py:124-172]()

---

## Core Navigation Primitives

### The `goto_page` Function

The `goto_page` function is the primary navigation primitive, providing a validated navigation pattern used throughout the codebase:

```mermaid
graph TB
    START["goto_page called"]
    ACTION["Execute action lambda<br/>(e.g., page.goto)"]
    WAIT_URL["page.wait_for_url<br/>(with expected pattern)"]
    WAIT_HUMAN["session.wait<br/>(random delay + domcontentloaded)"]
    VALIDATE["Validate current URL<br/>contains expected pattern"]
    CHECK_404["Check for /404 in URL"]
    SUCCESS["Return successfully"]
    ERROR["Raise RuntimeError"]
    SKIP["Raise SkipProfile"]
    
    START --> ACTION
    ACTION --> WAIT_URL
    WAIT_URL --> WAIT_HUMAN
    WAIT_HUMAN --> VALIDATE
    VALIDATE -->|"Pattern matches"| SUCCESS
    VALIDATE -->|"Pattern missing"| CHECK_404
    CHECK_404 -->|"/404 found"| SKIP
    CHECK_404 -->|"Other mismatch"| ERROR
```

**Function Signature and Behavior**:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `session` | `AccountSession` | Session containing page, context, and browser. |
| `action` | `callable` | Lambda or function that triggers navigation (e.g., `lambda: page.goto(url)`). |
| `expected_url_pattern` | `str` | URL substring that must appear after navigation. |
| `timeout` | `int` | Milliseconds to wait for URL change (default: 10,000). |
| `error_message` | `str` | Custom error message if validation fails. |

**Key Implementation Details**:
The function executes the provided `action`, then waits for the URL to match the expected pattern using Playwright's `wait_for_url` with a lambda matcher [linkedin/browser/nav.py:21-26](). After navigation, it triggers `session.wait()` which introduces human-like delays [linkedin/browser/nav.py:30](). If the final URL contains `/404`, it raises a `SkipProfile` exception [linkedin/browser/nav.py:34-35]().

**Sources**: [linkedin/browser/nav.py:14-39](), [linkedin/conf.py:34]()

---

### Robust Element Selection

LinkedIn's UI is highly dynamic. OpenOutreach uses two strategies to find elements: ordered selector lists and locator factories.

#### `find_top_card` and Selector Fallbacks
The `find_top_card` function uses `TOP_CARD_SELECTORS` to locate the main profile section [linkedin/browser/nav.py:91-96]().

| Strategy | Selector | Target Layout |
|----------|----------|---------------|
| 1 | `section:has(div.top-card-background-hero-image)` | Profiles with background hero images. |
| 2 | `section[data-member-id]` | Sections explicitly tagged with member IDs. |
| 3 | `section.artdeco-card:has(> div.pv-top-card)` | Standard Artdeco design cards. |
| 4 | `section:has(> div[class*="pv-top-card"])` | Wildcard class matcher for top cards. |

#### `resolve_locator` with Factories
For complex elements like login inputs, the system uses "locator factories" (lambdas) that are tried in sequence until one becomes visible [linkedin/browser/nav.py:70-79]().

**Sources**: [linkedin/browser/nav.py:61-96](), [linkedin/browser/login.py:21-50]()

---

## Auto-Discovery & Enrichment

OpenOutreach implements an opportunistic discovery mechanism that extracts URLs from the DOM and enriches them via the Voyager API.

### `_extract_in_urls` → `_enrich_new_urls`

```mermaid
graph TD
    NAV["Navigation to page<br/>(e.g. Search Results)"]
    EXTRACT["extract_in_urls(page)"]
    FILTER["Filter: Only /in/ URLs<br/>not already in Lead DB"]
    LOOP["For each new URL"]
    API["Voyager API:<br/>get_profile(url)"]
    DB["create_enriched_lead<br/>(Lead + Embedding)"]
    DELAY["random_sleep<br/>(enrich_min_delay_seconds)"]
    
    NAV --> EXTRACT
    EXTRACT --> FILTER
    FILTER --> LOOP
    LOOP --> API
    API --> DB
    DB --> DELAY
    DELAY --> LOOP
```

**Implementation Details**:
1. **Extraction**: `extract_in_urls` finds all `<a>` tags containing `/in/`, cleans them of query parameters, and returns unique URLs [linkedin/browser/nav.py:41-58]().
2. **Discovery**: `discover_and_enrich` checks these URLs against `lead_exists(url)` [linkedin/db/leads.py:134]().
3. **Enrichment**: For new leads, it uses `PlaywrightLinkedinAPI` to fetch the full profile [linkedin/db/leads.py:156]().
4. **Persistence**: `create_enriched_lead` saves the profile data and generates vector embeddings for the ML system [linkedin/db/leads.py:24-54]().

**Sources**: [linkedin/browser/nav.py:41-58](), [linkedin/db/leads.py:124-172](), [linkedin/conf.py:71-73]()

---

## Browser Session & Login

### Initialization with Stealth
The `launch_browser` function initializes Chromium with anti-detection features [linkedin/browser/login.py:98-107]():

- **Headless Mode**: Set to `False` to reduce detection and allow VNC monitoring.
- **Slow Mo**: Global `BROWSER_SLOW_MO` (200ms) delay between all Playwright actions [linkedin/conf.py:31]().
- **Stealth Plugin**: Applies `playwright-stealth` to the context to spoof browser fingerprints [linkedin/browser/login.py:105]().

### Authentication Flow
The system prioritizes cookie-based sessions, falling back to a full login sequence if needed.

```mermaid
sequenceDiagram
    participant S as AccountSession
    participant L as login.py
    participant P as Playwright
    participant DB as SQLite (Lead/Profile)

    S->>L: start_browser_session()
    L->>DB: Fetch cookie_data (li_at)
    alt Cookies Valid
        L->>P: launch_browser(storage_state)
        L->>P: goto(/feed)
    else Cookies Missing/Expired
        L->>P: launch_browser(None)
        L->>L: playwright_login()
        L->>P: Type Credentials (human_type)
        L->>P: Click Sign In
        L->>L: dismiss_comply_gate()
        L->>DB: _save_cookies()
    end
```

**Human-Like Interaction**:
- **`human_type`**: Types text with randomized per-keystroke delays (50ms - 200ms) [linkedin/browser/nav.py:99-101]().
- **`dismiss_comply_gate`**: Automatically handles LinkedIn's "Agree to comply" interstitial if it appears [linkedin/browser/login.py:55-66]().

**Sources**: [linkedin/browser/login.py:69-148](), [linkedin/browser/session.py:43-52](), [linkedin/conf.py:31-36]()

---

## Error Handling & Delays

### Delay Strategy
To avoid rate limits and detection, the system uses two types of delays:
1. **Fixed Action Delays**: Controlled by `BROWSER_SLOW_MO` [linkedin/conf.py:31]().
2. **Randomized Pauses**: `session.wait()` uses `MIN_DELAY` (5s) and `MAX_DELAY` (8s) between major navigation steps [linkedin/conf.py:25-26](), [linkedin/browser/session.py:66-68]().

### Common Error Responses
- **`SkipProfile`**: Raised when a profile returns a 404 or the "Top Card" is missing [linkedin/browser/nav.py:35](), [linkedin/browser/nav.py:95]().
- **`AuthenticationError`**: Raised if the Voyager API cannot fetch the user's own profile (`/in/me`) [linkedin/setup/self_profile.py:22-28]().
- **`PlaywrightTimeoutError`**: Handled within `goto_page` and `resolve_locator` to allow for retries or fallbacks [linkedin/browser/nav.py:27-28]().

**Sources**: [linkedin/browser/nav.py:1-114](), [linkedin/conf.py:25-36](), [linkedin/browser/session.py:17-21]()

---

# Page: API Integration

# API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/actions/conversations.py](linkedin/actions/conversations.py)
- [linkedin/api/client.py](linkedin/api/client.py)
- [linkedin/api/messaging/__init__.py](linkedin/api/messaging/__init__.py)
- [linkedin/api/messaging/conversations.py](linkedin/api/messaging/conversations.py)
- [linkedin/api/messaging/send.py](linkedin/api/messaging/send.py)
- [linkedin/api/messaging/utils.py](linkedin/api/messaging/utils.py)
- [linkedin/api/newsletter.py](linkedin/api/newsletter.py)
- [linkedin/api/voyager.py](linkedin/api/voyager.py)
- [linkedin/db/chat.py](linkedin/db/chat.py)
- [linkedin/exceptions.py](linkedin/exceptions.py)
- [linkedin/pipeline/search.py](linkedin/pipeline/search.py)
- [tests/api/test_voyager.py](tests/api/test_voyager.py)

</details>



## Purpose and Scope

This document details OpenOutreach's integration with LinkedIn's internal Voyager API through the `PlaywrightLinkedinAPI` client. The API layer enables reliable extraction of structured profile data (positions, education, summary, connection status) and messaging functionality without relying solely on brittle HTML parsing. This hybrid approach combines browser automation's authentication and navigation capabilities with API reliability for data exchange.

For browser-based actions like sending connection requests, see [LinkedIn Actions](4.2). For the broader navigation and browser control context, see [Navigation & Browser Control](4.3).

---

## Architecture Overview

OpenOutreach uses a hybrid strategy: authenticate via a Playwright browser session, then execute `fetch()` calls within that page's context. This approach ensures that all requests carry the browser's cookies, fingerprinting headers, and security context (like `x-li-track` and `sec-ch-*`) exactly as if they were triggered by legitimate user interaction.

### System Data Flow

```mermaid
graph TB
    subgraph "Browser Context (AccountSession)"
        PAGE["Playwright Page"]
        CONTEXT["Browser Context<br/>(Cookies: JSESSIONID)"]
    end
    
    subgraph "API Client (PlaywrightLinkedinAPI)"
        CLIENT["PlaywrightLinkedinAPI"]
        FETCH_JS["_FETCH_JS<br/>(In-page fetch script)"]
        HEADERS["Dynamic Headers<br/>csrf-token from JSESSIONID"]
    end
    
    subgraph "LinkedIn Voyager API"
        V_PROFILE["/voyager/api/identity/dash/profiles"]
        V_MSG["/voyager/api/voyagerMessagingGraphQL"]
    end
    
    subgraph "Processing & Persistence"
        PARSER["parse_linkedin_voyager_response"]
        SYNC["sync_conversation"]
        DB["Django SQLite<br/>(Lead, ChatMessage)"]
    end
    
    CONTEXT -->|"Extract JSESSIONID"| CLIENT
    CLIENT -->|"page.evaluate()"| FETCH_JS
    FETCH_JS -->|"XHR with credentials"| V_PROFILE
    FETCH_JS -->|"XHR with credentials"| V_MSG
    
    V_PROFILE --> PARSER
    V_MSG --> SYNC
    PARSER --> DB
    SYNC --> DB
```

**Sources:** [linkedin/api/client.py:41-63](), [linkedin/api/client.py:79-93](), [linkedin/db/chat.py:44-73]()

---

## PlaywrightLinkedinAPI Client

### Class Structure and Initialization

The `PlaywrightLinkedinAPI` class [linkedin/api/client.py:39-49]() wraps the browser's ability to make network requests. It extracts the `JSESSIONID` from the browser context to serve as the `csrf-token` required by LinkedIn's REST and GraphQL endpoints.

| Property | Type | Purpose |
|----------|------|---------|
| `session` | `AccountSession` | Parent session providing browser context. |
| `headers` | `dict` | API-level headers including `csrf-token` and `accept`. [linkedin/api/client.py:58-63]() |
| `timeout_ms` | `int` | Global timeout for API requests (default 30s). [linkedin/api/client.py:36]() |

### The Transport Mechanism (`_fetch`)

Instead of using a standard Python HTTP library (like `requests`), the client executes a JavaScript `fetch` command inside the browser using `page.evaluate` [linkedin/api/client.py:79-93](). 

**Benefits of this approach:**
- **Automatic Headers**: Inherits all browser-injected headers (`User-Agent`, `sec-ch-ua`, etc.).
- **Cookie Handling**: Automatically includes `credentials: "include"`, ensuring the `li_at` session cookie is sent. [linkedin/api/client.py:70]()
- **Bypass Detection**: Requests originate from the same IP and fingerprint as the browser automation.

**Sources:** [linkedin/api/client.py:67-77](), [linkedin/api/client.py:79-93]()

---

## Voyager API Endpoints

### Profile Extraction

The `get_profile` method [linkedin/api/client.py:127-152]() retrieves full profile data using the Dash Profile endpoint.

- **Endpoint**: `https://www.linkedin.com/voyager/api/identity/dash/profiles`
- **Decoration**: `FullProfileWithEntities-91` [linkedin/api/client.py:137]()
- **Retry Logic**: Implements exponential backoff (2s to 30s) over 3 attempts for `IOError`. [linkedin/api/client.py:121-126]()

### Connection Degree Detection

A specialized lightweight method `get_connection_degree` [linkedin/api/client.py:164-183]() uses the `TopCardSupplementary-120` decoration to determine if a lead is a 1st, 2nd, or 3rd-degree connection. This is more reliable for relationship data than the full profile endpoint.

### Messaging API (GraphQL)

OpenOutreach interacts with LinkedIn's GraphQL messaging layer for conversation management.

- **Base URL**: `https://www.linkedin.com/voyager/api/voyagerMessagingGraphQL/graphql` [linkedin/api/messaging/conversations.py:12]()
- **Conversations**: Fetches recent threads via `messengerConversations.0d5e6781...` [linkedin/api/messaging/conversations.py:13]()
- **Messages**: Fetches specific thread history via `messengerMessages.5846eeb7...` [linkedin/api/messaging/conversations.py:14]()

**Sources:** [linkedin/api/client.py:136-146](), [linkedin/api/messaging/conversations.py:12-14](), [linkedin/api/messaging/send.py:57-60]()

---

## Response Parsing and Normalization

### Profile Parsing (`voyager.py`)

LinkedIn's API returns a complex "normalized" JSON format where entities are stored in a flat `included` array and referenced by URNs. The `parse_linkedin_voyager_response` function [linkedin/api/voyager.py:194-210]() resolves these references into a structured dictionary.

```mermaid
flowchart TD
    RAW["Raw JSON Response"] --> MAP["_resolve_references()<br/>Build URN Map"]
    MAP --> FIND["Find Profile Entity<br/>by publicIdentifier"]
    FIND --> POS["_enrich_position()<br/>Resolve *company URN"]
    FIND --> EDU["_enrich_education()<br/>Resolve *school URN"]
    FIND --> CONN["_extract_connection_info()<br/>Parse MemberRelationship"]
    
    POS --> DICT["Clean Dictionary"]
    EDU --> DICT
    CONN --> DICT
```

**Key Parser Features:**
- **URN Resolution**: `_resolve_star_field` [linkedin/api/voyager.py:91-98]() maps fields like `*company` to the actual company object in the `included` list.
- **Connection Mapping**: Converts LinkedIn strings (e.g., `DISTANCE_1`) to integers (1, 2, 3). [linkedin/api/voyager.py:9-14]()
- **Validation**: Uses internal dataclasses (`LinkedInProfile`, `Position`, `Education`) to validate data before returning a JSON-serializable dict. [linkedin/api/voyager.py:21-76]()

### Messaging Sync (`chat.py`)

The `sync_conversation` function [linkedin/db/chat.py:17-28]() bridges the API and the local database.

1. **Find Conversation**: Uses `find_conversation_urn` [linkedin/actions/conversations.py:12-21]() to locate the thread ID.
2. **Fetch**: Calls `fetch_messages` [linkedin/api/messaging/conversations.py:47-56]().
3. **Upsert**: Uses `ChatMessage.objects.update_or_create` [linkedin/db/chat.py:86-96]() to persist messages locally, preventing duplicates via the `linkedin_urn`.
4. **Summary Update**: Triggers `update_chat_summary` to feed new messages into the ML/LLM context. [linkedin/db/chat.py:31-42]()

**Sources:** [linkedin/api/voyager.py:82-88](), [linkedin/db/chat.py:44-105](), [linkedin/actions/conversations.py:57-87]()

---

## Error Handling and Retries

The system distinguishes between transient network issues and terminal authentication/access failures.

| Error Type | Status Code | Exception | Behavior |
|------------|-------------|-----------|----------|
| **Auth Failure** | 401 | `AuthenticationError` | Triggers session re-auth. [linkedin/api/client.py:109-111]() |
| **Inaccessible** | 403, 404 | `ProfileInaccessibleError` | Skips profile (private/deleted). [linkedin/api/client.py:112-115]() |
| **Network/API** | Other !ok | `IOError` | Retried 3x with exponential backoff. [linkedin/api/client.py:121-126]() |

**Sources:** [linkedin/api/client.py:107-126](), [linkedin/api/messaging/utils.py:16-24](), [linkedin/exceptions.py:1-18]()

---

## External Integrations

### Newsletter Subscription

OpenOutreach includes an optional integration to subscribe the user's LinkedIn email to the project newsletter via a Brevo form.

- **Function**: `subscribe_to_newsletter` [linkedin/api/newsletter.py:17-35]()
- **Implementation**: Standard `requests.post` to a Brevo form URL. [linkedin/api/newsletter.py:38-61]()
- **Logic**: Triggered during onboarding or session initialization if `subscribe_newsletter` is enabled in the profile. [linkedin/api/newsletter.py:64-79]()

**Sources:** [linkedin/api/newsletter.py:11-14](), [linkedin/api/newsletter.py:64-79]()

---

# Page: Database Layer

# Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/actions/conversations.py](linkedin/actions/conversations.py)
- [linkedin/api/messaging/send.py](linkedin/api/messaging/send.py)
- [linkedin/browser/login.py](linkedin/browser/login.py)
- [linkedin/browser/nav.py](linkedin/browser/nav.py)
- [linkedin/db/chat.py](linkedin/db/chat.py)
- [linkedin/db/deals.py](linkedin/db/deals.py)
- [linkedin/db/leads.py](linkedin/db/leads.py)
- [linkedin/db/summaries.py](linkedin/db/summaries.py)
- [linkedin/management/commands/setup_crm.py](linkedin/management/commands/setup_crm.py)
- [linkedin/management/setup_crm.py](linkedin/management/setup_crm.py)
- [tests/db/__init__.py](tests/db/__init__.py)
- [tests/db/test_profiles.py](tests/db/test_profiles.py)
- [tests/db/test_summaries.py](tests/db/test_summaries.py)

</details>



## Purpose and Scope

The Database Layer provides a Django ORM-based abstraction for managing CRM entities (Lead, Contact, Company, Deal) in the OpenOutreach system. This layer implements the data persistence for LinkedIn profile lifecycle management, from initial URL discovery through qualification, connection, and follow-up stages.

This page documents:
- CRM data model entities and their relationships.
- CRUD operations provided by `leads.py`, `deals.py`, and `chat.py`.
- Profile state management functions and transition logic.
- Fact-based memory extraction (summaries) via `summaries.py`.
- Database initialization via `setup_crm.py`.

## Data Model Overview

OpenOutreach uses Django models to represent LinkedIn profiles and pipeline stages. The data model distinguishes between the identity/data of a person (**Lead**) and their specific journey within a campaign (**Deal**).

### Entity Relationships

```mermaid
erDiagram
    Lead ||--o{ Deal : "has"
    Lead ||--o{ ChatMessage : "has"
    Campaign ||--o{ Deal : "contains"
    Deal ||--o| ChatMessage : "links to"
    
    Lead {
        int pk
        string linkedin_url "Canonical URL"
        string public_identifier "Slug"
        string urn "Voyager URN"
        bool disqualified "Account-level ban"
        jsonb embedding "Vector data"
    }
    
    Deal {
        int pk
        FK lead
        FK campaign
        string state "ProfileState enum"
        string outcome "Outcome enum"
        string reason "Free text"
        int connect_attempts
        jsonb profile_summary "Fact list"
        jsonb chat_summary "Fact list"
    }

    ChatMessage {
        int pk
        string content
        bool is_outgoing
        datetime creation_date
        string linkedin_urn
    }
```

| Entity | Purpose | Created When | Key Attributes |
|--------|---------|--------------|----------------|
| **Lead** | Prospect pool; stores identity and scraped profile data. | Profile URL discovered/scraped. | `public_identifier`, `urn`, `disqualified`. |
| **Deal** | Campaign-specific entry tracking progression. | Lead is qualified for a campaign. | `state` (ProfileState), `outcome`, `profile_summary`. |
| **ChatMessage** | Record of interaction with a Lead. | Syncing Voyager messages. | `content`, `is_outgoing`, `linkedin_urn`. |

**Sources:** [linkedin/db/leads.py:48-51](), [linkedin/db/deals.py:69-74](), [linkedin/db/chat.py:86-96]()

---

## Profile Lifecycle States

The system uses a `ProfileState` enum to manage the lifecycle of a `Deal`. Transitions are managed by the `set_profile_state` function.

### State Transitions

```mermaid
stateDiagram-v2
    [*] --> QUALIFIED: promote_lead_to_deal()
    QUALIFIED --> READY_TO_CONNECT: scheduler logic
    READY_TO_CONNECT --> PENDING: send_connection_request()
    PENDING --> CONNECTED: get_connection_status()
    CONNECTED --> COMPLETED: send_follow_up_message()
    PENDING --> FAILED: timeout/rejection
    CONNECTED --> FAILED: error
    
    note right of QUALIFIED
        Profile approved by LLM/ML
    end note
    
    note right of PENDING
        Request sent, waiting for acceptance
    end note
```

**State Querying:**
- `get_leads_for_qualification`: Returns `Lead` objects that have no `Deal` in the current campaign [linkedin/db/leads.py:81-95]().
- `get_qualified_profiles`: Returns `Deal` objects where `state=QUALIFIED` [linkedin/db/deals.py:121-122]().
- `get_ready_to_connect_profiles`: Returns `Deal` objects where `state=READY_TO_CONNECT` [linkedin/db/deals.py:125-126]().

**Sources:** [linkedin/db/deals.py:10-17](), [linkedin/db/deals.py:75-117](), [linkedin/db/leads.py:81-95]()

---

## CRUD and Enrichment Operations

### Lead Enrichment

The `discover_and_enrich` function handles the transition from a raw URL to an enriched database record.

1. **Discovery:** Extracts URLs from the page using `extract_in_urls` [linkedin/browser/nav.py:41-58]().
2. **API Call:** Fetches full profile data via `PlaywrightLinkedinAPI.get_profile` [linkedin/db/leads.py:156]().
3. **Persistence:** `create_enriched_lead` creates the `Lead` record, caches the Voyager URN, and triggers `embed_from_profile` to store vector data [linkedin/db/leads.py:24-54]().

### Deal State Management

The `set_profile_state` function is the primary entry point for advancing a profile through the pipeline.

- **Idempotency:** Checks if the state is actually changing before logging [linkedin/db/deals.py:97-113]().
- **Task Integration:** Calls `on_deal_state_entered(deal)` to trigger side effects like enqueuing the next lane task [linkedin/db/deals.py:115]().
- **Logging:** Uses `_STATE_LOG_STYLE` to provide colored terminal feedback for state changes [linkedin/db/deals.py:10-17]().

**Sources:** [linkedin/db/leads.py:124-172](), [linkedin/db/deals.py:75-117]()

---

## Fact-Based Memory (Summaries)

OpenOutreach implements a "mem0-style" fact extraction system to provide context to LLMs without sending entire transcripts or raw profile JSON.

### Profile and Chat Summarization

Summaries are stored as JSON fact lists on `Deal.profile_summary` and `Deal.chat_summary`.

- **Lazy Materialization:** `materialize_profile_summary_if_missing` builds the profile summary only when needed (e.g., first follow-up) by re-scraping the lead and extracting facts via LLM [linkedin/db/summaries.py:131-172]().
- **Chat Reconciliation:** `sync_conversation` fetches messages from Voyager and calls `update_chat_summary` [linkedin/db/chat.py:17-28](). The `extract_facts` function uses a specific prompt to convert transcripts into atomic, self-contained factual statements [linkedin/db/summaries.py:26-47]().

```mermaid
flowchart TD
    API["Voyager API"] --> Sync["sync_conversation()"]
    Sync --> DB["ChatMessage (DB)"]
    DB --> Ext["extract_facts() (LLM)"]
    Ext --> Recon["reconcile_facts()"]
    Recon --> Summary["Deal.chat_summary"]
```

**Sources:** [linkedin/db/summaries.py:1-20](), [linkedin/db/summaries.py:131-172](), [linkedin/db/chat.py:17-42]()

---

## CRM Initialization

The database must be bootstrapped before the daemon can run. This is handled by `setup_crm.py`.

### `setup_crm()`

This function ensures the environment is ready:
- **Site Configuration:** Ensures a default `Site` object exists for Django framework requirements [linkedin/management/setup_crm.py:15-22]().
- **Idempotency:** Designed to be safe to run multiple times without duplicating data.

**Sources:** [linkedin/management/setup_crm.py:1-22]()

---

## Key Functions Reference

| Function | File | Description |
|----------|------|-------------|
| `lead_exists` | `leads.py` | Checks for existence by public identifier. |
| `create_enriched_lead` | `leads.py` | Creates `Lead` and stores profile embeddings. |
| `promote_lead_to_deal` | `leads.py` | Creates a `Deal` record for a campaign. |
| `set_profile_state` | `deals.py` | Updates `Deal` state and triggers scheduler hooks. |
| `sync_conversation` | `chat.py` | Fetches Voyager messages and upserts to `ChatMessage`. |
| `extract_facts` | `summaries.py` | LLM boundary for atomic fact extraction. |

**Sources:** [linkedin/db/leads.py:14](), [linkedin/db/leads.py:24](), [linkedin/db/deals.py:75](), [linkedin/db/chat.py:17](), [linkedin/db/summaries.py:95]()

---

# Page: Machine Learning System

# Machine Learning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/daemon.py](linkedin/daemon.py)
- [linkedin/ml/hub.py](linkedin/ml/hub.py)
- [linkedin/ml/qualifier.py](linkedin/ml/qualifier.py)
- [tests/ml/test_qualifier.py](tests/ml/test_qualifier.py)

</details>



The Machine Learning System implements intelligent lead qualification using Bayesian active learning. It progressively learns which profiles match the user's ideal customer profile (ICP) by combining Gaussian Process Regression, profile embeddings, and LLM classification. This system minimizes LLM API costs while maintaining classification quality through a dual-gate auto-decision mechanism and balance-driven candidate selection strategy.

For information about how the ML system integrates with the broader daemon workflow, see [Daemon and Lane System](#3.2). For details on LLM-powered message generation, see [AI-Powered Content Generation](#6.2).

---

## Overview

The ML system operates in four phases:

1.  **Profile Embedding** — Converts LinkedIn profile text into 384-dimensional vectors via FastEmbed.
2.  **Active Learning** — Selects the most informative profiles to label using BALD scores or predicted probabilities.
3.  **Classification** — Auto-decides on confident profiles or queries LLM for uncertain cases.
4.  **Model Training** — Lazily refits the Gaussian Process Regressor after each new label.

**Sources:** [linkedin/ml/qualifier.py:1-11]()

---

## Architecture Diagram: ML Pipeline Components

```mermaid
graph TB
    subgraph "Data Sources"
        Lead[("Lead.description<br/>(SQLite)")]
        Campaign[("Campaign<br/>product_docs,<br/>campaign_objective")]
    end
    
    subgraph "Feature Engineering"
        ProfileText["build_profile_text()<br/>profile_text.py"]
        FastEmbed["FastEmbed model<br/>BAAI/bge-small-en-v1.5"]
        EmbedStore[("profile_embeddings<br/>(DuckDB)")]
    end
    
    subgraph "Active Learning Core"
        QualifyLane["QualifyLane<br/>lanes/qualify.py"]
        BayesianQualifier["BayesianQualifier<br/>ml/qualifier.py"]
        Balance{"Class Balance<br/>Check"}
        Exploit["predicted_probs()<br/>exploit strategy"]
        Explore["bald_scores()<br/>explore strategy"]
    end
    
    subgraph "Decision Making"
        Predict["predict()<br/>returns (prob, entropy, std)"]
        DualGate{"entropy < 0.3<br/>AND<br/>std < 0.05?"}
        AutoDecide["Auto-decision:<br/>prob >= 0.9 → accept<br/>prob < 0.9 → reject"]
        LLMQuery["qualify_with_llm()<br/>LLM classification"]
    end
    
    subgraph "Model Training"
        Update["update(embedding, label)<br/>append to training data"]
        LazyRefit["_ensure_fitted()<br/>PCA + GPR fit"]
        Pipeline["sklearn Pipeline<br/>PCA → Scaler → GPR"]
        Persist["joblib.dump()<br/>campaign_N_model.joblib"]
    end
    
    Lead --> ProfileText
    ProfileText --> FastEmbed
    FastEmbed --> EmbedStore
    
    EmbedStore --> QualifyLane
    Campaign --> QualifyLane
    QualifyLane --> Balance
    
    Balance -->|"n_neg > n_pos"| Exploit
    Balance -->|"n_neg <= n_pos"| Explore
    
    Exploit --> BayesianQualifier
    Explore --> BayesianQualifier
    
    BayesianQualifier --> Predict
    Predict --> DualGate
    
    DualGate -->|"Low uncertainty"| AutoDecide
    DualGate -->|"High uncertainty"| LLMQuery
    
    AutoDecide --> Update
    LLMQuery --> Update
    
    Update --> LazyRefit
    LazyRefit --> Pipeline
    Pipeline --> Persist
```

**Sources:** [linkedin/ml/qualifier.py:47-73](), [linkedin/ml/qualifier.py:160-205](), [linkedin/ml/qualifier.py:330-353]()

---

## Bayesian Qualification

The `BayesianQualifier` class implements a Gaussian Process Regressor (GPR) for probabilistic lead classification. It uses regression with predictions interpreted as probabilities via the survival function of the posterior distribution to incorporate uncertainty naturally.

For details, see [Bayesian Qualification](#5.1).

### Model Architecture

The qualification pipeline consists of three stages wrapped in a single `sklearn.pipeline.Pipeline`:

| Stage | Component | Purpose |
| :--- | :--- | :--- |
| 1. Dimensionality Reduction | `PCA(n_components=N)` | Reduces 384-dim embeddings to N dims. |
| 2. Normalization | `StandardScaler()` | Z-score normalization for numerical stability. |
| 3. Regression | `GaussianProcessRegressor` | Probabilistic classification with uncertainty quantification. |

The GPR uses an RBF kernel with `alpha=0.1` for observation noise and `n_restarts_optimizer=3` for robust hyperparameter optimization.

**Sources:** [linkedin/ml/qualifier.py:160-210]()

### Lazy Retraining Strategy

The model uses lazy retraining: `update(embedding, label)` appends new observations to in-memory training data and invalidates the fitted state [linkedin/ml/qualifier.py:207-219](). The pipeline is only refitted when predictions are requested via `predict()`, `compute_bald()`, or `predict_probs()` [linkedin/ml/qualifier.py:221-231]().

**Sources:** [linkedin/ml/qualifier.py:207-231]()

---

## Profile Embeddings

Profile embeddings are 384-dimensional vectors generated by the `FastEmbed` library using the `BAAI/bge-small-en-v1.5` model. These are stored in a DuckDB table alongside labels and metadata.

For details, see [Profile Embeddings](#5.2).

### Storage Operations

Embeddings are associated with a `lead_id` and `public_identifier`. The system provides utilities to load embeddings for ranking [linkedin/ml/qualifier.py:112-129]() and retrieve labeled data for model training.

**Sources:** [linkedin/ml/qualifier.py:112-129]()

---

## Active Learning Strategy

The qualification system uses a balance-driven candidate selection strategy to determine which profiles to qualify next.

For details, see [Active Learning Strategy](#5.3).

### Candidate Selection Modes

*   **Exploit Mode**: When negative labels outnumber positives (`n_neg > n_pos`), the system selects profiles with the highest predicted qualification probability [linkedin/ml/qualifier.py:195-205]().
*   **Explore Mode**: When labels are balanced or positives dominate, the system selects profiles with the highest BALD (Bayesian Active Learning by Disagreement) score [linkedin/ml/qualifier.py:242-266]().

### BALD Score Computation

BALD measures the information gain by quantifying the model's self-disagreement. It is computed via Monte Carlo sampling from the GP posterior `f ~ N(f_mean, f_std)` [linkedin/ml/qualifier.py:242-266]().

**Sources:** [linkedin/ml/qualifier.py:195-205](), [linkedin/ml/qualifier.py:242-266]()

### LLM Fallback

When the model is uncertain (high entropy or standard deviation) or lacks sufficient training data, it falls back to `qualify_with_llm()` [linkedin/ml/qualifier.py:47-73](). This function uses a structured `QualificationDecision` model to get a boolean result and a text reason from the LLM.

**Sources:** [linkedin/ml/qualifier.py:41-73]()

---

## Analytics Pipeline

The analytics layer uses dbt (data build tool) with DuckDB to transform CRM data into ML training sets and performance reports.

For details, see [Analytics Pipeline](#5.4).

### Mart Models

*   **`ml_connection_accepted`**: A mart model that produces a binary classification dataset for predicting connection acceptance based on profile features.
*   **Staging Models**: Models like `stg_leads` and `stg_deals` parse JSON data from the SQLite CRM into structured columns for analysis.

**Sources:** [linkedin/daemon.py:32-36]() (implied task flow)

---

## Campaign Kits and Freemium Support

OpenOutreach supports "Freemium" campaigns using pre-trained models and configurations downloaded from HuggingFace.

### Kit Loading

The `linkedin/ml/hub.py` module handles downloading and loading these kits:
*   `fetch_kit()`: Lazy-loads and caches the kit config and model [linkedin/ml/hub.py:93-115]().
*   `load_kit_model()`: Loads an `sklearn`-compatible estimator (usually a `joblib` file) from the kit [linkedin/ml/hub.py:71-91]().

### Kit Qualifier

The `KitQualifier` class uses these pre-trained models to rank profiles without requiring local training data [linkedin/ml/qualifier.py:387-418]().

**Sources:** [linkedin/ml/hub.py:71-115](), [linkedin/ml/qualifier.py:387-418]()

---

# Page: Bayesian Qualification

# Bayesian Qualification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/daemon.py](linkedin/daemon.py)
- [linkedin/ml/hub.py](linkedin/ml/hub.py)
- [linkedin/ml/qualifier.py](linkedin/ml/qualifier.py)
- [tests/ml/test_qualifier.py](tests/ml/test_qualifier.py)

</details>



## Purpose and Scope

This page documents the `BayesianQualifier` class, which implements a Gaussian Process Regressor (GPR) for active learning-based lead qualification. The qualifier learns to predict whether a LinkedIn profile matches the ideal customer profile by training on profile embeddings and binary qualification labels (qualified/disqualified).

**Scope**: This page covers the internal architecture, training mechanics, and prediction interface of the `BayesianQualifier` class. For information about the active learning strategy (explore/exploit selection, auto-decision gating, LLM fallback), see [Active Learning Strategy](5.3). For details on profile embedding generation and storage, see [Profile Embeddings](5.2).

**Sources**: [linkedin/ml/qualifier.py:160-176](), [linkedin/daemon.py:24-24]()

---

## System Overview

The `BayesianQualifier` uses a Gaussian Process Regressor to model the probability that a profile is qualified. Unlike Gaussian Process Classification (GPC), which uses Laplace approximation and can produce degenerate 0.5 probabilities on weakly separable data, GPR provides exact closed-form posterior inference [linkedin/ml/qualifier.py:164-168](). Probabilities are computed as $P(f > 0.5)$ from the GP posterior, which naturally incorporates uncertainty and stays in $[0, 1]$ without clipping [linkedin/ml/qualifier.py:167-168]().

The qualifier operates in an incremental learning mode: training data is accumulated via `update(embedding, label)` calls [linkedin/ml/qualifier.py:204-208](), and the model is lazily re-fitted on **all** accumulated data whenever predictions are needed [linkedin/ml/qualifier.py:174-175](). This $O(n^3)$ refitting cost is acceptable because qualification typically processes dozens to hundreds of profiles.

**Sources**: [linkedin/ml/qualifier.py:160-176](), [linkedin/ml/qualifier.py:204-208]()

---

## Pipeline Architecture

The `BayesianQualifier._pipeline` is a three-stage sklearn `Pipeline` that transforms 384-dimensional FastEmbed profile embeddings into qualification probabilities:

### Qualification Data Flow
```mermaid
graph LR
    Input["384-dim embedding<br/>(np.ndarray)"]
    PCA["PCA<br/>sklearn.decomposition.PCA<br/>n_components via LML"]
    Scaler["StandardScaler<br/>sklearn.preprocessing.StandardScaler"]
    GPR["GaussianProcessRegressor<br/>sklearn.gaussian_process.GPR<br/>kernel: ConstantKernel * RBF"]
    Output["Predicted probability<br/>P(f > 0.5)"]
    
    Input --> PCA
    PCA --> Scaler
    Scaler --> GPR
    GPR --> Output
```

**Pipeline Stages**:

| Stage | Class | Purpose |
|-------|-------|---------|
| 1. Dimensionality Reduction | `sklearn.decomposition.PCA` | Reduces 384 dimensions to 2-20 (selected via log marginal likelihood) to avoid overfitting [linkedin/ml/qualifier.py:238-270](). |
| 2. Normalization | `sklearn.preprocessing.StandardScaler` | Centers and scales PCA-transformed features for stable GP training [linkedin/ml/qualifier.py:263-263](). |
| 3. Regression | `sklearn.gaussian_process.GaussianProcessRegressor` | Learns a probabilistic function from PCA features to qualification labels [linkedin/ml/qualifier.py:264-264](). |

**Sources**: [linkedin/ml/qualifier.py:238-270](), [linkedin/ml/qualifier.py:96-109]()

---

## Gaussian Process Regressor Configuration

The GPR uses an RBF (Radial Basis Function) kernel with a constant multiplier [linkedin/ml/qualifier.py:252-252]().

**Hyperparameters**:

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `kernel` | `ConstantKernel(1.0) * RBF(...)` | Constant kernel controls output scale; RBF assumes smooth function [linkedin/ml/qualifier.py:252-252](). |
| `alpha` | `0.1` | Noise level (regularization) to prevent overfitting [linkedin/ml/qualifier.py:255-255](). |
| `n_restarts_optimizer` | `3` | Number of restarts for kernel hyperparameter optimization [linkedin/ml/qualifier.py:256-256](). |
| `random_state` | `seed` | Ensures reproducible kernel optimization [linkedin/ml/qualifier.py:188-188](). |

**Sources**: [linkedin/ml/qualifier.py:252-256](), [linkedin/ml/qualifier.py:188-188]()

---

## Training Data Management

### Incremental Updates

Training data is stored in-memory as two lists: `_X` (embeddings) and `_y` (labels). New observations are added via `update()` [linkedin/ml/qualifier.py:204-208]():

```python
def update(self, embedding: np.ndarray, label: int):
    self._X.append(embedding.astype(np.float64).ravel())
    self._y.append(int(label))
    self._fitted = False
```

### Lazy Refitting

The model is only re-fitted when predictions are requested **and** the fit is invalidated. This avoids redundant operations when multiple labels arrive in quick succession.

### Training Lifecycle
```mermaid
graph TD
    UpdateCall["update(embedding, label)"]
    AppendData["Append to _X, _y"]
    Invalidate["Set _fitted = False"]
    PredictCall["predict() or compute_bald() called"]
    CheckFitted{"_fitted?"}
    EnsureFitted["_fit_if_needed()"]
    CheckData{"len(_y) >= 2<br/>AND<br/>both classes?"}
    SelectPCA["CV PCA dims via LML"]
    FitPipeline["Fit Pipeline(PCA, Scaler, GPR)"]
    SetFitted["Set _fitted = True"]
    ReturnResult["Return prediction"]
    
    UpdateCall --> AppendData
    AppendData --> Invalidate
    PredictCall --> CheckFitted
    CheckFitted -->|True| ReturnResult
    CheckFitted -->|False| EnsureFitted
    EnsureFitted --> CheckData
    CheckData -->|No| ReturnResult
    CheckData -->|Yes| SelectPCA
    SelectPCA --> FitPipeline
    FitPipeline --> SetFitted
    SetFitted --> ReturnResult
```

**Fitting Requirements**:
- At least 2 observations [linkedin/ml/qualifier.py:229-229]().
- Both classes (qualified and disqualified) present [linkedin/ml/qualifier.py:230-230]().

**Sources**: [linkedin/ml/qualifier.py:204-208](), [linkedin/ml/qualifier.py:227-285]()

---

## PCA Dimensionality Selection

PCA dimensionality is selected by maximizing the GPR's log marginal likelihood (LML). The system tries candidate dimensions `{2, 4, 6, 10, 15, 20}` (capped by the number of observations) and selects the one with the highest LML [linkedin/ml/qualifier.py:243-270]().

**Sources**: [linkedin/ml/qualifier.py:243-270]()

---

## Prediction Interface

The `BayesianQualifier` provides several prediction methods:

### `predict(embedding) → tuple[float, float, float] | None`

Returns `(prob, entropy, std)` for a **single** embedding [linkedin/ml/qualifier.py:318-333]().

| Return Value | Type | Description |
|--------------|------|-------------|
| `prob` | `float` | Predicted probability of qualification $P(f > 0.5)$ [linkedin/ml/qualifier.py:331-331](). |
| `entropy` | `float` | Binary entropy of the prediction [linkedin/ml/qualifier.py:332-332](). |
| `std` | `float` | GP posterior standard deviation [linkedin/ml/qualifier.py:330-330](). |

### `compute_bald(embeddings) → np.ndarray | None`

Computes BALD (Bayesian Active Learning by Disagreement) scores via Monte Carlo sampling from the GP posterior [linkedin/ml/qualifier.py:335-361]().

1. Draw `n_mc_samples` (default 100) from the GP posterior [linkedin/ml/qualifier.py:353-353]().
2. Compute `BALD = H(E[p]) - E[H(p)]` [linkedin/ml/qualifier.py:358-358]().

Higher BALD scores indicate candidates that the model is most "disagreed" about, making them high-value targets for exploration [linkedin/ml/qualifier.py:170-172]().

**Sources**: [linkedin/ml/qualifier.py:318-361](), [linkedin/ml/qualifier.py:170-172]()

---

## Model Persistence

While the `BayesianQualifier` class handles the logic, persistence is often managed via external serialization (e.g., `joblib`). In the context of the "Freemium" campaign kit, pre-trained models are loaded via `linkedin/ml/hub.py` [linkedin/ml/hub.py:71-90]().

**Sources**: [linkedin/ml/hub.py:71-90]()

---

## Profile Ranking

The `rank_profiles()` method sorts profiles by their raw prediction score (descending) [linkedin/ml/qualifier.py:387-402](). This is used to prioritize which leads to contact first.

**Sources**: [linkedin/ml/qualifier.py:387-402](), [linkedin/ml/qualifier.py:132-146]()

---

## BayesianQualifier Class Interface

### Constructor

```python
BayesianQualifier(seed=42, embedding_dim=384, n_mc_samples=100, campaign=None)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `seed` | `int` | `42` | Random seed for reproducible results [linkedin/ml/qualifier.py:181-181](). |
| `embedding_dim` | `int` | `384` | Expected embedding dimensionality [linkedin/ml/qualifier.py:180-180](). |
| `n_mc_samples` | `int` | `100` | Number of samples for BALD computation [linkedin/ml/qualifier.py:182-182](). |

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `n_obs` | `int` | Total number of training observations [linkedin/ml/qualifier.py:191-192](). |
| `class_counts` | `tuple[int, int]` | Count of `(negative, positive)` labels [linkedin/ml/qualifier.py:195-202](). |

**Sources**: [linkedin/ml/qualifier.py:178-202]()

---

## Comparison with KitQualifier

The system also supports a `KitQualifier` which uses a static, pre-trained model downloaded from HuggingFace [linkedin/ml/hub.py:26-48](). Unlike the `BayesianQualifier`, the `KitQualifier` does not learn incrementally; it provides rankings based on a fixed estimator [linkedin/ml/qualifier.py:438-460]().

**Sources**: [linkedin/ml/qualifier.py:438-460](), [linkedin/ml/hub.py:26-48]()

---

# Page: Profile Embeddings

# Profile Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/conf.py](linkedin/conf.py)
- [linkedin/ml/embeddings.py](linkedin/ml/embeddings.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/ml/test_embeddings.py](tests/ml/test_embeddings.py)

</details>



## Purpose and Scope

This page documents the embedding system that converts LinkedIn profile data into 384-dimensional numerical vectors for machine learning operations. Profile embeddings enable semantic similarity comparisons and serve as input features for the Bayesian qualification model documented in section 5.1.

In the OpenOutreach architecture, embeddings are stored within the Django CRM database (`Lead` model) as binary data, while the `linkedin.ml.embeddings` module provides the utilities for generation via the FastEmbed library.

**Sources:** [linkedin/ml/embeddings.py:1-41](), [tests/ml/test_embeddings.py:39-148]()

---

## System Architecture

The embedding system bridges natural language profile data to numerical representations. The following diagram shows the data flow from the Django `Lead` model through text construction, embedding generation, and persistent storage back into the database.

### Data Flow: Text to Vector Space
```mermaid
flowchart TB
    subgraph "Natural Language Space"
        Lead["Lead Model (Django)<br/>description field (JSON)"]
        Build["build_profile_text()<br/>Concatenate fields"]
        Text["Profile Text<br/>(lowercased string)"]
    end
    
    subgraph "Code Entity Space"
        EmbedUtil["linkedin.ml.embeddings.embed_text()"]
        Model["FastEmbed TextEmbedding<br/>BAAI/bge-small-en-v1.5"]
        Vector["np.ndarray<br/>(384,) float32"]
    end
    
    subgraph "Persistence"
        Setter["Lead.embedding_array setter"]
        ToBytes["numpy.tobytes()"]
        DB["SQLite Lead Table<br/>embedding BLOB column"]
    end
    
    Lead --> Build
    Build --> Text
    Text --> EmbedUtil
    EmbedUtil --> Model
    Model --> Vector
    Vector --> Setter
    Setter --> ToBytes
    ToBytes --> DB
```
**Sources:** [linkedin/ml/embeddings.py:29-33](), [tests/ml/test_embeddings.py:39-61](), [linkedin/conf.py:64-78]()

---

## FastEmbed Integration

### Model Selection

OpenOutreach uses the **BAAI/bge-small-en-v1.5** model from the FastEmbed library. This model is specifically chosen for its balance between performance and small footprint, generating 384-dimensional embeddings.

| Property | Value |
|----------|-------|
| Model Name | `BAAI/bge-small-en-v1.5` |
| Embedding Dimension | 384 |
| Data Type | `np.float32` |
| Cache Directory | `.cache/fastembed` |

**Sources:** [linkedin/conf.py:70](), [linkedin/conf.py:18](), [linkedin/ml/embeddings.py:22-25]()

### Lazy Model Initialization

The embedding model is loaded as a singleton on first use to avoid unnecessary memory overhead during startup. The `_get_model()` function handles this lazy initialization and ensures the cache directory exists.

```mermaid
sequenceDiagram
    participant Caller
    participant GE as _get_model()
    participant FE as fastembed.TextEmbedding
    
    Caller->>GE: embed_text("profile text")
    alt _model is None
        GE->>FE: Initialize(model_name, cache_dir)
        FE-->>GE: Model Instance
        GE->>GE: Set global _model
    end
    GE-->>Caller: _model
```
**Sources:** [linkedin/ml/embeddings.py:16-26]()

### Embedding API

The `linkedin.ml.embeddings` module exposes two primary functions for generating vectors:

| Function | Input | Output | Implementation |
|----------|-------|--------|----------------|
| `embed_text(text)` | `str` | `np.ndarray (384,)` | Wraps `model.embed` and returns the first element as `float32`. |
| `embed_texts(texts)` | `list[str]` | `np.ndarray (N, 384)` | Batch processes multiple strings for efficiency. |

**Sources:** [linkedin/ml/embeddings.py:29-40](), [tests/ml/test_embeddings.py:14-37]()

---

## Storage Mechanism

### Lead Model Integration

Unlike temporary analytics data, profile embeddings are stored directly on the `Lead` model in the Django database. This ensures that every lead discovered by the system has a persistent numerical representation for the lifetime of the record.

| Field / Property | Type | Description |
|------------------|------|-------------|
| `embedding` | `BinaryField` | Stores the raw bytes of the numpy array (`tobytes()`). |
| `embedding_array` | `@property` | A getter/setter that handles conversion between `bytes` and `np.ndarray`. |

**Sources:** [tests/ml/test_embeddings.py:40-61]()

### Data Recovery and Labeling

For machine learning training, the system must retrieve both the features (embeddings) and the labels (qualification outcomes). This is performed by `Lead.get_labeled_arrays(campaign)`.

Labels are derived from the associated `Deal` state:
- **Positive (1)**: `ProfileState.QUALIFIED`.
- **Negative (0)**: `ProfileState.FAILED` with `Outcome.WRONG_FIT`.
- **Ignored**: Operational failures (e.g., `Outcome.UNKNOWN`) are excluded from training data to avoid noise.

```mermaid
flowchart LR
    subgraph "CRM Entities"
        L[Lead]
        D[Deal]
    end
    
    L -- "embedding" --> X["Feature Matrix (X)"]
    D -- "state/outcome" --> Y["Label Vector (y)"]
    
    X & Y --> Train["Bayesian GPR Training"]
```
**Sources:** [tests/ml/test_embeddings.py:79-130]()

---

## Testing and Validation

The embedding system is validated through `pytest` with specific attention to dimensionality and data persistence.

### Mocking in Tests
To avoid downloading the heavy ONNX model during unit tests, a global fixture `_mock_embeddings` is used. It stubs `embed_text` to return a 384-dimension vector of ones unless the test is marked with `@pytest.mark.no_embed_mock`.

**Sources:** [tests/conftest.py:21-29](), [tests/ml/test_embeddings.py:12-14]()

### Validation Checks
1. **Dimensionality**: Ensures the model consistently outputs `(384,)` for single inputs and `(N, 384)` for batch inputs. [tests/ml/test_embeddings.py:14-37]()
2. **Persistence**: Verifies that `Lead.embedding_array` correctly serializes to the database and deserializes back to an identical numpy array. [tests/ml/test_embeddings.py:40-61]()
3. **Filtering**: Confirms that `get_labeled_arrays` correctly filters out leads without embeddings or those with ambiguous outcomes. [tests/ml/test_embeddings.py:111-130]()

---

# Page: Active Learning Strategy

# Active Learning Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/ml/qualifier.py](linkedin/ml/qualifier.py)
- [linkedin/pipeline/pools.py](linkedin/pipeline/pools.py)
- [linkedin/pipeline/qualify.py](linkedin/pipeline/qualify.py)
- [tests/ml/test_qualifier.py](tests/ml/test_qualifier.py)
- [tests/test_pools.py](tests/test_pools.py)
- [tests/test_qualify.py](tests/test_qualify.py)

</details>



## Purpose and Scope

This page documents the active learning strategy used by OpenOutreach to intelligently select and qualify LinkedIn profiles. The system employs a **balance-driven explore/exploit approach** backed by a Gaussian Process Regressor to minimize LLM API calls while maintaining classification quality.

The strategy focuses on four key areas:
1.  **Balance-driven candidate selection**: Switching between exploration (information gain) and exploitation (pipeline filling).
2.  **BALD Score Computation**: Quantifying the value of a label for model training.
3.  **Auto-decision gating**: Using entropy and posterior standard deviation to bypass LLM queries.
4.  **LLM Fallback**: Leveraging structured LLM outputs when the Bayesian model is uncertain.

**Sources:** [linkedin/ml/qualifier.py:1-176](), [linkedin/pipeline/pools.py:1-162]()

---

## Overview: The Active Learning Loop

The qualification process operates in a continuous loop where the system selects candidates based on the current state of the Bayesian model. Unlike static classification, OpenOutreach uses the model's uncertainty to decide which profile should be labeled next by the LLM.

### Active Learning Decision Flow

```mermaid
graph TB
    Start["run_qualification()"] --> GetCand["fetch_qualification_candidates()"]
    GetCand --> CheckCount{"len(candidates)"}
    CheckCount -->|0| Done2["Return None"]
    CheckCount -->|1| SingleCandidate["Use only candidate"]
    CheckCount -->|>1| CheckBalance["qualifier.acquisition_scores()"]
    
    CheckBalance -->|n_neg > n_pos| Exploit["EXPLOIT STRATEGY<br/>predicted_probs(embeddings)<br/>Select highest prob"]
    CheckBalance -->|n_neg <= n_pos| Explore["EXPLORE STRATEGY<br/>compute_bald(embeddings)<br/>Select highest BALD"]
    
    Exploit --> Selected["candidate = candidates[argmax(scores)]"]
    Explore --> Selected
    SingleCandidate --> Selected
    
    Selected --> Predict["qualifier.predict(embedding)<br/>→ (prob, entropy, std)"]
    Predict --> CheckFitted{"result is not None<br/>AND model fitted?"}
    
    CheckFitted -->|No| LLMQuery["qualify_with_llm()<br/>Query LLM for classification"]
    CheckFitted -->|Yes| CheckThresholds{"entropy < 0.3<br/>AND std < 0.05?"}
    
    CheckThresholds -->|No| LLMQuery
    CheckThresholds -->|Yes| CheckProb{"prob >= 0.9?"}
    
    CheckProb -->|Yes| AutoAccept["Auto-accept<br/>label=1"]
    CheckProb -->|No| AutoReject["Auto-reject<br/>label=0"]
    
    AutoAccept --> Record["_save_qualification_result()<br/>qualifier.update() + promote/disqualify"]
    AutoReject --> Record
    LLMQuery --> Record
    
    Record --> Done3["Return public_id"]
```

**Sources:** [linkedin/pipeline/qualify.py:44-100](), [linkedin/ml/qualifier.py:160-250]()

---

## Balance-Driven Candidate Selection

The system uses a **class balance check** in `BayesianQualifier.acquisition_scores` to decide whether to exploit (seek likely positives) or explore (seek informative labels). This ensures that the model learns the decision boundary effectively while still prioritizing lead generation.

### Selection Logic

| Condition | Strategy | Method | Selection Criterion |
|-----------|----------|--------|---------------------|
| `n_negatives > n_positives` | **Exploit** | `predict_probs()` | Highest predicted probability |
| `n_negatives <= n_positives` | **Explore** | `compute_bald()` | Highest BALD score |

When the pipeline is starved for leads (negatives outnumber positives), the system **exploits** by selecting candidates most likely to be qualified. When classes are balanced, it **explores** to maximize information gain.

### Adaptive Search Gating

The `_needs_search` function implements an adaptive threshold to prevent the "infinite search" bug. It forces the system to qualify existing leads before searching for more if the current pool has no high-probability candidates in exploit mode.

**Sources:** [linkedin/pipeline/qualify.py:54-71](), [linkedin/pipeline/pools.py:34-82]()

---

## Exploration via BALD

**BALD (Bayesian Active Learning by Disagreement)** measures how much the model disagrees with itself. High BALD scores indicate profiles where labeling will significantly reduce the model's uncertainty.

### BALD Computation Implementation

BALD is computed in `BayesianQualifier.compute_bald` using Monte Carlo sampling:
1.  **Posterior Sampling**: Draws `n_mc_samples` (default 100) from the GP posterior $f \sim \mathcal{N}(\mu, \sigma)$.
2.  **Probability Transformation**: Samples are passed through a cumulative distribution function or clipped to $[0, 1]$.
3.  **Entropy Calculation**:
    *   `H_pred`: Entropy of the mean probability.
    *   `H_expected`: Mean of the entropies of individual samples.
4.  **Final Score**: `BALD = H_pred - H_expected`.

**Sources:** [linkedin/ml/qualifier.py:178-220](), [tests/ml/test_qualifier.py:88-115]()

---

## Auto-Decision Gating

The system uses a **dual-gate mechanism** to bypass LLM calls for high-confidence predictions. This is handled in the `QualifyLane` or `run_qualification` orchestration logic.

### Dual Threshold Requirements

| Threshold | Configuration Key | Default | Purpose |
|-----------|-------------------|---------|---------|
| **Entropy** | `qualification_entropy_threshold` | 0.3 | Measures predictive uncertainty |
| **Posterior Std** | `qualification_max_auto_std` | 0.05 | Measures data density near candidate |

A profile is auto-accepted if `entropy < 0.3`, `std < 0.05`, and `prob >= 0.9`. It is auto-rejected if the thresholds are met but `prob < 0.9`.

### Gating in Code Entity Space

```mermaid
graph LR
    subgraph "linkedin/ml/qualifier.py"
        BQ["BayesianQualifier.predict()"]
        EP["_binary_entropy()"]
        PS["_prob_above_half()"]
    end
    
    subgraph "linkedin/pipeline/qualify.py"
        RQ["run_qualification()"]
        SQ["_save_qualification_result()"]
    end

    RQ --> BQ
    BQ --> EP
    BQ --> PS
    RQ -- "entropy < 0.3 & std < 0.05" --> SQ
    RQ -- "uncertain" --> LLM["qualify_with_llm()"]
```

**Sources:** [linkedin/ml/qualifier.py:80-90](), [linkedin/pipeline/qualify.py:77-100]()

---

## LLM Fallback Logic

When the Bayesian model is in a "Cold Start" phase (fewer than 2 classes or low observation count) or the uncertainty thresholds are exceeded, the system falls back to `qualify_with_llm`.

### LLM Qualification Flow

1.  **Profile Text Construction**: `_fetch_profile_text` gathers data from the `Lead` and `Profile` models [linkedin/pipeline/qualify.py:123-133]().
2.  **Prompt Rendering**: The `qualify_lead.j2` template is rendered with campaign objectives and product documentation [linkedin/ml/qualifier.py:56-63]().
3.  **Structured Output**: An `Agent` uses the `QualificationDecision` Pydantic model to ensure the LLM returns a boolean `qualified` field and a string `reason` [linkedin/ml/qualifier.py:41-73]().
4.  **Model Update**: The resulting label (1 or 0) is passed back to `qualifier.update(embedding, label)`, triggering a lazy refit of the Gaussian Process [linkedin/pipeline/qualify.py:109-110]().

### LLM Implementation Details

| Function | File | Role |
|----------|------|------|
| `qualify_with_llm` | [linkedin/ml/qualifier.py:47-74]() | Executes the LLM agent call |
| `run_agent_sync` | [linkedin/llm.py]() | Synchronous wrapper for async LLM calls |
| `QualificationDecision` | [linkedin/ml/qualifier.py:41-45]() | Pydantic schema for structured output |

**Sources:** [linkedin/ml/qualifier.py:41-74](), [linkedin/pipeline/qualify.py:87-100]()

---

## Model Refitting and Persistence

The `BayesianQualifier` uses a lazy refitting strategy. The model is marked as `_fitted = False` whenever `update()` is called.

### Refit Pipeline

The internal `_pipeline` consists of:
1.  **StandardScaler**: Normalizes the embedding dimensions.
2.  **GaussianProcessRegressor (GPR)**: Fits the RBF kernel to the accumulated `_X` (embeddings) and `_y` (labels).

```mermaid
graph TB
    subgraph "BayesianQualifier State"
        X["_X (list of embeddings)"]
        Y["_y (list of labels)"]
        Fitted["_fitted (bool)"]
    end
    
    Update["update(emb, label)"] --> Invalidate["_fitted = False"]
    Predict["predict()"] --> Check{"_fitted?"}
    Check -->|No| Fit["_fit_if_needed()"]
    Fit --> Scaler["StandardScaler.fit_transform(X)"]
    Scaler --> GPR["GaussianProcessRegressor.fit()"]
    GPR --> SetFitted["_fitted = True"]
```

**Sources:** [linkedin/ml/qualifier.py:160-189](), [tests/ml/test_qualifier.py:26-57]()

---

# Page: Analytics Pipeline

# Analytics Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/daemon.py](linkedin/daemon.py)
- [linkedin/ml/hub.py](linkedin/ml/hub.py)
- [linkedin/ml/qualifier.py](linkedin/ml/qualifier.py)
- [tests/ml/test_qualifier.py](tests/ml/test_qualifier.py)

</details>



The Analytics Pipeline transforms raw CRM data into structured datasets for machine learning and reporting. Built on **dbt** (data build tool) and **DuckDB**, it extracts data from the SQLite CRM database, applies transformations through staging views, and produces mart tables optimized for ML training. All operations are read-only—the pipeline never modifies CRM data.

For information about the ML qualification system that consumes these datasets, see [Bayesian Qualification](#5.1) and [Active Learning Strategy](#5.3).

Sources: [linkedin/daemon.py:726-735](), [linkedin/ml/qualifier.py:160-176]()

---

## Architecture

The analytics pipeline uses a dual-database architecture where DuckDB attaches the SQLite CRM database and builds analytical tables in a separate analytics database.

### System Connectivity

The following diagram bridges the "Natural Language Space" of analytics concepts to the "Code Entity Space" using specific file paths and identifiers.

```mermaid
flowchart TB
    subgraph "Source: SQLite CRM"
        CRM_DB[("assets/data/crm.db")]
        Lead["crm.models.Lead"]
        Deal["crm.models.Deal"]
        Stage["crm.models.Stage"]
    end
    
    subgraph "dbt Project (analytics/)"
        Profile["profiles.yml<br/>(DuckDB + SQLite attach)"]
        Staging["models/staging/<br/>stg_leads, stg_deals, stg_stages"]
        Marts["models/marts/<br/>ml_connection_accepted"]
        Tests["_marts.yml<br/>Schema tests"]
    end
    
    subgraph "Target: DuckDB Analytics"
        Analytics_DB[("assets/data/analytics.duckdb")]
        Stg_Tables["Staging views<br/>(stg_leads, stg_deals, stg_stages)"]
        Mart_Tables["Mart tables<br/>(ml_connection_accepted)"]
    end
    
    subgraph "Orchestration"
        Daemon["linkedin/daemon.py<br/>_rebuild_analytics()"]
        Make["Makefile<br/>'make analytics'"]
    end
    
    CRM_DB --> Profile
    Lead --> Profile
    Deal --> Profile
    Stage --> Profile
    
    Profile --> Staging
    Staging --> Marts
    Marts --> Tests
    
    Staging --> Stg_Tables
    Marts --> Mart_Tables
    
    Stg_Tables --> Analytics_DB
    Mart_Tables --> Analytics_DB
    
    Daemon -->|"subprocess.run"| Profile
    Make -->|"dbt run"| Profile
```

**Key Architecture Decisions**:

| Component | Technology | Location | Purpose |
|-----------|-----------|----------|---------|
| Source Database | SQLite | `assets/data/crm.db` | Operational CRM data (Django models) |
| Analytics Database | DuckDB | `assets/data/analytics.duckdb` | Read-only analytical views and ML datasets |
| Transformation Engine | dbt-core 1.11.x | `analytics/` | SQL-based data transformation pipeline |
| Database Adapter | dbt-duckdb 1.10.x | `requirements/base.txt` | DuckDB-specific dbt adapter with SQLite attachment |

The SQLite database is attached to DuckDB via the `profiles.yml` configuration, allowing dbt to query CRM tables directly without ETL copying.

Sources: [linkedin/daemon.py:726-735](), [linkedin/ml/qualifier.py:112-129]()

---

## Data Flow

The transformation logic flows from raw Django model tables into cleaned staging views, culminating in labeled datasets for machine learning.

```mermaid
flowchart LR
    subgraph "Source (SQLite)"
        L["common_lead"]
        D["crm_deal"]
        S["common_stage"]
    end
    
    subgraph "Staging (DuckDB Views)"
        SL["stg_leads<br/>Parse JSON description"]
        SD["stg_deals<br/>Standardize fields"]
        SS["stg_stages<br/>Map to ProfileState"]
    end
    
    subgraph "Marts (DuckDB Tables)"
        ML["ml_connection_accepted<br/>Binary target: accepted"]
    end
    
    L -->|"SQLite attach"| SL
    D -->|"SQLite attach"| SD
    S -->|"SQLite attach"| SS
    
    SL --> ML
    SD --> ML
    SS --> ML
```

**Transformation Stages**:

1. **Staging**: Parse JSON fields from the `Lead.description` attribute (which contains raw Voyager API data), extract structured attributes (industry, location, positions, education), and standardize column names.
2. **Marts**: Join staging views, compute derived features (like tenure or seniority), filter to relevant records, and produce ML-ready datasets.

Sources: [linkedin/ml/qualifier.py:112-129](), [linkedin/ml/qualifier.py:47-73]()

---

## Staging Models

Staging models are materialized as **views** in DuckDB, providing cleaned and parsed versions of raw CRM tables. They live in `analytics/models/staging/`.

| Model | Source Table | Key Transformations |
|-------|--------------|---------------------|
| `stg_leads` | `crm.common_lead` | Parse `description` JSON → extract `industry_name`, `geo_name`, positions, and education arrays. |
| `stg_deals` | `crm.crm_deal` | Join with contacts and leads; standardize status fields. |
| `stg_stages` | `crm.common_stage` | Map stage names to internal `ProfileState` logic. |

`stg_leads` is critical for ML as it extracts nested JSON fields from the `Lead.description` column, which stores the full LinkedIn profile data returned by the Voyager API. This enables downstream models to access specific profile attributes without complex SQL parsing.

Sources: [linkedin/ml/qualifier.py:117-129](), [linkedin/ml/qualifier.py:47-63]()

---

## Mart Models

Mart models produce analytics-ready datasets. The primary mart is `ml_connection_accepted`, which creates a binary classification training set for predicting whether a LinkedIn connection request will be accepted.

### ml_connection_accepted

**Purpose**: Generate a labeled dataset to train models that predict connection acceptance probability based on profile attributes.

**Target Variable**:
- `accepted = 1`: Profile reached a connected state (e.g., `CONNECTED` or `COMPLETED`).
- `accepted = 0`: Profile remained in a `PENDING` state for a significant duration.

**Feature Engineering**:
The model extracts **24 mechanical features** from the positions and education JSON arrays:

| Feature Category | Examples |
|------------------|----------|
| Position Features | `num_positions`, `total_months_experience`, `current_position_tenure_months` |
| Title Features | `seniority_level`, `has_vp_title`, `has_founder_title` |
| Education Features | `num_education`, `highest_degree_level` |
| Industry/Geo | `industry_name`, `geo_name` |

The `profile_text` column contains the full concatenated profile text (generated via `build_profile_text()`) for downstream keyword-based feature extraction or embedding generation.

Sources: [linkedin/ml/qualifier.py:36-38](), [linkedin/ml/qualifier.py:160-176]()

---

## Execution and Integration

### Manual Execution
Developers can trigger the pipeline manually using the project's Makefile:
- `make analytics`: Runs `dbt run` to rebuild all models.
- `make analytics-test`: Runs `dbt test` to validate data quality.

### Daemon Integration
The `Daemon` in `linkedin/daemon.py` manages the lifecycle of the analytics database. It periodically rebuilds models to ensure the ML system has access to the latest labeled data.

```python
# linkedin/daemon.py (conceptual)
def _rebuild_analytics():
    """Run dbt models with a timeout."""
    subprocess.run(
        ["dbt", "run", "--profiles-dir", "analytics", "--project-dir", "analytics"],
        timeout=120,
        check=True
    )
```

Sources: [linkedin/daemon.py:726-735]()

---

## Relationship to ML System

While the analytics pipeline produces mechanical features, the current `BayesianQualifier` primarily utilizes high-dimensional embeddings.

1. **Embeddings**: The `Lead.get_embedding(session)` method retrieves 384-dimensional vectors from DuckDB [linkedin/ml/qualifier.py:121-122]().
2. **Qualification**: The `BayesianQualifier` uses these embeddings to perform Gaussian Process Regression [linkedin/ml/qualifier.py:160-176]().
3. **Active Learning**: The system uses BALD (Bayesian Active Learning by Disagreement) scores to select candidates from the pool [linkedin/ml/qualifier.py:170-172]().

The mart models in the analytics pipeline serve as the foundation for **future mechanical-feature-based models** and provide the labeled data used to evaluate the performance of the current embedding-based qualifier.

Sources: [linkedin/ml/qualifier.py:160-176](), [linkedin/ml/qualifier.py:204-220](), [tests/ml/test_qualifier.py:88-115]()

---

# Page: Message Personalization

# Message Personalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/template-variables.md](docs/template-variables.md)
- [docs/templating.md](docs/templating.md)
- [linkedin/agents/follow_up.py](linkedin/agents/follow_up.py)
- [linkedin/browser/session.py](linkedin/browser/session.py)
- [linkedin/setup/self_profile.py](linkedin/setup/self_profile.py)
- [linkedin/templates/prompts/follow_up_agent.j2](linkedin/templates/prompts/follow_up_agent.j2)

</details>



**Purpose:** This document explains the two-stage message rendering system used for follow-up messages and LLM-based profile qualification. OpenOutreach uses Jinja2 templates combined with LLM post-processing to generate personalized outreach messages for LinkedIn contacts.

**Scope:** Covers the template structure, available variables, the agentic decision flow, and AI-powered content generation. For the overall messaging workflow and when messages are sent, see [Follow-up Messaging](#4.2.5). For LLM configuration and API setup, see [Configuration](#2.2).

---

## Overview

OpenOutreach personalizes messages through a structured agentic pipeline rather than static templates. The system uses a **ReAct agent** pattern to handle conversations:

1. **Context Assembly** — Gathering profile data, campaign objectives, and conversation history.
2. **LLM Decision** — An LLM (via `pydantic-ai`) decides whether to send a message, wait, or close the deal.
3. **Structured Output** — The LLM returns a `FollowUpDecision` object containing the message text and timing.

This approach moves beyond simple string interpolation to "human-in-the-loop" style automation where the AI understands the nuance of the conversation.

**Sources:** [linkedin/agents/follow_up.py:1-6](), [docs/templating.md:3-15]()

---

## Two-Stage Rendering Flow

The following diagram shows the message generation pipeline from raw LinkedIn data to a final decision by the `FollowUpLane`:

```mermaid
flowchart TD
    Lead["Lead/Contact Data<br/>(Django CRM)"] --> Sync["sync_conversation()<br/>linkedin/db/chat.py"]
    Sync --> Summary["Deal.chat_summary<br/>(Facts via mem0)"]
    
    Summary --> Agent["run_follow_up_agent()<br/>linkedin/agents/follow_up.py"]
    
    Campaign["Campaign Model<br/>product_docs<br/>objective<br/>booking_link"] --> Agent
    
    subgraph "Agent Internal Flow"
        Agent --> Jinja["_render_system_prompt()<br/>Stage 1: Jinja2"]
        Jinja --> SysPrompt["System Prompt<br/>follow_up_agent.j2"]
        SysPrompt --> LLM["Stage 2: Pydantic AI Agent<br/>temperature=0.7"]
    end
    
    LLM --> Decision["FollowUpDecision<br/>(action, message, follow_up_hours)"]
    
    Decision --> Execute["FollowUpLane<br/>linkedin/lanes/follow_up.py"]
```

**Call Sequence:**

1. The `FollowUpLane` identifies a lead due for contact and calls `run_follow_up_agent(session, deal)` in [linkedin/agents/follow_up.py:163-164]().
2. The agent syncs the latest messages and renders a system prompt using `follow_up_agent.j2` in [linkedin/agents/follow_up.py:170-178]().
3. The LLM processes the prompt with a `temperature` of `0.7` and returns a structured `FollowUpDecision` in [linkedin/agents/follow_up.py:180-185]().
4. If the action is `send_message`, the content is transmitted via LinkedIn.

**Sources:** [linkedin/agents/follow_up.py:163-190](), [docs/templating.md:9-19]()

---

## Template System

### Jinja2 Structure

Follow-up logic is guided by a system prompt template. Unlike simple message templates, this prompt defines the "personality" and "strategy" of the agent (e.g., using the "Mom Test" method).

**Path:** `linkedin/templates/prompts/follow_up_agent.j2`  
**Variables:** Injected via `_render_system_prompt()` in `linkedin/agents/follow_up.py`.

**Sources:** [linkedin/agents/follow_up.py:136-141](), [linkedin/templates/prompts/follow_up_agent.j2:1-31]()

---

### Available Template Variables

The agent template receives specific named variables to maintain a compact context window. It does not receive the entire raw profile JSON.

| Variable | Type | Description | Example |
|----------|------|-------------|---------|
| `self_name` | `str` | Name of the sender (authenticated user) | `"Jane Doe"` |
| `product_docs` | `str` | Product/service context from Campaign | `"SaaS for recruiters..."` |
| `campaign_objective` | `str` | The goal of the outreach | `"Book a demo"` |
| `booking_link` | `str` | Calendar link for meeting invites | `"https://cal.com/..."` |
| `profile_summary` | `str` | Bulleted facts about the lead's profile | `"- VP at Acme"` |
| `chat_summary` | `str` | Summary of previous conversation facts | `"- Asked about pricing"` |
| `recent_messages` | `str` | Last 6 messages verbatim with timestamps | `"Me (2d ago): Hi!"` |

**Sources:** [linkedin/agents/follow_up.py:148-160](), [docs/template-variables.md:6-20]()

---

### Strategy: The Mom Test

The default template [linkedin/templates/prompts/follow_up_agent.j2:31-54]() instructs the agent to follow "The Mom Test" methodology:
- **Discovery Mode:** Focus on the lead's problems and workflows without pitching.
- **Pitching Mode:** Transition only when a concrete problem or signal is revealed.
- **Constraints:** The agent is strictly forbidden from claiming it sent emails or made calls outside of the LinkedIn thread [linkedin/templates/prompts/follow_up_agent.j2:81-92]().

---

## AI-Powered Content Generation

### LLM Processing Stage

The system uses `pydantic-ai` to ensure the LLM output conforms to a strict schema. This prevents the "hallucination" of message formats and ensures the daemon can programmatically handle the next steps.

**Decision Schema:**
The `FollowUpDecision` class defines the allowed actions: `send_message`, `mark_completed`, or `wait` [linkedin/agents/follow_up.py:23-42]().

**LLM Configuration:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `temperature` | `0.7` | Provides natural variation in message phrasing |
| `timeout` | `60s` | Standard API timeout |
| `model` | `get_llm_model()` | Uses `AI_MODEL` from environment variables |

**Sources:** [linkedin/agents/follow_up.py:23-42](), [linkedin/agents/follow_up.py:183]()

---

### Contextual Memory (mem0)

Instead of passing the entire message history (which could exceed token limits), OpenOutreach uses a summarization strategy:
1. **Verbatim Window:** The last 6 messages are provided exactly as written to preserve tone [linkedin/agents/follow_up.py:57]().
2. **Fact Extraction:** Older interactions are distilled into a `chat_summary` (facts list) stored in the `Deal` model [linkedin/agents/follow_up.py:104-109]().

**Sources:** [linkedin/agents/follow_up.py:122-133](), [linkedin/agents/follow_up.py:173-178]()

---

## LLM-Based Profile Qualification

The LLM infrastructure is also utilized for profile qualification when the Bayesian model (Machine Learning) has low confidence.

### qualify_profile_llm() Function

**Purpose:** Classifies a profile as "qualified" or "disqualified" based on the campaign's `product_docs`.

**Logic:**
- If the Bayesian model's uncertainty is high (entropy > 0.3), the system triggers an LLM call.
- The LLM receives the concatenated profile text and the campaign objective.
- It returns a structured `QualificationDecision` containing a boolean and a reason.

For more details on the transition between ML and LLM qualification, see [AI-Powered Content Generation](#6.2).

---

## Data Flow: From Voyager to Template

The following diagram bridges the gap between the LinkedIn API (Voyager) and the variables used in the personalization templates:

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        API["PlaywrightLinkedinAPI<br/>get_profile()"]
        Model["Lead Model<br/>(Django)"]
        AgentFunc["_render_system_prompt()"]
    end

    subgraph "Natural Language Space"
        RawJSON["Voyager JSON Response"]
        Facts["Profile Facts<br/>(Bulleted List)"]
        Prompt["Final System Prompt"]
    end

    API -- "returns" --> RawJSON
    RawJSON -- "stored in" --> Model
    Model -- "processed by" --> Facts
    Facts -- "injected into" --> AgentFunc
    AgentFunc -- "outputs" --> Prompt
```

**Sources:** [linkedin/setup/self_profile.py:24-41](), [linkedin/agents/follow_up.py:136-160](), [docs/template-variables.md:22-46]()

---

## Summary of Personalization Stages

| Stage | Logic Component | Responsibility |
|-------|-----------------|----------------|
| **1. Data Retrieval** | `sync_conversation` | Fetch latest DMs and update `chat_summary`. |
| **2. Prompt Prep** | `Jinja2` | Combine campaign settings with profile facts. |
| **3. Intelligence** | `LLM (temperature 0.7)` | Decide on the next conversational step and write text. |
| **4. Scheduling** | `FollowUpDecision` | Determine how many hours to wait before the next check. |

For detailed implementation of the template variables, see [Template System](#6.1). For details on the LLM processing and structured output, see [AI-Powered Content Generation](#6.2).

---

# Page: Template System

# Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/default_campaign.md](docs/default_campaign.md)
- [docs/template-variables.md](docs/template-variables.md)
- [docs/templating.md](docs/templating.md)
- [linkedin/browser/session.py](linkedin/browser/session.py)
- [linkedin/setup/self_profile.py](linkedin/setup/self_profile.py)
- [linkedin/templates/prompts/qualify_lead.j2](linkedin/templates/prompts/qualify_lead.j2)
- [linkedin/templates/prompts/search_keywords.j2](linkedin/templates/prompts/search_keywords.j2)

</details>



## Purpose and Scope

The template system in OpenOutreach facilitates the generation of personalized outreach messages and internal system prompts. It utilizes **Jinja2** for variable substitution and logic, supporting a two-stage rendering process: first, populating templates with LinkedIn profile data and campaign context, and second, optionally passing the result to an LLM for final message synthesis.

---

## Template Architecture and Data Flow

The template system bridges the gap between raw LinkedIn data (retrieved via the Voyager API) and human-like outreach. Data flows from the `AccountSession` and `Lead` entities into the Jinja2 environment.

### Data Flow Diagram
The following diagram illustrates how data from code entities is injected into the template system.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Session["AccountSession (linkedin/browser/session.py)"]
        Campaign["Campaign (linkedin/models.py)"]
        Lead["Lead / Profile Dict (linkedin/api/voyager.py)"]
    end

    subgraph "Template Processing"
        Jinja["Jinja2 Engine"]
        Variables["Template Variables (docs/template-variables.md)"]
        Prompt["System Prompt (.j2)"]
    end

    Session -->|provides| Campaign
    Campaign -->|provides| Context["product_docs, objective, booking_link"]
    Lead -->|provides| Profile["full_name, headline, positions"]
    
    Context --> Variables
    Profile --> Variables
    Variables --> Jinja
    Prompt --> Jinja
    
    Jinja --> Result["Final Message / Agent Prompt"]
```
Sources: [linkedin/browser/session.py:23-41](), [docs/template-variables.md:6-20](), [docs/templating.md:21-34]()

---

## Available Template Variables

Templates have access to a specific subset of variables derived from the authenticated user's session, the active campaign, and the target lead's profile.

### Campaign and Session Context
These variables are sourced from the `Campaign` model and the `AccountSession`.

| Variable | Source | Description |
|:---|:---|:---|
| `self_name` | `AccountSession.self_profile` | The name of the logged-in user. [linkedin/browser/session.py:53-64]() |
| `product_docs` | `Campaign.product_docs` | Description of the product/service. [docs/template-variables.md:13]() |
| `campaign_objective`| `Campaign.campaign_objective` | The goal of the outreach. [docs/template-variables.md:14]() |
| `booking_link` | `Campaign.booking_link` | Calendar link for meetings. [docs/template-variables.md:15]() |

### Lead Profile Attributes
Extracted from the `Lead` record and parsed Voyager API responses.

| Variable | Type | Description |
|:---|:---|:---|
| `full_name` | string | Lead's first and last name. [docs/template-variables.md:16]() |
| `headline` | string | Profile headline (e.g., "VP of Engineering"). [docs/template-variables.md:17]() |
| `current_company` | string | Company name from the first position entry. [docs/template-variables.md:18]() |
| `location` | string | Location string from the profile. [docs/template-variables.md:19]() |
| `messages_exchanged`| int | Count of DMs between user and lead. [docs/template-variables.md:20]() |

Sources: [docs/template-variables.md:6-21](), [linkedin/setup/self_profile.py:10-47]()

---

## Key Templates

OpenOutreach uses templates for three primary tasks: lead qualification, search query generation, and follow-up messaging.

### 1. Follow-up Agent Template
The `follow_up_agent.j2` template is used by the ReAct agent in `linkedin/agents/follow_up.py`. Unlike static templates, this guides an LLM to act as a representative.

**Logic Highlights:**
- Uses `messages_exchanged` to determine if this is a first touch or a nudge. [docs/template-variables.md:20]()
- Integrates `product_docs` to ensure the AI stays on-brand. [docs/templating.md:25-27]()

### 2. Lead Qualification Template
The `qualify_lead.j2` template evaluates lead fit before the Bayesian system or LLM makes a final decision.

```jinja
## Our Product/Service
{{ product_docs }}

## LinkedIn Profile
{{ profile_text }}
```
Sources: [linkedin/templates/prompts/qualify_lead.j2:1-10]()

### 3. Search Keyword Template
The `search_keywords.j2` template generates diverse search queries to feed the `SearchLane`.

```jinja
Generate exactly {{ n_keywords }} LinkedIn People search queries.
{% if exclude_keywords %}
## Previously Used Queries (do NOT repeat these)
{% for kw in exclude_keywords %}- {{ kw }}{% endfor %}
{% endif %}
```
Sources: [linkedin/templates/prompts/search_keywords.j2:1-23]()

---

## Implementation Detail: The Rendering Flow

The system uses a two-stage flow: Jinja2 renders the variables into a prompt, and the LLM processes that prompt to generate the final text.

### Component Interaction Diagram

```mermaid
sequenceDiagram
    participant D as Daemon (FollowUpLane)
    participant S as AccountSession
    participant J as Jinja2 Engine
    participant L as LLM (AI_MODEL)

    D->>S: Get active Campaign & Lead
    S->>J: render(template, context_vars)
    Note over J: Variables: full_name, headline, etc.
    J-->>D: Rendered System Prompt
    D->>L: chat(System Prompt + History)
    L-->>D: Generated Message
    Note over D: Append booking_link if suggested
```
Sources: [docs/templating.md:9-20](), [linkedin/browser/session.py:23-29]()

---

## Template Constraints and Safety

1. **Null Safety**: Many LinkedIn profiles have missing fields (e.g., no summary or headline). Templates should use the `default` filter. [docs/template-variables.md:97-105]()
2. **Context Limits**: The system does not pass the full `profile_data` JSON to the agent to save tokens and reduce noise; only the curated variables in `docs/template-variables.md` are provided. [docs/templating.md:35-38]()
3. **LLM Temperature**: Message generation typically uses `temperature=0.7` to balance creativity with brand consistency. [Section 6.2 Overview]()
4. **No Static Templates**: Unlike traditional automation, there is no single "message template" per account. The agent generates text dynamically based on the conversation history and campaign context. [docs/templating.md:3-5]()

Sources: [docs/template-variables.md:97-105](), [docs/templating.md:1-20]()

---

# Page: AI-Powered Content Generation

# AI-Powered Content Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/agents/follow_up.py](linkedin/agents/follow_up.py)
- [linkedin/db/summaries.py](linkedin/db/summaries.py)
- [linkedin/llm.py](linkedin/llm.py)
- [linkedin/migrations/0007_siteconfig_llm_provider.py](linkedin/migrations/0007_siteconfig_llm_provider.py)
- [linkedin/pipeline/search_keywords.py](linkedin/pipeline/search_keywords.py)
- [linkedin/templates/prompts/follow_up_agent.j2](linkedin/templates/prompts/follow_up_agent.j2)
- [linkedin/vendor/__init__.py](linkedin/vendor/__init__.py)
- [linkedin/vendor/mem0/__init__.py](linkedin/vendor/mem0/__init__.py)
- [linkedin/vendor/mem0/configs/__init__.py](linkedin/vendor/mem0/configs/__init__.py)
- [linkedin/vendor/mem0/configs/prompts.py](linkedin/vendor/mem0/configs/prompts.py)
- [linkedin/vendor/mem0/memory/__init__.py](linkedin/vendor/mem0/memory/__init__.py)
- [linkedin/vendor/mem0/memory/utils.py](linkedin/vendor/mem0/memory/utils.py)
- [requirements/base.txt](requirements/base.txt)
- [tests/agents/test_follow_up.py](tests/agents/test_follow_up.py)
- [tests/db/test_summaries.py](tests/db/test_summaries.py)

</details>



## Purpose and Scope

This document details OpenOutreach's AI-powered content generation system, which leverages Large Language Models (LLMs) to automate lead qualification, conversation analysis, and personalized message composition. The system transitions from raw LinkedIn data into "Natural Language Space" for reasoning, then back to "Code Entity Space" to execute actions.

OpenOutreach uses a two-stage rendering pipeline (Jinja2 → LLM) and structured output models to ensure that AI agents operate within strict behavioral constraints and campaign objectives.

---

## Architecture Overview

The AI subsystem is built on top of `pydantic-ai`, providing a type-safe boundary for LLM interactions. It supports multiple providers (OpenAI, Anthropic, Google, Groq, Mistral, Cohere) via a unified factory pattern.

### AI Generation & Reasoning Flow

```mermaid
graph TB
    subgraph "Code Entity Space (Django/CRM)"
        DEAL["Deal Object<br/>(profile_summary, chat_summary)"]
        CAMPAIGN["Campaign Object<br/>(product_docs, objective)"]
        SESSION["AccountSession<br/>(self_profile)"]
    end
    
    subgraph "Natural Language Space (LLM Reasoning)"
        JINJA["Jinja2 Environment<br/>(follow_up_agent.j2)"]
        PROMPT["System Prompt<br/>(Context + Facts + Strategy)"]
        LLM["LLM Agent<br/>(temperature=0.7)"]
    end

    subgraph "Structured Decision Space"
        DECISION["FollowUpDecision<br/>(BaseModel)"]
        ACTION{"action?"}
        SEND["send_message"]
        WAIT["wait"]
        CLOSE["mark_completed"]
    end

    DEAL --> JINJA
    CAMPAIGN --> JINJA
    SESSION --> JINJA
    JINJA --> PROMPT
    PROMPT --> LLM
    LLM --> DECISION
    DECISION --> ACTION
    ACTION --> SEND
    ACTION --> WAIT
    ACTION --> CLOSE
```

**Sources:** [linkedin/agents/follow_up.py:136-185](), [linkedin/llm.py:1-27]()

---

## LLM Integration & Factory

The system centralizes LLM configuration in `linkedin/llm.py`. It uses a dedicated daemon thread (`llm-runner`) to manage a long-lived `asyncio` event loop, preventing conflicts with Playwright's synchronous API.

### Provider Configuration

OpenOutreach supports diverse LLM backends configured via `SiteConfig`.

| Provider | Implementation | Requirements |
|-----------|---------------|--------------|
| OpenAI | `_build_openai` | `llm_api_key` |
| Anthropic | `_build_anthropic` | `llm_api_key` |
| Groq | `_build_groq` | `llm_api_key` |
| OpenAI Compatible | `_build_openai_compatible` | `llm_api_key`, `llm_api_base` |

**Key Functions:**
- `get_llm_model()`: Returns a configured `pydantic_ai.Model` based on database settings [linkedin/llm.py:168-174]().
- `run_agent_sync(coro)`: Safely executes async LLM calls from the synchronous daemon threads [linkedin/llm.py:84-86]().

**Sources:** [linkedin/llm.py:89-151](), [linkedin/migrations/0007_siteconfig_llm_provider.py:25-42]()

---

## The Two-Stage Personalization Pipeline

Messages are not generated from scratch; they are rendered through a two-stage process that combines deterministic context with LLM creativity.

### Stage 1: Jinja2 Context Assembly
The `_render_system_prompt` function gathers data from the `Deal`, `Campaign`, and `AccountSession` to populate the `follow_up_agent.j2` template. This stage ensures the LLM knows:
- **Who "Me" is**: Identity binding for the seller [linkedin/agents/follow_up.py:149-150]().
- **Product Context**: Campaign product documentation and objectives [linkedin/agents/follow_up.py:151-152]().
- **Lead Facts**: Summarized profile and chat history [linkedin/agents/follow_up.py:154-155]().
- **Recency Window**: The last 6 verbatim messages for linguistic mirroring [linkedin/agents/follow_up.py:57-82]().

### Stage 2: LLM Reasoning (Temperature=0.7)
The rendered prompt is passed to an `Agent` with `temperature=0.7` [linkedin/agents/follow_up.py:180-184](). This temperature is chosen to allow for natural, human-like variation while remaining grounded in the provided facts.

**Sources:** [linkedin/agents/follow_up.py:136-160](), [linkedin/templates/prompts/follow_up_agent.j2:1-28]()

---

## Fact Extraction & Summarization

To prevent LLM context window bloat and "hallucination" from raw data, OpenOutreach uses a "mem0-style" fact extraction pipeline.

### Profile and Chat Summaries
Summaries are stored as JSON fact lists in `Deal.profile_summary` and `Deal.chat_summary` [linkedin/db/summaries.py:3-7]().

```mermaid
sequenceDiagram
    participant D as Daemon (FollowUpLane)
    participant S as summaries.py
    participant LLM as LLM (Fact Extractor)
    participant DB as SQLite (Deal Table)

    D->>S: materialize_profile_summary_if_missing(deal)
    S->>LLM: extract_facts(profile_text, temp=0.0)
    LLM-->>S: ["Lives in Berlin", "CTO at Acme"]
    S->>DB: Update deal.profile_summary
    D->>S: update_chat_summary(new_messages)
    S->>LLM: reconcile_facts(existing, new)
    LLM-->>S: Updated Fact List
    S->>DB: Update deal.chat_summary
```

**Fact Extraction Rules:**
- **Temperature 0.0**: Used for extraction to ensure deterministic, atomic facts [linkedin/db/summaries.py:123]().
- **Identity Binding**: Explicitly tells the LLM that "[Me]" refers to the seller's name to prevent attributing seller names to the lead [linkedin/db/summaries.py:50-62]().
- **Context Bias**: Extraction is conditioned on the `campaign_objective` to prioritize relevant details [linkedin/db/summaries.py:116-118]().

**Sources:** [linkedin/db/summaries.py:95-126](), [linkedin/db/summaries.py:131-172]()

---

## Structured Decision Making

The `FollowUpAgent` does not just return text; it returns a `FollowUpDecision` Pydantic model.

### FollowUpDecision Schema
[linkedin/agents/follow_up.py:23-42]()
- `action`: One of `send_message`, `mark_completed`, or `wait`.
- `message`: The actual content (required if `action` is `send_message`).
- `outcome`: Classification (e.g., `converted`, `not_interested`, `wrong_fit`) if the conversation ends.
- `follow_up_hours`: A dynamic delay until the next check, allowing the LLM to decide the pace.

### Strategic Constraints
The system prompt enforces hard constraints on the LLM's behavior:
- **The Mom Test**: Prioritizes discovery questions over product pitching [linkedin/templates/prompts/follow_up_agent.j2:31-41]().
- **Honesty Constraints**: Explicitly forbids claiming to have sent emails or made calls outside of the LinkedIn thread [linkedin/templates/prompts/follow_up_agent.j2:81-93]().
- **Booking Links**: If a `booking_link` is defined in the campaign, the LLM is instructed to include it naturally when suggesting a meeting [linkedin/templates/prompts/follow_up_agent.j2:52]().

**Sources:** [linkedin/agents/follow_up.py:23-50](), [linkedin/templates/prompts/follow_up_agent.j2:48-52]()

---

## LLM-Powered Lead Classification

Beyond messaging, the LLM is used for high-level classification tasks:

1.  **Search Query Generation**: The `generate_search_keywords` function uses the LLM to expand a campaign objective into 10+ diverse LinkedIn search queries [linkedin/pipeline/search_keywords.py:20-52]().
2.  **Conversation Outcome**: When marking a deal as `COMPLETED`, the LLM selects an outcome from a fixed vocabulary (`wrong_fit`, `unresponsive`, etc.), which powers the CRM analytics [linkedin/agents/follow_up.py:33-39]().

**Sources:** [linkedin/pipeline/search_keywords.py:44-49](), [linkedin/agents/follow_up.py:62-70]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/docker.md](docs/docker.md)

</details>



This guide provides technical documentation for developers working on the OpenOutreach codebase. It covers development environment setup, code organization patterns, debugging workflows, and architectural conventions. 

For specific deployment details, see [Docker Deployment](#7.4). For testing infrastructure, see [Testing](#7.2). For understanding the project file layout, see [Project Structure](#7.1). For dependency management, see [Dependencies](#7.3).

---

## Quick Start for Developers

### Local Development Setup

The `Makefile` provides convenience targets for common development tasks:

```bash
git clone https://github.com/eracle/OpenOutreach.git
cd OpenOutreach
make setup    # Install dependencies, Playwright, run migrations, bootstrap CRM
make run      # Start daemon with interactive onboarding
make admin    # Start Django development server (http://localhost:8000)
```

The `make setup` target [Makefile:11-15]() executes:
1. `uv pip install` from `requirements/local.txt`
2. `playwright install chromium`
3. `python manage.py migrate`
4. `python manage.py setup_crm` (idempotent bootstrap)

### Docker Development Setup

Docker Compose is defined in `local.yml` and managed via the `Makefile`:

```bash
make build        # Build Docker image
make up           # Build and start container
make stop         # Stop services
make logs         # Follow container logs
make docker-test  # Run pytest in Docker
```

**Sources:** [Makefile:1-86](), [README.md:113-151](), [docs/docker.md:45-85]()

---

## Entry Points and Control Flow

### Primary Entry Point: `manage.py`

The `manage.py` script serves as the universal entry point. By default, running it without arguments triggers the `rundaemon` command [CLAUDE.md:38-38]().

```mermaid
graph TB
    Start["manage.py invoked"]
    CheckArgs{"Command-line<br/>args provided?"}
    DjangoMode["Django Management<br/>execute_from_command_line()"]
    DaemonMode["rundaemon Command"]
    
    Onboard["onboarding.py<br/>collect_from_wizard()"]
    ValidateAPI["Validate LLM_API_KEY<br/>from SiteConfig"]
    GetSession["get_session(handle)<br/>sessions/registry.py"]
    EnsureBrowser["session.ensure_browser()<br/>sessions/account.py"]
    TaskLoop["Task Queue Loop<br/>reconcile() + scheduler.py"]
    
    Start --> CheckArgs
    CheckArgs -->|Yes| DjangoMode
    CheckArgs -->|No| DaemonMode
    
    DaemonMode --> Onboard
    Onboard --> ValidateAPI
    ValidateAPI --> GetSession
    GetSession --> EnsureBrowser
    EnsureBrowser --> TaskLoop
    
    DjangoMode --> End1["Django command<br/>execution"]
    TaskLoop --> End2["Continuous task<br/>execution loop"]
```

**Daemon Mode Flow** [CLAUDE.md:38-40]():

1. **Onboarding** - `OnboardConfig` wizard checks for Campaign, LinkedInProfile, and LLM config [CLAUDE.md:38-38]().
2. **Session Creation** - `get_session(handle)` retrieves or creates `AccountSession` [CLAUDE.md:43-43]().
3. **Browser Initialization** - `session.ensure_browser()` launches Playwright with cookie-based auth [CLAUDE.md:43-43]().
4. **Task Queue** - The system uses a persistent `Task` model with `connect`, `check_pending`, and `follow_up` types [CLAUDE.md:40-40]().
5. **Reconciliation** - `reconcile(session)` runs on idle to recover stale tasks and trigger the planner [CLAUDE.md:40-40]().

**Sources:** [CLAUDE.md:34-44](), [Makefile:16-17]()

---

## Task Scheduling and Execution

### Scheduler Implementation

The system uses a Poisson-spaced scheduling strategy for human-like interaction timing [CLAUDE.md:40-40]().

```mermaid
graph TB
    subgraph "Planning Phase"
        Reconcile["reconcile(session)"]
        Planner["scheduler.py Planners<br/>(connect, follow_up, check_pending)"]
        Poisson["poisson_slot_times()<br/>Uniform order-statistic"]
    end
    
    subgraph "Execution Phase"
        TaskQueue["Task Model (Persistent)"]
        Handler["Task Handlers<br/>linkedin/tasks/"]
        Voyager["Voyager API / Playwright"]
    end
    
    Reconcile --> Planner
    Planner --> Poisson
    Poisson --> TaskQueue
    TaskQueue --> Handler
    Handler --> Voyager
    Handler -->|Success| StateUpdate["Update ProfileState"]
```

**Key Scheduling Concepts:**

| Entity | Location | Purpose |
|--------|----------|---------|
| `Task` | [CLAUDE.md:40-40]() | Persistent model for `connect`, `check_pending`, `follow_up` |
| `reconcile()` | [CLAUDE.md:40-40]() | Runs on idle; triggers planners if queue is empty |
| `poisson_slot_times()` | [CLAUDE.md:40-40]() | Implementation of uniform order-statistic for spacing |
| `working_seconds_in_window()` | [CLAUDE.md:40-40]() | Constrains task execution to `ACTIVE_START_HOUR` and `ACTIVE_END_HOUR` |
| `on_deal_state_entered()` | [CLAUDE.md:40-40]() | Hook to stamp `next_check_pending_at` on `PENDING` state |

**Sources:** [CLAUDE.md:40-40]()

---

## Key Development Patterns

### Session Management via `AccountSession`

The `AccountSession` class is the central context object [CLAUDE.md:43-43]():

```mermaid
classDiagram
    class AccountSession {
        +LinkedInProfile linkedin_profile
        +list campaigns
        +dict self_profile
        +Page page
        +BrowserContext context
        +ensure_browser()
        +reauthenticate()
    }
    
    class AccountSessionRegistry {
        +get_or_create(handle) AccountSession
    }
    
    class ProfileState {
        <<enumeration>>
        QUALIFIED
        READY_TO_CONNECT
        PENDING
        CONNECTED
        COMPLETED
        FAILED
    }
    
    AccountSessionRegistry --> AccountSession : manages
    AccountSession --> ProfileState : transitions
```

**Usage Pattern:**

1. **Lazy Accessors** - `AccountSession.self_profile` re-discovers the user via Voyager on first access [CLAUDE.md:43-43]().
2. **Reauthentication** - On 401 errors, the daemon calls `session.reauthenticate()` [CLAUDE.md:40-40]().
3. **State Management** - Transitions are managed via `enums.py:ProfileState` [CLAUDE.md:39-39]().

**Sources:** [CLAUDE.md:39-43]()

---

## Configuration Management

### Configuration Layers

The project uses a combination of environment variables, Python constants, and a database singleton [CLAUDE.md:42-42]().

| Layer | Source | Purpose |
|-------|--------|---------|
| **Environment** | `.env` | Sensitive keys and runtime paths |
| **Constants** | `conf.py` | Timing, ML defaults, and browser settings |
| **Singleton** | `SiteConfig` DB | LLM provider settings (OpenAI, Anthropic, etc.) |
| **Campaign** | `Campaign` Model | Product description, objective, and `model_blob` |

**SiteConfig Settings:**
- `LLM_PROVIDER`: Choose between OpenAI, Anthropic, Google, Groq, etc.
- `LLM_API_KEY`: API key for the selected provider.
- `AI_MODEL`: Specific model identifier (e.g., `gpt-4o`).

**Sources:** [CLAUDE.md:42-42]()

---

## ML and Data Architecture

### Bayesian Active Learning

OpenOutreach uses a Gaussian Process Regressor (GPR) for lead qualification [CLAUDE.md:41-41]().

1. **Embeddings** - Generated using `FastEmbed` (BAAI/bge-small-en-v1.5) [CLAUDE.md:42-43]().
2. **Model Storage** - Per-campaign models are stored as binary blobs in `Campaign.model_blob` [CLAUDE.md:41-41]().
3. **Active Learning** - Uses BALD (Bayesian Active Learning by Disagreement) for exploration [CLAUDE.md:41-41]().

### Identity Binding and Summaries

To prevent LLM confusion, the system uses "Identity Binding" [CLAUDE.md:44-44]():
- `seller_name_from(session)` extracts the user's name.
- `reconcile_facts` filters outgoing messages from fact extraction.
- `Deal.chat_summary` stores facts only about the lead.

**Sources:** [CLAUDE.md:41-44]()

---

## Debugging and Development

### VNC Remote Viewing

The Docker container includes a VNC server for watching automation live [docs/docker.md:21-23]().

```bash
make view           # Opens vinagre VNC client (Linux)
# Or manually connect to localhost:5900
```

### Error Handling

- **Crash Policy** - The app is designed to crash on unexpected errors; `try/except` is reserved for recoverable errors [CLAUDE.md:10-10]().
- **Custom Exceptions** - Defined in `exceptions.py` [CLAUDE.md:10-10]().

**Sources:** [CLAUDE.md:10-10](), [docs/docker.md:75-85]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/django_settings.py](linkedin/django_settings.py)
- [linkedin/enums.py](linkedin/enums.py)
- [linkedin/management/commands/__init__.py](linkedin/management/commands/__init__.py)
- [linkedin/management/commands/reset_data.py](linkedin/management/commands/reset_data.py)
- [linkedin/migrations/0001_initial.py](linkedin/migrations/0001_initial.py)
- [linkedin/url_utils.py](linkedin/url_utils.py)
- [linkedin/urls.py](linkedin/urls.py)

</details>



## Purpose and Scope

This page documents the physical organization of the OpenOutreach codebase: directory layout, package structure, and where key components reside on the filesystem. OpenOutreach uses a Django-based backend for its CRM and state management, integrated with a Playwright-based automation engine.

---

## Top-Level Directory Structure

The repository follows a standard Python project layout with clear separation between application code, configuration, documentation, and deployment artifacts.

```
OpenOutreach/
├── linkedin/              # Core application package (Django + Automation)
├── crm/                   # Django CRM application (Leads, Deals, Contacts)
├── chat/                  # Django Chat application (Messaging history)
├── data/                  # Persistent storage (SQLite, DuckDB, Cookies)
├── analytics/             # dbt project for data modeling and ML metrics
├── requirements/          # Dependency specifications
├── main.py                # Daemon entry point
├── manage.py              # Django management script
├── local.yml              # Docker Compose configuration
├── Makefile               # Build and deployment shortcuts
└── .gitignore             # Git exclusions
```

**Sources:** [linkedin/django_settings.py:13-15](), [linkedin/django_settings.py:65-70]()

### Entry Points

| File | Purpose |
|------|---------|
| `main.py` | Command-line interface that launches the automation daemon |
| `manage.py` | Django management CLI for migrations, admin user creation, and custom commands |
| `Makefile` | Docker and development shortcuts (`make up`, `make test`) |
| `local.yml` | Docker Compose service definitions for the application and VNC |

**Sources:** [linkedin/django_settings.py:47-47](), [linkedin/management/commands/reset_data.py:4-18]()

---

## Core Package: `linkedin/`

The `linkedin/` directory contains the automation logic, Django settings, and the orchestration engine.

```mermaid
graph TB
    subgraph "linkedin/ Package"
        ACTIONS["actions/<br/>search.py<br/>scrape.py<br/>connect.py<br/>follow_up.py<br/>check_pending.py"]
        
        LANES["lanes/<br/>SearchLane<br/>ConnectLane<br/>FollowUpLane<br/>QualifyLane"]
        
        ML["ml/<br/>BayesianQualifier<br/>Embeddings"]
        
        MODELS["models.py<br/>Campaign<br/>LinkedInProfile<br/>ActionLog<br/>Task"]
        
        API["api/<br/>PlaywrightLinkedinAPI"]
    end
    
    subgraph "External Apps"
        CRM["crm/<br/>Lead, Deal, Contact"]
    end
    
    LANES --> ACTIONS
    LANES --> ML
    ACTIONS --> API
    LANES --> MODELS
    MODELS --> CRM
```

**Sources:** [linkedin/django_settings.py:23-34](), [linkedin/migrations/0001_initial.py:17-176]()

### Directory-to-Component Mapping

| Directory | Key Modules/Classes | Purpose |
|-----------|---------------------|---------|
| `actions/` | `connect`, `follow_up`, `search` | Atomic LinkedIn UI/API interactions |
| `lanes/` | `SearchLane`, `ConnectLane`, `FollowUpLane` | High-level task workers and scheduling logic |
| `ml/` | `BayesianQualifier`, `active_learning` | Lead qualification and embedding management |
| `management/` | `commands/reset_data.py` | Custom Django administrative commands |
| `migrations/` | `0001_initial.py` | Database schema definitions for automation entities |

**Sources:** [linkedin/management/commands/reset_data.py:1-55](), [linkedin/migrations/0001_initial.py:1-176]()

#### `linkedin/models.py` (and Migrations)

Defines the core automation entities:
- **`Campaign`**: Configuration for outreach objectives, product docs, and ML model blobs [linkedin/migrations/0001_initial.py:17-46]().
- **`LinkedInProfile`**: Credentials, session cookies, and daily/weekly rate limits [linkedin/migrations/0001_initial.py:48-78]().
- **`ActionLog`**: Tracks interactions to enforce rate limiting [linkedin/migrations/0001_initial.py:132-176]().
- **`Task`**: Scheduled automation jobs (Connect, Follow Up, Check Pending) [linkedin/migrations/0001_initial.py:80-130]().

**Sources:** [linkedin/migrations/0001_initial.py:17-176]()

---

## Data Persistence: `data/`

OpenOutreach uses a dual-database approach for CRM data and high-performance analytics.

| Path | Content | Purpose |
|-----------|----------|---------|
| `data/db.sqlite3` | SQLite Database | Primary store for Django ORM, CRM entities, and Campaign state [linkedin/django_settings.py:65-70](). |
| `data/analytics.duckdb` | DuckDB Database | Stores profile embeddings and provides the source for dbt analytics. |
| `data/cookies/` | `{username}.json` | Persistent Playwright browser contexts [linkedin/migrations/0001_initial.py:67-67](). |

**Sources:** [linkedin/django_settings.py:65-70](), [linkedin/migrations/0001_initial.py:67-67]()

---

## Analytics and ML: `analytics/`

The `analytics/` directory contains a full dbt (data build tool) project used to transform raw SQLite/DuckDB data into actionable metrics and ML training sets.

```mermaid
graph LR
    subgraph "Natural Language Space"
        BIO["Profile Bio"]
        EXP["Experience"]
    end

    subgraph "Code Entity Space"
        EMB["linkedin.ml.embeddings"]
        QUAL["linkedin.ml.BayesianQualifier"]
        DBT["analytics/models/marts/"]
    end

    BIO --> EMB
    EXP --> EMB
    EMB --> QUAL
    QUAL -->|Prediction| DBT
```

**Key Analytics Components:**
- **Staging Models**: Clean views of raw CRM tables (`stg_leads`, `stg_deals`).
- **Marts**: Aggregated metrics like `ml_connection_accepted` to evaluate campaign performance.
- **ML Feedback Loop**: Training data for the `model_blob` stored in the `Campaign` model [linkedin/migrations/0001_initial.py:36-36]().

**Sources:** [linkedin/migrations/0001_initial.py:36-36](), [linkedin/management/commands/reset_data.py:52-52]()

---

## Configuration and Django Settings

The system is configured via `linkedin/django_settings.py`. It integrates the CRM and Chat applications and points to the persistent SQLite database.

| Setting | Value/Path | Description |
|---------|------------|-------------|
| `DATABASES` | `data/db.sqlite3` | Path to the SQLite persistence file [linkedin/django_settings.py:68-68](). |
| `INSTALLED_APPS` | `crm`, `chat`, `linkedin` | Core modules registered in the Django ecosystem [linkedin/django_settings.py:23-34](). |
| `MEDIA_ROOT` | `ROOT_DIR / "media"` | Storage for uploaded assets [linkedin/django_settings.py:80-80](). |

**Sources:** [linkedin/django_settings.py:23-80]()

---

## Utility Modules

- **`linkedin/enums.py`**: Contains `ProfileState` (QUALIFIED, PENDING, CONNECTED, etc.) which governs the lead lifecycle [linkedin/enums.py:4-10]().
- **`linkedin/url_utils.py`**: Functions like `url_to_public_id` and `public_id_to_url` for normalizing LinkedIn identifiers [linkedin/url_utils.py:5-31]().
- **`linkedin/urls.py`**: Routes for the Django Admin interface [linkedin/urls.py:7-9]().

**Sources:** [linkedin/enums.py:1-10](), [linkedin/url_utils.py:1-31](), [linkedin/urls.py:1-12]()

---

## Development and Maintenance Tools

The codebase includes management commands to maintain system state:
- **`reset_data.py`**: A destructive command to clear Leads, Deals, ActionLogs, and ML models while preserving Campaign configurations and LinkedIn credentials [linkedin/management/commands/reset_data.py:4-55]().

```mermaid
graph TD
    CMD["reset_data --yes"]
    DEAL["crm.models.Deal"]
    LEAD["crm.models.Lead"]
    LOG["linkedin.models.ActionLog"]
    KW["linkedin.models.SearchKeyword"]
    BLOB["Campaign.model_blob"]

    CMD -->|Delete| DEAL
    CMD -->|Delete| LEAD
    CMD -->|Delete| LOG
    CMD -->|Reset| KW
    CMD -->|Clear| BLOB
```

**Sources:** [linkedin/management/commands/reset_data.py:43-52]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [linkedin/management/setup_crm.py](linkedin/management/setup_crm.py)
- [linkedin/ml/embeddings.py](linkedin/ml/embeddings.py)
- [linkedin/setup/gdpr.py](linkedin/setup/gdpr.py)
- [pytest.ini](pytest.ini)
- [requirements/local.txt](requirements/local.txt)
- [tests/__init__.py](tests/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/db/test_profiles.py](tests/db/test_profiles.py)
- [tests/factories.py](tests/factories.py)
- [tests/fixtures/profiles/linkedin_profile.json](tests/fixtures/profiles/linkedin_profile.json)
- [tests/ml/test_embeddings.py](tests/ml/test_embeddings.py)
- [tests/test_gdpr.py](tests/test_gdpr.py)

</details>



This document describes the testing infrastructure for OpenOutreach, including test organization, execution methods, fixture management, and testing strategies for different components. It covers how to run tests locally or via Docker, how test fixtures are structured, and the patterns used to test database operations, API parsing, and machine learning components.

For information about the overall project structure, see page 7.1 (Project Structure). For details on test dependencies and packages, see page 7.3 (Dependencies).

---

## Overview

OpenOutreach uses **pytest** as its primary testing framework. The test suite spans unit tests for pure utility functions, integration tests for Django-based CRM operations, and specialized testing for machine learning embeddings and analytics.

The test suite focuses on:
- **API Response Parsing**: Validating that LinkedIn Voyager API responses are correctly parsed.
- **CRM Database Operations**: Testing Lead and Deal lifecycle management using the Django ORM.
- **ML & Embeddings**: Ensuring text embedding generation and storage in the Lead model works correctly.
- **Analytics Pipeline**: Using dbt tests to validate data quality in the DuckDB warehouse.

**Sources:** [tests/api/test_voyager.py:1-97](), [tests/db/test_profiles.py:1-60](), [Makefile:9-10]()

---

## Running Tests

OpenOutreach provides multiple test execution methods for different scenarios:

| Command | Environment | Use Case |
|---------|-------------|----------|
| `make test` | Local Python | Fast iteration during development |
| `make docker-test` | Docker container | CI-like environment, reproducible |
| `make analytics` | Local dbt | Build analytics tables |
| `make analytics-test` | Local dbt | Validate analytics data quality |

**Sources:** [Makefile:20-35]()

---

### Local Test Execution

```bash
make test
```

Executes `pytest` directly in your local Python environment. This is the fastest option for development iteration.

**Translates to:**
```bash
pytest
```

**Prerequisites:**
- Python 3.12 installed
- Dependencies installed via `make setup` (includes `pytest`, `pytest-django`, `factory-boy`) [requirements/local.txt:4-8]()

**Sources:** [Makefile:20-21](), [requirements/local.txt:4-8]()

---

### Docker-Based Test Execution

```bash
make docker-test
```

Executes tests inside a Docker container with the full environment. This command is used by the CI pipeline in GitHub Actions [ .github/workflows/tests.yml:15]().

**Translates to:**
```bash
docker compose -f local.yml run --remove-orphans app py.test -vv -p no:cacheprovider
```

**Title: Docker Test Execution Flow**
```mermaid
graph TB
    MAKE["make docker-test"]
    COMPOSE["docker compose -f local.yml"]
    RUN["run app"]
    PYTEST["py.test -vv"]
    DISCOVER["Discover tests/"]
    FIXTURES["Load conftest.py fixtures"]
    DJANGO["pytest-django setup"]
    EXECUTE["Execute test functions"]
    
    MAKE --> COMPOSE
    COMPOSE --> RUN
    RUN --> PYTEST
    PYTEST --> DISCOVER
    DISCOVER --> FIXTURES
    FIXTURES --> DJANGO
    DJANGO --> EXECUTE
```

**Sources:** [Makefile:41-42](), [.github/workflows/tests.yml:15](), [pytest.ini:1-6]()

---

### CI Pipeline (GitHub Actions)

OpenOutreach utilizes GitHub Actions for continuous integration. Every push to `main` and every pull request triggers the test suite.

- **Tests Workflow**: Runs `make docker-test` on `ubuntu-latest` [.github/workflows/tests.yml:9-16]().
- **Deploy Workflow**: Runs tests first; if they pass, it builds the production Docker image and pushes it to GitHub Container Registry (GHCR) [.github/workflows/deploy.yml:13-58]().

**Sources:** [.github/workflows/tests.yml:1-16](), [.github/workflows/deploy.yml:1-65]()

---

## Fixtures and Test Data

### CRM Setup and Factories

OpenOutreach uses `factory-boy` to generate test data and a bootstrap fixture to ensure the CRM is initialized.

- **`_ensure_crm_data`**: An `autouse` fixture that calls `setup_crm()` before every test to ensure the default `Site` object exists in the database [tests/conftest.py:11-18]().
- **`UserFactory`**: Generates Django `User` objects for testing [tests/factories.py:9-16]().
- **`LeadFactory` / `DealFactory`**: Simplifies creation of CRM entities with realistic fake data [tests/factories.py:18-33]().

**Sources:** [tests/conftest.py:11-18](), [tests/factories.py:9-33](), [linkedin/management/setup_crm.py:15-21]()

---

### Mocking Embeddings

To avoid requiring the heavy ONNX embedding models during testing, the system automatically mocks the `embed_text` function.

- **`_mock_embeddings`**: An `autouse` fixture that patches `linkedin.ml.embeddings.embed_text` to return a static `np.ones(384)` array [tests/conftest.py:21-28]().
- **Skipping Mocks**: Tests specifically needing real embedding logic (or manual mocks) can use the `@pytest.mark.no_embed_mock` marker [tests/conftest.py:24-25](), [pytest.ini:6]().

**Sources:** [tests/conftest.py:21-28](), [pytest.ini:6](), [tests/ml/test_embeddings.py:12-13]()

---

### Session Simulation

Since many functions require an `AccountSession` object, the test suite provides a `fake_session` fixture.

- **`FakeAccountSession`**: A minimal class that implements the `django_user`, `linkedin_profile`, and `campaign` properties expected by the system [tests/conftest.py:31-51]().
- **`fake_session` Fixture**: Instantiates a `FakeAccountSession` backed by a real Django test database record [tests/conftest.py:53-73]().

**Sources:** [tests/conftest.py:31-73]()

---

## Database and CRM Testing

Tests in `tests/db/` validate the logic for lead enrichment, promotion, and state management.

**Title: CRM Data Flow Test Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        LEAD["Lead Discovery"]
        QUAL["Qualification"]
        PROM["Promotion"]
    end

    subgraph "Code Entity Space"
        ENRICH["create_enriched_lead"]
        QUAL_FUNC["get_leads_for_qualification"]
        PROM_FUNC["promote_lead_to_deal"]
        DEAL_MODEL["crm.models.Deal"]
    end

    LEAD -- "Tested by" --> ENRICH
    QUAL -- "Tested by" --> QUAL_FUNC
    PROM -- "Tested by" --> PROM_FUNC
    PROM_FUNC -- "Creates" --> DEAL_MODEL
```

### Key Database Tests
- **Lead Existence**: Validates `lead_exists` utility [tests/db/test_profiles.py:72-86]().
- **Enrichment**: Tests `create_enriched_lead`, ensuring it correctly parses URNs and persists embeddings [tests/db/test_profiles.py:89-134]().
- **Promotion**: Validates that `promote_lead_to_deal` correctly creates a `Deal` in the `QUALIFIED` state [tests/db/test_profiles.py:136-148]().

**Sources:** [tests/db/test_profiles.py:72-211]()

---

## ML and Analytics Testing

### Embedding Storage

Tests verify that the `Lead` model correctly handles binary embedding storage and conversion to numpy arrays.

- **`test_store_and_retrieve`**: Ensures a 384-dimensional array saved to the `embedding` field is correctly retrieved via the `embedding_array` property [tests/ml/test_embeddings.py:40-51]().
- **`get_labeled_arrays`**: Validates the logic that extracts training data (X, y) from CRM Leads and Deals for the Bayesian qualifier [tests/ml/test_embeddings.py:71-110]().

**Sources:** [tests/ml/test_embeddings.py:40-110](), [linkedin/ml/embeddings.py:29-40]()

### Analytics Validation

The analytics pipeline uses `dbt test` to enforce data integrity in the DuckDB warehouse.

- **Staging Tests**: Validate that raw CRM data is correctly transformed into staging models (`stg_deals`, `stg_leads`).
- **Mart Tests**: Ensure the final `ml_connection_accepted` mart contains valid labels for ML training.

**Sources:** [Makefile:31-35]()

---

## Utility Testing

### URL and GDPR Logic

Pure functions are tested for correctness across various edge cases.

- **URL Utils**: `url_to_public_id` and `public_id_to_url` are tested with trailing slashes, query parameters, and percent-encoding [tests/db/test_profiles.py:21-58]().
- **GDPR Protection**: Tests verify that users from EU/EEA countries are correctly identified as protected and that newsletter overrides respect these settings [tests/test_gdpr.py:15-100]().

**Sources:** [tests/db/test_profiles.py:21-58](), [tests/test_gdpr.py:1-100](), [linkedin/setup/gdpr.py:1-10]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/llm.py](linkedin/llm.py)
- [linkedin/migrations/0007_siteconfig_llm_provider.py](linkedin/migrations/0007_siteconfig_llm_provider.py)
- [linkedin/pipeline/search_keywords.py](linkedin/pipeline/search_keywords.py)
- [pytest.ini](pytest.ini)
- [requirements/base.txt](requirements/base.txt)
- [requirements/crm.txt](requirements/crm.txt)
- [requirements/local.txt](requirements/local.txt)
- [requirements/production.txt](requirements/production.txt)
- [tests/factories.py](tests/factories.py)

</details>



## Purpose and Scope

This document details the Python package dependencies required by OpenOutreach, their functional purposes, and the requirements file structure. Each dependency is mapped to the system components it supports, specifically focusing on the integration of browser automation, machine learning, and LLM orchestration.

For information about the overall project structure, see [Project Structure](#7.1). For testing-specific dependencies, see [Testing](#7.2).

---

## Package Management and Requirements Structure

OpenOutreach uses the `uv` package manager for fast, reproducible dependency resolution. The project organizes dependencies into a layered structure to separate core requirements from development and testing tools.

| File | Purpose | Includes |
|------|---------|----------|
| `requirements/base.txt` | Core dependencies for all environments (Django, Playwright, ML stack) | Direct package specifications |
| `requirements/production.txt` | Production environment | `-r base.txt` |
| `requirements/local.txt` | Local development and testing environment | `-r base.txt`, `pytest`, `factory-boy` |

**Sources:** [requirements/base.txt:1-18](), [requirements/production.txt:1-2](), [requirements/local.txt:1-9]()

---

## Key Dependencies and System Mapping

The following diagram bridges the "Natural Language Space" of system requirements to the "Code Entity Space" of specific libraries and implementation files.

### Dependency to Code Entity Mapping
```mermaid
graph TD
    subgraph "Automation & Browser"
        PW["playwright"]
        PWS["playwright-stealth"]
    end

    subgraph "AI & Machine Learning"
        PAI["pydantic-ai-slim"]
        FE["fastembed"]
        SKL["scikit-learn"]
    end

    subgraph "Data & Framework"
        DJ["Django"]
        DDB["DuckDB (via dbt/analytics)"]
        PD["pandas"]
    end

    subgraph "Code Implementation"
        LLM_PY["linkedin/llm.py"]
        QUAL_PY["linkedin/ml/qualifier.py"]
        API_PY["linkedin/api.py"]
        SRCH_PY["linkedin/pipeline/search_keywords.py"]
    end

    PW --> API_PY
    PWS --> API_PY
    PAI --> LLM_PY
    PAI --> SRCH_PY
    FE --> QUAL_PY
    SKL --> QUAL_PY
    DJ --> API_PY
    PD --> QUAL_PY
```
**Sources:** [requirements/base.txt:1-18](), [linkedin/llm.py:1-27](), [linkedin/pipeline/search_keywords.py:30-49]()

---

## Functional Dependency Groups

### 1. LLM Orchestration (PydanticAI & LangChain)
OpenOutreach has transitioned to `pydantic-ai` for structured LLM interactions while maintaining `jinja2` for templating.

- **pydantic-ai-slim** ([requirements/base.txt:4]()): Used for structured data extraction and agentic workflows. It is wrapped by a custom sync boundary in `linkedin/llm.py` to prevent event loop conflicts with Playwright.
- **jinja2** ([requirements/base.txt:10]()): Powers the prompt template system in `linkedin/pipeline/search_keywords.py` [linkedin/pipeline/search_keywords.py:34-42]() and message personalization.

### 2. Machine Learning Stack (FastEmbed & scikit-learn)
The Bayesian lead qualification system relies on vector embeddings and probabilistic regression.

- **fastembed** ([requirements/base.txt:15]()): Generates local embeddings for LinkedIn profiles without external API calls.
- **scikit-learn** ([requirements/base.txt:16]()): Provides the `GaussianProcessRegressor` used for the Active Learning loop in the `BayesianQualifier`.
- **pandas** ([requirements/base.txt:9]()): Used for data manipulation during the ML training and inference cycles.

### 3. Web Automation (Playwright & Stealth)
- **playwright** ([requirements/base.txt:1]()): The core engine for browser control and Voyager API interception.
- **playwright-stealth** ([requirements/base.txt:2]()): Essential for evading LinkedIn's bot detection by patching browser fingerprints.

### 4. Application Framework (Django)
- **Django** ([requirements/base.txt:12]()): Serves as the CRM backend, handling data persistence for Leads, Contacts, and Campaigns. It also provides the Admin UI for system configuration.

**Sources:** [requirements/base.txt:1-18](), [linkedin/llm.py:44-69](), [linkedin/pipeline/search_keywords.py:15-18]()

---

## Implementation Detail: LLM Sync Boundary

A critical architectural detail is the interaction between `pydantic-ai` (async) and the `daemon` (sync). To avoid `RuntimeError: Event loop is closed` or Playwright threading issues, `linkedin/llm.py` implements a persistent worker thread.

### LLM Execution Flow
```mermaid
sequenceDiagram
    participant D as Daemon Thread
    participant R as _AgentRunner (llm-runner thread)
    participant L as Async Loop
    participant M as LLM Provider (OpenAI/Anthropic)

    D->>R: run_agent_sync(coro)
    R->>L: asyncio.run_coroutine_threadsafe
    L->>M: Execute API Request
    M-->>L: JSON Response
    L-->>R: Result
    R-->>D: Return structured output
```
**Sources:** [linkedin/llm.py:44-86](), [linkedin/pipeline/search_keywords.py:49-52]()

---

## Local Development & Testing Dependencies

For local development, additional packages are defined in `requirements/local.txt`:

- **pytest-django**: Integration for testing Django models and views [requirements/local.txt:5]().
- **factory-boy**: Used in `tests/factories.py` to generate mock data for `crm.Lead` and `crm.Deal` [tests/factories.py:1-33]().
- **faker**: Generates realistic synthetic data for testing [tests/factories.py:6]().

### Configuration in `pytest.ini`
The testing environment is configured to use `linkedin.django_settings` and includes a custom marker `no_embed_mock` to handle `fastembed` behavior during tests.

**Sources:** [pytest.ini:1-6](), [requirements/local.txt:4-8](), [tests/factories.py:9-33]()

---

## Installation via `uv`

The project leverages `uv` for high-performance dependency management. 

```bash
# Install core dependencies
uv pip install -r requirements/production.txt

# Install development/test dependencies
uv pip install -r requirements/local.txt
```

**Note on `griffe`:** The project pins `griffe>=1,<2` ([requirements/base.txt:7]()) to resolve an upstream symbol reorganization issue affecting `pydantic-ai`.

**Sources:** [requirements/base.txt:5-7](), [requirements/production.txt:1-2]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [compose/linkedin/Dockerfile](compose/linkedin/Dockerfile)
- [compose/linkedin/entrypoint](compose/linkedin/entrypoint)
- [compose/linkedin/start](compose/linkedin/start)
- [data/.gitkeep](data/.gitkeep)
- [local.yml](local.yml)

</details>



## Purpose and Scope

This document details the Docker deployment infrastructure for OpenOutreach, covering the multi-stage `Dockerfile` structure, Docker Compose configuration, volume mounting strategy, VNC access setup, and dynamic UID/GID mapping for file permissions. This setup ensures that the environment is consistent across development, testing, and production while maintaining correct file ownership on the host system.

---

## Dockerfile Structure

The Dockerfile implements a multi-stage build to minimize the final image size while providing all necessary system dependencies for browser automation and remote visualization.

### Stage 1: Dependency Builder
The first stage uses `python:3.12-slim-bookworm` to install `uv` and fetch Python requirements.

```dockerfile
FROM python:3.12-slim-bookworm AS deps
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
RUN pip install uv
COPY ./requirements /requirements
ARG BUILD_ENV=production
RUN uv pip install --system -r /requirements/${BUILD_ENV}.txt
```
[compose/linkedin/Dockerfile:1-9]()

### Stage 2: Runtime Environment
The runtime stage copies the installed packages and sets up the Playwright environment and VNC stack.

| Component | Implementation | Purpose |
| :--- | :--- | :--- |
| **Playwright** | `playwright install --with-deps chromium` | Installs Chromium and required system libs (e.g., libgbm) to `/opt/pw-browsers`. [compose/linkedin/Dockerfile:21]() |
| **Xvfb** | `apt-get install xvfb` | Provides a virtual X11 display buffer for headless environments. [compose/linkedin/Dockerfile:26]() |
| **x11vnc** | `apt-get install x11vnc` | Server that allows remote viewing of the Xvfb display. [compose/linkedin/Dockerfile:26]() |
| **noVNC** | `v1.6.0` via `curl` | Web-based VNC client accessible via browser on port 6080. [compose/linkedin/Dockerfile:27-30]() |
| **gosu** | `apt-get install gosu` | Tool for dropping root privileges while maintaining GID/UID mapping. [compose/linkedin/Dockerfile:26]() |

### Build Arguments and Environment
The Dockerfile uses `BUILD_ENV` to toggle between `production.txt` and `local.txt` requirements [compose/linkedin/Dockerfile:8-9](). In the `local.yml` configuration, this is set to `local` to include development and testing tools [local.yml:9]().

**Sources:** [compose/linkedin/Dockerfile:1-48](), [local.yml:5-9]()

---

## Docker Compose Configuration

The `local.yml` file defines the primary application service, managing environment variables, networking, and persistent storage.

```yaml
services:
  app:
    build:
      context: .
      dockerfile: ./compose/linkedin/Dockerfile
      args:
        - BUILD_ENV=local
    environment:
      - ENABLE_VNC=true
      - HOST_UID=${HOST_UID:-1000}
      - HOST_GID=${HOST_GID:-1000}
    volumes:
      - .:/app
    ports:
      - "6080:6080"
```
[local.yml:3-21]()

### Dynamic User Mapping
To prevent permission issues when the container writes to host-mounted volumes, the configuration uses `HOST_UID` and `HOST_GID` [local.yml:15-16](). These are passed to the `entrypoint` script which reconfigures the internal `ubuntu` user to match the host user's identity [compose/linkedin/entrypoint:4-12]().

**Sources:** [local.yml:1-21](), [compose/linkedin/entrypoint:1-18]()

---

## Volume Mounts and Data Persistence

OpenOutreach relies on persistent storage for its dual-database architecture and session management.

### Data Flow and Persistence
```mermaid
graph TD
    subgraph "Host System"
        HostDir["Project Root (.)"]
        DataDir["./data/"]
    end

    subgraph "Docker Container"
        AppDir["/app/"]
        RuntimeData["/app/data/"]
        
        subgraph "Code Entities"
            SQLite["Django CRM (SQLite)"]
            DuckDB["Analytics (DuckDB)"]
            Cookies["LinkedIn Cookies"]
        end
    end

    HostDir -- "Bind Mount" --> AppDir
    DataDir -- "Implicit via Root Mount" --> RuntimeData
    
    SQLite -- "Stored in" --> RuntimeData
    DuckDB -- "Stored in" --> RuntimeData
    Cookies -- "Stored in" --> RuntimeData
```

The `entrypoint` script ensures the `/app/data` directory exists and has correct ownership before the application starts [compose/linkedin/entrypoint:15-16](). The `.dockerignore` file prevents bulky or sensitive local directories like `.venv`, `.git`, and `__pycache__` from being included in the image build [/.dockerignore:1-8]().

**Sources:** [local.yml:17-18](), [compose/linkedin/entrypoint:14-17](), [/.dockerignore:1-8]()

---

## VNC Access Setup

OpenOutreach supports real-time monitoring of the automated browser via a VNC stack. This is critical for debugging automation "glitches" or handling unexpected LinkedIn security checkpoints.

### Display Initialization Logic
The `compose/linkedin/start` script orchestrates the display layer:

1. **Xvfb**: Starts a virtual screen at `1920x1080x24` resolution on display `:99` [compose/linkedin/start:10]().
2. **x11vnc**: Conditionally starts if `ENABLE_VNC=true`, exposing display `:99` on port 5900 [compose/linkedin/start:15-16]().
3. **websockify**: Proxies the VNC stream to `noVNC` on port 6080, allowing browser-based access [compose/linkedin/start:17]().

### Browser Interaction
Playwright is configured to use the virtual display via the `DISPLAY=:99` environment variable [compose/linkedin/start:12](). This allows the browser to run in a "headed" state within the virtual buffer, making it visible to the VNC server.

**Sources:** [compose/linkedin/start:8-18](), [local.yml:14-20]()

---

## UID/GID Mapping for File Permissions

The project uses a sophisticated entrypoint pattern to solve the "root-owned files in volumes" problem common in Docker.

### Mapping Mechanism
```mermaid
sequenceDiagram
    participant Host as Host OS (User 1001)
    participant EP as entrypoint (Root)
    participant App as manage.py (ubuntu)

    Host->>EP: docker compose up (HOST_UID=1001)
    Note over EP: Check if HOST_UID != 1000
    EP->>EP: usermod -u 1001 ubuntu
    EP->>EP: groupmod -g 1001 ubuntu
    EP->>EP: chown ubuntu /app/data
    EP->>App: gosu ubuntu python manage.py rundaemon
    Note over App: Files created in /app/data<br/>are owned by 1001:1001
```

1. **Host Identification**: The user's UID/GID are captured during the `docker compose` call or via CI environment variables [local.yml:15-16](), [.github/workflows/deploy.yml:19]().
2. **Identity Modification**: The `entrypoint` script uses `usermod` and `groupmod` to align the container's `ubuntu` user with the host's identity [compose/linkedin/entrypoint:7-12]().
3. **Privilege Drop**: `gosu` is used to execute the final command (`/start`) as the remapped `ubuntu` user [compose/linkedin/entrypoint:18]().

**Sources:** [compose/linkedin/entrypoint:1-18](), [local.yml:13-16](), [compose/linkedin/Dockerfile:34]()

---

## CI/CD Deployment

The deployment pipeline automates the building and pushing of images to the GitHub Container Registry (GHCR).

### Build Pipeline
1. **Testing**: The `test` job runs `make docker-test`, which passes the host's UID/GID to the container to ensure test artifacts (like coverage or logs) are readable [.github/workflows/deploy.yml:18-19]().
2. **Metadata**: Uses `docker/metadata-action` to generate tags based on semantic versions and git SHAs [.github/workflows/deploy.yml:37-47]().
3. **Push**: Builds the production image (using `BUILD_ENV=production`) and pushes it to `ghcr.io/eracle/openoutreach` [.github/workflows/deploy.yml:48-57]().

**Sources:** [.github/workflows/deploy.yml:1-65](), [.github/workflows/tests.yml:1-16]()

---

# Page: Glossary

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