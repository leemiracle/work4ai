<!-- source: DeepWiki mcp.deepwiki.com · repo bowenliang123/dsh-context · page 7 Testing · fetched 2026-11-13 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [tests/baselines.ts](tests/baselines.ts)
- [tests/client/components/errorBoundary.spec.ts](tests/client/components/errorBoundary.spec.ts)
- [tests/client/helpers/kit.ts](tests/client/helpers/kit.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



The `dsh-context` plugin maintains a rigorous testing strategy to ensure stability across multiple DeepSeek Harness (DSH) versions. The suite is powered by **Vitest** and is structured into three distinct projects, each targeting a specific runtime environment and architectural layer. A strict **100% code coverage** requirement (statements, branches, functions, and lines) is enforced across all source files to guarantee that every logic path, including complex event folding and UI error states, is verified.

### Test Suite Architecture

The testing infrastructure is split into three lanes to balance execution speed with environment fidelity. All specs import directly from `src/` to ensure coverage metrics reflect the exact code shipped to production.

```mermaid
graph TD
    subgraph "Vitest Runner"
        [Host Lane] -- "Runtime: Node" --> [Logic & State]
        [Client Lane] -- "Runtime: JSDOM" --> [React Components]
        [Compat Lane] -- "Runtime: Node + Git" --> [Cross-Version Matrix]
    end

    [Logic & State] --> "src/host/*"
    [Logic & State] --> "src/shared/*"
    [React Components] --> "src/client/*"
    [Cross-Version Matrix] --> "lib/client.js (Built Artifact)"
    [Cross-Version Matrix] --> "lib/index.js (Built Artifact)"

    style [Host Lane] stroke-dasharray: 5 5
    style [Client Lane] stroke-dasharray: 5 5
    style [Compat Lane] stroke-dasharray: 5 5
```
**Sources:** [vitest.config.ts:1-71](), [package.json:1-80]()

---

### 1. Host and Shared Tests
The **Host** lane runs in a standard Node.js environment. It focuses on the "brain" of the plugin: the projection units that transform raw DSH events into structured context timelines.

*   **Event Folding:** Exhaustive tests for `fold-view`, `fold-events`, and `fold-surface` to ensure that message sequences and tool calls are correctly aggregated.
*   **Retention Logic:** Validates that `fold-retention` correctly trims history based on `maxRequestSteps` and `maxKeptTurns` configurations.
*   **Pricing & Attribution:** Verifies token cost estimations against the DeepSeek V4 pricing model and ensures plugin attribution is correctly calculated.
*   **Shared Utilities:** Unit tests for shared types and formatting logic used by both Host and Client.

For details, see [Host and Shared Tests](#7.1).

**Sources:** [vitest.config.ts:14-20](), [tests/baselines.ts:6-6]()

---

### 2. Client Tests
The **Client** lane utilizes `jsdom` to simulate a browser environment. It leverages a custom test kit (`tests/client/helpers/kit.ts`) that provides real React 18 rendering and a faithful implementation of the `ViewKit` dependency injection pattern.

*   **Component Specs:** Verifies the rendering and interaction logic of UI components like `TrendChart`, `AgentGraph`, and `FileCard`.
*   **Resilience:** Uses specialized helpers like `silenceWindowErrors` to test `ErrorBoundary` behavior when components throw during render.
*   **Interaction:** Simulates complex user behaviors such as hovering over chart segments, clicking history steps, and triggering slash commands.

For details, see [Client Tests](#7.2).

**Sources:** [vitest.config.ts:21-38](), [tests/client/helpers/kit.ts:1-127](), [tests/client/components/errorBoundary.spec.ts:1-66]()

---

### 3. Compatibility Matrix Tests
The **Compat** lane is the most critical for ecosystem stability. Unlike the other lanes, it exercises the **built artifacts** in `lib/` against real DSH source code.

*   **Baseline Testing:** The suite fetches specific git tags of the `deepseek-harness` repository (defined in `SUPPORTED_BASELINES`) and attempts to load the plugin into the actual DSH registry.
*   **Seam Verification:** It detects breaking changes in internal DSH "seams," such as changes to the `useChat` hook seat or the image resolution service names.
*   **Bundle Smoke Test:** A final check to ensure the minified bundles correctly resolve platform modules (e.g., `react`, `@deepseek-ai/cordis`) in a production-like environment.

For details, see [Compatibility Matrix Tests](#7.3).

**Sources:** [vitest.config.ts:39-55](), [tests/baselines.ts:1-120](), [.github/workflows/release.yml:42-60]()

---

### Coverage and Quality Gates
The project maintains a "no-white-screen" guarantee through strict coverage thresholds. If any file falls below 100% in any metric, the CI pipeline fails.

| Metric | Requirement | Target Files |
| :--- | :--- | :--- |
| **Statements** | 100% | `src/**/*.{ts,tsx}` |
| **Branches** | 100% | `src/**/*.{ts,tsx}` |
| **Functions** | 100% | `src/**/*.{ts,tsx}` |
| **Lines** | 100% | `src/**/*.{ts,tsx}` |

*Note: Pure type declarations (`types.ts`) and the host-side `compat.ts` shim are excluded from instrumentation as they contain no runtime logic.*

**Sources:** [vitest.config.ts:57-70]()

---

