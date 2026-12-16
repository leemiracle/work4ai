<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/rellic · page 4 Tools · fetched 2026-11-16 -->

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/decomp/Decomp.cpp](tools/decomp/Decomp.cpp)
- [tools/repl/Repl.cpp](tools/repl/Repl.cpp)
- [tools/xref/README.md](tools/xref/README.md)
- [tools/xref/Xref.cpp](tools/xref/Xref.cpp)
- [tools/xref/www/index.html](tools/xref/www/index.html)

</details>



Rellic provides multiple user-facing tools that expose the core decompilation engine through different interfaces. These tools range from batch command-line utilities to interactive exploration environments, each optimized for specific workflows. This page provides an overview of the tool ecosystem; detailed documentation for each tool is available in the subsections.

## Tool Architecture

All Rellic tools share a common architecture: they link against the core `rellic` library and provide different interfaces for accessing the decompilation functionality.

**Tool Architecture Diagram**

```mermaid
graph TB
    subgraph "Batch Tools"
        DECOMP["rellic-decomp<br/>CLI decompiler"]
        HEADERGEN["rellic-headergen<br/>Header extractor"]
        DEC2HEX["rellic-dec2hex<br/>Hex converter"]
    end
    
    subgraph "Interactive Tools"
        XREF["rellic-xref<br/>Web interface<br/>(httplib server)"]
        REPL["rellic-repl<br/>Command shell<br/>(linenoise)"]
    end
    
    subgraph "Integration"
        IDA["ida-rellic.py<br/>IDA Pro plugin"]
    end
    
    subgraph "Core Library"
        LIBRELLIC["librellic<br/>Decompiler.cpp<br/>GenerateAST<br/>ASTPass framework"]
    end
    
    DECOMP --> LIBRELLIC
    HEADERGEN --> LIBRELLIC
    DEC2HEX --> LIBRELLIC
    XREF --> LIBRELLIC
    REPL --> LIBRELLIC
    IDA --> DECOMP
    
    subgraph "Dependencies"
        GFLAGS["gflags<br/>CLI parsing"]
        GLOG["glog<br/>Logging"]
        HTTPLIB["cpp-httplib<br/>HTTP server"]
        LINENOISE["linenoise<br/>REPL interface"]
    end
    
    DECOMP --> GFLAGS
    DECOMP --> GLOG
    HEADERGEN --> GFLAGS
    HEADERGEN --> GLOG
    DEC2HEX --> GFLAGS
    DEC2HEX --> GLOG
    XREF --> GFLAGS
    XREF --> GLOG
    XREF --> HTTPLIB
    REPL --> GFLAGS
    REPL --> GLOG
    REPL --> LINENOISE
```

Sources: [tools/CMakeLists.txt:9-157](), [tools/decomp/Decomp.cpp:1-137](), [tools/xref/Xref.cpp:1-878](), [tools/repl/Repl.cpp:1-538](), [tools/headergen/HeaderGen.cpp:1-121]()

## Tool Comparison

The following table summarizes the key characteristics of each tool:

| Tool | Interface | Use Case | Pass Control | Output Format |
|------|-----------|----------|--------------|---------------|
| `rellic-decomp` | CLI (batch) | Automated decompilation pipelines | Limited (flags) | C source file |
| `rellic-xref` | Web UI | Interactive exploration, visual cross-referencing | Full (selective application) | HTML with bidirectional highlighting |
| `rellic-repl` | Command shell | Incremental experimentation, debugging passes | Full (selective application) | Terminal output with diff support |
| `rellic-headergen` | CLI (batch) | Extract C headers from bitcode | N/A (fixed pipeline) | C header file |
| `ida-rellic.py` | IDA plugin | In-context decompilation within IDA Pro | Limited (uses default chain) | IDA output window |
| `rellic-dec2hex` | CLI (utility) | Decimal to hex conversion | N/A | Hex output |

Sources: [tools/decomp/Decomp.cpp:26-33](), [tools/xref/Xref.cpp:69-72](), [tools/repl/Repl.cpp:178-205](), [tools/headergen/HeaderGen.cpp:27-30]()

## Batch Processing Tools

### rellic-decomp

The primary batch decompilation tool for automated workflows. It implements a complete decompilation pipeline from bitcode to C source in a single invocation.

