<!-- source: DeepWiki mcp.deepwiki.com · repo tinyhumansai/openhuman · page 14 Testing Strategy · fetched 2026-11-19 -->

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/scripts/e2e-agent-review.sh](app/scripts/e2e-agent-review.sh)
- [app/scripts/e2e-run-all-flows.sh](app/scripts/e2e-run-all-flows.sh)
- [app/src/components/settings/panels/CronJobsPanel.tsx](app/src/components/settings/panels/CronJobsPanel.tsx)
- [app/src/components/ui/Checkbox.test.tsx](app/src/components/ui/Checkbox.test.tsx)
- [app/src/components/ui/Checkbox.tsx](app/src/components/ui/Checkbox.tsx)
- [app/src/components/ui/NativeSelect.tsx](app/src/components/ui/NativeSelect.tsx)
- [app/src/components/ui/Switch.tsx](app/src/components/ui/Switch.tsx)
- [app/src/test/mockDefaultSkillStatusHooks.ts](app/src/test/mockDefaultSkillStatusHooks.ts)
- [app/test/e2e/helpers/element-helpers.ts](app/test/e2e/helpers/element-helpers.ts)
- [app/test/e2e/specs/cron-jobs-flow.spec.ts](app/test/e2e/specs/cron-jobs-flow.spec.ts)
- [app/test/e2e/specs/skill-execution-flow.spec.ts](app/test/e2e/specs/skill-execution-flow.spec.ts)
- [app/test/e2e/specs/skill-oauth.spec.ts](app/test/e2e/specs/skill-oauth.spec.ts)
- [app/test/e2e/specs/telegram-channel-flow.spec.ts](app/test/e2e/specs/telegram-channel-flow.spec.ts)
- [app/test/playwright/specs/guided-tour-gates.spec.ts](app/test/playwright/specs/guided-tour-gates.spec.ts)
- [docs/RELEASE-MANUAL-SMOKE.md](docs/RELEASE-MANUAL-SMOKE.md)
- [docs/TEST-COVERAGE-MATRIX.md](docs/TEST-COVERAGE-MATRIX.md)
- [gitbooks/developing/e2e-testing.md](gitbooks/developing/e2e-testing.md)
- [scripts/__tests__/validate-appimage-runtime.test.mjs](scripts/__tests__/validate-appimage-runtime.test.mjs)
- [scripts/fixtures/latest.json](scripts/fixtures/latest.json)
- [scripts/fixtures/release.json](scripts/fixtures/release.json)
- [scripts/install.sh](scripts/install.sh)
- [scripts/release/publish-updater-manifest.sh](scripts/release/publish-updater-manifest.sh)
- [scripts/release/strip-appimage-graphics-libs.sh](scripts/release/strip-appimage-graphics-libs.sh)
- [scripts/release/tauri-signer.sh](scripts/release/tauri-signer.sh)
- [scripts/release/test-strip-appimage-rpaths.sh](scripts/release/test-strip-appimage-rpaths.sh)
- [scripts/release/upload-macos-artifacts.sh](scripts/release/upload-macos-artifacts.sh)
- [scripts/release/validate-appimage-runtime.sh](scripts/release/validate-appimage-runtime.sh)
- [scripts/test_install.sh](scripts/test_install.sh)
- [scripts/validate-release-assets.sh](scripts/validate-release-assets.sh)

</details>



This page provides a high-level overview of OpenHuman’s comprehensive layered testing strategy designed to ensure quality, stability, and correctness across the entire stack—from low-level Rust logic to full end-user application flows. It introduces the multiple test layers, highlights coverage gates, and outlines how these components relate in the broader context of development and release workflows.

