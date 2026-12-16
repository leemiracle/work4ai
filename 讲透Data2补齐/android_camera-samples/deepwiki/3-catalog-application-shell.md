<!-- source: DeepWiki mcp.deepwiki.com · repo android/camera-samples · page 3 Catalog Application Shell · fetched 2026-11-22 -->

# Catalog Application Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/build.gradle.kts](app/build.gradle.kts)
- [app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt](app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt)

</details>



The `:app` module acts as the single entry point and application shell for the Android Camera Samples Catalog [app/build.gradle.kts:16-126](). It aggregates roughly 30 individual Camera2 and CameraX sample modules, providing a unified Compose-first navigation container, a dynamic sample registry, the catalog home screen UI, and global permission handling. 

This parent page provides a high-level overview of the application shell architecture. For detailed breakdowns of specific sub-systems, refer to the child pages:
- [Sample Catalog Registry and Navigation](#3.1)
- [Home Screen UI and Cards](#3.2)
- [Permissions Handling](#3.3)

---

## 1. Module Overview and Entry Point

The `:app` module depends on `:core-theme` and every individual sample module in the workspace, wiring them into a single installable APK [app/build.gradle.kts:82-118](). The primary user interface entry point is `CatalogApp`, a root composable that manages the application's top-level lifecycle events, permission state, and navigation graph [app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:95-160]().

```mermaid
graph TD
    sub:app[":app module"]
    MainActivity["MainActivity.kt"] --> CatalogApp["CatalogApp()"]
    CatalogApp --> NavHost["NavHost"]
    CatalogApp --> PermState["Camera Permission State"]
    NavHost --> HomeScreen["HomeScreen"]
    NavHost --> SampleRoutes["Sample Destinations"]
    
    Sources: ["app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:95-160()", "app/build.gradle.kts:82-118()"]
```

Sources: `app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:95-160()`, `app/build.gradle.kts:82-118()`

---

## 2. Sample Registry and Navigation Host

The catalog dynamically builds its navigation routes from a centralized registry of sample metadata. Using Jetpack Navigation Compose with Kotlin serialization, `CatalogApp` hosts both the home screen grid and the individual camera sample screens, routing user taps directly to the appropriate sample composable destination.

For details on how routes, categories, and tags are defined and dynamically loaded, see [Sample Catalog Registry and Navigation](#3.1).

```mermaid
graph LR
    Registry["sampleCatalog"] --> Items["SampleCatalogItem List"]
    Items --> NavBuilder["Navigation NavHost"]
    NavBuilder --> HomeRoute["HomeScreen"]
    NavBuilder --> SampleRoutes["Dynamic Sample Routes"]

    Sources: ["app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:157-160()"]
```

Sources: `app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:157-160()`

---

## 3. Home Screen UI and Cards

The catalog home screen presents the collection of samples using a responsive vertical grid layout. It features header metadata, interactive filter pills for sorting by category or API type (`CameraX` vs `Camera2`), and customized card components (`CatalogWideCard` and `CatalogRowCard`) driven by localized string resources.

For details on the UI layout, filter logic, and card designs, see [Home Screen UI and Cards](#3.2).

```mermaid
graph TD
    Grid["LazyVerticalGrid"] --> Header["Catalog Header & Filters"]
    Grid --> WideCard["CatalogWideCard"]
    Grid --> RowCard["CatalogRowCard"]
    
    Sources: ["app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:49-52()"]
```

Sources: `app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:49-52()`

---

## 4. Permissions Handling

Because camera samples require hardware access, the application shell implements a robust runtime permissions workflow. It checks for `Manifest.permission.CAMERA` upon launch [app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:101-108](), launches system permission requests via `rememberLauncherForActivityResult` [app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:112-122](), and monitors lifecycle resume events to handle changes made via system settings [app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:125-149]().

For details on manifest declarations, rationale flows, and permanently denied states, see [Permissions Handling](#3.3).

```mermaid
graph TD
    AppLaunch["CatalogApp Launch"] --> CheckPerm["Check CAMERA Permission"]
    CheckPerm -- Granted --> ShowHome["Display Home Grid"]
    CheckPerm -- Denied --> RequestPerm["Launch Permission Request"]
    RequestPerm --> ResultHandler["Handle Result / Permanent Denial"]

    Sources: ["app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:101-155()"]
```

Sources: `app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:101-155()`

---

