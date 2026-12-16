<!-- source: DeepWiki mcp.deepwiki.com · repo compiler-explorer/compiler-explorer · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/browserslist.yml](.github/workflows/browserslist.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/deploy-win.yml](.github/workflows/deploy-win.yml)
- [.github/workflows/label.yml](.github/workflows/label.yml)
- [.github/workflows/test-and-deploy.yml](.github/workflows/test-and-deploy.yml)
- [.github/workflows/test-frontend.yml](.github/workflows/test-frontend.yml)
- [.github/workflows/test-win.yml](.github/workflows/test-win.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/EWARM.md](docs/EWARM.md)
- [docs/README.md](docs/README.md)
- [docs/Roadmap.md](docs/Roadmap.md)
- [docs/internal/Preupdate-Checklist.md](docs/internal/Preupdate-Checklist.md)
- [etc/scripts/find-node](etc/scripts/find-node)
- [views/index.pug](views/index.pug)

</details>



Compiler Explorer is an interactive web-based tool that allows users to explore how source code in various programming languages translates to assembly code or other intermediate representations. This document provides a high-level overview of the system architecture, key components, and core functionality of Compiler Explorer.

## Purpose and Scope

Compiler Explorer was created to help programmers understand the output of compilers, with a focus on performance and optimization. It allows developers to see exactly how different languages, compilers, options, and coding patterns affect the generated assembly code in real-time. 

