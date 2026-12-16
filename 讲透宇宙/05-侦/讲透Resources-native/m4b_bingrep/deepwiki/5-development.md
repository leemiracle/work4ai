<!-- source: DeepWiki mcp.deepwiki.com · repo m4b/bingrep · page 5 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [Cargo.toml](Cargo.toml)
- [LICENSE](LICENSE)
- [src/hex.rs](src/hex.rs)

</details>



This page covers the local build workflow, CI pipeline, and build matrix for `bingrep`. It focuses on toolchain requirements, build commands, and the automated checks run on every push. For information about runtime dependencies and their roles in the codebase, see the Dependencies page ([4](#4)). For information about the project's overall structure, see the Architecture page ([2](#2)).

---

## Prerequisites

`bingrep` is a standard Cargo binary crate. You need:

- **Rust toolchain** at or above the MSRV (Minimum Supported Rust Version)
- **Cargo** (installed with the Rust toolchain via `rustup`)

The MSRV is declared in [`Cargo.toml:6`]() as `rust-version = "1.74.0"`. Any toolchain at 1.74.0 or newer is supported.

---

## Local Build

### Standard Debug Build

```sh
cargo build
```

Produces a debug binary at `target/debug/bingrep`.

### Release Build

```sh
cargo build --release
```

Produces an optimized binary at `target/release/bingrep`.

### Product Build (Packagers)

The `product` profile is defined in [`Cargo.toml:34-38`]() and is intended for distribution packaging. It inherits from `release` and adds maximum optimization settings:

| Setting | Value |
|---|---|
| `inherits` | `release` |
| `opt-level` | `3` |
| `lto` | `true` (link-time optimization) |
| `codegen-units` | `1` |

To use it:

```sh
cargo build --profile product
```

Output is placed at `target/product/bingrep`.

### Build All Targets

To compile all targets (including any tests or examples):

```sh
cargo build --all-targets
```

This is the same command run in CI on every matrix runner.

Sources: [`Cargo.toml:34-38`](), [`.github/workflows/main.yml:57-58`]()

---

## Code Formatting

`bingrep` enforces formatting via `rustfmt`. Before submitting a change, verify formatting locally:

```sh
rustup component add rustfmt
cargo fmt -- --check
```

`cargo fmt -- --check` exits non-zero if any file would be reformatted. To apply formatting in-place, run `cargo fmt` without `--check`.

This gate runs in CI only on the `ubuntu-latest` / `stable` runner ([`.github/workflows/main.yml:51-56`]()).

Sources: [`.github/workflows/main.yml:51-56`]()

---

## CI Pipeline

CI is configured in [`.github/workflows/main.yml`](). It triggers on:

- Every `push` to any branch
- Every `pull_request` targeting the `master` branch

[`.github/workflows/main.yml:1-6`]()

### Build Matrix

The `test` job runs across six configurations:

| Matrix ID | OS | Rust Toolchain |
|---|---|---|
| `MSRV` | `ubuntu-latest` | `1.74.0` |
| `stable` | `ubuntu-latest` | `stable` |
| `nightly` | `ubuntu-latest` | `nightly` |
| `macos` | `macos-latest` | `stable` |
| `win32` | `windows-latest` | `stable-i686-msvc` |
| `win64` | `windows-latest` | `stable-x86_64-msvc` |

[`.github/workflows/main.yml:13-33`]()

### Step Sequence per Runner

**CI Step Flow**

```mermaid
flowchart TD
    push["push or pull_request"] --> matrix["strategy.matrix\n6 configurations"]
    matrix --> checkout["actions/checkout@master"]
    checkout --> cache["actions/cache@v4\npath: ~/.cargo\nkey: OS + hash(Cargo.toml)"]
    cache --> install["rustup install\n--profile=minimal --default-toolchain=none\nrustup override set matrix.rust"]
    install --> fmt_gate{"runner.os == Linux\nAND matrix.rust == stable?"}
    fmt_gate -->|"yes"| fmt["rustup component add rustfmt\ncargo fmt -- --check"]
    fmt_gate -->|"no"| build
    fmt --> build["cargo build --verbose"]
    build --> all_targets["cargo build --all-targets"]
```

Sources: [`.github/workflows/main.yml:36-58`]()

### Cargo Cache Strategy

Each runner caches `~/.cargo` (the registry, git sources, and downloaded crates). The cache key is:

```
${{ runner.os }}-cargo-home-${{ hashFiles('**/Cargo.toml') }}
```

A restore key of `${{ runner.os }}-cargo-home` is used as a fallback if no exact match exists. This means a `Cargo.toml` change will produce a fresh cache entry while still falling back to the prior OS-specific cache.

The build output directory is not cached — only the downloaded source and registry are.

[`.github/workflows/main.yml:38-43`]()

---

## Workflow and File Relationships

The following diagram maps CI workflow steps to the repository files and toolchain commands they exercise:

**CI Workflow to Codebase File Mapping**

```mermaid
graph LR
    subgraph "main.yml (CI)"
        step_cache["actions/cache@v4\n~/.cargo"]
        step_rustup["rustup override set"]
        step_fmt["cargo fmt --check\nLinux stable only"]
        step_build["cargo build --verbose"]
        step_all["cargo build --all-targets"]
    end

    subgraph "Repository Files"
        cargo_toml["Cargo.toml\nrust-version = 1.74.0\nprofile.product\ndependencies"]
        cargo_lock["Cargo.lock\nreproducible dependency tree"]
        src["src/**/*.rs\nall source files"]
    end

    step_cache -->|"keyed on hash"| cargo_toml
    step_rustup -->|"reads"| cargo_toml
    step_fmt -->|"checks all"| src
    step_build -->|"compiles using"| cargo_toml
    step_build -->|"compiles using"| cargo_lock
    step_build -->|"compiles"| src
    step_all -->|"compiles"| src
```

Sources: [`.github/workflows/main.yml`](), [`Cargo.toml`]()

---

## Package Metadata Summary

Key fields from [`Cargo.toml:1-13`]() relevant to contributors:

| Field | Value |
|---|---|
| `name` | `bingrep` |
| `version` | `0.12.1` |
| `edition` | `2021` |
| `rust-version` (MSRV) | `1.74.0` |
| `license` | `MIT` |
| `repository` | `https://github.com/m4b/bingrep` |

The `include` field ([`Cargo.toml:14`]()) restricts what is published to crates.io:

```
src/**/*  Cargo.toml  Cargo.lock  LICENSE  README.md  etc/*
```

Sources: [`Cargo.toml:1-14`]()