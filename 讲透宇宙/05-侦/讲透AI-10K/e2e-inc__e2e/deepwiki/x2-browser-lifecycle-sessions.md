<!-- source: DeepWiki mcp.deepwiki.com · repo e2e-inc/e2e · extra page Browser Lifecycle & Sessions · fetched 2026-11-19 -->

# Browser Lifecycle & Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/app-command-exit.md](.changeset/app-command-exit.md)
- [.fallowrc.json](.fallowrc.json)
- [apps/testbed/tests/download.e2e.ts](apps/testbed/tests/download.e2e.ts)
- [apps/testbed/tests/request-continue.e2e.ts](apps/testbed/tests/request-continue.e2e.ts)
- [apps/testbed/tests/request-fulfill.e2e.ts](apps/testbed/tests/request-fulfill.e2e.ts)
- [docs/browser.mdx](docs/browser.mdx)
- [docs/reference/web.mdx](docs/reference/web.mdx)
- [packages/e2e/src/run/declared-processes.ts](packages/e2e/src/run/declared-processes.ts)
- [packages/e2e/src/run/provision.ts](packages/e2e/src/run/provision.ts)
- [packages/e2e/src/run/standalone.ts](packages/e2e/src/run/standalone.ts)
- [packages/e2e/tests/integration/shared-app-processes.test.ts](packages/e2e/tests/integration/shared-app-processes.test.ts)
- [packages/e2e/tests/unit/declared-processes.test.ts](packages/e2e/tests/unit/declared-processes.test.ts)
- [packages/web/README.md](packages/web/README.md)
- [packages/web/src/attempt-session.ts](packages/web/src/attempt-session.ts)
- [packages/web/src/browser.ts](packages/web/src/browser.ts)
- [packages/web/src/engine.ts](packages/web/src/engine.ts)
- [packages/web/src/index.ts](packages/web/src/index.ts)
- [packages/web/src/observation-capture.ts](packages/web/src/observation-capture.ts)
- [packages/web/src/route-options.ts](packages/web/src/route-options.ts)
- [packages/web/src/video.ts](packages/web/src/video.ts)
- [packages/web/tests/integration/media.test.ts](packages/web/tests/integration/media.test.ts)
- [packages/web/tests/integration/protected-app.test.ts](packages/web/tests/integration/protected-app.test.ts)
- [packages/web/tests/integration/routes.test.ts](packages/web/tests/integration/routes.test.ts)
- [packages/web/tests/integration/wait-for-response.test.ts](packages/web/tests/integration/wait-for-response.test.ts)
- [packages/web/tests/types/connection.ts](packages/web/tests/types/connection.ts)
- [packages/web/tests/types/routes.ts](packages/web/tests/types/routes.ts)
- [packages/web/tests/unit/attempt-session.test.ts](packages/web/tests/unit/attempt-session.test.ts)
- [packages/web/tests/unit/browser-provider.test.ts](packages/web/tests/unit/browser-provider.test.ts)
- [packages/web/tests/unit/cdp-connect.test.ts](packages/web/tests/unit/cdp-connect.test.ts)
- [packages/web/tests/unit/protected-app-options.test.ts](packages/web/tests/unit/protected-app-options.test.ts)
- [packages/web/tests/unit/route-options.test.ts](packages/web/tests/unit/route-options.test.ts)
- [packages/web/tests/unit/surface-guard.test.ts](packages/web/tests/unit/surface-guard.test.ts)
- [packages/web/tests/unit/surface-lifecycle.test.ts](packages/web/tests/unit/surface-lifecycle.test.ts)
- [packages/web/tests/unit/video.test.ts](packages/web/tests/unit/video.test.ts)

</details>



The `@e2e-dev/web` package implements the web engine for e2e, driving Chromium, Firefox, and WebKit through Playwright [docs/reference/web.mdx:8-10](). This page details the internal architecture governing the browser lifecycle, attempt sessions, CDP connections, leased browser providers, request routing, screencast video recording, and protected application boundaries.

---

## 1. Engine Configuration & Initialization