For in-depth technical details, see the child pages:
- [Rust Tests, Raw-Coverage Suites & Coverage Gates](#14.1)
- [Frontend Unit Tests & Mock Backends](#14.2)
- [End-to-End Tests (WDIO/Appium + Playwright)](#14.3)

---

## Overview of Test Layers

OpenHuman’s testing is structured into distinct layers, each with specific tooling and scope:

| Layer                          | Tooling                      | Scope                                                                                  | Execution Context                         |
|-------------------------------|------------------------------|----------------------------------------------------------------------------------------|------------------------------------------|
| **Rust Unit & Integration**    | `cargo test`                 | Core domain logic, agent harnesses, memory roundtrips, rust-coverage suites, protocol correctness | Native Rust runtime                      |
| **Frontend Unit & Integration**| Vitest                      | React components, Redux store slices, service APIs, mock backend routes                 | Node.js + JSDOM                          |
| **Web End-to-End (E2E)**       | Playwright                   | Browser-based full UI flows, onboarding, agent workflows                               | Chromium-based browser automation        |
| **Desktop End-to-End (E2E)**   | WebDriverIO + Appium (WDIO)  | Native desktop app flows driving Tauri shell, global hotkeys, overlay, onboarding      | Native app + WebDriver sessions via Appium |
| **Manual Smoke Tests**         | Human QA                    | OS-level install flows, platform permissions dialogs, first-run prompts                | Manual exploratory and scripted checks   |

This layered strategy balances fast feedback with full stack validation:

- Rust tests ensure correctness of core business logic and system invariants.
- Vitest tests accelerate frontend regressions in isolation and with deterministic mocks.
- Playwright tests expose the browser UI to automated user journeys.
- WDIO/Appium tests simulate real user interactions on the native desktop app.
- Manual smoke tests cover edge cases and OS integration points that are difficult or impractical to automate.

---

## Test Coverage & Quality Gates

To enforce quality and continuously improve coverage, OpenHuman uses a canonical **Test Coverage Matrix** that maps each product feature to the corresponding test layers covering it.

| Symbol | Meaning                                                  |
|--------|----------------------------------------------------------|
| ✅      | Covered — dedicated test(s) with active assertions      |
| 🟡      | Partial — touched by broader tests without dedicated assertions |
| ❌      | Missing — no current automated coverage                  |
| 🚫      | Not automatable — manual smoke test required             |

### Coverage Layers Legend

| Abbreviation | Test Layer                                  |
|--------------|---------------------------------------------|
| RU           | Rust Unit tests (`*_tests.rs` files in core crates and vendored modules)   |
| RI           | Rust Integration tests (`tests/*.rs` suites outside crates)              |
| VU           | Vitest unit & integration tests (`app/src/**/*.test.ts(x)`)              |
| WD           | WDIO E2E desktop tests (native app, Linux/macOS runners)                |
| MS           | Manual Smoke tests (release-cut checklist)                              |

The CI pipeline enforces coverage gates on changed lines using tools like `diff-cover` and aggregated reports from Vitest and cargo’s LLVM coverage tooling. This prevents regressions and tracks coverage gaps.

For features marked as `🚫` where automation is infeasible (e.g., Gatekeeper dialogs, OS prompts), the **Release Manual Smoke Checklist** defines human-driven tests for each platform [Release Manual Smoke Checklist](../docs/RELEASE-MANUAL-SMOKE.md).

---

## Relationship of Layers in the System Context

Below is a conceptual diagram bridging the **Natural Language Test Artifacts** to the actual **Code Entities and Tooling** that implement them, helping developers find and contribute to tests relevant to their domain.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UT["Unit Testing"]
        INTG["Integration Testing"]
        E2E["End-to-End Testing"]
        MANUAL["Manual Smoke Testing"]
    end

    subgraph "CodeEntitySpace"
        RU["Rust Unit/Integration Tests"]
        VITEST["Vitest Frontend Unit/Integration"]
        MOCK_API["mock-api-core.mjs & route mocks"]
        JSONRPC_E2E["json_rpc_e2e (Rust API & agent harness)"]
        WDIO["WebDriverIO + Appium Desktop E2E"]
        PLAY["Playwright Web E2E"]
        MANUAL_SMOKE["release-manual-smoke.md checklist"]
    end

    UT --> VITEST
    UT --> RU

    INTG --> MOCK_API
    INTG --> JSONRPC_E2E

    E2E --> WDIO
    E2E --> PLAY

    MANUAL --> MANUAL_SMOKE

    VITEST -.-> "app/src/**/*.test.ts(x)"
    MOCK_API -.-> "scripts/mock-api-core.mjs"
    JSONRPC_E2E -.-> "tests/json_rpc_e2e.rs"
    RU -.-> "crates/openhuman-core/src/**/*.rs & tests/"
    WDIO -.-> "app/test/e2e/specs/*.spec.ts"
    PLAY -.-> "app/test/playwright/specs/*.spec.ts"
    MANUAL_SMOKE -.-> "docs/RELEASE-MANUAL-SMOKE.md"
```

This model shows how developers can reason across the testing stack—from test descriptions through to concrete implementation files.

Sources: [docs/TEST-COVERAGE-MATRIX.md:1-25](), [scripts/mock-api-core.mjs:1-20](), [tests/json_rpc_e2e.rs:1-80](), [app/test/e2e/specs/cron-jobs-flow.spec.ts:1-161](), [docs/RELEASE-MANUAL-SMOKE.md:1-60]()

---

## How the Layers Work Together

- **Rust Unit & Integration** tests provide foundational correctness for core components like the agent harness, domain modules (memory, skills, orchestration), protocol handling, and embedded mock versions. They run fast and can be run locally or in CI [Rust Tests, Raw-Coverage Suites & Coverage Gates](#14.1).

- **Vitest** drives frontend UI-component validation with React Testing Library patterns plus Redux slice logic. It uses mocked JSON-RPC responses via the deterministic `mock-api-core` server routes, enabling stable and fast tests with no network [Frontend Unit Tests & Mock Backends](#14.2).

- **Playwright** targets the web app's browser context for high-fidelity UI and workflow tests. It exercises feature flows such as onboarding, chat, and skill usage in a real browser environment. These tests run in CI and can be run locally to catch regressions in the React UI.

- **WDIO + Appium** control the native desktop app running under Tauri. The tests script real UI inputs (clicks, keypresses) on Linux using `tauri-driver` and on macOS via `Appium Mac2` chromium driver or Appium’s Mac driver. This tests full system integration with accessibility overlays, global hotkeys, voice input, and the native shell environment [End-to-End Tests (WDIO/Appium + Playwright)](#14.3).

- **Manual Smoke Tests** cover OS and platform integration points not easily accessible via automated tools, such as Gatekeeper prompts, installer drag-drop flows, permissions, and first-run environment initialization steps. The checklist is part of the release approval workflow and is maintained alongside the automated matrix [Release Manual Smoke Checklist](../docs/RELEASE-MANUAL-SMOKE.md).

---

## Coverage Gates and Quality Control

The **canonical Test Coverage Matrix** [docs/TEST-COVERAGE-MATRIX.md]() maps every product feature and user-visible surface to one or more test layers enforcing coverage requirements on every PR:

| Test Layer | Function                                                          |
|------------|-------------------------------------------------------------------|
| Rust Unit  | Core Rust APIs, modules, agent logic, memory roundtrip tests      |
| Rust Integration | End-to-end Rust harness with sidecar RPC, agent tests            |
| Vitest     | Component and service unit tests, mock API route tests            |
| WDIO E2E   | Native desktop UI flows, onboarding, skill invocation             |
| Manual     | Platform OS flows, permissions, installers                        |

**CI Pipeline Gates:**

- **Line coverage checks:** Enforcing minimum coverage on changed Rust lines via `diff-cover` tools.
- **Aggregate coverage:** Merging VS Code & CI runs for Rust and frontend coverage reports.
- **E2E failure tolerance:** Using shared WDIO sessions to reduce flakiness; failures fail the build.
- **Release smoke:** Hand-off of manual sign-off for driver-blacklisted tests.

---

## Summary

OpenHuman’s testing strategy integrates:

- Fast **Rust tests** for core logic reliability
- Rich **Frontend unit tests** via Vitest using mocks for deterministic isolation
- Real **Web and Desktop E2E flows** through Playwright and WDIO/Appium verifying the full stack
- Necessary **Manual smoke validation** for platform integration areas outside driver automation reach
- Coverage gating ensures ongoing feature coverage and guards against regressions across all layers

---

## Child Pages for Details

- **14.1 Rust Tests, Raw-Coverage Suites & Coverage Gates**  
  Deep dive on tests/, coverage helpers, rust test scripts, and coverage monitoring.

- **14.2 Frontend Unit Tests & Mock Backends**  
  Vitest setup, patterns for React and store tests, mock API implementation, deterministic test design.

- **14.3 End-to-End Tests (WDIO/Appium + Playwright)**  
  Setup and use of the WebDriverIO harness with Appium, Playwright flows, Docker CI setup, example specs, test helpers.

---

Sources:  
[docs/TEST-COVERAGE-MATRIX.md:1-54](),  
[docs/RELEASE-MANUAL-SMOKE.md:1-60](),  
[app/test/e2e/specs/cron-jobs-flow.spec.ts:1-161](),  
[app/test/e2e/helpers/shared-flows.ts:102-140](),  
[scripts/mock-api-core.mjs:1-20](),  
[tests/json_rpc_e2e.rs:1-80]()

---

