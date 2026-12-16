<!-- source: DeepWiki mcp.deepwiki.com · repo pypy/pypy · page 1 PyPy Overview · fetched 2026-11-17 -->

# PyPy Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mailmap](.mailmap)
- [LICENSE](LICENSE)
- [pypy/doc/conf.py](pypy/doc/conf.py)
- [pypy/doc/contributor.rst](pypy/doc/contributor.rst)
- [pypy/doc/index-of-release-notes.rst](pypy/doc/index-of-release-notes.rst)
- [pypy/doc/index-of-whatsnew.rst](pypy/doc/index-of-whatsnew.rst)
- [pypy/doc/release-v7.3.4.rst](pypy/doc/release-v7.3.4.rst)
- [pypy/doc/release-v7.3.6.rst](pypy/doc/release-v7.3.6.rst)
- [pypy/doc/requirements.txt](pypy/doc/requirements.txt)
- [pypy/doc/tool/makecontributor.py](pypy/doc/tool/makecontributor.py)
- [pypy/doc/whatsnew-pypy2-7.3.1.rst](pypy/doc/whatsnew-pypy2-7.3.1.rst)
- [pypy/doc/whatsnew-pypy2-7.3.4.rst](pypy/doc/whatsnew-pypy2-7.3.4.rst)
- [pypy/doc/whatsnew-pypy2-7.3.6.rst](pypy/doc/whatsnew-pypy2-7.3.6.rst)
- [pypy/doc/whatsnew-pypy3-7.3.1.rst](pypy/doc/whatsnew-pypy3-7.3.1.rst)
- [pypy/doc/whatsnew-pypy3-7.3.2.rst](pypy/doc/whatsnew-pypy3-7.3.2.rst)
- [pypy/doc/whatsnew-pypy3-7.3.3.rst](pypy/doc/whatsnew-pypy3-7.3.3.rst)
- [pypy/interpreter/baseobjspace.py](pypy/interpreter/baseobjspace.py)
- [pypy/interpreter/error.py](pypy/interpreter/error.py)
- [pypy/interpreter/executioncontext.py](pypy/interpreter/executioncontext.py)
- [pypy/interpreter/function.py](pypy/interpreter/function.py)
- [pypy/interpreter/gateway.py](pypy/interpreter/gateway.py)
- [pypy/interpreter/interactive.py](pypy/interpreter/interactive.py)
- [pypy/interpreter/pycode.py](pypy/interpreter/pycode.py)
- [pypy/interpreter/pyframe.py](pypy/interpreter/pyframe.py)
- [pypy/interpreter/pyopcode.py](pypy/interpreter/pyopcode.py)
- [pypy/interpreter/test/apptest_function.py](pypy/interpreter/test/apptest_function.py)
- [pypy/interpreter/test/test_error.py](pypy/interpreter/test/test_error.py)
- [pypy/interpreter/test/test_executioncontext.py](pypy/interpreter/test/test_executioncontext.py)
- [pypy/interpreter/test/test_function.py](pypy/interpreter/test/test_function.py)
- [pypy/interpreter/test/test_gateway.py](pypy/interpreter/test/test_gateway.py)
- [pypy/interpreter/test/test_interpreter.py](pypy/interpreter/test/test_interpreter.py)
- [pypy/module/cpyext/include/patchlevel.h](pypy/module/cpyext/include/patchlevel.h)
- [pypy/module/cpyext/test/test_version.py](pypy/module/cpyext/test/test_version.py)
- [pypy/module/micronumpy/__init__.py](pypy/module/micronumpy/__init__.py)
- [pypy/module/micronumpy/arrayops.py](pypy/module/micronumpy/arrayops.py)
- [pypy/module/micronumpy/base.py](pypy/module/micronumpy/base.py)
- [pypy/module/micronumpy/boxes.py](pypy/module/micronumpy/boxes.py)
- [pypy/module/micronumpy/casting.py](pypy/module/micronumpy/casting.py)
- [pypy/module/micronumpy/compile.py](pypy/module/micronumpy/compile.py)
- [pypy/module/micronumpy/concrete.py](pypy/module/micronumpy/concrete.py)
- [pypy/module/micronumpy/ctors.py](pypy/module/micronumpy/ctors.py)
- [pypy/module/micronumpy/descriptor.py](pypy/module/micronumpy/descriptor.py)
- [pypy/module/micronumpy/flatiter.py](pypy/module/micronumpy/flatiter.py)
- [pypy/module/micronumpy/iterators.py](pypy/module/micronumpy/iterators.py)
- [pypy/module/micronumpy/loop.py](pypy/module/micronumpy/loop.py)
- [pypy/module/micronumpy/ndarray.py](pypy/module/micronumpy/ndarray.py)
- [pypy/module/micronumpy/nditer.py](pypy/module/micronumpy/nditer.py)
- [pypy/module/micronumpy/selection.py](pypy/module/micronumpy/selection.py)
- [pypy/module/micronumpy/strides.py](pypy/module/micronumpy/strides.py)
- [pypy/module/micronumpy/support.py](pypy/module/micronumpy/support.py)
- [pypy/module/micronumpy/test/dummy_module.py](pypy/module/micronumpy/test/dummy_module.py)
- [pypy/module/micronumpy/test/test_arrayops.py](pypy/module/micronumpy/test/test_arrayops.py)
- [pypy/module/micronumpy/test/test_base.py](pypy/module/micronumpy/test/test_base.py)
- [pypy/module/micronumpy/test/test_casting.py](pypy/module/micronumpy/test/test_casting.py)
- [pypy/module/micronumpy/test/test_compile.py](pypy/module/micronumpy/test/test_compile.py)
- [pypy/module/micronumpy/test/test_dtypes.py](pypy/module/micronumpy/test/test_dtypes.py)
- [pypy/module/micronumpy/test/test_iterators.py](pypy/module/micronumpy/test/test_iterators.py)
- [pypy/module/micronumpy/test/test_ndarray.py](pypy/module/micronumpy/test/test_ndarray.py)
- [pypy/module/micronumpy/test/test_nditer.py](pypy/module/micronumpy/test/test_nditer.py)
- [pypy/module/micronumpy/test/test_object_arrays.py](pypy/module/micronumpy/test/test_object_arrays.py)
- [pypy/module/micronumpy/test/test_outarg.py](pypy/module/micronumpy/test/test_outarg.py)
- [pypy/module/micronumpy/test/test_scalar.py](pypy/module/micronumpy/test/test_scalar.py)
- [pypy/module/micronumpy/test/test_selection.py](pypy/module/micronumpy/test/test_selection.py)
- [pypy/module/micronumpy/test/test_subtype.py](pypy/module/micronumpy/test/test_subtype.py)
- [pypy/module/micronumpy/test/test_ufuncs.py](pypy/module/micronumpy/test/test_ufuncs.py)
- [pypy/module/micronumpy/test/test_zjit.py](pypy/module/micronumpy/test/test_zjit.py)
- [pypy/module/micronumpy/types.py](pypy/module/micronumpy/types.py)
- [pypy/module/micronumpy/ufuncs.py](pypy/module/micronumpy/ufuncs.py)
- [pypy/module/sys/test/test_version.py](pypy/module/sys/test/test_version.py)
- [pypy/module/sys/version.py](pypy/module/sys/version.py)
- [pypy/objspace/descroperation.py](pypy/objspace/descroperation.py)
- [pypy/objspace/std/benchmark/bench_dict.py](pypy/objspace/std/benchmark/bench_dict.py)
- [pypy/objspace/std/listobject.py](pypy/objspace/std/listobject.py)
- [pypy/objspace/std/objectobject.py](pypy/objspace/std/objectobject.py)
- [pypy/objspace/std/objspace.py](pypy/objspace/std/objspace.py)
- [pypy/objspace/std/test/apptest_userobject.py](pypy/objspace/std/test/apptest_userobject.py)
- [pypy/objspace/std/test/test_listobject.py](pypy/objspace/std/test/test_listobject.py)
- [pypy/objspace/std/test/test_liststrategies.py](pypy/objspace/std/test/test_liststrategies.py)
- [pypy/objspace/std/test/test_userobject.py](pypy/objspace/std/test/test_userobject.py)
- [pypy/objspace/std/transparent.py](pypy/objspace/std/transparent.py)
- [pypy/objspace/std/util.py](pypy/objspace/std/util.py)
- [pypy/objspace/test/apptest_descriptor.py](pypy/objspace/test/apptest_descriptor.py)
- [pypy/objspace/test/test_descroperation.py](pypy/objspace/test/test_descroperation.py)
- [pypy/tool/clean_old_branches.py](pypy/tool/clean_old_branches.py)
- [pypy/tool/test/test_license.py](pypy/tool/test/test_license.py)
- [rpython/doc/conf.py](rpython/doc/conf.py)
- [rpython/doc/requirements.txt](rpython/doc/requirements.txt)
- [rpython/jit/backend/arm/arch.py](rpython/jit/backend/arm/arch.py)
- [rpython/jit/backend/arm/assembler.py](rpython/jit/backend/arm/assembler.py)
- [rpython/jit/backend/arm/callbuilder.py](rpython/jit/backend/arm/callbuilder.py)
- [rpython/jit/backend/arm/codebuilder.py](rpython/jit/backend/arm/codebuilder.py)
- [rpython/jit/backend/arm/instructions.py](rpython/jit/backend/arm/instructions.py)
- [rpython/jit/backend/arm/opassembler.py](rpython/jit/backend/arm/opassembler.py)
- [rpython/jit/backend/arm/regalloc.py](rpython/jit/backend/arm/regalloc.py)
- [rpython/jit/backend/arm/runner.py](rpython/jit/backend/arm/runner.py)
- [rpython/jit/backend/arm/test/support.py](rpython/jit/backend/arm/test/support.py)
- [rpython/jit/backend/arm/test/test_callbuilder.py](rpython/jit/backend/arm/test/test_callbuilder.py)
- [rpython/jit/backend/arm/test/test_instr_codebuilder.py](rpython/jit/backend/arm/test/test_instr_codebuilder.py)
- [rpython/jit/backend/arm/test/test_regalloc.py](rpython/jit/backend/arm/test/test_regalloc.py)
- [rpython/jit/backend/llgraph/runner.py](rpython/jit/backend/llgraph/runner.py)
- [rpython/jit/backend/llsupport/assembler.py](rpython/jit/backend/llsupport/assembler.py)
- [rpython/jit/backend/llsupport/descr.py](rpython/jit/backend/llsupport/descr.py)
- [rpython/jit/backend/llsupport/gc.py](rpython/jit/backend/llsupport/gc.py)
- [rpython/jit/backend/llsupport/llmodel.py](rpython/jit/backend/llsupport/llmodel.py)
- [rpython/jit/backend/llsupport/memcpy.py](rpython/jit/backend/llsupport/memcpy.py)
- [rpython/jit/backend/llsupport/regalloc.py](rpython/jit/backend/llsupport/regalloc.py)
- [rpython/jit/backend/llsupport/rewrite.py](rpython/jit/backend/llsupport/rewrite.py)
- [rpython/jit/backend/llsupport/test/test_descr.py](rpython/jit/backend/llsupport/test/test_descr.py)
- [rpython/jit/backend/llsupport/test/test_gc_integration.py](rpython/jit/backend/llsupport/test/test_gc_integration.py)
- [rpython/jit/backend/llsupport/test/test_regalloc.py](rpython/jit/backend/llsupport/test/test_regalloc.py)
- [rpython/jit/backend/llsupport/test/test_regalloc_integration.py](rpython/jit/backend/llsupport/test/test_regalloc_integration.py)
- [rpython/jit/backend/llsupport/test/test_rewrite.py](rpython/jit/backend/llsupport/test/test_rewrite.py)
- [rpython/jit/backend/model.py](rpython/jit/backend/model.py)
- [rpython/jit/backend/test/runner_test.py](rpython/jit/backend/test/runner_test.py)
- [rpython/jit/backend/x86/assembler.py](rpython/jit/backend/x86/assembler.py)
- [rpython/jit/backend/x86/regalloc.py](rpython/jit/backend/x86/regalloc.py)
- [rpython/jit/backend/x86/reghint.py](rpython/jit/backend/x86/reghint.py)
- [rpython/jit/backend/x86/runner.py](rpython/jit/backend/x86/runner.py)
- [rpython/jit/backend/x86/test/test_regalloc.py](rpython/jit/backend/x86/test/test_regalloc.py)
- [rpython/jit/backend/x86/test/test_runner.py](rpython/jit/backend/x86/test/test_runner.py)
- [rpython/jit/codewriter/heaptracker.py](rpython/jit/codewriter/heaptracker.py)
- [rpython/jit/metainterp/blackhole.py](rpython/jit/metainterp/blackhole.py)
- [rpython/jit/metainterp/compile.py](rpython/jit/metainterp/compile.py)
- [rpython/jit/metainterp/executor.py](rpython/jit/metainterp/executor.py)
- [rpython/jit/metainterp/history.py](rpython/jit/metainterp/history.py)
- [rpython/jit/metainterp/pyjitpl.py](rpython/jit/metainterp/pyjitpl.py)
- [rpython/jit/metainterp/resoperation.py](rpython/jit/metainterp/resoperation.py)
- [rpython/jit/metainterp/test/test_ajit.py](rpython/jit/metainterp/test/test_ajit.py)
- [rpython/memory/gc/base.py](rpython/memory/gc/base.py)
- [rpython/memory/gc/generation.py](rpython/memory/gc/generation.py)
- [rpython/memory/gc/incminimark.py](rpython/memory/gc/incminimark.py)
- [rpython/memory/gc/inspector.py](rpython/memory/gc/inspector.py)
- [rpython/memory/gc/minimark.py](rpython/memory/gc/minimark.py)
- [rpython/memory/gc/semispace.py](rpython/memory/gc/semispace.py)
- [rpython/memory/gc/test/test_direct.py](rpython/memory/gc/test/test_direct.py)
- [rpython/memory/gc/test/test_object_pinning.py](rpython/memory/gc/test/test_object_pinning.py)
- [rpython/memory/gctransform/framework.py](rpython/memory/gctransform/framework.py)
- [rpython/memory/gctransform/transform.py](rpython/memory/gctransform/transform.py)
- [rpython/memory/gctypelayout.py](rpython/memory/gctypelayout.py)
- [rpython/memory/gcwrapper.py](rpython/memory/gcwrapper.py)
- [rpython/memory/support.py](rpython/memory/support.py)
- [rpython/memory/test/gc_test_base.py](rpython/memory/test/gc_test_base.py)
- [rpython/memory/test/test_support.py](rpython/memory/test/test_support.py)
- [rpython/memory/test/test_transformed_gc.py](rpython/memory/test/test_transformed_gc.py)
- [rpython/rlib/compilerinfo.py](rpython/rlib/compilerinfo.py)
- [rpython/rlib/rgc.py](rpython/rlib/rgc.py)
- [rpython/rlib/test/test_compilerinfo.py](rpython/rlib/test/test_compilerinfo.py)
- [rpython/rlib/test/test_rgc.py](rpython/rlib/test/test_rgc.py)
- [rpython/rtyper/llinterp.py](rpython/rtyper/llinterp.py)
- [rpython/rtyper/lltypesystem/llheap.py](rpython/rtyper/lltypesystem/llheap.py)
- [rpython/rtyper/lltypesystem/lloperation.py](rpython/rtyper/lltypesystem/lloperation.py)
- [rpython/rtyper/lltypesystem/opimpl.py](rpython/rtyper/lltypesystem/opimpl.py)
- [rpython/translator/c/database.py](rpython/translator/c/database.py)
- [rpython/translator/c/dlltool.py](rpython/translator/c/dlltool.py)
- [rpython/translator/c/extfunc.py](rpython/translator/c/extfunc.py)
- [rpython/translator/c/funcgen.py](rpython/translator/c/funcgen.py)
- [rpython/translator/c/src/commondefs.h](rpython/translator/c/src/commondefs.h)
- [rpython/translator/c/test/test_database.py](rpython/translator/c/test/test_database.py)
- [rpython/translator/c/test/test_newgc.py](rpython/translator/c/test/test_newgc.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the PyPy project architecture. PyPy is an alternative Python interpreter implementation featuring a meta-tracing Just-In-Time (JIT) compiler, written in RPython (Restricted Python). This page covers the major subsystems and their interactions.

For detailed information about specific subsystems:
- Object Space and type implementations: see [Interpreter Core](#2)
- JIT compilation details: see [Just-In-Time (JIT) Compiler](#3)
- NumPy array implementation: see [MicroNumPy Array Implementation](#4.1)
- C extension support: see [C API Compatibility Layer (CPyExt)](#5.1)
- RPython translation toolchain: see [RPython Framework](#6)

## Architecture Overview

PyPy's architecture consists of four major layers, each with distinct responsibilities:

```mermaid
graph TB
    subgraph "Application Layer"
        UserCode["Python Application Code"]
        NumPyCode["NumPy-style Numerical Code"]
        CExts["C Extension Modules"]
    end
    
    subgraph "Interpreter Layer"
        ObjSpace["StdObjSpace<br/>W_Root hierarchy<br/>W_IntObject, W_DictMultiObject, etc."]
        BytecodeExec["Bytecode Execution<br/>PyFrame.dispatch()<br/>ExecutionContext"]
        BuiltinMods["Built-in Modules<br/>micronumpy, posix, sys"]
    end
    
    subgraph "JIT Compilation Layer"
        MetaInterp["Meta-Interpreter<br/>MIFrame.setup()<br/>Trace Recording"]
        OptPasses["Optimization Pipeline<br/>OptIntBounds, OptVirtualize<br/>OptHeap, OptRewrite"]
        Backend["Code Generation<br/>Assembler386<br/>RegAlloc"]
    end
    
    subgraph "RPython Runtime Layer"
        RLibs["RPython Libraries<br/>rbigint, rutf8, rposix"]
        TypeSys["Type System<br/>rtyper, annotator"]
        FFI["Foreign Function Interface<br/>rffi.llexternal"]
    end
    
    UserCode --> ObjSpace
    NumPyCode --> MicroNumPy["W_NDimArray<br/>ArrayStrategy"]
    CExts --> CPyExt["CPyExt Bridge<br/>PyObject mapping"]
    
    MicroNumPy --> ObjSpace
    CPyExt --> ObjSpace
    
    ObjSpace --> BytecodeExec
    BytecodeExec --> MetaInterp
    
    MetaInterp --> OptPasses
    OptPasses --> Backend
    
    ObjSpace --> RLibs
    BytecodeExec --> RLibs
    BuiltinMods --> RLibs
    
    RLibs --> TypeSys
    RLibs --> FFI
```

**Architecture Layers:**

| Layer | Primary Components | Key Responsibilities |
|-------|-------------------|---------------------|
| Application | Python code, NumPy arrays, C extensions | User-facing functionality |
| Interpreter | `StdObjSpace`, `PyFrame`, built-in modules | Python semantics implementation |
| JIT | `MIFrame`, optimization passes, assemblers | Performance optimization |
| RPython Runtime | `rbigint`, `rutf8`, `rffi` | Low-level primitives and platform abstraction |

Sources: [rpython/jit/backend/x86/assembler.py:1-100](), [pypy/interpreter/baseobjspace.py:1-100](), [rpython/jit/metainterp/pyjitpl.py:1-100](), [pypy/objspace/std/objspace.py:1-100]()

## Core Subsystems

### Interpreter Core: Object Space

The **Object Space** (`StdObjSpace`) is PyPy's implementation of Python's object model. Every Python value is represented as a `W_Root` subclass with optimized storage strategies.

```mermaid
graph TB
    subgraph "W_Root Base Class"
        W_Root["W_Root<br/>baseobjspace.py:36"]
    end
    
    subgraph "Numeric Types"
        W_IntObject["W_IntObject<br/>intobject.py"]
        W_LongObject["W_LongObject<br/>wraps rbigint"]
        W_FloatObject["W_FloatObject<br/>floatobject.py"]
        W_ComplexObject["W_ComplexObject<br/>complexobject.py"]
    end
    
    subgraph "Container Types with Strategies"
        W_ListObject["W_ListObject<br/>+ ListStrategy"]
        W_DictMultiObject["W_DictMultiObject<br/>+ DictStrategy"]
        W_SetObject["W_SetObject<br/>+ SetStrategy"]
        W_TupleObject["W_TupleObject"]
    end
    
    subgraph "String Types"
        W_BytesObject["W_BytesObject<br/>byte strings"]
        W_UnicodeObject["W_UnicodeObject<br/>UTF-8 internal"]
        W_BytearrayObject["W_BytearrayObject"]
    end
    
    subgraph "Strategy Pattern"
        ListStrat["IntegerListStrategy<br/>FloatListStrategy<br/>ObjectListStrategy"]
        DictStrat["IntDictStrategy<br/>BytesDictStrategy<br/>ModuleDictStrategy"]
        SetStrat["IntegerSetStrategy<br/>ObjectSetStrategy"]
    end
    
    W_Root --> W_IntObject
    W_Root --> W_LongObject
    W_Root --> W_FloatObject
    W_Root --> W_ComplexObject
    W_Root --> W_ListObject
    W_Root --> W_DictMultiObject
    W_Root --> W_SetObject
    W_Root --> W_TupleObject
    W_Root --> W_BytesObject
    W_Root --> W_UnicodeObject
    W_Root --> W_BytearrayObject
    
    W_ListObject --> ListStrat
    W_DictMultiObject --> DictStrat
    W_SetObject --> SetStrat
```

**Strategy Pattern Implementation:**

The strategy pattern dynamically selects specialized storage based on content:

| Type | Strategy Examples | Purpose |
|------|------------------|---------|
| `W_ListObject` | `IntegerListStrategy`, `FloatListStrategy`, `RangeListStrategy` | Store primitives unboxed |
| `W_DictMultiObject` | `IntDictStrategy`, `BytesDictStrategy`, `ModuleDictStrategy` | Optimize key/value access |
| `W_SetObject` | `IntegerSetStrategy`, `IdentitySetStrategy` | Specialized set operations |

Sources: [pypy/objspace/std/objspace.py:38-100](), [pypy/interpreter/baseobjspace.py:36-100](), [pypy/objspace/std/listobject.py:1-100](), [pypy/objspace/std/dictmultiobject.py:1-50]()

### Bytecode Execution Model

Python bytecode execution occurs in the `PyFrame` class through the `dispatch()` method:

```mermaid
graph LR
    subgraph "Execution Context"
        EC["ExecutionContext<br/>executioncontext.py"]
        ActionFlag["ActionFlag<br/>signal handling"]
    end
    
    subgraph "Frame Execution"
        PyFrame["PyFrame<br/>pyframe.py"]
        PyCode["PyCode<br/>co_code bytecode"]
        Registers["valuestack<br/>blockstack<br/>locals_cells_stack_w"]
    end
    
    subgraph "Bytecode Dispatch"
        DispatchLoop["dispatch()<br/>handle_bytecode()"]
        Opcodes["LOAD_FAST<br/>STORE_FAST<br/>CALL_FUNCTION<br/>BINARY_ADD"]
    end
    
    subgraph "Object Space Operations"
        ObjSpaceOps["space.add()<br/>space.call()<br/>space.getattr()"]
    end
    
    EC --> PyFrame
    PyFrame --> PyCode
    PyFrame --> Registers
    PyFrame --> DispatchLoop
    DispatchLoop --> Opcodes
    Opcodes --> ObjSpaceOps
    ActionFlag -.->|periodic checks| DispatchLoop
```

**Key Classes and Methods:**

- `PyFrame.dispatch()` [pypy/interpreter/pyframe.py:56-100]() - Main bytecode interpretation loop
- `PyFrame.handle_bytecode()` - Processes individual opcodes
- `ExecutionContext` [pypy/interpreter/baseobjspace.py:16-18]() - Thread-local execution state
- Opcode implementations in [pypy/interpreter/pyopcode.py:1-100]()

Sources: [pypy/interpreter/pyframe.py:1-100](), [pypy/interpreter/pyopcode.py:1-100](), [pypy/interpreter/baseobjspace.py:436-463]()

## JIT Compilation System

### Meta-Tracing Architecture

PyPy uses **meta-tracing**: it traces the *interpreter* executing Python bytecode, not the Python code directly. This allows automatic optimization for any language implemented in RPython.

```mermaid
graph TB
    subgraph "Interpretation Phase"
        Interp["PyFrame.dispatch()<br/>Executing bytecode"]
        JitDriver["JitDriver.jit_merge_point()<br/>in bytecode loop"]
        Counters["Loop/call counters<br/>threshold tracking"]
    end
    
    subgraph "Tracing Phase"
        MetaInterp["MIFrame<br/>pyjitpl.py:65"]
        Recording["Record interpreter ops<br/>as ResOperations"]
        TraceOps["ResOperation sequence<br/>INT_ADD, GETFIELD_GC<br/>GUARD_TRUE"]
    end
    
    subgraph "Optimization Pipeline"
        OptIntBounds["OptIntBounds<br/>integer range analysis"]
        OptRewrite["OptRewrite<br/>constant folding"]
        OptVirtualize["OptVirtualize<br/>allocation elimination"]
        OptHeap["OptHeap<br/>memory access caching"]
        OptUnroll["OptUnroll<br/>loop specialization"]
    end
    
    subgraph "Code Generation"
        RegAlloc["RegAlloc<br/>X86RegisterManager"]
        Assembler["Assembler386.assemble_loop()<br/>Machine code emission"]
        NativeCode["Native x86/ARM code"]
    end
    
    Interp --> JitDriver
    JitDriver --> Counters
    Counters -->|threshold reached| MetaInterp
    MetaInterp --> Recording
    Recording --> TraceOps
    
    TraceOps --> OptIntBounds
    OptIntBounds --> OptRewrite
    OptRewrite --> OptVirtualize
    OptVirtualize --> OptHeap
    OptHeap --> OptUnroll
    
    OptUnroll --> RegAlloc
    RegAlloc --> Assembler
    Assembler --> NativeCode
    
    NativeCode -->|execute until guard fails| Interp
```

**JIT Compilation Flow:**

1. **Hot Loop Detection**: `JitDriver.jit_merge_point()` called at loop headers; counters track execution frequency
2. **Trace Recording**: `MIFrame` records interpreter-level operations in `ResOperation` format
3. **Optimization**: Multi-pass pipeline applies transformations (see table below)
4. **Code Generation**: `Assembler386` generates native machine code with `RegAlloc` for register allocation

**Optimization Passes:**

| Pass | Implementation | Purpose |
|------|---------------|---------|
| `OptIntBounds` | Integer range propagation | Eliminate redundant overflow checks |
| `OptRewrite` | Constant folding, strength reduction | Simplify arithmetic operations |
| `OptVirtualize` | Allocation removal | Eliminate temporary object allocations |
| `OptHeap` | Memory access caching | Cache `GETFIELD_GC`/`SETFIELD_GC` |
| `OptUnroll` | Loop peeling, preamble creation | Specialize for specific input types |

Sources: [rpython/jit/metainterp/pyjitpl.py:65-100](), [rpython/jit/metainterp/compile.py:1-100](), [rpython/jit/backend/x86/assembler.py:47-100](), [rpython/jit/backend/x86/regalloc.py:169-200]()

### Trace Representation: ResOperation

Traces are sequences of `ResOperation` objects representing low-level operations:

```mermaid
graph TB
    subgraph "ResOperation Hierarchy"
        AbstractResOp["AbstractResOp<br/>resoperation.py"]
        IntOp["IntOp<br/>integer operations"]
        RefOp["RefOp<br/>reference operations"]
        FloatOp["FloatOp<br/>float operations"]
        GuardOp["GuardOp<br/>speculative guards"]
    end
    
    subgraph "Operation Types"
        Arithmetic["INT_ADD, INT_MUL<br/>FLOAT_ADD"]
        Memory["GETFIELD_GC, SETFIELD_GC<br/>GETARRAYITEM_GC"]
        Guards["GUARD_TRUE, GUARD_FALSE<br/>GUARD_CLASS, GUARD_VALUE"]
        Calls["CALL_R, CALL_I<br/>CALL_PURE_*"]
    end
    
    subgraph "Optimization Info"
        Forwarding["_forwarded field<br/>points to optimized value"]
        VirtualInfo["VirtualInfo<br/>OptVirtualize state"]
        IntBoundInfo["IntBound<br/>range information"]
    end
    
    AbstractResOp --> IntOp
    AbstractResOp --> RefOp
    AbstractResOp --> FloatOp
    AbstractResOp --> GuardOp
    
    IntOp --> Arithmetic
    RefOp --> Memory
    GuardOp --> Guards
    IntOp --> Calls
    
    IntOp -.->|optimization| Forwarding
    IntOp -.->|attached| VirtualInfo
    IntOp -.->|attached| IntBoundInfo
```

**Key ResOperation Properties:**

- `opnum`: Operation type (e.g., `rop.INT_ADD`, `rop.GUARD_TRUE`)
- `args`: List of input operands (boxes or constants)
- `descr`: Optional descriptor (for calls, field access, etc.)
- `_forwarded`: Points to optimized replacement during optimization

Sources: [rpython/jit/metainterp/resoperation.py:1-150](), [rpython/jit/metainterp/history.py:1-100]()

### Backend Architecture: x86 Assembler

The x86 backend generates native code through the `Assembler386` class:

```mermaid
graph TB
    subgraph "Assembler386 Class"
        AssembleLoop["assemble_loop()<br/>assembler.py:501"]
        AssembleBridge["assemble_bridge()<br/>assembler.py:623"]
        CodeGen["Machine code emission<br/>via MachineCodeBlockWrapper"]
    end
    
    subgraph "Register Allocation"
        RegAlloc["RegAlloc<br/>regalloc.py:169"]
        GPRManager["X86RegisterManager<br/>eax, ecx, edx, ebx, etc."]
        XMMManager["X86XMMRegisterManager<br/>xmm0-xmm7"]
        FrameManager["X86FrameManager<br/>stack frame management"]
    end
    
    subgraph "Location Types"
        RegLoc["RegLoc<br/>CPU registers"]
        FrameLoc["FrameLoc<br/>stack locations"]
        ImmLoc["ImmedLoc<br/>immediate values"]
        ConstLoc["ConstFloatLoc<br/>constant pool"]
    end
    
    subgraph "Slowpaths"
        Malloc["_build_malloc_slowpath()<br/>allocation fallback"]
        WriteBarrier["_build_wb_slowpath()<br/>GC write barrier"]
        StackCheck["_build_stack_check_slowpath()<br/>stack overflow check"]
    end
    
    AssembleLoop --> RegAlloc
    AssembleBridge --> RegAlloc
    RegAlloc --> GPRManager
    RegAlloc --> XMMManager
    RegAlloc --> FrameManager
    
    GPRManager --> RegLoc
    FrameManager --> FrameLoc
    RegAlloc --> ImmLoc
    XMMManager --> ConstLoc
    
    CodeGen --> Malloc
    CodeGen --> WriteBarrier
    CodeGen --> StackCheck
```

**Code Generation Components:**

| Component | File | Purpose |
|-----------|------|---------|
| `Assembler386` | [rpython/jit/backend/x86/assembler.py:47]() | Main x86 code generation |
| `RegAlloc` | [rpython/jit/backend/x86/regalloc.py:169]() | Register allocation and location management |
| `X86RegisterManager` | [rpython/jit/backend/x86/regalloc.py:45]() | GPR (general purpose register) allocation |
| `X86XMMRegisterManager` | [rpython/jit/backend/x86/regalloc.py:77]() | XMM (floating point) register allocation |

Sources: [rpython/jit/backend/x86/assembler.py:1-100](), [rpython/jit/backend/x86/regalloc.py:1-100]()

## Standard Library: MicroNumPy

MicroNumPy is PyPy's NumPy-compatible array implementation, notable for being the **highest importance subsystem** (importance: 1992) in the entire codebase.

### Array Type System

```mermaid
graph TB
    subgraph "W_NDimArray - Array Object"
        NDimArray["W_NDimArray<br/>ndarray.py"]
        Implementation["implementation field<br/>BaseConcreteArray subclass"]
        Dtype["dtype field<br/>W_Dtype"]
    end
    
    subgraph "Array Implementation Strategies"
        BaseImpl["BaseConcreteArray<br/>base class"]
        ConcreteArray["ConcreteArray<br/>owns storage"]
        SliceArray["SliceArray<br/>view with strides"]
        NonWritable["NonWritableArray<br/>read-only view"]
    end
    
    subgraph "Type System"
        W_Dtype["W_Dtype<br/>descriptor.py"]
        BaseType["BaseType<br/>types.py:137"]
        Primitive["Primitive mixin<br/>types.py:158"]
        Bool["Bool<br/>types.py:362"]
        Integer["Integer<br/>types.py:461"]
        Float["Float<br/>types.py:739"]
        Int8["Int8, Int16, Int32, Int64"]
        Float32["Float16, Float32, Float64"]
    end
    
    subgraph "Storage and Memory"
        RawStorage["raw_storage<br/>byte buffer"]
        Strides["strides, backstrides<br/>memory navigation"]
        Order["C/F contiguous flags"]
    end
    
    NDimArray --> Implementation
    NDimArray --> Dtype
    
    Implementation --> BaseImpl
    BaseImpl --> ConcreteArray
    BaseImpl --> SliceArray
    BaseImpl --> NonWritable
    
    Dtype --> BaseType
    BaseType --> Primitive
    Primitive --> Bool
    Primitive --> Integer
    Primitive --> Float
    Integer --> Int8
    Float --> Float32
    
    ConcreteArray --> RawStorage
    SliceArray --> Strides
    ConcreteArray --> Order
```

**Key Type System Classes:**

- `BaseType` [pypy/module/micronumpy/types.py:137-156]() - Abstract base for all dtype operations
- `Primitive` mixin [pypy/module/micronumpy/types.py:158-241]() - Provides `box()`, `unbox()`, `read()`, `store()` methods
- Concrete types: `Bool`, `Int8`, `Int32`, `Float64`, etc.

**Universal Functions (ufuncs):**

MicroNumPy implements ufuncs through JIT-optimized loops:

```mermaid
graph LR
    subgraph "W_Ufunc"
        UfuncBase["W_UfuncGeneric<br/>ufuncs.py"]
        Signature["signature parsing<br/>_parse_signature()"]
        TypeResolver["type_resolver()<br/>dtype promotion"]
    end
    
    subgraph "Execution Engine"
        CallDrivers["call1_driver<br/>call2_driver<br/>reduce_driver"]
        Loops["loop.call2()<br/>JIT-optimized iteration"]
        Iterators["ArrayIter<br/>stride-based access"]
    end
    
    subgraph "Operations"
        Unary["sin, cos, exp<br/>abs, sqrt"]
        Binary["add, multiply<br/>power, maximum"]
        Reduce["sum, prod<br/>any, all"]
    end
    
    UfuncBase --> Signature
    UfuncBase --> TypeResolver
    UfuncBase --> CallDrivers
    
    CallDrivers --> Loops
    Loops --> Iterators
    
    UfuncBase --> Unary
    UfuncBase --> Binary
    UfuncBase --> Reduce
```

**Loop Execution:**

The `loop.call2()` function [pypy/module/micronumpy/loop.py:17-42]() implements binary operations with iterator sharing optimization. Key optimizations:
- Detects when input/output arrays share strides
- Eliminates redundant iterator advancement
- Enables vectorization through predictable memory access patterns

Sources: [pypy/module/micronumpy/types.py:1-200](), [pypy/module/micronumpy/ufuncs.py:1-100](), [pypy/module/micronumpy/loop.py:1-100](), [pypy/module/micronumpy/ndarray.py:1-100]()

## CPython Compatibility: CPyExt

CPyExt (importance: 992) enables PyPy to load unmodified CPython C extensions by maintaining a bidirectional mapping between PyPy's `W_Root` objects and CPython's `PyObject*` pointers.

```mermaid
graph TB
    subgraph "C Extension Code"
        CFunc["C Extension Functions<br/>using CPython C API"]
        PyObjectPtr["PyObject* pointers"]
        PyTypeStruct["PyTypeObject structs"]
    end
    
    subgraph "CPyExt Bridge"
        ApiWrapper["@cpython_api decorator<br/>function wrapping"]
        MakeRef["make_ref()<br/>W_Root to PyObject*"]
        FromRef["from_ref()<br/>PyObject* to W_Root"]
    end
    
    subgraph "Reference Management"
        RawRefCount["rawrefcount module<br/>GC integration"]
        RefCounting["Py_INCREF/Py_DECREF<br/>manual refcounting"]
        Tracking["Track PyPy GC objects<br/>with refcount metadata"]
    end
    
    subgraph "Type System Sync"
        TypeMapping["PyTypeObject mapping<br/>to W_TypeObject"]
        SlotWrappers["Slot wrapper generation<br/>tp_as_number, etc."]
        DescrMapping["Method/property descriptors<br/>W_PyCFunctionObject"]
    end
    
    subgraph "PyPy Object Space"
        WRoot["W_Root objects"]
        WType["W_TypeObject"]
        ObjSpace["StdObjSpace operations"]
    end
    
    CFunc --> ApiWrapper
    PyObjectPtr --> MakeRef
    PyObjectPtr --> FromRef
    PyTypeStruct --> TypeMapping
    
    ApiWrapper --> WRoot
    MakeRef --> RefCounting
    FromRef --> RefCounting
    RefCounting --> RawRefCount
    RawRefCount --> Tracking
    
    TypeMapping --> SlotWrappers
    SlotWrappers --> WType
    ApiWrapper --> DescrMapping
    
    WRoot --> ObjSpace
    WType --> ObjSpace
```

**Key CPyExt Components:**

| Component | Purpose | Location |
|-----------|---------|----------|
| `@cpython_api` decorator | Wraps C API functions with automatic argument conversion | cpyext module |
| `make_ref()` / `from_ref()` | Bidirectional `W_Root` ↔ `PyObject*` conversion | cpyext/pyobject.py |
| `rawrefcount` | Integrates manual refcounting with PyPy's GC | rpython/rlib/rawrefcount.py |
| Type slot wrappers | Synchronizes `PyTypeObject` slots with `W_TypeObject` | cpyext/typeobject.py |

**Reference Counting Integration:**

CPyExt uses `rawrefcount` to maintain both:
1. PyPy's garbage collector (tracing GC)
2. CPython-style reference counts for `PyObject*` pointers

This dual management allows C extensions to work transparently while PyPy's GC handles actual memory management.

Sources: Based on diagram analysis and CPyExt architecture description

## RPython Framework

PyPy's interpreter and JIT are written in **RPython** (Restricted Python), a subset of Python designed for translation to efficient C code.

### Core RPython Libraries

```mermaid
graph TB
    subgraph "Arithmetic and Numbers"
        RArithmetic["rarithmetic<br/>r_uint, r_longlong<br/>overflow handling"]
        RBigInt["rbigint<br/>arbitrary precision integers<br/>importance: 512"]
        Longlong2Float["longlong2float<br/>int32/float packing"]
    end
    
    subgraph "String Handling"
        RUtf8["rutf8<br/>UTF-8 operations<br/>importance: 671"]
        RUnicode["runicode<br/>Unicode support"]
        RString["rstring<br/>StringBuilder, UnicodeBuilder"]
    end
    
    subgraph "Platform Abstraction"
        RPosix["rposix<br/>POSIX API wrappers<br/>importance: 622"]
        RFFI["rffi<br/>Foreign Function Interface"]
        LLExternal["llexternal<br/>declare C functions"]
    end
    
    subgraph "JIT Support"
        JitDecorators["@jit.elidable<br/>@jit.look_inside<br/>@jit.dont_look_inside"]
        JitDriver["JitDriver<br/>merge points, greens/reds"]
        JitHints["jit.promote()<br/>jit.hint()"]
    end
    
    subgraph "Memory Management"
        RGC["rgc<br/>GC interface"]
        LLMemory["llmemory<br/>GCREF, raw pointers"]
        RawStorage["rawstorage<br/>untyped byte buffers"]
    end
    
    RBigInt --> RArithmetic
    RUtf8 --> RString
    RUnicode --> RString
    
    RPosix --> RFFI
    RFFI --> LLExternal
    
    JitDriver --> JitDecorators
    JitDriver --> JitHints
    
    RGC --> LLMemory
    LLMemory --> RawStorage
```

**RPython Library Categories:**

| Category | Key Modules | Purpose |
|----------|-------------|---------|
| Numeric | `rarithmetic`, `rbigint`, `longlong2float` | Integer arithmetic, overflow handling, bigints |
| String | `rutf8`, `runicode`, `rstring` | UTF-8/Unicode text processing |
| Platform | `rposix`, `rffi`, `llexternal` | OS abstraction, C interop |
| JIT | `jit` decorators, `JitDriver` | JIT control and hints |
| Memory | `rgc`, `llmemory`, `rawstorage` | GC interface, raw memory access |

**FFI (Foreign Function Interface):**

RPython code calls C functions via `rffi.llexternal()`:

```python
# Example pattern from rposix
open_func = rffi.llexternal('open', [rffi.CCHARP, rffi.INT, rffi.MODE_T], rffi.INT)
```

This declares a C function signature that RPython can call, with automatic errno handling and platform-specific behavior.

Sources: [rpython/rlib/rarithmetic.py](), [rpython/rlib/rbigint.py](), [rpython/rlib/rutf8.py](), [rpython/rlib/rposix.py](), [rpython/rlib/rffi.py]()

### Translation Toolchain

The RPython translation toolchain converts RPython code to C:

```mermaid
graph LR
    subgraph "Source"
        RPythonCode["RPython Source<br/>pypy/interpreter/<br/>rpython/jit/"]
    end
    
    subgraph "Translation Phases"
        Annotator["Annotator<br/>type inference"]
        RTyper["RTyper<br/>lowering to LL types"]
        Optimizations["Backend optimizations<br/>malloc removal, inlining"]
        CCodeGen["C code generation"]
    end
    
    subgraph "Output"
        CCode["Generated C code"]
        Executable["pypy executable<br/>with JIT"]
    end
    
    RPythonCode --> Annotator
    Annotator --> RTyper
    RTyper --> Optimizations
    Optimizations --> CCodeGen
    CCodeGen --> CCode
    CCode --> Executable
```

The translation process:
1. **Annotation**: Infer types for all RPython code
2. **RTyping**: Lower to low-level types (`lltype` system)
3. **Optimization**: Apply transformations (malloc removal, inlining)
4. **Code Generation**: Emit C code

This produces a standalone executable containing both the interpreter and JIT compiler.

Sources: Based on RPython translation architecture overview

## Summary

PyPy's architecture demonstrates several key design principles:

1. **Separation of Concerns**: Clear boundaries between interpreter, JIT, and runtime layers
2. **Strategy Pattern**: Pervasive use of strategies for dynamic optimization (lists, dicts, arrays)
3. **Meta-Tracing**: Language-agnostic JIT through tracing the interpreter itself
4. **Compatibility**: CPyExt bridge enables C extension reuse with minimal changes
5. **Performance Focus**: Specialized implementations (MicroNumPy, optimized containers) for hot code paths

The system achieves Python compatibility while providing JIT-compiled performance through sophisticated optimization techniques including allocation elimination, guard-based specialization, and vectorization.

---

