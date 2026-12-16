<!-- source: DeepWiki mcp.deepwiki.com · repo kata-containers/kata-containers · page 3 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [src/agent/Makefile](src/agent/Makefile)
- [src/dragonball/Makefile](src/dragonball/Makefile)
- [src/libs/Makefile](src/libs/Makefile)
- [src/tools/agent-ctl/Makefile](src/tools/agent-ctl/Makefile)
- [src/tools/kata-ctl/.gitignore](src/tools/kata-ctl/.gitignore)
- [src/tools/kata-ctl/Makefile](src/tools/kata-ctl/Makefile)
- [src/tools/kata-ctl/README.md](src/tools/kata-ctl/README.md)
- [src/tools/kata-ctl/src/ops/version.rs.in](src/tools/kata-ctl/src/ops/version.rs.in)
- [src/tools/trace-forwarder/Makefile](src/tools/trace-forwarder/Makefile)
- [tools/osbuilder/.gitignore](tools/osbuilder/.gitignore)
- [tools/osbuilder/Makefile](tools/osbuilder/Makefile)
- [tools/osbuilder/dracut/add_libs.sh](tools/osbuilder/dracut/add_libs.sh)
- [tools/packaging/.gitignore](tools/packaging/.gitignore)
- [tools/packaging/guest-image/build_image.sh](tools/packaging/guest-image/build_image.sh)
- [tools/packaging/kata-deploy/local-build/Makefile](tools/packaging/kata-deploy/local-build/Makefile)
- [tools/packaging/kata-deploy/local-build/kata-deploy-binaries-in-docker.sh](tools/packaging/kata-deploy/local-build/kata-deploy-binaries-in-docker.sh)
- [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh](tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh)
- [tools/packaging/kernel/build-kernel.sh](tools/packaging/kernel/build-kernel.sh)
- [tools/packaging/kernel/configs/fragments/gpu/nvidia.arm64.conf.in](tools/packaging/kernel/configs/fragments/gpu/nvidia.arm64.conf.in)
- [tools/packaging/kernel/configs/fragments/gpu/nvidia.x86_64.conf.in](tools/packaging/kernel/configs/fragments/gpu/nvidia.x86_64.conf.in)
- [tools/packaging/kernel/kata_config_version](tools/packaging/kernel/kata_config_version)
- [tools/packaging/kernel/patches/5.16.x/no_patches.txt](tools/packaging/kernel/patches/5.16.x/no_patches.txt)
- [tools/packaging/static-build/kernel/Dockerfile](tools/packaging/static-build/kernel/Dockerfile)
- [tools/packaging/static-build/kernel/build.sh](tools/packaging/static-build/kernel/build.sh)
- [tools/packaging/static-build/kernel/install_yq.sh](tools/packaging/static-build/kernel/install_yq.sh)
- [tools/packaging/static-build/shim-v2/build.sh](tools/packaging/static-build/shim-v2/build.sh)
- [utils.mk](utils.mk)
- [versions.yaml](versions.yaml)

</details>



The Kata Containers build system is responsible for building, packaging, and distributing all components required for Kata Containers to run. This includes the kernel, hypervisors, agent, shim, rootfs images, and supporting utilities. The build system is designed to create reproducible builds across different architectures and environments.

