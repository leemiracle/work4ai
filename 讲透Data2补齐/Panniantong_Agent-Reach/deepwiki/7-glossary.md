<!-- source: DeepWiki mcp.deepwiki.com · repo Panniantong/Agent-Reach · page 7 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [agent_reach/channels/__init__.py](agent_reach/channels/__init__.py)
- [agent_reach/runtime/manage.py](agent_reach/runtime/manage.py)
- [agent_reach/runtime/result.py](agent_reach/runtime/result.py)
- [agent_reach/skill/SKILL.md](agent_reach/skill/SKILL.md)
- [tests/test_channel_contracts.py](tests/test_channel_contracts.py)
- [tests/test_manage.py](tests/test_manage.py)

</details>



This page provides precise technical definitions for codebase-specific terms, architectural abstractions, data structures, and error codes used across Agent Reach v1.6. It serves as an authoritative reference for engineers mapping natural language operations to the internal code entity space.

---

## 1. Core Structural Concepts: Channels, Actions, and Parameters

### Channel
A **Channel** is a pluggable adapter class inheriting from the `Channel` abstract base class [agent_reach/channels/base.py:1-23](). It defines how Agent Reach discovers, validates, and executes queries for a specific platform (e.g., GitHub, Twitter, YouTube). Each channel declares metadata such as its supported actions, required tools, domains, and authentication URLs [agent_reach/channels/base.py:20-50]().

### Action
An **Action** is a dataclass instance representing a specific operation a channel can perform (e.g., `search`, `read`, `comments`, `timeline`) [agent_reach/channels/base.py:25-35](). It binds action names to ordered backend execution methods and sample parameters (`live_test`) [tests/test_manage.py:36-37]().

### Param
A **Param** is a dataclass defining an argument accepted by an Action, specifying its key, expected type, and whether it is required or optional [agent_reach/channels/base.py:37-45]().

### Level (Default / Optional / Experimental)
The classification tier of a channel determining its installation policy:
*   `default`: Installed automatically during `agent-reach setup`. Can be explicitly removed by the user [CHANGELOG.md:34-34]().
*   `optional`: Installed on demand via `agent-reach add <channel>` [CHANGELOG.md:22-22]().
*   `experimental`: Advanced or volatile channels that require explicit user addition and may rely on browser sessions or proxy configurations [tests/test_channel_contracts.py:17-17]().

**Channel and Action Routing Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NLQuery["'Search GitHub for python agents'"]
        NLURL["'Read https://github.com/panniantong/agent-reach'"]
    end

    subgraph "Code Entity Space"
        CLI["agent_reach/cli.py"]
        Registry["ALL_CHANNELS (agent_reach/channels/__init__.py)"]
        ChannelClass["GitHubChannel (Channel ABC)"]
        ActionObj["Action(name='search', backends=...)"]
        ParamObj["Param(query='python agents')"]
    end

    NLQuery --> CLI
    NLURL --> CLI
    CLI --> Registry
    Registry --> ChannelClass
    ChannelClass --> ActionObj
    ActionObj --> ParamObj
