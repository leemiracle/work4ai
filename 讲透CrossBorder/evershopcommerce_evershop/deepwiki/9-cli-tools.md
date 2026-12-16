<!-- source: DeepWiki mcp.deepwiki.com · repo evershopcommerce/evershop · page 9 CLI Tools · fetched 2026-11-17 -->

# CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/create-evershop-app/README.md](packages/create-evershop-app/README.md)
- [packages/create-evershop-app/createEverShopApp.js](packages/create-evershop-app/createEverShopApp.js)
- [packages/create-evershop-app/package.json](packages/create-evershop-app/package.json)
- [packages/evershop/package.json](packages/evershop/package.json)
- [packages/evershop/src/modules/auth/migration/Version-1.0.1.js](packages/evershop/src/modules/auth/migration/Version-1.0.1.js)

</details>



This page provides an overview of the command-line interface (CLI) tools available in Evershop for development, deployment, and administrative tasks. These tools enable developers to scaffold new projects, start development servers, build production bundles, and manage users through terminal commands.

For detailed information about the scaffolding tool, see [create-evershop-app](#9.1). For comprehensive documentation of the evershop CLI commands, see [evershop CLI Commands](#9.2).

---

## CLI Tool Architecture

Evershop provides two main CLI binaries: `create-evershop-app` for project initialization and `evershop` for application lifecycle management.

```mermaid
graph TB
    subgraph "CLI Binaries"
        CREATE["create-evershop-app<br/>./packages/create-evershop-app/index.js"]
        EVERSHOP["evershop<br/>./packages/evershop/dist/bin/evershop.js"]
    end
    
    subgraph "create-evershop-app Operations"
        SCAFFOLD["Project Scaffolding<br/>createEverShopApp.js"]
        INSTALL["Dependency Installation<br/>npm/yarn"]
        SETUP["Initial Setup<br/>npm run setup"]
    end
    
    subgraph "evershop Command Modules"
        DEV["dev<br/>./dist/bin/dev/index.js"]
        START["start<br/>./dist/bin/start/index.js"]
        BUILD["build<br/>./dist/bin/build/index.js"]
        ADMIN["Admin Commands<br/>user:create, user:changePassword"]
    end
    
    CREATE --> SCAFFOLD
    SCAFFOLD --> INSTALL
    INSTALL --> SETUP
    
    EVERSHOP --> DEV
    EVERSHOP --> START
    EVERSHOP --> BUILD
    EVERSHOP --> ADMIN
    
    DEV -.->|"Hot reload"| APP["Application"]
    START -.->|"Production"| APP
    BUILD -.->|"Webpack bundles"| DIST["./dist"]
```

**Sources:** [packages/evershop/package.json:11-12](), [packages/create-evershop-app/package.json:14-16](), [packages/create-evershop-app/createEverShopApp.js:22-104]()

---

## Binary Entry Points

The Evershop ecosystem provides two npm binaries that are installed globally or locally depending on usage.

| Binary | Package | Entry Point | Installation Scope | Purpose |
|--------|---------|-------------|-------------------|---------|
| `create-evershop-app` | `create-evershop-app` | `./index.js` | Global (via `npx`) | Project scaffolding |
| `evershop` | `@evershop/evershop` | `./dist/bin/evershop.js` | Local (project dependency) | Application management |

The `evershop` binary is defined in [packages/evershop/package.json:11-12]() and points to the compiled JavaScript at `./dist/bin/evershop.js`. The `create-evershop-app` binary is defined in [packages/create-evershop-app/package.json:14-16]().

**Sources:** [packages/evershop/package.json:11-12](), [packages/create-evershop-app/package.json:14-16]()

---

## Command Categories

Evershop CLI commands are organized into functional categories based on their purpose in the development lifecycle.

```mermaid
graph LR
    subgraph "Development Commands"
        DEV_CMD["evershop dev"]
        COMPILE["npm run compile"]
        COMPILE_TSC["npm run compile:tsc"]
    end
    
    subgraph "Build Commands"
        BUILD_CMD["evershop build"]
        BUILD_FAST["evershop build -- --skip-minify"]
    end
    
    subgraph "Production Commands"
        START_CMD["evershop start"]
        START_DEBUG["evershop start --debug"]
    end
    
    subgraph "Administrative Commands"
        SETUP["evershop install"]
        USER_CREATE["evershop user:create"]
        USER_PASS["evershop user:changePassword"]
        THEME_ACTIVE["evershop theme:active"]
        THEME_CREATE["evershop theme:create"]
    end
    
    subgraph "Build Outputs"
        SRC["TypeScript Source<br/>./src/**/*.ts"]
        DIST_JS["Compiled JavaScript<br/>./dist/**/*.js"]
        BUNDLES["Webpack Bundles<br/>client bundles"]
    end
    
    DEV_CMD -.->|"Watch & compile"| DIST_JS
    COMPILE -.->|"@swc/core"| DIST_JS
    COMPILE_TSC -.->|"tsc"| DIST_JS
    BUILD_CMD -.->|"Webpack"| BUNDLES
    BUILD_FAST -.->|"Skip minification"| BUNDLES
    START_CMD -.->|"Runs from"| DIST_JS
```

**Sources:** [packages/evershop/package.json:108-116](), [package.json:10-25]()

---

## npm Script Aliases

The root `package.json` and the `@evershop/evershop` package define convenient npm script aliases that invoke the `evershop` CLI commands.

### Root Package Scripts

These scripts are available at the project root level:

```json
{
  "scripts": {
    "dev": "node ./packages/evershop/dist/bin/dev/index.js",
    "start": "node ./packages/evershop/dist/bin/start/index.js",
    "build": "node ./packages/evershop/dist/bin/build/index.js",
    "setup": "evershop install",
    "theme:active": "evershop theme:active",
    "theme:create": "evershop theme:create"
  }
}
```

### Package-Level Scripts

The `@evershop/evershop` package also defines scripts that use the local binary:

```json
{
  "scripts": {
    "dev": "node ./dist/bin/dev/index.js",
    "start": "node ./dist/bin/start/index.js",
    "build": "node ./dist/bin/build/index.js",
    "user:create": "evershop user:create",
    "user:changePassword": "evershop user:changePassword"
  }
}
```

These scripts can be invoked using `npm run <script>` or `yarn <script>`.

**Sources:** [package.json:10-25](), [packages/evershop/package.json:108-116]()

---

## CLI Argument Parsing

The CLI commands use the `yargs` library for parsing command-line arguments and options.

```mermaid
graph TB
    subgraph "CLI Invocation"
        USER["User Terminal"]
        ARGV["process.argv"]
    end
    
    subgraph "Argument Processing"
        YARGS["yargs v17.7.2<br/>Argument Parser"]
        OPTIONS["Parsed Options<br/>--debug, --skip-minify, etc."]
        COMMANDS["Commands<br/>dev, build, start, user:create"]
    end
    
    subgraph "Command Handlers"
        DEV_HANDLER["dev/index.js<br/>Development Server"]
        BUILD_HANDLER["build/index.js<br/>Webpack Build"]
        START_HANDLER["start/index.js<br/>Production Server"]
        USER_HANDLER["user:create, user:changePassword"]
    end
    
    USER -->|"evershop dev --debug"| ARGV
    ARGV --> YARGS
    YARGS --> OPTIONS
    YARGS --> COMMANDS
    
    COMMANDS -->|"dev"| DEV_HANDLER
    COMMANDS -->|"build"| BUILD_HANDLER
    COMMANDS -->|"start"| START_HANDLER
    COMMANDS -->|"user:*"| USER_HANDLER
    
    OPTIONS -.->|"Flags"| DEV_HANDLER
    OPTIONS -.->|"Flags"| BUILD_HANDLER
    OPTIONS -.->|"Flags"| START_HANDLER
```

The `yargs` dependency is declared in [packages/evershop/package.json:231]() as version `^17.7.2`. This library provides features like command routing, option validation, and help text generation.

**Sources:** [packages/evershop/package.json:231]()

---

## Development Workflow CLI Commands

The typical development workflow involves using multiple CLI commands in sequence.

### Initial Setup Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant CLI as CLI Tools
    participant NPM as npm/yarn
    participant FS as File System
    participant DB as PostgreSQL
    
    Dev->>CLI: npx create-evershop-app my-app
    CLI->>NPM: Install @evershop/evershop
    NPM-->>CLI: Dependencies installed
    CLI->>FS: Create config/default.json
    CLI->>FS: Copy extensions/sample
    CLI->>FS: Copy themes/sample
    CLI->>NPM: npm run setup
    NPM->>CLI: evershop install
    CLI->>DB: Run migrations
    CLI->>DB: Create admin user
    DB-->>CLI: Setup complete
    CLI-->>Dev: Project ready
```

**Sources:** [packages/create-evershop-app/createEverShopApp.js:275-350](), [packages/create-evershop-app/createEverShopApp.js:591-608]()

### Development Server Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant CLI as evershop dev
    participant Compiler as SWC/TypeScript
    participant Webpack as Webpack Dev
    participant Server as Express Server
    
    Dev->>CLI: npm run dev
    CLI->>Compiler: Compile ./src to ./dist
    Compiler-->>CLI: JavaScript generated
    CLI->>Webpack: Start dev middleware
    CLI->>Server: Start on port 3000
    Server-->>CLI: Server listening
    CLI-->>Dev: Ready for development
    
    Dev->>FS: Edit source file
    FS-->>CLI: File change detected
    CLI->>Compiler: Recompile changed files
    CLI->>Webpack: Hot reload
    Webpack-->>Server: Update bundles
    Server-->>Dev: Browser refreshed
```

The `dev` command provides hot module replacement (HMR) using `webpack-hot-middleware` and `webpack-dev-middleware`, which are dependencies listed in [packages/evershop/package.json:227-228]().

**Sources:** [packages/evershop/package.json:110](), [packages/evershop/package.json:227-228]()

---

## Build and Compilation Commands

Evershop provides multiple compilation strategies for different use cases.

### Compilation Options

| Command | Compiler | Speed | Output | Use Case |
|---------|----------|-------|--------|----------|
| `npm run compile` | `@swc/core` | Fast | JavaScript only | Development, quick iteration |
| `npm run compile:tsc` | `tsc` | Slow | JavaScript + type definitions | Package publishing |
| `npm run build` | Webpack | Slow | Client bundles | Production deployment |
| `npm run build-fast` | Webpack (no minify) | Medium | Client bundles | Testing builds |

The SWC compilation command is defined as:
```bash
swc ./src/ -d dist/ --config-file .swcrc --copy-files --strip-leading-paths
```

The TypeScript compilation command is defined as:
```bash
tsc && copyfiles -u 1 "src/**/*.{graphql,scss,json}" dist
```

**Sources:** [package.json:19-21](), [packages/evershop/package.json:109]()

---

## Administrative Commands

Administrative commands are used for one-time setup and user management tasks.

```mermaid
graph TB
    subgraph "Setup Commands"
        INSTALL["evershop install<br/>Run migrations & setup"]
    end
    
    subgraph "User Management"
        USER_CREATE["evershop user:create<br/>Create admin user"]
        USER_PASS["evershop user:changePassword<br/>Change password"]
    end
    
    subgraph "Theme Management"
        THEME_ACTIVE["evershop theme:active<br/>Activate theme"]
        THEME_TWIZZ["evershop theme:twizz<br/>Twizz theme setup"]
        THEME_CREATE["evershop theme:create<br/>Create new theme"]
    end
    
    subgraph "Database Operations"
        MIGRATIONS["Run Migrations<br/>./modules/*/migration/*.js"]
        SEED["Seed Data<br/>Initial configuration"]
    end
    
    INSTALL --> MIGRATIONS
    INSTALL --> SEED
    USER_CREATE -.-> DB[(PostgreSQL)]
    USER_PASS -.-> DB
```

**Sources:** [package.json:15-18](), [packages/evershop/package.json:114-115]()

---

## Compilation Configuration

The compilation process is configured through `.swcrc` and `tsconfig.json` files.

### SWC Configuration

The `@swc/core` compiler is configured via `.swcrc` file in the package root. Key features:
- Fast compilation using Rust-based tooling
- ES module output (`"type": "module"`)
- Strips TypeScript types
- Preserves decorators for metadata

### TypeScript Configuration

The `tsc` compiler uses standard TypeScript configuration for:
- Type checking
- Declaration file generation (`.d.ts`)
- Source map generation
- ES module interop

The compilation outputs are placed in `./dist` directory while preserving the source directory structure with the `--strip-leading-paths` flag for SWC and `-u 1` flag for copyfiles.

**Sources:** [packages/evershop/package.json:9](), [package.json:19-21]()

---

## Package Manager Support

Evershop CLI commands work with both npm and Yarn package managers.

### Package Manager Detection

The `create-evershop-app` tool detects which package manager is being used:

```javascript
function isUsingYarn() {
  return (process.env.npm_config_user_agent || '').indexOf('yarn') === 0;
}
```

This detection influences:
- Installation command arguments
- Working directory handling
- Offline mode support

The tool also validates npm version compatibility, requiring npm 7+ for workspace features as checked in [packages/create-evershop-app/createEverShopApp.js:352-365]().

**Sources:** [packages/create-evershop-app/createEverShopApp.js:16-18](), [packages/create-evershop-app/createEverShopApp.js:352-365]()

---

## CLI Dependencies

The CLI tools depend on several npm packages for functionality.

### Core CLI Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| `yargs` | ^17.7.2 | Command parsing and routing |
| `cross-spawn` | ^7.0.6 | Cross-platform process spawning |
| `execa` | ^9.6.0 | Process execution utilities |
| `enquirer` | ^2.3.6 | Interactive prompts |
| `boxen` | ^5.1.2 | Terminal box formatting |
| `ora` | ^5.4.1 | Terminal spinners |
| `kleur` | 3.0.3 | Terminal colors |

### create-evershop-app Dependencies

The scaffolding tool has its own set of dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `commander` | ^9.4.1 | Command-line interface framework |
| `chalk` | ^4.1.2 | Terminal styling |
| `semver` | ^7.6.3 | Version comparison |
| `validate-npm-package-name` | ^4.0.0 | Package name validation |
| `fs-extra` | ^10.0.0 | Enhanced file system operations |

**Sources:** [packages/evershop/package.json:168](), [packages/evershop/package.json:175](), [packages/evershop/package.json:189](), [packages/evershop/package.json:174](), [packages/evershop/package.json:163](), [packages/evershop/package.json:195](), [packages/create-evershop-app/package.json:28-34]()

---

## Error Handling and Validation

The CLI tools implement validation and error handling for common issues.

### Project Name Validation

The `create-evershop-app` tool validates project names using `validate-npm-package-name`:
- Checks for npm naming restrictions
- Prevents conflicts with reserved names (`dist`, `react`, `react-dom`, `react-scripts`)
- Ensures compatibility with npm package naming conventions

This validation is performed in [packages/create-evershop-app/createEverShopApp.js:367-413]().

### npm Environment Validation

The tool also validates:
- npm version (requires npm 7+ for workspaces)
- Current working directory access
- Network connectivity (for package installation)

**Sources:** [packages/create-evershop-app/createEverShopApp.js:367-413](), [packages/create-evershop-app/createEverShopApp.js:352-365](), [packages/create-evershop-app/createEverShopApp.js:506-566](), [packages/create-evershop-app/createEverShopApp.js:568-589]()

---

