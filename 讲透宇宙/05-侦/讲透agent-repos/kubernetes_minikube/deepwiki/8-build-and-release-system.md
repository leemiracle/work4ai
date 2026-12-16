<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes/minikube · page 8 Build and Release System · fetched 2026-11-19 -->

# Build and Release System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [cmd/minikube/cmd/start_test.go](cmd/minikube/cmd/start_test.go)
- [deploy/iso/minikube-iso/package/crun-latest/Config.in](deploy/iso/minikube-iso/package/crun-latest/Config.in)
- [deploy/iso/minikube-iso/package/crun-latest/crun-latest.hash](deploy/iso/minikube-iso/package/crun-latest/crun-latest.hash)
- [deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk](deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk)
- [hack/kicbase_version/os-package-list.txt](hack/kicbase_version/os-package-list.txt)
- [pkg/drivers/kic/types.go](pkg/drivers/kic/types.go)
- [pkg/minikube/download/iso.go](pkg/minikube/download/iso.go)
- [site/content/en/docs/commands/start.md](site/content/en/docs/commands/start.md)
- [site/content/en/docs/tutorials/nvidia.md](site/content/en/docs/tutorials/nvidia.md)

</details>



This document explains the Minikube build and release system, which is responsible for compiling Minikube binaries, creating ISO images, managing dependencies, and releasing artifacts. It provides an overview of the build architecture, processes, and instructions for building Minikube components from source.

## Overview of the Build and Release System

Minikube's build and release system is primarily based on a Makefile that orchestrates the various build processes. It supports cross-compilation for 16+ platforms, ISO creation with Buildroot, KIC base image building, and automated release workflows.

### Build System Architecture

```mermaid
flowchart TD
    subgraph "Core Build System"
        MakefileOrch["Makefile
        (2391.09 importance)"]
        BuildTargets["Build Targets
        cross, exotic, retro"]
        BuildEnv["Build Environment
        BUILD_IMAGE, BUILD_DIR"]
        VersionMgmt["Version Management
        VERSION, ISO_VERSION, KIC_VERSION"]
    end

    subgraph "Build Outputs"
        MinikubeBinary["Minikube Binary
        out/minikube-{os}-{arch}"]
        ISOImages["ISO Images
        out/minikube-{arch}.iso"]
        KICBase["KIC Base Image
        gcr.io/k8s-minikube/kicbase-builds"]
        Addons["Addon Components
        storage-provisioner, gvisor-addon"]
        Packages["Distribution Packages
        .deb, .rpm, .exe installer"]
    end

    subgraph "Build Infrastructure"
        DockerBuild["Docker Container Builds
        BUILD_IMAGE=kube-cross"]
        CrossCompile["Cross-Compilation
        GOOS, GOARCH, GOARM"]
        BuildRootISO["Buildroot Integration
        BUILDROOT_BRANCH=2025.02"]
    end

    MakefileOrch --> BuildTargets
    MakefileOrch --> BuildEnv
    MakefileOrch --> VersionMgmt
    
    BuildTargets --> MinikubeBinary
    BuildTargets --> ISOImages
    BuildTargets --> KICBase
    BuildTargets --> Addons
    BuildTargets --> Packages
    
    BuildTargets --> DockerBuild
    BuildTargets --> CrossCompile
    BuildTargets --> BuildRootISO
```

Sources: [Makefile:1-203](), [Makefile:428-436]()

## Makefile Structure and Key Variables

The core of the build system is the Makefile at the repository root, which defines build targets, variables, and rules. Key variables include:

| Variable Category | Examples | Purpose | File Reference |
|-------------------|----------|---------|----------------|
| Version Information | `VERSION_MAJOR=1`, `VERSION_MINOR=37`, `VERSION_BUILD=0` | Define Minikube version numbers | [Makefile:16-20]() |
| Component Versions | `KUBERNETES_VERSION`, `KIC_VERSION`, `GO_VERSION=1.25.5` | Track component versions | [Makefile:22-38]() |
| ISO Configuration | `ISO_VERSION`, `BUILDROOT_BRANCH=2025.02` | Configure ISO build process | [Makefile:27-46]() |
| Docker Images | `BUILD_IMAGE=registry.k8s.io/build-image/kube-cross`, `ISO_BUILD_IMAGE` | Define Docker images for builds | [Makefile:61-63]() |
| Architecture Control | `GOOS`, `GOARCH`, `GOARM=7` | Control target platforms | [Makefile:91-93]() |
| Build Directories | `BUILD_DIR=$(PWD)/out` | Define output directories | [Makefile:95-96]() |
| Build Flags | `MINIKUBE_LDFLAGS`, `MINIKUBE_BUILD_TAGS` | Control linker and build options | [Makefile:129-147]() |

