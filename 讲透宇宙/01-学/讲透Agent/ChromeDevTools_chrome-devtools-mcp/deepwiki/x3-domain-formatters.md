<!-- source: DeepWiki mcp.deepwiki.com · repo ChromeDevTools/chrome-devtools-mcp · extra page Domain Formatters · fetched 2026-11-13 -->

# Domain Formatters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/formatters/CommentFormatter.ts](src/formatters/CommentFormatter.ts)
- [src/formatters/ConsoleFormatter.ts](src/formatters/ConsoleFormatter.ts)
- [src/formatters/CssFormatter.ts](src/formatters/CssFormatter.ts)
- [src/formatters/HeapSnapshotFormatter.ts](src/formatters/HeapSnapshotFormatter.ts)
- [src/formatters/IssueFormatter.ts](src/formatters/IssueFormatter.ts)
- [src/formatters/NetworkFormatter.ts](src/formatters/NetworkFormatter.ts)
- [src/third_party/index.ts](src/third_party/index.ts)
- [src/utils/text.ts](src/utils/text.ts)
- [tests/McpContext.test.js.snapshot](tests/McpContext.test.js.snapshot)
- [tests/formatters/CommentFormatter.test.js.snapshot](tests/formatters/CommentFormatter.test.js.snapshot)
- [tests/formatters/CommentFormatter.test.ts](tests/formatters/CommentFormatter.test.ts)
- [tests/formatters/ConsoleFormatter.test.js.snapshot](tests/formatters/ConsoleFormatter.test.js.snapshot)
- [tests/formatters/ConsoleFormatter.test.ts](tests/formatters/ConsoleFormatter.test.ts)
- [tests/formatters/ConsoleFormatterGrouping.test.ts](tests/formatters/ConsoleFormatterGrouping.test.ts)
- [tests/formatters/CssFormatter.test.js.snapshot](tests/formatters/CssFormatter.test.js.snapshot)
- [tests/formatters/CssFormatter.test.ts](tests/formatters/CssFormatter.test.ts)
- [tests/formatters/HeapSnapshotFormatter.test.js.snapshot](tests/formatters/HeapSnapshotFormatter.test.js.snapshot)
- [tests/formatters/HeapSnapshotFormatter.test.ts](tests/formatters/HeapSnapshotFormatter.test.ts)
- [tests/formatters/IssueFormatter.test.js.snapshot](tests/formatters/IssueFormatter.test.js.snapshot)
- [tests/formatters/IssueFormatter.test.ts](tests/formatters/IssueFormatter.test.ts)
- [tests/formatters/NetworkFormatter.test.ts](tests/formatters/NetworkFormatter.test.ts)
- [tests/mocks.ts](tests/mocks.ts)

</details>



This page details the implementation and data flow of the domain-specific formatting layer in `chrome-devtools-mcp`. Formatters are responsible for transforming raw CDP (Chrome DevTools Protocol), Puppeteer, and DevTools frontend internal models into clean, structured, agent-readable text (`toString()`, `toStringDetailed()`) and JSON objects (`toJSON()`, `toJSONDetailed()`).

---

## 1. NetworkFormatter

`NetworkFormatter` encapsulates HTTP request and response inspection, formatting network events into concise logs or detailed inspection payloads with support for header redaction and body persistence.

### Key Classes and Functions
- `NetworkFormatter` class defined in `[src/formatters/NetworkFormatter.ts:52-218]()`.
- `NetworkFormatter.from()` asynchronous factory: initializes the formatter and optionally loads detailed payloads via `[src/formatters/NetworkFormatter.ts:65-74]()`.
- `#loadDetailedData()`: fetches post data or response buffers, enforcing size limits (`BODY_CONTEXT_SIZE_LIMIT = 10000`) or writing them to disk if `requestFilePath` / `responseFilePath` are supplied with a `saveFile` callback [src/formatters/NetworkFormatter.ts:76-149]().
- `#redactNetworkHeaders()`: sanitizes sensitive headers using DevTools frontend helpers (`[src/formatters/NetworkFormatter.ts:169-181]()`).

### Data Flow & Serialization
1. **Concise View (`toJSON()`)**: Outputs HTTP method, full URL (with concise representation truncating strings exceeding `URL_CONTEXT_SIZE_LIMIT`), status code (or `[pending]` / error text), and UI selection flags [src/formatters/NetworkFormatter.ts:159-167]().
2. **Detailed View (`toJSONDetailed()`)**: Recursively processes `redirectChain()`, extracts request and response headers (optionally redacted), captures body content or file paths, and logs request failures [src/formatters/NetworkFormatter.ts:183-217]().

```mermaid
graph TD
    A["HTTPRequest"] -->|NetworkFormatter.from| B["NetworkFormatter"]
    B -->|options.fetchData=true| C["#loadDetailedData"]
    C -->|Has Post Data| D["Fetch/Save Request Body"]
    C -->|Has Response| E["Buffer Response / Save to File"]
    B -->|toJSON| F["NetworkRequestConcise"]
    B -->|toJSONDetailed| G["NetworkRequestDetailed"]
    G -->|Includes| H["Redirect Chain & Sanitized Headers"]

    Sources: [src/formatters/NetworkFormatter.ts:52-217]()
```

Sources: [src/formatters/NetworkFormatter.ts:52-218]()

---

## 2. ConsoleFormatter

`ConsoleFormatter` parses console messages and unhandled runtime exceptions (`UncaughtError`), producing structured diagnostics enriched with source-mapped stack traces, cause chains, and DevTools ignore-list filtering.

