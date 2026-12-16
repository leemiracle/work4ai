<!-- source: DeepWiki mcp.deepwiki.com · repo rehosting/penguin · page 8 Development and Deployment · fetched 2026-11-16 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [.github/workflows/test_schema.yaml](.github/workflows/test_schema.yaml)
- [Dockerfile](Dockerfile)
- [docs/schema_doc.md](docs/schema_doc.md)
- [src/penguin/penguin_config/gen_docs.py](src/penguin/penguin_config/gen_docs.py)
- [src/penguin/penguin_config/structure.py](src/penguin/penguin_config/structure.py)
- [src/penguin/penguin_run.py](src/penguin/penguin_run.py)

</details>



This document provides a comprehensive guide for developers contributing to the Penguin firmware rehosting platform. It covers the Docker multi-stage build system, CI/CD pipelines, documentation generation, local development workflows, and code quality practices.

The build system uses Docker BuildKit with sophisticated caching strategies, tests across 10 CPU architectures, automatically generates configuration schema documentation from Pydantic models, and supports local package overrides for development. Understanding these systems is essential for contributing to Penguin or deploying custom builds.

## Docker Multi-Stage Build

The Penguin container uses a multi-stage Dockerfile with several distinct build stages, each responsible for compiling or fetching specific dependencies. The final `penguin` stage assembles all artifacts into a single container image. For detailed stage definitions, see [Docker Multi-Stage Build](#8.1).

### Multi-Stage Build Pipeline

**Build Stage Flow**

```mermaid
graph TD
    subgraph rust_builder["rust_builder (FROM rust:1.86)"]
        vhost["vhost-device-vsock<br/>/usr/local/bin/vhost-device-vsock"]
        binwalk_rust["binwalk<br/>/usr/local/bin/binwalk"]
        fw2tar_bin["fw2tar<br/>/usr/local/bin/fw2tar"]
    end
    
    subgraph downloader["downloader (FROM ubuntu:22.04)"]
        get_release["get_release.sh script"]
        panda_debs["pandare.deb + pandare-plugins.deb<br/>from GitHub releases"]
        kernels["kernels-latest.tar.gz<br/>→ /igloo_static/kernels/"]
        busybox["busybox-latest.tar.gz<br/>→ /igloo_static/"]
        console_pkg["console.tar.gz<br/>→ /igloo_static/console/"]
        libnvram_pkg["libnvram source<br/>→ /igloo_static/libnvram/"]
        vpn_pkg["vpn.tar.gz<br/>→ /igloo_static/vpn/"]
        hyperfs_pkg["hyperfs.tar.gz<br/>→ /igloo_static/dylibs/"]
        guesthopper_pkg["guesthopper.tar.gz<br/>→ /igloo_static/guesthopper/"]
        igloo_driver["igloo_driver.tar.gz<br/>→ /igloo_static/kernels/*/"]
        musl_headers["musl-headers<br/>for cross-compilation"]
        ltrace_proto["ltrace prototypes<br/>→ /tmp/ltrace/"]
    end
    
    subgraph cross_builder["cross_builder (FROM rehosting/embedded-toolchains)"]
        hypercall["send_hypercall<br/>guest-utils/native/out/"]
        native_utils["Native guest utilities<br/>compiled for 14 architectures"]
    end
    
    subgraph nmap_builder["nmap_builder (FROM ubuntu:22.04)"]
        nmap_build["nmap custom build"]
    end
    
    subgraph penguin["penguin (FROM ubuntu:22.04)"]
        final_assembly["Final assembly:<br/>/igloo_static/<br/>/pkg/ (penguin module)<br/>/pyplugins/<br/>/docs/"]
    end
    
    vhost --> penguin
    binwalk_rust --> penguin
    fw2tar_bin --> penguin
    
    get_release --> kernels
    get_release --> busybox
    get_release --> console_pkg
    get_release --> vpn_pkg
    get_release --> hyperfs_pkg
    get_release --> guesthopper_pkg
    get_release --> igloo_driver
    
    panda_debs --> penguin
    kernels --> penguin
    busybox --> penguin
    console_pkg --> penguin
    libnvram_pkg --> penguin
    vpn_pkg --> penguin
    hyperfs_pkg --> penguin
    guesthopper_pkg --> penguin
    igloo_driver --> penguin
    musl_headers --> penguin
    ltrace_proto --> penguin
    
    hypercall --> penguin
    native_utils --> penguin
    nmap_build --> penguin
```

**Sources:** [Dockerfile:23-607]()

### Build Stages and Dependencies

Each build stage has a specific purpose and produces distinct artifacts:

| Stage | Base Image | Purpose | Key Outputs | Line Reference |
|-------|------------|---------|-------------|----------------|
| `rust_builder` | `rust:1.86` | Compile Rust tools with static linking | `vhost-device-vsock`, `binwalk`, `fw2tar` | [Dockerfile:28-48]() |
| `downloader` | `ubuntu:22.04` | Fetch pre-built dependencies from CI releases | Kernels, busybox, vpn, hyperfs, guesthopper, libnvram | [Dockerfile:52-175]() |
| `cross_builder` | `rehosting/embedded-toolchains` | Cross-compile guest utilities | `send_hypercall` binaries for 14 architectures | [Dockerfile:177-182]() |
| `nmap_builder` | `ubuntu:22.04` | Build custom nmap (optional, requires SSH) | Enhanced nmap with custom features | [Dockerfile:184-220]() |
| `penguin` | `ubuntu:22.04` | Final assembly stage | Complete Penguin container | [Dockerfile:340-607]() |

**Sources:** [Dockerfile:23-607]()

### Dependency Versioning System

Build arguments define pinned versions for all major dependencies:

```dockerfile
ARG VPN_VERSION="1.0.25"
ARG BUSYBOX_VERSION="0.0.15"
ARG LINUX_VERSION="3.5.18-beta"
ARG IGLOO_DRIVER_VERSION="0.0.44"
ARG LIBNVRAM_VERSION="0.0.23"
ARG CONSOLE_VERSION="1.0.7"
ARG GUESTHOPPER_VERSION="1.0.20"
ARG HYPERFS_VERSION="0.0.44"
ARG PANDA_VERSION="pandav0.0.49"
ARG PANDANG_VERSION="0.0.38"
ARG FW2TAR_TAG="v2.0.6"
```

The `get_release.sh` helper script fetches these versioned artifacts from GitHub releases, enabling reproducible builds while allowing version bumps through build arguments.

**Sources:** [Dockerfile:1-21](), [Dockerfile:68]()

## CI/CD Pipeline

Penguin uses three GitHub Actions workflows to manage code quality, testing, and releases. All workflows run on custom `rehosting-arc` runners that have access to an internal Harbor registry for caching. For details, see [CI/CD Pipeline](#8.2).

### Pull Request Testing Workflow (build.yaml)

**Workflow: Complete Testing Pipeline**

```mermaid
graph TD
    subgraph trigger["Trigger"]
        pr["Pull request to main<br/>(non-draft)"]
    end
    
    subgraph changes_job["changes job"]
        paths_filter["dorny/paths-filter@v3"]
        run_lint["outputs.run_lint"]
        run_tests["outputs.run_tests"]
    end
    
    subgraph lint_job["lint job (needs: changes)"]
        setup_python["Setup Python 3.10.12"]
        install_flake8["Install flake8, lintly"]
        flake8_cmd["flake8 | lintly"]
    end
    
    subgraph build_container_job["build_container job (needs: changes, lint)"]
        trust_cert["Trust Harbor self-signed cert"]
        buildx_setup["Docker Buildx with BuildKit"]
        harbor_login["Login to Harbor registry"]
        build_push["Build and push SHA-tagged image"]
    end
    
    subgraph run_tests_job["run_tests job matrix (needs: changes, build_container)"]
        test_matrix["Matrix: 10 architectures<br/>armel, mipsel, mipseb, mips64el,<br/>mips64eb, powerpc64, loongarch64,<br/>aarch64, x86_64, riscv64"]
        pull_image["Pull SHA-tagged image via Buildx"]
        basic_test["tests/unit_tests/basic_target/test.py"]
        kernel_test["tests/unit_tests/test_target/test.py"]
    end
    
    pr --> paths_filter
    paths_filter --> run_lint
    paths_filter --> run_tests
    
    run_lint --> setup_python
    setup_python --> install_flake8
    install_flake8 --> flake8_cmd
    
    flake8_cmd --> trust_cert
    trust_cert --> buildx_setup
    buildx_setup --> harbor_login
    harbor_login --> build_push
    
    build_push --> test_matrix
    test_matrix --> pull_image
    pull_image --> basic_test
    basic_test --> kernel_test
```

**Sources:** [.github/workflows/build.yaml:1-230]()

### Release Publishing Workflow (publish.yaml)

The `publish.yaml` workflow triggers on pushes to `main`. It increments the semantic version, builds the production container, and deploys documentation.

**Sources:** [.github/workflows/publish.yaml:1-175]()

## Schema Generation and Documentation

Penguin automatically generates configuration schema documentation from Pydantic models. This ensures the documentation stays synchronized with code changes and provides machine-readable schema for validation. For details, see [Schema Generation and Documentation](#8.3).

### Schema Documentation Generator (gen_docs.py)

**Documentation Generation Flow**

```mermaid
graph TD
    subgraph pydantic_models["Pydantic Models (structure.py)"]
        Main["Main"]
        Core["Core"]
        Pseudofile["Pseudofile"]
        Plugin["Plugin"]
    end
    
    subgraph gen_docs_module["gen_docs.py"]
        DocsField["DocsField dataclass"]
        from_type["DocsField.from_type()"]
        from_field["DocsField.from_field()"]
        gen_docs_func["gen_docs() recursive"]
        gen_docs_field["gen_docs_field()"]
    end
    
    subgraph output["Output Formats"]
        markdown_docs["schema_doc.md<br/>(Markdown documentation)"]
        yaml_schema["config_schema.yaml<br/>(JSON Schema as YAML)"]
    end
    
    Main --> from_type
    Core --> from_type
    Pseudofile --> from_type
    Plugin --> from_type
    
    from_type --> DocsField
    from_field --> DocsField
    DocsField --> gen_docs_func
    gen_docs_func --> gen_docs_field
    
    gen_docs_func --> markdown_docs
    Main --> yaml_schema
```

**Sources:** [src/penguin/penguin_config/gen_docs.py:1-210](), [src/penguin/penguin_config/structure.py:1-226]()

### Schema Validation Workflow (test_schema.yaml)

The `test_schema.yaml` workflow ensures `docs/schema_doc.md` is always up-to-date with the code in `src/penguin/penguin_config/structure.py`.

**Sources:** [.github/workflows/test_schema.yaml:1-22]()

## Development Mode and Debugging

Penguin supports local development workflows through editable Python installations and local package overrides. For details, see [Development Mode and Debugging](#8.4).

### Local Package Override System

Developers can override specific components (like kernels or the VPN) by placing them in a `local_packages/` directory before building the Docker image. The build process detects these and appends a `+localpackages` suffix to the version string.

**Sources:** [Dockerfile:516-582]()

### Editable Python Installation

The penguin Python package is installed in editable mode (`pip install -e /pkg`), allowing developers to mount their host `src` directory into the container for live code updates.

**Sources:** [Dockerfile:494-496]()

## Code Quality and Testing Standards

Penguin enforces strict linting and testing standards through CI/CD gates. For details, see [Code Quality and Testing Standards](#8.5).

- **Linting:** Uses `flake8` and `lintly` for automated PR feedback.
- **Testing:** Comprehensive test suite in `tests/unit_tests/` executed across multiple architectures.

**Sources:** [.github/workflows/build.yaml:39-75](), [.github/workflows/build.yaml:130-230]()

---

