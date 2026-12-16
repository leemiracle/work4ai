<!-- source: DeepWiki mcp.deepwiki.com · repo MeteorNOX/DeepSeek-Balance-Whale-Widget · page 5 Project Operations · fetched 2026-11-13 -->

# Project Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [PROVENANCE.md](PROVENANCE.md)

</details>



## Purpose and Scope

This page provides a high-level overview of release management, CI/CD automation, licensing scope, and asset governance for the `DeepSeek-Balance-Whale-Widget` codebase. 

As a parent page, it summarizes the operational workflows and governance policies while deferring detailed technical specifications to its child pages.

Sources: [.github/workflows/publish.yml:1-124](), [PROVENANCE.md:1-35]()

---

## CI/CD: npm Publish Workflow

The automated release pipeline is driven by GitHub Actions through `.github/workflows/publish.yml` [.github/workflows/publish.yml:1-124](). Triggered on pushes to the `main` branch or via manual workflow dispatch [.github/workflows/publish.yml:8-11], the pipeline uses OIDC trusted publishing to securely authenticate with the npm registry without storing long-lived tokens [.github/workflows/publish.yml:37-48]. 

Before publishing, the workflow queries the npm registry to verify if the version specified in `package.json` already exists [.github/workflows/publish.yml:54-65]. If unreleased, it publishes the package [.github/workflows/publish.yml:67-72], computes a structured changelog by extracting merged pull requests since the previous tag [.github/workflows/publish.yml:75-108], and idempotently creates a matching GitHub Release [.github/workflows/publish.yml:111-124].

```mermaid
graph TD
    A["PushToMain"] --> B["publish.yml (GitHub Actions)"]
    B --> C["CheckNpmVersion (.github/workflows/publish.yml:54-65)"]
    C -->|Not Published| D["PublishToNpm (.github/workflows/publish.yml:67-72)"]
    C -->|Not Published| E["BuildChangelog (.github/workflows/publish.yml:75-108)"]
    E --> F["CreateGitHubRelease (.github/workflows/publish.yml:111-124)"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 5.1: CI/CD Pipeline Execution Flow.*

For detailed configuration, OIDC setup, and changelog diffing scripts, see [CI/CD: npm Publish Workflow](#5.1).

Sources: [.github/workflows/publish.yml:1-124]()

---

## Licensing, Provenance & Asset Hygiene

The repository enforces a clear boundary between source code and binary or graphical assets [PROVENANCE.md:1-11](). All source code files, configuration patches, and documentation are distributed under the MIT license, whereas multimedia assets located in `assets/` are provided on an as-is basis [PROVENANCE.md:9-10]().

To maintain security and asset hygiene, all packaged PNG assets undergo a metadata stripping pipeline that removes embedded EXIF and text chunks (`eXIf`, `iTXt`, `tEXt`, `zTXt`) while preserving rendering integrity (`IHDR`, `IDAT`, `IEND`) [PROVENANCE.md:26-32](). A straightforward takedown and review workflow handles copyright or licensing inquiries [PROVENANCE.md:33-35]().

```mermaid
graph TD
    A["RepositoryRoot"] --> B["SourceCode (lib/, cordis.patch.yml)"]
    B --> C["MIT License (PROVENANCE.md:9)"]
    A --> D["BinaryAssets (assets/**)"]
    D --> E["As-Is Distribution (PROVENANCE.md:10)"]
    D --> F["MetadataStrippingPipeline (PROVENANCE.md:28)"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 5.2: Asset and Licensing Governance Model.*

For full details regarding license boundaries, provenance tables, and the asset scrubbing pipeline, see [Licensing, Provenance & Asset Hygiene](#5.2).

Sources: [PROVENANCE.md:1-35]()

---