### Key Classes and Functions
- `ConsoleFormatter` class defined in `[src/formatters/ConsoleFormatter.ts:51-470]().`
- `ConsoleFormatter.from()`: processes `ConsoleMessage` or `UncaughtError` instances, querying `IgnoreListManager` to filter out ignore-listed frames [src/formatters/ConsoleFormatter.ts:87-187]().
- `SymbolizedError`: resolves error objects, stack traces, and `cause` property chains across targets [src/formatters/ConsoleFormatter.ts:116-124]().
- `createStackTraceForConsoleMessage`: integrates with DevTools frontend stack trace engines to reconstruct source-mapped positions [src/formatters/ConsoleFormatter.ts:171]() (`[src/devtools/DevtoolsUtils.js]()`).

### Grouping and Cause Chains
Console messages support chronological grouping and cause hierarchies. When an error encapsulates a nested exception via `cause`, `SymbolizedError` recursively traverses the cause chain, appending `Caused by:` annotations to the serialized output. Stack trace fragment separators (e.g., `--- setTimeout ---`, `--- await ---`) demarcate asynchronous boundaries.

```mermaid
graph TD
    A["ConsoleMessage | UncaughtError"] -->|ConsoleFormatter.from| B["ConsoleFormatter"]
    B -->|Check ignoreListManager| C["Filter Ignored Frames"]
    B -->|Resolve Arguments| D["Evaluate Remote Objects"]
    B -->|Fetch Stack Trace| E["SymbolizedError / createStackTraceForConsoleMessage"]
    E -->|Traverse Cause Chain| F["Format Nested Causes"]
    B -->|toStringDetailed| G["Structured Diagnostic Output"]

    Sources: [src/formatters/ConsoleFormatter.ts:51-187]()
```

Sources: [src/formatters/ConsoleFormatter.ts:51-470]()

---

## 3. IssueFormatter

`IssueFormatter` processes DevTools issue models (such as Content Security Policy violations, cookie issues, mixed content warnings, and header deprecations) into standardized agent-consumable text and JSON payloads.

### Key Classes and Functions
- `IssueFormatter` defined in `[src/formatters/IssueFormatter.ts]()`.
- Formats issue codes, descriptions, mitigation steps, and affected resource contexts (URLs, frame IDs, request IDs).

Sources: [src/formatters/IssueFormatter.ts]()

---

## 4. CssFormatter

`CssFormatter` processes matched style models from DevTools CSS agents to format the CSS cascade for specific element UIDs, including inline styles, matched rules, inheritance chains, pseudo-elements, at-rules, keyframes, and container queries.

### Key Classes and Functions
- `CssFormatter` class defined in `[src/formatters/CssFormatter.ts]()`.
- `CascadeRule` union type covering `NodeStyleRule`, `AnimationRule`, `MatchedRule`, `InheritedRule`, `PseudoElementRule`, `KeyframesRule`, `AtRule`, `PositionTryRule`, `PropertyRule`, and `FunctionRule` [src/formatters/CssFormatter.ts:180-190]().
- `CssPropertyStatus`: tracks property state as `'active'`, `'overloaded'`, `'invalid'`, or `'disabled'` [src/formatters/CssPropertyStatus:34-35]().
- `AncestorCSSRule`: represents ancestor at-rules enclosing a CSS rule, such as `@layer`, `@media`, `@supports`, `@container`, `@starting-style`, `@navigation`, and nesting selectors [src/formatters/CssFormatter.ts:37-70]().

### Container Queries & Ancestor At-Rules
When inspecting styles for elements governed by responsive container queries or nested within CSS layers and media queries, `CssFormatter` builds an hierarchical representation (`ancestors`) that reflects the nested scope indentation in `toString()` outputs. Container details associate query descriptors with matching container element UIDs [src/formatters/CssFormatter.ts:14-25]().

```mermaid
graph TD
    A["MatchedStyles Model"] -->|CssFormatter| B["Extract Cascade Rules"]
    B --> C["Matched / Inherited Rules"]
    B --> D["Pseudo-Element Rules"]
    B --> E["Ancestor At-Rules (@layer, @media, @container)"]
    C --> F["StructuredCssProperty Status (active/overloaded/invalid)"]
    E --> G["Hierarchical Indented Output"]

    Sources: [src/formatters/CssFormatter.ts:1-250]()
```

Sources: [src/formatters/CssFormatter.ts:1-1246]()

---

## 5. HeapSnapshotFormatter

`HeapSnapshotFormatter` converts heap snapshot aggregations, nodes, edges, retaining paths, and diff summaries into human-readable CSV or structured JSON formats.

### Key Classes and Functions
- `HeapSnapshotFormatter` class defined in `[src/formatters/HeapSnapshotFormatter.ts:135-449]()`.
- `formatName()`: truncates strings exceeding `MAX_NAME_LENGTH` (100 characters) and escapes control characters [src/formatters/HeapSnapshotFormatter.ts:33-40]().
- `formatNodes()`: formats node or edge lists into CSV tables [src/formatters/HeapSnapshotFormatter.ts:142-173]().
- `formatRetainingPaths()`: renders indented trees of retaining edges [src/formatters/HeapSnapshotFormatter.ts:175-199]().
- `collectRankedContexts()`: filters and sorts context analysis results by dead-field retained size scores [src/formatters/HeapSnapshotFormatter.ts:82-109]().

Sources: [src/formatters/HeapSnapshotFormatter.ts:1-449]()

---

## 6. CommentFormatter

`CommentFormatter` manages the serialization and formatting of DevTools comment threads and annotation notes attached to workspace sources, elements, or network items.

### Key Classes and Functions
- `CommentFormatter` defined in `[src/formatters/CommentFormatter.ts]()`.
- Coordinates with `DevToolsCommentBridge` to expose collaborative annotation threads to AI agents.

Sources: [src/formatters/CommentFormatter.ts]()

---

