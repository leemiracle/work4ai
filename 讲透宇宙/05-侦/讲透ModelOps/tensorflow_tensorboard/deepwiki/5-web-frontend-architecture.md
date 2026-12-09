<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tensorboard · page 5 Web Frontend Architecture · fetched 2026-11-28 -->

# Web Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/components/tf_imports/BUILD](tensorboard/components/tf_imports/BUILD)
- [tensorboard/plugins/projector/vz_projector/BUILD](tensorboard/plugins/projector/vz_projector/BUILD)
- [tensorboard/plugins/projector/vz_projector/bh_tsne.ts](tensorboard/plugins/projector/vz_projector/bh_tsne.ts)
- [tensorboard/plugins/projector/vz_projector/data.ts](tensorboard/plugins/projector/vz_projector/data.ts)
- [tensorboard/plugins/projector/vz_projector/knn.ts](tensorboard/plugins/projector/vz_projector/knn.ts)
- [tensorboard/plugins/projector/vz_projector/knn_test.ts](tensorboard/plugins/projector/vz_projector/knn_test.ts)
- [tensorboard/plugins/projector/vz_projector/util.ts](tensorboard/plugins/projector/vz_projector/util.ts)
- [tensorboard/plugins/projector/vz_projector/vz-projector-projections-panel.ts](tensorboard/plugins/projector/vz_projector/vz-projector-projections-panel.ts)
- [tensorboard/webapp/BUILD](tensorboard/webapp/BUILD)
- [tensorboard/webapp/testing/mat_icon_module.ts](tensorboard/webapp/testing/mat_icon_module.ts)
- [tensorboard/webapp/third_party/tfjs.ts](tensorboard/webapp/third_party/tfjs.ts)
- [third_party/js.bzl](third_party/js.bzl)

</details>



## Purpose and Scope

This document describes the architecture of TensorBoard's web frontend, which provides the user interface for visualizing machine learning experiments. The frontend is built primarily using Angular with NgRx for state management, while maintaining backward compatibility with legacy Polymer components. For information about the backend data processing pipeline, see [Data Processing Pipeline](#3). For details about specific plugin implementations, see [Plugin System](#4).

## Overall Architecture

The TensorBoard web frontend follows a modern single-page application (SPA) architecture with the following key components:

```mermaid
graph TB
    subgraph "Angular Application"
        AppModule["AppModule"]
        AppContainer["AppContainer"]
        Router["Angular Router"]
    end
    
    subgraph "State Management"
        NgRxStore["NgRx Store"]
        Effects["Effects"]
        Selectors["Selectors"]
        Reducers["Reducers"]
    end
    
    subgraph "Feature Modules"
        MetricsModule["Metrics Module"]
        RunsModule["Runs Module"]
        ExperimentsModule["Experiments Module"]
        HParamsModule["HParams Module"]
        FeatureFlagModule["Feature Flag Module"]
    end
    
    subgraph "Legacy Components"
        PolymerComponents["Polymer Components"]
        TbPolymerInterop["tb_polymer_interop"]
    end
    
    subgraph "Build System"
        Bazel["Bazel"]
        TypeScript["TypeScript"]
        Sass["Sass"]
        NgCompiler["Angular Compiler"]
    end
    
    AppModule --> NgRxStore
    AppModule --> Router
    AppModule --> MetricsModule
    AppModule --> RunsModule
    AppModule --> ExperimentsModule
    AppModule --> HParamsModule
    AppModule --> FeatureFlagModule
    
    NgRxStore --> Effects
    NgRxStore --> Selectors
    NgRxStore --> Reducers
    
    AppContainer --> PolymerComponents
    PolymerComponents --> TbPolymerInterop
    
    Bazel --> TypeScript
    Bazel --> Sass
    Bazel --> NgCompiler
```

Sources: [tensorboard/webapp/BUILD:98-141](), [tensorboard/webapp/BUILD:163-177]()

## Angular Application Structure

The main Angular application is organized into a hierarchical module structure with the root `AppModule` serving as the entry point:

