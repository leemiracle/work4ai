<!-- source: DeepWiki mcp.deepwiki.com · repo charmbracelet/crush · page 8 Development · fetched 2026-11-13 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [Taskfile.yaml](Taskfile.yaml)
- [internal/ui/AGENTS.md](internal/ui/AGENTS.md)
- [main.go](main.go)

</details>



This page serves as a high-level reference section for contributors covering how to build, test, release, and contribute to the `crush` codebase [AGENTS.md:1-10](). It outlines core developer workflows, build automation scripts, testing frameworks, and release pipelines. Detailed technical specifications for each sub-topic are delegated to dedicated child pages.

Sources: [Taskfile.yaml:1-202](), [AGENTS.md:1-134]()

---

## Prerequisites and Environment Setup

Local development relies on the Go toolchain and `Task` runner [Taskfile.yaml:1-3](). All build and test tasks enforce pure-Go builds and specific garbage collection configurations via environment variables set in `Taskfile.yaml` [Taskfile.yaml:11-13]():

```yaml
CGO_ENABLED: 0
GOEXPERIMENT: greenteagc
```

For complete details on toolchain versions, local task execution, profile targets, and flags, see [Build System](#8.1).

Sources: [Taskfile.yaml:11-13](), [Taskfile.yaml:21-21]()

---

## Task Execution and Build Flow

The `Taskfile.yaml` acts as the single source of truth for developer commands, coordinating tasks like compilation, linting, code generation, and profiling via `main.go` [Taskfile.yaml:1-202](), [main.go:15-26]().

**Development Task Execution Flow**

```mermaid
flowchart TD
    SubCode["Taskfile.yaml"]
    MainGo["main.go"]
    TaskBuild["Taskfile:build"]
    TaskTest["Taskfile:test"]
    TaskLint["Taskfile:lint"]
    TaskSchema["Taskfile:schema"]
    
    SubCode --> TaskBuild
    SubCode --> TaskTest
    SubCode --> TaskLint
    SubCode --> TaskSchema
    MainGo --> TaskBuild
```
Sources: [Taskfile.yaml:15-181](), [main.go:15-26]()

For advanced build configurations, schema generation tasks (`task schema`), hyper provider embedding (`task hyper`), and local profiling via `main.go` (`task dev`), refer to [Build System](#8.1).

Sources: [Taskfile.yaml:145-159](), [main.go:16-23]()

---

## Sub-Topics and Child Pages

### Build System
The build system is managed entirely via `Taskfile.yaml` and standard Go build directives [Taskfile.yaml:1-202](). It supports targets for linting (`task lint`), building (`task build`), running (`task run`), testing (`task test`), code formatting (`task fmt`), profiling (`task dev`), and code generation (`task schema`, `task hyper`, `task sqlc`) [Taskfile.yaml:15-202](). Version strings are dynamically injected via `-ldflags` using `git describe` [Taskfile.yaml:6-7]().

For detailed information on task definitions, `GOEXPERIMENT` flags, `CGO_ENABLED=0` constraints, and Nix flake integration, see [Build System](#8.1).

Sources: [Taskfile.yaml:1-202]()

---

### Release Process
Releases are orchestrated automatically using `goreleaser` driven by GitHub Actions when semver tags (`v*.*.*`) are pushed. The pipeline builds binaries across a multi-architecture matrix, generates SBOMs, applies `cosign` signatures and entitlements, and publishes packages to package managers.

For details on the goreleaser configuration, signing keys, and publication workflow, see [Release Process](#8.2).

Sources: [.goreleaser.yml:1-350](), [.github/workflows/release.yml:1-33]()

---

### CI/CD Workflows
GitHub Actions workflows validate pull requests and maintain repository health. The CI suite includes build matrices across operating systems, automated security scans, schema updates, snapshot builds, nightly releases, and automated labelers.

For a complete breakdown of all workflow definitions and triggers, see [CI/CD Workflows](#8.3).

Sources: [.github/workflows/release.yml:1-33]()

---

### Contributing
Contributions to `crush` require adherence to specific contribution standards [AGENTS.md:1-134](). Contributors must sign the project CLA via comment-based signing tracked in `.github/cla-signatures.json`. Code formatting strictly requires `gofumpt` and linting via `golangci-lint` [Taskfile.yaml:23-28](), [Taskfile.yaml:94-98](). Contributors should also follow the architectural patterns outlined in `AGENTS.md` [AGENTS.md:1-134]().

For guidelines on issue/PR labeling, code style rules, and local test execution, see [Contributing](#8.4).

Sources: [AGENTS.md:1-134](), [Taskfile.yaml:23-28](), [Taskfile.yaml:94-98]()

---

### Testing Infrastructure
Testing patterns within `crush` include golden/testdata fixtures, application and backend test helpers, `agenttest` coordinator fakes, server end-to-end and multi-client tests, benchmarks, and race-detector enabled runs [Taskfile.yaml:82-93](). VCR cassettes in `internal/agent/testdata` can be re-recorded using `task test:record` [Taskfile.yaml:87-93]().

For comprehensive documentation on test helpers and benchmarking targets, see [Testing Infrastructure](#8.5).

Sources: [Taskfile.yaml:82-93]()

---

### Configuration Schema
The JSON schema for `crush.json` is generated directly from the Go `config.Config` struct structure via `crush schema` (invoked through `task schema`) [Taskfile.yaml:145-152](). This ensures editor validation and autocomplete stay synchronized with code changes.

For details on schema generation, the `schema-update` workflow, and `schema.json` artifacts, see [Configuration Schema](#8.6).

Sources: [Taskfile.yaml:145-152]()

---

## Release and CI Pipeline Overview

The following diagram illustrates the relationship between GitHub Actions workflows and release deployment targets defined in configuration.

**Release Pipeline and CI Flow**

```mermaid
flowchart LR
    GitTag["GitTag:v*.*.*"]
    Workflow["ReleaseWorkflow"]
    Goreleaser["GoreleaserConfig"]
    Artifacts["BinariesAndSBOMs"]
    Managers["PackageManagers"]

    GitTag --> Workflow
    Workflow --> Goreleaser
    Goreleaser --> Artifacts
    Artifacts --> Managers
```
Sources: [.github/workflows/release.yml:1-33](), [.goreleaser.yml:1-350]()

---

## License

Crush is distributed under the **Functional Source License, Version 1.1, MIT Future License (`FSL-1.1-MIT`)**.

Sources: [LICENSE.md:1-134](), [.goreleaser.yml:13-13]()

---

