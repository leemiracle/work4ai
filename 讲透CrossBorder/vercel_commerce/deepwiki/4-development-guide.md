<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/commerce · page 4 Development Guide · fetched 2026-11-17 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.json](.vscode/launch.json)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This guide provides essential information for developers working with the Next.js Commerce codebase. It covers development environment setup, workflow, key commands, debugging configurations, and best practices for contributing to or customizing the project.

For specific details about TypeScript configuration, see [TypeScript Configuration](#4.1). For information about building and deploying the application, refer to [Build and Deployment](#4.2). For in-depth debugging techniques, check [Debugging and Development](#4.3).

## Development Environment Overview

The Next.js Commerce project is built on modern web technologies, requiring a specific development environment setup for optimal workflow.

```mermaid
flowchart TB
    subgraph "Development Environment"
        Node["Node.js"]
        PNPM["Package Manager (pnpm)"]
        IDE["IDE/Code Editor (VS Code recommended)"]
        Git["Git"]
        
        Node --> PNPM
        PNPM --> DependencyInstall["Install Dependencies"]
        IDE --> Extensions["Extensions (TypeScript, Tailwind, Prettier)"]
        Git --> CodeBase["Clone Repository"]
        
        CodeBase --> DependencyInstall
        DependencyInstall --> DevServer["Development Server"]
    end
    
    subgraph "Development Workflow"
        DevServer --> LocalDevelopment["Local Development"]
        LocalDevelopment --> Testing["Testing"]
        Testing --> BuildProcess["Build Process"]
    end
    
    DevServer -- "pnpm dev" --> Turbopack["Turbopack (Fast Refresh)"]
    Turbopack --> LocalDevelopment
```

**Diagram Title: Development Environment and Workflow**

Sources: [package.json:3-10]()

## Setting Up Your Development Environment

### Prerequisites

- **Node.js**: Latest LTS version recommended
- **pnpm**: Used as the package manager for this project
- **IDE**: VS Code recommended with extensions for TypeScript, Tailwind CSS, and Prettier
- **Git**: For version control

### Initial Setup

1. Clone the repository
2. Install dependencies using pnpm:
   ```bash
   pnpm install
   ```
3. Set up environment variables (see [Environment Configuration](#2.2) for details)
4. Start the development server:
   ```bash
   pnpm dev
   ```

Sources: [package.json:3-10]()

## Development Tools and Configuration

The Next.js Commerce project relies on several key technologies and configuration files that developers should be familiar with.

```mermaid
flowchart TB
    subgraph "Core Technologies"
        NextJS["Next.js v15.3.0-canary.13"]
        React["React v19.0.0"]
        TypeScript["TypeScript v5.8.2"]
        TailwindCSS["Tailwind CSS v4.0.14"]
    end
    
    subgraph "Configuration Files"
        TSConfig["tsconfig.json"]
        PackageJSON["package.json"]
        VSCodeConfig[".vscode/launch.json"]
    end
    
    subgraph "Development Tools"
        Turbopack["Turbopack"]
        Prettier["Prettier"]
    end
    
    NextJS --- React
    NextJS --- TypeScript
    NextJS --- TailwindCSS
    
    TypeScript --> TSConfig
    NextJS --> PackageJSON
    Turbopack --> DevCommand["pnpm dev --turbopack"]
    Prettier --> PrettierCommand["pnpm prettier"]
    
    VSCodeConfig --> DebuggingConfigs["Debugging Configurations"]
```

**Diagram Title: Development Tools and Configuration**

Sources: [package.json:11-33](), [tsconfig.json:1-28](), [.vscode/launch.json:1-28]()

### Key Technologies

| Technology | Version | Purpose |
|------------|---------|---------|
| Next.js | 15.3.0-canary.13 | React framework with server and client components |
| React | 19.0.0 | UI library |
| TypeScript | 5.8.2 | Type-safe JavaScript |
| Tailwind CSS | 4.0.14 | Utility-first CSS framework |
| Turbopack | - | Next.js bundler for fast refresh |
| Prettier | 3.5.3 | Code formatter |

Sources: [package.json:11-33]()

### Configuration Files

- **package.json**: Defines dependencies, scripts, and project metadata
- **tsconfig.json**: TypeScript compiler options and configuration
- **.vscode/launch.json**: VS Code debugging configurations

Sources: [package.json:1-34](), [tsconfig.json:1-28](), [.vscode/launch.json:1-28]()

## Development Workflow

The Next.js Commerce codebase follows a structured development workflow from local development to testing.

### Development Commands

| Command | Description |
|---------|-------------|
| `pnpm dev` | Starts the development server with Turbopack for fast refresh |
| `pnpm build` | Builds the application for production |
| `pnpm start` | Starts the production server (after build) |
| `pnpm prettier` | Formats code with Prettier |
| `pnpm prettier:check` | Checks code formatting without modifying files |
| `pnpm test` | Runs the test suite (currently just formatting checks) |

Sources: [package.json:3-10]()

### TypeScript Configuration

The project uses TypeScript with strict type checking enabled. The configuration in `tsconfig.json` includes settings for:

- ES2015 target with modern DOM and ESNext libraries
- Strict type checking
- Module resolution for Next.js
- Base URL configuration for import paths
- Incremental builds for better performance

For detailed information on TypeScript configuration, see [TypeScript Configuration](#4.1).

Sources: [tsconfig.json:2-25]()

## Debugging

The project includes preconfigured debugging setups for VS Code, facilitating different debugging scenarios.

```mermaid
flowchart LR
    subgraph "VS Code Debugging Configurations"
        ServerSide["Next.js: debug server-side"]
        ClientSide["Next.js: debug client-side"]
        FullStack["Next.js: debug full stack"]
    end
    
    subgraph "Debugging Targets"
        ServerCode["Server Components & Actions"]
        ClientCode["Client Components & Browser Code"]
        BothLayers["Full Application Stack"]
    end
    
    ServerSide --> NodeTerminal["node-terminal"]
    ClientSide --> ChromeDebugger["Chrome debugger"]
    FullStack --> Combined["Combined approach"]
    
    NodeTerminal --> ServerCode
    ChromeDebugger --> ClientCode
    Combined --> BothLayers
    
    ServerSide -- "pnpm dev" --> DevServer["Development Server"]
    ClientSide -- "http://localhost:3000" --> Browser["Browser"]
    FullStack -- "Advanced configuration" --> ServerReadyAction["serverReadyAction pattern"]
```

**Diagram Title: Debugging Configuration Options**

Sources: [.vscode/launch.json:1-28]()

### Available Debugging Configurations

1. **Server-Side Debugging**
   - Type: Node Terminal
   - Command: `pnpm dev`
   - Use for debugging server components, server actions, and API routes

2. **Client-Side Debugging**
   - Type: Chrome
   - URL: http://localhost:3000
   - Use for debugging client components and browser-side code

3. **Full Stack Debugging**
   - Combines server and client debugging
   - Uses `serverReadyAction` to launch Chrome debugger automatically when server is ready

To use these configurations, open the Debug panel in VS Code and select the appropriate configuration from the dropdown menu.

Sources: [.vscode/launch.json:3-27]()

## Performance Considerations

When developing with Next.js Commerce, be mindful of these performance considerations:

1. **Turbopack Usage**: The development server uses Turbopack for faster refresh times compared to webpack. It's enabled by default with `pnpm dev`.

2. **Server Components**: Leverage React Server Components for data fetching operations to reduce client-side JavaScript.

3. **TypeScript Strict Mode**: The project uses strict TypeScript settings which help catch errors early but may require more precise typing.

4. **Code Formatting**: Run `pnpm prettier` before committing changes to ensure consistent code style.

Sources: [package.json:4](), [tsconfig.json:8]()

## Next Steps

The Next.js Commerce codebase is designed to be extensible and customizable. To continue your development journey:

1. Explore the TypeScript configuration details in [TypeScript Configuration](#4.1)
2. Learn about building and deploying in [Build and Deployment](#4.2)
3. Discover advanced debugging techniques in [Debugging and Development](#4.3)
4. Understand the commerce integration in [Commerce Integration](#2)

For component-level development, see [Core Components](#3) for details on the key React components that make up the application.

Sources: [package.json:1-34](), [tsconfig.json:1-28](), [.vscode/launch.json:1-28]()

---

