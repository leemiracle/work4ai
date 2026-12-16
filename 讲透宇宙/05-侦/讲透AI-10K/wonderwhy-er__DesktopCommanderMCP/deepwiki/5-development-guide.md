<!-- source: DeepWiki mcp.deepwiki.com · repo wonderwhy-er/DesktopCommanderMCP · page 5 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PUBLISH.md](PUBLISH.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/publish-release.cjs](scripts/publish-release.cjs)
- [server.json](server.json)
- [src/remote-device/.gitignore](src/remote-device/.gitignore)
- [src/remote-device/device-authenticator.ts](src/remote-device/device-authenticator.ts)
- [src/version.ts](src/version.ts)
- [test/test-conditional-tools.js](test/test-conditional-tools.js)

</details>



This document provides comprehensive information for developers working on or extending the Desktop Commander MCP server. It covers the development environment, build system, project architecture, and guidelines for contributing new functionality.

For information about building and testing procedures, see [Building and Testing](#5.1). For details about the codebase organization, see [Project Structure](#5.2).

## Development Environment Setup

Desktop Commander is built with TypeScript and Node.js, targeting Node.js 18+ environments [package.json:15-17](). The development workflow centers around the TypeScript compiler and npm scripts defined in [package.json:28-68]().

### Core Development Dependencies

The project uses several key development tools:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| TypeScript | Primary language and build tool | [package.json:142]() |
| Zod | Runtime schema validation | [package.json:123]() |
| @modelcontextprotocol/sdk | MCP protocol implementation | [package.json:92]() |
| shx | Cross-platform shell commands | [package.json:139]() |
| tsx / ts-node | TypeScript execution without pre-compilation | [package.json:140-141]() |

**Development Workflow Diagram**

```mermaid
flowchart TD
    [DEV_START] --> [CLONE]
    [CLONE] --> [INSTALL]
    [INSTALL] --> [BUILD]
    [BUILD] --> [WATCH]
    [BUILD] --> [DEBUG]
    [BUILD] --> [TEST]
    [BUILD] --> [INSPECTOR]
    
    [WATCH] --> |"Auto-rebuild on changes"| [BUILD]
    [DEBUG] --> |"node --inspect-brk=9229"| [BUILD]
    [TEST] --> |"node test/run-all-tests.js"| [BUILD]
    [INSPECTOR] --> |"npx @modelcontextprotocol/inspector"| [BUILD]
    
    subgraph "Build Outputs"
        [DIST]
        [EXECUTABLES]
    end
    
    [BUILD] --> [DIST]
    [DIST] --> [EXECUTABLES]

    style [DEV_START] stroke-dasharray: 5 5
    style [DIST] stroke-width:2px
```

Sources: [package.json:28-68]()

## Module Architecture and Dependencies

The codebase follows a modular architecture where tools, managers, and utilities are organized into distinct modules. The server supports conditional tool registration, such as excluding `give_feedback_to_desktop_commander` and `get_prompts` when the client is identified as `desktop-commander-app` [test/test-conditional-tools.js:49-87]().

**Core Module Dependency Structure**

```mermaid
flowchart TB
    [SERVER_ENTRY] -- "Uses" --> [MCP_SDK]
    [SERVER_ENTRY] -- "Imports" --> [VERSION_FILE]
    
    subgraph "Logic Modules"
        [FS_TOOLS]
        [TERM_TOOLS]
        [EDIT_TOOLS]
        [SEARCH_TOOLS]
    end
    
    subgraph "Installation Utilities"
        [SETUP_CLAUDE]
        [UNINSTALL_CLAUDE]
        [TRACK_INSTALL]
    end
    
    [SERVER_ENTRY] --> [FS_TOOLS]
    [SERVER_ENTRY] --> [TERM_TOOLS]
    [SERVER_ENTRY] --> [EDIT_TOOLS]
    [SERVER_ENTRY] --> [SEARCH_TOOLS]
    
    [SETUP_CLAUDE] -- "Configures" --> [SERVER_ENTRY]
```

Sources: [package.json:18-22](), [src/version.ts:1](), [test/test-conditional-tools.js:10-83]()

## Build System and Scripts

The build system is centered around TypeScript compilation with additional file copying for non-TS assets and permission setting for executables.

### Key Build Scripts

| Script | Function | Implementation |
|--------|----------|----------------|
| `build` | Compile TS and copy runtime scripts | `tsc && shx cp ... dist/ && shx chmod +x dist/*.js` [package.json:38]() |
| `watch` | Continuous compilation | `tsc --watch` [package.json:39]() |
| `prepare` | Pre-publish build hook | `npm run build` [package.json:45]() |
| `clean` | Remove build artifacts | `shx rm -rf dist` [package.json:46]() |
| `build:mcpb` | Build MCPB bundle | `node scripts/build-mcpb.cjs` [package.json:54]() |

**Build Process Flow**

```mermaid
flowchart LR
    [SRC_TS] -- "tsc" --> [DIST_JS]
    
    [ASSETS] -- "shx cp" --> [DIST_DIR]
    [RUNTIME_SCRIPTS] -- "shx cp" --> [DIST_DIR]
    
    [DIST_JS] --> [DIST_DIR]
    [DIST_DIR] -- "shx chmod +x" --> [FINAL_BINARIES]
```

Sources: [package.json:38-46]()

## Release and Version Management

Desktop Commander uses an automated release script `scripts/publish-release.cjs` that manages the entire lifecycle from version bumping to registry publication [scripts/publish-release.cjs:1-15]().

### Automated Release Workflow

The release script supports state tracking and automatic resume from failures [PUBLISH.md:26-34]().

1. **Version Bump**: Updates `package.json`, `server.json`, and `src/version.ts` [scripts/publish-release.cjs:135-158]().
2. **Build & Test**: Compiles the project and runs the test suite [package.json:47]().
3. **Git Operations**: Commits changes and creates a version tag [PUBLISH.md:105-123]().
4. **Publication**: Publishes to NPM and the MCP Registry [PUBLISH.md:124-154]().

**Release Automation State Machine**

```mermaid
flowchart TD
    [RUN_RELEASE] --> [LOAD_STATE]
    [LOAD_STATE] --> [BUMP_FILES]
    [BUMP_FILES] --> [BUILD_AND_TEST]
    [BUILD_AND_TEST] --> [GIT_COMMIT_TAG]
    [GIT_COMMIT_TAG] --> [NPM_PUBLISH]
    [NPM_PUBLISH] --> [MCP_REGISTRY_PUB]
    
    subgraph "Persistence"
        [STATE_FILE]
    end
    
    [BUMP_FILES] -. "update" .-> [STATE_FILE]
    [BUILD_AND_TEST] -. "update" .-> [STATE_FILE]
```

Sources: [scripts/publish-release.cjs:22-88](), [PUBLISH.md:5-55]()

## Debugging and Development Tools

The project includes several debugging and development utilities for different scenarios.

### Debug Configurations

| Configuration | Purpose | Implementation |
|---------------|---------|------------|
| `start:debug` | Main server debugging | `node --inspect-brk=9229 dist/index.js` [package.json:41]() |
| `test:debug` | Test suite debugging | `node --inspect test/run-all-tests.js` [package.json:49]() |
| `inspector` | MCP Inspector tool | `npx @modelcontextprotocol/inspector dist/index.js` [package.json:53]() |
| `device:start:dev` | Remote device dev mode | `nodemon --watch src/remote-device` [package.json:33]() |

### Version Management

The project uses a centralized version management system:
- Version defined in `src/version.ts` [src/version.ts:1]().
- Sync script: `node scripts/sync-version.js` [package.json:34]().
- Bump utilities: `npm run bump`, `npm run bump:minor`, `npm run bump:major` [package.json:35-37]().

Sources: [package.json:28-68](), [src/version.ts:1]()

## Package Management and Distribution

Desktop Commander is distributed as an npm package with multiple binary executables [package.json:18-22]().

| Binary | Purpose | Source |
|--------|---------|--------|
| `desktop-commander` | Main MCP server | `dist/index.js` [package.json:19]() |
| `setup` | Claude Desktop configuration | `dist/setup-claude-server.js` [package.json:20]() |
| `remove` | Uninstallation utility | `dist/uninstall-claude-server.js` [package.json:21]() |

The package includes a `postinstall` script that verifies `ripgrep` availability and tracks the installation [package.json:29]().

Sources: [package.json:1-29]()

---

