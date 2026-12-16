<!-- source: DeepWiki mcp.deepwiki.com · repo ningbainb/deepseek-harness-desktop · page 7 Testing & Quality Gates · fetched 2026-11-13 -->

# Testing & Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dsh/skills/dsh-web-ui-release/SKILL.md](.dsh/skills/dsh-web-ui-release/SKILL.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [apps/dsh-desktop/test/after-pack.test.mjs](apps/dsh-desktop/test/after-pack.test.mjs)
- [apps/dsh-desktop/test/automatic-repair-runner.test.mjs](apps/dsh-desktop/test/automatic-repair-runner.test.mjs)
- [apps/dsh-desktop/test/deep-links.test.mjs](apps/dsh-desktop/test/deep-links.test.mjs)
- [apps/dsh-desktop/test/desktop-ingress.test.mjs](apps/dsh-desktop/test/desktop-ingress.test.mjs)
- [apps/dsh-desktop/test/legacy-session-backend.test.mjs](apps/dsh-desktop/test/legacy-session-backend.test.mjs)
- [apps/dsh-desktop/test/managed-git-runtime-service.test.mjs](apps/dsh-desktop/test/managed-git-runtime-service.test.mjs)
- [apps/dsh-desktop/test/observability-diagnostics.test.mjs](apps/dsh-desktop/test/observability-diagnostics.test.mjs)
- [apps/dsh-desktop/test/repair-verifier.test.mjs](apps/dsh-desktop/test/repair-verifier.test.mjs)
- [apps/dsh-desktop/test/runtime-integration.test.mjs](apps/dsh-desktop/test/runtime-integration.test.mjs)
- [apps/dsh-desktop/test/runtime-provider.test.mjs](apps/dsh-desktop/test/runtime-provider.test.mjs)
- [scripts/release-assets.mjs](scripts/release-assets.mjs)
- [scripts/release-assets.test.mjs](scripts/release-assets.test.mjs)
- [scripts/release-notes.mjs](scripts/release-notes.mjs)
- [scripts/release-notes.test.mjs](scripts/release-notes.test.mjs)
- [scripts/runtime-deps-check.mjs](scripts/runtime-deps-check.mjs)
- [scripts/runtime-deps-check.test.mjs](scripts/runtime-deps-check.test.mjs)
- [scripts/verify-version.mjs](scripts/verify-version.mjs)

</details>



This page presents a high-level overview of the verification strategy implemented in the DeepSeek Harness Desktop repository. It outlines the testing approaches spanning from unit tests through full end-to-end (E2E) fixtures to repository-wide quality gate scripts. These layers work collaboratively to ensure maintainability, correctness, and release readiness of the project.

This page is a **parent** node and thus focuses on the big picture; detailed mechanics and configurations are available in the linked child pages:

