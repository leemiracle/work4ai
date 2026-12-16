<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-browser · page 7 Advanced Topics · fetched 2026-11-13 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)

</details>



This page covers specialized features and deployment scenarios for power users. These include the native Rust daemon, cloud browser provider integrations, alternative browser engines, iOS automation capabilities, network monitoring and recording, the observability dashboard, visual diffing, WebMCP tool exposure, and React/accessibility inspection pipelines.

For basic configuration and usage, see [Configuration](#2.3). For security features, see [Security](#6).

---

## Native Daemon Mode

The native daemon is a pure Rust implementation that communicates directly with browsers via the Chrome DevTools Protocol (CDP). It offers significant performance benefits, typically consuming ~7MB of RAM compared to ~140MB for the Node.js daemon [package.json:25-27](). The daemon lifecycle is managed via `run_daemon`, handling socket management, process coordination, and session cleanup.

### Daemon Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLI["CLIClient"]
        DAEMON["NativeDaemon"]
        BROWSER["ChromeProcess"]
    end
    
    subgraph "CodeEntitySpace"
        CLI_MAIN["cli/src/main.rs"]
        DAEMON_FN["run_daemon"]
        CDP_CLIENT["CdpClient"]
        CHROME_PROC["ChromeProcess"]
    end

    CLI --> CLI_MAIN
    DAEMON --> DAEMON_FN
    DAEMON_FN --> CDP_CLIENT
    CDP_CLIENT --> CHROME_PROC
```
**Sources:** [package.json:25-27](), [README.md:79-81](), [CHANGELOG.md:107-113]()

For details, see [Native Daemon Mode](#7.1).

---

## Cloud Browser Providers and Engines

Cloud browser providers offer remote infrastructure for serverless or containerized deployments. Integration is handled via `connect_provider` in the `providers.rs` module, which abstracts connection logic for vendors such as Browserbase, Browserless, Kernel, and AWS AgentCore. Alternative engines like Lightpanda and Obscura (`--engine obscura`) are also supported locally and remotely [CHANGELOG.md:18-20]().

### Provider Integration Flow

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        REQ["ProviderRequest"]
        MGR["BrowserManager"]
    end

    subgraph "CodeEntitySpace"
        FN_CONN["connect_provider"]
        MOD_PROV["providers.rs"]
        ENG_OBS["ObscuraEngine"]
    end

    REQ --> FN_CONN
    FN_CONN --> MOD_PROV
    MOD_PROV --> ENG_OBS
```
**Sources:** [SKILL.md:30-37](), [CHANGELOG.md:18-20]()

For details, see [Cloud Browser Providers and Engines](#7.2).

---

## iOS and WebDriver Automation

The iOS provider enables automation of Mobile Safari in iOS Simulators using Appium and `AppiumManager`. It utilizes `WebDriverBackend` for commands distinct from standard CDP mouse events, supporting mobile-specific gestures like `tap` and `swipe` via XCUITest [CHANGELOG.md:48-49]().

### iOS Control Flow

```mermaid
graph LR
    subgraph "Agent-Browser Rust Core"
        ACT["execute_command"]
        MGR["AppiumManager"]
        BACK["WebDriverBackend"]
    end
    
    subgraph "Mobile Infrastructure"
        APP["AppiumServer"]
        XCU["XCUITestDriver"]
    end
    
    ACT --> BACK
    BACK --> MGR
    MGR --> APP
    APP --> XCU
```
**Sources:** [README.md:129-132](), [CHANGELOG.md:48-49]()

For details, see [iOS and WebDriver Automation](#7.3).

---

## Network Control and Recording

Advanced network features include request interception (`route`/`unroute`), proxy support, and HAR 1.2 file generation. The `StreamServer` provides live screencasting capabilities with configurable quality and frame rates [CHANGELOG.md:107-109](), while `RecordingState` manages video recording pipelines, ffmpeg rendering, cursor overlays, and contact sheets.

### Network & Media Entities

| Component | Code Entity / Flag | Role |
|-----------|--------------------|------|
| **Streaming** | `StreamServer` | Broadcasts viewport frames via WebSocket [README.md:141-145]() |
| **Interception** | `FetchHandler` | Enforces domain allowlists and blocks navigation [README.md:165-166]() |
| **Video** | `RecordingState` | Captures browser session through CDP via ffmpeg [CHANGELOG.md:1441]() |

**Sources:** [CHANGELOG.md:107-115](), [README.md:141-145]()

For details, see [Network Control and Recording](#7.4).

---

## Observability Dashboard

The dashboard is a Next.js web UI located in `packages/dashboard` [package.json:34-34](). It provides a visual interface for inspecting browser sessions, including a live viewport stream, session tree, chat panel, activity/console/network/storage panels, and the WebSocket stream protocol connecting it to the daemon (`stream/dashboard.rs`, `http.rs`, `chat.rs`).

**Sources:** [package.json:34-34](), [CHANGELOG.md:33-33]()

For details, see [Observability Dashboard](#7.5).

---

## Diffing and Visual Regression

The diff subsystem provides tools for comparing page states to verify AI agent actions. It includes text-based accessibility tree diffs (`diff_snapshot`), pixel-based mismatch detection (`diff_screenshot`), and live URL comparison (`diff_url`) [CHANGELOG.md:50-50]().

**Sources:** [CHANGELOG.md:50-50](), [README.md:133-138]()

For details, see [Diffing and Visual Regression](#7.6).

---

## WebMCP (Page-Exposed Tools)

The experimental WebMCP subsystem allows web pages to advertise tool catalogs directly to agents. It includes frame-aware discovery (`webmcp list/invoke/result/cancel`), dynamic schema parsing, provenance marking, and test fixture evaluations [CHANGELOG.md:38-38]().

**Sources:** [CHANGELOG.md:38-38](), [CHANGELOG.md:98-99]()

For details, see [WebMCP (Page-Exposed Tools)](#7.7).

---

## React Introspection and Accessibility Audits

This subsystem integrates React DevTools capabilities (`react tree/inspect/renders/suspense`, Core Web Vitals via `vitals`) with an embedded `axe-core` accessibility audit pipeline (`cli/src/native/a11y/`) to evaluate component structures and DOM compliance [package.json:16-17]().

**Sources:** [package.json:16-17](), [CHANGELOG.md:18-22]()

For details, see [React Introspection and Accessibility Audits](#7.8).

---