```
Sources: [agent_reach/channels/__init__.py:24-40](), [agent_reach/channels/base.py:1-45](), [agent_reach/skill/SKILL.md:30-34]()

---

## 2. Backends and Execution Routing

### Backend
A **backend** is a concrete execution strategy or underlying tool invoked by an Action (e.g., a native CLI tool like `gh`, an API client, or a browser automation script). Actions define an ordered list of backend attempts; the dispatcher tries them sequentially until one succeeds [agent_reach/channels/base.py:25-35](), [agent_reach/runtime/dispatch.py:1-50]().

### Public-Web Backend
The **public-web backend** (`public-web`) is a fallback execution path implemented in `agent_reach/runtime/public_web.py` that queries anonymous public web scrapers, aggregators, or search APIs (such as Jina Reader) before attempting authenticated site-specific tool execution [CHANGELOG.md:51-51](). It can be explicitly forced via `--backend public-web` [agent_reach/skill/SKILL.md:26-27]().

### Dispatcher
The **dispatcher** (`agent_reach/runtime/dispatch.py`) is the orchestration engine that handles parameter validation, ordered backend iteration, timeout enforcement, rate-limit cooldown checks, and subprocess execution via `runtime/run.py` and `bridge.py` [agent_reach/runtime/dispatch.py:1-60]().

Sources: [agent_reach/runtime/dispatch.py:1-60](), [agent_reach/runtime/public_web.py:1-40](), [agent_reach/channels/base.py:25-35]()

---

## 3. Result Envelope, Errors, and Serialization

### Envelope
The **envelope** is the standard JSON structure emitted by every unified Agent Reach command [agent_reach/runtime/result.py:1-10](). It guarantees a predictable format containing `schema_version`, `ok`, `channel`, `action`, `backend`, `items`, `meta`, and `error` [agent_reach/runtime/result.py:116-142]().

### Schema Version
`SCHEMA_VERSION` is an integer constant (`1`) representing the current layout version of the result envelope [agent_reach/runtime/result.py:21-21](). It increments only upon breaking structural changes, allowing AI agents to reliably parse output without upstream code volatility [agent_reach/runtime/result.py:7-9]().

### ReachError and Error Codes
`ReachError` is the standard exception class carrying unified error codes and human-readable hints [agent_reach/runtime/result.py:50-58](). The complete vocabulary of error codes includes:
*   `NEED_SETUP`: Missing executable or environment dependency; prompts running `agent-reach doctor` or `agent-reach add` [agent_reach/runtime/result.py:23-38]().
*   `NEED_LOGIN`: Saved or local session lacks access; prompts local session reuse or browser login [agent_reach/runtime/result.py:24-39]().
*   `UPSTREAM_BROKEN`: Platform or upstream tool error; returns the raw upstream message without looping [agent_reach/runtime/result.py:25-40]().
*   `TIMEOUT`: Operation exceeded the allotted time limit [agent_reach/runtime/result.py:26-41]().
*   `RATE_LIMITED`: Platform rate limit triggered; Reach pauses the channel according to `retry_after_seconds` [agent_reach/runtime/result.py:27-42]().
*   `PLATFORM_BLOCKED`: Anti-bot protection, CAPTCHA, or verification wall encountered; requires manual user intervention [agent_reach/runtime/result.py:28-37]().
*   `NOT_FOUND`: Requested resource does not exist [agent_reach/runtime/result.py:29-43]().
*   `BAD_INPUT`: Invalid argument or parameter combination supplied [agent_reach/runtime/result.py:30-44]().
*   `BUSY`: Shared browser slots saturated or login window actively open; commands queue up or request a retry [agent_reach/runtime/result.py:33-36]().

Sources: [agent_reach/runtime/result.py:1-142]()

---

## 4. State, Diagnostics, and Tracking

### Cooldown
A temporary pause state assigned to a channel when a rate limit (`RATE_LIMITED`) is hit, preventing further automated requests until the cool-down period elapses [agent_reach/runtime/result.py:27-42]().

### Fingerprint
A 16-character cryptographic hash (`fingerprint()`) generated in `agent_reach/runtime/manage.py` that invalidates check evidence whenever the codebase version, channel dependencies, environment proxy, or session revision changes [agent_reach/runtime/manage.py:73-88]().

### Check Evidence
Stored diagnostic records (`fresh_actions()` / `fresh_check()`) indicating whether a channel's actions successfully passed live verification within the freshness window (24 hours) [agent_reach/runtime/manage.py:91-106]().

### Regressed
A diagnostic status indicating that a previously verified channel or tool has failed subsequent health checks due to upstream API changes or broken dependencies.

### State.json
The persistent JSON state database stored at `~/.agent-reach/state.json` recording installed channels, active cooldowns, check evidence, removed default platforms, and tool version pins [CHANGELOG.md:66-66]().

### Removed Defaults
A set in `state.json` tracking default channels (`removed_defaults`) that the user has explicitly uninstalled, ensuring subsequent updates do not automatically re-add them [CHANGELOG.md:34-34]().

**Diagnostic and State Verification Flow**
```mermaid
graph TD
    subgraph "Diagnostic Space"
        Doctor["agent-reach doctor"]
        Check["agent-reach check <channel>"]
    end

    subgraph "Code Entity Space (manage.py)"
        StateLoad["state.load() (~/.agent-reach/state.json)"]
        Fingerprint["fingerprint(channel)"]
        Fresh["fresh_actions() / fresh_check()"]
        RunChecks["run_checks()"]
    end

    Doctor --> StateLoad
    Check --> StateLoad
    StateLoad --> Fingerprint
    Fingerprint --> Fresh
    Fresh -- "Stale/Invalid" --> RunChecks
    Fresh -- "Valid" --> Report["Diagnostic Report Output"]
    RunChecks --> Report
