<!-- source: DeepWiki mcp.deepwiki.com · repo cjpais/Handy · page 8 Build and Deployment · fetched 2026-11-19 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.md](BUILD.md)
- [src-tauri/.gitignore](src-tauri/.gitignore)

</details>



This page provides a high-level overview of Handy's build system, local development workflow, package configuration, CI/CD deployment pipeline, and Nix packaging. Handy employs a multi-stage build process integrating a React/TypeScript frontend built with Vite and a Rust backend managed through Cargo, packaged together using Tauri [BUILD.md:1-12]().

For detailed instructions and technical depth, see the child pages:
- [Development Setup](#8.1) — Guide developers through environment setup: Bun, Rust, platform-specific dependencies
- [Build Configuration](#8.2) — Document Vite build, build.rs and catalog generation, Cargo profiles, Tauri bundling, NSIS installer
- [CI/CD Pipeline](#8.3) — Detail GitHub Actions workflows: build matrix, reusable build workflow, tests, Playwright, signing, releases
- [Nix Packaging](#8.4) — Document flake.nix build, bun lockfile vendoring in .nix/, helper scripts, NixOS/home-manager modules

---

## Development Setup

Local development requires core runtime tools including **Bun** for frontend dependency management and script running, **Rust** with Cargo for compiling the backend, and Tauri CLI integration [BUILD.md:5-12](). Platform-specific dependencies vary across macOS, Windows, and Linux (such as ALSA development libraries, WebKit dependencies, and Vulkan SDK headers for GPU acceleration) [BUILD.md:13-73]().

```mermaid
graph TD
    subgraph "Frontend_Toolchain"
        Bun["bun install"]
        Vite["vite dev"]
    end
    
    subgraph "Backend_Toolchain"
        Rustup["rustup (stable)"]
        Cargo["cargo build"]
    end
    
    subgraph "Bundler"
        TauriCLI["tauri dev / tauri build"]
    end
    
    Bun --> TauriCLI
    Rustup --> Cargo
    Cargo --> TauriCLI
    Vite --> TauriCLI
```

For complete platform-specific prerequisites, troubleshooting steps for common compilation issues (such as Windows path limits or macOS accessibility re-grants), see [Development Setup](#8.1).

Sources: [BUILD.md:5-89]()

---

## Build Configuration

Handy's compilation pipeline coordinates frontend assets and native libraries through structured configuration files. The frontend is compiled using Vite [BUILD.md:96-100](), while the Rust backend relies on `build.rs` scripts for tasks like embedding model catalogs and staging shared runtime libraries such as `transcribe-cpp` dependencies [src-tauri/.gitignore:9-13]().

```mermaid
graph TD
    subgraph "Source_Code"
        TS["TypeScript/React (src/)"]
        RS["Rust Backend (src-tauri/src/)"]
    end
    
    subgraph "Build_Steps"
        ViteBuild["vite build"]
        CargoBuild["cargo build & build.rs"]
    end
    
    subgraph "Artifacts"
        Dist["dist/"]
        Target["src-tauri/target/"]
        Bundles["tauri.conf.json Bundles"]
    end
    
    TS --> ViteBuild --> Dist
    RS --> CargoBuild --> Target
    Dist --> Bundles
    Target --> Bundles
```

For detailed explanations of Cargo profiles, Tauri bundling rules, and installer configurations (like NSIS for Windows), see [Build Configuration](#8.2).

Sources: [BUILD.md:96-103](), [src-tauri/.gitignore:9-13]()

---

## CI/CD Pipeline

Continuous Integration and Continuous Deployment are orchestrated via GitHub Actions workflows. A centralized reusable workflow handles dependency caching, cross-platform compilation across a 7-target matrix, tests, and artifact publishing [.github/workflows/build.yml:1-46]().

```mermaid
graph TD
    subgraph "Trigger_Workflows"
        Release["release.yml"]
        BuildTest["build-test.yml"]
        PRTest["pr-test-build.yml"]
    end
    
    subgraph "Reusable_Workflow"
        BuildYml["build.yml (Matrix Build)"]
    end
    
    subgraph "Artifact_Publishing"
        GitHubReleases["GitHub Releases"]
        ArtifactComments["PR Comments"]
    end
    
    Release --> BuildYml
    BuildTest --> BuildYml
    PRTest --> BuildYml
    BuildYml --> GitHubReleases
    BuildYml --> ArtifactComments
```

For deep dives into the build matrix, Playwright test runs, code signing via Azure Trusted Signing, and release generation, see [CI/CD Pipeline](#8.3).

Sources: [.github/workflows/build.yml:1-46](), [.github/workflows/release.yml:1-81]()

---

## Nix Packaging

To support reproducible environments and NixOS/home-manager users, Handy provides a complete Nix packaging layer. It uses automated helper scripts to vendor Bun lockfile dependencies into Nix expressions and ensures sandbox-compatible builds [.github/workflows/build.yml:101-180]().

For details on `flake.nix`, lockfile vendoring mechanisms, and NixOS module configurations, see [Nix Packaging](#8.4).

Sources: [.github/workflows/build.yml:101-180]()

---

