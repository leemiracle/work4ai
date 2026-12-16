<!-- source: DeepWiki mcp.deepwiki.com · repo jac3km4/redscript · page 3 CLI Tools · fetched 2026-11-16 -->

# CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [crates/cli/src/main.rs](crates/cli/src/main.rs)
- [crates/compiler/api/src/lib.rs](crates/compiler/api/src/lib.rs)
- [crates/compiler/backend/tests/bytecode.rs](crates/compiler/backend/tests/bytecode.rs)
- [crates/compiler/frontend/src/diagnostic/pass.rs](crates/compiler/frontend/src/diagnostic/pass.rs)
- [crates/compiler/frontend/src/diagnostic/pass/unused_locals.rs](crates/compiler/frontend/src/diagnostic/pass/unused_locals.rs)
- [crates/compiler/frontend/src/lib.rs](crates/compiler/frontend/src/lib.rs)
- [crates/compiler/frontend/src/visitor.rs](crates/compiler/frontend/src/visitor.rs)
- [crates/scc/cli/src/arguments.rs](crates/scc/cli/src/arguments.rs)
- [crates/scc/cli/src/capi.rs](crates/scc/cli/src/capi.rs)
- [crates/scc/shared/src/lib.rs](crates/scc/shared/src/lib.rs)
- [crates/scc/shared/src/settings.rs](crates/scc/shared/src/settings.rs)

</details>



The REDscript toolchain provides multiple command-line interfaces to accommodate different user workflows and integration scenarios. This ecosystem includes a modern primary CLI tool, a CD Projekt-compatible alternative, and a C API for external tool integration.

The CLI tools serve as the primary user-facing interfaces to the REDscript compiler infrastructure, providing compilation, decompilation, analysis, and formatting capabilities through different interaction models.

## CLI Tool Architecture

The REDscript toolchain provides three primary CLI interfaces, each targeting different use cases and integration scenarios:

**CLI Tool Ecosystem Overview**
```mermaid
graph TB
    subgraph "User Interfaces"
        MainCLI[redscript-cli<br/>Modern Development Tool]
        SccCLI[scc-cli<br/>CD Projekt Compatible]
        CApi[scc C API<br/>External Integration]
    end
    
    subgraph "Core Infrastructure"
        CompilerAPI[compiler-api<br/>Compilation Interface]
        SccShared[scc-shared<br/>Advanced Features]
        Decompiler[decompiler<br/>Bytecode Analysis]
        Formatter[syntax-formatter<br/>Code Style]
    end
    
    subgraph "Configuration"
        Dotfile[dotfile<br/>Project Settings]
    end
    
    MainCLI --> CompilerAPI
    MainCLI --> Decompiler
    MainCLI --> Formatter
    MainCLI --> Dotfile
    
    SccCLI --> SccShared
    CApi --> SccShared
    SccShared --> CompilerAPI
    
    style MainCLI fill:#e1f5fe
    style SccCLI fill:#e1f5fe
    style CApi fill:#f3e5f5
```

Sources: [crates/cli/src/main.rs:1-19](), [crates/scc/shared/src/lib.rs:1-28](), [crates/scc/cli/src/capi.rs:1-15]()

## Tool Comparison and Use Cases

| Tool | Target Users | Key Features | Integration Model |
|------|-------------|--------------|-------------------|
| `redscript-cli` | Mod developers, IDE integration | Modern CLI, comprehensive formatting, linting | Standalone executable |
| `scc-cli` | CD Projekt workflows, legacy tools | Compatible interface, build caching, error popups | Drop-in replacement |
| `scc C API` | External tools, game engines | Programmatic access, memory-safe bindings | Shared library |

**Feature Comparison Matrix**
```mermaid
graph LR
    subgraph "redscript-cli Features"
        MainCompile[Compile]
        MainDecompile[Decompile] 
        MainLint[Lint]
        MainFormat[Format]
        MainConfig[".redscript config"]
    end
    
    subgraph "scc-cli Features"
        SccCompile[Compile]
        SccCache[Build Caching]
        SccErrorUI[Error Popups]
        SccCompatible[CD Projekt Args]
    end
    
    subgraph "scc C API Features"
        ApiCompile[Compile]
        ApiSettings[Runtime Settings]
        ApiSourceRefs[Source References]
        ApiMemSafe[Memory Management]
    end
    
    subgraph "Shared Core"
        CoreCompiler[compiler-api]
        CoreDecompiler[decompiler]
        CoreFormatter[syntax-formatter]
    end
    
    MainCompile --> CoreCompiler
    MainDecompile --> CoreDecompiler
    MainFormat --> CoreFormatter
    
    SccCompile --> CoreCompiler
    ApiCompile --> CoreCompiler
```

