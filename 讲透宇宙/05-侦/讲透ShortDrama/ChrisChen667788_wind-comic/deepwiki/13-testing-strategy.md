<!-- source: DeepWiki mcp.deepwiki.com · repo ChrisChen667788/wind-comic · page 13 Testing Strategy · fetched 2026-11-12 -->

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .github/dependabot.yml
- .github/workflows/ci.yml
- app/api/auth/lib.ts
- [app/api/projects/[id]/pull-sheet/replicate/route.ts](app/api/projects/[id]/pull-sheet/replicate/route.ts)
- [app/api/projects/[id]/pull-sheet/save-template/route.ts](app/api/projects/[id]/pull-sheet/save-template/route.ts)
- app/api/short-video/plan/route.ts
- app/api/tools/url-to-brief/route.ts
- app/dashboard/page.tsx
- app/dashboard/short-video/page.tsx
- app/globals.css
- components/create/language-picker.tsx
- components/project/replicate-workbench.tsx
- docs/stage19-pull-replicate-plan.md
- e2e/a11y.spec.ts
- e2e/asset-ledger.spec.ts
- e2e/auth-session.spec.ts
- e2e/demo-project.spec.ts
- e2e/first-run-guide.spec.ts
- e2e/journey.spec.ts
- e2e/publish.spec.ts
- e2e/pull-sheet-replicate.spec.ts
- e2e/pull-sheet.spec.ts
- e2e/retention.spec.ts
- e2e/smoke.spec.ts
- e2e/voice-retake.spec.ts
- lib/consumer-gate/baseline.json
- lib/consumer-gate/baseline.ts
- lib/consumer-gate/contracts.ts
- lib/consumer-gate/scan.ts
- lib/plan-gate.ts
- lib/replica-fidelity.ts
- lib/short-video.ts
- lib/system-language.ts
- package-lock.json
- playwright.config.ts
- scripts/license-check.mjs
- tests/plan-gate.test.ts
- tests/replica-fidelity.test.ts
- tests/v12-219-secret-hardening.test.ts
- tests/v12-240-consumer-gate.test.ts
- tests/v12-243-provider-reachability.test.ts

</details>



Wind Comic employs a multi-layered testing infrastructure designed to ensure cinematic quality, narrative consistency, and infrastructure security. The strategy balances fast feedback via unit tests with high-fidelity validation using Playwright E2E suites and a hermetic mock mode for zero-cost development.

## 1. Test Infrastructure Overview

The codebase maintains a strict separation between unit/integration tests and end-to-end (E2E) journeys.