### Key Makefile Variables

```mermaid
flowchart TD
    subgraph "Version Management"
        VersionVars["VERSION_MAJOR=1
        VERSION_MINOR=37
        VERSION_BUILD=0
        VERSION=v1.37.0"]
        
        ComponentVersions["ISO_VERSION=v1.37.0-...
        KIC_VERSION (from pkg/drivers/kic/types.go)
        KUBERNETES_VERSION (from constants)"]
        
        GoVersion["GO_VERSION=1.25.5
        GO_K8S_VERSION_PREFIX=v1.35.0
        GOTOOLCHAIN=go1.25.5"]
    end
    
    subgraph "Build Infrastructure"
        BuildImages["BUILD_IMAGE=kube-cross
        ISO_BUILD_IMAGE=buildroot-image
        REGISTRY=gcr.io/k8s-minikube"]
        
        BuildPaths["BUILD_DIR=$(PWD)/out
        MINIKUBEFILES=./cmd/minikube/
        SOURCE_DIRS=cmd pkg deploy..."]
        
        ArchControl["GOOS (linux/darwin/windows)
        GOARCH (amd64/arm64/arm/...)
        GOARM=7"]
    end
    
    subgraph "Build Configuration"
        LDFlags["MINIKUBE_LDFLAGS
        -X k8s.io/minikube/pkg/version.version
        -X ...isoVersion
        -X ...gitCommitID"]
        
        BuildTags["MINIKUBE_BUILD_TAGS=libvirt_dlopen
        MINIKUBE_INTEGRATION_BUILD_TAGS"]
        
        Commit["COMMIT=git-rev-parse-HEAD
        COMMIT_SHORT=short-hash"]
    end
    
    VersionVars --> MakeTargets["Make Targets"]
    ComponentVersions --> MakeTargets
    GoVersion --> MakeTargets
    BuildImages --> MakeTargets
    BuildPaths --> MakeTargets
    ArchControl --> MakeTargets
    LDFlags --> MakeTargets
    BuildTags --> MakeTargets
    Commit --> MakeTargets
```

Sources: [Makefile:16-165]()

## Building Minikube Binaries

The Makefile provides targets for building the Minikube binary for various platforms and architectures.

### Main Binary Build Process

The main target for building the Minikube binary is `out/minikube$(IS_EXE)`, which compiles the Go source code into an executable:

```mermaid
flowchart TD
    SourceFiles["Source Files
    (Go Code + Assets)"]
    
    BuildTarget["out/minikube$(IS_EXE)
    Build Target"]
    
    DockerBuild["Docker-based Build
    (if BUILD_IN_DOCKER=y)"]
    
    NativeBuild["Native Go Build
    (if BUILD_IN_DOCKER=n)"]
    
    MinikubeBinary["Minikube Binary"]
    
    SourceFiles --> BuildTarget
    BuildTarget --> CheckBuildEnv["Check Build Environment"]
    CheckBuildEnv -->|"In Docker"| DockerBuild
    CheckBuildEnv -->|"Native"| NativeBuild
    DockerBuild --> MinikubeBinary
    NativeBuild --> MinikubeBinary
```

Sources: [Makefile:228-234](), [Makefile:277-284]()

### Cross-Compilation for Multiple Platforms

Minikube supports cross-compilation for 16+ platforms and architectures through specific targets. The build system uses Go's native cross-compilation capabilities combined with Docker-based builds for consistency.

#### Main Cross-Compilation Targets

