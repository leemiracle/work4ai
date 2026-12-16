<!-- source: DeepWiki mcp.deepwiki.com · repo jac3km4/redscript · page 8 Build and CI/CD · fetched 2026-11-16 -->

# Build and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/package.yml](.github/workflows/package.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [assets/macos/archive/launch_modded.sh](assets/macos/archive/launch_modded.sh)
- [assets/windows/archive/engine/config/base/scripts.ini](assets/windows/archive/engine/config/base/scripts.ini)
- [assets/windows/archive/r6/config/cybercmd/scc.toml](assets/windows/archive/r6/config/cybercmd/scc.toml)
- [crates/scc/cli/src/arguments.rs](crates/scc/cli/src/arguments.rs)
- [crates/scc/cli/src/capi.rs](crates/scc/cli/src/capi.rs)
- [scripts/package.ps1](scripts/package.ps1)
- [scripts/package.sh](scripts/package.sh)

</details>



This page documents the build system and continuous integration/continuous deployment (CI/CD) processes used in the redscript project. It covers the standard build process, profile-guided optimization builds, CI workflows, testing processes, and release procedures. For information about the configuration options and settings for redscript tools, see [Configuration and Settings](#7).

## Build System

The redscript project uses Cargo for building all components of the toolchain. The build system supports cross-platform compilation and generates multiple artifacts for different target platforms.

### Build Artifacts

**Build Process Overview**
```mermaid
flowchart TD
    A["cargo build --release"] --> B["Generate Platform Artifacts"]
    B --> C1["redscript-cli.exe / redscript-cli"]
    B --> C2["scc.exe / scc"]
    B --> C3["scc_lib.dll / libscc_lib.dylib / libscc_lib.so"]
    
    C3 --> D["C API for External Integration"]
    C2 --> E["CD Projekt Compatible CLI"]
    C1 --> F["Modern REDscript CLI"]
```

The build process generates the following key artifacts:

| Artifact | Purpose | Platforms |
|----------|---------|-----------|
| `redscript-cli` | Main CLI tool | Windows (.exe), macOS, Linux |
| `scc` | CD Projekt compatible compiler | Windows (.exe), macOS, Linux |
| `scc_lib` | Shared library for C API | Windows (.dll), macOS (.dylib), Linux (.so) |

Sources: [.github/workflows/package.yml:32-48](), [scripts/package.ps1:26-28](), [scripts/package.sh:30-38]()

### Cross-Platform Build Configuration

**Platform-Specific Build Matrix**
```mermaid
flowchart TD
    A["GitHub Actions Build Matrix"] --> B1["windows-latest"]
    A --> B2["macos-14"]
    
    B1 --> C1["scc.exe"]
    B1 --> C2["scc_lib.dll"] 
    B1 --> C3["redscript-cli.exe"]
    
    B2 --> D1["scc"]
    B2 --> D2["libscc_lib.dylib"]
    B2 --> D3["redscript-cli-aarch64-darwin"]
```

The build system uses GitHub Actions matrix strategy to build for multiple platforms simultaneously. Each platform produces platform-specific binaries with appropriate file extensions and naming conventions.

Sources: [.github/workflows/ci.yml:38-51](), [.github/workflows/package.yml:13-26]()

## CI Workflow

The CI system runs automatically on pull requests and pushes to version branches. It validates code quality, runs tests, and creates distributable packages.

### CI Trigger Configuration

**CI Workflow Triggers**
```mermaid
flowchart TD
    A1["push: branches: ['*.*.x']"] --> B["ci.yml Workflow"]
    A2["pull_request"] --> B
    
    B --> C["Parallel Job Execution"]
    C --> D1["check-format job"]
    C --> D2["lint job"]
    C --> D3["test job"] 
    C --> D4["package job"]
```

The CI workflow is triggered by:
- Pushes to branches matching `*.*.x` pattern (version branches)
- Any pull request to the repository

Sources: [.github/workflows/ci.yml:3-6]()

### CI Job Pipeline

**Detailed CI Job Flow**
```mermaid
flowchart TD
    subgraph "check-format"
        A1["ubuntu-latest"] --> A2["rustup toolchain install nightly"]
        A2 --> A3["cargo +nightly fmt --all --check"]
    end
    
    subgraph "lint"
        B1["windows-latest"] --> B2["rustup toolchain install stable"]
        B2 --> B3["Swatinem/rust-cache@v2"]
        B3 --> B4["cargo clippy --all-features -D warnings"]
    end
    
    subgraph "test"
        C1["windows-latest"] --> C2["rustup toolchain install stable"]
        C2 --> C3["Swatinem/rust-cache@v2"]
        C3 --> C4["cargo test --all-features"]
    end
    
    subgraph "package"
        D1["package.yml reusable workflow"] --> D2["Matrix: windows-latest, macos-14"]
        D2 --> D3["Build artifacts for each platform"]
    end
```

| Job | Platform | Purpose | Key Commands |
|-----|----------|---------|--------------|
| `check-format` | ubuntu-latest | Code formatting validation | `cargo +nightly fmt --all --check` |
| `lint` | windows-latest | Static analysis with Clippy | `cargo clippy --all-features -D warnings` |
| `test` | windows-latest | Run test suite | `cargo test --all-features` |
| `package` | Matrix (Windows/macOS) | Build release artifacts | Calls `package.yml` workflow |

Sources: [.github/workflows/ci.yml:9-51]()

### Rust Toolchain Configuration

The CI uses different Rust toolchain configurations for different jobs:
- **Formatting**: Nightly toolchain with `rustfmt` component
- **Linting/Testing**: Stable toolchain with `clippy` component
- **Caching**: `Swatinem/rust-cache@v2` for dependency caching

Sources: [.github/workflows/ci.yml:14-33]()

## Packaging and Deployment

The packaging system creates cross-platform distributable artifacts through reusable workflows and platform-specific scripts.

### Package Workflow Architecture

**Reusable Package Workflow Structure**
```mermaid
flowchart TD
    A["package.yml (reusable workflow)"] --> B["Matrix Strategy"]
    B --> C1["windows-latest + suffix: windows"]
    B --> C2["macos-14 + suffix: macos"]
    
    C1 --> D1["scripts/package.ps1"]
    C2 --> D2["scripts/package.sh"]
    
    D1 --> E1["redscript-$tag-windows.zip"]
    D2 --> E2["redscript-$tag-macos.zip"]
    
    E1 --> F["actions/upload-artifact@v4"]
    E2 --> F
```

The `package.yml` workflow accepts input parameters:
- `os`: Target operating system (`windows-latest` or `macos-14`)
- `suffix`: Platform suffix for archive naming (`windows` or `macos`)
- `tag`: Version tag for naming artifacts

Sources: [.github/workflows/package.yml:2-12]()

### Platform-Specific Packaging

**Windows Packaging Process (package.ps1)**
```mermaid
flowchart TD
    A["package.ps1 -archiveName $ARCHIVE_NAME"] --> B["Validate scc.exe exists"]
    B --> C["Create staging directory: $RUNNER_TEMP/redscript-archive"]
    C --> D["Create tools directory: engine/tools"]
    D --> E1["Copy assets/windows/archive/* to staging"]
    D --> E2["Copy scc.exe to engine/tools"]
    D --> E3["Copy scc_lib.dll to engine/tools"]
    D --> E4["Copy redscript-cli.exe to working dir"]
    E1 --> F["Compress-Archive to create .zip"]
    E2 --> F
    E3 --> F
    E4 --> F
```

**Unix Packaging Process (package.sh)**
```mermaid
flowchart TD
    A["package.sh <archive_name>"] --> B["Validate scc exists"]
    B --> C["Create staging directory: $temp_dir/redscript-archive"]
    C --> D["Create tools directory: engine/tools"]
    D --> E1["Copy scc to engine/tools"]
    D --> E2["Copy platform-specific shared library"]
    E2 --> F1["macOS: libscc_lib.dylib + assets/macos/archive/*"]
    E2 --> F2["Linux: libscc_lib.so"]
    F1 --> G1["redscript-cli-aarch64-darwin"]
    F2 --> G2["redscript-cli-x86_64-linux-gnu"]
    G1 --> H["zip -r archive"]
    G2 --> H
```

### Platform Asset Structure

The packaging process includes platform-specific assets:

| Platform | Assets Location | Shared Library | CLI Binary Name |
|----------|----------------|----------------|-----------------|
| Windows | `assets/windows/archive/*` | `scc_lib.dll` | `redscript-cli.exe` |
| macOS | `assets/macos/archive/*` | `libscc_lib.dylib` | `redscript-cli-aarch64-darwin` |
| Linux | None | `libscc_lib.so` | `redscript-cli-x86_64-linux-gnu` |

**Asset Integration Example (macOS)**
```mermaid
flowchart TD
    A["assets/macos/archive/launch_modded.sh"] --> B["Game launch script"]
    B --> C["Calls engine/tools/scc -compile"]
    C --> D["Launches Cyberpunk2077.app"]
```

Sources: [scripts/package.ps1:17-33](), [scripts/package.sh:22-42](), [assets/macos/archive/launch_modded.sh:4-7]()

### Artifact Upload Configuration

The packaging workflow uploads multiple artifacts per platform:

```yaml
- redscript-cli.exe (Windows)
- redscript-cli-aarch64-darwin (macOS)  
- redscript-cli-x86_64-linux-gnu (Linux)
- redscript-$tag-$suffix.zip (Archive)
```

Sources: [.github/workflows/package.yml:39-48]()

### Release Automation

The release system automatically creates GitHub releases when version tags are pushed, with support for both stable and prerelease versions.

**Release Workflow Trigger Patterns**
```mermaid
flowchart TD
    A1["Tag: v[0-9]+.[0-9]+.[0-9]+"] --> B["release.yml Workflow"]
    A2["Tag: v[0-9]+.[0-9]+.[0-9]+-*"] --> B
    
    B --> C["package job (Matrix Build)"]
    C --> D1["windows-latest build"]
    C --> D2["macos-14 build"]
    
    D1 --> E["publish job"]
    D2 --> E
    
    E --> F["actions/download-artifact@v4"]
    F --> G["Prerelease Detection"]
    G --> H1["gh release create (regular)"]
    G --> H2["gh release create --prerelease"]
```

### Release Tag Processing

**Version Tag Classification Logic**
```mermaid
flowchart TD
    A["github.ref_name"] --> B["Tag Format Analysis"]
    B --> C{"Contains dash?"}
    C -->|No| D["Regular Release"]
    C -->|Yes| E["Prerelease"]
    
    D --> F["FLAGS=()"]
    E --> G["FLAGS+=(--prerelease)"]
    
    F --> H["gh release create $tag $ARTIFACTS"]
    G --> I["gh release create $tag --prerelease $ARTIFACTS"]
```

The release logic determines release type using bash pattern matching:
```bash
if echo ${{ github.ref_name }} | grep -E 'v[0-9]+\.[0-9]+\.[0-9]+-.+'; then
  FLAGS+=(--prerelease)
fi
```

### Release Artifact Collection

**Artifact Download and Publishing Flow**
```mermaid
flowchart TD
    A["actions/download-artifact@v4"] --> B["path: artifacts, merge-multiple: true"]
    B --> C["find ./artifacts -type f"]
    C --> D["ARTIFACTS variable"]
    D --> E["gh release create $tag $ARTIFACTS"]
    
    subgraph "Artifact Types"
        F1["redscript-$tag-windows.zip"]
        F2["redscript-$tag-macos.zip"] 
        F3["redscript-cli.exe"]
        F4["redscript-cli-aarch64-darwin"]
    end
    
    C --> F1
    C --> F2
    C --> F3
    C --> F4
```

The publish job:
1. Downloads all artifacts from the package job
2. Merges artifacts from multiple platforms
3. Scans for all files in the artifacts directory
4. Attaches all found artifacts to the GitHub release

Sources: [.github/workflows/release.yml:4-51]()

### Release Permissions and Security

The publish job requires specific GitHub permissions:
```yaml
permissions:
  contents: write
```

This allows the workflow to create releases and upload assets to the repository.

Sources: [.github/workflows/release.yml:32-33]()

## Build and CI/CD Relationship

The relationship between the build system and CI/CD processes ensures that code changes are properly validated, built, and released.

```mermaid
flowchart TD
    subgraph "Development"
        A["Code Changes"]
        A --> B1["Local Build"]
        A --> B2["Push to Repository"]
    end
    
    subgraph "CI/CD System"
        B2 --> C1["CI Workflow (pulls/pushes)"]
        B2 --> C2["Release Workflow (version tags)"]
        
        C1 --> D1["Validate (format, lint, test)"]
        C1 --> D2["Package"]
        
        C2 --> D3["Package"]
        C2 --> D4["Publish Release"]
    end
    
    D2 --> E1["Build Artifacts (CI)"]
    D3 --> E2["Release Artifacts"]
    D4 --> E3["Published GitHub Release"]
```

This integrated system ensures:

1. All code changes are automatically validated
2. Release builds are created consistently
3. Versioned releases are properly published and archived
4. Artifacts are easily accessible for distribution

Sources: [.github/workflows/ci.yml:1-42](), [.github/workflows/release.yml:1-41](), [.github/workflows/package.yml:1-27]()

---

