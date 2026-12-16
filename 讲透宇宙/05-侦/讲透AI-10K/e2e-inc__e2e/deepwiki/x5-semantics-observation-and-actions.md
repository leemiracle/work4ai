<!-- source: DeepWiki mcp.deepwiki.com · repo e2e-inc/e2e · extra page Semantics, Observation and Actions · fetched 2026-11-19 -->

# Semantics, Observation and Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/check-through-label.md](.changeset/check-through-label.md)
- [.changeset/list-label-drawn-checkbox.md](.changeset/list-label-drawn-checkbox.md)
- [apps/testbed/app/pages/controls.mjs](apps/testbed/app/pages/controls.mjs)
- [apps/testbed/tests/controls.e2e.ts](apps/testbed/tests/controls.e2e.ts)
- [apps/testbed/tests/keyboard.e2e.ts](apps/testbed/tests/keyboard.e2e.ts)
- [apps/testbed/tests/locator-misc-2.e2e.ts](apps/testbed/tests/locator-misc-2.e2e.ts)
- [apps/testbed/tests/screenshot.e2e.ts](apps/testbed/tests/screenshot.e2e.ts)
- [packages/web/src/actions.ts](packages/web/src/actions.ts)
- [packages/web/src/browser-connection.ts](packages/web/src/browser-connection.ts)
- [packages/web/src/cdp-selectors.ts](packages/web/src/cdp-selectors.ts)
- [packages/web/src/closed-shadow.ts](packages/web/src/closed-shadow.ts)
- [packages/web/src/evaluation.ts](packages/web/src/evaluation.ts)
- [packages/web/src/frame-document.ts](packages/web/src/frame-document.ts)
- [packages/web/src/in-page/read-semantics.ts](packages/web/src/in-page/read-semantics.ts)
- [packages/web/src/locators.ts](packages/web/src/locators.ts)
- [packages/web/src/observation.ts](packages/web/src/observation.ts)
- [packages/web/src/observe.ts](packages/web/src/observe.ts)
- [packages/web/src/read-node.ts](packages/web/src/read-node.ts)
- [packages/web/src/screenshot-caret.ts](packages/web/src/screenshot-caret.ts)
- [packages/web/src/selector-engines.ts](packages/web/src/selector-engines.ts)
- [packages/web/src/support.ts](packages/web/src/support.ts)
- [packages/web/src/surface.ts](packages/web/src/surface.ts)
- [packages/web/tests/conformance/expected.txt](packages/web/tests/conformance/expected.txt)
- [packages/web/tests/crosscheck/expected.txt](packages/web/tests/crosscheck/expected.txt)
- [packages/web/tests/crosscheck/fixtures.ts](packages/web/tests/crosscheck/fixtures.ts)
- [packages/web/tests/helpers/fixture-app.ts](packages/web/tests/helpers/fixture-app.ts)
- [packages/web/tests/integration/cdp-recovery.test.ts](packages/web/tests/integration/cdp-recovery.test.ts)
- [packages/web/tests/integration/check-actions.test.ts](packages/web/tests/integration/check-actions.test.ts)
- [packages/web/tests/integration/evaluate.test.ts](packages/web/tests/integration/evaluate.test.ts)
- [packages/web/tests/integration/lifecycle.test.ts](packages/web/tests/integration/lifecycle.test.ts)
- [packages/web/tests/integration/read-node-checked.test.ts](packages/web/tests/integration/read-node-checked.test.ts)
- [packages/web/tests/integration/read-node-roles.test.ts](packages/web/tests/integration/read-node-roles.test.ts)
- [packages/web/tests/integration/screenshot-caret.test.ts](packages/web/tests/integration/screenshot-caret.test.ts)
- [packages/web/tests/integration/stalled-frame.test.ts](packages/web/tests/integration/stalled-frame.test.ts)
- [packages/web/tests/integration/visibility.test.ts](packages/web/tests/integration/visibility.test.ts)
- [packages/web/tests/unit/actions.test.ts](packages/web/tests/unit/actions.test.ts)
- [packages/web/tests/unit/cdp-selectors.test.ts](packages/web/tests/unit/cdp-selectors.test.ts)
- [packages/web/tests/unit/closed-shadow.test.ts](packages/web/tests/unit/closed-shadow.test.ts)
- [packages/web/tests/unit/errors.test.ts](packages/web/tests/unit/errors.test.ts)
- [packages/web/tests/unit/evaluation.test.ts](packages/web/tests/unit/evaluation.test.ts)
- [packages/web/tests/unit/locators.test.ts](packages/web/tests/unit/locators.test.ts)
- [packages/web/tests/unit/observation-capture.test.ts](packages/web/tests/unit/observation-capture.test.ts)
- [packages/web/tests/unit/observe.test.ts](packages/web/tests/unit/observe.test.ts)
- [packages/web/tests/unit/semantic-fallback.test.ts](packages/web/tests/unit/semantic-fallback.test.ts)

</details>



