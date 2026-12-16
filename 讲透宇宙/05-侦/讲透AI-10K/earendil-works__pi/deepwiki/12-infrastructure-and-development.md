<!-- source: DeepWiki mcp.deepwiki.com · repo earendil-works/pi · page 12 Infrastructure and Development · fetched 2026-11-19 -->

# Infrastructure and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-binaries.yml](.github/workflows/build-binaries.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/preview-packages.yml](.github/workflows/preview-packages.yml)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [package.json](package.json)
- [scripts/build-binaries.sh](scripts/build-binaries.sh)
- [scripts/check-pinned-deps.mjs](scripts/check-pinned-deps.mjs)
- [scripts/check-released-changelogs.mjs](scripts/check-released-changelogs.mjs)
- [scripts/check-released-changelogs.test.mjs](scripts/check-released-changelogs.test.mjs)
- [scripts/check-ts-relative-imports.mjs](scripts/check-ts-relative-imports.mjs)
- [scripts/create-source-archive.sh](scripts/create-source-archive.sh)
- [scripts/local-release.mjs](scripts/local-release.mjs)
- [scripts/preview-packages.mjs](scripts/preview-packages.mjs)
- [scripts/preview-packages.test.mjs](scripts/preview-packages.test.mjs)
- [scripts/publish-release-announcement.mjs](scripts/publish-release-announcement.mjs)
- [scripts/publish-release-announcement.test.mjs](scripts/publish-release-announcement.test.mjs)
- [scripts/publish.mjs](scripts/publish.mjs)
- [scripts/release-packages.mjs](scripts/release-packages.mjs)
- [scripts/release-packages.test.mjs](scripts/release-packages.test.mjs)
- [scripts/release.mjs](scripts/release.mjs)
- [scripts/sync-versions.js](scripts/sync-versions.js)
- [scripts/sync-versions.test.mjs](scripts/sync-versions.test.mjs)

</details>



## Purpose and scope

This page summarizes how the repository builds and checks its work, releases packages and binaries, and structures its contribution and testing workflows. It is a parent overview; implementation details belong in the linked child pages. The root package scripts define the main build, check, test, versioning, and publishing entry points.[package.json:13-58]()

Sources: `package.json`

---

## CI/CD and Binary Distribution

GitHub Actions coordinates pull-request and main-branch checks, package previews, and release builds. The CI workflow installs dependencies, builds the workspaces, runs checks, and splits tests into parallel jobs. Release automation separately produces platform-specific binary archives; local scripts support package publishing and release validation.[.github/workflows/ci.yml:1-19]()[.github/workflows/ci.yml:29-53]()[.github/workflows/ci.yml:64-119]()[.github/workflows/build-binaries.yml:1-17]()[scripts/build-binaries.sh:1-23]()[package.json:47-58]()

The binary build script uses Bun’s compile mode for six platform targets, then packages the results into archives. The release workflow stages source and binary assets, checks the expected archives, and generates a `SHA256SUMS` file.[scripts/build-binaries.sh:103-139]()[scripts/build-binaries.sh:164-188]()[.github/workflows/build-binaries.yml:52-76]()[.github/workflows/build-binaries.yml:91-121]()

### Binary artifact generation pipeline

```mermaid
flowchart TD
    "ReleaseTag" --> "build-binaries.yml"
    "build-binaries.yml" --> "create-source-archive.sh"
    "create-source-archive.sh" --> "build-binaries.sh"
    "build-binaries.sh" --> "bun-build-compile"
    "bun-build-compile" --> "platform-archives"
    "platform-archives" --> "SHA256SUMS"
    "SHA256SUMS" --> "release-assets"
```

Sources: `.github/workflows/build-binaries.yml:3-17`, `.github/workflows/build-binaries.yml:52-76`, `.github/workflows/build-binaries.yml:91-129`, `scripts/build-binaries.sh:103-139`, `scripts/build-binaries.sh:164-188`

For details, see [CI/CD and Binary Distribution](#12.1).

---

## Contribution Gate and Community Workflow

The repository’s contribution guidance is documented in `CONTRIBUTING.md` and `AGENTS.md`. The README notes that new issues and pull requests from new contributors are auto-closed by default and directs contributors to `CONTRIBUTING.md`; `AGENTS.md` sets development and code-quality rules.[README.md:11-11]()[README.md:98-100]()[AGENTS.md:1-30]()

The root `check` command combines formatting and linting with dependency, import, entry-graph, TypeScript, and browser-smoke checks. These checks provide a shared technical baseline; the child page covers the contribution gate and community workflow in detail.[package.json:20-28]()

Sources: `README.md:11-11`, `README.md:98-100`, `AGENTS.md:1-30`, `package.json:20-28`

For details, see [Contribution Gate and Community Workflow](#12.2).

---

## Testing Infrastructure

Testing is organized across workspace packages and repository scripts. The root `test` script runs script tests and then workspace tests where present; the GitHub Actions workflow runs dedicated `coding-agent`, `durable`, and `chord` suites, plus tests for the other workspaces.[package.json:40-42]()[.github/workflows/ci.yml:64-75]()[.github/workflows/ci.yml:104-119]()

CI also runs a separate MCP conformance job. The development guidance distinguishes checks from tests: `npm run check` does not run tests, and some package suites require built output.[.github/workflows/ci.yml:121-139]()[AGENTS.md:46-50]()

### System entity to code symbol mapping

```mermaid
flowchart TD
    "PullRequestAndMainCI" --> "ci.yml"
    "ci.yml" --> "npm-run-build"
    "ci.yml" --> "npm-run-check"
    "ci.yml" --> "coding-agent-test-job"
    "ci.yml" --> "durable-test-job"
    "ci.yml" --> "chord-test-job"
    "ci.yml" --> "other-test-job"
    "other-test-job" --> "npm-run-test-scripts"
    "MCPClientConformance" --> "ci.yml-mcp-conformance-job"
    "ci.yml-mcp-conformance-job" --> "npm-run-test-mcp-conformance"
    "npm-run-test-mcp-conformance" --> "packages/coding-agent/test/mcp-conformance/run.ts"
```

Sources: `.github/workflows/ci.yml:1-19`, `.github/workflows/ci.yml:64-119`, `.github/workflows/ci.yml:121-139`, `package.json:20-42`

For details, see [Testing Infrastructure](#12.3).

---

For further details, see the child pages:

- [CI/CD and Binary Distribution](#12.1)
- [Contribution Gate and Community Workflow](#12.2)
- [Testing Infrastructure](#12.3)

---

