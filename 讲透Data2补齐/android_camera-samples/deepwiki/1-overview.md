<!-- source: DeepWiki mcp.deepwiki.com · repo android/camera-samples · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt](app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt)
- [docs/screenshots/home.png](docs/screenshots/home.png)
- [docs/screenshots/home_filtered.png](docs/screenshots/home_filtered.png)

</details>



## Purpose and Scope

The **Android Camera Samples Catalog** is a single, stand-alone Android application that demonstrates the capabilities of the **Camera2** and **CameraX** APIs through a unified catalog of small, self-contained, **Compose-first** samples [README.md:1-6](). Rather than scattering disparate codebases across multiple projects, this catalog hosts approximately 30 focused sample modules. Each sample isolates a single feature—such as still capture, video recording, machine learning analysis, or vendor extensions—while leveraging a shared scaffolding layer to eliminate boilerplate [README.md:4-6]().

As a parent overview page, this document introduces the repository's module graph, architectural philosophy, and catalog structure. For hands-on instructions, see [Getting Started](#1.1). For coding rules, the UDF triad, and contributor standards, see [Repository Conventions and AGENTS Guide](#1.2).

Sources: [README.md:1-6](), [AGENTS.md:8-12]()

---

## Module Graph and Architecture

The project is structured as an acyclic Gradle multi-module graph [AGENTS.md:33-44](). The core shared layers (`:core-theme`, `:core-camera`, `:core-ui`) encapsulate design tokens, camera controllers, and reusable UI components, allowing individual sample modules under `samples/` to concentrate strictly on feature implementation [README.md:77-94]().

```mermaid
graph TD
    subgraph AppNamespace [":app Module"]
        MainActivity["MainActivity"]
        CatalogApp["CatalogApp"]
    end

    subgraph CoreLayers ["Shared Core Modules"]
        CoreTheme[":core-theme"]
        CoreCamera[":core-camera"]
        CoreUi[":core-ui"]
    end

    subgraph SampleModules ["Sample Library Modules"]
        SampleItem["samples/{api}-{feature}"]
    end

    MainActivity --> CatalogApp
    CatalogApp --> SampleItem
    SampleItem --> CoreCamera
    SampleItem --> CoreUi
    CoreUi --> CoreTheme
    CoreUi --> CoreCamera

    style AppNamespace fill:none,stroke:#333,stroke-width:1px
    style CoreLayers fill:none,stroke:#333,stroke-width:1px
    style SampleModules fill:none,stroke:#333,stroke-width:1px
```

Sources: [README.md:77-94](), [AGENTS.md:33-44]()

---

## Catalog Registry and Navigation

The catalog is driven by a central domain registry, `sampleCatalog`, defined in [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:56-145](). Each sample is registered as a `SampleCatalogItem` specifying its metadata, category, tags, route string, and a composable entry point [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:58-65](). The application shell dynamically constructs the Navigation-Compose `NavHost` from this list [README.md:95-97]().

```mermaid
graph TD
    subgraph DomainRegistry ["Domain Space"]
        Catalog["sampleCatalog"]
        Item["SampleCatalogItem"]
    end

    subgraph AppNavigation ["App Shell Space"]
        NavHost["NavHost"]
        CatalogScreen["CatalogHomeGrid"]
    end

    Catalog -->|Contains| Item
    Item -->|Exposes route & screen| NavHost
    CatalogScreen -->|Renders items from| Catalog

    style DomainRegistry fill:none,stroke:#333,stroke-width:1px
    style AppNavigation fill:none,stroke:#333,stroke-width:1px
```

Sources: [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:56-145](), [README.md:95-97]()

---

## Child Pages Reference

Detailed documentation for building, running, and contributing to the repository is partitioned into the following child pages:

- **Getting Started (#1.1)** — Instructions on cloning the repository, required JDK/SDK toolchains, Gradle wrapper commands, and executing specific samples.
- **Repository Conventions and AGENTS Guide (#1.2)** — Enforcement of the UDF triad (`UiState` / `ViewModel` / `Controller` / `Screen`), the Viewfinder rule, Hilt dependency injection, module naming rules, and contributor guidelines defined in `AGENTS.md`.

Sources: [README.md:20-28](), [AGENTS.md:13-32]()

---