| Target | Purpose | Output File |
|--------|---------|-------------|
| `minikube-linux-amd64` | Build for Linux x86 64-bit | `out/minikube-linux-amd64` |
| `minikube-linux-arm64` | Build for Linux ARM 64-bit | `out/minikube-linux-arm64` |
| `minikube-darwin-amd64` | Build for macOS x86 64-bit | `out/minikube-darwin-amd64` |
| `minikube-darwin-arm64` | Build for macOS ARM 64-bit | `out/minikube-darwin-arm64` |
| `minikube-windows-amd64.exe` | Build for Windows 64-bit | `out/minikube-windows-amd64.exe` |

#### Aggregate Build Targets

```
cross: minikube-linux-amd64 minikube-darwin-amd64 minikube-windows-amd64.exe
exotic: out/minikube-linux-arm out/minikube-linux-arm64 out/minikube-linux-ppc64le out/minikube-linux-s390x
retro: out/minikube-linux-386 out/minikube-linux-armv6
```

The build process uses pattern rules to generate platform-specific binaries from Go source:

```mermaid
flowchart TD
    SourceFiles["Source Files
    cmd/minikube/*.go
    pkg/**/*.go
    ASSET_FILES"]
    
    PatternRule["Pattern Rule
    out/minikube-%: $(SOURCE_FILES)"]
    
    CheckDocker["Check
    MINIKUBE_BUILD_IN_DOCKER"]
    
    DockerBuild["Docker Build
    docker run BUILD_IMAGE
    /usr/bin/make $@"]
    
    NativeBuild["Native Go Build
    GOOS=... GOARCH=... GOARM=...
    go build -tags ... -ldflags ..."]
    
    OutputBinary["Output Binary
    out/minikube-{os}-{arch}"]
    
    SourceFiles --> PatternRule
    PatternRule --> CheckDocker
    CheckDocker -->|"MINIKUBE_BUILD_IN_DOCKER=y"| DockerBuild
    CheckDocker -->|"MINIKUBE_BUILD_IN_DOCKER=n"| NativeBuild
    DockerBuild --> OutputBinary
    NativeBuild --> OutputBinary
```

Sources: [Makefile:251-271](), [Makefile:428-436]()

## ISO Building Process

The ISO building process creates bootable images for Minikube's VM drivers (KVM, VirtualBox, Hyperkit, etc.). It uses Buildroot to create custom Linux distributions with the necessary container runtime components.

### ISO Build Workflow

```mermaid
flowchart TD
    subgraph "ISO Build Targets"
        ISOTargetAMD64["minikube-iso-amd64
        (x86_64)"]
        ISOTargetARM64["minikube-iso-arm64
        (aarch64)"]
    end
    
    subgraph "Build Preparation"
        CloneBuildroot["Clone Buildroot
        git clone buildroot
        BUILDROOT_BRANCH=2025.02"]
        
        PrepareArch["Prepare Architecture
        iso-prepare-{arch}
        Set VERSION_JSON
        Copy Config.in.tmpl"]
        
        ConfigDefconfig["Load defconfig
        minikube_{arch}_defconfig"]
    end
    
    subgraph "Buildroot Compilation"
        HostPython["Build host-python3"]
        
        BuildComponents["Build All Components
        - Linux kernel
        - Container runtimes
        - System utilities"]
        
        CreateISO["Create ISO Image
        - x86_64: rootfs.iso9660
        - aarch64: boot.iso (EFI)"]
    end
    
    subgraph "Output"
        FinalAMD64["out/minikube-amd64.iso"]
        FinalARM64["out/minikube-arm64.iso"]
    end
    
    ISOTargetAMD64 --> CloneBuildroot
    ISOTargetARM64 --> CloneBuildroot
    CloneBuildroot --> PrepareArch
    PrepareArch --> ConfigDefconfig
    ConfigDefconfig --> HostPython
    HostPython --> BuildComponents
    BuildComponents --> CreateISO
    CreateISO --> FinalAMD64
    CreateISO --> FinalARM64
    
    subgraph "Key ISO Components"
        Docker["docker (28.4.0)"]
        Containerd["containerd"]
        CRIO["CRI-O"]
        Crun["crun (1.23.1)"]
        CNIPlugins["CNI plugins (1.8.0)"]
        AutoPause["auto-pause binary"]
    end
    
    BuildComponents -.includes.-> Docker
    BuildComponents -.includes.-> Containerd
    BuildComponents -.includes.-> CRIO
    BuildComponents -.includes.-> Crun
    BuildComponents -.includes.-> CNIPlugins
    BuildComponents -.includes.-> AutoPause
```

