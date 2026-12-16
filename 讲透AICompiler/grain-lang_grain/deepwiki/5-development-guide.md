<!-- source: DeepWiki mcp.deepwiki.com · repo grain-lang/grain · page 5 Development Guide · fetched 2026-11-17 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [cli/CHANGELOG.md](cli/CHANGELOG.md)
- [cli/package.json](cli/package.json)
- [compiler/CHANGELOG.md](compiler/CHANGELOG.md)
- [compiler/dune-project](compiler/dune-project)
- [compiler/esy.json](compiler/esy.json)
- [compiler/package.json](compiler/package.json)
- [docs/contributor/README.md](docs/contributor/README.md)
- [docs/contributor/data_representations.md](docs/contributor/data_representations.md)
- [grain_shorthand_color.png](grain_shorthand_color.png)
- [package.json](package.json)
- [stdlib/CHANGELOG.md](stdlib/CHANGELOG.md)
- [stdlib/package.json](stdlib/package.json)

</details>



This guide provides an overview of the development process for the Grain programming language, helping you understand how to set up your development environment, build Grain from source, and contribute to the project. For more specific information on building from source code, see [Building from Source](#5.1).

## Project Overview

Grain is a new programming language that compiles to WebAssembly via Binaryen. It is organized as a monorepo containing multiple components:

```mermaid
flowchart TD
    subgraph "Grain Monorepo"
        CLI["CLI Package (@grain/cli)"]
        Compiler["Compiler (@grain/compiler)"]
        Stdlib["Standard Library (@grain/stdlib)"]
    end
    
    CLI --> Compiler
    CLI --> Stdlib
    Compiler --> Stdlib
```

The monorepo consists of three main packages:
- **CLI Package**: The command-line interface for Grain
- **Compiler Package**: The core Grain compiler
- **Standard Library**: Grain's standard library modules

Sources: [package.json:5-10](), [README.md:20-25]()

## Setting Up the Development Environment

### Prerequisites

To develop Grain, you'll need:

- **Node.js**: Version 18.15 or newer
- **npm**: For package management
- **esy**: For OCaml dependency management (when working on the compiler)

Sources: [package.json:11-13](), [compiler/package.json:8-10](), [CONTRIBUTING.md:23-25]()

### Repository Structure

```mermaid
flowchart TD
    subgraph "Repository"
        CLI["cli/"]
        Compiler["compiler/"]
        Stdlib["stdlib/"]
        Docs["docs/"]
    end
    
    CLI --> |"uses"| Stdlib
    Compiler --> |"builds"| Stdlib
    Docs --> |"documents"| CLI
    Docs --> |"documents"| Compiler
    Docs --> |"documents"| Stdlib
```

Sources: [package.json:5-10](), [README.md:20-25]()

## Building From Source

### Initial Setup

Clone the Grain repository and install dependencies:

```
git clone https://github.com/grain-lang/grain.git
cd grain
npm install
```

This will set up all workspace packages and prepare them for development.

### Building the Compiler

The compiler is built using esy, which manages OCaml dependencies:

```
npm run compiler build
```

This executes the build script defined in the compiler package, which runs esy to build the compiler.

Sources: [compiler/package.json:12-20](), [README.md:28-33]()

### Building the CLI

After building the compiler, you can link the CLI to make the `grain` command available:

```
npm run cli link
```

This makes the `grain` command available globally on your system.

Sources: [README.md:35-39](), [cli/package.json:9-14]()

## Development Workflow

The typical development workflow in Grain involves:

```mermaid
flowchart LR
    subgraph "Development Cycle"
        direction LR
        Make["Make Code Changes"] --> Build["Build the Project"]
        Build --> Test["Run Tests"]
        Test --> Debug["Debug Issues"]
        Debug --> Make
    end
```

### Compiler Development

When working on the compiler:

1. Make changes to the OCaml code in the `compiler/` directory
2. Build the compiler: `npm run compiler build`
3. Run tests: `npm run compiler test`

Sources: [CONTRIBUTING.md:27-33](), [compiler/package.json:24-27]()

### Standard Library Development

When working on the standard library:

1. Make changes to the `.gr` files in the `stdlib/` directory
2. Test by creating small Grain programs that import your library
3. Run specific stdlib tests: `grain compiler/test/stdlib/your_module.test.gr`

Sources: [CONTRIBUTING.md:37-51](), [stdlib/package.json:29-32]()

## Project Structure In Detail

The Grain project is structured as follows:

```mermaid
flowchart TD
    subgraph "Grain Project"
        CLI["CLI (grain.js)"]
        Grainc["Compiler (grainc)"]
        Graindoc["Documentation Generator (graindoc)"]
        Grainformat["Formatter (grainformat)"]
        Grainlsp["LSP Server (grainlsp)"]
        Stdlib["Standard Library (.gr files)"]
    end
    
    CLI --> Grainc
    CLI --> Graindoc
    CLI --> Grainformat
    CLI --> Grainlsp
    Grainc --> Stdlib
```

Sources: [compiler/esy.json:9-22](), [compiler/dune-project:17-71]()

### Compiler Components

The compiler consists of several OCaml modules:

```mermaid
flowchart TD
    subgraph "Compiler Pipeline"
        Parser["Parsing (grain_parsing)"]
        Typed["Type Checking (grain_typed)"]
        Middle["Middle End (grain_middle_end)"]
        Codegen["Code Generation (grain_codegen)"]
        Linking["Linking (grain_linking)"]
    end
    
    Parser --> Typed
    Typed --> Middle
    Middle --> Codegen
    Codegen --> Linking
```

Sources: [compiler/dune-project:46-67]()

### Package Versions and Dependencies

The Grain project follows a synchronized versioning strategy across all components. The current version can be found in the package.json files.

| Package | Current Version |
|---------|----------------|
| Grain (root) | 0.6.6 |
| @grain/cli | 0.6.6 |
| @grain/compiler | 0.6.6 |
| @grain/stdlib | 0.6.6 |

Sources: [package.json:4](), [cli/package.json:3](), [compiler/package.json:4](), [stdlib/package.json:3]()

## Contributing to Grain

### Getting Started with Contributions

1. Join the [Discord server](https://discord.com/invite/grain-lang) to connect with the community
2. Find an issue or feature to work on
3. Follow the development workflow for the relevant component
4. Submit a pull request with your changes

Sources: [CONTRIBUTING.md:3-11](), [README.md:25-31]()

### Common Development Commands

Here's a table of useful commands for development:

| Command | Description |
|---------|-------------|
| `npm run compiler build` | Build the compiler |
| `npm run compiler test` | Run compiler tests |
| `npm run stdlib clean` | Clean stdlib output files |
| `npm run cli link` | Link the CLI globally |
| `npm run compiler clean` | Reset compiler build |

Sources: [package.json:14-21](), [compiler/package.json:15-27](), [cli/package.json:9-14](), [stdlib/package.json:29-32]()

## Testing

Testing is an essential part of Grain development. The test suite includes:

- Compiler unit tests
- Standard library tests
- Integration tests

To run the test suite, use:

```
npm test
```

This will execute the full test suite for the entire project.

For more details on testing, see [Testing Framework](#5.3).

Sources: [package.json:16](), [compiler/package.json:24-27]()

## Configuration Options

Grain has various configuration options for development:

- Compiler flags for specific behavior
- Memory settings
- WASI options

For more details on configuration options, see [Configuration Options](#5.4).

Sources: [compiler/esy.json:8-21]()

## Continuous Integration

Grain uses GitHub Actions for CI/CD. The pipeline includes:

- Building on multiple platforms
- Running tests
- Release automation

For more information on CI/CD setup, see [Continuous Integration](#5.2).

Sources: [README.md:7-16]()

## Additional Resources

- **Contributor Documentation**: Find more technical information in the [docs/contributor](https://github.com/grain-lang/grain/tree/main/docs/contributor) directory
- **Data Representations**: Learn about in-memory data layout in Grain by reading the data representations guide
- **Discord Community**: Join the [Discord server](https://discord.com/invite/grain-lang) for real-time help and discussions

Sources: [CONTRIBUTING.md:17-20](), [docs/contributor/README.md:1-7]()

---

