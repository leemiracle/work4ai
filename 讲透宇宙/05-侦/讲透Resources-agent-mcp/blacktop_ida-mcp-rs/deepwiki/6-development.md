<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ida-mcp-rs · page 6 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TESTING.md](docs/TESTING.md)
- [justfile](justfile)
- [test/justfile](test/justfile)

</details>



This page provides a guide for developers contributing to or extending `ida-mcp`. It covers the development environment setup, automated workflows via `justfile`, code quality tools, and common development tasks. For detailed information on testing infrastructure, see [Testing](#6.1). For the release and distribution workflow, see [Release Process](#6.2). For project-level configuration files, see [Project Configuration](#6.3).

## Development Environment Setup

**Prerequisites**:
- Rust toolchain (stable channel)
- IDA Pro 9.2+ with valid license
- `IDADIR` environment variable set to IDA installation path [justfile:17, 25]()
- [just](https://github.com/casey/just) command runner (optional but recommended)
- Git for version control

**Initial Setup**:
```bash
# Clone repository
git clone https://github.com/blacktop/ida-mcp-rs.git
cd ida-mcp-rs

# Set IDADIR (macOS example)
export IDADIR="/Applications/IDA Professional 9.4.app/Contents/MacOS"

# Build debug binary
just build
# or: cargo build

# Run tests
just test
```

The `IDADIR` variable is required at **build time** because the build system configures linker paths to the IDA SDK. On macOS, RPATH is embedded into the binary. On Linux/Windows, see [Runtime Library Resolution](#4.4) for additional configuration.

Sources: [justfile:1-180](), [docs/TESTING.md:1-57]()

## Automation with Just

The `justfile` provides task automation for common development workflows. It acts as a central entry point for building, testing, releasing, and maintaining code quality.

### Development Cycle Workflow

```mermaid
graph LR
    subgraph "CodeChanges"
        [EditSourceFiles]
    end
    
    subgraph "QualityChecks"
        [cargo_fmt]
        [cargo_clippy]
        [cargo_test]
    end
    
    subgraph "BuildSpace"
        [just_build]
        [just_release]
    end
    
    subgraph "IntegrationTesting"
        [just_test_stdio]
        [just_test_http]
    end
    
    subgraph "VersionControl"
        [git_commit]
        [git_push]
        [just_bump]
    end
    
    [EditSourceFiles] --> [cargo_fmt]
    [cargo_fmt] --> [cargo_clippy]
    [cargo_clippy] --> [cargo_test]
    [cargo_test] --> [just_build]
    [just_build] --> [just_test_stdio]
    [just_test_stdio] --> [just_test_http]
    [just_test_http] --> [git_commit]
    [git_commit] --> [git_push]
    [git_push] --> [just_bump]
    [just_bump] --> [just_release]
```

**Common Development Loop**:
1. **Edit code** → `just check` (format + lint + unit tests)
2. **Build debug** → `just build` [justfile:8-9]()
3. **Run integration tests** → `just test` [justfile:138-139]() and `just test-http` [justfile:146-147]()
4. **Commit changes** → `git commit`

Sources: [justfile:1-200]()

### Just Recipe Reference

The `justfile` defines the following recipes:

| Recipe | Command | Purpose | Dependencies |
|--------|---------|---------|--------------|
| `default` | `just --list` | Show available recipes | None |
| `build` | `cargo build` | Build debug binary | None |
| `release` | `cargo build --release` | Build release binary | None |
| `test` | `test/` suite | Run stdio JSONL test | `build` |
| `test-http` | `test/` suite | Run HTTP/SSE test | `build` |
| `test-decompile`| `test/` suite | Verify Hex-Rays license/SDK | `build` |
| `cargo-test` | `cargo test` | Run unit tests | None |
| `prerelease` | Multi-step | Build + release + Homebrew beta | `update-beta-cask` |
| `release-sync` | Script | Sync Scoop, NUR, and Casks | `release-fetch-checksums` |

Sources: [justfile:4-136](), [test/justfile:1-180]()

## Build Commands

### Debug Build
```bash
just build
```
Invokes `cargo build` to create a debug binary at `target/debug/ida-mcp` [justfile:9]().

### Release Build
```bash
just release
```
Invokes `cargo build --release` to create an optimized binary at `target/release/ida-mcp` [justfile:13]().

### Build with Specific IDA Version
```bash
just release-against 9.4
```
The `release-against` recipe allows building against a specific IDA installation by setting `IDADIR` dynamically [justfile:16-17]().

Sources: [justfile:8-17]()

## Testing Commands

### Integration Tests

The project includes multiple integration test suites that exercise the MCP server with real IDA operations:

**Stdio Test** [justfile:138-139]():
```bash
just test
```
Runs the stdio JSONL integration test. It uses `test/payloads/mini.jsonl` to simulate client requests [test/justfile:71]().

**HTTP Test** [justfile:146-147]():
```bash
just test-http
```
Runs the HTTP/SSE integration test, verifying protocol versions `2024-11-05` and `2025-11-25` [test/justfile:163]().

**Recovery and Pool Tests**:
- `just test-http-recovery`: Tests close-ownership recovery [justfile:150-151]().
- `just test-pool`: Tests worker-pool concurrency [justfile:153-154]().
- `just test-pool-crash`: Verifies crash containment [justfile:157-158]().

**Unit Tests** [docs/TESTING.md:49-52]():
```bash
just cargo-test
```
Runs Rust unit tests for `src/dsc.rs` and `src/server/task.rs`. These do not require IDA.

### Test Fixture System

Integration tests use `test/fixtures/mini.c` [test/justfile:5](), a minimal C program. The `test-bootstrap` recipe [test/justfile:21-47]() creates a deterministic `.i64` fixture to avoid waiting for auto-analysis during every test run.

Sources: [justfile:138-180](), [test/justfile:1-100](), [docs/TESTING.md:1-57]()

## Code Quality Commands

### Formatting and Linting
```bash
cargo fmt --all
cargo clippy -- -D warnings
```
Developers should ensure code is formatted and linted before submission. The CI pipeline enforces these checks.

## Development Task Relationships

```mermaid
graph TB
    subgraph "CodeSpace"
        [src/main.rs]
        [src/server/mod.rs]
        [test/fixtures/mini.c]
    end
    
    subgraph "VerificationActions"
        [just_test]
        [just_test_http]
        [just_test_decompile]
    end
    
    subgraph "BuildOutputs"
        [target_debug_ida_mcp]
        [target_release_ida_mcp]
    end
    
    subgraph "ReleaseActions"
        [just_prerelease]
        [just_release_sync]
    end
    
    [src/main.rs] --> [target_debug_ida_mcp]
    [src/server/mod.rs] --> [target_debug_ida_mcp]
    
    [target_debug_ida_mcp] --> [just_test]
    [target_debug_ida_mcp] --> [just_test_http]
    
    [test/fixtures/mini.c] --> [just_test]
    
    [just_test] --> [just_prerelease]
    [just_test_http] --> [just_prerelease]
    
    [target_release_ida_mcp] --> [just_release_sync]
```

**Key Relationships**:
- **`just build`** is a prerequisite for all integration tests [justfile:138, 146]().
- **`test-bootstrap`** generates the `mini.i64` used by advanced tests like `test-decompile` [test/justfile:21, 99]().
- **`release-fetch-checksums`** is required before syncing Scoop or Homebrew manifests [justfile:105, 116, 128]().

Sources: [justfile:1-180](), [test/justfile:1-180]()

## Environment Variables for Development

| Variable | Purpose | Example |
|----------|---------|---------|
| `IDADIR` | IDA installation path | `/Applications/IDA Professional 9.4.app/Contents/MacOS` |
| `SERVER_BIN` | Path to binary under test | `../target/debug/ida-mcp` |
| `RUST_LOG` | Logging level | `ida_mcp=trace` |
| `MCP_PROTOCOL_VERSION` | Test specific MCP version | `2025-11-25` |

Sources: [test/justfile:9-10, 166]()

## Debugging Tips

### Enable Trace Logging
```bash
RUST_LOG=ida_mcp=trace ./target/debug/ida-mcp serve
```
Integration tests automatically enable trace logging to capture detailed execution flow [test/justfile:10, 71]().

### Debug Integration Tests
To debug a specific test failure, navigate to the `test/` directory and run the relevant shell script or `just` recipe with verbose logging:
```bash
cd test
RUST_LOG=ida_mcp=trace SERVER_BIN=../target/debug/ida-mcp ./http_integration.sh
```

Sources: [justfile:139](), [test/justfile:46, 71]()

---

