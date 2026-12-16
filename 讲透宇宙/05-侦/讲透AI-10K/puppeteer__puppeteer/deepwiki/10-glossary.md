<!-- source: DeepWiki mcp.deepwiki.com · repo puppeteer/puppeteer · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [docs/api/index.md](docs/api/index.md)
- [docs/api/puppeteer.elementhandle.md](docs/api/puppeteer.elementhandle.md)
- [docs/api/puppeteer.frame.md](docs/api/puppeteer.frame.md)
- [docs/api/puppeteer.page.md](docs/api/puppeteer.page.md)
- [docs/browsers-api/browsers.computesystemexecutablepath.md](docs/browsers-api/browsers.computesystemexecutablepath.md)
- [docs/guides/browser-management.md](docs/guides/browser-management.md)
- [docs/guides/cookies.md](docs/guides/cookies.md)
- [docs/guides/files.md](docs/guides/files.md)
- [docs/guides/installation.md](docs/guides/installation.md)
- [docs/guides/page-interactions.md](docs/guides/page-interactions.md)
- [docs/supported-browsers.md](docs/supported-browsers.md)
- [docs/webdriver-bidi.md](docs/webdriver-bidi.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/browsers/CHANGELOG.md](packages/browsers/CHANGELOG.md)
- [packages/browsers/package.json](packages/browsers/package.json)
- [packages/browsers/src/CLI.ts](packages/browsers/src/CLI.ts)
- [packages/ng-schematics/CHANGELOG.md](packages/ng-schematics/CHANGELOG.md)
- [packages/ng-schematics/package.json](packages/ng-schematics/package.json)
- [packages/puppeteer-core/CHANGELOG.md](packages/puppeteer-core/CHANGELOG.md)
- [packages/puppeteer-core/Herebyfile.mjs](packages/puppeteer-core/Herebyfile.mjs)
- [packages/puppeteer-core/package.json](packages/puppeteer-core/package.json)
- [packages/puppeteer-core/src/api/ElementHandle.ts](packages/puppeteer-core/src/api/ElementHandle.ts)
- [packages/puppeteer-core/src/api/Frame.ts](packages/puppeteer-core/src/api/Frame.ts)
- [packages/puppeteer-core/src/api/Page.ts](packages/puppeteer-core/src/api/Page.ts)
- [packages/puppeteer-core/src/bidi/Frame.ts](packages/puppeteer-core/src/bidi/Frame.ts)
- [packages/puppeteer-core/src/bidi/Page.ts](packages/puppeteer-core/src/bidi/Page.ts)
- [packages/puppeteer-core/src/cdp/Page.ts](packages/puppeteer-core/src/cdp/Page.ts)
- [packages/puppeteer-core/src/common/util.ts](packages/puppeteer-core/src/common/util.ts)
- [packages/puppeteer-core/src/revisions.ts](packages/puppeteer-core/src/revisions.ts)
- [packages/puppeteer-core/src/util/version.ts](packages/puppeteer-core/src/util/version.ts)
- [packages/puppeteer/CHANGELOG.md](packages/puppeteer/CHANGELOG.md)
- [packages/puppeteer/package.json](packages/puppeteer/package.json)
- [packages/testserver/package.json](packages/testserver/package.json)
- [test/CanaryTestExpectations.json](test/CanaryTestExpectations.json)
- [test/TestExpectations.json](test/TestExpectations.json)
- [test/installation/package.json](test/installation/package.json)
- [test/package.json](test/package.json)
- [tools/docgen/package.json](tools/docgen/package.json)
- [tools/eslint/package.json](tools/eslint/package.json)
- [tools/merge-canary-test-expectations.mjs](tools/merge-canary-test-expectations.mjs)
- [tools/mocha-runner/package.json](tools/mocha-runner/package.json)
- [versions.json](versions.json)

</details>



This wiki page provides definitions, technical explanations, architectural context, and code pointers for codebase-specific terms, jargon, abbreviations, and domain concepts used across the Puppeteer repository.

---

## 1. Protocols and Runtimes

### CDP (Chrome DevTools Protocol)
* **Definition**: The low-level protocol used by Chromium-based browsers to inspect, debug, and automate web pages.
* **Implementation**: Puppeteer communicates with CDP via JSON-over-WebSockets using `CDPSession` and protocol definitions from `devtools-protocol`.
* **Code Pointers**:
  - `packages/puppeteer-core/src/api/CDPSession.ts`
  - `packages/puppeteer-core/src/cdp/Connection.ts`
  - `packages/puppeteer-core/package.json:153-153`

### BiDi (WebDriver BiDi)
* **Definition**: The W3C standard cross-browser automation protocol combining bidirectional events with command-response capabilities. BiDi serves as Puppeteer's primary protocol layer for non-Chromium browsers (like Firefox) and modern Chromium automation.
* **Implementation**: Managed via `webdriver-bidi-protocol` and `chromium-bidi` packages, mapping Puppeteer core APIs to BiDi browsing contexts and modules.
* **Code Pointers**:
  - `packages/puppeteer-core/src/bidi/Page.ts:80-118`
  - `packages/puppeteer-core/package.json:152-155`