Sources: [Makefile:290-328](), [Makefile:334-341]()

### Buildroot Integration

Minikube uses Buildroot 2025.02 to create the ISO images. The process involves:

1. **Clone Buildroot**: Clone the specific Buildroot branch if not already present
   ```make
   buildroot:
       git clone --depth=1 --branch=$(BUILDROOT_BRANCH) https://github.com/buildroot/buildroot $(BUILD_DIR)/buildroot
   ```

2. **Prepare Architecture-Specific Configuration**: The `iso-prepare-%` target creates version files and copies architecture-specific configurations
   - Creates `version.json` with build information
   - Creates `/etc/VERSION` file in the ISO
   - Copies architecture-specific `Config.in` from templates

3. **Configure Buildroot**: Loads the appropriate defconfig file for the architecture

4. **Build Components**: Compiles all components including the Linux kernel, container runtimes (Docker, containerd, CRI-O), and utilities

5. **Create ISO Image**: 
   - For x86_64: Creates `rootfs.iso9660` (BIOS boot)
   - For aarch64: Creates `boot.iso` (EFI boot)

The build can be performed locally or in a Docker container using `ISO_BUILD_IMAGE`:

```make
out/minikube-%.iso:
    docker run --rm --workdir /mnt --volume $(CURDIR):/mnt:Z \
        --user $(shell id -u):$(shell id -g) --env HOME=/tmp --env IN_DOCKER=1 \
        $(ISO_BUILD_IMAGE) /bin/bash -lc '/usr/bin/make minikube-iso-$*'
```

Sources: [Makefile:303-328](), [Makefile:334-341](), [deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk:1-38]()

## Driver Building

Minikube supports multiple drivers, including KVM and Hyperkit. The build system includes targets for building these drivers.

```mermaid
flowchart TD
    DriversTarget["drivers Target"]
    
    HyperkitDriver["docker-machine-driver-hyperkit
    (macOS Hypervisor)"]
    
    KVMDriver["docker-machine-driver-kvm2
    (Linux KVM)"]
    
    DriversTarget --> HyperkitDriver
    DriversTarget --> KVMDriver
    
    subgraph "Hyperkit Driver Build"
        HyperkitSource["Hyperkit Source"]
        HyperkitBuild["Hyperkit Build (CGO)"]
        HyperkitOut["out/docker-machine-driver-hyperkit"]
    end
    
    HyperkitDriver --> HyperkitSource
    HyperkitSource --> HyperkitBuild
    HyperkitBuild --> HyperkitOut
    
    subgraph "KVM Driver Build"
        KVMSource["KVM Source"]
        KVMBuild["KVM Build"]
        KVMOut["out/docker-machine-driver-kvm2"]
    end
    
    KVMDriver --> KVMSource
    KVMSource --> KVMBuild
    KVMBuild --> KVMOut
```

Sources: [Makefile:364-367](), [Makefile:654-665](), [Makefile:840-845]()

## Addon Management

The build system includes targets for building and managing addons, such as storage provisioners and GVisor.

```mermaid
flowchart TD
    AddonTargets["Addon Build Targets"]
    
    StorageProvisioner["storage-provisioner-image"]
    GVisorAddon["gvisor-addon-image"]
    
    AddonTargets --> StorageProvisioner
    AddonTargets --> GVisorAddon
    
    subgraph "Storage Provisioner"
        SPSource["Storage Provisioner Source"]
        SPBuild["Build Binary"]
        SPDocker["Docker Image Build"]
        SPOut["storage-provisioner Image"]
    end
    
    StorageProvisioner --> SPSource
    SPSource --> SPBuild
    SPBuild --> SPDocker
    SPDocker --> SPOut
    
    subgraph "GVisor Addon"
        GVSource["GVisor Source"]
        GVBuild["Build Binary"]
        GVDocker["Docker Image Build"]
        GVOut["gvisor-addon Image"]
    end
    
    GVisorAddon --> GVSource
    GVSource --> GVBuild
    GVBuild --> GVDocker
    GVDocker --> GVOut
```

