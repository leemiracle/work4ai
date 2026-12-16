<!-- source: DeepWiki mcp.deepwiki.com · repo wargio/r2dec-js · page 4 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPERS.md](DEVELOPERS.md)
- [meson.build](meson.build)

</details>



This document provides a comprehensive guide for developers who want to contribute to or extend r2dec. It covers the development environment setup, build system, extension frameworks, and development workflows needed to work with the r2dec codebase.

For detailed build instructions, see [Building from Source](#4.1). For information about the testing infrastructure and CI/CD pipelines, see [Testing Infrastructure](#4.2). For step-by-step guidance on adding new processor architectures, see [Extending Architectures](#4.3). For understanding the core decompilation engine internals, see [Core Development](#4.4).

## Development Environment Overview

r2dec is a hybrid C/JavaScript project that integrates with radare2 as a core plugin. The development environment consists of several key components:

- **C Plugin Layer**: Native code that integrates with radare2's plugin system
- **JavaScript Runtime**: QuickJS engine that executes the decompilation logic
- **Build System**: Meson-based build configuration with dependency management
- **Extension Framework**: Template-based system for adding new processor architectures

The project supports two primary build modes: a standalone executable (`r2dec-standalone`) for testing and development, and a radare2 plugin library (`core_pdd`) for production use.

Sources: [meson.build:1-128](), [DEVELOPERS.md:1-92]()

## Build System Architecture

The build system is centered around Meson and manages the complex integration between C code, JavaScript compilation, and radare2 dependencies.

### Build System Components

```mermaid
graph TB
    subgraph "Build Configuration"
        A["meson.build"] --> B["Project Setup"]
        B --> C["Compiler Detection"]
        C --> D["Build Mode Selection"]
    end
    
    subgraph "Dependencies"
        E["libquickjs Subproject"] --> F["quickjs_dep"]
        G["radare2 Detection"] --> H["r2_libdir"]
        G --> I["r2_incdir"] 
        G --> J["r2_plugdir"]
    end
    
    subgraph "JavaScript Compilation"
        K["modjs_gen"] --> L["JavaScript Module Generation"]
        M["qjsc"] --> N["Bytecode Compilation"]
        L --> O["bytecode_h"]
        N --> P["bytecode_mod_h"]
    end
    
    subgraph "Build Targets"
        Q{Build Mode}
        Q --> R["Standalone Mode"]
        Q --> S["Plugin Mode"]
        R --> T["r2dec-standalone"]
        S --> U["core_pdd.so"]
    end
    
    D --> Q
    F --> T
    F --> U
    H --> U
    I --> U
    J --> U
    O --> T
    O --> U
    P --> T
    P --> U
```

### Key Build Components

| Component | Purpose | Source Files |
|-----------|---------|--------------|
| `modjs_gen` | JavaScript module generator | [tools/modjs_gen.c]() |
| `qjsc` | QuickJS bytecode compiler | [tools/qjsc_mod.c]() |
| `libquickjs_proj` | JavaScript engine dependency | Subproject |
| `r2dec_src` | Core C source files | [c/r2dec.c](), [c/base64.c]() |

The build system automatically detects radare2 installation paths using `radare2 -H` commands and configures the appropriate include directories, library directories, and plugin installation paths.

Sources: [meson.build:15-16](), [meson.build:62-80](), [meson.build:18-31]()

## Architecture Extension Framework

r2dec provides a structured framework for adding support for new processor architectures through a template-based system.

### Extension Architecture

```mermaid
graph TB
    subgraph "Architecture Registration"
        A["js/libdec/archs.js"] --> B["Architecture Import"]
        B --> C["Architecture Export Map"]
    end
    
    subgraph "Architecture Implementation"
        D["js/libdec/arch/arch_name.js"] --> E["Instruction Handlers"]
        E --> F["instructions.add"]
        E --> G["instructions.nop"] 
        E --> H["instructions.invalid"]
        D --> I["Parser Function"]
        I --> J["parse(assembly)"]
        D --> K["Context Management"]
        K --> L["context()"]
        K --> M["preanalisys()"]
        K --> N["postanalisys()"]
        D --> O["Variable Handlers"]
        O --> P["localvars()"]
        O --> Q["globalvars()"]
        O --> R["arguments()"]
        O --> S["returns()"]
    end
    
    subgraph "Base Infrastructure"
        T["js/libdec/core/base.js"] --> U["Base.add()"]
        T --> V["Base.nop()"]
        T --> W["Base.assign()"]
        T --> X["Base.composed()"]
    end
    
    subgraph "Variable System"
        Y["Variable.functionPointer()"] --> Z["Function Pointer Types"]
        Y --> AA["Variable.pointer()"]
        Y --> BB["Variable.local()"]
        Y --> CC["Variable.string()"]
    end
    
    C --> D
    F --> U
    G --> V
    L --> M
    M --> N
    U --> Y
    V --> Y
    W --> Y
    X --> Y
```

### Extension Process

The architecture extension process follows these steps:

1. **Create Architecture File**: Create `js/libdec/arch/[arch_name].js` following the template in [DEVELOPERS.md:10-47]()
2. **Implement Required Functions**: Define instruction handlers, parser, and context management
3. **Register Architecture**: Add import and export entries in `js/libdec/archs.js`
4. **Test Integration**: Verify the architecture works with the decompilation pipeline

The architecture name must match the `asm.arch` setting in radare2 for automatic selection during decompilation.

Sources: [DEVELOPERS.md:5-66](), [DEVELOPERS.md:49-65]()

## Development Workflow

### Key Development Areas

| Area | Description | Entry Points |
|------|-------------|--------------|
| **C Plugin Layer** | radare2 integration and QuickJS runtime | [c/r2dec-plugin.c](), [c/r2dec.c]() |
| **JavaScript Core** | Decompilation engine and architecture support | [js/libdec/core.js](), [js/libdec/r2util.js]() |
| **Architecture Support** | Processor-specific instruction handling | [js/libdec/arch/]() directory |
| **Build System** | Meson configuration and dependency management | [meson.build]() |

### Instruction Handler Development

When implementing new instruction handlers, developers work with three key parameters:

- `instr`: Current instruction being analyzed with `instr.parsed` containing the parsed assembly
- `context`: Shared state object for storing data between instruction analysis passes  
- `instructions`: Array of all instruction objects for cross-reference analysis

The instruction handlers return `Base.*` function calls that generate the pseudo-C representation of the assembly instruction.

Sources: [DEVELOPERS.md:80-91](), [DEVELOPERS.md:69-78]()

## Getting Started

To begin developing with r2dec:

1. **Environment Setup**: Ensure radare2, Meson, and C compiler are installed
2. **Build Configuration**: Use `meson setup build` to configure the build directory
3. **Development Build**: Use `meson compile -C build` to build the project
4. **Testing**: Run with standalone mode for development testing
5. **Architecture Extension**: Follow the template in [DEVELOPERS.md]() for new architectures

The build system supports both standalone executable development and plugin library generation, allowing developers to test changes independently before integration with radare2.

Sources: [meson.build:35-59](), [meson.build:61-127](), [DEVELOPERS.md:1-92]()

---

