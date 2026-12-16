<!-- source: DeepWiki mcp.deepwiki.com · repo herdrdev/herdr · page 12 Build, CI, and Release Infrastructure · fetched 2026-11-16 -->

# Build, CI, and Release Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/herdr-throwaway-repro/SKILL.md](.agents/skills/herdr-throwaway-repro/SKILL.md)
- [.github/APPROVED_CONTRIBUTORS](.github/APPROVED_CONTRIBUTORS)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/MAINTAINERS](.github/MAINTAINERS)
- [.github/workflows/build-artifacts-manual.yml](.github/workflows/build-artifacts-manual.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/label-next-release-issues.yml](.github/workflows/label-next-release-issues.yml)
- [.github/workflows/nix.yml](.github/workflows/nix.yml)
- [.github/workflows/pr-gate.yml](.github/workflows/pr-gate.yml)
- [.github/workflows/preview.yml](.github/workflows/preview.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.pi/prompts/pre-release-audit.md](.pi/prompts/pre-release-audit.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [build.rs](build.rs)
- [justfile](justfile)
- [nix/package.nix](nix/package.nix)

</details>



This page provides a high-level overview of Herdr's build system, continuous integration (CI) pipelines, and release automation. It outlines how the Rust workspace compiles alongside vendored Zig libraries (`libghostty-vt`), how GitHub Actions workflows enforce quality and drive publishing, and how maintenance tools support development tasks.

For detailed, in-depth documentation, please refer to the child pages:
- [CI Workflows and Release Automation](#12.1) — Covers `ci.yml`, `release.yml`, `preview.yml`, manual artifact builders, Nix package checks, and issue labeling tools.
- [Vendored Dependencies and Maintenance Scripts](#12.2) — Covers vendoring for `libghostty-vt` and `portable-pty`, Rust-to-Zig compilation via `build.rs`, and the Python/shell maintenance suite.

---

## 12.1 CI Workflows and Release Automation

Herdr relies on GitHub Actions and Nix configurations to automate testing, security checks, and cross-platform binary releases. The CI pipeline validates pull requests and pushes using strict linting (`cargo fmt`, `cargo clippy`), multi-platform tests via `cargo nextest`, and conventional commit inspections [.github/workflows/ci.yml:1-169](). 

Release pipelines—triggered via semantic version tags (`v*`) or preview tags (`preview-*`)—verify source consistency, run Nix flake checks (`nix flake check`), and package binaries for Linux, macOS, and Windows [.github/workflows/release.yml:1-190](), [.github/workflows/preview.yml:1-177]().

Diagram: CI and Release Automation Architecture
```mermaid
flowchart TD
    Trigger["Git Push or PR"] --> CIWorkflows[".github/workflows/ci.yml"]
    CIWorkflows --> Lint["cargo clippy & cargo fmt"]
    CIWorkflows --> Test["cargo nextest"]
    TriggerTag["Tag v* or preview-*"] --> ReleaseWorkflows[".github/workflows/release.yml"]
    ReleaseWorkflows --> FlakeCheck["nix flake check"]
    ReleaseWorkflows --> BuildBins["Cargo Build & Packaging"]
```

Sources: [.github/workflows/ci.yml:1-169](), [.github/workflows/release.yml:1-190](), [.github/workflows/preview.yml:1-177]()

For detailed specifications on each workflow, manual artifact generation, and release tooling, see [CI Workflows and Release Automation](#12.1).

---

## 12.2 Vendored Dependencies and Maintenance Scripts

The build pipeline coordinates Rust and Zig compilation via `build.rs`, which sets up optimization levels (`LIBGHOSTTY_VT_OPTIMIZE`) and SIMD flags (`LIBGHOSTTY_VT_SIMD`) for `libghostty-vt` [build.rs:1-9](), [.github/workflows/release.yml:108-110](). Platform packages (such as Nix expressions in `nix/package.nix`) isolate these compilation steps and manage cargo locks and dependencies [nix/package.nix:34-72]().

Additionally, a comprehensive set of maintenance scripts inside the `scripts/` directory handles conventional commit validation, preview manifest generation, and documentation sanity checks.

Diagram: Build System Compilation Pipeline
```mermaid
flowchart TD
    BuildEntry["Cargo Build"] --> BuildRs["build.rs"]
    BuildRs --> EnvVars["Read LIBGHOSTTY_VT_OPTIMIZE & SIMD"]
    EnvVars --> ZigCompile["Compile libghostty-vt via Zig"]
    ZigCompile --> StaticLink["Link static library into herdr"]
```

Sources: [build.rs:1-9](), [nix/package.nix:34-72](), [.github/workflows/release.yml:108-110]()

For a deep dive into vendoring policies, `build.rs` internals, and the Python maintenance test suite, see [Vendored Dependencies and Maintenance Scripts](#12.2).

---

