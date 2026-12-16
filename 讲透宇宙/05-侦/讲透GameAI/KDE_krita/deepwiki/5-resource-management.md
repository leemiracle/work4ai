<!-- source: DeepWiki mcp.deepwiki.com · repo KDE/krita · page 5 Resource Management · fetched 2026-11-12 -->

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



## Purpose and Scope

The Resource Management system provides comprehensive infrastructure for discovering, caching, versioning, and organizing all resources in Krita (brushes, presets, patterns, palettes, gradients, workspaces, etc.). This system implements a three-tier architecture with SQLite database caching, pluggable storage backends, and Qt model integration for UI.

For information about how resources are used in the painting workflow, see [Painting System](#6). For UI components like resource choosers and tag widgets, see [Models and UI Integration](#5.3).

---

## Architecture Overview

The resource management system consists of four primary layers working together to provide fast, organized access to resources across multiple storage locations.

### System Layers

```mermaid
graph TB
    subgraph "Storage Layer"
        FOLDER["KisFolderStorage<br/>~/.local/share/krita"]
        BUNDLE["KisBundleStorage<br/>.bundle files"]
        MEMORY["KisMemoryStorage<br/>Temporary/Embedded"]
        ADOBE["Adobe Libraries<br/>.abr, .asl"]
    end
    
    subgraph "Database Layer"
        DB["KisResourceCacheDb<br/>resourcecache.sqlite"]
        TABLES["Tables:<br/>resources, versioned_resources<br/>tags, resource_tags<br/>storages, metadata"]
    end
    
    subgraph "Coordination Layer"
        LOCATOR["KisResourceLocator<br/>Singleton Manager"]
        SYNC["Synchronization<br/>Discovery & Updates"]
        CACHE["Resource Cache<br/>In-Memory"]
    end
    
    subgraph "Application Layer"
        MODELS["Qt Models:<br/>KisAllResourcesModel<br/>KisResourceModel<br/>KisTagModel"]
        PROXY["Proxy Models:<br/>KisTagFilterResourceProxyModel"]
    end
    
    FOLDER --> LOCATOR
    BUNDLE --> LOCATOR
    MEMORY --> LOCATOR
    ADOBE --> LOCATOR
    
    LOCATOR --> DB
    DB --> TABLES
    LOCATOR --> CACHE
    
    LOCATOR --> MODELS
    MODELS --> PROXY
```

**Sources:** `KisResourceLocator` definition [libs/resources/KisResourceLocator.h:32-361](), `KisResourceCacheDb` definition [libs/resources/KisResourceCacheDb.h:36-149](), `KisResourceStorage` definition [libs/resources/KisResourceStorage.h:116-215](), `KisResourceModel` definition [libs/resources/KisResourceModel.h:231-361]().

### Key Design Principles

| Principle | Implementation |
|-----------|---------------|
| **Single Source of Truth** | `KisResourceLocator` singleton manages all resource access [libs/resources/KisResourceLocator.h:57-72]() |
| **Metadata Caching** | SQLite database stores resource metadata for fast queries [libs/resources/KisResourceCacheDb.cpp:142-478]() |
| **Version Control** | Resources support versioning with `versioned_resources` table [libs/resources/KisResourceCacheDb.cpp:646-707]() |
| **Pluggable Storage** | Storage plugin architecture supports multiple backend types [libs/resources/KisResourceStorage.h:25-112]() |
| **Tag Organization** | Resources can be tagged for categorization and filtering [libs/resources/KisTagModel.h:44-160]() |
| **Lazy Loading** | Resources loaded on-demand, thumbnails cached separately [libs/resources/KisResourceLocator.cpp:317-406]() |

---

## Database Layer

### KisResourceCacheDb

`KisResourceCacheDb` provides static methods for interacting with the SQLite database `resourcecache.sqlite`. The database caches metadata about resources to enable fast queries without loading actual resource files.

```mermaid
graph LR
    subgraph "Database Schema Entities"
        RT["resource_types"]
        ST["storage_types"]
        STORAGES["storages"]
        RESOURCES["resources"]
        VERSIONED["versioned_resources"]
        TAGS["tags"]
        RTAGS["resource_tags"]
        METADATA["metadata"]
        TAGTRANS["tag_translations"]
    end
    
    RT --> RESOURCES
    ST --> STORAGES
    STORAGES --> RESOURCES
    RESOURCES --> VERSIONED
    RT --> TAGS
    RESOURCES --> RTAGS
    TAGS --> RTAGS
    TAGS --> TAGTRANS
```

**Sources:** Schema initialization in [libs/resources/KisResourceCacheDb.cpp:192-478]().

For details on the schema and synchronization logic, see [Storage and Database](#5.2).

---

## Storage Layer

### Storage Plugin Architecture

The storage system uses a plugin architecture to support different resource container formats. Each storage type implements the `KisStoragePlugin` interface.

```mermaid
graph TB
    REGISTRY["KisStoragePluginRegistry"]
    BASE["KisStoragePlugin"]
    FOLDER["KisFolderStorage"]
    BUNDLE["KisBundleStorage"]
    MEMORY["KisMemoryStorage"]
    WRAPPER["KisResourceStorage"]
    
    REGISTRY --> FOLDER
    REGISTRY --> BUNDLE
    REGISTRY --> MEMORY
    
    FOLDER -.implements.-> BASE
    BUNDLE -.implements.-> BASE
    MEMORY -.implements.-> BASE
    
    WRAPPER --> BASE
```

**Sources:** `KisStoragePlugin` interface [libs/resources/KisResourceStorage.h:25-112](), `KisResourceStorage` wrapper [libs/resources/KisResourceStorage.h:116-215]().

### Storage Types

| Storage Type | Class | Use Case |
|--------------|-------|----------|
| **Folder** | `KisFolderStorage` | User's local resources in `AppDataLocation` [libs/resources/KisFolderStorage.cpp:83-283]() |
| **Bundle** | `KisBundleStorage` | Read-only packaged `.bundle` archives [libs/resources/KisBundleStorage.cpp:1-450]() |
| **Memory** | `KisMemoryStorage` | Temporary or document-embedded resources [libs/resources/KisMemoryStorage.cpp:1-400]() |

For details on how specific plugins handle files, see [Storage and Database](#5.2).

---

## Resource Locator

### KisResourceLocator Role

`KisResourceLocator` is the singleton that coordinates the entire resource management system. It acts as the central interface between application code and resources.

**Initialization Flow:**
1. `initialize()` checks for the resource location [libs/resources/KisResourceLocator.cpp:78-133]().
2. `firstTimeInstallation()` handles initial system resource deployment [libs/resources/KisResourceLocator.cpp:337-509]().
3. `synchronizeDb()` scans storages and updates the SQLite cache [libs/resources/KisResourceLocator.cpp:1111-1250]().

**Resource Loading:**
Resources are retrieved via `resource()` which checks an in-memory `resourceCache` before hitting the database or storage [libs/resources/KisResourceLocator.cpp:317-406]().

For details on the locator's internal coordination, see [Resource Architecture](#5.1).

---

## Models and UI Integration

### Model Hierarchy

Krita uses Qt's Model/View framework to expose resources to UI components.

```mermaid
graph TB
    ALL["KisAllResourcesModel<br/>(Source)"]
    PROXY["KisResourceModel<br/>(Filter)"]
    TAG_PROXY["KisTagFilterResourceProxyModel<br/>(Search/Tag Filter)"]
    
    ALL --> PROXY
    PROXY --> TAG_PROXY
```

- **`KisAllResourcesModel`**: Direct interface to the database for a specific resource type [libs/resources/KisResourceModel.h:231-361]().
- **`KisResourceModel`**: Filters out inactive resources or specific storages [libs/resources/KisResourceModel.h:368-437]().
- **`KisTagFilterResourceProxyModel`**: Provides the final data for resource choosers, supporting text search and tag filtering [libs/resources/KisTagFilterResourceProxyModel.h:22-150]().

For details on UI widgets and model roles, see [Models and UI Integration](#5.3).

---

## Summary

The Resource Management system provides a sophisticated infrastructure for handling Krita's diverse resource types through:

- **Three-tier Architecture:** Storage plugins, SQLite database caching, Qt models.
- **Versioning Support:** Track resource changes with version history via `updateResource` [libs/resources/KisResourceLocator.cpp:663-710]().
- **Tag Organization:** Flexible categorization with many-to-many relationships in `resource_tags` [libs/resources/KisTagModel.h:44-160]().
- **Multiple Storage Types:** Folders, bundles, and memory-backed stores.

**Sources:** `libs/resources/KisResourceLocator.h`, `libs/resources/KisResourceCacheDb.h`, `libs/resources/KisResourceStorage.h`, `libs/resources/KisResourceModel.h`.

---