The web engine is configured using the `web()` factory function [packages/web/src/engine.ts:57](), which parses and validates user options against the configuration SPI. It enforces mutual exclusivity rules—such as prohibiting `connect` alongside a hosted `BrowserProvider` [packages/web/src/engine.ts:71]—and initializes the underlying `PlaywrightSurface` [packages/web/src/engine.ts:105] instance.

The lifecycle bridges high-level test declarations to low-level Playwright primitives through explicit SPI hooks: `prepare`, `startAttempt`, `settleAttempt`, `endAttempt`, and `dispose` [packages/web/src/engine.ts:111-118]().

```mermaid
graph TD
    A["ConfigUserSpace"] -->|calls| B["web(options) [packages/web/src/engine.ts:57]"]
    B -->|validates & instantiates| C["PlaywrightSurface [packages/web/src/surface.ts]"]
    C -->|registers via| D["defineEngine [packages/web/src/engine.ts:106]"]
    D -->|invokes| E["prepare(info) [packages/web/src/surface.ts]"]
    D -->|invokes| F["startAttempt(context) [packages/web/src/surface.ts]"]
    D -->|invokes| G["endAttempt(context) [packages/web/src/surface.ts]"]
```
*Sources: [packages/web/src/engine.ts:57-118](), [packages/web/src/surface.ts:1-100]()*

---

## 2. Attempt Sessions & State Isolation

Each test attempt is managed by an `AttemptSession` instance [packages/web/src/attempt-session.ts:49](). It owns the live binding to the browser context, reference registries (`RefRegistry`), generation tracking tokens, and queuing mechanics for asynchronous operations.

### Key Mechanisms
- **Generation Tokens**: `token()` [packages/web/src/attempt-session.ts:75]() returns an immutable generation object. Asynchronous operations validate this token using `check(token)` [packages/web/src/attempt-session.ts:78](), throwing an `EngineError` with code `NODE_STALE` if the CDP transport or browser context shifted during read execution.
- **Sequential Observations**: `observeInTurn()` [packages/web/src/attempt-session.ts:95]() serializes observation requests, preventing overlapping screen captures from racing and invalidating element handles.

```mermaid
graph TD
    A["AttemptStart"] -->|initializes| B["AttemptSession [packages/web/src/attempt-session.ts:49]"]
    B -->|allocates| C["RefRegistry [packages/web/src/attempt-session.ts:50]"]
    B -->|generates| D["GenerationToken [packages/web/src/attempt-session.ts:74]"]
    E["AsyncReadOperation"] -->|calls| F["check(token) [packages/web/src/attempt-session.ts:78]"]
    F -->|matches generation| G["ProceedExecution"]
    F -->|generation mismatch| H["Throw NODE_STALE [packages/web/src/attempt-session.ts:80]"]
```
*Sources: [packages/web/src/attempt-session.ts:49-125]()*

---

## 3. CDP Connection and Hosted Providers

The web engine communicates with browsers either via local Playwright launches, remote CDP endpoints (`connect.cdpEndpoint`) [docs/reference/web.mdx:141-144](), or managed cloud providers (`BrowserProvider`) [packages/reference/web.mdx:80-91]().

### Connection Strategies
1. **Local Launch**: Playwright spawns a local browser binary using context options defined in `PlaywrightSurface`.
2. **CDP Attach**: Connects over WebSocket to an existing browser instance. When `connect.reconnectEndpoint` is supplied [docs/reference/web.mdx:146-153](), the engine opts into a persistent context allowing recovery after a dropped CDP transport.
3. **Leased Providers**: A `BrowserProvider` leases remote instances per worker slot or per attempt [packages/web/src/provider.ts](). The engine manages cleanup and session teardown via provider-specific release hooks.

```mermaid
graph TD
    A["WebOptions [packages/web/src/surface.ts]"] -->|has connect| B["connectCdp [packages/web/src/browser-connection.ts]"]
    A -->|has browser provider| C["BrowserProvider.acquire [packages/web/src/provider.ts]"]
    B -->|returns| D["BrowserBinding [packages/web/src/cdp-recovery.ts]"]
    C -->|returns| D
    D -->|binds to| E["AttemptSession [packages/web/src/attempt-session.ts]"]
```
*Sources: [docs/reference/web.mdx:138-166](), [packages/web/src/attempt-session.ts:128-140](), [packages/web/src/provider.ts:1-50]()*

