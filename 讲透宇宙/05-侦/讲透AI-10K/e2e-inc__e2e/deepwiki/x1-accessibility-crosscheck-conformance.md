<!-- source: DeepWiki mcp.deepwiki.com · repo e2e-inc/e2e · extra page Accessibility Crosscheck & Conformance · fetched 2026-11-19 -->

# Accessibility Crosscheck & Conformance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/check-through-label.md](.changeset/check-through-label.md)
- [.changeset/list-label-drawn-checkbox.md](.changeset/list-label-drawn-checkbox.md)
- [packages/e2e/tests/unit/trace-store.test.ts](packages/e2e/tests/unit/trace-store.test.ts)
- [packages/web/src/in-page/read-semantics.ts](packages/web/src/in-page/read-semantics.ts)
- [packages/web/tests/conformance/axe-core/LICENSE](packages/web/tests/conformance/axe-core/LICENSE)
- [packages/web/tests/conformance/axe-core/README.md](packages/web/tests/conformance/axe-core/README.md)
- [packages/web/tests/conformance/axe-core/accessible-text.cjs](packages/web/tests/conformance/axe-core/accessible-text.cjs)
- [packages/web/tests/conformance/axe-core/implicit-role.cjs](packages/web/tests/conformance/axe-core/implicit-role.cjs)
- [packages/web/tests/conformance/expected.txt](packages/web/tests/conformance/expected.txt)
- [packages/web/tests/crosscheck/crosscheck.ts](packages/web/tests/crosscheck/crosscheck.ts)
- [packages/web/tests/crosscheck/expectations.ts](packages/web/tests/crosscheck/expectations.ts)
- [packages/web/tests/crosscheck/expected.txt](packages/web/tests/crosscheck/expected.txt)
- [packages/web/tests/crosscheck/fixtures.ts](packages/web/tests/crosscheck/fixtures.ts)
- [packages/web/tests/integration/check-actions.test.ts](packages/web/tests/integration/check-actions.test.ts)
- [packages/web/tests/integration/conformance.test.ts](packages/web/tests/integration/conformance.test.ts)
- [packages/web/tests/integration/crosscheck.test.ts](packages/web/tests/integration/crosscheck.test.ts)
- [packages/web/tests/integration/read-node-checked.test.ts](packages/web/tests/integration/read-node-checked.test.ts)
- [packages/web/tests/integration/read-node-roles.test.ts](packages/web/tests/integration/read-node-roles.test.ts)
- [packages/web/tests/integration/visibility.test.ts](packages/web/tests/integration/visibility.test.ts)
- [packages/web/tests/unit/crosscheck-expectations.test.ts](packages/web/tests/unit/crosscheck-expectations.test.ts)

</details>



The purpose and scope of this subsystem is to maintain strict parity between the `@e2e-dev/web` semantic tree engine and browser-level accessibility oracles (Chrome's CDP accessibility tree, Playwright's `getByRole` resolution, and the axe-core conformance test suites). It provides a differential crosscheck harness and expected divergence management to ensure that semantic node extraction—such as role and name computation, visibility states, and checked statuses—correctly reflects web standards and model expectations.

---

## 1. Crosscheck Architecture & Differential Harness

The crosscheck harness performs differential testing by capturing the engine's semantic node tree of a live page and comparing it side-by-side with Chrome's native accessibility tree via Chrome DevTools Protocol (CDP) and Playwright's high-level `getByRole` queries. 

To ensure deterministic evaluation across readers, the harness opens test contexts with paused clocks and pre-installed initialization scripts for closed shadow roots.

```mermaid
graph TD
    A["Open Check Page" ___ openCheckPage] --> B["Install Clock & Closed Shadow Script" ___ CLOSED_SHADOW_ROOTS_INIT_SCRIPT]
    B --> C["Capture Engine Tree" ___ captureTagged]
    C --> D["Query CDP Oracle (Chrome AXTree)" ___ crossCheck]
    C --> E["Query Playwright getByRole" ___ crossCheck]
    D --> F["Diff & Match Disagreements" ___ diffExpectations]
    E --> F
    F --> G["Compare with expected.txt" ___ readExpectations]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Differential crosscheck execution flow from page initialization to expectation diffing.*

Sources: `packages/web/tests/crosscheck/crosscheck.ts:144-220` [packages/web/tests/crosscheck/crosscheck.ts:144-220](), `packages/web/tests/integration/crosscheck.test.ts:30-45` [packages/web/tests/integration/crosscheck.test.ts:30-45]()

---

## 2. In-Page Semantic Reader & Role/Name Computation

The core extraction logic resides in `readSemanticsFunction`, which is serialized via `toString()` and injected into browser execution frames by Playwright. It operates in distinct modes (`'node'`, `'hidden'`, and `'tree'`) and must remain entirely self-contained without outer module-scope references.

```mermaid
graph TD
    subgraph "Browser Context"
        A["Element Node" ___ readSemanticsFunction] --> B["memoized Role Resolution" ___ explicitRole]
        A --> C["hasOwnName Check" ___ hasOwnName]
        B --> D["Projection Filter" ___ projection]
        C --> D
        D --> E["SemanticNode Result" ___ captureDocument]
    end

    style A fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: In-page semantic reader processing pipeline for node feature projection.*

