<!-- source: DeepWiki mcp.deepwiki.com · repo ananthakumaran/paisa · page 4 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [flake.lock](flake.lock)
- [flake/default.nix](flake/default.nix)
- [flake/node-env.nix](flake/node-env.nix)
- [flake/node-package.nix](flake/node-package.nix)
- [flake/override.nix](flake/override.nix)
- [shell.nix](shell.nix)
- [src/happydom.ts](src/happydom.ts)

</details>



## Purpose and Scope

This guide provides comprehensive instructions for developers who want to contribute to the Paisa personal finance manager. It covers setting up a development environment, building from source, testing, and the release process. For information about deploying Paisa in various environments, see the [Deployment Guide](#5).

## Development Environment Setup

Paisa is a full-stack application with a Go backend and a Svelte/TypeScript frontend. The project supports development through two primary methods: using Nix (recommended) or manual setup.

### Using Nix (Recommended)

Nix provides a consistent development environment across platforms.

```mermaid
flowchart TD
    A["Install Nix"] --> B["Clone Repository"]
    B --> C["nix develop"]
    C --> D["Development Shell"]
    D --> E1["make develop"]
    D --> E2["make test"]
    D --> E3["make install"]
```

1. Install [Nix](https://nixos.org/download.html)
2. Clone the repository: `git clone https://github.com/ananthakumaran/paisa`
3. Enter the development shell: `nix develop`

The development shell, defined in `shell.nix`, provides all required dependencies:
- **Go**: 1.24 [shell.nix:5]()
- **Node.js**: 22 [shell.nix:9]()
- **JavaScript Runtime**: Bun [shell.nix:11]()
- **Databases**: SQLite [shell.nix:8]()
- **Accounting Tools**: Ledger and HLedger [shell.nix:19-20]()
- **Documentation**: MkDocs with Material theme [shell.nix:15]()

Sources: [shell.nix:1-29](), [flake.lock:1-75]()

### Manual Setup

If you prefer not to use Nix:

1. Install Go 1.24 or later
2. Install Node.js 22.x
3. Install SQLite
4. Install Ledger or HLedger
5. Install dependencies:
   ```bash
   npm install
   go mod download
   ```

## Build System

Paisa uses a `Makefile` to orchestrate the build process between the Go backend and Svelte frontend. For details, see [Build System](#4.1).

```mermaid
flowchart TD
    subgraph "Frontend"
        F1["TypeScript/Svelte Source"]
        F2["npm run build"]
        F3["Static Assets"]
    end
    
    subgraph "Backend"
        B1["Go Source"]
        B2["go build"]
        B3["paisa Binary"]
    end
    
    subgraph "Desktop App"
        D1["Wails"]
        D2["wails build"]
        D3["Desktop Binary"]
    end
    
    F1 --> F2
    F2 --> F3
    B1 --> B2
    B2 --> B3
    F3 --> B2
    B3 --> D1
    D1 --> D2
    D2 --> D3
```

### Core Build Commands

- **Full Install**: `make install` builds the JS assets, the Go binary, and installs it to the Go path [Makefile:61-64]().
- **JS Build**: `make jsbuild` runs `npm run build` to compile Svelte components [Makefile:45-46]().
- **Windows Cross-Compilation**: The project supports building for Windows using MinGW [Makefile:51-52]().

Sources: [Makefile:45-64]()

## Development Workflow

### Running in Development Mode

The most efficient way to develop locally is using `make develop` [Makefile:4-5](). This command uses `concurrently` to run:
1. `make serve`: A backend watcher using `nodemon` that restarts the Go server on file changes [Makefile:7-8]().
2. `npm run dev`: The Svelte development server with hot module replacement.

For debugging with deterministic data, `make debug` starts the server with a fixed "now" date of `2022-02-07` [Makefile:10-14]().

### Development Components

```mermaid
graph TD
    subgraph "Development Environment"
        GO["go run . serve (port 3000)"]
        JS["npm run dev (port 8080)"]
        DEV["Developer"]
    end
    
    DEV -->|"Code Changes"| GO
    DEV -->|"Code Changes"| JS
    JS -->|"API Requests"| GO
    DEV -->|"http://localhost:8080"| JS
```

Sources: [Makefile:4-15]()

## Testing

Paisa uses a multi-layered testing approach. For details, see [Testing](#4.3).

### Running Tests

To run the full suite:
```bash
make test
```
This command executes `jsbuild`, followed by `jstest`, and finally `go test ./...` [Makefile:48-49]().

### Frontend Testing
JavaScript tests are executed using `bun test` [Makefile:40-41](). A custom `happydom.ts` is used to provide a DOM environment for Svelte component testing [src/happydom.ts:1-4]().

### Test Fixtures
Paisa relies on transaction fixtures. The command `make fixture/main.transactions.json` automates the generation of test data by initializing a temporary ledger, running a local server, and capturing the API output [Makefile:66-72]().

Sources: [Makefile:36-49](), [Makefile:66-72](), [src/happydom.ts:1-4]()

## Release Process

The release process involves building binaries for multiple platforms and publishing Docker images. For details, see [Release Process](#4.2).

### Deployment and Distribution
- **Demo Deployment**: The `make deploy` command builds a demo Docker image and deploys it to Fly.io [Makefile:55-59]().
- **Nix Packages**: Frontend dependencies are managed via `node2nix`, which generates `flake/node-package.nix` and `flake/node-env.nix` to ensure reproducible builds within the Nix ecosystem [Makefile:78-84]().

Sources: [Makefile:55-59](), [flake/node-package.nix:1-15](), [flake/node-env.nix:1-25]()

## Documentation

The documentation system uses MkDocs. For details, see [Documentation System](#6).

- **Local Preview**: `make docs` serves the documentation at `0.0.0.0:8000` [Makefile:19-20]().
- **Production Build**: `make publish` uses a Nix environment to build the final static documentation site [Makefile:25-26]().

Sources: [Makefile:19-26]()

---

