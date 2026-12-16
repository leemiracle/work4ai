<!-- source: DeepWiki mcp.deepwiki.com · repo compiler-explorer/compiler-explorer · page 3 Compilation Pipeline · fetched 2026-11-16 -->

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

