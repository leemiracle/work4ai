<!-- source: DeepWiki mcp.deepwiki.com · repo mgechev/ngrev · page 7 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fixtures/ng-11/index.ts](fixtures/ng-11/index.ts)
- [fixtures/ng-11/package.json](fixtures/ng-11/package.json)
- [fixtures/ng-11/services.ts](fixtures/ng-11/services.ts)
- [fixtures/ng-11/tsconfig.json](fixtures/ng-11/tsconfig.json)
- [fixtures/ng-11/yarn.lock](fixtures/ng-11/yarn.lock)
- [package.json](package.json)
- [src/app/home/file-dialog.service.ts](src/app/home/file-dialog.service.ts)
- [src/app/home/home.component.ts](src/app/home/home.component.ts)
- [src/app/shared/utils.ts](src/app/shared/utils.ts)
- [yarn.lock](yarn.lock)

</details>



This guide covers the development environment, testing infrastructure, and build processes for contributors working on the ngrev codebase. For information about using ngrev to analyze Angular projects, see [Installation and Usage](#1.1). For details about the build and packaging system, see [Build and Distribution](#6).

## Development Environment Setup

The ngrev development environment uses npm scripts for common development tasks. The primary development workflow involves running both the Angular renderer process and the Electron main process concurrently.

### Core Development Scripts

| Script | Purpose | Description |
|--------|---------|-------------|
| `start` | Development server | Runs both `ng:serve` and `electron:serve` concurrently |
| `ng:serve` | Angular development | Serves Angular app on port 4200 with web configuration |
| `electron:serve` | Electron development | Compiles TypeScript and launches Electron with `--serve` flag |
| `build` | Production build | Builds Angular app and compiles TypeScript for production |
| `test` | Unit testing | Runs Angular unit tests without watch mode |
| `e2e` | End-to-end testing | Runs Spectron-based integration tests |

The development workflow uses `npm-run-all` to coordinate multiple processes, with `wait-on` ensuring the Angular dev server is ready before launching Electron.

**Sources:** [package.json:25-41]()

### TypeScript Configuration

The development environment uses multiple TypeScript configurations:

- Main application: Standard Angular TypeScript configuration
- Electron serve process: Uses `tsconfig.serve.json` for compiling the main process during development
- E2E tests: Uses `e2e/tsconfig.e2e.json` for Spectron test compilation

**Sources:** [package.json:33-39]()

## Test Fixtures

### Angular 11 Test Project

The `fixtures/ng-11/` directory contains a complete Angular 11 project used for testing ngrev's analysis capabilities. This fixture demonstrates various Angular constructs that ngrev must parse correctly.

```mermaid
graph TD
    TestProject["fixtures/ng-11/"]
    TestProject --> MainModule["AppModule"]
    TestProject --> Services["Service Layer"]
    TestProject --> Components["Component Layer"]
    
    MainModule --> Imports["BrowserModule, MatExpansionModule, etc."]
    MainModule --> Declarations["MainComponent, MainDirective, MainPipe"]
    MainModule --> Providers["CompositeProvider, BasicProvider"]
    
    Services --> BasicProvider["BasicProvider @Injectable"]
    Services --> CompositeProvider["CompositeProvider"]
    Services --> InjectionToken["TOKEN InjectionToken"]
    
    Components --> MainComponent["MainComponent @Component"]
    Components --> MainDirective["MainDirective @Directive"]
    Components --> MainPipe["MainPipe @Pipe"]
```

**Test Fixture Architecture**

The fixture includes comprehensive Angular patterns:

- **Dependency Injection**: `BasicProvider` service, `CompositeProvider` with dependencies, and `TOKEN` injection token
- **Component Architecture**: `MainComponent` with template and providers
- **Directives**: `MainDirective` with selector and providers  
- **Pipes**: `MainPipe` implementing `PipeTransform`
- **Module System**: `AppModule` with imports, exports, declarations, and bootstrap configuration

**Sources:** [fixtures/ng-11/index.ts:1-59](), [fixtures/ng-11/services.ts:1-7]()

### Fixture Package Configuration

The test fixture maintains its own dependency management:

- Uses Angular 11.0.3 for runtime dependencies
- Uses Angular 11.0.9 for compiler dependencies  
- Includes `ngcc` postinstall script for Ivy compatibility
- Provides complete `tsconfig.json` with decorator support

**Sources:** [fixtures/ng-11/package.json:1-27](), [fixtures/ng-11/tsconfig.json:1-13]()

## Development Utilities

### Error Handling Utilities

The `utils.ts` module provides development utilities for error formatting and node identification:

```typescript
formatError(error: unknown): string
isMetaNodeId(id: string): boolean
```

The `formatError` function handles error serialization for debugging, attempting JSON serialization with fallback handling. The `isMetaNodeId` function identifies metadata nodes in the visualization graph by checking ID format patterns.

**Sources:** [src/app/shared/utils.ts:1-17]()

### File Dialog Service

The `FileDialogService` provides file system access abstraction with special handling for automated testing:

```mermaid
graph LR
    FileDialog["FileDialogService"]
    FileDialog --> Spectron["Spectron Test Mode"]
    FileDialog --> Production["Production Mode"]
    
    Spectron --> Clipboard["electron.clipboard.readText()"]
    Production --> Dialog["electron.remote.dialog.showOpenDialog()"]
```

The service detects `RUNNING_IN_SPECTRON` environment variable to switch between test mode (using clipboard) and production mode (using native file dialog).

**Sources:** [src/app/home/file-dialog.service.ts:1-16]()

## Dependency Management

### Runtime Dependencies

Key runtime dependencies for development:

| Package | Version | Purpose |
|---------|---------|---------|
| `@angular/core` | 11.0.3 | Angular framework |
| `electron` | 11.1.0 | Desktop application framework |
| `ngast` | 0.6.2 | Angular AST analysis |
| `vis` | 4.18.1 | Graph visualization |
| `fuse.js` | 2.6.2 | Fuzzy search |

### Development Dependencies

Essential development tools:

| Package | Version | Purpose |
|---------|---------|---------|
| `electron-builder` | 22.9.1 | Application packaging |
| `spectron` | 13.0.0 | E2E testing framework |
| `@angular/cli` | 11.0.3 | Angular build tools |
| `typescript` | 4.0.5 | TypeScript compiler |
| `eslint` | 7.13.0 | Code linting |

**Sources:** [package.json:43-113](), [yarn.lock:1-114]()

## Testing Infrastructure

### End-to-End Testing

The E2E testing uses Spectron for automated Electron application testing:

- Tests run with 300-second timeout for complex analysis operations
- Uses `cross-env` for environment variable management
- Requires production build before test execution
- Integrates with `ts-node` for TypeScript test compilation

### Unit Testing

Angular unit tests use the standard Angular testing infrastructure:

- Karma test runner with Electron renderer
- Jasmine testing framework
- Coverage reporting via Istanbul
- Supports both watch and single-run modes

**Sources:** [package.json:37-39]()

## Build Process Integration

The development environment integrates with the production build system through shared configurations and scripts. Development builds use the same Angular CLI configuration with development-specific optimizations, while the TypeScript compilation process mirrors production requirements.

**Sources:** [package.json:26-36]()