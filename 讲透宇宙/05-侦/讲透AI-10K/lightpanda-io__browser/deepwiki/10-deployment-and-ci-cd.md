<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · page 10 Deployment and CI/CD · fetched 2026-11-19 -->

# Deployment and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/package-debian.yml](.github/workflows/package-debian.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CLA.md](CLA.md)
- [src/docs.zig](src/docs.zig)
- [src/main_docs.zig](src/main_docs.zig)

</details>



This page provides a high-level overview of the continuous integration and deployment infrastructure for the Lightpanda browser project. It outlines the key workflows, dependency handling, testing and build strategies, and Docker containerization approaches in use. Detailed technical coverage of CI/CD pipelines and Docker packaging is delegated to dedicated child pages.

---

## Overview

Lightpanda uses GitHub Actions workflows to orchestrate continuous integration and continuous deployment. These workflows automate building, testing, packaging, and releasing the browser across multiple architectures and operating systems. Telemetry is disabled in all CI runs by setting the environment variable `LIGHTPANDA_DISABLE_TELEMETRY: true`.

| Workflow Name         | Trigger             | Purpose                                             |
|----------------------|---------------------|-----------------------------------------------------|
| `zig-test.yml`       | Push to main, PRs    | Code formatting checks, unit tests, performance benchmarks |
| `e2e-test.yml`       | Push to main, PRs    | End-to-end tests using Puppeteer/Playwright and proxy validation |
| `wpt.yml`            | Nightly schedule     | Run comprehensive Web Platform Tests (WPT)          |
| `nightly.yml`        | Nightly schedule, tags | Build multi-platform release binaries for Linux/macOS on x86_64/aarch64 |
| `e2e-integration-test.yml` | Nightly schedule | Run integration tests against proxy services         |

```mermaid
graph TB
    subgraph "Event Triggers"
        PR["Pull Request<br/>(opened/synchronize)"]
        Push["Push to main"]
        Nightly["Nightly Schedule<br/>(Cron)"]
        Tag["Git Tag Push"]
    end

    subgraph "Validation & Testing"
        Fmt["zig-fmt<br/>Format check"]
        Unit["zig-test-release<br/>Unit tests + benchmarks"]
        E2E["demo-scripts<br/>Puppeteer/Playwright"]
        WPT["run-wpt<br/>Web Platform Tests"]
    end

    subgraph "Build & Distribution"
        Snapshot["v8-snapshot<br/>Snapshot creation"]
        NightlyBuilds["nightly.yml<br/>Multi-platform binaries"]
        S3["AWS S3<br/>lpd-nightly-build"]
        GHRelease["GitHub Releases<br/>'nightly' tag"]
    end

    PR --> Fmt
    PR --> Unit
    PR --> E2E

    Push --> Unit
    Push --> E2E

    Nightly --> WPT
    Nightly --> NightlyBuilds
    Tag --> NightlyBuilds

    Snapshot --> NightlyBuilds
    NightlyBuilds --> S3
    NightlyBuilds --> GHRelease
```

This structure ensures that code changes pass rigorous validation before being integrated or released.

**Sources:** [.github/workflows/zig-test.yml](), [.github/workflows/e2e-test.yml](), [.github/workflows/wpt.yml](), [.github/workflows/nightly.yml](), [.github/workflows/e2e-integration-test.yml]()

---

## Dependency Management

Dependencies for the build environment, including the Zig compiler, Rust toolchain (needed for Rust crates like `html5ever`), and the V8 JavaScript engine, are managed through a custom GitHub Action located at `.github/actions/install/action.yml`.

### V8 Engine Integration

Lightpanda leverages a pre-built static library version of V8 (`libc_v8.a`), which significantly reduces build times compared to compiling V8 from source each run. The install action implements:

- Caching of `libc_v8.a` artifacts keyed by OS, architecture, and V8 version to avoid repeated downloads.
- Downloading pre-built `libc_v8.a` from the `lightpanda-io/zig-v8-fork` repository when cache misses occur.
- Symlinking the cached or downloaded V8 static library to `v8/libc_v8.a` for consumption by the Zig build system.

### V8 Snapshot Creation

To optimize startup performance, the CI workflow creates a V8 snapshot binary representing the pre-initialized JavaScript environment. This snapshot step is orchestrated:

- In the `nightly.yml` workflow, the `snapshot_creator` target generates `src/snapshot.bin`.
- The final Lightpanda binary build uses the snapshot via the `-Dsnapshot_path` build flag.

This approach secures fast start times without sacrificing V8 integration flexibility.

**Sources:** [.github/actions/install/action.yml:1-68](), [.github/workflows/nightly.yml:44-48](), [build.zig:141-168]()

---

## CI/CD Pipeline

The CI/CD pipeline emphasizes both correctness and performance stability. Testing operates at multiple levels:

