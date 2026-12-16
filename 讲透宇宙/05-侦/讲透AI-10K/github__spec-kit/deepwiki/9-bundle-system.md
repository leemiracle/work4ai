<!-- source: DeepWiki mcp.deepwiki.com · repo github/spec-kit · page 9 Bundle System · fetched 2026-11-19 -->

# Bundle System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/add-community-bundle.md](.github/workflows/add-community-bundle.md)
- [.github/workflows/catalog-assign.yml](.github/workflows/catalog-assign.yml)
- [bundles/catalog.community.json](bundles/catalog.community.json)
- [docs/community/bundles.md](docs/community/bundles.md)
- [src/specify_cli/bundler/services/installer.py](src/specify_cli/bundler/services/installer.py)
- [src/specify_cli/commands/bundle/__init__.py](src/specify_cli/commands/bundle/__init__.py)
- [tests/contract/test_bundle_cli.py](tests/contract/test_bundle_cli.py)
- [tests/integration/test_bundler_install_flow.py](tests/integration/test_bundler_install_flow.py)
- [tests/integration/test_bundler_local_install.py](tests/integration/test_bundler_local_install.py)
- [tests/unit/test_bundle_download_url.py](tests/unit/test_bundle_download_url.py)

</details>



The **Bundle System** is a composition and distribution layer for Spec Kit. It allows developers to package existing primitives—**extensions, presets, workflows, and steps**—into a single, versioned, and role-oriented unit [[src/specify_cli/commands/bundle/__init__.py:1-7]]().

Unlike extensions or presets, bundles do not add new runtime logic themselves; instead, they curate a "stack" that can be installed in one step [[docs/community/bundles.md:6-8]](). Bundles provide a mechanism for teams to enforce standardized toolsets and methodologies across different projects while maintaining full provenance tracking for clean updates and removals via a managed record system [[src/specify_cli/bundler/services/installer.py:9-11]]().

## System Overview

The bundle system bridges high-level roles (e.g., "Security Engineer") to the specific code entities required to support those roles by resolving manifests into an executable installation plan.

### Conceptual Architecture
This diagram illustrates how the `bundle_app` CLI group orchestrates various primitive installers to reach the desired project state via the `bundler` service layer.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Role["Role: e.g., 'security-engineer'"]
        Stack["Curated Stack Definition"]
    end

    subgraph "Code Entity Space"
        CLI["bundle_app (src/specify_cli/commands/bundle/__init__.py)"]
        BM["BundleManifest (src/specify_cli/bundler/models/manifest.py)"]
        BC["Bundler (src/specify_cli/bundler/)"]
        IP["InstallPlan (src/specify_cli/bundler/services/resolver.py)"]
        
        subgraph "Primitive Installers"
            PI_ADAPTER["PrimitiveInstaller (src/specify_cli/bundler/services/installer.py)"]
            EI["ExtensionManager"]
            PI["PresetManager"]
            WI["WorkflowEngine"]
        end
    end

    Role --> Stack
    Stack --> BM
    BM --> CLI
    CLI --> BC
    BC --> IP
    IP --> PI_ADAPTER
    PI_ADAPTER --> EI
    PI_ADAPTER --> PI
    PI_ADAPTER --> WI
```
**Sources:** [[src/specify_cli/commands/bundle/__init__.py:27-38]](), [[src/specify_cli/bundler/services/installer.py:33-41]](), [[src/specify_cli/bundler/services/resolver.py:30-35]]().

### Component Resolution and Provenance
When a bundle is installed, the system generates an `InstallPlan` that resolves every reference against the `CatalogStack` [[src/specify_cli/commands/bundle/__init__.py:65-71]](). The results are recorded in a provenance file to ensure that removing a bundle only deletes the components it specifically contributed [[src/specify_cli/bundler/services/installer.py:66-87]]().

```mermaid
graph LR
    subgraph "Resolution Logic"
        Ref["ComponentRef (src/specify_cli/bundler/models/manifest.py)"]
        Cat["CatalogStack (src/specify_cli/bundler/services/catalog_stack.py)"]
        Local["_local_manifest_source (src/specify_cli/commands/bundle/__init__.py)"]
    end

    subgraph "Persistence"
        Record[".specify/bundles/.records.json"]
        Loader["load_records (src/specify_cli/bundler/models/records.py)"]
    end

    Ref --> Cat
    Ref --> Local
    Cat --> Loader
    Local --> Loader
    Loader --> Record
```
**Sources:** [[src/specify_cli/commands/bundle/__init__.py:25-25]](), [[src/specify_cli/bundler/services/installer.py:88-88]](), [[tests/integration/test_bundler_install_flow.py:14-16]]().

## Core Functionality

| Feature | Description |
| :--- | :--- |
| **Idempotency** | Components already present in a project are skipped unless a refresh is requested; `bundle update` re-applies pinned versions [[src/specify_cli/bundler/services/installer.py:59-87]](). |
| **Conflict Detection** | Detects integration mismatches, such as installing a bundle pinned to a specific AI integration into a project using a different one [[src/specify_cli/bundler/services/installer.py:90-94]](). |
| **Local Installation** | Supports installing from a directory, a `bundle.yml` file, or a `.zip` artifact fully offline [[tests/integration/test_bundler_local_install.py:28-56]](). |
| **Refcounted Removal** | Tracks which bundle "owns" which component; shared components are only removed when the last bundle using them is uninstalled [[tests/integration/test_bundler_install_flow.py:67-93]](). |
| **Project Bootstrapping** | Reuses the `init` command machinery to scaffold a project if a bundle is installed in a non-project directory [[src/specify_cli/commands/bundle/__init__.py:99-135]](). |
| **Community Catalog** | A curated list of bundles like `sicario-spec` and `specassay` available for discovery [[bundles/catalog.community.json:1-57]](). |

## Detailed Guides

### [Using Bundles](#9.1)
Covers the day-to-day lifecycle of bundles from a user perspective. This includes searching for bundles in the community catalog, inspecting metadata via `bundle info`, and managing updates [[src/specify_cli/commands/bundle/__init__.py:151-210]]().
*   **Key Command:** `specify bundle install <bundle_id>`
*   **For details, see [Using Bundles](#9.1).**

### [Creating and Publishing Bundles](#9.2)
Provides instructions for authors on how to write a `bundle.yml` manifest, validate it with `bundle validate`, and build distributable artifacts via `specify bundle build` [[tests/integration/test_bundler_local_install.py:42-56]](). Includes details on submitting to the community catalog via GitHub issues [[.github/workflows/catalog-assign.yml:1-19]]().
*   **Key Command:** `specify bundle build`
*   **For details, see [Creating and Publishing Bundles](#9.2).**

### [Bundle Architecture](#9.3)
A deep dive into the internal mechanics of the `src/specify_cli/bundler/` package, including the `BundleManifest` model, the `InstallPlan` resolution logic, and the `PrimitiveInstaller` protocol for dispatching to extensions and presets [[src/specify_cli/bundler/services/installer.py:33-41]](), [[src/specify_cli/bundler/services/resolver.py:1-20]]().
*   **Key Module:** `src/specify_cli/bundler/`
*   **For details, see [Bundle Architecture](#9.3).**

---
**Sources:**
* [[src/specify_cli/commands/bundle/__init__.py:1-210]]()
* [[src/specify_cli/bundler/services/installer.py:1-163]]()
* [[tests/contract/test_bundle_cli.py:1-137]]()
* [[tests/integration/test_bundler_local_install.py:1-193]]()
* [[bundles/catalog.community.json:1-57]]()
* [[docs/community/bundles.md:1-59]]()

---

