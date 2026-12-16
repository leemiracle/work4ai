<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex · page 8 Build and Distribution · fetched 2026-11-19 -->

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.github/scripts/archive-release-symbols-and-strip-binaries.sh](.github/scripts/archive-release-symbols-and-strip-binaries.sh)
- [.github/scripts/issue_labeler.py](.github/scripts/issue_labeler.py)
- [.github/scripts/run-bazel-ci.sh](.github/scripts/run-bazel-ci.sh)
- [.github/scripts/run-bazel-query-ci.sh](.github/scripts/run-bazel-query-ci.sh)
- [.github/scripts/run_bazel_with_buildbuddy.py](.github/scripts/run_bazel_with_buildbuddy.py)
- [.github/scripts/rusty_v8_bazel.py](.github/scripts/rusty_v8_bazel.py)
- [.github/scripts/test_run_bazel_with_buildbuddy.py](.github/scripts/test_run_bazel_with_buildbuddy.py)
- [.github/scripts/test_rusty_v8_bazel.py](.github/scripts/test_rusty_v8_bazel.py)
- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/bazel.yml](.github/workflows/bazel.yml)
- [.github/workflows/blob-size-policy.yml](.github/workflows/blob-size-policy.yml)
- [.github/workflows/cargo-deny.yml](.github/workflows/cargo-deny.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/issue-deduplicator.yml](.github/workflows/issue-deduplicator.yml)
- [.github/workflows/issue-labeler.yml](.github/workflows/issue-labeler.yml)
- [.github/workflows/rust-ci-full.yml](.github/workflows/rust-ci-full.yml)
- [.github/workflows/rust-ci.yml](.github/workflows/rust-ci.yml)
- [.github/workflows/rust-release-argument-comment-lint.yml](.github/workflows/rust-release-argument-comment-lint.yml)
- [.github/workflows/rust-release-windows.yml](.github/workflows/rust-release-windows.yml)
- [.github/workflows/rust-release.yml](.github/workflows/rust-release.yml)
- [.github/workflows/rusty-v8-release.yml](.github/workflows/rusty-v8-release.yml)
- [.github/workflows/sdk.yml](.github/workflows/sdk.yml)
- [.github/workflows/v8-canary.yml](.github/workflows/v8-canary.yml)
- [codex-rs/docs/bazel.md](codex-rs/docs/bazel.md)
- [justfile](justfile)
- [scripts/list-bazel-clippy-targets.sh](scripts/list-bazel-clippy-targets.sh)

</details>



This document provides a high-level overview of the build system, CI/CD pipelines, and distribution infrastructure for the Codex project. It outlines how the Cargo workspace and Bazel build system interoperate to produce hermetic artifacts across supported platforms, details the continuous integration and release workflows managed via GitHub Actions, and covers the multiple distribution channels for delivering binaries, packages, and language SDKs.

This page serves as a parent overview and links to dedicated child pages for in-depth technical details on each topic area.

---

## Overview and Platform Matrix

The Codex build and distribution infrastructure supports cross-platform development, verification, release packaging, and delivery for an AI coding agent. The build system leverages a hybrid model where Cargo acts as the crate source of truth while Bazel handles hermetic compilation, toolchains, and remote execution caching via BuildBuddy `.bazelrc` configurations [.bazelrc:1-131](), [codex-rs/docs/bazel.md:3-5]().

The build matrix covers key platform triples across Cargo and Bazel build configurations:

| Platform | Target Triples | Build Configuration / Runner |
|---|---|---|
| macOS | `aarch64-apple-darwin`, `x86_64-apple-darwin` | `macos-15-xlarge`, `ci-macos` [.github/workflows/bazel.yml:27-30](), [.bazelrc:120]() |
| Linux | `x86_64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `aarch64-unknown-linux-gnu` | `ubuntu-24.04`, `ci-linux` [.github/workflows/bazel.yml:33-36](), [.bazelrc:118]() |
| Windows | `x86_64-pc-windows-gnullvm`, `x86_64-pc-windows-msvc` | MSVC static CRT policy, sharded test legs [.github/workflows/bazel.yml:146-149](), [.bazelrc:19-20]() |

For more in-depth explanations, refer to child pages:
- For workspace organization, crate dependencies, and Bazel rules, see [Cargo Workspace and Bazel Build](#8.1).
- For workflows and changed path detection, see [CI Pipeline](#8.2).
- For platform build matrices and code signing, see [Release Pipeline](#8.3).
- For packaging scripts and registry publishing, see [Distribution Channels](#8.4).
- For patched shell compilation, see [Shell Tool MCP Build System](#8.5).

Sources: [.github/workflows/bazel.yml:27-44](), [.bazelrc:19-20](), [.bazelrc:118-122](), [codex-rs/docs/bazel.md:3-5]()

---

## 8.1 Cargo Workspace and Bazel Build

Codex adopts a hybrid build system combining Cargo for Rust package management with Bazel (`.bazelrc`) for hermetic builds, caching, and remote execution [codex-rs/docs/bazel.md:3-5](). Cargo manages dependencies within `codex-rs/`, runs tests, and builds development binaries, while Bazel orchestrates complex cross-platform builds with support for multiple toolchains and remote caching via BuildBuddy [codex-rs/docs/bazel.md:33-75](). A shared stack size of 8 MiB (`RUST_MIN_STACK=8388608`) is configured for Rust tests to ensure stability across platforms [.bazelrc:53](), [justfile:8]().

### Diagram: Hybrid Build System Integration

```mermaid
graph TD
    Cargo["Cargo Workspace<br/>codex-rs/Cargo.toml"] -->|Manages Crates| RustCrates["Rust Crates<br/>codex-core, codex-cli, etc"]
    Bazel["Bazel Build<br/>.bazelrc / MODULE.bazel"] -->|Hermetic Compilation| RemoteCache["BuildBuddy Remote Cache<br/>common:buildbuddy-generic"]
    Bazel -->|Compiles| TargetBinaries["Production Binaries<br/>//codex-rs/cli:codex"]
