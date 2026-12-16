<!-- source: DeepWiki mcp.deepwiki.com · repo vfsfitvnm/frida-il2cpp-bridge · page 6 Examples & Usage Patterns · fetched 2026-11-16 -->

# Examples & Usage Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)
- [example/index.ts](example/index.ts)
- [example/package.json](example/package.json)
- [example/tsconfig.json](example/tsconfig.json)
- [lib/utils/unity-version.ts](lib/utils/unity-version.ts)
- [tsconfig.json](tsconfig.json)
- [unity/6000.1.0f1/Makefile](unity/6000.1.0f1/Makefile)

</details>



This page demonstrates practical examples and common usage patterns for frida-il2cpp-bridge. It covers both the JavaScript/TypeScript module usage and the Python CLI interface, showing how to perform common tasks like IL2CPP application dumping, runtime introspection, and method manipulation.

For detailed API documentation, see [API Reference](#5). For CLI-specific documentation, see [Command-Line Interface](#4). For building and testing examples, see [Building & Testing](#7).

## Basic Usage Patterns

The frida-il2cpp-bridge library provides two primary interfaces: a JavaScript/TypeScript module for Frida scripts and a Python CLI wrapper for command-line operations.

### JavaScript Module Usage

The most basic usage pattern involves importing the library and using `Il2Cpp.perform()` to execute code within the IL2CPP runtime context:

```mermaid
graph LR
    A[FRIDA_SCRIPT] --> B["Il2Cpp.perform()"]
    B --> C[IL2CPP_RUNTIME]
    C --> D[UNITY_APPLICATION]
    
    B --> E["Il2Cpp.domain"]
    B --> F["Il2Cpp.assemblies"]
    B --> G["Il2Cpp.classes"]
    
    E --> H[APPLICATION_DOMAIN]
    F --> I[LOADED_ASSEMBLIES]
    G --> J[TYPE_DEFINITIONS]
```

**Basic Runtime Initialization**

The library automatically initializes when imported and provides access to the IL2CPP runtime through the global `Il2Cpp` object. The `Il2Cpp.perform()` function ensures proper threading context for IL2CPP operations.

**Sources:** [example/index.ts:1-5]()

### CLI Usage Patterns

The Python CLI wrapper provides a command-line interface for common operations without writing custom Frida scripts:

```mermaid
graph TD
    A[CLI_COMMAND] --> B[PYTHON_CLI_WRAPPER]
    B --> C[FRIDA_SCRIPT_GENERATION]
    C --> D[FRIDA_INJECTION]
    D --> E[TARGET_PROCESS]
    
    F["frida-il2cpp-bridge dump"] --> G[DUMP_OPERATION]
    H["frida-il2cpp-bridge trace"] --> I[TRACE_OPERATION]
    
    G --> J[CSHARP_CODE_GENERATION]
    I --> K[METHOD_CALL_LOGGING]
```

**Command Structure**

The CLI follows a consistent pattern: target specification, command, and options. Commands operate on Unity applications by injecting Frida scripts that use the core JavaScript module.

**Sources:** [example/package.json:14-16]()

## Dump Operation Examples

The dump functionality extracts IL2CPP metadata and reconstructs C# code from compiled Unity applications.

### Basic Dump Commands

```mermaid
graph LR
    A["frida-il2cpp-bridge -f process"] --> B[PROCESS_ATTACHMENT]
    B --> C[DUMP_COMMAND]
    C --> D[METADATA_EXTRACTION]
    D --> E[CSHARP_RECONSTRUCTION]
    E --> F[OUTPUT_DIRECTORY]
    
    G[DUMP_OPTIONS] --> C
    H["--out-dir"] --> G
    I["--no-type-keywords"] --> G
    J["--actual-constructor-names"] --> G
    K["--keep-implicit-base-classes"] --> G
```

**Unity Version Specific Examples**

Different Unity versions may require different dump options for optimal output:

| Unity Version | Recommended Options | Purpose |
|---------------|-------------------|---------|
| 5.3.5f1 | `--no-type-keywords --actual-constructor-names --keep-implicit-base-classes` | Legacy compatibility |
| 2019.3.0f1 | Default options | Standard modern Unity |
| 6000.1.0f1 | Default options | Latest Unity versions |

**Sources:** [example/package.json:14-16](), [unity/6000.1.0f1/Makefile:1-42]()

## Runtime Introspection Patterns

The JavaScript module provides comprehensive runtime introspection capabilities for analyzing and manipulating IL2CPP applications.

### Assembly and Type Discovery

```mermaid
graph TD
    A["Il2Cpp.domain"] --> B[APPLICATION_DOMAIN]
    B --> C["Il2Cpp.assemblies"]
    C --> D[ASSEMBLY_COLLECTION]
    D --> E[INDIVIDUAL_ASSEMBLIES]
    
    E --> F["assembly.classes"]
    F --> G[CLASS_COLLECTION]
    G --> H[TYPE_DEFINITIONS]
    
    H --> I["class.methods"]
    H --> J["class.fields"]
    H --> K["class.properties"]
    
    I --> L[METHOD_DEFINITIONS]
    J --> M[FIELD_DEFINITIONS]
    K --> N[PROPERTY_DEFINITIONS]
```

**Common Discovery Patterns**

The library provides structured access to IL2CPP metadata through a hierarchical API that mirrors the .NET type system structure.

### Object Manipulation Patterns

```mermaid
graph LR
    A[CSHARP_OBJECTS] --> B["Il2Cpp.objects"]
    B --> C[OBJECT_INSTANCES]
    
    D[PRIMITIVE_VALUES] --> E["Il2Cpp.boxed"]
    E --> F[BOXED_OBJECTS]
    
    G[STRING_VALUES] --> H["Il2Cpp.string"]
    H --> I[IL2CPP_STRINGS]
    
    J[ARRAY_VALUES] --> K["Il2Cpp.array"]
    K --> L[IL2CPP_ARRAYS]
    
    C --> M[RUNTIME_MANIPULATION]
    F --> M
    I --> M
    L --> M
```

**Value Type Handling**

The library provides specialized utilities for working with different IL2CPP value types, including automatic boxing for primitives and dedicated constructors for strings and arrays.

**Sources:** [lib/utils/unity-version.ts:1-31]()

## Build and Development Patterns

The example directory demonstrates common development workflows for using frida-il2cpp-bridge in custom applications.

### Example Project Structure

```mermaid
graph TD
    A[EXAMPLE_PROJECT] --> B["package.json"]
    B --> C[BUILD_SCRIPTS]
    B --> D[RUN_SCRIPTS]
    B --> E[DEPENDENCIES]
    
    C --> F["build:esbuild"]
    C --> G["build:frida-compile"]
    
    D --> H["run:host"]
    D --> I["dump:host"]
    
    E --> J["frida-il2cpp-bridge"]
    E --> K["esbuild"]
    E --> L["frida-compile"]
    
    M["index.ts"] --> N[TYPESCRIPT_SOURCE]
    N --> O[COMPILATION]
    O --> P["dist/index.js"]
    P --> Q[FRIDA_EXECUTION]
```

**Build Tool Integration**

The example project supports two build approaches: esbuild for modern bundling and frida-compile for traditional Frida script compilation. Both produce JavaScript output suitable for Frida execution.

### Development Workflow

```mermaid
graph LR
    A[TYPESCRIPT_DEVELOPMENT] --> B[BUILD_PROCESS]
    B --> C[FRIDA_INJECTION]
    C --> D[TARGET_TESTING]
    
    E[UNITY_VERSION_MATRIX] --> F[MULTI_VERSION_TESTING]
    F --> G[COMPATIBILITY_VALIDATION]
    
    H[WATCH_MODE] --> I[LIVE_DEVELOPMENT]
    I --> J[RAPID_ITERATION]
```

**Unity Version Testing**

The example configuration supports testing against multiple Unity versions to ensure compatibility across the supported version matrix.

**Sources:** [example/package.json:1-32](), [example/tsconfig.json:1-13](), [example/index.ts:1-5]()

## Common Integration Patterns

### TypeScript Configuration

The library works with modern TypeScript configurations and supports both Node.js and bundler module resolution strategies. The example project demonstrates essential compiler options for Frida compatibility.

### Frida Script Compilation

Two primary compilation approaches are supported:
- **esbuild**: Modern bundler with watch mode support
- **frida-compile**: Traditional Frida toolchain integration

### Multi-Version Support

The library automatically detects Unity versions and adapts behavior accordingly. The `UnityVersion` utility provides version detection and comparison functionality for version-specific logic.

**Sources:** [tsconfig.json:1-19](), [example/tsconfig.json:1-13](), [lib/utils/unity-version.ts:1-31]()

---