For information about the components being built, see [Architecture](#2) and the related component pages.

## Overview of the Build System Architecture

The Kata Containers build system uses a combination of shell scripts, Makefiles, Docker containers, and configuration files to build components consistently across different environments. 

```mermaid
flowchart TD
    subgraph "Build Configuration"
        VersionsYAML["versions.yaml<br>(Component Versions)"]
    end
    
    subgraph "Main Build Infrastructure"
        MainMakefile["Makefile<br>(Top-level build control)"]
        KataDeployMakefile["tools/packaging/kata-deploy/local-build/Makefile<br>(Build targets)"]
        BinariesScript["kata-deploy-binaries.sh<br>(Main build orchestrator)"]
        
        MainMakefile --> KataDeployMakefile
        KataDeployMakefile --> BinariesScript
    end
    
    subgraph "Component Builders"
        BuildContainers["Docker Build Containers<br>(Isolated build environments)"]
        ComponentScripts["Component-specific build scripts<br>(kernel, agent, qemu, etc.)"]
        
        BinariesScript --> BuildContainers
        BuildContainers --> ComponentScripts
    end
    
    subgraph "Build Artifacts"
        StaticBinaries["Static Binaries<br>(executable components)"]
        GuestImages["Guest Images<br>(rootfs and initrd)"]
        
        ComponentScripts --> StaticBinaries
        ComponentScripts --> GuestImages
    end
    
    VersionsYAML --> BinariesScript
    VersionsYAML --> ComponentScripts
```

Sources: [Makefile:1-38](), [tools/packaging/kata-deploy/local-build/Makefile:1-223](), [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:1-140](), [versions.yaml:1-215]()

## Version Configuration

At the heart of the build system is the `versions.yaml` file, which defines all component versions, URLs, and dependencies. This single file ensures consistency across all builds and deployments, allowing the project to specify exact versions of all components in one place.

### Version File Structure

The `versions.yaml` is organized into several key sections:

```mermaid
flowchart TD
    VersionsYAML["versions.yaml"] 
    
    subgraph "Section Categories"
        Assets["assets<br>(core components)"]
        Externals["externals<br>(third-party projects)"]
        Languages["languages<br>(programming languages)"]
    end
    
    subgraph "Example Asset Types"
        Hypervisors["hypervisor<br>(qemu, cloud_hypervisor, etc.)"]
        Images["image<br>(guest OS images)"]
        Initrds["initrd<br>(initial ramdisks)"]
        Kernels["kernel<br>(various configurations)"]
    end
    
    VersionsYAML --> Assets
    VersionsYAML --> Externals
    VersionsYAML --> Languages
    
    Assets --> Hypervisors
    Assets --> Images
    Assets --> Initrds
    Assets --> Kernels
```

Sources: [versions.yaml:67-215]()

Example entry from the `versions.yaml` file for the QEMU hypervisor:

```yaml
hypervisor:
  qemu:
    description: "VMM that uses KVM"
    url: "https://github.com/qemu/qemu"
    version: "v11.0.1"
```

Sources: [versions.yaml:83-86]()

The version file is used by all build scripts to determine which versions of components to build, where to fetch them from, and how to validate them.

## Build System Components

### Component Building

The build system handles a wide array of individual components. Each component typically has a dedicated build script located in `tools/packaging/static-build/`. The `kata-deploy-binaries.sh` script acts as the primary orchestrator, defining variables for each builder script such as `agent_builder`, `qemu_builder`, and `kernel_builder`. For example, the `kernel_builder` variable points to `tools/packaging/static-build/kernel/build.sh` [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:36](), which in turn calls `tools/packaging/kernel/build-kernel.sh` [tools/packaging/static-build/kernel/build.sh:20]().

For details, see [Component Building](#3.1).

Sources: [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:25-46](), [tools/packaging/static-build/kernel/build.sh:20]()

### OS Image Creation

Kata Containers requires specialized guest OS images (rootfs or initrd) for running containers. The `osbuilder` tooling is used to generate these images across multiple Linux distributions (Ubuntu, Mariner) and specialized variants like NVIDIA GPU or confidential guest images. The `build_image.sh` script [tools/packaging/guest-image/build_image.sh:1-222]() orchestrates the image creation process, leveraging the `osbuilder` Makefile [tools/osbuilder/Makefile]() to build different image types and variants.

For details, see [OS Image Creation](#3.2).

Sources: [versions.yaml:108-197](), [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:44-46](), [tools/packaging/guest-image/build_image.sh:1-222]()

### Versioning and Release Process

The release process is automated via GitHub Actions and orchestrated by release scripts. It relies on the `VERSION` file for the global project version and `versions.yaml` for component-specific pinning. The process includes building multi-arch static tarballs and publishing `kata-deploy` container images.

For details, see [Versioning and Release Process](#3.3).

Sources: [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:26-27](), [versions.yaml:1-11]()

## Build Process

The build process follows these general steps:

1.  Determine the component version from `versions.yaml`.
2.  Check if a cached build exists (optimization).
3.  Create or use a Docker build container with the necessary dependencies. This is handled by `kata-deploy-binaries-in-docker.sh` [tools/packaging/kata-deploy/local-build/kata-deploy-binaries-in-docker.sh:1-153]().
4.  Execute the component-specific build script.
5.  Create a tarball of the component.
6.  Store build artifacts.

### CI/CD Integration

The build system is heavily integrated with GitHub Actions. Workflows like `build-kata-static-tarball-amd64.yaml` define matrices for assets including `agent`, `kernel`, `qemu`, and `virtiofsd`, ensuring that every pull request and release is validated across architectures. The `tools/packaging/kata-deploy/local-build/Makefile` [tools/packaging/kata-deploy/local-build/Makefile:14-90]() defines the `BASE_TARBALLS` and `BASE_SERIAL_TARBALLS` variables, which list the components to be built for each architecture (e.g., `x86_64`, `aarch64`, `s390x`, `ppc64le`).

```mermaid
flowchart TD
    subgraph "CI Workflow [.github/workflows/]"
        AMD64["build-kata-static-tarball-amd64.yaml"]
        ARM64["build-kata-static-tarball-arm64.yaml"]
        S390X["build-kata-static-tarball-s390x.yaml"]
        PPC64LE["build-kata-static-tarball-ppc64le.yaml"]
    end
    
    subgraph "Build Matrix (Makefile targets)"
        AgentTarball["agent-tarball"]
        KernelTarball["kernel-tarball"]
        QemuTarball["qemu-tarball"]
VirtiofsdTarball["virtiofsd-tarball"]
ShimV2GoTarball["shim-v2-go-tarball"]
RootfsImageTarball["rootfs-image-tarball"]
    end
    
    AMD64 --> AgentTarball
    AMD64 --> KernelTarball
    ARM64 --> QemuTarball
    S390X --> VirtiofsdTarball
    PPC64LE --> ShimV2GoTarball
    AMD64 --> RootfsImageTarball
```

Sources: [tools/packaging/kata-deploy/local-build/Makefile:14-90](), [tools/packaging/kata-deploy/local-build/kata-deploy-binaries-in-docker.sh:1-153]()

## Build Artifacts

The build system produces several types of artifacts:

1.  **Component Tarballs**: Individual tarballs for each component (e.g., `kata-static-agent.tar.zst`). These are generated by the `kata-deploy-binaries.sh` script [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:204-234]() and stored in the `destdir` [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:73]().
2.  **Static Tarball**: A combined tarball with all components needed for deployment, named `kata-static.tar.zst` or `kata-go-static.tar.zst` [tools/packaging/kata-deploy/local-build/Makefile:197-209]().
3.  **OCI Images**: Container images used by `kata-deploy` to install the runtime on Kubernetes nodes.

Sources: [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:73-74](), [tools/packaging/kata-deploy/local-build/Makefile:197-209]()

## Customizing Builds

The build system supports customization through environment variables:

| Environment Variable | Purpose | Default/Example |
| :--- | :--- | :--- |
| `ARCH` | Target architecture | `uname -m` |
| `CONFIDENTIAL_GUEST` | Enable confidential guest support | `no` |
| `KERNEL_DEBUG_ENABLED` | Enable kernel debug symbols | `no` |
| `PUSH_TO_REGISTRY` | Push artifacts to a registry | `no` |
| `RUNTIME_CHOICE` | Select runtime to build (Go, Rust, or both) | `both` |
| `USE_DEVMAPPER` | Enable dm-verity (devicemapper) support | `no` |
| `AGENT_POLICY` | Enable agent policy feature | `yes` |
| `INIT_DATA` | Enable init data feature for agent | `yes` |

Sources: [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:48-70](), [src/agent/Makefile:29-59]()

---