### 1.1 Test Runners & Tools
| Tier | Tool | Purpose | File Count |
|:---|:---|:---|:---|
| **Unit / Integration** | [Vitest](https://vitest.dev/) | Logic validation, repository tests, security gates | ~425 files |
| **E2E / Smoke** | [Playwright](https://playwright.dev/) | Multi-step user journeys, accessibility (Axe), cross-browser | ~20 specs |
| **Security Gate** | Custom Script | Static analysis for SSRF/Secret bypasses | `scripts/consumer-gate.mjs` |

### 1.2 Hermetic Mock Mode (`MOCK_ENGINES=1`)
To allow development and CI testing without incurring AI provider costs or hitting rate limits, the system implements a "Hermetic Mock Mode" [e2e/journey.spec.ts:8-9]().
*   **Behavior**: When enabled, LLM, Image, and Video providers return deterministic mock responses.
*   **Asset Routing**: Mock assets are served via `/api/mock-assets/*` instead of real external URLs [e2e/journey.spec.ts:12-13]().
*   **CI Usage**: The `e2e` job in GitHub Actions uses this mode to verify the "One idea → one film" pipeline without real keys [.github/workflows/ci.yml:107-108]().

### 1.3 Database Isolation
Tests utilize per-process SQLite isolation to prevent state leakage.
*   **Unit Tests**: Vitest runners typically initialize an in-memory or temporary SQLite instance.
*   **E2E Setup**: The `mintDemoSession` helper directly queries the test database to generate valid JWTs for the `demo@qfmanju.ai` user [e2e/journey.spec.ts:16-21]().

Sources: [e2e/journey.spec.ts:5-14](), [.github/workflows/ci.yml:41-43](), [.github/workflows/ci.yml:104-112]()

---

## 2. Security & Consumer Gates

Wind Comic uses a "Consumer Gate" (门禁) system to prevent security regressions where a developer updates a guard/parsing layer but forgets to update the consumption site.

### 2.1 Static Analysis (Consumer Gate)
The `GateContract` system [lib/consumer-gate/contracts.ts:31-53]() defines invariants that are checked during CI [.github/workflows/ci.yml:77-79]().

**Key Security Contracts:**
*   **SSRF Protection**: Forbids raw `fetch()` calls in `lib/`, `services/`, and `app/api/`. All outbound traffic must use `safeFetch` [lib/consumer-gate/contracts.ts:80-85]().
*   **Secret Hardening**: Enforces that `JWT_SECRET` cannot be a weak default (e.g., `change_me...`) in production [app/api/auth/lib.ts:16-32]().
*   **Plan Gate Bypass**: Ensures `PLAN_GATE_DISABLED=1` is ignored in production environments [lib/plan-gate.ts:56-62]().

### 2.2 Runtime Guard Verification
Certain gaps cannot be caught by static analysis (e.g., IPv6 variants or provider reachability). These are documented in `RUNTIME_ONLY_GAPS` and covered by specific Vitest files [lib/consumer-gate/contracts.ts:59-76]().

**Gate Logic Flow:**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["scripts/consumer-gate.mjs"] --> B["lib/consumer-gate/scan.ts"]
        B --> C["lib/consumer-gate/contracts.ts"]
        D["lib/ssrf-guard.ts"]
        E["app/api/auth/lib.ts"]
    end

    subgraph "Natural Language Space"
        F["Rule: Outbound fetch must use safeFetch"]
        G["Rule: Production JWT must be strong"]
    end

    C -- "Defines RegExp" --> F
    C -- "Defines Weak List" --> G
    B -- "stripComments()" --> D
    B -- "auditEnvSwitches()" --> E
    A -- "Fails CI if violated" --> H["GitHub Actions CI"]
```
Sources: [lib/consumer-gate/contracts.ts:1-29](), [lib/consumer-gate/scan.ts:29-62](), [app/api/auth/lib.ts:38-63](), [lib/plan-gate.ts:43-69]()

---

## 3. Key Test Patterns

### 3.1 The "Journey" E2E Test
The `journey.spec.ts` file validates the core value proposition: **Login → Create → ROLL → Production → Export**.

**Implementation Details:**
1.  **Auth Injection**: Injects JWT and user metadata into `localStorage` via `page.addInitScript` to bypass the login UI [e2e/journey.spec.ts:52-59]().
2.  **Queue Awareness**: Polls `/api/pipeline-jobs` to wait for a free worker slot before clicking "ROLL" [e2e/journey.spec.ts:77-86]().
3.  **Asset Verification**: Polls the project assets until mock video clips appear, ensuring the pipeline worker successfully processed the request [e2e/journey.spec.ts:103-108]().

### 3.2 Environment Hardening Tests
The `tests/v12-219-secret-hardening.test.ts` file uses `process.env` manipulation to verify that the system fails-fast under insecure configurations.

| Test Case | Environment | Input | Expected Result |
|:---|:---|:---|:---|
| Weak JWT Secret | `production` | `change_me...` | `throw Error` [tests/v12-219-secret-hardening.test.ts:38-42]() |
| Plan Gate Bypass | `production` | `PLAN_GATE_DISABLED=1` | `ok: false` (Gate stays active) [tests/v12-219-secret-hardening.test.ts:99-105]() |
| Multi-process E2E | `test` | `e2e-fixture-secret` | `jwt.verify` success (Shared key support) [tests/v12-219-secret-hardening.test.ts:76-83]() |

### 3.3 CI Pipeline Structure
The CI workflow [.github/workflows/ci.yml]() is split into four parallelizable jobs:
1.  **Test + Typecheck**: Runs `vitest` and `tsc` [.github/workflows/ci.yml:16-41]().
2.  **Security + License**: Audits `npm` vulnerabilities and runs the `consumer-gate` and `license-check` scripts [.github/workflows/ci.yml:48-79]().
3.  **E2E Smoke**: Runs Playwright with `MOCK_ENGINES=1` [.github/workflows/ci.yml:80-112]().
4.  **Build**: Verifies Next.js compilation [.github/workflows/ci.yml:121-140]().

**Pipeline Data Flow:**
```mermaid
graph LR
    subgraph "CI Pipeline (.github/workflows/ci.yml)"
        J1["Typecheck & Unit Tests"]
        J2["Security & License Check"]
        J3["E2E Smoke (Playwright)"]
        J4["Next.js Build"]
    end

    subgraph "Entities"
        SC["scripts/consumer-gate.mjs"]
        LC["scripts/license-check.mjs"]
        JS["e2e/journey.spec.ts"]
    end

    J2 --> SC
    J2 --> LC
    J3 --> JS
    J3 -- "MOCK_ENGINES=1" --> JS
```
Sources: [e2e/journey.spec.ts:38-124](), [tests/v12-219-secret-hardening.test.ts:1-120](), [.github/workflows/ci.yml:1-144]()

---

