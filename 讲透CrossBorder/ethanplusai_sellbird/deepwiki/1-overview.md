<!-- source: DeepWiki mcp.deepwiki.com · repo ethanplusai/sellbird · page 1 Overview · fetched 2026-11-17 -->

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

