<!-- source: DeepWiki mcp.deepwiki.com · repo dsh-market/dsh-market · page 8 Testing Infrastructure · fetched 2026-11-13 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [TESTING.md](TESTING.md)
- [src/registry.ts](src/registry.ts)
- [tests/web/fixtures/fixture-a/package.json](tests/web/fixtures/fixture-a/package.json)
- [tests/web/market.e2e.ts](tests/web/market.e2e.ts)
- [tests/web/scaffold.ts](tests/web/scaffold.ts)

</details>



The `dsh-market` testing infrastructure follows a four-layer strategy designed to balance execution speed, logic verification, and real-world environmental fidelity. All layers utilize **Vitest** as the unified test runner, with **Playwright** integrated as a library for browser-based automation rather than a standalone runner [TESTING.md:1-4]().

## Four-Layer Strategy

The following table summarizes the testing layers, their execution environments, and their roles in the CI pipeline.

| Layer | Scope | Key Technologies | CI Job |
| :--- | :--- | :--- | :--- |
| **1. Behavioral** | Pure orchestration & HTTP routes | `FakeDsh` simulator, Vitest | `check` |
| **2. Component** | React UI & Localization | `jsdom`, `testing-library`, TSX | `check` |
| **3. Web E2E** | Real `dsh` + Browser automation | Playwright, `launchMarketScaffold` | `web-e2e` |
| **4. Perimeter** | pnpm Matrix & Smoke tests | `test:compat`, `.mjs` scripts | `pnpm-compat` |

Sources: [TESTING.md:6-11](), [.github/workflows/ci.yml:8-41]()

### Layer 1: Behavioral & Component Tests
Layer 1 focuses on the core logic of the market host. It utilizes a `FakeDsh` simulator to provide a real filesystem environment and scriptable npm states, allowing for the testing of complex update logic without needing to publish actual packages [TESTING.md:8](). Layer 2 extends this to the client side, using `jsdom` to render real TSX components against the actual bilingual locale dictionaries [TESTING.md:9]().

For details, see [Behavioral & Component Tests (Layers 1–2)](#8.1).

### Layer 2: Web E2E Tests
This layer addresses the "model gap" where simulated environments fail to capture the nuances of the real `pnpm` and `dsh` loader interaction [TESTING.md:13-19](). It boots a real `dsh` instance in a temporary `DSH_HOME` and installs the market from a packed tarball [tests/web/scaffold.ts:82-86]().

**Verification via Liveness Proof:**
The `install.e2e.ts` suite uses a fixture plugin (e.g., `dshm-e2e-fixture-a`) that registers its own HTTP route upon activation. A test only passes if the browser can successfully hit that route, proving that the full chain—registry check, pnpm resolution, and Cordis hot-mounting—is functional [TESTING.md:21-26](), [tests/web/fixtures/fixture-a/package.json:1-13]().

For details, see [Web E2E Tests (Layer 3)](#8.2).

### Layer 3: Compatibility & CI Pipeline
Layer 4 ensures the market survives the volatile `pnpm` ecosystem. It runs a matrix against `pnpm` versions 9, 10, and 11 to pin failure signatures (such as the "fresh release hold" in v11) and verify the market's automated recovery paths [TESTING.md:11](), [.github/workflows/ci.yml:29-32](). It also includes packaging smoke tests to ensure the production bundle boots correctly [TESTING.md:11]().

For details, see [Compatibility & CI Pipeline (Layer 4)](#8.3).

## Test Environment Architecture

The following diagrams illustrate how the testing infrastructure bridges the gap between high-level test concepts and specific code entities.

### E2E Scaffold Lifecycle
This diagram shows how `launchMarketScaffold` sets up the environment for Layer 3 tests.

```mermaid
graph TD
    subgraph "Host Environment"
        [Test_Runner] -- "calls" --> A["launchMarketScaffold()"]
        A -- "creates" --> B["mkdtemp(dshm-e2e-home-)"]
        A -- "runs" --> C["npm pack"]
        C -- "yields" --> D[".tgz tarball"]
        A -- "executes" --> E["dsh plugin add tarball"]
    end

    subgraph "DSH_HOME (Isolated)"
        E -- "populates" --> F["profiles/web/package.json"]
        G["startFixtureRegistry()"] -- "writes" --> H[".npmrc (registry=localhost)"]
    end

    subgraph "Runtime"
        I["spawn(dsh --profile web)"] -- "monitors" --> J["/dsh-market/status"]
        J -- "returns 200" --> K["WebScaffold Ready"]
    end
```
Sources: [tests/web/scaffold.ts:86-146](), [TESTING.md:28-32]()

### The Liveness Proof Chain
This diagram demonstrates how a test verifies a successful installation by interacting with the code entities involved in the plugin lifecycle.

```mermaid
graph LR
    subgraph "Natural Language: 'Plugin is Live'"
        direction TB
        L1["Plugin installed"]
        L2["Module loaded"]
        L3["Route active"]
    end

    subgraph "Code Entity Space"
        direction TB
        C1["pnpm install dshm-e2e-fixture-a"]
        C2["MarketHotTree / hot-mount"]
        C3["fixture-a/index.js -> apply()"]
        C4["ctx.router.get('/fixture-ok')"]
    end

    L1 <--> C1
    L2 <--> C2
    L2 <--> C3
    L3 <--> C4
```
Sources: [TESTING.md:21-27](), [tests/web/fixtures/fixture-a/package.json:1-13]()

## Cross-Platform Considerations

The testing infrastructure is explicitly designed to handle Windows-specific quirks, which account for a significant portion of bug reports [.github/workflows/ci.yml:43-48]().

*   **Path Resolution:** Uses `fileURLToPath` instead of `.pathname` to avoid leading slash issues on Windows [tests/web/scaffold.ts:22-27]().
*   **Process Management:** Uses `taskkill /T` on Windows to walk the process tree, as POSIX-style group signals (`-pid`) are unsupported [tests/web/scaffold.ts:156-160]().
*   **Shell Execution:** Commands are spawned with `shell: true` to ensure the `dsh` shim is correctly resolved via the PATH [tests/web/scaffold.ts:121]().

Sources: [tests/web/scaffold.ts:22-27](), [tests/web/scaffold.ts:156-160](), [.github/workflows/ci.yml:43-48]()

---

