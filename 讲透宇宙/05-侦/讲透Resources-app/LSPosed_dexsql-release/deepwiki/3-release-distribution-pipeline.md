<!-- source: DeepWiki mcp.deepwiki.com · repo LSPosed/dexsql-release · page 3 Release & Distribution Pipeline · fetched 2026-11-16 -->

# Release & Distribution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/registry.yml](.github/workflows/registry.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



## Purpose and Scope

The release and distribution pipeline automates the compilation, testing, packaging, and publishing of `dexsql` binaries and Model Context Protocol (MCP) bundles. Operating via GitHub Actions workflows defined in `.github/workflows/release.yml` [.github/workflows/release.yml:1-37]() and `.github/workflows/registry.yml` [.github/workflows/registry.yml:1-35](), the pipeline pulls source code from the private repository `LSPosed/dexsql`, builds optimized binaries across a multi-platform matrix, executes smoke tests, generates cryptographic checksums, and publishes official releases alongside registry packages.

Sources: [.github/workflows/release.yml:1-37](), [.github/workflows/registry.yml:1-35]()

---

## 3.1. Build & Release Workflow

The build workflow coordinates version resolution, matrix compilation, and asset distribution [.github/workflows/release.yml:37-189](). Triggered either by a repository dispatch event (`dexsql-tag`) from the private source repository or manual workflow dispatch, the pipeline first runs a `resolve` job to identify the target Git tag and commit hash using a read-only deploy key (`DEXSQL_DEPLOY_KEY`) [.github/workflows/release.yml:46-87](). 

Once resolved, a parameterized `build` job fans out across a cross-platform matrix covering Linux, macOS, and Windows architectures [.github/workflows/release.yml:88-119](). It employs `cargo-zigbuild` on Linux targets to link against older glibc versions for maximum compatibility, runs automated smoke tests for critical platforms, uploads binary artifacts, and securely archives encrypted build logs upon failure [.github/workflows/release.yml:146-189]().

For details, see [Build & Release Workflow](#3.1).

Title: Build Pipeline Entity Association
```mermaid
graph TD
    A["resolve job"] -->|outputs tag and commit| B["build job matrix"]
    B -->|cargo-zigbuild| C["target binary compilation"]
    C -->|smoke tests| D["dist/dexsql artifacts"]
```
Sources: [.github/workflows/release.yml:37-182]()

---

## 3.2. MCP Bundle & Registry Publishing

The registry workflow takes published release assets and prepares them for distribution via the official Model Context Protocol (MCP) Registry [.github/workflows/registry.yml:1-35](). Executed on a macOS runner, it downloads the platform-specific binaries, verifies their cryptographic integrity via `SHA256SUMS`, and packs them into a universal bundle (`dexsql.mcpb`) [.github/workflows/registry.yml:44-93]().

To satisfy MCP bundle specifications, the workflow combines Apple Silicon and Intel macOS binaries into a single universal executable via `lipo`, constructs compliant `manifest.json` and `server.json` configuration files, and authenticates against the MCP Registry using DNS-based Ed5519 signatures (`mcp-publisher login dns`) linked to the `lsposed.org` domain [.github/workflows/registry.yml:53-126]().

For details, see [MCP Bundle & Registry Publishing](#3.2).

Title: Registry Publishing Entity Association
```mermaid
graph TD
    A["registry job"] -->|download and verify binaries| B["lipo universal binary"]
    B -->|manifest.json packaging| C["dexsql.mcpb bundle"]
    C -->|server.json generation| D["mcp-publisher publish"]
```
Sources: [.github/workflows/registry.yml:36-126]()

---