Sources: [crates/cli/src/main.rs:23-37](), [crates/scc/shared/src/lib.rs:31-48](), [crates/scc/cli/src/capi.rs:17-40]()

## Implementation Architecture

The CLI tools are built on a layered architecture that separates user interface concerns from core compilation logic:

**CLI Implementation Stack**
```mermaid
graph TB
    subgraph "CLI Layer"
        ArghParser[argh argument parsing]
        MainFn[main.rs entry points]
        CommandHandlers[Command handler functions]
    end
    
    subgraph "Integration Layer"
        LoadSources[load_sources]
        SccSettings[SccSettings]
        CompilationBuilder[Compilation::builder]
    end
    
    subgraph "Core APIs"
        CompilerAPI[compiler-api::Compilation]
        DecompilerAPI[decompiler::decompile_all]
        FormatterAPI[syntax-formatter::format_document]
        DotfileAPI[dotfile::Dotfile]
    end
    
    ArghParser --> CommandHandlers
    CommandHandlers --> LoadSources
    CommandHandlers --> CompilationBuilder
    
    LoadSources --> CompilerAPI
    CompilationBuilder --> CompilerAPI
    CommandHandlers --> DecompilerAPI
    CommandHandlers --> FormatterAPI
    CommandHandlers --> DotfileAPI
    
    SccSettings --> CompilerAPI
```

Sources: [crates/cli/src/main.rs:23-219](), [crates/scc/shared/src/lib.rs:31-120](), [crates/scc/shared/src/settings.rs:21-138]()

## Data Flow Through CLI Tools

The following diagram shows how data flows through the different CLI tools and their integration with the core compiler infrastructure:

**CLI Data Processing Pipeline**
```mermaid
flowchart LR
    subgraph "Input Sources"
        SourceFiles[".reds files"]
        BundleFiles[".redscripts files"]
        ConfigFiles[".redscript config"]
    end
    
    subgraph "CLI Processing"
        RedscriptCLI[redscript-cli commands]
        SccCLI[scc-cli compile]
        SccAPI[scc C API calls]
    end
    
    subgraph "Core Processing"
        SourceMap[SourceMap::from_paths_recursively]
        CompilationNew[Compilation::new]
        SccCompile[scc_shared::compile]
    end
    
    subgraph "Output Generation"
        ScriptBundle[ScriptBundle output]
        Diagnostics[Diagnostic output]
        FormattedCode[Formatted source]
        SourceRefs[SccSourceRef output]
    end
    
    SourceFiles --> RedscriptCLI
    SourceFiles --> SccCLI
    BundleFiles --> RedscriptCLI
    BundleFiles --> SccCLI
    ConfigFiles --> RedscriptCLI
    
    RedscriptCLI --> SourceMap
    RedscriptCLI --> CompilationNew
    
    SccCLI --> SccCompile
    SccAPI --> SccCompile
    
    SourceMap --> CompilationNew
    CompilationNew --> ScriptBundle
    CompilationNew --> Diagnostics
    
    SccCompile --> ScriptBundle
    SccCompile --> SourceRefs
    
    RedscriptCLI --> FormattedCode
```

Sources: [crates/cli/src/main.rs:399-413](), [crates/scc/shared/src/lib.rs:50-120](), [crates/compiler/api/src/lib.rs:34-109]()

## SCC Shared Library Features

The `scc-shared` crate provides advanced compilation features primarily used by the SCC CLI tools:

**SCC Advanced Features**
```mermaid
graph TB
    subgraph "Build Management"
        Cache[Build Caching]
        Timestamp[CompileTimestamp]
        FileLock[FileLock]
        BackupFiles[Backup File Management]
    end
    
    subgraph "Error Handling" 
        ErrorReport[ErrorReport]
        MsgBox[Error Popups]
        CompilationFailure[CompilationFailure]
    end
    
    subgraph "Output Analysis"
        SourceRef[SourceRef extraction]
        ExtractRefs[extract_refs]
        SccOutput[SccOutput]
    end
    
    subgraph "Configuration"
        SccSettings[SccSettings]
        TypeFlags[TypeFlags]
        ScriptPaths[Script Path Management]
    end
    
    Cache --> Timestamp
    Cache --> FileLock
    Cache --> BackupFiles
    
    ErrorReport --> MsgBox
    ErrorReport --> CompilationFailure
    
    ExtractRefs --> SourceRef
    SourceRef --> SccOutput
    
    SccSettings --> TypeFlags
    SccSettings --> ScriptPaths
```

