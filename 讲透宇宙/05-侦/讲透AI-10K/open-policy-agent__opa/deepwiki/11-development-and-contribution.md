<!-- source: DeepWiki mcp.deepwiki.com · repo open-policy-agent/opa · page 11 Development and Contribution · fetched 2026-11-19 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/benchmarks.yaml](.github/workflows/benchmarks.yaml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/link-checker.yaml](.github/workflows/link-checker.yaml)
- [.github/workflows/nightly.yaml](.github/workflows/nightly.yaml)
- [.github/workflows/post-merge.yaml](.github/workflows/post-merge.yaml)
- [.github/workflows/post-tag.yaml](.github/workflows/post-tag.yaml)
- [.github/workflows/pull-request.yaml](.github/workflows/pull-request.yaml)
- [.github/workflows/release-vulnerability-check.yaml](.github/workflows/release-vulnerability-check.yaml)
- [.github/workflows/scorecards.yml](.github/workflows/scorecards.yml)
- [.go-version](.go-version)
- [COMMUNITY_GUIDELINES.md](COMMUNITY_GUIDELINES.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [build/gen-windows-versioninfo.sh](build/gen-windows-versioninfo.sh)
- [docs/devel/DEVELOPMENT.md](docs/devel/DEVELOPMENT.md)
- [internal/prometheus/prometheus_go1.17.go](internal/prometheus/prometheus_go1.17.go)
- [internal/prometheus/prometheus_test.go](internal/prometheus/prometheus_test.go)
- [logo/logo.ico](logo/logo.ico)
- [main_windows.go](main_windows.go)
- [test/cases/cases.go](test/cases/cases.go)

</details>



This page provides an overview of the OPA development workflow: how to build from source, the CI/CD automation, code quality tooling, the release process, and the contribution model. Detailed documentation for each area is in the child pages:

- Build system targets and cross-compilation: see [Build System](#11.1)
- Unit, integration, and end-to-end tests: see [Testing Framework](#11.2)
- GitHub Actions pipeline details: see [CI/CD Pipeline](#11.3)
- Linting, SAST, and security scanning: see [Code Quality and Security](#11.4)
- Step-by-step release checklist: see [Release Process](#11.5)
- Commit messages, PR templates, adding built-ins: see [Contributing Guidelines](#11.6)

---

## Development Environment

OPA is a Go project. The required Go version is recorded in `.go-version` and read automatically by all CI jobs. As of the current version, the project uses Go 1.26.2.

Building the WASM components requires Docker (used to run the WASM builder image). Most targets detect Docker availability and skip WASM steps if Docker is not running.

**Key environment variables:**

| Variable | Default | Purpose |
|---|---|---|
| `CGO_ENABLED` | `1` | Required for WASM-enabled builds and race detection |
| `WASM_ENABLED` | `1` | Adds `-tags=opa_wasm` to Go build/test |
| `GOFLAGS` | `-buildmode=exe` | Forces executable output mode |
| `DOCKER_RUNNING` | auto-detected | Skips Docker-dependent targets when `0` |

Sources: [.go-version:1-1](), [.github/workflows/nightly.yaml:24-24]()

---

## Build System

The `Makefile` is the single entry point for all build, test, and release operations. It coordinates the generation of WASM binaries and Go code.

**Primary development targets:**

| Target | Description |
|---|---|
| `build` | Compiles the OPA binary for the host platform |
| `generate` | Runs `wasm-lib-build` and `go generate` to sync artifacts |
| `test` | Runs the full Go test suite including WASM-tagged tests |
| `image` | Builds the OPA Docker image |
| `wasm-lib-build` | Builds the WASM runtime library using the WASM builder |

Sources: [.github/workflows/pull-request.yaml:109-109](), [.github/workflows/post-merge.yaml:25-25](), [.github/workflows/post-tag.yaml:25-25]()

---

## CI/CD Pipeline

OPA uses GitHub Actions exclusively. The system is designed to be modular and parallelized.

| Workflow File | Trigger | Primary Purpose |
|---|---|---|
| `.github/workflows/pull-request.yaml` | `pull_request`, `merge_group` | Validate all PR changes with parallel jobs |
| `.github/workflows/post-merge.yaml` | Push to `main` | Build/deploy edge release and update generated code |
| `.github/workflows/post-tag.yaml` | Push any tag | Build and publish versioned release artifacts |
| `.github/workflows/nightly.yaml` | Schedule (Sun–Thu) | Race detector, fuzzer, perf, and vulnerability scans |
| `.github/workflows/benchmarks.yaml` | Push to `main`, manual | Track performance benchmarks over time |
| `.github/workflows/codeql-analysis.yml` | Push to `main`/`release-*` | Static security analysis for multiple languages |
| `.github/workflows/scorecards.yml` | Weekly, push to `main` | OpenSSF supply-chain security analysis |
| `.github/workflows/release-vulnerability-check.yaml` | Schedule (Sun–Thu) | Scan the latest stable release for new vulnerabilities |

**Workflow Event Routing:**

```mermaid
graph TD
    PR["Pull Request Event"] --> PR_WF[".github/workflows/pull-request.yaml"]
    PUSH_MAIN["Push to main"] --> PM_WF[".github/workflows/post-merge.yaml"]
    PUSH_MAIN --> BENCH_WF[".github/workflows/benchmarks.yaml"]
    PUSH_TAG["Push Tag (v*)"] --> PT_WF[".github/workflows/post-tag.yaml"]
    CRON["Scheduled (Nightly)"] --> NIGHT_WF[".github/workflows/nightly.yaml"]
    CRON --> VULN_WF[".github/workflows/release-vulnerability-check.yaml"]

    PM_WF --> EDGE_REL["Edge Release (Docker/S3)"]
    PT_WF --> STABLE_REL["Stable Release (GitHub/Docker)"]
```

Sources: [.github/workflows/pull-request.yaml:1-3](), [.github/workflows/post-merge.yaml:1-6](), [.github/workflows/post-tag.yaml:6-9](), [.github/workflows/nightly.yaml:2-5](), [.github/workflows/release-vulnerability-check.yaml:2-5]()

---

### PR Check: Rego-Driven Job Selection

The `pull-request.yaml` workflow uses a specialized `check-changes` job to optimize CI runtime. It uses `opa eval` with a Rego policy `build/policy/pr-check/pr_check.rego` to determine which test suites need to run based on the files modified in the PR.

**PR Job Selection Logic:**

```mermaid
graph TD
    GIT_DIFF["git diff / GitHub API"] --> OPA_EVAL["opa eval --data build/policy/pr-check/pr_check.rego"]
    OPA_EVAL --> OUTPUTS["Outputs: go, wasm, docs, rego, yaml"]
    
    OUTPUTS -- "go=true" --> GO_JOBS["Go Build, Test, Lint, Race Detector"]
    OUTPUTS -- "wasm=true" --> WASM_JOBS["WASM Runtime Build & Test"]
    OUTPUTS -- "docs=true" --> DOCS_JOBS["Docs Build & Link Check"]
    OUTPUTS -- "rego=true" --> REGO_JOBS["Rego Check PR"]
```

Sources: [.github/workflows/pull-request.yaml:70-86](), [.github/workflows/pull-request.yaml:101-101](), [.github/workflows/pull-request.yaml:123-123]()

---

## Code Quality and Security

OPA employs a multi-layered security and quality strategy:

| Tool | Purpose | Frequency |
|---|---|---|
| `golangci-lint` | Go linting and style checks | Every PR |
| `CodeQL` | Static analysis for `cpp`, `go`, `javascript`, `python` | Every Push |
| `govulncheck` | Scan for known Go vulnerabilities | Nightly & Release |
| `Trivy` | Vulnerability scanning for images and repo | Nightly |
| `Scorecard` | Supply-chain security (OSSF) | Weekly |
| `zizmor` | GitHub Actions workflow security linting | Internal |

Sources: [.github/workflows/codeql-analysis.yml:33-33](), [.github/workflows/nightly.yaml:114-115](), [.github/workflows/scorecards.yml:35-39](), [.github/workflows/release-vulnerability-check.yaml:50-51]()

---

## Release Process

The release process is semi-automated, triggered by git tags.

1. **Tagging**: A maintainer pushes a tag (e.g., `v1.2.3`).
2. **Build**: `post-tag.yaml` triggers, building binaries for Linux, Windows, and Darwin (amd64 and arm64).
3. **Artifacts**: Binaries are uploaded to GitHub Releases and Docker images are pushed to Docker Hub.
4. **Verification**: The `release-vulnerability-check.yaml` workflow monitors the release for new CVEs post-deployment.

**Release Automation Entities:**

```mermaid
graph LR
    subgraph "Automation Scripts"
        G_REL["build/github-release.sh"]
        C_WASM["build/commit-wasm-bins.sh"]
        C_DOCS["build/commit-cli-docs.sh"]
    end

    TAG["Git Tag"] --> PT_WF[".github/workflows/post-tag.yaml"]
    PT_WF --> G_REL
    G_REL --> GH_ASSETS["GitHub Release Assets"]
    
    PM_WF[".github/workflows/post-merge.yaml"] --> C_WASM
    PM_WF --> C_DOCS
```

Sources: [.github/workflows/post-tag.yaml:146-150](), [.github/workflows/post-merge.yaml:43-43](), [.github/workflows/post-merge.yaml:64-64]()

---

## Contributing Guidelines

Contributions are managed through GitHub Pull Requests. Key requirements include:
- **DCO/Sign-off**: Commits must be signed.
- **Dependency Updates**: Managed via Dependabot for `gomod`, `npm`, and `github-actions`.
- **Documentation**: Changes to CLI commands require updating documentation, which is automated via `docs-generate-cli-docs`.

Sources: [.github/dependabot.yml:1-39](), [.github/workflows/post-merge.yaml:25-25]()

---

