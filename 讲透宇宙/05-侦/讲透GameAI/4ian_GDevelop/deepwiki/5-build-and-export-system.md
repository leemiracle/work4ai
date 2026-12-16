<!-- source: DeepWiki mcp.deepwiki.com · repo 4ian/GDevelop · page 5 Build and Export System · fetched 2026-11-12 -->

# Build and Export System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .circleci/config.yml
- .clang_complete
- .gitpod.yml
- .travis.yml
- GDJS/GDJS/IDE/Exporter.cpp
- GDJS/GDJS/IDE/Exporter.h
- GDJS/GDJS/IDE/ExporterHelper.cpp
- GDJS/GDJS/IDE/ExporterHelper.h
- GDJS/Runtime/runtimegame.ts
- GDevelop.js/.gitignore
- GDevelop.js/.prettierrc
- GDevelop.js/CMakeLists.txt
- GDevelop.js/Gruntfile.js
- GDevelop.js/ninja/ninja.exe
- GDevelop.js/package-lock.json
- GDevelop.js/package.json
- GDevelop.js/scripts/copy-to-newIDE.js
- GDevelop.js/types/gdlayerscontainer.js
- GDevelop.js/types/gdpreviewexportoptions.js
- appveyor.yml
- newIDE/app/scripts/import-libGD.js
- newIDE/app/src/EditorFunctions/SimplifiedProject/ExtensionSummary.js
- newIDE/app/src/EditorFunctions/SimplifiedProject/SimplifiedProject.js
- newIDE/app/src/EditorFunctions/SimplifiedProject/SimplifiedProject.spec.js
- newIDE/app/src/fixtures/TestExtensions.js
- newIDE/docs/Nightly-Builds-and-continuous-deployment.md
- newIDE/electron-app/electron-builder-config.js

</details>



The Build and Export System in GDevelop is a comprehensive framework that handles the packaging and delivery of games created with the platform. This system encompasses both the build process for GDevelop itself (transforming C++ code to WebAssembly) and the export process for user-created games (packaging them for various platforms like web, desktop, and mobile).