```mermaid
graph TB
    subgraph "App Module Structure"
        AppModule["AppModule"]
        AppContainer["AppContainer"]
        AppState["AppState"]
        StoreModule["StoreModule"]
        ReducerConfig["ReducerConfig"]
    end
    
    subgraph "Core Services"
        MatIconModule["MatIcon Module"]
        Selectors["Global Selectors"]
        OssPluginsModule["OSS Plugins Module"]
    end
    
    subgraph "Feature Integration"
        Alert["Alert System"]
        AppRouting["App Routing"]
        Core["Core Services"]
        Experiments["Experiments"]
        FeatureFlag["Feature Flags"]
        Header["Header"]
        Metrics["Metrics"]
        Runs["Runs"]
        Settings["Settings"]
    end
    
    AppModule --> AppContainer
    AppModule --> AppState
    AppModule --> StoreModule
    AppModule --> MatIconModule
    AppModule --> Selectors
    AppModule --> OssPluginsModule
    
    AppModule --> Alert
    AppModule --> AppRouting
    AppModule --> Core
    AppModule --> Experiments
    AppModule --> FeatureFlag
    AppModule --> Header
    AppModule --> Metrics
    AppModule --> Runs
    AppModule --> Settings
    
    StoreModule --> ReducerConfig
```

The `AppContainer` component serves as the root component that orchestrates the entire application:

Sources: [tensorboard/webapp/BUILD:95-141](), [tensorboard/webapp/BUILD:143-161]()

## State Management with NgRx

TensorBoard uses NgRx for centralized state management, providing a predictable state container for the entire application:

```mermaid
graph TB
    subgraph "NgRx Store Architecture"
        Store["NgRx Store"]
        AppState["AppState"]
        ReducerConfig["ReducerConfig"]
        StoreModule["StoreModule"]
    end
    
    subgraph "Feature Stores"
        AlertStore["Alert Store"]
        AppRoutingStore["App Routing Store"]
        CoreStore["Core Store"]
        ExperimentsStore["Experiments Store"]
        FeatureFlagStore["Feature Flag Store"]
        MetricsStore["Metrics Store"]
        RunsStore["Runs Store"]
        SettingsStore["Settings Store"]
    end
    
    subgraph "Selectors"
        GlobalSelectors["Global Selectors"]
        FeatureSelectors["Feature Selectors"]
    end
    
    subgraph "Effects"
        CoreEffects["Core Effects"]
        AppRoutingEffects["App Routing Effects"]
        MetricsEffects["Metrics Effects"]
        RunsEffects["Runs Effects"]
    end
    
    Store --> AppState
    StoreModule --> ReducerConfig
    Store --> AlertStore
    Store --> AppRoutingStore
    Store --> CoreStore
    Store --> ExperimentsStore
    Store --> FeatureFlagStore
    Store --> MetricsStore
    Store --> RunsStore
    Store --> SettingsStore
    
    GlobalSelectors --> AlertStore
    GlobalSelectors --> AppRoutingStore
    GlobalSelectors --> CoreStore
    GlobalSelectors --> ExperimentsStore
    GlobalSelectors --> FeatureFlagStore
    GlobalSelectors --> MetricsStore
    GlobalSelectors --> RunsStore
    
    CoreEffects --> Store
    AppRoutingEffects --> Store
    MetricsEffects --> Store
    RunsEffects --> Store
```

The `AppState` interface defines the shape of the global application state:

Sources: [tensorboard/webapp/BUILD:32-43](), [tensorboard/webapp/BUILD:45-62](), [tensorboard/webapp/BUILD:143-161]()

## Legacy Polymer Integration

TensorBoard maintains backward compatibility with legacy Polymer components through a specialized interop layer:

```mermaid
graph TB
    subgraph "Angular Application"
        AppContainer["AppContainer"]
        AngularComponents["Angular Components"]
    end
    
    subgraph "Interop Layer"
        TbPolymerInterop["tb_polymer_interop_types"]
        InteropTypes["Interop Type Definitions"]
        FeatureFlagTypes["Feature Flag Types"]
    end
    
    subgraph "Polymer Components"
        PolymerBinary["polymer3_lib_binary.js"]
        ProjectorComponents["Projector Components"]
        LegacyPlugins["Legacy Plugins"]
    end
    
    subgraph "Build Integration"
        TensorboardWebapp["tensorboard-webapp"]
        IndexHtml["index_polymer3.html"]
        CombinedBundle["Combined Bundle"]
    end
    
    AppContainer --> TbPolymerInterop
    TbPolymerInterop --> InteropTypes
    TbPolymerInterop --> FeatureFlagTypes
    
    TbPolymerInterop --> PolymerBinary
    PolymerBinary --> ProjectorComponents
    PolymerBinary --> LegacyPlugins
    
    TensorboardWebapp --> IndexHtml
    IndexHtml --> CombinedBundle
    CombinedBundle --> PolymerBinary
```

The interop layer provides type definitions and communication mechanisms between Angular and Polymer components:

Sources: [tensorboard/webapp/BUILD:76-87](), [tensorboard/webapp/BUILD:210-223]()

## Build System and Asset Pipeline

The frontend build system uses Bazel for coordinating the multi-language build process:

