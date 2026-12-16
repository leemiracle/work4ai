<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gstack · extra page Meta Commands · fetched 2026-11-19 -->

# Meta Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BROWSER.md](BROWSER.md)
- [browse/src/browser-manager.ts](browse/src/browser-manager.ts)
- [browse/src/cli.ts](browse/src/cli.ts)
- [browse/src/meta-commands.ts](browse/src/meta-commands.ts)
- [browse/src/read-commands.ts](browse/src/read-commands.ts)
- [browse/src/server.ts](browse/src/server.ts)
- [browse/src/write-commands.ts](browse/src/write-commands.ts)
- [browse/test/commands.test.ts](browse/test/commands.test.ts)
- [browse/test/server-factory.test.ts](browse/test/server-factory.test.ts)

</details>



## Purpose and Scope

This document covers meta commands in the `browse` subsystem. Meta commands are specialized operations that control the server lifecycle, manage browser tabs, generate visual artifacts (screenshots/PDFs), orchestrate command sequences, or handle transitions between headless and headed modes.

Unlike read commands [browse/src/read-commands.ts:1-6]() which extract page data, or write commands [browse/src/write-commands.ts:1-6]() which interact with elements, meta commands operate at the system level. They frequently involve filesystem interaction, state persistence, or complex argument parsing for external rendering engines like `make-pdf`.

**Sources:** [browse/src/meta-commands.ts:1-3](), [browse/src/commands.ts:32-49]()

---

## Command Categories

Meta commands are implemented in `handleMetaCommand()` [browse/src/meta-commands.ts:430]() and are categorized by their impact on the system state:

| Category | Commands | Purpose |
|----------|----------|---------|
| **Tabs** | `tabs`, `tab`, `tab-each`, `newtab`, `closetab` | Multi-page orchestration and parallel navigation. |
| **Server Control** | `status`, `stop`, `restart`, `memory` | Server health, heap snapshots, and lifecycle management. |
| **Visual Output** | `screenshot`, `pdf`, `responsive` | Capture visual state for verification or publication. |
| **Batch Execution** | `chain` | Execute multiple commands in a single HTTP request. |
| **Comparison** | `diff` | Text-level comparison between two URLs. |
| **Handoff** | `handoff`, `resume`, `connect`, `disconnect`, `focus` | Transitions between headless and headed (visible) modes. |
| **State/Monitoring**| `watch`, `state`, `snapshot`, `ux-audit` | Performance watching, state inspection, and ref generation. |
| **Skills** | `skill`, `domain-skill` | Execute predefined browser or domain-specific skill sequences. |
| **CDP** | `cdp` | Raw Chrome DevTools Protocol calls. |

**Sources:** [browse/src/meta-commands.ts:430-580](), [browse/src/commands.ts:32-51]()

---

## Command Routing Architecture

The `browse` server routes incoming HTTP POST requests to specific handlers. Meta commands are unique because they receive an `activeShutdown` callback, allowing them to terminate the persistent daemon (e.g., via the `stop` command).

```mermaid
graph TB
    HTTPRequest["HTTP POST /command<br/>{command, args}"]
    CommandRouter["Command Router<br/>browse/src/server.ts::buildFetchHandler"]
    
    ReadSet["READ_COMMANDS Set<br/>browse/src/commands.ts"]
    WriteSet["WRITE_COMMANDS Set<br/>browse/src/commands.ts"]
    MetaSet["META_COMMANDS Set<br/>browse/src/commands.ts"]
    
    HandleRead["handleReadCommand()<br/>browse/src/read-commands.ts"]
    HandleWrite["handleWriteCommand()<br/>browse/src/write-commands.ts"]
    HandleMeta["handleMetaCommand()<br/>browse/src/meta-commands.ts"]
    
    BrowserManager["BrowserManager<br/>browse/src/browser-manager.ts"]
    ShutdownFn["activeShutdown() callback<br/>graceful server exit"]
    
    Response["HTTP 200 OK<br/>plain text response"]
    
    HTTPRequest --> CommandRouter
    CommandRouter --> ReadSet
    CommandRouter --> WriteSet
    CommandRouter --> MetaSet
    
    ReadSet --> HandleRead
    WriteSet --> HandleWrite
    MetaSet --> HandleMeta
    
    HandleRead --> BrowserManager
    HandleWrite --> BrowserManager
    HandleMeta --> BrowserManager
    HandleMeta --> ShutdownFn
    
    HandleRead --> Response
    HandleWrite --> Response
    HandleMeta --> Response
```

**Diagram: Command dispatch flow showing meta command routing**

**Sources:** [browse/src/meta-commands.ts:430-440](), [browse/src/commands.ts:13-51](), [browse/src/server.ts:15-30](), [browse/src/server.ts:106-108](), [browse/src/server.ts:126-128]()

