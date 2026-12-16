<!-- source: DeepWiki mcp.deepwiki.com · repo lencx/ChatGPT · page 4 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [tsconfig.json](tsconfig.json)

</details>



This page documents the configuration system of the ChatGPT desktop application, covering the configuration files that control the application's behavior, dependencies, and build process. The configuration system bridges the Tauri-based native backend with the React frontend.

## Configuration Overview

The ChatGPT desktop application uses a multi-layered configuration approach spanning several key files:

```mermaid
graph TD
    subgraph "Configuration System"
        TauriConfig["tauri.conf.json"]
        RustDeps["Cargo.toml"]
        NPMDeps["package.json"]
        TSConfig["tsconfig.json"]
    end

    TauriConfig --> AppConfig["Application Configuration"]
    TauriConfig --> BuildProcess["Build Process Configuration"]
    RustDeps --> BackendDeps["Backend Dependencies"]
    NPMDeps --> FrontendDeps["Frontend Dependencies"]
    NPMDeps --> BuildScripts["Build Scripts"]
    TSConfig --> TypescriptSettings["TypeScript Settings"]
```

Sources: [src-tauri/tauri.conf.json](), [src-tauri/Cargo.toml](), [package.json](), [tsconfig.json]()

## Tauri Configuration

The primary configuration file controlling the native application shell is `tauri.conf.json`. This file defines how Tauri bridges the web frontend with native capabilities.

```mermaid
graph TD
    subgraph "tauri.conf.json"
        Identity["Application Identity"]
        Build["Build Settings"]
        App["App Settings"]
        Bundle["Bundle Settings"]
    end

    Identity --> ProductName["productName: ChatGPT"]
    Identity --> AppID["identifier: com.nofwl.chatgpt"]
    Identity --> Version["version: from package.json"]
    
    Build --> DevCmd["beforeDevCommand: pnpm dev"]
    Build --> BuildCmd["beforeBuildCommand: pnpm build"]
    Build --> DevURL["devUrl: http://localhost:1420"]
    Build --> DistPath["frontendDist: ../dist"]
    
    App --> GlobalTauri["withGlobalTauri: true"]
    App --> Windows["windows: []"]
    App --> Security["security: csp: null"]
    
    Bundle --> Active["active: true"]
    Bundle --> Targets["targets: all"]
    Bundle --> Icons["icon: multiple platform icons"]
```

### Application Identity

```json
{
  "productName": "ChatGPT",
  "version": "../package.json",
  "identifier": "com.nofwl.chatgpt"
}
```

This defines the application name, version (referenced from package.json), and the unique application identifier used for installation and system integration.

### Build Configuration

```json
"build": {
  "beforeDevCommand": "pnpm dev",
  "devUrl": "http://localhost:1420",
  "beforeBuildCommand": "pnpm build",
  "frontendDist": "../dist"
}
```

These settings control the development server URL and the commands executed before development/production builds.

### App Configuration

```json
"app": {
  "withGlobalTauri": true,
  "windows": [],
  "security": {
    "csp": null
  }
}
```

Note that the `windows` array is empty because windows are created programmatically in the Rust code rather than declaratively in the configuration.

### Bundle Configuration

```json
"bundle": {
  "active": true,
  "targets": "all",
  "icon": [
    "icons/32x32.png",
    "icons/128x128.png",
    "icons/128x128@2x.png",
    "icons/icon.icns",
    "icons/icon.ico"
  ]
}
```

This section defines bundling options and application icons for different platforms and resolutions.

Sources: [src-tauri/tauri.conf.json:1-29]()

## Rust Dependencies Configuration

The Rust backend dependencies are defined in `Cargo.toml`, specifying the Tauri framework version and other libraries used by the backend.

```mermaid
graph TD
    subgraph "Cargo.toml Dependencies"
        TauriCore["Tauri Core"]
        TauriPlugins["Tauri Plugins"]
        Utilities["Utility Libraries"]
        AsyncRuntime["Async Runtime"]
    end

    TauriCore --> TauriMain["tauri v2.0.0-beta"]
    TauriCore --> TauriBuild["tauri-build v2.0.0-beta"]
    
    TauriPlugins --> ShellPlugin["tauri-plugin-shell"]
    TauriPlugins --> DialogPlugin["tauri-plugin-dialog"]
    TauriPlugins --> OSPlugin["tauri-plugin-os"]
    
    Utilities --> SerdeJSON["serde + serde_json"]
    Utilities --> Logging["log v0.4.21"]
    Utilities --> ErrorHandling["anyhow v1.0.83"]
    Utilities --> RegexLib["regex v1.10.4"]
    Utilities --> Versioning["semver v1.0.23"]
    
    AsyncRuntime --> Tokio["tokio v1.37.0"]
```

