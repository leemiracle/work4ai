<!-- source: DeepWiki mcp.deepwiki.com · repo KDE/krita · page 12 Localization and Distribution · fetched 2026-11-12 -->

# Localization and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Messages.sh
- action_i18n.pl

</details>



This section covers Krita's internationalization (i18n) infrastructure and multi-platform build and distribution systems. These systems enable Krita to support 16+ languages and reach users across different operating systems through various distribution channels.

**Key components:**
- **Internationalization (12.1)**: Translation workflow, gettext integration, resource name localization.
- **Build System (12.2)**: CMake configuration, dependency management, Qt version selection.
- **Platform Packaging and Deployment (12.3)**: AppImage creation, Steam depots, Windows/macOS/Android packaging.

## Translation System Overview

Krita uses KDE's gettext-based localization infrastructure. The translation domain is set to `"krita"` in [CMakeLists.txt:867](). The system supports 16+ languages, including Turkish, French, Chinese, Spanish, Dutch, and others.

### Translation Workflow Pipeline

The `Messages.sh` script orchestrates the extraction of translatable strings from C++ source files, QML, `.ui` files, and even brush/palette resource names [Messages.sh:1-33]().

**Translation workflow from source to runtime**

```mermaid
graph LR
    subgraph "Source Code"
        CPP["C++ Code<br/>i18n() macros"]
        QML["QML Code<br/>qsTr() macros"]
        XML["XML Resources<br/>translatable names"]
        PY["Python Code<br/>gettext"]
    end
    
    subgraph "Extraction"
        MSH["Messages.sh<br/>Extraction Script"]
        EXTRACTRC["extractrc<br/>UI/XML extraction"]
        ACTI18N["action_i18n.pl<br/>Action extraction"]
        POT["krita.pot<br/>Template file"]
    end
    
    subgraph "Translation"
        PO["po/*/krita.po<br/>Language files"]
        TRANSLATORS["Translators<br/>16+ languages"]
    end
    
    subgraph "Compilation & Runtime"
        MO[".mo catalogs<br/>Binary format"]
        I18N["i18n() call<br/>Runtime lookup"]
    end
    
    CPP --> MSH
    QML --> MSH
    XML --> MSH
    PY --> MSH
    MSH --> EXTRACTRC
    MSH --> ACTI18N
    EXTRACTRC --> POT
    ACTI18N --> POT
    POT --> PO
    TRANSLATORS --> PO
    PO --> MO
    MO --> I18N
```

The script `action_i18n.pl` specifically handles extracting strings from `.action` files, ensuring that tooltips and action names are localized [action_i18n.pl:15-16](). It uses context-aware extraction to provide translators with information about where a string appears (e.g., in a Menu or ToolBar) [action_i18n.pl:66-82]().

For details, see [Internationalization](#12.1).

Sources: [Messages.sh:1-33](), [action_i18n.pl:15-16](), [action_i18n.pl:66-82](), [CMakeLists.txt:867]()

## Build System Architecture

Krita's build system is based on CMake with support for both Qt5 and Qt6. The main configuration file [CMakeLists.txt:1-1196]() defines version constants, compiler settings, dependency detection, and build options.

### Version Management and Branding

Version constants are defined in [CMakeLists.txt:134-163]() and determine the application version string and branding channel.

**Version configuration and branding system**

```mermaid
graph TB
    subgraph "Version Constants"
        VERMAJOR["KRITA_STABLE_VERSION_MAJOR"]
        VERMINOR["KRITA_STABLE_VERSION_MINOR"]
        VERRELEASE["KRITA_VERSION_RELEASE"]
    end
    
    subgraph "Branding Selection"
        BRANDING["BRANDING variable"]
        DEFAULT["default<br/>Stable releases"]
        BETABRAND["Beta<br/>Beta/RC releases"]
        PLUS["Plus<br/>Stable branch alpha"]
        NEXT["Next<br/>Master branch alpha"]
    end
    
    subgraph "Code Entities"
        KVER["kritaversion.h<br/>Generated header"]
    end
    
    VERMAJOR --> KVER
    VERMINOR --> KVER
    VERRELEASE --> KVER
    BRANDING --> KVER
```

The `KRITA_VERSION_STRING` is set to `"5.3.0-prealpha"` for Qt5 builds and `"6.0.0-prealpha"` for Qt6 builds [CMakeLists.txt:134-163](). Git information is automatically extracted and stored in `KRITA_GIT_SHA1_STRING` [CMakeLists.txt:223-234]().

### Qt Version Selection

Krita supports both Qt5 (minimum 5.15.0) and Qt6 (minimum 6.0.0), selected via the `BUILD_WITH_QT6` option [CMakeLists.txt:14-22]().

### Platform-Specific Configuration

Platform detection and compiler flags are configured based on the target OS:
*   **macOS**: Handles RPATH and architecture detection [CMakeLists.txt:87-113]().
*   **Windows**: Configures stack size (4MB) and security flags like ASLR/CFG [CMakeLists.txt:251-305]().
*   **Android**: Configures 16K page alignment for newer NDKs [CMakeLists.txt:293-305]().

For details, see [Build System and Dependencies](#12.2).

Sources: [CMakeLists.txt:14-22](), [CMakeLists.txt:87-113](), [CMakeLists.txt:134-163](), [CMakeLists.txt:223-234](), [CMakeLists.txt:251-305]()

## Platform Packaging and Distribution

Krita is distributed through multiple channels including AppImages, Steam, Windows Store (MSIX), and Google Play (APK).

### Linux AppImage Pipeline

The Linux distribution is primarily delivered as AppImages with delta update support via `zsync`. The build process is orchestrated by three sequential scripts:
1.  `build-deps.sh`: Builds all external dependencies (Qt, FFmpeg, etc.) using CMake's `ExternalProject` [packaging/linux/appimage/build-deps.sh:1-160]().
2.  `build-krita.sh`: Compiles Krita and installs it into an `AppDir` structure [packaging/linux/appimage/build-krita.sh:1-112]().
3.  `build-image.sh`: Uses `linuxdeployqt` to bundle dependencies and generates the final `.AppImage` and `.zsync` files [packaging/linux/appimage/build-image.sh:1-380]().

**AppImage Build Pipeline**

```mermaid
graph TD
    subgraph "Build Stages"
        BDEPS["build-deps.sh"]
        BKRITA["build-krita.sh"]
        BIMAGE["build-image.sh"]
    end
    
    subgraph "Outputs"
        DEPS["deps/usr/"]
        APPDIR["krita.appdir/"]
        AIMG["krita-*.AppImage"]
        ZSYNC["*.zsync"]
    end
    
    BDEPS --> DEPS
    DEPS --> BKRITA
    BKRITA --> APPDIR
    APPDIR --> BIMAGE
    BIMAGE --> AIMG
    BIMAGE --> ZSYNC
```

### Update Channels

Krita uses channel routing to manage updates. The `build-image.sh` script determines the update channel (Stable, Beta, Plus, or Next) based on the git branch and version flags, which then dictates the `zsync` URL [packaging/linux/appimage/build-image.sh:108-142]().

For details, see [Platform Packaging and Deployment](#12.3).

Sources: [packaging/linux/appimage/build-deps.sh:1-160](), [packaging/linux/appimage/build-krita.sh:1-112](), [packaging/linux/appimage/build-image.sh:1-380](), [packaging/linux/appimage/build-image.sh:108-142]()

---

