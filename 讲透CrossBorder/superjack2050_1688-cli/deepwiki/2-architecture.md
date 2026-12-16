<!-- source: DeepWiki mcp.deepwiki.com · repo superjack2050/1688-cli · page 2 Architecture · fetched 2026-11-17 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/cli.ts](src/cli.ts)
- [src/session/dispatch.ts](src/session/dispatch.ts)

</details>



The 1688-cli system is built as a layered automation framework designed to bridge high-level sourcing intent with low-level browser manipulation and network interception. It prioritizes speed via a background daemon and reliability through a sophisticated anti-bot handling layer.

### System Overview

The following diagram illustrates the flow from a user or agent command down to the 1688 infrastructure.

**System Data Flow and Entity Mapping**
```mermaid
graph TD
  subgraph "User/Agent Space"
    CLI["src/cli.ts (Commander)"]
  end

  subgraph "Dispatch Layer"
    DIS["dispatch() in src/session/dispatch.ts"]
    REG["REGISTRY (Lazy Loaders)"]
  end

  subgraph "Execution Layer"
    DAEMON["Daemon (src/daemon/server.ts)"]
    INLINE["Inline Execution (withSession)"]
    OPC["opChain (Concurrency Lock)"]
  end

  subgraph "Automation & Interception"
    PW["Playwright (BrowserContext)"]
    MTOP["MTOP Interceptor (src/session/mtop.ts)"]
    GUARD["Navigation Guard (src/session/navigation-guard.ts)"]
  end

  CLI --> DIS
  DIS --> REG
  DIS -- "IPC (Unix Socket/Named Pipe)" --> DAEMON
  DIS -- "Direct Call" --> INLINE
  DAEMON --> OPC
  OPC --> PW
  INLINE --> PW
  PW --> MTOP
  PW --> GUARD
  MTOP --> "1688 API (mtop.1688.com)"
  GUARD --> "1688 Web (www.1688.com)"
```
Sources: [src/cli.ts:26-160](), [src/session/dispatch.ts:31-100](), [src/session/dispatch.ts:110-195](), [src/daemon/server.ts:1-50]().

---

### Layered Components

#### 1. CLI Entrypoint and Routing
The entrypoint uses `commander` to define a rich set of sourcing, transactional, and system commands [src/cli.ts:26-250](). It utilizes a lazy-loading dispatch pattern to keep the startup time minimal, only importing heavy command logic or Playwright dependencies when an execution path is confirmed [src/session/dispatch.ts:31-100]().

For details, see [CLI Entrypoint and Command Routing](#2.1).

#### 2. Dispatch and Daemon Architecture
The system employs a "Daemon-First" execution model. If a profile-scoped daemon is running, the `dispatch` function routes the request over IPC (Unix sockets or Windows named pipes) [src/session/dispatch.ts:161-173](). This allows for a "warm" browser context that stays logged in and avoids the overhead of launching a new browser process for every command.

If no daemon is available, or if `--headed` mode is requested, the system falls back to **Inline Execution**, which manages its own lifecycle but respects profile-level locks [src/session/dispatch.ts:180-195]().

For details, see [Daemon Architecture](#2.2).

#### 3. Browser Session Management
All browser interactions are mediated through `withSession` or the daemon's shared context [src/session/context.ts:108-160](). This layer handles:
* **Stealth:** Evasion techniques to prevent detection by 1688's anti-bot systems.
* **Profile Isolation:** Keeping cookies, local storage, and indexedDB separate for different 1688 accounts [src/session/paths.ts:50-80]().
* **Concurrency:** The `opChain` ensures that only one command interacts with the browser at a time to prevent race conditions during navigation [src/daemon/server.ts:80-100]().

For details, see [Browser Session Management](#2.3).

#### 4. MTOP Interception and Data Acquisition
Instead of relying solely on fragile DOM scraping, the CLI intercepts Mobile Taobao Open Platform (MTOP) responses [src/session/mtop.ts:20-60](). This provides access to the raw JSON data used by the 1688 web application, ensuring higher data fidelity for product details, search results, and order statuses.

For details, see [MTOP Interception Layer](#2.4).

#### 5. Anti-Bot and Risk Control
The `navigation-guard` acts as a sentinel for every page load, detecting redirects to login pages or "punish" hosts (WAF/Slider challenges) [src/session/navigation-guard.ts:15-50](). It classifies the current state (e.g., `NEEDS_LOGIN`, `RISK_CONTROL`) and triggers appropriate recovery flows or informative error messages.

For details, see [Anti-Bot and Risk Control Handling](#2.5).

---

### Entity Mapping: Code to Logic

This table bridges high-level architectural concepts to the primary code entities that implement them.

| Architectural Layer | Code Entity | Primary Responsibility |
| :--- | :--- | :--- |
| **Command Definition** | `program` in `src/cli.ts` | CLI Argument/Option parsing [src/cli.ts:26-30]() |
| **Execution Router** | `dispatch()` in `src/session/dispatch.ts` | Routing between Daemon vs Inline [src/session/dispatch.ts:110-114]() |
| **IPC Protocol** | `daemonCall()` in `src/daemon/client.ts` | Serializing commands over sockets [src/daemon/client.ts:40-60]() |
| **Concurrency Guard** | `opChain` in `src/daemon/server.ts` | Serializing browser operations [src/daemon/server.ts:88-95]() |
| **Context Factory** | `withSession()` in `src/session/context.ts` | Playwright launch and stealth setup [src/session/context.ts:108-115]() |
| **Data Extraction** | `captureMtopRequest()` in `src/session/mtop.ts` | Network interception and JSONP parsing [src/session/mtop.ts:68-85]() |

Sources: [src/cli.ts:26-30](), [src/session/dispatch.ts:110-114](), [src/daemon/client.ts:40-60](), [src/daemon/server.ts:88-95](), [src/session/context.ts:108-115](), [src/session/mtop.ts:68-85]().

---

