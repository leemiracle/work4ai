<!-- source: DeepWiki mcp.deepwiki.com · repo OpenHands/OpenHands · page 15 Testing Infrastructure · fetched 2026-11-19 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/verify-openhands/SKILL.md](.agents/skills/verify-openhands/SKILL.md)
- [.agents/skills/verify-openhands/references/feature-map/F11-provider-connections.md](.agents/skills/verify-openhands/references/feature-map/F11-provider-connections.md)
- [.agents/skills/verify-openhands/references/feature-map/F15-agent-behavior-settings.md](.agents/skills/verify-openhands/references/feature-map/F15-agent-behavior-settings.md)

</details>



This document outlines the testing strategy, mock infrastructure, and End-to-End (E2E) setup for Agent Canvas. The infrastructure is designed to provide high confidence in both individual components and full-stack integration without requiring expensive LLM credentials for routine verification.

As a PARENT page, this section provides a high-level overview. For detailed technical information, please refer to the child pages:
- [Unit and Component Testing](#15.1) — Document Vitest setup, MSW mock handlers, test-utils, the no-direct-agent-server-calls architectural test, lint-rule tests, and mocks under `src/mocks`.
- [E2E Testing with Mock LLM](#15.2) — Document the mock-LLM E2E framework in `tests/e2e`: playwright configs, `mock-llm-server.py`, helpers, `DoneMarkerReporter`, test specs, live/live-acp suites, bind-policy and canvas-extensions suites, and PR report rendering.
- [Development Workflow](#15.3) — Document day-to-day development: local setup, agent-server version selection env vars, SDK version sync checks, PR governance (`.github` templates and scripts), code quality tooling, and release checklists.
- [Agent Skills and Verification Harness](#15.4) — Document the `.agents/skills` directory: domain guides (`frontend-development`, `frontend-api-contracts`, `local-stack-runtime`, `desktop-electron`, `telemetry-analytics`, `e2e-testing`, `release`), and the `verify-openhands` skill with its feature map and browser automation scripts.

## Testing Strategy Overview

Agent Canvas employs a multi-layered testing approach to ensure stability across its React frontend and the underlying agent-server/automation backends.

```mermaid
graph TD
    subgraph "Verification Layers"
        UT["Vitest unit testing framework"] --> CT["React Testing Library components"]
        CT --> E2E["Playwright E2E Runner playwright.mock-llm.config.ts"]
    end

    subgraph "Infrastructure"
        MSW["MSW Mock Handlers vitest.setup.ts"] -.-> |"Intercepts API"| UT
        ML["Python Mock LLM Server playwright.mock-llm.config.ts"] -.-> |"Simulates Inference"| E2E
    end

    E2E -- "Results" --> DR["DoneMarkerReporter"]
```

**Sources:** [playwright.mock-llm.config.ts:1-19](), [vitest.setup.ts:153-157]()

## Mock Infrastructure

The codebase provides two primary mock systems to facilitate isolated testing.

### API Mocking (MSW)
For unit and component tests, Agent Canvas uses **Mock Service Worker (MSW)** to intercept network requests at the service layer. This allows testing UI states (loading, error, success) without a running backend. The `server` instance is initialized in `vitest.setup.ts` [vitest.setup.ts:3-3]() and reset after each test [vitest.setup.ts:1-5]().

### Mock LLM Server
For E2E tests, a dedicated Python-based **Mock LLM Server** is used [playwright.mock-llm.config.ts:118-125](). It leverages `openhands-sdk` to simulate agent behavior without calling real LLM providers. In CI, this server is installed into a dedicated virtual environment (`.mock-llm-venv`) to avoid dependency conflicts [.github/workflows/mock-llm-e2e.yml:76-79]().

**Sources:** [vitest.setup.ts:3-5](), [.github/workflows/mock-llm-e2e.yml:73-79]()

## E2E Test Setup

The E2E suite uses Playwright to orchestrate a full-stack environment. The configuration launches multiple processes to simulate a production environment:

1.  **Mock LLM Server**: Scripted inference backend [playwright.mock-llm.config.ts:118-125]().
2.  **Agent Canvas Stack**: The production `bin/agent-canvas.mjs` entrypoint, which bundles the frontend, agent-server, and automation backend [playwright.mock-llm.config.ts:127-160]().
3.  **Public Mode Server**: A secondary instance running on `MOCK_LLM_PUBLIC_MODE_PORT` to test authentication-required scenarios [playwright.mock-llm.config.ts:39-40]().

### System Entity Map: E2E Environment

```mermaid
graph LR
    subgraph "Playwright Test Runner"
        TH["mock-llm-helpers.ts"]
        SPEC["Playwright Spec files *.spec.ts"]
    end

    subgraph "System Under Test"
        ING["Ingress Proxy scripts/ingress.mjs"]
        AS["Agent Server agent-server-adapter.ts"]
        AUTO["Automation Backend automation-service.ts"]
    end

    SPEC -- "Browser Actions" --> ING
    ING -- "/api/*" --> AS
    ING -- "/api/automation/*" --> AUTO
    AS -- "Inference" --> ML["Mock LLM Server playwright.mock-llm.config.ts"]
    TH -- "Setup Trajectory" --> ML
```

**Sources:** [playwright.mock-llm.config.ts:28-40](), [playwright.mock-llm-docker.config.ts:44-54]()

## Agent Skills and Verification Harness

In addition to programmatic E2E suites, the codebase includes a comprehensive agent skills and verification framework rooted in [.agents/skills/verify-openhands/SKILL.md](). This harness drives the real application via `control-openhands` scripts to verify user-facing features against a maintained feature map [ .agents/skills/verify-openhands/references/feature-map/F15-agent-behavior-settings.md](), [.agents/skills/verify-openhands/references/feature-map/F11-provider-connections.md]().

**Sources:** [.agents/skills/verify-openhands/SKILL.md:1-20](), [.agents/skills/verify-openhands/references/feature-map/F15-agent-behavior-settings.md:1-10]()

## CI/CD Integration and Development Workflow

The testing infrastructure is integrated into GitHub Actions via several specialized workflows:

| Workflow | Purpose | Key Files |
| :--- | :--- | :--- |
| **CI** | Lints, unit tests, and builds the app/library. | [.github/workflows/ci.yml:1-82]() |
| **Mock-LLM E2E** | Runs E2E specs against the `bin/agent-canvas.mjs` stack. | [.github/workflows/mock-llm-e2e.yml:1-60]() |
| **Mock-LLM Docker E2E** | Validates the all-in-one Docker image using the same specs. | [.github/workflows/mock-llm-docker-e2e.yml:1-82]() |
| **Docker** | Builds multi-arch images (amd64/arm64) for GHCR. | [.github/workflows/docker.yml:45-63]() |

### Test Lifecycle and Cleanup
To ensure test isolation, the infrastructure performs aggressive cleanup:
*   **Vitest**: Drains pending MSW callbacks and microtasks in `afterEach` and `afterAll` to prevent `ReferenceError: ProgressEvent is not defined` [vitest.setup.ts:63-137]().
*   **E2E**: The `STATE_DIR` (`.tmp/mock-llm-state`) and `AUTOMATION_DB_DIR` are recursively removed before the stack starts [playwright.mock-llm.config.ts:48-53](), [playwright.mock-llm.config.ts:139-142]().
*   **PR Artifacts**: A dedicated workflow removes temporary artifacts after completion [.github/workflows/ci.yml:83-104]().

**Sources:** [vitest.setup.ts:63-137](), [playwright.mock-llm.config.ts:48-53](), [.github/workflows/ci.yml:83-104]()

---

