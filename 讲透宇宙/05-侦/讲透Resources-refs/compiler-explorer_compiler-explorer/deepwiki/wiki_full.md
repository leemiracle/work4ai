# Page: Overview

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

# Page: System Architecture

# System Architecture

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
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/EWARM.md](docs/EWARM.md)
- [docs/README.md](docs/README.md)
- [docs/Roadmap.md](docs/Roadmap.md)
- [docs/internal/Preupdate-Checklist.md](docs/internal/Preupdate-Checklist.md)
- [etc/scripts/find-node](etc/scripts/find-node)
- [lib/base-compiler.ts](lib/base-compiler.ts)
- [lib/compilers/argument-parsers.ts](lib/compilers/argument-parsers.ts)
- [lib/compilers/cerberus.ts](lib/compilers/cerberus.ts)
- [lib/compilers/fake-for-test.ts](lib/compilers/fake-for-test.ts)
- [lib/compilers/flang.ts](lib/compilers/flang.ts)
- [lib/compilers/v.ts](lib/compilers/v.ts)
- [lib/handlers/compile.ts](lib/handlers/compile.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [static/compiler-service.ts](static/compiler-service.ts)
- [static/components.interfaces.ts](static/components.interfaces.ts)
- [static/components.ts](static/components.ts)
- [static/event-map.ts](static/event-map.ts)
- [static/hub.ts](static/hub.ts)
- [static/multifile-service.ts](static/multifile-service.ts)
- [static/panes/compiler.ts](static/panes/compiler.ts)
- [static/panes/conformance-view.ts](static/panes/conformance-view.ts)
- [static/panes/device-view.ts](static/panes/device-view.ts)
- [static/panes/editor.ts](static/panes/editor.ts)
- [static/panes/executor.ts](static/panes/executor.ts)
- [static/panes/tree.ts](static/panes/tree.ts)
- [static/quick-fixes-handler.ts](static/quick-fixes-handler.ts)
- [types/compilation/compilation.interfaces.ts](types/compilation/compilation.interfaces.ts)
- [types/compiler.interfaces.ts](types/compiler.interfaces.ts)
- [views/index.pug](views/index.pug)
- [views/templates/panes/compiler.pug](views/templates/panes/compiler.pug)
- [views/templates/templates.pug](views/templates/templates.pug)
- [webpack.config.esm.ts](webpack.config.esm.ts)

</details>



This page provides a comprehensive overview of the Compiler Explorer system architecture, explaining how the different components interact to provide real-time code compilation and visualization services. This document focuses on the core system structure and interaction patterns between major components. For specific information about the compilation pipeline, see [Compilation Pipeline](#3), and for configuration details, see [Configuration System](#2).

## High-Level Architecture Overview

The Compiler Explorer system follows a client-server architecture with several key subsystems working together to provide the service.

```mermaid
flowchart TD
    Client["Browser Client"] <--> WebServer["Express Web Server"]
    WebServer --> CompilationSystem["Compilation System"]
    WebServer --> ConfigSystem["Configuration System"]
    WebServer --> UISystem["UI System"]
    WebServer --> APIHandlers["API Handlers"]
    
    CompilationSystem --> BaseCompiler["BaseCompiler"]
    BaseCompiler --> LanguageCompilers["Language-Specific Compilers"]
    CompilationSystem --> Cache["Compilation Cache<br>(Memory/S3)"]
    
    ConfigSystem --> CompilerConfig["Compiler Configs<br>(*.properties)"]
    ConfigSystem --> SystemConfig["System Config<br>(compiler-explorer.properties)"]
    ConfigSystem --> SponsorConfig["Sponsor Config<br>(sponsors.yaml)"]
    
    UISystem --> GoldenLayout["Golden Layout"]
    UISystem --> Monaco["Monaco Editor"]
    UISystem --> Panes["Specialized Panes"]
    
    LanguageCompilers --> CppCompilers["C++ Compilers"]
    LanguageCompilers --> RustCompilers["Rust Compilers"]
    LanguageCompilers --> PythonCompilers["Python Compilers"]
    LanguageCompilers --> OtherCompilers["...50+ Languages"]
```

At the core of Compiler Explorer is a Node.js Express server that processes client requests. The system is divided into several major subsystems:

1. **Web Server**: An Express-based web server that handles HTTP requests and serves the frontend application
2. **Compilation System**: Manages code compilation, execution, and result processing
3. **Configuration System**: Handles system settings and compiler options
4. **UI System**: Manages the client-side interface components
5. **API Handlers**: Provides RESTful API endpoints for programmatic access

The client-side application is built with modern web technologies, using Monaco editor for code editing and GoldenLayout for the user interface layout.

Sources: [package.json:1-165](), [webpack.config.esm.ts:1-202](), [README.md:1-169](), [static/hub.ts:1-300]()

## Server Components

The server-side architecture is built on Node.js (version 20+) and Express, providing API endpoints and handling compilation requests.

```mermaid
classDiagram
    class CompileHandler {
        +handleRequest(req, res)
        +getCompiler(req)
        +execute(compiler, source, options)
    }
    
    class BaseCompiler {
        +runCompiler(options, inputFilename)
        +transformToCompilationResult()
        +execCompilerCached()
    }
    
    class CompilationEnvironment {
        +getCompilerEnv()
        +ceProps
        +compilerCacheGet()
        +compilerCachePut()
    }
    
    class Cache {
        +get(key)
        +put(key, value)
        +stats()
    }
    
    CompileHandler --> BaseCompiler: uses
    BaseCompiler --> CompilationEnvironment: references
    CompilationEnvironment --> Cache: uses
```

### CompileHandler

The `CompileHandler` class is responsible for processing incoming compilation requests. It routes these requests to the appropriate compiler instance and returns the compilation results.

Key responsibilities include:
- Parsing compilation requests
- Finding the appropriate compiler
- Managing cache behavior
- Processing compilation results
- Error handling

Sources: [lib/handlers/compile.ts:1-166](), [lib/handlers/compile.ts:114-169]()

### BaseCompiler

The `BaseCompiler` class provides the foundation for all language-specific compilers. It handles the core compilation process, including:

- Executing compiler commands
- Managing temporary files and directories
- Caching compilation results
- Processing compiler output
- Formatting results for client consumption

`BaseCompiler` uses a compilation environment to access configuration settings and caching functionality.

Sources: [lib/base-compiler.ts:189-313](), [lib/base-compiler.ts:574-596](), [lib/base-compiler.ts:630-645]()

### CompilationEnvironment

The `CompilationEnvironment` class manages the environment in which compilation occurs. It provides:

- Access to configuration properties
- Environment variables for compiler execution
- Caching services for compilation results
- Queue management for compilation requests

Sources: [lib/base-compiler.ts:84-88](), [lib/base-compiler.ts:225-240]()

## Client Components

The client-side architecture is built around a component-based system with multiple panes that can be arranged in a customizable layout.

```mermaid
flowchart TD
    Main["main.ts (Entry Point)"] --> Hub["Hub"]
    Hub --> EventHub["EventHub"]
    Hub --> CompilerService["CompilerService"]
    
    Hub --> Layouts["Layout Management"]
    Layouts --> GoldenLayout["GoldenLayout"]
    
    Hub --> Panes["UI Panes"]
    Panes --> EditorPane["Editor Pane"]
    Panes --> CompilerPane["Compiler Pane"]
    Panes --> OutputPane["Output Pane"]
    Panes --> VisualizationPanes["Visualization Panes"]
    
    EditorPane --> MonacoEditor["Monaco Editor"]
    CompilerPane --> CompilerPicker["CompilerPicker"]
    CompilerPane --> LibsWidget["LibsWidget"]
    
    CompilerService --> APIClient["API Client"]
    APIClient --> ServerAPI["Server API"]
```

### Hub System

The Hub acts as the central coordinator for the client-side application:

- Creates and manages UI components
- Relays events between components
- Maintains application state
- Handles component lifecycle

Sources: [static/hub.ts:94-115](), [static/compiler-service.ts:1-200]()

### Pane System

The client UI is organized into different types of panes, each providing specific functionality:

1. **Editor Pane**: Code editing with Monaco Editor
2. **Compiler Pane**: Compiler selection, options, and compilation results
3. **Output Pane**: Execution results
4. **Visualization Panes**: Various visualizations (AST, CFG, IR, etc.)

Each pane communicates with other panes through the event hub system.

Sources: [static/panes/editor.ts:66-394](), [static/panes/compiler.ts:144-473](), [static/panes/tree.ts:54-182]()

### Event System

Components communicate through an event-based system:

1. Components emit events when their state changes
2. Other components listen for these events and update accordingly
3. The Hub coordinates event distribution

This loose coupling allows for a modular system where components can be added or removed without affecting others.

Sources: [static/event-map.ts:25-100](), [static/hub.ts:95-115]()

## Compilation Pipeline

The compilation process involves several steps from client input to displaying results.

```mermaid
sequenceDiagram
    participant Editor as Editor Pane
    participant Compiler as Compiler Pane
    participant Service as CompilerService
    participant Server as Express Server
    participant BaseCompiler as BaseCompiler
    participant Cache as Compilation Cache
    
    Editor->>Compiler: Source Code Change
    Compiler->>Service: Compile Request
    Service->>Server: HTTP POST /api/compiler/:compiler/compile
    
    alt Cache Hit
        Server->>Cache: Check Cache
        Cache-->>Server: Cached Result
    else Cache Miss
        Server->>BaseCompiler: Execute Compiler
        BaseCompiler-->>Server: Compilation Result
        Server->>Cache: Store Result
    end
    
    Server-->>Service: Compilation Response
    Service-->>Compiler: Format Results
    Compiler->>Compiler: Update Display
```

1. The user enters code in an editor pane
2. The compiler pane receives source code updates and triggers compilation
3. A request is sent to the server with source code and compiler options
4. The server processes the request:
   - Checks the cache for identical previous compilations
   - If not found, runs the appropriate compiler
   - Processes the compilation output
   - Optionally caches the result
5. Results are returned to the client
6. The client displays the compilation results

Sources: [lib/base-compiler.ts:574-596](), [lib/handlers/compile.ts:350-400](), [static/panes/compiler.ts:600-650]()

## Compiler Implementation Hierarchy

Compiler Explorer supports numerous languages through a hierarchy of compiler implementations.

```mermaid
classDiagram
    BaseCompiler <|-- LanguageCompiler
    LanguageCompiler <|-- CppCompiler
    LanguageCompiler <|-- RustCompiler
    LanguageCompiler <|-- PythonCompiler
    BaseCompiler <|-- AssemblyCompiler
    BaseCompiler <|-- FortranCompiler
    BaseCompiler <|-- TableGenCompiler
    
    class BaseCompiler {
        +runCompiler()
        +optionsForFilter()
        +transformToCompilationResult()
        +objdump()
    }
    
    class LanguageCompiler {
        +processAsm()
        +languageSpecificProcessing()
    }
    
    class CppCompiler {
        +optionsForFilter()
        +postProcessAsm()
    }
    
    class RustCompiler {
        +optionsForFilter()
        +postProcessAsm()
    }
```

The `BaseCompiler` class provides core functionality:
- Compiling source code
- Processing compiler output
- Handling errors and warnings
- Caching results

Language-specific compilers extend this base class to provide specialized functionality:
- Language-specific command-line options
- Custom output processing
- Special features (IR output, optimization reports, etc.)

The system is designed to easily add support for new languages and compilers.

Sources: [lib/base-compiler.ts:189-240](), [lib/compilers/argument-parsers.ts:42-145](), [types/compiler.interfaces.ts:32-161]()

## Configuration System

Compiler Explorer uses a hierarchical configuration system to manage settings.

```mermaid
flowchart TD
    ConfigFiles["Configuration Files"] --> DefaultConfig["*.defaults.properties"]
    ConfigFiles --> LocalConfig["*.local.properties"]
    ConfigFiles --> AmazonConfig["*.amazon.properties"]
    
    DefaultConfig --> PropLoader["Properties Loader"]
    LocalConfig --> PropLoader
    AmazonConfig --> PropLoader
    
    PropLoader --> RuntimeConfig["Runtime Configuration"]
    
    RuntimeConfig --> CompilerSettings["Compiler Settings"]
    RuntimeConfig --> SystemSettings["System Settings"]
    RuntimeConfig --> UISettings["UI Settings"]
    
    CompilerSettings --> CompilerInfo["CompilerInfo Objects"]
    SystemSettings --> AppConfig["Application Configuration"]
    UISettings --> ClientSettings["Client-Side Settings"]
```

Configuration is loaded from multiple sources with a specific precedence:
1. Default configuration files (*.defaults.properties)
2. Environment-specific configurations (*.amazon.properties)
3. Local overrides (*.local.properties)
4. Command-line arguments
5. Environment variables

The configuration system affects various aspects:
- Available compilers and their options
- System behavior (caching, timeouts, etc.)
- UI defaults and behavior
- Security settings

Sources: [README.md:104-115](), [lib/base-compiler.ts:231-240]()

## Build and Deployment System

Compiler Explorer uses GitHub Actions for continuous integration and deployment.

```mermaid
flowchart TD
    GitPush["Git Push"] --> GHActions["GitHub Actions"]
    
    GHActions --> Tests["Run Tests"]
    GHActions --> Lint["Run Linters"]
    GHActions --> Build["Build Distribution"]
    
    Tests --> |Success| Deploy["Deploy to S3"]
    Lint --> |Success| Deploy
    Build --> |Success| Deploy
    
    Deploy --> CDN["CloudFront CDN"]
    Deploy --> CreateTag["Create Git Tag"]
    
    subgraph "Testing Jobs"
        Tests
        Lint
        WindowsTests["Run Windows Tests"]
        FrontendTests["Run Frontend Tests"]
    end
    
    subgraph "Build Jobs"
        Build
        WindowsBuild["Build Windows Version"]
    end
```

The build and deployment process includes:
1. Running automated tests and linters
2. Building the distribution package
3. Deploying to S3 and configuring CloudFront CDN
4. Creating a Git tag for the release

Compiler Explorer uses webpack for bundling client-side assets and npm scripts for various build tasks.

Sources: [.github/workflows/test-and-deploy.yml:1-144](), [.github/workflows/test-win.yml:1-35](), [Makefile:1-115](), [webpack.config.esm.ts:25-201]()

## Technologies Used

Compiler Explorer relies on various technologies to provide its functionality:

| Component | Technology |
|-----------|------------|
| Server | Node.js, Express |
| Client | TypeScript, Monaco Editor, GoldenLayout |
| Build | Webpack, TypeScript |
| Testing | Vitest, Cypress |
| Deployment | AWS S3, CloudFront |
| CI/CD | GitHub Actions |

The system requires Node.js version 20 or later and uses TypeScript for both client and server code.

Sources: [package.json:16-18](), [package.json:87-142](), [etc/scripts/find-node:27-42]()

## Performance Considerations

Compiler Explorer includes several features to enhance performance:

1. **Compilation Caching**: Results are cached to avoid recompiling identical code
2. **Throttling**: UI events are throttled to prevent excessive server requests
3. **Lazy Loading**: Components are loaded only when needed
4. **Worker Queues**: Compilation requests are queued to manage server load

The system is designed to handle multiple concurrent users with minimal resource usage.

Sources: [lib/base-compiler.ts:434-492](), [static/panes/editor.ts:362-365](), [lib/handlers/compile.ts:68-113]()

---

# Page: Getting Started

# Getting Started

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
- [Makefile](Makefile)
- [README.md](README.md)
- [app.ts](app.ts)
- [docs/EWARM.md](docs/EWARM.md)
- [docs/README.md](docs/README.md)
- [docs/Roadmap.md](docs/Roadmap.md)
- [docs/internal/Preupdate-Checklist.md](docs/internal/Preupdate-Checklist.md)
- [etc/scripts/find-node](etc/scripts/find-node)
- [lib/compilers/v.ts](lib/compilers/v.ts)
- [lib/formatting-service.ts](lib/formatting-service.ts)
- [lib/handlers/api.ts](lib/handlers/api.ts)
- [lib/handlers/api/formatting-controller.ts](lib/handlers/api/formatting-controller.ts)
- [lib/handlers/api/noscript-controller.ts](lib/handlers/api/noscript-controller.ts)
- [lib/handlers/middleware.ts](lib/handlers/middleware.ts)
- [lib/handlers/noscript.ts](lib/handlers/noscript.ts)
- [lib/handlers/route-api.ts](lib/handlers/route-api.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [static/quick-fixes-handler.ts](static/quick-fixes-handler.ts)
- [test/compilation-env.ts](test/compilation-env.ts)
- [test/handlers/api-tests.ts](test/handlers/api-tests.ts)
- [test/handlers/api/formatting-controller.tests.ts](test/handlers/api/formatting-controller.tests.ts)
- [test/handlers/compile-tests.ts](test/handlers/compile-tests.ts)
- [webpack.config.esm.ts](webpack.config.esm.ts)

</details>



This guide provides instructions for setting up and running Compiler Explorer locally, focusing on developers who want to contribute to the project or run their own instance. It covers installation requirements, basic setup, running the server, and an overview of the project structure.

For information about using the online Compiler Explorer service, see the [Overview](#1) page. For details on the system architecture, refer to the [System Architecture](#1.1) page.

## Prerequisites

Before you begin, ensure you have the following installed:

- **Node.js**: Version 22.x is recommended (minimum version 20.0.0)
- **npm**: Usually comes with Node.js
- **Git**: For cloning the repository
- **Make**: For running development commands (optional on Windows)

Sources: [package.json:17-18](). [etc/scripts/find-node:27-44]()

## Installation

### Cloning the Repository

```bash
git clone https://github.com/compiler-explorer/compiler-explorer.git
cd compiler-explorer
```

### Installing Dependencies

Install all required dependencies using npm:

```bash
npm clean-install
```

Alternatively, you can use `make prereqs` which will handle this for you.

Sources: [Makefile:43-49](). [package.json:142-162]()

## Project Structure Overview

```mermaid
graph TD
    subgraph "Server Side"
        A["app.ts"] --> B["lib/"]
        B --> C["handlers/"]
        B --> D["compilers/"]
        B --> E["parsers/"]
        B --> F["storage/"]
        B --> G["shortener/"]
    end
    
    subgraph "Client Side"
        H["static/"] --> I["main.ts"]
        H --> J["panes/"]
        H --> K["styles/"]
    end
    
    subgraph "Configuration"
        L["etc/config/"] --> M["compiler-explorer.properties"]
        L --> N["c++.defaults.properties"]
        L --> O["etc."]
    end
    
    subgraph "Build System"
        P["webpack.config.esm.ts"]
        Q["package.json"]
        R["Makefile"]
    end
```

Sources: [README.md:71-85](). [package.json:19-20](). [CONTRIBUTING.md:46-63]()

## Running Compiler Explorer

### Development Mode

For active development with automatic reloading:

```bash
make dev
```

or

```bash
npm run dev
```

This will start the server with live reloading, so changes to files will automatically restart the server or refresh the browser.

### Production Mode

To run in production mode:

```bash
make
```

or

```bash
npm start
```

This builds the project and starts the server in production mode.

### Alternative Startup Methods

You can restrict to a specific language for faster startup:

```bash
make EXTRA_ARGS='--language c++'
```

For debugging:

```bash
make debug
```

Sources: [README.md:71-85](). [Makefile:92-104](). [package.json:143-161]()

## Configuration

### Configuration Files

Configuration files are stored in the `etc/config` directory. There are three types of config files:

| File Type | Example | Purpose |
|-----------|---------|---------|
| Defaults | `c++.defaults.properties` | Default settings for each language |
| Environment | `c++.amazon.properties` | Environment-specific settings |
| Local | `c++.local.properties` | Your personal overrides (not checked into git) |

The local config files have the highest priority and can override settings from other files.

### Adding Your Own Compilers

To add a compiler, edit the properties file for the relevant language (e.g., `c++.local.properties`):

```
compilers=my-compiler:existing-compiler1:existing-compiler2
compiler.my-compiler.exe=/path/to/compiler
compiler.my-compiler.name=My Awesome Compiler
```

For more detailed information on adding compilers, see the [Adding a Compiler](#2.1) page.

Sources: [README.md:95-99](). [app.ts:285-302]()

## Startup Flow

The following diagram illustrates the startup flow of Compiler Explorer:

```mermaid
sequenceDiagram
    participant User
    participant Script as "npm script/make"
    participant AppTS as "app.ts"
    participant Props as "Properties System"
    participant CompFinder as "CompilerFinder"
    participant CompHandler as "CompileHandler"
    participant WebServer as "Express WebServer"
    
    User->>Script: Execute command
    Script->>AppTS: Start application
    AppTS->>Props: Initialize properties
    Note over Props: Loads from etc/config/*.properties
    AppTS->>CompFinder: Create and initialize
    CompFinder->>CompHandler: Register compilers
    AppTS->>WebServer: Set up routes and middleware
    WebServer->>User: Listen on configured port
```

Sources: [app.ts:523-597](). [app.ts:469-518]()

## Command Line Options

Compiler Explorer supports various command-line options to customize its behavior:

| Option | Description |
|--------|-------------|
| `--env` | Environment to use (e.g., `dev`, `local`) |
| `--language` | Restrict to specific language(s) |
| `--port` | Port to listen on (default: 10240) |
| `--host` | Hostname to listen on |
| `--debug` | Enable debug output |
| `--noCache` | Disable caching |
| `--tmpDir` | Set temporary directory |

You can pass these options directly when running through npm or make:

```bash
npm run dev -- --language c++ --port 10241
```

Sources: [app.ts:125-155](). [README.md:82-85]()

## Core Components Diagram

The following diagram shows the main components and their interactions:

```mermaid
graph TD
    subgraph "Request Handling"
        A["ExpressJS Router"] --> B["RouteAPI"]
        A --> C["ApiHandler"]
        A --> D["CompileHandler"]
    end
    
    subgraph "Compilation System"
        D --> E["CompilationEnvironment"]
        E --> F["BaseCompiler"]
        F --> G["Language-Specific Compilers"]
        E --> H["CompilationQueue"]
        E --> I["FormattingService"]
    end
    
    subgraph "Configuration System"
        J["Properties"] --> K["CompilerProps"]
        J --> L["ClientOptionsHandler"]
    end
    
    subgraph "Storage Systems"
        M["StorageBase"] --> N["StorageS3/StorageRedis/etc."]
        O["ShortenerBase"] --> P["Shortener Services"]
    end

    C -.-> L
    D -.-> E
    B -.-> M
    B -.-> O
```

Sources: [lib/handlers/route-api.ts:59-102](). [lib/handlers/api.ts:50-124](). [app.ts:540-566]()

## Development Workflow

### Making Changes

1. Create a new branch for your changes
2. Make your code changes
3. Run linters to ensure code quality:
   ```bash
   make lint
   ```
4. Run tests to verify functionality:
   ```bash
   make test
   ```
5. Check with a full build:
   ```bash
   make check
   ```

### Testing Your Changes

Launch the development server and navigate to http://localhost:10240 in your browser to see your changes in action.

For frontend changes, you may need to rebuild using:

```bash
npm run webpack
```

### Contribution Guidelines

Before submitting a pull request, ensure:

1. Code follows the style guidelines (enforced by linters)
2. Tests pass
3. New features include appropriate test coverage
4. Documentation is updated if needed

Sources: [CONTRIBUTING.md:30-44](). [README.md:100-103]()

## Troubleshooting

### Node Version Issues

If you encounter issues with Node.js versions, check that you're using a compatible version:

```bash
node --version
```

The output should show v20.0.0 or higher, with v22.x being the recommended version.

### Windows-Specific Notes

On Windows, you might need to use npm scripts directly instead of Make:

```bash
npm run dev
```

For Windows Subsystem for Linux (WSL) users, Compiler Explorer automatically detects and configures itself.

Sources: [etc/scripts/find-node:9-44](). [app.ts:159-188]()

## Building and Deployment

The following diagram shows the build and deployment process:

```mermaid
flowchart TD
    A["Development"] --> B["Run Tests"]
    B --> C["Lint Code"]
    C --> D["Build webpack assets"]
    D --> E["Create Distribution"]
    
    subgraph "CI/CD Pipeline"
        F["GitHub Actions"] --> G["Run Tests"]
        G --> H["Build Distribution"]
        H --> I["Deploy to S3"]
        I --> J["Create Sentry Release"]
    end
```

Sources: [.github/workflows/test-and-deploy.yml:57-127](). [webpack.config.esm.ts:101-201]()

## Next Steps

Once you have Compiler Explorer up and running, you might want to:

- Add support for a new compiler (see [Adding a Compiler](#2.1))
- Add support for a new language (see [Adding a Language](#3.2))
- Explore the API system (see [API System](#5))
- Learn about the UI components (see [UI Components](#4.1))

For a complete list of available documentation, refer to the main [Overview](#1) page.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/config/ada.amazon.properties](etc/config/ada.amazon.properties)
- [etc/config/c++.amazon.properties](etc/config/c++.amazon.properties)
- [etc/config/c.amazon.properties](etc/config/c.amazon.properties)
- [etc/config/clean.amazon.properties](etc/config/clean.amazon.properties)
- [etc/config/compiler-explorer.amazon.properties](etc/config/compiler-explorer.amazon.properties)
- [etc/config/compiler-explorer.defaults.properties](etc/config/compiler-explorer.defaults.properties)
- [etc/config/cppx.amazon.properties](etc/config/cppx.amazon.properties)
- [etc/config/d.amazon.properties](etc/config/d.amazon.properties)
- [etc/config/fortran.amazon.properties](etc/config/fortran.amazon.properties)
- [etc/config/gimple.amazon.properties](etc/config/gimple.amazon.properties)
- [etc/config/go.amazon.properties](etc/config/go.amazon.properties)
- [etc/config/haskell.amazon.properties](etc/config/haskell.amazon.properties)
- [etc/config/ispc.amazon.properties](etc/config/ispc.amazon.properties)
- [etc/config/llvm.amazon.properties](etc/config/llvm.amazon.properties)
- [etc/config/modula2.amazon.properties](etc/config/modula2.amazon.properties)
- [etc/config/objc++.amazon.properties](etc/config/objc++.amazon.properties)
- [etc/config/objc.amazon.properties](etc/config/objc.amazon.properties)
- [etc/config/pascal.amazon.properties](etc/config/pascal.amazon.properties)
- [etc/config/rust.amazon.properties](etc/config/rust.amazon.properties)
- [etc/config/swift.amazon.properties](etc/config/swift.amazon.properties)
- [etc/config/zig.amazon.properties](etc/config/zig.amazon.properties)

</details>



The Configuration System in Compiler Explorer is responsible for managing compiler definitions, language settings, and environment configurations through a hierarchical properties system. This system allows for efficient definition and organization of the large number of compilers (over 1,000) and languages (over 50) supported by the platform.

For information about how to add a new compiler configuration, see [Compiler Configurations](#2.1). For environment-specific settings, see [Environment Configurations](#2.2).

## Configuration File Structure and Hierarchy

The configuration files in Compiler Explorer follow a hierarchical inheritance model, allowing for defaults to be overridden by more specific configurations. Files are located in the `etc/config` directory with the following structure:

```mermaid
graph TD
    A["compiler-explorer.defaults.properties"] -->|Base defaults| D[Merged Configuration]
    B["<language>.amazon.properties"] -->|Language settings| D
    C["compiler-explorer.amazon.properties"] -->|Environment overrides| D
```

Sources: [etc/config/compiler-explorer.defaults.properties](), [etc/config/c++.amazon.properties](), [etc/config/compiler-explorer.amazon.properties]()

The configuration load order ensures more specific settings override general ones:

1. **Default Settings** (`compiler-explorer.defaults.properties`) - Global defaults
2. **Language Settings** (e.g., `c++.amazon.properties`) - Language-specific configurations
3. **Environment Settings** (`compiler-explorer.amazon.properties`) - Environment overrides

## Configuration Syntax

Configuration files use a key-value pair syntax with several specialized features:

### Simple Properties
Basic key-value assignments:
```
defaultCompiler=g142
demangler=/opt/compiler-explorer/clang-trunk/bin/llvm-cxxfilt
```

### Group References
Groups are referenced using the `&` prefix:
```
compilers=&gcc86:&icc:&clang:&clangx86trunk
```

### Variable Substitution
Values can reference other configuration variables:
```
ldPath=${exePath}/../lib|${exePath}/../lib64
```

### Hierarchical Properties
Properties can be organized hierarchically using dot notation:
```
group.gcc86.compilers=g121:g122:g123
group.gcc86.groupName=GCC x86-64
```

Sources: [etc/config/c++.amazon.properties:1-10](), [etc/config/compiler-explorer.defaults.properties:39-40]()

## Compiler Definitions

Compilers are defined with properties that specify their executable, version, and capabilities:

```mermaid
graph LR
    A["compiler.g142"] -->|"exe"| B["/opt/compiler-explorer/gcc-14.2.0/bin/g++"]
    A -->|"semver"| C["14.2"]
    A -->|"supportsBinary"| D["true"]
    A -->|"supportsExecute"| E["true"]
    A -->|"demangler"| F["/opt/compiler-explorer/gcc-snapshot/bin/c++filt"]
```

For example, a GCC compiler definition might look like:

```
compiler.g142.exe=/opt/compiler-explorer/gcc-14.2.0/bin/g++
compiler.g142.semver=14.2
```

Sources: [etc/config/c++.amazon.properties:179-181]()

## Compiler Groups

Compilers are organized into logical groups to simplify management and reference:

```mermaid
graph TD
    GCC["group.gcc86"] -->|"compilers"| CompilerList["g141, g142, gsnapshot, etc."]
    GCC -->|"groupName"| Name["GCC x86-64"]
    GCC -->|"baseName"| BaseName["x86-64 gcc"]
    GCC -->|"isSemVer"| SemVer["true"]
    GCC -->|"unwiseOptions"| Unwise["-march=native"]
```

A typical group definition includes:

```
group.gcc86.compilers=g141:g142:gsnapshot
group.gcc86.groupName=GCC x86-64
group.gcc86.instructionSet=amd64
group.gcc86.baseName=x86-64 gcc
group.gcc86.isSemVer=true
```

Groups can also reference other groups using the `&` prefix:

```
group.gccarm.compilers=&gccarm32:&gccarm64
```

Sources: [etc/config/c++.amazon.properties:20-33](), [etc/config/c.amazon.properties:17-28]()

## Core Application Settings

The configuration system defines essential application settings:

### Compilation Settings
```
compileTimeoutMs=20000
maxConcurrentCompiles=2
maxUploadSize=16mb
```

### Cache Configuration
```
cacheConfig=InMemory(25);S3(storage.godbolt.org,cache,us-east-1)
executableCacheConfig=S3(storage.godbolt.org,cache,us-east-1)
compilerCacheConfig=S3(storage.godbolt.org,compiler-info-cache,us-east-1)
```

### Security and Domain Settings
```
cookieDomainRe=godbolt\.org|compiler-explorer\.com|godbo\.lt
cookiePolicyEnabled=true
privacyPolicyEnabled=true
```

Sources: [etc/config/compiler-explorer.amazon.properties:1-15](), [etc/config/compiler-explorer.defaults.properties:1-15]()

## Environment-Specific Configuration

The system supports environment-specific overrides to adapt to different deployment scenarios:

```mermaid
graph TD
    DefaultSettings["Default Settings"] --> MergedConfig[Merged Configuration]
    LanguageSettings["Language Settings"] --> MergedConfig
    EnvironmentSettings["Environment Settings"] --> MergedConfig
    MergedConfig --> App["Application"]
```

For example, AWS-specific settings override defaults:

```
staticUrl=https://static.ce-cdn.net/
sentryEnvironment=prod
sentrySlowRequestMs=30000
```

Sources: [etc/config/compiler-explorer.amazon.properties:30-32]()

## Language-Specific Configuration

Each supported language has its own configuration file that defines:

1. Available compilers and compiler groups
2. Default compiler for the language
3. Language-specific tools (demanglers, objdumpers)
4. Special language options

Example from C++ configuration:
```
compilers=&gcc86:&icc:&clang:&clangx86trunk
defaultCompiler=g142
demangler=/opt/compiler-explorer/clang-trunk/bin/llvm-cxxfilt
objdumper=/opt/compiler-explorer/gcc-14.2.0/bin/objdump
```

Sources: [etc/config/c++.amazon.properties:1-9](), [etc/config/rust.amazon.properties:1-7](), [etc/config/go.amazon.properties:1-4]()

## Extending the Configuration System

### Adding a New Compiler

To add a new compiler:

1. Define the compiler with required properties:
   ```
   compiler.newcompiler.exe=/path/to/compiler
   compiler.newcompiler.semver=1.2.3
   ```

2. Add it to an appropriate group:
   ```
   group.existinggroup.compilers=compiler1:compiler2:newcompiler
   ```

### Adding a New Language

To add a new language:

1. Create a new language properties file (e.g., `newlang.amazon.properties`)
2. Define compilers and groups for the language
3. Specify the default compiler and language-specific settings
4. Integrate with the main system by referencing the new language file

Sources: [etc/config/c++.amazon.properties](), [etc/config/rust.amazon.properties](), [etc/config/fortran.amazon.properties]()

## Property File Techniques

### Compiler Families and Versions

The configuration system makes it easy to organize compiler families and versions:

```
group.clang.compilers=clang30:clang31:...:clang1810:clang1910:clang2010
compiler.clang30.exe=/opt/compiler-explorer/clang+llvm-3.0-x86_64-linux-Ubuntu-11_10/bin/clang++
compiler.clang30.semver=3.0.0
compiler.clang1910.exe=/opt/compiler-explorer/clang-19.1.0/bin/clang++
compiler.clang1910.semver=19.1.0
```

### Conditional Features

Compilers can define specific capabilities and options:
```
compiler.gccgo494.exe=/opt/compiler-explorer/gcc-4.9.4/bin/gccgo
compiler.gccgo494.semver=4.9.4
compiler.gccgo494.supportsBinary=false
compiler.gccgo494.supportsExecute=false
```

This comprehensive configuration system enables Compiler Explorer to manage its extensive collection of compilers and languages in a flexible, maintainable way.

Sources: [etc/config/c++.amazon.properties:279-386](), [etc/config/go.amazon.properties:5-84]()

---

# Page: Compiler Configurations

# Compiler Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/config/ada.amazon.properties](etc/config/ada.amazon.properties)
- [etc/config/assembly.amazon.properties](etc/config/assembly.amazon.properties)
- [etc/config/c++.amazon.properties](etc/config/c++.amazon.properties)
- [etc/config/c.amazon.properties](etc/config/c.amazon.properties)
- [etc/config/clean.amazon.properties](etc/config/clean.amazon.properties)
- [etc/config/cppx.amazon.properties](etc/config/cppx.amazon.properties)
- [etc/config/cuda.amazon.properties](etc/config/cuda.amazon.properties)
- [etc/config/cuda.gpu.properties](etc/config/cuda.gpu.properties)
- [etc/config/d.amazon.properties](etc/config/d.amazon.properties)
- [etc/config/fortran.amazon.properties](etc/config/fortran.amazon.properties)
- [etc/config/gimple.amazon.properties](etc/config/gimple.amazon.properties)
- [etc/config/go.amazon.properties](etc/config/go.amazon.properties)
- [etc/config/haskell.amazon.properties](etc/config/haskell.amazon.properties)
- [etc/config/ispc.amazon.properties](etc/config/ispc.amazon.properties)
- [etc/config/java.amazon.properties](etc/config/java.amazon.properties)
- [etc/config/java.defaults.properties](etc/config/java.defaults.properties)
- [etc/config/kotlin.amazon.properties](etc/config/kotlin.amazon.properties)
- [etc/config/kotlin.defaults.properties](etc/config/kotlin.defaults.properties)
- [etc/config/llvm.amazon.properties](etc/config/llvm.amazon.properties)
- [etc/config/llvm_mir.amazon.properties](etc/config/llvm_mir.amazon.properties)
- [etc/config/llvm_mir.defaults.properties](etc/config/llvm_mir.defaults.properties)
- [etc/config/modula2.amazon.properties](etc/config/modula2.amazon.properties)
- [etc/config/objc++.amazon.properties](etc/config/objc++.amazon.properties)
- [etc/config/objc.amazon.properties](etc/config/objc.amazon.properties)
- [etc/config/pascal.amazon.properties](etc/config/pascal.amazon.properties)
- [etc/config/rust.amazon.properties](etc/config/rust.amazon.properties)
- [etc/config/scala.amazon.properties](etc/config/scala.amazon.properties)
- [etc/config/swift.amazon.properties](etc/config/swift.amazon.properties)
- [etc/config/tablegen.amazon.properties](etc/config/tablegen.amazon.properties)
- [etc/config/tablegen.defaults.properties](etc/config/tablegen.defaults.properties)
- [etc/config/zig.amazon.properties](etc/config/zig.amazon.properties)
- [examples/kotlin/default.kt](examples/kotlin/default.kt)
- [examples/llvm_mir/default.mir](examples/llvm_mir/default.mir)
- [examples/tablegen/default.td](examples/tablegen/default.td)
- [examples/tablegen/searchable_tables.td](examples/tablegen/searchable_tables.td)
- [lib/compilers/nvrtc.ts](lib/compilers/nvrtc.ts)
- [lib/compilers/tablegen.ts](lib/compilers/tablegen.ts)
- [static/modes/tablegen-mode.ts](static/modes/tablegen-mode.ts)
- [static/widgets/compiler-overrides.ts](static/widgets/compiler-overrides.ts)
- [test/kotlin/square/input.kt](test/kotlin/square/input.kt)
- [test/kotlin/square/javap-square.asm](test/kotlin/square/javap-square.asm)
- [types/compilation/compiler-overrides.interfaces.ts](types/compilation/compiler-overrides.interfaces.ts)

</details>



This document details how compilers are defined, configured, and managed within the Compiler Explorer system. Compiler configurations determine which compilers are available to users, how they are executed, and what options they support. For information about environment-specific configurations, see [Environment Configurations](#2.2).

## Configuration Structure

Compiler Explorer uses properties files located in the `etc/config` directory to define all compiler configurations. Each supported language has its own configuration file, typically named `<language>.amazon.properties` for the Amazon deployment environment.

```mermaid
graph TD
    Config["Configuration System"] --> Properties["Properties Files<br>(*.properties)"]
    Properties --> CPP["c++.amazon.properties"]
    Properties --> C["c.amazon.properties"]
    Properties --> Rust["rust.amazon.properties"] 
    Properties --> Other["Other language files<br>(fortran, go, d, etc.)"]
    
    CPP --> CPPCompilers["C++ Compiler Definitions"]
    C --> CCompilers["C Compiler Definitions"]
    Rust --> RustCompilers["Rust Compiler Definitions"]
    
    CPPCompilers --> CompilerGroups["Compiler Groups<br>(gcc, clang, etc.)"]
    CompilerGroups --> IndividualCompilers["Individual Compilers<br>(specific versions)"]
```

Sources: [etc/config/c++.amazon.properties:1-19](), [etc/config/c.amazon.properties:1-14](), [etc/config/rust.amazon.properties:1-12]()

### Property File Format

The configuration files follow a key-value format with hierarchical naming conventions:

```
compilers=&group1:&group2:&group3     # References to compiler groups
defaultCompiler=specific_compiler_id  # Default compiler to use
demangler=/path/to/demangler          # Global demangler
objdumper=/path/to/objdumper          # Global object dumper

# Group definitions
group.group1.compilers=compiler1:compiler2:compiler3
group.group1.groupName=Displayed Group Name
group.group1.isSemVer=true

# Individual compiler definitions
compiler.compiler1.exe=/path/to/compiler-executable
compiler.compiler1.semver=1.2.3
compiler.compiler1.options=--some-option
```

Sources: [etc/config/c++.amazon.properties:1-30](). [etc/config/rust.amazon.properties:1-25]()

## Compiler Groups

Compilers are organized into logical groups based on their type, vendor, or architecture. This grouping helps organize the UI and allows for shared properties among similar compilers.

### Group Properties

Common properties defined at the group level include:

| Property | Description | Example |
|----------|-------------|---------|
| `group.<id>.compilers` | List of compilers in this group | `group.gcc86.compilers=g121:g122:g133` |
| `group.<id>.groupName` | Display name shown in UI | `group.gcc86.groupName=GCC x86-64` |
| `group.<id>.baseName` | Base name for compilers | `group.gcc86.baseName=x86-64 gcc` |
| `group.<id>.isSemVer` | Whether versions follow semantic versioning | `group.gcc86.isSemVer=true` |
| `group.<id>.instructionSet` | Target architecture | `group.gcc86.instructionSet=amd64` |
| `group.<id>.options` | Common compiler options | `group.clang.options=--gcc-toolchain=/opt/gcc-7.2.0` |

Sources: [etc/config/c++.amazon.properties:19-35](). [etc/config/c.amazon.properties:17-28](), [etc/config/rust.amazon.properties:12-21]() 

### Group Organization

The most common grouping patterns are:

1. **By compiler vendor/family**: GCC, LLVM/Clang, Intel, etc.
2. **By architecture**: x86-64, ARM, RISC-V, etc.
3. **By special features**: Compilers with assertions, development/trunk versions

```mermaid
graph TD
    CppConfig["C++ Configuration"] --> GCCGroup["GCC x86-64<br>group.gcc86"]
    CppConfig --> ClangGroup["Clang x86-64<br>group.clang"]
    CppConfig --> ICCGroup["Intel ICC<br>group.icc"]
    CppConfig --> CrossGroup["Cross-Compilers<br>group.cross"]
    
    GCCGroup --> GCC111["GCC 11.1<br>compiler.g111"]
    GCCGroup --> GCC112["GCC 11.2<br>compiler.g112"]
    GCCGroup --> GCC142["GCC 14.2<br>compiler.g142"]
    GCCGroup --> GCCTrunk["GCC Trunk<br>compiler.gsnapshot"]
    
    ClangGroup --> Clang14["Clang 14<br>compiler.clang1400"]
    ClangGroup --> Clang15["Clang 15<br>compiler.clang1500"]
    ClangGroup --> ClangTrunk["Clang Trunk<br>compiler.clang_trunk"]
    
    CrossGroup --> ArmGroup["ARM Compilers<br>group.armgcc"]
    CrossGroup --> RiscvGroup["RISC-V Compilers<br>group.riscv"]
```

Sources: [etc/config/c++.amazon.properties:19-35, 279-300](). [etc/config/c.amazon.properties:17-28]()

## Individual Compiler Configuration

Each individual compiler is defined with its own set of properties that control how it's presented and executed.

### Core Properties

Essential properties for each compiler include:

| Property | Description | Example |
|----------|-------------|---------|
| `compiler.<id>.exe` | Path to compiler executable | `compiler.g142.exe=/opt/compiler-explorer/gcc-14.2.0/bin/g++` |
| `compiler.<id>.semver` | Version identifier | `compiler.g142.semver=14.2` |
| `compiler.<id>.name` | Custom name (optional) | `compiler.clang_trunk.name=Trunk` |
| `compiler.<id>.options` | Default compiler options | `compiler.clang1701.options=--gcc-toolchain=/opt/gcc-13.2.0` |

Sources: [etc/config/c++.amazon.properties:179-182](). [etc/config/c.amazon.properties:167-168](), [etc/config/rust.amazon.properties:25-27]()

### Optional Properties

Many additional properties can be specified to customize behavior:

| Property | Description | Example |
|----------|-------------|---------|
| `compiler.<id>.demangler` | Tool for symbol demangling | `compiler.clang_trunk.demangler=/opt/clang-trunk/bin/llvm-cxxfilt` |
| `compiler.<id>.objdumper` | Tool for object file analysis | `compiler.clang_trunk.objdumper=/opt/gcc-snapshot/bin/objdump` |
| `compiler.<id>.intelAsm` | Intel assembly syntax option | `compiler.clang1701.intelAsm=-mllvm --x86-asm-syntax=intel` |
| `compiler.<id>.supportsBinary` | Whether binary output is supported | `compiler.g142.supportsBinary=true` |
| `compiler.<id>.supportsExecute` | Whether execution is supported | `compiler.g142.supportsExecute=true` |
| `compiler.<id>.isNightly` | Marks as development/unstable | `compiler.gsnapshot.isNightly=true` |
| `compiler.<id>.notification` | UI notification message | `compiler.clang_p1144.notification=Experimental __is_trivially_relocatable` |

Sources: [etc/config/c++.amazon.properties:485-492](), [etc/config/rust.amazon.properties:207-214]()

## Special Configuration Patterns

### Cross-Compilers

Cross-compilers targeting different architectures have specialized configurations:

```
group.armcclang32.groupName=Arm 32-bit clang
group.armcclang32.compilers=armv7-cclang900:armv7-cclang901
group.armcclang32.instructionSet=arm32
group.armcclang32.supportsExecute=false

compiler.armv7-cclang900.name=armv7-a clang 9.0.0
compiler.armv7-cclang900.exe=/opt/compiler-explorer/clang-9.0.0/bin/clang
compiler.armv7-cclang900.options=-target arm-linux-gnueabi --gcc-toolchain=/opt/arm/gcc-9.3.0
```

Sources: [etc/config/c.amazon.properties:443-458]()

### Compilers with Assertions

Debug builds of compilers with internal assertions are configured separately:

```
group.gcc86assert.compilers=g103assert:g104assert:g105assert
group.gcc86assert.groupName=GCC x86-64 (assertions)

compiler.g103assert.exe=/opt/compiler-explorer/gcc-assertions-10.3.0/bin/g++
compiler.g103assert.semver=10.3 (assertions)
```

Sources: [etc/config/c++.amazon.properties:243-251](), [etc/config/c.amazon.properties:189-194]()

### Special Features and Patches

Experimental or patched compilers are often configured with custom notifications and options:

```
compiler.clang_p1144.exe=/opt/compiler-explorer/clang-relocatable-trunk/bin/clang++
compiler.clang_p1144.semver=(experimental P1144)
compiler.clang_p1144.notification=Experimental __is_trivially_relocatable; see <a href="https://wg21.link/p1144" target="_blank" rel="noopener noreferrer">P1144</a>
```

Sources: [etc/config/c++.amazon.properties:496-499]()

## Configuration Flow

When a user selects a compiler in the UI, the configuration system processes the properties to set up the compiler environment:

```mermaid
sequenceDiagram
    participant User as "User"
    participant UI as "Web UI"
    participant Config as "Configuration System"
    participant Compiler as "Compiler Process"
    
    User->>UI: Select compiler (e.g., "g142")
    UI->>Config: Request compiler configuration
    
    Config->>Config: Load global properties
    Config->>Config: Load group properties (group.gcc86.*)
    Config->>Config: Load compiler properties (compiler.g142.*)
    Config->>Config: Merge properties with defaults
    
    Config->>Compiler: Set up compilation environment
    Config->>Compiler: Apply compiler options
    
    User->>UI: Submit code
    UI->>Compiler: Send source code
    
    Compiler->>Compiler: Compile code
    Compiler->>UI: Return compilation result
    UI->>User: Display result
```

Sources: Overall flow derived from analysis of configuration files

## Language-Specific Considerations

### C and C++

C and C++ configurations include extensive compiler options, GCC toolchain settings, and specialized assemblers:

```
# GCC toolchain for Clang
group.clang.options=--gcc-toolchain=/opt/compiler-explorer/gcc-7.2.0

# Intel assembly syntax
group.clang.intelAsm=-mllvm --x86-asm-syntax=intel
```

Sources: [etc/config/c++.amazon.properties:282-284](), [etc/config/c.amazon.properties:246-253]()

### Rust

Rust configurations include version-specific libraries and execution environment settings:

```
compiler.r1860.libPath=${exePath}/../lib/rustlib/x86_64-unknown-linux-gnu/lib
```

Sources: [etc/config/rust.amazon.properties:25-27]()

### Specialized Languages

CUDA and GPU languages have additional configurations for device code generation:

```
compiler.nvcc125u1.nvdisasm=/opt/compiler-explorer/cuda/12.5.1/bin/nvdisasm
compiler.nvcc125u1.cuobjdump=/opt/compiler-explorer/cuda/12.5.1/bin/cuobjdump
```

Sources: [etc/config/cuda.amazon.properties:15-23]()

## Adding New Compilers

Adding a new compiler involves:

1. Identifying the appropriate language properties file
2. Adding the compiler to an existing group or creating a new group
3. Defining required and optional properties
4. Updating group compiler lists
5. Testing to ensure the configuration works properly

Example of adding a new GCC version:

```
# Update compiler list in group
group.gcc86.compilers=g142:g143:g144  # Added g144

# Define new compiler
compiler.g144.exe=/opt/compiler-explorer/gcc-14.4.0/bin/g++
compiler.g144.semver=14.4
```

Sources: Pattern derived from [etc/config/c++.amazon.properties:179-182]()

## Configuration Inheritance and Overrides

Properties defined at the group level are inherited by all compilers in that group unless specifically overridden:

```
# Group defines shared demangler 
group.gcc86.demangler=/opt/compiler-explorer/gcc-14.2.0/bin/c++filt

# Individual compiler overrides demangler
compiler.gsnapshot.demangler=/opt/compiler-explorer/gcc-snapshot/bin/c++filt
```

This allows for efficient configuration with minimal repetition.

Sources: [etc/config/c++.amazon.properties:483-486]()

---

# Page: Environment Configurations

# Environment Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/config/compiler-explorer.amazon.properties](etc/config/compiler-explorer.amazon.properties)
- [etc/config/compiler-explorer.defaults.properties](etc/config/compiler-explorer.defaults.properties)

</details>



This page explains how Compiler Explorer adapts to different execution environments through its configuration system. Environment configurations determine how the application behaves when running in different contexts such as production environments (Amazon), development environments (local), or custom deployments. For information about compiler-specific configurations, see [Compiler Configurations](#2.1).

## Overview of Environment Configurations

Environment configurations in Compiler Explorer are implemented through a hierarchical properties system. These configurations control various aspects of the application including resource limits, security settings, caching behavior, and feature availability based on the deployment environment.

```mermaid
flowchart TD
    subgraph "Configuration Loading Process"
        default["compiler-explorer.defaults.properties"] --> envConfig["Environment-specific properties\n(e.g., compiler-explorer.amazon.properties)"]
        envConfig --> custConfig["Custom environment overrides\n(if any)"]
        custConfig --> runtime["Runtime Configuration"]
    end
```

Sources: [etc/config/compiler-explorer.defaults.properties](), [etc/config/compiler-explorer.amazon.properties]()

## Environment Types

Compiler Explorer supports multiple deployment environments through dedicated configuration files:

| Environment | Configuration File | Purpose |
|-------------|-------------------|---------|
| Default | compiler-explorer.defaults.properties | Base configuration with sensible defaults for local development |
| Amazon | compiler-explorer.amazon.properties | Production configuration for godbolt.org instances |
| Custom | compiler-explorer.{custom}.properties | User-defined environments |

The main environment configurations are loaded at startup, with environment-specific settings overriding default values.

Sources: [etc/config/compiler-explorer.defaults.properties](), [etc/config/compiler-explorer.amazon.properties]()

## Key Configuration Categories

The environment configurations can be organized into several functional categories:

```mermaid
flowchart TD
    envConfig["Environment Configuration"]
    
    envConfig --> security["Security Settings"]
    envConfig --> performance["Performance Controls"]
    envConfig --> resources["Resource Limits"]
    envConfig --> caching["Caching Configuration"]
    envConfig --> paths["Tool and Binary Paths"]
    envConfig --> features["Feature Flags"]
    envConfig --> integrations["Third-Party Integrations"]
    
    security --> cookiePolicy["Cookie Policy"]
    security --> privacyPolicy["Privacy Policy"]
    security --> optionsForbidden["Forbidden Options"]
    
    performance --> timeouts["Compilation/Execution Timeouts"]
    performance --> concurrency["Concurrent Compilations"]
    
    resources --> uploadSize["Max Upload Size"]
    resources --> asmSize["Max ASM Size"]
    
    caching --> inMemory["In-Memory Cache"]
    caching --> s3Storage["S3 Storage"]
    caching --> compilerCache["Compiler Cache"]
    
    paths --> toolPaths["Tool Paths"]
    paths --> ldPath["Library Paths"]
    
    features --> sponsors["Sponsor Display"]
    features --> execution["Execution Support"]
    
    integrations --> sentry["Sentry Error Tracking"]
    integrations --> cloudfront["CDN Integration"]
```

Sources: [etc/config/compiler-explorer.defaults.properties:1-66](), [etc/config/compiler-explorer.amazon.properties:1-83]()

## Performance and Resource Management

Environment configurations control performance-related settings that vary between production and development environments.

| Parameter | Default Value | Amazon Value | Purpose |
|-----------|--------------|-------------|---------|
| compileTimeoutMs | 200000 | 20000 | Maximum time allowed for compilations (ms) |
| binaryExecTimeoutMs | 100000 | - | Maximum time for binary execution (ms) |
| maxConcurrentCompiles | 4 | 2 | Maximum number of concurrent compilations |
| max-asm-size | - | 67108864 | Maximum size of assembly output in bytes |
| maxUploadSize | 16mb | - | Maximum file upload size |
| compilationStaleAfterMs | 100000 | 60000 | Time after which a queued compilation is abandoned |

Production environments typically use more restrictive resource limits to ensure system stability under load.

Sources: [etc/config/compiler-explorer.defaults.properties:2-10](), [etc/config/compiler-explorer.amazon.properties:5-9]()

## Caching Configuration

Compiler Explorer implements a tiered caching system that varies by environment. The cache configuration syntax follows a pattern specifying the cache type and parameters.

```mermaid
classDiagram
    class CacheConfiguration {
        InMemory(size)
        OnDisk(path, size)
        S3(bucket, folder, region, [ttl])
    }
    
    class CacheTypes {
        cacheConfig: General cache
        executableCacheConfig: Binary cache
        compilerCacheConfig: Compiler info cache
    }
    
    CacheConfiguration <-- CacheTypes
```

### Production Cache Configuration (Amazon)

In the production environment, Compiler Explorer uses a combination of in-memory caching and S3 storage:

```
cacheConfig=InMemory(25);S3(storage.godbolt.org,cache,us-east-1)
executableCacheConfig=S3(storage.godbolt.org,cache,us-east-1)
compilerCacheConfig=S3(storage.godbolt.org,compiler-info-cache,us-east-1)
```

### Default/Development Cache Configuration

For local development, simpler caching is used:

```
cacheConfig=InMemory(50)
executableCacheConfig=InMemory(50)
compilerCacheConfig=OnDisk(out/compiler-cache,1024)
```

Sources: [etc/config/compiler-explorer.defaults.properties:5-7](), [etc/config/compiler-explorer.amazon.properties:10-13]()

## Tool Paths and Executables

Environment configurations specify paths to various tools and executables that Compiler Explorer needs. These paths differ between environments due to installation locations.

| Tool | Default | Amazon | Purpose |
|------|---------|--------|---------|
| cmake | cmake | /opt/compiler-explorer/cmake/bin/cmake | Path to CMake executable |
| python3 | /usr/bin/python3 | - | Path to Python 3 interpreter |
| ld | ld | /usr/bin/ld | Path to linker |
| readelf | readelf | /usr/bin/readelf | Path to readelf tool |
| mkfifo | /usr/bin/mkfifo | /usr/bin/mkfifo | Path to mkfifo utility |

The Amazon environment contains many additional tool configurations for formatters and specialized tools.

Sources: [etc/config/compiler-explorer.defaults.properties:27-55](), [etc/config/compiler-explorer.amazon.properties:35-44]()

## Storage and Execution

Environment configurations define how files and compilation results are stored and how code execution is managed.

### Storage Configuration

```mermaid
flowchart LR
    subgraph "Storage Configuration"
        storageConfig["storageSolution parameter"] --> localStorage["Local Storage\n(storageSolution=local)"]
        storageConfig --> s3Storage["S3 Storage\n(storageSolution=s3)"]
        
        localStorage --> localFolder["localStorageFolder=./lib/storage/data/"]
        s3Storage --> s3Buckets["S3 Buckets for different data types"]
    end
```

### Execution Configuration

Production environments include additional execution configuration for remote execution:

```
execqueue.remote_archs_url=https://api.compiler-explorer.com/get_remote_execution_archs
execqueue.queue_url=https://sqs.us-east-1.amazonaws.com/052730242331/prod-execqueue
execqueue.events_url=wss://events.compiler-explorer.com/prod
execqueue.is_worker=false
```

Sources: [etc/config/compiler-explorer.defaults.properties:19-21](), [etc/config/compiler-explorer.amazon.properties:21-82]()

## Feature Flags and Integration

Environment configurations control which features are enabled in different environments through feature flags.

| Feature Flag | Purpose |
|--------------|---------|
| supportsExecute | Enables code execution functionality |
| showSponsors | Controls display of sponsor information |
| cookiePolicyEnabled | Enables cookie consent banner |
| privacyPolicyEnabled | Enables privacy policy notices |
| thirdPartyIntegrationEnabled | Allows third-party service integration |
| statusTrackingEnabled | Enables status page integration |

### Monitoring and Error Tracking

Production environments typically have additional integrations for monitoring:

```
sentryDsn=https://8e4614f649ad4e3faf3e7e8827b935f9@sentry.io/102028
sentryEnvironment=prod
sentrySlowRequestMs=30000
eventLoopMeasureIntervalMs=50
eventLoopLagThresholdWarn=100
eventLoopLagThresholdErr=1000
```

Sources: [etc/config/compiler-explorer.defaults.properties:11-60](), [etc/config/compiler-explorer.amazon.properties:18-32]()

## Environment Configuration Loading Process

When Compiler Explorer starts, it loads configurations in a specific order to determine the final runtime settings:

1. First, it loads the default properties from `compiler-explorer.defaults.properties`
2. Then, it loads environment-specific properties (e.g., `compiler-explorer.amazon.properties`)
3. Finally, it applies any custom overrides specified at runtime

This hierarchical loading allows for a flexible configuration system that can adapt to different deployment environments.

Sources: [etc/config/compiler-explorer.defaults.properties:1-66](), [etc/config/compiler-explorer.amazon.properties:1-83]()

## Environment Variables and Runtime Overrides

In addition to properties files, certain settings can be overridden through environment variables or command-line parameters. This provides flexibility for temporary changes without modifying configuration files.

```mermaid
flowchart TD
    subgraph "Configuration Hierarchy"
        defaults["Default Properties"] --> envSpecific["Environment Properties"]
        envSpecific --> envVars["Environment Variables"]
        envVars --> cmdLine["Command Line Parameters"]
        cmdLine --> runtimeConfig["Final Runtime Configuration"]
    end
```

Sources: [etc/config/compiler-explorer.defaults.properties](), [etc/config/compiler-explorer.amazon.properties]()

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/scripts/disasms/dis_all.py](etc/scripts/disasms/dis_all.py)
- [etc/scripts/disasms/disasm.rb](etc/scripts/disasms/disasm.rb)
- [lib/base-compiler.ts](lib/base-compiler.ts)
- [lib/compilers/argument-parsers.ts](lib/compilers/argument-parsers.ts)
- [lib/compilers/cerberus.ts](lib/compilers/cerberus.ts)
- [lib/compilers/fake-for-test.ts](lib/compilers/fake-for-test.ts)
- [lib/compilers/flang.ts](lib/compilers/flang.ts)
- [lib/handlers/compile.ts](lib/handlers/compile.ts)
- [static/compiler-service.ts](static/compiler-service.ts)
- [static/components.interfaces.ts](static/components.interfaces.ts)
- [static/components.ts](static/components.ts)
- [static/event-map.ts](static/event-map.ts)
- [static/hub.ts](static/hub.ts)
- [static/multifile-service.ts](static/multifile-service.ts)
- [static/panes/compiler.ts](static/panes/compiler.ts)
- [static/panes/conformance-view.ts](static/panes/conformance-view.ts)
- [static/panes/device-view.ts](static/panes/device-view.ts)
- [static/panes/editor.ts](static/panes/editor.ts)
- [static/panes/executor.ts](static/panes/executor.ts)
- [static/panes/tree.ts](static/panes/tree.ts)
- [types/compilation/compilation.interfaces.ts](types/compilation/compilation.interfaces.ts)
- [types/compiler.interfaces.ts](types/compiler.interfaces.ts)
- [views/index.pug](views/index.pug)
- [views/templates/panes/compiler.pug](views/templates/panes/compiler.pug)
- [views/templates/templates.pug](views/templates/templates.pug)

</details>



This document explains the end-to-end compilation process in Compiler Explorer, from user input to the displayed output. It details how code submitted through the web interface flows through the backend compilation system and returns as assembly, errors, or other outputs. For information about the configuration system that sets up compilers, see [Configuration System](#2).

## High-Level Compilation Flow

```mermaid
flowchart TD
    User["User Input"] --> |"Source Code"| Editor["Editor Pane"]
    Editor --> |"editorChange event"| Compiler["Compiler Pane"]
    Compiler --> |"CompilationRequest"| CompilerService["CompilerService"]
    CompilerService --> |"HTTP Request"| CompileHandler["CompileHandler"]
    CompileHandler --> |"find compiler"| BaseCompiler["BaseCompiler"]
    BaseCompiler --> |"runCompiler()"| LanguageCompiler["Language-Specific\nCompiler"]
    LanguageCompiler --> |"execCompilerCached()"| NativeCompiler["Native Compiler\n(gcc, clang, etc.)"]
    NativeCompiler --> |"raw output"| LanguageCompiler
    LanguageCompiler --> |"transformToCompilationResult()"| CompileHandler
    CompileHandler --> |"HTTP Response"| CompilerService
    CompilerService --> |"CompilationResult"| Compiler
    Compiler --> |"render"| UI["Assembly View"]
    
    Compiler --> |"Optional"| OtherViews["Specialized Views\n(IR, AST, Opt, etc.)"]
```

Sources: [lib/base-compiler.ts:573-595](lib/base-compiler.ts:573-595), [lib/handlers/compile.ts:125-171](lib/handlers/compile.ts:125-171), [static/panes/compiler.ts:978-1048](static/panes/compiler.ts:978-1048)

## Compilation Request Lifecycle

The compilation pipeline begins when a user inputs code in the editor and ends when the results are displayed in the compiler pane.

### 1. Frontend Request Initiation

When a user edits code in the editor pane, an `editorChange` event is triggered. The compiler pane listens for this event and initiates a compilation by:

1. Building a `CompilationRequest` object containing:
   - Source code
   - Selected compiler ID
   - Compilation options
   - Output filters
   - Any library selections
   - Tool configurations

2. Sending this request to the `CompilerService`, which handles the communication with the backend.

```typescript
// Simplified version of the request creation
const request = {
    source: this.source,
    compiler: this.compiler.id,
    options: {
        userArguments: this.options,
        compilerOptions: {
            // Various backend options based on UI selections
        },
        filters: this.getCompilerOutputOptions(),
        libraries: this.libsWidget.getLibsInUse()
    }
};
```

Sources: [static/panes/compiler.ts:1013-1048](static/panes/compiler.ts:1013-1048), [types/compilation/compilation.interfaces.ts:96-127](types/compilation/compilation.interfaces.ts:96-127)

### 2. Backend Request Handling

The backend `CompileHandler` processes incoming requests through these steps:

1. Parses the compilation request
2. Finds the appropriate compiler based on language and compiler ID
3. Validates request parameters
4. Calls the appropriate compiler implementation to perform the compilation
5. Returns the formatted result

```mermaid
flowchart LR
    subgraph "CompileHandler"
        HandleRequest["handle()"] --> FindCompiler["findCompiler()"]
        FindCompiler --> DoCompilation["doCompilation()"]
        DoCompilation --> BuildResult["buildResult()"]
    end
    
    Request["HTTP Request"] --> HandleRequest
    FindCompiler --> |"compiler instance"| BaseCompiler["BaseCompiler"]
    BaseCompiler --> |"CompilationResult"| DoCompilation
    BuildResult --> Response["HTTP Response"]
```

Sources: [lib/handlers/compile.ts:225-264](lib/handlers/compile.ts:225-264), [lib/handlers/compile.ts:324-343](lib/handlers/compile.ts:324-343)

## BaseCompiler: The Core of Compilation

The `BaseCompiler` class is the heart of the compilation system. It provides the core functionality for all compiler implementations.

```mermaid
classDiagram
    class BaseCompiler {
        +compiler: CompilerInfo
        +runCompiler(compiler, options, inputFilename, execOptions, filters)
        +execCompilerCached(compiler, args, options)
        +transformToCompilationResult(input, inputFilename)
        +optionsForFilter(filters, outputFilename)
        +objdump(outputFilename, result, maxSize, intelAsm, demangle)
    }
    
    BaseCompiler <|-- GCCCompiler
    BaseCompiler <|-- ClangCompiler
    BaseCompiler <|-- RustCompiler
    BaseCompiler <|-- GoCompiler
    BaseCompiler <|-- OtherCompilers
    
    class CompilationEnvironment {
        +getCompilerPropsForLanguage(langId)
        +enqueue(fn)
        +compilerCacheGet(key)
        +compilerCachePut(key, result)
    }
    
    BaseCompiler --> CompilationEnvironment: uses
```

Sources: [lib/base-compiler.ts:189-313](lib/base-compiler.ts:189-313), [lib/compilers/argument-parsers.ts:152-251](lib/compilers/argument-parsers.ts:152-251)

### Key Methods in BaseCompiler

1. **`runCompiler`**: The main method for executing the compiler
   ```typescript
   async runCompiler(compiler, options, inputFilename, execOptions, filters) {
       // Executes the compiler with given options
       const result = await this.exec(compiler, options, execOptions);
       // Transforms the raw result into a structured format
       return this.transformToCompilationResult(result, inputFilename);
   }
   ```

2. **`execCompilerCached`**: Executes the compiler with caching
   ```typescript
   async execCompilerCached(compiler, args, options) {
       // Check cache first
       const key = this.getCompilerCacheKey(compiler, args, options);
       let result = await this.env.compilerCacheGet(key);
       
       // If not in cache, execute and cache
       if (!result) {
           result = await this.exec(compiler, args, options);
           if (result.okToCache) {
               await this.env.compilerCachePut(key, result);
           }
       }
       
       return result;
   }
   ```

3. **`optionsForFilter`**: Generates compiler options based on output filters
   ```typescript
   optionsForFilter(filters, outputFilename) {
       let options = ['-g', '-o', outputFilename];
       // Add options based on requested output formats
       if (filters.intel && this.compiler.intelAsm) {
           options = options.concat(this.compiler.intelAsm.split(' '));
       }
       if (!filters.binary) options = options.concat('-S');
       return options;
   }
   ```

4. **`transformToCompilationResult`**: Processes compiler output into a structured format
   ```typescript
   transformToCompilationResult(input, inputFilename) {
       // Transform raw compiler output to a structured result
       return {
           inputFilename: inputFilename,
           // Process stdout/stderr and format appropriately
           ...this.processExecutionResult(input)
       };
   }
   ```

Sources: [lib/base-compiler.ts:438-490](lib/base-compiler.ts:438-490), [lib/base-compiler.ts:574-595](lib/base-compiler.ts:574-595), [lib/base-compiler.ts:684-692](lib/base-compiler.ts:684-692), [lib/base-compiler.ts:784-795](lib/base-compiler.ts:784-795)

## Compilation Execution Flow

The detailed flow of a compilation request from frontend to backend is shown below:

```mermaid
sequenceDiagram
    participant Editor as "Editor Pane"
    participant Compiler as "Compiler Pane"
    participant CompSvc as "CompilerService"
    participant CompHdlr as "CompileHandler"
    participant BaseComp as "BaseCompiler"
    participant ExecEnv as "Execution Environment"
    
    Editor->>Compiler: editorChange(source)
    Compiler->>Compiler: debouncedCompile()
    Compiler->>CompSvc: submit(request)
    CompSvc->>CompHdlr: HTTP POST /api/compiler/:id/compile
    CompHdlr->>CompHdlr: findCompiler(compilerId)
    CompHdlr->>BaseComp: compile(source, options)
    BaseComp->>BaseComp: runCompiler(compiler, options, input)
    BaseComp->>BaseComp: execCompilerCached(compiler, args)
    BaseComp->>ExecEnv: exec(compiler, args)
    ExecEnv->>ExecEnv: execute compiler process
    ExecEnv-->>BaseComp: raw output
    BaseComp->>BaseComp: transformToCompilationResult(output)
    BaseComp-->>CompHdlr: CompilationResult
    CompHdlr-->>CompSvc: HTTP Response
    CompSvc-->>Compiler: result
    Compiler->>Compiler: onCompileResponse(result)
    Compiler->>Compiler: updateCompilerUI(result)
```

Sources: [static/panes/compiler.ts:978-1100](static/panes/compiler.ts:978-1100), [lib/handlers/compile.ts:356-446](lib/handlers/compile.ts:356-446), [lib/base-compiler.ts:573-595](lib/base-compiler.ts:573-595)

## Output Processing

After compilation, the raw output needs to be processed into a structured format that can be displayed in the UI. This involves:

1. **Parsing assembly output**:
   - Converting raw assembly text to structured format
   - Adding line numbers and source mappings
   - Filtering based on user preferences (comments, directives, etc.)

2. **Processing error messages**:
   - Extracting error locations and messages
   - Formatting for display

3. **Handling specialized outputs**:
   - IR (Intermediate Representation)
   - AST (Abstract Syntax Tree)
   - Optimization remarks
   - etc.

The `BaseCompiler` class handles this through methods like `transformToCompilationResult()` and various parser classes.

Sources: [lib/base-compiler.ts:684-692](lib/base-compiler.ts:684-692), [lib/parsers/asm-parser.js](lib/parsers/asm-parser.js)

## Execution Environment

The compilation process runs in a controlled execution environment to ensure security and consistent behavior. This environment:

1. Manages timeouts
2. Limits resource usage
3. Provides sandbox isolation
4. Handles temporary files and directories

```mermaid
flowchart TD
    subgraph "Execution Environment"
        direction LR
        Exec["execute()"] --> CreateTemp["Create temp dir"]
        CreateTemp --> SetupEnv["Setup environment"]
        SetupEnv --> SpawnProcess["Spawn compiler process"]
        SpawnProcess --> MonitorExec["Monitor execution"]
        MonitorExec --> ProcessOutput["Process output"]
        ProcessOutput --> Cleanup["Cleanup temp files"]
    end
    
    BaseCompiler["BaseCompiler.execCompilerCached()"] --> Exec
    Cleanup --> ReturnResult["Return result to BaseCompiler"]
```

Sources: [lib/exec.js](lib/exec.js), [lib/base-compiler.ts:424-433](lib/base-compiler.ts:424-433)

## Caching Mechanism

The compilation pipeline includes a sophisticated caching system to improve performance for repeated compilations.

1. **Cache Key Generation**:
   - Based on compiler, arguments, source code, and options
   - Created in `getCompilerCacheKey()` method

2. **Cache Lookup**:
   - Before compilation, check if result exists in cache
   - If found, return cached result

3. **Cache Storage**:
   - After successful compilation, store result in cache
   - Different cache backends available (memory, S3, etc.)

```mermaid
flowchart TD
    CheckCache["Check cache"] --> CacheHit{"Cache hit?"}
    CacheHit -->|"Yes"| ReturnCached["Return cached result"]
    CacheHit -->|"No"| DoCompile["Compile source"]
    DoCompile --> StoreCache["Store in cache"]
    StoreCache --> ReturnFresh["Return fresh result"]
```

Sources: [lib/base-compiler.ts:430-490](lib/base-compiler.ts:430-490), [lib/cache/base.js](lib/cache/base.js)

## Language-Specific Compilation

Different languages require specialized handling during compilation. The `BaseCompiler` class is extended by language-specific compiler classes that override certain methods to provide customized behavior.

```mermaid
flowchart TB
    subgraph "Language-Specific Compilers"
        CppCompiler["CppCompiler"]
        RustCompiler["RustCompiler"]
        GoCompiler["GoCompiler"]
        PythonCompiler["PythonCompiler"]
    end
    
    BaseCompiler["BaseCompiler"] --> CppCompiler
    BaseCompiler --> RustCompiler
    BaseCompiler --> GoCompiler
    BaseCompiler --> PythonCompiler
    
    CppCompiler --> |"Specializes for C++"| CppSpecific["C++-specific handling"]
    RustCompiler --> |"Specializes for Rust"| RustSpecific["Rust-specific handling"]
```

The language-specific compilers may:

1. Override `optionsForFilter()` to provide language-specific compiler flags
2. Implement custom output parsing methods
3. Handle language-specific features (e.g., Rust MIR output)

Sources: [lib/compilers/argument-parsers.ts:152-555](lib/compilers/argument-parsers.ts:152-555), [lib/compilers/flang.ts](lib/compilers/flang.ts)

## Special Output Views

Based on user-selected options and compiler capabilities, the compilation pipeline can generate special outputs beyond basic assembly:

1. **Intermediate Representation (IR)**:
   - LLVM IR for Clang-based compilers
   - For languages like C++, Rust

2. **Abstract Syntax Tree (AST)**:
   - Shows the parsed structure of the code
   - Available for compilers that support AST output

3. **Optimization Remarks**:
   - Shows compiler optimization decisions
   - Available with flags like `-fsave-optimization-record`

4. **Control Flow Graph (CFG)**:
   - Visual representation of code flow
   - Generated from compilation output

Each of these special views has a corresponding pane in the UI and specialized backend processing.

```mermaid
flowchart LR
    CompilationResult["CompilationResult"] --> Assembly["Assembly View"]
    CompilationResult --> |"if requested"| IR["IR View"]
    CompilationResult --> |"if requested"| AST["AST View"]
    CompilationResult --> |"if requested"| Opt["Optimization View"]
    CompilationResult --> |"if requested"| CFG["CFG View"]
```

Sources: [static/panes/compiler.ts:464-626](static/panes/compiler.ts:464-626), [types/compilation/compilation.interfaces.ts:160-235](types/compilation/compilation.interfaces.ts:160-235)

## Component Relationships

The following diagram shows the main components involved in the compilation pipeline and their relationships:

```mermaid
classDiagram
    class Editor {
        +source: string
        +getSource()
        +onChange()
    }
    
    class Compiler {
        +compiler: CompilerInfo
        +options: string
        +compile()
        +onCompileResponse()
    }
    
    class CompilerService {
        +submit(request)
        +processAsm(result)
    }
    
    class CompileHandler {
        +handle(req, res)
        +doCompilation(compiler, source, options)
        +findCompiler(compilerId, langId)
    }
    
    class BaseCompiler {
        +compiler: CompilerInfo
        +runCompiler()
        +execCompilerCached()
        +transformToCompilationResult()
    }
    
    class CompilationEnvironment {
        +compilerCacheGet()
        +compilerCachePut()
        +enqueue()
    }
    
    Editor --> Compiler: editorChange
    Compiler --> CompilerService: submit
    CompilerService --> CompileHandler: HTTP request
    CompileHandler --> BaseCompiler: compile
    BaseCompiler --> CompilationEnvironment: uses
```

Sources: [lib/base-compiler.ts:189-313](lib/base-compiler.ts:189-313), [lib/handlers/compile.ts:126-190](lib/handlers/compile.ts:126-190), [static/compiler-service.ts:45-72](static/compiler-service.ts:45-72)

## Summary

The compilation pipeline in Compiler Explorer is a sophisticated system that:

1. Handles user code input from the web interface
2. Processes compilation requests through a structured pipeline
3. Executes compilers in a controlled environment
4. Processes and formats compiler output
5. Caches results for performance
6. Returns structured results to the frontend for display

The pipeline is designed to be extensible, with a base compiler class that can be specialized for different languages and compiler implementations. The modular architecture allows for adding new languages, compilers, and output formats while maintaining a consistent user experience.

Sources: [lib/base-compiler.ts](lib/base-compiler.ts), [lib/handlers/compile.ts](lib/handlers/compile.ts), [static/panes/compiler.ts](static/panes/compiler.ts)

---

# Page: BaseCompiler

# BaseCompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/base-compiler.ts](lib/base-compiler.ts)
- [lib/cfg/cfg-parsers/clang.ts](lib/cfg/cfg-parsers/clang.ts)
- [lib/cfg/cfg-parsers/gcc.ts](lib/cfg/cfg-parsers/gcc.ts)
- [lib/compilers/argument-parsers.ts](lib/compilers/argument-parsers.ts)
- [lib/compilers/cerberus.ts](lib/compilers/cerberus.ts)
- [lib/compilers/fake-for-test.ts](lib/compilers/fake-for-test.ts)
- [lib/compilers/flang.ts](lib/compilers/flang.ts)
- [lib/handlers/compile.ts](lib/handlers/compile.ts)
- [lib/logger.ts](lib/logger.ts)
- [lib/utils.ts](lib/utils.ts)
- [static/compiler-service.ts](static/compiler-service.ts)
- [static/components.interfaces.ts](static/components.interfaces.ts)
- [static/components.ts](static/components.ts)
- [static/event-map.ts](static/event-map.ts)
- [static/hub.ts](static/hub.ts)
- [static/multifile-service.ts](static/multifile-service.ts)
- [static/panes/compiler.ts](static/panes/compiler.ts)
- [static/panes/conformance-view.ts](static/panes/conformance-view.ts)
- [static/panes/device-view.ts](static/panes/device-view.ts)
- [static/panes/editor.ts](static/panes/editor.ts)
- [static/panes/executor.interfaces.ts](static/panes/executor.interfaces.ts)
- [static/panes/executor.ts](static/panes/executor.ts)
- [static/panes/tree.ts](static/panes/tree.ts)
- [test/utils-tests.ts](test/utils-tests.ts)
- [types/compilation/compilation.interfaces.ts](types/compilation/compilation.interfaces.ts)
- [types/compiler.interfaces.ts](types/compiler.interfaces.ts)
- [types/resultline/resultline.interfaces.ts](types/resultline/resultline.interfaces.ts)
- [views/templates/panes/compiler.pug](views/templates/panes/compiler.pug)
- [views/templates/templates.pug](views/templates/templates.pug)

</details>



The BaseCompiler class is the core foundation of Compiler Explorer's compilation system. It provides the common functionality for all compiler implementations, handling compilation, execution, output processing, and integration with the rest of the system. This class is designed to be extended by language-specific compiler implementations to add language-specific behavior.

This page focuses on the BaseCompiler class itself and how it orchestrates the compilation process. For information about specialized compiler implementations, see [Specialized Compiler Implementations](#3.3).

## Overview

The BaseCompiler serves as an abstract base class that provides the shared infrastructure needed by all compiler implementations. It manages:

- Compiler execution with proper environment setup
- Caching of compilation results
- Assembly transformation and processing
- Library handling and linking
- Compilation option management
- Integration with execution environments

```mermaid
classDiagram
    class BaseCompiler {
        +compiler: CompilerInfo
        +lang: Language
        +compileFilename: string
        +env: CompilationEnvironment
        +compilerProps: PropertyGetter
        +exec(filepath, args, options): ExecutionResult
        +execCompilerCached(compiler, args, options): UnprocessedExecResult
        +runCompiler(compiler, options, inputFilename, execOptions): CompilationResult
        +transformToCompilationResult(input, inputFilename): CompilationResult
        +optionsForFilter(filters, outputFilename): string[]
        +objdump(outputFilename, result): CompilationResult
    }
    
    BaseCompiler <|-- LanguageCompiler
    LanguageCompiler <|-- CppCompiler
    LanguageCompiler <|-- RustCompiler
    LanguageCompiler <|-- PythonCompiler
    BaseCompiler <|-- AssemblyCompiler
    BaseCompiler <|-- DotNetCompiler
    BaseCompiler <|-- FortranCompiler
    BaseCompiler <|-- TableGenCompiler
```

Sources: [lib/base-compiler.ts:189-1980](), [lib/compilers/argument-parsers.ts:42-151]()

## Initialization and Configuration

The BaseCompiler is initialized with compiler information and environment settings. Its constructor sets up language information, file naming, environment properties, and initializes various tools and parsers.

```mermaid
flowchart TB
    subgraph "BaseCompiler Initialization"
        A["Constructor"] --> B["Set compiler info"]
        B --> C["Initialize language"]
        C --> D["Configure compilation options"]
        D --> E["Setup execution environment"]
        E --> F["Initialize parsers & tools"]
        F --> G["Setup demangler & objdumper"]
    end
```

Key initialization steps include:

1. Setting up compiler and language information
2. Configuring necessary environment paths
3. Initializing ASM, IR, and other parsers
4. Setting up demanglers and objdumpers
5. Detecting supported features based on compiler capabilities

Sources: [lib/base-compiler.ts:224-312]()

### Feature Detection

During initialization, BaseCompiler determines what features are supported by each compiler. This includes:

- Assembly syntax support (Intel vs AT&T)
- Optimization output support
- Stack usage information
- IR generation capabilities
- Debugging information support

The argument parsers examine compiler help output to detect supported features:

```mermaid
flowchart LR
    subgraph "Feature Detection"
        A["Constructor"] --> B["Call argument parser"]
        B --> C["Parse compiler help output"]
        C --> D["Detect supported flags"]
        D --> E["Configure compiler capabilities"]
    end
```

Sources: [lib/base-compiler.ts:265-308](), [lib/compilers/argument-parsers.ts:154-230]()

## Compilation Process

The core of BaseCompiler is its compilation process, which handles executing the compiler and processing its output:

```mermaid
sequenceDiagram
    participant Frontend
    participant CompileHandler
    participant BaseCompiler
    participant ExecutionEnv
    participant Cache
    participant Tools
    
    Frontend->>CompileHandler: Compile request
    CompileHandler->>BaseCompiler: Invoke compiler
    
    BaseCompiler->>Cache: Check cache
    
    alt Cache hit
        Cache-->>BaseCompiler: Return cached result
    else Cache miss
        BaseCompiler->>ExecutionEnv: Execute compiler
        ExecutionEnv-->>BaseCompiler: Raw output
        BaseCompiler->>BaseCompiler: Transform output
        BaseCompiler->>Tools: Post-process (objdump, etc.)
        Tools-->>BaseCompiler: Processed output
        BaseCompiler->>Cache: Store in cache
    end
    
    BaseCompiler-->>CompileHandler: Compilation result
    CompileHandler-->>Frontend: Formatted result
```

Sources: [lib/base-compiler.ts:438-491](), [lib/base-compiler.ts:574-595]()

### Execution with Caching

The `execCompilerCached` method is central to compilation performance:

1. It calculates a cache key based on compiler, arguments, and options
2. Checks if the result is already in the cache
3. If not, executes the compiler and stores the result in the cache
4. Returns the result to the caller

This provides significant performance benefits for repeated compilations with the same parameters.

Sources: [lib/base-compiler.ts:430-491]()

### Command Execution

The BaseCompiler uses the `exec` method to execute compiler commands:

```typescript
async exec(filepath: string, args: string[], execOptions: ExecutionOptions) {
    // Here only so can be overridden by compiler implementations.
    return await exec.execute(filepath, args, execOptions);
}
```

This method is designed to be overridden by specific compiler implementations to customize execution behavior.

Sources: [lib/base-compiler.ts:425-428]()

### Compilation Result Processing

After executing the compiler, BaseCompiler transforms the raw output into a structured format using the `transformToCompilationResult` method. This transforms compiler output into a standardized format for the frontend.

Sources: [lib/base-compiler.ts:684-692]()

## Object Code and Assembly

BaseCompiler provides methods to process compiled code into readable assembly using objdump tools:

```mermaid
flowchart TD
    A["Compile source code"] --> B["Generate object code"]
    B --> C["Run objdumper"]
    C --> D["Parse assembly output"]
    D --> E["Apply filters (labels, directives, etc.)"]
    E --> F["Format for display"]
```

The `objdump` method handles executing the appropriate object dumper for the compiled code and processing its output. Different compilers can specify custom objdumpers and processing logic to handle their specific output formats.

Sources: [lib/base-compiler.ts:630-682]()

## Compiler Options Management

BaseCompiler provides sophisticated handling of compiler options:

1. **Default Options**: Basic options for the compiler
2. **Filter Options**: Options based on user-selected filters (assembly format, binary output, etc.)
3. **User Options**: Custom options provided by the user
4. **Library Options**: Options for linking with libraries

The `optionsForFilter` method generates compiler options based on filters and output requirements:

```typescript
protected optionsForFilter(
    filters: ParseFiltersAndOutputOptions,
    outputFilename: string,
    userOptions?: string[]
): string[] {
    let options = ['-g', '-o', this.filename(outputFilename)];
    if (this.compiler.intelAsm && filters.intel && !filters.binary && !filters.binaryObject) {
        options = options.concat(this.compiler.intelAsm.split(' '));
    }
    if (this.compiler.supportsVerboseAsm) {
        options = options.concat(filters.commentOnly ? '-fno-verbose-asm' : '-fverbose-asm');
    }
    if (!filters.binary && !filters.binaryObject) options = options.concat('-S');
    else if (filters.binaryObject) options = options.concat('-c');

    return options;
}
```

Sources: [lib/base-compiler.ts:783-799]()

## Library Support

BaseCompiler provides comprehensive support for managing libraries:

1. **Library Version Detection**: Finding the correct version of a library
2. **Include Path Management**: Adding library include paths to compilation
3. **Link Management**: Properly linking with static and shared libraries
4. **Path Resolution**: Resolving library paths based on compiler configuration

```mermaid
flowchart TB
    A["Get selected libraries"] --> B["Find library versions"]
    B --> C["Generate include paths"]
    B --> D["Generate library paths"]
    B --> E["Generate link flags"]
    C --> F["Add to compiler options"]
    D --> F
    E --> F
```

Sources: [lib/base-compiler.ts:801-1080]()

## Extension Points for Derived Classes

BaseCompiler is designed to be extended by language-specific compiler implementations. Key methods intended to be overridden include:

| Method | Purpose | Default Behavior |
|--------|---------|------------------|
| `exec` | Execute commands | Calls the standard exec.execute |
| `optionsForFilter` | Generate compiler options | Provides standard options |
| `transformToCompilationResult` | Process compiler output | Transforms output to standard format |
| `getCompilerResultLanguageId` | Get language for results | Returns undefined |
| `objdump` | Run objdumper on binary output | Runs configured objdumper |
| `getOutputFilename` | Determine output filename | Returns standard filename |

When extending BaseCompiler, language-specific compiler classes typically override these methods to provide language-specific behavior.

Sources: [lib/base-compiler.ts:425-428](), [lib/base-compiler.ts:783-799](), [lib/base-compiler.ts:684-692]()

## Integration with the Compilation Pipeline

BaseCompiler fits into the larger Compiler Explorer architecture as follows:

```mermaid
flowchart TD
    subgraph "Frontend"
        A["Browser Client"] --> B["Editor Pane"]
        B --> C["Compiler Pane"]
    end
    
    subgraph "Backend"
        D["Express Web Server"] --> E["CompileHandler"]
        E --> F["BaseCompiler"]
        F --> G1["CppCompiler"]
        F --> G2["RustCompiler"]
        F --> G3["OtherCompilers"]
        
        H["CompilationEnvironment"] --> F
        I["Caches"] --> F
    end
    
    C --> D
    F --> C
```

The CompileHandler receives compilation requests from the frontend, finds the appropriate compiler, and invokes its methods to compile the code and return the results.

Sources: [lib/handlers/compile.ts:126-399](), [static/panes/compiler.ts:144-276]()

## Performance Considerations

BaseCompiler includes several optimizations for performance:

1. **Compilation Caching**: Results are cached to avoid redundant compilations
2. **Execution Queue**: Prevents system overload by queuing compilation requests
3. **Metrics Collection**: Histograms track compilation times for monitoring
4. **Temporary File Management**: Efficiently handles temporary files created during compilation

```mermaid
flowchart LR
    A["Compilation Request"] --> B{"In Cache?"}
    B -- "Yes" --> C["Return Cached Result"]
    B -- "No" --> D["Queue Compilation"]
    D --> E["Execute Compiler"]
    E --> F["Store in Cache"]
    F --> G["Return Result"]
```

Sources: [lib/base-compiler.ts:438-491](), [lib/base-compiler.ts:145-167]()

## Summary

The BaseCompiler class is the foundation of the compilation system in Compiler Explorer. It provides:

1. A common interface for all compiler implementations
2. Execution management with caching
3. Output processing and transformation
4. Integration with the larger Compiler Explorer system
5. Extension points for language-specific behavior

By abstracting common compilation functionality, BaseCompiler allows the system to support dozens of languages and hundreds of compilers while maintaining a consistent user experience.

Sources: [lib/base-compiler.ts:189-1980](), [lib/handlers/compile.ts:126-399]()

---

# Page: Language Support System

# Language Support System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/labeler.yml](.github/labeler.yml)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [etc/config/aws.amazon.properties](etc/config/aws.amazon.properties)
- [etc/config/aws.defaults.properties](etc/config/aws.defaults.properties)
- [lib/base-compiler.ts](lib/base-compiler.ts)
- [lib/compilers/_all.ts](lib/compilers/_all.ts)
- [lib/compilers/argument-parsers.ts](lib/compilers/argument-parsers.ts)
- [lib/compilers/cerberus.ts](lib/compilers/cerberus.ts)
- [lib/compilers/fake-for-test.ts](lib/compilers/fake-for-test.ts)
- [lib/compilers/flang.ts](lib/compilers/flang.ts)
- [lib/compilers/lfortran.ts](lib/compilers/lfortran.ts)
- [lib/handlers/compile.ts](lib/handlers/compile.ts)
- [lib/languages.ts](lib/languages.ts)
- [static/compiler-service.ts](static/compiler-service.ts)
- [static/components.interfaces.ts](static/components.interfaces.ts)
- [static/components.ts](static/components.ts)
- [static/event-map.ts](static/event-map.ts)
- [static/hub.ts](static/hub.ts)
- [static/modes/_all.ts](static/modes/_all.ts)
- [static/multifile-service.ts](static/multifile-service.ts)
- [static/panes/compiler.ts](static/panes/compiler.ts)
- [static/panes/conformance-view.ts](static/panes/conformance-view.ts)
- [static/panes/device-view.ts](static/panes/device-view.ts)
- [static/panes/editor.ts](static/panes/editor.ts)
- [static/panes/executor.ts](static/panes/executor.ts)
- [static/panes/tree.ts](static/panes/tree.ts)
- [types/compilation/compilation.interfaces.ts](types/compilation/compilation.interfaces.ts)
- [types/compiler.interfaces.ts](types/compiler.interfaces.ts)
- [types/languages.interfaces.ts](types/languages.interfaces.ts)
- [views/templates/panes/compiler.pug](views/templates/panes/compiler.pug)
- [views/templates/templates.pug](views/templates/templates.pug)

</details>



The Language Support System in Compiler Explorer manages the registration, configuration, and integration of programming languages throughout the platform. This system provides the foundation for supporting over 60 programming languages with their specific compilers, syntax highlighting, and execution environments.

For information about specific language implementations or compiler backends, see [Specialized Compiler Implementations](#3.3).

## Core Language Support Architecture

The Language Support System consists of several key components that work together to provide comprehensive language support across the application.

```mermaid
flowchart TD
    subgraph "Language Registration"
        LangDefs["Language Definitions<br>(lib/languages.ts)"] --> LangInterfaces["Language Interfaces<br>(types/languages.interfaces.ts)"]
        LangDefs -- "defines" --> LanguageObj["Language Objects<br>id, name, extensions, etc."]
    end
    
    subgraph "Language Integration"
        LanguageObj -- "integrated with" --> CompilerSystem["Compiler System"]
        LanguageObj -- "integrated with" --> EditorSystem["Editor System"]
        LanguageObj -- "integrated with" --> UISystem["UI Components"]
    end
    
    subgraph "Implementation"
        CompilerSystem -- "uses" --> CompilersById["compilersById Map<br>(in CompileHandler)"]
        EditorSystem -- "uses" --> MonacoModes["Monaco Editor Modes<br>(static/modes/)"]
        UISystem -- "uses" --> LangSelectors["Language Selectors<br>(Editor/Compiler panes)"]
    end
    
    CompilersById -- "maps to" --> CompilerImpls["Compiler Implementations<br>(lib/compilers/)"]
    LangSelectors -- "updates" --> AvailableCompilers["Available Compilers"]
    MonacoModes -- "provides" --> SyntaxHighlighting["Syntax Highlighting"]
```

Sources: [lib/languages.ts:44-828](), [types/languages.interfaces.ts:25-143](), [lib/handlers/compile.ts:127-159](), [static/modes/_all.ts:25-72]()

## Language Definition Model

Each language in Compiler Explorer is defined as an object with specific properties that determine how it's handled throughout the system. These definitions are maintained in the `languages.ts` file and follow the `Language` interface.

```mermaid
classDiagram
    class Language {
        id: LanguageKey
        name: string
        monaco: string
        extensions: string[]
        alias: string[]
        formatter: string|null
        supportsExecute: boolean|null
        logoUrl: string|null
        logoUrlDark: string|null
        example: string
        previewFilter: RegExp|null
        monacoDisassembly: string|null
        tooltip: string
        defaultCompiler: string
        digitSeparator: string
    }
    
    Language <|-- C++
    Language <|-- Python
    Language <|-- Rust
    Language <|-- OtherLanguages
    
    note for Language "Core language definition used throughout the system"
```

Sources: [types/languages.interfaces.ts:109-142](), [lib/languages.ts:44-828]()

Here's an example of a language definition for C++:

| Property | Value | Description |
|----------|-------|-------------|
| id | `c++` | Unique identifier |
| name | `C++` | Display name |
| monaco | `cppp` | Monaco editor language mode |
| extensions | `['.cpp', '.cxx', '.h', '.hpp', ...]` | Supported file extensions |
| alias | `['gcc', 'cpp']` | Alternative names |
| logoUrl | `c++.svg` | Language logo |
| formatter | `clangformat` | Code formatter to use |
| digitSeparator | `'` | Character used for digit separation |

Sources: [lib/languages.ts:81-92]()

## Language Registration and Lookup

The system doesn't use a dynamic registration process. Instead, languages are statically defined in the language registry, and various components look them up by ID.

```mermaid
flowchart TD
    LangDefs["Language Definitions<br>(lib/languages.ts)"] -- "imported by" --> CompileHandler["CompileHandler<br>(lib/handlers/compile.ts)"]
    LangDefs -- "imported by" --> EditorUI["Editor UI<br>(static/panes/editor.ts)"]
    LangDefs -- "imported by" --> CompilerUI["Compiler UI<br>(static/panes/compiler.ts)"]
    LangDefs -- "imported by" --> TreeComponent["Tree Component<br>(static/panes/tree.ts)"]
    
    CompileHandler -- "maintains" --> CompilersMap["compilersById Map<br>Map<LanguageKey, Map<string, BaseCompiler>>"]
    EditorUI -- "uses" --> LangSelector["Language Selector<br>(TomSelect)"]
    CompilerUI -- "filters by" --> LangCompilerFilter["Language-specific Compiler Filter"]
    TreeComponent -- "configures" --> MultifileService["MultifileService<br>(static/multifile-service.ts)"]
    
    LangSelector -- "on change" --> EditorUpdate["Update Editor Mode<br>& Available Compilers"]
    CompilersMap -- "used for" --> CompilerLookup["Looking up Compilers<br>for a Language"]
```

Sources: [lib/handlers/compile.ts:127-159](), [static/panes/editor.ts:547-560](), [static/panes/compiler.ts:320-328]()

## Language-Compiler Integration

The `CompileHandler` maintains a mapping of compilers by language ID, which allows efficient lookup of language-specific compilers during compilation.

```mermaid
flowchart TD
    CompileHandler["CompileHandler"] -- "initializes" --> CompilersById["compilersById Map"]
    CompilersById -- "organizes" --> LangCompilers["Compilers by Language"]
    
    subgraph "Compiler Organization"
        LangCompilers -- "contains" --> CppCompilers["C++ Compilers"]
        LangCompilers -- "contains" --> RustCompilers["Rust Compilers"]
        LangCompilers -- "contains" --> PythonCompilers["Python Compilers"] 
        LangCompilers -- "contains" --> OtherCompilers["Other Languages..."]
    end
    
    subgraph "Lookup Process"
        CompileRequest["Compilation Request<br>with language ID"] -- "triggers" --> LookupCompilers["Lookup Compilers<br>for Language"]
        LookupCompilers -- "uses" --> CompilersById
        LookupCompilers -- "finds" --> SpecificCompiler["Language-specific Compiler"]
    end
```

Sources: [lib/handlers/compile.ts:127-135](), [lib/handlers/compile.ts:556-580]()

## Language Selection in UI

The UI components allow users to select languages and update the interface accordingly. The language selection affects available compilers, editor syntax highlighting, and other language-specific features.

```mermaid
flowchart TD
    EditorPane["Editor Pane"] -- "contains" --> LangSelector["Language Selector<br>(TomSelect)"]
    LangSelector -- "on change" --> LangChangeEvent["languageChange Event"]
    
    LangChangeEvent -- "updates" --> EditorMode["Editor Syntax Mode"]
    LangChangeEvent -- "updates" --> CompilerFilter["Available Compilers"]
    LangChangeEvent -- "updates" --> DefaultSettings["Language-specific Settings"]
    
    CompilerPane["Compiler Pane"] -- "listens to" --> LangChangeEvent
    CompilerPane -- "updates" --> CompilerDropdown["Compiler Dropdown<br>with filtered options"]
    
    subgraph "Hub"
        EventHub["Event Hub"] -- "broadcasts" --> LangChangeEvent
    end
    
    LangSelector -- "triggers" --> EventHub
```

Sources: [static/panes/editor.ts:547-560](), [static/panes/editor.ts:245-271](), [static/panes/compiler.ts:320-328]()

## Multifile Project Support

The `MultifileService` handles projects with multiple files, potentially in different languages. It determines the appropriate language for each file based on its extension.

```mermaid
flowchart TD
    Tree["Tree Component"] -- "creates" --> MultifileService["MultifileService"]
    MultifileService -- "manages" --> Files["Multiple Files"]
    
    Files -- "have" --> FileLang["Language IDs<br>based on extension"]
    MultifileService -- "provides" --> LangDetection["getLanguageIdFromFilename()"]
    
    subgraph "File Processing"
        NewFile["New File"] -- "added to" --> Files
        NewFile -- "analyzed by" --> LangDetection
        LangDetection -- "determines" --> DetectedLang["Language ID"]
        DetectedLang -- "assigned to" --> FileConfig["File Configuration"]
    end
    
    MultifileService -- "provides files to" --> CompileRequest["Compilation Request"]
```

Sources: [static/multifile-service.ts:54-142](), [static/multifile-service.ts:108-124]()

## Adding New Language Support

Adding a new language to Compiler Explorer requires several steps:

1. **Define the language** in `lib/languages.ts`
2. **Create compiler implementation(s)** in `lib/compilers/`
3. **Add Monaco editor mode** in `static/modes/`
4. **Update TypeScript interfaces** if needed

```mermaid
flowchart TD
    AddLang["Add Language Definition<br>to lib/languages.ts"] --> UpdateInterfaces["Update LanguageKey<br>in types/languages.interfaces.ts"]
    AddLang --> ImplementCompiler["Implement Compiler<br>in lib/compilers/"]
    AddLang --> AddMonacoMode["Add Monaco Editor Mode<br>in static/modes/"]
    
    ImplementCompiler --> ExportCompiler["Export in lib/compilers/_all.ts"]
    AddMonacoMode --> ImportMode["Import in static/modes/_all.ts"]
    
    UpdateInterfaces --> TestUI["Test UI Integration"]
    ExportCompiler --> TestCompilation["Test Compilation"]
    ImportMode --> TestEditing["Test Editing Experience"]
    
    subgraph "Testing"
        TestUI
        TestCompilation
        TestEditing
    end
```

Sources: [lib/languages.ts:44-828](), [types/languages.interfaces.ts:25-107](), [lib/compilers/_all.ts:25-170](), [static/modes/_all.ts:25-72]()

## Language Support Workflow

When a user interacts with Compiler Explorer, the Language Support System plays a crucial role at multiple stages:

```mermaid
sequenceDiagram
    participant User
    participant Editor as Editor Component
    participant LangSystem as Language Support System
    participant CompilerService
    participant CompileHandler
    
    User->>Editor: Select Language
    Editor->>LangSystem: Request Language Details
    LangSystem->>Editor: Return Language Definition
    Editor->>Editor: Update Syntax Highlighting
    
    Editor->>CompilerService: Request Compatible Compilers
    CompilerService->>LangSystem: Query Compilers for Language
    LangSystem->>CompilerService: Return Language-specific Compilers
    CompilerService->>Editor: Update Available Compilers
    
    User->>Editor: Write Code
    User->>Editor: Request Compilation
    Editor->>CompileHandler: Submit Compilation Request
    CompileHandler->>LangSystem: Get Compiler for Language
    LangSystem->>CompileHandler: Return Language-specific Compiler
    CompileHandler->>CompileHandler: Execute Compilation
    CompileHandler->>Editor: Return Compilation Result
    Editor->>User: Display Result
```

Sources: [static/panes/editor.ts:264-270](), [lib/handlers/compile.ts:556-580](), [static/compiler-service.ts:212-236]()

## Language Support Configuration Files

Languages often require specific configuration files, which are typically stored in the `etc/config/` directory with naming patterns like `{language}.{environment}.properties`. These files define compiler options, default flags, and other language-specific settings.

Sources: [.github/labeler.yml:7-435]()

## Conclusion

The Language Support System in Compiler Explorer provides a flexible framework for supporting a wide range of programming languages. By centralizing language definitions and providing consistent interfaces, it allows for easy extension to new languages while maintaining a coherent user experience across all supported languages.

The system's architecture enables seamless integration between language definitions, compiler implementations, and UI components, creating a cohesive environment for working with multiple programming languages.

---

# Page: Specialized Compiler Implementations

# Specialized Compiler Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/config/assembly.amazon.properties](etc/config/assembly.amazon.properties)
- [etc/config/csharp.amazon.properties](etc/config/csharp.amazon.properties)
- [etc/config/csharp.defaults.properties](etc/config/csharp.defaults.properties)
- [etc/config/cuda.amazon.properties](etc/config/cuda.amazon.properties)
- [etc/config/cuda.gpu.properties](etc/config/cuda.gpu.properties)
- [etc/config/fsharp.amazon.properties](etc/config/fsharp.amazon.properties)
- [etc/config/fsharp.defaults.properties](etc/config/fsharp.defaults.properties)
- [etc/config/il.amazon.properties](etc/config/il.amazon.properties)
- [etc/config/il.defaults.properties](etc/config/il.defaults.properties)
- [etc/config/llvm_mir.amazon.properties](etc/config/llvm_mir.amazon.properties)
- [etc/config/llvm_mir.defaults.properties](etc/config/llvm_mir.defaults.properties)
- [etc/config/tablegen.amazon.properties](etc/config/tablegen.amazon.properties)
- [etc/config/tablegen.defaults.properties](etc/config/tablegen.defaults.properties)
- [etc/config/vb.amazon.properties](etc/config/vb.amazon.properties)
- [etc/config/vb.defaults.properties](etc/config/vb.defaults.properties)
- [examples/csharp/default.cs](examples/csharp/default.cs)
- [examples/fsharp/default.fs](examples/fsharp/default.fs)
- [examples/il/default.il](examples/il/default.il)
- [examples/llvm_mir/default.mir](examples/llvm_mir/default.mir)
- [examples/tablegen/default.td](examples/tablegen/default.td)
- [examples/tablegen/searchable_tables.td](examples/tablegen/searchable_tables.td)
- [examples/vb/default.vb](examples/vb/default.vb)
- [lib/compilers/dotnet.ts](lib/compilers/dotnet.ts)
- [lib/compilers/nvrtc.ts](lib/compilers/nvrtc.ts)
- [lib/compilers/tablegen.ts](lib/compilers/tablegen.ts)
- [static/modes/tablegen-mode.ts](static/modes/tablegen-mode.ts)
- [static/widgets/compiler-overrides.ts](static/widgets/compiler-overrides.ts)
- [types/compilation/compiler-overrides.interfaces.ts](types/compilation/compiler-overrides.interfaces.ts)

</details>



This page documents the specialized compiler implementations within Compiler Explorer that extend the base compiler functionality to support specific languages, tools, and platforms. These specialized compilers handle unique compilation requirements, target architectures, and output formats beyond what a standard compiler implementation can provide. For information on the core BaseCompiler class that these implementations extend, see [BaseCompiler](#3.1).

## Class Hierarchy

The Compiler Explorer codebase follows an inheritance-based approach for specialized compiler implementations. Each specialized compiler extends the core `BaseCompiler` class and overrides specific methods to implement language-specific or platform-specific behavior.

```mermaid
classDiagram
    BaseCompiler <|-- DotNetCompiler
    BaseCompiler <|-- NvrtcCompiler
    BaseCompiler <|-- TableGenCompiler
    BaseCompiler <|-- AssemblyCompiler
    BaseCompiler <|-- FlangCompiler
    BaseCompiler <|-- VCompiler
    BaseCompiler <|-- Dex2OatCompiler
    BaseCompiler <|-- D8Compiler
    
    class BaseCompiler {
        +runCompiler()
        +optionsForFilter()
        +transformToCompilationResult()
        +objdump()
    }
    
    class DotNetCompiler {
        +getCompilerInfo()
        +buildToDll()
        +runCsc()
        +runVbc()
        +runFsc()
        +runIlAsm()
    }
    
    class NvrtcCompiler {
        +optionsForFilter()
        +getArgumentParserClass()
        +isCfgCompiler()
    }
    
    class TableGenCompiler {
        +optionsForFilter()
        +isCfgCompiler()
        +getArgumentParserClass()
        +populatePossibleOverrides()
    }
```

Sources: 
- [lib/compilers/dotnet.ts:45-530]()
- [lib/compilers/nvrtc.ts:38-44]()
- [lib/compilers/tablegen.ts:7-51]()

## .NET Compiler Implementation

The `DotNetCompiler` class is a versatile specialized compiler that supports multiple .NET languages and runtime environments. It integrates with different .NET toolchains to provide comprehensive language support.

### Language Support

The `DotNetCompiler` handles multiple .NET languages through a single implementation, using language-specific methods:

- C# (`csharp`) - Uses the Roslyn compiler (`csc.dll`)
- Visual Basic (`vb`) - Uses the Visual Basic compiler (`vbc.dll`)
- F# (`fsharp`) - Uses the F# compiler (`fsc.dll`)
- .NET Intermediate Language (`il`) - Uses IL Assembler (`ilasm`)

When compiling source code, the appropriate method is selected based on the language:

```mermaid
flowchart TD
    Start["DotNetCompiler.buildToDll()"] --> LanguageCheck["Check language ID"]
    LanguageCheck --> CSharp["this.lang.id == 'csharp'"]
    LanguageCheck --> VB["this.lang.id == 'vb'"]
    LanguageCheck --> FSharp["this.lang.id == 'fsharp'"]
    LanguageCheck --> IL["this.lang.id == 'il'"]
    
    CSharp --> RunCsc["Run Roslyn C# compiler\nthis.runCsc()"]
    VB --> RunVbc["Run Visual Basic compiler\nthis.runVbc()"]
    FSharp --> RunFsc["Run F# compiler\nthis.runFsc()"]
    IL --> RunIlAsm["Run IL Assembler\nthis.runIlAsm()"]
    
    RunCsc --> End["Return CompilationResult"]
    RunVbc --> End
    RunFsc --> End
    RunIlAsm --> End
```

Sources:
- [lib/compilers/dotnet.ts:76-121]()
- [lib/compilers/dotnet.ts:158-225]()
- [lib/compilers/dotnet.ts:297-354]()
- [lib/compilers/dotnet.ts:356-424]()
- [lib/compilers/dotnet.ts:426-492]()
- [lib/compilers/dotnet.ts:494-523]()

### Execution Environments

The .NET compiler supports multiple execution environments through compiler configuration. These environments dictate how the compiled code is processed and executed:

| Environment | Description |
|-------------|-------------|
| CoreCLR | The primary .NET runtime, optimized for cross-platform performance |
| Crossgen2 | Ahead-of-time (AOT) compiler for .NET assemblies |
| Mono | Alternative runtime with broader platform support |
| NativeAOT | Full ahead-of-time compilation to native code |
| ILDasm | .NET Intermediate Language Disassembler |
| ILSpy | .NET decompiler tool |

The compiler differentiates between these environments in the `runCompiler` method:

```mermaid
flowchart TD
    Start["DotNetCompiler.runCompiler()"] --> CheckGroup["Determine compiler.group"]
    
    CheckGroup --> ILDasm["compiler.group == 'dotnetildasm'"]
    CheckGroup --> ILSpy["compiler.group == 'dotnetilspy'"]
    CheckGroup --> CoreRun["compiler.group == 'dotnetcoreclr'"]
    CheckGroup --> IsCrossgen2["compiler.group == 'dotnetcrossgen2'\nor sdkMajorVersion == 6"]
    CheckGroup --> IsAot["compiler.group == 'dotnetnativeaot'"]
    CheckGroup --> IsMono["compiler.group == 'dotnetmono'"]
    
    ILDasm --> SetDiffable["overrideDiffable = true"]
    ILSpy --> SetDisasm["overrideDisasm = true"]
    CoreRun --> EnvSettings["Configure environment variables"]
    IsCrossgen2 --> CrossgenConfig["Configure Crossgen2"]
    IsAot --> AotConfig["Configure Native AOT"]
    IsMono --> MonoConfig["Configure Mono runtime"]
```

Sources:
- [lib/compilers/dotnet.ts:530-584]()
- [etc/config/csharp.defaults.properties:1-41]()
- [etc/config/vb.defaults.properties:1-41]()
- [etc/config/fsharp.defaults.properties:1-41]()
- [etc/config/il.defaults.properties:1-35]()

### Configuration System

The .NET compiler implementation uses a robust configuration system to define different compiler instances:

```mermaid
flowchart LR
    Config["Configuration Files"] --> CSConfig["csharp.amazon.properties"]
    Config --> VBConfig["vb.amazon.properties"]
    Config --> FSConfig["fsharp.amazon.properties"]
    Config --> ILConfig["il.amazon.properties"]
    
    CSConfig --> DotNetCompiler
    VBConfig --> DotNetCompiler
    FSConfig --> DotNetCompiler
    ILConfig --> DotNetCompiler
    
    DotNetCompiler --> RuntimeOptions["Runtime Options:\n- CoreCLR\n- Crossgen2\n- Mono\n- NativeAOT\n- ILDasm\n- ILSpy"]
```

The configuration files define:
- Compiler paths and executables
- Base directory locations
- SDK versions
- Build configurations
- Language versions

Sources:
- [etc/config/csharp.amazon.properties:1-75]()
- [etc/config/vb.amazon.properties:1-75]()
- [etc/config/fsharp.amazon.properties:1-75]()
- [etc/config/il.amazon.properties:1-69]()

## GPU and CUDA Compiler Implementations

Compiler Explorer supports several specialized compilers for GPU programming languages and frameworks, particularly focusing on NVIDIA CUDA and AMD ROCm ecosystems.

### NVRTC Compiler

The NVRTC (NVIDIA Runtime Compilation) compiler extends `BaseCompiler` to provide support for runtime compilation of CUDA code:

```mermaid
classDiagram
    BaseCompiler <|-- NvrtcCompiler
    
    class NvrtcCompiler {
        +static key = "nvrtc"
        +optionsForFilter()
        +getArgumentParserClass()
        +isCfgCompiler()
    }
```

Key features of the NVRTC compiler:
- Runtime compilation of CUDA kernels
- Integration with NVIDIA's nvdisasm tool
- Support for various CUDA versions (11.0 through 12.8)

Sources:
- [lib/compilers/nvrtc.ts:38-44]()
- [etc/config/cuda.amazon.properties:441-496]()

### NVCC and Other GPU Compilers

In addition to NVRTC, Compiler Explorer supports several other GPU compiler types:

| Compiler Type | Description | Group |
|---------------|-------------|-------|
| NVCC | NVIDIA CUDA Compiler | `nvcc` |
| Clang-CUDA | Clang with CUDA support | `cuclang` |
| Clang-HIP | Clang with HIP support for AMD GPUs | `hipclang` |
| PTX Assembler | PTX assembly language processor | `ptxas` |

These compilers are configured through the `cuda.amazon.properties` file, which defines various compiler instances for different versions and configurations.

Sources:
- [etc/config/cuda.amazon.properties:1-440]()
- [etc/config/assembly.amazon.properties:263-397]() (for PTX assembler)

## TableGen Compiler

The TableGen compiler is a specialized compiler for LLVM TableGen files, which are used to define patterns and generate code in the LLVM infrastructure.

```mermaid
classDiagram
    BaseCompiler <|-- TableGenCompiler
    
    class TableGenCompiler {
        +static key = "tablegen"
        +optionsForFilter()
        +isCfgCompiler()
        +getArgumentParserClass()
        +populatePossibleOverrides()
    }
```

Key features of the TableGen compiler:
- Support for different TableGen actions (backends)
- Integration with LLVM's TableGen tool
- Configuration for include paths
- Custom argument parsing through `TableGenParser`

The TableGen compiler supports different actions/backends through compiler overrides:

```mermaid
flowchart TD
    TableGenCompiler --> populatePossibleOverrides
    populatePossibleOverrides --> getPossibleActions["TableGenParser.getPossibleActions()"]
    getPossibleActions --> AddOverride["Add 'action' override with possible backends"]
    AddOverride --> DefaultPrintRecords["Default: --print-records"]
```

Sources:
- [lib/compilers/tablegen.ts:7-51]()
- [etc/config/tablegen.amazon.properties:1-38]()
- [etc/config/tablegen.defaults.properties:1-8]()

## Assembly Language Compilers

Compiler Explorer includes specialized compilers for various assembly languages, each tailored to specific instruction sets and architectures.

```mermaid
flowchart TD
    Assembly["Assembly Compilers"] --> NASM["NASM\nx86/x64"]
    Assembly --> GNUAS["GNU AS\nMulti-architecture"]
    Assembly --> LLVMAS["LLVM MC\nMulti-architecture"]
    Assembly --> PTXAS["PTX Assembler\nGPU"]
    Assembly --> BeebASM["BeebASM\n6502"]
    
    GNUAS --> x86_64["x86-64"]
    GNUAS --> ARM["ARM"]
    GNUAS --> AArch64["AArch64"]
    GNUAS --> RISCV["RISC-V (32/64-bit)"]
```

Each assembly compiler supports different instruction sets and architectures:

| Compiler | Instruction Sets | Key Features |
|----------|------------------|--------------|
| NASM | x86/x64 | Widely used x86 assembler with macro support |
| GNU AS | x86, ARM, AArch64, RISC-V | Multi-architecture GNU assembler |
| LLVM MC | Multiple architectures | LLVM Machine Code assembler |
| PTX Assembler | NVIDIA PTX | Assembler for NVIDIA GPU code |
| BeebASM | 6502 | Specialized for 6502 assembly |

Sources:
- [etc/config/assembly.amazon.properties:1-412]()

## LLVM MIR Compiler

The LLVM MIR (Machine IR) compiler supports compilation of LLVM's machine-level intermediate representation:

```mermaid
flowchart LR
    MIR["LLVM MIR Source"] --> LLCMIR["LLC Compiler\n(LLVM Static Compiler)"]
    LLCMIR --> NativeCode["Native Code"]
```

Key features:
- Support for multiple LLVM versions (3.2 through 20.1.0 and trunk)
- Integration with LLVM's Static Compiler (LLC)
- Specialized for machine-level optimizations

Sources:
- [etc/config/llvm_mir.amazon.properties:1-75]()
- [etc/config/llvm_mir.defaults.properties:1-15]()

## Compiler Overrides System

Many specialized compilers support a system of "overrides" that allow users to customize compiler behavior without modifying the underlying command line. This is particularly important for specialized compilers that have many configuration options.

```mermaid
classDiagram
    class CompilerOverrideType {
        <<enumeration>>
        stdlib
        gcclib
        toolchain
        arch
        env
        edition
        stdver
        action
    }
    
    class CompilerOverridesWidget {
        -popupDomRoot: JQuery
        -envVarsInput: JQuery
        -dropdownButton: JQuery
        -onChangeCallback: Function
        -configured: ConfiguredOverrides
        -compiler: CompilerInfo
        +loadStateFromUI()
        +getEnvOverrides()
    }
```

The TableGen compiler, for example, uses the `action` override type to allow users to select different TableGen backends:

```mermaid
flowchart TD
    TableGenCompiler --> populatePossibleOverrides
    populatePossibleOverrides --> AddAction["Add action override"]
    AddAction --> Actions["Possible Actions:\n--print-records\n--gen-attrs\n--gen-searchable-tables\netc."]
```

Sources:
- [types/compilation/compiler-overrides.interfaces.ts:25-34]()
- [static/widgets/compiler-overrides.ts:59-147]()
- [lib/compilers/tablegen.ts:28-50]()

## Summary

Specialized compiler implementations in Compiler Explorer extend the base compiler functionality to support a wide range of languages, platforms, and tools. Each implementation provides custom behavior while leveraging the common infrastructure provided by the `BaseCompiler` class.

The main specialized compiler categories include:
- .NET compilers for C#, VB, F#, and IL
- GPU compilers for CUDA and HIP
- Assembly language compilers for various architectures
- TableGen compiler for LLVM code generation
- LLVM MIR compiler for machine-level optimizations

These specialized implementations enable Compiler Explorer to support a diverse ecosystem of programming languages and compilation targets, making it a versatile tool for developers across different domains.

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [lib/compilers/v.ts](lib/compilers/v.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [static/colour.ts](static/colour.ts)
- [static/compiler-service.interfaces.ts](static/compiler-service.interfaces.ts)
- [static/event-hub.ts](static/event-hub.ts)
- [static/quick-fixes-handler.ts](static/quick-fixes-handler.ts)
- [static/settings.ts](static/settings.ts)
- [static/sharing.ts](static/sharing.ts)
- [static/themes.ts](static/themes.ts)
- [static/utils.ts](static/utils.ts)
- [static/widgets/alert.ts](static/widgets/alert.ts)
- [static/widgets/site-templates-widget.ts](static/widgets/site-templates-widget.ts)
- [test/static/utils-tests.ts](test/static/utils-tests.ts)
- [views/index.pug](views/index.pug)
- [views/popups/settings.pug](views/popups/settings.pug)
- [views/templates/panes/executor.pug](views/templates/panes/executor.pug)
- [webpack.config.esm.ts](webpack.config.esm.ts)

</details>



This document details the client-side architecture of Compiler Explorer, focusing on the structure and interaction of UI components, the event system, and other frontend concerns. For information about server-side compilation processes, see [Compilation Pipeline](#3) and [BaseCompiler](#3.1).

## Core Technologies

The frontend relies on several key technologies, as defined in `package.json`:

- **Golden Layout (1.5.9)**: Manages UI layout and component containers
- **Monaco Editor (0.49.0)**: Provides code editing capabilities 
- **jQuery (3.7.1)**: Handles DOM manipulation
- **Bootstrap (4.6.2)**: Provides UI components and styling

## Frontend Architecture Overview

```mermaid
flowchart TD
    subgraph "Application Initialization"
        Main["main.ts"]
        Hub["Hub Class"]
        EventHub["EventHub Class"]
        Layout["GoldenLayout"]
    end
    
    subgraph "Core Components"
        Editor["Editor Panes"]
        Compiler["Compiler Panes"]
        Output["Output Views"]
        Settings["Settings"]
        Sharing["Sharing"]
    end
    
    Main --> Hub
    Hub --> EventHub
    Hub --> Layout
    Layout --> |"creates"| Editor
    Layout --> |"creates"| Compiler
    Layout --> |"creates"| Output
    EventHub <--> |"editorChange<br>compileResult"| Editor
    EventHub <--> |"compile<br>compileResult"| Compiler
    EventHub <--> |"compileResult"| Output
    EventHub <--> |"settingsChange"| Settings
    EventHub <--> |"displaySharingPopover"| Sharing
```

Sources: [static/main.ts](), [static/hub.ts](), [static/event-hub.ts]()

## Component System

### Golden Layout Integration

The application is built around Golden Layout, which provides a flexible, resizable grid of components. Each component (editors, compilers, etc.) is registered with Golden Layout and instantiated when needed.

```mermaid
classDiagram
    direction TB
    class Hub {
        +createEventHub()
        +setup(layout)
        +initialise()
        -deferredEmissions
        -deferred: boolean
    }
    
    class EventHub {
        +emit(event, args)
        +on(event, callback)
        +unsubscribe()
        -subscriptions
    }
    
    class GoldenLayout {
        +registerComponent(name, factory)
        +createDragSource(element, config)
        +on(event, callback)
        +root
    }
    
    class EditorPane {
        +monaco: MonacoEditor
        +getCurrentSource()
        +onCompileResult()
    }
    
    class CompilerPane {
        +compiler
        +onCompileResult()
        +setSource()
    }
    
    class Settings {
        +getStoredSettings()
        +setStoredSettings()
        +setSettings()
    }
    
    Hub *-- EventHub : creates
    Hub *-- GoldenLayout : initializes
    GoldenLayout *-- EditorPane : creates
    GoldenLayout *-- CompilerPane : creates
    EventHub -- EditorPane : communicates
    EventHub -- CompilerPane : communicates
    EventHub -- Settings : communicates
```

Sources: [static/hub.ts](), [static/event-hub.ts]()

### Component Types

Compiler Explorer uses several component types:

1. **Editor Panes**: Monaco-powered code editors
2. **Compiler Panes**: Display compilation results
3. **Executor Panes**: Run code and show output
4. **Tree/Multi-file Panes**: Manage multiple files
5. **Specialized Views**: AST, CFG, IR, optimization views

## Event System

The event system is central to Compiler Explorer's architecture, allowing components to communicate without tight coupling.

### EventHub

The `EventHub` class, defined in [static/event-hub.ts:49-92](), facilitates communication:

```typescript
export class EventHub {
    public emit<E extends keyof EventMap>(event: E, ...args: Parameters<EventMap[E]>): void {
        if (this.hub.deferred) {
            this.hub.deferredEmissions.push([event, ...args] as unknown as EventDescriptor);
        } else {
            this.layoutEventHub.emit(event, ...args);
        }
    }

    public on<T extends keyof EventMap, C = any>(event: T, callback: EventMap[T], context?: C): void {
        this.layoutEventHub.on(event, callback, context);
        this.subscriptions.push({evt: event, fn: callback, ctx: context});
    }

    public unsubscribe(): void {
        for (const subscription of this.subscriptions) {
            try {
                this.layoutEventHub.off(subscription.evt, subscription.fn, subscription.ctx);
            } catch (e) {
                // Error handling
            }
        }
        this.subscriptions = [];
    }
}
```

### Common Events

Key events include:

- `editorChange`: Triggered when editor content changes
- `compileResult`: When compilation completes
- `settingsChange`: When user settings are updated
- `themeChange`: When the theme is changed

### Event Flow Example

```mermaid
sequenceDiagram
    participant Editor as "EditorPane"
    participant Hub as "EventHub"
    participant CompSvc as "CompilerService"
    participant CompPane as "CompilerPane"
    
    Editor->>Hub: emit("editorChange", source)
    Hub->>CompSvc: on("editorChange", callback)
    Note over CompSvc: Check if autoCompile enabled
    CompSvc->>CompSvc: compile(source)
    CompSvc->>Hub: emit("compileResult", result)
    Hub->>CompPane: on("compileResult", callback)
    CompPane->>CompPane: updateDisplay(result)
    Hub->>Editor: on("compileResult", callback)
    Editor->>Editor: highlightLines(result)
```

Sources: [static/event-hub.ts]()

## Core UI Components

### Editor Pane

The Editor Pane uses Monaco Editor with features like:

- Syntax highlighting for 50+ languages
- Code completion
- Error highlighting
- Line numbering
- Code folding

### Compiler Pane

The Compiler Pane displays compilation output:

- Assembly code with syntax highlighting
- Compiler warnings and errors
- Source-to-assembly line mappings

### Specialized Panes

Specialized panes include:

- **AST View**: Abstract Syntax Tree visualization
- **CFG View**: Control Flow Graph visualization
- **IR View**: Intermediate Representation display
- **Optimization View**: Shows compiler optimizations

## Settings Management

### Settings System

The Settings system ([static/settings.ts:40-80]()) handles user preferences:

```typescript
export interface SiteSettings {
    autoCloseBrackets: boolean;
    autoCloseQuotes: boolean;
    autoSurround: boolean;
    // Many more settings...
    theme: Themes | undefined;
    useVim: boolean;
    wordWrap: boolean;
}
```

Settings are persisted in local storage:

```typescript
public static getStoredSettings(): SiteSettings {
    return JSON.parse(localStorage.get('settings', '{}'));
}

public static setStoredSettings(newSettings: SiteSettings) {
    localStorage.set('settings', JSON.stringify(newSettings));
}
```

### Settings UI

The settings UI ([views/popups/settings.pug]()) organizes options into categories:

- Colouring
- Site behaviour
- Keybindings
- Editor
- Compilation

## Theming System

### Theme Configuration

The theme system ([static/themes.ts:42-92]()) supports multiple themes:

```typescript
export const themes: Record<Themes, Theme> = {
    default: {
        path: 'default', id: 'default', name: 'Light',
        mainColor: '#f2f2f2', monaco: 'ce',
    },
    dark: {
        path: 'dark', id: 'dark', name: 'Dark',
        mainColor: '#333333', monaco: 'ce-dark',
    },
    // Additional themes...
};
```

### Color Schemes

Color schemes ([static/colour.ts:48-86]()) are used for highlighting related code:

```typescript
export const schemes: ColourSchemeInfo[] = [
    {name: 'rainbow', desc: 'Rainbow 1', count: 12, themes: ['default']},
    {name: 'earth', desc: 'Earth tones (colourblind safe)', 
     count: 9, themes: ['default']},
    // Additional schemes...
];
```

## Sharing Functionality

### URL Serialization

The Sharing system ([static/sharing.ts:346-367]()) serializes the application state into URLs:

```typescript
private static getLinks(config: any, currentBind: LinkType, done: CallableFunction): void {
    const root = window.httpRoot;
    switch (currentBind) {
        case LinkType.Short:
            Sharing.getShortLink(config, root, done);
            return;
        case LinkType.Full:
            done(null, window.location.origin + root + '#' + url.serialiseState(config), false);
            return;
        case LinkType.Embed:
            // Embedding code...
            return;
    }
}
```

### Short Links

Short links are generated by sending the state to the server:

```typescript
private static getShortLink(config: any, root: string, done: CallableFunction): void {
    const useExternalShortener = options.urlShortenService !== 'default';
    const data = JSON.stringify({
        config: useExternalShortener ? url.serialiseState(config) : config,
    });
    $.ajax({
        type: 'POST',
        url: window.location.origin + root + 'api/shortener',
        // ...
        success: (result: any) => {
            done(null, result.url, pushState, true);
        },
        // ...
    });
}
```

## Templates System

The Templates system allows users to save and load predefined layouts.

### Site Templates

Site templates are predefined configurations that users can load:

```typescript
async populateSiteTemplates() {
    const templatesConfig = await this.getTemplates();
    const siteTemplatesList = $('#site-templates-list');
    siteTemplatesList.empty();
    for (const [name, data] of Object.entries(templatesConfig.templates)) {
        siteTemplatesList.append(
            '<li>' +
            `<div class="title" data-data="${data}" data-name="${name}">${escapeHTML(name)}</div>` +
            '</li>',
        );
    }
    // Additional setup...
}
```

### User Templates

Users can save their current layout as a template:

```typescript
saveCurrentAsTemplate() {
    const config = this.layout.toConfig();
    const data = url.serialiseState(config);
    this.alertSystem.enterSomething('Template Name', '', '', {
        yes: name => {
            const userTemplates = JSON.parse(
                localStorage.get('userSiteTemplates', '{}')
            );
            // Save template
            userTemplates[`t${timestamp}`] = {
                title: unwrapString(name),
                data,
            };
            localStorage.set('userSiteTemplates', JSON.stringify(userTemplates));
            this.populateUserTemplates();
        },
    });
}
```

Sources: [static/widgets/site-templates-widget.ts:59-76]()

## Monaco Editor Integration

Monaco Editor is deeply integrated into Compiler Explorer:

### Editor Configuration

Monaco Editor instances are configured with:
- Custom themes matching the site theme
- Language-specific settings
- Syntax highlighting rules
- Key bindings

### Quick Fixes and Code Actions

The system supports quick fixes through Monaco's Code Actions API:

```typescript
export function registerQuickFixesForCompiler(
    compilerId: number,
    editorModel: monaco.editor.ITextModel,
    fixes: monaco.languages.CodeAction[],
): void {
    const item = _.find(registeredQuickFixes, (item: RegisteredQuickFixes): boolean => {
        return item.compilerId === compilerId;
    });

    if (item) {
        item.fixes = fixes;
    } else {
        registeredQuickFixes.push({
            compilerId: compilerId,
            editorModel: editorModel,
            fixes: fixes,
        });
    }
}
```

Sources: [static/quick-fixes-handler.ts:37-55]()

## Navigation and UI Structure

The main UI is structured as follows:

```mermaid
flowchart TD
    Navbar["Navbar (Logo, Menus)"]
    MainContent["Main Content Area (GoldenLayout)"]
    Settings["Settings Dialog"]
    SharingDialog["Sharing Dialog"]
    Templates["Templates Dialog"]
    
    Navbar -->|"Add..." button| MainContent
    Navbar -->|"Settings" button| Settings
    Navbar -->|"Share" button| SharingDialog
    Navbar -->|"Templates" button| Templates
    
    subgraph "MainContent"
        Editor["Editor Panes"]
        Compiler["Compiler Panes"]
        Executor["Executor Panes"]
        SpecializedViews["Specialized Views"]
    end
    
    Settings -->|"Apply settings"| MainContent
```

Sources: [views/index.pug]()

## Bootstrap Process

The application initialization follows these steps:

1. Load the HTML page from the server
2. Execute `main.ts`, which:
   - Loads settings from local storage
   - Initializes the `Hub` object
   - Creates the Golden Layout instance
   - Registers component types
   - Sets up event listeners
   - Either loads a saved state from the URL or creates a default layout
3. Components are created and initialized
4. The application becomes interactive

Sources: [webpack.config.esm.ts:104-105]()

## Conclusion

The Compiler Explorer frontend architecture provides a flexible, component-based system built around Golden Layout, Monaco Editor, and an event-driven communication model. This design enables a rich environment for exploring compilation across many languages.

For information about backend systems, see the related wiki pages on [Compilation Pipeline](#3) and [BaseCompiler](#3.1).

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/sentry.ts](lib/sentry.ts)
- [static/global.ts](static/global.ts)
- [static/main.ts](static/main.ts)
- [static/options.interfaces.ts](static/options.interfaces.ts)
- [static/panes/ast-view.ts](static/panes/ast-view.ts)
- [static/panes/cfg-view.interfaces.ts](static/panes/cfg-view.interfaces.ts)
- [static/panes/cfg-view.ts](static/panes/cfg-view.ts)
- [static/panes/gnatdebug-view.ts](static/panes/gnatdebug-view.ts)
- [static/panes/gnatdebugtree-view.ts](static/panes/gnatdebugtree-view.ts)
- [static/panes/ir-view.ts](static/panes/ir-view.ts)
- [static/panes/opt-view.interfaces.ts](static/panes/opt-view.interfaces.ts)
- [static/panes/opt-view.ts](static/panes/opt-view.ts)
- [static/panes/pane.interfaces.ts](static/panes/pane.interfaces.ts)
- [static/panes/pane.ts](static/panes/pane.ts)
- [static/panes/pp-view.interfaces.ts](static/panes/pp-view.interfaces.ts)
- [static/panes/pp-view.ts](static/panes/pp-view.ts)
- [static/panes/rusthir-view.ts](static/panes/rusthir-view.ts)
- [static/panes/rustmacroexp-view.ts](static/panes/rustmacroexp-view.ts)
- [static/panes/rustmir-view.ts](static/panes/rustmir-view.ts)
- [static/panes/stack-usage-view.ts](static/panes/stack-usage-view.ts)
- [static/sentry.ts](static/sentry.ts)
- [static/styles/explorer.scss](static/styles/explorer.scss)
- [views/index.pug](views/index.pug)
- [views/templates/panes/cfg.pug](views/templates/panes/cfg.pug)
- [views/templates/panes/opt-view.pug](views/templates/panes/opt-view.pug)

</details>



This page documents the frontend UI component architecture in Compiler Explorer, explaining how the different components are structured, interact, and render in the browser. For details on the backend systems that provide data to these components, see [Compilation Pipeline](#3) and [API System](#5).

## Overview

Compiler Explorer's UI is built on a flexible pane-based layout system that allows users to compose different code editors, compilers, and visualizations. The UI is primarily composed of:

1. A layout management system based on GoldenLayout
2. An event-based communication hub that connects components
3. A hierarchy of pane components for different views
4. Monaco editor instances for code editing and display

```mermaid
flowchart TD
    subgraph "Browser Client"
        Hub["Hub"] --- GoldenLayout["Golden Layout"]
        Hub --- EventHub["Event Hub"]
        
        GoldenLayout --- Components["UI Components"]
        EventHub --- Components
        
        Components --> Editors["Editor Panes"]
        Components --> Compilers["Compiler Panes"]
        Components --> Visualizations["Visualization Panes"]
        
        Editors --> MonacoEditor["Monaco Editor Instances"]
        Compilers --> OutputDisplay["Compilation Output Display"]
        Visualizations --> SpecializedViews["Specialized Views (AST, CFG, IR, etc.)"]
    end
```

Sources: [static/main.ts:555-626](), [static/panes/pane.ts:48-69]()

## Hub and Event Communication

The central piece of the UI architecture is the Hub, which provides communication between components via an event system.

```mermaid
classDiagram
    class Hub {
        +layout: GoldenLayout
        +subLangId: string
        +defaultLangId: string
        +init()
        +createEventHub()
        +findParentRowOrColumn()
        +registerCommands()
    }
    
    class EventHub {
        +on(event, callback)
        +emit(event, ...args)
        +unsubscribe()
    }
    
    Hub --> EventHub: creates
    EventHub --> "UIComponents": communicates with
```

The Hub initializes the layout and creates an event hub for components to communicate. When a user interacts with one component (e.g., typing in an editor), events are emitted that other components (e.g., compilers) can listen for and respond to.

Common events include:
- `compileResult` - Emitted when compilation completes
- `compiler` - Emitted when compiler settings change
- `editorChange` - Emitted when editor content changes
- `requestSettings` - Request for current settings

Sources: [static/main.ts:613-626](), [static/panes/pane.ts:186-195]()

## Layout Management with GoldenLayout

Compiler Explorer uses GoldenLayout to manage the arrangement and resizing of components in the UI. The layout configuration defines the structure of panes and their content.

```mermaid
flowchart TD
    subgraph "Golden Layout"
        Root["Layout Root"]
        Row["Row Container"]
        Components["Component Containers"]
        
        Root --> Row
        Row --> Components
        Components --> EditorComponent["Editor Component"]
        Components --> CompilerComponent["Compiler Component"]
        Components --> VisualizationComponent["Visualization Component"]
    end
    
    EditorComponent --> EditorPane["Editor Pane"]
    CompilerComponent --> CompilerPane["Compiler Pane"]
    VisualizationComponent --> VisualizationPane["Visualization Pane (AST, CFG, etc.)"]
```

The layout configuration is serializable and can be saved in URLs for sharing. When the application loads, it attempts to restore the layout from the URL hash or from local storage.

Sources: [static/main.ts:238-371](), [static/main.ts:613-626]()

## Pane Hierarchy

Panes are the building blocks of the UI. The diagram below shows the inheritance hierarchy of pane classes:

```mermaid
classDiagram
    class Pane {
        #compilerInfo: PaneCompilerState
        #container: Container
        #domRoot: JQuery
        #hub: Hub
        #eventHub: EventHub
        +getInitialHTML()
        +registerButtons()
        +registerCallbacks()
        +onCompiler()
        +onCompileResult()
        +close()
        +resize()
    }
    
    class MonacoPane {
        #editor: monaco.editor.IEditor
        #selection: Selection
        #fontScale: FontScale
        +createEditor()
        +registerEditorActions()
    }
    
    Pane <|-- MonacoPane
    
    MonacoPane <|-- Editor
    MonacoPane <|-- Compiler
    MonacoPane <|-- Ir
    MonacoPane <|-- Ast
    MonacoPane <|-- Opt
    MonacoPane <|-- Cfg
    MonacoPane <|-- RustMir
    MonacoPane <|-- PP
    MonacoPane <|-- StackUsage
```

Each pane type implements specific functionality relevant to its purpose:

1. **Base Pane** - Common functionality for all panes (state management, events)
2. **Monaco Pane** - Adds Monaco editor integration
3. **Specialized Panes** - Implement specific views like AST, CFG, IR, etc.

Sources: [static/panes/pane.ts:48-254](), [static/panes/pane.ts:264-392]()

## Pane Implementation Details

### Pane Lifecycle

Each pane follows a consistent lifecycle:

1. **Construction** - Receives hub, container, and state
2. **Initialization** - Sets up DOM, registers events
3. **Event Handling** - Responds to events (compilation, settings changes)
4. **Destruction** - Cleanup when the pane is closed

```mermaid
sequenceDiagram
    participant Layout as GoldenLayout
    participant Pane as Pane Component
    participant EventHub
    participant OtherPanes as Other Panes
    
    Layout->>Pane: create(hub, container, state)
    Pane->>Pane: initializeDefaults()
    Pane->>Pane: registerDynamicElements()
    Pane->>Pane: registerButtons()
    Pane->>EventHub: subscribe to events
    Pane->>EventHub: emit opened event
    
    EventHub->>OtherPanes: notify of new pane
    
    Note over Pane: User interaction
    
    Pane->>EventHub: emit event (e.g., editorChange)
    EventHub->>OtherPanes: notify of event
    OtherPanes->>EventHub: emit response events
    EventHub->>Pane: notify of response events
    
    Note over Pane: When closed
    
    Layout->>Pane: destroy()
    Pane->>EventHub: unsubscribe
    Pane->>EventHub: emit closed event
    Pane->>Pane: cleanup resources
```

Sources: [static/panes/pane.ts:66-90](), [static/panes/pane.ts:186-195](), [static/panes/pane.ts:227-231]()

### MonacoPane Features

MonacoPane extends the base Pane to add Monaco editor integration:

- Editor creation and configuration
- Font scaling
- Selection management
- Editor action registration

The Monaco editor is used in most panes to display code and various compiler outputs with syntax highlighting.

Sources: [static/panes/pane.ts:264-293](), [static/panes/pane.ts:294-326]()

## Specialized Pane Types

Compiler Explorer offers various specialized panes for different visualizations:

### CFG View Pane

Displays the control flow graph of compiled code.

```mermaid
flowchart TD
    subgraph "CFG View"
        FunctionSelector["Function Selector"]
        GraphContainer["Graph Container"]
        Toolbar["Toolbar (Export, Reset View)"]
        
        FunctionSelector --> Graph["Graph Visualization"]
        Graph --> SVGElement["SVG Element"]
        Graph --> BlockContainer["Block Container"]
        
        BlockContainer --> BasicBlocks["Basic Blocks"]
    end
```

The CFG view shows a visual representation of program control flow, with blocks of code connected by edges showing execution paths.

Sources: [static/panes/cfg-view.ts:102-479]()

### IR View Pane

Displays the LLVM Intermediate Representation of the code.

```mermaid
flowchart TD
    subgraph "IR View"
        Options["IR Options (filters, etc.)"]
        MonacoInstance["Monaco Editor"]
        
        Options --> IRDisplay["IR Code Display"]
        MonacoInstance --> IRDisplay
        IRDisplay --> Highlighting["Syntax Highlighting"]
        IRDisplay --> Linking["Source Code Linking"]
    end
```

The IR view shows the LLVM IR code with syntax highlighting and source code linking.

Sources: [static/panes/ir-view.ts:52-84](), [static/panes/ir-view.ts:294-335]()

### AST View Pane

Displays the Abstract Syntax Tree of the source code.

```mermaid
flowchart TD
    subgraph "AST View"
        MonacoInstance["Monaco Editor"]
        
        MonacoInstance --> ASTDisplay["AST Display"]
        ASTDisplay --> Highlighting["Syntax Highlighting"]
        ASTDisplay --> SourceLinking["Source Code Linking"]
    end
```

The AST view shows the compiler's abstract syntax tree representation of the code.

Sources: [static/panes/ast-view.ts:59-84](), [static/panes/ast-view.ts:173-217]()

### Optimization View Pane

Displays compiler optimization remarks.

```mermaid
flowchart TD
    subgraph "Optimization View"
        Filters["Optimization Filters"]
        MonacoInstance["Monaco Editor"]
        
        Filters --> OptDisplay["Optimization Remarks Display"]
        MonacoInstance --> OptDisplay
        OptDisplay --> CategoryHighlighting["Category Highlighting (Missed/Passed)"]
        OptDisplay --> InlineDisplay["Inline with Source"]
    end
```

The optimization view shows compiler optimization remarks inline with the source code, highlighting missed optimization opportunities.

Sources: [static/panes/opt-view.ts:49-82](), [static/panes/opt-view.ts:129-164]()

## UI Component State Management

Each component maintains its own state, which includes:

1. **Compiler Information** - Compiler ID, name, and associated editor
2. **Display Settings** - Font size, wrapping, etc.
3. **View-Specific State** - Selection, filters, etc.

This state is serialized when generating share links, allowing configurations to be perfectly reproduced.

```mermaid
flowchart TD
    subgraph "State Management"
        PaneState["Pane State"]
        CompilerState["Compiler Info State"]
        DisplayState["Display Settings State"]
        ViewState["View-Specific State"]
        
        PaneState --> CompilerState
        PaneState --> DisplayState
        PaneState --> ViewState
        
        PaneState --> Serialization["State Serialization"]
        Serialization --> URL["Share URL"]
        Serialization --> LocalStorage["Local Storage"]
    end
```

Sources: [static/panes/pane.ts:227-254](), [static/panes/pane.ts:264-293]()

## UI Component Communication

Components communicate with each other through the event hub:

```mermaid
sequenceDiagram
    participant Editor
    participant EventHub
    participant Compiler
    participant Visualization

    Editor->>EventHub: emit 'editorChange'
    EventHub->>Compiler: notify 'editorChange'
    Compiler->>Compiler: compile code
    Compiler->>EventHub: emit 'compileResult'
    EventHub->>Visualization: notify 'compileResult'
    Visualization->>Visualization: update display
    Visualization->>EventHub: emit 'selectLine'
    EventHub->>Editor: notify 'selectLine'
    Editor->>Editor: highlight line
```

This event-based architecture allows components to be loosely coupled while still coordinating their behavior.

Sources: [static/panes/pane.ts:186-195](), [static/panes/cfg-view.ts:298-352](), [static/panes/ir-view.ts:298-352]()

## Main Toolbar and UI Controls

The top navigation bar provides various controls for managing the UI:

```mermaid
flowchart LR
    subgraph "Top Navbar"
        Add["Add... Menu"]
        More["More Menu"]
        Templates["Templates"]
        Share["Share Menu"]
        Other["Other Menu"]
    end
    
    Add --> AddEditor["Add Source Editor"]
    Add --> AddDiff["Add Diff View"]
    Add --> AddTree["Add Tree (IDE Mode)"]
    
    More --> Settings["Settings"]
    More --> ResetUI["Reset UI Layout"]
    More --> NewTab["Open in New Tab"]
    More --> History["History"]
    
    Share --> ShortLink["Short Link"]
    Share --> FullLink["Full Link"]
    Share --> Embed["Embed"]
```

The navbar controls allow users to add new components, adjust settings, and share their work.

Sources: [views/index.pug:4-104]()

## Responsive Design

The UI adapts to different screen sizes through responsive design patterns:

1. **Flexible Grid Layout** - GoldenLayout allows resizing and rearranging components
2. **Responsive Components** - Components adapt to their container size
3. **Mobile Considerations** - Special handling for mobile viewports

```mermaid
flowchart TD
    subgraph "Responsive Behavior"
        ScreenSize["Screen Size Changes"]
        
        ScreenSize --> LayoutResize["GoldenLayout Resize"]
        LayoutResize --> PaneResize["Pane Resize Method"]
        PaneResize --> EditorResize["Monaco Editor Resize"]
        
        ScreenSize --> AdaptiveUI["Adaptive UI Elements"]
        AdaptiveUI --> HideableElements["Hideable Elements"]
        AdaptiveUI --> AlternateLayouts["Alternate Layouts"]
    end
```

Sources: [static/styles/explorer.scss:656-686](), [static/panes/pane.ts:295-301]()

## Theme System

Compiler Explorer supports multiple themes (light, dark, etc.) controlled through a Themer class:

```mermaid
classDiagram
    class Themer {
        -eventHub: EventHub
        -currentSettings: SiteSettings
        -onSettingsChange(settings)
        +applyTheme(theme)
    }
    
    Themer --> EventHub: listens to
    Themer --> DOM: applies theme classes
```

Themes affect the entire UI, including editors, panes, and the navbar.

Sources: [static/main.ts:97-121](), [static/styles/explorer.scss:1127-1156]()

## User Settings Interface

User settings are managed through a settings dialog and stored in local storage:

```mermaid
flowchart TD
    SettingsButton["Settings Button"] --> SettingsModal["Settings Modal"]
    SettingsModal --> EditorSettings["Editor Settings"]
    SettingsModal --> CompilerSettings["Compiler Settings"]
    SettingsModal --> UISettings["UI Settings"]
    
    SettingsModal --> ApplySettings["Apply Settings"]
    ApplySettings --> LocalStorage["Store in LocalStorage"]
    ApplySettings --> EventHub["Emit settingsChange Event"]
    EventHub --> Components["Update UI Components"]
```

Settings include editor preferences, default compiler options, and UI behavior settings.

Sources: [static/main.ts:97-121]()

## Component Integration Process

When adding a new visualization or component to Compiler Explorer, developers follow this structure:

1. Create a new specialized pane that extends `Pane` or `MonacoPane`
2. Implement required methods (e.g., `getInitialHTML`, `onCompileResult`)
3. Register event handlers
4. Add the component factory to the components module

This consistent pattern makes it easy to extend the UI with new visualizations.

Sources: [static/panes/cfg-view.ts:102-132](), [static/panes/ir-view.ts:52-88](), [static/panes/ast-view.ts:59-76]()

---

# Page: Pane System

# Pane System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/sentry.ts](lib/sentry.ts)
- [static/global.ts](static/global.ts)
- [static/main.ts](static/main.ts)
- [static/options.interfaces.ts](static/options.interfaces.ts)
- [static/panes/ast-view.ts](static/panes/ast-view.ts)
- [static/panes/cfg-view.interfaces.ts](static/panes/cfg-view.interfaces.ts)
- [static/panes/cfg-view.ts](static/panes/cfg-view.ts)
- [static/panes/gnatdebug-view.ts](static/panes/gnatdebug-view.ts)
- [static/panes/gnatdebugtree-view.ts](static/panes/gnatdebugtree-view.ts)
- [static/panes/ir-view.ts](static/panes/ir-view.ts)
- [static/panes/opt-view.interfaces.ts](static/panes/opt-view.interfaces.ts)
- [static/panes/opt-view.ts](static/panes/opt-view.ts)
- [static/panes/pane.interfaces.ts](static/panes/pane.interfaces.ts)
- [static/panes/pane.ts](static/panes/pane.ts)
- [static/panes/pp-view.interfaces.ts](static/panes/pp-view.interfaces.ts)
- [static/panes/pp-view.ts](static/panes/pp-view.ts)
- [static/panes/rusthir-view.ts](static/panes/rusthir-view.ts)
- [static/panes/rustmacroexp-view.ts](static/panes/rustmacroexp-view.ts)
- [static/panes/rustmir-view.ts](static/panes/rustmir-view.ts)
- [static/panes/stack-usage-view.ts](static/panes/stack-usage-view.ts)
- [static/sentry.ts](static/sentry.ts)
- [static/styles/explorer.scss](static/styles/explorer.scss)
- [views/templates/panes/cfg.pug](views/templates/panes/cfg.pug)
- [views/templates/panes/opt-view.pug](views/templates/panes/opt-view.pug)

</details>



The Pane System in Compiler Explorer is responsible for managing the various output views and editors that make up the user interface. This includes compiler output, assembly, IR, abstract syntax trees, control flow graphs, and other specialized views. It provides a standardized way to create, manage, and coordinate these components, enabling them to communicate and update as the user interacts with the application.

For information about the UI Components themselves, see [UI Components](#4.1).

## Overview of the Pane Architecture

The Pane System is built on top of GoldenLayout, a JavaScript layout manager that handles the arrangement and resizing of components. Each specialized view or editor in Compiler Explorer is implemented as a "pane" that extends from a common base class hierarchy.

```mermaid
classDiagram
    class Pane {
        +compilerInfo
        +container
        +domRoot
        +topBar
        +hideable
        +hub
        +eventHub
        +settings
        +paneRenaming
        +getInitialHTML()
        +registerButtons()
        +registerCallbacks()
        +onCompiler()
        +onCompileResult()
        +close()
        +resize()
    }
    
    class MonacoPane {
        +editor
        +editorDecorations
        +selection
        +fontScale
        +createEditor()
        +registerEditorActions()
        +onDidChangeCursorSelection()
        +sendPrintData()
    }
    
    Pane <|-- MonacoPane
    MonacoPane <|-- Ir
    MonacoPane <|-- Ast
    MonacoPane <|-- Opt
    MonacoPane <|-- PP
    MonacoPane <|-- RustMir
    MonacoPane <|-- RustHir
    Pane <|-- Cfg
    
    class Ir {
        "LLVM IR Viewer"
    }
    class Ast {
        "AST Viewer"
    }
    class Opt {
        "Optimization Viewer"
    }
    class PP {
        "Preprocessor Viewer"
    }
    class RustMir {
        "Rust MIR Viewer"
    }
    class RustHir {
        "Rust HIR Viewer"
    }
    class Cfg {
        "Control Flow Graph Viewer"
    }
```

Sources: [static/panes/pane.ts:47-254](), [static/panes/pane.ts:256-393](), [static/panes/ir-view.ts:52-670](), [static/panes/ast-view.ts:59-346](), [static/panes/opt-view.ts:49-253](), [static/panes/cfg-view.ts:102-694]()

## Base Pane Classes

The Pane System is built around two primary abstract base classes:

1. **Pane**: The foundational class for all views, handling common functionality like layout integration, event handling, and state management.
2. **MonacoPane**: Extends Pane with Monaco editor-specific functionality for views that require code editing or display.

### Pane Base Class

The `Pane` class provides the foundation for all panes in the system. It handles:

- DOM element initialization and management
- Lifecycle events (create, resize, destroy)
- Event hub registration and subscription
- Compiler interaction
- State persistence

```typescript
export abstract class Pane<S> {
    // Core properties for all panes
    compilerInfo: PaneCompilerState;
    container: Container;
    domRoot: JQuery;
    topBar: JQuery;
    hideable: JQuery;
    protected hub: Hub;
    eventHub: EventHub;
    settings: SiteSettings;
    paneRenaming: PaneRenaming;
    
    // Key methods that must be implemented
    abstract getInitialHTML(): string;
    abstract getDefaultPaneName(): string;
    abstract onCompiler(...): void;
    abstract onCompileResult(...): void;
    abstract close(): void;
    abstract resize(): void;
}
```

Sources: [static/panes/pane.ts:47-65](), [static/panes/pane.ts:149-253]()

### MonacoPane Base Class

The `MonacoPane` class extends `Pane` to provide functionality for panes that use Monaco editor for code display or editing:

```typescript
export abstract class MonacoPane<E extends monaco.editor.IEditor, S> extends Pane<S> {
    editor: E;
    editorDecorations: monaco.editor.IEditorDecorationsCollection;
    selection: monaco.Selection | undefined;
    fontScale: FontScale;
    
    // Monaco-specific methods
    abstract createEditor(editorRoot: HTMLElement): void;
    registerEditorActions(): void;
    protected onDidChangeCursorSelection(event: monaco.editor.ICursorSelectionChangedEvent): void;
    abstract getPrintName(): string;
}
```

Sources: [static/panes/pane.ts:264-293](), [static/panes/pane.ts:314-392]()

## Pane Lifecycle

Understanding how panes are created, initialized, and destroyed is crucial to working with the pane system.

```mermaid
sequenceDiagram
    participant L as Layout/Container
    participant P as New Pane Instance
    participant EH as EventHub
    participant C as Compiler
    
    L->>+P: create(hub, container, state)
    P->>P: constructor
    P->>P: getInitialHTML()
    P->>P: initializeDefaults()
    P->>P: initializeProperties()
    P->>P: registerDynamicElements()
    P->>P: registerButtons()
    P->>P: registerCallbacks()
    P-->>EH: Subscribe to events
    P-->>EH: Emit 'viewOpened' event
    
    EH-->>C: Forward 'viewOpened' event
    C-->>EH: Emit 'compiler' event
    EH-->>P: Forward 'compiler' event
    P->>P: onCompiler()
    
    C-->>EH: Emit 'compileResult' event
    EH-->>P: Forward 'compileResult' event
    P->>P: onCompileResult()
    
    L->>P: resize()
    P->>P: resize() implementation
    
    L->>P: destroy()
    P->>P: close()
    P-->>EH: Unsubscribe from events
    P-->>EH: Emit 'viewClosed' event
    P->>-L: Cleanup complete
```

Sources: [static/panes/pane.ts:67-90](), [static/panes/pane.ts:186-195](), [static/panes/pane.ts:227-248]()

## Event Communication

Panes communicate with each other and with the compiler through the `EventHub`, which provides a publish-subscribe mechanism. This enables decoupled communication between components.

```mermaid
flowchart TD
    subgraph "Event Hub System"
        EH["EventHub"]
        
        EP["Editor Pane"] -->|"editorChange"| EH
        CP["Compiler Pane"] -->|"compilerChange"| EH
        
        EH -->|"compileResult"| VPs["Viewer Panes"]
        EH -->|"editorLinkLine"| EP
        EH -->|"panesLinkLine"| VPs
        
        C["Compiler Service"] -->|"compileResult"| EH
    end
    
    subgraph "Pane Instances"
        VPs -->|"display"| UI["User Interface"]
        EP -->|"display"| UI
        CP -->|"display"| UI
    end
```

Common events include:
- `compileResult`: Emitted when compilation finishes
- `compiler`: Emitted when compiler settings change
- `editorLinkLine`: Highlights a line in the editor
- `panesLinkLine`: Highlights related lines in other panes
- `viewOpened`/`viewClosed`: Lifecycle events for panes

Sources: [static/panes/pane.ts:186-195](), [static/panes/ir-view.ts:281-297](), [static/panes/ast-view.ts:80-102]()

## Specialized Pane Types

Compiler Explorer implements various specialized panes that extend from the base classes. Here are some of the most important ones:

### LLVM IR Viewer (Ir)

Displays LLVM Intermediate Representation code:

```typescript
export class Ir extends MonacoPane<monaco.editor.IStandaloneCodeEditor, IrState> {
    // Specialized methods for displaying IR code
    showIrResults(result: any): void;
    tryApplyIrColours(): void;
    onMouseMove(e: monaco.editor.IEditorMouseEvent): Promise<void>;
}
```

Sources: [static/panes/ir-view.ts:52-670]()

### AST Viewer (Ast)

Displays the Abstract Syntax Tree:

```typescript
export class Ast extends MonacoPane<monaco.editor.IStandaloneCodeEditor, AstState> {
    // Specialized methods for displaying AST
    showAstResults(results: any): void;
    tryApplyAstColours(): void;
    onMouseMove(e: monaco.editor.IEditorMouseEvent): void;
}
```

Sources: [static/panes/ast-view.ts:59-346]()

### Control Flow Graph Viewer (Cfg)

Displays control flow graphs:

```typescript
export class Cfg extends Pane<CfgState> {
    // Specialized methods for displaying CFG
    createBasicBlocks(fn: CfgDescriptor): Promise<void>;
    drawEdges(): void;
    applyLayout(): void;
    selectFunction(name: string | null): Promise<void>;
}
```

Sources: [static/panes/cfg-view.ts:102-694]()

### Optimization Viewer (Opt)

Displays compiler optimization remarks:

```typescript
export class Opt extends MonacoPane<monaco.editor.IStandaloneCodeEditor, OptState> {
    // Specialized methods for displaying optimization remarks
    showOptRemarks(): void;
}
```

Sources: [static/panes/opt-view.ts:49-253]()

## Creating a New Pane

To create a new pane type in the Compiler Explorer, you would typically:

1. Create a new TypeScript file in the `static/panes/` directory
2. Define an interface for the pane's state
3. Create a new class that extends `Pane` or `MonacoPane`
4. Implement the required abstract methods
5. Register the pane in the components system

Here's a simplified example structure:

```typescript
// Example of creating a new pane
export class NewPane extends MonacoPane<monaco.editor.IStandaloneCodeEditor, NewPaneState> {
    // Constructor
    constructor(hub: Hub, container: Container, state: NewPaneState & MonacoPaneState) {
        super(hub, container, state);
        // Initialization code
    }
    
    // Required abstract methods
    override getInitialHTML(): string {
        return $('#newpane-template').html();
    }
    
    override createEditor(editorRoot: HTMLElement): void {
        this.editor = monaco.editor.create(
            editorRoot,
            extendConfig({
                // Editor configuration
            })
        );
    }
    
    override getDefaultPaneName(): string {
        return 'New Pane';
    }
    
    override getPrintName() {
        return 'New Pane Output';
    }
    
    // Event handlers
    override onCompileResult(compilerId: number, compiler: CompilerInfo, result: CompilationResult): void {
        // Handle compilation results
    }
    
    override onCompiler(compilerId: number, compiler: CompilerInfo, options: string, editorId: number, treeId: number): void {
        // Handle compiler changes
    }
    
    override close(): void {
        this.eventHub.unsubscribe();
        this.eventHub.emit('newPaneClosed', this.compilerInfo.compilerId);
        this.editor.dispose();
    }
}
```

## Integration with GoldenLayout

The Pane System is built on top of GoldenLayout, which manages the layout of the UI. Each pane is contained within a GoldenLayout container.

```mermaid
flowchart TB
    subgraph "GoldenLayout"
        Root["Root Container"]
        Row["Row Container"]
        Col1["Column Container"]
        Col2["Column Container"]
        
        Root -->|"contains"| Row
        Row -->|"contains"| Col1
        Row -->|"contains"| Col2
        
        Col1 -->|"contains"| EP["Editor Pane"]
        Col2 -->|"contains"| CP["Compiler Pane"]
        Col2 -->|"contains"| VP["Viewer Pane"]
    end
    
    subgraph "Layout Management"
        GL["GoldenLayout Manager"]
        GL -->|"manages"| Root
        User -->|"interacts"| GL
        GL -->|"creates"| Panes["Pane Instances"]
    end
```

Key points about GoldenLayout integration:
- Each pane is wrapped in a GoldenLayout container
- The container provides resize and close events
- Panes can be dragged, resized, maximized, and closed
- Layout state is serialized and can be restored

Sources: [static/main.ts:615-627](), [static/panes/pane.ts:67-73]()

## State Management

Panes maintain their state, which includes:
- Compiler information
- Editor selections and settings
- View-specific settings
- Layout information

This state is:
1. Saved when the layout is serialized
2. Restored when the layout is deserialized
3. Used to maintain view continuity across sessions

```typescript
// Example of state management in panes
override getCurrentState() {
    return {
        id: this.compilerInfo.compilerId,
        compilerName: this.compilerInfo.compilerName,
        editorid: this.compilerInfo.editorId,
        treeid: this.compilerInfo.treeId,
        // Additional state specific to this pane type
    };
}
```

Sources: [static/panes/pane.ts:238-251](), [static/panes/ir-view.ts:213-221]()

## Conclusion

The Pane System provides a flexible and extendable framework for adding different views to the Compiler Explorer. Its class hierarchy, event system, and integration with GoldenLayout allow for a modular approach to UI development.

By understanding the pane system, developers can:
- Create new specialized views
- Enhance existing views
- Understand how the UI components communicate
- Modify the layout and behavior of the application

The separation of concerns, with base classes handling common functionality and specialized classes implementing specific features, allows for code reuse and maintainability across the diverse set of views needed in a complex application like Compiler Explorer.

---

# Page: Settings and Sharing

# Settings and Sharing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.ts](app.ts)
- [lib/formatting-service.ts](lib/formatting-service.ts)
- [lib/handlers/api.ts](lib/handlers/api.ts)
- [lib/handlers/api/formatting-controller.ts](lib/handlers/api/formatting-controller.ts)
- [lib/handlers/api/noscript-controller.ts](lib/handlers/api/noscript-controller.ts)
- [lib/handlers/middleware.ts](lib/handlers/middleware.ts)
- [lib/handlers/noscript.ts](lib/handlers/noscript.ts)
- [lib/handlers/route-api.ts](lib/handlers/route-api.ts)
- [static/colour.ts](static/colour.ts)
- [static/compiler-service.interfaces.ts](static/compiler-service.interfaces.ts)
- [static/event-hub.ts](static/event-hub.ts)
- [static/settings.ts](static/settings.ts)
- [static/sharing.ts](static/sharing.ts)
- [static/themes.ts](static/themes.ts)
- [static/utils.ts](static/utils.ts)
- [static/widgets/alert.ts](static/widgets/alert.ts)
- [static/widgets/site-templates-widget.ts](static/widgets/site-templates-widget.ts)
- [test/compilation-env.ts](test/compilation-env.ts)
- [test/handlers/api-tests.ts](test/handlers/api-tests.ts)
- [test/handlers/api/formatting-controller.tests.ts](test/handlers/api/formatting-controller.tests.ts)
- [test/handlers/compile-tests.ts](test/handlers/compile-tests.ts)
- [test/static/utils-tests.ts](test/static/utils-tests.ts)
- [views/popups/settings.pug](views/popups/settings.pug)
- [views/templates/panes/executor.pug](views/templates/panes/executor.pug)

</details>



This page documents the settings management system and code sharing functionality in Compiler Explorer. These features allow users to personalize their experience and share their work with others. For information about UI components and layout, see [Frontend Architecture](#4) and [Pane System](#4.2).

## Settings System

Compiler Explorer provides extensive configuration options for users to personalize their experience. These settings are stored in the browser's local storage and are not included as part of shared URLs.

### Settings Architecture

```mermaid
flowchart TD
    subgraph "Client Side"
        User["User"]
        SettingsUI["Settings Modal UI"]
        StoreSettings["Settings.setStoredSettings()"]
        GetSettings["Settings.getStoredSettings()"]
        LocalStorage["localStorage (browser)"]
        EventHub["EventHub (settingsChange event)"]
        Components["UI Components"]
    end

    User --> |"Opens settings dialog"| SettingsUI
    SettingsUI --> |"User changes settings"| StoreSettings
    StoreSettings --> |"JSON.stringify(settings)"| LocalStorage
    LocalStorage --> |"JSON.parse(settings)"| GetSettings
    GetSettings --> |"Applied on startup"| Components
    StoreSettings --> |"Emits event"| EventHub
    EventHub --> |"Notifies components"| Components

    class User,SettingsUI,Components,LocalStorage,EventHub emphasis
```

Sources: [static/settings.ts:239-245](static/settings.ts:239-245), [static/settings.ts:214-268](static/settings.ts:214-268)

The settings system is comprised of several key components:

1. **Settings Class**: Manages user preferences, handles UI interactions, and stores settings in local storage
2. **Settings Modal**: UI interface for users to modify settings (defined in Pug templates)
3. **Event System**: Propagates settings changes to various components via the EventHub

### Available Settings Categories

The settings dialog is organized into tabs, each containing related settings:

| Tab | Description | Key Settings |
|-----|-------------|-------------|
| Colouring | Visual appearance | Theme, color schemes, line highlighting |
| Site behaviour | General behavior | Default language, tab management |
| Keybindings | Keyboard shortcuts | Vim mode, Ctrl+S behavior, sharing options |
| Editor | Editor preferences | Font, auto-completion, indentation, minimap |
| Compilation | Compilation options | Auto-compile, delay settings, formatting |

Sources: [views/popups/settings.pug:32-114](views/popups/settings.pug:32-114)

### Settings Storage

Settings are stored in browser `localStorage` using a standard getter/setter interface:

```mermaid
classDiagram
    class Settings {
        -settingsObjs: BaseSetting[]
        -eventHub: EventHub
        -defaultDelayAfterChange: number
        +static getStoredSettings(): SiteSettings
        +static setStoredSettings(newSettings): void
        +setSettings(newSettings): void
        -onUiChange(): void
        -onSettingsChange(settings): void
    }

    class SiteSettings {
        +autoCloseBrackets: boolean
        +theme: string
        +tabWidth: number
        +colourScheme: string
        +compileOnChange: boolean
        +delayAfterChange: number
        +formatOnCompile: boolean
        ... (other settings)
    }

    Settings --> SiteSettings: manages
```

Sources: [static/settings.ts:40-80](static/settings.ts:40-80), [static/settings.ts:239-245](static/settings.ts:239-245)

### Settings UI Implementation

The settings modal is implemented as a series of UI elements, each backed by a `BaseSetting` class that handles:

1. Getting/setting values from/to the UI element
2. Converting between UI representation and storage format
3. Responding to UI events

```mermaid
classDiagram
    class BaseSetting {
        +elem: JQuery
        +name: string
        +getUi(): any
        +putUi(value): void
    }
    
    BaseSetting <|-- Checkbox
    BaseSetting <|-- Select
    BaseSetting <|-- Slider
    BaseSetting <|-- Numeric
    BaseSetting <|-- Textbox
    
    class Select {
        +constructor(elem, name, populate)
        +putUi(value): void
    }
    
    class Checkbox {
        +getUi(): boolean
        +putUi(value): void
    }
    
    class Slider {
        -formatter
        -display
        +updateDisplay(): void
    }
```

Sources: [static/settings.ts:82-204](static/settings.ts:82-204)

### Theme System

Themes are a particularly important part of the settings system, with special handling for theme switching and color scheme compatibility:

```mermaid
flowchart TD
    ThemeSelect["Theme Selection"]
    ColourSchemeSelect["Colour Scheme Selection"]
    SchemeFilter["Filter compatible schemes"]
    ApplyTheme["setTheme()"]
    Monaco["Monaco Editor theme"]
    HTML["HTML data-theme attribute"]
    Meta["meta-theme content"]
    Emit["emit('resize')"]

    ThemeSelect --> |"onChange"| SchemeFilter
    ThemeSelect --> |"onChange"| ApplyTheme
    SchemeFilter --> |"Update options"| ColourSchemeSelect
    ApplyTheme --> Monaco
    ApplyTheme --> HTML
    ApplyTheme --> Meta
    ApplyTheme --> Emit
```

Sources: [static/themes.ts:544-592](static/themes.ts:544-592), [static/settings.ts:444-533](static/settings.ts:444-533)

## Sharing System

Compiler Explorer provides robust functionality for sharing code snippets and configurations with others.

### Sharing Architecture

```mermaid
flowchart TD
    subgraph "Client Side"
        User["User"]
        SharingUI["Sharing UI"]
        SharingClass["Sharing class"]
        Layout["GoldenLayout config"]
        ClipboardAPI["Navigator Clipboard API"]
        ShareAction["Share Action (button click)"]
    end

    subgraph "Server Side"
        ShortenerAPI["API: /api/shortener"]
        ShortLinkStore["Storage Handler (S3/Local)"]
        StoredConfig["Stored Configuration"]
        ExpandHandler["Handler: /z/:id (expands shortlinks)"]
    end

    User --> |"Initiates share"| ShareAction
    ShareAction --> |"Invokes"| SharingClass
    SharingClass --> |"Extracts config"| Layout
    SharingClass --> |"For short links"| ShortenerAPI
    ShortenerAPI --> |"Stores"| ShortLinkStore
    ShortLinkStore --> StoredConfig
    SharingClass --> |"Copies to clipboard"| ClipboardAPI
    SharingClass --> |"Opens modal"| SharingUI
    User --> |"Visits shared link"| ExpandHandler
    ExpandHandler --> |"Retrieves"| ShortLinkStore
    ShortLinkStore --> |"Returns"| ExpandHandler
    ExpandHandler --> |"Renders"| Layout

    class User,SharingUI,SharingClass,ShortenerAPI,ShortLinkStore emphasis
```

Sources: [static/sharing.ts:86-144](static/sharing.ts:86-144), [lib/handlers/route-api.ts:97-104](lib/handlers/route-api.ts:97-104)

### Link Types

Compiler Explorer supports three types of sharing links:

| Link Type | Description | Implementation |
|-----------|-------------|----------------|
| Short Link | Shortened URL generated by the server | Stores config on server with unique ID |
| Full Link | Complete URL containing all state in the URL | Serializes state into URL hash |
| Embed | HTML snippet for embedding in other sites | Creates iframe with necessary parameters |

Sources: [static/sharing.ts:40-44](static/sharing.ts:40-44), [static/sharing.ts:346-367](static/sharing.ts:346-367)

### Sharing Workflow

The process of creating and using shared links follows this sequence:

1. User initiates sharing (via button or keyboard shortcut)
2. The current layout configuration is extracted
3. Based on the link type:
   - Short link: Configuration sent to server, gets unique ID
   - Full link: Configuration serialized into URL hash
   - Embed: HTML iframe code generated
4. Link/code is copied to clipboard or displayed in modal
5. When visiting a shared link, the server:
   - Retrieves stored configuration by ID (for short links)
   - Parses URL hash (for full links)
   - Renders the compiler explorer with the restored configuration

### Sharing Implementation Details

```mermaid
classDiagram
    class Sharing {
        -layout: GoldenLayout
        -lastState: any
        -share: JQuery
        -settings: SiteSettings
        -clippyButton: ClipboardJS
        +constructor(layout)
        -initButtons(): void
        -onStateChanged(): void
        -getLinkOfType(type): Promise<string>
        -copyLinkTypeToClipboard(type): void
        -openShareModalForType(type): void
        +static getLinks(config, type, done): void
        +static getShortLink(config, root, done): void
        +static getEmbeddedHtml(config, root, isReadOnly, options): string
    }

    class RouteAPI {
        -router: express.Router
        -renderGoldenLayout: any
        -storageHandler: StorageBase
        -apiHandler: ApiHandler
        +InitializeRoutes(): void
        +storedStateHandler(req, res, next): void
        +unstoredStateHandler(req, res): void
        -getMetaDataFromLink(req, link, config): ShortLinkMetaData
    }

    class ShortLinkMetaData {
        +ogDescription?: string
        +ogAuthor?: string
        +ogTitle?: string
        +ogCreated?: Date
    }

    Sharing --> "1" LinkType: uses
    RouteAPI --> "1" ShortLinkMetaData: creates
```

Sources: [static/sharing.ts:86-471](static/sharing.ts:86-471), [lib/handlers/route-api.ts:60-65](lib/handlers/route-api.ts:60-65)

### Server-Side Sharing Routes

The server implements several routes to handle shared links:

| Route | Description | Handler |
|-------|-------------|---------|
| `/api/shortener` | Creates short links | `ShortLinkController` |
| `/z/:id` | Expands short links | `storedStateHandler` |
| `/z/:id/code/:session` | Retrieves code from short link | `storedCodeHandler` |
| `/clientstate/:clientstatebase64` | Handles client state embedded in URL | `unstoredStateHandler` |

Sources: [lib/handlers/route-api.ts:96-103](lib/handlers/route-api.ts:96-103)

### Social Media Integration

Compiler Explorer facilitates sharing to various social media platforms:

```mermaid
flowchart TD
    SocialSharing["Social Sharing"]
    Twitter["Twitter"]
    Bluesky["Bluesky"]
    Reddit["Reddit"]
    
    SocialSharing --> |"Share via"| Twitter
    SocialSharing --> |"Share via"| Bluesky
    SocialSharing --> |"Share via"| Reddit
```

Sources: [static/sharing.ts:46-84](static/sharing.ts:46-84)

## Integration Between Settings and Sharing

```mermaid
flowchart LR
    User["User"]
    Settings["Settings System"]
    LocalStorage["Local Storage"]
    SharingSystem["Sharing System"]
    SharingSettings["Sharing-related Settings"]
    ServerAPI["Server API"]
    
    User --> Settings
    Settings --> LocalStorage
    Settings --> SharingSettings
    SharingSettings --> |"Configures"| SharingSystem
    SharingSystem --> ServerAPI
    
    subgraph "Sharing-specific Settings"
        EnableCtrlS["enableCtrlS setting"]
        EnableSharingPopover["enableSharingPopover setting"]
    end
    
    SharingSettings --- EnableCtrlS
    SharingSettings --- EnableSharingPopover
```

Important integration points between settings and sharing:

1. **Keyboard shortcut settings**: The `enableCtrlS` setting determines whether Ctrl+S creates a short link or saves to a local file
2. **Sharing popover settings**: The `enableSharingPopover` setting controls whether a dialog appears when creating a short link
3. **State preservation**: When using multiple tabs, settings can control whether full links are automatically created to preserve state

Sources: [static/settings.ts:283-297](static/settings.ts:283-297), [static/sharing.ts:107-144](static/sharing.ts:107-144)

## Conclusion

The settings and sharing systems in Compiler Explorer provide users with flexibility to customize their experience and collaborate with others. The settings system offers extensive configuration options stored locally in the browser, while the sharing system enables users to generate various types of links and embed codes for sharing their work.

These systems are well-integrated, with certain settings directly impacting the sharing behavior. Together, they enhance the user experience by providing personalization options and facilitating collaboration.

---

# Page: API System

# API System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.ts](app.ts)
- [docs/API.md](docs/API.md)
- [docs/AboutLibraryPaths.md](docs/AboutLibraryPaths.md)
- [docs/AddingACompiler.md](docs/AddingACompiler.md)
- [docs/AddingALanguage.md](docs/AddingALanguage.md)
- [docs/AddingALibrary.md](docs/AddingALibrary.md)
- [docs/WindowsLocal.properties](docs/WindowsLocal.properties)
- [docs/WindowsNative.md](docs/WindowsNative.md)
- [docs/WindowsSubsystemForLinux.md](docs/WindowsSubsystemForLinux.md)
- [docs/internal/FrontendTesting.md](docs/internal/FrontendTesting.md)
- [etc/scripts/disasms/dis_all.py](etc/scripts/disasms/dis_all.py)
- [etc/scripts/disasms/disasm.rb](etc/scripts/disasms/disasm.rb)
- [lib/compilers/ewarm.ts](lib/compilers/ewarm.ts)
- [lib/compilers/ewavr.ts](lib/compilers/ewavr.ts)
- [lib/compilers/wsl-vc.ts](lib/compilers/wsl-vc.ts)
- [lib/formatting-service.ts](lib/formatting-service.ts)
- [lib/handlers/api.ts](lib/handlers/api.ts)
- [lib/handlers/api/formatting-controller.ts](lib/handlers/api/formatting-controller.ts)
- [lib/handlers/api/noscript-controller.ts](lib/handlers/api/noscript-controller.ts)
- [lib/handlers/middleware.ts](lib/handlers/middleware.ts)
- [lib/handlers/noscript.ts](lib/handlers/noscript.ts)
- [lib/handlers/route-api.ts](lib/handlers/route-api.ts)
- [test/compilation-env.ts](test/compilation-env.ts)
- [test/handlers/api-tests.ts](test/handlers/api-tests.ts)
- [test/handlers/api/formatting-controller.tests.ts](test/handlers/api/formatting-controller.tests.ts)
- [test/handlers/compile-tests.ts](test/handlers/compile-tests.ts)

</details>



This document describes the RESTful API system in Compiler Explorer that enables external tools and applications to interact with the compilation capabilities. The API allows programmatic access to list compilers, languages, and libraries, as well as to compile code and retrieve the resulting assembly or execution output.

## API Architecture Overview

The API system is built on Express.js and consists of several handler classes that process different types of requests. The main components include the `ApiHandler` class that manages core API endpoints, the `RouteAPI` class that handles URL shortening and state-related routes, and specialized controllers for features like code formatting and assembly documentation.

```mermaid
graph TD
    subgraph "Client Applications"
        Client["External Client"]
        Browser["Web Browser"]
    end
    
    subgraph "API Layer"
        ApiHandler["ApiHandler"]
        RouteAPI["RouteAPI"]
        Controllers["Specialized Controllers"]
    end
    
    subgraph "Core Services"
        CompileHandler["CompileHandler"]
        StorageHandler["StorageHandler"]
        FormattingService["FormattingService"]
    end
    
    Client -->|"HTTP Requests"| ApiHandler
    Browser -->|"HTTP Requests"| RouteAPI
    
    ApiHandler -->|"Routes requests to"| CompileHandler
    ApiHandler -->|"Uses"| StorageHandler
    
    Controllers -->|"Includes"| FormattingController["FormattingController"]
    Controllers -->|"Includes"| AssemblyDocController["AssemblyDocumentationController"]
    Controllers -->|"Includes"| NoScriptController["NoScriptController"]
    
    FormattingController -->|"Uses"| FormattingService
    
    RouteAPI -->|"References"| ApiHandler
    RouteAPI -->|"Uses"| StorageHandler
```

Sources: [lib/handlers/api.ts:1-330](), [lib/handlers/route-api.ts:1-336](), [app.ts:854-858]()

## API Endpoints

The API provides the following primary endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/languages` | GET | Returns a list of supported languages |
| `/api/compilers` | GET | Returns a list of available compilers |
| `/api/compilers/:language` | GET | Returns compilers for a specific language |
| `/api/libraries/:language` | GET | Returns libraries for a specific language |
| `/api/libraries` | GET | Returns all available libraries |
| `/api/compiler/:compiler/compile` | POST | Compiles code with specified compiler |
| `/api/compiler/:compiler/cmake` | POST | Handles CMake builds |
| `/api/format/:tool` | POST | Formats code using specified formatter |
| `/api/formats` | GET | Returns available code formatters |
| `/api/asm/:instructionSet/:opcode` | GET | Returns documentation for an instruction |
| `/api/shortener` | POST | Creates a shortlink for a configuration |
| `/api/shortlinkinfo/:id` | GET | Returns information about a shortlink |
| `/api/popularArguments/:compiler` | GET/POST | Returns popular arguments for a compiler |
| `/api/optimizationArguments/:compiler` | GET/POST | Returns optimization arguments for a compiler |
| `/api/version` | GET | Returns the git release name |
| `/api/releaseBuild` | GET | Returns the release build number |

Sources: [docs/API.md:10-229](), [lib/handlers/api.ts:81-129]()

## API Request Flow

The following diagram illustrates the flow of a compilation request through the API system:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant ExpressRouter as "Express Router"
    participant ApiHandler as "ApiHandler"
    participant CompileHandler as "CompileHandler"
    participant CompilationEnv as "CompilationEnvironment"
    participant Compiler as "Specific Compiler"
    
    Client->>ExpressRouter: POST /api/compiler/:id/compile
    ExpressRouter->>ApiHandler: Route to API handler
    ApiHandler->>CompileHandler: Forward compilation request
    CompileHandler->>CompilationEnv: Create compilation job
    CompilationEnv->>Compiler: Execute compiler
    Compiler-->>CompilationEnv: Return compilation results
    CompilationEnv-->>CompileHandler: Process results
    CompileHandler-->>ApiHandler: Format response
    ApiHandler-->>ExpressRouter: Send response
    ExpressRouter-->>Client: HTTP Response
```

Sources: [lib/handlers/api.ts:63-102](), [lib/handlers/compile.js]()

## Request and Response Formats

The API supports both JSON and text-based requests and responses. The format is determined by the `Accept` header in the request.

### JSON Format

For JSON requests to the compilation endpoint, the body should include:

```json
{
    "source": "int main() { return 42; }",
    "options": {
        "userArguments": "-O3",
        "compilerOptions": {
            "skipAsm": false,
            "executorRequest": false
        },
        "filters": {
            "binary": false,
            "commentOnly": true,
            "demangle": true,
            "directives": true,
            "execute": false,
            "intel": true,
            "labels": true,
            "libraryCode": false,
            "trim": false
        },
        "libraries": [
            {"id": "range-v3", "version": "trunk"}
        ]
    },
    "lang": "c++",
    "allowStoreCodeDebug": true
}
```

The JSON response typically includes:

```json
{
  "code": 0,
  "stdout": [
    {
      "text": "Output text"
    }
  ],
  "stderr": [
    {
      "text": "Error message",
      "tag": {
        "line": 1,
        "text": "Error details"
      }
    }
  ],
  "asm": [
    {
      "text": "Assembly instruction",
      "source": {
        "file": null,
        "line": 1
      }
    }
  ],
  "okToCache": true
}
```

### Text Format

For text-based requests, the source code is sent as the body of the request, and options are passed as query parameters:

```
POST /api/compiler/g63/compile?options=-Wall
Body: int main() { return 42; }
```

The text response is a plain text representation of the compilation output.

Sources: [docs/API.md:55-294]()

## API Handler Implementation

The API handlers are implemented with the following class structure:

```mermaid
classDiagram
    class ApiHandler {
        +compilers: CompilerInfo[]
        +languages: Record~LanguageKey, Language~
        +handle: Router
        +shortener: BaseShortener
        +handleCompilers()
        +handleLanguages()
        +handleLangLibraries()
        +handleLocalExecution()
        +shortlinkInfoHandler()
        +setCompilers()
        +setLanguages()
        +setOptions()
    }
    
    class RouteAPI {
        +renderGoldenLayout: function
        +storageHandler: StorageBase
        +apiHandler: ApiHandler
        +InitializeRoutes()
        +storedCodeHandler()
        +storedStateHandler()
        +unstoredStateHandler()
        +simpleLayoutHandler()
        +renderClientState()
    }
    
    class HttpController {
        <<interface>>
        +createRouter(): Router
    }
    
    class FormattingController {
        +formattingService: FormattingService
        +format()
        +getFormatters()
    }
    
    class AssemblyDocumentationController {
        +getAsmDocs()
    }
    
    class NoScriptController {
        +compileHandler: CompileHandler
        +formDataHandler: Handler
    }
    
    class CompileHandler {
        +handle()
        +handleCmake()
        +handlePopularArguments()
        +handleOptimizationArguments()
    }
    
    HttpController <|.. FormattingController
    HttpController <|.. AssemblyDocumentationController
    HttpController <|.. NoScriptController
    ApiHandler --> CompileHandler: uses
    RouteAPI --> ApiHandler: references
```

Sources: [lib/handlers/api.ts:50-330](), [lib/handlers/route-api.ts:67-335](), [lib/handlers/api/formatting-controller.ts:1-82](), [lib/handlers/api/noscript-controller.ts:1-46]()

## Middleware

The API endpoints use several middleware functions for common tasks:

1. `cached`: Adds cache-control headers to enable client-side caching
2. `cors`: Adds CORS headers to allow cross-origin requests
3. `jsonOnly`: Verifies that the Content-Type is application/json
4. `csp`: Adds Content-Security-Policy headers

These middleware components help ensure proper API behavior and security.

Sources: [lib/handlers/middleware.ts:1-77]()

## URL Shortening System

The API includes a shortening system that allows saving and sharing code states:

```mermaid
graph TD
    Client["Client"] -->|"POST /api/shortener"| ApiHandler["ApiHandler"]
    ApiHandler -->|"handle()"| Shortener["BaseShortener"]
    Shortener -->|"store()"| StorageHandler["StorageHandler"]
    StorageHandler -->|"storeLink()"| Storage["Storage Backend"]
    
    Client -->|"GET /z/:id"| RouteAPI["RouteAPI"]
    RouteAPI -->|"storedStateHandler()"| StorageHandler
    StorageHandler -->|"expandId()"| Storage
    Storage -->|"Return State"| RouteAPI
    RouteAPI -->|"renderGoldenLayout()"| Client
```

Sources: [lib/handlers/route-api.ts:99-103](), [lib/handlers/api.ts:126]()

## Using the API

The API can be used from any programming language that can make HTTP requests. Several implementations exist:

- Command line tools (e.g., curl)
- IDEs and editor plugins
- Language-specific wrappers
- Custom applications

Example of a basic compilation request with curl:

```bash
curl 'https://godbolt.org/api/compiler/g63/compile?options=-Wall' \
  --data-binary 'int foo() { return 1; }'
```

For more complex scenarios, JSON requests are recommended:

```bash
curl 'https://godbolt.org/api/compiler/g63/compile' \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  --data-binary '{"source":"int main() { return 42; }","options":{"userArguments":"-O3"}}'
```

Sources: [docs/API.md:366-379]()

## API Initialization

The API system is initialized in the application startup process:

1. The Express application is created
2. Middleware is configured (CORS, JSON parsing, etc.)
3. API routes are registered
4. Server starts listening for requests

Here's the API initialization flow:

```mermaid
flowchart TD
    A["Create Express App"] --> B["Configure Basic Middleware"]
    B --> C["Create ApiHandler Instance"]
    C --> D["Register API Routes"]
    D --> E["Create RouteAPI Instance"]
    E --> F["Register Non-API Routes"]
    F --> G["Start Express Server"]
```

Sources: [app.ts:526-865]()

## Existing Implementations

Several third-party tools and plugins have been built using the Compiler Explorer API:

- Commandline CE by ethanhs (Rust)
- VIM plugin by ldrumm
- API in Delphi by partouf (Delphi)
- QTCreator Plugin by dobokirisame (C++)
- CLion plugin by ogrebenyuk (Java)
- QCompilerExplorer - frontend in Qt (C++)
- Emacs client - compiler-explorer.el
- compiler-explorer.nvim by krady21 (Lua)
- ForCompile - A Fortran library by gha3mi (Fortran)

Sources: [docs/API.md:366-379]()

## Best Practices

When using the API, consider these best practices:

1. Use JSON format for complex requests with multiple options or filters
2. Handle errors gracefully by checking response status codes
3. Use appropriate `Accept` headers to specify the desired response format
4. For sharing configurations, use the shortlink API instead of building complex URLs
5. Be aware that external header files via URLs are not supported in the API (for security reasons)
6. When listing compilers, use the `fields` parameter to limit the response size if you only need specific compiler properties

Sources: [docs/API.md:36-169]()

---

# Page: Build and Deployment

# Build and Deployment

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
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/EWARM.md](docs/EWARM.md)
- [docs/README.md](docs/README.md)
- [docs/Roadmap.md](docs/Roadmap.md)
- [docs/internal/Preupdate-Checklist.md](docs/internal/Preupdate-Checklist.md)
- [etc/scripts/find-node](etc/scripts/find-node)
- [lib/compilers/v.ts](lib/compilers/v.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [static/quick-fixes-handler.ts](static/quick-fixes-handler.ts)
- [webpack.config.esm.ts](webpack.config.esm.ts)

</details>



This document describes the build system, dependencies, and deployment processes used by Compiler Explorer. It covers how the codebase is compiled from source, tested, and deployed to production environments. For information about the configuration system that controls the application's runtime behavior, see [Configuration System](#2).

## Development Environment and Dependencies

Compiler Explorer is a Node.js application written primarily in TypeScript. The repository targets Node.js version 20 or higher, with version 22 being the recommended version as specified in the project's configuration files.

```mermaid
flowchart LR
    subgraph "Development Dependencies"
        TypeScript["TypeScript Compiler"]
        Webpack["Webpack + Plugins"]
        TestTools["Testing Tools\n(Vitest, Cypress)"]
        Linters["Linters\n(Biome)"]
    end
    
    subgraph "Runtime Dependencies"
        Express["Express.js Server"]
        MonacoEditor["Monaco Editor"]
        GoldenLayout["Golden Layout"]
        AWS["AWS SDK Modules"]
        Sentry["Sentry Error Tracking"]
    end
    
    Developer --> DevEnv["Development Environment"]
    DevEnv --> |"uses"| Node["Node.js v22+"]
    Node --> |"runs"| Scripts["npm/make scripts"]
    Scripts --> |"utilize"| Development Dependencies
    Development Dependencies --> |"build"| Application["Compiler Explorer App"]
    Application --> |"uses"| Runtime Dependencies
```

### Key Dependencies

The project relies on numerous dependencies for both development and runtime:

| Type | Key Dependencies |
| ---- | ---------------- |
| Server-side | Express, Winston, AWS SDK |
| Client-side | Monaco Editor, GoldenLayout, Bootstrap |
| Build tools | TypeScript, Webpack, Sass |
| Testing | Vitest, Cypress |
| Linting | Biome |

Sources: [package.json:20-85](), [package.json:87-135]()

## Local Development Workflow

The recommended development workflow uses `make dev` or `npm run dev`, which starts a development server with automatic reloading.

```mermaid
flowchart TD
    Developer["Developer"] --> |"make dev"| DevServer["Development Server"]
    DevServer --> |"auto-reload server"| ServerCodeChange["Server Code Change"]
    DevServer --> |"refresh required"| ClientCodeChange["Client Code Change"]
    DevServer --> |"http://localhost:10240"| Browser["Browser"]
```

### Key Development Commands

| Command | Description |
| ------- | ----------- |
| `make dev` | Runs the development server with hot reloading |
| `make run` | Builds and runs the application locally |
| `make debug` | Runs with debugging enabled |
| `make check` | Runs linting and tests |
| `make clean` | Removes build artifacts and cached data |

Sources: [Makefile:94-104](), [package.json:143-162]()

## Build Process

The build process consists of multiple steps orchestrated through npm scripts and Makefile targets.

```mermaid
flowchart TD
    Start["Start Build"] --> TSCompile["TypeScript Compilation\n(tsc)"]
    TSCompile --> WebpackBundle["Webpack Bundling"]
    WebpackBundle --> CopyAssets["Copy Static Assets"]
    CopyAssets --> Complete["Build Complete"]
    
    subgraph "Webpack Process"
        EntryPoints["Entry Points\n(main.ts, noscript.ts)"] --> Loaders["Process with Loaders\n(TS, CSS, SCSS, etc.)"]
        Loaders --> Plugins["Apply Plugins\n(Monaco, CSS Extraction, etc.)"]
        Plugins --> Optimizations["Optimizations\n(For Production)"]
        Optimizations --> OutputFiles["Generate Output Files"]
    end
```

### TypeScript Compilation

TypeScript files are compiled to JavaScript using `tsc`. The compilation is configured with several different tsconfig files for different parts of the codebase:

- `tsconfig.json` - Base configuration
- `tsconfig.backend.json` - Server-side code
- `tsconfig.frontend.json` - Client-side code
- `tsconfig.tests.json` - Test code

Sources: [package.json:159-161](), [Makefile:83]()

### Webpack Configuration

Frontend assets are bundled using Webpack as configured in `webpack.config.esm.ts`. Key aspects include:

- Entry points: `main.ts` and `noscript.ts`
- Output paths configured differently for development vs. production
- Loader configuration for different file types (TypeScript, CSS, SCSS, etc.)
- Plugins like MonacoEditorWebpackPlugin for editor support
- Optimization settings for production builds

Sources: [webpack.config.esm.ts:101-201]()

## Continuous Integration and Testing

Compiler Explorer uses GitHub Actions for continuous integration, with workflows defined in `.github/workflows/`.

```mermaid
flowchart TD
    PR["Pull Request/Push"] --> ConcurrentChecks

    subgraph "ConcurrentChecks"
        direction LR
        LinuxTests["Linux Tests"]
        WindowsTests["Windows Tests"]
        FrontendTests["Frontend Tests\n(Cypress)"]
        CodeQL["CodeQL Analysis"]
    end
    
    Push["Push to main branch"] --> BuildCheck["Build checks pass?"]
    BuildCheck -->|"Yes"| BuildDist["Build Distribution"]
    BuildDist --> Deploy["Deploy to S3/CloudFront"]
    Deploy --> SentryRelease["Create Sentry Release"]
    Deploy --> GitTag["Create Git Tag"]
```

### Key CI Workflows

| Workflow | Purpose |
| -------- | ------- |
| `test-and-deploy.yml` | Runs tests and deploys on main branch pushes |
| `test-win.yml` | Tests on Windows environments |
| `test-frontend.yml` | Runs Cypress frontend tests |
| `codeql-analysis.yml` | Performs security analysis |

Sources: [.github/workflows/test-and-deploy.yml:1-144](), [.github/workflows/test-win.yml:1-35](), [.github/workflows/test-frontend.yml:1-42](), [.github/workflows/codeql-analysis.yml:1-69]()

## Deployment Process

The deployment process is automated through GitHub Actions and involves building the application, deploying it to AWS S3, and configuring error tracking.

```mermaid
flowchart TD
    BuildDist["Build Distribution\n(build-dist.sh)"] --> ArchiveCreation["Create Distribution Archives"]
    ArchiveCreation --> StaticExtraction["Extract Static Files for Sentry"]
    StaticExtraction --> SentryConfig["Configure Sentry Release"]
    SentryConfig --> S3Upload["Upload to S3 Bucket"]
    S3Upload --> CloudFrontCDN["CloudFront CDN Distribution"]
    S3Upload --> GitTagging["Tag Git Commit"]
    S3Upload --> HashCheck["Post-deployment Hash Check"]
```

### Build and Distribution

The distribution package is built using the `etc/scripts/build-dist.sh` script, which:

1. Compiles the TypeScript code
2. Bundles frontend assets with Webpack
3. Creates archives of the built application
4. Provides release identification information for deployment

Sources: [.github/workflows/test-and-deploy.yml:57-81]()

### AWS Deployment

Built distributions are deployed to AWS S3 using the GitHub Actions S3 sync action. From there, content is distributed through CloudFront CDN. The process:

1. Uploads distribution files to S3 with public read permissions
2. Organizes files by branch/version in S3
3. Makes content available through the CloudFront CDN

Sources: [.github/workflows/test-and-deploy.yml:117-126]()

### Error Tracking with Sentry

After deployment, a Sentry release is created for error tracking:

1. The release is created with a unique identifier
2. Source maps are uploaded for accurate error reporting
3. The release is linked to the specific Git commit

Sources: [.github/workflows/test-and-deploy.yml:108-116]()

## Cross-Platform Support

Compiler Explorer supports both Linux and Windows environments, with special considerations for Windows deployments.

```mermaid
flowchart LR
    subgraph "Linux Deployment"
        LinuxBuild["Linux Build Process"] --> LinuxDeploy["Deploy to S3"]
        LinuxDeploy --> LinuxHashCheck["Hash Verification"]
    end
    
    subgraph "Windows Deployment"
        ManualTrigger["Manual Workflow Trigger"] --> WindowsBuild["Windows Build Process\n(PowerShell Script)"]
        WindowsBuild --> WindowsDeploy["Deploy to S3"]
    end
    
    Both["Both Platforms"] --> S3["AWS S3 Storage"]
    S3 --> CDN["CloudFront CDN"]
    CDN --> Users["End Users"]
```

### Windows-Specific Process

Windows deployments use a separate workflow (`deploy-win.yml`) that:

1. Is triggered manually with a specific build number
2. Uses PowerShell scripts for the build process
3. Deploys to AWS S3 similarly to the Linux deployment

Sources: [.github/workflows/deploy-win.yml:1-68]()

## Node.js Version Management

The build system includes safeguards to ensure the correct Node.js version is used:

1. The `etc/scripts/find-node` script locates and validates the Node.js executable
2. Version checks ensure compatibility (minimum v20, recommended v22)
3. Warnings are provided if non-recommended versions are used

Sources: [etc/scripts/find-node:1-47](), [package.json:16-18]()

## Conclusion

The build and deployment system for Compiler Explorer provides a robust framework for developing, testing, and deploying the application. By understanding these processes, contributors can more effectively participate in the project's development and ensure that their changes are properly built and deployed.

Sources: [package.json](), [Makefile](), [.github/workflows/test-and-deploy.yml](), [webpack.config.esm.ts]()

---

# Page: Extra Features

# Extra Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/config/pascal.defaults.properties](etc/config/pascal.defaults.properties)
- [etc/config/sponsors.yaml](etc/config/sponsors.yaml)
- [lib/sponsors.interfaces.ts](lib/sponsors.interfaces.ts)
- [lib/sponsors.ts](lib/sponsors.ts)
- [test/properties-test.ts](test/properties-test.ts)
- [test/sponsors-test.ts](test/sponsors-test.ts)
- [views/bits/icons.pug](views/bits/icons.pug)
- [views/bits/sponsors-content.pug](views/bits/sponsors-content.pug)
- [views/bits/sponsors.pug](views/bits/sponsors.pug)
- [views/sponsor-icons.pug](views/sponsor-icons.pug)

</details>



This document covers additional features in Compiler Explorer that extend beyond the core compilation functionality. These features enhance the user experience but operate separately from the main compilation pipeline. For information about the core compilation pipeline, see [Compilation Pipeline](#3).

## Sponsor System

The Sponsor System manages the display of sponsor information throughout Compiler Explorer. It handles how sponsors are configured, categorized, and presented to users, including the rotation of sponsor icons in the site header.

```mermaid
flowchart TD
    subgraph "Configuration"
        SponsorsYAML["sponsors.yaml"]
    end
    
    subgraph "Processing"
        Parser["loadSponsorsFromString()"]
        SponsorsImpl["SponsorsImpl Class"]
        IconRotation["makeIconSets()"]
    end
    
    subgraph "Display"
        Templates["PUG Templates"]
        Header["Site Header Icons"]
        SponsorsPage["Sponsors Page"]
    end
    
    SponsorsYAML --> Parser
    Parser --> SponsorsImpl
    SponsorsImpl --> IconRotation
    SponsorsImpl --> Templates
    Templates --> Header
    Templates --> SponsorsPage
```

Sources: [lib/sponsors.ts:125-155](), [lib/sponsors.ts:157-169](), [etc/config/sponsors.yaml:1-517]()

### Configuration Structure

Sponsors are configured in a YAML file that defines different sponsorship levels and the sponsors within each level. The configuration allows for flexible display options and icon rotation settings.

```mermaid
classDiagram
    class "Sponsors YAML" {
        maxTopIcons: number
        levels: Level[]
    }
    
    class "Level" {
        name: string
        description: string
        class: string
        sponsors: Sponsor[]
    }
    
    class "Sponsor" {
        name: string
        description: string[]
        img: string
        icon: string
        icon_dark: string
        url: string
        priority: number
        topIconShowEvery: number
        displayType: string
        statsId: string
    }
    
    "Sponsors YAML" --> "Level" : contains
    "Level" --> "Sponsor" : contains
```

Sources: [lib/sponsors.interfaces.ts:25-54](), [etc/config/sponsors.yaml:1-10]()

The sponsor configuration includes the following key components:

| Component | Description |
|-----------|-------------|
| `maxTopIcons` | Maximum number of sponsor icons to display in the header |
| `levels` | Array of sponsorship tiers (e.g., "Corporate Sponsors", "Patreon Legends") |
| `sponsors` | Individual sponsors within each level |
| `topIconShowEvery` | Controls how often a sponsor's icon appears in rotation |
| `displayType` | How the sponsor is displayed ("Above", "SideBySide", "LogoOnly") |

Sources: [etc/config/sponsors.yaml:2-48](), [lib/sponsors.interfaces.ts:25-39]()

### Implementation Details

The sponsor system implementation is centered around the `SponsorsImpl` class, which processes the YAML configuration and manages sponsor data and icon rotation.

```mermaid
flowchart TD
    LoadConfig["loadSponsorsFromString()"] --> ParseYAML["yaml.parse()"]
    ParseYAML --> ProcessSponsors["parse() - Process Each Sponsor"]
    ProcessSponsors --> CreateSponsorsImpl["new SponsorsImpl()"]
    CreateSponsorsImpl --> GenerateIconSets["makeIconSets()"]
    
    subgraph "SponsorsImpl Methods"
        GetLevels["getLevels()"]
        GetTopIcons["getAllTopIcons()"]
        PickIcons["pickTopIcons()"]
    end
    
    CreateSponsorsImpl --> GetLevels
    CreateSponsorsImpl --> GetTopIcons
    CreateSponsorsImpl --> PickIcons
```

Sources: [lib/sponsors.ts:29-50](), [lib/sponsors.ts:126-154](), [lib/sponsors.ts:161-169]()

#### Sponsor Icon Rotation Algorithm

The sponsor system uses a sophisticated algorithm to fairly rotate sponsor icons in the website header. The algorithm ensures that each sponsor appears with the frequency specified by their `topIconShowEvery` setting.

The `makeIconSets` function generates sets of icons to display, ensuring fair distribution:

1. Icons with lower `topIconShowEvery` values appear more frequently
2. The algorithm balances appearance frequency across sponsors with similar priorities
3. Statistical measures ensure fair distribution over time

Sources: [lib/sponsors.ts:94-124](), [test/sponsors-test.ts:174-215]()

### Display Integration

Sponsor information is displayed in two main locations:

1. **Header Icons** - Rotating sponsor icons at the top of the page
2. **Sponsors Page** - A dedicated page listing all sponsors by level

The PUG templates handle the actual rendering of sponsor information, with different display formats based on sponsor settings.

Sources: [views/bits/icons.pug:1-7](), [views/bits/sponsors.pug:1-7](), [views/bits/sponsors-content.pug:1-49]()

## Themes System

Compiler Explorer supports both light and dark themes, with certain elements adapting based on the selected theme. The sponsor system integrates with this by supporting separate icons for light and dark themes.

```mermaid
flowchart TD
    ThemeSelection["User Theme Selection"] --> ThemeSystem["Theme System"]
    ThemeSystem --> ThemeClasses["CSS Theme Classes"]
    ThemeClasses --> SponsorIcons["Themed Sponsor Icons"]
    
    subgraph "Icon Display Logic"
        CheckIconDark["Check for icon_dark"]
        ConditionalDisplay["Conditional Display Based on Theme"]
    end
    
    SponsorIcons --> CheckIconDark
    CheckIconDark --> ConditionalDisplay
```

Sources: [views/bits/icons.pug:1-7](), [etc/config/sponsors.yaml:33-35]()

Theme integration for sponsors works by:

1. Sponsors can specify both standard icons (`icon`) and dark theme icons (`icon_dark`)
2. The template checks if a separate dark theme icon exists
3. If no dark variant exists, the standard icon is used for all themes
4. If a dark variant exists, different icons are shown based on the current theme

Sources: [views/bits/icons.pug:1-7]()

## Statistics Tracking

The sponsor system includes capabilities for tracking sponsor visibility and click-through rates via the `statsId` property.

```mermaid
flowchart TD
    SponsorIcon["Sponsor Icon Display"] --> StatsID["data-statsid Attribute"]
    StatsID --> ClickTracking["Click Tracking System"]
    SponsorLink["Sponsor Link Click"] --> OnSponsorClick["window.onSponsorClick()"]
    OnSponsorClick --> ClickTracking
    ClickTracking --> Analytics["Analytics System"]
```

Sources: [lib/sponsors.ts:41](), [views/bits/icons.pug:3-6](), [etc/config/sponsors.yaml:14]()

Each sponsor can be assigned a `statsId` that enables tracking of:

1. How often their icon/information is displayed
2. Click-through rates when users interact with sponsor content
3. Performance analytics for different sponsor display strategies

Sources: [lib/sponsors.interfaces.ts:37](), [etc/config/sponsors.yaml:14-23]()

## Summary

The Extra Features in Compiler Explorer, particularly the Sponsor System, enhance the platform's functionality beyond core compilation services. The Sponsor System provides a flexible, fair way to acknowledge and display sponsor support while integrating seamlessly with the site's theme system and analytics capabilities.

The implementation demonstrates sophisticated algorithms for fair sponsor rotation and elegant integration with the site's display infrastructure. This system allows Compiler Explorer to acknowledge its sponsors while maintaining a clean, unobtrusive user experience.

---

# Page: Sponsor System

# Sponsor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/config/sponsors.yaml](etc/config/sponsors.yaml)
- [lib/sponsors.interfaces.ts](lib/sponsors.interfaces.ts)
- [lib/sponsors.ts](lib/sponsors.ts)
- [test/properties-test.ts](test/properties-test.ts)
- [test/sponsors-test.ts](test/sponsors-test.ts)
- [views/bits/icons.pug](views/bits/icons.pug)
- [views/bits/sponsors-content.pug](views/bits/sponsors-content.pug)
- [views/bits/sponsors.pug](views/bits/sponsors.pug)
- [views/sponsor-icons.pug](views/sponsor-icons.pug)

</details>



## Purpose and Scope

This document describes the Sponsor System in Compiler Explorer, which manages and displays information about project sponsors. The system handles loading sponsor data from configuration files, organizing sponsors into different tiers, selecting which sponsor logos to display in the UI header, and rendering sponsor information throughout the application.

## System Overview

The Sponsor System is responsible for:
- Loading sponsor information from a YAML configuration file
- Organizing sponsors into different levels (Corporate, Patreon Legends, etc.)
- Implementing a fair rotation algorithm for displaying sponsor logos in the UI header
- Rendering sponsor information in different display formats

### Sponsor System Architecture

```mermaid
flowchart TD
    ConfigFile["sponsors.yaml\nConfiguration"] --> Parser["loadSponsorsFromString()"]
    Parser --> SponsorModel["SponsorsImpl class"]
    SponsorModel --> Levels["Sponsor Levels"]
    SponsorModel --> IconSets["Icon Sets for Rotation"]
    
    SponsorModel --> UIComponents["UI Components"]
    
    UIComponents --> TopIcons["Header Icons"]
    UIComponents --> SponsorPage["Sponsors Page"]
    
    IconSets --> RotationLogic["pickTopIcons()"]
    RotationLogic --> TopIcons
```

Sources: [lib/sponsors.ts:126-170](), [etc/config/sponsors.yaml:1-517]()

## Configuration System

Sponsors are configured through a YAML file located at `etc/config/sponsors.yaml`. This file defines the maximum number of top icons to display and the different levels of sponsors.

### Configuration Structure

```mermaid
classDiagram
    class "sponsors.yaml" {
        maxTopIcons: number
        levels: Level[]
    }
    
    class "Level" {
        name: string
        description: string
        class: string
        sponsors: Sponsor[]
    }
    
    class "Sponsor" {
        name: string
        description: string[]
        img: string
        icon: string
        icon_dark: string
        url: string
        priority: number
        topIconShowEvery: number
        displayType: string
        statsId: string
    }
    
    "sponsors.yaml" --> "Level"
    "Level" --> "Sponsor"
```

The configuration file has the following main components:

- `maxTopIcons`: The maximum number of sponsor icons to display in the header (default is 3)
- `levels`: An array of sponsor levels, each with:
  - `name`: The level name (e.g., "Corporate Sponsors")
  - `description`: Description text shown on the sponsors page
  - `class`: CSS class for styling (optional)
  - `sponsors`: Array of sponsor entries

Each sponsor entry can have these properties:

| Property | Type | Purpose |
|----------|------|---------|
| name | string | Sponsor name |
| description | string/array | Description text (can be randomized if array) |
| img | string | Path to full logo image |
| icon | string | Path to icon for header display |
| icon_dark | string | Path to dark theme icon (optional) |
| url | string | Link to sponsor website |
| priority | number | Sorting priority (higher appears first) |
| topIconShowEvery | number | Controls rotation frequency (lower = more frequent) |
| displayType | string | Display format ("Above", "SideBySide", "LogoOnly") |
| statsId | string | Identifier for tracking clicks |

Sources: [etc/config/sponsors.yaml:1-517](), [lib/sponsors.interfaces.ts:25-54]()

## Sponsor Data Model

The system uses three main interfaces:

1. `Sponsor`: Represents an individual sponsor
2. `Level`: Represents a tier of sponsors (e.g., Corporate, Patreon)
3. `Sponsors`: Interface implemented by `SponsorsImpl` that provides methods for accessing sponsor data

When the sponsors YAML file is loaded, it is parsed into these data structures using the `loadSponsorsFromString` function, which processes the raw YAML and converts sponsor entries into properly structured objects with the `parse` function.

```mermaid
classDiagram
    class Sponsors {
        <<interface>>
        +getLevels(): Level[]
        +pickTopIcons(): Sponsor[]
        +getAllTopIcons(): Sponsor[]
    }
    
    class SponsorsImpl {
        -_levels: Level[]
        -_icons: Sponsor[]
        -_iconSets: Sponsor[][]
        -_nextSet: number
        +getLevels(): Level[]
        +pickTopIcons(): Sponsor[]
        +getAllTopIcons(): Sponsor[]
    }
    
    class Level {
        +name: string
        +description: string
        +class?: string
        +sponsors: Sponsor[]
    }
    
    class Sponsor {
        +name: string
        +description?: string[]
        +img?: string
        +icon?: string
        +icon_dark?: string
        +url?: string
        +onclick: string
        +priority: number
        +topIconShowEvery: number
        +displayType: DisplayType
        +statsId?: string
        +style: Record<string, string>
    }
    
    Sponsors <|.. SponsorsImpl
    SponsorsImpl --> "many" Level
    Level --> "many" Sponsor
```

Sources: [lib/sponsors.interfaces.ts:25-54](), [lib/sponsors.ts:29-50](), [lib/sponsors.ts:126-155]()

## Icon Selection and Rotation

One of the key features of the Sponsor System is the fair rotation of sponsor icons in the UI header. This is controlled by the `topIconShowEvery` property of each sponsor, which determines how frequently a sponsor's icon appears in the rotation.

### Icon Selection Process

```mermaid
flowchart TD
    Start["loadSponsorsFromString()"] --> ExtractIcons["Extract sponsors with icons and topIconShowEvery > 0"]
    ExtractIcons --> GenerateSets["makeIconSets(): Generate fair rotation sets"]
    GenerateSets --> StoreSets["Store icon sets in SponsorsImpl"]
    
    Request["UI requests icons via pickTopIcons()"] --> GetCurrentSet["Get current icon set"]
    GetCurrentSet --> IncrementCounter["Increment to next set in rotation"]
    IncrementCounter --> ReturnIcons["Return icons for display"]
```

Sources: [lib/sponsors.ts:94-124](), [lib/sponsors.ts:150-154]()

The `makeIconSets` function is responsible for generating sets of sponsor icons that will be rotated through. It ensures:

1. Each sponsor appears at least as frequently as their `topIconShowEvery` value requires
2. The distribution of appearances is fair among sponsors with similar frequency requirements
3. The algorithm tries to maximize the number of icons shown while respecting constraints

For example, if a sponsor has `topIconShowEvery: 1`, it should appear in every set. If another has `topIconShowEvery: 3`, it should appear in at least every third set.

The algorithm uses a mathematical approach to distribute icons fairly:
1. For each possible icon, it calculates an "error" based on how frequently it should appear vs. how frequently it has appeared
2. It prioritizes icons with the highest error (most overdue to appear)
3. It creates sets that respect the `maxTopIcons` constraint

Sources: [lib/sponsors.ts:94-124](), [test/sponsors-test.ts:174-245]()

## UI Integration

The Sponsor System integrates with the UI in several ways:

1. **Header Icons**: A rotating set of sponsor icons appears in the header
2. **Sponsors Page**: A full listing of all sponsors organized by level
3. **Different Display Formats**: Sponsors can be displayed in various formats based on their `displayType` property

### Sponsor Display Types

The system supports three display types:

1. **Above**: Name above description (default)
2. **SideBySide**: Logo beside description
3. **LogoOnly**: Just the logo

```mermaid
flowchart LR
    SponsorsYAML["sponsors.yaml"] --> SponsorModel["Sponsors Model"]
    SponsorModel --> Rendering["Rendering in Pug Templates"]
    
    subgraph "UI Components"
        Rendering --> HeaderIcons["Header Icons\n(icons.pug)"]
        Rendering --> SponsorsPage["Sponsors Page\n(sponsors-content.pug)"]
    end
    
    subgraph "User Views"
        HeaderIcons --> UserHeader["Icons in UI Header"]
        SponsorsPage --> UserSponsorsPage["Complete Sponsors Page"]
    end
```

The sponsor system renders sponsors differently based on context:

1. In the header, only the icons are shown using [views/bits/icons.pug]() or [views/sponsor-icons.pug]()
2. On the sponsors page, full sponsor information is displayed using [views/bits/sponsors-content.pug]()

The page provides navigation buttons to jump between different sponsor levels and displays each sponsor according to their configured display type.

Sources: [views/bits/sponsors-content.pug:1-49](), [views/bits/icons.pug:1-7](), [views/bits/sponsors.pug:1-7]()

## Testing

The Sponsor System includes comprehensive tests to ensure correct behavior:

1. **Parsing Tests**: Verify that sponsor entries are parsed correctly
2. **Icon Selection Tests**: Confirm that the rotation algorithm works as expected
3. **Configuration Tests**: Validate that the actual sponsors.yaml file is valid

The tests include verifying that:
- Names and descriptions are handled correctly
- Icon selection respects frequency constraints
- Sponsors are sorted by priority then name
- The rotation algorithm distributes icons fairly

Sources: [test/sponsors-test.ts:34-246](), [test/sponsors-test.ts:248-274]()

## Summary

The Sponsor System provides a flexible and fair way to display and manage sponsors in Compiler Explorer. It:

1. Loads sponsor data from a YAML configuration file
2. Organizes sponsors into different levels
3. Implements a sophisticated algorithm for rotating sponsor icons
4. Renders sponsor information in various formats throughout the UI

This system allows Compiler Explorer to acknowledge its sponsors while providing a good user experience through thoughtful display and rotation of sponsor information.