### Key Dependencies

The backend uses several important dependency groups:

1. **Tauri Core**
   ```toml
   [build-dependencies]
   tauri-build = { version = "2.0.0-beta", features = [] }

   [dependencies]
   tauri = { version = "2.0.0-beta", features = ["unstable", "devtools"] }
   ```

2. **Tauri Plugins**
   ```toml
   tauri-plugin-shell = "2.0.0-beta"
   tauri-plugin-dialog = "2.0.0-beta"
   tauri-plugin-os = "2.0.0-beta.4"
   ```

3. **Utility Libraries**
   ```toml
   serde = { version = "1", features = ["derive"] }
   serde_json = "1"
   once_cell = "1.19.0"
   log = "0.4.21"
   anyhow = "1.0.83"
   dark-light = "1.1.1"
   regex = "1.10.4"
   semver = "1.0.23"
   ```

4. **Async Runtime**
   ```toml
   tokio = { version = "1.37.0", features = ["macros"] }
   ```

Sources: [src-tauri/Cargo.toml:1-29]()

## Frontend Configuration

The frontend configuration is split between NPM dependencies and TypeScript configuration.

### NPM Dependencies

```mermaid
graph TD
    subgraph "package.json"
        ProdDeps["Production Dependencies"]
        DevDeps["Development Dependencies"]
        Scripts["Build Scripts"]
    end
    
    ProdDeps --> TauriAPI["@tauri-apps/api v2.0.0-beta.15"]
    ProdDeps --> TauriPlugins["Tauri Plugins (os, shell)"]
    ProdDeps --> ReactCore["React v18.3.1 + react-dom"]
    ProdDeps --> UILibs["UI Libraries (clsx, react-router-dom)"]
    
    DevDeps --> TauriCLI["@tauri-apps/cli v2.0.0-beta.22"]
    DevDeps --> BuildTools["Build Tools (vite, typescript)"]
    DevDeps --> CSSTools["CSS Tools (tailwindcss)"]
    
    Scripts --> Dev["dev: vite"]
    Scripts --> Build["build: tsc && vite build"]
    Scripts --> Tauri["tauri: tauri"]
```

#### Production Dependencies

```json
"dependencies": {
  "@tauri-apps/api": "2.0.0-beta.15",
  "@tauri-apps/plugin-os": "2.0.0-beta.7",
  "@tauri-apps/plugin-shell": "2.0.0-beta.8",
  "clsx": "^2.1.1",
  "lodash": "^4.17.21",
  "react": "^18.3.1",
  "react-dom": "^18.3.1",
  "react-hotkeys-hook": "^4.5.0",
  "react-router-dom": "^6.23.0"
}
```

#### Development Dependencies

```json
"devDependencies": {
  "@tailwindcss/typography": "^0.5.13",
  "@tauri-apps/cli": "2.0.0-beta.22",
  "@types/lodash": "^4.17.1",
  "@types/node": "^20.12.12",
  "@types/react": "^18.3.1",
  "@types/react-dom": "^18.3.0",
  "@vitejs/plugin-react": "^4.2.1",
  "autoprefixer": "^10.4.19",
  "postcss": "^8.4.38",
  "tailwindcss": "^3.4.3",
  "typescript": "^5.4.5",
  "vite": "^5.2.11",
  "vite-tsconfig-paths": "^4.3.2"
}
```

#### Build Scripts

```json
"scripts": {
  "dev": "vite",
  "build": "tsc && vite build",
  "preview": "vite preview",
  "tauri": "tauri"
}
```

Sources: [package.json:1-38]()

### TypeScript Configuration

The TypeScript configuration in `tsconfig.json` defines compiler options and path aliases.

