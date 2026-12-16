<!-- source: DeepWiki mcp.deepwiki.com · repo Panniantong/Agent-Reach · page 3 Runtime Internals · fetched 2026-11-22 -->

# Runtime Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/backends/boss_native.py](agent_reach/backends/boss_native.py)
- [agent_reach/runtime/dispatch.py](agent_reach/runtime/dispatch.py)
- [agent_reach/runtime/run.py](agent_reach/runtime/run.py)
- [agent_reach/runtime/state.py](agent_reach/runtime/state.py)
- [agent_reach/runtime/tools.py](agent_reach/runtime/tools.py)
- [agent_reach/runtime/update_notice.py](agent_reach/runtime/update_notice.py)
- [docs/plans/2026-10-20-shared-cloak-browser.md](docs/plans/2026-10-20-shared-cloak-browser.md)
- [tests/test_public_first.py](tests/test_public_first.py)

</details>



The `agent_reach/runtime/` package serves as the core execution engine of Agent Reach [agent_reach/runtime/dispatch.py:1-2](). It coordinates parameter validation, ordered backend fallback execution [agent_reach/runtime/dispatch.py:1](), strict process isolation and timeout management [agent_reach/runtime/run.py:30-44](), dynamic tool installation [agent_reach/runtime/tools.py:1-17](), a shared dedicated browser lifecycle, and structured JSON envelope construction. 

This page provides a high-level overview of the runtime subsystems. For detailed documentation on each subsystem, refer to the child pages linked below.

```mermaid
graph TD
    CLI["agent_reach/cli.py"] --> UnifiedRuntime["agent_reach/runtime/cli.py"]
    UnifiedRuntime --> Dispatcher["agent_reach/runtime/dispatch.py:run_action"]
    Dispatcher --> Val["agent_reach/runtime/dispatch.py:validate_action"]
    Dispatcher --> Public["agent_reach/runtime/public_web.py"]
    Dispatcher --> Backends["agent_reach/channels/base.py"]
    Backends --> Runner["agent_reach/runtime/run.py:run_cmd"]
    Backends --> ToolMgr["agent_reach/runtime/tools.py:resolve"]
    Dispatcher --> State["agent_reach/runtime/state.py:mutate"]
    Dispatcher --> Envelope["agent_reach/runtime/result.py:envelope"]
```
*Sources: [agent_reach/runtime/dispatch.py:1-162](), [agent_reach/runtime/tools.py:1-68](), [agent_reach/runtime/run.py:30-44](), [agent_reach/runtime/state.py:74-90]() *

---

## Action Dispatch and Backend Fallback

The action dispatcher (`agent_reach/runtime/dispatch.py`) receives validated unified action parameters and executes them through a sequence of ordered channel backends [agent_reach/runtime/dispatch.py:1-80](). It handles input cleaning [agent_reach/runtime/dispatch.py:37-64](), platform rate-limit cooldown tracking [agent_reach/runtime/dispatch.py:93-102](), backend error pauses [agent_reach/runtime/dispatch.py:105-115](), and process-level timeouts using bounded daemon threads or subprocess process-group termination [agent_reach/runtime/run.py:30-97]().

For detailed deep dives on parameter validation, retryable vs final error codes, backend pauses, browser slot throttling, and subprocess execution via `agent_reach/runtime/run.py`, see [Action Dispatch and Backend Fallback](#3.1).

*Sources: [agent_reach/runtime/dispatch.py:1-162](), [agent_reach/runtime/run.py:30-133]() *

---

## Result Envelope and Error Codes

All runtime outputs are wrapped in a strictly typed JSON result envelope defined in `agent_reach/runtime/result.py`. This module manages the `SCHEMA_VERSION`, standardizes success/error structures, and maps upstream exceptions via `classify()` into a consistent vocabulary of error codes: `NEED_SETUP`, `NEED_LOGIN`, `UPSTREAM_BROKEN`, `TIMEOUT`, `RATE_LIMITED`, `PLATFORM_BLOCKED`, `BUSY`, `NOT_FOUND`, and `BAD_INPUT`. It also applies comprehensive credential scrubbing to prevent raw cookies, tokens, or security identifiers from leaking into agent contexts.

For a complete specification of error codes, default hint texts, and envelope formatting rules, see [Result Envelope and Error Codes](#3.2).

*Sources: [agent_reach/runtime/dispatch.py:15-25](), [agent_reach/runtime/tools.py:34-34]() *

---

## State Store and Tool Installation

The state store (`agent_reach/runtime/state.py`) maintains `~/.agent-reach/state.json`, tracking active channels, rate-limit cooldowns, check evidence fingerprints, removed default channels, and installed tool metadata [agent_reach/runtime/state.py:1-15](). Concurrency across CLI executions is managed via atomic file locks (`mutate()`) [agent_reach/runtime/state.py:74-90](). 

Accompanying this, `agent_reach/runtime/tools.py` defines the `TOOLS` registry (covering pip packages, npm singletons like `opencli`, and prerequisites such as `node`, `uv`, `ffmpeg`, and `chrome`) [agent_reach/tools.py:39-68](). It manages private scopes, version floors, and automated installations without requiring admin privileges [agent_reach/runtime/tools.py:1-17]().

For detailed information on the state ledger schema and tool management routines, see [State Store and Tool Installation](#3.3).

*Sources: [agent_reach/runtime/state.py:1-123](), [agent_reach/runtime/tools.py:1-68]() *

---

## Shared Browser, CDP, and Session Reuse

Agent Reach utilizes a dedicated, persistent browser subsystem (`agent_reach/runtime/browser.py`) configured with a 10-minute idle shutdown timer, concurrency slot locking, and automated Chrome fallback [docs/plans/2026-10-20-shared-cloak-browser.md:1-16]()]. The subsystem integrates Chrome DevTools Protocol (`cdp.py`), read-only cookie verification, session reuse bootstrapping from local Chrome or OpenCLI extensions, and `backends/cloak.py` (`CloakBrowser`) for anti-bot resilience.

For architectural specifics on browser lifecycle management, session imports, and profile isolation, see [Shared Browser, CDP, and Session Reuse](#3.4).

*Sources: [docs/plans/2026-10-20-shared-cloak-browser.md:1-16]() *

---

## Public-Web-First Access

To minimize unnecessary authentication walls and browser overhead, search and read actions prioritize anonymous public web routes (`agent_reach/runtime/public_web.py`) before attempting authenticated site-specific tools [tests/test_public_first.py:1-37]()]. Public results are explicitly labelled with metadata scopes (`search_results`, `page_text`) [tests/test_public_first.py:34-36](). Users and embedders can also force this behavior using the `--backend public-web` override [tests/test_public_first.py:126-132]().

```mermaid
graph TD
    UserAction["run_action()"] --> PublicCheck{Public Scope Available?}
    PublicCheck -->|Yes| JinaOrExa["public_web.py / WebChannel._exa_search()"]
    JinaOrExa -->|Success| ReturnPublic["Envelope with public-web backend"]
    PublicCheck -->|No or Incomplete| AuthTool["Site-Specific Backend (opencli / native)"]
    AuthTool --> ReturnAuth["Envelope with site backend"]
```
*Sources: [tests/test_public_first.py:25-56]() *

For full details on public data routing, verification rules, and fallback mechanisms, see [Public-Web-First Access](#3.5).

*Sources: [tests/test_public_first.py:1-132]() *

---

