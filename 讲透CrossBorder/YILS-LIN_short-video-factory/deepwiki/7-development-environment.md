<!-- source: DeepWiki mcp.deepwiki.com · repo YILS-LIN/short-video-factory · page 7 Development Environment · fetched 2026-11-17 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/unocss.json](.vscode/unocss.json)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)
- [tsconfig.node.json](tsconfig.node.json)

</details>



This document provides comprehensive guidance for setting up the development environment, configuring VS Code, code formatting practices, and debugging workflows for the AI Short Video Factory application. The development environment is optimized for Electron application development with Vue.js and TypeScript.

For information about the build system and distribution, see [Build Configuration](6.1). For details about the CI/CD pipeline, see [CI/CD Pipeline](6.3).

## Prerequisites and Installation

### System Requirements

The application requires specific versions of Node.js and pnpm to ensure compatibility with native modules and build tools:

| Tool | Required Version | Purpose |
|------|-----------------|---------|
| Node.js | >= 22.17.0 | Runtime environment |
| pnpm | >= 10.12.4 | Package manager |

Sources: [package.json:80-83]()

### Installation Process

**Installation Process Diagram**

```mermaid
graph TB
    Clone["git clone repository"]
    PNPMCheck["pnpm --version check"]
    PreInstall["preinstall hook<br/>npx only-allow pnpm"]
    Install["pnpm install"]
    PostInstall["postinstall hook<br/>scripts/post-install.js"]
    FFmpegSetup["Download FFmpeg binaries<br/>Configure for platform"]
    Ready["Development Ready"]
    
    Clone --> PNPMCheck
    PNPMCheck --> Install
    Install --> PreInstall
    PreInstall --> PostInstall
    PostInstall --> FFmpegSetup
    FFmpegSetup --> Ready
```

Sources: [package.json:18-20]()

The installation process includes several automated steps:

1. **Package Manager Enforcement**: The `preinstall` script ensures only pnpm is used via the `only-allow` package
2. **Dependency Installation**: pnpm installs all dependencies with proper hoisting for Electron
3. **Post-Install Setup**: The `postinstall` script configures FFmpeg binaries for the current platform

Sources: [package.json:18-20]()

### Native Module Configuration

The project requires several native modules with platform-specific binaries. The `.npmrc` file configures mirror URLs for these binaries, particularly optimized for developers in China:

| Module | Binary Mirror |
|--------|---------------|
| `ffmpeg-static` | https://cdn.npmmirror.com/binaries/ffmpeg-static |
| `better-sqlite3` | https://registry.npmmirror.com/-/binary/better-sqlite3 |
| `electron` | https://npmmirror.com/mirrors/electron/ |

The `shamefully-hoist=true` setting flattens the dependency tree, which is critical for `electron-builder` to correctly analyze and package dependencies during the build process.

Sources: [package.json:65-78]()

## VS Code Configuration

The project includes pre-configured VS Code settings to ensure consistent development experience across all contributors.

### Editor Settings

**VS Code Configuration Structure**

```mermaid
graph TB
    VSCodeSettings[".vscode/settings.json"]
    
    subgraph "Formatter Configuration"
        DefaultFormatter["editor.defaultFormatter<br/>esbenp.prettier-vscode"]
        JSONCFormatter["[jsonc] section<br/>Prettier for JSON"]
    end
    
    subgraph "IntelliSense Configuration"
        QuickSuggestions["editor.quickSuggestions<br/>strings: on"]
        CSSCustomData["css.customData<br/>.vscode/unocss.json"]
    end
    
    subgraph "Extension Integration"
        PrettierExt["Prettier Extension"]
        UnoCSSExt["UnoCSS Extension"]
    end
    
    VSCodeSettings --> DefaultFormatter
    VSCodeSettings --> JSONCFormatter
    VSCodeSettings --> QuickSuggestions
    VSCodeSettings --> CSSCustomData
    
    DefaultFormatter --> PrettierExt
    CSSCustomData --> UnoCSSExt
```

Sources: [.vscode/settings.json:1-10]()

The configuration includes:

| Setting | Value | Purpose |
|---------|-------|---------|
| `editor.defaultFormatter` | `esbenp.prettier-vscode` | Sets Prettier as the default code formatter |
| `editor.quickSuggestions.strings` | `on` | Enables IntelliSense inside string literals |
| `css.customData` | `.vscode/unocss.json` | Provides custom CSS autocomplete for UnoCSS |
| `[jsonc].editor.defaultFormatter` | `esbenp.prettier-vscode` | Ensures JSON files use Prettier |

Sources: [.vscode/settings.json:2-9]()

### UnoCSS Integration

The `.vscode/unocss.json` file provides custom CSS directive definitions for VS Code's CSS language features:

**UnoCSS VS Code Integration**

```mermaid
graph LR
    UnoCSSJSON[".vscode/unocss.json"]
    
    subgraph "Custom Directives"
        ApplyDirective["@apply directive"]
        ScreenDirective["@screen directive"]
    end
    
    subgraph "VS Code Features"
        Autocomplete["CSS Autocomplete"]
        Validation["Syntax Validation"]
        Highlighting["Syntax Highlighting"]
    end
    
    UnoCSSJSON --> ApplyDirective
    UnoCSSJSON --> ScreenDirective
    
    ApplyDirective --> Autocomplete
    ApplyDirective --> Validation
    ScreenDirective --> Highlighting
```

