<!-- source: DeepWiki mcp.deepwiki.com · repo eracle/OpenOutreach · page 2 Getting Started · fetched 2026-11-17 -->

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