- [Desktop E2E & Regression Harness](#7.1)
- [Repo-wide Verification Scripts](#7.2)

---

## 7.1 Testing Layers Overview

The verification framework applies multiple complementary testing layers, each targeting a different scope and fidelity level:

| Testing Layer                         | Purpose                                                                         | Example Artifacts / Scripts                                     | Coverage & Emphasis                            |
|-------------------------------------|---------------------------------------------------------------------------------|----------------------------------------------------------------|-----------------------------------------------|
| Unit and Integration Tests (Workspace-wide) | Validate small components and logic units isolated from runtime environment.     | `pnpm test` on all workspace packages except desktop (Ubuntu CI job), script tests (`pnpm test:scripts`) | Fast iteration; logic and syntax correctness |
| Desktop Runtime Integration Tests   | Confirm the Electron shell and its runtime interact correctly with expected lifecycle, IPC, and UI startup. | `apps/dsh-desktop/test/runtime-integration.test.mjs`          | Startup sequencing, IPC handlers, runtime props |
| End-to-End & Regression Harness     | Full instrumentation of desktop app via Playwright/Electron for UI flows, regression tracking, and smoke tests. | Scripts and fixtures under `apps/dsh-desktop/test` and `scripts/verify-*` | UI workflows, regression, cross-platform smoke runs |
| Quality Gates & Repository Checks   | Enforce repository-wide code consistency, architecture boundaries, dependency constraints, and documentation correctness. | `scripts/verify-version.mjs`, `scripts/runtime-deps-check.mjs`, GitHub Actions CI workflows | Monorepo integrity, version discipline, docs |

### Integration of Testing Layers

- Unit and integration tests catch logic errors early during development.
- Desktop runtime integration validates the orchestration of Electron app lifecycle with the DSH runtime controller.
- E2E harness scripts perform realistic user simulation with automated UI checks, ensuring features function holistically and regressions are detected early.
- Centralized GitHub Actions workflows run all tests, consistency checks, and build verifications on every PR and push event to `main` branch, preventing regressions.

```mermaid
flowchart LR
  NL["Natural Language Tester Intent"]
  UT["Unit & Integration Tests\n(pnpm test)"]
  RTI["Desktop Runtime Integration Tests\n(runtime-integration.test.mjs)"]
  E2E["E2E & Regression Harness\n(Playwright/Electron)"]
  GATE["Repo-wide Verification\nScripts & CI Gates"]

  NL --> UT
  NL --> RTI
  NL --> E2E
  UT --> GATE
  RTI --> GATE
  E2E --> GATE
  GATE -->|Block PR merge| MainBranch["main branch"]
```

**Figure:** Hierarchy of testing scope from natural language intent to actual tests and integration into CI gates

Sources:  
`apps/dsh-desktop/test/runtime-integration.test.mjs:1-164`  
`.github/workflows/ci.yml:1-124`  
`scripts/verify-version.mjs` (implied by CI step)  

---

## 7.2 Unit and Integration Tests

Workspace-wide unit tests form the foundational verification layer. They target all packages except the desktop runtime in the main Ubuntu CI job as a speedy correctness gate. These tests use `pnpm test` commands excluding the desktop app itself due to its native dependencies requiring specialized treatment.

Integration tests focus on verifying coordinated behavior of core modules, such as profile preparation and runtime controller lifecycle orchestration. For example, `runtime-integration.test.mjs` covers scenarios like concurrent startup input preparation, credential error handling, and IPC message routing. It directly exercises functions like `prepareDesktopRuntimeInputs()` and `DshRuntimeController` lifecycle methods to assert expected behavior [apps/dsh-desktop/test/runtime-integration.test.mjs:92-150](). 

Additional integration tests include runtime provider verification, repair verifier logic, and managed Git runtime service tests that cover mechanisms such as runtime start/stop/restart status propagation and optional capability support [apps/dsh-desktop/test/runtime-provider.test.mjs:1-178](), [apps/dsh-desktop/test/repair-verifier.test.mjs:1-156]().

---

## 7.3 Desktop E2E & Regression Harness

The desktop app employs a comprehensive E2E testing harness based on Playwright and Electron, enabling full interaction with window surfaces and runtime under test conditions. This harness scripts realistic user flows, synchronization between runtime and UI readiness, and regression lifecycle process management including automatic repair attempts.

Fixture setups include:

- Serialized startup surface loader and controlled shutdown lifecycles to simulate typical user app sessions.
- Triggering runtime onboardings and update shutdown scenarios via command line flag simulation.
- Telemetry capture integration and event observation during runtime transport startup [apps/dsh-desktop/test/runtime-integration.test.mjs:10-164]().

Smoke test runs of packaged releases ensure platform-specific artifacts maintain baseline functionality after packaging. The harness also manages test isolation via profile setup and environment boundaries.

Details on this harness implementation and lifecycle are documented in the child page: [Desktop E2E & Regression Harness](#7.1).

---

## 7.4 Repo-wide Verification Scripts and CI Quality Gates

Beyond runtime and UI testing, the codebase enforces stringent repository-wide verification:

- Synchronous checks evaluating coupling, import boundaries, and runtime dependency footprints (`scripts/runtime-deps-check.mjs`).
- Version floor enforcement ensuring package versions globally comply with release semantics (`scripts/verify-version.mjs`).
- Code and asset consistency verifications for gallery bundles and skin centers maintaining strict source-to-asset fidelity (`pnpm gallery:check`, `pnpm skin-center:check`).
- Documentation consistency checks validating adherence to markdown and i18n requirements (`pnpm docs:check`).

All these scripts are orchestrated within robust GitHub Actions workflows defined in `.github/workflows/ci.yml` for PR and push events, offering early feedback and gating merges on quality regressions [`.github/workflows/ci.yml:3-124`](). 

Key CI steps:

- Linting workflows.
- Locked dependency installs with `pnpm install --frozen-lockfile --ignore-scripts`.
- Type checking over the entire codebase.
- Testing layers execution excluding runtime-dependent desktop package on Linux CI but covered on Windows.
- Runtime dependency and aggregate package checks for holistic correctness.
- Emoji-free commit and file content validations enforcing a repository-wide standard.
- Documentation and website content checks.

Release workflows (`.github/workflows/release.yml`) extend the quality gates by additional post-tag verification steps, uniform version bumps enforcement, release notes generation, and artifact publishing automation. This ensures that only fully tested, vetted, and version-consistent packages reach npm and GitHub Releases [`.github/workflows/release.yml:10-119`](). 

---

## 7.5 Release Notes Generation and Release Discipline

A specialized script generates the markdown release notes automatically from git history using conventional commit parsing. It aggregates commit subjects grouped into: new features, fixes, and other changes with linked GitHub issues. The release notes are then attached to GitHub Releases to provide transparent changelogs to users [scripts/release-notes.mjs:1-169]().

Maintainers must adhere to strict discipline enforced by CI and release pipelines:

- All tests and gates must pass locally before tagging a release.
- Version numbers for every package must be synchronized with the release tag.
- No emojis are allowed in commit messages or tags to maintain terminal and tooling compatibility.
- Changes affecting skin bundles or aggregate manifests require regenerating related assets prior to commit.
- Patch or hotfix releases must follow this release process and cannot reuse old version tags.
- Release workflows are idempotent with failure recovery handled by version deprecation or next patch increments.

The standard operating procedure is documented as a skill for the dsh-web-ui monorepo releasing process in `.dsh/skills/dsh-web-ui-release/SKILL.md` which outlines commands, verification steps, and failure remediation [`.dsh/skills/dsh-web-ui-release/SKILL.md:1-128`]().

---

## Summary Diagram: Verification Strategy Spaces

```mermaid
graph TB
  subgraph "Natural Language Space"
    UserInput["Developer/Tester Intent"]
    PR["Pull Request"]
    ReleaseDemand["Release Request"]
  end

  subgraph "Test & Quality Gate Layer"
    UnitTests["Unit & Integration Tests\n(pnpm test, script tests)"]
    RuntimeIntegration["Desktop Runtime Integration Tests\n(runtime-integration.test.mjs)"]
    E2EHarness["E2E & Regression Tests\nPlaywright/Electron"]
    RepoChecks["Repo-wide Verification Scripts\nCI Workflow (.github/workflows/ci.yml)"]
    ReleasePipeline["Release Pipeline\nRelease.yml + release-notes.mjs"]
  end

  subgraph "Code Entity Space"
    RuntimeController["DshRuntimeController (src/runtime-controller.mjs)"]
    ProfileManager["prepareDesktopRuntimeInputs (src/electron-app.mjs)"]
    RepairVerifier["RepairVerifier (src/repair-verifier.mjs)"]
    RuntimeProvider["DshRuntimeProvider (src/runtime-provider.mjs)"]
    CIWorkflow["GitHub Actions CI config (.github/workflows/ci.yml)"]
    ReleaseNotesScript["release-notes.mjs"]
  end

  UserInput --> PR
  PR --> UnitTests
  PR --> RuntimeIntegration
  PR --> E2EHarness
  UnitTests --> RepoChecks
  RuntimeIntegration --> RepoChecks
  E2EHarness --> RepoChecks
  PR --> RepoChecks
  ReleaseDemand --> ReleasePipeline
  ReleasePipeline --> RepoChecks

  UnitTests --- RuntimeController
  UnitTests --- ProfileManager
  RuntimeIntegration --- RuntimeController
  RuntimeIntegration --- ProfileManager
  E2EHarness --- RuntimeController
  E2EHarness --- RuntimeProvider
  E2EHarness --- RepairVerifier
  RepoChecks --- CIWorkflow
  ReleasePipeline --- ReleaseNotesScript
```

---

For detailed information on the E2E harness including Playwright test scripts, fixtures, regression lifecycle, and smoke test packaging verification, see the child page:

- [Desktop E2E & Regression Harness](#7.1)

For a comprehensive overview of repo-wide verification scripts, coupling and boundary audits, runtime dependency checks, and documentation consistency enforcement mechanisms integrated into GitHub Actions workflows, see the child page:

- [Repo-wide Verification Scripts](#7.2)

---

# References and Sources

- `apps/dsh-desktop/test/runtime-integration.test.mjs:1-164`  
- `.github/workflows/ci.yml:1-124`  
- `.github/workflows/release.yml:10-119`  
- `.dsh/skills/dsh-web-ui-release/SKILL.md:1-128`  
- `apps/dsh-desktop/test/runtime-provider.test.mjs:1-178`  
- `apps/dsh-desktop/test/repair-verifier.test.mjs:1-156`  
- `scripts/release-notes.mjs:1-170`

---