---

## 4. Request Interception & Routing

Tests can intercept, modify, or mock network traffic using `browser.route()` [docs/browser.mdx:33-40]() and inspect responses using `browser.waitForResponse()` [docs/browser.mdx:52-60]().

### Route Actions
The `WebRoute` interface [packages/web/src/browser.ts:82]() exposes decision functions:
- `fulfill(response)` [packages/web/src/browser.ts:93](): Responds with status, headers, and json/body/path payloads [packages/web/src/browser.ts:57-68]().
- `continue(overrides)` [packages/web/src/browser.ts:95](): Forwards modified request parameters to the network [packages/web/src/browser.ts:71-80]().
- `fallback()` [packages/web/src/browser.ts:96](): Passes the request to the previously registered route handler.
- `abort()` [packages/web/src/browser.ts:99](): Aborts the request connection.

```mermaid
graph TD
    A["NetworkRequest"] -->|intercepted by| B["browser.route [docs/browser.mdx:33]"]
    B -->|invokes handler| C["WebRoute [packages/web/src/browser.ts:82]"]
    C -->|calls fulfill| D["route.fulfill [packages/web/src/browser.ts:93]"]
    C -->|calls continue| E["route.continue [packages/web/src/browser.ts:95]"]
    C -->|calls fallback| F["route.fallback [packages/web/src/browser.ts:96]"]
    C -->|calls abort| G["route.abort [packages/web/src/browser.ts:99]"]
```
*Sources: [docs/browser.mdx:31-62](), [packages/web/src/browser.ts:57-100]()*

---

## 5. Video Recording and Screencast

When video capture is enabled by the configuration mode, recording is managed by either `VideoRecorder` [packages/web/src/video.ts]() or `ProviderVideo` [packages/web/src/provider-video.ts]().

### Recording Lifecycle
- **Arming**: `VideoRecorder.arm(page)` attaches to Playwright's screencast API, configuring frame size and JPEG quality [packages/web/tests/unit/video.test.ts:32-46]().
- **Segment Rotation**: Navigations and page closures trigger segment rotation, producing distinct part files (e.g., `video.webm`, `video-part2.webm`) [packages/web/tests/unit/video.test.ts:90-97]().
- **First-Frame Guard**: The recorder waits for the initial video frame paint before ending segments, preventing blank recordings [packages/web/tests/unit/video.test.ts:68-82]().

```mermaid
graph TD
    A["AttemptStart"] -->|initializes| B["VideoRecorder [packages/web/src/video.ts]"]
    B -->|arms page| C["page.screencast.start [packages/web/tests/unit/video.test.ts:32]"]
    C -->|captures frames| D["SegmentRotation [packages/web/tests/unit/video.test.ts:91]"]
    D -->|writes file| E["ArtifactStore [packages/e2e/src/run/standalone.ts]"]
```
*Sources: [packages/web/src/video.ts](), [packages/web/tests/unit/video.test.ts:68-116]()*

---

## 6. Protected Applications & Security Boundaries

The web engine enforces security constraints around protected apps, credential injections, and cookie manipulation. 

### Security Invariants
- **Basic Auth**: Credentials provided via `basicAuth` are scrubbed and registered with the secret ledger, preventing leakage into execution transcripts.
- **Cookie Validation**: `browser.setCookies()` validates URLs against permitted schemes (`http:`/`https:`) and domain scopes, rejecting invalid contexts with `POLICY_DENIED` [docs/browser.mdx:180-182]().
- **Header Sanitization**: Custom request and response headers undergo normalization and validation via `packages/web/src/protected-app.ts` to ensure compatibility with site security policies.

```mermaid
graph TD
    A["BrowserAction"] -->|sets cookies/headers| B["ProtectedAppValidation [packages/web/src/protected-app.ts]"]
    B -->|validates scheme & domain| C["SecurityBoundaryCheck"]
    C -->|valid| D["ExecutePlaywrightAPI"]
    C -->|invalid| E["Throw POLICY_DENIED [docs/browser.mdx:181]"]
```
*Sources: [docs/browser.mdx:174-183](), [packages/web/src/protected-app.ts]()*

---

