<!-- source: DeepWiki mcp.deepwiki.com · repo superjack2050/1688-cli · page 8 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/JSON_CONTRACTS.md](docs/JSON_CONTRACTS.md)
- [package.json](package.json)
- [src/commands/cart-add.ts](src/commands/cart-add.ts)
- [src/commands/cart-list.ts](src/commands/cart-list.ts)
- [src/commands/debug.ts](src/commands/debug.ts)
- [src/commands/feedback.ts](src/commands/feedback.ts)
- [src/commands/inbox.ts](src/commands/inbox.ts)
- [src/commands/search.ts](src/commands/search.ts)
- [src/daemon/client.ts](src/daemon/client.ts)
- [src/session/dispatch.ts](src/session/dispatch.ts)
- [src/session/events.ts](src/session/events.ts)
- [src/session/im-cards.ts](src/session/im-cards.ts)
- [src/session/im-ws.ts](src/session/im-ws.ts)
- [src/session/navigation-guard.ts](src/session/navigation-guard.ts)
- [src/session/paths.ts](src/session/paths.ts)
- [tests/debug.test.ts](tests/debug.test.ts)
- [tests/events.test.ts](tests/events.test.ts)
- [tests/im-cards.test.ts](tests/im-cards.test.ts)
- [tests/inbox.test.ts](tests/inbox.test.ts)
- [tests/navigation-guard.test.ts](tests/navigation-guard.test.ts)

</details>



This page defines the technical terms, abbreviations, and domain-specific concepts used throughout the `1688-cli` codebase. It serves as a reference for onboarding engineers to understand how 1688.com's internal mechanisms are abstracted into the CLI's architecture.

## Core System Concepts

### Profile
A **Profile** is an isolated runtime environment containing its own browser cookies, local storage, and daemon process. By default, the CLI uses the `default` profile, but users can create multiple isolated buyer identities using the `--profile <name>` flag [src/session/paths.ts:14-17]().

### Daemon
A background process scoped to a specific **Profile**. It maintains a "warm" Playwright browser context to eliminate the overhead of launching Chromium for every command.
*   **IPC:** Communication occurs via Unix sockets (macOS/Linux) or Named Pipes (Windows) [src/session/paths.ts:32-53]().
*   **Concurrency:** The daemon uses an `opChain` to ensure commands are executed sequentially to avoid session conflicts [src/daemon/protocol.ts]().

### MTOP (Mobile Taobao Open Platform)
The primary API gateway used by 1688.com (and the broader Alibaba ecosystem). The CLI captures and parses MTOP responses to obtain structured data that is otherwise difficult to scrape from the DOM.
*   **JSONP Parsing:** MTOP responses are typically wrapped in JSONP callbacks, which are handled by `parseMtopJsonp` [src/session/mtop.ts]().

### Dispatch Layer
 The routing logic that decides whether a command should run inside the **Daemon** (fast) or **Inline** (slow, standalone process).
*   **Lazy Loading:** Command executors are loaded only when needed to keep the CLI entrypoint fast [src/session/dispatch.ts:31-100]().
*   **Pause/Resume:** If an inline command (like `--headed` mode) needs the profile lock, it will automatically pause the running daemon [src/session/dispatch.ts:197-210]().

---

## Domain Specific Terms

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Offer** | A product listing on 1688. Often referred to by an `offerId`. | [src/session/search-mtop.ts:16]() |
| **SKU / Spec** | A specific variation of an offer (e.g., "Red, Size Large"). | [src/commands/cart-add.ts:61-67]() |
| **specId** | A 1688-internal unique identifier for a SKU variation, used in cart and checkout operations. | [src/commands/cart-add.ts:193-206]() |
| **Member ID** | The unique identifier for a user or supplier (e.g., `b2b-12345`). | [src/commands/inbox.ts:44]() |
| **LWP** | Lightweight Web Protocol. A WebSocket-based protocol used by the 1688 IM (WangWang) client for real-time messaging. | [src/session/im-ws.ts]() |
| **DeepPro** | A sourcing mode that performs a keyword search and then immediately fetches full `OfferResult` details for every result. | [src/commands/search.ts:149-164]() |

---

## Data Flow: Sourcing and Capture
The following diagram illustrates how a natural language request for a "search" is transformed into structured JSON through the MTOP interception layer.

