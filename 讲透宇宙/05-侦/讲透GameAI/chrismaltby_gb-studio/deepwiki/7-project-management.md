<!-- source: DeepWiki mcp.deepwiki.com · repo chrismaltby/gb-studio · page 7 Project Management · fetched 2026-11-12 -->

# Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- appData/engine/engine.json
- src/lib/project/ejectEngineChangelog.ts
- src/lib/project/loadProjectData.ts
- src/lib/project/migration/helpers.ts
- src/lib/project/migration/migrateProjectResources.ts
- src/lib/project/migration/versions/410to420.ts
- test/migrate/migrateProjectResources.test.ts
- test/migrate/migrationHelpers.test.ts
- test/migrate/versions/migrate410to420.test.ts

</details>



This document provides an overview of GB Studio's project management system, which handles project creation, templates, settings, versioning, and migration. It covers how projects are structured, managed, and migrated between different versions of the GB Studio engine. For information about building and exporting projects, see [Build & Export](#7.3).

## Overview & Scoping

Project management in GB Studio governs the entire lifecycle of a game project—from initialization using templates (`appData/templates`), through loading and resource saving (`src/lib/project/loadProjectData.ts`), to resource versioning and migration (`src/lib/project/migration/migrateProjectResources.ts`). 

This page acts as a high-level parent guide. For deep technical implementations, refer to the following child pages:
- [Templates & Projects](#7.1) — Explain project templates in `appData/templates`, project creation, `.gbsproj`/`.gbsres` resource format, loading and saving.
- [Settings](#7.2) — Detail the settings state, settings page sections, engine fields and app preferences.
- [Build & Export](#7.3) — Document `buildGame` actions, ROM/web/Pocket export, web templates and engine ejection.
- [Migration & Versioning](#7.4) — Explain project resource migrations, legacy version migration, engine changelog and migrate warnings.

Sources: [src/lib/project/loadProjectData.ts:78-104](), [src/lib/project/migration/migrateProjectResources.ts:46-57]()

## Project Templates & Formats

GB Studio uses structured project files (`.gbsproj`) alongside directory-based resource schemas (`.gbsres`) to track entities, metadata, and assets. Built-in templates provide starting configurations for new projects.

```mermaid
graph TD
    subgraph "Project Structure Space"
        Proj["Project File (.gbsproj)"] -->|metadata| Meta[ProjectMetadataResource]
        Proj -->|schema| EngineSchema[EngineSchema]
        ResFolder["Resource Folders"] -->|scenes| Scenes[Scene Resources]
        ResFolder -->|assets| Assets[Backgrounds, Sprites, Music]
    end
    
    subgraph "Code Entity Space"
        LoadProj["loadProjectData.ts"] -->|loadProject| Proj
        Migrate["migrateProjectResources.ts"] -->|updates| ResFolder
    end

    Proj -.->|processed by| LoadProj
    ResFolder -.->|loaded by| LoadProj
```

Sources: [appData/templates/blank/project.gbsproj](), [src/lib/project/loadProjectData.ts:78-104]()

## Settings & Configuration

Project settings control core engine behaviors, build targets, audio configurations, and custom engine fields defined in `appData/engine/engine.json`. Engine fields allow developers to tweak gameplay variables (such as platformer physics velocities and accelerations) directly from the editor UI.

For details, see [Settings](#7.2).

Sources: [appData/engine/engine.json:1-48]()

## Migration & Versioning

Projects maintain a version string (`_version`) and release marker (`_release`) inside their metadata. When loading an older project, `loadProjectData.ts` invokes legacy and resource migration pipelines (`migrateProjectResources.ts`) to upgrade events and engine field schemas safely without mutating original structures.

```mermaid
graph TD
    subgraph "Migration Flow"
        Original["Original Project JSON"] -->|isProjectMetadataResource?| Check{Legacy vs Resource}
        Check -->|Legacy| LegacyMigrate["migrateLegacyProject"]
        Check -->|Modern| LoadRes["loadProjectResources"]
        LegacyMigrate --> Pipeline["migrateProjectResources"]
        LoadRes --> Pipeline
        Pipeline -->|Applies version steps| Latest["Latest Project Version"]
    end

    subgraph "Code Entity Space"
        Pipeline -->|defined in| Migrators["migrateProjectResources.ts"]
        Migrators -->|uses helper| Apply[applyProjectResourcesMigration]
    end
```

Sources: [src/lib/project/loadProjectData.ts:78-95](), [src/lib/project/migration/migrateProjectResources.ts:46-57](), [src/lib/project/migration/helpers.ts:33-51]()

## Build & Export

Project build orchestration manages compilation workflows, exporting to ROM formats, web targets, and Analogue Pocket targets, as well as engine ejection for advanced C/Assembly modifications.

For details, see [Build & Export](#7.3).

Sources: [src/lib/project/ejectEngineChangelog.ts:1-27]()

---