```mermaid
graph TB
    subgraph "Source Files"
        TypeScript["TypeScript Files"]
        Sass["Sass Files"]
        Html["HTML Templates"]
        Assets["Static Assets"]
    end
    
    subgraph "Build Tools"
        Bazel["Bazel"]
        NgCompiler["Angular Compiler"]
        TypeScriptCompiler["TypeScript Compiler"]
        SassCompiler["Sass Compiler"]
    end
    
    subgraph "Intermediate Artifacts"
        NgModules["Angular Modules"]
        CompiledJs["Compiled JavaScript"]
        CompiledCss["Compiled CSS"]
        SvgBundle["SVG Icon Bundle"]
    end
    
    subgraph "Final Artifacts"
        TbWebappBinary["tb_webapp_binary"]
        IndexHtml["index.html"]
        CombinedBundle["Combined Bundle"]
        WebLibrary["Web Library"]
    end
    
    TypeScript --> NgCompiler
    TypeScript --> TypeScriptCompiler
    Sass --> SassCompiler
    Html --> NgCompiler
    Assets --> SvgBundle
    
    Bazel --> NgCompiler
    Bazel --> TypeScriptCompiler
    Bazel --> SassCompiler
    
    NgCompiler --> NgModules
    TypeScriptCompiler --> CompiledJs
    SassCompiler --> CompiledCss
    
    NgModules --> TbWebappBinary
    CompiledJs --> TbWebappBinary
    CompiledCss --> TbWebappBinary
    SvgBundle --> TbWebappBinary
    
    TbWebappBinary --> IndexHtml
    IndexHtml --> CombinedBundle
    CombinedBundle --> WebLibrary
```

The build process includes several key targets:

- **`tb_webapp_binary`**: Compiles the Angular application to JavaScript
- **`tensorboard-webapp`**: Bundles the Angular app with Polymer components
- **`index`**: Generates the final HTML file with resource digest suffixes

Sources: [tensorboard/webapp/BUILD:180-199](), [tensorboard/webapp/BUILD:225-251](), [tensorboard/webapp/BUILD:326-380]()

## Material Design Integration

TensorBoard uses Angular Material for its design system with a custom SVG icon bundle:

```mermaid
graph TB
    subgraph "Material Design System"
        MatIconModule["MatIcon Module"]
        MatIconRegistry["MatIcon Registry"]
        SvgBundle["SVG Bundle"]
        AngularMaterial["Angular Material"]
    end
    
    subgraph "Icon Management"
        GoogleMaterialIcons["Google Material Icons"]
        CustomIcons["Custom Icons"]
        IconBundle["Icon Bundle"]
    end
    
    subgraph "Theme System"
        SassTheme["Sass Theme"]
        AppStyles["App Styles"]
        MaterialSass["Material Sass Dependencies"]
    end
    
    MatIconModule --> MatIconRegistry
    MatIconRegistry --> SvgBundle
    SvgBundle --> GoogleMaterialIcons
    SvgBundle --> CustomIcons
    GoogleMaterialIcons --> IconBundle
    CustomIcons --> IconBundle
    
    AngularMaterial --> MaterialSass
    MaterialSass --> SassTheme
    SassTheme --> AppStyles
    
    MatIconModule --> AngularMaterial
```

The icon system includes comprehensive SVG icons from Google Material Design:

Sources: [tensorboard/webapp/BUILD:64-74](), [tensorboard/webapp/BUILD:326-380](), [tensorboard/webapp/BUILD:382-391]()

## Development and Testing Infrastructure

The frontend includes comprehensive testing infrastructure and development tools:

```mermaid
graph TB
    subgraph "Testing Framework"
        KarmaTestSuite["Karma Test Suite"]
        TestLibraries["Test Libraries"]
        MatIconTesting["MatIcon Testing"]
        TestingModules["Testing Modules"]
    end
    
    subgraph "Development Tools"
        HotReload["Hot Reload"]
        DevServer["Dev Server"]
        BuildWatcher["Build Watcher"]
    end
    
    subgraph "Quality Assurance"
        TypeChecking["TypeScript Checking"]
        Linting["Code Linting"]
        TestCoverage["Test Coverage"]
    end
    
    KarmaTestSuite --> TestLibraries
    TestLibraries --> MatIconTesting
    MatIconTesting --> TestingModules
    
    DevServer --> HotReload
    HotReload --> BuildWatcher
    
    TypeChecking --> Quality["Quality Gates"]
    Linting --> Quality
    TestCoverage --> Quality
```

The testing infrastructure includes unit tests for all major components and integration tests for the complete application:

Sources: [tensorboard/webapp/BUILD:254-324](), [tensorboard/webapp/testing/mat_icon_module.ts:19-66]()

---

