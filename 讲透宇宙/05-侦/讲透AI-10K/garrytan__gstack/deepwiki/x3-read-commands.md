<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gstack · extra page Read Commands · fetched 2026-11-19 -->

# Read Commands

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



Read commands are non-mutating operations that extract data from web pages without changing browser state. They cover content extraction, JavaScript execution, element inspection, observability, state access, and performance metrics. All read commands are implemented in `handleReadCommand()` and return text or JSON to stdout.

For mutating operations like navigation and interaction, see [4.5.2 Write Commands](). For server management and screenshots, see [4.5.3 Meta Commands]().

---

## Command Dispatch Architecture

The `handleReadCommand` function serves as the central dispatcher for all non-mutating browser operations. It receives the command name and arguments from the server's HTTP handler and interacts with the `TabSession` to access the current Playwright `Page` or `Frame` object.

### Code Entity Mapping: Read Command Flow
This diagram maps the natural language request to the specific code entities responsible for processing read operations.

```mermaid
graph TB
    subgraph "Request Flow"
    Server["server.ts<br/>buildFetchHandler()"]
    Router["Command Router<br/>(READ_COMMANDS Set)"]
    Handler["handleReadCommand()<br/>read-commands.ts"]
    Session["TabSession<br/>tab-session.ts"]
    Target["Active Frame or Page<br/>session.getActiveFrameOrPage()"]
    end

    Server -->|"command: 'text'<br/>args: []"| Router
    Router -->|"matches READ_COMMANDS"| Handler
    Handler -->|"session.getPage()"| Session
    Handler -->|"session.getActiveFrameOrPage()"| Target

    Handler -->|"target.evaluate()"| Target
    Handler -->|"target.locator().innerHTML()"| Target
    Handler -->|"target.locator().ariaSnapshot()"| Target

    Target -->|"extracted data"| Handler
    Handler -->|"string or JSON"| Server
    Server -->|"HTTP 200 Response"| CLI["CLI stdout"]
```

**Sources:** [browse/src/server.ts:17-17](), [browse/src/read-commands.ts:1-165](), [browse/src/commands.ts:21-21](), [browse/src/server.ts:138-142]()

---

## Command Categories

| Category | Commands | Return Format | Primary Use Case |
|----------|----------|---------------|------------------|
| **Content Extraction** | `text`, `html`, `links`, `forms`, `accessibility`, `media`, `data` | Plain text or JSON | Extract structured content from pages |
| **JavaScript Execution** | `js`, `eval` | String or JSON | Execute arbitrary JavaScript in page context |
| **Element Inspection** | `css`, `attrs`, `is`, `inspect` | String or JSON | Query computed styles, attributes, and state |
| **Observability** | `console`, `network`, `dialog` | Timestamped logs | Debug page behavior and track events |
| **Browser State** | `cookies`, `storage` | JSON | Inspect client-side state |
| **Performance** | `perf` | Key-value timing metrics | Measure page load performance |

**Sources:** [browse/src/read-commands.ts:1-6](), [browse/src/commands.ts:21-21](), [browse/src/commands.ts:100-118]()

---

## Content Extraction & Security

### Security Envelope & Filters
Read commands that return untrusted third-party content (e.g., `text`, `html`, `links`) are wrapped in a security envelope to prevent prompt injection. The system also runs content filters to detect exfiltration attempts (e.g., to Webhook.site or RequestBin).

**Implementation:** [browse/src/commands.ts:83-89](), [browse/src/content-security.ts:202-218]()

```mermaid
graph LR
    subgraph "Extraction Pipeline"
    CMD["Read Command"]
    MARK["markHiddenElements()<br/>Injection Detection"]
    EVAL["target.evaluate()<br/>DOM traversal"]
    FILTER["runContentFilters()<br/>Exfiltration Check"]
    WRAP["wrapUntrustedContent()<br/>Security Envelope"]
    end

    CMD --> MARK
    MARK --> EVAL
    EVAL --> FILTER
    FILTER --> WRAP
    WRAP --> STDOUT["CLI Output"]
```

**Sources:** [browse/src/commands.ts:54-64](), [browse/src/content-security.ts:88-164](), [browse/src/content-security.ts:202-218]()

### `text` - Clean Page Text
Extracts visible text from the page body. It uses `getCleanTextWithStripping` to remove `script`, `style`, `noscript`, and `svg` tags, as well as elements marked as hidden (e.g., zero-pixel fonts or same-color text used for injection).

**Implementation:** [browse/src/read-commands.ts:161-177](), [browse/src/content-security.ts:170-186]()

