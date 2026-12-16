<!-- source: DeepWiki mcp.deepwiki.com · repo wazero/wazero · page 7 Development · fetched 2026-11-17 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/clear_cache.yaml](.github/workflows/clear_cache.yaml)
- [.github/workflows/commit.yaml](.github/workflows/commit.yaml)
- [.github/workflows/examples.yaml](.github/workflows/examples.yaml)
- [.github/workflows/integration.yaml](.github/workflows/integration.yaml)
- [.github/workflows/internal-images.yml](.github/workflows/internal-images.yml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [internal/integration_test/stdlibs/bench_test.go](internal/integration_test/stdlibs/bench_test.go)

</details>



This page provides an overview of wazero's development infrastructure for contributors and maintainers. It covers the build system, testing strategy, CI/CD pipelines, and release process used to ensure wazero remains stable, portable, and performant across multiple platforms and toolchains.

For detailed information about specific subsystems:
- Build system details and Makefile targets: see [Build System](#7.1)
- Testing infrastructure and organization: see [Testing Infrastructure](#7.2)
- Release creation and distribution: see [Release Process](#7.3)

## Development Infrastructure Overview

wazero's development infrastructure is designed to validate functionality across a comprehensive matrix of platforms, Go versions, and WebAssembly toolchains. The system uses GitHub Actions for CI/CD, GNU Make for build orchestration, and multiple language toolchains to validate interoperability.

**Key Development Principles:**
- **Zero Dependencies**: All tests must pass in Docker scratch containers to validate the zero-dependency claim [.github/workflows/commit.yaml:110-177]().
- **Platform Portability**: Tests run on amd64, arm64, and riscv64 architectures across Linux, macOS, Windows, and BSD variants [.github/workflows/commit.yaml:63-78]().
- **Toolchain Compatibility**: Examples validate compatibility with TinyGo, Zig, Rust, Emscripten, and AssemblyScript [.github/workflows/examples.yaml:84-104]().
- **Multi-Version Support**: Test against current and previous Go versions (Go 1.26 and 1.25 as of current configuration) [.github/workflows/commit.yaml:75-78]().

### Infrastructure to Code Association

The following diagram bridges the high-level CI/CD concepts to the specific workflow files and Makefile targets that implement them.

Title: Infrastructure Mapping
```mermaid
graph TB
    subgraph "Version Control"
        GitRepo["git repository<br/>github.com/wazero/wazero"]
    end
    
    subgraph "Build Orchestration"
        Makefile["Makefile<br/>Build targets & recipes"]
        GoMod["go.mod<br/>Go version: 1.25.0"]
    end
    
    subgraph "CI/CD Workflows"
        CommitYAML[".github/workflows/commit.yaml<br/>Unit tests, spec tests, fuzz"]
        IntegrationYAML[".github/workflows/integration.yaml<br/>Zig stdlib, Go WASIP1, wasi-testsuite"]
        ExamplesYAML[".github/workflows/examples.yaml<br/>Multi-language examples"]
        ReleaseYAML[".github/workflows/release.yaml<br/>CLI distribution"]
    end
    
    subgraph "Test Suites"
        UnitTests["go test ./...<br/>Package-level tests"]
        SpecTests["internal/integration_test/spectest/<br/>WebAssembly spec conformance"]
        IntegrationTests["internal/integration_test/stdlibs/<br/>Language stdlib benchmarks"]
        FuzzTests["internal/integration_test/fuzz/<br/>Differential fuzzing"]
        ExampleTests["examples/*, imports/*/example/<br/>Real-world usage validation"]
    end
    
    subgraph "Artifacts"
        BinaryArtifacts["dist/wazero_VERSION_OS_ARCH<br/>CLI binaries"]
        Checksums["dist/wazero_VERSION_checksums.txt"]
    end
    
    GitRepo --> CommitYAML
    GitRepo --> IntegrationYAML
    GitRepo --> ExamplesYAML
    GitRepo --> ReleaseYAML
    
    Makefile --> UnitTests
    Makefile --> SpecTests
    Makefile --> IntegrationTests
    Makefile --> FuzzTests
    Makefile --> ExampleTests
    
    CommitYAML --> UnitTests
    CommitYAML --> SpecTests
    CommitYAML --> FuzzTests
    
    IntegrationYAML --> IntegrationTests
    ExamplesYAML --> ExampleTests
    
    ReleaseYAML --> BinaryArtifacts
    ReleaseYAML --> Checksums
    
    GoMod -.defines floor version.-> Makefile
```
Sources: [.github/workflows/commit.yaml:1-292](), [.github/workflows/integration.yaml:1-275](), [.github/workflows/examples.yaml:1-108](), [.github/workflows/release.yaml:1-159](), [Makefile:1-333]()

## Build System Structure

The build system centers on a GNU Makefile that provides targets for compilation, testing, and artifact generation. The Makefile supports cross-compilation and manages dependencies on external toolchains.

Title: Build Target Hierarchy
```mermaid
graph TB
    subgraph "Makefile Targets"
        TestTarget["make test<br/>Run all Go tests"]
        CheckTarget["make check<br/>Pre-commit validation"]
        FormatTarget["make format<br/>gofumpt, gosimports, asmfmt"]
        DistTarget["make dist<br/>Build release artifacts"]
    end
    
    subgraph "Example Build Targets"
        BuildTinyGo["make build.examples.tinygo<br/>TinyGo reactor & CLI modes"]
        BuildZig["make build.examples.zig<br/>Native Zig compilation"]
        BuildZigCC["make build.examples.zig-cc<br/>C via zig cc"]
        BuildRust["make build.examples.rust<br/>Cargo wasm32-wasip1"]
        BuildEmscripten["make build.examples.emscripten<br/>em++ STANDALONE_WASM"]
    end
    
    subgraph "Generated Artifacts"
        WasmFiles["*.wasm<br/>Compiled WebAssembly modules"]
        TestBinaries["_tests/*.test<br/>Compiled test binaries"]
        DistArtifacts["dist/wazero_*<br/>Release binaries"]
    end
    
    TestTarget --> go_test_options["go_test_options variable"]
    CheckTarget --> FormatTarget
    
    BuildTinyGo --> WasmFiles
    BuildZig --> WasmFiles
    BuildZigCC --> WasmFiles
    BuildRust --> WasmFiles
    BuildEmscripten --> WasmFiles
    
    DistTarget --> DistArtifacts
```

**Common Build Patterns**
The Makefile defines pattern rules for automatic compilation of source files to WebAssembly:

| Pattern | Description | Implementation |
|---------|-------------|----------------|
| `%.wasm: %.zig` | Zig source to Wasm | `zig build -Doptimize=ReleaseSmall` [Makefile:31-33]() |
| `%.wasm: %.rs` | Rust source to Wasm | `cargo build --target $(cargo_target) --release` [Makefile:106-108]() |
| `build.examples.zig-cc` | C source via zig cc | `zig cc --target=wasm32-wasi` [Makefile:60-64]() |
| `build.examples.emscripten` | C++ via Emscripten | `em++ -Oz -s STANDALONE_WASM` [Makefile:80-90]() |

Sources: [Makefile:1-333]()

## Testing Strategy

wazero employs complementary testing approaches to ensure correctness, performance, and compatibility across architectures.

| Test Type | Location / Target | Purpose |
|-----------|-------------------|---------|
| **Unit Tests** | `go test ./...` | Validates package-level logic and API correctness [Makefile:21](). |
| **Spec Tests** | `internal/integration_test/spectest` | Ensures WebAssembly Core Specification conformance [Makefile:110-126](). |
| **Stdlib Integration** | `internal/integration_test/stdlibs` | Benchmarks and validates language standard libraries (Zig, Go) [internal/integration_test/stdlibs/bench_test.go:21-29](). |
| **Scratch Tests** | `test_scratch` workflow | Validates zero-dependency execution in Docker scratch containers [.github/workflows/commit.yaml:110-177](). |
| **Fuzzing** | `cargo fuzz` | Differential fuzzing between Interpreter and Compiler engines [.github/workflows/commit.yaml:269-291](). |

**Test Execution Flags**
The test suite supports customization via `go_test_options`:
- **Local development**: `make test` uses default 300s timeout [Makefile:21]().
- **CI short tests**: `make test go_test_options='-timeout 20m -race -short'` runs race detector with abbreviated tests [.github/workflows/commit.yaml:98]().

Sources: [Makefile:21-196](), [.github/workflows/commit.yaml:98-177](), [internal/integration_test/stdlibs/bench_test.go:1-210]()

## Release Process

The release process is automated via GitHub Actions, generating CLI binaries for multiple platform combinations.

1. **Pre-release**: Binaries are built for all supported platforms using `make dist` [.github/workflows/release.yaml:26-84]().
2. **Verification**: Artifacts are extracted and version strings verified on Ubuntu, macOS, and Windows [.github/workflows/release.yaml:86-130]().
3. **Distribution**: Draft releases are created with notes generated from the commit history [.github/workflows/release.yaml:132-159]().

**Artifact Matrix**
Release binaries are produced for `linux`, `darwin`, and `windows` on `amd64` and `arm64` architectures [.github/workflows/release.yaml:112-128]().

Sources: [.github/workflows/release.yaml:1-159](), [Makefile:285-333]()

## Go Version Policy

wazero follows Go's [Release Policy](https://go.dev/doc/devel/release): supporting the two most recent minor versions.
- **Minimum Go Version**: 1.25 (as defined in `go.mod`).
- **Tested Versions**: CI matrix includes Go 1.26 and 1.25 [.github/workflows/commit.yaml:75-78]().

Sources: [README.md:77-84](), [.github/workflows/commit.yaml:16-17]()

---