**Key Features:**
- Command-line interface optimized for scripting and CI/CD integration
- Configurable preprocessing passes (PHI removal, switch lowering)
- Optional Z3-based optimizations via `--disable_z3` flag
- Integrated with test infrastructure for validation

**Basic Usage Pattern:**
```bash
rellic-decomp --input input.bc --output output.c
```

The tool executes the following pipeline internally:
1. Load LLVM module via `rellic::LoadModuleFromFile` [tools/decomp/Decomp.cpp:114-115]()
2. Apply preprocessing based on flags [tools/decomp/Decomp.cpp:121-123]()
3. Invoke `rellic::Decompile` with options [tools/decomp/Decomp.cpp:125]()
4. Print resulting AST to output file [tools/decomp/Decomp.cpp:128]()

See page [4.1]() for detailed documentation.

Sources: [tools/decomp/Decomp.cpp:26-137](), [tools/CMakeLists.txt:13-26]()

### rellic-headergen

Extracts C/C++ header files from LLVM bitcode, focusing on type declarations and function prototypes rather than complete implementations.

**Key Features:**
- Generates header files with structure definitions and function signatures
- Leverages DWARF debug information when available
- Useful for creating API interfaces from compiled libraries
- Configurable prototype generation via `--generate_prototypes` flag

See page [4.4]() for detailed documentation.

Sources: [tools/headergen/HeaderGen.cpp:1-121](), [tools/CMakeLists.txt:32-45]()

### rellic-dec2hex

A utility tool for converting decimal values to hexadecimal representation. This is a helper utility rather than a core decompilation tool.

Sources: [tools/dec2hex/dec2hex.cpp:1-67](), [tools/CMakeLists.txt:110-123]()

## Interactive Tools

### rellic-xref

A web-based interface that provides visual exploration of the decompilation process with bidirectional cross-referencing between LLVM IR and generated C code.

**Architecture:**

```mermaid
graph TB
    subgraph "Client Side"
        BROWSER["Web Browser"]
        VUE["Vue.js Application"]
        SPLITPANE["Splitpanes UI"]
    end
    
    subgraph "Server Side (rellic-xref)"
        SERVER["httplib::Server<br/>HTTP endpoints"]
        SESSION["Session<br/>per-client state"]
        CONTEXT["llvm::LLVMContext<br/>llvm::Module<br/>clang::ASTUnit<br/>DecompilationContext"]
    end
    
    subgraph "HTTP API"
        POST_MODULE["/action/module POST<br/>LoadModule()"]
        POST_DECOMP["/action/decompile POST<br/>Decompile()"]
        POST_RUN["/action/run POST<br/>Run()"]
        POST_FIX["/action/fixpoint POST<br/>Fixpoint()"]
        GET_MODULE["/action/module GET<br/>PrintModule()"]
        GET_AST["/action/ast GET<br/>PrintAST()"]
        GET_PROV["/action/provenance GET<br/>PrintProvenance()"]
    end
    
    BROWSER --> VUE
    VUE --> SPLITPANE
    VUE --> SERVER
    
    SERVER --> POST_MODULE
    SERVER --> POST_DECOMP
    SERVER --> POST_RUN
    SERVER --> POST_FIX
    SERVER --> GET_MODULE
    SERVER --> GET_AST
    SERVER --> GET_PROV
    
    POST_MODULE --> SESSION
    POST_DECOMP --> SESSION
    POST_RUN --> SESSION
    POST_FIX --> SESSION
    GET_MODULE --> SESSION
    GET_AST --> SESSION
    GET_PROV --> SESSION
    
    SESSION --> CONTEXT
```

**Key Features:**
- Session-based architecture with 30-minute persistence [tools/xref/Xref.cpp:76]()
- Real-time AST/IR cross-referencing via `provenance` maps [tools/xref/Xref.cpp:778-831]()
- Selective pass application through REST API [tools/xref/Xref.cpp:386-436]()
- AnghaBench integration for benchmark browsing [tools/xref/Xref.cpp:744-776]()
- Three-pane split view: pass selection, AST output, IR view [tools/xref/www/index.html:80-95]()

**Session Management:**