Sources: [Makefile:713-718](), [Makefile:800-807](), [Makefile:812-814]()

## KIC Base Image Building

The Kubernetes in Container (KIC) base image is a critical component for Docker and Podman drivers. It's based on Ubuntu Jammy and contains all necessary components to run Kubernetes in a container. The base image version is defined in [pkg/drivers/kic/types.go:27]().

### KIC Base Image Architecture

```mermaid
flowchart TD
    subgraph "KIC Image Configuration"
        KICVersion["KIC_VERSION=v0.0.48-...
        (from pkg/drivers/kic/types.go)"]
        
        BaseImage["BaseImage
        gcr.io/k8s-minikube/kicbase-builds:...
        @sha256:1c173489..."]
        
        FallbackImages["FallbackImages
        docker.io/kicbase/build:..."]
    end
    
    subgraph "KIC Build Targets"
        LocalKICBase["local-kicbase
        Build local dev image"]
        
        LocalKICDebug["local-kicbase-debug
        Point code to local image"]
        
        BuildKICBase["build-kic-base-image
        Multi-arch build"]
        
        PushKICBase["push-kic-base-image
        Push to registries"]
    end
    
    subgraph "Local Development Build"
        KICDockerfile["deploy/kicbase/Dockerfile"]
        
        VersionJSON["VERSION_JSON
        with version info"]
        
        DockerBuild["docker build
        -t local/kicbase:$(KIC_VERSION)"]
        
        LocalTags["Tags:
        local/kicbase:latest
        local/kicbase:$(KIC_VERSION)
        local/kicbase:$(KIC_VERSION)-$(COMMIT_SHORT)"]
    end
    
    subgraph "Production Multi-arch Build"
        DockerBuildx["docker buildx build
        --platform $(KICBASE_ARCH)"]
        
        Architectures["KICBASE_ARCH
        linux/amd64,linux/arm64,
        linux/s390x,linux/arm,linux/ppc64le"]
        
        AutoPausePrebuilt["Build auto-pause
        for all architectures"]
        
        RegistryPush["Push to registries:
        gcr.io/k8s-minikube/kicbase-builds
        kicbase/stable"]
    end
    
    KICVersion --> LocalKICBase
    BaseImage --> BuildKICBase
    
    LocalKICBase --> KICDockerfile
    KICDockerfile --> VersionJSON
    VersionJSON --> DockerBuild
    DockerBuild --> LocalTags
    
    BuildKICBase --> DockerBuildx
    DockerBuildx --> Architectures
    
    PushKICBase --> AutoPausePrebuilt
    AutoPausePrebuilt --> DockerBuildx
    DockerBuildx --> RegistryPush
```

Sources: [Makefile:673-713](), [pkg/drivers/kic/types.go:25-35]()

### KIC Base Image Contents

The KIC base image includes:

| Component | Purpose | Reference |
|-----------|---------|-----------|
| Ubuntu Jammy base | Operating system foundation | [hack/kicbase_version/os-package-list.txt]() |
| Docker | Container runtime | [hack/kicbase_version/os-package-list.txt:39-40]() |
| containerd | Alternative container runtime | [hack/kicbase_version/os-package-list.txt:19]() |
| CRI-O | Kubernetes-native container runtime | [hack/kicbase_version/os-package-list.txt:22]() |
| CNI plugins | Networking plugins | [hack/kicbase_version/os-package-list.txt:20]() |
| crun | Lightweight OCI runtime | [hack/kicbase_version/os-package-list.txt:23]() |
| systemd | Init system | Various packages |

### Local Development Workflow

For local development and testing, use `local-kicbase` target:

```make
local-kicbase:
    touch deploy/kicbase/CHANGELOG
    docker build -f ./deploy/kicbase/Dockerfile \
        -t local/kicbase:$(KIC_VERSION) \
        --build-arg VERSION_JSON=$(VERSION_JSON) \
        --build-arg COMMIT_SHA=${VERSION}-$(COMMIT_NOQUOTES) \
        --cache-from $(KICBASE_IMAGE_GCR) .
    docker tag local/kicbase:$(KIC_VERSION) local/kicbase:latest
```