---

## Tab Management Commands

### Tab State Model

The `BrowserManager` maintains a list of `Page` objects and an `activeTabId`. Tab IDs are integers used to reference specific browser contexts. Each tab's state is encapsulated in a `TabSession` [browse/src/browser-manager.ts:23]().

```mermaid
graph TB
    PagesMap["BrowserManager.pages Map<br/>browse/src/browser-manager.ts::pages"]
    ActiveTabId["BrowserManager.activeTabId<br/>browse/src/browser-manager.ts::activeTabId"]
    
    TabsCmd["browse tabs"]
    TabCmd["browse tab <id>"]
    NewTabCmd["browse newtab [url]"]
    CloseTabCmd["browse closetab [id]"]
    
    GetTabList["bm.getTabListWithTitles()"]
    SwitchTab["bm.switchTab(id)"]
    NewTab["bm.newTab(url)"]
    CloseTab["bm.closeTab(id)"]
    
    TabsCmd --> GetTabList
    TabCmd --> SwitchTab
    NewTabCmd --> NewTab
    CloseTabCmd --> CloseTab
    
    GetTabList --> PagesMap
    SwitchTab --> ActiveTabId
    NewTab --> ActiveTabId
    CloseTab --> ActiveTabId
```

**Diagram: Tab management command flow and state mutations**

**Sources:** [browse/src/meta-commands.ts:442-466](), [browse/src/browser-manager.ts:157-159](), [browse/src/browser-manager.ts:310-350]()

### Command Details

*   **`tabs`**: Lists all open tabs. The active tab is marked for the user. [browse/src/meta-commands.ts:442-447]()
*   **`tab <id>`**: Switches the active session to the specified tab ID. [browse/src/meta-commands.ts:449-454]()
*   **`newtab [url]`**: Spawns a new tab and optionally navigates to a URL. [browse/src/meta-commands.ts:456-460]()
*   **`closetab [id]`**: Closes the specified tab (defaults to current). [browse/src/meta-commands.ts:462-466]()

---

## Visual Output Commands

### screenshot

Captures the current page or a specific element.
- **Flags**: Supports `--viewport` (visible area only), `--clip x,y,w,h`, and `--base64` (data URI output). [browse/src/meta-commands.ts:503-515]()
- **Ref Selection**: Accepts `@ref` tokens (e.g., `@e1`) from a prior snapshot. These are resolved via `session.resolveRef` to a Playwright `Locator`. [browse/src/meta-commands.ts:526-535]()
- **Security**: Output paths must pass `validateOutputPath` to prevent writing outside the project or `/tmp`. [browse/src/meta-commands.ts:517-523]()

**Sources:** [browse/src/meta-commands.ts:499-573](), [browse/src/path-security.ts:13-30]()

### pdf

Generates publication-quality PDFs. This command serves as the frontend for the `make-pdf` engine.
- **Complex Args**: Supports `--format` (e.g., A4, Letter), `--margins`, `--header-template`, and `--page-numbers`. [browse/src/meta-commands.ts:81-137]()
- **Mutex Rules**: Enforces that `--format` is mutex with `--width/--height`, and `--page-numbers` is mutex with `--footer-template`. [browse/src/meta-commands.ts:130-135]()
- **Large Payloads**: Supports `--from-file <path>` to ingest JSON options, bypassing OS command-line length limits. [browse/src/meta-commands.ts:140-165]()

**Sources:** [browse/src/meta-commands.ts:43-171](), [browse/src/meta-commands.ts:490-497]()

---

## Snapshot System

The `snapshot` command generates a YAML-like accessibility tree. It is the primary way agents perceive the page structure and interactive elements.

*   **Implementation**: Uses `page.ariaSnapshot()` to retrieve the tree without DOM mutation. [browse/src/snapshot.ts:159]()
*   **Ref Assignment**: Parses the tree and assigns `@eN` (interactive) or structural refs. [browse/src/snapshot.ts:167-175]()
*   **Interactive Mode (`-i`)**: Filters the tree to roles like `button`, `link`, and `textbox`. [browse/src/snapshot.ts:28-34](), [browse/src/snapshot.ts:63]()
*   **Diff Mode (`-D`)**: Compares the current snapshot against a baseline stored in the `TabSession`. [browse/src/snapshot.ts:67](), [browse/src/meta-commands.ts:592-602]()

**Sources:** [browse/src/snapshot.ts:1-18](), [browse/src/snapshot.ts:138-175](), [browse/src/commands.ts:60-64]()

---

## Batch Execution and Chaining

### chain

Executes multiple commands in a single request. It tokenizes pipe-delimited segments using `tokenizePipeSegment` [browse/src/meta-commands.ts:27-41]() to respect double-quoted strings.