```
Sources: [agent_reach/runtime/manage.py:73-106](), [CHANGELOG.md:66-66]()

---

## 5. Tool Management and Prerequisites

### Prereqs
External system or runtime prerequisites declared by a channel (e.g., `node`, `uv`, `ffmpeg`, `chrome`) [agent_reach/runtime/manage.py:29-31]() that `agent-reach add` installs automatically without requiring admin privileges [CHANGELOG.md:67-67]().

### Tool Scope (Private vs. Global)
*   `private`: Tools installed strictly within Agent Reach's internal directory structure (`~/.agent-reach/tools/`), keeping the host system's global environment untouched [CHANGELOG.md:66-66]().
*   `global`: System-level singletons or user-provided tool installations (such as pre-installed Node.js or Chrome binaries) reused by Agent Reach [CHANGELOG.md:66-66]().

### Installation Report
A structured Markdown summary (`result.installation_report.markdown`) generated automatically by `agent-reach setup` detailing what tools were installed, which features are ready, and what login steps remain [agent_reach/skill/SKILL.md:73-76]().

### UV Tool Install
The underlying installation mechanism powered by `uv` used to fetch and set up Python-based CLI dependencies and virtual environments inside Agent Reach [CHANGELOG.md:43-43]().

Sources: [agent_reach/runtime/manage.py:29-31](), [CHANGELOG.md:43-67]()

---

## 6. Browser Subsystem and Session Management

### Session Dir
The directory located at `~/.agent-reach/sessions/` where CLI tool credentials, cookies, and session state files are stored [CHANGELOG.md:68-68]().

### Dedicated Browser
An isolated, background browser instance managed by `agent_reach/runtime/browser.py` that operates headlessly by default, automatically shuts down after 10 minutes of inactivity, and supports concurrent execution slots [agent_reach/skill/SKILL.md:57-58]().

### CloakBrowser
An anti-detection browser wrapper (`agent_reach/backends/cloak.py`) used as the primary dedicated browser instance to bypass automated bot detection on platforms like Xiaohongshu and Twitter [CHANGELOG.md:68-68]().

### OpenCLI Extension
A browser extension automatically loaded into the CloakBrowser instance that allows secure, read-only cookie extraction and session bootstrapping from the user's existing local Chrome installation [CHANGELOG.md:68-68]().

### CDP (Chrome DevTools Protocol)
The low-level protocol utilized via `agent_reach/runtime/cdp.py` to inspect cookies, verify authentication states, and control browser navigation programmatically [CHANGELOG.md:68-68]().

### Session Reuse
The mechanism by which Agent Reach bootstrap-copies authenticated site cookies read-only from a connected local browser or OpenCLI extension upon first use, avoiding manual password entry [CHANGELOG.md:68-68]().

### Browser Slots
Concurrency control limits enforced across the browser subsystem (maximum 2 parallel queries per platform, 4 total system-wide) with automatic request queueing to prevent resource saturation [CHANGELOG.md:55-55]().

Sources: [agent_reach/runtime/browser.py:1-50](), [agent_reach/skill/SKILL.md:57-60](), [CHANGELOG.md:55-68]()

---

## 7. AI Integration and Transcriptions

### SKILL.md
The structured Markdown instruction document (`agent_reach/skill/SKILL.md`) placed in AI agent skill directories that guides assistants (like Claude Code, Cursor, and Codex) on command routing, error recovery protocols, and safety boundaries [agent_reach/skill/SKILL.md:1-14]().

### Read-Only Boundary
A strict architectural invariant prohibiting Agent Reach and consuming AI agents from performing write operations such as posting, commenting, liking, or sending direct messages [agent_reach/skill/SKILL.md:9-10](), [agent_reach/skill/SKILL.md:100-104]().

### Groq Transcription
The podcast transcription pipeline implemented in `agent_reach/transcribe.py` and supported by `scripts/transcribe_xiaoyuzhou.sh` that leverages Groq's Whisper API and `ffmpeg` to convert audio episodes into text [CHANGELOG.md:37-37]().

Sources: [agent_reach/skill/SKILL.md:1-14](), [agent_reach/skill/SKILL.md:100-104](), [CHANGELOG.md:37-37]()