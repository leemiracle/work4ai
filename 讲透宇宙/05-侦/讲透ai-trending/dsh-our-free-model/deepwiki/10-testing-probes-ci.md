<!-- source: DeepWiki mcp.deepwiki.com · repo Ebony-Vinyl/dsh-our-free-model · page 10 Testing, Probes & CI · fetched 2026-12-01 -->

# Testing, Probes & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-sign.yml](.github/workflows/release-sign.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [client.js](client.js)
- [docs/ci-required-checks.md](docs/ci-required-checks.md)
- [index.js](index.js)
- [scripts/refresh-revision.mjs](scripts/refresh-revision.mjs)
- [scripts/test-all.mjs](scripts/test-all.mjs)

</details>



This section provides a high-level overview of the testing infrastructure, live probes, and continuous integration (CI) workflows used in the `dsh-our-free-model` codebase [scripts/test-all.mjs:1-14](). It covers how the project ensures code quality, detects upstream availability, and manages its release process.

The codebase employs a comprehensive testing strategy, ranging from offline unit and integration tests to live probes that interact with upstream services, and automated CI workflows that enforce quality gates. This parent page introduces these concepts, with detailed explanations and technical specifics provided in its child pages.

## Test Suite Structure

The project utilizes a robust test harness managed by `scripts/test-all.mjs` [scripts/test-all.mjs:1-14](). This script orchestrates various offline test suites, ensuring that changes do not introduce regressions without requiring network access or consuming free-lane quota [scripts/test-all.mjs:6-9](). It supports different execution modes, such as `contributor` for rapid local development and `release` for pre-release validation [scripts/test-all.mjs:4-34](). The tests cover critical areas of the plugin, including the vault, forward proxy, egress, model catalog, updater, feed, and user interface components.

For details, see [Test Suite Structure](#10.1).

### Test Runner Modes

The `scripts/test-all.mjs` script can be run in different modes:
- `all`: Runs all available test suites [scripts/test-all.mjs:4-29]().
- `contributor`: Focuses on code checks relevant for contributors, excluding release-specific tests like manifest and legacy suites [scripts/test-all.mjs:29-43]().
- `release`: Executes only the tests critical for release readiness, such as manifest and catalog validation [scripts/test-all.mjs:34-35]().

These modes are controlled via the `--mode` command-line argument [scripts/test-all.mjs:20-28]().

### Test Suites Overview

The `test-all.mjs` script defines a comprehensive list of test suites [scripts/test-all.mjs:36-137](), each targeting a specific functional area:

| Test Suite Name | Script File | Description |
|---|---|---|
| `manifest` | `build-manifest.mjs` | Checks the integrity and correctness of the plugin manifest [scripts/test-all.mjs:37-37](). |
| `release` | `release-e2e.mjs` | End-to-end tests for the release process [scripts/test-all.mjs:42-42](). |
| `client-lint` | `client-lint.mjs` | Lints client-side code [scripts/test-all.mjs:46-46](). |
| `heatmap` | `heatmap-test.mjs` | Validates heatmap data generation and display [scripts/test-all.mjs:48-48](). |
| `trust` | `trust-test.mjs` | Tests desktop trust mechanisms [scripts/test-all.mjs:49-49](). |
| `updater` | `updater-test.mjs` | Validates the in-app updater [scripts/test-all.mjs:56-56](). |
| `forward` | `forward-test.mjs` | Tests the OpenAI-compatible forward proxy [scripts/test-all.mjs:60-60](). |
| `egress` | `egress-test.mjs` | Verifies egress proxy functionality [scripts/test-all.mjs:113-113](). |
| `catalog` | `catalog-test.mjs` | Validates the model catalog [scripts/test-all.mjs:135-135](). |
| `vault` | `vault-test.mjs` | Tests vault operations like sealing and unsealing [scripts/test-all.mjs:136-136](). |

#### Diagram: Test Execution Seams
```mermaid
graph TD
    subgraph "Test Harness Entry"
        A["scripts/test-all.mjs"] --> B["Mode Evaluation (all | contributor | release)"];
    end

    subgraph "Offline Suites"
        B --> C["build-manifest.mjs"];
        B --> D["forward-test.mjs"];
        B --> E["catalog-test.mjs"];
        B --> F["vault-test.mjs"];
        B --> G["updater-test.mjs"];
    end

    subgraph "Verification Outputs"
        C --> H["manifest validation"];
        D --> I["forward proxy check"];
        E --> J["catalog verification"];
        F --> K["vault seal/unseal"];
        G --> L["updater flow"];
    end
```
Sources: [scripts/test-all.mjs:1-137]()

For details, see [Test Suite Structure](#10.1).

## Live Probes

Beyond offline tests, the project includes a suite of live probes located in `scripts/probes/*`. These probes interact with upstream services to assess tool calling, budget dialects, effort sampling, truncation behavior, decode window limits, free-lane availability, and matrix generation.

For details, see [Live Probes](#10.2).

## Release Process & CI Workflows

Releases and CI are managed through GitHub Actions workflows (`.github/workflows/test.yml` [.github/workflows/test.yml:1-68]() and `.github/workflows/release-sign.yml` [.github/workflows/release-sign.yml:1-94]()) alongside helper scripts like `scripts/refresh-revision.mjs` [scripts/refresh-revision.mjs:1-55]() and `docs/ci-required-checks.md` [docs/ci-required-checks.md:1-46](). These files enforce rulesets, validate PR requirements, and automatically re-sign manifests upon pushes to `main`.

For details, see [Release Process & CI Workflows](#10.3).

### Diagram: CI Workflow Execution Pipeline
```mermaid
graph TD
    subgraph "GitHub Actions Workflows"
        A[".github/workflows/test.yml"] --> B["offline Job"];
        A --> C["release-readiness Job"];
        A --> D["typecheck Job"];
        E[".github/workflows/release-sign.yml"] --> F["sign Job"];
    end

    subgraph "Scripts Invoked"
        B --> G["scripts/test-all.mjs"];
        C --> H["npm run test:release"];
        D --> I["npm run typecheck"];
        F --> J["scripts/build-manifest.mjs"];
        F --> K["scripts/refresh-revision.mjs"];
    end

    G --> L["Offline Test Validation"];
    H --> M["Release Readiness Gate"];
    I --> N["TypeScript Verification"];
    J & K --> O["Manifest Re-signing & Push"];
```
Sources: [.github/workflows/test.yml:1-68](), [.github/workflows/release-sign.yml:1-94](), [docs/ci-required-checks.md:1-46](), [scripts/refresh-revision.mjs:1-55]()

## Design Notes, Plans & Verification Records

The `docs/` directory houses design notes (`docs/issue-*`), specs, and verification evidence detailing recovery mechanisms, heatmap calculations, request diagnostics, and desktop trust models.

For details, see [Design Notes, Plans & Verification Records](#10.4).

---

