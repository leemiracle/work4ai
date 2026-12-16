<!-- source: DeepWiki mcp.deepwiki.com · repo Open-Trader/opentrader · page 8 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/images/logo.png](.github/images/logo.png)
- [.github/images/ui.png](.github/images/ui.png)
- [.moon/toolchain.yml](.moon/toolchain.yml)
- [.moon/workspace.yml](.moon/workspace.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [bin/clean.sh](bin/clean.sh)
- [packages/bot-templates/src/server/dynamic-import.d.ts](packages/bot-templates/src/server/dynamic-import.d.ts)
- [packages/tsconfig/esm.json](packages/tsconfig/esm.json)
- [packages/tsconfig/package.json](packages/tsconfig/package.json)

</details>



This guide provides comprehensive information for developers who want to contribute to or extend the OpenTrader cryptocurrency trading bot platform. It covers development environment setup, project structure, build tools, and workflows. For deployment information, see [Deployment and Configuration](#7), and for API integration details, see [API and Server](#5).

## Development Environment Setup

Setting up your development environment is the first step to contributing to OpenTrader. The project uses a modern JavaScript stack with specific version requirements.

### Requirements

OpenTrader has the following requirements for development:

```mermaid
graph TD
    Node["NodeJS v22.12+"] -->|manages| Dependencies["Project Dependencies"]
    PNPM["PNPM v9.15+"] -->|handles| PackageManagement["Package Management"]
    Moon["Moon Build Tool"] -->|orchestrates| BuildProcess["Build Process"]
    Moon -->|manages| Tasks["Tasks & Workflows"]
    Docker["Docker (optional)"] -->|enables| ContainerizedDev["Containerized Development"]
    
    Dependencies --> DevEnvironment["Development Environment"]
    PackageManagement --> DevEnvironment
    BuildProcess --> DevEnvironment
    Tasks --> DevEnvironment
    ContainerizedDev --> DevEnvironment
```

Sources: [CONTRIBUTING.md:1-15](), [.moon/toolchain.yml:1-8]()

### Installation Steps

Follow these steps to set up your development environment:

1. **Clone the repository**:
   ```bash
   git clone git@github.com:Open-Trader/opentrader.git
   ```

2. **Create and configure the environment file**:
   ```bash
   cp .env.example .env
   ```
   Update the `ADMIN_PASSWORD` if you plan to expose the application externally.

3. **Install dependencies**:
   ```bash
   pnpm install
   ```

4. **Run database migrations**:
   ```bash
   moon run prisma:migrate
   ```

5. **Seed the database**:
   ```bash
   moon run prisma:seed
   ```

6. **Build the project**:
   ```bash
   moon run :build
   ```

Sources: [CONTRIBUTING.md:17-67]()

## Project Structure

OpenTrader uses a monorepo structure managed with Moon, allowing for shared code and coordinated builds across multiple packages.

### Monorepo Organization

```mermaid
graph TD
    subgraph "OpenTrader Monorepo"
        Root["Repository Root"] --> App["app/"]
        Root --> Packages["packages/"]
        Root --> Pro["pro/ (private)"]
        Root --> Bin["bin/"]
        Root --> Moon[".moon/"]
        
        App --> BackendApp["Backend Application"]
        
        Packages --> BotTemplates["bot-templates"]
        Packages --> Indicators["indicators"]
        Packages --> Exchanges["exchanges"]
        Packages --> TsConfig["tsconfig"]
        Packages --> OtherPackages["Other Packages..."]
        
        Pro --> FrontendApp["Frontend Application (Private)"]
        
        Bin --> CLIScripts["CLI Scripts"]
        Bin --> UtilityScripts["Utility Scripts"]
        
        Moon --> Configs["Moon Configuration"]
    end
```

Sources: [CONTRIBUTING.md:127-132](), [.moon/workspace.yml:1-31](), [bin/clean.sh:1-32]()

### Key Directories

The repository is organized into several key directories:

| Directory | Description |
|-----------|-------------|
| `app/` | Contains the main application |
| `packages/` | Contains shared packages and libraries |
| `packages/bot-templates/` | Trading strategies implementation |
| `packages/indicators/` | Technical indicators for trading |
| `packages/exchanges/` | Exchange connectors for different platforms |
| `packages/tsconfig/` | Shared TypeScript configurations |
| `pro/` | Private code (UI implementation) |
| `bin/` | CLI and utility scripts |
| `.moon/` | Moon build system configuration |

Sources: [CONTRIBUTING.md:127-132](), [.moon/workspace.yml:10-17]()

## Development Workflow

This section covers the common development workflows when working with OpenTrader.

### Building the Project

To build the entire project:

```bash
moon run :build
```

To clean the build artifacts:

```bash
./bin/clean.sh
```

Sources: [CONTRIBUTING.md:63-67](), [bin/clean.sh:1-32]()

### Running the Application

OpenTrader can be run in multiple ways:

1. **CLI Mode**:
   ```bash
   # Start the daemon
   ./bin/cli.sh up
   
   # Running Grid bot strategy
   ./bin/cli.sh trade grid
   
   # Running RSI strategy
   ./bin/cli.sh trade rsi
   ```

2. **Development Mode** (if you have access to the UI):
   ```bash
   # Run both frontend and backend
   moon run :dev
   
   # Or run them separately
   moon run frontend:dev  # In one terminal
   moon run backend:dev   # In another terminal
   ```

Sources: [CONTRIBUTING.md:69-119]()

### Development Servers

When running in development mode, the following services are available:

| Service | URL | Description |
|---------|-----|-------------|
| Frontend | http://localhost:3000 | UI interface |
| Backend | http://localhost:4000 | API server |
| CLI | http://localhost:8000 | CLI interface |

Sources: [CONTRIBUTING.md:121-125]()

## TypeScript Configuration

OpenTrader uses TypeScript to provide type safety across the codebase. The project includes shared TypeScript configurations in the `packages/tsconfig` package.

```mermaid
graph TD
    subgraph "TypeScript Configuration"
        TsConfig["packages/tsconfig/"] --> ESM["esm.json"]
        TsConfig --> PackageJson["package.json"]
        
        ESM -->|extends| Projects["Project tsconfig files"]
        
        ESM -->|configures| ModuleSystem["Module System (ESM)"]
        ESM -->|configures| CompilerOptions["Compiler Options"]
        ESM -->|enables| ProjectReferences["Project References"]
    end
    
    MoonConfig[".moon/toolchain.yml"] -->|configures| TsRefs["TypeScript Project References"]
    
    TsRefs -->|enables| SyncProjectRefs["Sync Project References"]
    TsRefs -->|enables| SyncProjectRefsToPaths["Sync Project References to Paths"]
```

Sources: [packages/tsconfig/esm.json:1-15](), [packages/tsconfig/package.json:1-19](), [.moon/toolchain.yml:9-11]()

### TypeScript ESM Configuration

The core TypeScript configuration is defined in `packages/tsconfig/esm.json`:

```json
{
  "$schema": "https://json.schemastore.org/tsconfig",
  "display": "TypeScript configuration using ESM",
  "compilerOptions": {
    "lib": ["es2023", "DOM"],
    "module": "NodeNext",
    "target": "es2022",
    "strict": true,
    "esModuleInterop": true,
    "skipLibCheck": true,
    "moduleResolution": "NodeNext",
    "composite": true
  }
}
```

Key aspects of this configuration:

- Uses ECMAScript Modules (ESM) via `module: "NodeNext"`
- Targets ES2022
- Enables strict type checking
- Supports TypeScript project references with `composite: true`

Sources: [packages/tsconfig/esm.json:1-15]()

## Moon Workspace Configuration

OpenTrader uses the Moon build system to manage the monorepo. It provides task running, dependency management, and coordinated builds across packages.

```mermaid
graph TD
    subgraph "Moon Configuration"
        Workspace[".moon/workspace.yml"] --> Projects["Projects Configuration"]
        Workspace --> VCS["Version Control System Config"]
        
        Toolchain[".moon/toolchain.yml"] --> NodeConfig["Node.js Configuration"]
        Toolchain --> PnpmConfig["PNPM Configuration"]
        Toolchain --> TypeScriptConfig["TypeScript Configuration"]
        
        Projects -->|defines| ProjectPaths["Project Paths (app, packages/*)"]
        VCS -->|defines| GitConfig["Git Configuration"]
        
        NodeConfig -->|specifies| NodeVersion["Node.js v22.12"]
        PnpmConfig -->|specifies| PnpmVersion["PNPM v9.15"]
        TypeScriptConfig -->|enables| ProjectRefSync["Project References Sync"]
    end
```

Sources: [.moon/workspace.yml:1-31](), [.moon/toolchain.yml:1-11]()

### Moon Commands

Moon provides a consistent way to run tasks across the monorepo. Common Moon commands include:

| Command | Description |
|---------|-------------|
| `moon run :build` | Build all packages |
| `moon run :dev` | Run the application in development mode |
| `moon run frontend:dev` | Run the frontend in development mode |
| `moon run backend:dev` | Run the backend in development mode |
| `moon run prisma:migrate` | Run database migrations |
| `moon run prisma:seed` | Seed the database |

Sources: [CONTRIBUTING.md:53-67](), [CONTRIBUTING.md:102-118]()

## Dynamic Imports

OpenTrader uses dynamic imports in certain places, particularly for loading trading strategies. This is facilitated by a utility for dynamically importing modules.

```mermaid
graph TD
    subgraph "Dynamic Import System"
        DynamicImport["dynamicImport() Function"] -->|enables| LazyLoading["Lazy Loading"]
        
        LazyLoading -->|loads| Strategies["Trading Strategies"]
        LazyLoading -->|loads| Templates["Bot Templates"]
        
        DynamicImport -->|defined in| DynamicImportFile["bot-templates/src/server/dynamic-import.d.ts"]
    end
```

Sources: [packages/bot-templates/src/server/dynamic-import.d.ts:1]()

## Contributing Guidelines

When contributing to OpenTrader, follow these guidelines:

### Commit Standards

OpenTrader uses Conventional Commits standard for all commit messages:

```
feat: add new feature
fix: bug fix
docs: update documentation
chore: maintenance tasks
refactor: code refactoring without functionality changes
test: add or update tests
```

Adhering to this standard ensures clear, consistent, and meaningful commit messages that make the project history easier to understand.

Sources: [CONTRIBUTING.md:133-137]()

### Development Workflow

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Ensure the code builds (`moon run :build`)
5. Submit a pull request

### Cleaning the Workspace

When you need to clean your workspace completely:

```bash
./bin/clean.sh
```

This script removes directories like `node_modules`, `dist`, `out`, `release`, and Moon cache directories from all packages.

Sources: [bin/clean.sh:1-32]()

## Troubleshooting

If you encounter build issues, try these steps:

1. Clean the project: `./bin/clean.sh`
2. Reinstall dependencies: `pnpm install`
3. Run Moon cache clean: `moon clean`
4. Rebuild: `moon run :build`

Source: [bin/clean.sh:1-32]()

---

