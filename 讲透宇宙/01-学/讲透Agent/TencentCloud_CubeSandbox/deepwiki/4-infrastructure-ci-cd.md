<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/CubeSandbox · page 4 Infrastructure & CI/CD · fetched 2026-11-13 -->

# Infrastructure & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/build-builder-image.yml](.github/workflows/build-builder-image.yml)
- [.github/workflows/build-check.yml](.github/workflows/build-check.yml)
- [.github/workflows/cube-s3lvol-test.yml](.github/workflows/cube-s3lvol-test.yml)
- [.github/workflows/fmt-check.yml](.github/workflows/fmt-check.yml)
- [.github/workflows/hypervisor-integration.yaml](.github/workflows/hypervisor-integration.yaml)
- [.github/workflows/migration-check.yml](.github/workflows/migration-check.yml)
- [.github/workflows/terraform-validate.yml](.github/workflows/terraform-validate.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTING_zh.md](CONTRIBUTING_zh.md)
- [CubeAPI/Makefile](CubeAPI/Makefile)
- [CubeMaster/docker/Dockerfile](CubeMaster/docker/Dockerfile)
- [CubeNet/Makefile](CubeNet/Makefile)
- [CubeS3lvol/Makefile](CubeS3lvol/Makefile)
- [CubeS3lvol/patches/apply.sh](CubeS3lvol/patches/apply.sh)
- [CubeShim/Makefile](CubeShim/Makefile)
- [Makefile](Makefile)
- [cubecow/Makefile](cubecow/Makefile)
- [deploy/one-click/CubeMaster/Dockerfile](deploy/one-click/CubeMaster/Dockerfile)
- [deploy/one-click/build-release-bundle-builder.sh](deploy/one-click/build-release-bundle-builder.sh)
- [deploy/scripts/docker-install-volume-deps.sh](deploy/scripts/docker-install-volume-deps.sh)
- [docker/Dockerfile.builder](docker/Dockerfile.builder)
- [hypervisor/scripts/dev_cli.sh](hypervisor/scripts/dev_cli.sh)
- [scripts/build-kernel.sh](scripts/build-kernel.sh)

</details>



The CubeSandbox infrastructure is designed to provide a reproducible build environment, automated kernel and image pipelines, and a streamlined deployment process for both development and production environments. This system ensures that the diverse components — including the Rust-based hypervisor and guest agents, Go-based orchestration software, and the eBPF data plane — are continuously built, tested, and deployed with a unified, versioned toolchain.

---

## Build System & Docker Images

CubeSandbox uses a multi-stage Docker-based build system to ensure consistent and isolated compilation environments across architectures and CI runners. This architecture separates heavy compilation dependencies from runtime artifacts.

### Builder Image

The foundational element is the `cubesandbox-builder` image, which contains all necessary build tools and language runtimes:

- Ubuntu 20.04 base with multi-arch support (amd64, arm64)  
- Go 1.25.7  
- Rust 1.89, with selectively pinned Rust toolchain versions for components like the Hypervisor and CubeAPI  
- Protocol Buffers compiler (protoc) 28.3  
- LLVM 14 toolchain and Clang  
- Python 3.9 + Meson/Ninja for SPDK/DPDK builds (CubeS3lvol)  
- Additional tools including Docker client, binutils, git, and debugging utilities  

A special build argument allows sourcing from China-accessible mirrors (`MIRROR=cn`) for faster CI builds in mainland China setups. Otherwise, the default upstream sources are used, especially in GitHub Actions CI [[docker/Dockerfile.builder:1-193](), [Makefile:4-14, 110-128]()].

The Makefile defines targets to build this builder image (`make builder-image`) and to run interactive or scripted commands inside the builder container (`make builder-shell`, `make builder-run`) facilitating standardized builds across all Go and Rust components [[Makefile:132-141]()].

### Component Builds & Versioning

CubeSandbox builds multiple components written in Go and Rust:

- Go components: CubeMaster, Cubelet, CubeOps and related CLIs  
- Rust components: CubeAPI, CubeShim, cube-agent, cubecow, hypervisor  

