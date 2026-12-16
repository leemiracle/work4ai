<!-- source: DeepWiki mcp.deepwiki.com · repo ccusage/ccusage · page 6 Build System and Infrastructure · fetched 2026-11-19 -->

# Build System and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [.github/actions/build-linux-native-package/action.yaml](.github/actions/build-linux-native-package/action.yaml)
- [.github/actions/build-macos-nix-native-package/action.yaml](.github/actions/build-macos-nix-native-package/action.yaml)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [justfile](justfile)
- [nix/checks.nix](nix/checks.nix)
- [nix/darwin-x64-package.nix](nix/darwin-x64-package.nix)
- [nix/dev-shell.nix](nix/dev-shell.nix)
- [nix/static-package.nix](nix/static-package.nix)
- [package.nix](package.nix)
- [rust/crates/ccusage-core/src/models-dev-pricing.json](rust/crates/ccusage-core/src/models-dev-pricing.json)

</details>



The `ccusage` repository utilizes a multi-layered build system designed for reproducibility, cross-platform portability, and automated quality assurance. The infrastructure spans Nix for environment orchestration, Cargo/Crane for Rust compilation, pnpm for JavaScript workspace management, and `just` as a unified task runner.

### System Architecture Overview

The build system is structured to bridge the gap between high-performance Rust binaries and the Node.js distribution ecosystem.

Title: Build System Data Flow
```mermaid
graph TD
    subgraph "Nix Layer (Reproducibility)"
        FLAKE["flake.nix"] --> DEV["dev-shell.nix"]
        FLAKE --> CRANE["crane (Rust Build)"]
        FLAKE --> CHECK["checks.nix"]
    end

    subgraph "Rust Layer (Performance)"
        CRANE --> CARGO["Cargo Workspace"]
        CARGO --> BIN["ccusage binary"]
    end

    subgraph "JS Layer (Distribution)"
        PNPM["pnpm-workspace.yaml"] --> APPS["apps/ccusage (Launcher)"]
        BIN --> PKGS["packages/* (Native Binaries)"]
        PKGS --> NPM["npm registry"]
    end

    JUST["justfile (Task Runner)"] -- "orchestrates" --> FLAKE
    JUST -- "orchestrates" --> CARGO
    JUST -- "orchestrates" --> PNPM
```
Sources: [flake.nix:49-61](), [justfile:1-17]()

---

### Layer 1: Nix Flake and Crane
The foundation of the repository is a Nix flake that provides a hermetic development environment and build pipeline.

*   **Reproducible Builds**: Using `crane`, the system builds Rust crates with granular caching of dependencies [flake.nix:10-10](), [package.nix:96-96]().
*   **Modular Architecture**: The flake uses `flake-parts` to organize logic into modules like `nix/packages.nix`, `nix/checks.nix`, and `nix/dev-shell.nix` [flake.nix:49-61]().
*   **Static and Cross-Platform Packaging**:
    *   **Linux**: Cross-compiles to `musl` for a fully static binary via `ccusage-static` [nix/static-package.nix:8-16]().
    *   **macOS**: Supports both `arm64` (native) and `x64` (cross-compiled) builds, stripping unused dylibs like `libiconv` to ensure portability [nix/darwin-x64-package.nix:1-10](), [package.nix:55-60]().
*   **Quality Gates**: `nix flake check` aggregates multiple linters and testers, including `ccusage-clippy`, `ccusage-fmt`, `ccusage-hawk`, and `gitleaks` [nix/checks.nix:162-178]().
*   **Dev Environment**: `direnv` integration via `.envrc` ensures the shell is automatically populated with the correct toolchain, tracking changes to `flake.lock`, `rust-toolchain.toml`, and the `nix/` directory [.envrc:1-13]().

For details, see [Nix Flake Build System](#6.1).

Sources: [flake.nix:4-37](), [nix/dev-shell.nix:21-111](), [nix/static-package.nix:1-16](), [nix/checks.nix:162-178]()

---

### Layer 2: Task Runner (just)
While Nix handles the "how" of the build, `just` provides a user-friendly interface for developers. It acts as the single entry point for all common operations, importing module-specific justfiles from `apps/ccusage`, `docs`, and `rust` [justfile:14-16]().

| Command | Purpose | Underlying Tool |
| :--- | :--- | :--- |
| `just fmt` | Formats the entire repository | `nix fmt` (treefmt) [justfile:59-60]() |
| `just check` | Runs all CI quality gates locally | `nix flake check` [justfile:63-64]() |
| `just test` | Runs Rust and Node.js test suites | `rust::test` & `test-node` [justfile:47-48]() |
| `just schema` | Regenerates the JSON config schema | `nix run .#generate-schema` [justfile:71-72]() |
| `just update-litellm-pricing` | Updates LiteLLM pricing input | `nix flake update litellm` [justfile:85-87]() |
| `just gen-models-dev-pricing` | Updates committed pricing snapshots | `nix build .#models-dev-pricing` [justfile:90-95]() |

Sources: [justfile:1-102]()

---

### Layer 3: CI/CD Workflows
Automated workflows are managed via GitHub Actions, leveraging specialized runners for performance.

*   **Native Package Matrix**: Builds native binaries for various platforms (e.g., `linux-x64`, `darwin-arm64`) using composite actions that handle Nix caching and staging [.github/actions/build-linux-native-package/action.yaml:26-35](), [.github/actions/build-macos-nix-native-package/action.yaml:23-41]().
*   **Validation**: Every Linux build is verified to be statically linked (no `INTERP` header) to ensure it runs on end-user machines without a Nix store [nix/static-package.nix:98-103](), [.github/actions/build-linux-native-package/action.yaml:44-56]().
*   **Performance Benchmarking**: The system supports generating large fixtures (up to 1GiB) to compare performance across PRs [justfile:55-56]().

For details, see [CI/CD Workflows](#6.2).

Sources: [.github/actions/build-linux-native-package/action.yaml:1-76](), [nix/static-package.nix:98-103]()

---

### Layer 4: Pricing Data Pipeline
A specialized pipeline ensures the binary always has up-to-date token pricing without requiring manual updates.

Title: Pricing Data Integration
```mermaid
graph LR
    LITELLM["litellm (flake input)"] -- "flake.nix" --> PKG_ENV["CCUSAGE_PRICING_JSON_PATH"]
    MODELS_DEV["models-dev (flake input)"] -- "just gen-models-dev-pricing" --> SNAPSHOT["models-dev-pricing.json"]
    PKG_ENV -- "build.rs" --> RUST_BIN["ccusage binary"]
    SNAPSHOT -- "build.rs (embedding)" --> RUST_BIN
```
Sources: [package.nix:44-44](), [justfile:90-91](), [nix/dev-shell.nix:25-25]()

*   **LiteLLM**: Fetched as a flake input [flake.nix:20-23](). The path to its pricing JSON is passed to the Rust build via the `CCUSAGE_PRICING_JSON_PATH` environment variable [package.nix:44-44]().
*   **models.dev**: Transformed into a compact JSON snapshot (`models-dev-pricing.json`) using the `gen-models-dev-pricing` recipe [justfile:90-91](). This file is committed to `rust/crates/ccusage-core/src/` for offline stability [justfile:91-92]().
*   **Codex Fallbacks**: The pipeline also updates `codex-auto-review-fallbacks.json` used by the Codex adapter to resolve unknown model versions [justfile:91-93]().

For details, see [Pricing Data Pipeline](#6.3).

Sources: [flake.nix:20-27](), [justfile:85-102](), [package.nix:44-44](), [rust/crates/ccusage-core/src/models-dev-pricing.json:1-21]()

---

