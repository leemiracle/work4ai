<!-- source: DeepWiki mcp.deepwiki.com · repo rescript-lang/rescript · page 6 Development Workflow · fetched 2026-11-17 -->

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [lib_dev/paths.js](lib_dev/paths.js)
- [ninja/configure.py](ninja/configure.py)
- [packages/@rescript/runtime/.gitignore](packages/@rescript/runtime/.gitignore)
- [packages/@rescript/runtime/Stdlib_DataView.res](packages/@rescript/runtime/Stdlib_DataView.res)
- [packages/@rescript/runtime/Stdlib_DataView.resi](packages/@rescript/runtime/Stdlib_DataView.resi)
- [packages/@rescript/runtime/lib/.npmignore](packages/@rescript/runtime/lib/.npmignore)
- [packages/artifacts.json](packages/artifacts.json)
- [rewatch/.gitignore](rewatch/.gitignore)
- [scripts/buildNinjaBinary.js](scripts/buildNinjaBinary.js)
- [scripts/copyExes.js](scripts/copyExes.js)
- [scripts/updateArtifactList.js](scripts/updateArtifactList.js)

</details>



## Purpose and Scope

This page provides an overview of the complete development workflow for the ReScript compiler, from setting up a local development environment to building, testing, and releasing the compiler. It covers the high-level process and key tools used by contributors and maintainers.