| Feature | Purpose | Key Components |
|---------|---------|----------------|
| Build Caching | Incremental compilation support | `CompileTimestamp`, backup file management |
| Error Reporting | User-friendly error display | `ErrorReport`, message box integration |
| Source Analysis | Extract compilation metadata | `extract_refs`, `SccSourceRef` |
| Configuration | Advanced compilation settings | `SccSettings`, `TypeFlags` |

Sources: [crates/scc/shared/src/lib.rs:19-203](), [crates/scc/shared/src/settings.rs:21-138]()

## C API Integration

The SCC C API enables external tools to integrate REDscript compilation capabilities:

**C API Function Categories**
```mermaid
graph LR
    subgraph "Settings Management"
        SettingsNew[scc_settings_new]
        SetCacheFile[scc_settings_set_custom_cache_file]
        AddScriptPath[scc_settings_add_script_path]
        DisableErrorPopup[scc_settings_disable_error_popup]
    end
    
    subgraph "Compilation"
        Compile[scc_compile]
        GetSuccess[scc_get_success]
        CopyError[scc_copy_error]
        FreeResult[scc_free_result]
    end
    
    subgraph "Source References"
        GetSourceRef[scc_output_get_source_ref]
        SourceRefCount[scc_output_source_ref_count]
        SourceRefType[scc_source_ref_type]
        SourceRefName[scc_source_ref_name]
    end
    
    SettingsNew --> Compile
    Compile --> GetSuccess
    GetSuccess --> GetSourceRef
```

| API Category | Functions | Purpose |
|--------------|-----------|---------|
| Settings | `scc_settings_*` | Configure compilation parameters |
| Compilation | `scc_compile`, `scc_get_success` | Execute compilation |
| Source Analysis | `scc_output_get_source_ref` | Extract metadata |
| Memory Management | `scc_free_result` | Resource cleanup |

Sources: [crates/scc/cli/src/capi.rs:17-40](), [crates/scc/cli/src/capi.rs:76-124]()

## Warning System

The CLI supports a warning system that can be enabled with the `-W/--warn-on` flag. Currently, it only supports one warning type:

| Warning | Description |
|---------|-------------|
| `unused_locals` | Warns about local variables that are declared but never used |

These warnings are implemented as diagnostic passes that run during compilation.

Sources: [crates/cli/src/main.rs:144-166]()

## Exit Codes

The CLI uses standard exit codes to indicate the result of command execution:

| Exit Code | Meaning |
|-----------|---------|
| 0 | Success (compilation or command completed successfully) |
| 1 | Failure (compilation errors or command failed) |

Sources: [crates/cli/src/main.rs:168-186]()

## Common Usage Examples

### Decompiling the Game's Scripts

```bash
redscript decompile -b r6/cache/final.redscripts -o decompiled_scripts.reds
```

### Compiling Mod Scripts

```bash
redscript compile -s my_mod_directory -b r6/cache/final.redscripts -o r6/cache/final.redscripts
```

### Linting Mod Scripts

```bash
redscript lint -s my_mod_directory -b r6/cache/final.redscripts -W unused_locals
```

### Formatting Source Code

```bash
redscript format -s my_mod_directory --save
```

### Checking Format in CI/CD

```bash
redscript format -s my_mod_directory -c
```

## Internal Implementation Details

The CLI commands are implemented in `crates/cli/src/main.rs`, with each command having its own function:

1. `compile()` - Handles compilation of source files
2. `lint()` - Checks source files for errors
3. `decompile()` - Converts a bundle file to source code
4. `format()` - Formats source files

The core command execution flow typically follows these steps:

1. Parse command-line arguments
2. Load source files and/or bundle files
3. Process the inputs based on the command
4. Generate output (compiled bundle, diagnostics, formatted source, etc.)
5. Return appropriate exit code

The CLI command structure is defined using the `argh` crate, which provides a declarative approach to CLI argument parsing.

Sources: [crates/cli/src/main.rs:23-37](), [crates/cli/src/main.rs:168-186]()

---

