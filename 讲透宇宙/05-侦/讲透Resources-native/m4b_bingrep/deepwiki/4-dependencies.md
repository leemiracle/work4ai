<!-- source: DeepWiki mcp.deepwiki.com · repo m4b/bingrep · page 4 Dependencies · fetched 2026-11-16 -->

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)

</details>



This page enumerates and describes every direct dependency declared in [Cargo.toml:16-30](), explains the role each crate plays in bingrep, and documents the `product` build profile. For details on how these crates are used in the format dispatch pipeline, see the Architecture page ([#2](#2)). For how `prettytable-rs`, `termcolor`, `rustc-demangle`, and `cpp_demangle` are used inside the shared formatting layer, see the Shared Formatting Utilities page ([#2.2](#2.2)).

---

## Direct Dependencies

The following table lists every dependency as declared in [Cargo.toml:16-30](), with the resolved version from [Cargo.lock](), active feature flags, and its role in bingrep.

| Crate | Declared Version | Resolved Version | Features | Role |
|---|---|---|---|---|
| `metagoblin` | `0.10` | `0.10.0` | _(default)_ | Binary format parsing: ELF, Mach-O, PE, Archive. Provides `Object`, `peek_bytes`, and `Analysis`. |
| `clap` | `4` | `4.5.54` | `derive`, `wrap_help` | CLI argument parsing via the `Opt` struct in `src/main.rs`. |
| `prettytable-rs` | `0.10` | `0.10.0` | _(default)_ | Tabular output used by all format modules via `src/format.rs`. |
| `termcolor` | `1` | `1.4.1` | _(default)_ | Colored terminal buffer output used in `src/format.rs` and `src/format_meta.rs`. |
| `hexplay` | `0.3` | `0.3.0` | _(default)_ | Color-coded hex dump rendering used in `src/format_meta.rs`. |
| `rustc-demangle` | `0.1` | `0.1.26` | _(default)_ | First-pass symbol demangling for Rust symbols in `src/format.rs`. |
| `cpp_demangle` | `0.5` | `0.5.1` | _(default)_ | Second-pass symbol demangling for C++ symbols in `src/format.rs`. |
| `scroll` | `0.12` | `0.12.0` | _(default)_ | Low-level byte reading primitives. Used by `metagoblin` (via `goblin`) and available directly for binary slicing. |
| `anyhow` | `1` | `1.0.100` | _(default)_ | `Result`/`Error` propagation used in `src/main.rs`. |
| `env_logger` | `0.11` | `0.11.8` | `color` | Initializes the logging backend (`env_logger::init()`) in `src/main.rs`. |
| `term` | `0.7` | `0.7.0` | _(default)_ | Terminal attribute control; pulled in transitively by `prettytable-rs` and also declared directly to ensure a consistent version. |

Sources: [Cargo.toml:16-30](), [Cargo.lock:84-96]()

---

## Dependency-to-Module Mapping

The following diagram maps each external crate to the source file(s) that directly import or invoke it.

**Diagram: Crate-to-Source-File Usage Map**

```mermaid
graph TD
    subgraph "src/"
        main["main.rs"]
        format["format.rs"]
        format_elf["format_elf.rs"]
        format_mach["format_mach.rs"]
        format_pe["format_pe.rs"]
        format_archive["format_archive.rs"]
        format_meta["format_meta.rs"]
    end

    subgraph "External Crates"
        metagoblin["metagoblin"]
        clap["clap"]
        prettytable["prettytable-rs"]
        termcolor["termcolor"]
        hexplay["hexplay"]
        rustc_demangle["rustc-demangle"]
        cpp_demangle["cpp_demangle"]
        scroll["scroll"]
        anyhow["anyhow"]
        env_logger["env_logger"]
        term["term"]
    end

    main --> clap
    main --> metagoblin
    main --> anyhow
    main --> env_logger

    format --> prettytable
    format --> termcolor
    format --> rustc_demangle
    format --> cpp_demangle
    format --> term

    format_elf --> metagoblin
    format_mach --> metagoblin
    format_pe --> metagoblin
    format_archive --> metagoblin

    format_meta --> metagoblin
    format_meta --> hexplay
    format_meta --> termcolor

    format_elf --> format
    format_mach --> format
    format_pe --> format
    format_archive --> format
    format_meta --> format

    format_pe --> scroll
```

Sources: [Cargo.toml:16-30](), [Cargo.lock:84-96]()

---

## Individual Crate Details

### `metagoblin`

Declared at [Cargo.toml:28-30]() as a separate `[dependencies.metagoblin]` block (no inline features). Resolves to version `0.10.0` via [Cargo.lock:388-395]().

`metagoblin` wraps `goblin` (which resolves to `0.8.2`) and adds a higher-level `Analysis` struct used by `format_meta::Meta`. Key APIs used by bingrep:

| Symbol | Used In | Purpose |
|---|---|---|
| `metagoblin::Object` | `src/main.rs` | Parsed binary container (ELF, Mach, PE, Archive variants) |
| `metagoblin::peek_bytes` | `src/main.rs` | Sniffs first bytes to determine format hint |
| `metagoblin::Analysis` | `src/format_meta.rs` | Provides file range and section metadata |
| `goblin::elf::Elf` | `src/format_elf.rs` | Inner ELF structure |
| `goblin::mach::Mach` | `src/format_mach.rs` | Inner Mach-O structure |
| `goblin::pe::PE` | `src/format_pe.rs` | Inner PE structure |
| `goblin::archive::Archive` | `src/format_archive.rs` | Inner archive structure |

Sources: [Cargo.lock:388-395](), [Cargo.lock:259-267]()

---

### `clap`

Version `4` with features `derive` and `wrap_help` [Cargo.toml:25]().

- `derive` — enables `#[derive(Parser)]` on the `Opt` struct in `src/main.rs`, which generates argument parsing from struct field annotations.
- `wrap_help` — enables automatic word-wrapping of `--help` output to terminal width.

Sources: [Cargo.toml:25](), [Cargo.lock:112-118]()

---

### `prettytable-rs`

Version `0.10` [Cargo.toml:22](). Used in `src/format.rs` through helpers like `new_table`, `flush`, and `print_table_to_stdout`. Every format module builds tables using cell factory functions (`addr_cell`, `sz_cell`, `bool_cell`, etc.) that return `prettytable::Cell` values.

`prettytable-rs` itself depends on `term` for terminal attribute handling, which is why `term` is also declared as a direct dependency to pin its version.

Sources: [Cargo.toml:22](), [Cargo.lock:425-436]()

---

### `termcolor`

Version `1` [Cargo.toml:18](). Provides `BufferWriter`, `Buffer`, and `ColorSpec` types. Used in `src/format.rs` to write color-annotated strings to stdout, and in `src/format_meta.rs` to apply `Tag`-to-color mappings during hex dump rendering.

Sources: [Cargo.toml:18](), [Cargo.lock:596-602]()

---

### `hexplay`

Version `0.3` [Cargo.toml:17](). Provides `HexViewBuilder`, which is used in `src/format_meta.rs` (`Meta::print_hex`) to render a color-coded hex dump of binary content. `hexplay` itself depends on `termcolor` for color output.

Sources: [Cargo.toml:17](), [Cargo.lock:292-298]()

---

### `rustc-demangle` and `cpp_demangle`

Versions `0.1` and `0.5` respectively [Cargo.toml:19-20](). Both are used exclusively in `src/format.rs` inside the `union_demangle` function, which implements a three-stage fallback chain:

1. Try `rustc_demangle::try_demangle` (Rust mangling scheme).
2. Fall back to `cpp_demangle::Symbol::new` (Itanium C++ ABI mangling).
3. Return the raw symbol string unchanged.

This chain is then called from `truncate` and `fmt_string`, which are used across all format modules whenever a symbol name is rendered.

Sources: [Cargo.toml:19-20](), [Cargo.lock:496-500](), [Cargo.lock:158-164]()

---

### `scroll`

Version `0.12` [Cargo.toml:21](). Provides endian-aware byte reading traits (`Pread`, `LE`, `BE`). It is shared between bingrep and its transitive dependency `goblin` (which also uses `scroll 0.12.0`). Direct usage in bingrep is found in `src/format_pe.rs` for reading COFF object file header bytes when detecting PE object files.

Sources: [Cargo.toml:21](), [Cargo.lock:528-534](), [Cargo.lock:259-267]()

---

### `anyhow`

Version `1` [Cargo.toml:24](). Used in `src/main.rs` to define the `run()` function return type as `anyhow::Result<()>` and to propagate errors across the format dispatch boundary without defining custom error types.

Sources: [Cargo.toml:24](), [Cargo.lock:64-68]()

---

### `env_logger`

Version `0.11` with feature `color` [Cargo.toml:23](). Initialized once at the start of `main()` via `env_logger::init()`. The `color` feature enables ANSI color in log output. Log level is controlled at runtime with the `RUST_LOG` environment variable.

Sources: [Cargo.toml:23](), [Cargo.lock:225-235]()

---

### `term`

Version `0.7` [Cargo.toml:26](). Provides cross-platform terminal attribute manipulation (bold, underline, colors). Declared directly to pin the version used by `prettytable-rs`, which also depends on it.

Sources: [Cargo.toml:26](), [Cargo.lock:584-593]()

---

## Transitive Dependency Overview

The diagram below shows the notable transitive dependency chains rooted at bingrep's direct dependencies.

**Diagram: Notable Transitive Dependency Chains**

```mermaid
graph LR
    bingrep["bingrep"]

    bingrep --> metagoblin["metagoblin 0.10"]
    bingrep --> clap["clap 4"]
    bingrep --> prettytable["prettytable-rs 0.10"]
    bingrep --> termcolor["termcolor 1"]
    bingrep --> hexplay["hexplay 0.3"]
    bingrep --> scroll["scroll 0.12"]
    bingrep --> env_logger["env_logger 0.11"]

    metagoblin --> goblin["goblin 0.8"]
    goblin --> scroll
    goblin --> plain["plain 0.2"]
    goblin --> log["log 0.4"]

    prettytable --> term["term 0.7"]
    prettytable --> encode_unicode["encode_unicode 1.0"]
    prettytable --> is_terminal["is-terminal 0.4"]

    hexplay --> termcolor

    clap --> clap_builder["clap_builder 4"]
    clap --> clap_derive["clap_derive 4"]
    clap_builder --> anstream["anstream 0.6"]
    clap_builder --> terminal_size["terminal_size 0.4"]

    env_logger --> env_filter["env_filter 0.1"]
    env_logger --> anstream
```

Sources: [Cargo.lock:82-96](), [Cargo.lock:259-267](), [Cargo.lock:292-298](), [Cargo.lock:425-436]()

---

## The `product` Build Profile

[Cargo.toml:34-38]() defines a custom `product` profile intended for packagers and distribution builds:

```toml
[profile.product]
inherits = "release"
opt-level = 3
lto = true
codegen-units = 1
```

| Setting | Value | Effect |
|---|---|---|
| `inherits` | `release` | Starts from the standard `release` profile defaults. |
| `opt-level` | `3` | Maximum LLVM optimization level (same as `release` default, made explicit). |
| `lto` | `true` | Enables full link-time optimization across all crates in the dependency graph. Reduces binary size and enables cross-crate inlining. |
| `codegen-units` | `1` | Restricts to a single code generation unit, allowing maximum inlining opportunities at the cost of longer compile times. |

To build using this profile:

```
cargo build --profile product
```

The resulting binary is placed in `target/product/bingrep`. The standard `--release` profile remains available for faster distribution builds where LTO compile time is a concern.

Sources: [Cargo.toml:34-38]()

---