- **Unit Tests:** Performed with `zig build test`, covering low-level components and benchmarks.
- **End-to-End (E2E) Tests:** Validate real-world scenarios using scripts from the external `lightpanda-io/demo` repo, powered by Puppeteer and Playwright.
- **Web Platform Tests (WPT):** Runs a huge suite of standards compliance tests on a self-hosted runner named `lpd-wpt-aws`.
- **Integration Tests:** Include proxy validation and services connectivity.

### Performance Monitoring

Performance regression is monitored by collecting:

- Benchmark results (`bench.json`) from unit tests.
- Formatted WPT results, uploaded and stored on S3.
- Memory and runtime measurements from E2E tests using tools like `hyperfine`.

These data points aid in tracking stability and growth over time.

For a full technical dive into the testing workflows, build matrix, orderfile-based optimizations, and performance monitoring setup, see the child page [CI/CD Pipeline](#10.1).

**Sources:** [.github/workflows/zig-test.yml](), [.github/workflows/e2e-test.yml](), [.github/workflows/wpt.yml]()

---

## Docker Deployment

The project maintains official Docker multi-architecture images targeting stable and reproducible containerized execution environments.

### Multi-Stage Docker Build

The `Dockerfile` employs a two-stage build:

1. **Builder Stage:** Runs on Debian with Zig and Rust installed, compiles the `snapshot_creator`, generates the V8 snapshot, and builds the final Lightpanda binary.
2. **Runtime Stage:** Based on `debian:stable-slim`, this slim image contains only the final binary, CA certificates, and `tini` for process management.

### Container Features

- The container exposes port `9222` to serve the Chrome DevTools Protocol (CDP) server.
- `tini` is used as the init process to ensure correct signal forwarding and process reaping (enabling graceful shutdown with SIGTERM).

```mermaid
graph LR
    subgraph "Docker Build (Dockerfile)"
        Stage0["Stage 0: Builder<br/>(Debian + Zig + Rust)"]
        Stage1["Stage 1: Runtime<br/>(Debian Slim)"]
    end

    Stage0 --> |"zig build snapshot_creator"| Snap["snapshot.bin"]
    Snap --> |"zig build -Dsnapshot_path"| Bin["lightpanda binary"]
    Bin --> Stage1

    subgraph "Runtime Process"
        Tini["/usr/bin/tini"]
        LP["lightpanda serve"]
    end

    Stage1 --> Tini
    Tini --> LP
```

For comprehensive coverage of Docker image structure, multi-stage build details, Debian packaging utilizing GitHub Actions, Nix flakes, and release artifact generation, refer to the child page [Docker and Package Deployment](#10.2).

**Sources:** [Dockerfile:1-78](), [README.md:81-87](), [.github/workflows/release.yml](), [.github/workflows/package-debian.yml]()

---

# Summary Diagram: Natural Language CI/CD Concepts to Code Artifacts

```mermaid
graph TD
    CI_CD["CI/CD infrastructure"] --> GH_Workflows["GitHub Actions Workflows"]
    GH_Workflows --> zig_test["zig-test.yml"]
    GH_Workflows --> e2e_test["e2e-test.yml"]
    GH_Workflows --> wpt_test["wpt.yml"]
    GH_Workflows --> nightly_builds["nightly.yml"]
    GH_Workflows --> package_deb["package-debian.yml"]

    nightly_builds --> V8_Snapshot["V8 snapshot_creator"]
    V8_Snapshot --> snapshot_bin["src/snapshot.bin"]
    nightly_builds --> Binary["Lightpanda binary"]

    package_deb --> Debian_Package["Debian package (.deb)"]
    Debian_Package --> Release_Assets["GitHub Release"]

    Docker_Build["Docker Multi-stage Build"] --> Stage0["Stage 0: Builder"]
    Stage0 --> Snapshot_Creation["snapshot_creator build"]
    Stage0 --> Lightpanda_Bin["lightpanda final binary"]
    Docker_Build --> Stage1["Stage 1: Runtime image with tini"]
    Stage1 --> Container_Run["Container runs lightpanda serve with tini"]

    Custom_Install_Action["Custom install action"] --> Dependencies["Zig, Rust, V8 binary"]

    zig_test -.-> Unit_Tests["Unit tests"]
    e2e_test -.-> E2E_Tests["End-to-end tests"]
    wpt_test -.-> WPT["Web Platform Tests"]

    Testing --> Performance_Metrics["Benchmark & perf data collection"]
```

---

For more in-depth technical information on the CI/CD pipeline, test layers, artifact generation, and Docker image internals, please progress to the following child pages:

- [CI/CD Pipeline](#10.1) — This page describes GitHub Actions workflows, testing automation, build matrix details, orderfile regeneration for code layout optimization, and performance monitoring.
- [Docker and Package Deployment](#10.2) — This page details Docker multi-stage builds, official container images, Debian package creation via GitHub Actions, Nix flake usage, and other release artifact management.

---

**Sources:**  
.github/workflows/nightly.yml, .github/workflows/zig-test.yml, .github/workflows/e2e-test.yml, .github/workflows/wpt.yml, .github/actions/install/action.yml, Dockerfile, README.md, .github/workflows/package-debian.yml

---