```mermaid
graph TD
    subgraph "tsconfig.json"
        CompilerOpts["Compiler Options"]
        ProjectSettings["Project Settings"]
    end
    
    CompilerOpts --> TargetSettings["Target Settings"]
    CompilerOpts --> ModuleSettings["Module Settings"]
    CompilerOpts --> PathAliases["Path Aliases"]
    CompilerOpts --> LintingRules["Linting Rules"]
    
    TargetSettings --> ESTarget["target: ES2020"]
    TargetSettings --> LibSettings["lib: ES2020, DOM, DOM.Iterable"]
    
    ModuleSettings --> ModuleType["module: ESNext"]
    ModuleSettings --> JSXMode["jsx: react-jsx"]
    ModuleSettings --> ModuleResolution["moduleResolution: bundler"]
    
    PathAliases --> BaseURL["baseUrl: ."]
    PathAliases --> Paths["paths: ~/*, ~components/*, etc."]
    
    LintingRules --> Strict["strict: true"]
    LintingRules --> NoUnusedLocals["noUnusedLocals: true"]
    
    ProjectSettings --> Include["include: src"]
    ProjectSettings --> References["references: tsconfig.node.json"]
```

#### Path Aliases

A key feature of the TypeScript configuration is the path alias system:

```json
"baseUrl": ".",
"paths": {
  "~/*": ["src/*"],
  "~components/*": ["src/components/*"],
  "~view/*": ["src/view/*"],
  "~hooks/*": ["src/hooks/*"],
  "~utils/*": ["src/utils/*"],
  "~icons/*": ["src/icons/*"],
  "~layout/*": ["src/layout/*"]
}
```

These aliases allow developers to use shortcuts like `import Component from '~components/Component'` instead of relative paths, making imports cleaner and more maintainable.

Sources: [tsconfig.json:1-36]()

## Build Process Configuration Flow

The following diagram shows how configuration files interact during the build process:

```mermaid
graph TD
    subgraph "Configuration Files"
        TauriConf["tauri.conf.json"]
        PackageJSON["package.json"]
        CargoToml["Cargo.toml"]
        TSConfig["tsconfig.json"]
    end
    
    subgraph "Build Process"
        TauriCLI["@tauri-apps/cli"]
        ViteBuild["Vite Build System"]
        RustBuild["Rust/Cargo Build"]
    end
    
    subgraph "Output"
        FrontendBundle["Frontend Bundle"]
        RustBinary["Rust Binary"]
        NativeApp["Native Application"]
    end
    
    TauriConf -- "configures" --> TauriCLI
    PackageJSON -- "defines scripts" --> TauriCLI
    PackageJSON -- "defines dependencies" --> ViteBuild
    CargoToml -- "defines dependencies" --> RustBuild
    TSConfig -- "configures" --> ViteBuild
    
    TauriCLI -- "triggers" --> ViteBuild
    TauriCLI -- "triggers" --> RustBuild
    
    ViteBuild -- "produces" --> FrontendBundle
    RustBuild -- "produces" --> RustBinary
    
    FrontendBundle -- "embedded in" --> NativeApp
    RustBinary -- "becomes" --> NativeApp
```

### Build Process Flow

1. When running `pnpm tauri dev`:
   - Tauri CLI reads `tauri.conf.json`
   - Executes `beforeDevCommand` (pnpm dev)
   - Vite starts development server at `devUrl`
   - Tauri creates and configures the application window

2. When running `pnpm tauri build`:
   - Tauri CLI reads `tauri.conf.json`
   - Executes `beforeBuildCommand` (pnpm build)
   - TypeScript type-checks the code
   - Vite builds and bundles the React application
   - Cargo builds the Rust backend
   - Tauri packages everything into a native application

Sources: [src-tauri/tauri.conf.json:5-10](), [package.json:6-10]()

## Configuration Dependencies Table

| Configuration File | Primary Purpose | Dependent Systems |
|--------------------|----------------|------------------|
| tauri.conf.json | Application metadata and build settings | Tauri CLI, application window behavior |
| Cargo.toml | Rust backend dependencies | Rust compiler, backend functionality |
| package.json | Frontend dependencies and build scripts | NPM/PNPM, Vite, React |
| tsconfig.json | TypeScript compiler settings | TypeScript compiler, import paths |

## Summary

The ChatGPT desktop application uses a comprehensive configuration system with multiple files that work together:

1. **tauri.conf.json** controls application identity, build process, and native packaging
2. **Cargo.toml** manages Rust dependencies for the Tauri backend
3. **package.json** defines frontend dependencies and build scripts
4. **tsconfig.json** configures TypeScript compilation and path aliases

These configuration files create a seamless development experience and produce a native application that wraps the web-based ChatGPT interface using Tauri's capabilities.

---

