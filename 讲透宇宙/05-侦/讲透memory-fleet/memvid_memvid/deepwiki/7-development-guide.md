<!-- source: DeepWiki mcp.deepwiki.com · repo memvid/memvid · page 7 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [src/symspell_cleanup.rs](src/symspell_cleanup.rs)

</details>



This document provides comprehensive information for developers who want to contribute to, extend, or understand the internals of the Memvid codebase. It covers repository structure, build system, feature flags, development workflow, and testing infrastructure.

For specific setup instructions, see [Development Environment Setup](#7.1). For detailed build commands, see [Build System and Makefile](#7.2). For testing strategies, see [Testing Strategy](#7.3). For contribution guidelines, see [Contributing Guidelines](#7.4).

---

## Repository Structure

The Memvid repository follows a standard Rust workspace layout with additional tooling for Docker, CI/CD, and documentation.

```mermaid
graph TB
    subgraph "Root Directory"
        Cargo["Cargo.toml<br/>Package manifest"]
        Makefile["Makefile<br/>Build automation"]
        Lock["Cargo.lock<br/>Dependency lock"]
        Ignore[".gitignore<br/>Git exclusions"]
    end
    
    subgraph "Source Code - src/"
        LibRS["lib.rs<br/>Entry point"]
        Memvid["memvid.rs<br/>Memvid struct"]
        Vec["vec.rs<br/>Vector search"]
        Lex["lex.rs<br/>Lexical search"]
        Doctor["doctor.rs<br/>Repair system"]
        TOC["toc.rs<br/>Table of contents"]
        WAL["wal.rs<br/>Write-ahead log"]
        Types["types/<br/>Core types"]
    end
    
    subgraph "Tests - tests/"
        SingleFile["single_file.rs<br/>File integrity"]
        CrashRec["crash_recovery.rs<br/>WAL recovery"]
        DoctorRec["doctor_recovery.rs<br/>Repair tests"]
        Lifecycle["lifecycle.rs<br/>Lifecycle tests"]
        Search["search.rs<br/>Search tests"]
    end
    
    subgraph "Examples - examples/"
        TextEmbed["text_embedding.rs<br/>Embedding demo"]
        PDFIngest["pdf_ingestion.rs<br/>PDF example"]
        ClipVisual["clip_visual_search.rs<br/>Visual search"]
        Whisper["test_whisper.rs<br/>Audio transcription"]
    end
    
    subgraph "Benchmarks - benches/"
        VecBench["vec_search_benchmark.rs<br/>HNSW vs brute force"]
        SearchPrec["search_precision_benchmark.rs<br/>Search accuracy"]
    end
    
    subgraph "Infrastructure"
        CI[".github/workflows/ci.yml<br/>GitHub Actions"]
        Docker["docker/cli/<br/>Docker image"]
        Data["data/<br/>SymSpell dictionaries"]
    end
    
    Cargo --> LibRS
    Cargo --> Tests
    Cargo --> Examples
    Cargo --> Benchmarks
    Makefile --> Cargo
```

**Sources:** [Cargo.toml:1-165](), [Makefile:1-237]()

### Key Directories

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `src/` | Core library implementation | `lib.rs`, `memvid.rs`, `vec.rs`, `lex.rs`, `toc.rs`, `wal.rs` |
| `tests/` | Integration tests | `single_file.rs`, `crash_recovery.rs`, `doctor_recovery.rs` |
| `examples/` | Usage examples and demos | `text_embedding.rs`, `pdf_ingestion.rs`, `clip_visual_search.rs` |
| `benches/` | Performance benchmarks | `vec_search_benchmark.rs`, `search_precision_benchmark.rs` |
| `.github/workflows/` | CI/CD automation | `ci.yml`, `docker.yml` |
| `docker/cli/` | Docker build configuration | `Dockerfile`, `test.sh` |
| `data/` | Embedded data files | SymSpell frequency dictionaries |

**Sources:** [Cargo.toml:1-165]()

---

## Feature System and Code Mapping

Memvid uses Cargo feature flags to enable optional functionality. This diagram maps feature flags to their corresponding code modules and dependencies.

```mermaid
graph LR
    subgraph "Feature Flags - Cargo.toml"
        Default["default<br/>[lex, pdf_extract, simd]"]
        Lex["lex<br/>Lexical search"]
        Vec["vec<br/>Vector embeddings"]
        Clip["clip<br/>Visual embeddings"]
        Whisper["whisper<br/>Audio transcription"]
        Encrypt["encryption<br/>Password capsules"]
        Parallel["parallel_segments<br/>High-throughput"]
        SymSpell["symspell_cleanup<br/>PDF text repair"]
        ApiEmbed["api_embed<br/>Cloud APIs"]
    end
    
    subgraph "Core Modules - src/"
        LexMod["lex.rs<br/>TantivyLexIndex"]
        VecMod["vec.rs<br/>VecIndex, HnswVecIndex"]
        ClipMod["clip.rs<br/>ClipEmbedder"]
        WhisperMod["whisper.rs<br/>WhisperTranscriber"]
        EncryptMod["encryption.rs<br/>Mv2eCapsule"]
        ParallelMod["parallel_builder.rs<br/>ParallelBuilder"]
        SymSpellMod["symspell_cleanup.rs<br/>fix_pdf_text_symspell"]
        TextEmbed["text_embed.rs<br/>LocalTextEmbedder"]
        ApiProvider["api_embed.rs<br/>OpenAIProvider"]
    end
    
    subgraph "Dependencies - Cargo.toml"
        Tantivy["tantivy<br/>BM25 search"]
        Hnsw["hnsw<br/>Vector index"]
        Ort["ort<br/>ONNX Runtime"]
        Image["image<br/>Image processing"]
        Candle["candle-core<br/>ML framework"]
        Argon2["argon2<br/>Key derivation"]
        NumCpus["num_cpus<br/>Thread pool"]
        SymSpellDep["symspell<br/>Spell correction"]
        Reqwest["reqwest<br/>HTTP client"]
    end
    
    Default --> Lex
    Default --> LexMod
    
    Lex --> Tantivy
    Lex --> LexMod
    
    Vec --> Hnsw
    Vec --> Ort
    Vec --> VecMod
    Vec --> TextEmbed
    
    Clip --> Vec
    Clip --> Image
    Clip --> ClipMod
    
    Whisper --> Candle
    Whisper --> WhisperMod
    
    Encrypt --> Argon2
    Encrypt --> EncryptMod
    
    Parallel --> NumCpus
    Parallel --> ParallelMod
    
    SymSpell --> SymSpellDep
    SymSpell --> SymSpellMod
    
    ApiEmbed --> Reqwest
    ApiEmbed --> ApiProvider
```

**Sources:** [Cargo.toml:99-135](), [src/symspell_cleanup.rs:1-497]()

### Feature Flag Reference

| Feature | Dependencies | Code Modules | Purpose |
|---------|-------------|--------------|---------|
| `lex` | `tantivy` | `lex.rs`, `lex_embedded.rs` | Lexical search with BM25 ranking |
| `vec` | `ort`, `hnsw`, `ndarray`, `tokenizers` | `vec.rs`, `text_embed.rs` | Vector embeddings and similarity search |
| `clip` | `image`, `vec` deps | `clip.rs` | Visual embeddings for image search |
| `whisper` | `candle-core`, `candle-nn`, `symphonia` | `whisper.rs` | Audio transcription |
| `encryption` | `argon2`, `aes-gcm`, `rand` | `encryption.rs` | `.mv2e` password-based encryption |
| `parallel_segments` | `num_cpus`, `crossbeam-channel` | `parallel_builder.rs` | High-throughput parallel ingestion |
| `symspell_cleanup` | `symspell` | `symspell_cleanup.rs` | PDF text spacing repair |
| `api_embed` | `reqwest` | `api_embed.rs` | OpenAI/cloud embedding APIs |
| `simd` | `wide` | `simd.rs` | SIMD-accelerated vector distances |

**Sources:** [Cargo.toml:99-135]()

---

## Build System Architecture

The Makefile provides a comprehensive set of targets for development, testing, and deployment. It wraps `cargo` commands with additional convenience features.

```mermaid
graph TB
    subgraph "Makefile Targets"
        Help["make help<br/>Show all targets"]
        Install["make install<br/>Setup toolchain"]
        Download["make download-models<br/>Fetch dictionaries"]
        
        Build["make build<br/>Debug build"]
        BuildRelease["make build-release<br/>Optimized build"]
        BuildAll["make build-all-features<br/>All features"]
        
        Test["make test<br/>Run tests"]
        TestInteg["make test-integration<br/>Integration only"]
        TestUnit["make test-unit<br/>Unit only"]
        
        Lint["make lint<br/>fmt + clippy"]
        Fmt["make fmt<br/>Format code"]
        Clippy["make clippy<br/>Lint warnings"]
        
        Doc["make doc<br/>Generate docs"]
        DocOpen["make doc-open<br/>Open in browser"]
        
        Docker["make docker-build<br/>Build image"]
        DockerTest["make docker-test<br/>Test image"]
    end
    
    subgraph "Cargo Commands"
        CargoBuild["cargo build<br/>--features lex,pdf_extract"]
        CargoTest["cargo test<br/>--features lex,pdf_extract"]
        CargoFmt["cargo fmt --all"]
        CargoClippy["cargo clippy<br/>-D warnings"]
        CargoDoc["cargo doc<br/>--no-deps"]
    end
    
    subgraph "External Tools"
        Rustc["rustc 1.85.0<br/>Compiler"]
        Rustfmt["rustfmt<br/>Formatter"]
        ClippyBin["clippy<br/>Linter"]
        Curl["curl<br/>Download models"]
    end
    
    Build --> CargoBuild
    BuildRelease --> CargoBuild
    Test --> CargoTest
    Fmt --> CargoFmt
    Clippy --> CargoClippy
    Doc --> CargoDoc
    
    CargoBuild --> Rustc
    CargoFmt --> Rustfmt
    CargoClippy --> ClippyBin
    
    Download --> Curl
    Install --> Rustc
```

**Sources:** [Makefile:1-237](), [Cargo.toml:1-165]()

### Essential Make Targets

| Target | Command | Description |
|--------|---------|-------------|
| `help` | `make` or `make help` | Display all available targets with descriptions |
| `install` | `make install` | Install Rust 1.85.0 and fetch dependencies |
| `download-models` | `make download-models` | Download SymSpell dictionaries to `data/` |
| `build` | `make build` | Debug build with default features |
| `build-release` | `make build-release` | Optimized release build |
| `test` | `make test` | Run all tests with default features |
| `test-integration` | `make test-integration` | Run integration tests only |
| `lint` | `make lint` | Run `fmt-check` and `clippy` |
| `verify` | `make verify` | Full CI pipeline: check, lint, test |
| `doc-open` | `make doc-open` | Generate and open API docs |

**Sources:** [Makefile:17-237]()

---

## Development Workflow

This diagram shows the typical development cycle from code changes to CI validation.

```mermaid
graph TB
    Start["Code Change"]
    
    subgraph "Local Development"
        Check["make check<br/>cargo check"]
        Format["make fmt<br/>cargo fmt"]
        Build["make build<br/>Debug compile"]
        Test["make test<br/>Unit + integration"]
        Lint["make clippy<br/>Warnings check"]
    end
    
    subgraph "Pre-Commit Validation"
        PreCommit["make pre-commit<br/>fmt-check + clippy + test"]
        Verify["make verify<br/>Full CI simulation"]
    end
    
    subgraph "CI Pipeline - .github/workflows/ci.yml"
        Checkout["actions/checkout@v6"]
        RustSetup["dtolnay/rust-toolchain"]
        Cache["actions/cache@v5<br/>cargo cache"]
        CIBuild["cargo build --verbose"]
        CITest["cargo test --verbose"]
        CIFmt["cargo fmt -- --check"]
        CIClippy["cargo clippy<br/>-D warnings"]
    end
    
    subgraph "Platforms"
        Ubuntu["ubuntu-latest"]
        MacOS["macos-latest"]
        Windows["windows-latest"]
    end
    
    Start --> Check
    Check --> Format
    Format --> Build
    Build --> Test
    Test --> Lint
    Lint --> PreCommit
    PreCommit --> Verify
    
    Verify --> Checkout
    Checkout --> RustSetup
    RustSetup --> Cache
    Cache --> CIBuild
    CIBuild --> CITest
    CITest --> CIFmt
    CIFmt --> CIClippy
    
    CIClippy --> Ubuntu
    CIClippy --> MacOS
    CIClippy --> Windows
```

**Sources:** [Makefile:156-160]()

### Recommended Development Flow

1. **Initial Setup**
   ```bash
   make install              # Install Rust toolchain
   make download-models      # Download SymSpell dictionaries
   ```

2. **Feature Development**
   ```bash
   make check               # Quick syntax check
   make build               # Compile with default features
   make test-unit           # Run unit tests
   ```

3. **Pre-Commit**
   ```bash
   make pre-commit          # Run fmt-check, clippy, and test
   ```

4. **Full Validation**
   ```bash
   make verify              # Simulate full CI pipeline
   make ci                  # verify + build-release
   ```

**Sources:** [Makefile:156-160](), [Makefile:236-237]()

---

## Testing Infrastructure

Memvid has a comprehensive test suite covering unit tests, integration tests, and benchmarks.

```mermaid
graph TB
    subgraph "Test Categories"
        Unit["Unit Tests<br/>src/**/*.rs<br/>#[test] functions"]
        Integration["Integration Tests<br/>tests/*.rs<br/>Full lifecycle"]
        Bench["Benchmarks<br/>benches/*.rs<br/>Performance"]
        Examples["Examples<br/>examples/*.rs<br/>Usage demos"]
    end
    
    subgraph "Integration Tests - tests/"
        SingleFile["single_file.rs<br/>File integrity<br/>No sidecar files"]
        Crash["crash_recovery.rs<br/>WAL recovery<br/>Corruption handling"]
        Doctor["doctor_recovery.rs<br/>Repair system<br/>6-phase recovery"]
        Lifecycle["lifecycle.rs<br/>Create, open, commit"]
        Search["search.rs<br/>Lex, vec, hybrid"]
        Mutation["mutation.rs<br/>Put, update, delete"]
        Encryption["encryption_capsule.rs<br/>.mv2e encryption"]
        Replay["replay_integrity.rs<br/>Time-travel"]
    end
    
    subgraph "Benchmarks - benches/"
        VecBench["vec_search_benchmark.rs<br/>HNSW vs brute force<br/>10k, 50k, 100k"]
        SearchPrec["search_precision_benchmark.rs<br/>BM25 precision<br/>Recall metrics"]
    end
    
    subgraph "Test Execution"
        CargoTest["cargo test<br/>All tests"]
        CargoTestLib["cargo test --lib<br/>Unit only"]
        CargoTestInteg["cargo test --test *<br/>Integration only"]
        CargoBench["cargo bench<br/>Benchmarks"]
    end
    
    Unit --> CargoTestLib
    Integration --> CargoTestInteg
    Bench --> CargoBench
    
    SingleFile --> CargoTestInteg
    Crash --> CargoTestInteg
    Doctor --> CargoTestInteg
    Lifecycle --> CargoTestInteg
    
    VecBench --> CargoBench
    SearchPrec --> CargoBench
```

**Sources:** [Cargo.toml:157-165](), [Makefile:61-92]()

### Test Organization

| Test Type | Location | Command | Purpose |
|-----------|----------|---------|---------|
| Unit | `src/**/*.rs` | `make test-unit` | Module-level tests in `#[cfg(test)]` blocks |
| Integration | `tests/*.rs` | `make test-integration` | End-to-end tests using public API |
| Benchmarks | `benches/*.rs` | `make bench` | Performance measurement with Criterion |
| Examples | `examples/*.rs` | `make run-example-*` | Runnable usage demonstrations |
| Doc tests | Code comments | `make test-doc` | Tests embedded in documentation |

**Sources:** [Makefile:61-92]()

### Key Integration Tests

**`single_file.rs`** - Validates single-file architecture guarantees:
- No sidecar files (`.wal`, `.shm`, `.lock`)
- Self-contained `.mv2` files
- Copy-anywhere portability

**`crash_recovery.rs`** - Tests crash safety:
- WAL recovery on corruption
- Footer repair with backward scan
- Doctor system validation

**`doctor_recovery.rs`** - Tests repair system:
- 6-phase recovery process
- Header healing
- Index rebuilding

**Sources:** [Makefile:87]()

---

## Code Organization and Key Modules

This section maps high-level concepts to specific code files and structures.

```mermaid
graph TB
    subgraph "Public API - memvid.rs"
        Memvid["Memvid struct<br/>Main entry point"]
        Create["Memvid::create()<br/>New .mv2 file"]
        Open["Memvid::open()<br/>Exclusive access"]
        OpenRO["Memvid::open_read_only()<br/>Snapshot access"]
        Put["put_bytes()<br/>Ingest data"]
        Search["search()<br/>Query interface"]
        Commit["commit()<br/>Persist changes"]
        Doctor["Memvid::doctor()<br/>Repair system"]
    end
    
    subgraph "Storage Layer"
        TOC["toc.rs<br/>TableOfContents<br/>Metadata + indexes"]
        WAL["wal.rs<br/>EmbeddedWal<br/>Crash safety"]
        Header["header.rs<br/>Mv2Header<br/>512-byte header"]
        Frames["frames.rs<br/>SmartFrame<br/>Immutable units"]
    end
    
    subgraph "Search Engines"
        LexEngine["lex.rs<br/>TantivyLexIndex<br/>BM25 ranking"]
        VecEngine["vec.rs<br/>VecIndex<br/>HNSW + brute force"]
        ClipEngine["clip.rs<br/>ClipEmbedder<br/>Visual search"]
        TimeEngine["time.rs<br/>TimeIndex<br/>Chronological"]
    end
    
    subgraph "Ingestion Pipeline"
        Readers["readers/<br/>ReaderRegistry<br/>PDF, XLSX, DOCX"]
        Extractors["extract/<br/>Content extraction<br/>Text, tables, images"]
        Chunker["chunking.rs<br/>Smart chunking<br/>Table-aware"]
        Embedders["text_embed.rs<br/>LocalTextEmbedder<br/>BGE, Nomic, GTE"]
    end
    
    subgraph "Advanced Features"
        ParallelBuilder["parallel_builder.rs<br/>ParallelBuilder<br/>High-throughput"]
        SymSpellMod["symspell_cleanup.rs<br/>fix_pdf_text_symspell<br/>PDF repair"]
        Encryption["encryption.rs<br/>Mv2eCapsule<br/>.mv2e format"]
        DoctorSys["doctor.rs<br/>DoctorPlan<br/>6-phase recovery"]
    end
    
    Memvid --> Create
    Memvid --> Open
    Memvid --> Put
    Memvid --> Search
    Memvid --> Commit
    
    Create --> Header
    Create --> TOC
    Create --> WAL
    
    Put --> Readers
    Put --> WAL
    Readers --> Extractors
    Extractors --> Chunker
    Chunker --> Embedders
    
    Commit --> TOC
    Commit --> LexEngine
    Commit --> VecEngine
    Commit --> TimeEngine
    
    Search --> LexEngine
    Search --> VecEngine
    Search --> ClipEngine
    
    Doctor --> DoctorSys
    DoctorSys --> TOC
    DoctorSys --> WAL
```

**Sources:** [Cargo.toml:13](), [src/symspell_cleanup.rs:1-497]()

### Core Type Definitions

**`Memvid`** - Primary API struct, manages `.mv2` file lifecycle.
- File path: `src/memvid/mod.rs`
- Key methods: `create()`, `open()`, `put_bytes()`, `commit()`, `search()`

**`TableOfContents`** - Metadata and index manifest stored in file footer.
- File path: `src/io/toc.rs`
- Contains: Frame descriptors, segment catalog, index manifests

**`EmbeddedWal`** - Write-ahead log for crash safety.
- File path: `src/io/wal.rs`
- Size: 1-64MB dynamic region in `.mv2` file

**`VecIndex`** - Vector search index with HNSW and brute-force variants.
- File path: `src/vec.rs`
- Types: `Uncompressed`, `Compressed`, `Hnsw`
- Threshold: HNSW used for ≥1000 vectors, brute force below

**`TantivyLexIndex`** - Lexical search with BM25 ranking.
- File path: `src/lex.rs`
- Uses: Embedded Tantivy segments in `.mv2` file

**Sources:** [Cargo.toml:1-165]()

---

## Feature Compilation Examples

Building with different feature combinations:

**Default Features** (lex, pdf_extract, simd):
```bash
cargo build
# or
make build
```

**Vector Search Enabled**:
```bash
cargo build --features vec
# or
FEATURES=lex,pdf_extract,vec make build
```

**Full Feature Set**:
```bash
cargo build --all-features
# or
make build-all-features
```

**Minimal Build** (no features):
```bash
cargo build --no-default-features
```

**Specific Feature Combination**:
```bash
cargo build --features "lex,vec,clip,encryption"
```

**Sources:** [Makefile:9](), [Cargo.toml:99-135]()

---

## Dependency Management

Memvid uses `Cargo.lock` for reproducible builds across all environments.

**Key Dependencies:**

| Dependency | Version | Feature | Purpose |
|------------|---------|---------|---------|
| `tantivy` | 0.25.0 | `lex` | Lexical search with BM25 |
| `hnsw` | 0.11.0 | `vec` | Hierarchical graph for ANN |
| `ort` | 2.0.0-rc.10 | `vec` | ONNX Runtime for embeddings |
| `symspell` | 0.4 | `symspell_cleanup` | PDF text repair |
| `pdfium-render` | 0.8.28 | `pdfium` | PDF rendering |
| `candle-core` | 0.9 | `whisper` | ML framework |
| `argon2` | 0.5 | `encryption` | Key derivation |
| `blake3` | 1.5.1 | always | Checksums |
| `zstd` | 0.13.1 | always | Compression |

**Update Dependencies:**
```bash
make update    # cargo update
make outdated  # Check for outdated crates
make audit     # Security audit
```

**Sources:** [Cargo.toml:15-93]()

---

## Platform-Specific Considerations

**Windows:**
- Some integration tests skipped due to Tantivy file locking.
- `--test-threads=1` used in CI to avoid file handle conflicts.
- Extractous disabled (GraalVM incompatibility).

**macOS:**
- `libc` dependency for stderr suppression [Cargo.toml:96-97]().
- Full feature support including Metal GPU acceleration.

**Linux:**
- Primary development platform.
- All features supported including CUDA.

**Cross-Platform:**
- Use `fs-err` for better error messages.
- Use `same-file` for file identity checks.
- Use `atomic-write-file` for safe writes.

**Sources:** [Cargo.toml:96-97]()

---

## CI/CD Pipeline

The GitHub Actions CI pipeline validates code across three platforms:

**Workflow:** `.github/workflows/ci.yml`

**Jobs:**
1. **Test Job** (ubuntu-latest, macos-latest, windows-latest)
   - Checkout code
   - Install Rust toolchain
   - Cache cargo artifacts
   - Build with `cargo build --verbose`
   - Test with `cargo test --verbose`

2. **Lint Job** (ubuntu-latest)
   - Check formatting with `cargo fmt --all -- --check`
   - Lint with `cargo clippy -- -D warnings`

**Caching Strategy:**
- Cache key: `${{ runner.os }}-cargo-${{ hashFiles('**/Cargo.toml') }}`
- Cached paths: `~/.cargo/`, `target/`

**Sources:** [CLAUDE.md:53-67]()

---

## Quick Reference

**Most Common Commands:**

| Task | Command |
|------|---------|
| Quick check | `make check` |
| Build debug | `make build` |
| Run tests | `make test` |
| Pre-commit validation | `make pre-commit` |
| Full CI simulation | `make verify` |
| Format code | `make fmt` |
| Lint code | `make clippy` |
| Generate docs | `make doc-open` |
| Run example | `make run-example-basic` |

**Environment Variables:**

| Variable | Purpose | Default |
|----------|---------|---------|
| `FEATURES` | Cargo features to build | `lex,pdf_extract` |
| `RUST_VERSION` | Rust toolchain version | `1.85.0` |
| `CARGO_TERM_COLOR` | Colored output | `always` |
| `RUST_BACKTRACE` | Stack traces on panic | `1` |

**Sources:** [Makefile:1-237]()

---

This guide provides the foundation for contributing to Memvid. For detailed environment setup, see [Development Environment Setup](#7.1). For comprehensive build options, see [Build System and Makefile](#7.2). For testing best practices, see [Testing Strategy](#7.3). For contribution workflow, see [Contributing Guidelines](#7.4).

---

