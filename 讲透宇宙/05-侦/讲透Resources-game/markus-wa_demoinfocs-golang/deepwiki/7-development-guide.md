<!-- source: DeepWiki mcp.deepwiki.com · repo markus-wa/demoinfocs-golang · page 7 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/protobuf.yml](.github/workflows/protobuf.yml)
- [.golangci.yml](.golangci.yml)
- [README.md](README.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/demoinfocs/examples_test.go](pkg/demoinfocs/examples_test.go)
- [pkg/demoinfocs/msg/generate.sh](pkg/demoinfocs/msg/generate.sh)

</details>



This section covers the internal development workflow for contributors to `demoinfocs-golang`. It describes how to set up a development environment, run tests, use code generation tooling, and work with the CI/CD pipeline.

For information about using the library as a consumer, see the [Getting Started](#2) guide. For the public API reference, see [API Reference](#4).

---

## Scope of This Section

| Sub-page | What It Covers |
|---|---|
| [Dependencies and Build System](#7.1) | Go module structure, direct dependencies, build scripts, dev environment setup |
| [Testing and Mocking](#7.2) | Unit tests, regression tests, the `fake` package, golden file testing |
| [CI/CD Pipeline](#7.3) | GitHub Actions workflows: CI build/lint/test and automated protobuf updates |
| [Debugging and Troubleshooting](#7.4) | `debugdemoinfocs` build tag, `debugServerClasses` flag, common errors |

---

## Development Workflow Overview

The following diagram maps the major contributor workflows to the scripts and tools that implement them.

**Developer Workflow to Tooling Map**

```mermaid
flowchart TD
  dev["Developer"]

  dev --> build["Build & Verify"]
  dev --> test["Testing"]
  dev --> codegen["Code Generation"]
  dev --> debug["Debugging"]
  dev --> hooks["Git Hooks"]

  build --> scripts_build["scripts/build.sh"]
  build --> scripts_lint["scripts/lint-changes.sh"]
  build --> golangci[".golangci.yml (golangci-lint v2.1.2)"]

  test --> unit["scripts/unit-tests.sh\n(go test -short ./...)"]
  test --> regression["scripts/regression-tests.sh\n(requires Git LFS + 7z)"]
  test --> coverage["scripts/coverage.sh"]
  test --> golden["test/default.golden\n(go test -run TestDemoInfoCs -update)"]

  codegen --> ifaces["scripts/generate-interfaces.sh\n(ifacemaker)"]
  codegen --> proto["go generate ./msg\n(protoc-gen-go)"]
  codegen --> check_ifaces["scripts/check-interfaces-generated.sh"]

  debug --> buildtag["go build -tags debugdemoinfocs"]
  debug --> ldflags["ldflags: debugServerClasses=YES"]
  debug --> debugfile["pkg/demoinfocs/debug_on.go"]

  hooks --> link_hooks["scripts/git-hooks/link-git-hooks.sh"]
  hooks --> precommit["pre-commit: build + unit tests + interface check"]
  hooks --> prepush["pre-push: regression tests"]
```

Sources: [README.md:226-315](), [.github/workflows/ci.yml:1-115]()

---

## Repository Layout for Contributors

```mermaid
graph TD
  root["Repository Root"]

  root --> pkg["pkg/demoinfocs/\n(main library code)"]
  root --> scripts["scripts/\n(dev tooling scripts)"]
  root --> test["test/\n(demo files + golden output)"]
  root --> examples["examples/\n(usage examples)"]
  root --> workflows[".github/workflows/\n(CI/CD definitions)"]
  root --> gomod["go.mod / go.sum\n(module definition)"]
  root --> golangci_conf[".golangci.yml\n(linter config)"]

  pkg --> msg["msg/\n(protobuf generated code)"]
  pkg --> msg_proto["msg/proto/\n(.proto source files)"]
  pkg --> msg_gen["msg/generate.sh\n(protoc invocation)"]
  pkg --> fake_pkg["fake/\n(mock types for testing)"]

  workflows --> ci_yml["ci.yml\n(build, lint, test, coverage)"]
  workflows --> proto_yml["protobuf.yml\n(auto protobuf update)"]
```

Sources: [README.md:226-315](), [.github/workflows/ci.yml:1-115](), [.github/workflows/protobuf.yml:1-78](), [pkg/demoinfocs/msg/generate.sh:1-37]()

---

## Quick Reference: Common Developer Commands

| Task | Command |
|---|---|
| Build all packages | `scripts/build.sh` |
| Run unit tests only | `scripts/unit-tests.sh` or `go test -short ./...` |
| Run full regression suite | `scripts/regression-tests.sh` |
| Run tests with race detector | `scripts/race-tests.sh` |
| Generate coverage report | `scripts/coverage.sh` |
| Regenerate interfaces | `scripts/generate-interfaces.sh` |
| Check interfaces are up to date | `scripts/check-interfaces-generated.sh` |
| Regenerate protobuf code | `go generate ./msg` (run from repo root; use CMD on Windows) |
| Install git hooks | `scripts/git-hooks/link-git-hooks.sh` |
| Update golden test file | `go test -run TestDemoInfoCs -update` |
| Debug parse run | `go run -tags debugdemoinfocs <file>` |

Sources: [README.md:226-315]()

---

## Prerequisites

| Requirement | Purpose |
|---|---|
| Go 1.24+ | Minimum required Go version |
| Git LFS | Downloading test demo files for regression tests |
| `7z` (`p7zip-full`) | Decompressing test demo archives |
| `ifacemaker` v1.2.1 | Generating Go interfaces from structs |
| `protoc` + `protoc-gen-go` | Regenerating protobuf Go code from `.proto` files |
| `golangci-lint` v2.1.2 | Running the linter suite |

Sources: [README.md:52-56](), [README.md:261-270](), [.github/workflows/ci.yml:30-43]()

---

## Code Generation

There are two distinct code generation workflows in this project:

### Interface Generation

Public interfaces such as `GameState` and `Parser` are generated from concrete struct types using `ifacemaker`. This ensures that interface documentation stays synchronized with the struct implementation. The script `scripts/generate-interfaces.sh` drives this. The CI pipeline enforces this via `scripts/check-interfaces-generated.sh`.

### Protobuf Generation

The `msg` package contains Go code generated from `.proto` files in `pkg/demoinfocs/msg/proto/`. The generation script is [pkg/demoinfocs/msg/generate.sh:1-37](), which invokes `protoc` with `protoc-gen-go` and maps each `.proto` file to the `github.com/markus-wa/demoinfocs-golang/v5/pkg/demoinfocs/msg` Go package.

To regenerate: run `go generate ./msg` from the repository root. On Windows, this must be run from CMD, not Bash.

Sources: [README.md:282-300](), [pkg/demoinfocs/msg/generate.sh:1-37]()

---

## Git Hooks

Installing git hooks via `scripts/git-hooks/link-git-hooks.sh` sets up the following automation:

| Hook | Actions |
|---|---|
| `pre-commit` | Check interfaces are generated, build the code, run unit tests |
| `pre-push` | Run the full regression test suite |

These are optional but recommended for contributors.

Sources: [README.md:302-315]()

---

## Linting

Linting is configured in [.golangci.yml:1-48](). The configuration enables a curated set of linters including `staticcheck`, `govet`, `revive`, `gocritic`, `gosec`, `gocyclo`, `gocognit`, and others. Generated files (`*.pb.go`, `parser_interface.go`) are excluded from linting.

Linting in CI is run via `scripts/lint-changes.sh` and uses Reviewdog to annotate pull request diffs.

Sources: [.golangci.yml:1-48](), [.github/workflows/ci.yml:51-53]()

---

## Versioning

The project uses [SemVer](http://semver.org/). The current module path is `github.com/markus-wa/demoinfocs-golang/v5` as declared in [go.mod:1](). Beta features may change in minor releases; they are marked as such in comments and release notes.

Sources: [README.md:187-191](), [go.mod:1]()

---

For detailed information on each topic, continue to the sub-pages:

- **[Dependencies and Build System →](#7.1)**
- **[Testing and Mocking →](#7.2)**
- **[CI/CD Pipeline →](#7.3)**
- **[Debugging and Troubleshooting →](#7.4)**

---

