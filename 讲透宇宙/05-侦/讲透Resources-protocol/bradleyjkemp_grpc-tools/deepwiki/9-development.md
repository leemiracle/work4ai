<!-- source: DeepWiki mcp.deepwiki.com · repo bradleyjkemp/grpc-tools · page 9 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.goreleaser.yml](.goreleaser.yml)
- [grpc-proxy/http_handler_test.go](grpc-proxy/http_handler_test.go)
- [internal/versionflag/version.go](internal/versionflag/version.go)

</details>



This page covers the development workflow for the `grpc-tools` repository: the automated CI pipeline, how tests are structured and executed, and how versioned release binaries are produced. For detailed information on the test suite internals see [Testing](#9.1); for the full release configuration see [Building and Releasing](#9.2).

---

## CI Pipeline Overview

Continuous integration is handled by CircleCI, configured in [.circleci/config.yml:1-57](). The pipeline defines two workflows:

| Workflow | Trigger | Jobs |
|---|---|---|
| `build_and_test` | Every push to any branch | `check-dependencies`, `unit-tests`, `integration-tests` |
| `release` | Git tag matching `v[0-9]+(\.[0-9]+)*` | `release` |

All jobs run in the `circleci/golang:1.13` Docker image.

**CI Workflow Diagram**

```mermaid
flowchart TD
    push["Git Push / Tag"]

    push -->|"branch push"| wf1["build_and_test workflow"]
    push -->|"tag: v[0-9]+..."| wf2["release workflow"]

    subgraph build_and_test["build_and_test workflow"]
        dep["check-dependencies\ngo mod verify"]
        unit["unit-tests\ngo test -race -cover ./..."]
        integ["integration-tests\ngo test -tags=integration\n-coverpkg=..."]
    end

    subgraph release_wf["release workflow"]
        rel["release\ncurl goreleaser | bash"]
    end

    wf1 --> dep
    wf1 --> unit
    wf1 --> integ

    wf2 --> rel

    unit -->|"unit-coverage.out"| codecov1["Codecov\nflag: unit"]
    integ -->|"integration-coverage.out"| codecov2["Codecov\nflag: integration"]
```

Sources: [.circleci/config.yml:1-57]()

---

## Jobs

### `check-dependencies`

[.circleci/config.yml:5-12]()

Runs `go mod verify` and then checks that `git diff` produces no output, ensuring the committed `go.sum` and `go.mod` are consistent with the module graph. The job fails if any file is modified by the verify step.

### `unit-tests`

[.circleci/config.yml:14-22]()

Runs the full test suite across all packages with the race detector enabled:

```
go test -race -cover -coverprofile=unit-coverage.out ./...
```

The resulting coverage profile is uploaded to Codecov under the `unit` flag.

### `integration-tests`

[.circleci/config.yml:24-34]()

Requires a locally trusted TLS certificate. The job:
1. Installs `mkcert`'s root CA via `go run github.com/FiloSottile/mkcert -install`
2. Generates a certificate for `*.github.io` inside `integration_test/`
3. Runs tests with the `integration` build tag and full cross-package coverage instrumentation (`-coverpkg=github.com/bradleyjkemp/grpc-tools/...`)

Coverage is uploaded to Codecov under the `integration` flag. See [Testing](#9.1) for details on the integration test structure and snapshot testing approach.

### `release`

[.circleci/config.yml:36-41]()

Triggered only on version tags. Downloads and executes [goreleaser](https://goreleaser.com) directly from its install script. The goreleaser configuration in [.goreleaser.yml:1-47]() controls what binaries are built, for which platforms, and how they are published. See [Building and Releasing](#9.2) for full details.

---

## Version Embedding

The `internal/versionflag` package ([internal/versionflag/version.go:1-18]()) declares a package-level `version` string variable. During release builds, goreleaser injects the current tag value via `-ldflags`:

```
-X github.com/bradleyjkemp/grpc-tools/internal/versionflag.version={{.Version}}
```

The `init()` function in that package overrides `flag.Usage` to include the version in the usage output. Development builds leave `version` as the empty string.

**Version Injection Path**

```mermaid
flowchart LR
    tag["Git Tag\n(e.g. v1.2.3)"]
    goreleaser[".goreleaser.yml\nldflags block"]
    linker["Go linker\n-X flag"]
    versionvar["versionflag.version\n(package-level var)"]
    usage["flag.Usage\noutput at runtime"]

    tag --> goreleaser --> linker --> versionvar --> usage
```

Sources: [.goreleaser.yml:16-17](), [internal/versionflag/version.go:1-18]()

---

## Repository Layout for Development

The table below maps the major development artifacts to their locations:

| Artifact | Location |
|---|---|
| CI pipeline definition | [.circleci/config.yml]() |
| Release / build configuration | [.goreleaser.yml]() |
| Version string injection | `internal/versionflag/version.go` |
| Unit tests (all packages) | `**/*_test.go` (no build tag) |
| Integration tests | `integration_test/` (build tag `integration`) |

For the specifics of what the tests cover and how to run them locally, see [Testing](#9.1). For the exact set of binaries, target platforms, and archive formats produced by goreleaser, see [Building and Releasing](#9.2).

---

