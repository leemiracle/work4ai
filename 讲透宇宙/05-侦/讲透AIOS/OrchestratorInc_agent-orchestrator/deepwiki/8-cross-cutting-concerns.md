<!-- source: DeepWiki mcp.deepwiki.com · repo OrchestratorInc/agent-orchestrator · page 8 Cross-Cutting Concerns · fetched 2026-11-16 -->

# Cross-Cutting Concerns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/adapters/telemetry/posthog.go](backend/internal/adapters/telemetry/posthog.go)
- [backend/internal/adapters/telemetry/posthog_test.go](backend/internal/adapters/telemetry/posthog_test.go)
- [backend/internal/cli/root.go](backend/internal/cli/root.go)
- [backend/internal/cli/root_test.go](backend/internal/cli/root_test.go)
- [backend/internal/httpd/api.go](backend/internal/httpd/api.go)
- [backend/internal/httpd/router.go](backend/internal/httpd/router.go)
- [backend/internal/httpd/telemetry_test.go](backend/internal/httpd/telemetry_test.go)
- [backend/internal/service/project/owner_internal_test.go](backend/internal/service/project/owner_internal_test.go)
- [docs/telemetry.md](docs/telemetry.md)
- [frontend/src/renderer/lib/telemetry.test.ts](frontend/src/renderer/lib/telemetry.test.ts)
- [frontend/src/renderer/lib/telemetry.ts](frontend/src/renderer/lib/telemetry.ts)

</details>



## Purpose and Scope
This page provides a high-level overview of the cross-cutting infrastructure, quality controls, telemetry policies, and documentation systems that span the `agent-orchestrator` repository. These concerns affect both the Go backend daemon and the Electron/React desktop client. 

For detailed technical deep-dives, see the child pages:
- [Telemetry & Privacy](#8.1)
- [CI/CD Pipelines](#8.2)
- [Testing Strategy](#8.3)
- [Documentation & Agent Skills](#8.4)

---

## 8.1 Telemetry & Privacy
Product telemetry and usage analytics are integrated across the desktop application, CLI, and Go daemon using PostHog adapters (`backend/internal/adapters/telemetry/posthog.go`) and the renderer telemetry library (`frontend/src/renderer/lib/telemetry.ts`). Telemetry collection adheres to strict privacy guardrails documented in `docs/telemetry.md`, ensuring source code, conversation payloads, file paths, and local absolute URLs are stripped or hashed before any remote transmission.

For complete details on event allowlists, anonymization, consent policies, and cost controls, see [Telemetry & Privacy](#8.1).

```mermaid
graph TD
  subgraph "Renderer Space"
    TR[frontend/src/renderer/lib/telemetry.ts] -->|sanitizeRendererProperties| PH_JS[posthog-js]
  end

  subgraph "Daemon Space"
    CLI[backend/internal/cli/root.go] -->|POST /internal/telemetry/cli-invoked| Router[backend/internal/httpd/router.go]
    Router --> Sink[backend/internal/adapters/telemetry/posthog.go]
  end

  PH_JS -->|PostHog Ingest API| Cloud[PostHog Cloud]
  Sink -->|PostHogSink.Emit| Cloud
```
Sources: [frontend/src/renderer/lib/telemetry.ts:1-163](), [backend/internal/adapters/telemetry/posthog.go:220-246](), [backend/internal/httpd/router.go:96-147](), [backend/internal/cli/root.go:171-190]()

---

## 8.2 CI/CD Pipelines
Automation for code validation, test execution, artifact packaging, and security checks is driven via GitHub Actions workflows. The pipeline verifies Go modules (`go.yml`), frontend bundles (`frontend.yml`), executes containerized CLI end-to-end tests, validates macOS updater flows (`mac-update-e2e`), and enforces security baselines using credential scanners like Gitleaks.

For full workflow YAML configurations, job dependencies, and distribution signing steps, see [CI/CD Pipelines](#8.2).

```mermaid
graph TD
  subgraph "GitHub Actions CI/CD"
    PR[Pull Request / Push] --> GoTest[go.yml Go Tests]
    PR --> FeTest[frontend.yml Vitest & Build]
    GoTest --> CLI_E2E[cli-e2e Container Tests]
    FeTest --> Artifacts[build-artifacts Package]
    PR --> Secrets[gitleaks Secret Scan]
  end
```
Sources: [backend/internal/cli/root_test.go:27-40]()

---

## 8.3 Testing Strategy
The testing architecture covers multiple execution layers: Go unit and integration tests for daemon services, Vitest suites for renderer components and utilities (`frontend/src/renderer/lib/telemetry.test.ts`), Playwright browser end-to-end tests with simulated bridge mocks, and container-based CLI test harnesses. Test fixtures and mocks ensure isolation from local host environments.

For information on running test suites, fixture layouts, and mocking strategies, see [Testing Strategy](#8.3).

```mermaid
graph TD
  subgraph "Test Execution Suites"
    GoTests[go test ./... Unit & Integration] --> Daemon[backend/internal/daemon]
    Vitest[vitest renderer tests] --> TelemetryTest[frontend/src/renderer/lib/telemetry.test.ts]
    Playwright[Playwright e2e] --> Desktop[Electron App]
    CliTest[Container CLI tests] --> CLI[backend/internal/cli]
  end
```
Sources: [frontend/src/renderer/lib/telemetry.test.ts:1-20](), [backend/internal/cli/root_test.go:1-40]()

---

## 8.4 Documentation & Agent Skills
Project documentation is structured around the `docs/` architecture tree containing ADRs, plans, and technical specifications, paired with an in-app documentation viewer located under `frontend/src/docs`. Additionally, specialized coding agent skill definitions are maintained under `.agents/.claude` to guide agent behaviors during development tasks.

For conventions on writing architectural decisions, updating the documentation site, and authoring agent skills, see [Documentation & Agent Skills](#8.4).

```mermaid
graph TD
  subgraph "Documentation & Skills Tree"
    Docs[docs/ Architecture & ADRs] --> InApp[frontend/src/docs In-App Viewer]
    Skills[.agents/.claude Agent Skills] --> Orchestrator[Agent Orchestrator Runtime]
  end
```
Sources: [docs/telemetry.md:1-15]()

---

