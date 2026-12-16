<!-- source: DeepWiki mcp.deepwiki.com · repo fearkov/zakuro · page 8 Developer Tooling & CI · fetched 2026-11-16 -->

# Developer Tooling & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



The developer tooling and continuous integration (CI) infrastructure of Zakuro ensures code quality, cross-platform compatibility, and automated release distribution across Linux and Windows environments [.github/workflows/ci.yml:1-32] [.github/workflows/release.yml:1-65]. 

This is a parent page. For detailed technical guides, see the following child pages:
- [Debug Examples & Tracing Tools](#8.1) — Detailed overview of `zakuro-core` examples (`boot`, `trace`, `watch`, `probe`, `dump_archive`) and tracing mechanics.
- [CI, Release & Build Scripts](#8.2) — In-depth breakdown of GitHub Actions workflows, `build.rs` compilation scripts, shader compilation pipelines, and binary packaging.

---

## 8.1. Debug Examples & Tracing Tools

Zakuro provides specialized debugging examples and tracing binaries within `zakuro-core` to inspect emulation health, trace SVC calls, watch memory regions, probe hardware state, and dump container archives. These utilities help developers isolate regressions, analyze guest code behavior, and record trace logs without launching the full graphical frontend.

For details, see [Debug Examples & Tracing Tools](#8.1).

Sources: 
*(None cited directly in this section overview)*

---

## 8.2. CI, Release & Build Scripts

Continuous integration and automated releases are driven by GitHub Actions workflows defined in `.github/workflows/` [.github/workflows/ci.yml:1-32] [.github/workflows/release.yml:1-65]. The CI pipeline validates PRs and pushes by building and testing the entire workspace across `ubuntu-latest` and `windows-latest` runners [.github/workflows/ci.yml:10-14]. It installs necessary Linux system dependencies (such as ALSA development libraries and fonts for test rendering) and utilizes caching via `Swatinem/rust-cache` [.github/workflows/ci.yml:17-23].

The release workflow (`.github/workflows/release.yml`) triggers on semantic version tags (`v*`) or manual dispatch, cross-compiling release binaries, packing them into platform-specific archives (`zakuro-windows-x86_64.zip` and `zakuro-linux-x86_64.tar.gz`), and publishing them as GitHub releases with auto-generated notes [.github/workflows/release.yml:1-65].

```mermaid
graph TD
    PR["Pull Request / Push"] --> CI[.github/workflows/ci.yml]
    CI --> BuildTest["cargo build --release --workspace & cargo test"]
    Tag["Version Tag v*"] --> Release[.github/workflows/release.yml]
    Release --> Pack["Compress-Archive / tar czf"]
    Pack --> Publish["GitHub Release Publish"]

    sub: "Code Entities"
    CI -.->|Runs on| OS[ubuntu-latest / windows-latest]
    Release -.->|Builds| Bin[zakuro.exe / zakuro binary]
```
*Figure 8.1: CI and Release Workflow Pipelines.*

For details, see [CI, Release & Build Scripts](#8.2).

Sources:
- [.github/workflows/ci.yml:1-31]()
- [.github/workflows/release.yml:1-64]()

---

