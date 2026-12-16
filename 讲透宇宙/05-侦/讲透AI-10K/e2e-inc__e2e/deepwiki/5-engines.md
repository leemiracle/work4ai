<!-- source: DeepWiki mcp.deepwiki.com · repo e2e-inc/e2e · page 5 Engines · fetched 2026-11-19 -->

# Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/writing-an-engine.mdx](docs/writing-an-engine.mdx)
- [packages/e2e/src/engine/index.ts](packages/e2e/src/engine/index.ts)
- [packages/e2e/src/engine/session.ts](packages/e2e/src/engine/session.ts)
- [packages/e2e/src/engine/surface.ts](packages/e2e/src/engine/surface.ts)
- [packages/e2e/tests/unit/engine.test.ts](packages/e2e/tests/unit/engine.test.ts)

</details>



This page outlines the engine subsystem in `e2e`, which serves as the typed, model-free abstraction layer bridging test assertions and agent decisions to underlying UI platforms. The engine API decouples runner orchestration from platform-specific execution mechanics. For full implementation details, consult the child pages:
- [Engine Contract & Protocol](#5.1)
- [Web Engine (@e2e-dev/web)](#5.2)
- [Mobile Engine (@e2e-dev/mobile)](#5.3)

Sources: [packages/e2e/src/engine/index.ts:1-22](), [docs/writing-an-engine.mdx:8-12]()

---

## 5.1. Engine Contract & Protocol

The engine contract defines the strict boundary between the test runner and the UI platform implementation. Engines do not communicate with AI models directly; instead, they declare capabilities (`observation`, `actions`, `location`, `pointer`, `keyboard`, `state`, `artifacts`) via `defineEngine` [packages/e2e/src/engine/index.ts:4-9](), [docs/writing-an-engine.mdx:31-40](). The runner grades targets based on these capabilities, dynamically exposing grammar verbs to the agent and locator expressions to the test SDK [packages/e2e/src/engine/surface.ts:32-71]().

For detailed information on `defineEngine`, observation/perform/locate pipelines, `SemanticNode` structures, `EngineError` codes, and JSON-RPC transport layers, see [Engine Contract & Protocol](#5.1).

```mermaid
graph TD
  A["RunnerSession"] --> B["createEngineSession"]
  B --> C["EngineHandle"]
  C --> D["defineEngine"]
  D --> E["observe"]
  D --> F["perform"]
  D --> G["locate"]
  
  sub5.1["Engine Contract Space"]
  style sub5.1 fill:none
```
*Figure 1: Engine contract mapping from session orchestration to runtime capabilities.*

Sources: [packages/e2e/src/engine/index.ts:1-22](), [packages/e2e/src/engine/session.ts:1-13](), [docs/writing-an-engine.mdx:31-40]()

---

## 5.2. Web Engine (`@e2e-dev/web`)

The `@e2e-dev/web` package implements the web browsing engine using Playwright and Chrome DevTools Protocol (CDP) primitives. It manages browser lifecycle states, CDP socket connections, multi-origin page sessions, video capture, and robust selector engines capable of parsing closed shadow DOM boundaries.

For detailed architecture, attempt scoping, in-page read semantics, and `axe-core` accessibility crosschecking, see [Web Engine (@e2e-dev/web)](#5.2).

```mermaid
graph TD
  A["WebEngineConfig"] --> B["engine.ts"]
  B --> C["browser.ts"]
  C --> D["CDPConnection"]
  D --> E["PlaywrightBrowserContext"]
  
  sub5.2["Web Engine Space"]
  style sub5.2 fill:none
```
*Figure 2: Web engine component topology connecting configuration to CDP and browser contexts.*

Sources: [docs/writing-an-engine.mdx:10-11]()

---

## 5.3. Mobile Engine (`@e2e-dev/mobile`)

The `@e2e-dev/mobile` package provides device-based instrumentation for iOS and Android platforms. It coordinates device pools, slot bindings, warm-up routines, surface lifecycles, and mobile-specific node projections (`mobileTools`, deep linking, and native coordinate-based actions).

For comprehensive setup guides, slot management, device fixtures, and touch interaction pipelines, see [Mobile Engine (@e2e-dev/mobile)](#5.3).

```mermaid
graph TD
  A["MobileConfig"] --> B["DevicePool"]
  B --> C["SlotBinding"]
  C --> D["iOSDeviceDriver"]
  C --> E["AndroidDeviceDriver"]
  
  sub5.3["Mobile Engine Space"]
  style sub5.3 fill:none
```
*Figure 3: Mobile engine device allocation and driver control flow.*

Sources: [docs/writing-an-engine.mdx:10-11]()

---

