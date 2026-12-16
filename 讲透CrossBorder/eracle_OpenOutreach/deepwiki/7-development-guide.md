<!-- source: DeepWiki mcp.deepwiki.com · repo eracle/OpenOutreach · page 7 Development Guide · fetched 2026-11-17 -->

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

