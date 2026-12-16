<!-- source: DeepWiki mcp.deepwiki.com · repo jjyg/metasm · page 9 Native Code Loading (DynLdr) and Ruby JIT · fetched 2026-11-16 -->

# Native Code Loading (DynLdr) and Ruby JIT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/dynldr.rb](metasm/dynldr.rb)
- [misc/objscan.rb](misc/objscan.rb)
- [samples/dynamic_ruby.rb](samples/dynamic_ruby.rb)
- [samples/metasm-shell.rb](samples/metasm-shell.rb)
- [tests/dynldr.rb](tests/dynldr.rb)

</details>



Metasm provides robust runtime native interop and dynamic Ruby compilation tools that allow Ruby scripts to interact directly with native libraries, compile C or assembly snippets on the fly, allocate executable memory, and inspect or modify the internal structures of the Ruby interpreter [metasm/dynldr.rb:6-8](), [samples/dynamic_ruby.rb:6-8](). 

This page serves as a high-level overview of these features. For comprehensive technical details, consult the following child pages:
- [DynLdr](#9.1)
- [Ruby AST Compilation (dynamic_ruby)](#9.2)

---

## 9.1 DynLdr Overview

`Metasm::DynLdr` is a pure-Ruby mechanism that bootstraps native interactions, allowing users to load shared libraries, resolve symbols via OS linkers or the Process Environment Block (PEB), invoke native functions using custom ABIs, register callbacks, and manage memory protection flags [metasm/dynldr.rb:10-11](), [tests/dynldr.rb:12-52](). 

`DynLdr` exposes helper methods such as `new_api_c` to bind external functions, `new_func_c` to compile inline C source code into executable stubs, and `new_func_asm` for inline assembly integration [tests/dynldr.rb:12-40](). It also handles memory allocation and permission manipulation (`memory_perm`) required for dynamic code execution [samples/dynamic_ruby.rb:57-57]().

```mermaid
graph TD
    sub5[""Natural Language Space""]
    sub6[""Code Entity Space""]
    
    NL_DynLdr[""Dynamic Native Loader""] --> Code_DynLdr[""Metasm::DynLdr""]
    NL_CBinding[""Bind External C API""] --> Code_NewApiC[""DynLdr.new_api_c""]
    NL_InlineC[""Compile Inline C Code""] --> Code_NewFuncC[""DynLdr.new_func_c""]
    NL_Callback[""Register Callback Stub""] --> Code_CbAlloc[""DynLdr.callback_alloc_c""]

    Code_DynLdr --> Code_NewApiC
    Code_DynLdr --> Code_NewFuncC
    Code_DynLdr --> Code_CbAlloc

    style sub5 fill:none,stroke:none
    style sub6 fill:none,stroke:none
```
Sources: `metasm/dynldr.rb:10-15](), [tests/dynldr.rb:12-52]()`

For deep technical details on binary module bootstrapping, raw invocation ABIs, and symbol resolution, see [DynLdr](#9.1).

Sources: `[metasm/dynldr.rb:10-15](), [tests/dynldr.rb:12-52]()`

---

## 9.2 Ruby AST Compilation (Dynamic Ruby)

The `Metasm::RubyHack` class (extending `DynLdr`) hooks directly into the Ruby interpreter to inspect its internal Abstract Syntax Tree (AST), extract method definitions, and dynamically replace or compile method implementations using raw machine code [samples/dynamic_ruby.rb:14-16](). 

By leveraging memory writing primitives and custom binary bindings (`set_method_binary`), `RubyHack` enables experimental Ruby-to-native JIT compilation where Ruby method bodies are replaced by optimized shellcodes or compiled C routines [samples/dynamic_ruby.rb:56-85](). Additionally, utilities like `objscan.rb` provide graph-walking capabilities to scan object attributes and locate nodes within complex object structures [misc/objscan.rb:9-40]().

```mermaid
graph TD
    sub7[""Natural Language Space""]
    sub8[""Code Entity Space""]

    NL_RubyHack[""Ruby Interpreter Hacking""] --> Code_RubyHack[""Metasm::RubyHack""]
    NL_AstInspect[""Read Method AST""] --> Code_ReadAst[""RubyHack.read_method_ast""]
    NL_JitMethod[""Compile and Bind Method""] --> Code_SetBin[""RubyHack.set_method_binary""]
    NL_ObjScan[""Object Graph Scanner""] --> Code_ObjScan[""Object#scan_for""]

    Code_RubyHack --> Code_ReadAst
    Code_RubyHack --> Code_SetBin
    Code_RubyHack --> Code_ObjScan

    style sub7 fill:none,stroke:none
    style sub8 fill:none,stroke:none
```
Sources: `[samples/dynamic_ruby.rb:14-95](), [misc/objscan.rb:9-40]()`

For deep technical details on RubyHack AST node structures, live compilation translation pipelines, and extension generation, see [Ruby AST Compilation (dynamic_ruby)](#9.2).

Sources: `[samples/dynamic_ruby.rb:14-95](), [misc/objscan.rb:9-40]()`

---

