<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/Fabric · page 9 Build and Development Environment · fetched 2026-11-19 -->

# Build and Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [.vscode/settings.json](.vscode/settings.json)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/plugins/ai/anthropic/anthropic.go](internal/plugins/ai/anthropic/anthropic.go)
- [internal/plugins/ai/anthropic/anthropic_sampling_test.go](internal/plugins/ai/anthropic/anthropic_sampling_test.go)
- [internal/plugins/ai/anthropic/anthropic_stream_test.go](internal/plugins/ai/anthropic/anthropic_stream_test.go)
- [internal/plugins/ai/anthropic/anthropic_test.go](internal/plugins/ai/anthropic/anthropic_test.go)
- [nix/pkgs/fabric/default.nix](nix/pkgs/fabric/default.nix)
- [nix/shell.nix](nix/shell.nix)
- [nix/treefmt.nix](nix/treefmt.nix)

</details>



This page covers the tooling, configuration, and automation used to build, test, format, and package the Fabric binary. It describes how the components fit together at a system level and links to child pages for deeper coverage of each subsystem.

For information about the release version numbering scheme, see [Automated Version Management and Release System](#8). For contributing patterns or AI vendor plugins, see [Contributing and Extending Fabric](#10).

---

## Overview

Fabric uses a combination of Go modules, Nix, and treefmt to manage dependencies, reproducible builds, and code formatting [flake.nix:1-107](), [nix/treefmt.nix:1-25](). These tools serve distinct roles across the codebase:

| Tool | Role | Primary File | Key Outputs |
|---|---|---|---|
| Go modules | Dependency management, compilation | `go.mod` | Vendored dependencies, build cache |
| Nix flake | Reproducible dev shell, package build, formatting | [flake.nix:1-107]() | `packages.fabric`, `packages.fabric-slim`, `devShells.default` |
| gomod2nix | Bridges Go modules into Nix builds | [flake.nix:13-16]() | Nix-compatible dependency hashes |
| treefmt | Unified code formatter (Go + Nix) | [nix/treefmt.nix:1-25]() | Formatted source via `nix fmt` |

The build system is designed for reproducibility via Nix and cross-platform compatibility [flake.nix:1-107]().

### Build Pipeline Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Dev["DeveloperWorkflow"]
        Packaging["BinaryPackaging"]
    end
    subgraph "CodeEntitySpace"
        FLAKE["flake.nix"]
        SHELL["nix/shell.nix"]
        PKGDEF["nix/pkgs/fabric/default.nix"]
        FMT["nix/treefmt.nix"]
    end
    Dev --> FLAKE
    Dev --> SHELL
    Dev --> FMT
    Packaging --> PKGDEF
```
Sources: [flake.nix:1-107](), [nix/pkgs/fabric/default.nix:9-15](), [nix/treefmt.nix:1-25]()

---

## 9.1. Nix Flake Configuration

The `flake.nix` at the root of the repository exposes outputs for all supported systems via `forAllSystems` [flake.nix:29-31](). It defines a "slim" package containing only the binary and a "default" package that includes runtime dependencies like `yt-dlp` [flake.nix:81-97](). The `flake.lock` file ensures that all Nix inputs are pinned to specific versions for reproducible builds [flake.lock:1-119]().

### Flake Outputs Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ReproducibleBuilds["ReproducibleBuilds"]
        EnvironmentSetup["EnvironmentSetup"]
    end
    subgraph "CodeEntitySpace"
        FN["flake.nix"]
        SHELL["nix/shell.nix"]
        SLIM["nix/pkgs/fabric/default.nix"]
        GOMOD["gomod2nix.toml"]
    end
    ReproducibleBuilds --> FN
    ReproducibleBuilds --> SLIM
    ReproducibleBuilds --> GOMOD
    EnvironmentSetup --> SHELL
```
Sources: [flake.nix:29-105](), [nix/shell.nix:9-24](), [nix/pkgs/fabric/default.nix:9-35]()

For details on flake outputs, `gomod2nix`, and shell configurations, see [Nix Flake Configuration](#9.1).

---

## 9.2. GoReleaser and Distribution

GoReleaser automates cross-platform compilation, packaging, and publishing of binaries and container images. It injects version metadata via `ldflags` and generates archives for multiple operating systems and architectures. The `ldflags` are configured in `nix/pkgs/fabric/default.nix` to include `-s` and `-w` for smaller binaries [nix/pkgs/fabric/default.nix:18-21]().

For details on the GoReleaser configuration, cross-compilation matrix, and distribution channels, see [GoReleaser and Distribution](#9.2).

Sources: [nix/pkgs/fabric/default.nix:18-21]()

---

## 9.3. Dependency Management

The project declares Go module dependencies managed via standard Go tooling, specified in `go.mod`. The Nix build consumes a parallel dependency snapshot defined in `gomod2nix.toml` referenced by `nix/pkgs/fabric/default.nix` [nix/pkgs/fabric/default.nix:14](). The `gomod2nix` tool is used to generate this snapshot from the Go modules [flake.nix:13-16]().

Dependency update workflows are streamlined via helper scripts in the development shell, such as `update-mod` which automates `go get`, `go mod tidy`, and `gomod2nix generate` [nix/shell.nix:19-23]().

For details on managing dependencies, updating Go versions, and synchronizing `gomod2nix.toml`, see [Dependency Management](#9.3).

Sources: [nix/shell.nix:19-23](), [nix/pkgs/fabric/default.nix:14](), [flake.nix:13-16]()

---

## 9.4. Development Environment Setup

Setting up a local development environment is streamlined via Nix shells, direnv integration, and standard Go toolchains [nix/shell.nix:9-24](), [.envrc:1-2](). The `nix/shell.nix` defines the development environment, including `goVersion`, `pkgs.gopls`, `pkgs.gotools`, and `pkgs.goimports-reviser` [nix/shell.nix:11-15](). A `shellHook` is used to set `GOTOOLCHAIN=local` to prevent Go from downloading newer toolchains [nix/shell.nix:26-27]().

| Variable | Value | Where Set | Purpose |
|---|---|---|---|
| `GOTOOLCHAIN` | `local` | [nix/shell.nix:27]() | Prevents Go from downloading a newer toolchain |
| `watch_file` | `nix/shell.nix` | [.envrc:1]() | Triggers direnv reload on shell changes |

For step-by-step instructions on setting up your workstation, container tools, and shell integration, see [Development Environment Setup](#9.4).

Sources: [nix/shell.nix:27](), [.envrc:1-2](), [nix/shell.nix:9-24](), [nix/shell.nix:11-15]()

---

## 9.5. Testing and Quality Assurance

Code quality and correctness are maintained through comprehensive Go unit tests, formatting checks, and automated Nix checks [flake.nix:51-53](). All formatting is managed by treefmt, configured in `nix/treefmt.nix` [nix/treefmt.nix:1-25](). The `flake.nix` defines a `checks.formatting` output that uses `treefmtEval` to check the code formatting [flake.nix:51-53](). 

| Formatter | Scope | Configuration | Enforced In |
|---|---|---|---|
| `gofmt` | `*.go` | Uses `GOTOOLCHAIN=local` wrapper | [nix/treefmt.nix:17-23]() |
| `goimports` | `*.go` | Wrapper script via `pkgs.gotools` | [nix/treefmt.nix:10-16]() |
| `nixfmt` | `*.nix` | Canonical Nix formatter | [nix/treefmt.nix:8]() |
| `deadnix` | `*.nix` | Removes unused Nix bindings | [nix/treefmt.nix:6]() |
| `statix` | `*.nix` | Nix linter / anti-pattern checker | [nix/treefmt.nix:7]() |

For details on running test suites, writing assertions, and reviewing CI workflows, see [Testing and Quality Assurance](#9.5).

Sources: [flake.nix:51-53](), [nix/treefmt.nix:3-25]()

---

## Child Pages

| Page | Topic |
|---|---|
| [Nix Flake Configuration](#9.1) | `flake.nix` outputs, `gomod2nix`, `treefmt`, `packages.fabric` vs `packages.fabric-slim`. |
| [GoReleaser and Distribution](#9.2) | GoReleaser build matrix, binary naming, ldflags version injection. |
| [Dependency Management](#9.3) | Go modules, `gomod2nix.toml`, and the `update-mod` helper script. |
| [Development Environment Setup](#9.4) | `nix develop`, shell hooks, devcontainer support, and local prerequisites. |
| [Testing and Quality Assurance](#9.5) | `go test`, modernize analysis, and CI checks. |

---

