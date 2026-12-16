<!-- source: DeepWiki mcp.deepwiki.com · repo cruise-automation/fwanalyzer · page 8 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [Building.md](Building.md)
- [Makefile](Makefile)

</details>



This page is the contributor entry point for the `fwanalyzer` codebase. It covers the essential workflow for building, testing, and iterating on the project locally and in CI. For detailed reference on individual subsystems, see:

- Build system internals, CI pipeline, and release artifacts → [Build System and CI/CD](#8.1)
- Unit tests, integration tests, and test fixtures → [Testing](#8.2)

---

## Repository Layout

Understanding where things live is the first step to contributing effectively.

| Directory / File | Purpose |
|---|---|
| `cmd/fwanalyzer/` | Binary entry point |
| `pkg/analyzer/` | Analyzer core and plugin interface |
| `pkg/analyzer/globalfilechecks/` | Global file checks plugin |
| `pkg/analyzer/filecontent/` | File content plugin |
| `pkg/analyzer/dataextract/` | Data extraction plugin |
| `pkg/analyzer/filestatcheck/` | File stat check plugin |
| `pkg/analyzer/filetree/` | File tree diff plugin |
| `pkg/analyzer/filecmp/` | File comparison plugin |
| `pkg/fsparser/` | `FsParser` interface definition |
| `pkg/extparser/` | ext2/3/4 parser implementation |
| `pkg/squashfsparser/` | SquashFS parser implementation |
| `pkg/cpioparser/` | CPIO parser implementation |
| `pkg/dirparser/` | Directory parser implementation |
| `pkg/vfatparser/` | VFAT parser implementation |
| `pkg/ubifsparser/` | UBIFS parser implementation |
| `scripts/` | Helper scripts including `check_sec.sh` |
| `test/` | Test fixtures, images, and `test.py` integration suite |
| `Makefile` | Primary build and test automation |
| `.circleci/config.yml` | CI/CD pipeline definition |
| `Dockerfile` | Canonical dependency manifest |

---

## Development Workflow Overview

**CI/CD and Makefile workflow diagram:**

```mermaid
flowchart TD
    DEV["Developer Workstation"]
    DEPS["make deps\ngo mod download"]
    BUILD["make build\ngo build → build/fwanalyzer"]
    SETUP["make testsetup\n(decompress images, setcap)"]
    UNIT["make test\ngo test -count=3 -cover ./..."]
    INT["make integration-test\ntest/test.py"]
    CI["make ci-tests\n(build + test + integration-test)"]
    REL["make release\nbuild/fwanalyzer → release/fwanalyzer-VERSION-linux-amd64"]

    DEV --> DEPS
    DEPS --> BUILD
    BUILD --> SETUP
    SETUP --> UNIT
    SETUP --> INT
    UNIT --> CI
    INT --> CI
    BUILD --> REL

    CICD["CircleCI\n(.circleci/config.yml)"]
    DOCKER["docker-compose build fwanalyzer"]
    CICD --> DOCKER
    DOCKER -->|"make deps"| DEPS2["go mod download (in container)"]
    DEPS2 -->|"make testsetup ci-tests"| CI2["ci-tests (test job)"]
    DEPS2 -->|"make (build job)"| BUILD2["build/fwanalyzer (build job)"]
```

Sources: [Makefile:1-62](), [.circleci/config.yml:1-30]()

---

## Quick Start for Contributors

### 1. Install Dependencies

All runtime and build dependencies are captured in the `Dockerfile`. At minimum you need:

- Go (with module support)
- `e2tools` (`e2ls`, `e2cp`) — for ext2/3/4 image parsing
- `squashfs-tools` (`unsquashfs`) — for SquashFS parsing
- `mtools` (`mdir`, `mcopy`) — for VFAT parsing
- `ubi_reader` (Python) — for UBIFS parsing
- `cpio` — for CPIO parsing
- `Python` — for the integration test suite

See [Installation and Dependencies](#2.1) for the full breakdown.

### 2. Download Go Modules

```
make deps
```

This runs `go mod download` [Makefile:59-61]().

### 3. Build the Binary

```
make build
```

This runs `go mod verify` then `go build -a -ldflags '-w -s'`, placing the result at `build/fwanalyzer` [Makefile:13-17]().

### 4. Set Up the Test Environment

```
make testsetup
```

This decompresses test images (`test/test.img.gz`, `test/ubifs.img.gz`, `test/cap_ext2.img.gz`) and sets capabilities on a test binary using `sudo setcap` [Makefile:25-30](). This step is required before running any tests.

### 5. Run Tests

```
make test                # Go unit tests only
make integration-test    # Python integration tests only
make ci-tests            # Both, after build
```

See [Testing](#8.2) for what each test suite asserts.

---

## Makefile Target Reference

| Target | Command(s) Executed | Description |
|---|---|---|
| `deps` | `go mod download` | Download Go module dependencies |
| `build` | `go mod verify` + `go build` | Compile `fwanalyzer` binary to `build/` |
| `release` | `build` + `cp` | Copy binary to `release/fwanalyzer-VERSION-linux-amd64` |
| `testsetup` | `gunzip`, `sudo setcap` | Decompress test images; set file capabilities |
| `test` | `go test -count=3 -cover ./...` | Run Go unit tests with coverage (3 repetitions) |
| `integration-test` | `./test/test.py` | Run Python integration test suite |
| `ci-tests` | `build` + `test` + `integration-test` | Full test gate run by CI |
| `modules` | `go mod tidy` | Tidy `go.mod` and `go.sum` |
| `clean` | `rm -rf build` | Remove build artifacts |
| `distclean` | `clean` + `rm -rf vendor` | Remove build artifacts and vendor directory |

Sources: [Makefile:1-62]()

---

## CI/CD Pipeline

The CircleCI pipeline [.circleci/config.yml:1-30]() defines two jobs in a `test-build` workflow:

**CircleCI job dependency diagram:**

```mermaid
flowchart LR
    subgraph "workflow: test-build"
        J_TEST["job: test\ndocker-compose build\nmake deps\nmake testsetup ci-tests"]
        J_BUILD["job: build\ndocker-compose build\nmake deps\nmake (build only)\nrequires: test"]
        J_TEST --> J_BUILD
    end
```

Sources: [.circleci/config.yml:1-30]()

Both jobs:
1. Build the Docker image via `docker-compose build fwanalyzer`
2. Run `make deps` inside the container
3. Diverge: `test` runs the full test suite; `build` verifies a clean binary compile

`docker_layer_caching: false` is set on both jobs. This ensures the Docker image is always rebuilt from scratch in CI, preventing stale cached layers from masking dependency issues.

The `Dockerfile` is the authoritative record of what system packages and tool versions are present in the CI environment. Contributors adding support for a new filesystem type or external tool dependency must update the `Dockerfile`.

---

## Key Interfaces for Contributors

When writing or extending a plugin, these are the two interfaces every plugin must interact with:

**Plugin interface mapping diagram:**

```mermaid
graph LR
    subgraph "pkg/analyzer"
        API["AnalyzerType\n(interface)\nAddOffender()\nAddInformational()\nAddData()\nFileGet()\nFileGetSha256()\nGetFileInfo()\nImageInfo()"]
        PLUG["AnalyzerPluginType\n(interface)\nStart()\nCheckFile()\nFinalize()\nName()"]
        CORE["Analyzer\n(struct)\nNewFromConfig()\nAddAnalyzerPlugin()\nRunPlugins()\nJsonReport()"]
        CORE -->|"implements"| API
        CORE -->|"calls"| PLUG
    end

    subgraph "Example Plugin"
        GP["globalfilechecks\n(pkg/analyzer/globalfilechecks)"]
        FC["filecontent\n(pkg/analyzer/filecontent)"]
        DE["dataextract\n(pkg/analyzer/dataextract)"]
    end

    PLUG --> GP
    PLUG --> FC
    PLUG --> DE
    GP -->|"uses"| API
    FC -->|"uses"| API
    DE -->|"uses"| API
```

Sources: [Makefile:1-62](), [.circleci/config.yml:1-30]()

For a full description of these interfaces and the plugin lifecycle, see [Analyzer Plugins](#5).

---

## Adding a New Filesystem Parser

To add support for a new filesystem type:

1. Create a new package under `pkg/` implementing the `fsparser.FsParser` interface (`GetDirInfo`, `GetFileInfo`, `CopyFile`, `ImageName`, `Supported`).
2. Register the new parser in the factory logic inside `pkg/analyzer` where `NewFromConfig` selects a parser based on `FsType`.
3. Add the required external binary to the `Dockerfile`.
4. Add test fixtures and coverage in `test/`.

See [Filesystem Parsers](#4) for the full interface specification and existing implementations as reference.

---