Each client receives a unique session ID stored in cookies [tools/xref/Xref.cpp:174-204](). Sessions maintain:
- `llvm::LLVMContext` - LLVM context for the module
- `llvm::Module` - loaded bitcode module
- `clang::ASTUnit` - generated Clang AST
- `DecompilationContext` - provenance tracking state
- `ASTPass` - currently executing pass (for cancellation)

Thread safety is ensured via `LoadMutex` and `MutationMutex` [tools/xref/Xref.cpp:107-117]().

See page [4.2]() for detailed documentation including API reference and UI usage.

Sources: [tools/xref/Xref.cpp:69-878](), [tools/xref/www/index.html:1-102](), [tools/xref/README.md:1-44](), [tools/CMakeLists.txt:51-70]()

### rellic-repl

An interactive command-line shell for incremental decompilation and pass experimentation. Built on the `linenoise` library for readline-like functionality.

**Architecture:**

```mermaid
graph LR
    subgraph "REPL Session State"
        CTX["llvm::LLVMContext llvm_ctx<br/>(global)"]
        MOD["std::unique_ptr&lt;llvm::Module&gt; module<br/>(global)"]
        AST["std::unique_ptr&lt;clang::ASTUnit&gt; ast_unit<br/>(global)"]
        DECCTX["std::unique_ptr&lt;DecompilationContext&gt; dec_ctx<br/>(global)"]
        PASS["std::unique_ptr&lt;CompositeASTPass&gt; global_pass<br/>(global)"]
    end
    
    subgraph "Command Handlers"
        DO_LOAD["do_load()<br/>LoadModuleFromFile"]
        DO_APPLY["do_apply()<br/>RemovePHINodes<br/>LowerSwitches"]
        DO_DECOMP["do_decompile()<br/>GenerateAST<br/>LocalDeclRenamer"]
        DO_RUN["do_run()<br/>CreatePass<br/>CompositeASTPass::Run"]
        DO_FIX["do_fixpoint()<br/>CompositeASTPass::Fixpoint"]
        DO_PRINT["do_print()<br/>print module/ast"]
    end
    
    subgraph "User Interface"
        LINENOISE["linenoise()<br/>REPL prompt"]
        COMPLETE["completion()<br/>Tab completion"]
        HISTORY["linenoiseHistoryAdd()<br/>Command history"]
    end
    
    LINENOISE --> DO_LOAD
    LINENOISE --> DO_APPLY
    LINENOISE --> DO_DECOMP
    LINENOISE --> DO_RUN
    LINENOISE --> DO_FIX
    LINENOISE --> DO_PRINT
    
    DO_LOAD --> MOD
    DO_APPLY --> MOD
    DO_DECOMP --> AST
    DO_DECOMP --> DECCTX
    DO_RUN --> PASS
    DO_FIX --> PASS
    
    COMPLETE --> LINENOISE
    HISTORY --> LINENOISE
```

**Key Features:**
- Global state management for module, AST, and decompilation context [tools/repl/Repl.cpp:61-65]()
- Command completion for passes and commands [tools/repl/Repl.cpp:402-476]()
- Optional diff mode using `fork()`/`execl()` to invoke system `diff` [tools/repl/Repl.cpp:112-146]()
- Signal handling for pass interruption via `SIGTSTP` [tools/repl/Repl.cpp:172-176]()
- Pass factory function `CreatePass()` mapping short IDs to pass instances [tools/repl/Repl.cpp:148-170]()

**Command Categories:**

| Category | Commands | Implementation |
|----------|----------|----------------|
| Module loading | `load` | `do_load()` calls `rellic::LoadModuleFromFile` |
| Preprocessing | `apply remove-phi-nodes`, `apply lower-switches` | `do_apply()` uses `llvm::DemotePHIToStack`, `llvm::LowerSwitchPass` |
| Decompilation | `decompile` | `do_decompile()` runs `GenerateAST::run` + renamers |
| Refinement | `run [passes]`, `fixpoint [passes]` | `do_run()`, `do_fixpoint()` create `CompositeASTPass` |
| Inspection | `print module`, `print ast` | `do_print()` prints to stdout |
| Utilities | `diff on/off`, `clear`, `help`, `quit` | Various helper functions |

**Pass Abbreviations:**