Sources: [.vscode/unocss.json:1-11]()

The configuration defines two UnoCSS-specific at-directives (`@apply` and `@screen`) to enable proper syntax highlighting and validation in Vue single-file components.

Sources: [.vscode/unocss.json:3-10]()

## Code Formatting and Linting

### Prettier Configuration

The project uses Prettier for automatic code formatting. The `format` script formats all files in the project:

```bash
npm run format
# or
pnpm format
```

Sources: [package.json:17]()

**Code Formatting Workflow**

```mermaid
graph LR
    SourceFiles["Source Files<br/>.ts .vue .json"]
    PrettierCmd["pnpm format<br/>prettier --write ."]
    FormattedFiles["Formatted Files"]
    VSCodeFormat["VS Code Auto-Format<br/>on Save"]
    
    SourceFiles --> PrettierCmd
    PrettierCmd --> FormattedFiles
    
    SourceFiles --> VSCodeFormat
    VSCodeFormat --> FormattedFiles
```

Sources: [package.json:17](), [.vscode/settings.json:2]()

The VS Code configuration automatically formats files on save using the Prettier extension, ensuring consistent formatting without manual intervention.

Sources: [.vscode/settings.json:2-9]()

## TypeScript Configuration

### Main TypeScript Configuration

The `tsconfig.json` file configures TypeScript compilation for the entire application, including both the main process and renderer process code.

**TypeScript Configuration Structure**

```mermaid
graph TB
    TSConfig["tsconfig.json"]
    TSConfigNode["tsconfig.node.json"]
    
    subgraph "Compiler Options"
        Target["target: ES2020"]
        Module["module: ESNext"]
        ModuleRes["moduleResolution: bundler"]
        Strict["strict: true"]
    end
    
    subgraph "Path Aliases"
        SrcAlias["@/* → ./src/*"]
        RootAlias["~/* → ./*"]
    end
    
    subgraph "Include Paths"
        SrcFiles["src/**/*.ts"]
        VueFiles["src/**/*.vue"]
        ElectronFiles["electron"]
    end
    
    TSConfig --> Target
    TSConfig --> Module
    TSConfig --> ModuleRes
    TSConfig --> Strict
    TSConfig --> SrcAlias
    TSConfig --> RootAlias
    TSConfig --> SrcFiles
    TSConfig --> VueFiles
    TSConfig --> ElectronFiles
    
    TSConfig -.->|references| TSConfigNode
```

Sources: [tsconfig.json:1-31]()

Key configuration settings:

| Option | Value | Purpose |
|--------|-------|---------|
| `target` | `ES2020` | Target JavaScript version |
| `module` | `ESNext` | Use latest ECMAScript module syntax |
| `moduleResolution` | `bundler` | Optimize for Vite bundler |
| `strict` | `true` | Enable all strict type checking |
| `noUnusedLocals` | `true` | Error on unused variables |
| `noUnusedParameters` | `true` | Error on unused function parameters |

Sources: [tsconfig.json:3-19]()

### Path Aliases

TypeScript is configured with two path aliases for convenient imports:

```typescript
// @/ resolves to ./src/
import { useAppStore } from '@/stores/app'

// ~/ resolves to project root
import type { SomeType } from '~/electron/types'
```

Sources: [tsconfig.json:20-23](), [tsconfig.node.json:9-12]()

### Build Configuration TypeScript

The `tsconfig.node.json` file provides separate configuration for build scripts and configuration files like `vite.config.ts`:

Sources: [tsconfig.node.json:1-15]()

## Development Environment Configuration

The project configuration supports a comprehensive development environment setup that accommodates the specific needs of Electron application development.

### Configuration File Relationships

```mermaid
graph TB
    subgraph "Configuration Files Ecosystem"
        NPMRC[".npmrc"]
        LICENSE["LICENSE"]
        GLOBAL_DTS["src/global.d.ts"]
        
        subgraph "Build System Integration"
            PACKAGE_JSON["package.json"]
            TSCONFIG["tsconfig.json"]
            ELECTRON_BUILDER["electron-builder config"]
        end
        
        subgraph "Development Workflow"
            DEPENDENCIES["Dependency Installation"]
            TYPE_CHECKING["TypeScript Compilation"]
            BINARY_PACKAGING["Binary Distribution"]
        end
    end
    
    NPMRC --> DEPENDENCIES
    GLOBAL_DTS --> TYPE_CHECKING
    LICENSE --> BINARY_PACKAGING
    
    DEPENDENCIES --> PACKAGE_JSON
    TYPE_CHECKING --> TSCONFIG
    BINARY_PACKAGING --> ELECTRON_BUILDER
```

Sources: [.npmrc:1-27](), [LICENSE:1-661](), [src/global.d.ts:1]()

### Environment-Specific Considerations

The configuration setup addresses several environment-specific challenges:

1. **Network Access**: Chinese mirror configurations for improved download speeds
2. **Native Modules**: Specialized binary hosting for Electron-compatible builds
3. **Cross-Platform**: Configuration that works across macOS, Windows, and Linux
4. **License Compliance**: Clear licensing terms for both development and distribution

The combination of these configuration files ensures that the development environment is optimized for the specific requirements of building and distributing an Electron-based AI application with native dependencies.

Sources: [.npmrc:1-27](), [LICENSE:1-661]()