## Purpose and Scope
This section details the web engine's core implementation for translating raw DOM trees into structured semantic data, capturing agent observations, resolving locators via custom selector engines, dispatching robust user actions, handling script evaluation, and piercing closed shadow DOM boundaries. 

Sources: `[packages/web/src/surface.ts:1-1312]()`, `[packages/web/src/in-page/read-semantics.ts:1-1657]()`

---

## 1. In-Page Read-Semantics & Observation Capture

The in-page semantic reader is implemented in `[packages/web/src/in-page/read-semantics.ts:1-1658]`. Because Playwright serializes it using `toString()` and executes it directly inside the browser context, it is self-contained with no module-scope references or external imports beyond types.

The reader operates across three modes (`SemanticMode`):
- `node`: Reads a single element for locator-based actions via `[packages/web/src/read-selector.ts]()` and `[packages/web/src/label-selector.ts]().`
- `hidden`: Evaluates the `states.hidden` property for a single element.
- `tree`: Walks the document and shadow subtrees to assemble an agent observation snapshot, returning live element handles aligned with a flattened node list.

Elements matching skip criteria (such as `<script>`, `<style>`, `<noscript>`, or `<next-route-announcer>`) are ignored, while opaque elements (`svg`, `math`, `canvas`, `video`, `audio`) are treated as leaf nodes.

```mermaid
graph TD
    A["NaturalLanguageQuery"] --> B["captureDocument"]
    B --> C["PlaywrightSurfaceObserve"]
    C --> D["readSemanticsFunction"]
    D --> E["SemanticNodeTree"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Observation capture bridging natural language concepts to structured `SemanticNode` trees via `[packages/web/src/observation.ts]()` and `[packages/web/src/in-page/read-semantics.ts]()`.*

Sources: `[packages/web/src/in-page/read-semantics.ts:1-100]`, `[packages/web/src/observation.ts:1-200]()`

---

## 2. Locators and Selector Engines

Locator expressions defined in the public SDK are translated into Playwright locators and custom selector engines within `[packages/web/src/locators.ts:1-441]` and `[packages/web/src/selector-engines.ts:1-200]`.

When resolving queries:
- **Test ID Selectors**: `testIdSelector()` encodes test ID attributes into `internal:testid=[...]` selectors without polluting global Playwright process state (`[packages/web/src/locators.ts:43-50]()`).
- **Glyph-Tolerant Names**: `glyphTolerantName()` maps icon fonts and private-use character points, allowing names like `"Login"` to match browser implementations containing icon glyph prefixes (`[packages/web/src/locators.ts:104-111]()`).
- **Closed Shadow Support**: Root queries traverse open and closed shadow boundaries using custom selector engines registered via `[packages/web/src/closed-shadow.ts:1-150]`.

```mermaid
graph TD
    LE["LocatorExpression"] --> CO["candidatesOf"]
    CO --> SE["selector-engines.ts"]
    CO --> CS["closed-shadow.ts"]
    SE --> PW["PlaywrightLocator"]
    CS --> PW

    style LE fill:#fff,stroke:#333,stroke-width:2px
    style PW fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Locator compilation and candidate resolution pipeline across custom engines and shadow boundaries.*

Sources: `[packages/web/src/locators.ts:1-141]`, `[packages/web/src/selector-engines.ts:1-100]`, `[packages/web/src/closed-shadow.ts:1-100]`

---

## 3. Actions and Dispatch Mechanics

Action dispatch for clicks, typing, fills, and custom gestures is handled by `[packages/web/src/actions.ts:1-507]` and helper routines in `[packages/web/src/support.ts:1-571]`. 

Key behaviors include:
- **Checkbox/Radio State Control**: `setChecked()` polls control states until deadlines are reached, managing labels, native inputs, and component library stand-ins that intercept pointer events (`[packages/web/src/actions.ts:50-92]()`).
- **Action Error Classification**: `classifyActionError()` parses Playwright failure logs and timeout exceptions, categorizing errors into retryable node states or non-actionable failures (`[packages/web/src/actions.ts:60-144]()`).
- **Pointer Drag Management**: `performPointerDrag()` coordinates source-destination bounding box calculations, viewport intersection checks, and mouse event sequences (`[packages/web/src/support.ts:112-170]()`).

Sources: `[packages/web/src/actions.ts:1-144]`, `[packages/web/src/support.ts:112-170]`

---

## 4. Evaluation and Closed Shadow DOM Support

Script evaluation and DOM patching are managed across `[packages/web/src/evaluation.ts:1-150]` and `[packages/web/src/closed-shadow.ts:1-150]`. 

- **Evaluation**: Expressions and functions are evaluated within frame contexts, translating results and handling serialization boundaries.
- **Closed Shadow DOM**: Because browsers restrict access to closed shadow roots via standard DOM APIs, `[packages/web/src/closed-shadow.ts]()` injects runtime initialization scripts that hook native element shadow root creation methods (`Element.prototype.attachShadow`), registering references for observation traversal and selector querying.

Sources: `[packages/web/src/evaluation.ts:1-100]`, `[packages/web/src/closed-shadow.ts:1-100]`

---

