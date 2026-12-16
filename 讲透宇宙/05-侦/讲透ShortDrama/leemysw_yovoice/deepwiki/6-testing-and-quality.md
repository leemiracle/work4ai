<!-- source: DeepWiki mcp.deepwiki.com · repo leemysw/yovoice · page 6 Testing and Quality · fetched 2026-11-12 -->

# Testing and Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/check.yml
- desktop/macos/README.md
- docs/development.md
- docs/development_zh.md

</details>



## Purpose and Scope

The testing and quality assurance strategy for `yovoice` encompasses automated Go unit and integration tests, Playwright browser-based UI validation, native platform checks, and automated GitHub Actions continuous integration (CI) workflows. This parent page provides a high-level overview of the test topology across the Go backend service, React frontend, and desktop shell environments.

For granular details on specific test suites and asset pipelines, refer to the child pages:
- [Browser Test Suite](#6.1)
- [Go Tests and CI Pipelines](#6.2)
- [Build and Asset Scripts](#6.3)

```mermaid
graph TD
    TestStrategy["Testing and Quality Strategy"] --> GoBackend["Go Unit & Integration Tests"]
    TestStrategy --> BrowserUI["Playwright Browser Tests"]
    TestStrategy --> CIPipelines["GitHub Actions CI Pipelines"]
    TestStrategy --> BuildScripts["Build & Asset Scripts"]

    GoBackend -->|Verified by| GoTestCmd["go test -race ./..."]
    BrowserUI -->|Executed via| PlaywrightCmd["playwright install chromium"]
    CIPipelines -->|Orchestrated in| CheckWorkflow[".github/workflows/check.yml"]
    BuildScripts -->|Maintained in| ScriptsDir["scripts/"]

    classDef default stroke:#000,fill:none;
```
Sources: [.github/workflows/check.yml:1-75](), [docs/development.md:60-77]()

---

## 6.1. Browser Test Suite

Frontend verification relies on Playwright to run end-to-end and integration specs against the React application bundle (`web/src/`). Developers execute browser tests locally or in CI pipelines using designated tooling commands [docs/development.md:61-63]().

For detailed information on the Playwright configuration, seeding helpers, project actions, and specific assertions per feature spec, see [Browser Test Suite](#6.1).

Sources: [docs/development.md:61-63]()

---

## 6.2. Go Tests and CI Pipelines

Go backend logic—including the workbench state, generation pipelines, and remote APIs—is validated using standard testing frameworks alongside race detection [docs/development.md:65-66](). Continuous integration is managed via GitHub Actions workflow definitions [.github/workflows/check.yml:1-35]().

```mermaid
graph TD
    Trigger["GitHub Actions trigger"] --> MatrixJob["Matrix Job: package"]
    MatrixJob --> RunWin["Runner: windows-latest"]
    MatrixJob --> RunMac["Runner: macos-15"]

    RunWin --> GoTest["go test -race ./..."]
    RunWin --> WebTest[".github/workflows/check.yml"]
    RunMac --> SwiftTest["swift test --package-path desktop/macos"]

    classDef default stroke:#000,fill:none;
```
Sources: [.github/workflows/check.yml:1-81](), [docs/development.md:65-66]()

For details on `internal/testkit`, store and remote test patterns, CI check and publish pipelines, and release notes extraction scripts, see [Go Tests and CI Pipelines](#6.2).

Sources: [.github/workflows/check.yml:1-164](), [docs/development.md:65-66]()

---

## 6.3. Build and Asset Scripts

Asset preparation, dependency compilation, and cross-platform packaging are driven by standalone scripts located under `scripts/` [docs/development.md:76-76](). These scripts handle tasks such as FFmpeg conversion compilation, CLI packaging, Kokoro model runtime preparation, and license verification.

For details on build scripts, model preparation routines, and packaging parameters, see [Build and Asset Scripts](#6.3).

Sources: [docs/development.md:76-76]()

---

