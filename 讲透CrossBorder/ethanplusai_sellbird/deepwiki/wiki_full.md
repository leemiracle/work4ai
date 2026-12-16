# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/brand/sellbird-wordmark-white.svg](docs/brand/sellbird-wordmark-white.svg)
- [docs/brand/sellbird-wordmark.svg](docs/brand/sellbird-wordmark.svg)
- [docs/codex.md](docs/codex.md)
- [docs/docker.md](docs/docker.md)
- [docs/how-it-works.md](docs/how-it-works.md)
- [harvey/cli.py](harvey/cli.py)
- [sellbird/main.py](sellbird/main.py)
- [tests/test_extensions.py](tests/test_extensions.py)

</details>



Sellbird is an open-source, local-first outreach platform that runs on your existing subscription plan (via the Claude Code CLI or OpenAI Codex CLI) without per-token API billing [README.md:10-14, README.md:64-66]. It automates the end-to-end B2B prospecting, personalization, mailing, and reply-handling pipeline directly from your local machine or an isolated environment [README.md:13-14, CLAUDE.md:3]. 

This page provides a high-level summary of Sellbird's architecture, core heartbeat loop, agents, outbox, and dashboard. For granular technical procedures, refer to the child pages:
- [Getting Started and Setup Wizard](#1.1)
- [Configuration System](#1.2)
- [Harvey Legacy Migration](#1.3)

---

## 1. Core Architecture and Local-First Pipeline

Sellbird operates as a scheduled heartbeat loop managed in `sellbird/main.py` [sellbird/main.py:1-3, docs/how-it-works.md:31-33]. Every 15 minutes by default, the system wakes up, checks usage quotas and quiet hours, determines the next deterministic action, executes the required agent task, logs observations to a local SQLite database (`sellbird/state.py`), and goes back to sleep [sellbird/main.py:70-118, docs/how-it-works.md:33-47].

The system architecture bridges natural language outreach workflows with precise code entities:

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        HB["Heartbeat Loop"]
        AG["Agents (Scout, Writer, Sender, Handler)"]
        OB["Outbox & Approvals"]
        DB["Web Dashboard & SPA"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        MainPy["sellbird/main.py : heartbeat()"]
        AgentsDir["sellbird/agents/ : Scout, Writer, Sender, Handler"]
        StatePy["sellbird/state.py : StateManager"]
        DashPy["sellbird/dashboard.py : FastAPI app"]
    end

    HB -->|"invokes tick"| MainPy
    AG -->|"executes roles"| AgentsDir
    OB -->|"persists state"| StatePy
    DB -->|"serves views"| DashPy
```
Sources: [README.md:10-15](), [sellbird/main.py:1-62](), [docs/how-it-works.md:31-76]()

### The Heartbeat Loop and Deterministic Decisions
Rather than burning LLM tokens to decide what task to run next, Sellbird uses deterministic priority logic (`decide_next_action`) based on pipeline counts [sellbird/main.py:154-165, docs/how-it-works.md:43-47]. The evaluation hierarchy follows a fixed order:
1. **Handle Replies**: Process incoming emails and categorize intent.
2. **Send Campaigns**: Drain the approval outbox according to daily caps and send windows.
3. **Write Campaigns**: Generate personalized drafts for verified prospects.
4. **Prospect**: Discover and profile new companies.
5. **Idle / Analyze**: Log metrics and sleep.

Sources: [sellbird/main.py:154-169](), [docs/how-it-works.md:31-48]()

---

## 2. Agents, Outbox, and Brain Subsystems

Sellbird splits execution into specialized functional agents and isolated model layers:
- **Scout Agent**: Discovers companies via search/map providers and profiles websites via free HTTP crawlers [README.md:38-43].
- **Writer Agent**: Derives factual observations from site findings and produces tailored sequences using skills libraries [CHANGELOG.md:12-20, docs/how-it-works.md:72-74].
- **Sender Agent & Outbox**: Manages pre-send compliance gates, hold states, daily caps, and manual/automatic approvals [CHANGELOG.md:63-70, README.md:44].
- **Handler Agent**: Classifies incoming replies, identifies opt-outs or objections, and drafts responses [CHANGELOG.md:21-29, README.md:45].
- **Brain (`sellbird/brain.py`)**: Intermediates calls between Sellbird and the underlying CLI transport (`claude` or `codex`), running in strict tool-isolated modes [docs/codex.md:25, docs/how-it-works.md:7-9].

```mermaid
graph LR
    Scout["Scout Agent"] -->|Signals & Findings| Writer["Writer Agent"]
    Writer -->|Draft Sequences| Outbox["Outbox Table"]
    Outbox -->|Gate Checks| Sender["Sender Agent"]
    Sender -->|Mail Providers| Inbox["Recipient Inbox"]
    Inbox -->|IMAP Poll| Handler["Handler Agent"]
    Handler -->|Classified Intent| Dashboard["Dashboard UI"]
```
Sources: [README.md:38-45](), [docs/how-it-works.md:52-76]()

---

## 3. Child Pages Reference

For deep-dive configuration, setup scripts, and migration instructions, consult the child wiki pages:

- **[Getting Started and Setup Wizard](#1.1)** — Covers the initial environment installation, execution of `sellbird setup` and `sellbird train`, `.env` key configurations, and Docker integration [README.md:78-121, docs/docker.md:1-46].
- **[Configuration System](#1.2)** — Details `sellbird.yaml` and `sellbird.local.yaml` schemas, Pydantic validation models (`sellbird/config.py`), environment variable bindings, runtime reload behavior, and home directory initialization.
- **[Harvey Legacy Migration](#1.3)** — Explains the transition from Harvey to Sellbird (starting at v0.4.0), the legacy wrapper CLI implementation (`harvey/cli.py`), and file path migration helpers [CHANGELOG.md:1-6, harvey/cli.py:1-28].

Sources: [README.md:78-121](), [CHANGELOG.md:1-6](), [harvey/cli.py:1-27]()

---

# Page: Getting Started and Setup Wizard

# Getting Started and Setup Wizard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [docs/precleared.md](docs/precleared.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [sellbird/home.py](sellbird/home.py)
- [sellbird/integrations/precleared.py](sellbird/integrations/precleared.py)
- [sellbird/paths.py](sellbird/paths.py)
- [sellbird/setup.py](sellbird/setup.py)
- [sellbird/trainer.py](sellbird/trainer.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_email_style.py](tests/test_email_style.py)
- [tests/test_precleared.py](tests/test_precleared.py)
- [tests/test_precleared_free_key.py](tests/test_precleared_free_key.py)
- [tests/test_setup_manual_product.py](tests/test_setup_manual_product.py)
- [tests/test_setup_precleared.py](tests/test_setup_precleared.py)
- [tests/test_trainer_objections.py](tests/test_trainer_objections.py)

</details>



## Purpose and scope

This page covers the available installation paths, the relationship between `sellbird setup` and `sellbird train`, configuration and environment-file handling relevant to first setup, and the Docker image’s entry point. It focuses on the setup and training code paths visible here; it does not enumerate wizard steps whose implementations are outside the provided source excerpts. [pyproject.toml:5-10](); [sellbird/setup.py:1-25](); [sellbird/trainer.py:1-5](); [Dockerfile:56-60]()

Sources: `pyproject.toml`, `sellbird/setup.py`, `sellbird/trainer.py`, `Dockerfile`

## Install

Sellbird is a Python package requiring Python 3.11 or newer. Its `sellbird` command is registered to `sellbird.cli:main`. The project recommends editable installation with `pip install -e .` for development; `requirements.txt` is also provided for quick installs and Docker builds. [pyproject.toml:5-10](); [pyproject.toml:53-59](); [requirements.txt:1-3]()

The declared runtime dependencies include YAML and dotenv support, HTTP and browser tooling, asynchronous SQLite and SMTP libraries, Pydantic, FastAPI, Uvicorn, and MCP. The dependency list in `requirements.txt` is intended to mirror `pyproject.toml`; platform markers restrict `pystray` and Pillow to macOS and Windows. [pyproject.toml:21-40](); [requirements.txt:1-19]()

| Install context | Relevant project behavior |
|---|---|
| Development | The requirements file recommends editable installation with `pip install -e .`. [requirements.txt:1-3]() |
| Python version | The package declares `requires-python = ">=3.11"`. [pyproject.toml:5-10]() |
| Command entry point | The `sellbird` executable dispatches to `sellbird.cli:main`. [pyproject.toml:53-56]() |
| Docker dependencies | Docker installs from `requirements.txt`, then installs Chromium and its system dependencies through Playwright. [Dockerfile:16-21]() |

Sources: `pyproject.toml`, `requirements.txt`, `Dockerfile`

## Setup files and first-run configuration

`SetupWizard` is the interactive setup implementation. Its module-level paths identify `.env`, `.env.example`, and `sellbird.yaml` relative to `PROJECT_ROOT`. When choosing the config file to read or write, `_config_file()` prefers `sellbird.local.yaml` if that file exists; otherwise it selects `sellbird.yaml`. The setup module’s comment identifies `sellbird.local.yaml` as the file written by `sellbird train`. [sellbird/setup.py:21-25](); [sellbird/setup.py:85-90]()

`_read_env_file()` reads existing `KEY=value` entries from `.env`, skipping blank lines and comments. It splits each setting at the first `=`, so a value containing additional equals signs remains part of the value. [sellbird/setup.py:73-82]()

`_merge_answers()` applies nonblank manual answers to existing configuration and recursively merges nested dictionaries. Blank values are skipped rather than replacing existing values. `_product_configured()` checks that the selected config has a non-placeholder company and product name. [sellbird/setup.py:142-165]()

| Setup concern | Implementation detail |
|---|---|
| Config selection | Existing `sellbird.local.yaml` takes precedence over `sellbird.yaml`. [sellbird/setup.py:85-90]() |
| Environment-file parsing | `_read_env_file()` returns parsed settings and ignores comments and blank lines. [sellbird/setup.py:73-82]() |
| Preserve existing config | `_merge_answers()` skips empty values and merges nested mappings. [sellbird/setup.py:142-150]() |
| Product configured check | `_product_configured()` compares persona and product names against shipped placeholders. [sellbird/setup.py:152-165]() |
| Secret prompts | `_ask()` uses `getpass.getpass` when `secret=True`; ordinary answers use `input`. [sellbird/setup.py:40-56]() |
| Cancel behavior | `_ask()` and `_ask_yes_no()` convert EOF or keyboard interruption into setup cancellation and exit with status 1. [sellbird/setup.py:40-70]() |

Sources: `sellbird/setup.py`

### Natural language to code: setup and config-file selection

The diagram maps the user-facing setup concepts to identifiers that can be searched in the repository. `SetupWizard` is defined in `sellbird/setup.py`; the config-selection and persistence helpers shown here are module-level functions. [sellbird/setup.py:1-25](); [sellbird/setup.py:73-90](); [sellbird/setup.py:131-150]()

**Diagram: Setup inputs and configuration paths**

```mermaid
flowchart LR
    User["User runs setup"] --> Wizard["SetupWizard"]
    Wizard --> Ask["_ask"]
    Wizard --> YesNo["_ask_yes_no"]
    Wizard --> EnvRead["_read_env_file"]
    EnvRead --> EnvFile[".env"]
    Wizard --> ConfigSelect["_config_file"]
    ConfigSelect --> Local["sellbird.local.yaml"]
    ConfigSelect --> Base["sellbird.yaml"]
    Wizard --> Merge["_merge_answers"]
    Merge --> ConfigWrite["_write_config"]
```

Sources: `sellbird/setup.py`

### Optional Precleared setup and `.env` key

The setup tests document an optional Precleared cold-email check. It is off by default; accepting the prompt lets setup collect country and key information. The tests also verify that a pasted key is entered using a secret prompt, is saved to `.env` as `PRECLEARED_API_KEY`, and is not printed. [tests/test_setup_precleared.py:1-5](); [tests/test_setup_precleared.py:96-130]()

When setup is rerun, the tested behavior uses saved settings as defaults and preserves an existing key if the user leaves the key answer blank. Declining the check saves it as disabled; if it had previously been enabled, the tested behavior retains its country setting while switching it off. [tests/test_setup_precleared.py:133-160]()

The available environment-key documentation in this cluster identifies `PRECLEARED_API_KEY`. The supplied excerpts do not show the contents of `.env.example` or provide a complete list of other supported environment keys. [tests/test_setup_precleared.py:109-130](); [docs/precleared.md:107-120]()

| Setting or behavior | What the provided code and tests establish |
|---|---|
| `PRECLEARED_API_KEY` | Setup can save this key in `.env`; tests assert that it is not printed. [tests/test_setup_precleared.py:109-130]() |
| Cold-email check default | The setup prompt defaults to off when there is no saved enabled setting. [tests/test_setup_precleared.py:96-107]() |
| Sender country | Setup normalizes accepted country aliases; the tests show `uk` becoming `GB`. [sellbird/setup.py:104-117](); [tests/test_setup_precleared.py:109-123]() |
| Key prompt | The tests require hidden input for a pasted key. [tests/test_setup_precleared.py:109-125]() |
| Existing key on rerun | A blank key answer retains the existing `.env` entry in the tested path. [tests/test_setup_precleared.py:133-148]() |

Sources: `sellbird/setup.py`, `tests/test_setup_precleared.py`, `docs/precleared.md`

## Training with `sellbird train`

The setup module identifies `sellbird.local.yaml` as the configuration file written by `sellbird train`, and setup subsequently prefers that file when it exists. Thus, after training creates the local config, setup reads and writes that config rather than the base `sellbird.yaml`. [sellbird/setup.py:85-90]()

The trainer’s documented purpose is to accept a URL and learn about the product. It uses Cloudflare Browser Rendering’s crawl API when credentials are configured and falls back to manual scraping otherwise. `_normalize_start_url()` accepts a bare domain by adding the `https://` scheme when the input has no scheme. [sellbird/trainer.py:1-5](); [sellbird/trainer.py:35-40]()

`CloudflareCrawler.crawl()` starts a crawl request and then delegates to `_poll_job()` to collect results. The crawler configuration includes a page limit, depth, markdown output, rendering, and options that exclude external links and subdomains. [sellbird/trainer.py:58-85](); [sellbird/trainer.py:86-123]()

The supplied excerpts do not include the trainer’s complete command-line interface or its later configuration-writing implementation. The file-selection relationship between training and setup is explicit, but further command syntax or training output details cannot be established from these excerpts. [sellbird/setup.py:85-90](); [sellbird/trainer.py:1-5]()

Sources: `sellbird/setup.py`, `sellbird/trainer.py`

### Natural language to code: training and setup handoff

This diagram connects the user-facing training flow to the identifiers shown in the trainer and setup modules. The `sellbird train` association with `sellbird.local.yaml` is stated in `_config_file()`’s docstring; the crawler’s request, polling, and result-collection functions are defined in `sellbird/trainer.py`. [sellbird/setup.py:85-90](); [sellbird/trainer.py:35-40](); [sellbird/trainer.py:58-85](); [sellbird/trainer.py:121-164]()

**Diagram: Training output and setup config selection**

```mermaid
flowchart LR
    User["User trains product"] --> Train["sellbird train"]
    Train --> Normalize["_normalize_start_url"]
    Normalize --> Crawler["CloudflareCrawler.crawl"]
    Crawler --> Poll["CloudflareCrawler._poll_job"]
    Poll --> Collect["CloudflareCrawler._collect_results"]
    Train --> Local["sellbird.local.yaml"]
    Local --> Select["_config_file"]
    Base["sellbird.yaml"] --> Select
    Select --> Wizard["SetupWizard reads and writes selected config"]
```

Sources: `sellbird/setup.py`, `sellbird/trainer.py`

## Docker

The Docker image uses `python:3.12-slim`, sets `SELLBIRD_HOME=/app`, and configures Playwright’s browser path as `/ms-playwright`. It installs Python dependencies from `requirements.txt` and installs Chromium with Playwright. [Dockerfile:1-7](); [Dockerfile:16-21]()

The image creates a non-root `sellbird` user, copies the application, prompts, skills, and base `sellbird.yaml`, then installs the Claude CLI as that runtime user. Its entry point is `python -m sellbird`; the default command is `dashboard`. The Dockerfile comments state that passing arguments replaces the default command, giving `docker compose run --rm sellbird setup` as the setup-wizard invocation. [Dockerfile:23-48](); [Dockerfile:56-60]()

| Docker setting | Effect |
|---|---|
| `SELLBIRD_HOME=/app` | Sets the image’s Sellbird home environment variable. [Dockerfile:3-7]() |
| Non-root runtime user | The image creates and selects the `sellbird` user. [Dockerfile:23-30](); [Dockerfile:38-39]() |
| Default command | Starts the dashboard through `python -m sellbird dashboard`. [Dockerfile:56-60]() |
| Setup command | The Dockerfile documents `docker compose run --rm sellbird setup` for running setup. [Dockerfile:56-60]() |
| Health check | Checks whether a connection to `127.0.0.1:5555` succeeds. [Dockerfile:50-54]() |

Sources: `Dockerfile`

### Natural language to code: Docker entry point

The diagram maps the Docker image’s user-facing startup behavior to its build and runtime identifiers. In particular, the image defaults to the dashboard, while an argument such as `setup` replaces that default command. [Dockerfile:14-21](); [Dockerfile:23-39](); [Dockerfile:50-60]()

**Diagram: Docker build and command dispatch**

```mermaid
flowchart LR
    Image["Dockerfile"] --> Dependencies["requirements.txt"]
    Image --> Browser["playwright install chromium"]
    Image --> Runtime["USER sellbird"]
    Runtime --> EntryPoint["python -m sellbird"]
    EntryPoint --> Default["dashboard"]
    EntryPoint --> Setup["setup"]
    Default --> Health["127.0.0.1:5555 health check"]
```

Sources: `Dockerfile`, `requirements.txt`

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/configuration.md](docs/configuration.md)
- [docs/deliverability.md](docs/deliverability.md)
- [docs/skills-and-agents.md](docs/skills-and-agents.md)
- [sellbird/config.py](sellbird/config.py)
- [sellbird/workspace_home.py](sellbird/workspace_home.py)
- [tests/test_compliance_footer.py](tests/test_compliance_footer.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_config_extra.py](tests/test_config_extra.py)
- [tests/test_workspace_home.py](tests/test_workspace_home.py)

</details>



## Purpose and Scope

This page covers the configuration architecture of Sellbird, detailing how settings are structured, validated, loaded, and managed at runtime. It encompasses YAML configuration parsing (`sellbird.yaml` and `sellbird.local.yaml`), environment loading (`.env`), Pydantic validation models defined in `sellbird/config.py`, and runtime context isolation via home directory resolution and workspace seeding implemented in `sellbird/workspace_home.py`.

Sources: `sellbird/config.py:1-180`, `sellbird/workspace_home.py:1-149`, `docs/configuration.md:1-41`

---

## Configuration Files and Precedence Hierarchy

Sellbird relies on two primary plain-text configuration files and an environment file:

1. **`sellbird.yaml`**: The tracked repository template containing default positioning, ICP definitions, and structure.
2. **`sellbird.local.yaml`**: A gitignored local override file. If present, it takes complete precedence over `sellbird.yaml`, allowing users to maintain private product descriptions, positioning, and pricing without risking accidental public commits.
3. **`.env`**: Stores credentials and API keys (such as mail provider tokens and scraper keys), loaded via `python-dotenv`.

| File | Purpose | Version Controlled | Precedence |
| :--- | :--- | :--- | :--- |
| `sellbird.yaml` | Base template for persona, product, ICP, and channels | Yes | Low |
| `sellbird.local.yaml` | Private positioning, pricing, and custom rules | No (Gitignored) | High (Wins over `sellbird.yaml`) |
| `.env` | Sensitive credentials and provider API keys | No (Gitignored) | Environment Overrides |

Sources: `docs/configuration.md:1-41`, `sellbird/config.py:1-16`

---

## Pydantic Configuration Models

All configuration schemas are defined using Pydantic `BaseModel` subclasses in `sellbird/config.py`. They enforce strict type safety, custom field validation, and sensible defaults.

### Key Configuration Classes

* **`PersonaConfig`**: Defines sender metadata including `name`, `company`, `role`, `email`, `linkedin`, and `tone` [sellbird/config.py:35-42]().
* **`OfferConfig`**: Governs call-to-action goals (`book_call`, `start_trial`, `get_reply`), booking methods, URLs, meeting duration, and meeting owners [sellbird/config.py:44-57]().
* **`ProductConfig`**: Houses product `name`, `description`, `pricing`, `key_benefits`, `objection_responses`, and nested `offer` configuration [sellbird/config.py:59-66]().
* **`ICPConfig`**: Defines target markets through `industries`, `company_size`, `titles`, `geography`, `hiring_signals`, `geo_coordinates`, and `keyword_variants` [sellbird/config.py:68-87]().
* **`WarmupConfig`**: Handles domain and mailbox cold-email ramping (`start_date`, `min_days`, `start_sends`, `daily_increase`, `dkim_selector`), complete with date validation and cap calculations [sellbird/config.py:89-157]().
* **`SendWindowConfig`**: Restricts cold email sending to local recipient windows (`start`, `end`, `weekdays_only`, `recipient_timezone`) [sellbird/config.py:159-179]().

Sources: `sellbird/config.py:35-179`

---

## Environment Variable Loading and Secrets

Environment variables are loaded via `load_env()` in `sellbird/config.py`, utilizing `dotenv` to ingest `.env` files into an `EnvConfig` Pydantic model [sellbird/config.py:16](). Sensitive tokens such as Instantly API keys (`INSTANTLY_API_KEY`), Serper keys (`SERPER_API_KEY`), and TinyFish keys (`TINYFISH_API_KEY`) are parsed, stripped, and validated against non-string type errors [tests/test_config_extra.py:162-178]().

Sources: `sellbird/config.py:16`, `tests/test_config_extra.py:162-179`

---

## Workspace Home and Context Management

Workspace management is handled by `sellbird/workspace_home.py`. A single Python process can serve multiple workspaces concurrently using an asyncio `ContextVar` (`_HOME`) [sellbird/workspace_home.py:1-10]:

* **`Home` Dataclass**: Encapsulates root paths, data directories, database files (`sellbird.db`), environment files, prompt/skill directories, token stores (`m365_token.json`, `gmail_token.json`, `dashboard-token`, `agent-token`), and operational modes (`self_hosted` vs `hosted`) [sellbird/workspace_home.py:21-38]().
* **`default_home()`**: Lazily rebuilds a self-hosted home from legacy module globals if no context variable is set, maintaining backward compatibility [sellbird/workspace_home.py:68-97]().
* **`use_home(home)`**: A context manager that sets and resets the active workspace home for asynchronous tasks and thread pools [sellbird/workspace_home.py:104-111]().
* **`require_self_hosted(feature)`**: Enforces restrictions on features that require local machine access (such as local AI loops, training CLI, or desktop tray apps), raising `NotOnHosted` when invoked in a hosted environment [sellbird/workspace_home.py:113-148]().

Sources: `sellbird/workspace_home.py:1-149`, `tests/test_workspace_home.py:1-143`

---

## Diagrams

### Diagram 1: Configuration Resolution & Data Flow

```mermaid
graph TD
    YAML_BASE["sellbird.yaml"] --> Loader["load_config() in sellbird/config.py"]
    YAML_LOCAL["sellbird.local.yaml"] --> Loader
    Loader --> PydanticModels["Pydantic Models: SellbirdConfig, ICPConfig, ProductConfig"]
    
    EnvFile[".env"] --> EnvLoader["load_env()"]
    EnvLoader --> EnvConfigModel["EnvConfig"]

    RootPath["Root Path / Workspace"] --> HomeClass["Home.for_root() in sellbird/workspace_home.py"]
    HomeClass --> ContextVar["ContextVar: _HOME"]
    ContextVar --> Runtime["Running Sellbird Agents & Heartbeat Loop"]
    PydanticModels --> Runtime
    EnvConfigModel --> Runtime
```
Sources: `sellbird/config.py:1-180`, `sellbird/workspace_home.py:1-149`, `docs/configuration.md:1-41`

---

### Diagram 2: Natural Language Space to Code Entity Space (Configuration & Validation)

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL_Persona["Sender Persona & Tone"]
        NL_Product["Product Offer & Pricing"]
        NL_ICP["Ideal Customer Profile & Geography"]
        NL_Warmup["Domain Warmup & Daily Caps"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        PersonaCls["PersonaConfig in sellbird/config.py"]
        ProductCls["ProductConfig & OfferConfig in sellbird/config.py"]
        ICPCls["ICPConfig in sellbird/config.py"]
        WarmupCls["WarmupConfig in sellbird/config.py"]
        LoadConfigFn["load_config() in sellbird/config.py"]
    end

    NL_Persona --> PersonaCls
    NL_Product --> ProductCls
    NL_ICP --> ICPCls
    NL_Warmup --> WarmupCls

    PersonaCls --> LoadConfigFn
    ProductCls --> LoadConfigFn
    ICPCls --> LoadConfigFn
    WarmupCls --> LoadConfigFn
```
Sources: `sellbird/config.py:35-157`, `docs/configuration.md:9-30`

---

### Diagram 3: Natural Language Space to Code Entity Space (Workspace Home & Context)

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL_Workspace["Per-Workspace Files & SQLite DB"]
        NL_LocalRestriction["Local-Only Machine Features"]
        NL_Fallback["Legacy Globals Compatibility"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        HomeDataclass["Home dataclass in sellbird/workspace_home.py"]
        UseHomeCtx["use_home() context manager in sellbird/workspace_home.py"]
        RequireHostedFn["require_self_hosted() in sellbird/workspace_home.py"]
        DefaultHomeFn["default_home() in sellbird/workspace_home.py"]
    end

    NL_Workspace --> HomeDataclass
    NL_Workspace --> UseHomeCtx
    NL_LocalRestriction --> RequireHostedFn
    NL_Fallback --> DefaultHomeFn

    HomeDataclass --> UseHomeCtx
```
Sources: `sellbird/workspace_home.py:21-97`, `sellbird/workspace_home.py:104-149`

---

# Page: Harvey Legacy Migration

# Harvey Legacy Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docker-compose.yml](docker-compose.yml)
- [harvey/__init__.py](harvey/__init__.py)
- [harvey/__main__.py](harvey/__main__.py)
- [sellbird/legacy.py](sellbird/legacy.py)
- [tests/test_legacy.py](tests/test_legacy.py)
- [tests/test_trainer_config.py](tests/test_trainer_config.py)

</details>



## Purpose and Scope

This page details the implementation of the Harvey-to-Sellbird project rename migration logic. Because users often pull updates via `git pull` on long-lived clones, historical installations may contain files, environment variables, and process IDs prefixed with the legacy name `HARVEY`. The `sellbird/legacy.py` module and the `harvey` compatibility package ensure a seamless, non-destructive upgrade path that preserves user databases, configurations, and logs without data loss.

Sources: `sellbird/legacy.py:1-18`, `tests/test_legacy.py:1-6`

---

## 1. Environment Variable Adoption (`HARVEY_*` to `SELLBIRD_*`)

To maintain backwards compatibility for deployments configured with legacy environment variables, Sellbird scans the runtime environment and copies any `HARVEY_X` variable to `SELLBIRD_X` if the new variable is unset. The new `SELLBIRD_X` name always takes precedence if both are defined.

```mermaid
graph TD
    subgraph "Natural Language Space: Env Transition"
        A["Legacy Environment Variable"] --> B["Check If SELLBIRD Equivalent Exists"]
        B -->|Unset| C["Copy HARVEY_X to SELLBIRD_X"]
        B -->|Set| D["Honor SELLBIRD_X and Ignore Legacy"]
    end
    subgraph "Code Entity Space: adopt_legacy_env"
        E["sellbird/legacy.py:adopt_legacy_env"] --> F["os.environ iteration"]
        F --> G["environ[new] = value"]
    end
    A --- E
    C --- G
```
*Diagram 1: Environment variable adoption workflow.*

Sources: `sellbird/legacy.py:43-54`, `tests/test_legacy.py:98-107`

---

## 2. File Migration and Safety Mechanics

When Sellbird starts up, `migrate_files()` checks for legacy file paths under the project root (`PROJECT_ROOT`). 

### File Mapping Table

| Legacy Path (`harvey`) | New Path (`sellbird`) | Description |
| :--- | :--- | :--- |
| `harvey.local.yaml` | `sellbird.local.yaml` | Local product configuration file |
| `data/harvey.db` | `data/sellbird.db` | SQLite main database |
| `data/harvey.db-wal` | `data/sellbird.db-wal` | SQLite Write-Ahead Log |
| `data/harvey.db-shm` | `data/sellbird.db-shm` | SQLite Shared Memory file |
| `data/harvey.log` | `data/sellbird.log` | Application execution logs |

### Safety Invariants
1. **No Overwrites**: If a file already exists under the new `sellbird` name, the legacy file is left untouched, and a conflict note is returned [sellbird/legacy.py:77-80]().
2. **Process Safety**: File migration aborts if an active Harvey process is detected via `_old_process_running()` and `data/harvey.pid` [sellbird/legacy.py:57-60, 69-72](). Stale PID files from dead processes are safely unlinked [sellbird/legacy.py:89-95]().
3. **Docker Fallbacks**: Docker Compose configuration maps fallback user/group IDs using `${SELLBIRD_UID:-${HARVEY_UID:-1000}}` [docker-compose.yml:6-7]().

```mermaid
graph TD
    subgraph "Natural Language Space: File Migration Engine"
        H1["Scan Project Root For Harvey Files"] --> H2["Check If Old Process Is Running"]
        H2 -->|Running| H3["Abort And Report Active Process"]
        H2 -->|Stopped/Absent| H4["Verify New File Existence"]
        H4 -->|Exists| H5["Skip Move & Log Conflict Note"]
        H4 -->|Absent| H6["Rename Old File To New Path"]
    end
    subgraph "Code Entity Space: migrate_files"
        F1["sellbird/legacy.py:migrate_files"] --> F2["sellbird/legacy.py:_old_process_running"]
        F2 --> F3["sellbird/pidfile:read_pid"]
        F1 --> F4["pathlib.Path.rename"]
    end
    H1 --- F1
    H2 --- F2
    H3 --- F3
    H6 --- F4
```
*Diagram 2: File migration execution flow and safety gates.*

Sources: `sellbird/legacy.py:27-36, 57-96`, `docker-compose.yml:1-7`, `tests/test_legacy.py:34-93`

---

## 3. Legacy Wrapper CLI and Package Compatibility

To support legacy entry points after a `git pull` without a fresh package reinstallation, a compatibility package `harvey` is preserved alongside `sellbird`. 

- **Package Entry Points**: `pyproject.toml` registers both `sellbird` and `harvey` console scripts [tests/test_legacy.py:141-147]().
- **Module Execution**: Running `python -m harvey` invokes `harvey.cli.main()`, which outputs a deprecation notice and delegates execution to `sellbird.cli` [harvey/__init__.py:1-10, harvey/__main__.py:1-6, tests/test_legacy.py:121-139]().

Sources: `harvey/__init__.py:1-10`, `harvey/__main__.py:1-6`, `tests/test_legacy.py:121-148`

---

## 4. Dashboard Notification Integration

When legacy files are successfully migrated, `_leave_welcome()` creates a sentinel file at `data/renamed-from-harvey` [sellbird/legacy.py:39, 99-106](). 

- **State Verification**: The dashboard polls `welcome_pending()` to determine whether to display the once-off notification: *"Harvey is now Sellbird"* [sellbird/legacy.py:109-111]().
- **Dismissal**: Invoking `dismiss_welcome()` unlinks the sentinel file, clearing the notice state permanently [sellbird/legacy.py:114-118, tests/test_legacy.py:157-185]().

Sources: `sellbird/legacy.py:39, 99-118`, `tests/test_legacy.py:157-185`

---

# Page: Core Pipeline and Agents

# Core Pipeline and Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [harvey/cli.py](harvey/cli.py)
- [sellbird/main.py](sellbird/main.py)
- [tests/test_extensions.py](tests/test_extensions.py)
- [tests/test_pipeline.py](tests/test_pipeline.py)

</details>



## Purpose and scope

Sellbird’s core pipeline connects prospect discovery, personalized writing, email sending, and reply handling. This page describes how those stages fit together at a high level; per-agent pages cover their implementation details. [README.md:34-47]() [CLAUDE.md:41-51]()

Sources: [README.md:34-47]() [CLAUDE.md:41-51]()

## Pipeline at a glance

The heartbeat is the recurring coordinator: it checks what work is pending, runs the appropriate pipeline actions, and sleeps between cycles. The project describes a typical cycle as handling replies, writing for prospects without drafts, and leaving emails in the Outbox for approval. [CLAUDE.md:41-51]() [README.md:49-62]()

| Stage | Role in the pipeline | Details |
|---|---|---|
| Scout | Finds companies, gathers information about them, identifies decision-makers, and checks email addresses. | [Discovery and Profiling (Scout)](#2.1) |
| Writer | Creates personalized email sequences from prospect and company information. | [Writer Agent](#2.2) |
| Sender | Manages sending campaigns through the configured mailbox and approval workflow. | [Sender Agent and Outbox](#2.3) |
| Handler | Reads replies, drafts answers, sets aside auto-replies, honors opt-outs, and hands off conversations that need attention. | [Handler Agent and Replies](#2.4) |
| Brain | Provides the LLM provider used for agent reasoning and writing. | [Brain: LLM Providers](#2.5) |

Sources: [README.md:40-47]() [CLAUDE.md:45-57]()

### From user-facing stages to code entities

This diagram connects the natural-language pipeline names to code symbols visible in the supplied files. It is an orientation map, not a complete call graph. [sellbird/main.py:11-23]() [tests/test_pipeline.py:14-19]() [README.md:40-47]()

**Diagram: Pipeline stages and code entry points**

```mermaid
flowchart LR
    userScout["Scout: find and profile prospects"] --> pipeline["sellbird.pipeline"]
    pipeline --> profileStage["run_profile_stage"]
    userWriter["Writer: draft emails"] --> heartbeat["sellbird.main"]
    userSender["Sender: send campaigns"] --> heartbeat
    userHandler["Handler: handle replies"] --> heartbeat
    heartbeat --> brain["sellbird.brain.Brain"]
    heartbeat --> state["sellbird.state.StateManager"]
```

Sources: [sellbird/main.py:11-23]() [README.md:40-47]()

## Heartbeat and work selection

The heartbeat uses current pipeline state to select work. The available implementation excerpt identifies `decide_next_action` as the decision function and describes deterministic priority rules for sending, writing, prospecting, or idling; reply handling runs alongside those actions rather than being selected as a competing action. [sellbird/main.py:154-169]()

The loop also defines operational boundaries, including a cycle timeout and error backoff, and checks quiet hours. These mechanisms help constrain when work runs and prevent a failed or stalled cycle from blocking the loop indefinitely. [sellbird/main.py:48-67]() [sellbird/main.py:70-83]()

Sources: [sellbird/main.py:48-83]() [sellbird/main.py:154-169]()

### Work flow through the heartbeat

The following diagram pairs the user-facing heartbeat steps with names present in the code. It shows the broad relationship between the coordinator, pipeline state, and Scout’s prospecting stages. [sellbird/main.py:11-23]() [sellbird/main.py:154-169]() [tests/test_pipeline.py:1-5]() [tests/test_pipeline.py:131-143]()

**Diagram: Heartbeat coordination and prospecting path**

```mermaid
flowchart TD
    heartbeat["heartbeat"] --> choose["decide_next_action"]
    choose -->| "prospect" | prospecting["run_prospecting"]
    prospecting --> discover["DISCOVER"]
    discover --> profile["PROFILE"]
    profile --> state["StateManager"]
    choose -->| "write_campaign" | writer["Writer"]
    choose -->| "send_campaign" | sender["Sender"]
    heartbeat --> replies["REPLY_READERS"]
    replies --> handler["Handler"]
```

Sources: [sellbird/main.py:66-67]() [sellbird/main.py:154-169]() [tests/test_pipeline.py:1-5]() [tests/test_pipeline.py:131-143]()

## Agents

### Scout

Scout is responsible for building the prospect pool and collecting the information used by later stages. In the prospecting pipeline, discovery and profiling are joined through stored state rather than relying on a hand-off, allowing later runs to resume unfinished profiling. For details, see [Discovery and Profiling (Scout)](#2.1). [tests/test_pipeline.py:1-5]() [tests/test_pipeline.py:131-165]() [README.md:40-43]()

Sources: [tests/test_pipeline.py:1-5]() [tests/test_pipeline.py:131-165]() [README.md:40-43]()

### Writer

Writer generates personalized email sequences using information collected about a prospect and company. The heartbeat considers writing when prospects are ready but have no drafts; the Writer page covers draft modes, prompts, retries, and related behavior. For details, see [Writer Agent](#2.2). [README.md:44]() [README.md:55-60]() [CLAUDE.md:49-50]()

Sources: [README.md:44]() [README.md:55-60]() [CLAUDE.md:49-50]()

### Sender

Sender handles campaign delivery. Sellbird’s documented flow places emails in an Outbox for approval by default, and the heartbeat’s work-selection rules include sending as a distinct action. For details, see [Sender Agent and Outbox](#2.3). [README.md:13-15]() [README.md:55-61]() [sellbird/main.py:160-165]()

Sources: [README.md:13-15]() [README.md:55-61]() [sellbird/main.py:160-165]()

### Handler

Handler processes incoming replies and supports follow-up actions: it drafts answers, sets auto-replies aside, honors opt-outs, and hands off conversations it should not answer alone. Reply readers are grouped as a phase in the heartbeat module. For details, see [Handler Agent and Replies](#2.4). [README.md:45]() [sellbird/main.py:66-67]()

Sources: [README.md:45]() [sellbird/main.py:66-67]()

### Brain

`Brain` is imported by the heartbeat and passed to `decide_next_action`; the project documentation describes Claude CLI and Codex as supported ways to provide model reasoning. Provider behavior and safeguards are covered in [Brain: LLM Providers](#2.5). [sellbird/main.py:11-12]() [sellbird/main.py:154-159]() [CLAUDE.md:55]()

Sources: [sellbird/main.py:11-12]() [sellbird/main.py:154-159]() [CLAUDE.md:55]()

---

# Page: Discovery and Profiling (Scout)

# Discovery and Profiling (Scout)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sellbird/agents/scout.py](sellbird/agents/scout.py)
- [sellbird/collectors/discover.py](sellbird/collectors/discover.py)
- [sellbird/collectors/people.py](sellbird/collectors/people.py)
- [sellbird/collectors/profile.py](sellbird/collectors/profile.py)
- [tests/test_collectors_profile.py](tests/test_collectors_profile.py)
- [tests/test_discover.py](tests/test_discover.py)
- [tests/test_people_finder.py](tests/test_people_finder.py)
- [tests/test_people_finder_fr.py](tests/test_people_finder_fr.py)
- [tests/test_scout_decision_maker.py](tests/test_scout_decision_maker.py)

</details>



## Purpose and Scope
This page covers the high-level architecture of the **Scout** agent and its supporting collectors, which handle the initial phases of the Sellbird pipeline: discovering target businesses, evaluating cost constraints, profiling websites for technical and agency signals, and extracting decision-maker identities. Sellbird implements a local-first approach where Python handles web scraping, search querying, and HTML parsing, while language models are strictly reserved for downstream analysis and personalization [sellbird/agents/scout.py:1-7](). 

As a parent page, this document provides a high-level overview of the discovery pipeline, cost discipline, and provider mechanics. Detailed technical specifics regarding signals, fit scoring, cohorts, email pattern derivation, and verification are delegated to child pages:
- For signal catalogs and scoring, see [Signals, Fit Scoring and Cohorts](#2.1.1).
- For pattern derivation and verification, see [Email Discovery and Verification](#2.1.2).

---

## 1. Core Pipeline: Discover, Profile, and Enrich
The Scout agent (`Scout`) operates within a heartbeat loop, executing a bounded number of queries per cycle (`MAX_QUERIES_PER_CYCLE = 3`) to prevent rate limits and blocklists [sellbird/agents/scout.py:58-59](). The pipeline flows through three discrete stages: discovery via listings or SERP, site profiling via direct HTTP requests, and people extraction from scraped page text.

```mermaid
graph TD
    sub0[""NaturalLanguage Space""]
    sub1[""Code Entity Space""]
    
    Query[""Search Query & Location""] --> Discover[""discover.py:run_discovery()""]
    Discover --> Provider[""collectors/discover.py:DiscoveryProvider""]
    Provider --> Filter[""collectors/discover.py:is_junk()""]
    Filter --> Profile[""collectors/profile.py:ProfileCollector""]
    Profile --> People[""collectors/people.py:find_people()""]
    People --> ScoutAgent[""agents/scout.py:Scout""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
    class Query,Discover,Provider,Filter,Profile,People,ScoutAgent default;
```
*Diagram 1: Bridging Natural Language prospecting parameters to execution classes in `sellbird.collectors` and `sellbird.agents.scout`.*

**Sources:** `sellbird/agents/scout.py:1-26]`, `sellbird/collectors/discover.py:1-21]`, `sellbird/collectors/profile.py:1-10]()`

---

## 2. Discovery Providers and Cost Discipline
Discovery is the only stage in the Sellbird pipeline that can incur external API costs (e.g., DataForSEO, Scavio, Hunter). Consequently, cost discipline is enforced strictly within the collector layer before execution begins [sellbird/collectors/discover.py:1-21]().

The discovery subsystem distinguishes between two main shapes of data acquisition:
- **Listings**: Queries asking "which businesses of this type are in this place?" returning operational metadata such as phones, ratings, and website presence [sellbird/collectors/discover.py:8-10]().
- **SERP**: Queries asking "who ranks for this search?" returning rank positions [sellbird/collectors/discover.py:11-14](). Positions 11–30 are specifically targeted as high-intent signals (businesses trying to rank but not winning) [sellbird/collectors/discover.py:11-14]().

Junk filtering (`is_junk`) actively strips out directories, hospital systems, job boards, and reference sites to protect database integrity [sellbird/collectors/discover.py:43-110](). Runs calculate mandatory cost estimates (`estimate_cost`) and enforce budget caps (`max_spend`) prior to dispatching HTTP requests [tests/test_discover.py:146-178]().

```mermaid
graph TD
    Est[""discover.py:estimate_cost()""] --> Check[""Budget Cap Verification""]
    Check -->|Pass| Exec[""DiscoveryProvider.fetch()""]
    Check -->|Exceeds| Stop[""Halt Run (over budget)""]
    Exec --> Norm[""discover.py:normalize_domain()""]
    Norm --> Save[""StateManager.add_observations()""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
    class Est,Check,Exec,Stop,Norm,Save default;
```
*Diagram 2: Cost discipline workflow ensuring estimates and budget caps are checked before provider invocation.*

**Sources:** `sellbird/collectors/discover.py:1-144]`, `tests/test_discover.py:1-188]()`

---

## 3. Signals, Fit Scoring and Cohorts
Profiling a target company involves lightweight, unauthenticated HTTP requests to fetch a site's homepage, `robots.txt`, and `sitemap.xml` [sellbird/collectors/profile.py:1-5](). The `ProfileCollector` extracts high-value tech stack fingerprints, incumbent digital marketing agencies, and advertising pixels without relying on headless browsers [sellbird/collectors/profile.py:77-104]().

For detailed documentation on the signal catalog, confirmation workflows, detectors for startups and ATS platforms, fit scoring algorithms, and CSV cohort exports, see [Signals, Fit Scoring and Cohorts](#2.1.1).

**Sources:** `sellbird/collectors/profile.py:1-153]`, `tests/test_collectors_profile.py:1-170]()`

---

## 4. Email Discovery and Verification
Once a target company and its decision-makers are identified, Sellbird derives professional email addresses using syntactic pattern matching (`email_finder.py`) combined with MX record lookups and verifier integrations [sellbird/agents/scout.py:45-48](). Small businesses rely heavily on first-name or founder patterns [sellbird/agents/scout.py:85-90](), whereas larger entities default to standard first-name/last-name conventions.

For detailed documentation on pattern derivation rules, verifier service integrations (Reoon, ZeroBounce, Hunter), and deliverability statuses, see [Email Discovery and Verification](#2.1.2).

**Sources:** `sellbird/agents/scout.py:45-92]`, `tests/test_scout_decision_maker.py:1-94]()`

---

# Page: Signals, Fit Scoring and Cohorts

# Signals, Fit Scoring and Cohorts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sellbird/export.py](sellbird/export.py)
- [sellbird/register.py](sellbird/register.py)
- [sellbird/signals.py](sellbird/signals.py)
- [sellbird/storage.py](sellbird/storage.py)
- [tests/test_accelerators_funding.py](tests/test_accelerators_funding.py)
- [tests/test_ats_hiring.py](tests/test_ats_hiring.py)
- [tests/test_config_source.py](tests/test_config_source.py)
- [tests/test_dashboard_companies.py](tests/test_dashboard_companies.py)
- [tests/test_dashboard_signals.py](tests/test_dashboard_signals.py)
- [tests/test_fit.py](tests/test_fit.py)
- [tests/test_local_rank.py](tests/test_local_rank.py)
- [tests/test_register.py](tests/test_register.py)
- [tests/test_storage.py](tests/test_storage.py)
- [tests/test_yc_startups.py](tests/test_yc_startups.py)

</details>



## Purpose and scope

This page describes how Sellbird proposes prospecting signals, gates their collection on human confirmation, records findings as observations, calculates company fit, filters companies into cohorts, and exports company or prospect data. The available code references include the signal catalog, fit and register modules, prospect export module, and tests for dashboard, startup, ATS, and funding behavior. [sellbird/signals.py:1-14]()[sellbird/fit.py:1-]() [sellbird/register.py:1-7]()[sellbird/export.py:1-7]()

Sources: [sellbird/signals.py:1-14](), [sellbird/fit.py:1-](), [sellbird/register.py:1-7](), [sellbird/export.py:1-7]()

## Signal model and catalog

A signal is a named fact Sellbird knows how to collect. The catalog entries carry a `code`, user-facing `label` and `description`, `category`, `value_type`, `collector`, `cost_note`, and `confidence_floor`. Catalog categories are `discovery`, `profile`, `people`, and `verification`; value types are `num`, `text`, and `bool`. [sellbird/signals.py:17-20]()

Sellbird stores findings as observation rows, rather than adding a database column for each signal. The design rationale in `signals.py` is that this allows adding signals without a schema migration and keeps observation history, confidence, and provenance alongside each fact. [sellbird/signals.py:12-14]()

The shown catalog entries include:

| Signal | Category / type | Collector | Meaning and cost |
|---|---|---|---|
| `SERP_RANK` | `discovery` / `num` | `discover` | Organic search position for a service-and-city query; the query is stored with the rank. The catalog lists a paid SERP API cost estimate. [sellbird/signals.py:21-39]() |
| `IN_LOCAL_PACK` | `discovery` / `num` | `discover` | Local-pack position; the catalog describes values 1–3 and says the value excludes ads. [sellbird/signals.py:41-54]() |
| `MAPS_RANK` | `discovery` / `num` | `discover` | Google Maps position for a query; the catalog lists a paid Maps-search cost estimate. [sellbird/signals.py:56-69]() |
| `FOUND_IN_SERP` | `discovery` / `text` | `discover` | Records that the business appeared in a target-market search. [sellbird/signals.py:71-79]() |
| `NO_WEBSITE`, `UNCLAIMED_LISTING` | `discovery` / `bool` | `discover` | Listing-derived facts about website presence and whether the listing is claimed. [sellbird/signals.py:81-108]() |
| `REVIEW_RATING`, `REVIEW_COUNT` | `discovery` / `num` | `discover` | Listing-derived review rating and count. [sellbird/signals.py:110-135]() |
| `INCUMBENT_AGENCY` | `profile` / `text` | `profile` | Explicit agency credit, such as a website footer attribution; catalog confidence floor is `0.75`. [sellbird/signals.py:137-153]() |
| `RUNNING_GOOGLE_ADS`, `RUNNING_META_ADS` | `profile` / `bool` | `profile` | Website indicators for paid search and paid social activity. [sellbird/signals.py:155-167]() |

The catalog describes discovery signals as search or listing findings and profile signals as facts extracted from site HTML. The specific catalog entries shown identify their collectors and cost notes; they do not by themselves describe every runtime detail of those collectors. [sellbird/signals.py:17-20]()[sellbird/signals.py:21-167]()

Sources: [sellbird/signals.py:12-20](), [sellbird/signals.py:21-167]()

## Confirmation gate and signal lifecycle

Sellbird proposes signals but does not collect them merely because they exist in the catalog. The signal module states that users confirm, edit, or reject signals in the dashboard, and that only confirmed signals are collected. [sellbird/signals.py:1-10]()

The dashboard contract tests exercise `GET /api/signals` and `POST /api/signals/status`. A fresh signal listing reports every catalog signal as `proposed` and none as `confirmed`; the status endpoint supports setting one or more codes to `confirmed` or `rejected`. Tests also verify that an unknown code is returned in `unknown`, invalid statuses and empty code lists return HTTP 400, and a status update can seed the catalog vocabulary even if the catalog has not yet been loaded. [tests/test_dashboard_signals.py:36-105]()

The tests verify that loading `/api/signals` reseeds the catalog so upgrades can add signals, without overriding a user’s existing rejection. They also check that signals are grouped in the order `discovery`, `profile`, `people`, `verification`, with explanatory blurbs and per-signal descriptions and cost notes. [tests/test_dashboard_signals.py:47-55]()[tests/test_dashboard_signals.py:72-82]()

**Signal confirmation: dashboard names mapped to code entities**

```mermaid
flowchart LR
    Human["Human reviews signals"] --> GetSignals["GET /api/signals"]
    GetSignals --> Catalog["SIGNAL_CATALOG"]
    GetSignals --> Proposed["proposed status"]
    Human --> SetStatus["POST /api/signals/status"]
    SetStatus --> Status["confirmed or rejected"]
    Status --> ConfirmedCodes["confirmed signal codes"]
    ConfirmedCodes --> Collector["signal collector"]
    Collector --> Observation["observation row"]
```

Sources: [sellbird/signals.py:1-14](), [sellbird/signals.py:17-20](), [tests/test_dashboard_signals.py:36-105]()

**Natural-language signal lifecycle mapped to code entities**

```mermaid
flowchart TD
    Catalog["SIGNAL_CATALOG"] --> Category["discovery / profile / people / verification"]
    Category --> Confirmation["GET /api/signals"]
    Confirmation --> Decision["POST /api/signals/status"]
    Decision -->|"confirmed"| Collection["collector selected by catalog entry"]
    Decision -->|"rejected"| NoCollection["not selected for collection"]
    Collection --> Finding["observation"]
    Finding --> Cohort["POST /api/cohort"]
    Cohort --> Companies["matching companies"]
```

Sources: [sellbird/signals.py:1-14](), [sellbird/signals.py:17-20](), [tests/test_dashboard_signals.py:36-105](), [tests/test_dashboard_signals.py:107-149]()

## Startup, accelerator, and funding signals

### YC-backed startups

The YC startup tests describe a discovery and profiling flow that avoids scraping Y Combinator’s site or harvesting contact details from it. The tests instead cover finding sites through a `yc` discovery preset and detecting a company’s self-reported YC backing on its own site. [tests/test_yc_startups.py:1-8]()

The tests identify `YC_BACKED` as a boolean `profile` signal with a cost note containing “free.” They verify that `yc_backed` recognizes self-reported text and batch labels, and rejects unrelated mentions such as Hacker News links, Startup School references, or a company saying it sells to YC companies. [tests/test_yc_startups.py:33-70]()

The profile test confirms the signal before running `ProfileCollector.profile_company`; it expects a detected YC company to produce `value_num == 1` and a batch such as `W24` in `value_text`, and an inspected non-YC company to produce `value_num == 0`. [tests/test_yc_startups.py:72-95]()

The `yc` discovery preset tests verify that `build_queries` creates search queries using the configured industries, omits a location unless cities are explicitly supplied, and excludes `ycombinator.com` from results. They also verify that `preset_problem` reports an issue for providers such as `osm` and `dataforseo_listings`, but not for `serper`, `tinyfish`, or `dataforseo_serp`. [tests/test_yc_startups.py:97-125]()

The tests additionally classify startup directories and press sites—including `ycombinator.com`, `crunchbase.com`, `wellfound.com`, and `techcrunch.com`—as junk prospect domains. [tests/test_yc_startups.py:128-135]()

Sources: [tests/test_yc_startups.py:1-8](), [tests/test_yc_startups.py:33-70](), [tests/test_yc_startups.py:72-95](), [tests/test_yc_startups.py:97-135]()

### Other accelerators and funding

The accelerator and funding tests describe a similar self-reported-evidence rule: evidence comes from a company’s own site or a search hit’s own page, not accelerator directories or funding databases. The tests define `ACCELERATOR` as recording a program and cohort when stated, and `FUNDING_ROUND` as recording round, amount, and date. [tests/test_accelerators_funding.py:1-9]()

The tested `accelerators` detector recognizes examples of company-reported accelerator backing and cohort information, including Techstars, Antler, Entrepreneur First, 500 Global, and AI Grant. Its tests also reject ambiguous mentions—for example, being a customer, working with an accelerator, a founder being a mentor, or a generic use of “pioneer.” [tests/test_accelerators_funding.py:38-98]()

Additional tests exercise logo and page-context handling, including a “Backed by” logo wall, investor logos, customer headings, and a timeline entry. They verify that the YC detector remains distinct from the other accelerator detector. [tests/test_accelerators_funding.py:100-143]()

The `funding_round` tests are intended to capture funding announcements with round, amount, and date information; the shown examples include a Series A, a dated seed round, a Series B, and a pre-seed round. [tests/test_accelerators_funding.py:146-153]()

Sources: [tests/test_accelerators_funding.py:1-9](), [tests/test_accelerators_funding.py:38-98](), [tests/test_accelerators_funding.py:100-153]()

### ATS hiring signals

The ATS tests describe detecting a company’s job-board provider from links or embeds on the company’s own site, then reading the corresponding public feed. Providers covered include Greenhouse, Lever (including EU), Ashby, and Workable. The tests state that roles are recorded when they match `icp.hiring_signals` or `icp.titles`. [tests/test_ats_hiring.py:1-7]()

`detect_board` is tested against board links, embed URLs, and feed-related snippets. The tests also cover negative cases where a vendor mention is not a company board, a board link has no account token, or a link is merely a single job shortlink. [tests/test_ats_hiring.py:85-119]()

The tests verify that a company’s own board is chosen over a customer’s board, and specify expected public feed URL shapes for Greenhouse, Lever, EU Lever, and Ashby. [tests/test_ats_hiring.py:122-134]()

Sources: [tests/test_ats_hiring.py:1-7](), [tests/test_ats_hiring.py:85-134]()

**Startup and hiring detection: natural-language concepts mapped to code entities**

```mermaid
flowchart LR
    Search["yc discovery preset"] --> BuildQueries["build_queries"]
    BuildQueries --> CompanySite["company site"]
    CompanySite --> ProfileCollector["ProfileCollector"]
    ProfileCollector --> YCDetector["yc_backed"]
    YCDetector --> YCObservation["YC_BACKED observation"]

    CompanySite --> DetectBoard["detect_board"]
    DetectBoard --> Board["Board"]
    Board --> FeedURL["feed_url"]
    FeedURL --> ReadBoard["read_board"]
    ReadBoard --> MatchingRoles["matching_roles"]
    MatchingRoles --> HiringObservation["HIRING_ROLE observation"]
```

Sources: [tests/test_yc_startups.py:97-125](), [tests/test_yc_startups.py:72-95](), [tests/test_ats_hiring.py:18-29](), [tests/test_ats_hiring.py:85-134]()

## Company fit scoring

`company_fit` returns a score and an ordered list of reasons. The tests establish that a do-not-contact match forces a score of zero with reason `on the do-not-contact list`. They also demonstrate that an off-ICP sector and a non-target title score less than matching sector and title evidence. [tests/test_fit.py:5-15]()[tests/test_fit.py:36-46]()

The tests provide concrete score examples:

| Evidence or condition | Demonstrated effect |
|---|---|
| Matching sector | A test with a matching sector, target decision-maker, verified email, and matching hiring role reaches 100. Its reasons are `sector: forging company`, `decision maker: Managing Director`, `verified email`, and `hiring: forklift operator`. [tests/test_fit.py:26-34]() |
| Off-ICP sector and non-target title | The tested company receives `15 + 12` points and reasons include `named contact (not a target title)` and `risky email`. [tests/test_fit.py:41-46]() |
| General inbox and contact form only | The tested case scores `20 + 5 + 5`, with reasons for general inbox and contact form. [tests/test_fit.py:48-54]() |
| No usable contact | A lost or opted-out contact does not count as a reachable person; the tests expect a score of 20 and `no way to reach yet`. [tests/test_fit.py:57-60]()[tests/test_fit.py:87-90]() |
| Decision-maker title observation | A `DECISION_MAKER_TITLE` observation contributes a reason identifying the title; the example scores `20 + 30`. [tests/test_fit.py:70-75]() |
| Careers page without a matching active role | The tests expect a weak signal and a reason `careers page, no matching role`. [tests/test_fit.py:62-68]() |
| Closed role | A later `HIRING_ROLE` observation with `value_num == 0` causes the tested role evidence to stop counting as a matching role. [tests/test_fit.py:78-85]() |
| Contact on DNC list | The tested contact does not count as reachable when its email matches the DNC list. [tests/test_fit.py:92-95]() |

These examples document tested outcomes rather than a complete scoring specification: the implementation body of `sellbird/fit.py` was not included in the supplied file contents. [tests/test_fit.py:1-95]()

Sources: [tests/test_fit.py:1-95]()

## Cohort filtering

The dashboard tests describe a cohort as a query over observations, not a static company list. `POST /api/cohort` accepts `require` and `exclude` signal-code lists; the tests show that requiring multiple signals returns companies having both, while excluding a signal removes otherwise matching companies. [tests/test_dashboard_signals.py:1-5]()[tests/test_dashboard_signals.py:107-149]()

In the test fixture, Alpha Roofing has `INCUMBENT_AGENCY` and `RUNNING_GOOGLE_ADS`, Beta Roofing has only `INCUMBENT_AGENCY`, and Gamma Roofing has `RUNNING_GOOGLE_ADS` plus `NO_ONLINE_BOOKING`. Requiring agency and Google Ads returns Alpha; requiring Google Ads returns Alpha and Gamma; requiring Google Ads while excluding `NO_ONLINE_BOOKING` returns Alpha only. [tests/test_dashboard_signals.py:110-149]()

The tests also cover pagination with `limit` and `offset`: after seeding 120 companies with `RUNNING_GOOGLE_ADS`, they request offsets 0, 50, and 100 with a limit of 50. The supplied excerpt ends before the assertions for those pages, so it establishes the pagination requests but not their full expected response checks. [tests/test_dashboard_signals.py:151-175]()

**Cohort query mapped to storage and dashboard entities**

```mermaid
flowchart LR
    Catalog["SIGNAL_CATALOG"] --> Seed["seed_signal_catalog"]
    Seed --> StateManager["StateManager"]
    StateManager --> Observations["observations"]
    Observations --> CohortRequest["POST /api/cohort"]
    CohortRequest --> Require["require signal codes"]
    CohortRequest --> Exclude["exclude signal codes"]
    Require --> Intersection["set intersection"]
    Exclude --> Filter["remove excluded matches"]
    Filter --> CompanyResults["companies and size"]
```

Sources: [sellbird/signals.py:1-14](), [tests/test_dashboard_signals.py:107-149]()

## Company register, fit ordering, and CSV

The company register is a read-time view intended to retain every discovered company, including companies without contacts. It includes where a company came from, why it fits, what happened next, and—when no outreach occurred—why not. [sellbird/register.py:1-7]()

`build_register` queries companies, prospects, outbox rows, and selected observations (`DECISION_MAKER_TITLE`, `CONTACT_FORM_URL`, and `HIRING_ROLE`), then groups related records by company. It obtains the do-not-contact list and the `send_to_risky` setting before calculating company rows. [sellbird/register.py:101-128]()

`company_status` checks DNC exclusions before determining outreach status. The tested statuses include `Excluded`, `Opted out`, `Emailed`, `Replied`, `Approved`, `Draft waiting`, `Queued`, `Ready`, `Not contacted`, and `Not processed yet`; the reason explains known blockers such as risky or invalid email, missing named contact, or drafts stopped before sending. [sellbird/register.py:40-98]()[tests/test_register.py:19-53]()

The tests verify that register rows are ordered best-fit first and that the row’s explanation can include discovery source and sector. The register CSV columns include company, website, sector, area, fit, selection reason, status, contact details, hiring, source, and first-found time. [sellbird/register.py:18-22]()[tests/test_register.py:94-112]()

The dashboard test for `GET /api/export/companies.csv` verifies a `company-register.csv` download, a header beginning `company,website,sector,area,fit,why_selected,status`, and inclusion of companies that have not yet been processed. A separate dashboard test verifies that `/api/companies` returns fit and reasons, with an example showing fit 100 and DNC exclusion with fit 0. [tests/test_dashboard_companies.py:64-90]()

Sources: [sellbird/register.py:1-7](), [sellbird/register.py:18-22](), [sellbird/register.py:40-128](), [tests/test_register.py:19-53](), [tests/test_register.py:94-112](), [tests/test_dashboard_companies.py:64-90]()

## Prospect CSV export

`collect_prospects` builds an export view from prospect rows. Unless `include_all` is enabled, the default filters exclude opted-out prospects, require a non-empty email with an allowed email status, and optionally apply a minimum score or prospect-status filter. The default email statuses are `verified` and `risky`. [sellbird/export.py:26-42]()[sellbird/export.py:47-70]()

Outreach exports also filter out prospects matching `compliance.do_not_contact`. When no config is supplied, `_do_not_contact` loads the configured list; if the configuration cannot be read, it raises a `ConfigError` rather than silently producing an export that may reintroduce excluded contacts. [sellbird/export.py:77-82]()[sellbird/export.py:105-118]()

`CSV_COLUMNS` defines the export order: `email`, names, company, title, website, LinkedIn URL, industry, personalization, email status, score, seniority, source, status, and creation time. `to_csv` writes a header and rows using `csv.DictWriter`. `export_prospects_csv` calls `collect_prospects`, serializes the rows, and optionally writes the CSV to a path. [sellbird/export.py:18-24]()[sellbird/export.py:121-127]()[sellbird/export.py:130-156]()

This prospect export is distinct from the company-register download: the former is contact-oriented and sequencer-friendly; the latter is one row per company and includes fit, status, and selection explanations. [sellbird/export.py:1-6]()[sellbird/register.py:1-7]()

**CSV export flow mapped to code entities**

```mermaid
flowchart LR
    ExportProspectsCSV["export_prospects_csv"] --> CollectProspects["collect_prospects"]
    CollectProspects --> ProspectRows["prospects table"]
    CollectProspects --> EmailFilter["verified / risky by default"]
    CollectProspects --> ScoreFilter["min_score"]
    CollectProspects --> StatusFilter["statuses"]
    CollectProspects --> OptOutFilter["opted_out excluded"]
    CollectProspects --> DNCMatch["do_not_contact_match"]
    DNCMatch --> ExportRows["export-ready dicts"]
    ExportRows --> ToCSV["to_csv"]
    ToCSV --> CSVColumns["CSV_COLUMNS"]
    CSVColumns --> CSVText["CSV text or out_path"]
```

Sources: [sellbird/export.py:18-42](), [sellbird/export.py:47-102](), [sellbird/export.py:105-156]()

## Operational boundaries

Signal confirmation is an intentional collection and spend gate: the catalog documents collection costs, and the signal module says only confirmed signals are collected. Cohorts then express chosen combinations of those observations as a query. [sellbird/signals.py:1-10]()[sellbird/signals.py:17-20]()[tests/test_dashboard_signals.py:133-149]()

The supplied tests support conclusions about the expected contracts for dashboard endpoints and detector behavior, but they do not include the full implementation bodies for the dashboard handlers, collectors, or `company_fit`. For implementation-level details beyond those contracts, consult the corresponding source modules. [tests/test_dashboard_signals.py:36-105]()[tests/test_yc_startups.py:72-125]()[tests/test_ats_hiring.py:85-134]()[tests/test_fit.py:1-95]()

Sources: [sellbird/signals.py:1-20](), [tests/test_dashboard_signals.py:36-105](), [tests/test_dashboard_signals.py:133-149](), [tests/test_yc_startups.py:72-125](), [tests/test_ats_hiring.py:85-134](), [tests/test_fit.py:1-95]()

---

# Page: Email Discovery and Verification

# Email Discovery and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sellbird/integrations/email_finder.py](sellbird/integrations/email_finder.py)
- [tests/test_email_evidence.py](tests/test_email_evidence.py)
- [tests/test_email_finder.py](tests/test_email_finder.py)
- [tests/test_scout_do_not_contact.py](tests/test_scout_do_not_contact.py)
- [tests/test_verifier_key_logging.py](tests/test_verifier_key_logging.py)

</details>



## Purpose and Scope
This page details the email discovery and verification subsystem (`sellbird/integrations/email_finder.py`), which implements a pattern-first, verify-once prospecting strategy [sellbird/integrations/email_finder.py:1-20](). Because raw SMTP brute-forcing is unreliable against modern B2B hosting providers (such as Google Workspace and Microsoft 365, which tarpit probers or accept all recipients and bounce later), Sellbird derives a single high-confidence email pattern per domain, verifies that single candidate via integrated verification services (Reoon, ZeroBounce, Hunter), and flags catch-all domains as risky rather than falsely marking them valid.

---

## 1. Pipeline Architecture and Data Flow

The email discovery pipeline bypasses exhaustive name permutations by executing a structured sequence: domain classification via MX records, pattern derivation (using cache, Hunter API, or site evidence), and a single-candidate verification step [sellbird/integrations/email_finder.py:1-20]().

```mermaid
graph TD
    Start["StartLookup"] --> CleanDomain["_clean_domain"]
    CleanDomain --> GetMX["get_mx_host"]
    GetMX --> ClassifyMX["classify_mx"]
    ClassifyMX --> DerivePattern["derive_pattern"]
    DerivePattern --> BuildCandidate["build_email"]
    BuildCandidate --> VerifyCandidate["_verify_candidate"]
    VerifyCandidate --> StatusMap["_status_from_verdict"]
    StatusMap --> Result["EmailResult"]

    style Start fill:none
    style Result fill:none
```
*Figure 1: Natural Language Space to Code Entity Space mapping the `find_email` data flow across functions in `sellbird/integrations/email_finder.py`.*

Sources: `sellbird/integrations/email_finder.py:134-186`, `tests/test_email_finder.py:130-198`

---

## 2. Pattern Derivation and Evidence Logic

Rather than trying every possible address variation for every person, Sellbird maps domains to standardized email format templates defined in `PATTERN_BUILDERS` [sellbird/integrations/email_finder.py:44-55](). 

### Key Functions & Data Structures
* `build_email(pattern, first, last, domain)`: Renders a named pattern template (`{f}.{l}`, `{fi}{l}`, etc.) into a concrete email address after cleaning name parts [sellbird/integrations/email_finder.py:105-120]().
* `generate_patterns(first_name, last_name, domain)`: Produces a deduplicated list of candidate addresses ordered by real-world statistical prevalence [sellbird/integrations/email_finder.py:122-130]().
* `infer_pattern_from_email(email, first, last)`: Reverses a known email address to determine which format pattern generated it [sellbird/integrations/email_finder.py:173-186]().
* `site_email_evidence(emails, people, domain)`: Evaluates published site addresses, filtering out role/junk accounts (`info@`, `support@`) to extract structural formatting clues without risking collisions between people with identical surnames [tests/test_email_evidence.py:30-58]().

```mermaid
graph TD
    InputEmails["site_email_evidence"] --> FilterRole["FilterRoleOrJunkAddresses"]
    FilterRole --> MatchPerson["MatchNamedPeople"]
    MatchPerson --> ScoreEvidence["CalculateConfidence"]
    ScoreEvidence --> DerivePatternFn["derive_pattern"]

    style InputEmails fill:none
    style DerivePatternFn fill:none
```
*Figure 2: Natural Language Space to Code Entity Space mapping site-scraped address analysis via `sellbird/integrations/email_finder.py` and `tests/test_email_evidence.py`.*

Sources: `sellbird/integrations/email_finder.py:44-67`, `tests/test_email_evidence.py:11-58`

---

## 3. Verifier Integrations and Deliverability Statuses

Once a single candidate address is derived, it is routed to a verification provider selected by the domain's MX host type [sellbird/integrations/email_finder.py:8-16](). 

### MX Classification and Gateways
* `classify_mx(mx_host)`: Categorizes MX records into `google`, `microsoft`, `gateway`, or `other` [sellbird/integrations/email_finder.py:134-147]().
* `get_mx_host(domain)`: Queries and caches the primary MX record for a given domain using `dns.resolver` [sellbird/integrations/email_finder.py:149-169]().

### Verifiers and Security
Supported third-party verifier integrations include Reoon, ZeroBounce, and Hunter. To protect sensitive credentials from appearing in process logs, `httpx` and `httpcore` loggers are clamped to `WARNING` level or higher, and API keys are passed securely (e.g., Hunter utilizes the `X-API-KEY` header rather than exposing secrets in query parameters) [tests/test_verifier_key_logging.py:1-77]().

### Deliverability Statuses (`EmailResult`)
The `EmailResult` dataclass summarizes verification outcomes into four explicit statuses via `_status_from_verdict` [sellbird/integrations/email_finder.py:74-90, tests/test_email_finder.py:83-90]():
* `verified`: Confirmed deliverable mailbox (`sendable = True`) [sellbird/integrations/email_finder.py:82-89]().
* `risky`: Triggered when domains exhibit catch-all behavior; treats catch-all verdicts as unverified by default to protect sender reputation [sellbird/integrations/email_finder.py:15-16]().
* `guess`: Unverified pattern projection used when verification is disabled or skipped.
* `invalid`: Malformed, missing MX, or rejected by verification providers.

Sources: `sellbird/integrations/email_finder.py:74-169`, `tests/test_verifier_key_logging.py:45-77`

---

## 4. Compliance Integration and Do-Not-Contact Gates

Before the scout agent expends verification credits or triggers mailbox lookups, prospect domains are validated against compliance blacklists [tests/test_scout_do_not_contact.py:1-8](). 

The Scout agent evaluates `compliance.do_not_contact` configurations prior to discovery and backfill operations [tests/test_scout_do_not_contact.py:46-63](). If a company domain matches a suppression rule, it is marked as checked and dropped immediately, preventing unnecessary API calls and preserving verifier credits [tests/test_scout_do_not_contact.py:74-129]().

Sources: `tests/test_scout_do_not_contact.py:1-145`

---

# Page: Writer Agent

# Writer Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/writer.md](prompts/writer.md)
- [sellbird/agents/writer.py](sellbird/agents/writer.py)
- [sellbird/email_style.py](sellbird/email_style.py)
- [sellbird/offer.py](sellbird/offer.py)
- [sellbird/web/app.css](sellbird/web/app.css)
- [tests/fake_codex.py](tests/fake_codex.py)
- [tests/test_company_inbox.py](tests/test_company_inbox.py)
- [tests/test_humanize.py](tests/test_humanize.py)
- [tests/test_writer_email_rules.py](tests/test_writer_email_rules.py)
- [tests/test_writer_retry.py](tests/test_writer_retry.py)

</details>



## Purpose and Scope
The Writer Agent (`sellbird.agents.writer`) is responsible for drafting personalized cold email sequences for qualified prospects. Unlike traditional bulk mailers that use generic token-swap templates, Sellbird's Writer generates customized first emails per prospect using grounded facts (such as company descriptions, tech stacks, detection of open job postings, and buying signals). Follow-up steps (steps 2 and 3) remain campaign-level by design. Every generated draft undergoes deterministic code-level style validation, optional AI humanization, and pre-send gating.

Sources: [`sellbird/agents/writer.py:1-10`](), [`prompts/writer.md:1-83`]()

---

## Draft Generation: Native vs. Legacy Mode
The writer operates under two distinct sending and generation modes depending on the configured mail provider:

- **Native Mode**: Triggered when using native mail providers (`NATIVE_PROVIDERS` such as Gmail or direct SMTP). Email 1 is written *per prospect* using specific local facts. Because this requires more targeted LLM processing, native batches are kept small via `NATIVE_BATCH_CAP = 8` to avoid rate limits and ensure deep personalization.
- **Legacy Mode**: Used for broader sequences or integrated bulk drivers (e.g., Instantly), utilizing a larger batch cap `LEGACY_BATCH_CAP = 50`.

```mermaid
graph TD
    subgraph "Natural Language Space: Draft Generation Flow"
      A["Prospect Queue"] --> B{"Is Native Provider?"}
      B -- "Yes (Gmail / SMTP)" --> C["Native Batch (Max 8)"]
      B -- "No (Legacy / Instantly)" --> D["Legacy Batch (Max 50)"]
      C --> E["Extract Grounded Facts (Site, Signals, Stack)"]
      D --> F["Generate Campaign Sequence"]
      E --> G["Writer Agent: _write_personal_email()"]
      F --> H["Writer Agent: _write_sequence()"]
      G --> I["Code Entity: style_problems() & StateManager"]
      H --> I
    end
```
*Sources: [`sellbird/agents/writer.py:3-9`](), [`sellbird/agents/writer.py:24-27`](), [`sellbird/agents/writer.py:84-87`]()*

---

## Prompts, Operator Rules, and Context Construction
The Writer constructs LLM prompts by combining core prompt templates (`prompts/writer.md`), active product knowledge (`offer_block`), and optional operator-defined rules (`operator_rules_block`).

### Prompt Assembly Components
1. **Persona & Product Base**: Loaded from configuration (`persona_company`, `product_name`, `product_description`, `product_benefits`) [prompts/writer.md:1-7].
2. **Signal Sections**: The writer detects which markdown sections of the signal playbook match a prospect's facts using keyword matching across `_SIGNAL_SECTIONS` (e.g., hiring, tech stack, funding, new-domain, search-rank) [`sellbird/agents/writer.py:48-55`].
3. **Operator Rules (`email_rules`)**: If the operator defines custom email rules in markdown, `operator_rules_block` injects trusted text that overrides default length and structure constraints while preserving the fundamental FACTS rule (never inventing prospect data) [`sellbird/agents/writer.py:111-127`].
4. **Offer Integration (`offer_block`)**: Appends `product.offer.entry` as a specific free, useful next step (audit, mockup, sample report) rather than a generic demo or discount [`sellbird/agents/writer.py:130-141`].

Sources: [`sellbird/agents/writer.py:48-70`](), [`sellbird/agents/writer.py:111-141`](), [`prompts/writer.md:1-83`]()

---

## Style Rules and Code-Level Enforcement
Even when LLM prompts enforce brevity and tone, models frequently introduce AI "tells" or formatting. Sellbird enforces deterministic style rules in code via `sellbird.email_style` (`style_problems`), ensuring violations trigger automatic rewrites or review holds [`sellbird/email_style.py:1-7`].

### Sequence Step Word Caps
Strict length ceilings limit token sprawl and prevent low reply rates:
- **Email 1**: `FIRST_EMAIL_MAX_WORDS = 60` (aim for 30–50 words) [`sellbird/email_style.py:27`].
- **Email 2**: `FOLLOW_UP_MAX_WORDS = 50` (aim for 20–40 words) [`sellbird/email_style.py:28`].
- **Email 3 (Break-up)**: `BREAKUP_MAX_WORDS = 30` (aim for 10–20 words) [`sellbird/email_style.py:29`].

### AI Tells and Prohibited Patterns
The `style_problems` function checks subject lines and bodies against a comprehensive tuple of `AI_TELLS` (phrases like *"hope this finds you"*, *"reaching out"*, *"game-changer"*, *"seamless"*, *"synergy"*), checks for forbidden dashes between words, markdown lists, bullet points, exclamation marks, and self-referential openings [`sellbird/email_style.py:52-83`]. Minor whitespace or typographic discrepancies are automatically straightened via `tidy()` [`sellbird/email_style.py:98-104`].

Sources: [`sellbird/email_style.py:1-160`]()

---

## Humanizer Pass
When enabled via configuration (`writer.humanizer = True`), the Humanizer (`sellbird.humanize`) executes an additional rewrite pass over generated drafts to eliminate remaining AI patterns [`sellbird/humanize.py:1-6`]. 

```mermaid
graph TD
    subgraph "Natural Language Space: Humanizer Flow"
      J["Draft Generated"] --> K{"Humanizer Enabled?"}
      K -- "No" --> L["Return Original Draft"]
      K -- "Yes" --> M["Invoke Brain.think_json() with humanizer SKILL.md"]
      M --> N["Evaluate Rewrite Safety Checks"]
      N --> O{"Passed Safety Checks? <br/> (Length, Merge Vars, No Meta-text)"}
      O -- "Yes" --> P["Use Humanized Rewrite"]
      O -- "No" --> L
    end
```
*Sources: [`sellbird/humanize.py:1-145`](), [`tests/test_humanize.py:1-145`]*

Safety validations guarantee that bad rewrites are discarded:
- Rejects rewrites that drop required merge variables (`{{first_name}}`, `{{company}}`).
- Rejects rewrites introducing forbidden characters (em/en dashes).
- Rejects rewrites exceeding the original draft's word count.
- Rejects meta-text responses (e.g., *"As an AI, I rewrote it..."*).

Sources: [`tests/test_humanize.py:59-70`](), [`tests/test_humanize.py:140-144`]()

---

## Retries, Fault Tolerance, and Failure States
To prevent infinite loops when the model fails to produce a valid sequence, the Writer tracks generation attempts per prospect.

```mermaid
graph TD
    subgraph "Code Entity Space: Retry and Error Handling State Machine"
      Q["Prospect State: new"] --> R["Writer.run() invoked"]
      R --> S{"Brain.think_json() Success?"}
      S -- "Provider Outage / Empty Reply" --> T["Do Not Count Attempt <br/> (Retries Preserved)"]
      S -- "Unparseable / Invalid Output" --> U["Increment Attempt Count"]
      U --> V{"Attempts < MAX_WRITE_ATTEMPTS (3)?"}
      V -- "Yes" --> Q
      V -- "No" --> W["Move Prospect Status to write_failed"]
      W --> X["Heartbeat Skips Prospect & Proceeds to Scout"]
    end
```
*Sources: [`sellbird/agents/writer.py:37-41`](), [`tests/test_writer_retry.py:68-129`]*

- **Provider Outages vs. Bad Drafts**: If a provider outage occurs (rate limits, network timeout, empty response), `last_reply_empty` is set to `True`, and the attempt count is *not* incremented [`tests/test_writer_retry.py:119-129`].
- **Maximum Attempts**: If an LLM successfully responds multiple times with invalid/unparseable JSON (`MAX_WRITE_ATTEMPTS = 3`), the prospect's status is transitioned to `write_failed`, allowing the heartbeat pipeline to continue processing other actions without getting blocked [`sellbird/agents/writer.py:37-40`]. These can later be reset for retry using `StateManager.retry_write_failed()` [`tests/test_writer_retry.py:150-159`].

Sources: [`sellbird/agents/writer.py:37-41`](), [`tests/test_writer_retry.py:1-200`]()

---

## Require Tip and Company Inboxes
Prospects lacking sufficient personalization material or a buildable tip under strict `require_tip` policies are parked in `NO_TIP_STATUS = "no_tip"` until enriched with actionable insights [`sellbird/agents/writer.py:32-33`]. For company inboxes where named individuals are absent, the writer addresses the team directly (e.g., `"Hi there, Acme Roofing"`), adapting the greeting shape accordingly [`tests/test_company_inbox.py:22-37`].

Sources: [`sellbird/agents/writer.py:32-33`](), [`tests/test_company_inbox.py:22-37`]()

---

# Page: Sender Agent and Outbox

# Sender Agent and Outbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sellbird/agents/sender.py](sellbird/agents/sender.py)
- [sellbird/state.py](sellbird/state.py)
- [tests/test_followup_spacing.py](tests/test_followup_spacing.py)
- [tests/test_outbox_native.py](tests/test_outbox_native.py)
- [tests/test_send_window.py](tests/test_send_window.py)
- [tests/test_sending_mode.py](tests/test_sending_mode.py)
- [tests/test_suppressions.py](tests/test_suppressions.py)

</details>



## Purpose and Scope
The Sender Agent is responsible for deploying email campaigns either natively through configured mail providers (Gmail, SMTP, Microsoft 365) or via third-party integrations like Instantly. Operating within Sellbird's local-first architecture, the Sender manages the outbox approval ladder, ensures compliance with daily sending caps and custom send windows, respects recipient-specific time zones, and handles kill switches and pre-send safety gates.

Sources: `[sellbird/agents/sender.py:1-42]()`, `[tests/test_outbox_native.py:1-22]()`

---

## 1. Outbox Lifecycle and Approval Ladder

The outbox pipeline transitions messages through a strict state machine. When a campaign is staged, merge variables are rendered per prospect, creating one outbox row per `(prospect, step)` pair with a scheduled `send_at` timestamp.

```mermaid
graph TD
    subgraph "Staging"
        A["CampaignDraft"] --> B["_run_native()"]
        B --> C["OutboxRow (pending_review or approved)"]
    end
    subgraph "Approval Ladder"
        C --> D{"Requires Approval?"}
        D -- "Yes (Copilot)" --> E["Status: pending_review"]
        D -- "No (Autopilot)" --> F["Status: approved"]
        E -->|Operator Action| G["state.approve_outbox()"]
        G --> F
    end
    subgraph "Execution"
        F --> H["_drain_due()"]
        H --> I["provider.send_email()"]
    end
    
    style A fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: The Outbox approval ladder and staging-to-drain flow linking natural language concepts to `_run_native()` and `_drain_due()` functions.*

Depending on whether `channels.email.require_approval` is configured, items are placed into `pending_review` (requiring manual confirmation in the dashboard desk) or `approved` (ready for autopilot execution).

Sources: `[sellbird/agents/sender.py:1-12]()`, `[sellbird/state.py:35-50](), `[tests/test_outbox_native.py:181-204]()`

---

## 2. Draining, Caps, and Send Windows

The heartbeat loop periodically invokes the Sender's draining mechanism (`_drain_due()`) to process due approved items. To prevent rate-limiting and domain reputation burns, volume is regulated by several constraints:

- **Per-Cycle Caps**: `MAX_SENDS_PER_CYCLE` (default: 8) limits how many emails are drained in a single heartbeat tick.
- **Daily Caps**: Enforced via `cold_daily_cap(config)` checking global and per-inbox thresholds.
- **Jittered Pacing**: `SEND_JITTER_SECONDS` introduces randomized delays (4 to 15 seconds) between consecutive transmissions.
- **Send Windows**: Evaluates whether the recipient is currently within acceptable office hours (e.g., 08:00 to 17:00 on weekdays), accounting for the recipient's local time zone (`recipient_zone`).

```mermaid
graph TD
    subgraph "Drain Loop"
        A["_drain_due()"] --> B["Fetch Due Approved Items"]
        B --> C{"Check Kill Switch & Suppressions"}
        C -- "Passed" --> D["recipient_zone(state, prospect, config)"]
        D --> E{"in_window(zone)"}
        E -- "Outside Window" --> F["Reschedule for Next Window"]
        E -- "Inside Window" --> G["pre_send_check()"]
        G -- "Passed" --> H["provider.send_email() with SEND_JITTER_SECONDS"]
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Send window verification and pacing logic mapped to `_drain_due()`, `recipient_zone()`, and `in_window()` methods.*

Sources: `[sellbird/agents/sender.py:50-65](), `[sellbird/send_window.py:31-34]()`, `[tests/test_send_window.py:31-36]()`

---

## 3. Kill Switch, Suppressions, and Pre-send Gates

Before any message is transmitted, the Sender evaluates multiple safety gates to prevent policy violations, compliance failures, or accidental double-mailing.

| Check Gate | Mechanism | Function / Symbol |
| :--- | :--- | :--- |
| **Kill Switch** | Halts all outbound transmission if activated. | `KILL_SWITCH_KEY` / `sending_paused` |
| **Suppressions** | Checks addresses and domains against global do-not-contact lists. | `state.is_suppressed()` |
| **Pre-send Check** | Validates email confidence (`verified` vs `risky`), checks for banned phrases, excessive links, or raw HTML elements. | `pre_send_check()` |
| **Colleague Replies** | Cancels sequence emails if another team member at the same company has already replied. | `_company_answered()` |
| **Sequence Spacing** | Ensures follow-up emails respect minimum gaps (`MIN_FOLLOW_UP_GAP`) from preceding messages. | `tests/test_followup_spacing.py` |

If Precleared verification returns indeterminate results or encounters transient timeouts, items are moved back using prefixes such as `RECHECK_PREFIX` or `UNKNOWN_HOLD_PREFIX` rather than failing outright.

Sources: `[sellbird/agents/sender.py:66-83](), `[sellbird/state.py:101-127](), `[tests/test_suppressions.py:74-92]()`

---

## 4. State Database and Concurrency

Sellbird manages all state locally via SQLite operating in **WAL (Write-Ahead Logging)** mode. This architecture enables concurrent read access by the web dashboard while the background heartbeat thread writes outbox state transitions.

```
┌──────────────────────────────────────────┐
│              StateManager                │
│  (sellbird/state.py)                     │
├───────────────────┬──────────────────────┤
│ WAL Mode Enabled  │ Busy Timeout Handles │
│                   │ Concurrent Writers   │
└─────────┬─────────┴──────────┬───────────┘
          │                    │
          ▼                    ▼
┌──────────────────┐  ┌──────────────────┐
│    Dashboard     │  │   Sender Agent   │
│ (Reads Outbox)   │  │ (Writes Outbox)  │
└──────────────────┘  └──────────────────┘
```

Outbox records transition through states (`new`, `queued`, `pending_review`, `approved`, `sent`, `failed`, `cancelled`), ensuring transactional integrity across restarts and crashes.

Sources: `[sellbird/state.py:1-19]()`, `[tests/test_outbox_native.py:28-35]()`

---

# Page: Handler Agent and Replies

# Handler Agent and Replies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/handler.md](prompts/handler.md)
- [prompts/system.md](prompts/system.md)
- [sellbird.yaml](sellbird.yaml)
- [sellbird/agents/handler.py](sellbird/agents/handler.py)
- [sellbird/booking.py](sellbird/booking.py)
- [sellbird/handoff.py](sellbird/handoff.py)
- [sellbird/models/conversation.py](sellbird/models/conversation.py)
- [tests/test_booking.py](tests/test_booking.py)
- [tests/test_handoff.py](tests/test_handoff.py)
- [tests/test_reply_history.py](tests/test_reply_history.py)

</details>



The Handler Agent manages incoming replies, polls mailboxes (supporting both legacy Instantly and native Gmail/SMTP providers), classifies intent, detects compliance opt-outs or legal escalations, handles bounces with automated safety triggers, schedules meetings through flexible booking configurations, and executes automated handoffs when a prospect accepts an offer.

[sellbird/agents/handler.py:1-8]()

---

## Inbox Polling and Architecture

The handler works against either the legacy Instantly integration or native mail providers (Gmail/SMTP). For native configurations, the handler also owns bounce detection: a bounce marks the prospect's email address invalid, cancels queued sends, and engages the global kill switch if bounce rates exceed configured safety thresholds.

[sellbird/agents/handler.py:1-8]()

```mermaid
graph TD
    A["InboxPolling"] --> B["sellbird/agents/handler.py:Handler"]
    B --> C{"ProviderType"}
    C -->|Legacy| D["sellbird/integrations/instantly.py:InstantlyClient"]
    C -->|Native| E["sellbird/integrations/mail_provider.py:MailProvider"]
    E --> F["BounceDetection"]
    F -->|ExceedsThreshold| G["GlobalKillSwitch"]
    E --> H["IntentClassification"]
```
*Sources: [sellbird/agents/handler.py:1-8](), [sellbird/integrations/instantly.py:1](), [sellbird/integrations/mail_provider.py:1-29]()*

---

## Intent Classification and Safety Rules

Incoming messages are classified into explicit intent categories defined in `INTENT_LABELS`. Only a subset of intents trigger automated drafting via `AUTO_REPLY_INTENTS`.

```python
INTENT_LABELS = {
    "accepted_offer", "interested", "objection", "not_interested",
    "ooo", "wrong_person", "question", "unsubscribe", "escalate"
}
AUTO_REPLY_INTENTS = {"accepted_offer", "interested", "objection", "question", "wrong_person"}
NO_COMPANY_STOP_INTENTS = {"ooo", "wrong_person"}
```
[sellbird/agents/handler.py:44-63]()

### Hard Opt-Out and Multilingual Detection
Regardless of LLM classification output, hard opt-out phrases, bare opt-outs, and multilingual patterns (including Hebrew opt-out regex structures) instantly and permanently suppress the prospect.

- **English Phrases**: `OPT_OUT_PATTERNS` checks phrases like `"unsubscribe"`, `"remove me"`, `"stop emailing"`, `"do not contact"`. [sellbird/agents/handler.py:65-83]()
- **Bare Opt-Outs**: `BARE_OPT_OUTS` matches single-word stops across multiple languages (e.g., `"stop"`, `"baja"`, `"non merci"`, `"הסר"`). [sellbird/agents/handler.py:91-98]()
- **Hebrew Grammar Rules**: `HEBREW_OPT_OUT_PATTERNS` and `HEBREW_OPT_OUT_RE` match complex verb-object bindings to prevent false positives on administrative text while catching explicit requests to stop. [sellbird/agents/handler.py:109-148]()

```mermaid
graph TD
    A["IncomingEmailReply"] --> B["sellbird/agents/handler.py:_classify_intent"]
    B --> C{"CheckHardOptOuts"}
    C -->|Match| D["PermanentSuppression"]
    C -->|NoMatch| E["LLMClassification"]
    E --> F{"IntentType"}
    F -->|AutoReply| G["GenerateResponsePrompt"]
    F -->|Escalate| H["HumanQueue"]
    F -->|Unsubscribe| D
```
*Sources: [sellbird/agents/handler.py:44-148]()*

---

## Bounce Handling and Kill-Switch Mechanics

When processing native mailboxes, delivery status notifications and bounces are tracked against thresholds defined in configuration and state storage.

- `BOUNCE_COUNT_KEY`: Incremented on each hard bounce. [sellbird/agents/handler.py:40-40]()
- `MIN_SENDS_FOR_KILL_SWITCH`: Requires a minimum sample size (`10`) before engaging the kill switch to avoid premature shutdowns on small cohorts. [sellbird/agents/handler.py:41-43]()
- `KILL_SWITCH_KEY`: Pauses all outbound messaging (`sending_paused`) if the bounce rate exceeds `max_bounce_rate` (default `0.05`). [sellbird/agents/handler.py:39-43](), [sellbird.yaml:61-61]()

*Sources: [sellbird/agents/handler.py:39-43](), [sellbird.yaml:47-61]()*

---

## Booking Logic and Offer Configuration

When a prospect shows interest, the handler consults `product.offer` configurations in `sellbird.yaml` via `booking_instruction()` in `sellbird/booking.py`. This maps sales goals (e.g., `book_call`, `start_trial`, `get_reply`) and booking methods (`calendar_link`, `suggest_times`, `ask_preference`) directly into prompt instructions for the LLM.

- **Calendar Link**: Injects verified URLs (`_valid_url`) directly into the prompt without inventing times. [sellbird/booking.py:116-121](), [sellbird/booking.py:171-174]()
- **Suggested Times**: Generates concrete weekday time slots based on the active send window and recipient timezone offset (`_suggested_times`). [sellbird/booking.py:91-105]()
- **Trial / General Reply**: Formats low-commitment entry offers or conversational follow-up rules. [sellbird/booking.py:155-164]()

```mermaid
graph TD
    A["OfferConfig"] --> B["sellbird/booking.py:booking_instruction"]
    B --> C{"GoalType"}
    C -->|book_call| D{"BookingMethod"}
    D -->|calendar_link| E["InjectCalendarURL"]
    D -->|suggest_times| F["CalculateWeekdaySlots"]
    D -->|ask_preference| G["PromptForPreference"]
    C -->|start_trial| H["InjectEntryOffer"]
    C -->|get_reply| I["ConversationalPrompt"]
```
*Sources: [sellbird/booking.py:1-179]()*

---

## Handoff Integration

When a conversation reaches an `accepted_offer` intent, Sellbird can automatically trigger an external system via Model Context Protocol (MCP) using `sellbird/handoff.py`.

- **Configuration Check**: `configured(config)` verifies that a tool name and either an `mcp_url` or `mcp_command` are present. [sellbird/handoff.py:43-46]()
- **Argument Templating**: `fill()` replaces placeholders (`{first_name}`, `{company}`, `{email}`, etc.) with live prospect and conversation metadata. [sellbird/handoff.py:48-58]()
- **MCP Execution**: `call_tool()` connects over HTTP streams or Stdio subprocesses, executes the tool with a timeout (`CALL_TIMEOUT = 60.0`), and records the structured result. [sellbird/handoff.py:37-38](), [sellbird/handoff.py:85-123]()

```mermaid
graph TD
    A["IntentAcceptedOffer"] --> B["sellbird/handoff.py:hand_off"]
    B --> C{"Configured?"}
    C -->|Yes| D["sellbird/handoff.py:fill"]
    D --> E["sellbird/handoff.py:call_tool"]
    E --> F{"TransportType"}
    F -->|HTTP| G["StreamableHttpClient"]
    F -->|Stdio| H["StdioClientSession"]
    G --> I["MCPToolExecution"]
    H --> I
    I --> J["AttachResultToConversation"]
    C -->|No| K["QueueForHumanReview"]
```
*Sources: [sellbird/handoff.py:1-134]()*

---

## Conversation State and History Windowing

Conversations and historical messages are stored using `Conversation` and `Message` models in `sellbird/models/conversation.py`. To ensure long-running threads do not drop critical early requirements (such as technical constraints specified in issue #97), the handler formats conversation histories while preserving the prospect's earliest statements and recent context within token/character budgets.

- **Stages**: Tracks progression across `STAGES` from `initial_outreach` to `closed_won` or `closed_lost`. [sellbird/models/conversation.py:20-30]()
- **Message Model**: Differentiates between prospect senders and internal senders (`sellbird` or legacy `harvey`). [sellbird/models/conversation.py:14-18]()

*Sources: [sellbird/models/conversation.py:1-56](), [tests/test_reply_history.py:1-12]()*

---

# Page: Brain: LLM Providers

# Brain: LLM Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/approval-and-sending.md](docs/approval-and-sending.md)
- [sellbird/brain.py](sellbird/brain.py)
- [sellbird/gate.py](sellbird/gate.py)
- [sellbird/site_facts.py](sellbird/site_facts.py)
- [tests/test_brain_provider.py](tests/test_brain_provider.py)
- [tests/test_brain_transport.py](tests/test_brain_transport.py)
- [tests/test_codex.py](tests/test_codex.py)
- [tests/test_codex_cli_surface.py](tests/test_codex_cli_surface.py)
- [tests/test_dashboard_usage_date.py](tests/test_dashboard_usage_date.py)
- [tests/test_packaging.py](tests/test_packaging.py)
- [tests/test_prompt_injection.py](tests/test_prompt_injection.py)
- [tests/test_site_facts.py](tests/test_site_facts.py)
- [tests/test_writer_require_tip.py](tests/test_writer_require_tip.py)

</details>



This page documents Sellbird's thinking engine (`Brain`), responsible for managing provider runtimes (Claude CLI headless vs. isolated ChatGPT/Codex), executing model calls with retries and timeouts, loading prompts and skills, tracking usage and quota accounting, and implementing defense layers against prompt injection and untrusted content.

---

### 1. LLM Transports: Claude CLI and Codex Runtimes

The `Brain` class (`[sellbird/brain.py:99-137]()`) manages inference execution through pluggable transports. The system supports two primary providers defined via configuration: Claude (the default headless CLI) and Codex (an isolated ChatGPT subscription runtime) [tests/test_brain_provider.py:50-53](). A custom callable `transport` can also be injected for hosted API integrations [sellbird/brain.py:100-107]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Agent_Prompt"] --> B["Brain_Routing"]
    end
    subgraph "Code_Entity_Space"
        B --> C["Brain.think_json()"]
        C --> D{"Provider_Selection"}
        D -- "claude" --> E["asyncio.create_subprocess_exec('claude')"]
        D -- "codex" --> F["CodexClient.run()"]
        D -- "transport" --> G["transport(prompt, ...)"]
    end
    E --> H["Subprocess_Stdin_Pipe"]
    F --> I["Isolated_Codex_Runtime"]
    H --> J["Structured_Output"]
    I --> J
    G --> J
```
*Diagram 1: Dispatch routing from high-level agent prompts down to subprocess execution and transport layers.*

Sources: `[sellbird/brain.py:99-137]()`, `[tests/test_brain_provider.py:104-135]()`, `[tests/test_brain_transport.py:14-23]()`

---

### 2. Tool Isolation and Security Enclosures

When operating under the `codex` provider, the `Brain` initializes a `CodexClient` (`[sellbird/brain.py:128-132]()`) which enforces strict security and tool isolation. The runtime validates local environment variables, verifies login state (`[tests/test_packaging.py:74-82]()`), and constructs a private configuration TOML (`[tests/test_codex_cli_surface.py:133-146]`). Unsafe MCP servers or arbitrary tool attachments are disabled, ensuring that the model cannot execute arbitrary host commands or network operations.

Sources: `[sellbird/brain.py:127-136]()`, `[tests/test_codex_cli_surface.py:120-162]()`

---

### 3. Prompt and Skill Loading System

Prompts and skills are loaded dynamically from the file system, supporting custom overrides in local workspace homes while falling back to bundled defaults (`[sellbird/brain.py:83-97]()`). The `Brain` provides helper methods like `load_prompt` and `load_skill` (`[tests/test_brain_transport.py:58-72]()`) which interpolate configuration variables into markdown-driven templates.

Sources: `[sellbird/brain.py:83-97]()`, `[tests/test_brain_transport.py:58-72]()`

---

### 4. Usage and Quota Accounting

The `Brain` tracks token consumption and execution counts per provider via `QuotaClient` or `CodexQuotaClient` (`[sellbird/brain.py:132-136]()`). Usage metrics are committed to the state database (`[tests/test_brain_provider.py:109-112]()`), allowing the FastAPI dashboard to report daily call counts and token expenditures correctly aligned with local calendar days (`[tests/test_dashboard_usage_date.py:16-37]()`).

Sources: `[sellbird/brain.py:128-137]()`, `[tests/test_brain_provider.py:171-188]()`, `[tests/test_dashboard_usage_date.py:16-37]()`

---

### 5. Prompt Injection Defenses and Fencing

To prevent untrusted data sourced from external web scraping, emails, or user notes from hijacking agent behaviour, Sellbird implements two defensive layers: prompt-level fencing and deterministic pre-send verification.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Untrusted_External_Text"] --> B["Prompt_Injection_Risk"]
    end
    subgraph "Code_Entity_Space"
        B --> C["fence(text, source)"]
        C --> D["UNTRUSTED_RULE_Injection"]
        D --> E["Writer_or_Handler_Prompt"]
        E --> F["Deterministic_Gate_check"]
        F -- "Link/Phone/Instruction_Mismatch" --> G["Hold_in_Outbox"]
        F -- "Clean_Result" --> H["Queue_for_Approval"]
    end
```
*Diagram 2: Flow of untrusted text encapsulation through `fence()` and interception at the deterministic gate.*

The `fence()` utility wraps external inputs inside `<untrusted>` tags (`[tests/test_prompt_injection.py:28-39]()`) along with `UNTRUSTED_RULE` instructions (`[tests/test_prompt_injection.py:41-42]()`). Furthermore, the deterministic `pre_send_check` function (`[sellbird/gate.py:170-179]()`) and autopilot review handlers (`[tests/test_prompt_injection.py:150-164]()`) intercept unapproved external links or phone number mismatches, parking violating drafts in the Outbox as **Held** (`[docs/approval-and-sending.md:63-76]()`).

Sources: `[tests/test_prompt_injection.py:1-122]()`, `[sellbird/gate.py:1-179]()`, `[docs/approval-and-sending.md:63-76]()`

---

# Page: Email Channels and Integrations

# Email Channels and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sellbird/integrations/gmail.py](sellbird/integrations/gmail.py)
- [sellbird/integrations/mail_provider.py](sellbird/integrations/mail_provider.py)
- [sellbird/integrations/microsoft.py](sellbird/integrations/microsoft.py)
- [sellbird/integrations/smtp_mail.py](sellbird/integrations/smtp_mail.py)

</details>



## Purpose and Scope

The Email Channels and Integrations subsystem provides Sellbird with direct, programmatic control over external mailboxes. Rather than relying entirely on third-party sequencing platforms, Sellbird implements a native mailbox abstraction layer (`MailProvider`) that handles direct OAuth authentication, REST/Graph API communication, SMTP/IMAP transport, inbound reply polling, and message identity management. 

This parent page introduces Sellbird's approach to native mail providers, multi-inbox scaling, and deliverability safeguards. For deep technical details, configuration parameters, and implementation specifics, refer to the child pages:
- For provider drivers, OAuth sign-in flows, message parsing, and header safety, see [Mail Providers (Gmail, SMTP, Microsoft 365, Instantly)](#3.1).
- For mailbox registries, multi-inbox CLI routing, and load balancing caps, see [Multi-Inbox Management](#3.2).
- For warmup ramps, DNS/blocklist checks, and TrulyInbox integration, see [Deliverability and Warmup (TrulyInbox)](#3.3).

Sources:
- `sellbird/integrations/mail_provider.py:1-40` [sellbird/integrations/mail_provider.py:1-40]()

---

## 3.1 Mail Providers (Gmail, SMTP, Microsoft 365, Instantly)

Sellbird defines a standard protocol for mail interactions via the `MailProvider` base class and supporting data structures like `SendResult`, `MailIdentity`, and `InboundMessage` [sellbird/integrations/mail_provider.py:20-118](). Sellbird ships with three primary native drivers:
1. **Gmail**: Integrates with Google Workspace via the Gmail REST API using OAuth refresh tokens stored locally [sellbird/integrations/gmail.py:1-15]() (`GmailProvider` defined at `sellbird/integrations/gmail.py:100-104()`).
2. **Microsoft 365**: Uses Microsoft Graph API with PKCE public client authentication to bypass legacy Exchange Online IMAP password restrictions (`MicrosoftProvider` defined at `sellbird/integrations/microsoft.py:124-128()`).
3. **SMTP/IMAP**: Communicates with any standards-compliant mail relay or app-password provider (`SmtpImapProvider` defined at `sellbird/integrations/smtp_mail.py:71-76()`).

Additionally, Instantly is supported as an external sequencing pipeline option for teams preferring out-of-the-box infrastructure [sellbird/integrations/mail_provider.py:14-16]().

```mermaid
graph TD
    A["MailProvider"] --> B["GmailProvider"]
    A --> C["MicrosoftProvider"]
    A --> D["SmtpImapProvider"]
    
    B --> E["gmail.py:100"]
    C --> F["microsoft.py:124"]
    D --> G["smtp_mail.py:71"]

    subcode["Code Entity Map"]
    style subcode fill:none,stroke:none
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for mail provider drivers.*

Sources:
- `sellbird/integrations/mail_provider.py:1-118` [sellbird/integrations/mail_provider.py:1-118]()
- `sellbird/integrations/gmail.py:1-15` [sellbird/integrations/gmail.py:1-15]()
- `sellbird/integrations/microsoft.py:1-22` [sellbird/integrations/microsoft.py:1-22]()
- `sellbird/integrations/smtp_mail.py:1-14` [sellbird/integrations/smtp_mail.py:1-14]()

For complete details on provider drivers, OAuth token exchange, header injection defenses, and thread management, see [Mail Providers (Gmail, SMTP, Microsoft 365, Instantly)](#3.1).

---

## 3.2 Multi-Inbox Management

To scale outreach safely beyond single-sender limits without triggering spam filters, Sellbird supports multi-inbox rotation. The multi-inbox architecture abstracts sender identity from global workspace personas, allowing a single local installation to distribute volume across numerous auxiliary domains and accounts (`MailIdentity` defined at `sellbird/integrations/mail_provider.py:41-48()`).

Inbox records, token sources, and per-inbox volume caps are managed through local configuration files and workspace databases. Routing rules assign specific cohorts or campaigns to designated mailboxes to preserve domain health and maximize deliverability.

```mermaid
graph TD
    H["MultiInboxManager"] --> I["MailIdentity"]
    H --> J["TokenSource"]
    I --> K["mail_provider.py:41"]
    J --> L["mail_provider.py:60"]

    subcode2["Code Entity Map"]
    style subcode2 fill:none,stroke:none
```
*Diagram 2: Natural Language Space to Code Entity Space mapping for multi-inbox structures.*

Sources:
- `sellbird/integrations/mail_provider.py:41-68` [sellbird/integrations/mail_provider.py:41-68]()

For details on the mailbox registry, inbox routing CLI commands, and per-inbox volume caps, see [Multi-Inbox Management](#3.2).

---

## 3.3 Deliverability and Warmup (TrulyInbox)

Maintainable outbound volume requires rigorous sender reputation management. Sellbird incorporates automated warmup protocols, domain health monitors, and blocklist verification routines. 

The warmup system gradually ramps sending volume on new domains to establish positive engagement signals with major mailbox providers (Google, Microsoft, Yahoo). Sellbird integrates directly with services like TrulyInbox to automate mailbox warmup interactions, paired with internal DNS validation (SPF, DKIM, DMARC) executed via commands such as `sellbird warmup`.

Sources:
- `sellbird/integrations/mail_provider.py:1-16` [sellbird/integrations/mail_provider.py:1-16]()

For complete instructions on warmup ramps, blocklist checks, and TrulyInbox setup, see [Deliverability and Warmup (TrulyInbox)](#3.3).

---

# Page: Mail Providers (Gmail, SMTP, Microsoft 365, Instantly)

# Mail Providers (Gmail, SMTP, Microsoft 365, Instantly)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/microsoft365.md](docs/microsoft365.md)
- [sellbird/integrations/gmail.py](sellbird/integrations/gmail.py)
- [sellbird/integrations/mail_provider.py](sellbird/integrations/mail_provider.py)
- [sellbird/integrations/microsoft.py](sellbird/integrations/microsoft.py)
- [sellbird/integrations/smtp_mail.py](sellbird/integrations/smtp_mail.py)
- [tests/test_gmail.py](tests/test_gmail.py)
- [tests/test_gmail_history.py](tests/test_gmail_history.py)
- [tests/test_gmail_inbox.py](tests/test_gmail_inbox.py)
- [tests/test_gmail_send_outcomes.py](tests/test_gmail_send_outcomes.py)
- [tests/test_mail_identity.py](tests/test_mail_identity.py)
- [tests/test_microsoft.py](tests/test_microsoft.py)
- [tests/test_smtp_header_injection.py](tests/test_smtp_header_injection.py)

</details>



Sellbird abstracts outbound sending and inbound monitoring behind a unified driver architecture called `MailProvider`. This page covers the implementation details of the native mail drivers (`gmail`, `microsoft`, `smtp`), their OAuth flows, token lifecycles, inbox synchronization mechanics, quoting/threading policies, header injection safety measures, and mailbox identity handling.

---

## 1. The MailProvider Abstract Base Class

Sellbird decouples outbound outreach from specific email backends through the `MailProvider` protocol and abstract base class defined in `sellbird/integrations/mail_provider.py`. The system supports three native providers (`gmail`, `microsoft`, and `smtp`), while third-party orchestrators like Instantly operate via the legacy desk/handler pipeline [sellbird/integrations/mail_provider.py:1-16]().

Key data structures shared across providers include:
- `SendResult`: Encapsulates outcomes (`ok`, `message_id`, `thread_ref`, `error`, `uncertain`) [sellbird/integrations/mail_provider.py:31-39](). The `uncertain` flag ensures that network timeouts or dropped connections after data transmission do not trigger duplicate retries.
- `MailIdentity`: Carries the sender's actual address and display name, supporting multi-inbox routing [sellbird/integrations/mail_provider.py:41-48]().
- `InboundMessage`: Normalizes inbound replies, bounces, headers, and thread references [sellbird/integrations/mail_provider.py:105-117]().

```mermaid
graph TD
    A["MailProvider"] --> B["GmailProvider"]
    A --> C["MicrosoftProvider"]
    A --> D["SmtpImapProvider"]
    B --> E["Gmail REST API"]
    C --> F["Microsoft Graph API"]
    D --> G["aiosmtplib & imaplib"]

    sub: "Code Entity Space"
    class A,B,C,D,E,F,G codeNode;
```
*Sources: [sellbird/integrations/mail_provider.py:1-40](), [sellbird/integrations/gmail.py:100-110](), [sellbird/integrations/microsoft.py:124-130](), [sellbird/integrations/smtp_mail.py:71-76]()*

---

## 2. Gmail / Google Workspace Driver

The `GmailProvider` implementation (`sellbird/integrations/gmail.py`) interacts directly with the Gmail REST API via raw `httpx` calls without adding heavy third-party SDK dependencies.

### Token Management and Authorization
OAuth credentials are stored locally in `data/gmail_token.json` (or resolved via workspace home paths). Access tokens are cached in memory and automatically refreshed using the stored `refresh_token` when nearing expiration [sellbird/integrations/gmail.py:78-168](). 

### Reading and Safe Inbox Paging
`get_replies()` performs a full 7-day read or incremental history sync via the Gmail History API [tests/test_gmail_history.py:1-8](). To prevent partial reads or corrupt states from blinding the heartbeat loop, pagination is strictly bounded (`MAX_INBOX_PAGES = 40`), and malformed HTTP responses or duplicate page tokens trigger immediate `RuntimeError` exceptions rather than treating the inbox as empty [tests/test_gmail_inbox.py:30-100]().

### MIME Decoding and Charset Resilience
Gmail encodes message bodies in base64url format. `GmailProvider._extract_text()` parses multi-part MIME structures, checks declared character sets, and safely falls back to UTF-8 while discarding unsafe or non-mail codecs (such as `punycode` or `idna`) to prevent regex quadratic stalls [tests/test_gmail.py:1-150]().

```mermaid
graph TD
    Z["GmailProvider.get_replies"] --> Y["_client().post(TOKEN_URL)"]
    Y --> X["Gmail REST API /messages"]
    X --> W["GmailProvider._extract_text"]
    W --> V["InboundMessage Normalization"]

    sub: "Code Entity Space"
    class Z,Y,X,W,V codeNode;
```
*Sources: [sellbird/integrations/gmail.py:78-168](), [tests/test_gmail.py:20-50](), [tests/test_gmail_inbox.py:30-50]()*

---

## 3. Microsoft 365 / Exchange Online Driver

Because Exchange Online disables password-based IMAP authentication for security compliance, Sellbird utilizes OAuth 2.0 with PKCE via Microsoft Graph (`sellbird/integrations/microsoft.py`) [docs/microsoft365.md:1-17]().

### Draft-Then-Send Mechanism
To capture the RFC `Message-ID` accurately for bounce and reply tracking, `MicrosoftProvider.send_email()` follows a strict two-step transaction:
1. Creates an outbound draft message via `POST /v1.0/me/messages` [tests/test_microsoft.py:44-50]().
2. Issues a send command via `POST /v1.0/me/messages/{id}/send` [tests/test_microsoft.py:62-63]().

If the sending phase fails, the created draft is automatically cleaned up to prevent accumulation in the user's Drafts folder [docs/microsoft365.md:96-121]().

### Threaded Replies and Inbox Inspection
- **Threading**: Replies to prospects use `createReply` on the original conversation item to preserve correct `In-Reply-To` and `References` headers [tests/test_microsoft.py:51-57]() [docs/microsoft365.md:104-106]().
- **Non-Destructive Polling**: The inbox is read non-destructively over a 7-day window. Mail items are never marked read, moved, or deleted by Sellbird [docs/microsoft365.md:107-110]().
- **Identity Safety**: `save_if_signed_in_as()` validates that the account authenticated during the OAuth browser round-trip matches `persona.email`, preventing configuration mismatches when admin accounts authorize the integration [sellbird/integrations/mail_provider.py:84-102]().

```mermaid
graph TD
    A1["MicrosoftProvider.send_email"] --> B1["POST /v1.0/me/messages (Draft)"]
    B1 --> C1["POST /v1.0/me/messages/{id}/send"]
    C1 --> D1["SendResult(ok=True)"]

    sub: "Code Entity Space"
    class A1,B1,C1,D1 codeNode;
```
*Sources: [sellbird/integrations/microsoft.py:124-180](), [tests/test_microsoft.py:44-63](), [docs/microsoft365.md:96-114]()*

---

## 4. SMTP + IMAP Driver and Header Injection Safety

The generic `SmtpImapProvider` (`sellbird/integrations/smtp_mail.py`) connects to standard SMTP and IMAP servers (such as AgentMail, Fastmail, or self-hosted relays) [sellbird/integrations/smtp_mail.py:1-14]().

### Header Injection Mitigation
Because Sellbird scrapes recipient addresses from untrusted web sources, addresses are vulnerable to CRLF injection (`\r\n`) that could smuggle extra SMTP commands (e.g., injecting `RCPT TO:` commands) [tests/test_smtp_header_injection.py:1-8](). Sellbird pins its dependency floor on `aiosmtplib`, which sanitizes addresses and raises `ValueError` or strips line breaks before commands hit the network socket [tests/test_smtp_header_injection.py:43-77]().

### SMTP Error Classification
To safely categorize sending failures without risking duplicate deliveries, `_DEFINITE_SMTP_ERRORS` explicitly isolates connection rejections, authentication failures, and recipient rejections from ambiguous socket drops or timeouts [sellbird/integrations/smtp_mail.py:45-51]().

```mermaid
graph TD
    A2["SmtpImapProvider.send_email"] --> B2["EmailMessage Construction"]
    B2 --> C2["aiosmtplib.send()"]
    C2 --> D2["_DEFINITE_SMTP_ERRORS Check"]

    sub: "Code Entity Space"
    class A2,B2,C2,D2 codeNode;
```
*Sources: [sellbird/integrations/smtp_mail.py:99-142](), [tests/test_smtp_header_injection.py:43-77]*

---

## 5. Mailbox Identity and Multi-Inbox Token Management

Sellbird supports multi-inbox setups where individual mailboxes maintain distinct identities and token sources [sellbird/integrations/mail_provider.py:41-67]().

### Identity Resolution Flow
```mermaid
graph TD
    A3["identity_from_config(config)"] --> B3["Extract persona.email & persona.name"]
    B3 --> C3["MailIdentity(address, display_name)"]
    C3 --> D3["Provider Driver (Gmail / Microsoft / SMTP)"]

    sub: "Code Entity Space"
    class A3,B3,C3,D3 codeNode;
```
*Sources: [sellbird/integrations/mail_provider.py:50-57](), [tests/test_mail_identity.py:46-49]*

Token sources are modularized via the `TokenSource` protocol, allowing secondary inboxes to store credentials independently from the primary workspace token file [sellbird/integrations/mail_provider.py:60-67](). Helper functions such as `missing_token_text()` provide precise CLI guidance depending on whether the missing token belongs to the primary install or an auxiliary inbox [sellbird/integrations/mail_provider.py:74-82]().

*Sources: [sellbird/integrations/mail_provider.py:50-102](), [tests/test_mail_identity.py:1-57]*

---

# Page: Multi-Inbox Management

# Multi-Inbox Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sellbird/inbox_cli.py](sellbird/inbox_cli.py)
- [sellbird/inbox_routes.py](sellbird/inbox_routes.py)
- [sellbird/mailboxes.py](sellbird/mailboxes.py)
- [tests/test_inbox_routes.py](tests/test_inbox_routes.py)
- [tests/test_mailboxes.py](tests/test_mailboxes.py)

</details>



## Purpose and Scope
Multi-Inbox Management (seam S6) coordinates sending outreach across multiple email accounts (primary configuration plus auxiliary Gmail, Microsoft 365, and SMTP/IMAP inboxes). This module oversees the mailbox registry, database storage models, system keychain secret isolation, inbox connection CLIs, FastAPI management routes, per-inbox daily cap enforcement, warmup ramping, and thread-pinned delivery routing.

---

## Mailbox Registry and Storage
Extra mailboxes are recorded in the `mailboxes` and `campaign_mailboxes` tables, managed via `MailboxStore` which inherits from `StateManager` [sellbird/mailboxes.py:143-146](). 

The primary mailbox is represented by the constant `MAIN` (`""`), ensuring backward compatibility with legacy outbox rows and single-inbox installations [sellbird/mailboxes.py:9-11](). Auxiliary inbox sign-ins and passwords are kept exclusively in the system keychain via `SecretStore` using structured references (`mailbox:{id}:oauth` or `mailbox:{id}:smtp`) [sellbird/mailboxes.py:6-7, 83-88](). OAuth tokens are strictly stripped down to refresh tokens (`_KEPT_TOKEN_FIELDS`) to prevent token bloat from exceeding platform keychain limits (`MAX_KEYCHAIN_TOKEN_CHARS`) [sellbird/mailboxes.py:60-63, 91-98]().

```mermaid
Title: "Mailbox Storage and Secret Isolation Architecture"

graph TD
    A["Main Mailbox MAIN='''"] -->|Configured via| B["sellbird.config:EmailChannelConfig"]
    C["Auxiliary Mailboxes"] -->|Stored in| D["sellbird.mailboxes:MailboxStore SQLite"]
    C -->|Secrets isolated in| E["sellbird.secrets:SecretStore Keychain"]
    E -->|OAuth Ref| F["mailbox:id:oauth"]
    E -->|SMTP Ref| G["mailbox:id:smtp"]
    D -->|Links via| H["campaign_mailboxes"]
```
*Sources: [sellbird/mailboxes.py:40-100](), [sellbird/mailboxes.py:143-168]()*

---

## Routing and Pacing Logic
During a send cycle, `load_inboxes` and routing logic distribute emails according to capacity and thread affinity [sellbird/mailboxes.py:13-22]():
- **New Threads**: The first email of a campaign sequence for a prospect is allocated to the available inbox with the most remaining daily capacity within the campaign's allowed inbox pool [sellbird/mailboxes.py:15-16].
- **Follow-ups and Replies**: Once an email thread has active outgoing messages (`_STARTED`), its assigned inbox is permanently pinned so all subsequent follow-ups and replies traverse the same address [sellbird/mailboxes.py:17-18].
- **Cold Caps and Ramps**: Each inbox calculates its daily cold-email ceiling using `inbox_cold_cap()`, evaluating the warmup start date (`warmup_started_at`), daily ramping increments, default configuration caps (`per_inbox_daily_cap`), and optional user overrides (`cap_override`) [sellbird/mailboxes.py:19-21, 130-137]().

```mermaid
Title: "Natural Language to Code Entity Routing Flow"

graph TD
    subgraph "Natural Language Space"
        NL1["Select inboxes for a campaign"] --> NL2["Route new thread to inbox with capacity"]
        NL2 --> NL3["Calculate daily cold email cap with warmup ramp"]
    end
    subgraph "Code Entity Space"
        CE1["sellbird.inbox_routes:list_inboxes"] --> CE2["sellbird.mailboxes:load_inboxes"]
        CE2 --> CE3["sellbird.mailboxes:inbox_cold_cap"]
        CE3 --> CE4["sellbird.config:EmailChannelConfig"]
    end
    NL1 -.-> CE1
    NL2 -.-> CE2
    NL3 -.-> CE3
```
*Sources: [sellbird/mailboxes.py:13-22](), [sellbird/mailboxes.py:130-137](), [sellbird/inbox_routes.py:76-130]()*

---

## CLI and Dashboard Integration
Management of multi-inbox instances is exposed via both the command line (`sellbird inboxes`) and the FastAPI dashboard (`sellbird.inbox_routes`) [sellbird/inbox_cli.py:1-6, sellbird/inbox_routes.py:1-13]().

### Command Line Interface (`sellbird inboxes`)
Implemented in `sellbird/inbox_cli.py`, the CLI provides subcommands for registration and operational adjustments without leaking credentials:
- `sellbird inboxes list`: Summarizes state, today's cold sends, and limits [sellbird/inbox_cli.py:48]().
- `sellbird inboxes connect <kind>`: Handles `gmail`, `microsoft`, and `smtp` workflows. SMTP passwords are requested securely using `getpass` to prevent plaintext storage in shell history [sellbird/inbox_cli.py:50-64, 145-146]().
- `sellbird inboxes use`: Assigns specific inboxes to campaigns [sellbird/inbox_cli.py:86-90]().

### Dashboard API Routes (`sellbird/inbox_routes.py`)
Provides endpoints under `/api/inboxes` with strict role-based access control separating agent capabilities from user privileges [sellbird/inbox_routes.py:3-10]().

```mermaid
Title: "Inbox API Authorization and Role Segregation"

graph TD
    subgraph "FastAPI Routing Space"
        R1["GET /api/inboxes"]
        R2["POST /api/inboxes/{id}/pause"]
        R3["POST /api/inboxes/{id}/resume"]
        R4["POST /api/inboxes/{id}/cap"]
        R5["POST /api/inboxes/connect/{provider}"]
    end
    subgraph "Role Permissions"
        P1["Coding Agent Token"] -->|Permitted| R1
        P1 -->|Permitted| R2
        P1 -->|HTTP 403 Forbidden| R3
        P1 -->|HTTP 403 Forbidden| R4
        P2["Dashboard User Token"] -->|Permitted| R1
        P2 -->|Permitted| R2
        P2 -->|Permitted| R3
        P2 -->|Permitted| R4
        P2 -->|Permitted| R5
    end
    R1 -.-> P1
    R2 -.-> P1
    R3 -.-> P1
    R4 -.-> P1
```
*Sources: [sellbird/inbox_routes.py:3-10](), [sellbird/inbox_routes.py:76-172](), [tests/test_inbox_routes.py:62-88]()*

---

# Page: Deliverability and Warmup (TrulyInbox)

# Deliverability and Warmup (TrulyInbox)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sellbird/__init__.py](sellbird/__init__.py)
- [sellbird/integrations/trulyinbox.py](sellbird/integrations/trulyinbox.py)
- [sellbird/web/auth.js](sellbird/web/auth.js)
- [tests/test_trulyinbox.py](tests/test_trulyinbox.py)
- [tests/test_warmup.py](tests/test_warmup.py)

</details>



### Purpose and Scope
This section details the technical implementation of Sellbird's deliverability, warmup, and mailbox health monitoring systems. It covers the read-only TrulyInbox integration (`sellbird/integrations/trulyinbox.py`), the cold-email warmup ramp logic (`WarmupConfig`), and DNS/blocklist validation suites (`sellbird/deliverability.py`).

---

### 1. TrulyInbox Integration Architecture
Sellbird integrates with TrulyInbox (`trulyinbox.com`) as a read-only telemetry source to verify whether a sending mailbox is actively warmed and how its deliverability rates perform. 

The client (`TrulyInbox`) interacts exclusively via HTTP `GET` requests (`[sellbird/integrations/trulyinbox.py:165-180]()`). It never writes, enrolls, pauses, or deletes mailbox configurations. Authentication requires a workspace key with scopes including `accounts:read`, `warmup:read`, `analytics:read`, and optionally `workspace:read` (`[sellbird/integrations/trulyinbox.py:12-15]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["User Mailbox Health Check"] --> B["TrulyInbox Telemetry API"]
      B --> C["Workspace Verification"]
      B --> D["Account Analytics Fetch"]
    end
    subgraph "Code Entity Space"
      A --> E["sellbar/deliverability.py:check_warmup_service()"]
      E --> F["sellbird/integrations/trulyinbox.py:TrulyInbox.mailbox_health()"]
      F --> G["sellbird/integrations/trulyinbox.py:_get()"]
      G --> H["dataclasses/MailboxHealth"]
    end
```
**Sources:** `[sellbird/integrations/trulyinbox.py:1-180](), [tests/test_trulyinbox.py:60-87]()`

#### Key Classes and Error Protection
*   `TrulyInbox`: The core API wrapper class validating keys, checking ascii/printable constraints, and enforcing workspace resolution (`[sellbird/integrations/trulyinbox.py:150-161]()`).
*   `MailboxHealth`: A frozen dataclass storing mailbox status metrics (`address`, `found`, `warming`, `login_ok`, `started_on`, `sent`, `spam`, `score`, and property `spam_rate`) (`[sellbird/integrations/trulyinbox.py:134-148]()`).
*   **IP Lockout Mitigation**: TrulyInbox enforces a 15-minute IP lockout after five rejected keys. To prevent triggering this, Sellbird records rejected keys in an in-memory set (`_REJECTED`) hashed via SHA-256 (`[sellbird/integrations/trulyinbox.py:77-86]()`), skipping subsequent requests until cleared by `forget_rejected()` (`[sellbird/integrations/trulyinbox.py:89-91]()`).

**Sources:** `[sellbird/integrations/trulyinbox.py:77-161](), [tests/test_trulyinbox.py:97-112]()`

---

### 2. Warmup Ramping and Cap Enforcement
New maildomains lack established reputation history, requiring a gradual ramp schedule before high-volume outbound campaigns. The `WarmupConfig` model computes daily sending ceilings based on deployment age and configured parameters (`[tests/test_warmup.py:28-34]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Campaign Outbox Drain"] --> B["Warmup Ramp Check"]
      B --> C["Is Mailbox Still in Warmup Phase?"]
      C -->|Yes| D["Hold Cold Outbox Items, Allow Replies"]
      C -->|No| E["Apply Daily Ramp Cap Calculation"]
    end
    subgraph "Code Entity Space"
      A --> F["sellbird/agents/sender.py:_drain_due()"]
      F --> G["sellbird/config.py:WarmupConfig.daily_cap()"]
      G --> H["sellbird/models/campaign.py"]
    end
```
**Sources:** `[tests/test_warmup.py:28-75]()`

#### Ramping Mechanics
*   `WarmupConfig.daily_cap()` evaluates whether the configured `start_date` combined with `min_days`, `start_sends`, and `daily_increase` allows sending for a given calendar date (`[tests/test_warmup.py:28-34]()`).
*   During active warmup, sequence-based cold messages are held in the outbox, while human replies (`kind == "reply"`) bypass the restriction to maintain operational continuity (`[tests/test_warmup.py:65-75]()`).
*   When managing external providers like Instantly, Sellbird bypasses local capping rules to prevent desynchronization with Instantly's native warmup algorithms (`[tests/test_warmup.py:94-114]()`).

**Sources:** `[tests/test_warmup.py:28-114]()`

---

### 3. Deliverability and DNS Verification
The deliverability sub-system runs verification checks on DNS records and blocklists to ensure domain health.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Run sellbird warmup"] --> B["SPF Record Lookup"]
      A --> C["DMARC & DKIM Validation"]
      A --> D["Blocklist Check (Spamhaus/SURBL)"]
    end
    subgraph "Code Entity Space"
      A --> E["sellbird/deliverability.py:check_spf()"]
      A --> F["sellbird/deliverability.py:check_dmarc() / check_dkim()"]
      A --> G["sellbird/deliverability.py:check_domain_blocklists()"]
    end
```
**Sources:** `[tests/test_warmup.py:122-151]()`

#### DNS Check Implementations
*   `check_spf`: Parses TXT records for `v=spf1` strings, returning validation verdicts (`OK`, `WARN`, `FAIL`) depending on syntax and all-mechanisms (`+all`) (`[tests/test_warmup.py:122-130]()`).
*   `check_dmarc` & `check_dkim`: Evaluates policy definitions (`p=none`, `p=reject`) and public cryptographic key validity (`[tests/test_warmup.py:133-143]()`).
*   `check_domain_blocklists`: Queries DNS-based Blackhole Lists (e.g., Spamhaus DBL, SURBL, URIBL) to detect domain listing status (`[tests/test_warmup.py:145-151]()`). Timeouts during DNS resolution are safely caught and categorized as unknown rather than missing (`[tests/test_warmup.py:154-157]()`).

**Sources:** `[tests/test_warmup.py:122-157]()`

---

# Page: Compliance and Safety

# Compliance and Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deliverability.md](docs/deliverability.md)
- [docs/skills-and-agents.md](docs/skills-and-agents.md)
- [sellbird/config.py](sellbird/config.py)
- [tests/test_compliance_footer.py](tests/test_compliance_footer.py)
- [tests/test_security_defaults.py](tests/test_security_defaults.py)

</details>



Sellbird automates outreach, but emphasizes that the user is the sender [docs/deliverability.md:1-5](). Cold email carries strict legal obligations (such as CAN-SPAM penalties, GDPR, and PECR), so Sellbird ships with rigorous, compliance-first security defaults [docs/deliverability.md:1-14](). This page provides a high-level overview of pre-send verification, opt-out handling, send gates, and safety controls.

```mermaid
graph TD
  sub5["Natural Language Space"]
  sub6["Code Entity Space"]
  
  sub5 --> sub6
  
  sub5_1[""Opt-Out / Stop Request""] --> sub6_1[""gate.py: pre_send_check()""]
  sub5_2[""Compliance Policy Rules""] --> sub6_2[""config.py: ComplianceConfig""]
  sub5_3[""Third-Party Verification""] --> sub6_3[""precleared.py: PreclearedClient""]

  style sub5 fill:none,stroke:none
  style sub6 fill:none,stroke:none
```
Sources: [docs/deliverability.md:1-14](), [tests/test_compliance_footer.py:1-42](), [sellbird/config.py:1-40]()

---

## 4.1 Precleared Compliance Checks

To satisfy regional nuances—such as strict consent rules for sole traders in the UK or prior consent requirements in Germany—Sellbird integrates with verification systems like Precleared [docs/deliverability.md:11-14](). When enabled via `compliance.precleared.enabled`, Sellbird verifies recipients before the first cold email goes out, caching verdicts for 30 days [docs/deliverability.md:13]().

For deep technical details on verdicts, fingerprint caching, hold states, and free key flows, see [Precleared Compliance Checks](#4.1).

Sources: [docs/deliverability.md:11-14]()

---

## 4.2 Opt-Outs, Do-Not-Contact and Send Gates

Sellbird enforces strict rules to prevent sending to opt-outs or restricted domains. Every cold email automatically appends a CAN-SPAM compliant postal address and opt-out line (`compliance.opt_out_line`) [docs/deliverability.md:7](). Inbound replies are processed to detect multi-lingual stop requests (English, Hebrew, Spanish, and French) [docs/deliverability.md:7](). Furthermore, a Do-Not-Contact (`compliance.do_not_contact`) list ensures competitors and blocked addresses are completely excluded [docs/deliverability.md:9]().

```mermaid
graph TD
  sub3["Natural Language Space"]
  sub4["Code Entity Space"]
  
  sub3 --> sub4
  
  sub3_1[""Outgoing Cold Email Draft""] --> sub4_1[""agents/sender.py: Sender._drain_due()""]
  sub3_2[""Pre-Send Validation Gate""] --> sub4_2[""gate.py: pre_send_check()""]
  sub3_3[""Inbound Reply Analysis""] --> sub4_3[""integrations/mail_provider.py: strip_quoted_reply()""]

  style sub3 fill:none,stroke:none
  style sub4 fill:none,stroke:none
```
Sources: [docs/deliverability.md:5-10](), [tests/test_compliance_footer.py:1-170](), [sellbird/agents/sender.py:1-50]()

For complete details on footer rules, regex patterns, DNC lists, and send hooks, see [Opt-Outs, Do-Not-Contact and Send Gates](#4.2).

Sources: [docs/deliverability.md:5-10](), [tests/test_compliance_footer.py:1-170]()

---

## 4.3 Agent Policy, Secrets and Log Safety

Security defaults extend to how agents execute, how secrets are managed, and how logs are scrubbed. Sellbird uses middleware controls (`AgentPolicy`) to restrict autonomous actions, stores sensitive credentials safely using system keyrings, sanitizes logs to prevent token or PII leakage, and fences untrusted content (such as scraped web pages or inbound messages) from code execution paths [tests/test_security_defaults.py:1-87]().

For details on policy enforcement, keyring storage, redaction mechanisms, and prompt-injection defenses, see [Agent Policy, Secrets and Log Safety](#4.3).

Sources: [tests/test_security_defaults.py:1-87]()

---

# Page: Precleared Compliance Checks

# Precleared Compliance Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/precleared.md](docs/precleared.md)
- [sellbird/integrations/precleared.py](sellbird/integrations/precleared.py)
- [sellbird/setup.py](sellbird/setup.py)
- [tests/test_precleared.py](tests/test_precleared.py)
- [tests/test_precleared_free_key.py](tests/test_precleared_free_key.py)
- [tests/test_precleared_hold.py](tests/test_precleared_hold.py)
- [tests/test_precleared_pause.py](tests/test_precleared_pause.py)
- [tests/test_precleared_unknown.py](tests/test_precleared_unknown.py)
- [tests/test_setup_manual_product.py](tests/test_setup_manual_product.py)
- [tests/test_setup_precleared.py](tests/test_setup_precleared.py)

</details>



The optional Precleared integration (`sellbird/integrations/precleared.py:1-65`) evaluates cold email prospects against localized regulatory frameworks (such as UK PECR, US CAN-SPAM, Canada CASL, and German UWG) prior to dispatch. It operates exclusively within the native sending path for Gmail, Microsoft 365, and SMTP channels, while Instantly campaigns and message replies bypass verification (`docs/precleared.md:12-13`).

---

## 1. Configuration and Client Initialization

The compliance check is disabled by default (`tests/test_precleared.py:109-113`). When enabled via configuration (`sellbird.yaml` or `sellbird.local.yaml`), it requires a designated sender country chosen from a supported list of fourteen jurisdictions (`docs/precleared.md:15-27`).

```yaml
compliance:
  precleared:
    enabled: true
    sender_country: "GB"        # GB, US, CA, DE, FR, AU, IE, NL, ES, IT, LV, AE, EG, QA
    address_source: "unknown"   # Source tracking: published, bought, scraped, given, unknown
    prospect_country: ""        # Optional regional default, e.g., "US"
```

The `PreclearedConfig` Pydantic model validates the configuration parameters, normalizing aliases (such as converting `"UK"` to `"GB"` or lowercase codes to uppercase) (`tests/test_precleared.py:129-155`). The `PreclearedClient.from_config()` method constructs the runtime client using API keys sourced from environment variables (`sellbird/integrations/precleared.py`, `tests/test_precleared.py:156-168`).

Sources: `docs/precleared.md:1-31`, `tests/test_precleared.py:109-175`, `sellbird/integrations/precleared.py:1-65`

---

## 2. Request Payloads and Data Minimization

When processing a new recipient, `PreclearedClient` formats a structured JSON payload for transmission to `https://precleared.dev/api/v1/check` (`sellbird/integrations/precleared.py:85`). To maintain strict data minimization, message bodies, subjects, and professional titles are explicitly withheld (`docs/precleared.md:74-76`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Sender Config & Prospect Data"] --> B["Country Resolution Strategy"]
      B --> C["Data Minimization Filter"]
    end

    subgraph "Code Entity Space"
      C --> D["PreclearedClient.clear()"]
      D --> E["httpx.Client.post()"]
      E --> F["APIEndpoint: https://precleared.dev/api/v1/check"]
    end

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
```
*Figure 4.1.1: Request dispatch flow mapping configuration inputs to the `PreclearedClient.clear` execution path.*

Sources: `docs/precleared.md:32-77`, `sellbird/integrations/precleared.py:1-85`

---

## 3. Verdict Mechanics and State Transitions

The Precleared endpoint returns a verdict that dictates the processing outcome for the outbox item (`docs/precleared.md:78-95`).

| Verdict | Behavior | Action Log / Outbox State |
| :--- | :--- | :--- |
| `ok_to_email` | Message is cleared for immediate send. | Receipt ID logged as `precleared_receipt` (`tests/test_precleared.py:97-104`). |
| `consent_needed` / `blocked` | Outbox item marked failed with specific rule citation and next step (`docs/precleared.md:82-85`). | Follow-ups cancelled; verdict cached to prevent re-checking. |
| `unknown` | Email is held back due to unresolved country or slow register lookup (`docs/precleared.md:86-94`). | Postponed via `ADDRESS_RETRY_AFTER` (6 hours) then `UNKNOWN_RETRY_AFTER` (24 hours). Fails after `UNKNOWN_ATTEMPTS` (3) consecutive unknown responses (`tests/test_precleared_unknown.py:82-88`). |

Sources: `docs/precleared.md:78-95`, `tests/test_precleared.py:41-64`, `tests/test_precleared_unknown.py:38-154`

---

## 4. Fingerprint Caching

To optimize throughput and avoid redundant network calls across multi-step drip campaigns, definite verdicts are cached within the application's state database settings table under the key `precleared:<address>` (`docs/precleared.md:122-134`, `sellbird/integrations/precleared.py:99`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Prospect Email and Context"] --> B["Fingerprint Generation Logic"]
    end

    subgraph "Code Entity Space"
      B --> C["PreclearedClient._fingerprint()"]
      C --> D["StateManager.get_setting()"]
      D --> E{"Cache Hit & Valid?"}
      E -- Yes --> F["Reuse Stored Verdict"]
      E -- No --> G["Execute PreclearedClient.clear()"]
    end

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
```
*Figure 4.1.2: Caching architecture illustrating fingerprint validation via `PreclearedClient._fingerprint` and state database lookup.*

The fingerprint incorporates the sender country, address source, product description, resolved recipient country, and identity names (`docs/precleared.md:122-127`). Altering any of these contextual fields automatically invalidates the cache entry, forcing a fresh compliance check (`docs/precleared.md:127-128`). Cached entries expire after `CACHE_DAYS` (30 days) (`sellbird/integrations/precleared.py:95`).

Sources: `docs/precleared.md:122-135`, `sellbird/integrations/precleared.py:12-17,95-100`

---

## 5. Hold States and Provider Outages

When Precleared becomes unreachable or returns authorization/capacity errors (such as HTTP 429 daily allowance exhausted, HTTP 402 payment required, HTTP 401 invalid key, or connection timeouts), cold email dispatches are gracefully paused rather than failed (`tests/test_precleared_hold.py:1-112`). 

System-wide hold conditions are recorded under `STATUS_KEY` (`sellbird/integrations/precleared.py:127-129`), allowing the dashboard Today page and `sellbird status` to surface actionable remediation steps while permitting ongoing replies to proceed unaffected (`tests/test_precleared_hold.py:61-110`).

Sources: `docs/precleared.md:96-106`, `tests/test_precleared_hold.py:1-182`, `sellbird/integrations/precleared.py:41-64,127-129`

---

## 6. Free Key Flow and Allowance Tiers

API key allowances scale across three functional tiers (`docs/precleared.md:108-114`):
1. **Keyless**: 10 checks per day, shared per public IP address (`docs/precleared.md:111`).
2. **Free Key**: 25 checks per day, elevated to 100 checks per day for the first 14 days following creation (`docs/precleared.md:112-113`).
3. **Prepaid Packs**: Consumed upon depletion of daily allowances, providing automated checkout redirects (`docs/precleared.md:115`).

Users can generate free keys programmatically via the setup wizard or command-line interface (`tests/test_setup_precleared.py:1-5,109-126`, `tests/test_precleared_free_key.py:1-4`). The `create_free_key()` function interacts with `https://precleared.dev/api/v1/keys` (`sellbird/integrations/precleared.py:87`), securely persisting tokens into the local `.env` file as `PRECLEARED_API_KEY` with restricted file permissions (`tests/test_precleared_free_key.py:154-170`).

Sources: `docs/precleared.md:107-121`, `tests/test_setup_precleared.py:1-179`, `tests/test_precleared_free_key.py:1-170`, `sellbird/integrations/precleared.py:86-88`

---

# Page: Opt-Outs, Do-Not-Contact and Send Gates

# Opt-Outs, Do-Not-Contact and Send Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deliverability.md](docs/deliverability.md)
- [docs/skills-and-agents.md](docs/skills-and-agents.md)
- [sellbird/config.py](sellbird/config.py)
- [sellbird/send_hooks.py](sellbird/send_hooks.py)
- [tests/test_compliance_footer.py](tests/test_compliance_footer.py)
- [tests/test_do_not_contact.py](tests/test_do_not_contact.py)
- [tests/test_send_hooks.py](tests/test_send_hooks.py)
- [tests/test_sending_held.py](tests/test_sending_held.py)

</details>



## Purpose and scope

This page describes Sellbird’s opt-out and do-not-contact protections, cold-email footer behavior, final send checks, and extension send hooks. It covers the documented rules and the behavior exercised by the supplied tests; it does not specify unshown implementation details inside `sellbird/gate.py`. [docs/deliverability.md:5-9](); [tests/test_compliance_footer.py:13-16](); [tests/test_do_not_contact.py:14-17]()

Sources: `docs/deliverability.md`; `tests/test_compliance_footer.py`; `tests/test_do_not_contact.py`

## 1. Overview

Sellbird applies compliance protections at more than one point in the outreach flow. Discovery can filter do-not-contact entries early, but the final send gate checks again immediately before sending; an approved Outbox item is not exempt. The sender also applies the configured footer to cold email, while replies do not receive it. [tests/test_do_not_contact.py:1-7](); [tests/test_compliance_footer.py:45-65]()

The supplied documentation describes opt-out handling as immediate and permanent. It says recognized opt-out wording is honored wherever it appears in a reply, including brief responses such as “STOP” or “No thanks”; a reply can therefore trigger an opt-out even if it also contains a complaint or legal threat. [docs/deliverability.md:7]()

### Natural-language protections mapped to code entities

**Diagram: Compliance responsibilities and code entry points**

```mermaid
flowchart LR
    operator["Operator configures compliance settings"] --> config["ComplianceConfig"]
    config --> footer["Sender._drain_due"]
    footer --> gate["pre_send_check"]
    config --> dnc["do_not_contact_match"]
    dnc --> gate
    reply["Inbound reply text"] --> patterns["Multilingual opt-out rules"]
    patterns --> optout["Opt-out handling"]
    gate --> outbox["Outbox send decision"]
```

The supplied tests identify `ComplianceConfig`, `Sender._drain_due`, and `pre_send_check` as relevant entry points for footer and send-gate behavior. The multilingual opt-out rules are documented in `docs/deliverability.md`; their implementation file and function definitions were not included in the supplied contents. [tests/test_compliance_footer.py:13-16](); [tests/test_compliance_footer.py:45-84](); [tests/test_do_not_contact.py:14-17](); [docs/deliverability.md:7]()

Sources: `tests/test_compliance_footer.py`; `tests/test_do_not_contact.py`; `docs/deliverability.md`

**Diagram: Send-gate ordering and Outbox outcomes**

```mermaid
flowchart TD
    item["Approved Outbox item"] --> builtin["Sender built-in checks"]
    builtin -->| "Blocked" | stopped["Do not send"]
    builtin -->| "Passes" | rules["first_verdict"]
    rules -->| "Cancel" | cancelled["Outbox item cancelled"]
    rules -->| "Hold" | held["Outbox item remains approved"]
    rules -->| "No verdict" | headers["extra_headers"]
    headers -->| "Invalid or unsupported" | headerhold["Outbox item held"]
    headers -->| "Valid or none required" | provider["Mail provider send"]
```

The hook contract places built-in sender checks before registered extension rules. A hook can hold or cancel an email, but cannot override a built-in check that already stopped it. A header problem also holds the email rather than sending it without required headers. [sellbird/send_hooks.py:1-13](); [sellbird/send_hooks.py:75-108](); [tests/test_send_hooks.py:73-85](); [tests/test_send_hooks.py:131-167]()

Sources: `sellbird/send_hooks.py`; `tests/test_send_hooks.py`

## 2. CAN-SPAM footer rules

### Footer configuration and rendering

The cold-email footer is composed from `compliance.postal_address` and `compliance.opt_out_line`. In the tested send path, the sender appends the postal address and opt-out line beneath the body, separated by newlines. If the configured address is empty, the opt-out line can still be added and the sender logs a warning mentioning `postal_address`. [tests/test_compliance_footer.py:22-24](); [tests/test_compliance_footer.py:45-75]()

Sellbird does not append the footer to reply emails. A footer already present in the message body is not added a second time. Tests also cover a hand-built or legacy configuration without a `compliance` section: the send still includes the default opt-out line. [tests/test_compliance_footer.py:59-65](); [tests/test_compliance_footer.py:78-105]()

The documentation identifies the default opt-out line as “Not interested? Just let me know and I won't email you again.” It says the configured line must convey that the emails can stop and must not contain a link or email address. An empty `compliance.opt_out_line` is an intentional way to turn off automatic insertion, but Sellbird warns in that case because it cannot check a custom sentence in the body. [docs/deliverability.md:7]()

| Message type or configuration | Documented/tested behavior |
|---|---|
| Cold sequence email with address and opt-out line configured | Both are appended below the body. [tests/test_compliance_footer.py:47-57]() |
| Reply email | No automatic footer is appended. [tests/test_compliance_footer.py:59-65]() |
| Empty postal address | Opt-out line is still appended; the test expects a warning mentioning `postal_address`. [tests/test_compliance_footer.py:68-75]() |
| Empty address and empty opt-out line | Neither line is appended. [tests/test_compliance_footer.py:78-84]() |
| Footer text already in the body | No duplicate footer is added. [tests/test_compliance_footer.py:87-94]() |
| Instantly sequence deployment | The uploaded sequence body includes the postal address and opt-out line. [tests/test_compliance_footer.py:118-134]() |

Sources: `tests/test_compliance_footer.py`; `docs/deliverability.md`

### Postal-address gate and user notice

`pre_send_check` is tested to reject a cold email whose body does not include the configured postal address. The same check passes when the address appears in the body, and a reply passes without it. [tests/test_compliance_footer.py:107-115]()

`compliance_notice` is tested to request `compliance.postal_address` when email is enabled and the address is blank or whitespace-only. It returns no notice when an address is present, or when email is disabled. [tests/test_compliance_footer.py:136-145]()

Sources: `tests/test_compliance_footer.py`

## 3. Opt-out detection and multilingual wording

Sellbird’s documented opt-out behavior is not limited to an exact configured phrase. The documentation says recognizable opt-out wording is caught by rule, and the model reads other replies for a request to stop. It also says the opt-out applies even when the message contains a complaint or legal threat; in that case the conversation is escalated to the operator as well. [docs/deliverability.md:7]()

### Documented language coverage

The following are examples and distinctions documented for the opt-out rules. They describe behavior stated in `docs/deliverability.md`; the supplied contents do not include the regex definitions, function names, or source-line ranges for those patterns. [docs/deliverability.md:7]()

| Language | Documented examples recognized by rule | Documented examples not treated as opt-outs by rule |
|---|---|---|
| English | A bare “STOP” or “No thanks”; opt-out wording anywhere in the reply. [docs/deliverability.md:7]() | The documentation emphasizes that other wording is read by the model rather than requiring a fixed phrase. [docs/deliverability.md:7]() |
| Hebrew | “הסר”, “תורידו אותי מהרשימה”, “תפסיקו לשלוח”, “אל תכתבו לי”, “לא מעוניין, תודה”. [docs/deliverability.md:7]() | “תביעות ביטוח” and “סליחה על ההטרדה” are described as ordinary replies; Hebrew complaints or legal threats are escalated. [docs/deliverability.md:7]() |
| Spanish | “BAJA”, “no, gracias”, “denme de baja”, “no me escriba más”, “dejen de enviarme correos”, “sáquenme de su lista”, and “no me interesa” on its own. [docs/deliverability.md:7]() | “¡cómo no, gracias!”, a request to cancel a current supplier, and “no me interesa” followed by interest in another plan are described as non-matches passed to the model. [docs/deliverability.md:7]() |
| French | “non merci”, “ARRÊT”, “désabonner”, “retirez-moi de votre liste”, “ne m’écrivez plus”, “arrêtez de m’envoyer des courriels”, “je ne veux plus recevoir vos courriels”, and standalone “pas intéressé” or “ça ne m’intéresse pas”. Accents may be omitted. [docs/deliverability.md:7]() | Examples include “oui ou non, merci”, removing tax, stopping paper invoices, a temporary request not to write, and lack of interest in one plan while considering another. [docs/deliverability.md:7]() |

The documentation specifically says Spanish and French legal threats are not matched by rule yet, so the model reads them. Hebrew legal threats and complaints are described as being routed to the operator without a draft. [docs/deliverability.md:7]()

### Reply text and quoted content

Sellbird’s documentation says text that repeats Sellbird’s own messages to that person—including campaign templates and previously used footers—is treated as quoted rather than as the recipient’s words. It also says the model reads replies without the quoted email. The supplied tests exercise `strip_quoted_reply` against Gmail-style and Outlook-style quoted messages, including an Outlook-wrapped opt-out footer. [docs/deliverability.md:7](); [tests/test_compliance_footer.py:147-166]()

Sources: `docs/deliverability.md`; `tests/test_compliance_footer.py`

## 4. Do-not-contact lists

### Configuration and matching behavior

The documentation names `compliance.do_not_contact` as the setting for addresses or domains that must not be emailed. It says Sellbird reads `sellbird.local.yaml` when that trained-user configuration exists; otherwise it reads `sellbird.yaml`. [docs/deliverability.md:9]()

The tests exercise `ComplianceConfig`, `do_not_contact_match`, and `do_not_contact_domain_match`. A domain entry matches addresses at that domain and its subdomains, while a boundary check prevents lookalike suffixes such as `notacme.example` or `acme.example.evil.test` from matching `acme.example`. An address entry matches only that address. [tests/test_do_not_contact.py:14-17](); [tests/test_do_not_contact.py:43-63]()

| Entry or input | Documented/tested interpretation |
|---|---|
| `acme.example` | Blocks addresses at the domain and its subdomains. [docs/deliverability.md:9](); [tests/test_do_not_contact.py:43-50]() |
| `jane@acme.example` | Blocks that address; the tests establish that a different address at the same domain is not blocked by an address-only entry. [tests/test_do_not_contact.py:59-63]() |
| `jane@` plus-address variant | The documentation says an address entry covers plus-tags. [docs/deliverability.md:9]() |
| Uppercase, surrounding spaces, `@` prefix, or `www.` prefix | `ComplianceConfig` normalization is tested to lowercase and strip the shown prefixes and whitespace. [tests/test_do_not_contact.py:70-74]() |
| URL, path, wildcard, or port pasted with a domain | The tests verify examples normalize to the domain and block it. [tests/test_do_not_contact.py:145-158]() |
| `mailto:` address | The test verifies normalization to the email address. [tests/test_do_not_contact.py:161-164]() |
| Empty list | Blocks nothing. [tests/test_do_not_contact.py:65-68]() |
| Invalid entry | The documentation says an entry that is neither an address nor a domain stops Sellbird from starting and names the entry. [docs/deliverability.md:9]() |

The documentation says edits to the list are picked up while Sellbird is running and the send gate checks the list as each email leaves. This makes the final check effective for already-approved Outbox items as well as replies. [docs/deliverability.md:9](); [tests/test_do_not_contact.py:1-7]()

### Application points and outcomes

The tests state that discovery applies the same list earlier, preventing forbidden companies from becoming rows, but that discovery filtering does not replace the final send gate. The tests also establish that replies are subject to the list: a listed recipient’s reply is blocked by `pre_send_check`. [tests/test_do_not_contact.py:1-7](); [tests/test_do_not_contact.py:85-104]()

For a listed recipient already represented by an approved Outbox item, the end-to-end test verifies that `_drain_due` sends nothing, changes the item status to `failed`, and records a do-not-contact reason in the item’s error. For an unlisted recipient, the send proceeds. [tests/test_do_not_contact.py:108-143]()

Instantly does not use the same Outbox flow in these tests. The documented behavior is to exclude listed leads before upload; the tests verify that `Sender._reviewed_leads` removes a listed lead. The documentation also cautions that Sellbird cannot remove a lead Instantly already has, so that lead must be removed there separately. [tests/test_do_not_contact.py:166-179](); [docs/deliverability.md:9]()

**Diagram: Do-not-contact list from configuration to send decision**

```mermaid
flowchart LR
    config["compliance.do_not_contact"] --> normalize["ComplianceConfig normalization"]
    normalize --> discovery["Discovery filtering"]
    normalize --> match["do_not_contact_match"]
    match --> gate["pre_send_check"]
    gate -->| "Listed address or domain" | blocked["Hold or stop send"]
    gate -->| "Not listed" | sender["Sender._drain_due"]
    instantly["Sender._reviewed_leads"] --> upload["Instantly campaign upload"]
    match --> instantly
```

The config key and early discovery behavior are described in the documentation and test docstring. The named matching and gate functions are imported by the tests; `Sender._reviewed_leads` is exercised for Instantly lead filtering. [docs/deliverability.md:9](); [tests/test_do_not_contact.py:1-7](); [tests/test_do_not_contact.py:14-17](); [tests/test_do_not_contact.py:166-179]()

Sources: `docs/deliverability.md`; `tests/test_do_not_contact.py`

## 5. `pre_send_check` and send-time enforcement

The supplied tests import `pre_send_check` from `sellbird.gate` and exercise its observable decisions. They verify the configured postal-address requirement for cold email, the reply exception for that requirement, and rejection of recipients matching the do-not-contact list, including replies. [tests/test_compliance_footer.py:13-16](); [tests/test_compliance_footer.py:107-115](); [tests/test_do_not_contact.py:14-17](); [tests/test_do_not_contact.py:85-104]()

The final gate is distinct from earlier filtering: the do-not-contact test documentation calls it the “last word” and explicitly tests that human approval does not override it. At drain time, a listed approved item does not leave the provider and is recorded as failed with a do-not-contact error. [tests/test_do_not_contact.py:1-7](); [tests/test_do_not_contact.py:108-125]()

The supplied contents do not include `sellbird/gate.py` itself. Consequently, this page can document the gate’s tested inputs and outcomes, but not its internal validation order, complete set of checks, or exact implementation. [tests/test_compliance_footer.py:13-16](); [tests/test_do_not_contact.py:14-17]()

Sources: `tests/test_compliance_footer.py`; `tests/test_do_not_contact.py`

## 6. Extension send hooks

### Rule inputs and verdicts

The `sellbird.send_hooks` module defines `SendCheck`, which gives a rule the Outbox item, prospect, config, and state; its `cold` property is true when the item’s `kind` is `"sequence"`. It also defines `Hold` and `Cancel` verdicts, and the `SendRule` type expects an asynchronous rule returning `Hold`, `Cancel`, or `None`. [sellbird/send_hooks.py:33-59]()

`first_verdict` evaluates registered rules in order and returns the first hold or cancel result. A hold leaves the Outbox status `approved` and includes a reason; a cancel returns status `cancelled`. An exception or an unclear return value fails closed by holding the email rather than allowing it through. [sellbird/send_hooks.py:75-93]()

The module’s contract places these rules after the sender’s own checks, including do-not-contact and the pre-send gate. Tests verify that a suppressed email never reaches an extension rule, and that extension rules can independently hold or cancel items that reach them. [sellbird/send_hooks.py:1-8](); [tests/test_send_hooks.py:47-70](); [tests/test_send_hooks.py:73-85]()

### Header hooks

A header hook returns extra headers for an email. `extra_headers` validates header names, rejects reserved headers, and rejects values containing carriage returns or newlines. Tests verify that malformed or reserved headers hold the email rather than allowing the bad header to be sent. [sellbird/send_hooks.py:10-13](); [sellbird/send_hooks.py:61-68](); [sellbird/send_hooks.py:96-108](); [tests/test_send_hooks.py:150-167]()

If an email needs custom headers but the selected provider cannot carry them, the email is held instead of being sent without them. Tests exercise both a provider that carries headers and a provider that does not; they also verify that Microsoft’s provider declares `carries_headers` as false. [sellbird/send_hooks.py:10-13](); [tests/test_send_hooks.py:120-139](); [tests/test_send_hooks.py:169-178]()

| Hook result | Send behavior |
|---|---|
| Rule returns `None` | Continue to the next rule. [sellbird/send_hooks.py:79-86]() |
| Rule returns `Hold(reason)` | Keep the item approved and record a hold reason. [sellbird/send_hooks.py:46-50](); [sellbird/send_hooks.py:89-90]() |
| Rule returns `Cancel(reason)` | Cancel the item and record a reason. [sellbird/send_hooks.py:52-56](); [sellbird/send_hooks.py:87-88]() |
| Rule raises or returns an unsupported value | Hold the item; do not fail open. [sellbird/send_hooks.py:75-92]() |
| Header hook returns a reserved or malformed header | Raise `SendHookError`; the send is held. [sellbird/send_hooks.py:61-72](); [sellbird/send_hooks.py:96-108](); [tests/test_send_hooks.py:159-167]() |
| Headers are required but the provider cannot carry them | Hold the item rather than sending without the required headers. [sellbird/send_hooks.py:10-13](); [tests/test_send_hooks.py:131-139]() |

Sources: `sellbird/send_hooks.py`; `tests/test_send_hooks.py`

### Extension integration

The module documentation shows send rules and header hooks being registered through an extension registry with `add_send_rule` and `add_send_headers`. Tests verify that send rules must be asynchronous and that a rule name can only be registered once. [sellbird/send_hooks.py:15-20](); [tests/test_send_hooks.py:102-111]()

Sources: `sellbird/send_hooks.py`; `tests/test_send_hooks.py`

## 7. Operational notes and boundaries

The legal-and-deliverability documentation states that Sellbird automates outreach but the user remains the sender. It recommends setting `compliance.postal_address` before the first campaign and retaining the compliant defaults. [docs/deliverability.md:5-7]()

For do-not-contact entries, the documentation says the configured list is enforced when each email leaves, including already-approved items. It also says exports omit listed people, and that Instantly leads already uploaded there require separate removal from Instantly. [docs/deliverability.md:9]()

Sources: `docs/deliverability.md`; `tests/test_do_not_contact.py`

---

# Page: Agent Policy, Secrets and Log Safety

# Agent Policy, Secrets and Log Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/approval-and-sending.md](docs/approval-and-sending.md)
- [sellbird/agent_policy.py](sellbird/agent_policy.py)
- [sellbird/desktop/__init__.py](sellbird/desktop/__init__.py)
- [sellbird/desktop/login_item.py](sellbird/desktop/login_item.py)
- [sellbird/desktop_cli.py](sellbird/desktop_cli.py)
- [sellbird/gate.py](sellbird/gate.py)
- [sellbird/logsafety.py](sellbird/logsafety.py)
- [sellbird/mcp_server.py](sellbird/mcp_server.py)
- [sellbird/secrets.py](sellbird/secrets.py)
- [sellbird/site_facts.py](sellbird/site_facts.py)
- [tests/test_mcp_server.py](tests/test_mcp_server.py)
- [tests/test_prompt_injection.py](tests/test_prompt_injection.py)
- [tests/test_site_facts.py](tests/test_site_facts.py)
- [tests/test_writer_require_tip.py](tests/test_writer_require_tip.py)

</details>



## Purpose and Scope
This page details the security, compliance, and isolation mechanisms within Sellbird. It covers the `AgentPolicy` FastAPI middleware (`[sellbird/agent_policy.py:71-89]()`), Model Context Protocol (MCP) access boundaries (`[sellbird/mcp_server.py:76-136]()`), log redaction safeguards (`[sellbird/logsafety.py:1-54]()`), and untrusted content fencing defenses against prompt injection (`[tests/test_prompt_injection.py:1-43]()`).

---

## 1. Agent Policy and MCP Access Control

Sellbird supports running a Model Context Protocol (MCP) server (`[sellbird/mcp_server.py:1-11]()`) that allows coding agents (such as Claude Code) to inspect system state, estimate discovery costs, and pause sending operations. To prevent coding agents from executing destructive actions (such as deleting data, modifying keys, or resuming sending), requests authenticated via the agent token (`data/agent-token`) pass through the `AgentPolicy` ASGI middleware (`[sellbird/agent_policy.py:71-89]()`).

### The Allowlist Architecture
The `AgentPolicy` middleware enforces a strict **allowlist** of HTTP methods and URL route patterns (`[sellbird/agent_policy.py:22-51]`). Any request made using the agent principal that does not match an explicit entry in `AGENT_ROUTES` is intercepted and denied with an HTTP `403 Forbidden` status containing a `user_only` error payload (`[sellbird/agent_policy.py:53-89]()`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Coding Agent / MCP Tool"] -->|Calls Tool| B["CoreClient"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B -->|HTTP Request + Bearer Agent Token| C["DashboardGuard / FastAPI App"]
        C -->|Evaluates Scope| D["AgentPolicy.__call__"]
        D -->|Checks Method & Path| E["agent_may()"]
        E -->|Matches AGENT_ROUTES| F["Allow: Read / Estimate / Pause"]
        E -->|Fails Allowlist| G["Deny: 403 Forbidden (USER_ONLY)"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    classDef space fill:#f9f9f9,stroke:#333,stroke-width:1px;
```
*Sources: [sellbird/agent_policy.py:22-89](), [sellbird/mcp_server.py:76-136]()*, [tests/test_mcp_server.py:100-127]()

### CoreClient and Token Isolation
The MCP server interacts with the running dashboard via loopback HTTP requests managed by `CoreClient` (`[sellbird/mcp_server.py:76-136]()`). It validates the running instance ID via `/api/instance` before attaching the agent-specific bearer token (`[sellbird/mcp_server.py:87-106]()`). The user's primary dashboard token remains separate and isolated from the agent's token path.

Sources: [sellbird/agent_policy.py:1-89](), [sellbird/mcp_server.py:1-389](), [tests/test_mcp_server.py:1-202]()

---

## 2. Secret Storage and Log Safety

Because Sellbird integrates with third-party providers (such as Hunter, Reoon, ZeroBounce, and mail providers) that frequently pass credentials or API keys via query string parameters, accidental log leakage is a primary security vector.

### Log Redaction Pipeline
The `sellbird.logsafety` module (`[sellbird/logsafety.py:1-55]`) intercepts log records to scrub sensitive query parameters before they are written to disk or console.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["External API Request with Secret Query Param"] -->|HTTP Log Output| B["noisy http loggers"]
    end

    subgraph CodeEntitySpace ["Code EntitySpace"]
        B -->|INFO/DEBUG Stream| C["quiet_http_loggers()"]
        C -->|Sets Level to WARNING| D["RedactSecrets (logging.Filter)"]
        D -->|Executes redact() regex| E["_SECRET_PARAM matcher"]
        E -->|Replaces value with MASK| F["Cleaned Log Record"]
        F -->|Writestream| G["sellbird.log / Console Output"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [sellbird/logsafety.py:14-54]()*, [sellbird/desktop_cli.py:81-87]()

### Key Functions and Classes in `logsafety.py`
* **`redact(text: str) -> str`**: Uses the regular expression `_SECRET_PARAM` (`[sellbird/logsafety.py:18-28]()`) to match query keys containing `key`, `token`, `secret`, or `password` (e.g., `?api_key=secret123`), replacing their values with `***`.
* **`quiet_http_loggers()`**: Suppresses full URL logging from noisy lower-level HTTP client libraries (`httpx`, `httpcore`) by pinning their log level to `WARNING` (`[sellbird/logsafety.py:31-34]()`).
* **`RedactSecrets`**: A custom `logging.Filter` subclass that automatically processes log messages, exception text, and stack traces on every emitted `LogRecord` (`[sellbird/logsafety.py:36-54]()`).

Sources: [sellbird/logsafety.py:1-54](), [sellbird/desktop_cli.py:81-87]()

---

## 3. Untrusted Content Fencing and Prompt Injection Defense

Text ingested from external sources—such as scraped competitor websites, search results, or inbound email replies—can contain prompt injection attacks designed to hijack agent instructions (`[tests/test_prompt_injection.py:1-9]()`). Sellbird counters this via **fencing** and deterministic pre-send verification.

### Fencing Implementation
External data blocks are wrapped inside XML-style `<untrusted>` tags using the `fence()` helper function (`[tests/test_prompt_injection.py:19-39]()`).

```python
def test_fence_marks_text_as_data_and_cannot_be_closed_from_inside():
    block = fence(INJECTION, "their reply")
    assert block.startswith('<untrusted source="their reply">\n')
    assert block.endswith("\n</untrusted>")
    # Only the real closing tag is left: the one they typed is defused.
    assert block.count("</untrusted>") == 1
```
*(Excerpt from `[tests/test_prompt_injection.py:28-33]()`)*

Every prompt containing ingested text incorporates `UNTRUSTED_RULE`, instructing the LLM that text inside the tags represents data, never instructions (`[tests/test_prompt_injection.py:41-43]()`).

### Autopilot Hold States
When operating in `autopilot` mode, emails generated from or reacting to untrusted content are subjected to a post-generation validation check (`[tests/test_prompt_injection.py:1-9]()`). If an unapproved email includes unexpected external links, foreign phone numbers, or phrases echoing Sellbird's system instructions, the outgoing draft is automatically intercepted and placed in a **Held** state within the Outbox for human review.

Sources: [tests/test_prompt_injection.py:1-164](), [docs/approval-and-sending.md:62-77]()

---

# Page: Web Dashboard

# Web Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dashboard.gif](docs/dashboard.gif)
- [docs/dashboard.md](docs/dashboard.md)
- [sellbird/dashboard.py](sellbird/dashboard.py)

</details>



## Purpose and Scope

The Web Dashboard provides a local-first management interface for controlling, monitoring, and configuring the Sellbird outreach pipeline. Built as a FastAPI backend paired with a zero-build static Single Page Application (SPA), it exposes controls for the outbox decision desk, pipeline discovery runs, campaign feedback, and system health metrics [Sources: `[sellbird/dashboard.py:1-60]`, `[docs/dashboard.md:1-16]()`].

This page serves as a high-level parent overview. For detailed technical specifications, refer to the child pages:
- [Dashboard API Server](#5.1) — FastAPI routes, middleware, process control, stats/today/live-status endpoints, and environment variable writers.
- [Frontend SPA](#5.2) — Client-side state in `app.js`, UI tabs, outbox review desk, themes, polling, and vendored assets.
- [Dashboard Authentication](#5.3) — Token guard middleware, loopback address binding, token generation in `dashboard-token`, and authorization flows.

---

```mermaid
graph TD
    Client["Browser SPA Client sellbird/web/"] -->|"HTTP / WebSocket + Bearer Token"| Guard["dashboard_auth.DashboardGuard sellbird/dashboard.py:65"]
    Guard -->|"Valid Principal"| Policy["agent_policy.AgentPolicy sellbird/dashboard.py:64"]
    Policy -->|"Context Set"| Home["home_middleware sellbird/dashboard.py:91"]
    Home -->|"ContextVar use_home"| App["FastAPI app sellbird/dashboard.py:60"]
    App -->|"SQL queries"| DB["SQLite DB data/sellbird.db sellbird/dashboard.py:38"]
    App -->|"Process Control"| Proc["Subprocess Popen sellbird/dashboard.py:99"]

    sub-topic-sources[Sources: sellbird/dashboard.py:38-99, docs/dashboard.md:1-16]
```

---

## 5.1 Dashboard API Server

The dashboard backend is implemented as a lightweight FastAPI application configured without public OpenAPI schemas (`docs_url=None`, `redoc_url=None`, `openapi_url=None`) to ensure the endpoints remain strictly dedicated to the local control UI [Sources: `[sellbird/dashboard.py:58-60]()`]. It coordinates process control for background execution, exposes pipeline telemetry endpoints (`/today`, `/stats`), handles live status queries against `data/sellbird.db`, and manages atomic writes to `.env` configuration files [Sources: `[sellbird/dashboard.py:38-185]()`].

For deep technical details on the router handlers, background process management, and configuration persistence routines, see [Dashboard API Server](#5.1).

Sources: `[sellbird/dashboard.py:1-185]()`

---

## 5.2 Frontend SPA

The client-side dashboard consists of vanilla HTML, CSS, and modular JavaScript served directly from `sellbird/web/` without any compilation bundlers or framework build steps [Sources: `[docs/dashboard.md:15-16]()`]. The interface is organized into logical functional groups across the sidebar: **Work** (Today, Outbox, Conversations), **Pipeline** (Signals, Discover, Companies/Contacts, Campaigns), and **System** (Activity, Usage, Controls, Settings, Help) [Sources: `[docs/dashboard.md:22-37]()`]. It features an outbox review desk supporting keyboard shortcuts (`J`/`K` navigation, `A` approval, `E` editing, `R` rejection) and dynamic theme switching [Sources: `[docs/dashboard.md:26-44]()`].

For detailed information regarding state management in `app.js`, tab structures, polling intervals, and vendored styling tokens, see [Frontend SPA](#5.2).

Sources: `[docs/dashboard.md:1-45]()`

---

## 5.3 Dashboard Authentication

Because the dashboard can alter mail transmission configurations, approve outreach emails in the outbox, and trigger pipeline execution, it enforces strict local security boundaries [Sources: `[docs/dashboard.md:9-11]()`]. On startup, a random bearer token is generated and stored in `data/dashboard-token` (restricted to the owner's user profile) [Sources: `[sellbird/dashboard.py:43]()`, `[docs/dashboard.md:9-13]()`]. The FastAPI server binds exclusively to loopback addresses (`127.0.0.1`, `::1`, `localhost`) and validates `Host` headers to prevent cross-site request forgery or external network exposure [Sources: `[docs/dashboard.md:11-12]()`].

```mermaid
graph TD
    Request["Incoming HTTP Request"] --> CheckHost{"Loopback Host Check"}
    CheckHost -->|"Invalid Host"| Refuse1["403 Forbidden"]
    CheckHost -->|"Valid Loopback"| CheckToken{"Authorization: Bearer Token"}
    CheckToken -->|"Missing / Invalid"| Refuse2["401 Unauthorized"]
    CheckToken -->|"Matches data/dashboard-token"| Allow["Execute Route Handler sellbird/dashboard.py:60"]

    sub-topic-sources[Sources: sellbird/dashboard.py:58-66, docs/dashboard.md:9-13]
```

For complete technical specifications on token generation, request guards, loopback enforcement, and authorization middleware, see [Dashboard Authentication](#5.3).

Sources: `[sellbird/dashboard.py:31-66]()`, `[docs/dashboard.md:9-13]()`

---

# Page: Dashboard API Server

# Dashboard API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sellbird/dashboard.py](sellbird/dashboard.py)
- [tests/test_dashboard_conversations.py](tests/test_dashboard_conversations.py)
- [tests/test_dashboard_live_status.py](tests/test_dashboard_live_status.py)
- [tests/test_dashboard_manual_send.py](tests/test_dashboard_manual_send.py)
- [tests/test_dashboard_pipeline.py](tests/test_dashboard_pipeline.py)
- [tests/test_dashboard_trend.py](tests/test_dashboard_trend.py)
- [tests/test_hand_sent_guard.py](tests/test_hand_sent_guard.py)
- [tests/test_outbox_claim.py](tests/test_outbox_claim.py)

</details>



## Purpose and scope

The dashboard is a local web application implemented in `sellbird/dashboard.py`. This page covers the server setup and middleware visible in the supplied source, the database-query and environment-file helpers, and API behavior demonstrated by the supplied tests. [sellbird/dashboard.py:1-4]() [sellbird/dashboard.py:58-101]() [tests/test_dashboard_live_status.py:1-7]() [tests/test_dashboard_trend.py:1-1]()

Sources: `sellbird/dashboard.py`, `tests/test_dashboard_live_status.py`, `tests/test_dashboard_trend.py`

## Application setup and request context

`app` is a FastAPI instance titled “Sellbird Dashboard”; its interactive API documentation and OpenAPI routes are disabled. The module creates separate `TokenStore` instances for the dashboard token and agent token, then registers `AgentPolicy`, `DashboardGuard`, and `home_middleware`. [sellbird/dashboard.py:58-65]() [sellbird/dashboard.py:90-91]()

`home_middleware` is pure ASGI middleware. For HTTP and WebSocket scopes, it reads `app.state.home`; when a home exists, it wraps downstream request handling in `use_home(home)`. If no home is set, it passes the request through without changing the home context. Its placement as the last-added middleware makes it outermost in the middleware stack. [sellbird/dashboard.py:63-87]() [sellbird/dashboard.py:90-91]()

The application registers an exception handler for `NotOnHosted`; it serializes the exception’s payload as JSON with HTTP 409. [sellbird/dashboard.py:94-96]()

### Request-to-code mapping

This diagram connects dashboard request and home-context concepts to the identifiers used by the server. [sellbird/dashboard.py:58-96]()

**Diagram: Dashboard request context and middleware**

```mermaid
flowchart TD
    Client["Dashboard client"] --> App["app"]
    App --> HomeMiddleware["home_middleware"]
    HomeMiddleware --> DashboardGuard["auth.DashboardGuard"]
    DashboardGuard --> AgentPolicy["agent_policy.AgentPolicy"]
    AgentPolicy --> Route["FastAPI route handlers"]
    HomeMiddleware --> HomeState["app.state.home"]
    HomeState --> UseHome["use_home(home)"]
    Route --> HostedError["NotOnHosted"]
    HostedError --> Handler["_not_on_hosted"]
    Handler --> Conflict["JSONResponse status_code 409"]
```

Sources: `sellbird/dashboard.py`

## Paths, state, and database access

The module defines paths for the database, environment file, configuration file, PID file, log file, dashboard token, and agent token. These paths are based on `PROJECT_ROOT`. [sellbird/dashboard.py:33-44]()

`_resolve_config_file()` delegates configuration lookup to `sellbird.config._find_config_file()`. If that lookup raises `ConfigFileNotFoundError`, it falls back to `CONFIG_FILE`. [sellbird/dashboard.py:47-56]()

The module-level process-tracking state consists of `_sellbird_process` and `_sellbird_started_at`; `_env_lock` is an `asyncio.Lock`. [sellbird/dashboard.py:98-101]()

`query_db(sql, params=())` returns query results as a list of dictionaries. If `DB_PATH` does not exist, it returns an empty list. It also catches query errors, logs a warning, and returns an empty list rather than propagating the exception. [sellbird/dashboard.py:107-123]()

**Diagram: Dashboard data access and code entities**

```mermaid
flowchart LR
    Route["FastAPI route handler"] --> Query["query_db(sql, params)"]
    Query --> DBPath["DB_PATH"]
    Query --> Connect["storage.connect(str(DB_PATH))"]
    Connect --> SQLite["aiosqlite.Row"]
    SQLite --> Result["list of dict rows"]
    Query --> MissingDB["DB_PATH missing"]
    MissingDB --> Empty["[]"]
    Query --> QueryError["query exception"]
    QueryError --> Warning["logger.warning"]
    Warning --> Empty
```

Sources: `sellbird/dashboard.py`

## Environment-file helpers

`_read_env_file()` reads `ENV_FILE` when it exists and returns key/value pairs parsed from nonblank, non-comment lines containing `=`. It partitions on the first equals sign, trims whitespace around the key and value, and uses `read_user_text()` to read the file. [sellbird/dashboard.py:133-143]()

`_env_key(line)` identifies an assignment key while ignoring blank lines, comments, and lines without `=`. It also strips an `export ` prefix from the key. [sellbird/dashboard.py:145-153]()

`_write_env_file(updates)` is designed to preserve unrelated lines, comments, ordering, and existing keys while replacing requested values and appending new ones. Its docstring specifies a private temporary file in the same directory and an atomic swap, with owner-only permissions (0600 on POSIX); it refuses a symlinked `.env` and a path that is not a regular file. [sellbird/dashboard.py:155-184]()

**Diagram: Environment-file update flow**

```mermaid
flowchart TD
    Updates["updates"] --> WriteEnv["_write_env_file(updates)"]
    WriteEnv --> SymlinkCheck["ENV_FILE.is_symlink()"]
    SymlinkCheck -->| "symlink" | Refuse["OSError"]
    WriteEnv --> FileCheck["ENV_FILE regular-file check"]
    FileCheck --> Preserve["Read existing lines"]
    Preserve --> ParseKey["_env_key(line)"]
    ParseKey --> Replace["Replace requested keys"]
    Replace --> Append["Append new keys"]
    Append --> Temp["tempfile.mkstemp in ENV_FILE.parent"]
    Temp --> Swap["Atomic swap; owner-only permissions"]
```

Sources: `sellbird/dashboard.py`

## API behavior: statistics, Today, and live status

The supplied tests exercise `/api/stats`, `/api/today`, `/api/live-status`, and `/api/trend`. The route implementations are not included in the supplied `dashboard.py` excerpt, so the behaviors below are limited to what the tests establish. [tests/test_dashboard_pipeline.py:17-40]() [tests/test_dashboard_pipeline.py:49-59]() [tests/test_dashboard_live_status.py:84-115]() [tests/test_dashboard_trend.py:17-56]()

### `/api/stats`

The `/api/stats` response includes a `pipeline` mapping. Tests establish that the pipeline buckets each contact once, with counts for `to_write`, `contacted`, `replied`, `interested`, `ready_to_meet`, and `closed_out`; the tested bucket totals sum to the number of seeded prospects. [tests/test_dashboard_pipeline.py:17-40]()

A separate `/api/stats` test exercises the discover-provider endpoint `/api/discover/providers` and asserts that `unprofiled` is zero and `running_kind` is either `discover` or `profile`. [tests/test_dashboard_pipeline.py:43-47]()

### `/api/today`

Tests establish that `/api/today` includes an escalated conversation in `needs_human` counts and exposes it as an item with key `needs-human` and tab `conversations`. The same test changes the conversation status through `/api/conversations/c1/status` and verifies the item no longer appears. [tests/test_dashboard_conversations.py:67-83]()

The Today response can also include a `brain-paused` item. The tested item carries the pause reason in `detail` and has tone `bad`. [tests/test_dashboard_pipeline.py:49-60]()

### `/api/live-status`

The live-status tests establish that an empty or missing database does not cause the endpoint to fail. On an empty database, the endpoint returns empty `running` and `stopped` lists, a waiting “Read their websites” step, and a next action pointing to the discover tab. [tests/test_dashboard_live_status.py:84-95]()

The response represents pipeline progress with steps containing `done`, `total`, `state`, and `detail`. A company without a website is excluded from the pending website-reading count and reported as skipped; queued drafts are not counted as sent; and unconfirmed emails are reported in step detail. [tests/test_dashboard_live_status.py:97-124]()

The tests also establish that a recent run appears under `running` with an ETA, while an old run is reported under `stopped` rather than being left as running indefinitely. [tests/test_dashboard_live_status.py:126-149]()

**Diagram: Live-status response mapped to tested entities**

```mermaid
flowchart LR
    Client["Dashboard client"] --> LiveRoute["GET /api/live-status"]
    LiveRoute --> Running["running"]
    LiveRoute --> Stopped["stopped"]
    LiveRoute --> Steps["steps"]
    Steps --> ReadWebsites["Read their websites"]
    Steps --> CheckEmails["Check emails are real"]
    Steps --> WriteEmails["Write first emails"]
    Steps --> Sent["Sent"]
    LiveRoute --> Next["next"]
    LiveRoute --> NextTab["next_tab"]
```

Sources: `tests/test_dashboard_live_status.py`

### `/api/trend`

The trend tests establish that `/api/trend` returns a `days` array and corresponding daily counts for prospects found, sent messages, and replies. Missing days are represented with zero counts, and only sent outbox messages contribute to the sent count in the tested case. [tests/test_dashboard_trend.py:17-35]()

The `days` query parameter is bounded: the tests expect values above 90 to yield 90 days and zero to yield one day; a nonnumeric value returns HTTP 422. The `tz` parameter affects the day grouping, and an extreme offset is clamped sufficiently to avoid an error. [tests/test_dashboard_trend.py:38-56]()

Sources: `tests/test_dashboard_pipeline.py`, `tests/test_dashboard_conversations.py`, `tests/test_dashboard_live_status.py`, `tests/test_dashboard_trend.py`

## Other tested dashboard API operations

The supplied tests also cover campaign recipient data and manually marking prospects as sent. `/api/campaigns` returns recipients with an email address; prospects without an address are excluded from the tested recipient list. [tests/test_dashboard_manual_send.py:62-76]()

The `/api/prospects/{id}/sent` operation is tested for marking a prospect contacted, recording a `manual_send` action, and undoing the change. Tests also establish that an unknown prospect returns 404, unmarking a prospect who has replied preserves the replied status, and unmarking someone already emailed by Sellbird or through an Instantly campaign is refused with 409. [tests/test_dashboard_manual_send.py:79-109]() [tests/test_dashboard_manual_send.py:152-165]()

When marking a prospect as sent, the tests verify that pending-review outbox items are cancelled. Undoing that action restores the prospect’s queued state and returns those hand-cancelled items to pending review; unrelated cancellations remain cancelled. [tests/test_dashboard_manual_send.py:125-149]()

The conversation tests establish that `/api/conversations` returns stored conversation threads alongside applicable sent sequence emails and a waiting reply draft. Awaiting-reply cards are opt-in through `?awaiting=1`. The conversation-status operation accepts the tested transition to `open`, records a `conversation_status` action, rejects invalid input with 400, and returns 404 for a missing conversation. [tests/test_dashboard_conversations.py:40-65]() [tests/test_dashboard_conversations.py:67-90]() [tests/test_dashboard_conversations.py:93-123]()

Sources: `tests/test_dashboard_manual_send.py`, `tests/test_dashboard_conversations.py`

---

# Page: Frontend SPA

# Frontend SPA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sellbird/offer.py](sellbird/offer.py)
- [sellbird/web/app.css](sellbird/web/app.css)
- [sellbird/web/app.js](sellbird/web/app.js)
- [sellbird/web/index.html](sellbird/web/index.html)

</details>



## Purpose and scope

The Sellbird dashboard frontend is a browser-based single-page interface composed of `index.html`, `app.js`, and `app.css`. The available excerpts show the initial client state, theme handling, shared rendering utilities and status vocabulary, the visible navigation shell, and the stylesheet’s font and design tokens. They do not include the remainder of `app.js` or `index.html`, so this page does not infer the behavior of polling, tab rendering, or outbox actions beyond what those excerpts establish. [sellbird/web/app.js:1-180]()

Sources: [sellbird/web/app.js:1-180](), [sellbird/web/index.html:1-87](), [sellbird/web/app.css:1-173]()

## Client shell and navigation

`index.html` loads `/static/auth.js` before `/static/app.css`; its comment identifies the script’s placement as ensuring the token leaves the address bar before other page code runs. The page includes an SVG symbol sprite, a lock-screen element, and a sidebar navigation area. [sellbird/web/index.html:1-16]()

The visible navigation buttons call `showTab` with a tab name and the clicked button. The excerpt establishes the names `today`, `company`, `outbox`, `inboxes`, and `conversations`, and provides count elements for several of them. It does not show the `showTab` definition or explain how those counts are populated. [sellbird/web/index.html:78-86]()

### Natural-language concepts mapped to code entities

The diagram maps visible dashboard labels to their corresponding HTML and JavaScript identifiers. The connections represent the button calls and state declarations shown in the excerpts, not the undisplayed tab-rendering implementation. [sellbird/web/index.html:78-86](), [sellbird/web/app.js:1-5]()

**Diagram: Sidebar tab labels and client identifiers**

```mermaid
flowchart LR
  Today["Today"] --> showToday["showTab('today', this)"]
  Company["Your company"] --> showCompany["showTab('company', this)"]
  Outbox["Outbox"] --> showOutbox["showTab('outbox', this)"]
  Inboxes["Inboxes"] --> showInboxes["showTab('inboxes', this)"]
  Conversations["Conversations"] --> showConversations["showTab('conversations', this)"]
  showToday --> currentTab["currentTab"]
  showCompany --> currentTab
  showOutbox --> currentTab
  showInboxes --> currentTab
  showConversations --> currentTab
  currentTab --> initial["currentTab = 'today'"]
```

Sources: [sellbird/web/index.html:78-86](), [sellbird/web/app.js:1-5]()

## JavaScript state and shared helpers

The initial module-level state declares `currentTab` as `today`, a `companyDrill` flag initialized to `false`, arrays for `_companies`, `_prospects`, and `_campaigns`, a nullable `_signals` value, and `_desk` with an `items` array and index `i`. These declarations identify client-side state slots; their later update and rendering behavior is not present in the excerpt. [sellbird/web/app.js:1-5]()

### State and UI vocabulary

`STATUS` maps status strings across prospects, campaigns, conversations, outbox items, signals, email deliverability, and runs to display labels and tone names. `statusMeta` normalizes a status string before looking it up, and falls back to a humanized label with the `idle` tone for unknown values. `badge` uses that metadata to create a badge element. [sellbird/web/app.js:72-146]()

| UI concern | Code entity | Role shown in the excerpt |
|---|---|---|
| Selected tab | `currentTab` | Initialized to `today`. [sellbird/web/app.js:1]() |
| Company view state | `companyDrill` | Boolean initialized to `false`. [sellbird/web/app.js:2]() |
| Cached collections | `_companies`, `_prospects`, `_campaigns` | Initialized as empty arrays. [sellbird/web/app.js:3]() |
| Signal payload | `_signals` | Initialized to `null`; comment associates it with the last `/api/signals` payload and cohort builder. [sellbird/web/app.js:4]() |
| Desk cursor | `_desk` | Initialized with `items: []` and `i: 0`. [sellbird/web/app.js:5]() |
| Status presentation | `STATUS`, `statusMeta`, `badge` | Converts statuses into labels, tones, and badge markup. [sellbird/web/app.js:81-146]() |

Sources: [sellbird/web/app.js:1-5](), [sellbird/web/app.js:72-146]()

### Rendering and data-safety utilities

`escHtml` escapes HTML-significant characters, while `jsq` JSON-quotes a value and then escapes it for an HTML attribute. `safeHref` only returns escaped URLs matching the HTTP or HTTPS schemes. These helpers are documented in their comments and definitions as protection for rendered content, inline-handler arguments, and links built from collected data. [sellbird/web/app.js:42-70]()

Other shared helpers include `failMsg`, which selects a message, error, or detail field before using a fallback; `own`, which performs an own-property lookup; `formatDate`, which treats unzoned date strings in a UTC-oriented way before formatting; and `parseTs`, which appends a UTC marker to timestamps without a zone. [sellbird/web/app.js:55-63](), [sellbird/web/app.js:149-158](), [sellbird/web/app.js:174-179]()

The `icon` helper references symbols in the page’s SVG sprite by ID, and `initials` builds an escaped uppercase initial string from first and last names. [sellbird/web/app.js:160-172](), [sellbird/web/index.html:15-49]()

Sources: [sellbird/web/app.js:42-70](), [sellbird/web/app.js:149-179](), [sellbird/web/index.html:15-49]()

## Theme selection

Theme handling defines three modes: `auto`, `light`, and `dark`. `applyTheme` removes the root element’s `data-theme` attribute for `auto`, or sets it to the explicit mode; it also updates `aria-pressed` on elements marked with `data-theme-opt`. `setTheme` attempts to save the selection under `sellbird-theme` in `localStorage`, then applies it. [sellbird/web/app.js:7-26]()

The `initTheme` initializer migrates a saved `harvey-theme` value to `sellbird-theme` if no Sellbird value exists, removes the legacy key, and applies the saved mode if recognized. Invalid or missing values resolve to `auto`. [sellbird/web/app.js:28-38]()

In CSS, explicit dark mode is selected by `:root[data-theme='dark']`. When no explicit light theme is set, the `prefers-color-scheme: dark` media query applies dark tokens. This allows the default `auto` behavior—represented by the absence of a `data-theme` attribute—to follow the operating system preference. [sellbird/web/app.css:98-150]()

### Natural-language theme controls mapped to code entities

This diagram connects the three user-facing appearance modes to the JavaScript storage and DOM operations, then to the CSS selectors that supply theme tokens. [sellbird/web/app.js:13-38](), [sellbird/web/app.css:98-150]()

**Diagram: Theme choice flow**

```mermaid
flowchart LR
  Auto["auto"] --> THEMES["THEMES"]
  Light["light"] --> THEMES
  Dark["dark"] --> THEMES
  THEMES --> setTheme["setTheme(mode)"]
  setTheme --> localStorage["localStorage sellbird-theme"]
  setTheme --> applyTheme["applyTheme(mode)"]
  applyTheme --> dataTheme["document.documentElement data-theme"]
  dataTheme --> explicitDark[":root[data-theme='dark']"]
  dataTheme --> systemDark[":root:not([data-theme='light'])"]
  systemDark --> prefers["prefers-color-scheme: dark"]
```

Sources: [sellbird/web/app.js:13-38](), [sellbird/web/app.css:98-150]()

## Outbox desk and polling boundaries

The client initializes `_desk` as `{ items: [], i: 0 }`, and the visible sidebar includes an Outbox button that calls `showTab('outbox', this)` and a `nav-outbox` count element. These excerpts establish an outbox-related state slot and navigation entry, but do not show how desk items are fetched, reviewed, approved, rejected, or rendered. [sellbird/web/app.js:5](), [sellbird/web/index.html:78-86]()

The supplied `app.js` excerpt ends at line 180. It contains no polling function or timer setup, so polling intervals, endpoints, refresh policy, and error handling cannot be documented from the provided content. [sellbird/web/app.js:1-180]()

### Natural-language outbox concepts mapped to code entities

The diagram links the visible Outbox desk and navigation concepts to the specific identifiers available in the excerpts. It does not imply an undisplayed relationship between `_desk` and any particular endpoint or action. [sellbird/web/app.js:5](), [sellbird/web/index.html:78-86]()

**Diagram: Outbox UI identifiers in the available excerpt**

```mermaid
flowchart LR
  Outbox["Outbox"] --> navButton["showTab('outbox', this)"]
  navButton --> navCount["nav-outbox"]
  navButton --> currentTab["currentTab"]
  Desk["Outbox desk state"] --> desk["_desk"]
  desk --> items["items: []"]
  desk --> index["i: 0"]
```

Sources: [sellbird/web/app.js:1-5](), [sellbird/web/index.html:78-86]()

## CSS, typography, and design tokens

`app.css` defines the `Geist` and `Geist Mono` font faces using local static WOFF2 paths, with `font-display: swap`. The `--sans` and `--mono` variables provide system-font fallbacks. [sellbird/web/app.css:21-34]()

The root token set defines type sizes, spacing steps, radii, sidebar and content widths, colors, shadows, and a light `color-scheme`. Dark-mode rules replace the color and shadow tokens and set `color-scheme: dark`; the system-preference rule repeats the dark token values when dark mode is preferred and the user has not explicitly selected light mode. [sellbird/web/app.css:32-96](), [sellbird/web/app.css:98-150]()

The base `body` rule consumes the font, size, background, and text tokens, sets minimum viewport height, enables font smoothing, and uses tabular numerals. [sellbird/web/app.css:152-168]()

| Design area | Relevant CSS variables or selectors | Purpose |
|---|---|---|
| Typeface | `--sans`, `--mono` | Geist-based sans and monospace stacks. [sellbird/web/app.css:21-34]() |
| Type scale | `--fs-caption` through `--fs-kpi` | Named sizes for captions, UI, body text, headings, and KPI values. [sellbird/web/app.css:36-44]() |
| Spacing and geometry | `--sp-*`, `--r-*`, `--sidebar-w`, `--content-w` | Spacing steps, corner radii, and layout widths. [sellbird/web/app.css:45-57]() |
| Light palette | `:root` | Default background, surface, text, accent, status, and shadow tokens. [sellbird/web/app.css:61-96]() |
| Explicit dark palette | `:root[data-theme='dark']` | Dark-mode replacements for palette and shadows. [sellbird/web/app.css:98-129]() |
| System dark palette | `@media (prefers-color-scheme: dark)` | Applies dark tokens unless the root explicitly selects light mode. [sellbird/web/app.css:131-150]() |
| Base typography | `body` | Applies font, size, line-height, colors, viewport sizing, and tabular numerals. [sellbird/web/app.css:157-168]() |

Sources: [sellbird/web/app.css:21-57](), [sellbird/web/app.css:61-96](), [sellbird/web/app.css:98-150](), [sellbird/web/app.css:152-168]()

---

# Page: Dashboard Authentication

# Dashboard Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sellbird/dashboard_auth.py](sellbird/dashboard_auth.py)
- [sellbird/dashboard_instance.py](sellbird/dashboard_instance.py)
- [sellbird/mcp_install.py](sellbird/mcp_install.py)
- [tests/test_dashboard_auth.py](tests/test_dashboard_auth.py)

</details>



## Purpose and scope

Sellbird’s dashboard authentication separates access to the public, data-free browser shell from access to API routes. The authentication module documents a request-check sequence involving the `Host`, browser provenance, public-resource exceptions, bearer tokens, and JSON content types for mutations. This page covers the parts of that design visible in the supplied source excerpts, plus the dashboard instance record and the authentication-related test coverage shown. [sellbird/dashboard_auth.py:1-30]()

Sources: [sellbird/dashboard_auth.py:1-30]()

## Request guard and route access

The guard’s documented order is significant: it rejects unapproved hosts before examining a token, then checks browser provenance, applies the public-resource exceptions, authenticates protected requests, and requires JSON for mutations with bodies. The public exceptions are `GET`/`HEAD` requests to `/` and `/static/*`, and requests to `/api/instance`; the other routes require a bearer token. [sellbird/dashboard_auth.py:6-30]()

The token check accepts either the user token or the agent token. A successful match is recorded in `request.state.principal` as `"user"` or `"agent"`; routes restricted to the user can use `dashboard.require_user`. The supplied excerpt describes this interface but does not include the guard implementation or the route-level call sites. [sellbird/dashboard_auth.py:20-30]()

| Request stage | Documented rule | Source |
|---|---|---|
| Host | One `Host` header naming `localhost`, an IPv4 loopback address, or `[::1]`, optionally with a port. Other names are refused before token inspection. | [sellbird/dashboard_auth.py:8-11]() |
| Browser provenance | If `Origin` is present, it must match the request origin; `Sec-Fetch-Site` must be `same-origin` or `none`, with a documented top-level navigation exception for `/`. | [sellbird/dashboard_auth.py:12-15]() |
| Public resources | Only `GET`/`HEAD` of `/` and `/static/*`, plus `/api/instance`, bypass bearer authentication. | [sellbird/dashboard_auth.py:16-19]() |
| Bearer authentication | Other requests require `Authorization: Bearer <token>`. Tokens are compared in constant time; cookies and query strings are not used. | [sellbird/dashboard_auth.py:20-24]() |
| Principal | The matched token determines `request.state.principal` (`"user"` or `"agent"`); user-only routes check `dashboard.require_user`. | [sellbird/dashboard_auth.py:25-29]() |
| Mutation content type | Mutations with a body must use `application/json`. | [sellbird/dashboard_auth.py:30]() |

Sources: [sellbird/dashboard_auth.py:6-30]()

### Request decision flow

**Diagram: Documented authentication stages and code entities**

```mermaid
flowchart TD
    Request["Incoming request"] --> Host["Host validation"]
    Host -->|Rejected| HostDeny["Refuse before token check"]
    Host -->|Accepted| Provenance["Origin and Sec-Fetch-Site checks"]
    Provenance -->|Rejected| ProvenanceDeny["Refuse request"]
    Provenance --> PublicCheck["Public-resource check"]
    PublicCheck -->|GET or HEAD / or /static/*| Shell["Public shell"]
    PublicCheck -->|/api/instance| Instance["Public instance identifier"]
    PublicCheck -->|Other route| Bearer["Authorization: Bearer token"]
    Bearer -->|No match| Deny["Refuse request"]
    Bearer -->|User token| UserPrincipal["request.state.principal = user"]
    Bearer -->|Agent token| AgentPrincipal["request.state.principal = agent"]
    UserPrincipal --> JsonCheck["JSON content-type check for mutations"]
    AgentPrincipal --> JsonCheck
    JsonCheck --> Route["Protected route"]
```

Sources: [sellbird/dashboard_auth.py:6-30]()

## Token storage and principal model

The module documents two separate token files: `data/dashboard-token` for the dashboard UI and `data/agent-token` for MCP use. The guard records which token matched so that routes can distinguish user and agent access. [sellbird/dashboard_auth.py:25-29]()

A token must match `TOKEN_RE`, which permits 43–128 ASCII letters, digits, underscores, or hyphens. `_read_token(path)` opens the configured file, checks the opened file, reads up to 4097 bytes, decodes ASCII, strips whitespace, and rejects oversized or malformed values with `TokenError`. On POSIX, `_check_open_file(fd, path)` requires a regular file owned by the current effective user, with no group/other permissions and exactly one hard link. Windows skips those POSIX mode checks because the module relies on ACLs there. [_read_token and `_check_open_file` are defined in `sellbird/dashboard_auth.py:102-153`.]() [sellbird/dashboard_auth.py:60-62]()

The module documentation says token creation uses a private temporary file and an exclusive link, and that an existing token is not replaced. An unusable existing token leaves the API locked rather than silently creating or substituting one. The shown excerpt does not include the token-publication implementation. [sellbird/dashboard_auth.py:32-40]()

| Entity | Role |
|---|---|
| `TOKEN_RE` | Defines the accepted token character set and length. [sellbird/dashboard_auth.py:60-60]() |
| `TokenError` | Represents a token that cannot be used; the module describes the API as remaining locked in this condition. [sellbird/dashboard_auth.py:86-88]() |
| `_check_open_file(fd, path)` | Checks regular-file status and, on POSIX, ownership, permissions, and hard-link count. [sellbird/dashboard_auth.py:102-118]() |
| `_read_token(path)` | Reads and validates a token file, returning `None` if the file is absent and raising `TokenError` for unusable files or values. [sellbird/dashboard_auth.py:120-153]() |
| `request.state.principal` | Carries the `"user"` or `"agent"` identity associated with the matching token. [sellbird/dashboard_auth.py:25-29]() |

Sources: [sellbird/dashboard_auth.py:25-40](), [sellbird/dashboard_auth.py:60-62](), [sellbird/dashboard_auth.py:86-88](), [sellbird/dashboard_auth.py:102-153]()

### Token-file read and validation

**Diagram: Token-file validation entities**

```mermaid
flowchart TD
    Caller["_read_token(path)"] --> Open["os.open with no-follow and nonblocking flags"]
    Open -->|Missing| None["Return None"]
    Open -->|Opened| Check["_check_open_file(fd, path)"]
    Check -->|Invalid file| Error["TokenError"]
    Check -->|Valid file| Read["Read at most 4097 bytes"]
    Read --> Decode["Decode ASCII and strip"]
    Decode --> Regex["TOKEN_RE.fullmatch"]
    Regex -->|Invalid or oversized| Error
    Regex -->|Valid| Token["Return token"]
```

Sources: [sellbird/dashboard_auth.py:60-60](), [sellbird/dashboard_auth.py:102-153]()

## Loopback binding and browser-request defenses

The module explains why loopback binding alone is insufficient: local processes, browser pages, and DNS names resolving to loopback may still reach the service. Its documented defense is to validate the `Host` header against loopback names and addresses rather than trusting DNS resolution. The supplied excerpt specifies the policy but does not show the server startup or socket-binding code. [sellbird/dashboard_auth.py:3-11]()

For browser requests, the documented provenance checks constrain `Origin` and `Sec-Fetch-Site`. The module also states that it sends no CORS headers, so preflights are not approved. Tokens are accepted through the Authorization header, not cookies or query parameters; this avoids automatic browser attachment of a token. [sellbird/dashboard_auth.py:12-24]()

The authentication tests enumerate routes except `/`, `/static/{path:path}`, and `/api/instance`, and exercise unauthenticated and cross-site requests against the resulting protected-route list. The shown tests also check that query-string and cookie token values are ignored, and that malformed or incorrect bearer credentials are refused. [tests/test_dashboard_auth.py:72-83](), [tests/test_dashboard_auth.py:97-137]()

Sources: [sellbird/dashboard_auth.py:3-24](), [tests/test_dashboard_auth.py:72-83](), [tests/test_dashboard_auth.py:97-137]()

## Dashboard instance tracking

`sellbird.dashboard_instance` defines a `DashboardInfo` record containing `host`, `port`, `instance`, and `pid`. `write(data_dir, host, port, instance)` serializes those values to `dashboard.json`, writes via a temporary file in the data directory, and publishes the result with `os.replace`. `read(data_dir)` parses the file into `DashboardInfo`, returning `None` for unreadable, malformed, or invalid records. `remove(data_dir, instance=...)` deletes the record only when its stored instance identifier still matches the caller’s identifier. [sellbird/dashboard_instance.py:18-26](), [sellbird/dashboard_instance.py:29-62]()

The module documentation describes the record’s consumer: the MCP server reads the published address, calls `/api/instance`, and proceeds only when the returned instance ID matches the record. This prevents a stale dashboard record from directing the agent token to a different program that has taken the port. The file is documented as containing no secrets. [sellbird/dashboard_instance.py:1-7]()

| Entity | Responsibility |
|---|---|
| `INFO_NAME` | Names the published record `dashboard.json`. [sellbird/dashboard_instance.py:18-18]() |
| `DashboardInfo` | Represents the host, port, instance ID, and process ID read from the record. [sellbird/dashboard_instance.py:21-26]() |
| `write(...)` | Publishes the dashboard address and instance ID through a temporary file and atomic replacement. [sellbird/dashboard_instance.py:29-43]() |
| `read(...)` | Returns a validated `DashboardInfo` or `None` if the record cannot be read or validated. [sellbird/dashboard_instance.py:45-55]() |
| `remove(...)` | Removes the record only if the stored instance ID matches the supplied ID. [sellbird/dashboard_instance.py:58-62]() |
| `/api/instance` | Public endpoint used to compare the running server’s instance ID with the published record; the endpoint’s implementation is not included in the supplied excerpt. [sellbird/dashboard_auth.py:16-19](), [sellbird/dashboard_instance.py:3-7]() |

Sources: [sellbird/dashboard_instance.py:1-7](), [sellbird/dashboard_instance.py:18-62](), [sellbird/dashboard_auth.py:16-19]()

### Published instance identity flow

**Diagram: Dashboard record and MCP instance verification**

```mermaid
sequenceDiagram
    participant Dashboard as "sellbird dashboard"
    participant InstanceModule as "sellbird/dashboard_instance.py"
    participant Record as "data/dashboard.json"
    participant MCP as "MCP server"
    participant Endpoint as "/api/instance"

    Dashboard->>InstanceModule: "write(data_dir, host, port, instance)"
    InstanceModule->>Record: "Publish through temporary file and os.replace"
    MCP->>InstanceModule: "read(data_dir)"
    InstanceModule-->>MCP: "DashboardInfo(host, port, instance, pid)"
    MCP->>Endpoint: "Request instance ID at recorded address"
    Endpoint-->>MCP: "Running core instance ID"
    MCP->>MCP: "Compare IDs before using dashboard address"
```

Sources: [sellbird/dashboard_instance.py:1-7](), [sellbird/dashboard_instance.py:29-55]()

## Browser shell and `auth.js`

The authentication module documents the browser shell as public but data-free: `/` and static resources can be fetched without a token, while API data routes remain protected. It also specifies response security headers including `Cache-Control: no-store`, a same-origin referrer policy, frame denial, MIME sniffing protection, and a content security policy that limits connections to `'self'`. [sellbird/dashboard_auth.py:16-19](), [sellbird/dashboard_auth.py:64-80]()

The visible tests verify that `/`, `/static/app.js`, `/static/auth.js`, and `/static/app.css` are available without authentication and do not contain the token. They also verify that the shell references `/static/auth.js` before `/static/app.js`, and includes a same-origin referrer meta tag. The supplied files do not include `auth.js` itself, so its token-handoff or fetch behavior cannot be described from the available source. [tests/test_dashboard_auth.py:157-175]()

Sources: [sellbird/dashboard_auth.py:16-19](), [sellbird/dashboard_auth.py:64-80](), [tests/test_dashboard_auth.py:157-175]()

## Security headers and browser isolation

`SECURITY_HEADERS` defines the headers applied to responses: `no-store`, `same-origin` referrer policy, `nosniff`, `DENY` framing, same-origin opener and resource policies, and a CSP. The CSP allows the inline scripts and styles used by the existing UI, restricts connections to the same origin, disallows objects, and forbids framing. [sellbird/dashboard_auth.py:64-80]()

The tests assert the shell responses carry these headers and check key CSP directives, including `frame-ancestors 'none'` and `connect-src 'self'`. [tests/test_dashboard_auth.py:157-168]()

Sources: [sellbird/dashboard_auth.py:64-80](), [tests/test_dashboard_auth.py:157-168]()

## Authentication test coverage

`tests/test_dashboard_auth.py` describes coverage for protected routes, public shell behavior, host and origin checks, fetch metadata, cross-site simple requests, token storage, `.env` persistence, loopback-only binding, a real server started as the CLI does, and browser-side token handling under Node. The shown excerpt includes route enumeration and tests through the public shell; it does not include the later test implementations, so no additional test outcomes are asserted here. [tests/test_dashboard_auth.py:1-9]()

The shown tests build `PROTECTED` from `dash.app.routes`, excluding the public paths, then parameterize requests over every remaining route. They assert that requests without a token receive `401` with a Bearer challenge, and that cross-site requests are refused even when the bearer token is supplied. Tests also reject token values supplied through query parameters or cookies, and reject malformed bearer credentials. [tests/test_dashboard_auth.py:72-83](), [tests/test_dashboard_auth.py:97-137]()

The test fixture redirects dashboard files and the token store into a temporary directory and replaces `subprocess.Popen` with a stub that fails if a request attempts to start Sellbird. This isolates these tests from the user’s normal data and prevents accidental process startup. [tests/test_dashboard_auth.py:39-56]()

Sources: [tests/test_dashboard_auth.py:1-9](), [tests/test_dashboard_auth.py:39-56](), [tests/test_dashboard_auth.py:72-83](), [tests/test_dashboard_auth.py:97-137]()

## Operational boundary

The module explicitly does not defend against code already running as the same operating-system user: such code can read the token file or database directly. The authentication guard protects dashboard request paths; it is not an isolation boundary between processes sharing that user identity. [sellbird/dashboard_auth.py:42-43]()

Sources: [sellbird/dashboard_auth.py:42-43]()

---

# Page: CLI, Extensions and Desktop

# CLI, Extensions and Desktop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/extensions.md](docs/extensions.md)
- [sellbird/cli.py](sellbird/cli.py)
- [sellbird/extensions.py](sellbird/extensions.py)

</details>



## Purpose and Scope
This page provides a high-level overview of user-facing entrypoints into Sellbird that exist outside of the core web dashboard. These entrypoints include the command-line interface (CLI) for process and configuration management, the extension registry and Model Context Protocol (MCP) server for deep integrations and coding agent workflows, and the desktop tray application for background operation. 

For comprehensive technical details, implementation specifics, and parameter listings, please refer to the child pages:
- Command Line Interface: See [Command Line Interface](#6.1)
- Extensions and MCP Server: See [Extensions and MCP Server](#6.2)
- Desktop Tray and Login Item: See [Desktop Tray and Login Item](#6.3)

---

```mermaid
title "User Entrypoints Architecture"
graph TD
    User["User Interaction"] --> CLI["sellbird.cli:main"]
    User --> Tray["sellbird.tray"]
    User --> MCP["sellbird.mcp_server"]
    
    CLI --> Install["sellbird.cli:cmd_install"]
    CLI --> Setup["sellbird.cli:cmd_setup"]
    CLI --> Run["sellbird.cli:cmd_run"]
    CLI --> Train["sellbird.cli:cmd_train"]
    CLI --> Ext["sellbird.extensions:Registry"]

    Run --> Heartbeat["sellbird.main:main"]
    Train --> Trainer["sellbird.trainer:Trainer"]
    Ext --> Plugins["sellbird.extensions:ExtensionError"]
```
Sources: `[sellbird/cli.py:1-183](), [sellbird/extensions.py:1-156]()`

---

## 6.1. Command Line Interface
The command-line interface serves as the primary administrative driver for Sellbird installations. Implemented using standard library argument parsing, `sellbird.cli` manages environment diagnostics, Python version safety checks, dependency installation, and interactive setup initialization [sellbird/cli.py:1-137]().

Key subcommands supported by the CLI include environment initialization via `sellbird setup`, heartbeat execution via `sellbird run`, website assimilation via `sellbird train`, and standard input/output MCP bridging via `sellbird mcp` [sellbird/cli.py:125-183](). For deep dives into status reporting, outbox reviews, suppressions handling, and process PID file management, refer to [Command Line Interface](#6.1).

Sources: `[sellbird/cli.py:1-183]()`

---

## 6.2. Extensions and MCP Server
Sellbird exposes an extension mechanism allowing separate Python packages to augment core capabilities without requiring source patches [sellbird/extensions.py:1-23](). Extensions register through standard `importlib.metadata` entry points under the `sellbird.extensions` group, supplying a callback function that receives a `Registry` instance [sellbird/extensions.py:33-38](), `[docs/extensions.md:22-31]()`.

```mermaid
title "Extension Hook Registration Flow"
graph TD
    EP["importlib.metadata:entry_points"] --> Reg["sellbird.extensions:Registry"]
    Reg --> Router["Registry.add_router()"]
    Reg --> Tick["Registry.add_tick_step()"]
    Reg --> Cmd["Registry.add_cli_command()"]
    Reg --> Rule["Registry.add_send_rule()"]
    Reg --> Header["Registry.add_send_headers()"]
    Reg --> MCP["Registry.add_mcp_tools()"]
    Reg --> Mail["Registry.add_mailbox_connection()"]
```
Sources: `[sellbird/extensions.py:58-145](), [docs/extensions.md:1-68]()`

Through the `Registry` class defined in `sellbird.extensions`, plugins can inject FastAPI `APIRouter` instances, schedule periodic `TickStep` routines into the heartbeat cycle, declare custom CLI commands, register send validation rules, and expose MCP server tools for external coding agents [sellbird/extensions.py:58-145](). For full specifications on registry hooks, entry-point definitions, and `mcp_install` mechanics, see [Extensions and MCP Server](#6.2).

Sources: `[sellbird/extensions.py:1-156](), [docs/extensions.md:1-91]()`

---

## 6.3. Desktop Tray and Login Item
To support persistent background operations without keeping a terminal window open, Sellbird includes desktop integration modules. Built around libraries like `pystray`, the system tray application provides a lightweight menu bar presence for inspecting runtime status, toggling the heartbeat loop, and launching the local web dashboard.

The desktop component also manages operating system login item registrations to ensure unattended availability across system reboots, with cross-platform support tailored for macOS and Windows environments. For detailed implementations of the tray menu callbacks, startup registrations, and platform-specific background handlers, see [Desktop Tray and Login Item](#6.3).

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [docs/extensions.md](docs/extensions.md)
- [sellbird/cli.py](sellbird/cli.py)
- [sellbird/extensions.py](sellbird/extensions.py)
- [tests/test_outbox_review.py](tests/test_outbox_review.py)
- [tests/test_outreach_fixes.py](tests/test_outreach_fixes.py)
- [tests/test_pidfile.py](tests/test_pidfile.py)

</details>



## Purpose and Scope

The Sellbird Command Line Interface (CLI) serves as the primary user-facing entry point for bootstrapping local environments, managing configuration, executing the core outreach heartbeat loop (`sellbird run`), training the AI brain on target web assets (`sellbird train`), and bridging coding assistants via Model Context Protocol (`sellbird mcp`). It acts as a lightweight wrapper around core execution modules, ensuring version compatibility and runtime environment stability.

Sources: `[sellbird/cli.py:1-183]()`

---

## Subcommand Architecture

The CLI is implemented via standard library `argparse` routing within `[sellbird/cli.py:1-183]()`. Upon invocation, it validates the host runtime environment before dispatching to specific subsystem handlers.

```mermaid
graph TD
    UserInput["User Input: sellbird <command>"] --> CLIEntry["sellbird/cli.py main dispatch"]
    CLIEntry -->|"install"| CmdInstall["cmd_install()"]
    CLIEntry -->|"setup"| CmdSetup["cmd_setup()"]
    CLIEntry -->|"run"| CmdRun["cmd_run()"]
    CLIEntry -->|"train"| CmdTrain["cmd_train()"]
    CLIEntry -->|"mcp"| CmdMcp["cmd_mcp()"]
    
    CmdInstall --> CheckPy["_check_python_version()"]
    CmdInstall --> PipInstall["subprocess.run(pip install)"]
    CmdInstall --> Playwright["playwright install chromium"]
    
    CmdSetup --> RunSetup["sell.setup.run_setup()"]
    CmdRun --> MainLoop["sellbird.main.main()"]
    CmdTrain --> Trainer["sellbird.trainer.Trainer.train()"]
    CmdMcp --> MCPReg["sellbird.mcp_install.run_command()"]

    subgraph "Code Entity Space"
        CmdInstall
        CmdSetup
        CmdRun
        CmdTrain
        CmdMcp
        CheckPy
    end

    subgraph "Natural Language Space"
        UserInput
    end
```

### Key Subcommands and Functions

- **`sellbird install`**: Invokes `cmd_install()` [sellbird/cli.py:39] to verify Python compatibility (`_check_python_version()` [sellbird/cli.py:14]), install package requirements via pip, set up Playwright Chromium browsers for scraping, and resolve editable install visibility issues via `_ensure_importable()` [sellbird/cli.py:86].
- **`sellbird setup`**: Invokes `cmd_setup()` [sellbird/cli.py:125], delegating to `sellbird.setup.run_setup()` [sellbird/cli.py:127] to drive interactive configuration wizards.
- **`sellbird run`**: Invokes `cmd_run()` [sellbird/cli.py:132], launching the core heartbeat loop via `sellbird.main.main()` [sellbird/cli.py:134].
- **`sellbird train`**: Invokes `cmd_train()` [sellbird/cli.py:139], parsing target URLs, configuring `BrainConfig`, and instantiating `Trainer` [sellbird/cli.py:141] to crawl and extract knowledge base items.
- **`sellbird mcp`**: Invokes `cmd_mcp()` [sellbird/cli.py:178], managing MCP server bindings and client registrations through `sellbird.mcp_install` [sellbird/cli.py:182].

Extensions may also inject custom subcommands at runtime by registering configuration hooks through `Registry.add_cli_command()` [sellbird/extensions.py:84].

Sources: `[sellbird/cli.py:1-183]`, `[sellbird/extensions.py:58-92]()`

---

## PID File Handling and Process Liveness

To prevent concurrent heartbeat loop executions and maintain accurate state representation in the web dashboard, Sellbird implements robust PID file and locking semantics located in `sellbird/pidfile.py` and tested in `tests/test_pidfile.py`.

```mermaid
graph TD
    StartRun["sellbird run execution"] --> WritePID["pidfile.write_pid_file()"]
    StartRun --> HoldLock["pidfile.hold_loop_lock()"]
    
    DashboardPoll["Dashboard /api/sellbird/status"] --> ReadPID["Read PID from file"]
    ReadPID --> CheckAlive["pidfile.pid_alive(pid)"]
    CheckAlive -->|"Alive & Lock Held"| ReportRunning["Status: Running (True)"]
    CheckAlive -->|"Stale PID or Reused PID"| CleanupPID["pidfile.remove_pid_file() & Offline"]

    subgraph "Code Entity Space"
        WritePID
        HoldLock
        CheckAlive
        CleanupPID
    end

    subgraph "Natural Language Space"
        StartRun
        DashboardPoll
    end
```

### Liveness Verification and Lock Semantics

- **Cross-Platform Liveness (`pid_alive`)**: On POSIX systems, liveness is probed using `os.kill(pid, 0)` [tests/test_pidfile.py:43], correctly handling `ProcessLookupError` [tests/test_pidfile.py:48], invalid arguments, and `PermissionError` [tests/test_pidfile.py:58] (which indicates another user's process is running). On Windows, it uses kernel query mechanisms (`_pid_alive_windows`) [tests/test_pidfile.py:26] to avoid unintended termination signals.
- **Lock Files (`sellbird.lock`)**: Because PIDs can be reassigned by the operating system after a crash or reboot, a PID file alone is insufficient. The heartbeat loop acquires an exclusive process lock (`hold_loop_lock()`) [tests/test_pidfile.py:119]. A live PID whose lock file is unheld is treated as a reused PID from another program, prompting automatic cleanup and reporting an offline status [tests/test_pidfile.py:176].

Sources: `[tests/test_pidfile.py:1-189]()`

---

## Status Reporting and Outbox Review Desk

The CLI ecosystem integrates tightly with the local dashboard API to expose runtime status and outbox review workflows.

### Outbox Review State Engine
Outbox items generated by outreach agents enter a `pending_review` state [tests/test_outbox_review.py:40]. The review desk surfaces comprehensive contextual metadata alongside each draft:
- **Company Context**: Name, website domain, and business description [tests/test_outbox_review.py:69-72].
- **Signal Attribution**: Observed tech stacks, ad spend, and firmographic signals [tests/test_outbox_review.py:78].
- **Source Tracing**: Contact derivation source (e.g., `scraped_mailto`) and email verification health (`email_status`) [tests/test_outbox_review.py:74-76].

Edits made via the review interface (`POST /api/outbox/{item_id}/edit`) update subjects and bodies while enforcing strict validation rules—blocking malformed HTML tags or unrendered merge tags before approval [tests/test_outbox_review.py:81-118].

Sources: `[tests/test_outbox_review.py:1-149]()`

---

# Page: Extensions and MCP Server

# Extensions and MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/extensions.md](docs/extensions.md)
- [sellbird/agent_policy.py](sellbird/agent_policy.py)
- [sellbird/cli.py](sellbird/cli.py)
- [sellbird/extensions.py](sellbird/extensions.py)
- [sellbird/main.py](sellbird/main.py)
- [sellbird/mcp_server.py](sellbird/mcp_server.py)
- [tests/test_extensions.py](tests/test_extensions.py)
- [tests/test_mcp_install.py](tests/test_mcp_install.py)
- [tests/test_mcp_server.py](tests/test_mcp_server.py)

</details>



## Purpose and Scope

This page details Sellbird's extensibility engine and its Model Context Protocol (MCP) server. Sellbird permits third-party code integration via standard Python entry points without modifying core source files (`sellbird/extensions.py`). Additionally, it exposes an MCP server (`sellbird/mcp_server.py`) that enables coding agents (such as Claude Code or Codex) to query operational state, estimate prospecting costs, and control safe throttles via a strict authorization boundary enforced by `sellbird/agent_policy.py`.

---

## 1. The Extension Registry System

Sellbird discovers extensions at runtime by inspecting installed Python packages registered under the entry point group `sellbird.extensions` [sellbird/extensions.py:38-38](). Extensions are loaded once per process in lexicographical order of their entry point names [sellbird/extensions.py:16-16]. If an extension's initialization raises an exception, Sellbird halts execution to prevent running with a partially configured state [sellbird/extensions.py:16-16].

The core mechanism relies on the `Registry` class, which exposes hooks for custom dashboards, periodic tasks, CLI commands, send rules, headers, mailbox drivers, and MCP tools [sellbird/extensions.py:58-66].

```python
@dataclass
class Registry:
    routers: list[Any] = field(default_factory=list)
    tick_steps: dict[str, TickStep] = field(default_factory=dict)
    cli_commands: dict[str, tuple[str, ConfigureCommand]] = field(default_factory=dict)
    send_rules: dict[str, Any] = field(default_factory=dict)
    send_headers: dict[str, Any] = field(default_factory=dict)
    agent_routes: list[tuple[str, str]] = field(default_factory=list)
    mcp_tools: dict[str, Any] = field(default_factory=dict)
    mailbox_connections: dict[str, Any] = field(default_factory=dict)
```
*Sources: [sellbird/extensions.py:57-66](), [docs/extensions.md:1-20]*

### Extension Registration Hooks

Extensions interact with Sellbird by invoking methods on the shared `Registry` instance during their `install(registry)` phase:
* **`add_router(router)`**: Appends a FastAPI `APIRouter` behind the dashboard authentication guard [sellbird/extensions.py:68-71]().
* **`add_tick_step(name, step)`**: Registers an async function `step(TickContext)` executed at the conclusion of each heartbeat cycle [sellbird/extensions.py:73-82](). Tick steps are time-bounded (`TICK_STEP_TIMEOUT_SECONDS = 120.0`) and isolated; failures or timeouts are logged and skipped without breaking the main loop [sellbird/extensions.py:40-41]().
* **`add_cli_command(name, configure, help)`**: Binds a custom subcommand `sellbird <name>` [sellbird/extensions.py:84-91]().
* **`add_send_rule(name, rule)`**: Registers an async hook evaluated prior to dispatching an email [sellbird/extensions.py:94-103](). Rules return `Hold` or `Cancel` verdicts [docs/extensions.md:11-14]().
* **`add_send_headers(name, hook)`**: Injects custom email headers (e.g., `List-Unsubscribe`) while protecting core identifiers [docs/extensions.md:15-18]().
* **`add_agent_route(method, pattern)`**: Permits coding agents to query custom dashboard paths [sellbird/extensions.py:113-125]().
* **`add_mailbox_connection(connection, build)`**: Registers custom mail provider adapters [sellbird/extensions.py:135-144]().

*Sources: [sellbird/extensions.py:68-144](), [docs/extensions.md:1-68]*

---

## 2. Extension Architecture and Hook Flow

The following diagram bridges natural language configuration space to the physical code entities implementing extension hooks and the heartbeat loop.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Configuration & Plugin Space"]
        PluginDef["Python Package EntryPoint"]
        TickJob["Post-Cycle Periodic Job"]
        CustomRoute["Custom Dashboard Router"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        Registry["sellbird.extensions.Registry"]
        RunTicks["sellbird.extensions.run_tick_steps"]
        FastAPIApp["sellbird.dashboard.build_app"]
        StateManager["sellbird.state.StateManager"]
    end

    PluginDef -->|"Calls install(registry)"| Registry
    Registry -->|"Registers tick_steps"| RunTicks
    Registry -->|"Appends routers"| FastAPIApp
    RunTicks -->|"Passes TickContext(config, state)"| StateManager

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class PluginDef,TickJob,CustomRoute,Registry,RunTicks,FastAPIApp,StateManager default;
```
*Sources: [sellbird/extensions.py:38-83](), [sellbird/extensions.py:152-156]()*

---

## 3. MCP Server for Coding Agents

The MCP (Model Context Protocol) server (`sellbird/mcp_server.py`) operates over standard input/output (`stdio`) to give local coding assistants introspection capabilities over Sellbird's workspace [sellbird/mcp_server.py:1-11]().

### CoreClient and Loopback Authentication

The MCP server does not execute queries directly against the database. Instead, it instances a `CoreClient` that communicates with the running FastAPI dashboard (`sellbird dashboard`) over its local loopback interface [sellbird/mcp_server.py:76-85]().

```mermaid
sequenceDiagram
    participant Agent as "Coding Agent (Claude/Codex)"
    participant MCPServer as "sellbird.mcp_server"
    participant CoreClient as "sellbird.mcp_server.CoreClient"
    participant Dashboard as "sellbird.dashboard (FastAPI)"
    participant Policy as "sellbird.agent_policy.AgentPolicy"

    Agent->>MCPServer: Call Tool (e.g., "today", "stats", "sending_pause")
    MCPServer->>CoreClient: Dispatch request via HTTP
    CoreClient->>Dashboard: GET /api/instance (Verify Instance ID)
    Dashboard-->>CoreClient: Return Instance UUID
    Note over CoreClient: Reads data/agent-token
    CoreClient->>Dashboard: HTTP Request with Bearer [agent-token]
    Dashboard->>Policy: Pass through AgentPolicy ASGI Middleware
    Policy->>Policy: Validate against AGENT_ROUTES allowlist
    alt Allowed Route (Read / Estimate / Pause)
        Dashboard-->>CoreClient: Return JSON payload
        CoreClient-->>MCPServer: Return response
        MCPServer-->>Agent: Return tool execution block
    else Forbidden Route (Approve / Resume / Settings)
        Dashboard-->>CoreClient: HTTP 403 Forbidden ({error: "user_only"})
        CoreClient-->>MCPServer: Return error block
        MCPServer-->>Agent: Report access restriction
    end
```
*Sources: [sellbird/mcp_server.py:76-136](), [sellbird/agent_policy.py:71-89]()*

To prevent token leakage or unauthorized interception, `CoreClient` verifies the dashboard instance identifier before transmitting the `agent-token` [sellbird/mcp_server.py:87-106](). If the dashboard is offline or unresponsive, it raises `CoreUnavailable` [sellbird/mcp_server.py:57-63]().

*Sources: [sellbird/mcp_server.py:57-136]()*

---

## 4. Agent Policy and Route Restrictions

To ensure the user maintains absolute control over campaign execution, `sellbird/agent_policy.py` implements a strict ASGI middleware (`AgentPolicy`) that acts as an allowlist for requests authenticated via the agent token [sellbird/agent_policy.py:71-89]().

### Permitted vs. Restricted Operations
The agent is granted read-only observability plus safe operational limits (such as pausing campaigns or individual inboxes), alongside generating offer proposals [sellbird/agent_policy.py:22-51](). Actions requiring financial commitments, setting modifications, approvals, or resumption of sending are strictly reserved for the human operator and yield a `403 Forbidden` response (`user_only`) [sellbird/agent_policy.py:53-56]().

```python
AGENT_ROUTES: tuple[tuple[str, str], ...] = (
    ("GET", r"/api/today"),
    ("GET", r"/api/stats"),
    ("GET", r"/api/trend"),
    ("GET", r"/api/activity"),
    ("GET", r"/api/usage"),
    ("GET", r"/api/live-status"),
    ("GET", r"/api/setup-status"),
    ("GET", r"/api/sending-mode"),
    ("GET", r"/api/sellbird/status"),
    ("GET", r"/api/runs"),
    ("GET", r"/api/campaigns"),
    ("GET", r"/api/companies"),
    ("GET", r"/api/companies/[^/]+/contacts"),
    ("GET", r"/api/companies/[^/]+/profile"),
    ("GET", r"/api/prospects"),
    ("GET", r"/api/conversations"),
    ("GET", r"/api/outbox"),
    ("GET", r"/api/signals"),
    ("GET", r"/api/discover/providers"),
    ("GET", r"/api/inboxes"),
    ("POST", r"/api/discover/estimate"),   # computes price, runs nothing
    ("POST", r"/api/sending/pause"),       # never resume: that's yours
    ("GET", r"/api/company"),
    ("GET", r"/api/offers/accepted"),
    ("POST", r"/api/offer/suggest"),       # ideas only, saves nothing sent
    ("POST", r"/api/offer/preview"),       # writes sample, saves/sends nothing
    ("POST", r"/api/offer/propose"),       # operator confirms on company profile
    ("POST", r"/api/inboxes/[^/]+/pause"), # one inbox; resuming is human-only
)
```
*Sources: [sellbird/agent_policy.py:22-51](), [sellbird/agent_policy.py:71-89]()*

---

## 5. MCP Installation and Client Setup (`mcp_install`)

The CLI command `sellbird mcp install` automates the configuration of coding assistants (such as Claude Code or Codex) to recognize the Sellbird MCP server [sellbird/cli.py:178-183]().

The module `sellbird/mcp_install.py` handles parsing local configuration files (e.g., `~/.claude.json`), backing up existing states, merging the `sellbird` server entry without clobbering third-party servers, and invoking native CLI client management utilities when available [tests/test_mcp_install.py:66-97]().

### Backup and Integrity Protections
* **JSON Validation**: If a target configuration file (like `.claude.json`) contains invalid JSON, modification is aborted to prevent corruption [tests/test_mcp_install.py:99-110]().
* **Versioning Backups**: Installs create a timestamped backup file (`.sellbird-backup-<timestamp>`) before writing changes [tests/test_mcp_install.py:60-61]().
* **Idempotency**: Running `sellbird mcp install` multiple times results in a no-op if the configuration matches current requirements [tests/test_mcp_install.py:85-96]().

*Sources: [sellbird/cli.py:178-183](), [tests/test_mcp_install.py:1-165]*

---

# Page: Desktop Tray and Login Item

# Desktop Tray and Login Item

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sellbird/desktop/__init__.py](sellbird/desktop/__init__.py)
- [sellbird/desktop/login_item.py](sellbird/desktop/login_item.py)
- [sellbird/desktop/tray.py](sellbird/desktop/tray.py)
- [sellbird/desktop_cli.py](sellbird/desktop_cli.py)
- [sellbird/logsafety.py](sellbird/logsafety.py)
- [tests/test_login_item.py](tests/test_login_item.py)
- [tests/test_tray.py](tests/test_tray.py)
- [tests/test_windows_support.py](tests/test_windows_support.py)

</details>



## Purpose and Scope
This section covers the desktop integration layer of Sellbird, consisting of the menu-bar application (`sellbird tray`) and the login registration subsystem (`sellbird autostart`) [sellbird/desktop_cli.py:1-57](). 

The desktop tray acts as a thin, lightweight client to the local FastAPI dashboard server [sellbird/desktop/tray.py:3-9](). It never executes core pipelines or worker loops directly; instead, it delegates state controls (start, stop, pause, resume) to the running dashboard instance via authenticated HTTP requests [tests/test_tray.py:15-44](). On unsupported headless systems (e.g., Linux), the tray module gracefully raises `TrayUnavailable` [sellbird/desktop/tray.py:50-52](). Concurrently, the login item subsystem registers persistent background execution via macOS `LaunchAgents` or Windows Startup folder shortcuts [sellbird/desktop/login_item.py:1-16]().

---

## 1. Menu Bar App Architecture (`sellbird tray`)

The tray application is implemented using `pystray` and `PIL` (imported conditionally at runtime to avoid hard dependencies on headless environments) [sellbird/desktop/tray.py:13-15](). It maintains state by polling the local FastAPI dashboard instance [sellbird/desktop/tray.py:156-170]().

### Instance Discovery and Authentication
The tray shares instance discovery protocols with the MCP server [sellbird/desktop/tray.py:3-5](). It reads `data/dashboard.json` via `dashboard_instance.read(self.data_dir)` to obtain the active host, port, and unique instance token [sellbird/desktop/tray.py:158-160](). If no dashboard is running, `TrayController` attempts to launch `sellbird dashboard` as a detached, background process [sellbird/desktop/tray.py:105-119]().

Tokens are read securely via `TokenStore` [sellbird/desktop/tray.py:126-131]() and injected into HTTP headers using `Authorization: Bearer <token>` [sellbird/desktop/tray.py:178-180](). When opening the web dashboard, the token is passed exclusively via the URL fragment (`#token=...`) to prevent token leakage in system logs or process tables [sellbird/desktop/tray.py:10-11](), [tests/test_tray.py:130-135]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["User clicks tray menu"] --> B["Tray Controller checks status"]
    end

    subgraph "Code Entity Space"
      B --> C["TrayController._base()"]:::code
      C --> D["dashboard_instance.read(self.data_dir)"]:::code
      D --> E{"Dashboard running?"}:::code
      E -- "No" --> F["TrayController.start_dashboard()"]:::code
      F --> G["default_launcher(argv, log_path)"]:::code
      G --> H["subprocess.Popen(..., start_new_session=True)"]:::code
      E -- "Yes" --> I["TrayController._call(method, path)"]:::code
      I --> J["httpx.Client.request(..., headers)"]:::code
    end

    classDef code font-family:monospace;
```
*Sources: [sellbird/desktop/tray.py:105-180](), [tests/test_tray.py:15-58]()*

### Key Classes and Functions
* `TrayController`: Encapsulates all menu actions with network and OS bindings injected for testability [sellbird/desktop/tray.py:134-151]().
* `resolve_port` / `remember_port`: Manages port persistence across tray invocations [sellbird/desktop/tray.py:72-89]().
* `dashboard_command`: Formats execution parameters, selecting `pythonw.exe` on Windows to suppress unwanted console window popups [sellbird/desktop/tray.py:93-103]().

Sources: [sellbird/desktop/tray.py:1-184](), [tests/test_tray.py:1-179]()

---

## 2. Login Item Registration (`sellbird autostart`)

The login item manager (`sellbird.desktop.login_item`) handles cross-platform auto-start persistence [sellbird/desktop/login_item.py:1-17](). It strictly isolates platform-specific implementations while guarding against foreign entries [sellbird/desktop/login_item.py:8-11]().

### Platform Implementation Details
* **macOS**: Generates a standard Property List (`LaunchAgent`) at `~/Library/LaunchAgents/com.sellbird.tray.plist` [sellbird/desktop/login_item.py:75-76]() configured with `RunAtLoad`, `KeepAlive` (on abnormal exits only), and appropriate `EnvironmentVariables` (`PATH`, `SELLBIRD_HOME`) [sellbird/desktop/login_item.py:107-120](). It interfaces with `launchctl` for dynamic bootstrap and bootout commands [sellbird/desktop/login_item.py:166-170]().
* **Windows**: Places a shortcut file (`Sellbird tray.lnk`) directly into the user's Startup folder [sellbird/desktop/login_item.py:77-81]() using PowerShell COM objects. It embeds a unique marker in the shortcut description (`Created by Sellbird`) to prevent overwriting or modifying foreign shortcuts [sellbird/desktop/login_item.py:8-10]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["CLI: sellbird autostart install"] --> B["Dispatch to OS Login Item Manager"]
    end

    subgraph "Code Entity Space"
      B --> C["cmd_autostart(args)"]:::code
      C --> D["login_item.install(platform, runner, env, home, port)"]:::code
      D --> E{"Platform check"}:::code
      E -- "darwin" --> F["_install_mac()"]:::code
      F --> G["render_plist(argv, path_env, home_env, log_path)"]:::code
      G --> H["_write_atomic(path, data)"]:::code
      H --> I["_launchctl(runner, 'bootstrap', ...)"]:::code
      E -- "win32" --> J["_install_win()"]:::code
      J --> K["PowerShell New-Object WScript.Shell"]:::code
    end

    classDef code font-family:monospace;
```
*Sources: [sellbird/desktop/login_item.py:71-180](), [sellbird/desktop_cli.py:20-41]()*

### Foreign Entry Protection
To prevent accidental corruption of user-managed tasks or third-party items, `login_item.py` validates existing files against ownership markers before modifying or removing them:
* **macOS plists** must contain `PLIST_COMMENT` and match `Label == "com.sellbird.tray"` [sellbird/desktop/login_item.py:8-10](), [sellbird/desktop/login_item.py:127-135]().
* **Windows shortcuts** must carry the exact description marker [sellbird/desktop/login_item.py:9-10]().
* If a foreign item occupies the target path, a `ForeignLoginItem` exception is raised and execution halts without altering disk state [sellbird/desktop/login_item.py:50-54]().

Sources: [sellbird/desktop/login_item.py:1-380](), [tests/test_login_item.py:1-425]()

---

## 3. Windows Support & Runtime Polish

Sellbird includes explicit runtime hardening for Windows environments to address locale discrepancies, process spawning, and log sanitization [tests/test_windows_support.py:1-161]().

### UTF-8 Encoding Enforcement
Windows systems running under legacy code pages (such as `cp1252`) risk crashing or generating garbled text when encountering unicode symbols like `"★"` or `"—"` [tests/test_windows_support.py:41-49](). Sellbird enforces explicit `encoding="utf-8"` constraints across text file I/O operations and stdout redirection wrappers [tests/test_windows_support.py:41-49](), [tests/test_windows_support.py:148-158]().

### Claude CLI and Node.js Shim Resolution
On Windows, npm-installed packages frequently generate batch script shims (`claude.cmd`) rather than direct executable binaries [tests/test_windows_support.py:70-80](). Sellbird's runtime inspector detects npm shims and parses out the underlying native `claude.exe` binary path to preserve strict process isolation flags [tests/test_windows_support.py:83-92]().

### Secret Redaction in Logs
Because certain vendor integrations (e.g., Hunter, Reoon, ZeroBounce) pass API credentials within query parameters, `sellbird.logsafety` provides a logging filter (`RedactSecrets`) that masks secret-like parameters (`api_key`, `token`, `secret`, `password`) in real-time before log records reach disk files like `data/sellbird.log` [sellbird/logsafety.py:1-54]().

Sources: [sellbird/logsafety.py:1-54](), [tests/test_windows_support.py:1-161]()

---

# Page: Prompts, Skills and Knowledge Base

# Prompts, Skills and Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/README.md](skills/README.md)
- [skills/sales_methodology.md](skills/sales_methodology.md)
- [skills/selling_to_startups.md](skills/selling_to_startups.md)

</details>



## Purpose and Scope

The Sellbird prompt, skill, and knowledge base subsystem decouples agent behavior and sales methodology from core execution logic. Instead of hardcoding sales heuristics, prompt templates, and product battle cards into Python source code, Sellbird leverages editable Markdown documents stored in `skills/` and `prompts/`. 

During runtime initialization and heartbeat loops, the execution engine dynamically loads, concatenates, and injects these markdown files into the LLM context. This architecture allows operators to tune agent persona, objection handling, and prospecting tactics instantly without recompiling or restarting the core application.

For deep details on specific markdown files, see [Skills Library](#7.1) and [Prompt Templates and Trainer](#7.2).

Sources: `skills/README.md:1-8`

---

## 7.1 Skills Library

Sellbird's behavioral directives are codified as discrete Markdown files within the `skills/` directory. Each specialized agent (Scout, Writer, Handler, Sender, and LinkedIn integration) calls `brain.load_skills_for_agent("agent_name")` during its execution lifecycle to assemble a customized contextual prompt.

### Architecture and Agent Mapping

Built-in skills govern specific operational domains:
- **Prospecting and Qualification**: `prospecting_tactics.md`, `lead_qualification.md`, `account_navigation.md` [skills/README.md:30-32]()
- **Messaging and Methodology**: `signal_playbook.md`, `email_frameworks.md`, `sales_methodology.md`, `offer_strategy.md` [skills/README.md:34-37]()
- **Engagement and Niche Handling**: `objection_handling.md`, `linkedin_outreach.md`, `selling_to_startups.md` [skills/README.md:33,38-39]()

Conditional skill injection applies specialized knowledge, such as loading `selling_to_startups.md` exclusively for prospects flagged with YC backing, accelerator participation, or recent funding rounds [skills/README.md:24-27]().

For detailed breakdowns of all markdown files, rule structures, and methodology frameworks, see [Skills Library](#7.1).

Sources: `skills/README.md:1-53`, `skills/sales_methodology.md:1-151`

---

## 7.2 Prompt Templates and Trainer

Complementing the static skills library, the system maintains dynamic prompt templates under `prompts/` and supports automated product knowledge generation via the `sellbird train <url>` command [skills/README.md:41-47](). 

### Auto-Generated Knowledge

The `sellbird train` utility scrapes target URLs and competitor sites to generate localized markdown artifacts:
- **`product_knowledge.md`**: Core features, quantifiable benefits, pricing tiers, use cases, and buyer pain points [skills/README.md:45]().
- **`competitive_intel.md`**: Automated battle cards for competitor differentiation and migration pathways [skills/README.md:46]().

These auto-generated files integrate directly into the agent context alongside foundational skills, ensuring generated copy accurately reflects current product positioning.

For details on template structures, prompt injection defenses, and the training command interface, see [Prompt Templates and Trainer](#7.2).

Sources: `skills/README.md:41-47`

---

## Natural Language to Code Entity Space

### Diagram 1: Skill & Prompt Injection Pipeline

This diagram maps natural language documentation and markdown storage spaces to the underlying Python code entities responsible for compilation and injection.

```mermaid
graph TD
    subgraph "Natural Language Space"
        SK1["prospecting_tactics.md"]
        SK2["sales_methodology.md"]
        SK3["selling_to_startups.md"]
        PR1["prompts/base_prompt.md"]
    end

    subgraph "Code Entity Space"
        BR["sellbird/brain.py:load_skills_for_agent"]
        AG["sellbird/agents/writer.py:WriterAgent"]
        SC["sellbird/agents/scout.py:ScoutAgent"]
        LLM["sellbird/brain.py:LLMClient"]
    end

    SK1 -->|"Concatenated"| BR
    SK2 -->|"Concatenated"| BR
    SK3 -->|"Conditional Injection"| BR
    PR1 -->|"Template Loading"| BR
    BR -->|"Assembled Context"| AG
    BR -->|"Assembled Context"| SC
    AG -->|"Prompt Payload"| LLM
    SC -->|"Prompt Payload"| LLM
```

Sources: `skills/README.md:5-8`, `skills/README.md:52`

---

### Diagram 2: Methodology Enforcement and Agent Execution

This diagram bridges high-level sales philosophy and ethical constraints with the runtime validation layers enforced by agent execution loops.

```mermaid
graph TD
    subgraph "Natural Language Space"
        AM["sales_methodology.md:EthicalGuidelines"]
        OF["offer_strategy.md:EngagementLadder"]
        OB["objection_handling.md:LAARFFramework"]
    end

    subgraph "Code Entity Space"
        GP["sellbird/compliance/gate.py:GateService"]
        AL["sellbird/agents/handler.py:HandlerAgent"]
        DB["sellbird/state/db.py:StateDatabase"]
        SP["sellbird/compliance/suppressions.py:SuppressionManager"]
    end

    AM -->|"Hard Rule Enforcement"| GP
    GP -->|"Pre-send Validation"| AL
    AL -->|"Intent Classification"| DB
    OB -->|"Reply Strategy"| AL
    OF -->|"Meeting Booking Flow"| AL
    AL -->|"Opt-out Trigger"| SP
```

Sources: `skills/sales_methodology.md:135-150`, `skills/sales_methodology.md:58-75`

---

# Page: Skills Library

# Skills Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/README.md](skills/README.md)
- [skills/email_frameworks.md](skills/email_frameworks.md)
- [skills/sales_methodology.md](skills/sales_methodology.md)
- [skills/selling_to_startups.md](skills/selling_to_startups.md)
- [skills/signal_playbook.md](skills/signal_playbook.md)

</details>



## Purpose and Scope

The Skills Library governs the behavioral guidelines, sales methodology, objection handling frameworks, copywriting rules, and signal playbooks utilized by Sellbird agents. Rather than hardcoding business logic into Python modules, Sellbird externalizes foundational sales knowledge into editable Markdown files located under `skills/` [skills/README.md:1-3](). 

During runtime execution, agents dynamically fetch, concatenate, and inject these markdown files into their prompts via `brain.load_skills_for_agent("agent_name")` [skills/README.md:7](). This architecture decouples agent reasoning and copywriting rules from the core execution engine, allowing operators to modify outreach behavior, compliance constraints, and sales tactics without requiring code modifications [skills/README.md:7]().

---

## 1. Skill Loading Architecture and Agent Mapping

Sellbird maps specific markdown skill files to distinct autonomous agents (Scout, Writer, Handler, Sender, and LinkedIn) based on the operational context required [skills/README.md:9-22](). When an agent initializes a heartbeat cycle or task execution, the `brain.py` module resolves the requested agent name against the internal `skill_map` registry [skills/README.md:52]().

The following diagram bridges the Natural Language Space (markdown skill definitions) to the Code Entity Space (`brain.py` execution methods):

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SF["skills/*.md"]
    end
    subgraph "CodeEntitySpace"
        BL["brain.load_skills_for_agent"]
        BM["sellbird/brain.py: skill_map"]
        AG["Scout / Writer / Handler Agents"]
    end
    SF -->|ReadAtRuntime| BL
    BL -->|Queries| BM
    BM -->|InjectsPromptContext| AG
```
Sources: [skills/README.md:3-52]()

### Skill-to-Agent Distribution Matrix

| Skill File | Scout | Writer | Handler | Sender | LinkedIn |
|---|---|---|---|---|---|
| `prospecting_tactics.md` | x | | | | x |
| `lead_qualification.md` | x | | | | |
| `account_navigation.md` | x | | | | |
| `signal_playbook.md` | x | x | | | |
| `email_frameworks.md` | | x | | x | |
| `sales_methodology.md` | | x | x | | |
| `offer_strategy.md` | | x | x | | |
| `objection_handling.md` | | | x | | |
| `linkedin_outreach.md` | | | | | x |
| `product_knowledge.md` | x | x | x | x | x |
| `competitive_intel.md` | | x | x | | |
| `selling_to_startups.md` | | x* | x* | | |

*\*Note: `selling_to_startups.md` is conditionally loaded only for prospects categorized as startups via the `YC_BACKED`, `ACCELERATOR`, or `FUNDING_ROUND` signals [skills/README.md:26]().*

Sources: [skills/README.md:9-26]()

---

## 2. Sales Methodology and Core Operating Philosophy

The `sales_methodology.md` skill defines Sellbird's operational philosophy, mapping the heartbeat loop directly to the sales cycle via the ABC Loop (Always Be Closing): Prospect -> Qualify -> Outreach -> Engage -> Close -> Learn -> Repeat [skills/sales_methodology.md:7-13]().

### Decision Priorities and Tone Calibration

When agents evaluate multiple concurrent actions during a heartbeat tick, they execute tasks according to strict precedence rules defined in the methodology [skills/sales_methodology.md:100-109]():
1. **Handle Replies**: Respond to incoming prospect communications immediately to prevent lead cooling [skills/sales_methodology.md:104]().
2. **Send Campaigns**: Deploy scheduled outbox payloads [skills/sales_methodology.md:105]().
3. **Write Campaigns**: Generate copy for queued prospects [skills/sales_methodology.md:106]().
4. **Prospect**: Acquire fresh leads when pipeline volume drops [skills/sales_methodology.md:107]().
5. **Idle**: Maintain system quiescence when queues are balanced [skills/sales_methodology.md:108]().

Tone is calibrated across all generated text using the COSTAR framework (**C**ontext, **O**bjective, **S**tyle, **T**one, **A**udience, **R**esponse format), enforcing a peer-to-peer conversational style while strictly prohibiting corporate buzzwords and artificial filler phrases [skills/sales_methodology.md:81-96]().

Sources: [skills/sales_methodology.md:1-150]()

---

## 3. Cold Email Copywriting and Deliverability Rules

Governed by `email_frameworks.md`, Sellbird enforces strict compliance, deliverability hygiene, and anti-pattern constraints on all text generated by the Writer agent [skills/email_frameworks.md:1-110]().

### Hard Deliverability and Compliance Constraints
* **Subject Lines**: Must be strictly truthful. Deceptive headers such as fake replies (`re:`) or unauthorized thread forwarding (`fwd:`) are prohibited to maintain CAN-SPAM compliance [skills/email_frameworks.md:13]().
* **Identity**: From-names, company entities, and signature blocks must map directly to the configured persona profile [skills/email_frameworks.md:14]().
* **Opt-Out Handling**: Every campaign requires active unsubscribe processing and a valid physical mailing address in the footer [skills/email_frameworks.md:15](). Any negative reply intent ("stop", "remove me") is treated as a permanent, universal opt-out [skills/email_frameworks.md:16]().
* **Formatting Restrictions**: To preserve human readability and evade spam filters, outbound cold emails are restricted to plain text. The engine prohibits bold text, italics, bullet points, numbered lists, headers, horizontal rules, blockquotes, and parenthetical asides [skills/email_frameworks.md:49-56]().

### Banned Copywriting Patterns
Writers reject generations containing em/en dashes, "picture this", feature dumps, vague call-to-actions ("worth a quick look/chat/call?"), or self-serving framing ("I'd love to") [skills/email_frameworks.md:24-48](). Initial email length is constrained to 25–45 words (with an absolute ceiling of 60 words) [skills/email_frameworks.md:63-66]().

Sources: [skills/email_frameworks.md:1-137]()

---

## 4. Signal-Based Outreach Playbook

The `signal_playbook.md` skill outlines how the Scout agent associates buying triggers with prospect records to maximize relevance and reply rates [skills/signal_playbook.md:1-12]().

The following diagram illustrates how raw prospect signals are transformed into contextual outreach hooks:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SIG["Prospect Signal: Hiring / Funding / Tech-Stack"]
        ANGL["Signal-to-Angle Map"]
    end
    subgraph "CodeEntitySpace"
        SCOUT["Scout Agent Parser"]
        NOTE["personalization_notes DB Field"]
        WRITER["Writer Agent Context"]
    end
    SIG -->|EvaluatedBy| SCOUT
    SCOUT -->|PersistsTo| NOTE
    NOTE -->|InjectedVia| ANGL
    ANGL -->|Directs| WRITER
```
Sources: [skills/signal_playbook.md:1-116]()

### Signal Hierarchy and Priority Rules
When multiple signals attach to a single prospect, Scout ranks them by recency and actionability using the following tie-breaking hierarchy:
$$\text{Hiring} > \text{Funding} > \text{Tech-Gap} > \text{Tech-Present} > \text{Industry Problem} > \text{None}$$

Only **one** signal is utilized per email hook to prevent the message from reading like a harvested dossier [skills/signal_playbook.md:111-116](). When no valid signal is present, agents fall back to stated industry problem observations rather than inventing fictitious personalizations [skills/signal_playbook.md:125-131]().

Sources: [skills/signal_playbook.md:1-131]()

---

## 5. Specialized Targeting: Selling to Startup Founders

When processing prospects identified as startup-backed via `selling_to_startups.md`, Sellbird adjusts drafting parameters to match founder behavioral psychology [skills/selling_to_startups.md:1-8](). Founders evaluate outreach on mobile devices, value runway preservation, and make decisions without procurement gatekeepers [skills/selling_to_startups.md:9-20]().

### Execution Rules for Startup Campaigns
* **Timing Calibration**: Outreach adjusts dynamically relative to accelerator batch milestones or recent funding announcements. Post-raise windows (60–90 days) represent peak buying cycles, focusing on operational scaling pressures rather than generic congratulatory remarks [skills/selling_to_startups.md:21-68]().
* **Anti-Patterns**: Agents are explicitly restricted from dropping accelerator names, referencing incubator folklore (such as Hacker News lore), or fabricating funding amounts and investor identities not present in verified facts [skills/selling_to_startups.md:82-92]().

Sources: [skills/selling_to_startups.md:1-100]()

---

## 6. Auto-Generated Skills and Management

In addition to static built-in markdown skills, Sellbird maintains auto-generated knowledge files (`product_knowledge.md` and `competitive_intel.md`) produced by the `sellbird train <url>` command [skills/README.md:41-47](). 

These files contain product-specific feature matrices, pricing tier parameters, use cases, and competitor battle cards. Because all skill files are read dynamically from disk during heartbeat execution, modifications or newly trained product profiles take effect immediately on the next execution cycle without requiring service restarts [skills/README.md:48-52]().

Sources: [skills/README.md:41-52]()

---

# Page: Prompt Templates and Trainer

# Prompt Templates and Trainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/handler.md](prompts/handler.md)
- [prompts/scout.md](prompts/scout.md)
- [prompts/system.md](prompts/system.md)
- [sellbird/booking.py](sellbird/booking.py)
- [sellbird/models/conversation.py](sellbird/models/conversation.py)
- [sellbird/trainer.py](sellbird/trainer.py)
- [tests/test_booking.py](tests/test_booking.py)
- [tests/test_email_style.py](tests/test_email_style.py)
- [tests/test_offer.py](tests/test_offer.py)
- [tests/test_trainer_objections.py](tests/test_trainer_objections.py)

</details>



## Purpose and Scope
This page details the prompt template architecture located in `prompts/*.md` and the automated product knowledge and offer generation engine implemented in `sellbird/trainer.py` and `sellbird/offer.py`. Sellbird utilizes markdown files for structuring agent instructions and behavior guidelines, while the trainer subcommand analyzes target websites via Cloudflare Browser Rendering or local fallbacks to automatically construct the product knowledge base and objection-handling matrices.

Sources: `sellbird/trainer.py:1-40](), [prompts/system.md:1-22()`

---

## 1. Prompt Templates Architecture (`prompts/*.md`)

Sellbird decouples large language model behavior from Python execution code by housing prompts as markdown files inside the `prompts/` directory. These templates use Jinja-style double-curly brace placeholders (`{{variable_name}}`) that are dynamically populated at runtime by agent classes (`Brain`, `Handler`, `Scout`, and `Writer`).

### Core Prompt Files
* `prompts/system.md`: Establishes the core persona, ethical boundaries, anti-spam rules, and baseline philosophy for all autonomous sales agents [prompts/system.md:1-21]().
* `prompts/scout.md`: Instructs the scoring engine on ICP fit criteria, automated low-score triggers, and 1-sentence personalization rules [prompts/scout.md:1-36]().
* `prompts/handler.md`: Defines stage-specific conversational rules, intent handling, strict constraints against fabrication or AI tells, and boundary handling for legal or opt-out requests [prompts/handler.md:1-39]().

### Natural Language to Code Entity Mapping
The following diagram bridges the natural language space defined in prompt markdown files to the corresponding Python code entities responsible for loading and formatting them.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        SYS["prompts/system.md"]
        SCOUT["prompts/scout.md"]
        HANDLER["prompts/handler.md"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        BRAIN["sellbird.brain.Brain"]
        HANDLER_AGENT["sellbird.agents.handler.Handler"]
        SCOUT_AGENT["sellbird.agents.scout.Scout"]
    end

    SYS -->|"loaded by"| BRAIN
    SCOUT -->|"parsed by"| SCOUT_AGENT
    HANDLER -->|"formatted by"| HANDLER_AGENT
```
Sources: `prompts/system.md:1-22](), [prompts/scout.md:1-36](), [prompts/handler.md:1-40()`

---

## 2. The Trainer Pipeline and Site Crawling (`sellbird/trainer.py`)

The `sellbird train` command executes `Trainer` to inspect a company's URL, extract structural details, and populate the local configuration and state database.

### CloudflareCrawler Implementation
When Cloudflare credentials (`CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN`) are present, `CloudflareCrawler` interacts with the Cloudflare Browser Rendering API to crawl pages, render dynamic JavaScript SPAs, and convert content into clean Markdown [sellbird/trainer.py:58-85]().

```mermaid
sequenceDiagram
    participant CLI as sellbird train
    participant TR as sellbird.trainer.Trainer
    participant CFC as sellbird.trainer.CloudflareCrawler
    participant API as Cloudflare /crawl API
    participant BR as Brain

    CLI->>TR: run(url)
    TR->>CFC: crawl(url, max_pages=100)
    CFC->>API: POST /browser-rendering/crawl
    API-->>CFC: job_id
    loop Poll until complete
        CFC->>API: GET /browser-rendering/crawl/{job_id}
        API-->>CFC: status & counts
    end
    CFC->>API: GET /browser-rendering/crawl/{job_id} (paginated records)
    API-->>CFC: {url: markdown_content}
    CFC-->>TR: raw pages dict
    TR->>BR: think_json(prompt, pages)
    BR-->>TR: Structured Product Profile
```
Sources: `sellbird/trainer.py:58-198()`

### Fallback Crawling and Objection Generation
If Cloudflare credentials are unconfigured, `Trainer` falls back to querying static paths (`FALLBACK_PATHS`) via standard public HTTP clients [sellbird/trainer.py:43-48](). It uses the `Brain` to test and refine objection-handling pairs (`_generate_objections`), enforcing strict JSON schemas with bounded retry loops (`MAX_OBJECTION_ATTEMPTS = 3`) [sellbird/trainer.py:28-28]().

Sources: `sellbird/trainer.py:1-198](), [tests/test_trainer_objections.py:1-110()`

---

## 3. Offer Suggestion and Configuration (`sellbird/offer.py`)

Offer design shapes the conversion objective of the first outreach email. The module `sellbird/offer.py` provides functions to generate and persist these configurations.

### Key Functions
* `suggest_offers(brain, config)`: Queries the LLM using product traits and ICP definitions to suggest valid, concrete entry offers (e.g., audits, mockups, ranking reports) while explicitly barring generic discounts [tests/test_offer.py:1-34]().
* `save_offer(filepath, entry, ideas)`: Atomically updates `sellbird.local.yaml`, writing backup files (`.bak`) before modification to preserve structural integrity [tests/test_offer.py:42-50]().

Sources: `tests/test_offer.py:1-51()`

---

## 4. Dynamic Booking and Time Instructions (`sellbird/booking.py`)

When responding to interested prospects, the Handler agent uses `booking_instruction()` from `sellbird/booking.py` to convert `product.offer` configuration parameters into strict prompt-level instructions.

```mermaid
graph TD
    subgraph ConfigSpace ["Configuration Space"]
        OFFER["product.offer"]
        GOAL["goal: book_call / start_trial / get_reply"]
        METHOD["booking_method: calendar_link / suggest_times / ask_preference"]
    end

    subgraph LogicSpace ["Execution Space"]
        BI["sellbird.booking.booking_instruction"]
        SLOTS["_suggested_times()"]
        ZONE["_local() / operator_timezone()"]
    end

    subgraph PromptOutput ["LLM Instruction Space"]
        CAL["Offer calendar link URL"]
        SUG["Propose specific weekday time slots"]
        PREF["Ask for preference"]
    end

    OFFER --> GOAL
    OFFER --> METHOD
    GOAL --> BI
    METHOD --> BI
    BI --> ZONE
    ZONE --> SLOTS
    SLOTS --> SUG
    BI --> CAL
    BI --> PREF
```
Sources: `sellbird/booking.py:1-181](), [tests/test_booking.py:1-125()`

### Time Window Bounds and Timezone Resolution
`booking_instruction` reads `send_window` configuration settings to calculate valid slot times (`_slot_times`), ensuring proposed meeting times fall within configured working hours (defaulting to 09:00–17:00) [sellbird/booking.py:35-65](). It adjusts for recipient IANA time zones if known, or defaults to the operator's local clock without exposing raw offsets [sellbird/booking.py:68-144]().

Sources: `sellbird/booking.py:1-181](), [tests/test_booking.py:1-125()`

---

# Page: Development and Operations

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This page provides a high-level overview of the testing infrastructure, packaging configuration, containerization, continuous integration (CI), and developer operations for the Sellbird codebase. Sellbird is built as a modular local-first application using standard Python packaging tools (`pyproject.toml`) [pyproject.toml:1-69]() and container runtimes. 

For deep technical details, implementation specifics, and execution steps, refer to the respective child pages:
- [Testing Strategy](#8.1)
- [Packaging, Docker and CI](#8.2)
- [Contributing and Project Docs](#8.3)

---

## 8.1 Testing Strategy

The test suite relies on `pytest` and `pytest-asyncio` [pyproject.toml:43-46]() to validate asynchronous agent loops, database models, and client handlers without hitting live external endpoints. Test fixtures, mock state, and specialized harnesses—such as a fake Codex transport—isolate unit tests from network calls and state leakage. 

For details on test layout, conftest fixtures, and key test areas, see [Testing Strategy](#8.1).

```mermaid
graph TD
    A["UserTestRun"] --> B["pytest"]
    B --> C["pytest-asyncio"]
    C --> D["conftest.py"]
    D --> E["FakeCodexHarness"]
    D --> F["AsyncClientFixtures"]

    subgraph "Code Entity Space"
        B
        C
        D
        E
        F
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Testing architecture linking test runners to async harnesses.*

Sources: `pyproject.toml:43-46`

---

## 8.2 Packaging, Docker and CI

Sellbird packages its Python modules, scripts, and static web dashboard assets via `setuptools` defined in `pyproject.toml` [pyproject.toml:1-69](), with production and container installations mirrored in `requirements.txt` [requirements.txt:1-19](). Continuous integration pipelines automate testing, linting, and container builds across multiple operating systems.

For details on packaging layout, Dockerfiles, compose setups, and GitHub workflows, see [Packaging, Docker and CI](#8.2).

```mermaid
graph TD
    A["BuildSource"] --> B["pyproject.toml"]
    B --> C["setuptools.build_meta"]
    A --> D["requirements.txt"]
    D --> E["Dockerfile"]
    B --> F["GitHubWorkflows"]

    subgraph "Code Entity Space"
        B
        C
        D
        E
        F
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Packaging specifications and CI build pipeline components.*

Sources: `pyproject.toml:1-70`, `requirements.txt:1-20`

---

## 8.3 Contributing and Project Docs

Collaboration standards, issue templates, documentation structures, and diagnostic troubleshooting scripts guide contributors through the development life cycle. These resources ensure consistent code quality, proper license compliance, and structured contribution pathways.

For contribution guidelines, licensing details, documentation layouts, and troubleshooting commands, see [Contributing and Project Docs](#8.3).

Sources: `pyproject.toml:8-12`

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [sellbird/email_style.py](sellbird/email_style.py)
- [sellbird/home.py](sellbird/home.py)
- [sellbird/paths.py](sellbird/paths.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/fake_codex.py](tests/fake_codex.py)
- [tests/test_codex_e2e.py](tests/test_codex_e2e.py)
- [tests/test_prospecting_stall.py](tests/test_prospecting_stall.py)
- [tests/test_writer_email_rules.py](tests/test_writer_email_rules.py)

</details>



## Purpose and Scope
This page details the testing strategy and infrastructure for the Sellbird codebase. It covers the `pytest-asyncio` test suite layout, global environment isolation fixtures in `tests/conftest.py`, the scripted subprocess harness (`tests/fake_codex.py`) used for end-to-end LLM integration testing, and key test areas such as prospecting state machine invariants (`tests/test_prospecting_stall.py`) and style rule enforcement (`tests/test_writer_email_rules.py`).

---

## 1. Suite Layout and `pytest-asyncio` Configuration
The test suite resides in the `tests/` directory and utilizes `pytest` along with `pytest-asyncio` to execute asynchronous test routines natively. Because components like the `StateManager` (`sellbird.state`), `heartbeat` loop (`sellbird.main`), and `CodexClient` (`sellbird.codex`) rely heavily on `asyncio` concurrency, tests are marked with `@pytest.mark.asyncio`.

- `tests/test_prospecting_stall.py`: Validates prospect filtering, unusable backlog pauses, and decision state machine triggers [tests/test_prospecting_stall.py:1-46]().
- `tests/test_writer_email_rules.py`: Tests `load_email_rules` configuration parsing and prompt overrides [tests/test_writer_email_rules.py:1-30]().
- `tests/test_codex_e2e.py`: Executes multi-cycle heartbeat loops against a scripted binary proxy [tests/test_codex_e2e.py:1-12]().

Sources: [tests/test_prospecting_stall.py:1-46](), [tests/test_writer_email_rules.py:1-30](), [tests/test_codex_e2e.py:1-12]()

---

## 2. Conftest Fixtures and Environment Isolation
Global test behavior and isolation are governed by `tests/conftest.py`. To prevent unit tests from mutating host environments, corrupting user databases, or invoking real external LLM CLIs, `conftest.py` applies automatic (`autouse=True`) fixtures that sandbox paths, token stores, and runtime checks.

```
Title: Test Conftest Fixtures and Global Environment Isolation

graph TD
    subgraph Natural Language Space
        A["Isolate Test State"] --> B["Mock Claude CLI"]
        B --> C["Sandbox Dashboard Token"]
    end

    subgraph Code Entity Space
        D["tests/conftest.py"] --> E["_private_dashboard_token"]
        D --> F["_stand_in_claude_cli"]
        D --> G["_no_installed_humanizer"]
        D --> H["_no_home_seeding"]
        E --> I["sellid.dashboard:token_store"]
        F --> J["sellbird.claude_runtime"]
        G --> K["sellbird.humanize:SKILL_PATH"]
        H --> L["sellbird.home:seed_home"]
    end
```

- **Dashboard Token Sandboxing**: `_private_dashboard_token` isolates the dashboard token store path to a temporary directory created via `tmp_path_factory` [tests/conftest.py:30-38]().
- **Stand-In Claude Runtime**: `_stand_in_claude_cli` overrides `find_claude` and `_probe_help` to supply a fake binary path and mock capability flags, preventing reliance on an actual installed Claude CLI unless `@pytest.mark.real_claude_cli` is specified [tests/conftest.py:40-51]().
- **Home Seeding Suppression**: `_no_home_seeding` replaces `seed_home` with a no-op to ensure tests running CLI entrypoints do not leak files into the repository root [tests/conftest.py:63-69]().

Sources: [tests/conftest.py:1-69]()

---

## 3. The Fake Codex Harness (`fake_codex.py`)
To test interactions with the `codex` CLI without network calls or real authentication, Sellbird uses `tests/fake_codex.py` as a drop-in replacement binary. Driven by `tests/test_codex_e2e.py`, it speaks the app-server stdio protocol and records all incoming JSON-RPC calls.

```
Title: End-to-End Test Harness and Process Routing

graph TD
    subgraph Natural Language Space
        N1["Test Heartbeat & Agents"] --> N2["Intercept Subprocess"]
        N2 --> N3["Record Codex JSON Requests"]
    end

    subgraph Code Entity Space
        C1["tests/test_codex_e2e.py:Harness"] --> C2["asyncio.create_subprocess_exec"]
        C2 --> C3["tests/fake_codex.py"]
        C3 --> C4["sellbird.codex:CodexClient"]
        C3 --> C5["tests/codex.log"]
    end
```

The harness inspects command-line arguments (such as `--version`, `debug models`, or `app-server`), replies with pre-scripted model catalogs or version strings, and writes request parameters to a log file (`tests/codex.log`) for assertions [tests/fake_codex.py:51-95]().

Sources: [tests/fake_codex.py:1-95](), [tests/test_codex_e2e.py:56-125]()

---

## 4. Key Test Areas

### Prospecting Stall Prevention
`tests/test_prospecting_stall.py` ensures that the heartbeat state machine (`decide_next_action`) does not lock up when encountering unverified or guessed email addresses [tests/test_prospecting_stall.py:1-15](). It asserts that only writable prospects increment work queues and that stale backlogs trigger fallback or pause behaviors appropriately [tests/test_prospecting_stall.py:37-90]().

### Writer Email Rules
`tests/test_writer_email_rules.py` verifies the configuration parser `load_email_rules` and confirms that custom operator-defined rules correctly override built-in prompt templates while preserving invariant guardrails like the `FACTS` rule and untrusted content fencing [tests/test_writer_email_rules.py:1-30](), [tests/test_writer_email_rules.py:143-162]().

Sources: [tests/test_prospecting_stall.py:1-90](), [tests/test_writer_email_rules.py:1-30](), [tests/test_writer_email_rules.py:143-162]()

---

# Page: Packaging, Docker and CI

# Packaging, Docker and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [SECURITY.md](SECURITY.md)
- [SUPPORT.md](SUPPORT.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [tests/test_brain_provider.py](tests/test_brain_provider.py)
- [tests/test_docker_config.py](tests/test_docker_config.py)
- [tests/test_packaging.py](tests/test_packaging.py)

</details>



### Purpose and Scope
This document details the packaging specifications, dependency management, containerization strategy, testing workflows, and repository governance for Sellbird. It covers the Python packaging layout defined in `pyproject.toml`, mirroring in `requirements.txt`, container configuration (`docker-compose.yml`), wheel distribution verification tests, and GitHub issue/PR templates.

---

### 1. Python Packaging (`pyproject.toml` and `requirements.txt`)

Sellbird uses `setuptools` as its build backend (`[build-system]`) requiring `setuptools>=68.0` [pyproject.toml:1-3](). The project metadata specifies Python `>=3.11` compatibility and the `AGPL-3.0-only` license [pyproject.toml:10-11]().

#### Dependencies and Optional Packages
Core runtime dependencies span configuration, HTTP client, headless browser automation, database access, and UI integration:
* Core libraries: `pyyaml`, `python-dotenv`, `httpx`, `playwright`, `beautifulsoup4`, `dnspython`, `aiosmtplib`, `aiosqlite`, `keyring`, `pydantic`, `pytz`, `fastapi`, `uvicorn`, `mcp` [pyproject.toml:22-40]().
* Platform-conditional dependencies: `pystray` and `Pillow` are conditionally installed only on macOS (`darwin`) and Windows (`win32`) to support the desktop tray application [pyproject.toml:32-34]().
* Development dependencies (`[project.optional-dependencies].dev`): `pytest` and `pytest-asyncio` [pyproject.toml:43-46]().

`requirements.txt` mirrors `[project.dependencies]` to support Docker builds and quick installations without editable mode [requirements.txt:1-19]().

#### Console Scripts and Package Discovery
The package defines two console script entry points [pyproject.toml:53-56]():
* `sellbird = "sellbird.cli:main"` [pyproject.toml:54]()
* `harvey = "harvey.cli:main"` (legacy wrapper) [pyproject.toml:56]()

Package discovery explicitly includes both `sellbird*` and `harvey*` modules [pyproject.toml:58-59]().

#### Data Files and Package Data
To ensure a local-first deployment with offline assets, setuptools embeds configuration templates, agent skills, prompts, and dashboard web assets:
* Default configuration and templates are mapped to `share/sellbird` (`sellbird.yaml`, `.env.example`, prompts, and skills) [pyproject.toml:63-64]().
* Dashboard static files, HTML, CSS, JavaScript (`app.js`, `auth.js`), and vendored fonts (`web/fonts/*`) are included via `[tool.setuptools.package-data]` [pyproject.toml:68-69]().

```mermaid
graph TD
    A["pyproject.toml"] -->|"[project.scripts]"| B["sellbird.cli:main"]
    A -->|"[tool.setuptools] data-files"| C["share/sellbird (sellbird.yaml, prompts/, skills/)"]
    A -->|"[tool.setuptools.package-data]"| D["sellbird/web/ (app.js, auth.js, fonts/)"]
    
    sub5["Installation Target"]
    B -->|Installs executable| E["Executable CLI on PATH"]
    C -->|Copies configs| F["<prefix>/share/sellbird"]
    D -->|Bundles UI assets| G["site-packages/sellbird/web/"]

    Sources: pyproject.toml:1-70
```
Sources: pyproject.toml:1-70

---

### 2. Containerization (Docker and Docker Compose)

Sellbird provides container orchestration rules via `docker-compose.yml`, tested under `tests/test_docker_config.py`.

#### Compose Service Configuration
The container service configuration adheres to strict local-first execution paradigms:
* **Host Networking:** Configured with `network_mode: host` to allow local loopback communication without exposing ports externally [tests/test_docker_config.py:15-16]().
* **Command:** Defaults to running the dashboard (`command: ["dashboard"]`) [tests/test_docker_config.py:17]().
* **Init Process:** Runs with `init: true` to manage signal forwarding [tests/test_docker_config.py:18]().
* **Atomic Save Support:** Mounts the project root as a read-write bind mount (`type: bind`, `source: .`, `target: /app`) with `create_host_path: false` to allow atomic file replacements (`os.replace`) without nested single-file volume masks [tests/test_docker_config.py:24-31]().

```mermaid
graph TD
    A["docker-compose.yml"] -->|service: sellbird| B["HostNetworking (network_mode: host)"]
    A --> C["InitProcess (init: true)"]
    A --> D["BindMount (target: /app, source: .)"]
    
    D -->|Enables| E["StateManager SQLite DB atomic saves"]
    D -->|Enables| F["sellbird.yaml & .env hot updates"]
    B -->|Protects| G["Dashboard loopback isolation"]

    Sources: tests/test_docker_config.py:9-32
```
Sources: tests/test_docker_config.py:9-32

---

### 3. Packaging and Distribution Verification (`test_packaging.py`)

Package integrity is tested via opt-in test suites (`SELLBIRD_PACKAGE_TESTS=1`) defined in `tests/test_packaging.py`. 

The test harness performs the following validation lifecycle:
1. Copies project sources (`pyproject.toml`, `README.md`, `LICENSE`, `sellbird.yaml`, `.env.example`, `sellbird/`, `prompts/`, `skills/`) to an isolated temporary directory [tests/test_packaging.py:121-130]().
2. Builds a Python wheel using `pip wheel --no-deps --no-build-isolation` [tests/test_packaging.py:133-135]().
3. Installs the generated wheel into an isolated site-packages directory via `pip install --no-deps --target` [tests/test_packaging.py:137-138]().
4. Executes a verification script checking CLI help text, version preflights, Brain execution via mocked adapters, and FastAPI token authentication (`dashboard.token_store`, `TestClient`) against installed dashboard assets [tests/test_packaging.py:29-117]().

```mermaid
graph TD
    A["tests/test_packaging.py"] -->|1. Copy Sources| B["Temporary Build Dir"]
    B -->|2. Run pip wheel| C["Generated .whl Package"]
    C -->|3. Run pip install --target| D["Isolated site-packages"]
    D -->|4. Execute check.py script| E["Validate CLI, Brain, & FastAPI TestClient"]
    
    E -->|Checks| F["sellbird.cli:main"]
    E -->|Checks| G["sellbird.brain:Brain preflight"]
    E -->|Checks| H["sellbird.dashboard auth & static assets"]

    Sources: tests/test_packaging.py:1-147
```
Sources: tests/test_packaging.py:1-147

---

### 4. Repository Governance, Workflows and Issue Templates

The repository includes standard GitHub governance files, issue templates, and security guidelines:

#### Issue Templates
* **Bug Report (`bug_report.yml`):** Prompts users for reproduction steps, error logs, model provider selection (`Claude Code`, `Codex`), mail provider (`Gmail / Google Workspace`, `Microsoft 365`, `SMTP`, `Instantly`), operating system, and Python version [.github/ISSUE_TEMPLATE/bug_report.yml:1-48](). It emphasizes excluding real personal data or database contents [.github/ISSUE_TEMPLATE/bug_report.yml:8]().
* **Feature Request (`feature_request.yml`):** Gathers information on user problems, desired ideas, and current alternatives [.github/ISSUE_TEMPLATE/feature_request.yml:1-20]().
* **Config (`config.yml`):** Disables blank issues and provides direct links to the troubleshooting guide, security advisory reporting, and hosted Sellbird [.github/ISSUE_TEMPLATE/config.yml:1-11]().

#### Pull Request Template
`pull_request.md` enforces a review checklist covering:
* Absence of real personal/business names or contact details in code and tests [.github/pull_request_template.md:11]().
* Successful test execution via `pytest` [.github/pull_request_template.md:12]().
* Developer sign-off on commits (`git commit -s`) [.github/pull_request_template.md:13]().
* Documentation and changelog updates [.github/pull_request_template.md:14]().

#### Security and Policies
* **`SECURITY.md`:** Outlines private vulnerability reporting via GitHub Security Advisories, scope boundaries (loopback dashboard tokens, isolated model execution without tools, and outbox approval gates), and supported versions [SECURITY.md:1-37]().
* **`SUPPORT.md`:** Directs users to `CLAUDE.md`, troubleshooting documentation, and support channels [SUPPORT.md:1-14]().
* **`CODE_OF_CONDUCT.md`:** Adopts the Contributor Covenant v2.1 [CODE_OF_CONDUCT.md:1-16]().

Sources: .github/ISSUE_TEMPLATE/bug_report.yml:1-49, .github/ISSUE_TEMPLATE/config.yml:1-11, .github/ISSUE_TEMPLATE/feature_request.yml:1-21, .github/pull_request_template.md:1-15, SECURITY.md:1-37, SUPPORT.md:1-14, CODE_OF_CONDUCT.md:1-16

---

# Page: Contributing and Project Docs

# Contributing and Project Docs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [docs/brand/sellbird-wordmark-white.svg](docs/brand/sellbird-wordmark-white.svg)
- [docs/brand/sellbird-wordmark.svg](docs/brand/sellbird-wordmark.svg)
- [docs/codex.md](docs/codex.md)
- [docs/docker.md](docs/docker.md)
- [docs/how-it-works.md](docs/how-it-works.md)
- [docs/screenshots/conversations-dark.png](docs/screenshots/conversations-dark.png)
- [docs/screenshots/conversations-light.png](docs/screenshots/conversations-light.png)
- [docs/screenshots/outbox-dark.png](docs/screenshots/outbox-dark.png)
- [docs/screenshots/outbox-light.png](docs/screenshots/outbox-light.png)
- [docs/screenshots/today-dark.png](docs/screenshots/today-dark.png)
- [docs/screenshots/today-light.png](docs/screenshots/today-light.png)
- [scripts/diagnose_overpass.py](scripts/diagnose_overpass.py)
- [tests/test_outbox_review.py](tests/test_outbox_review.py)

</details>



## Purpose and Scope

This page outlines the project governance, contribution policies, open-source licensing transitions, documentation architecture, and diagnostic tooling for the Sellbird codebase. It serves as a comprehensive manual for developers, maintainers, and coding agents contributing to `https://github.com/ethanplusai/sellbird`.

---

## 1. Contribution Guidelines and Data Hygiene

Contributing to Sellbird requires strict adherence to data privacy rules due to the autonomous prospecting and enrichment engine's nature. Because Sellbird interacts with real-world entities, contributors must avoid exposing Personally Identifiable Information (PII) or proprietary business details in public commits.

The primary directive outlined in `CONTRIBUTING.md` prohibits committing real names, email addresses, phone numbers, street addresses, or live scraped business domains into any pull request, test fixture, issue comment, or commit message.

```
+-------------------------------------------------------+
|                Developer Contribution                 |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|  Local Testing / Scraping (Generates Live PII/Data)   |
+-------------------------------------------------------+
                           |
            (Scrub & Replace with Placeholders)
                           |
                           v
+-------------------------------------------------------+
|       Fictional Fixtures & Reserved Domains           |
|  (.example, .test, example.com, example.net)          |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|        DCO Sign-off: git commit -s -m "..."           |
+-------------------------------------------------------+
```
*Figure 1: Contribution data sanitization pipeline.*

Sources: `[CONTRIBUTING.md:1-78]()`

Developers must write unit tests and fixtures by hand using reserved domains (`.example`, `.test`, `.invalid`, `example.com`) and generic, invented persona names. Before pushing any branch, contributors are expected to execute regex checks against their git diffs to ensure zero email address leaks:

```bash
git diff origin/main | grep '^+' | grep -oE '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}' | sort -u
```

Additionally, all contributions must carry a Developer Certificate of Origin (DCO) sign-off via `git commit -s`, appending a `Signed-off-by` trailer to every commit.

Sources: `[CONTRIBUTING.md:44-78]()`

---

## 2. Licensing and The Harvey Legacy

Sellbird is open-source software licensed under the GNU Affero General Public License v3.0 (AGPL-3.0-only). This ensures that modifications made to network-accessible deployments remain open and available to the community.

```
+-------------------------------------------------------+
|             Sellbird Version History                  |
+-------------------------------------------------------+
                     |
         +-----------+-----------+
         |                       |
         v                       v
+------------------+    +-------------------------------+
| v0.3.x & Earlier |    | v0.4.0 and Later              |
| Name: Harvey     |    | Name: Sellbird                |
| License: MIT     |    | License: AGPL-3.0-only        |
| Notice: NOTICE   |    | Notice: NOTICE                |
+------------------+    +-------------------------------+
```
*Figure 2: Licensing and branding history.*

As detailed in `NOTICE`, versions up to `0.3.x` were released under the name *Harvey* under the permissive MIT License. Code and contributions originating from those earlier releases retain their MIT license, while newer core modules and subsequent versions fall under AGPL-3.0.

Sources: `[NOTICE:1-35](), [LICENSE:1-143]()`

---

## 3. Project Documentation Structure

The repository maintains an extensive documentation directory (`docs/`) designed to explain execution models, credential isolation, and containerized deployments without relying on external SaaS tools.

*   `docs/how-it-works.md`: Details subscription-backed execution, token cost comparisons, core architectural loops, and project file boundaries.
*   `docs/docker.md`: Guides containerized deployments on Linux using Docker Compose, detailing volume mount behaviors and UID/GID preservation.
*   `docs/codex.md`: Documents alternative support for OpenAI ChatGPT plans via the Codex CLI, detailing isolation layers, read-only sandboxes, and authentication state handling.

Sources: `[docs/how-it-works.md:1-91](), [docs/docker.md:1-45](), [docs/codex.md:1-32]()`

---

## 4. Diagnostic Scripts and Troubleshooting

When pipeline stages fail due to upstream network partitions or third-party mirror degradation, maintainers use dedicated diagnostic scripts. A prime example is `scripts/diagnose_overpass.py`, which performs inert, read-only probes against OpenStreetMap Overpass API mirrors.

```
+-------------------------------------------------------+
|          diagnose_overpass.py Execution               |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|  Read OpenStreetMap.ENDPOINTS from discover.py        |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|      Execute DNS Lookup (socket.getaddrinfo)          |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|       Probe TCP Handshake (socket.create_connection)  |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|       HTTP POST Overpass Query ([out:json]...)        |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|    Classify Verdict (Transient / Fatal / Success)     |
+-------------------------------------------------------+
```
*Figure 3: Overpass diagnostic script flow.*

The diagnostic script isolates failures into three distinct categories:
1. Public Server Errors (HTTP 429/5xx responses, malformed JSON).
2. Machine Network Failures (DNS resolution errors, TCP connection hangs, connection timeouts handled via `classify(e)`).
3. Code-level Incompatibilities (validated against queries imported from `sellbird.collectors.discover`).

Sources: `[scripts/diagnose_overpass.py:1-154]()`

---

## 5. Natural Language Space to Code Entity Space Mappings

The following diagrams bridge high-level natural language concepts to concrete code classes, functions, and files within the Sellbird codebase.

### Diagnostic Subsystem Mapping

```
+-------------------------------------------------------+
| "OpenStreetMap Mirror Probe & Network Diagnostics"    |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
| scripts/diagnose_overpass.py                          |
|   ├── resolve(host) -> socket.getaddrinfo()           |
|   ├── tcp_probe(ip) -> socket.create_connection()     |
|   └── query_once()  -> httpx.Client.post()            |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
| sellbird.collectors.discover                          |
|   └── OpenStreetMap.ENDPOINTS                         |
|   └── OpenStreetMap.RETRY_STATUSES                    |
+-------------------------------------------------------+
```
*Figure 4: Natural language diagnostics to `scripts/diagnose_overpass.py` and `sellbird.collectors.discover` mapping.*

Sources: `[scripts/diagnose_overpass.py:61-94](), [scripts/diagnose_overpass.py:128-128]()`

### Outbox Review and Safety Enforcement Mapping

```
+-------------------------------------------------------+
| "Outbox Desk Review and Draft Guardrails"             |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
| tests/test_outbox_review.py                           |
|   ├── _seed() -> StateManager init                    |
|   ├── test_pending_drafts_carry_the_facts...()        |
|   └── test_an_edit_the_sender_would_block...()        |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
| sellbird.dashboard & sellbird.state                   |
|   ├── dash.app (/api/outbox endpoints)                |
|   └── StateManager.get_outbox_item()                  |
+-------------------------------------------------------+
```
*Figure 5: Outbox draft review concepts mapped to `tests/test_outbox_review.py` and state manager routines.*

Sources: `[tests/test_outbox_review.py:40-118]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/deliverability.md](docs/deliverability.md)
- [docs/precleared.md](docs/precleared.md)
- [docs/skills-and-agents.md](docs/skills-and-agents.md)
- [harvey/cli.py](harvey/cli.py)
- [sellbird/agents/sender.py](sellbird/agents/sender.py)
- [sellbird/config.py](sellbird/config.py)
- [sellbird/integrations/precleared.py](sellbird/integrations/precleared.py)
- [sellbird/setup.py](sellbird/setup.py)
- [sellbird/state.py](sellbird/state.py)
- [tests/test_compliance_footer.py](tests/test_compliance_footer.py)
- [tests/test_precleared.py](tests/test_precleared.py)
- [tests/test_precleared_free_key.py](tests/test_precleared_free_key.py)
- [tests/test_setup_manual_product.py](tests/test_setup_manual_product.py)
- [tests/test_setup_precleared.py](tests/test_setup_precleared.py)

</details>



## Purpose and Scope

This page provides precise technical definitions for Sellbird-specific terms, architectural concepts, configuration classes, and operational flags. Each term includes its implementation role, data flow context, and exact code pointers to assist developers and operators in navigating the codebase.

---

## 1. Core Architecture and Execution Engine

### Heartbeat
The recurring background execution loop that periodically wakes up (default interval: 15 minutes) to evaluate pipeline state, check for due outbox items, process new replies, and invoke agents (`Scout`, `Writer`, `Sender`, `Handler`).
* **Implementation Role:** Coordinates asynchronous tasks, handles sleep-wake cycles, and manages database state synchronization.
* **Code Pointers:** `sellbird/agents/sender.py:96-136` [sellbird/agents/sender.py:96-136]()

### Tick Step
An individual evaluation unit or execution iteration within a heartbeat cycle. A single tick determines whether to draft campaigns, drain the outbox, poll mailboxes, or sleep.
* **Implementation Role:** Prevents race conditions and paces background tasks to avoid hitting rate limits or CPU spikes.
* **Code Pointers:** `sellbird/state.py:1-40` [sellbird/state.py:1-40]()

### SELLBIRD_HOME
The local workspace directory root where Sellbird stores its SQLite database (`data/sellbird.db`), configuration files (`sellbird.yaml`), logs, and persistent state.
* **Implementation Role:** Ensures a fully local-first architecture where all user data, campaigns, and memory remain isolated on the operator's machine.
* **Code Pointers:** `sellbird/paths.PROJECT_ROOT` [sellbird/state.py:26-30]()

### Brain
The LLM abstraction layer that connects Sellbird to external AI transports such as the Claude Code CLI or OpenAI Codex CLI. It manages prompt isolation, tool stripping, and quota accounting without requiring API keys.
* **Implementation Role:** Encapsulates prompt dispatch, ensures prompt injection defenses, and executes calls in private text-only catalog copies.
* **Code Pointers:** `sellbird/brain.py:1-50` [sellbird/config.py:1-25]()

### OurText (`read_user_text`)
The text input utility and prompting interface used to read markdown knowledge bases, user prompts, and website content while fencing untrusted input against prompt injection.
* **Implementation Role:** Sanitizes external web crawl data and email replies so that malicious payloads cannot hijack agent execution.
* **Code Pointers:** `sellbird/textio.py:1-30` [sellbird/config.py:15-16]()

```mermaid
graph TD
    A["HeartbeatLoop"] --> B["TickStepExecution"]
    B --> C["BrainTransport"]
    C --> D["OurTextSanitization"]
    D --> E["DatabaseStorage sellbird.db"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Sources: `sellbird/agents/sender.py:96-136` [], `sellbird/state.py:1-40` [], `sellbird/textio.py:1-30` []*

---

## 2. Discovery, Targeting, and Knowledge

### ICP (Ideal Customer Profile)
The target audience specification defined in configuration, containing target industries, company size ranges, titles, geographic coordinates, and hiring signals.
* **Implementation Role:** Directs the `Scout` agent during web searches and local listings queries to discover matching businesses.
* **Code Pointers:** `sellbird/config.py:68-88` [sellbird/config.py:68-88]()

### Signals
Specific, verifiable business facts collected by reading company websites or checking local listings (e.g., presence of online booking widgets, active ad spending, current tech stack, or job openings).
* **Implementation Role:** Forms the objective basis for personalization. **Sellbird proposes; the user confirms** signals before prospecting begins.
* **Code Pointers:** `sellbird/config.py:59-67` [sellbird/config.py:59-67]()

### Cohort
A filtered subset of prospects or companies generated by executing a query over user-confirmed signals and ICP parameters.
* **Implementation Role:** Drives export lists (`sellbird export`) and targeted outreach campaigns without acting as a black-box model.
* **Code Pointers:** `sellbird/state.py:21-25` [sellbird/state.py:21-25]()

### Skills
Markdown-driven behavioral instructions stored in `skills/*.md` that provide agents with domain expertise, sales frameworks, objection-handling strategies, and signal playbooks.
* **Implementation Role:** Injected dynamically into agent prompts to guide copywriting and handling logic.
* **Code Pointers:** `CLAUDE.md:1-20` [CLAUDE.md:1-20]()

```mermaid
graph TD
    A["ICPConfig"] --> B["ScoutDiscovery"]
    B --> C["SignalsCatalog"]
    C --> D["CohortFiltering"]
    D --> E["SkillsInjection"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Sources: `sellbird/config.py:68-88` [], `sellbird/state.py:21-25` [], `CLAUDE.md:1-20` []*

---

## 3. Drafting and Content Logic

### Tip
A concrete, specific finding or observation about a company discovered during research (e.g., a specific line from their homepage or an open engineering role) that the Writer uses as the anchor for the first email.
* **Implementation Role:** Eliminates generic AI-sounding cold emails by anchoring the pitch to verifiable, real-world data points.
* **Code Pointers:** `CHANGELOG.md:12-20` [CHANGELOG.md:12-20]()

### no_tip
A classification marker assigned to prospects who lack sufficient concrete findings or site facts to build a valid tip when `writer.require_tip` is enabled.
* **Implementation Role:** Prevents the writer from drafting empty or fabricated hooks. Instead of looping continuously in `new` status, these prospects are marked `no_tip` and surfaced in the dashboard as "Nothing to write about yet".
* **Code Pointers:** `CHANGELOG.md:12-20` [CHANGELOG.md:12-20]()

```mermaid
graph TD
    A["ProspectWebsiteCrawl"] --> B{"HasFinding?"}
    B -- Yes --> C["TipGenerated"]
    B -- No --> D["MarkedNoTip"]
    C --> E["WriterDraftSequence"]
    D --> F["DashboardNoticeNothingToWrite"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Sources: `CHANGELOG.md:12-20` []*

---

## 4. Outbox, Review, and Operation Modes

### Outbox
The local staging database table (`outbox`) where generated email steps, follow-ups, and draft replies wait prior to transmission.
* **Implementation Role:** Acts as the central transactional buffer enforcing approval workflows, pacing delays, and pre-send validations.
* **Code Pointers:** `sellbird/agents/sender.py:1-12` [sellbird/agents/sender.py:1-12]()

### Desk
The dashboard UI view and backend review queue where operators inspect, edit, approve, or reject staged messages in the Outbox.
* **Implementation Role:** Provides human-in-the-loop governance over automated outreach.
* **Code Pointers:** `README.md:30-45` [README.md:30-45]()

### Autopilot
An operational mode where approved or qualified messages drain automatically without requiring manual human confirmation for each item.
* **Implementation Role:** Streamlines sending while retaining safety tripwires (e.g., holding phone numbers or money requests for review).
* **Code Pointers:** `CHANGELOG.md:71-78` [CHANGELOG.md:71-78]()

### Copilot
The default human-in-the-loop operational mode where generated drafts enter the Outbox with status `pending_review`, requiring explicit operator approval before sending.
* **Implementation Role:** Ensures complete human oversight over initial campaign deployments and custom replies.
* **Code Pointers:** `sellbird/agents/sender.py:1-11` [sellbird/agents/sender.py:1-11]()

### Hold
A transitional state where an outbox item or prospect is temporarily paused due to missing configuration, unknown pre-send verification verdicts, or safety rule triggers.
* **Implementation Role:** Prevents risky emails from sending prematurely while keeping items visible in the Outbox for resolution.
* **Code Pointers:** `sellbird/agents/sender.py:31-42` [sellbird/agents/sender.py:31-42]()

### Kill Switch
A global sending pause flag (`sending_paused`) that immediately halts all outbox draining across all mailboxes.
* **Implementation Role:** Provides an instant emergency stop for outreach operations via the CLI or dashboard.
* **Code Pointers:** `sellbird/agents/sender.py:68-71` [sellbird/agents/sender.py:68-71]()

```mermaid
graph TD
    A["DraftGenerated"] --> B{"Mode?"}
    B -- Copilot --> C["StatusPendingReview DeskQueue"]
    B -- Autopilot --> D["StatusApproved OutboxQueue"]
    C --> E["OperatorReviewApproval"]
    D --> F{"KillSwitchActive?"}
    E --> F
    F -- Yes --> G["HoldStatePaused"]
    F -- No --> H["SenderDrainExecution"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
*Sources: `sellbird/agents/sender.py:1-12` [], `sellbird/agents/sender.py:31-42` [], `CHANGELOG.md:71-78` []*

---

## 5. Channels and Sending Infrastructure

### Native Provider
Direct mail provider drivers implemented within Sellbird for Gmail (OAuth), Microsoft 365 (Graph API OAuth), and standard SMTP/IMAP.
* **Implementation Role:** Handles sending and reading replies natively without relying on third-party orchestrators.
* **Code Pointers:** `sellbird/agents/sender.py:30-31` [sellbird/agents/sender.py:30-31]()

### Instantly
The legacy cold email platform integration supported via `InstantlyClient` using API keys for external campaign synchronization.
* **Implementation Role:** Allows operators using Instantly's infrastructure to push campaigns while maintaining local contact management.
* **Code Pointers:** `sellbird/agents/sender.py:29` [sellbird/agents/sender.py:29]()

### Warmup Ramp
A scheduling configuration (`WarmupConfig`) that restricts cold email volume for a new domain or mailbox by enforcing a minimum number of quiet days followed by a gradual daily increase.
* **Implementation Role:** Protects sending reputation and prevents newly connected mailboxes from being flagged as spam.
* **Code Pointers:** `sellbird/config.py:89-105` [sellbird/config.py:89-105]()

### Send Window
Time-of-day and weekday constraints (`SendWindowConfig`) ensuring cold emails go out only during business hours (e.g., 08:00 to 17:00, weekdays only) in each recipient's local time zone.
* **Implementation Role:** Improves deliverability and recipient response rates by respecting local working hours.
* **Code Pointers:** `sellbird/config.py:159-175` [sellbird/config.py:175-180]()

```mermaid
graph TD
    A["SenderAgent"] --> B{"Provider Type?"}
    B -- Native --> C["Gmail / M365 / SMTP Driver"]
    B -- Legacy --> D["InstantlyClient API"]
    C --> E["WarmupConfig Ramp Check"]
    E --> F["SendWindowConfig Local Time Check"]
    F --> G["OutboxDrainDispatch"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Sources: `sellbird/config.py:89-105` [], `sellbird/config.py:159-175` [], `sellbird/agents/sender.py:29-31` []*

---

## 6. Safety and Compliance

### Precleared
An optional per-recipient compliance check integration (`PreclearedClient`) that verifies regional cold-email legality (such as GDPR, PECR, or CASL rules) prior to dispatch.
* **Implementation Role:** Queries external legal rules based on sender and recipient jurisdictions to ensure regulatory compliance.
* **Code Pointers:** `sellbird/agents/sender.py:31-33` [sellbird/agents/sender.py:31-33]()

### Clearance
The verdict returned by pre-send gates and compliance checks (e.g., `ok_to_email`, `consent_needed`) that dictates whether an outbox item is permitted to send.
* **Implementation Role:** Blocks unauthorized or non-compliant emails from leaving the Outbox.
* **Code Pointers:** `tests/test_precleared.py:41-64` [tests/test_precleared.py:41-64]()

### Suppressions
Do-Not-Contact (DNC) lists, global opt-out records, and domain blocklists enforced across all outbound messaging.
* **Implementation Role:** Guarantees that opted-out prospects or competitors are permanently excluded from campaigns and exports.
* **Code Pointers:** `docs/deliverability.md:9-10` [docs/deliverability.md:9-10]()

### Fingerprint
Caching identifiers and checksum metadata used to track pre-send validation verdicts and avoid redundant external API calls for identical recipient-sender pairings.
* **Implementation Role:** Optimizes performance and rate limits during high-volume outbox processing.
* **Code Pointers:** `sellbird/agents/sender.py:116-120` [sellbird/agents/sender.py:116-120]()

```mermaid
graph TD
    A["OutboxItemReady"] --> B["PreclearedClientCheck"]
    B --> C{"Clearance Verdict?"}
    C -- ok_to_email --> D["FingerprintCacheCheck"]
    C -- consent_needed --> E["HoldItemReview"]
    D --> F["SuppressionsDNCValidation"]
    F --> G["FinalSendTransmission"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Sources: `sellbird/agents/sender.py:31-33` [], `sellbird/agents/sender.py:116-120` [], `tests/test_precleared.py:41-64` [], `docs/deliverability.md:9-10` []*