This overview document introduces the basic concepts and architecture of Compiler Explorer. For more specific details about the system architecture, see [System Architecture](#1.1), or for setup instructions, see [Getting Started](#1.2).

## History and Origin

Compiler Explorer was started in 2012 by Matt Godbolt as a simple tool to show how C++ constructs translate to assembly code. It began as a `tmux` session with `vi` running in one pane and `watch gcc -S foo.cc -o -` running in another.

From these humble beginnings, Compiler Explorer has grown into a public website serving over 3,000,000 compilations per week. The system now supports more than 30 programming languages and hundreds of compiler variations, making it a valuable resource for developers, educators, and students.

Sources: [README.md:35-40]()

## System Architecture Overview

Compiler Explorer follows a client-server architecture where a browser-based client communicates with an Express web server. The server handles user requests for code compilation and coordinates the necessary backend operations.

```mermaid
flowchart TD
    Client["Browser Client"] <--> WebServer["Express Web Server (app.ts)"]
    WebServer --> CompilationSystem["Compilation System"]
    WebServer --> ConfigSystem["Configuration System"]
    WebServer --> UISystem["UI System"]
    WebServer --> APIHandlers["API Handlers"]
    
    CompilationSystem --> BaseCompiler["BaseCompiler"]
    BaseCompiler --> LanguageCompilers["Language Specific Compilers"]
    CompilationSystem --> CompilationCache["Compilation Cache"]
    
    ConfigSystem --> PropertyFiles["Property Files (*.properties)"]
    
    UISystem --> GoldenLayout["Golden Layout"]
    UISystem --> MonacoEditor["Monaco Editor"]
    UISystem --> Panes["Specialized Panes"]
    
    LanguageCompilers --> Cpp["C++Compiler"]
    LanguageCompilers --> Rust["RustCompiler"]
    LanguageCompilers --> Others["Other Languages..."]
```

**High-Level System Overview**

The diagram above illustrates the primary components of Compiler Explorer:

1. **Browser Client** - The frontend interface where users write and submit code
2. **Express Web Server** - Handles HTTP requests and orchestrates the compilation process
3. **Compilation System** - Processes the source code through various compilers
4. **Configuration System** - Manages compiler definitions, options, and system settings
5. **UI System** - Provides the interactive editor interface and result visualization
6. **API Handlers** - Exposes RESTful endpoints for programmatic integration

Sources: [README.md:24-32](), [CONTRIBUTING.md:46-63]()

## Key Components

### Frontend UI Components

The user interface is built using [GoldenLayout](https://www.golden-layout.com/), which enables a flexible, configurable layout. The primary UI components include:

```mermaid
graph TD
    subgraph "Frontend Components"
        main["Main Application"] --> Hub["Event Hub"]
        Hub --> GoldenLayout["Golden Layout"]
        
        GoldenLayout --> Components["UI Components"]
        Components --> EditorPane["Editor Pane (Monaco Editor)"]
        Components --> CompilerPane["Compiler Pane"]
        Components --> SpecializedPanes["Specialized Panes"]
        
        SpecializedPanes --> AsmView["Assembly View"]
        SpecializedPanes --> CFGView["Control Flow Graph"]
        SpecializedPanes --> IRView["IR View"]
        SpecializedPanes --> OptView["Optimization View"]
        
        Settings["Settings Manager"] --> Theme["Theming System"]
        Settings --> GoldenLayout
    end
```

The UI is message-driven - components communicate by sending messages through the Event Hub rather than holding direct references to each other. This architecture supports features like pop-out windows and maintains clean separation of concerns.

Sources: [views/index.pug:1-113](), [README.md:26-27](), [CONTRIBUTING.md:57-63]()

### Compilation Pipeline

When a user submits code for compilation, it goes through the following process:

```mermaid
flowchart LR
    EditorPane["Editor Pane"] -->|"Source Code"| CompilerService["Compiler Service"]
    CompilerService -->|"API Request"| CompileHandler["Compile Handler"]
    CompileHandler -->|"Find Compiler"| BaseCompiler["BaseCompiler"]
    BaseCompiler -->|"Process"| CompilerInstance["Language-Specific Compiler"]
    CompilerInstance -->|"Execute"| CompilationEnvironment["Compilation Environment"]
    CompilationEnvironment -->|"Output"| OutputParser["Output Parser"]
    OutputParser -->|"Format"| CompilerPane["Compiler Pane"]
    OutputParser -->|"Visualize"| SpecializedPanes["Specialized Views"]
```

The BaseCompiler class is the core of the compilation system, with language-specific compilers inheriting from it to handle the unique aspects of each programming language.

Sources: [CONTRIBUTING.md:52-56]()

### Configuration System

Compiler Explorer is highly configurable through a system of property files:

```mermaid
graph TD
    subgraph "Configuration System"
        ConfigFiles["Configuration Files"] --> SystemConfig["System Config<br>(compiler-explorer.properties)"]
        ConfigFiles --> LanguageConfig["Language Configs<br>(c++.defaults.properties, etc.)"]
        ConfigFiles --> LocalConfig["Local Configs<br>(*.local.properties)"]
        ConfigFiles --> EnvironmentConfig["Environment Configs<br>(*.amazon.properties)"]
        
        LanguageConfig --> CompilerDefs["Compiler Definitions"]
        LanguageConfig --> CompilerOptions["Compiler Options"]
        LanguageConfig --> LibraryDefs["Library Definitions"]
        
        SystemConfig --> CacheSettings["Cache Settings"]
        SystemConfig --> SecuritySettings["Security Settings"]
    end
```

Local configuration files (with `.local.properties` suffix) override the default settings, allowing for customized setups without interfering with version-controlled files.

Sources: [README.md:95-99]()

## Supported Languages and Features

Compiler Explorer supports over 30 programming languages, including C, C++, Rust, Go, D, Haskell, Swift, Pascal, Python, and Java. For each language, multiple compiler versions are available.

The system provides various visualization tools:

1. **Assembly output** - The primary view showing compiled assembly code
2. **Control Flow Graphs** - Visual representation of program flow
3. **AST/IR Views** - Intermediate representations of code
4. **Optimization Views** - Showing compiler optimizations
5. **Diff Views** - For comparing outputs between compilers or options

Users can share code snippets via short links, full links, or embedded iframes.

Sources: [README.md:8-11](), [views/index.pug:74-92]()

## Deployment and Operations

Compiler Explorer is deployed as a distributed system in AWS, with multiple environments:

```mermaid
flowchart TD
    Developer["Developer"] -->|"git push"| GitHub["GitHub Repository"]
    GitHub -->|"trigger CI"| GithubActions["GitHub Actions"]
    
    GithubActions -->|"run tests"| Tests["Run Tests"]
    GithubActions -->|"build"| Build["Build Distribution"]
    
    Build -->|"success"| Deploy["Deploy to S3/CloudFront"]
    Deploy --> CDN["CloudFront CDN"]
    Deploy --> SentryRelease["Create Sentry Release"]
    
    CDN --> ProductionEnv["Production Environment<br>(godbolt.org)"]
    CDN --> BetaEnv["Beta Environment<br>(/beta endpoint)"]
```

The CI/CD pipeline runs tests, builds distribution packages, and deploys to the appropriate environment based on the branch. The system uses S3 for storage and CloudFront for content delivery.

Sources: [.github/workflows/test-and-deploy.yml:1-144](), [.github/workflows/test-win.yml:1-35]()

## Running Locally

Compiler Explorer can be run locally for development or personal use. The basic setup requires:

1. Node.js 22+ (minimum version 20)
2. Clone of the repository
3. Running `make` to install dependencies and start the server

The development mode can be activated with `make dev`, which enables automatic reloading on file changes for faster iteration.

```
make                  # Basic startup
make dev              # Development mode with auto-reload
make EXTRA_ARGS='--language c++'  # Run with only C++ support
```

Sources: [README.md:72-90](), [etc/scripts/find-node:1-47]()

## API Support

Compiler Explorer provides a RESTful API that allows programmatic access to its compilation capabilities. The API supports compiling code and listing available compilers.

See the [API System](#5) page for detailed documentation on available endpoints and usage examples.

Sources: [README.md:123-126]()

## Project Governance

Compiler Explorer is an open-source project maintained by a community of contributors. It follows a [Code of Conduct](https://github.com/compiler-explorer/compiler-explorer/blob/main/CODE_OF_CONDUCT.md) to ensure an open and welcoming environment.

The project is financially supported through Patreon, GitHub sponsors, PayPal donations, and corporate sponsorships. The funding helps cover the cost of running the servers and supports ongoing development.

Sources: [README.md:33-34](), [README.md:42-45]()

## Official Domains

Compiler Explorer is officially available at the following domains:

- https://godbolt.org/
- https://godbo.lt/
- https://compiler-explorer.com/

Language-specific subdomains (e.g., https://rust.compiler-explorer.com/) will load with that language pre-selected.

Sources: [README.md:142-151]()

---