The REPL uses short identifiers for passes (defined in `available_passes` array [tools/repl/Repl.cpp:96-97]()):

```
cbr  -> CondBasedRefine
dse  -> DeadStmtElim
ec   -> ExprCombine
lr   -> LoopRefine
mc   -> MaterializeConds
ncp  -> NestedCondProp
nsc  -> NestedScopeCombine
rbr  -> ReachBasedRefine
zcs  -> Z3CondSimplify
```

See page [4.3]() for detailed command reference and usage examples.

Sources: [tools/repl/Repl.cpp:1-538](), [tools/CMakeLists.txt:76-105]()

## External Integrations

### IDA Pro Plugin (ida-rellic.py)

Integrates Rellic into the IDA Pro disassembler, providing in-context decompilation alongside IDA's native analysis.

**Integration Architecture:**

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDA_UI["IDA UI<br/>Disassembly view"]
        IDA_FUNC["ida_funcs<br/>Function context"]
        IDA_ACTION["RellicDecompile<br/>IDAPython action"]
    end
    
    subgraph "Anvill Pipeline"
        SPEC["Anvill specification<br/>JSON format"]
        ANVILL_BIN["anvill-decompile-json<br/>Binary lifter"]
        BITCODE["LLVM bitcode<br/>.bc file"]
    end
    
    subgraph "LLVM Preprocessing"
        OPT["opt -reg2mem<br/>PHI elimination"]
        BC_OPT["Optimized bitcode"]
    end
    
    subgraph "Rellic"
        DECOMP["rellic-decomp<br/>--input --output"]
        C_OUTPUT["Decompiled C code"]
    end
    
    IDA_UI --> IDA_ACTION
    IDA_ACTION --> IDA_FUNC
    IDA_FUNC --> SPEC
    SPEC --> ANVILL_BIN
    ANVILL_BIN --> BITCODE
    BITCODE --> OPT
    OPT --> BC_OPT
    BC_OPT --> DECOMP
    DECOMP --> C_OUTPUT
    C_OUTPUT --> IDA_UI
```

**Workflow:**
1. User selects function in IDA and invokes plugin (Ctrl+Y or right-click menu)
2. Plugin generates Anvill specification from IDA's function metadata
3. `anvill-decompile-json` lifts binary to LLVM bitcode
4. `opt -reg2mem` removes PHI nodes for cleaner output
5. `rellic-decomp` decompiles to C code
6. Result displayed in IDA's output window

The plugin is installed to `share/rellic/ida-rellic.py` [tools/CMakeLists.txt:152-155]().

See page [4.5]() for installation instructions and configuration details.

Sources: [tools/plugins/ida-rellic.py:1-100](), [tools/CMakeLists.txt:152-155]()

## Tool Selection Guide

Choosing the appropriate tool depends on your use case:

**Use rellic-decomp when:**
- Automating decompilation in build scripts or CI/CD pipelines
- Processing many files in batch
- Integrating with other command-line tools
- Requiring reproducible, scriptable workflows

**Use rellic-xref when:**
- Exploring the relationship between IR and generated C code
- Debugging decompilation issues visually
- Experimenting with different pass orderings
- Needing to share decompilation sessions with colleagues (via shared server)
- Working with AnghaBench test cases

**Use rellic-repl when:**
- Developing or debugging AST refinement passes
- Learning how individual passes transform the AST
- Needing quick iteration without full recompilation
- Comparing pass behavior with diff mode
- Working locally without network dependencies

**Use rellic-headergen when:**
- Extracting API interfaces from compiled libraries
- Generating headers for reverse-engineered code
- Creating minimal header files for interoperability

**Use ida-rellic.py when:**
- Working within IDA Pro's analysis workflow
- Needing decompilation integrated with disassembly view
- Leveraging IDA's existing function identification and analysis

## Common Features Across Tools

All the command-line tools share common features:

1. Version reporting with detailed build information
2. Logging via glog
3. Command-line argument parsing via gflags
4. Error handling with appropriate exit codes

Sources: [tools/decomp/Decomp.cpp:54-81](), [tools/repl/Repl.cpp:67-94](), [tools/headergen/HeaderGen.cpp:33-60](), [tools/xref/Xref.cpp:78-105]()

---