To point minikube code to use the local image, use `local-kicbase-debug` which modifies [pkg/drivers/kic/types.go]() to reference the local image.

Sources: [Makefile:683-693](), [pkg/drivers/kic/types.go:26-49]()

## Packaging and Distribution

The build system creates multiple distribution package formats for different platforms and package managers.

### Package Types and Targets

```mermaid
flowchart TD
    subgraph "Package Build Targets"
        DebsTarget["debs
        amd64 and arm64"]
        
        RpmsTarget["rpms
        x86_64 packages"]
        
        InstallerTarget["out/minikube-installer.exe
        Windows NSIS installer"]
        
        TarsTarget["cross-tars
        Compressed archives"]
    end
    
    subgraph "DEB Package Creation"
        DebBinary["out/minikube-linux-{arch}"]
        
        DebTemplate["installers/linux/deb/
        minikube_deb_template/"]
        
        DebControl["DEBIAN/control
        sed VERSION, REVISION, ARCH"]
        
        DebBuild["fakeroot dpkg-deb --build"]
        
        DebOutput["out/minikube_$(DEB_VERSION)-$(DEB_REVISION)_{arch}.deb
        Examples:
        - minikube_1.37.0-0_amd64.deb
        - minikube_1.37.0-0_arm64.deb"]
    end
    
    subgraph "RPM Package Creation"
        RpmBinary["out/minikube-linux-{arch}"]
        
        RpmTemplate["installers/linux/rpm/
        minikube_rpm_template/"]
        
        RpmSpec["minikube.spec
        sed VERSION, REVISION"]
        
        RpmBuild["rpmbuild -bb
        --target {arch}"]
        
        RpmOutput["out/minikube-$(RPM_VERSION)-$(RPM_REVISION).{arch}.rpm
        Example: minikube-1.37.0-0.x86_64.rpm"]
    end
    
    subgraph "Windows Installer"
        WinBinary["out/minikube-windows-amd64.exe"]
        
        NSISTemplate["installers/windows/
        minikube.nsi"]
        
        MakeNSIS["makensis
        with VERSION_MAJOR/MINOR/BUILD"]
        
        InstallerOutput["out/minikube-installer.exe"]
    end
    
    DebsTarget --> DebBinary
    DebBinary --> DebTemplate
    DebTemplate --> DebControl
    DebControl --> DebBuild
    DebBuild --> DebOutput
    
    RpmsTarget --> RpmBinary
    RpmBinary --> RpmTemplate
    RpmTemplate --> RpmSpec
    RpmSpec --> RpmBuild
    RpmBuild --> RpmOutput
    
    InstallerTarget --> WinBinary
    WinBinary --> NSISTemplate
    NSISTemplate --> MakeNSIS
    MakeNSIS --> InstallerOutput
```

Sources: [Makefile:545-636]()

### Package Version Management

Minikube uses semantic versioning with special handling for Debian and RPM packages:

- **DEB Version**: Uses `~` instead of `-` for alpha/beta delimiters (e.g., `1.37.0~beta.1`)
  - `DEB_VERSION = $(subst -,~,$(RAW_VERSION))`
  - `DEB_REVISION` for package iteration (default: 0)

- **RPM Version**: Uses same version as DEB
  - `RPM_VERSION = $(DEB_VERSION)`
  - `RPM_REVISION` for package iteration (default: 0)

### Tar Archives

The `cross-tars` target creates compressed archives for distribution:

```make
cross-tars: out/minikube-linux-amd64.tar.gz \
           out/minikube-windows-amd64.tar.gz \
           out/minikube-darwin-amd64.tar.gz
```

Each tar.gz includes the platform-specific binary and generates SHA512 checksums.

Sources: [Makefile:29-34](), [Makefile:610-622]()

## Dependency Management and Version Updates

Minikube has a sophisticated system for managing dependencies and version updates. It uses scripts in the `hack/update` directory to automate the process.

