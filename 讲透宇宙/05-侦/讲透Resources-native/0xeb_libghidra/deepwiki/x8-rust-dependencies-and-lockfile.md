<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/libghidra · extra page Rust Dependencies and Lockfile · fetched 2026-11-16 -->

# Rust Dependencies and Lockfile

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/Cargo.lock](rust/Cargo.lock)
- [rust/Cargo.toml](rust/Cargo.toml)

</details>



## Purpose and Scope
This page details the Rust dependency architecture, feature flags, lockfile pinning strategy, and `cargo-binstall` release configurations for the `libghidra` Rust crate (`rust/Cargo.toml`). It outlines how live HTTP/RPC transport (`prost`, `ureq`), local offline C++ FFI bridges (`cxx`), and prebuilt artifact distribution interact during compilation and installation.

---

## 1. Dependency Graph and Feature Flags

The `libghidra` crate is distributed via GitHub releases or git repositories rather than published directly to crates.io (`rust/Cargo.toml:11-14`). To accommodate environments with or without a local C++ toolchain, dependencies are partitioned into distinct features: `live`, `local`, and `all` (`rust/Cargo.toml:41-61`).

- **Live Backend (Default):** Relies on `prost` and `prost-types` for Protocol Buffers serialization (`rust/Cargo.toml:65-66`), `ureq` for HTTP transport (`rust/Cargo.toml:67`), `thiserror` for error definitions (`rust/Cargo.toml:68`), and `rand` for backoff jitter (`rust/Cargo.toml:69`).
- **Local Backend (Optional):** Enabled via the `local` feature flag (`rust/Cargo.toml:60`), bringing in `cxx` for safe C++ FFI interop (`rust/Cargo.toml:72`), along with `serde` and `serde_json` (`rust/Cargo.toml:73-74`).
- **Build Dependencies:** Includes `prost-build`, `protoc-bin-vendored` (providing a bundled `protoc` compiler), and `cxx-build` (`rust/Cargo.toml:76-81`).

```mermaid
graph TD
    sub5["CargoManifest [rust/Cargo.toml]"]
    sub5 --> FeatLive["Feature: live [rust/Cargo.toml:59]"]
    sub5 --> FeatLocal["Feature: local [rust/Cargo.toml:60]"]
    
    FeatLive --> DepProst["prost/prost-types [rust/Cargo.toml:65-66]"]
    FeatLive --> DepUreq["ureq [rust/Cargo.toml:67]"]
    FeatLive --> DepThisError["thiserror [rust/Cargo.toml:68]"]
    FeatLive --> DepRand["rand [rust/Cargo.toml:69]"]

    FeatLocal --> DepCxx["cxx [rust/Cargo.toml:72]"]
    FeatLocal --> DepSerde["serde/serde_json [rust/Cargo.toml:73-74]"]

    sub5 --> BuildDep["Build Dependencies [rust/Cargo.toml:76-81]"]
    BuildDep --> BuildProst["prost-build & protoc-bin-vendored [rust/Cargo.toml:77-78]"]
    BuildDep --> BuildCxx["cxx-build [rust/Cargo.toml:81]"]
```
*Figure 1: `libghidra` Rust feature flags and dependency hierarchy.*

Sources: `rust/Cargo.toml:41-82`

---

## 2. Cargo.lock Pinning and Reproducibility

To ensure deterministic builds across development machines and CI pipelines, `libghidra` maintains an explicit `Cargo.lock` file (`rust/Cargo.lock:1-4`). The lockfile pins exact versions, source registries, and cryptographic checksums for all direct and transitive dependencies (such as `cc`, `clap`, `codespan-reporting`, `cxx`, `ureq`, and `prost`).

```mermaid
graph TD
    sub6["CargoLock [rust/Cargo.lock]"]
    sub6 --> PinnedCxx["package: cxx [rust/Cargo.lock:113-125]"]
    sub6 --> PinnedUreq["package: ureq [rust/Cargo.lock]"]
    sub6 --> PinnedProst["package: prost [rust/Cargo.lock]"]
    sub6 --> PinnedCc["package: cc [rust/Cargo.lock:51-58]"]
    
    PinnedCxx --> DepCxxBuild["cxx-build [rust/Cargo.lock:128-140]"]
    PinnedCxx --> DepLink["link-cplusplus [rust/Cargo.lock:124]"]
    PinnedCc --> DepFindMsvc["find-msvc-tools [rust/Cargo.lock:203-207]"]
```
*Figure 2: Transitive pinning layout inside Cargo.lock.*

Sources: `rust/Cargo.lock:1-238`

---

## 3. Cargo-Binstall and Release Archive Overrides

Because `libghidra` is excluded from crates.io publishing (`rust/Cargo.toml:14`), it supports binary/archive installation via `cargo-binstall` (`rust/Cargo.toml:23-28`). The `[package.metadata.binstall]` table specifies a release URL template pointing to GitHub Releases artifacts (`rust/Cargo.toml:29-31`).

Target-specific archive format overrides are configured for Windows MSVC targets to use `.zip` instead of default `.tgz` archives (`rust/Cargo.toml:33-36`):

- Default archive format: `pkg-fmt = "tgz"` (`rust/Cargo.toml:31`)
- Target override (`x86_64-pc-windows-msvc`): `pkg-fmt = "zip"` (`rust/Cargo.toml:33-34`)
- Target override (`aarch64-pc-windows-msvc`): `pkg-fmt = "zip"` (`rust/Cargo.toml:35-36`)

Sources: `rust/Cargo.toml:23-37`

---

