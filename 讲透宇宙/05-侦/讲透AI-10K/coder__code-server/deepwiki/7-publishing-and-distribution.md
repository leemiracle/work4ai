<!-- source: DeepWiki mcp.deepwiki.com · repo coder/code-server · page 7 Publishing and Distribution · fetched 2026-11-19 -->

# Publishing and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [ci/steps/docker-buildx-push.sh](ci/steps/docker-buildx-push.sh)

</details>



This page provides an overview of how code-server is published and distributed across multiple channels including npm, Docker registries, GitHub Releases, and package managers. The publishing process is automated through GitHub Actions workflows that coordinate artifact creation, version management, and publication to various distribution platforms.

For information about building the release artifacts, see [Build and Release Process](#4). For details on installation methods from a user perspective, see [Installation and Deployment](#5). This page focuses on the maintainer perspective of publishing releases.

## Distribution Channels

code-server is distributed through multiple channels to support various deployment scenarios:

| Channel | Platform | Automation | Update Method |
|---------|----------|------------|---------------|
| npm | npmjs.org | Automated via [.github/workflows/publish.yaml:23-53]() | Published via `npm publish` in the `release` directory |
| Docker | Docker Hub, GHCR | Automated via [.github/workflows/publish.yaml:100-139]() | Built via `npm run publish:docker` |
| GitHub Releases | github.com | Automated via [.github/workflows/release.yaml]() | Workflow creates draft releases with artifacts |
| System Packages | .deb, .rpm, .tar.gz | Automated via [.github/workflows/release.yaml]() | Generated via `nfpm` and attached to releases |
| AUR | Arch User Repository | Semi-automated via [.github/workflows/publish.yaml:54-99]() | Opens PR to `coder/code-server-aur` |

**Sources:** [.github/workflows/publish.yaml:1-139](), [.github/workflows/release.yaml:1-133]()

## Publishing Workflow

The publishing process follows a two-phase approach: release preparation (artifact generation) and publication (distribution).

### Release Lifecycle Diagram
This diagram maps the high-level stages to the specific GitHub Action jobs and scripts responsible for them.

```mermaid
graph TB
    subgraph "Phase 1: Release Preparation (.github/workflows/release.yaml)"
        Trigger[["workflow_dispatch<br/>(Manual Trigger)"]]
        
        subgraph "Platform Jobs"
            Linux["package-linux<br/>(x64, arm64)"]
            MacOS["package-macos<br/>(x64, arm64)"]
        end
        
        BuildSteps["npm run build<br/>npm run build:vscode"]
        ReleaseCmd["npm run release"]
        PackageCmd["npm run package<br/>(uses nfpm)"]
        DraftRelease["softprops/action-gh-release<br/>(Draft Release)"]
    end
    
    subgraph "Phase 2: Publication (.github/workflows/publish.yaml)"
        PublishRelease["Manually publish<br/>GitHub Release"]
        PublishWorkflow[["publish.yaml<br/>Triggered on 'released'"]]
        
        subgraph "Distribution Jobs"
            NPMJob["npm job<br/>(npm publish)"]
            DockerJob["docker job<br/>(publish:docker)"]
            AURJob["aur job<br/>(PR to code-server-aur)"]
        end
        
        NPMRegistry["npmjs.org"]
        DockerHub["Docker Hub + GHCR"]
        AURRepo["code-server-aur"]
    end
    
    Trigger --> Linux & MacOS
    Linux & MacOS --> BuildSteps
    BuildSteps --> ReleaseCmd
    ReleaseCmd --> PackageCmd
    PackageCmd --> DraftRelease
    
    DraftRelease -.->|"Maintainer Review"| PublishRelease
    PublishRelease --> PublishWorkflow
    
    PublishWorkflow --> NPMJob & DockerJob & AURJob
    
    NPMJob --> NPMRegistry
    DockerJob --> DockerHub
    AURJob --> AURRepo
```

**Sources:** [.github/workflows/release.yaml:1-133](), [.github/workflows/publish.yaml:1-139]()

## Release Artifact Generation

The release workflow generates platform-specific artifacts by bundling the code-server source with a built version of VS Code.

### Artifact Assembly Logic
This diagram bridges the conceptual "Bundle" with the specific npm scripts and environment variables used in the CI environment.

```mermaid
graph LR
    subgraph "Input Components"
        SRC["Source Code<br/>(src/)"]
        VSC["VS Code Submodule<br/>(lib/vscode/)"]
    end
    
    subgraph "Build Commands"
        Build["npm run build"]
        BuildVSC["npm run build:vscode"]
        Release["npm run release<br/>(KEEP_MODULES=1)"]
    end
    
    subgraph "Packaging (nfpm)"
        NFPM["npm run package"]
    end
    
    subgraph "Final Artifacts"
        Tarball["package.tar.gz"]
        Deb["*.deb"]
        Rpm["*.rpm"]
    end
    
    SRC --> Build
    VSC --> BuildVSC
    Build & BuildVSC --> Release
    Release --> Tarball
    Release --> NFPM
    NFPM --> Deb & Rpm
```

1. **Building Source**: The workflow executes `npm run build` and `npm run build:vscode` to compile the TypeScript source and prepare the VS Code integration [.github/workflows/release.yaml:102-103]().
2. **Bundling**: The `npm run release` command aggregates these components into a distributable format. For platform-specific builds, `KEEP_MODULES=1` is set to preserve native modules [.github/workflows/release.yaml:124]().
3. **System Packaging**: The `package` script utilizes `nfpm` to generate Debian and RPM packages [.github/workflows/release.yaml:125]().
4. **Versioning**: The version is derived from the Git tag, stripping the `v` prefix and ensuring it aligns with the expected format [.github/workflows/release.yaml:72-77]().

**Sources:** [.github/workflows/release.yaml:66-78](), [.github/workflows/release.yaml:102-125]()

## Distribution-Specific Details

### NPM Publishing
The `npm` job in `publish.yaml` is responsible for distributing the platform-agnostic package. It downloads the `package.tar.gz` from the associated GitHub release, extracts it, and executes `npm publish --tag latest` [.github/workflows/publish.yaml:41-52]().

For details, see [NPM Publishing](#7.1).

### Docker Image Publishing
Docker images are built to support multi-architecture environments. The workflow uses `docker/setup-buildx-action` to enable cross-platform builds [.github/workflows/publish.yaml:113](). It pulls the previously generated `.deb` and `.rpm` packages to include them in the image layer [.github/workflows/publish.yaml:125-136](). The final push is handled by `npm run publish:docker`, which internally calls `docker buildx bake` [ci/steps/docker-buildx-push.sh:12]().

For details, see [Docker Image Publishing](#7.2).

### Release Management
Releases are initiated as drafts. The `release.yaml` workflow handles the heavy lifting of building across Linux (x64, arm64) and macOS (x64, arm64) [.github/workflows/release.yaml:26-198](). Once all artifacts are uploaded to the draft, a maintainer manually publishes the release on GitHub, which triggers the `publish.yaml` workflow [.github/workflows/publish.yaml:12-13]().

For details, see [Release Management](#7.3).

### AUR (Arch User Repository)
The AUR publication job automates the update of the Arch Linux package. It clones the `coder/code-server-aur` repository, updates the package version and checksums, and submits a Pull Request back to the AUR repository [.github/workflows/publish.yaml:54-98]().

**Sources:** [.github/workflows/publish.yaml:54-98](), [ci/steps/docker-buildx-push.sh:1-15]()

---

