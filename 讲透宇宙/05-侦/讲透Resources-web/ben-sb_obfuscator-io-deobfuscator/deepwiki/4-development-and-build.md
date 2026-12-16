<!-- source: DeepWiki mcp.deepwiki.com · repo ben-sb/obfuscator-io-deobfuscator · page 4 Development and Build · fetched 2026-11-16 -->

# Development and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/test.ts](src/test.ts)
- [webpack.config.js](webpack.config.js)

</details>



This page provides comprehensive documentation for developers working on the obfuscator-io-deobfuscator project itself. It covers the development environment setup, build system architecture, and distribution process that transforms TypeScript source code into multiple deployment targets.

For information about using the built deobfuscator tool, see [Getting Started](#1.1). For details about the build system implementation specifically, see [Build System](#4.1).

## Development Environment

The project is built with TypeScript and uses a multi-target build system that produces both Node.js distributions and browser-compatible bundles. The development setup requires Node.js and npm for dependency management.

### Project Structure

The project follows a standard TypeScript project layout with source code in `src/` and build outputs in `dist/` and `webpack/` directories:

```mermaid
graph TB
    subgraph "Source Code"
        SRC["src/"]
        ENTRY["src/webpackEntry.ts"]
        DEOB["src/deobfuscator/"]
        TRANS["src/transformations/"]
        UTILS["src/utils/"]
        TEST["src/test.ts"]
    end
    
    subgraph "Configuration"
        PACKAGE["package.json"]
        TSCONFIG["tsconfig.json"]
        WEBPACK["webpack.config.js"]
    end
    
    subgraph "Build Outputs"
        DIST["dist/"]
        CLI_JS["dist/cli.js"]
        INDEX_JS["dist/index.js"]
        INDEX_DTS["dist/index.d.ts"]
        WEBPACK_OUT["webpack/deobfuscator.js"]
    end
    
    SRC --> DIST
    ENTRY --> WEBPACK_OUT
    PACKAGE --> DIST
    TSCONFIG --> DIST
    WEBPACK --> WEBPACK_OUT
```

Sources: [package.json:1-33](), [webpack.config.js:1-47](), [src/test.ts:1-12]()

### Dependencies

The project has a carefully curated set of dependencies that enable AST manipulation and multi-platform distribution:

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| **Core Runtime** | `@babel/parser`, `@babel/traverse`, `@babel/generator`, `@babel/types` | JavaScript AST processing |
| **CLI Support** | `commander` | Command-line interface framework |
| **Pattern Matching** | `@codemod/matchers` | AST pattern matching utilities |
| **Build Tools** | `typescript`, `webpack`, `ts-loader` | Compilation and bundling |
| **Browser Polyfills** | `path-browserify`, `assert` | Node.js API compatibility for browsers |
| **Optimization** | `terser-webpack-plugin` | Code minification |

Sources: [package.json:14-32]()

## Build System Architecture

The build system produces three distinct distribution targets from a single TypeScript codebase, each optimized for different deployment scenarios:

### Build Target Architecture

```mermaid
graph LR
    subgraph "TypeScript Source"
        TS_SRC["src/**/*.ts"]
        WEBPACK_ENTRY["src/webpackEntry.ts"]
    end
    
    subgraph "Build Tools"
        TSC["TypeScript Compiler"]
        WEBPACK_BUILD["Webpack + ts-loader"]
        TERSER["Terser Minifier"]
    end
    
    subgraph "Distribution Outputs"
        CLI_TARGET["dist/cli.js<br/>Node.js CLI Binary"]
        LIB_TARGET["dist/index.js<br/>Node.js Library"]
        TYPES_TARGET["dist/index.d.ts<br/>TypeScript Definitions"]
        WEB_TARGET["webpack/deobfuscator.js<br/>Browser Bundle"]
    end
    
    TS_SRC --> TSC
    TSC --> CLI_TARGET
    TSC --> LIB_TARGET
    TSC --> TYPES_TARGET
    
    WEBPACK_ENTRY --> WEBPACK_BUILD
    WEBPACK_BUILD --> TERSER
    TERSER --> WEB_TARGET
```

Sources: [package.json:5-7](), [webpack.config.js:6](), [webpack.config.js:24-27]()

### Build Configuration Details

The build system uses two primary configuration approaches:

**TypeScript Compilation** via `tsc` command:
- Compiles all TypeScript source files in `src/`
- Generates JavaScript outputs in `dist/`
- Produces type definition files for library consumers
- Used for both CLI and library distributions

**Webpack Bundling** for browser compatibility:
- Entry point: `src/webpackEntry.ts`
- Resolves Node.js dependencies with browser polyfills
- Minifies output with ASCII-only characters for compatibility
- Exports as global `deobfuscator` library

```mermaid
graph TB
    subgraph "Webpack Configuration"
        ENTRY_POINT["entry: './src/webpackEntry.ts'"]
        RESOLVE["resolve:<br/>extensions: ['.tsx', '.ts', '.js']"]
        FALLBACKS["fallback:<br/>fs: false<br/>assert: require.resolve('assert')<br/>path: require.resolve('path-browserify')"]
        TSLOADER["ts-loader for *.tsx?$ files"]
        OUTPUT["output:<br/>filename: 'deobfuscator.js'<br/>library: 'deobfuscator'"]
        TERSER_CONFIG["TerserPlugin:<br/>ascii_only: true"]
    end
    
    ENTRY_POINT --> RESOLVE
    RESOLVE --> FALLBACKS
    FALLBACKS --> TSLOADER
    TSLOADER --> OUTPUT
    OUTPUT --> TERSER_CONFIG
```

Sources: [webpack.config.js:6](), [webpack.config.js:7-13](), [webpack.config.js:15-23](), [webpack.config.js:24-28](), [webpack.config.js:38-44]()

## Build Scripts and Workflow

The project defines build scripts in `package.json` that orchestrate the compilation process:

### Available Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `prepare` | `tsc` | Compiles TypeScript sources to `dist/` directory |
| `test` | `tsc && node dist/test.js` | Builds project and runs test suite |

### Development Workflow

```mermaid
flowchart TD
    START["Start Development"] --> INSTALL["npm install"]
    INSTALL --> DEVELOP["Edit TypeScript Source"]
    DEVELOP --> BUILD["npm run prepare"]
    BUILD --> TEST["npm run test"]
    TEST --> VERIFY{"Verify Output"}
    VERIFY -->|"Issues Found"| DEVELOP
    VERIFY -->|"Success"| WEBPACK["webpack build"]
    WEBPACK --> DISTRIBUTE["Distribution Ready"]
    
    subgraph "Test Process"
        TEST_READ["Read input/source.js"]
        TEST_DEOB["new Deobfuscator(ast).execute()"]
        TEST_WRITE["Write output/output.js"]
        TEST_READ --> TEST_DEOB
        TEST_DEOB --> TEST_WRITE
    end
    
    TEST --> TEST_READ
```

Sources: [package.json:8-11](), [src/test.ts:5-11]()

### Testing Setup

The test system uses a simple file-based approach for validation:

- **Input**: Obfuscated JavaScript code in `input/source.js`
- **Processing**: Parses with `@babel/parser`, processes with `Deobfuscator`
- **Output**: Deobfuscated code written to `output/output.js`

The test implementation demonstrates the core API usage pattern:

```typescript
// From src/test.ts
const source = fs.readFileSync('input/source.js').toString();
const ast = parse(source, { sourceType: 'unambiguous' });
const deobfuscator = new Deobfuscator(ast);
const output = deobfuscator.execute();
```

Sources: [src/test.ts:1-12]()

## Distribution Targets

Each build target serves a specific deployment scenario with optimized configurations:

### Node.js CLI Distribution

- **File**: `dist/cli.js`
- **Purpose**: Standalone command-line tool
- **Usage**: `npm install -g obfuscator-io-deobfuscator`
- **Binary**: Configured in `package.json` `bin` field

### Node.js Library Distribution  

- **File**: `dist/index.js`
- **Purpose**: Programmatic API for Node.js applications
- **Types**: `dist/index.d.ts` provides TypeScript definitions
- **Usage**: `import { Deobfuscator } from 'obfuscator-io-deobfuscator'`

### Browser Bundle Distribution

- **File**: `webpack/deobfuscator.js`
- **Purpose**: Client-side deobfuscation in web applications
- **Global**: Exports `deobfuscator` object to global scope
- **Polyfills**: Includes Node.js API compatibility layer

Sources: [package.json:5-7](), [webpack.config.js:24-28]()

---

