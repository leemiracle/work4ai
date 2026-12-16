<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-MCP-JS · page 8 Development Guide · fetched 2026-12-14 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example.minimax-config.json](example.minimax-config.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [tsconfig.json](tsconfig.json)

</details>



This document provides essential information for developers who want to contribute to or modify the MiniMax MCP JS library. It covers development environment setup, project structure, development workflows, and guidelines for extending the library. For information about using the library in your applications, see [Getting Started](#2) and [Basic Usage Examples](#2.3).

## Development Environment Setup

### Prerequisites

Before you begin development, ensure you have the following tools installed:

- **Node.js**: Version 20.0.0 or higher
- **pnpm**: Version 8.0.0 or higher (preferred package manager)

Sources: [package.json:56-59]()

### Installation for Development

1. Clone the repository:
   ```bash
   git clone https://github.com/MiniMax-AI/MiniMax-MCP-JS.git
   cd MiniMax-MCP-JS
   ```

2. Install dependencies:
   ```bash
   pnpm install
   ```

3. Build the project:
   ```bash
   pnpm build
   ```

Sources: [package.json:10-18]()

### Development Workflow

```mermaid
flowchart TD
    A["Code Editing"] --> B["TypeScript Compilation"]
    B --> C["Testing"]
    C --> D["Formatting/Linting"]
    D --> E["Building"]
    E --> F["Submission"]
    
    subgraph "Commands"
        B -- "pnpm dev (watch mode)" --> A
        C -- "pnpm test" --> B
        D -- "pnpm format" --> C
        E -- "pnpm build" --> D
        F -- "Pull Request" --> E
    end
```

The MiniMax MCP JS project uses the following development commands:

- **Development Mode**: `pnpm dev` - Runs TypeScript compiler in watch mode
- **Formatting**: `pnpm format` - Formats code using Prettier
- **Linting**: `pnpm lint` - Checks code format with Prettier
- **Build**: `pnpm build` - Compiles TypeScript to JavaScript
- **Test**: `pnpm inspector` - Runs the MCP inspector for testing

Sources: [package.json:10-18]()

## Project Structure

The MiniMax MCP JS codebase follows a modular structure organized around the MCP protocol and API services.

```mermaid
graph TD
    Root["Root Directory"] --> Src["src/"]
    Root --> Build["build/"]
    Root --> Config["Configuration Files"]
    
    Src --> Entry["Entry Point (index.ts)"]
    Src --> Servers["Servers/"]
    Src --> APIs["API/"]
    Src --> Config["Config/"]
    Src --> Utils["Utils/"]
    
    Servers --> MCPServer["MCPServer.ts (STDIO)"]
    Servers --> MCPRestServer["MCPRestServer.ts (REST)"]
    Servers --> MCPSSEServer["MCPSSEServer.ts (SSE)"]
    
    APIs --> BaseAPI["MiniMaxAPI.ts"]
    APIs --> TTSAPI["TTSAPI.ts"]
    APIs --> ImageAPI["ImageAPI.ts"]
    APIs --> VideoAPI["VideoAPI.ts"]
    APIs --> VoiceAPI["VoiceAPI.ts"]
    APIs --> VoiceCloneAPI["VoiceCloneAPI.ts"]
    
    Config --> ConfigManager["ConfigManager.ts"]
    
    Utils --> FileUtils["FileUtils.ts"]
    Utils --> MediaService["MediaService.ts"]
```

The key directories and files in the project include:

- **src/**: Source TypeScript files
  - **Entry point**: Main entry point for the application
  - **Servers/**: Server implementations for different transport modes
  - **API/**: API client implementations for different MiniMax services
  - **Config/**: Configuration management
  - **Utils/**: Utility functions and services

- **build/**: Compiled JavaScript output (generated during build)
- **Configuration files**:
  - **package.json**: Project metadata and dependencies
  - **tsconfig.json**: TypeScript compiler configuration
  - **example.minimax-config.json**: Example configuration file

Sources: [package.json:4-6](), [tsconfig.json:1-16]()

### TypeScript Configuration

The project uses TypeScript with the following configuration:

| Setting | Value | Purpose |
|---------|-------|---------|
| target | ES2022 | JavaScript version to compile to |
| module | Node16 | Module system |
| outDir | ./build | Output directory for compiled code |
| rootDir | ./src | Root directory for source files |
| strict | true | Enables strict type checking |
| esModuleInterop | true | Enables CommonJS/ES module interoperability |

Sources: [tsconfig.json:2-13]()

## Development Workflow Details

### Building the Project

The project uses TypeScript for type safety. To build the project:

```bash
pnpm build
```

This command compiles the TypeScript code to JavaScript in the `build` directory and makes the main script executable.

Sources: [package.json:11]()

### Watching for Changes

During development, you can use watch mode to automatically recompile on changes:

```bash
pnpm dev
```

This command runs the TypeScript compiler in watch mode, recompiling whenever files change.

Sources: [package.json:13]()

### Code Formatting

The project uses Prettier for code formatting:

```bash
pnpm format
```

This command formats all TypeScript files according to the project's formatting rules.

Sources: [package.json:14]()

### Testing

The project uses the MCP Inspector for testing:

```bash
pnpm inspector
```

This command runs the MCP Inspector tool to validate the functionality of the built MCP implementation.

Sources: [package.json:18]()

## Extending the Library

The MiniMax MCP JS library is designed to be modular and extensible. Here's how you can extend different aspects of the library:

### Adding New API Capabilities

```mermaid
flowchart TD
    A["Create New API Client Class"] --> B["Extend MiniMaxAPI"]
    B --> C["Implement API Methods"]
    C --> D["Update MediaService"]
    D --> E["Create Tool Implementation"]
    E --> F["Register Tool with MCP"]
    
    subgraph "Code Files"
        A -- "src/api/NewAPI.ts" --> B
        C -- "Handle API requests/responses" --> D
        D -- "src/utils/MediaService.ts" --> E
        E -- "Implement Tool interface" --> F
    end
```

To add a new API capability:

1. Create a new API client class that extends the base `MiniMaxAPI` class
2. Implement the necessary methods for interacting with the MiniMax external API
3. Update the `MediaService` to use your new API client
4. Create a tool implementation that uses your API client
5. Register the tool with the MCP framework

### Configuration System

To extend the configuration system:

1. Update the `ConfigManager` to support new configuration options
2. Add validation for new configuration options
3. Update the example configuration file
4. Document new configuration options

Sources: [example.minimax-config.json:1-11]()

## Debugging and Testing

### Local Testing

For local testing of your changes:

1. Build the project with your changes
2. Run the server in the appropriate mode (stdio, REST, or SSE)
3. Use the MCP Inspector to verify functionality

```bash
pnpm build
pnpm start
# In another terminal
pnpm inspector
```

### Configuration for Development

Create a local configuration file based on the example:

```bash
cp example.minimax-config.json minimax-config.json
```

Then edit the file to include your API key and desired settings.

Sources: [example.minimax-config.json:1-11]()

## Contribution Guidelines

### Pull Request Process

1. Fork the repository and create a feature branch
2. Implement your changes following the project's code style
3. Ensure all tests pass
4. Update documentation as needed
5. Submit a pull request with a clear description of changes

### Code Style Guidelines

- Follow TypeScript best practices
- Use Prettier for code formatting
- Add appropriate comments for complex logic
- Ensure proper error handling
- Maintain backward compatibility when possible

Sources: [package.json:14-15]()

## Architecture Reference

For a deeper understanding of how components interact, refer to these diagrams showing the relationship between code files and system components:

```mermaid
graph TD
    subgraph "MCP Protocol Implementation"
        Entry["startMiniMaxMCP()"] --> ServerSelector["Transport Mode Selection"]
        ServerSelector --> MCPServer["MCPServer Class (STDIO)"]
        ServerSelector --> MCPRestServer["MCPRestServer Class (REST)"]
        ServerSelector --> MCPSSEServer["MCPSSEServer Class (SSE)"]
    end
    
    subgraph "Configuration System"
        Config["ConfigManager Class"] --> MCPServer
        Config --> MCPRestServer
        Config --> MCPSSEServer
    end
    
    subgraph "API Integration"
        MCPServer --> BaseAPI["MiniMaxAPI Class"]
        MCPRestServer --> MediaService["MediaService Class"]
        MCPSSEServer --> BaseAPI
        
        MediaService --> TTSAPI["TTSAPI Class"]
        MediaService --> ImageAPI["ImageAPI Class"]
        MediaService --> VideoAPI["VideoAPI Class"]
        MediaService --> VoiceAPI["VoiceAPI Class"]
        MediaService --> VoiceCloneAPI["VoiceCloneAPI Class"]
        
        TTSAPI --> BaseAPI
        ImageAPI --> BaseAPI
        VideoAPI --> BaseAPI
        VoiceAPI --> BaseAPI
        VoiceCloneAPI --> BaseAPI
    end
```

For more detailed information on the system architecture, see [System Architecture](#3).

---