**Search Data Flow: Natural Language to Code Entity**
```mermaid
graph TD
    User["User: '1688 search 键盘'"] -- "1. CLI Entry" --> CliTs["src/cli.ts"]
    CliTs -- "2. Dispatch" --> Dispatch["src/session/dispatch.ts"]
    Dispatch -- "3. Execute" --> SearchTs["src/commands/search.ts"]
    
    subgraph "Browser Space (Playwright)"
        SearchTs -- "4. navigateTo" --> Page["playwright.Page"]
        Page -- "5. Network Request" --> MtopAPI["mtop.1688.search.searchOffer"]
    end
    
    subgraph "Interception Layer"
        Capture["src/session/search-capture.ts"] -- "6. Intercept" --> MtopAPI
        Capture -- "7. Parse JSONP" --> MtopUtils["src/session/mtop.ts"]
    end
    
    MtopUtils -- "8. Map to Entity" --> OfferEntity["src/session/search-mtop.ts: Offer Interface"]
    OfferEntity -- "9. Emit JSON" --> Output["src/io/output.ts"]
    Output -- "10. Result" --> FinalJSON["{ 'offers': [...] }"]
```
**Sources:** [src/commands/search.ts:88-121](), [src/session/dispatch.ts:110-195](), [src/session/search-capture.ts](), [src/session/mtop.ts]()

---

## Technical Infrastructure

### Response Capture
A mechanism to "wait" for a specific network response during a page action. This is used when the data is loaded asynchronously via MTOP after the initial page load.
*   **Matcher:** A regex or function that identifies the target URL [src/session/response-capture.ts]().
*   **Parser:** A function that extracts and transforms the raw response text into a typed object.

### Navigation Guard
A safety layer that monitors page transitions to detect 1688's anti-bot measures, such as:
*   **Risk Control (Slider):** Detected when the URL contains `punish` or `sec.1688.com` [src/session/navigation-guard.ts]().
*   **Login Redirect:** Detected when the browser is kicked to `login.1688.com`.

### Event Lifecycle
Every command execution generates a `CommandEvent` which is persisted to `~/.1688/events.jsonl`. This provides a searchable audit log of all CLI activity, including request IDs and duration [src/session/events.ts:110-131]().

---

## Implementation Mapping
This diagram bridges the conceptual "Buyer Journey" to the specific implementation classes and files within the codebase.

**Buyer Journey to Code Mapping**
```mermaid
graph LR
    subgraph "Discovery (Sourcing)"
        Search["1688 search"] --> SearchExec["src/commands/search.ts"]
        Offer["1688 offer"] --> OfferExec["src/commands/offer.ts"]
        Inspect["1688 supplier inspect"] --> InspectExec["src/commands/supplier-inspect.ts"]
    end

    subgraph "Transaction (Cart/Checkout)"
        CartAdd["1688 cart add"] --> Hijack["src/commands/cart-add.ts: window.lib.mtop.request hijack"]
        Confirm["1688 checkout confirm"] --> Safety["docs/SAFETY.md: Write-Action Safety"]
    end

    subgraph "Communication (IM)"
        Inbox["1688 inbox"] --> WsCapture["src/session/im-ws.ts: collectWsFrames"]
        Chat["1688 seller chat"] --> CardDecoder["src/session/im-cards.ts: decodeLastMessage"]
    end

    subgraph "Session & Auth"
        Login["1688 login"] --> AuthDir["src/auth/"]
        State["Profile State"] --> StateFile["src/session/state.ts: state.json"]
    end
```
**Sources:** [src/commands/cart-add.ts:161-218](), [src/session/im-ws.ts:16-20](), [src/session/im-cards.ts:11-12](), [src/session/state.ts](), [src/commands/offer.ts]()

---

## Directory & File Glossary

| Path | Purpose |
| :--- | :--- |
| `~/.1688/` | The `BB1688_HOME` directory. Root for all profiles [src/session/paths.ts:6-8](). |
| `daemon.sock` | The Unix socket used for IPC between CLI and Daemon [src/session/paths.ts:52](). |
| `state.json` | Persisted session metadata (nick, memberId, login time) [src/session/paths.ts:24-26](). |
| `runs/` | Directory containing artifacts (screenshots, HTML) from failed or debugged runs [src/session/paths.ts:83-85](). |
| `events.jsonl` | The global log of all command executions [src/session/paths.ts:87-89](). |
| `src/io/errors.ts` | Definition of `CliError` and standard exit codes (e.g., `3` for NOT_LOGGED_IN) [src/io/errors.ts](). |

**Sources:** [src/session/paths.ts](), [src/io/errors.ts](), [package.json]()