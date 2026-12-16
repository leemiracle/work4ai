<!-- source: DeepWiki mcp.deepwiki.com · repo compiler-explorer/compiler-explorer · page 5 API System · fetched 2026-11-17 -->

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

