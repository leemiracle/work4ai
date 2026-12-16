<!-- source: DeepWiki mcp.deepwiki.com · repo fdrechsler/mcp-server-idapro · page 5 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This document provides information for developers wanting to build, modify, or contribute to the IDA Pro MCP Server system. It covers the build process, project structure, dependencies, and development workflow for the Node.js/TypeScript components of the system.

For information about the IDA Pro plugin component, see [IDA Pro Remote Control Plugin](#4.1). For overall system architecture, see [Architecture](#3).

## Prerequisites and Dependencies

The development environment requires Node.js 18+ and supports ES2022 module syntax. The project uses TypeScript for type safety and modern JavaScript features.

### Core Dependencies

The system relies on several key runtime dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `@modelcontextprotocol/sdk` | * | MCP protocol implementation |
| `mongodb` | ^6.15.0 | Database connectivity for string storage |
| `diff` | ^5.1.0 | Code comparison utilities |
| `glob` | ^10.3.10 | File pattern matching |
| `minimatch` | ^10.0.1 | Pattern matching utilities |
| `zod-to-json-schema` | ^3.23.5 | Schema validation |

### Development Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `typescript` | ^5.3.3 | TypeScript compiler |
| `@types/node` | ^22 | Node.js type definitions |
| `@types/diff` | ^5.0.9 | Type definitions for diff |
| `@types/minimatch` | ^5.1.2 | Type definitions for minimatch |
| `shx` | ^0.3.4 | Cross-platform shell commands |

**Dependency Analysis**
```mermaid
graph TB
    subgraph "Runtime Core"
        MCP["@modelcontextprotocol/sdk"]
        MONGO["mongodb"]
        DIFF["diff"]
    end
    
    subgraph "Utility Libraries"
        GLOB["glob"]
        MATCH["minimatch"]
        ZOD["zod-to-json-schema"]
    end
    
    subgraph "Build Tools"
        TSC["typescript"]
        SHX["shx"]
    end
    
    subgraph "Type Definitions"
        NODE_TYPES["@types/node"]
        DIFF_TYPES["@types/diff"]
        MATCH_TYPES["@types/minimatch"]
    end
    
    MCP --> |"Protocol Communication"| APP[ida-server]
    MONGO --> |"String Database"| APP
    DIFF --> |"Code Analysis"| APP
    GLOB --> |"File Operations"| APP
    MATCH --> |"Pattern Matching"| APP
    ZOD --> |"Schema Validation"| APP
    
    TSC --> |"Compilation"| BUILD[Build Process]
    SHX --> |"Cross-platform Scripts"| BUILD
    
    NODE_TYPES --> TSC
    DIFF_TYPES --> TSC
    MATCH_TYPES --> TSC
```

Sources: [package.json:8-28]()

## Project Structure

The project follows a standard TypeScript Node.js structure with clear separation between source code, build artifacts, and configuration.

### Directory Layout

```
ida-server/
├── src/                    # TypeScript source files
├── dist/                   # Compiled JavaScript output
├── node_modules/           # Dependencies
├── package.json            # Project configuration
├── package-lock.json       # Dependency lockfile
├── tsconfig.json          # TypeScript configuration
├── .gitignore             # Git ignore rules
└── LICENSE                # MIT license
```

**File Organization**
```mermaid
graph LR
    subgraph "Source Files"
        SRC["src/"]
        INDEX["src/index.ts"]
        CLIENT["src/idaremoteclient.ts"]
    end
    
    subgraph "Build Output"
        DIST["dist/"]
        INDEX_JS["dist/index.js"]
        CLIENT_JS["dist/idaremoteclient.js"]
    end
    
    subgraph "Configuration"
        PKG["package.json"]
        TS_CONFIG["tsconfig.json"]
        LOCK["package-lock.json"]
    end
    
    subgraph "Build Process"
        TSC_CMD["tsc"]
        CHMOD["shx chmod +x"]
    end
    
    INDEX --> |"tsc compiles"| INDEX_JS
    CLIENT --> |"tsc compiles"| CLIENT_JS
    TS_CONFIG --> |"configures"| TSC_CMD
    PKG --> |"defines scripts"| TSC_CMD
    
    INDEX_JS --> |"make executable"| CHMOD
    CLIENT_JS --> |"make executable"| CHMOD
```

Sources: [package.json:16-18](), [tsconfig.json:11-12](), [.gitignore:1-4]()

## Build Process

The build process transforms TypeScript source files into executable JavaScript modules with proper permissions.

### Build Configuration

The TypeScript compiler is configured for modern Node.js environments:

| Setting | Value | Purpose |
|---------|-------|---------|
| `target` | ES2022 | Modern JavaScript features |
| `module` | Node16 | Node.js ESM support |
| `moduleResolution` | Node16 | Node.js module resolution |
| `outDir` | ./dist | Compiled output directory |
| `rootDir` | . | Source root directory |

### Build Pipeline

**Build Command Flow**
```mermaid
sequenceDiagram
    participant DEV as Developer
    participant NPM as npm run build
    participant TSC as TypeScript Compiler
    participant SHX as shx chmod
    participant DIST as dist/ directory
    
    DEV->>NPM: "npm run build"
    NPM->>TSC: "tsc"
    
    Note over TSC: Reads tsconfig.json<br/>target: ES2022<br/>module: Node16
    
    TSC->>TSC: Compile src/**/*.ts
    TSC->>DIST: Generate .js files
    
    NPM->>SHX: "shx chmod +x dist/*.js"
    SHX->>DIST: Set executable permissions
    
    Note over DIST: Ready for execution
```

### Build Command

The build process is defined in a single npm script:

```json
"scripts": {
  "build": "tsc && shx chmod +x dist/*.js"
}
```

This command:
1. Runs `tsc` to compile TypeScript files from `src/` to `dist/`
2. Uses `shx chmod +x` to make all generated JavaScript files executable

Sources: [package.json:19-21](), [tsconfig.json:2-12]()

## Development Workflow

### Local Development Setup

1. **Install Dependencies**
   ```bash
   npm install
   ```

2. **Build the Project**
   ```bash
   npm run build
   ```

3. **Development Files**
   - Main MCP server: `src/index.ts`
   - IDA client: `src/idaremoteclient.ts`
   - Build output: `dist/`

### Module System

The project uses ES modules (`"type": "module"`) with Node16 module resolution for modern JavaScript compatibility.

**Module Configuration**
```mermaid
graph TB
    subgraph "Package Configuration"
        TYPE["type: module"]
        PKG_JSON["package.json"]
    end
    
    subgraph "TypeScript Config"
        MODULE["module: Node16"]
        RESOLUTION["moduleResolution: Node16"]
        TARGET["target: ES2022"]
    end
    
    subgraph "Source Files"
        INDEX_TS["src/index.ts"]
        CLIENT_TS["src/idaremoteclient.ts"]
    end
    
    subgraph "Build Output"
        INDEX_ESM["dist/index.js (ESM)"]
        CLIENT_ESM["dist/idaremoteclient.js (ESM)"]
    end
    
    TYPE --> |"enables"| INDEX_ESM
    TYPE --> |"enables"| CLIENT_ESM
    MODULE --> |"configures"| INDEX_ESM
    RESOLUTION --> |"configures"| CLIENT_ESM
    
    INDEX_TS --> |"compiles to"| INDEX_ESM
    CLIENT_TS --> |"compiles to"| CLIENT_ESM
```

Sources: [package.json:4](), [tsconfig.json:4-5]()

## Configuration

### TypeScript Configuration

The `tsconfig.json` provides strict type checking and modern JavaScript output:

| Configuration | Setting | Impact |
|---------------|---------|---------|
| `strict` | true | Full type safety |
| `esModuleInterop` | true | CommonJS compatibility |
| `skipLibCheck` | true | Faster builds |
| `forceConsistentCasingInFileNames` | true | Cross-platform compatibility |
| `resolveJsonModule` | true | JSON import support |

### File Inclusion Rules

The TypeScript compiler processes:
- All files in `src/**/*`
- All `.ts` files in the root directory
- Excludes `node_modules`

**Compilation Scope**
```mermaid
graph LR
    subgraph "Included Files"
        SRC_ALL["src/**/*"]
        ROOT_TS["./**/*.ts"]
        TEST_CJS["test.cjs"]
    end
    
    subgraph "Excluded Files"
        NODE_MODS["node_modules"]
    end
    
    subgraph "TypeScript Compiler"
        TSC["tsc"]
    end
    
    SRC_ALL --> TSC
    ROOT_TS --> TSC
    TEST_CJS --> TSC
    
    NODE_MODS -.-> |"excluded"| TSC
    
    TSC --> |"outputs to"| DIST_OUT["dist/"]
```

### Git Configuration

The project excludes build artifacts and dependencies from version control:

- `node_modules/` - Dependencies
- `dist/` - Build output
- `logs/` - Runtime logs

Sources: [tsconfig.json:2-20](), [.gitignore:1-4]()