### CfT (Chrome for Testing)
* **Definition**: A dedicated browser channel and build of Google Chrome tailored specifically for web testing and automation use cases, shipped with predictable versioning independent of consumer auto-updates.
* **Implementation**: Downloaded, verified, and launched via the `@puppeteer/browsers` package and managed through revision mappings.
* **Code Pointers**:
  - `packages/puppeteer-core/src/revisions.ts:10-14`
  - `packages/browsers/package.json:2-4`

```mermaid
graph TD
    A["Puppeteer API User Code"] --> B["Puppeteer Core Layer"]
    B --> C["CdpPage (CDP Protocol)"]
    B --> D["BidiPage (WebDriver BiDi Protocol)"]
    C --> E["Chromium / Chrome for Testing (CfT)"]
    D --> F["Firefox / Chromium BiDi"]

    sub-graph Sources
        style A fill:none
        style B fill:none
        style C fill:none
        style D fill:none
    end
```
*Sources: `packages/puppeteer-core/src/api/Page.ts`, `packages/puppeteer-core/src/bidi/Page.ts`, `packages/puppeteer-core/src/cdp/Page.ts`*

---

## 2. Execution and Isolation

### Realm / ExecutionContext / IsolatedWorld
* **Definition**: 
  - `Realm`: An abstract representation of a global execution environment where JavaScript evaluates.
  - `ExecutionContext`: Puppeteer's high-level wrapper around a JavaScript context within a frame or worker.
  - `IsolatedWorld`: CDP-specific implementation of an isolated context (e.g., world `main` or extension content script worlds) preventing script conflicts with page code.
* **Code Pointers**:
  - `packages/puppeteer-core/src/api/Realm.ts`
  - `packages/puppeteer-core/src/cdp/IsolatedWorld.ts`
  - `packages/puppeteer-core/src/cdp/IsolatedWorlds.ts:83-83`

---

## 3. Targets and Hierarchy

### Target & TargetManager
* **Definition**: A `Target` represents a debuggable entity such as a `page`, `service_worker`, `shared_worker`, or `browser`. `TargetManager` tracks the creation, destruction, and lifecycle of targets across the browser instance.
* **Code Pointers**:
  - `packages/puppeteer-core/src/api/Target.ts`
  - `packages/puppeteer-core/src/cdp/TargetManager.ts`

```mermaid
graph TD
    A["CdpBrowser"] --> B["CdpBrowserContext"]
    B --> C["TargetManager"]
    C --> D["CdpTarget (Page)"]
    C --> E["CdpTarget (ServiceWorker)"]
    D --> F["CdpPage"]
    D --> G["CdpFrame"]

    sub-graph Sources
        style A fill:none
        style B fill:none
        style C fill:none
        style D fill:none
    end
```
*Sources: `packages/puppeteer-core/src/api/Target.ts`, `packages/puppeteer-core/src/cdp/Page.ts`*

---

## 4. Selectors and Interaction

### Locator
* **Definition**: A high-level abstraction representing a query paired with automated retry behavior, actionability checks (visibility, enabled state), and self-healing wait strategies.
* **Implementation**: Locators automatically re-query DOM elements when interactions fail due to DOM mutations or state changes.
* **Code Pointers**:
  - `packages/puppeteer-core/src/api/locators/locators.js`
  - `packages/puppeteer-core/src/api/Page.ts:115-120`

### P-selector (Puppeteer Selector)
* **Definition**: Puppeteer's custom selector engine syntax that supports querying via pseudo-classes, ARIA attributes, and custom registered query handlers (e.g., `::-puppeteer-aria(...)`).
* **Code Pointers**:
  - `packages/puppeteer-core/package.json:140-141`
  - `packages/puppeteer-core/src/common/util.ts`

---

## 5. Build and Test Infrastructure

### Wireit
* **Definition**: The task orchestration and build dependency manager used across the monorepo workspace. Wireit manages incremental builds, caching, and execution ordering in `package.json` scripts.
* **Code Pointers**:
  - `package.json:44-153`
  - `packages/puppeteer-core/package.json:47-136`

### Test Expectations
* **Definition**: Declarative configuration specifying expected test outcomes (`PASS`, `FAIL`, `SKIP`) across different operating systems, runtime parameters, and protocols (CDP vs WebDriver BiDi).
* **Implementation**: Stored in JSON format and parsed by the test runner to filter or mark known platform incompatibilities.
* **Code Pointers**:
  - `test/TestExpectations.json:1-43`
  - `test/CanaryTestExpectations.json`

```mermaid
graph TD
    A["npm run test"] --> B["Wireit Task Orchestration"]
    B --> C["Mocha Test Runner"]
    C --> D["TestExpectations.json Validation"]
    D --> E["Platform Matrix Execution (darwin/linux/win32)"]
    E --> F["Protocol Filtering (CDP / BiDi)"]

    sub-graph Sources
        style A fill:none
        style B fill:none
        style C fill:none
        style D fill:none
    end
```
*Sources: `package.json:44-153`, `test/TestExpectations.json:1-43`*