The root Makefile orchestrates the build of all binaries, defining the full set of outputs including `cube-agent`, `cube-init`, `cubemaster`, `cubelet`, `shim` binaries, and volume plugins [[Makefile:83-93]()].

Versioning is centrally controlled: all binaries embed the canonical triplet of `CUBE_VERSION`, `CUBE_COMMIT`, and `CUBE_BUILD_TIME` sourced from git tags and commit metadata, ensuring reproducible artifact provenance [[Makefile:95-103]()].

For detailed image builds and Docker packaging of runtime components like CubeMaster, see the CubeMaster Dockerfile (`CubeMaster/docker/Dockerfile`) and related workflows [[CubeMaster/docker/Dockerfile:1-131]()].

For comprehensive details on the builder image composition, component compilation targets, and Docker image workflows, see the child page [CI Pipelines & Docker Images](#4.1).

---

## GitHub Actions Workflows

CubeSandbox’s CI/CD pipelines automate build validation, artifact publishing, and cross-architecture image management.

### Build Verification & Formatting

Automated GitHub workflows run on pushes and pull requests, building all key components across amd64 and arm64 architectures inside the `cubesandbox-builder` image. They run unit tests, enforce code formatting (Go `gofmt`, Rust `rustfmt`), and check migration immutability, preventing changes to already-merged DB migrations [[.github/workflows/build-check.yml:1-201](), [.github/workflows/fmt-check.yml:1-184](), [.github/workflows/migration-check.yml:1-161]()].

### Release & Packaging

- The `release-one-click.yml` workflow assembles the entire product release on new version tags (`v*`), producing the "one-click" tarball bundle and publishing release assets [[.github/workflows/release-one-click.yml:3-62]()].
- The `release-docker-images.yml` workflow builds, tags, signs, and pushes multi-arch Docker images for all runtime components like CubeMaster, Cubelet, CubeOps, CubeProxy, and plugins [[.github/workflows/release-docker-images.yml:3-140]()].
- The `build-builder-image.yml` workflow manages rebuilding and publishing the foundational builder Docker image when its Dockerfile or dependencies change [[.github/workflows/build-builder-image.yml:1-143]()].
- Synchronization to Tencent’s `CNB.cool` mirror is accomplished via `sync-to-cnb.yml` to ensure regional availability [[.github/workflows/sync-to-cnb.yml:1-34]()].

### Build & Release Flow Diagram

```mermaid
graph TD
    subgraph "Source_Code"
        A["configs/kernel-oc9.config"]
        B["docker/Dockerfile.builder"]
        C["Makefile"]
        D["deploy/release-assets.yaml"]
    end

    subgraph "GitHub_Actions"
        WA["release-one-click.yml"]
        WB["builder-image build"]
        WC["release-docker-images.yml"]
        WD["sync-to-cnb.yml"]
    end

    subgraph "Artifacts"
        RA["cubesandbox-builder image"]
        RB["Multi-arch Component Images"]
        RC["One-Click Bundle"]
        RD["CNB.cool Mirror"]
    end

    B --> WB --> RA
    RA --> WC
    C & D --> WA
    WA --> RC
    WC --> RB
    RC & RB --> WD --> RD
```

---

## Deployment & Release Packaging

The release bundle produced by the CI includes everything necessary to deploy CubeSandbox in an isolated, consistent environment:

- The `deploy/one-click/` directory contains scripts and manifests to create the release tarball, build VM guest assets (kernel and rootfs), and install the full system on bare-metal or cloud servers [[deploy/one-click/build-release-bundle-builder.sh:1-145]()].
- The release system handles concurrent builds, embedding consistent version information into Go binaries via linker flags (`-ldflags`) to maintain traceability [[deploy/one-click/build-release-bundle-builder.sh:50-67]()].
- Kernel images are built out-of-tree using pinned configuration, supporting cross-compilation and integration of custom patches [[Makefile:33-46]()].
- The produced bundle packages `cube-agent.ext4`, `cube-init`, and support services managed by Docker Compose or systemd units for easy machine bootstrap.
- Release packaging integrates automated smoke tests (`quickcheck`) and diagnostic collections (`cube-diag`) to reduce operational friction.

For detailed usage and scripts in this system, see [One-Click Deployment & Release Packaging](#4.2).

---

## Infrastructure Entity Mapping

To better understand how high-level infrastructure concepts relate to concrete code entities, below is a mapping diagram linking builder images, compiled binaries, unit tests, and CI workflows to resulting artifacts:

```mermaid
graph LR
    subgraph "Build_Entities"
        BUILDER["cubesandbox-builder"] --- FILE1["docker/Dockerfile.builder"]
        BINARIES["make all"] --- FILE2["Makefile"]
        UNIT_TESTS["Unit Tests"] --- FILE3["tests/unittest/run.sh"]
    end

    subgraph "CI_Workflows"
        W1["Release Docker Images"]
        W2["Release One-Click Bundle"]
        W3["Sync to CNB.cool"]
    end

    subgraph "Release_Artifacts"
        BUNDLE["One-Click Bundle"] --- WF1["release-one-click.yml"]
        DOCKER["Multi-arch Manifests"] --- WF2["release-docker-images.yml"]
    end

    FILE1 --> W1
    FILE2 --> W2
    FILE3 --> W2
    W1 --> W3
    W2 --> W3
    W2 --- WF1
    W1 --- WF2
```

---

## Shared Libraries & Modules

CubeSandbox depends on several shared Go and Rust libraries, which provide reusable functionality across components:

- **CubeLog**: A Go-based structured logging library supporting context-aware log levels, module metadata, and metrics integration, used widely in CubeMaster, Cubelet, and CubeOps [[Makefile:65-79](), [Shared Libraries — CubeLog & CubeDB](#4.3)].
- **CubeDB**: A Go module managing database schema migrations with tamper detection, connection pooling, and cluster-wide locks, ensuring consistent state in orchestrator services [[Makefile:65-79](), [Shared Libraries — CubeLog & CubeDB](#4.3)].
- **cubecow**: A Rust library providing an efficient, XFS reflink-backed Copy-on-Write storage engine with O(1) snapshot and clone, integrated into Cubelet via cgo [[Makefile:26-30](), [cubecow — CoW Storage Engine](#4.5)].

---

## Development Environment

For smooth development and debugging, CubeSandbox provides a QEMU-based dev VM (`dev-env/`), running a complete OpenCloudOS sandbox. This VM supports nested KVM, source syncing, autostart scripts, and log gathering to let developers iterate on the full stack even from non-Linux hosts.

Targets like `make builder-shell` spin up interactive shells inside the builder container, while helper scripts streamline working inside the dev VM [[Makefile:132-141](), [CONTRIBUTING.md:40-64]()].

For detailed usage, see [Development Environment](#4.4).

---

For all detailed information and deep dives, refer to the linked child pages:

- [CI Pipelines & Docker Images](#4.1)  
- [One-Click Deployment & Release Packaging](#4.2)  
- [Shared Libraries — CubeLog & CubeDB](#4.3)  
- [Development Environment](#4.4)  
- [cubecow — CoW Storage Engine](#4.5)  
- [CubeS3lvol & Cross-Node Snapshots](#4.6)

---

**Sources:**  
- Makefile [Makefile:1-152]()  
- docker/Dockerfile.builder [docker/Dockerfile.builder:1-193]()  
- CubeMaster/docker/Dockerfile [CubeMaster/docker/Dockerfile:1-131]()  
- deploy/one-click/build-release-bundle-builder.sh [deploy/one-click/build-release-bundle-builder.sh:1-145]()  
- .github/workflows/build-check.yml [build-check.yml:1-201]()  
- .github/workflows/build-builder-image.yml [build-builder-image.yml:1-144]()  
- .github/workflows/fmt-check.yml [fmt-check.yml:1-185]()  
- CONTRIBUTING.md [CONTRIBUTING.md:40-64]()

---