For information about game export options presented in the user interface, see [Game Export](#5.2). For details about the continuous integration pipeline, see [CI/CD Pipeline](#5.1).

## Architecture Overview

The build and export system consists of two main components:

1. **Export System**: Handles packaging user projects into playable games for different platforms
2. **Build System**: Compiles GDevelop's C++ core into WebAssembly for the web-based IDE

### Export System Architecture

```mermaid
flowchart TD
    subgraph "Export System"
        Project["Project Data"] --> ExportOptions["Export Options"]
        ExportOptions --> Exporter["gdjs.Exporter"]
        Exporter --> ExporterHelper["gdjs.ExporterHelper"]
        
        ExporterHelper --> ResourceExport["Export Resources"]
        ExporterHelper --> CodeGeneration["Generate Events Code"]
        ExporterHelper --> ProjectDataExport["Export Project Data"]
        
        ResourceExport --> PlatformExport["Platform-specific Export"]
        CodeGeneration --> PlatformExport
        ProjectDataExport --> PlatformExport
        
        PlatformExport --> HTML5["HTML5 Export"]
        PlatformExport --> Electron["Electron Export"]
        PlatformExport --> Cordova["Cordova Export"]
        PlatformExport --> FBInstant["Facebook Instant Games"]
    end
```

Sources: [GDJS/GDJS/IDE/Exporter.cpp:1-219](), [GDJS/GDJS/IDE/ExporterHelper.cpp:1-2000](), [GDJS/GDJS/IDE/ExporterHelper.h:1-623]()

### Build System Architecture

```mermaid
flowchart TD
    subgraph "Build System"
        CoreCPP["Core C++ Code"] --> Emscripten["Emscripten Compiler"]
        Emscripten --> WebAssembly["WebAssembly (.wasm)"]
        Emscripten --> JavaScript["JavaScript Bindings (.js)"]
        
        Grunt["Grunt Build Script"] --> CMake["CMake Configuration"]
        CMake --> Emscripten
        
        WebAssembly --> LibGD["libGD.js + libGD.wasm"]
        JavaScript --> LibGD
        
        LibGD --> NewIDE["GDevelop IDE"]
    end
```

Sources: [GDevelop.js/Gruntfile.js:1-188](), [GDevelop.js/CMakeLists.txt:1-149](), [newIDE/app/scripts/import-libGD.js:1-155]()

## Export Process

The export process transforms a GDevelop project into a playable game for various platforms. The process is driven by the `gdjs.Exporter` and `gdjs.ExporterHelper` classes.

### Export Options

GDevelop provides two main types of export options:

1. **Preview Export** (`PreviewExportOptions`): Used for quick testing during development
2. **Full Export** (`ExportOptions`): Used for creating final builds for distribution

```mermaid
classDiagram
    class PreviewExportOptions {
        +project: gdProject
        +exportPath: string
        +layoutName: string
        +externalLayoutName: string
        +useWebsocketDebuggerClient()
        +useWindowMessageDebuggerClient()
        +setFullLoadingScreen()
        +setProjectDataOnlyExport()
        +setNativeMobileApp()
        +addScreenshotCapture()
    }
    
    class ExportOptions {
        +project: gdProject
        +exportPath: string
        +target: string
        +setTarget()
        +setFallbackAuthor()
    }
```

Sources: [GDJS/GDJS/IDE/ExporterHelper.h:26-363](), [GDevelop.js/types/gdpreviewexportoptions.js:1-29]()

### Export Flow

The export process follows these steps:

1. **Initialize Export**: Set up export directories and options
2. **Export Resources**: Copy images, sounds, and other assets to the export folder
3. **Include Libraries**: Add required JavaScript runtime libraries
4. **Generate Code**: Convert events to JavaScript code
5. **Export Project Data**: Save project data as JavaScript
6. **Platform-specific Export**: Generate files specific to the target platform
7. **Package**: Finalize the export package

```mermaid
sequenceDiagram
    participant App as GDevelop App
    participant Exporter as gdjs.Exporter
    participant Helper as gdjs.ExporterHelper
    participant FS as AbstractFileSystem
    
    App->>Exporter: ExportWholePixiProject(options)
    Exporter->>Helper: Create ExporterHelper
    Helper->>FS: MkDir(exportPath)
    Helper->>Helper: ExportResources(project)
    Helper->>Helper: AddLibsInclude()
    Helper->>Helper: ExportEventsCode()
    Helper->>Helper: ExportProjectData()
    
    alt target === "cordova"
        Helper->>Helper: ExportCordovaFiles()
    else target === "electron"
        Helper->>Helper: ExportElectronFiles()
    else target === "facebookInstantGames"
        Helper->>Helper: ExportFacebookInstantGamesFiles()
    else
        Helper->>Helper: ExportHtml5Files()
    end
    
    Helper->>Exporter: Return success
    Exporter->>App: Return success
```

Sources: [GDJS/GDJS/IDE/Exporter.cpp:47-216](), [GDJS/GDJS/IDE/ExporterHelper.cpp:106-335]()

## Platform-Specific Export

GDevelop can export games to several platforms, each requiring specific files and configurations.

### Supported Platforms

| Platform | Export Method | Output | Key Files |
|----------|---------------|--------|-----------|
| HTML5 (Web) | `ExportHtml5Files` | HTML, JS, assets | index.html, manifest.webmanifest |
| Electron (Desktop) | `ExportElectronFiles` | Packaged app | package.json, main.js |
| Cordova (Mobile) | `ExportCordovaFiles` | App project | config.xml, www/ folder |
| Facebook Instant Games | `ExportFacebookInstantGamesFiles` | HTML5 game | fbapp-config.json |

Sources: [GDJS/GDJS/IDE/ExporterHelper.cpp:437-634]()

### Platform-Specific Configuration

#### HTML5 (Web)

The web export generates a standard HTML5 game with a manifest file for Progressive Web App support:

```mermaid
flowchart LR
    subgraph "HTML5 Export"
        HTML["index.html"] --> JS["JavaScript files"]
        HTML --> WebManifest["manifest.webmanifest"]
        JS --> RuntimeGame["gdjs.RuntimeGame"]
        JS --> RuntimeScene["gdjs.RuntimeScene"]
        WebManifest --> PWASupport["PWA Support"]
    end
```

Sources: [GDJS/GDJS/IDE/ExporterHelper.cpp:636-655]()

#### Electron (Desktop)

Desktop exports use Electron to package the HTML5 game as a standalone application:

```mermaid
flowchart LR
    subgraph "Electron Export"
        PackageJSON["package.json"] --> Dependencies["NPM Dependencies"]
        MainJS["main.js"] --> ElectronConfig["Window Configuration"]
        AppDir["app/ directory"] --> GameFiles["HTML5 Game Files"]
        BuildResources["buildResources/ directory"] --> Icons["Application Icons"]
    end
```

Sources: [GDJS/GDJS/IDE/ExporterHelper.cpp:657-746]()

#### Cordova (Mobile)

Mobile exports use Apache Cordova to create native mobile applications:

```mermaid
flowchart LR
    subgraph "Cordova Export"
        ConfigXML["config.xml"] --> AppConfig["App Configuration"]
        ConfigXML --> PluginConfig["Cordova Plugins"]
        WWWDir["www/ directory"] --> GameFiles["HTML5 Game Files"]
        PackageJSON["package.json"] --> ProjectMetadata["Project Metadata"]
    end
```

Sources: [GDJS/GDJS/IDE/ExporterHelper.cpp:437-613]()

## Preview System

The preview system allows developers to quickly test their games during development.

```mermaid
flowchart TD
    subgraph "Preview System"
        PreviewOptions["PreviewExportOptions"] --> ExportForPreview["ExportProjectForPixiPreview()"]
        ExportForPreview --> TempFolder["Temporary Export Folder"]
        
        TempFolder --> LaunchPreview["Launch Preview"]
        LaunchPreview --> Browser["Browser Preview"]
        
        PreviewOptions --> DebuggerConfig["Debugger Configuration"]
        DebuggerConfig --> DebuggerClient["Debugger Client"]
        Browser --> DebuggerClient
        DebuggerClient --> DebuggerServer["Debugger Server in IDE"]
    end
```

Sources: [GDJS/GDJS/IDE/ExporterHelper.cpp:106-335](), [newIDE/app/src/ExportAndShare/BrowserExporters/BrowserS3PreviewLauncher/index.js:1-138](), [newIDE/app/src/ExportAndShare/LocalExporters/LocalPreviewLauncher/index.js:1-100]()

### Preview Options

The preview system supports various options:

| Option | Description | Code Reference |
|--------|-------------|----------------|
| `layoutName` | Initial scene to show | `PreviewExportOptions::SetLayoutName` |
| `externalLayoutName` | External layout to inject | `PreviewExportOptions::SetExternalLayoutName` |
| `useWebsocketDebuggerClient` | Enable WebSocket debugging | `PreviewExportOptions::UseWebsocketDebuggerClientWithServerAddress` |
| `useWindowMessageDebuggerClient` | Enable window message debugging | `PreviewExportOptions::UseWindowMessageDebuggerClient` |
| `projectDataOnlyExport` | Skip events code generation | `PreviewExportOptions::SetProjectDataOnlyExport` |
| `fullLoadingScreen` | Show full loading screen | `PreviewExportOptions::SetFullLoadingScreen` |
| `captureOptions` | Configure screenshot captures | `PreviewExportOptions::AddScreenshotCapture` |

Sources: [GDJS/GDJS/IDE/ExporterHelper.h:39-286]()

## Build System

The GDevelop build system is responsible for compiling the C++ core into WebAssembly and JavaScript that can run in browsers.

### Build Process

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Grunt as Grunt Task Runner
    participant CMake as CMake
    participant Emscripten as Emscripten Compiler
    participant Output as Build Output
    
    Dev->>Grunt: npm run build
    Grunt->>CMake: Configure build
    Grunt->>Grunt: Generate bindings
    CMake->>Emscripten: Set up compilation
    Emscripten->>Output: Compile C++ to WebAssembly
    Emscripten->>Output: Generate JavaScript glue
    Grunt->>Output: Copy to newIDE
    Grunt->>Output: Generate type definitions
```

Sources: [GDevelop.js/Gruntfile.js:1-188](), [GDevelop.js/CMakeLists.txt:1-149]()

### Build Variants

GDevelop supports different build variants for different purposes:

| Variant | Description | Use Case |
|---------|-------------|----------|
| `release` | Full optimization | Production builds |
| `dev` | No link-time optimization | Faster development builds |
| `debug` | Debugging symbols | Debugging issues |
| `debug-assertions` | Runtime checks | Catching memory issues |
| `debug-sanitizers` | Memory sanitizers | Finding memory bugs |

Sources: [GDevelop.js/CMakeLists.txt:15-36](), [GDevelop.js/CMakeLists.txt:96-121]()

## CI/CD Pipeline

GDevelop uses multiple CI systems to build and publish releases for different platforms.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        Source["Source Code Repository"] --> GithubTrigger["Git Push/PR"]
        
        GithubTrigger --> TravisCIBuild["Travis CI (Core Tests)"]
        GithubTrigger --> CircleCIBuild["CircleCI (macOS/Linux Build)"]
        GithubTrigger --> AppVeyorBuild["AppVeyor (Windows Build)"]
        
        TravisCIBuild --> CoreTests["GDCore Tests"]
        
        CircleCIBuild --> BuildGDevelopJS["Build GDevelop.js"]
        CircleCIBuild --> BuildMacOS["Build macOS App"]
        CircleCIBuild --> BuildLinux["Build Linux App"]
        
        AppVeyorBuild --> BuildWindows["Build Windows App"]
        
        BuildGDevelopJS --> S3GDevelopJS["S3 Bucket (GDevelop.js)"]
        BuildMacOS --> S3Releases["S3 Bucket (Releases)"]
        BuildLinux --> S3Releases
        BuildWindows --> S3Releases
    end
```

Sources: [.travis.yml:1-80](), [.circleci/config.yml:1-324](), [appveyor.yml:1-166](), [newIDE/docs/Nightly-Builds-and-continuous-deployment.md:1-33]()

### CI Systems

GDevelop uses three main CI systems, each with specific responsibilities:

| CI System | Platform | Main Tasks | Configuration File |
|-----------|----------|------------|-------------------|
| Travis CI | Linux | Core tests, GDCore tests | `.travis.yml` |
| CircleCI | macOS, Linux | Build GDevelop.js, macOS/Linux apps | `.circleci/config.yml` |
| AppVeyor | Windows | Build Windows app | `appveyor.yml` |

Sources: [.travis.yml:1-80](), [.circleci/config.yml:1-324](), [appveyor.yml:1-166]()

### Automated Builds

The CI/CD pipeline automatically builds GDevelop for every commit to the master branch:

1. GDevelop.js is built first (shared by all platforms)
2. Platform-specific builds are created
3. Builds are uploaded to S3 buckets
4. Releases are automatically available at predictable URLs

The URL pattern for builds is:
`https://gdevelop-releases.s3.amazonaws.com/{branch}/commit/{commit-hash}/{file}`

For the latest build:
`https://gdevelop-releases.s3.amazonaws.com/{branch}/latest/{file}`

Sources: [.circleci/config.yml:89-95](), [.circleci/config.yml:170-175](), [appveyor.yml:162-166](), [newIDE/docs/Nightly-Builds-and-continuous-deployment.md:1-33]()

## Resource Dependencies

The export system must handle various resource dependencies for games to function correctly.

```mermaid
flowchart TD
    subgraph "Resource Dependencies"
        Project["Game Project"] --> FindDependencies["UsedExtensionsFinder"]
        FindDependencies --> UsedExtensions["Used Extensions"]
        FindDependencies --> UsedIncludes["Required Include Files"]
        FindDependencies --> UsedRequiredFiles["Required Resource Files"]
        
        UsedExtensions --> ExportHelper["ExporterHelper"]
        UsedIncludes --> ExportHelper
        UsedRequiredFiles --> ExportHelper
        
        ExportHelper --> CopyIncludes["Copy Include Files"]
        ExportHelper --> CopyResources["Copy Resource Files"]
    end
```

Sources: [Core/GDCore/IDE/Events/UsedExtensionsFinder.cpp:1-160](), [GDJS/GDJS/IDE/ExporterHelper.cpp:797-922]()

The export system identifies all required files using the `UsedExtensionsFinder` class, which scans the project for:

1. Objects and their types
2. Behaviors used
3. Events and actions
4. Expressions
5. Resources referenced (images, sounds, etc.)

These dependencies are then included in the exported game package to ensure all necessary files are present.

---

