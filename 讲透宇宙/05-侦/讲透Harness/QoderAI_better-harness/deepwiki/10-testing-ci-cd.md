<!-- source: DeepWiki mcp.deepwiki.com · repo QoderAI/better-harness · page 10 Testing & CI/CD · fetched 2026-11-13 -->

# Testing & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [docs/specs/2026-08-13-test-ci-diagnostics.md](docs/specs/2026-08-13-test-ci-diagnostics.md)
- [scripts/packaging/build-host-plugin.mjs](scripts/packaging/build-host-plugin.mjs)
- [test/README.md](test/README.md)
- [test/governance/ai-contribution-census.test.mjs](test/governance/ai-contribution-census.test.mjs)
- [test/plugins/host-plugin-artifact.test.mjs](test/plugins/host-plugin-artifact.test.mjs)
- [test/reporting/harness-report-render-cli.test.mjs](test/reporting/harness-report-render-cli.test.mjs)
- [test/reporting/task-loop-report.test.mjs](test/reporting/task-loop-report.test.mjs)

</details>



The **better-harness** project maintains a rigorous quality gate through an extensive test suite and a multi-platform CI/CD pipeline. The testing strategy focuses on cross-platform compatibility (Windows, macOS, Linux) and the integrity of the "Agent Work Loop" evidence chain.

### Overview of Quality Assurance

The codebase utilizes a Vitest-based test runner (migrated from `node:test`) to provide high-performance, concurrent validation across approximately 1,300 assertions [docs/specs/2026-08-13-test-ci-diagnostics.md:74-75](). The suite is organized by business capability (e.g., `sessions`, `reporting`, `governance`) to ensure that tests remain co-located with their primary owners [test/README.md:3-7]().

For details on test categories and fixture usage, see [Test Suite & Fixtures](#10.1).

#### Key Test Commands
Developers use the following commands to validate changes:
*   `npm test`: Executes the full Vitest suite locally [test/README.md:32-32]().
*   `npm run test:ci`: Runs the suite with CI-optimized presentation, including JUnit reporting and GitHub annotations [docs/specs/2026-08-13-test-ci-diagnostics.md:27-28]().
*   `npm run pack:verify`: Validates the integrity of the npm package and runtime-bundle boundaries [test/plugins/host-plugin-artifact.test.mjs:88-89]().

### CI/CD Workflow

The project uses GitHub Actions to enforce quality gates on every pull request and push to the `main` branch. The workflow is designed for high concurrency and fail-fast execution across a matrix of operating systems and Node.js versions.

#### The CI Pipeline (`ci.yml`)
The CI suite runs on `ubuntu-latest`, `macos-latest`, and `windows-latest` using Node.js versions `22.20.0` and `24.x` [.github/workflows/ci.yml:22-30](). It generates JUnit XML artifacts and uses GitHub job summaries to make failures directly actionable [docs/specs/2026-08-13-test-ci-diagnostics.md:20-26]().

**Workflow Logic Association:**
```mermaid
graph TD
    subgraph "CI Pipeline [ci.yml]"
        Trigger["PR / Push to Main"] --> Setup["actions/setup-node@v6"]
        Setup --> Install["npm ci"]
        Install --> Vitest["npm run test:ci"]
        Vitest --> JUnit["Upload JUnit Results"]
        JUnit --> PackVerify["npm run pack:verify"]
    end

    subgraph "Code Entities"
        Vitest -- "executes" --> VitestConfig["vitest.config.mjs"]
        PackVerify -- "executes" --> PackScript["scripts/packaging/build-host-plugin.mjs"]
        JUnit -- "reads" --> ResultsDir["test-results/vitest.junit.xml"]
    end
```
Sources: [.github/workflows/ci.yml:1-48](), [docs/specs/2026-08-13-test-ci-diagnostics.md:18-38]()

### Release Process

Releases are managed via a manual `workflow_dispatch` trigger in the `release.yml` workflow. This ensures that publishing to the npm registry only occurs after explicit maintainer approval and a successful full-pass of the test suite in a production-like environment [.github/workflows/release.yml:4-25]().

The project also includes an **AI Plugin Scanner CI** that validates the repository against AI-specific security and capability policies using `.plugin-scanner.toml` and the `hashgraph-online/ai-plugin-scanner-action`.

For details on the packaging pipeline and artifact generation, see [CI/CD & Release Process](#10.2).

### Contribution & Traceability

The project enforces a strict traceability chain. Every pull request must follow a template that requires documentation of acceptance scenarios, risk assessment, and AI involvement disclosure.

#### Contribution Gate Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        Issue["Bug/Feature Issue"]
        Spec["Spec/ADR (docs/specs/)"]
    end

    subgraph "Code Entity Space"
        Census["ai-contribution-census"]
        PRT[".github/pull_request_template.md"]
        Hooks["hooks/git-scripts/blast-radius/"]
    end

    Issue --> Spec
    Spec --> PRT
    PRT --> Census
    PRT --> Hooks
```
Sources: [test/governance/ai-contribution-census.test.mjs:127-153](), [docs/specs/2026-08-13-test-ci-diagnostics.md:3-6](), [scripts/packaging/build-host-plugin.mjs:35-42]()

### Automated Maintenance
The repository utilizes **Dependabot** to maintain security and currency of dependencies. It is configured to check for updates in both the `npm` ecosystem and `github-actions` on a weekly schedule [.github/workflows/ci.yml:34-37]().

Sources: [.github/workflows/ci.yml:33-38](), [.github/workflows/release.yml:16-22]()

---