```

Sources: [.bazelrc:1-131](), [codex-rs/docs/bazel.md:3-131](), [justfile:8]()

For detailed workspace organization, crate dependency graphs, and Bzlmod rules, see [Cargo Workspace and Bazel Build](#8.1).

Sources: [.bazelrc:1-131](), [codex-rs/docs/bazel.md:3-131](), [justfile:8]()

---

## 8.2 CI Pipeline

The continuous integration system ensures code quality, correctness, and compatibility across supported platforms and toolchains [.github/workflows/README.md:1-37](). The `bazel.yml` workflow coordinates tests and clippy checks across Linux, macOS, and Windows shards [.github/workflows/bazel.yml:17-157](), utilizing `.github/scripts/run-bazel-ci.sh` to execute builds with BuildBuddy RBE or local fallbacks [.github/workflows/bazel.yml:105-110](), [.github/scripts/run-bazel-ci.sh:54-70](). Changed-path detection workflows in `rust-ci.yml` optimize PR validation runs [.github/workflows/rust-ci.yml:8-54]().

### Diagram: CI Workflow Execution Architecture

```mermaid
graph TD
    PR["pull_request"] --> Detect["Changed Path Detection<br/>.github/workflows/rust-ci.yml"]
    Detect --> BazelWf["BazelCIWorkflow<br/>.github/workflows/bazel.yml"]
    Push["push to main"] --> BazelWf
    
    BazelWf --> Prepare["PrepareBazelCI<br/>.github/actions/prepare-bazel-ci"]
    Prepare --> RunCi["RunBazelCi<br/>.github/scripts/run-bazel-ci.sh"]
    RunCi --> TestLinux["BazelTestLinux<br/>x86_64-unknown-linux-gnu"]
    RunCi --> TestMac["BazelTestMac<br/>aarch64-apple-darwin"]
    RunCi --> TestWin["BazelTestWindowsShard<br/>x86_64-pc-windows-gnullvm"]
```

Sources: [.github/workflows/bazel.yml:17-157](), [.github/workflows/rust-ci.yml:8-54](), [.github/scripts/run-bazel-ci.sh:54-70]()

For details on workflow steps, test matrix configuration, and MUSL cross-compilation, see [CI Pipeline](#8.2).

Sources: [.github/workflows/bazel.yml:1-181](), [.github/workflows/rust-ci.yml:1-161](), [.github/scripts/run-bazel-ci.sh:1-382]()

---

## 8.3 Release Pipeline

The release workflow automates building signed, optimized production binaries and packages upon tagging a release version (`rust-v*.*.*`) [.github/workflows/rust-release.yml:1-58](). Specialized release pipelines such as `rusty-v8-release.yml` and `rust-release-windows.yml` handle platform-specific pairing, MSVC toolchain environments, and static compilation profiles for components like `v8` [.github/workflows/rusty-v8-release.yml:1-199](), [.github/workflows/rust-release-windows.yml:1-123](), [.github/scripts/rusty_v8_bazel.py:1-43]().

For detailed information on platform build matrices, code signing, symbol archiving scripts, and patches, see [Release Pipeline](#8.3).

Sources: [.github/workflows/rust-release.yml:1-168](), [.github/workflows/rust-release-windows.yml:1-131](), [.github/workflows/rusty-v8-release.yml:1-199](), [.github/scripts/rusty_v8_bazel.py:1-43]()

---

## 8.4 Distribution Channels

Codex binaries and packages are distributed through multiple channels to satisfy different user needs and platforms, including npm registries, Homebrew formulas, WinGet packages, DotSlash execution wrappers, and GitHub Releases [justfile:39-43](). Packaging scripts such as `scripts/build_codex_package.py` bundle binaries and runtime dependencies for distribution [justfile:41-42]().

### Diagram: Distribution Target Mapping

```mermaid
graph LR
    CodexBin["CodexBinary<br/>//codex-rs/cli:codex"] --> GitHubRel["GitHub Releases"]
    CodexBin --> NpmReg["npmRegistry<br/>@openai/codex"]
    CodexBin --> PackageMgr["WinGet / Homebrew"]
    PackageAssembly["AssembleCodexPackage<br/>scripts/build_codex_package.py"] --> CodexBin
```

Sources: [justfile:39-43](), [.github/workflows/bazel.yml:88-94]()

For details on npm publishing, packaging scripts, and repository integrations, see [Distribution Channels](#8.4).

Sources: [justfile:39-43](), [.github/workflows/bazel.yml:88-94]()

---

## 8.5 Shell Tool MCP Build System

A specialized build pipeline exists for the `@openai/codex-shell-tool-mcp` npm package, which provides patched versions of Bash and Zsh shells supporting sandbox enforcement via an `EXEC_WRAPPER` environment variable.

For specific details on the build steps, patching, and OS variant handling, see [Shell Tool MCP Build System](#8.5).

Sources: [.github/workflows/bazel.yml:1-181]()

---

## References to Child Pages

- [Cargo Workspace and Bazel Build](#8.1)  
- [CI Pipeline](#8.2)  
- [Release Pipeline](#8.3)  
- [Distribution Channels](#8.4)  
- [Shell Tool MCP Build System](#8.5)

---

