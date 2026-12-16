<!-- source: DeepWiki mcp.deepwiki.com · repo HaD0Yun/CozyClay · page 10 Testing Infrastructure · fetched 2026-11-12 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/unity-reference.md
- package.json
- test/scene-panel-harness.html
- test/scene-panel-harness.jsx
- test/verify-object-gizmo.mjs
- test/verify-theme.mjs
- tools/qa-browser.mjs

</details>



The CozyClay testing infrastructure is designed to ensure stability across both the mathematical core (Node.js unit tests) and the interactive 3D editor (headless browser tests). The strategy prioritizes **deterministic execution** and **environment isolation**, particularly for the complex interactions between the React state, Three.js render loop, and the Chrome DevTools Protocol (CDP).

### Test Strategy Overview

The codebase utilizes two distinct testing tiers to validate the application:

1.  **Headless Browser Tests (CDP):** These tests drive a real instance of Chrome/Chromium to validate behaviors that cannot be simulated in a pure Node.js environment, such as WebGL picking, layer masking, and pointer-event propagation [test/verify-object-gizmo.mjs:2-12]().
2.  **Unit and Integration Tests:** These are pure Node.js scripts that validate business logic, such as scene state transitions, history management, and the ARDY motion generation pipeline [package.json:9-15]().

### Test Execution Lifecycle

Testing is orchestrated via `npm` scripts defined in `package.json`. Browser-based tests are supervised by `qa-browser.mjs`, which handles the lifecycle of the headless browser and the test runner [tools/qa-browser.mjs:44-84]().

#### Testing Infrastructure Components
| Component | Responsibility | Key Symbols |
| :--- | :--- | :--- |
| **QA Browser Supervisor** | Manages Chrome lifecycle, CDP port allocation, and temporary profile cleanup. | `spawnOwned`, `CDP_PORT`, `profileDir` |
| **CDP Bridge** | Dispatches low-level input events (mouse/key) and evaluates JS in the page context. | `Input.dispatchMouseEvent`, `Runtime.evaluate` |
| **QA Hooks** | Global window objects exposed by the app for test inspection. | `window.__sceneHistory`, `window.__gizmoHandles` |
| **Process Supervisor** | Ensures child processes are terminated on test completion or failure. | `terminateOwned`, `installSignalCleanup` |

**Sources:** [package.json:5-38](), [tools/qa-browser.mjs:1-84](), [test/verify-object-gizmo.mjs:18-56]()

### System Interaction: Test Runner to Browser
This diagram illustrates how the testing infrastructure bridges the gap between the terminal (Natural Language/CLI Space) and the internal application state (Code Entity Space).

**Test Orchestration Flow**
```mermaid
graph TD
    subgraph "CLI Space"
        A["npm run test:objects"] --> B["qa-browser.mjs"]
    end

    subgraph "Process Space"
        B --> C["Headless Chrome"]
        B --> D["verify-object-gizmo.mjs"]
    end

    subgraph "Code Entity Space (Browser)"
        D -- "CDP: Input.dispatchMouseEvent" --> E["ObjectGizmo.jsx"]
        D -- "CDP: Runtime.evaluate" --> F["window.__sceneHistory"]
        E -- "Update State" --> F
    end

    D -- "Assertion" --> G["Terminal Output (PASS/FAIL)"]
```
**Sources:** [tools/qa-browser.mjs:45-72](), [test/verify-object-gizmo.mjs:70-79](), [test/verify-object-gizmo.mjs:130-132]()

---

### Browser-Based End-to-End Tests
These tests validate the "Unity-style" interaction model [docs/unity-reference.md:1-24](). They use `Input.dispatchMouseEvent` to simulate dragging gizmo handles and verify that the 3D transforms in the `Inspector` update correctly [test/verify-object-gizmo.mjs:70-89](). 

Key areas covered include:
*   **Object Manipulation:** Validating that axis arrows and rotation rings correctly update `scene-objects.js` state [test/verify-object-gizmo.mjs:9-12]().
*   **Viewport Layout:** Ensuring the dual-render scissor regions correctly map pointer coordinates.
*   **PWA Functionality:** Verifying `sw.js` caching and offline capabilities.

For details, see [Browser-Based End-to-End Tests](#10.1).

**Sources:** [test/verify-object-gizmo.mjs:2-16](), [docs/unity-reference.md:22-48]()

---

### Unit and Integration Tests
Node.js tests focus on the "pure" logic of the system. These scripts import modules directly and assert on data structures without a browser environment.

**Core Test Categories:**
*   **History & State:** `verify-history.mjs` validates the transaction-based undo/redo store [package.json:11]().
*   **Motion Pipeline:** The ARDY test suite (`verify-fk`, `verify-npz`, etc.) ensures skeletal animations and bridge communications remain consistent [package.json:25]().
*   **UI & Theme:** `verify-theme.mjs` checks that CSS tokens and React constants align with the brand guidelines (e.g., "Unity dark" background `#1e1e1e`) [test/verify-theme.mjs:21-24]().

For details, see [Unit and Integration Tests](#10.2).

**Sources:** [package.json:9-25](), [test/verify-theme.mjs:4-39]()

### Data Flow: State Validation
This diagram maps how the test suite interacts with the core application logic entities.

**State Verification Mapping**
```mermaid
graph LR
    subgraph "Test Suite (Node.js)"
        T1["verify-history.mjs"]
        T2["verify-theme.mjs"]
    end

    subgraph "Application Core (Code Entities)"
        S1["createSceneHistoryStore"]
        S2["styles.css"]
        S3["App.jsx (Constants)"]
    end

    T1 -- "Validates Transactions" --> S1
    T2 -- "Regex Check Tokens" --> S2
    T2 -- "Verify Brand Strings" --> S3
```
**Sources:** [package.json:11](), [test/verify-theme.mjs:10-13](), [test/verify-theme.mjs:15-21]()

---