### Key Reader Mechanisms
* **Explicit vs. Implicit Roles**: Validates ARIA role tokens against `ARIA_ROLES` and falls back to native HTML semantics if tokens are unrecognized or abstract [packages/web/src/in-page/read-semantics.ts:119-135]().
* **Own Name Calculation**: Evaluates `aria-label`, `aria-labelledby`, and `title` via `hasOwnName` to determine whether sectioning elements act as landmarks [packages/web/src/in-page/read-semantics.ts:137-143]().
* **Memoization**: Uses `memoized` wrapper caches around pure evaluation functions to avoid repeated layout-forcing calls like `innerText` during tree walks [packages/web/src/in-page/read-semantics.ts:108-116]().

Sources: `packages/web/src/in-page/read-semantics.ts:24-116` [packages/web/src/in-page/read-semantics.ts:24-116](), `packages/web/tests/integration/read-node-roles.test.ts:40-80` [packages/web/tests/integration/read-node-roles.test.ts:40-80]()

---

## 3. Fixture Suites & Differential Expectations

The crosscheck suite runs against a broad registry of `FIXTURE_PAGES` designed to isolate tricky semantic groupings (such as shadow section landmarks, inferred table headers, hidden select choices, boolean attribute casing, and shrunk custom checkboxes) [packages/web/tests/crosscheck/fixtures.ts:13-141]().

Disagreements between the engine tree and the oracles are categorized into explicit records. Deliberate, design-driven divergences are documented with explicit justifications rather than treated as test failures:

| Oracle Field | Disagreement Type | Engine Treatment | Oracle Treatment | Justification |
| :--- | :--- | :--- | :--- | :--- |
| `button "Save draft"` | Name resolution | Keeps inert text | Drops inert text (Chrome) / Keeps (Playwright) | Matches Playwright's `getByRole` behavior so name queries find the control [packages/web/tests/crosscheck/expected.txt:13-13]() |
| `group "Shipping"` | Disabled state | Marks fieldset as `true` | Marks controls only (`false`) | Retained so models understand why inner controls are disabled [packages/web/tests/crosscheck/expected.txt:9-9]() |
| `link "Sign out"` | Generated content | Falls back to `title` | Reads glyph / empty | Icon-font private use code points are dropped; title fallback helps model interpretation [packages/web/tests/crosscheck/expected.txt:11-11]() |

Sources: `packages/web/tests/crosscheck/fixtures.ts:1-141` [packages/web/tests/crosscheck/fixtures.ts:1-141](), `packages/web/tests/crosscheck/expected.txt:1-15` [packages/web/tests/crosscheck/expected.txt:1-15]()

---

## 4. Axe-Core Conformance Test Harness

In addition to live-page browser differential checks, `@e2e-dev/web` incorporates standard conformance tests derived from the `axe-core` test suites (such as `accessible-text.cjs` and `implicit-role.cjs`) [packages/web/tests/conformance/axe-core/accessible-text.cjs:1-1]()].

These conformance tests validate:
1. **Accessible Text Computation**: Matching standard accname specifications across nested structures, input types, and label associations.
2. **Implicit Role Assignment**: Ensuring standard HTML tags correctly map to their ARIA role equivalents under diverse container contexts.

Divergences from strict axe-core expectations—such as omitting boxes for non-rendering elements or engine-specific landmark inference rules—are tracked and version-controlled inside `packages/web/tests/conformance/expected.txt` [packages/web/tests/conformance/expected.txt:1-22]().

Sources: `packages/web/tests/conformance/expected.txt:1-23` [packages/web/tests/conformance/expected.txt:1-22](), `packages/web/tests/conformance/axe-core/accessible-text.cjs:1-1` [packages/web/tests/conformance/axe-core/accessible-text.cjs:1-1]()

---

