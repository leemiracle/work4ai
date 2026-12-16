<!-- source: DeepWiki mcp.deepwiki.com · repo vaibhavpandeyvpz/apkstudio · page 5 Development & Build System · fetched 2026-11-16 -->

# Development & Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [apkstudio.pro](apkstudio.pro)
- [build/linux.sh](build/linux.sh)
- [build/osx.sh](build/osx.sh)
- [resources/all.qrc](resources/all.qrc)

</details>



This document covers APK Studio's development environment setup, build configuration, and cross-platform distribution system. It details the Qt-based build system, dependency management through Git submodules, CI/CD pipeline configuration, and packaging for different operating systems.

For information about the automated CI/CD deployment process, see [CI/CD Pipeline](#5.1). For development environment configuration files, see [Project Configuration](#5.2).

## Build System Overview

APK Studio uses Qt's qmake build system with a cross-platform configuration that supports Linux, macOS, and Windows. The build process integrates Git version information and manages platform-specific packaging requirements.

```mermaid
graph TB
    subgraph "Source Management"
        SRC["apkstudio.pro<br/>Main Project File"]
        SUB[".gitmodules<br/>Dependency Submodules"]
        RES["resources/all.qrc<br/>Embedded Resources"]
    end
    
    subgraph "Build Scripts"  
        LIN["build/linux.sh<br/>Linux AppImage Build"]
        MAC["build/osx.sh<br/>macOS DMG Build"]
        WIN["build/windows.bat<br/>Windows ZIP Build"]
    end
    
    subgraph "Qt Build System"
        QMAKE["qmake<br/>Project Generation"]
        MAKE["make<br/>Compilation"]
        DEPLOY["Platform Deploy Tools"]
    end
    
    subgraph "Dependencies"
        QHEX["QHexView<br/>Hex Editor Component"]
        DARK["Qt-Frameless-Window-DarkStyle<br/>Dark Theme Support"]
        QT["Qt 5.12+ Framework"]
    end
    
    subgraph "Output Artifacts"
        AI["ApkStudio-x86_64.AppImage<br/>Linux Distribution"]
        DMG["ApkStudio-x86_64.dmg<br/>macOS Distribution"] 
        ZIP["ApkStudio-x86.zip<br/>Windows Distribution"]
    end
    
    SRC --> QMAKE
    SUB --> QHEX
    SUB --> DARK
    RES --> QMAKE
    
    QMAKE --> MAKE
    MAKE --> DEPLOY
    
    LIN --> AI
    MAC --> DMG
    WIN --> ZIP
    
    QHEX --> QMAKE
    DARK --> QMAKE
    QT --> QMAKE
```

Sources: [apkstudio.pro:1-127](), [build/linux.sh:1-22](), [build/osx.sh:1-26](), [.gitmodules:1-7]()

## Project Configuration

The main project configuration is defined in `apkstudio.pro`, which specifies compilation settings, source files, dependencies, and platform-specific configurations.

### Core Build Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| `TARGET` | ApkStudio | Executable name |
| `TEMPLATE` | app | Application project type |
| `CONFIG` | c++11 | C++11 standard requirement |
| `QT` | core gui widgets | Required Qt modules |

The project includes two Git submodules as dependencies:
- `QHexView` - Hex editor widget component
- `Qt-Frameless-Window-DarkStyle` - Dark theme styling support

Sources: [apkstudio.pro:3-8](), [apkstudio.pro:1](), [.gitmodules:1-7]()

### Source File Organization

```mermaid
graph TB
    subgraph "Project Structure"
        PRO["apkstudio.pro<br/>Project Definition"]
        
        subgraph "Source Categories"
            HDR["HEADERS<br/>C++ Header Files"]
            SRC["SOURCES<br/>C++ Implementation Files"]
            RES["RESOURCES<br/>Qt Resource Collections"]
            OTHER["OTHER_FILES<br/>Build Scripts & Documentation"]
        end
        
        subgraph "Key Components"
            MAIN["sources/main.cpp<br/>Application Entry Point"]
            MW["sources/mainwindow.h/cpp<br/>Main UI Controller"]
            WORKERS["Worker Classes<br/>Threaded Operations"]
            DIALOGS["Dialog Classes<br/>UI Configuration"]
            EDITORS["Editor Classes<br/>File Content Viewers"]
        end
    end
    
    PRO --> HDR
    PRO --> SRC  
    PRO --> RES
    PRO --> OTHER
    
    SRC --> MAIN
    SRC --> MW
    SRC --> WORKERS
    SRC --> DIALOGS
    SRC --> EDITORS
```

The source files are organized into logical categories with worker classes for background operations, dialog classes for user configuration, and specialized editor classes for different file types.

Sources: [apkstudio.pro:10-55](), [apkstudio.pro:57-69]()

## Cross-Platform Build Scripts

Each platform has a dedicated build script that handles platform-specific compilation and packaging requirements.

### Linux Build Process

The Linux build script creates an AppImage package using `linuxdeployqt`:

```mermaid
flowchart TD
    START["build/linux.sh Execution"] --> MKDIR["Create Build Directory"]
    MKDIR --> QMAKE["qmake CONFIG+=release PREFIX=/usr"]
    QMAKE --> MAKE["make compilation"]
    MAKE --> INSTALL["make install INSTALL_ROOT=AppDir"]
    INSTALL --> LDQT["Download linuxdeployqt"]
    LDQT --> DEPS["Copy NSS Dependencies"]
    DEPS --> APPIMG["Generate AppImage"]
    APPIMG --> TAG{"TRAVIS_TAG exists?"}
    TAG -->|Yes| RENAME["Rename with version tag"]
    TAG -->|No| DEPLOY["Move to deploy directory"]
    RENAME --> DEPLOY
```

Key operations:
- Uses `qmake` with release configuration and `/usr` prefix
- Installs to `AppDir` for AppImage packaging
- Downloads `linuxdeployqt` for dependency bundling
- Includes NSS libraries for SSL support
- Generates final AppImage with Qt plugins

Sources: [build/linux.sh:1-22]()

### macOS Build Process  

The macOS build creates a DMG disk image using `macdeployqt`:

```mermaid
flowchart TD
    START["build/osx.sh Execution"] --> MKDIR["Create Build Directory"]
    MKDIR --> QMAKE["qmake CONFIG+=release"]
    QMAKE --> MAKE["make compilation"]
    MAKE --> MACDEPLOY["macdeployqt ApkStudio.app"]
    MACDEPLOY --> DMGDIR["Create DMG Directory Structure"]
    DMGDIR --> APPLINK["Create Applications Symlink"]
    APPLINK --> HDIUTIL["hdiutil create DMG"]
    HDIUTIL --> TAG{"TRAVIS_TAG exists?"}
    TAG -->|Yes| RENAME["Rename with version tag"]
    TAG -->|No| DEPLOY["Move to deploy directory"]
    RENAME --> DEPLOY
```

The macOS build process creates a standard DMG package with an Applications folder shortcut for easy installation.

Sources: [build/osx.sh:1-26]()

## Version Management and Git Integration

The build system automatically extracts Git information and embeds it as compile-time definitions:

| Git Information | Variable | Usage |
|----------------|----------|-------|
| Current branch | `GIT_BRANCH` | Development tracking |
| Full commit hash | `GIT_COMMIT_FULL` | Exact version identification |
| Commit count | `GIT_COMMIT_NUMBER` | Build numbering |
| Short commit hash | `GIT_COMMIT_SHORT` | Compact version display |
| Current tag | `GIT_TAG` | Release versioning |

```mermaid
graph TB
    subgraph "Git Repository State"
        BRANCH["git rev-parse --abbrev-ref HEAD"]
        FULL["git rev-parse HEAD"] 
        COUNT["git rev-list HEAD --count"]
        SHORT["git rev-parse --short HEAD"]
        TAG["git tag -l --points-at HEAD"]
    end
    
    subgraph "Build Definitions"
        DEF_BRANCH["GIT_BRANCH"]
        DEF_FULL["GIT_COMMIT_FULL"]
        DEF_COUNT["GIT_COMMIT_NUMBER"] 
        DEF_SHORT["GIT_COMMIT_SHORT"]
        DEF_TAG["GIT_TAG"]
    end
    
    subgraph "Version Logic"
        TAGCHECK{"GIT_TAG empty?"}
        WINVER["Windows: TAG.COUNT"]
        UNIXVER["Unix: TAG only"]
        MACPLIST["macOS: Update Info.plist"]
    end
    
    BRANCH --> DEF_BRANCH
    FULL --> DEF_FULL
    COUNT --> DEF_COUNT
    SHORT --> DEF_SHORT
    TAG --> DEF_TAG
    
    DEF_TAG --> TAGCHECK
    TAGCHECK -->|No| WINVER
    TAGCHECK -->|No| UNIXVER
    TAGCHECK -->|No| MACPLIST
```

The versioning system uses Git tags for release versions, with platform-specific version formatting. Windows includes the commit count in the version number, while Unix systems use only the tag.

Sources: [apkstudio.pro:103-126]()

## Resource Management

APK Studio embeds resources using Qt's resource system defined in `resources/all.qrc`:

| Resource Category | Prefix | Content |
|------------------|--------|---------|
| Syntax Highlighting | `/highlights` | Language definition files (`.def`) |
| Icons | `/icons` | UI icons and application icon |
| Images | `/images` | Splash screen and branding |
| Styles | `/styles` | Dark and light theme stylesheets |
| Themes | `/themes` | Theme configuration files |
| Documentation | `/` | About page HTML |

```mermaid
graph TB
    subgraph "Qt Resource System"
        QRC["resources/all.qrc<br/>Resource Collection"]
        
        subgraph "Syntax Highlighting"
            JAVA["java.def"]
            SMALI["smali.def"] 
            XML["xml.def"]
            HTML["html.def"]
            YAML["yaml.def"]
            PROPS["properties.def"]
            NUMS["numbers.def"]
            STRS["strings.def"]
        end
        
        subgraph "UI Assets"
            ICONS["Application Icons"]
            FUGUE["Fugue Icon Set"]
            ICONS8["Icons8 Collection"]
            SPLASH["Splash Screen"]
            CHECKER["Checkerboard Pattern"]
        end
        
        subgraph "Theming"
            DARKQSS["dark.qss"]
            LIGHTQSS["light.qss"]
            DARKTHEME["dark.theme"]
            LIGHTTHEME["light.theme"]
        end
    end
    
    QRC --> JAVA
    QRC --> SMALI
    QRC --> XML
    QRC --> HTML
    QRC --> YAML
    QRC --> PROPS
    QRC --> NUMS
    QRC --> STRS
    
    QRC --> ICONS
    QRC --> FUGUE
    QRC --> ICONS8
    QRC --> SPLASH
    QRC --> CHECKER
    
    QRC --> DARKQSS
    QRC --> LIGHTQSS
    QRC --> DARKTHEME
    QRC --> LIGHTTHEME
```

The resource system supports syntax highlighting for multiple programming languages commonly found in Android applications, comprehensive theming support, and a complete icon set for the user interface.

Sources: [resources/all.qrc:1-44](), [apkstudio.pro:57-59]()

## Platform-Specific Configuration

The build system includes platform-specific settings for proper integration with each operating system:

### Unix/Linux Configuration
- Installation prefix: `/usr/local` (configurable)
- Desktop integration: `apkstudio.desktop` file
- Icon installation: System pixmaps directory
- Executable name: lowercase `apkstudio`

### macOS Configuration  
- Application icon: `resources/icon.icns`
- Bundle info: Automatic `Info.plist` updates
- Version handling: `CFBundleShortVersionString` updates

### Windows Configuration
- Application icon: `resources/icon.ico` 
- Company metadata: "Vaibhav Pandey -aka- VPZ"
- Product description: Embedded in executable
- Version format: Includes commit count

Sources: [apkstudio.pro:71-126]()

---