```mermaid
graph TD
    Input["'goto google.com | screenshot'"]
    Tokenizer["tokenizePipeSegment()<br/>browse/src/meta-commands.ts::tokenizePipeSegment"]
    Loop["For each command segment"]
    Executor["executeCommand() callback<br/>browse/test/commands.test.ts::makeChainExecute"]
    Registry["ALL_COMMANDS check<br/>browse/src/commands.ts"]
    
    Input --> Tokenizer
    Tokenizer --> Loop
    Loop --> Executor
    Executor --> Registry
    Registry --> Loop
    Loop --> FinalResult["Join results with \\n\\n"]
```

**Diagram: Chain command logic flow**

**Sources:** [browse/src/meta-commands.ts:25-41](), [browse/src/meta-commands.ts:640-687](), [browse/test/commands.test.ts:58-81]()

---

## Comparison and Monitoring

*   **`diff <url1> <url2>`**: Fetches clean text from two URLs using `getCleanText` [browse/src/read-commands.ts:164]() and produces a unified diff using the `diff` library. [browse/src/meta-commands.ts:689-729]()
*   **`memory [--json]`**: Snapshots the Bun heap, per-tab JS heaps, and Chromium process tree using `bm.getMemorySnapshot()` [browse/src/browser-manager.ts:1990-2058](). [browse/src/meta-commands.ts:756-760]()
*   **`url`**: Prints the current URL of the active tab. [browse/src/meta-commands.ts:468-472]()
*   **`status`**: Returns the server's health status and metadata (PID, port, version). [browse/src/meta-commands.ts:474-478]()

**Sources:** [browse/src/meta-commands.ts:689-760](), [browse/src/read-commands.ts:164-180](), [browse/src/browser-manager.ts:1990-2058]()

---

## Handoff and Resume

The `browse` daemon supports transitioning between headless and headed (visible) browser modes, and even handing off control to an external browser like GBrowser.

*   **`handoff`**: Launches a headed browser instance, transfers the current session state (cookies, local storage, current URL), and then stops the headless daemon. This allows a user to take over browsing from where the agent left off. [browse/src/meta-commands.ts:762-800]()
*   **`resume`**: Connects to an existing headed browser instance (e.g., GBrowser) and takes control of a specific tab. This is the inverse of `handoff`. [browse/src/meta-commands.ts:802-830]()
*   **`connect`**: Connects to an existing headed browser instance without transferring state. [browse/src/meta-commands.ts:832-840]()
*   **`disconnect`**: Disconnects from a headed browser instance, returning control to the user. [browse/src/meta-commands.ts:842-846]()
*   **`focus`**: Brings the headed browser window to the foreground. [browse/src/meta-commands.ts:848-852]()

**Sources:** [browse/src/meta-commands.ts:762-852](), [browse/src/browser-manager.ts:1010-1060]()

---

## Browser Skills and Domain Skills

These commands allow the execution of predefined sequences of browser actions, often tailored for specific tasks or domains.

*   **`skill <skill_name> [args...]`**: Executes a browser-specific skill. These skills are typically defined within the `browse` codebase and provide higher-level abstractions over raw browser commands. The `handleSkillCommand` function [browse/src/browser-skill-commands.ts:10-12]() is responsible for dispatching these. [browse/src/meta-commands.ts:854-860]()
*   **`domain-skill <domain> <skill_name> [args...]`**: Executes a skill specific to a particular domain. This allows for specialized interactions with known websites or web applications. The `handleDomainSkillCommand` function [browse/src/domain-skill-commands.ts:10-12]() handles these requests. [browse/src/meta-commands.ts:862-868]()

**Sources:** [browse/src/meta-commands.ts:854-868](), [browse/src/browser-skill-commands.ts:10-12](), [browse/src/domain-skill-commands.ts:10-12]()

---

## Raw CDP Calls

*   **`cdp <method> [params_json]`**: Allows direct interaction with the Chrome DevTools Protocol (CDP). This is a powerful, low-level command for advanced use cases or debugging. The `withCdpSession` utility [browse/src/cdp-bridge.ts:10-12]() is used to establish a CDP session and send commands. [browse/src/meta-commands.ts:870-876]()

**Sources:** [browse/src/meta-commands.ts:870-876](), [browse/src/cdp-bridge.ts:10-12]()

---

## Server Control

*   **`stop`**: Shuts down the `browse` daemon. This command uses the `activeShutdown` callback provided to `handleMetaCommand` [browse/src/meta-commands.ts:430]() to gracefully terminate the server process. [browse/src/meta-commands.ts:480-484]()
*   **`restart`**: Restarts the `browse` daemon. This is typically handled by the CLI client, which detects a stopped server and relaunches it. [browse/src/meta-commands.ts:486-488]()

**Sources:** [browse/src/meta-commands.ts:480-488](), [browse/src/server.ts:106-108]()

---

