<!-- source: DeepWiki mcp.deepwiki.com · repo e2e-inc/e2e · page 8 Repository Infrastructure · fetched 2026-11-19 -->

# Repository Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/examples-registry.yml](.github/workflows/examples-registry.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/site.yml](.github/workflows/site.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/icons/angular.svg](examples/icons/angular.svg)

</details>



The repository infrastructure governs the build, test, release, documentation, and validation pipelines for the `e2e` monorepo. It ensures contract consistency across published packages (`packages/`), internal testbed and benchmark suites (`apps/`), documentation (`docs/`), and community integrations.

For details, see the child pages:
- [CI/CD Workflows & Release](#8.1)
- [Documentation Site & Validation](#8.2)
- [Examples Registry & Starter Templates](#8.3)
- [Benchmark & Dogfood Apps](#8.4)
- [Migration Guides](#8.5)

```mermaid
graph TD
    Root["pnpm-workspace.yaml"] --> Pkg["packages/"]
    Root --> Apps["apps/"]
    Root --> Docs["docs/"]
    Root --> Ex["examples/"]

    Pkg --> Core["packages/e2e"]
    Pkg --> Web["packages/web"]
    Pkg --> Mobile["packages/mobile"]
    
    Apps --> Testbed["apps/testbed"]
    Apps --> WebBench["apps/web-benchmark"]
    Apps --> MobBench["apps/mobile-benchmark"]

    style Root fill:none
    style Pkg fill:none
    style Apps fill:none
    style Docs fill:none
    style Ex fill:none
```
*Figure 1: Monorepo Workspace Topology*

Sources: `[CONTRIBUTING.md:86-105]()`

---

## 8.1. CI/CD Workflows & Release

The continuous integration and release pipeline is orchestrated via GitHub Actions workflows defined in `.github/workflows/`. The main workflow (`release.yml`) handles automated versioning using Changesets, peer range enforcement, and npm Trusted Publishing via OIDC `[.github/workflows/release.yml:24-69]`. Nightly snapshots and site deployments are triggered automatically upon successful merge states `[.github/workflows/release.yml:115-181]`.

For details, see [CI/CD Workflows & Release](#8.1).

```mermaid
graph TD
    PushMain["Push to main"] --> ReleaseWorkflow[".github/workflows/release.yml"]
    ReleaseWorkflow --> PeerCheck["pnpm run check:peer-ranges"]
    PeerCheck --> ChangesetsAction["changesets/action"]
    ChangesetsAction --> VersionPackages["pnpm run version-packages"]
    ChangesetsAction --> PublishNpm["pnpm run release (OIDC)"]
    PublishNpm --> SiteDeploy[".github/workflows/site.yml"]

    style PushMain fill:none
    style ReleaseWorkflow fill:none
    style PeerCheck fill:none
    style ChangesetsAction fill:none
    style VersionPackages fill:none
    style PublishNpm fill:none
    style SiteDeploy fill:none
```
*Figure 2: CI/CD Release Execution Pipeline*

Sources: `[.github/workflows/release.yml:24-110]()`, `[.github/workflows/site.yml:1-25]()`

---

## 8.2. Documentation Site & Validation

Documentation resides in the `docs/` directory and is structured around user guides, SDK references, and conceptual walkthroughs. The documentation site navigation and metadata are driven by configuration schemas, while verification scripts ensure link integrity, logo validity, and example synchronization (`pnpm docs:check`) `[CONTRIBUTING.md:135-142]`. 

For details, see [Documentation Site & Validation](#8.2).

Sources: `[CONTRIBUTING.md:135-142]`, `[.github/workflows/site.yml:3-10]()`

---

## 8.3. Examples Registry & Starter Templates

The repository maintains a robust registry of starter templates under `examples/` covering frameworks such as Next.js, Vite, Astro, Angular, Expo, SwiftUI, Jetpack Compose, Kotlin Multiplatform, Flutter, and .NET MAUI `[README.md:46-50]`. These templates are validated against the core SDK using schema constraints defined in `examples/examples.schema.json` and verified via `scripts/check-examples.ts` `[.github/workflows/examples-registry.yml:10-20]`.

For details, see [Examples Registry & Starter Templates](#8.3).

Sources: `[CONTRIBUTING.md:34-37]()`, `[.github/workflows/examples-registry.yml:10-20]()`

---

## 8.4. Benchmark & Dogfood Apps

Performance tracking and regression testing are conducted using isolated dogfood applications located in `apps/`. These include `apps/testbed` for integration verification, `apps/web-benchmark`, and `apps/mobile-benchmark` for measuring agentic execution speeds `[CONTRIBUTING.md:96-98]`. Performance changes are evaluated against `main` using the `bench-ab` benchmarking tool `[CONTRIBUTING.md:144-152]`.

For details, see [Benchmark & Dogfood Apps](#8.4).

Sources: `[CONTRIBUTING.md:96-98]`, `[CONTRIBUTING.md:144-152]()`

---

## 8.5. Migration Guides

Migration infrastructure provides automated and semi-automated translation pathways for suites written in Playwright, Cypress, Selenium, Detox, Maestro, Appium, and TesterArmy. These migration skills are integrated into the CLI tooling and coding agent plugins to port test slices systematically `[CONTRIBUTING.md:101-102]`.

For details, see [Migration Guides](#8.5).

Sources: `[CONTRIBUTING.md:101-102]()`

---

