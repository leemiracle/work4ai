<!-- source: DeepWiki mcp.deepwiki.com · repo Kong/kong · page 8 Development and Operations · fetched 2026-11-16 -->

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.busted](.busted)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.editorconfig](.editorconfig)
- [.github/matrix-commitly.yml](.github/matrix-commitly.yml)
- [.github/matrix-full.yml](.github/matrix-full.yml)
- [.github/workflows/autodocs.yml](.github/workflows/autodocs.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [.github/workflows/buildifier.yml](.github/workflows/buildifier.yml)
- [.github/workflows/perf.yml](.github/workflows/perf.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/upgrade-tests.yml](.github/workflows/upgrade-tests.yml)
- [.gitignore](.gitignore)
- [.luacheckrc](.luacheckrc)
- [BUILD.bazel](BUILD.bazel)
- [DEVELOPER.md](DEVELOPER.md)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [build/README.md](build/README.md)
- [build/nfpm/rules.bzl](build/nfpm/rules.bzl)
- [build/package/nfpm.yaml](build/package/nfpm.yaml)
- [scripts/explain_manifest/config.py](scripts/explain_manifest/config.py)
- [scripts/release-kong.sh](scripts/release-kong.sh)
- [spec/02-integration/05-proxy/27-unbuffered_spec.lua](spec/02-integration/05-proxy/27-unbuffered_spec.lua)

</details>



This page covers Kong Gateway's development workflow, build system, testing infrastructure, and operational tooling. It provides guidance for contributors on setting up development environments, running tests, and understanding the automated build and release processes.

For information about Kong's runtime architecture and request processing, see [Architecture and Core Components](#2). For details about the Kong CLI usage in production deployments, see [Command Line Interface](#8.4).

## Development Environment Overview

Kong Gateway uses a hybrid build system combining Bazel for dependency management and compilation with Make for developer convenience. The development environment supports local development with hot reloading, comprehensive testing, and integration with external services.

```mermaid
graph TB
    subgraph "Development Environment"
        ["make dev"]
        ["bazel build //build:kong"]
        ["install-dev-rocks"]
        ["install-rust-toolchain"]
    end
    
    subgraph "Build Artifacts"
        ["kong-dev-venv.sh"]
        ["bazel-bin/build/kong-dev/openresty"]
        ["Dev Rocks: busted, luacheck, ldoc"]
        ["bin/grpcurl, bin/h2client"]
    end
    
    subgraph "Configuration Files"
        [".luacheckrc"]
        [".busted"]
        [".editorconfig"] 
        [".gitignore"]
    end
    
    ["make dev"] --> ["install-dev-rocks"]
    ["make dev"] --> ["install-rust-toolchain"]
    ["make dev"] --> ["bin/grpcurl, bin/h2client"]
    ["bazel build //build:kong"] --> ["kong-dev-venv.sh"]
    ["bazel build //build:kong"] --> ["bazel-bin/build/kong-dev/openresty"]
    ["install-dev-rocks"] --> ["Dev Rocks: busted, luacheck, ldoc"]
    
    [".luacheckrc"] --> "Lua Code Linting"
    [".busted"] --> "Test Configuration"
    [".editorconfig"] --> "Code Formatting"
    [".gitignore"] --> "Version Control"
```

Sources: [Makefile:1-221](), [.luacheckrc:1-77](), [.gitignore:1-48](), [DEVELOPER.md:2-19]()

## Build System Architecture

Kong uses Bazel as the primary build system with Make providing developer-friendly targets. The build process manages OpenResty compilation, Lua dependency installation, and external tool setup. For details, see [Development Workflow and Build System](#8.1).

```mermaid
graph TB
    subgraph "Make Targets"
        ["make dev"]
        ["make test"]
        ["make lint"]
        ["make build-release"]
        ["make package/deb"]
        ["make package/rpm"]
    end
    
    subgraph "Bazel Build System"
        ["check-bazel"]
        ["bazel build //build:kong"]
        ["bazel build //build:venv"]
        ["bazel build //build:install-openresty"]
        ["bazel build --config release"]
    end
    
    subgraph "External Dependencies"
        ["bin/bazel"]
        ["bin/grpcurl"]
        ["bin/h2client"]
        ["Rust Toolchain"]
    end
    
    subgraph "Generated Artifacts"
        ["kong executable"]
        ["kong-dev-venv.sh"]
        ["kong.deb"]
        ["kong.rpm"]
    end
    
    ["make dev"] --> ["check-bazel"]
    ["make dev"] --> ["bin/grpcurl"]
    ["make dev"] --> ["bin/h2client"]
    ["make dev"] --> ["Rust Toolchain"]
    
    ["check-bazel"] --> ["bin/bazel"]
    ["bazel build //build:kong"] --> ["kong executable"]
    ["bazel build //build:venv"] --> ["kong-dev-venv.sh"]
    ["bazel build //build:install-openresty"] --> "OpenResty Installation"
    
    ["make build-release"] --> ["bazel build --config release"]
    ["make package/deb"] --> ["kong.deb"]
    ["make package/rpm"] --> ["kong.rpm"]
```

Sources: [Makefile:39-221](), [Makefile:59-72](), [Makefile:86-110](), [Makefile:127-137](), [build/README.md:1-173]()

## Testing Framework Infrastructure

Kong's testing infrastructure is built around the Busted testing framework with extensive helper utilities for setting up test environments and managing databases. For details, see [Testing Framework and Utilities](#8.2).

```mermaid
graph TB
    subgraph "Test Framework Core"
        ["bin/busted"]
        ["spec/helpers.lua"]
        ["spec/kong_tests.conf"]
    end
    
    subgraph "Test Helper Modules"
        ["spec.internal.db"]
        ["spec.internal.client"]
        ["spec.internal.shell"]
    end
    
    subgraph "Test Utilities"
        ["get_db_utils()"]
        ["proxy_client()"]
        ["admin_client()"]
        ["start_kong()"]
        ["stop_kong()"]
    end
    
    subgraph "Test Categories"
        ["spec/01-unit/"]
        ["spec/02-integration/"]
        ["spec/03-plugins/"]
    end
    
    ["bin/busted"] --> ["spec/helpers.lua"]
    ["spec/helpers.lua"] --> ["spec.internal.db"]
    ["spec/helpers.lua"] --> ["spec.internal.client"]
    ["spec/helpers.lua"] --> ["spec.internal.shell"]
    
    ["spec.internal.db"] --> ["get_db_utils()"]
    ["spec.internal.client"] --> ["proxy_client()"]
    ["spec.internal.client"] --> ["admin_client()"]
    ["spec.internal.shell"] --> ["start_kong()"]
    ["spec.internal.shell"] --> ["stop_kong()"]
```

Sources: [Makefile:160-171](), [.luacheckrc:66-77](), [DEVELOPER.md:48-64]()

## CI/CD Pipeline and Release Process

Kong utilizes GitHub Actions for automated testing, packaging, and releases across multiple operating systems and architectures. For details, see [CI/CD Pipeline and Release Process](#8.3).

| Workflow | Purpose | Trigger |
|----------|---------|---------|
| `Package & Release` | Builds official packages and Docker images | Schedule, Tag, Dispatch |
| `Build & Test` | PR validation, linting, and functional tests | Pull Request, Push |
| `Performance Test` | RPS, latency, and flamegraph benchmarks | Schedule, PR Comment |
| `Upgrade Tests` | Validates migration paths between versions | PR (migration files) |

Sources: [.github/workflows/release.yml:1-30](), [.github/workflows/build_and_test.yml:1-30](), [.github/workflows/perf.yml:1-10](), [.github/workflows/upgrade-tests.yml:1-20]()

## Command Line Interface

The Kong CLI is the primary interface for managing the gateway's lifecycle, from initialization to configuration validation. For details, see [Command Line Interface](#8.4).

| Command | Role | Source Pointer |
|---------|------|----------------|
| `kong start` | Starts Kong processes | `bin/kong` |
| `kong stop` | Gracefully stops Kong | `bin/kong` |
| `kong reload` | Reloads Nginx configuration | `bin/kong` |
| `kong health` | Checks node health | `bin/kong-health` |

Sources: [Makefile:5](), [README.md:45-47]()

## Code Quality and Linting

Kong enforces code quality through automated linting and formatting rules.

```mermaid
graph TB
    subgraph "Luacheck Configuration"
        [".luacheckrc"]
        ["std = 'ngx_lua'"]
        ["globals: _KONG, kong, ngx.IS_CLI"]
        ["ignore: whitespace warnings"]
    end
    
    subgraph "Lint Targets"
        ["make lint"]
        ["luacheck -q ."]
        ["grep #only|#o spec"]
    end
    
    [".luacheckrc"] --> ["std = 'ngx_lua'"]
    [".luacheckrc"] --> ["globals: _KONG, kong, ngx.IS_CLI"]
    ["make lint"] --> ["luacheck -q ."]
    ["make lint"] --> ["grep #only|#o spec"]
```

Sources: [.luacheckrc:1-77](), [Makefile:152-155]()

## External Tool Integration

Kong's development environment integrates several external tools for enhanced development and testing capabilities.

| Tool | Version | Purpose |
|------|---------|---------|
| Bazelisk | 1.25.0 | Bazel version management |
| grpcurl | 1.8.5 | gRPC testing utility |
| h2client | 0.4.4 | HTTP/2 testing client |
| Rust Toolchain | stable | Rust/WASM development |

Sources: [Makefile:44-49](), [Makefile:59-83]()

## Development Rock Dependencies

Kong's development environment includes several Lua rocks that provide testing, documentation, and code quality tools.

```mermaid
graph TB
    subgraph "Development Rocks"
        ["DEV_ROCKS"]
        ["busted 2.2.0"]
        ["luacheck 1.2.0"]
        ["ldoc 1.5.0"]
        ["luacov 0.16.0"]
    end
    
    subgraph "Installation"
        ["install-dev-rocks"]
        ["luarocks install"]
    end
    
    ["DEV_ROCKS"] --> ["busted 2.2.0"]
    ["DEV_ROCKS"] --> ["luacheck 1.2.0"]
    ["DEV_ROCKS"] --> ["ldoc 1.5.0"]
    ["DEV_ROCKS"] --> ["luacov 0.16.0"]
    ["install-dev-rocks"] --> ["luarocks install"]
```

Sources: [Makefile:4](), [Makefile:112-123](), [Makefile:204-215]()

---