**Sources:** [browse/src/read-commands.ts:161-177](), [browse/src/content-security.ts:170-186]()

---

### `html` - Raw HTML Content
Returns full page HTML or innerHTML of a specific element.
- `browse html` - Full page HTML.
- `browse html <selector|@ref>` - Element innerHTML.

**Sources:** [browse/src/commands.ts:102-102](), [browse/src/read-commands.ts:4-5]()

---

### `links` - Extract All Hyperlinks
Finds all `<a href>` elements and returns their text and URLs in the format `Text → URL`.

**Sources:** [browse/src/commands.ts:103-103](), [browse/test/commands.test.ts:161-167]()

---

### `forms` - Form Field Discovery
Extracts structured form metadata including actions, methods, and field types (input, select, textarea).

**Sources:** [browse/src/commands.ts:104-104](), [browse/test/commands.test.ts:169-181]()

---

## JavaScript Execution Commands

### Security and Wrapping
The `js` and `eval` commands include a wrapping mechanism to support `await` keywords in top-level code by injecting an async IIFE.

- `hasAwait(code)`: Detects `await` keywords [browse/src/read-commands.ts:26-29]().
- `needsBlockWrapper(code)`: Checks if code contains multi-line logic or declarations like `const` [browse/src/read-commands.ts:117-126]().
- `wrapForEvaluate(code)`: Wraps code in `(async()=>{ ... })()` if needed [browse/src/read-commands.ts:129-136]().

### Output Redirection (`--out`)
Allows writing execution results (e.g., a PNG data URL from a canvas) directly to disk, avoiding large stdout transfers.
- `parseOutArgs(args)`: Extracts `--out` and `--raw` flags [browse/src/read-commands.ts:154-175]().
- `writeEvalResult(outPath, str, opts)`: Handles the file write and base64 decoding [browse/src/read-commands.ts:180-205]().

**Sources:** [browse/src/read-commands.ts:26-205](), [browse/src/commands.ts:109-110]()

---

## Element Inspection Commands

### `is` - State Check
Checks element states: `visible`, `hidden`, `enabled`, `disabled`, `checked`, `editable`, and `focused`.

**Sources:** [browse/src/commands.ts:113-113](), [browse/src/read-commands.ts:4-5]()

---

### `inspect` - CDP Inspector
Uses the Chrome DevTools Protocol to retrieve deep element metadata, including the accessibility tree, box model, and computed styles.

**Implementation:** [browse/src/cdp-inspector.ts:1-43](), [browse/src/read-commands.ts:15-15]()

**Sources:** [browse/src/read-commands.ts:15-15](), [browse/src/commands.ts:18-18]()

---

## Observability Commands

### Buffer Architecture
Events are captured by Playwright listeners in `BrowserManager` and stored in circular memory buffers.

```mermaid
graph TB
    subgraph "Chromium Events"
        ConsoleEv["page.on('console')"]
        NetworkEv["page.on('response')"]
        DialogEv["page.on('dialog')"]
    end

    subgraph "In-Memory Buffers (buffers.ts)"
        ConsoleBuf["consoleBuffer<br/>CircularBuffer"]
        NetworkBuf["networkBuffer<br/>CircularBuffer"]
        DialogBuf["dialogBuffer<br/>CircularBuffer"]
    end

    subgraph "Read Command Handlers"
        ConsoleCmd["browse console"]
        NetworkCmd["browse network"]
        DialogCmd["browse dialog"]
    end

    ConsoleEv --> ConsoleBuf
    NetworkEv --> NetworkBuf
    DialogEv --> DialogBuf

    ConsoleCmd --> ConsoleBuf
    NetworkCmd --> NetworkBuf
    DialogCmd --> DialogBuf
```

**Sources:** [browse/src/browser-manager.ts:20-20](), [browse/src/read-commands.ts:10-10](), [browse/src/commands.ts:114-116]()

---

## Browser State & Performance

### `cookies` - Cookie Inspection
Returns cookies in JSON. Sensitive values are redacted using `SENSITIVE_COOKIE_NAME` and `SENSITIVE_COOKIE_VALUE` regex patterns.

**Implementation:** [browse/src/read-commands.ts:22-23](), [browse/src/commands.ts:117-117]()

**Sources:** [browse/src/read-commands.ts:22-23](), [browse/src/commands.ts:117-117]()

---

### `perf` - Navigation Timing
Returns page load performance metrics using the browser's `performance.getEntriesByType('navigation')` API.

**Sources:** [browse/src/commands.ts:119-119](), [browse/src/read-commands.ts:5-5]()

---