For detailed information on specific aspects:
- CI/CD pipeline configuration and jobs: see [CI/CD Pipeline](#6.1)
- Local build instructions and dependencies: see [Building from Source](#6.2)
- Test suite architecture and running tests: see [Testing Infrastructure](#6.3)
- Release procedures and tagging: see [Release Process](#6.4)
- Version constraint system: see [Version Management](#6.5)

## Development Lifecycle Overview

The ReScript compiler development workflow follows a standard open-source model with automated CI/CD integration. The workflow progresses through local development, automated testing, artifact generation, and release distribution.

```mermaid
graph TB
    LocalDev["Local Development"]
    PushPR["Push/PR to GitHub"]
    CIBuild["CI Build Job<br/>.github/workflows/ci.yml"]
    Tests["Test Jobs<br/>test-syntax, test-analysis, etc"]
    ArtifactGen["Artifact Generation<br/>artifacts.json"]
    PkgPrNew["pkg-pr-new Preview<br/>NPM preview packages"]
    TagBuild["Tag Build<br/>v*.*.* tags"]
    NPMPublish["NPM Publish<br/>rescript package"]
    CDNUpload["CDN Upload<br/>Cloudflare R2"]
    
    LocalDev --> PushPR
    PushPR --> CIBuild
    CIBuild --> Tests
    CIBuild --> ArtifactGen
    Tests --> PkgPrNew
    ArtifactGen --> PkgPrNew
    
    PushPR --> TagBuild
    TagBuild --> NPMPublish
    TagBuild --> CDNUpload
    
    style CIBuild fill:#f9f9f9
    style Tests fill:#f9f9f9
    style TagBuild fill:#f9f9f9
```

**Development Lifecycle Flow**

Sources: [.github/workflows/ci.yml:1-724](), [CONTRIBUTING.md:471-488]()

## Development Environment

ReScript is a multi-language project requiring several toolchains:

| Component | Language | Build Tool | Purpose |
|-----------|----------|------------|---------|
| Compiler (`bsc`) | OCaml | `dune` | Core compilation engine |
| Build System (`rewatch`) | Rust | `cargo` | File watching and orchestration |
| Legacy Build (`ninja`) | C++ | Python bootstrap | Legacy build system |
| Runtime/Stdlib | ReScript | `rescript` (self-hosted) | Standard library |
| Scripts | JavaScript/Node.js | N/A | Build automation |

The primary dependencies are:
- Node.js v22+ and Yarn
- OCaml 5.0+ (managed via `opam`)
- Rust toolchain (version specified in `rewatch/Cargo.toml`)
- C++ compiler toolchain
- Python ≤ 3.11 (for ninja build)

Sources: [CONTRIBUTING.md:13-24](), [CONTRIBUTING.md:39-94]()

## Build System Architecture

The project uses GNU Make as the top-level build orchestrator, coordinating builds across multiple toolchains.

```mermaid
graph TB
    Makefile["Makefile<br/>Top-level orchestrator"]
    
    subgraph "Build Targets"
        CompilerTarget["compiler target<br/>dune build"]
        RewatchTarget["rewatch target<br/>cargo build"]
        NinjaTarget["ninja target<br/>python configure.py"]
        LibTarget["lib target<br/>yarn workspace build"]
    end
    
    subgraph "Build Tools"
        Dune["dune<br/>OCaml build"]
        Cargo["cargo<br/>Rust build"]
        PythonBootstrap["python configure.py<br/>ninja bootstrap"]
        YarnWorkspace["yarn workspace<br/>ReScript build"]
    end
    
    subgraph "Executables"
        BscExe["bsc.exe<br/>compiler binary"]
        RescriptExe["rescript.exe<br/>rewatch binary"]
        NinjaExe["ninja.exe<br/>legacy build"]
    end
    
    subgraph "Scripts"
        CopyExes["scripts/copyExes.js<br/>Copy to platform bin"]
        BuildNinja["scripts/buildNinjaBinary.js<br/>Build ninja"]
        UpdateArtifacts["scripts/updateArtifactList.js<br/>Update artifact list"]
    end
    
    Makefile --> CompilerTarget
    Makefile --> RewatchTarget
    Makefile --> NinjaTarget
    Makefile --> LibTarget
    
    CompilerTarget --> Dune
    RewatchTarget --> Cargo
    NinjaTarget --> PythonBootstrap
    LibTarget --> YarnWorkspace
    
    Dune --> BscExe
    Cargo --> RescriptExe
    PythonBootstrap --> NinjaExe
    
    BscExe --> CopyExes
    RescriptExe --> CopyExes
    NinjaExe --> CopyExes
    
    CopyExes --> UpdateArtifacts
    NinjaTarget -.-> BuildNinja
```

**Build System Component Relationships**

### Key Make Targets

The `Makefile` defines several high-level targets:

| Target | Dependencies | Description |
|--------|--------------|-------------|
| `build` | `compiler`, `rewatch`, `ninja` | Build all toolchain components |
| `compiler` | OCaml sources | Build OCaml compiler binaries via `dune` |
| `rewatch` | Rust sources | Build rewatch via `cargo` |
| `ninja` | C++ sources | Build ninja via Python bootstrap |
| `lib` | runtime sources, compiler | Build standard library |
| `test` | `lib`, `ninja` | Run all test suites |
| `artifacts` | `lib` | Update artifact list |

Build stamps are used to track incremental builds:
- `COMPILER_BUILD_STAMP = _build/log` - Dune build log
- `RUNTIME_BUILD_STAMP = packages/@rescript/runtime/.buildstamp` - Runtime build stamp
- `YARN_INSTALL_STAMP = .yarn/install-state.gz` - Yarn install state

Sources: [Makefile:1-255](), [Makefile:46-58](), [Makefile:62-162]()

### Platform-Specific Binary Handling

Executables are built for each platform and copied to platform-specific directories:

```mermaid
graph LR
    subgraph "Source Binaries"
        DuneBin["_build/install/default/bin/<br/>bsc, rescript-legacy, etc"]
        RewatchBin["rewatch/target/release/<br/>rescript"]
        NinjaBin["ninja/ninja"]
    end
    
    subgraph "Platform Directories"
        LinuxX64["packages/@rescript/linux-x64/bin/"]
        LinuxArm["packages/@rescript/linux-arm64/bin/"]
        DarwinX64["packages/@rescript/darwin-x64/bin/"]
        DarwinArm["packages/@rescript/darwin-arm64/bin/"]
        Win32["packages/@rescript/win32-x64/bin/"]
    end
    
    DuneBin --> CopyExesScript["scripts/copyExes.js<br/>--compiler"]
    RewatchBin --> CopyExesScript2["scripts/copyExes.js<br/>--rewatch"]
    NinjaBin --> CopyExesScript3["scripts/copyExes.js<br/>--ninja"]
    
    CopyExesScript --> LinuxX64
    CopyExesScript --> LinuxArm
    CopyExesScript --> DarwinX64
    CopyExesScript --> DarwinArm
    CopyExesScript --> Win32
```

**Platform Binary Distribution**

The `copyExes.js` script handles copying and stripping binaries to the appropriate platform directory based on the current OS and architecture.

Sources: [scripts/copyExes.js:1-82](), [Makefile:14-32](), [Makefile:126-142]()

## Testing Workflow

The project includes multiple test suites targeting different components:

| Test Suite | Command | Location | Purpose |
|------------|---------|----------|---------|
| Syntax Tests | `make test-syntax` | `tests/syntax_tests/` | Parser and printer tests |
| Mocha Tests | `node scripts/test.js -mocha` | `tests/tests/` | Runtime and stdlib tests |
| Build Tests | `node scripts/test.js -bsb` | `tests/build_tests/` | Build system integration |
| OUnit Tests | `node scripts/test.js -ounit` | `tests/ounit_tests/` | Compiler unit tests |
| Analysis Tests | `make test-analysis` | `tests/analysis_tests/` | Static analysis tools |
| GenType Tests | `make test-gentype` | `tests/gentype_tests/` | TypeScript generation |
| Rewatch Tests | `make test-rewatch` | `rewatch/tests/` | Rewatch integration |

All tests can be run with `make test-all`.

Sources: [CONTRIBUTING.md:213-246](), [Makefile:165-198]()

## Continuous Integration

The CI pipeline is defined in `.github/workflows/ci.yml` and runs on GitHub Actions. It uses a matrix build strategy to compile and test across multiple platforms and architectures.

### Build Matrix

The `build-compiler` job builds on:
- Ubuntu 24.04 x64 (Linux x64, with static linking)
- Ubuntu 24.04 ARM (Linux ARM64, builds playground)
- macOS 15 Intel (Darwin x64)
- macOS 15 ARM (Darwin ARM64)
- Windows 2025 (Win32 x64)

Each matrix configuration specifies:
- `ocaml_compiler` - OCaml version and compiler options
- `node-target` - npm package platform identifier
- `rust-target` - Rust target triple
- Flags for artifact uploads and special builds (playground, benchmarks)

Sources: [.github/workflows/ci.yml:24-63]()

### CI Job Flow

```mermaid
graph TB
    subgraph "build-compiler Job"
        Checkout["Checkout code"]
        SetupNode["Setup Node.js"]
        YarnInstall["yarn install"]
        BuildRewatch["Build rewatch<br/>cargo build"]
        SetupOCAML["Setup OCaml<br/>opam install"]
        BuildCompiler["Build compiler<br/>dune build"]
        BuildNinja["Build ninja<br/>python configure.py"]
        SyntaxTests["Syntax tests<br/>./scripts/test_syntax.sh"]
        BuildRuntime["Build runtime<br/>yarn workspace build"]
        RunTests["Run tests<br/>node scripts/test.js"]
        UploadArtifacts["Upload artifacts<br/>actions/upload-artifact"]
    end
    
    subgraph "Dependent Jobs"
        PkgPrNew["pkg-pr-new<br/>Preview packages"]
        TestInstall["test-installation-*<br/>Installation tests"]
        TestRewatch["test-integration-rewatch<br/>Integration tests"]
        Publish["publish<br/>NPM release (tags only)"]
        ApiDocs["api-docs<br/>Doc generation"]
    end
    
    Checkout --> SetupNode
    SetupNode --> YarnInstall
    YarnInstall --> BuildRewatch
    BuildRewatch --> SetupOCAML
    SetupOCAML --> BuildCompiler
    BuildCompiler --> BuildNinja
    BuildNinja --> SyntaxTests
    SyntaxTests --> BuildRuntime
    BuildRuntime --> RunTests
    RunTests --> UploadArtifacts
    
    UploadArtifacts --> PkgPrNew
    UploadArtifacts --> ApiDocs
    PkgPrNew --> TestInstall
    PkgPrNew --> TestRewatch
    TestInstall --> Publish
    TestRewatch --> Publish
```

**CI Pipeline Job Dependencies**

### Caching Strategy

The CI uses aggressive caching to speed up builds:

1. **OPAM Environment Cache** (`opam-env-v8-*`) - Caches OCaml compiler and OPAM packages
2. **Rewatch Build Cache** (`rewatch-build-v3-*`) - Caches Rust compilation artifacts
3. **Compiler Build State** (`compiler-build-state-v1-*`) - Caches dune build directory
4. **Ninja Build Cache** (`ninja-build-v2-*`) - Caches ninja binary

Cache keys include hashes of relevant source files and dependencies to ensure correctness.

Sources: [.github/workflows/ci.yml:108-147](), [.github/workflows/ci.yml:162-210](), [.github/workflows/ci.yml:255-294](), [.github/workflows/ci.yml:299-305]()

## Artifact Management

Build artifacts are tracked and validated to ensure consistent package contents across releases.

### Artifact List

The `packages/artifacts.json` file maintains a manifest of all files included in the `rescript` and `@rescript/runtime` npm packages. This list is automatically generated by `scripts/updateArtifactList.js` which uses `yarn pack --dry-run` to determine which files would be included.

Key artifact categories:

| Category | Examples | Package |
|----------|----------|---------|
| CLI Scripts | `cli/bsc.js`, `cli/rescript.js` | `rescript` |
| Binaries | Platform-specific executables (via optionalDependencies) | `@rescript/*-*` |
| Runtime JS | `lib/js/*.js`, `lib/es6/*.js` | `@rescript/runtime` |
| Compiled Modules | `lib/ocaml/*.cmi`, `lib/ocaml/*.cmj` | `@rescript/runtime` |
| Source Files | `lib/ocaml/*.res`, `lib/ocaml/*.resi` | `@rescript/runtime` |
| Configuration | `docs/docson/build-schema.json` | `rescript` |

The CI validates this list to catch inadvertent file additions or removals:

```bash
node ./scripts/updateArtifactList.js
git diff --exit-code packages/artifacts.json
```

Sources: [packages/artifacts.json:1-1050](), [scripts/updateArtifactList.js:1-66](), [.github/workflows/ci.yml:494-497](), [CONTRIBUTING.md:154-159]()

## Release Distribution

### Preview Releases (pkg.pr.new)

For every PR and push, the CI generates preview packages via `pkg.pr.new`. After the `build-compiler` job completes and uploads artifacts, the `pkg-pr-new` job:

1. Downloads all platform artifacts
2. Moves them into the appropriate package directories using `.github/workflows/moveArtifacts.sh`
3. Validates the artifact list
4. Publishes to pkg.pr.new

Preview packages can be installed with:
```bash
npm i "https://pkg.pr.new/rescript-lang/rescript@<commit-sha>"
```

Sources: [.github/workflows/ci.yml:471-502](), [CONTRIBUTING.md:489-509]()

### Production Releases (npm)

When a version tag (e.g., `v12.0.0`) is pushed:

1. The same build and test pipeline runs
2. Playground bundle is uploaded to Cloudflare R2 CDN
3. All platform-specific packages and the main `rescript` package are published to npm with tag `ci`
4. Manual step: Tag packages as `latest` or `next` using `./scripts/npmRelease.js`
5. Website playground is updated via webhook

The release artifacts include:
- Main package: `rescript@x.y.z`
- Platform packages: `@rescript/linux-x64@x.y.z`, etc.
- Playground compiler: Uploaded to Cloudflare R2

Sources: [.github/workflows/ci.yml:687-724](), [CONTRIBUTING.md:472-488]()

### API Documentation

When `generate_api_docs: true` (currently on Ubuntu ARM runner), the CI:

1. Generates API docs via `yarn apidocs:generate`
2. Uploads to artifacts
3. Separate `api-docs` job downloads and commits to `rescript-lang/rescript-lang.org` repo

This keeps the documentation website in sync with the latest compiler release.

Sources: [.github/workflows/ci.yml:459-469](), [.github/workflows/ci.yml:503-550]()

## Key Scripts and Tools

### Build Scripts

| Script | Purpose | Usage |
|--------|---------|-------|
| `scripts/copyExes.js` | Copy binaries to platform directories | `node scripts/copyExes.js --compiler` |
| `scripts/buildNinjaBinary.js` | Build ninja via Python bootstrap | Called by `make ninja` |
| `scripts/updateArtifactList.js` | Update artifact manifest | `make artifacts` |

### Test Scripts

| Script | Purpose | Usage |
|--------|---------|-------|
| `scripts/test.js` | Run compiler and runtime tests | `node scripts/test.js -all` |
| `scripts/test_syntax.sh` | Run syntax parser tests | `./scripts/test_syntax.sh` |

### Configuration Files

| File | Purpose |
|------|---------|
| `yarn.config.cjs` | Yarn constraints for version management |
| `.nvmrc` | Node.js version requirement |
| `rewatch/rust-toolchain.toml` | Rust toolchain version |
| `rewatch/Cargo.toml` | Rust dependencies and metadata |
| `dune-project` | OCaml build configuration |

Sources: [scripts/copyExes.js:1-82](), [scripts/buildNinjaBinary.js:1-20](), [scripts/updateArtifactList.js:1-66](), [Makefile:1-255]()

## Development Tips

### Building Locally

The standard workflow for local development:

```bash
# Full build
make build        # Build compiler, rewatch, ninja
make lib          # Build runtime/stdlib
make test         # Run all tests

# Incremental builds
make compiler     # Rebuild compiler only
make rewatch      # Rebuild rewatch only
```

### Testing Changes

```bash
# Test a single file
make lib
./cli/bsc.js myTestFile.res

# Link local build to test project
make artifacts
npm link
cd myProject && npm link rescript
```

### Using Custom Compiler

Set `RESCRIPT_BSC_EXE` to test local compiler with existing ReScript installation:

```bash
export RESCRIPT_BSC_EXE=/path/to/rescript/packages/@rescript/darwin-arm64/bin/bsc.exe
npx rescript build
```

Sources: [CONTRIBUTING.md:104-212]()

---