```mermaid
flowchart TD
    UpdateSystem["Update System"]
    
    GolangUpdate["update-golang-version"]
    GolintUpdate["update-golint-version"]
    DependencyUpdates["Other Dependency Updates"]
    
    UpdateSystem --> GolangUpdate
    UpdateSystem --> GolintUpdate
    UpdateSystem --> DependencyUpdates
    
    subgraph "Golang Version Update"
        FetchK8sGo["Fetch Kubernetes Go Version"]
        UpdateMakefile["Update Makefile GO_VERSION"]
        UpdateGoHash["Update go.hash for ISO"]
        UpdateWorkflows["Update GitHub Workflows"]
    end
    
    GolangUpdate --> FetchK8sGo
    FetchK8sGo --> UpdateMakefile
    UpdateMakefile --> UpdateGoHash
    UpdateMakefile --> UpdateWorkflows
    
    subgraph "Component Version Updates"
        CNIUpdate["CNI Plugins Update"]
        ContainerdUpdate["Containerd Update"]
        DockerUpdate["Docker Update"]
        AddonUpdates["Addon Image Updates"]
    end
    
    DependencyUpdates --> CNIUpdate
    DependencyUpdates --> ContainerdUpdate
    DependencyUpdates --> DockerUpdate
    DependencyUpdates --> AddonUpdates
```

Sources: [hack/update/golang_version/update_golang_version.go:17-162](), [hack/update/get_version/get_version.go:17-102]()

### Golang Version Updates

The `update-golang-version` target updates the Go version used for building Minikube. It:

1. Fetches the Go version used by Kubernetes
2. Updates the Makefile's `GO_VERSION` variable
3. Updates the Go hash file used for ISO builds
4. Updates GitHub workflow files

Sources: [hack/update/golang_version/update_golang_version.go:81-151]()

### Component Version Updates

Several scripts in the `hack/update` directory handle updates for different components:

- `update_ubuntu_version.go`: Updates the Ubuntu base image version for KIC
- `update_registry_version.go`: Updates the container registry version
- `update_kubectl_version.go`: Updates the kubectl image version
- And many others for various addons and components

Sources: [hack/update/ubuntu_version/update_ubuntu_version.go:17-64](), [hack/update/registry_version/update_registry_version.go:17-67](), [hack/update/kubectl_version/update_kubectl_version.go:17-66](), [hack/update/kindnetd_version/update_kindnetd_version.go:17-47]()

## Building Minikube from Source

This section provides instructions for building Minikube from source.

### Prerequisites

- Go (version as specified in the Makefile)
- Docker (for containerized builds)
- Make
- Git

### Basic Build

To build the Minikube binary for your current platform:

```bash
make
```

This will create the binary in the `out/` directory.

### Common Build Targets

| Target | Description |
|--------|-------------|
| `minikube-$(GOOS)-$(GOARCH)` | Build for specific OS and architecture |
| `cross` | Build for Linux, macOS, and Windows (amd64) |
| `integration` | Run integration tests |
| `test` | Run unit tests |
| `drivers` | Build hyperkit and kvm2 drivers |
| `minikube-iso-amd64` | Build ISO for amd64 architecture |
| `minikube-iso-arm64` | Build ISO for arm64 architecture |
| `debs` | Build Debian packages |

### Building with Docker

To build in a Docker container (useful for consistent build environments):

```bash
make BUILD_IN_DOCKER=y
```

This will use the appropriate build image specified in the Makefile.

Sources: [Makefile:196-205](), [Makefile:229-230]()

### Building the ISO

To build the Minikube ISO:

```bash
make minikube-iso-amd64  # for x86_64
make minikube-iso-arm64  # for ARM64
```

This will create ISO images in the `out/` directory.

Sources: [Makefile:303-328]()

## Testing the Build

The build system includes targets for testing:

```bash
make test            # Run unit tests
make integration     # Run integration tests
make functional      # Run functional tests
```

The integration tests output logs to `./out/testout_$(COMMIT_SHORT).txt` and can generate HTML reports with `make html_report`.

Sources: [Makefile:376-382](), [Makefile:395-408]()

## Conclusion

The Minikube build system is a comprehensive set of tools and scripts for building, testing, and packaging Minikube. It supports multiple platforms, architectures, and components, making it possible to build Minikube for a wide range of use cases.

The system is primarily based on Make, with support for Docker-based builds to ensure consistency. It includes sophisticated version management and dependency update mechanisms to keep Minikube up-to-date with the latest components.

---

