# Page: PyPy Overview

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

# Page: Interpreter Core

# Interpreter Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/config/pypyoption.py](pypy/config/pypyoption.py)
- [pypy/config/test/test_pypyoption.py](pypy/config/test/test_pypyoption.py)
- [pypy/interpreter/baseobjspace.py](pypy/interpreter/baseobjspace.py)
- [pypy/interpreter/error.py](pypy/interpreter/error.py)
- [pypy/interpreter/executioncontext.py](pypy/interpreter/executioncontext.py)
- [pypy/interpreter/function.py](pypy/interpreter/function.py)
- [pypy/interpreter/gateway.py](pypy/interpreter/gateway.py)
- [pypy/interpreter/generator.py](pypy/interpreter/generator.py)
- [pypy/interpreter/pycode.py](pypy/interpreter/pycode.py)
- [pypy/interpreter/pyframe.py](pypy/interpreter/pyframe.py)
- [pypy/interpreter/pyopcode.py](pypy/interpreter/pyopcode.py)
- [pypy/interpreter/pytraceback.py](pypy/interpreter/pytraceback.py)
- [pypy/interpreter/test/apptest_function.py](pypy/interpreter/test/apptest_function.py)
- [pypy/interpreter/test/apptest_generator.py](pypy/interpreter/test/apptest_generator.py)
- [pypy/interpreter/test/test_error.py](pypy/interpreter/test/test_error.py)
- [pypy/interpreter/test/test_executioncontext.py](pypy/interpreter/test/test_executioncontext.py)
- [pypy/interpreter/test/test_function.py](pypy/interpreter/test/test_function.py)
- [pypy/interpreter/test/test_gateway.py](pypy/interpreter/test/test_gateway.py)
- [pypy/interpreter/test/test_generator.py](pypy/interpreter/test/test_generator.py)
- [pypy/interpreter/test/test_interpreter.py](pypy/interpreter/test/test_interpreter.py)
- [pypy/interpreter/test/test_typedef.py](pypy/interpreter/test/test_typedef.py)
- [pypy/interpreter/typedef.py](pypy/interpreter/typedef.py)
- [pypy/objspace/descroperation.py](pypy/objspace/descroperation.py)
- [pypy/objspace/std/benchmark/bench_dict.py](pypy/objspace/std/benchmark/bench_dict.py)
- [pypy/objspace/std/identitydict.py](pypy/objspace/std/identitydict.py)
- [pypy/objspace/std/listobject.py](pypy/objspace/std/listobject.py)
- [pypy/objspace/std/objectobject.py](pypy/objspace/std/objectobject.py)
- [pypy/objspace/std/objspace.py](pypy/objspace/std/objspace.py)
- [pypy/objspace/std/test/apptest_userobject.py](pypy/objspace/std/test/apptest_userobject.py)
- [pypy/objspace/std/test/test_identitydict.py](pypy/objspace/std/test/test_identitydict.py)
- [pypy/objspace/std/test/test_identityset.py](pypy/objspace/std/test/test_identityset.py)
- [pypy/objspace/std/test/test_listobject.py](pypy/objspace/std/test/test_listobject.py)
- [pypy/objspace/std/test/test_liststrategies.py](pypy/objspace/std/test/test_liststrategies.py)
- [pypy/objspace/std/test/test_obj.py](pypy/objspace/std/test/test_obj.py)
- [pypy/objspace/std/test/test_typeobject.py](pypy/objspace/std/test/test_typeobject.py)
- [pypy/objspace/std/test/test_userobject.py](pypy/objspace/std/test/test_userobject.py)
- [pypy/objspace/std/test/test_versionedtype.py](pypy/objspace/std/test/test_versionedtype.py)
- [pypy/objspace/std/transparent.py](pypy/objspace/std/transparent.py)
- [pypy/objspace/std/typeobject.py](pypy/objspace/std/typeobject.py)
- [pypy/objspace/std/util.py](pypy/objspace/std/util.py)
- [pypy/objspace/test/apptest_descriptor.py](pypy/objspace/test/apptest_descriptor.py)
- [pypy/objspace/test/test_descroperation.py](pypy/objspace/test/test_descroperation.py)

</details>



## Purpose and Scope

The Interpreter Core is the central component of PyPy's Python implementation, responsible for managing Python's object model, type system, and bytecode execution. This page provides an overview of the core architecture and its primary components. For detailed information about specific subsystems:

- Object space and type system details: see [Object Space and Type System](#2.1)
- Bytecode execution and frame management: see [Execution Model](#2.2)  
- Built-in type implementations with storage optimization: see [Built-in Type Implementations](#2.3)

The interpreter core sits between application-level Python code and the underlying RPython implementation, providing the semantic foundation for Python execution.

## Core Architecture Components

```mermaid
graph TB
    subgraph "Application Level"
        AppCode["Python Source Code"]
    end
    
    subgraph "Interpreter Core"
        ObjSpace["ObjSpace<br/>baseobjspace.py<br/>Object factory & operations"]
        W_Root["W_Root<br/>baseobjspace.py<br/>Base class for wrapped objects"]
        TypeSystem["Type System<br/>W_TypeObject (typeobject.py)<br/>TypeDef (typedef.py)"]
        PyCode["PyCode<br/>pycode.py<br/>Code object representation"]
        PyFrame["PyFrame<br/>pyframe.py<br/>Execution frame"]
        ExecContext["ExecutionContext<br/>executioncontext.py<br/>Thread state management"]
        Gateway["Gateway<br/>gateway.py<br/>App-level ↔ Interp-level bridge"]
    end
    
    subgraph "RPython Layer"
        RPython["RPython Implementation"]
    end
    
    AppCode --> Gateway
    Gateway --> ObjSpace
    ObjSpace --> W_Root
    ObjSpace --> TypeSystem
    ObjSpace --> PyCode
    PyCode --> PyFrame
    PyFrame --> ExecContext
    TypeSystem --> W_Root
    ExecContext --> ObjSpace
    PyFrame --> ObjSpace
    ObjSpace --> RPython
```

**Sources:** [pypy/interpreter/baseobjspace.py](), [pypy/objspace/std/objspace.py](), [pypy/objspace/std/typeobject.py](), [pypy/interpreter/pyframe.py](), [pypy/interpreter/pycode.py](), [pypy/interpreter/executioncontext.py](), [pypy/interpreter/gateway.py]()

The core architecture consists of several interrelated components that work together to implement Python semantics. The `ObjSpace` serves as the central factory and operations dispatcher, while `W_Root` defines the base interface for all Python objects at the interpreter level.

## Object Space (ObjSpace)

The `ObjSpace` is PyPy's abstraction layer that defines all operations that can be performed on Python objects. It serves as both a factory for creating wrapped objects and a dispatcher for operations.

**Key Classes:**
- `ObjSpace` [pypy/interpreter/baseobjspace.py:436-1048]()
- `StdObjSpace` [pypy/objspace/std/objspace.py:38-730]()

**Primary Responsibilities:**

| Responsibility | Examples | Methods |
|---------------|----------|---------|
| Object creation | Creating integers, strings, lists | `newint()`, `newtext()`, `newlist()` |
| Type operations | Getting object types, type checking | `type()`, `isinstance_w()`, `issubtype()` |
| Attribute access | Getting/setting attributes | `getattr()`, `setattr()`, `delattr()` |
| Operations | Arithmetic, comparison, iteration | `add()`, `eq()`, `iter()`, `next()` |
| Special support | Unwrapping, exception handling | `unwrap()`, `exception_match()` |

The `ObjSpace` maintains critical state including:
- `builtin_modules`: Dictionary of built-in module objects [pypy/interpreter/baseobjspace.py:455]()
- `interned_strings`: Cache for string interning [pypy/interpreter/baseobjspace.py:458]()
- `actionflag`: Signal mechanism for async events [pypy/interpreter/baseobjspace.py:459]()
- `threadlocals`: Thread-local storage [pypy/interpreter/baseobjspace.py:446]()

For detailed coverage of object space operations and the type system, see [Object Space and Type System](#2.1).

**Sources:** [pypy/interpreter/baseobjspace.py:436-1048](), [pypy/objspace/std/objspace.py:38-730]()

## Object Model: W_Root Hierarchy

All Python objects at the interpreter level inherit from `W_Root`, which defines the standard interface that all wrapped objects must support.

```mermaid
graph TB
    W_Root["W_Root<br/>baseobjspace.py:36-390<br/>Base class for all wrapped objects"]
    
    W_IntObject["W_IntObject<br/>Integer wrapper"]
    W_FloatObject["W_FloatObject<br/>Float wrapper"]
    W_UnicodeObject["W_UnicodeObject<br/>Unicode string wrapper"]
    W_BytesObject["W_BytesObject<br/>Bytes wrapper"]
    W_ListObject["W_ListObject<br/>List wrapper"]
    W_DictMultiObject["W_DictMultiObject<br/>Dict wrapper"]
    W_TypeObject["W_TypeObject<br/>Type wrapper"]
    
    W_Root --> W_IntObject
    W_Root --> W_FloatObject
    W_Root --> W_UnicodeObject
    W_Root --> W_BytesObject
    W_Root --> W_ListObject
    W_Root --> W_DictMultiObject
    W_Root --> W_TypeObject
```

**Core W_Root Methods:**

| Method Category | Key Methods | Purpose |
|----------------|-------------|---------|
| Type & Class | `getclass()`, `setclass()` | Type introspection and modification |
| Dictionary | `getdict()`, `setdict()`, `getdictvalue()` | Instance dictionary access |
| Unwrapping | `int_w()`, `float_w()`, `str_w()`, `utf8_w()` | Convert to interpreter-level types |
| Slots | `getslotvalue()`, `setslotvalue()` | Access to type-defined slots |
| Weakrefs | `getweakref()`, `setweakref()` | Weak reference support |
| Finalization | `_finalize_()`, `register_finalizer()` | Cleanup on object destruction |
| Buffer Protocol | `buffer_w()`, `readbuf_w()` | Buffer interface support |

The `W_Root` class is intentionally minimal, with most methods raising errors by default. Concrete subclasses override these methods to provide specific behavior [pypy/interpreter/baseobjspace.py:36-390]().

**Sources:** [pypy/interpreter/baseobjspace.py:36-390](), [pypy/objspace/std/objspace.py:38-125]()

## Type System

PyPy implements Python's type system using two parallel structures: `TypeDef` (static definition) and `W_TypeObject` (runtime representation).

```mermaid
graph LR
    subgraph "Static Layer"
        TypeDef["TypeDef<br/>typedef.py:15-112<br/>Static type definition"]
    end
    
    subgraph "Runtime Layer"
        W_TypeObject["W_TypeObject<br/>typeobject.py:137-1200<br/>Runtime type object"]
        VersionTag["VersionTag<br/>typeobject.py:68-69<br/>Invalidation tracking"]
        MethodCache["MethodCache<br/>typeobject.py:71-96<br/>Lookup optimization"]
    end
    
    TypeDef --> W_TypeObject
    W_TypeObject --> VersionTag
    W_TypeObject --> MethodCache
```

**TypeDef Structure** [pypy/interpreter/typedef.py:15-112]():
- Defines type name, base classes, and attributes
- Specifies `__dict__`, `__weakref__` support
- Holds app-level and interp-level method definitions
- Uses `interp2app` and `GetSetProperty` for descriptors

**W_TypeObject Features** [pypy/objspace/std/typeobject.py:137-1200]():
- **Version Tags**: Track type mutations for JIT optimization [pypy/objspace/std/typeobject.py:140-142]()
- **Method Cache**: Fast method lookup using version tags [pypy/objspace/std/typeobject.py:459-509]()
- **MRO Computation**: C3 linearization for method resolution [pypy/objspace/std/typeobject.py:339-340]()
- **Layout Management**: Instance memory layout tracking [pypy/objspace/std/typeobject.py:103-130]()

See [Object Space and Type System](#2.1) for comprehensive type system documentation.

**Sources:** [pypy/interpreter/typedef.py:15-112](), [pypy/objspace/std/typeobject.py:137-1200]()

## Execution Engine

The execution engine is responsible for running Python bytecode through a stack-based virtual machine.

```mermaid
graph TB
    PyCode["PyCode<br/>pycode.py:56-450<br/>Code object<br/>co_code, co_consts, co_names"]
    PyFrame["PyFrame<br/>pyframe.py:46-580<br/>Execution frame<br/>locals_cells_stack_w, valuestackdepth"]
    Bytecode["Bytecode Dispatch<br/>pyopcode.py:146-600<br/>dispatch_bytecode()"]
    Operations["Operation Handlers<br/>pyopcode.py:600+<br/>LOAD_FAST, CALL_FUNCTION, etc"]
    
    PyCode -->|"createframe()"| PyFrame
    PyFrame -->|"execute_frame()"| Bytecode
    Bytecode -->|"handle opcode"| Operations
    Operations -->|"next instruction"| Bytecode
```

**PyCode** [pypy/interpreter/pycode.py:56-450]() represents a compiled code object with:
- `co_code`: Bytecode string
- `co_consts_w`: List of wrapped constants
- `co_names_w`: List of name references
- `co_varnames`, `co_cellvars`, `co_freevars`: Variable tracking
- `_signature`: Argument signature information

**PyFrame** [pypy/interpreter/pyframe.py:46-580]() maintains execution state:
- `locals_cells_stack_w`: Combined array of locals, cells, and value stack [pypy/interpreter/pyframe.py:106-108]()
- `valuestackdepth`: Current depth of value stack [pypy/interpreter/pyframe.py:78]()
- `lastblock`: Current exception/loop block [pypy/interpreter/pyframe.py:79]()
- `last_instr`: Program counter [pypy/interpreter/pyframe.py:69]()

**Bytecode Dispatch** [pypy/interpreter/pyopcode.py:146-600]():
The `dispatch_bytecode()` method implements a large switch-like structure that decodes and executes bytecode instructions. Each opcode has a corresponding handler method (e.g., `LOAD_FAST`, `BINARY_ADD`, `CALL_FUNCTION`).

See [Execution Model](#2.2) for detailed coverage of bytecode execution, frame management, and the value/block stack.

**Sources:** [pypy/interpreter/pycode.py:56-450](), [pypy/interpreter/pyframe.py:46-580](), [pypy/interpreter/pyopcode.py:50-600]()

## Gateway Layer

The gateway layer provides the bridge between application-level Python code (app-level) and interpreter-level RPython code (interp-level).

```mermaid
graph LR
    subgraph "App-Level Space"
        AppFunc["Python Function<br/>User code"]
        AppObj["Python Objects<br/>w_obj instances"]
    end
    
    subgraph "Gateway"
        interp2app["interp2app<br/>gateway.py<br/>Exposes interp function to app-level"]
        app2interp["app2interp<br/>gateway.py<br/>Embeds app function in interp-level"]
        BuiltinCode["BuiltinCode<br/>gateway.py:700+<br/>Wrapper for interp functions"]
        UnwrapSpec["unwrap_spec<br/>gateway.py:59-104<br/>Type conversion specification"]
    end
    
    subgraph "Interp-Level Space"
        InterpFunc["RPython Function<br/>Implementation"]
        W_Root_Objects["W_Root Objects<br/>Wrapped values"]
    end
    
    AppFunc -->|"call"| interp2app
    interp2app --> BuiltinCode
    BuiltinCode --> UnwrapSpec
    UnwrapSpec --> InterpFunc
    
    InterpFunc --> app2interp
    app2interp --> AppFunc
    
    AppObj <--> W_Root_Objects
```

**Key Gateway Components:**

**`interp2app`** [pypy/interpreter/gateway.py](): Decorator that exposes an interpreter-level function as an application-level callable. Uses `unwrap_spec` to specify argument types and automatic unwrapping.

```python
# Example from code:
@unwrap_spec(w_obj=W_Root, name='text')
def some_interp_function(space, w_obj, name):
    # Called from app-level, receives unwrapped 'name'
```

**`BuiltinCode`** [pypy/interpreter/gateway.py:700+](): Represents built-in functions that can be called with `Arguments` objects. Handles signature checking and argument unwrapping based on `unwrap_spec`.

**`unwrap_spec`**: Specifies how to convert wrapped app-level arguments to interp-level types:
- `ObjSpace`: Pass the space object
- `W_Root`: Pass wrapped object as-is
- `'text'`, `'bytes'`, `'int'`: Unwrap to string/bytes/int
- `Arguments`: Pass the full Arguments object
- `'args_w'`: Unwrap to list of wrapped arguments

**Sources:** [pypy/interpreter/gateway.py:1-600]()

## ExecutionContext

The `ExecutionContext` manages thread-local interpreter state, including the call stack, tracing, and profiling.

**Key Attributes** [pypy/interpreter/executioncontext.py:31-43]():

| Attribute | Type | Purpose |
|-----------|------|---------|
| `topframeref` | `vref` | Virtual reference to top frame |
| `w_tracefunc` | `W_Root` | Trace function (for debugging) |
| `profilefunc` | function | Profile function |
| `compiler` | `PythonAstCompiler` | Bytecode compiler instance |
| `w_async_exception_type` | `W_Root` | Pending async exception |

**Critical Methods:**

- `enter(frame)` [pypy/interpreter/executioncontext.py:72-76](): Push a frame onto the call stack
- `leave(frame, w_exitvalue, got_exception)` [pypy/interpreter/executioncontext.py:78-96](): Pop a frame and handle cleanup
- `bytecode_trace(frame)` [pypy/interpreter/executioncontext.py:145-152](): Called before each bytecode (for tracing/signals)
- `call_trace(frame)` / `return_trace(frame, w_retval)` [pypy/interpreter/executioncontext.py:132-142](): Function call tracing

The `ExecutionContext` is retrieved via `space.getexecutioncontext()` and is stored in thread-local storage [pypy/interpreter/baseobjspace.py:720-749]().

**Sources:** [pypy/interpreter/executioncontext.py:17-260](), [pypy/interpreter/baseobjspace.py:720-749]()

## Error Handling

PyPy uses `OperationError` to represent exceptions that should be propagated to the application level.

```mermaid
graph TB
    InterpCode["Interpreter Code<br/>RPython functions"]
    OperationError["OperationError<br/>error.py:20-200<br/>w_type, _w_value, _application_traceback"]
    AppLevel["Application Level<br/>Python exception"]
    
    InterpCode -->|"raise OperationError"| OperationError
    OperationError -->|"propagated to"| AppLevel
```

**OperationError Structure** [pypy/interpreter/error.py:20-200]():
- `w_type`: Wrapped exception type
- `_w_value`: Wrapped exception value
- `_application_traceback`: Chain of `PyTraceback` objects

**Common Patterns:**
- `oefmt(space.w_TypeError, "message %s", arg)`: Format and raise exception [pypy/interpreter/error.py:265-350]()
- `operr.match(space, space.w_KeyError)`: Check exception type [pypy/interpreter/error.py:51-53]()
- `operr.normalize_exception(space)`: Ensure exception is properly normalized [pypy/interpreter/error.py:415-450]()

**Sources:** [pypy/interpreter/error.py:20-500]()

## Interaction Flow: Code Execution

```mermaid
sequenceDiagram
    participant User as "Python Code"
    participant Compiler as "PythonAstCompiler"
    participant PyCode as "PyCode"
    participant ObjSpace as "ObjSpace"
    participant PyFrame as "PyFrame"
    participant ExecContext as "ExecutionContext"
    
    User->>Compiler: "def func(): return 42"
    Compiler->>PyCode: create PyCode object
    User->>ObjSpace: "func()"
    ObjSpace->>PyFrame: createframe(code, globals)
    PyFrame->>ExecContext: enter(frame)
    ExecContext->>PyFrame: execute_frame()
    loop Bytecode Execution
        PyFrame->>PyFrame: dispatch_bytecode()
        PyFrame->>ExecContext: bytecode_trace()
        PyFrame->>PyFrame: handle opcode
    end
    PyFrame->>ExecContext: leave(frame, result)
    PyFrame-->>ObjSpace: w_result
    ObjSpace-->>User: 42
```

**Sources:** [pypy/interpreter/pycode.py](), [pypy/interpreter/pyframe.py](), [pypy/interpreter/executioncontext.py](), [pypy/interpreter/baseobjspace.py]()

---

The Interpreter Core forms the foundation of PyPy's Python implementation, coordinating object management, type operations, and bytecode execution. The modular design with clear separation between the object space, type system, and execution engine enables both flexibility and optimization opportunities for the JIT compiler.

---

# Page: Object Space and Type System

# Object Space

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/config/pypyoption.py](pypy/config/pypyoption.py)
- [pypy/config/test/test_pypyoption.py](pypy/config/test/test_pypyoption.py)
- [pypy/interpreter/baseobjspace.py](pypy/interpreter/baseobjspace.py)
- [pypy/interpreter/error.py](pypy/interpreter/error.py)
- [pypy/interpreter/executioncontext.py](pypy/interpreter/executioncontext.py)
- [pypy/interpreter/function.py](pypy/interpreter/function.py)
- [pypy/interpreter/gateway.py](pypy/interpreter/gateway.py)
- [pypy/interpreter/generator.py](pypy/interpreter/generator.py)
- [pypy/interpreter/pycode.py](pypy/interpreter/pycode.py)
- [pypy/interpreter/pyframe.py](pypy/interpreter/pyframe.py)
- [pypy/interpreter/pyopcode.py](pypy/interpreter/pyopcode.py)
- [pypy/interpreter/pytraceback.py](pypy/interpreter/pytraceback.py)
- [pypy/interpreter/test/apptest_function.py](pypy/interpreter/test/apptest_function.py)
- [pypy/interpreter/test/apptest_generator.py](pypy/interpreter/test/apptest_generator.py)
- [pypy/interpreter/test/test_error.py](pypy/interpreter/test/test_error.py)
- [pypy/interpreter/test/test_executioncontext.py](pypy/interpreter/test/test_executioncontext.py)
- [pypy/interpreter/test/test_function.py](pypy/interpreter/test/test_function.py)
- [pypy/interpreter/test/test_gateway.py](pypy/interpreter/test/test_gateway.py)
- [pypy/interpreter/test/test_generator.py](pypy/interpreter/test/test_generator.py)
- [pypy/interpreter/test/test_interpreter.py](pypy/interpreter/test/test_interpreter.py)
- [pypy/interpreter/test/test_typedef.py](pypy/interpreter/test/test_typedef.py)
- [pypy/interpreter/typedef.py](pypy/interpreter/typedef.py)
- [pypy/objspace/descroperation.py](pypy/objspace/descroperation.py)
- [pypy/objspace/std/benchmark/bench_dict.py](pypy/objspace/std/benchmark/bench_dict.py)
- [pypy/objspace/std/identitydict.py](pypy/objspace/std/identitydict.py)
- [pypy/objspace/std/listobject.py](pypy/objspace/std/listobject.py)
- [pypy/objspace/std/objectobject.py](pypy/objspace/std/objectobject.py)
- [pypy/objspace/std/objspace.py](pypy/objspace/std/objspace.py)
- [pypy/objspace/std/test/apptest_userobject.py](pypy/objspace/std/test/apptest_userobject.py)
- [pypy/objspace/std/test/test_identitydict.py](pypy/objspace/std/test/test_identitydict.py)
- [pypy/objspace/std/test/test_identityset.py](pypy/objspace/std/test/test_identityset.py)
- [pypy/objspace/std/test/test_listobject.py](pypy/objspace/std/test/test_listobject.py)
- [pypy/objspace/std/test/test_liststrategies.py](pypy/objspace/std/test/test_liststrategies.py)
- [pypy/objspace/std/test/test_obj.py](pypy/objspace/std/test/test_obj.py)
- [pypy/objspace/std/test/test_typeobject.py](pypy/objspace/std/test/test_typeobject.py)
- [pypy/objspace/std/test/test_userobject.py](pypy/objspace/std/test/test_userobject.py)
- [pypy/objspace/std/test/test_versionedtype.py](pypy/objspace/std/test/test_versionedtype.py)
- [pypy/objspace/std/transparent.py](pypy/objspace/std/transparent.py)
- [pypy/objspace/std/typeobject.py](pypy/objspace/std/typeobject.py)
- [pypy/objspace/std/util.py](pypy/objspace/std/util.py)
- [pypy/objspace/test/apptest_descriptor.py](pypy/objspace/test/apptest_descriptor.py)
- [pypy/objspace/test/test_descroperation.py](pypy/objspace/test/test_descroperation.py)

</details>



The Object Space is a core component of PyPy's architecture that provides an abstraction layer for all Python objects and operations on them. It serves as an intermediary between the interpreter and the actual implementation of Python objects, managing their creation, manipulation, and interactions according to Python's semantics.

For information about the implementation of specific built-in types, see [Standard Library Implementation](#4).

## Overview and Purpose

The Object Space is responsible for:

1. Creating and managing Python objects
2. Implementing operations between objects (addition, subtraction, etc.)
3. Handling attribute access and method lookup
4. Managing type relationships and inheritance
5. Optimizing object storage and operations through specialized strategies

It acts as a facade for the interpreter, providing a uniform API for manipulating Python objects regardless of their underlying implementation details.

```mermaid
flowchart TD
    subgraph "PyPy Interpreter"
        Frame["PyFrame"]
        EC["ExecutionContext"]
    end
    
    subgraph "Object Space"
        ObjSpace["ObjSpace/StdObjSpace"]
        W_Root["W_Root Objects"]
        TypeSystem["Type System (W_TypeObject)"]
        Strategies["Optimization Strategies"]
    end
    
    subgraph "Python Objects"
        INT["W_IntObject"]
        LIST["W_ListObject"]
        DICT["W_DictMultiObject"]
        STR["W_BytesObject/W_UnicodeObject"]
    end
    
    Frame -->|"calls"| ObjSpace
    EC -->|"uses"| ObjSpace
    ObjSpace -->|"creates/manages"| W_Root
    W_Root -->|"defined by"| TypeSystem
    W_Root -->|"optimized by"| Strategies
    W_Root --> INT
    W_Root --> LIST
    W_Root --> DICT
    W_Root --> STR
```

Sources:
- [pypy/interpreter/baseobjspace.py:36-242]()
- [pypy/objspace/std/objspace.py:38-46]()
- [pypy/interpreter/pyframe.py:46-67]()

## Core Architecture

### The W_Root Class

At the heart of PyPy's object model is the `W_Root` class - the base class for all wrapped Python objects in the system. It provides fundamental functionality that all Python objects must support:

```mermaid
classDiagram
    class W_Root {
        +getclass(space)
        +getdict(space)
        +setdict(space, w_dict)
        +getdictvalue(space, attr)
        +setdictvalue(space, attr, w_value)
        +deldictvalue(space, attr)
        +is_w(space, w_other)
        +immutable_unique_id(space)
        +buffer_w(space, flags)
        +str_w(space)
        +int_w(space)
        +float_w(space)
    }
    
    class W_TypeObject {
        +name
        +mro_w
        +dict_w
        +layout
        +lookup(name)
        +getattribute_if_not_from_object()
    }
    
    class W_IntObject {
        +intval
        +int_w(space)
    }
    
    class W_ListObject {
        +strategy
        +lstorage
        +getitem(index)
        +setitem(index, w_item)
        +length()
    }
    
    class W_DictMultiObject {
        +strategy
        +dstorage
        +getitem(w_key)
        +setitem(w_key, w_value)
        +length()
    }
    
    W_Root <|-- W_TypeObject
    W_Root <|-- W_IntObject
    W_Root <|-- W_ListObject
    W_Root <|-- W_DictMultiObject
```

Sources:
- [pypy/interpreter/baseobjspace.py:36-242]()
- [pypy/objspace/std/typeobject.py:137-282]()
- [pypy/objspace/std/listobject.py:229-488]()
- [pypy/objspace/std/dictmultiobject.py:45-145]()

### The ObjSpace Class

The `ObjSpace` class defines the interface for all object operations, with `StdObjSpace` providing the standard Python implementation:

```mermaid
classDiagram
    class ObjSpace {
        +fromcache()
        +newint(intval)
        +newfloat(floatval)
        +newlist(list_w)
        +newdict()
        +newset()
        +newtuple(list_w)
        +newbytes(strval)
        +newunicode(unicode)
        +call_function(w_callable, args_w)
        +getattr(w_obj, w_name)
        +setattr(w_obj, w_name, w_value)
        +getitem(w_obj, w_key)
        +setitem(w_obj, w_key, w_value)
        +len(w_obj)
        +isinstance(w_obj, w_type)
    }
    
    class StdObjSpace {
        +initialize()
        +gettypefor(cls)
        +gettypeobject(typedef)
        +get_builtin_types()
    }
    
    ObjSpace <|-- StdObjSpace
```

Sources:
- [pypy/interpreter/baseobjspace.py:434-786]()
- [pypy/objspace/std/objspace.py:38-305]()

## Object Model Implementation

### Type System

PyPy's type system is implemented through `W_TypeObject` and `TypeDef`:

- `W_TypeObject` - The runtime representation of Python types/classes
- `TypeDef` - Used to define types at the interpreter level

```mermaid
classDiagram
    class TypeDef {
        +name: str
        +bases: list
        +rawdict: dict
        +buffer: str
        +hasdict: bool
        +weakrefable: bool
        +heaptype: bool
        +add_entries(rawdict)
    }
    
    class W_TypeObject {
        +name: str
        +bases_w: list
        +dict_w: dict
        +mro_w: list
        +layout: Layout
        +lookup(name)
        +version_tag()
        +getattribute_if_not_from_object()
    }
    
    class Layout {
        +typedef: TypeDef
        +nslots: int
        +newslotnames: list
        +base_layout: Layout
    }
    
    TypeDef --> W_TypeObject : "defines"
    W_TypeObject --> Layout : "has"
```

Sources:
- [pypy/objspace/std/typeobject.py:137-282]()
- [pypy/interpreter/typedef.py:15-71]()

### Object Space Operations

The Object Space provides methods for all Python operations. When an operation is performed, the Object Space determines the implementation based on the object types involved:

```mermaid
sequenceDiagram
    participant Interpreter as "PyFrame (Interpreter)"
    participant Space as "StdObjSpace"
    participant Int1 as "W_IntObject(5)"
    participant Int2 as "W_IntObject(3)"
    participant Int3 as "W_IntObject(8)"
    
    Interpreter->>Space: space.add(w_int1, w_int2)
    Space->>Int1: descr_add(space, w_int2)
    Int1->>Int1: Calculate 5 + 3
    Int1-->>Space: W_IntObject(8)
    Space-->>Interpreter: w_int3
```

Sources:
- [pypy/objspace/std/objspace.py:790-895]()
- [pypy/interpreter/pyframe.py:146-169]()

## Optimization Strategies

A key feature of PyPy's Object Space is its use of specialized strategies for different collection types, which optimize storage and operations based on content.

### List Strategies

Lists in PyPy use different storage strategies depending on their content:

```mermaid
classDiagram
    class ListStrategy {
        +space: ObjSpace
        +erase(list_x): storage
        +unerase(storage): list_x
        +get_empty_storage(): storage
        +length(w_list): int
        +getitem(w_list, index): W_Root
        +setitem(w_list, index, w_value)
        +append(w_list, w_value)
    }
    
    class EmptyListStrategy {
    }
    
    class IntegerListStrategy {
        +_unboxed: bool
    }
    
    class FloatListStrategy {
    }
    
    class BytesListStrategy {
    }
    
    class AsciiListStrategy {
    }
    
    class ObjectListStrategy {
    }
    
    ListStrategy <|-- EmptyListStrategy
    ListStrategy <|-- IntegerListStrategy
    ListStrategy <|-- FloatListStrategy
    ListStrategy <|-- BytesListStrategy
    ListStrategy <|-- AsciiListStrategy
    ListStrategy <|-- ObjectListStrategy
    
    class W_ListObject {
        +strategy: ListStrategy
        +lstorage: storage
    }
    
    W_ListObject --> ListStrategy
```

Sources:
- [pypy/objspace/std/listobject.py:892-970]()
- [pypy/objspace/std/test/test_liststrategies.py:12-28]()

### Dict Strategies

Dictionaries similarly use different strategies based on key and value types:

```mermaid
flowchart TD
    W_Dict["W_DictMultiObject"]
    Empty["EmptyDictStrategy"]
    Bytes["BytesDictStrategy"]
    Unicode["UnicodeDictStrategy"]
    Object["ObjectDictStrategy"]
    
    W_Dict --> Empty : "empty dict"
    W_Dict --> Bytes : "string keys only"
    W_Dict --> Unicode : "unicode keys only"
    W_Dict --> Object : "mixed key types"
    
    Empty -.-> Bytes : "add string key"
    Empty -.-> Unicode : "add unicode key"
    Empty -.-> Object : "add other key type"
    
    Bytes -.-> Object : "add non-string key"
    Unicode -.-> Object : "add non-unicode key"
```

Sources:
- [pypy/objspace/std/dictmultiobject.py:437-488]()
- [pypy/objspace/std/test/test_dictmultiobject.py:10-35]()

### Set Strategies

Sets also use specialized strategies:

```mermaid
classDiagram
    class SetStrategy {
        +space: ObjSpace
        +erase(set_x): storage
        +unerase(storage): set_x
        +get_empty_storage(): storage
        +length(w_set): int
        +add(w_set, w_key)
        +remove(w_set, w_key): bool
    }
    
    class EmptySetStrategy {
    }
    
    class IntegerSetStrategy {
    }
    
    class BytesSetStrategy {
    }
    
    class UnicodeSetStrategy {
    }
    
    class ObjectSetStrategy {
    }
    
    SetStrategy <|-- EmptySetStrategy
    SetStrategy <|-- IntegerSetStrategy
    SetStrategy <|-- BytesSetStrategy
    SetStrategy <|-- UnicodeSetStrategy
    SetStrategy <|-- ObjectSetStrategy
    
    class W_BaseSetObject {
        +strategy: SetStrategy
        +sstorage: storage
    }
    
    W_BaseSetObject --> SetStrategy
```

Sources:
- [pypy/objspace/std/setobject.py:21-156]()
- [pypy/objspace/std/test/test_setobject.py:11-16]()

## Attribute Access and Method Lookup

The Object Space implements Python's attribute access protocol, including descriptor operations:

```mermaid
sequenceDiagram
    participant Frame as "PyFrame"
    participant Space as "StdObjSpace"
    participant Type as "W_TypeObject"
    participant Descr as "Descriptor"
    participant Obj as "W_Object"
    
    Frame->>Space: space.getattr(w_obj, "attr")
    Space->>Obj: getclass(space)
    Obj-->>Space: w_type
    Space->>Type: lookup("__getattribute__")
    Type-->>Space: w_getattribute
    
    alt Use __getattribute__
        Space->>Space: call_function(w_getattribute, w_obj, w_name)
        
        alt Descriptor found
            Space->>Type: lookup("attr")
            Type-->>Space: w_descr
            Space->>Descr: descr_get(space, w_obj, w_type)
            Descr-->>Space: w_result
        else Instance attribute
            Space->>Obj: getdictvalue(space, "attr")
            Obj-->>Space: w_result
        end
    end
    
    Space-->>Frame: w_result
```

Sources:
- [pypy/objspace/descroperation.py:71-143]()
- [pypy/objspace/std/typeobject.py:258-281]()

## MapDict - An Optimization for Instance Attributes

PyPy uses a specialized memory layout optimization called "mapdict" to efficiently store instance attributes:

```mermaid
classDiagram
    class AbstractAttribute {
        +space: ObjSpace
        +terminator: Terminator
        +read(obj, name, attrkind)
        +write(obj, name, attrkind, w_value)
        +find_map_attr(name, attrkind)
    }
    
    class PlainAttribute {
        +name: str
        +attrkind: int
        +back: AbstractAttribute
        +index: int
        +ever_mutated: bool
    }
    
    class Terminator {
        +space: ObjSpace
        +_read_terminator(obj, name, attrkind)
        +_write_terminator(obj, name, attrkind, w_value)
    }
    
    class DictTerminator {
    }
    
    class NoDictTerminator {
    }
    
    AbstractAttribute <|-- PlainAttribute
    AbstractAttribute <|-- Terminator
    Terminator <|-- DictTerminator
    Terminator <|-- NoDictTerminator
```

Sources:
- [pypy/objspace/std/mapdict.py:39-150]()
- [pypy/objspace/std/test/test_mapdict.py:16-26]()

## Integration with Interpreter

The Object Space is integrated with PyPy's interpreter components:

```mermaid
flowchart TD
    subgraph "Execution"
        Frame["PyFrame"]
        EC["ExecutionContext"]
        Code["PyCode"]
    end
    
    subgraph "Object Space"
        Space["StdObjSpace"]
        Types["Type System"]
        Objects["Python Objects"]
        Operations["Object Operations"]
    end
    
    Frame -->|"calls"| Space : "space.add(w_x, w_y)"
    EC -->|"manages"| Frame
    Code -->|"executed by"| Frame
    Space -->|"implements"| Types
    Space -->|"manages"| Objects
    Space -->|"provides"| Operations
```

Sources:
- [pypy/interpreter/pyframe.py:46-67]()
- [pypy/interpreter/executioncontext.py:17-32]()
- [pypy/interpreter/pycode.py:1-6]()

## Conclusion

The Object Space in PyPy provides a clean separation between the interpreter and the object implementation. This modular design allows PyPy to implement various optimizations like specialized storage strategies without complicating the interpreter logic.

The use of strategies for collections and optimizations like mapdict for instance attributes contributes significantly to PyPy's performance, especially for long-running programs where the JIT compiler can take advantage of these optimizations.

Sources:
- [pypy/objspace/std/objspace.py:38-46]()
- [pypy/config/pypyoption.py:121-229]()

---

# Page: Execution Model and Bytecode Dispatch

# Interpreter Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/interpreter/baseobjspace.py](pypy/interpreter/baseobjspace.py)
- [pypy/interpreter/error.py](pypy/interpreter/error.py)
- [pypy/interpreter/executioncontext.py](pypy/interpreter/executioncontext.py)
- [pypy/interpreter/function.py](pypy/interpreter/function.py)
- [pypy/interpreter/gateway.py](pypy/interpreter/gateway.py)
- [pypy/interpreter/pycode.py](pypy/interpreter/pycode.py)
- [pypy/interpreter/pyframe.py](pypy/interpreter/pyframe.py)
- [pypy/interpreter/pyopcode.py](pypy/interpreter/pyopcode.py)
- [pypy/interpreter/test/apptest_function.py](pypy/interpreter/test/apptest_function.py)
- [pypy/interpreter/test/test_error.py](pypy/interpreter/test/test_error.py)
- [pypy/interpreter/test/test_executioncontext.py](pypy/interpreter/test/test_executioncontext.py)
- [pypy/interpreter/test/test_function.py](pypy/interpreter/test/test_function.py)
- [pypy/interpreter/test/test_gateway.py](pypy/interpreter/test/test_gateway.py)
- [pypy/interpreter/test/test_interpreter.py](pypy/interpreter/test/test_interpreter.py)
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

</details>



This page details how PyPy implements its Python interpreter, focusing on the core execution mechanisms for bytecode and function calls. PyPy's interpreter is implemented primarily in RPython (a restricted subset of Python) that can be translated to efficient machine code. The interpreter follows a bytecode-based execution model similar to CPython, but with a flexible architecture designed for optimization through its JIT compiler (for details on the JIT, see [Just-In-Time Compiler](#3)).

## Interpreter Architecture

The PyPy interpreter is built around several key components that work together to execute Python code:

```mermaid
classDiagram
    class PyFrame {
        +pycode: PyCode
        +locals_cells_stack_w: list
        +valuestackdepth: int
        +lastblock: Block
        +execute_frame()
        +dispatch()
        +handle_bytecode()
        +dispatch_bytecode()
    }
    
    class PyCode {
        +co_code: str
        +co_consts: list
        +co_names: list
        +co_varnames: tuple
        +co_flags: int
    }
    
    class ObjSpace {
        +w_TypeError: W_Root
        +w_None: W_Root
        +call_function()
        +getitem()
        +setitem()
        +add()
    }
    
    class ExecutionContext {
        +space: ObjSpace
        +topframeref
        +enter(frame)
        +leave(frame)
        +call_trace()
    }
    
    class W_Root {
        +getclass()
        +is_w()
    }
    
    class Function {
        +code: PyCode
        +w_func_globals
        +closure
        +call_args()
    }
    
    PyFrame --> PyCode: references
    PyFrame --> ObjSpace: uses
    ExecutionContext --> PyFrame: manages
    ExecutionContext --> ObjSpace: references
    Function --> PyCode: references
    W_Root <-- ObjSpace: operates on
```

**Core Interpreter Components:**
- **PyFrame**: Represents an execution frame for Python code
- **PyCode**: Contains code objects with bytecode and related information
- **ObjSpace**: Provides operations on Python objects
- **ExecutionContext**: Manages the execution stack and state
- **W_Root**: Base class for all Python objects at interpreter level
- **Function**: Represents Python functions

Sources: [pypy/interpreter/pyframe.py:46-447]()/[pypy/interpreter/pycode.py:32-50]()/[pypy/interpreter/baseobjspace.py:36-72]()/[pypy/interpreter/executioncontext.py:17-39]()/[pypy/interpreter/function.py:28-53]()

## Bytecode Execution Flow

PyPy's interpreter executes Python code through a bytecode interpretation process. Here's how the execution flow works:

```mermaid
flowchart TB
    Start["Start Execution"] --> ExecuteFrame["PyFrame.execute_frame()"]
    ExecuteFrame --> EC_Enter["ExecutionContext.enter(frame)"]
    EC_Enter --> Dispatch["PyFrame.dispatch()"]
    
    subgraph "Bytecode Execution Loop"
        Dispatch --> HandleBytecode["handle_bytecode()"]
        HandleBytecode --> DispatchBytecode["dispatch_bytecode()"]
        DispatchBytecode --> OpcodeHandler["Opcode Handler (e.g., LOAD_CONST)"]
        OpcodeHandler --> MoveToNextInstr["Move to next instruction"]
        MoveToNextInstr --> HandleBytecode
    end
    
    Dispatch -- "Frame complete" --> EC_Leave["ExecutionContext.leave(frame)"]
    EC_Leave --> End["Return value"]
    
    DispatchBytecode -- "Error occurs" --> HandleError["handle_operation_error()"]
    HandleError --> Unroll["unrollstack()"]
    Unroll --> MoveToNextInstr
```

The execution process:

1. When `PyFrame.execute_frame()` is called, it enters the frame into the execution context.
2. It then calls `dispatch()` with the frame's code object to start bytecode execution.
3. `dispatch()` begins a loop that calls `handle_bytecode()` for each instruction.
4. `handle_bytecode()` uses `dispatch_bytecode()` to process the current instruction.
5. `dispatch_bytecode()` identifies the opcode, extracts any arguments, and calls the appropriate handler.
6. Each opcode handler manipulates the frame's value stack and variables as needed.
7. After executing all bytecodes or encountering a return, control returns from `dispatch()`.
8. The frame is removed from the execution context, and the result is returned.

Sources: [pypy/interpreter/pyframe.py:247-301]()/[pypy/interpreter/pyopcode.py:56-67]()/[pypy/interpreter/pyopcode.py:146-179]()

## Frame Structure

A PyPy frame (`PyFrame` class) is the core component that holds the execution state for a Python function. It contains:

```mermaid
classDiagram
    class PyFrame {
        +space: ObjSpace
        +pycode: PyCode
        +locals_cells_stack_w: list
        +valuestackdepth: int
        +lastblock: Block
        +f_backref
        
        +execute_frame(w_inputvalue, operr)
        +pushvalue(w_object)
        +popvalue()
        +peekvalue(index_from_top)
        +append_block(block)
        +pop_block()
    }
    
    class Block {
        +previous: Block
        +handle(frame, unroller)
    }
    
    PyFrame --> Block: lastblock
    PyFrame --> PyFrame: f_backref
```

The frame contains:

1. **Value stack**: Held within the `locals_cells_stack_w` list, starting at an offset after locals and cells
2. **Local variables**: Also in `locals_cells_stack_w`, at the beginning of the list
3. **Block stack**: A linked list of block objects starting with `lastblock`
4. **Frame backlink**: Points to the calling frame via `f_backref`

This unified storage approach for locals and the value stack is an optimization to reduce memory allocations.

Sources: [pypy/interpreter/pyframe.py:46-112]()/[pypy/interpreter/pyframe.py:169-198]()

## Bytecode Interpretation

PyPy's bytecode interpretation happens in the `dispatch_bytecode` method, which processes each bytecode instruction:

```python
# Simplified version of the bytecode dispatch process
def dispatch_bytecode(self, co_code, next_instr, ec):
    # Get current instruction
    opcode = ord(co_code[next_instr])
    next_instr += 1
    
    # Process arguments if needed
    if opcode >= HAVE_ARGUMENT:
        lo = ord(co_code[next_instr])
        hi = ord(co_code[next_instr+1])
        next_instr += 2
        oparg = (hi * 256) | lo
    else:
        oparg = 0
        
    # Handle the specific opcode
    if opcode == opcodedesc.LOAD_CONST.index:
        self.LOAD_CONST(oparg, next_instr)
    elif opcode == opcodedesc.CALL_FUNCTION.index:
        self.CALL_FUNCTION(oparg, next_instr)
    # ... and so on for each opcode
```

Each opcode has a dedicated handler method that manipulates the frame's state:

| Opcode Category | Examples | Handler Action |
|-----------------|----------|----------------|
| Stack Operations | `LOAD_CONST`, `LOAD_FAST` | Pushes values onto the value stack |
| Arithmetic | `BINARY_ADD`, `BINARY_SUBTRACT` | Pops operands, performs operation, pushes result |
| Control Flow | `JUMP_ABSOLUTE`, `POP_JUMP_IF_FALSE` | Changes the next instruction pointer |
| Function Calls | `CALL_FUNCTION`, `CALL_METHOD` | Pops function and arguments, creates new frame |
| Block Management | `SETUP_LOOP`, `POP_BLOCK` | Manages try/except/finally blocks |

Sources: [pypy/interpreter/pyopcode.py:146-179]()/[pypy/interpreter/pyopcode.py:226-417]()

## Function Call Mechanism

Function calls in PyPy go through several layers:

```mermaid
flowchart TB
    CALL_FUNCTION["CALL_FUNCTION opcode"] --> ExtractArgs["Extract arguments from stack"]
    ExtractArgs --> CreateArgs["Create Arguments object"]
    CreateArgs --> SpaceCall["space.call_function"]
    
    subgraph "Object Space Call Layer"
        SpaceCall --> GetFunction["Get function object"]
        GetFunction --> FunctionCall["Function.call_args"]
    end
    
    subgraph "Function Execution"
        FunctionCall --> CreateFrame["Create new frame"]
        CreateFrame --> ExecuteFrame["PyFrame.execute_frame()"]
        ExecuteFrame --> ReturnValue["Return value"]
    end
    
    ReturnValue --> PushResult["Push result on caller's stack"]
```

The function call process:

1. When a `CALL_FUNCTION` bytecode is executed, it:
   - Extracts arguments from the value stack
   - Creates an `Arguments` object to hold them
   - Calls `space.call_function()`

2. The object space then:
   - Gets the function object
   - Calls its `call_args()` method

3. The function then:
   - Creates a new frame for its code
   - Populates the frame with arguments
   - Calls `PyFrame.execute_frame()` to run it
   - Returns the result to the caller

A key aspect is how the arguments are processed:

```python
# Simplified version of the CALL_FUNCTION handler
def CALL_FUNCTION(self, oparg, next_instr):
    n_args = oparg & 0xff
    n_kwargs = (oparg >> 8) & 0xff
    
    # Prepare arguments
    w_args = self.popvalues(n_args)
    w_kwargs = self.popvalues(2 * n_kwargs)
    
    # Get function
    w_function = self.popvalue()
    
    # Call the function
    w_result = self.space.call_function(w_function, *w_args, **w_kwargs)
    
    # Push the result
    self.pushvalue(w_result)
```

Sources: [pypy/interpreter/pyopcode.py:268-269]()/[pypy/interpreter/function.py:232-286]()/[pypy/objspace/std/objectobject.py:134-152]()

## Object Space Interface

The Object Space provides an abstraction layer between the interpreter and Python objects:

```mermaid
classDiagram
    class ObjSpace {
        +getattr(w_obj, w_name)
        +setattr(w_obj, w_name, w_value)
        +call_function(w_callable, *args_w)
        +getitem(w_obj, w_key)
        +setitem(w_obj, w_key, w_value)
        +add(w_obj1, w_obj2)
        +truediv(w_obj1, w_obj2)
    }
    
    class StdObjSpace {
        +w_int: W_TypeObject
        +w_float: W_TypeObject
        +w_str: W_TypeObject
        +w_dict: W_TypeObject
    }
    
    class W_Root {
        +getattr(space, name)
        +setattr(space, name, w_value)
        +getitem(space, w_key)
        +eq(space, w_other)
    }
    
    class DescrOperation {
        +getattr()
        +setattr()
        +call_function()
        +is_true()
    }
    
    ObjSpace <|-- StdObjSpace
    StdObjSpace -- W_Root: operates on
    StdObjSpace -- DescrOperation: mixes in
```

The Object Space:

1. **Abstracts operations**: Provides methods like `call_function()`, `getattr()`, etc.
2. **Handles type dispatch**: Routes operations to appropriate object methods
3. **Manages object creation**: Creates new objects through methods like `newint()`, `newlist()`
4. **Implements descriptors**: Handles attribute access through descriptor protocol

This design allows for different object space implementations, though the standard one (`StdObjSpace`) is used in practice.

Sources: [pypy/interpreter/baseobjspace.py:436-502]()/[pypy/objspace/std/objspace.py:38-123]()/[pypy/objspace/descroperation.py:148-227]()

## Exception Handling in the Interpreter

PyPy's interpreter handles exceptions through a specialized mechanism:

```mermaid
flowchart TB
    BytecodeExecution["Bytecode Execution"] -->|Exception occurs| HandleOpError["handle_operation_error()"]
    HandleOpError --> RecordTraceback["Record application traceback"]
    RecordTraceback --> UnrollStack["unrollstack(SApplicationException)"]
    
    UnrollStack -->|"Block found"| BlockHandle["block.handle(frame, unroller)"]
    UnrollStack -->|"No handler"| PropagateException["Propagate to caller"]
    
    BlockHandle --> ResumeExecution["Resume execution"]
    
    subgraph "Block Types"
        ExceptBlock["Except Block"]
        FinallyBlock["Finally Block"]
        LoopBlock["Loop Block"]
    end
    
    BlockHandle --> ExceptBlock
    BlockHandle --> FinallyBlock
    BlockHandle --> LoopBlock
```

The exception handling process:

1. When an exception occurs during bytecode execution, `handle_operation_error()` is called.
2. The error is converted to an `OperationError` containing the exception type and value.
3. A traceback is recorded at the application level.
4. The interpreter then unrolls the block stack, looking for an exception handler.
5. If a handler (e.g., an except block) is found, control is transferred to it.
6. If no handler is found, the exception propagates to the calling frame.

This structure maps directly to Python's try/except/finally blocks and provides the same semantics.

Sources: [pypy/interpreter/pyopcode.py:98-140]()/[pypy/interpreter/error.py:20-37]()

## Key Optimization Techniques

While the JIT compiler is covered separately, PyPy's interpreter incorporates several optimization techniques:

1. **Object Strategies**: Specialized storage strategies for common types (e.g., lists of integers)
   ```python
   # Example of specialized list storage in IntegerListStrategy
   def getitem(self, w_list, index):
       items = self._getlist(w_list)
       return self.space.newint(items[index])
   ```

2. **Frame Optimizations**:
   - Combined storage for locals, cells, and the value stack
   - Specialized bytecode handlers for common patterns

3. **Special Method Shortcuts**: Direct calling of special methods for common operations
   ```python
   # Instead of a generic lookup and call:
   w_descr = space.lookup(w_obj, "__add__")
   result = space.get_and_call_function(w_descr, w_obj, w_other)
   
   # PyPy can use a direct shortcut:
   result = w_obj.descr_add(space, w_other)
   ```

4. **JIT Annotations**: Hints for the JIT compiler throughout the codebase
   ```python
   @jit.elidable
   def fromdecimalstr(s):
       # Code that can be constant-folded by the JIT
   ```

These optimizations work together to improve interpreter performance even before the JIT compiler takes over.

Sources: [pypy/objspace/std/listobject.py:892-929]()/[pypy/objspace/std/listobject.py:227-243]()/[pypy/objspace/descroperation.py:618-657]()

## Integration with RPython and the Translation Toolchain

PyPy's interpreter is written in RPython, a statically-typed subset of Python that can be translated to efficient C code:

```mermaid
flowchart LR
    RPythonSource["RPython Interpreter Source"] --> TypeInference["Type Inference"]
    TypeInference --> Optimization["Optimization Passes"] 
    Optimization --> LowLevelModel["Low-Level Model"]
    LowLevelModel --> CGeneration["C Code Generation"]
    CGeneration --> Compilation["Compilation to Native Code"]
    
    subgraph "RPython Translation Toolchain"
        TypeInference
        Optimization
        LowLevelModel
        CGeneration
    end
```

Key aspects of the RPython integration:

1. **Type Annotations**: Type hints that help the translator understand the code
   ```python
   @specialize.arg(1)
   def newint(self, intval):
       # Specialized for different integer types
   ```

2. **JIT Hints**: Annotations that control JIT behavior
   ```python
   @jit.elidable
   def hash(self):
       # Can be constant-folded by the JIT
   ```

3. **RPython Restrictions**: The interpreter follows RPython rules:
   - No dynamic code execution
   - Static type inference must succeed
   - Limited reflection capabilities

4. **@not_rpython**: Marks functions that are only used during translation, not runtime

The RPython translation process transforms the interpreter into an efficient executable with its own JIT compiler.

Sources: [rpython/rlib/rbigint.py:155-183]()/[pypy/interpreter/baseobjspace.py:711-757]()

## Summary

PyPy's interpreter implementation follows a traditional bytecode interpretation approach while incorporating numerous optimizations:

1. Python code is compiled into bytecode (represented by `PyCode` objects)
2. Execution occurs in frames (`PyFrame`) that maintain the execution state
3. The interpreter processes bytecode instructions one by one
4. Function calls create new frames that are executed recursively
5. The object space abstracts operations on Python objects
6. Exception handling uses a block stack to find appropriate handlers

This architecture provides a clean foundation for PyPy's JIT compiler to build upon, allowing for dramatic performance improvements without sacrificing compatibility with standard Python semantics.

Sources: [pypy/interpreter/pyframe.py:46-84]()/[pypy/interpreter/pyopcode.py:50-140]()/[pypy/interpreter/function.py:28-53]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/config/pypyoption.py](pypy/config/pypyoption.py)
- [pypy/config/test/test_pypyoption.py](pypy/config/test/test_pypyoption.py)
- [pypy/interpreter/generator.py](pypy/interpreter/generator.py)
- [pypy/interpreter/pytraceback.py](pypy/interpreter/pytraceback.py)
- [pypy/interpreter/test/apptest_generator.py](pypy/interpreter/test/apptest_generator.py)
- [pypy/interpreter/test/test_generator.py](pypy/interpreter/test/test_generator.py)
- [pypy/interpreter/test/test_typedef.py](pypy/interpreter/test/test_typedef.py)
- [pypy/interpreter/typedef.py](pypy/interpreter/typedef.py)
- [pypy/objspace/std/identitydict.py](pypy/objspace/std/identitydict.py)
- [pypy/objspace/std/test/test_identitydict.py](pypy/objspace/std/test/test_identitydict.py)
- [pypy/objspace/std/test/test_identityset.py](pypy/objspace/std/test/test_identityset.py)
- [pypy/objspace/std/test/test_obj.py](pypy/objspace/std/test/test_obj.py)
- [pypy/objspace/std/test/test_typeobject.py](pypy/objspace/std/test/test_typeobject.py)
- [pypy/objspace/std/test/test_versionedtype.py](pypy/objspace/std/test/test_versionedtype.py)
- [pypy/objspace/std/typeobject.py](pypy/objspace/std/typeobject.py)

</details>



## Purpose and Scope

The Configuration System provides a comprehensive framework for customizing PyPy's behavior at translation time and runtime. It controls module selection, optimization levels, object space features, and platform-specific adaptations. This system uses RPython's configuration infrastructure to define and validate options that affect interpreter construction and behavior.

For information about the JIT compiler's configuration, see [JIT Driver and Meta-Tracing](#3.1). For garbage collector configuration, see [Memory Management and Garbage Collection](#4).

## Configuration Architecture

The configuration system is built on RPython's `OptionDescription` hierarchy, which provides type-safe option definitions with dependencies and suggestions. The root configuration object `pypy_optiondescription` defines all PyPy-specific options.

```mermaid
graph TB
    subgraph "Configuration Definition"
        ROOT["pypy_optiondescription<br/>(OptionDescription)"]
        USEMODULES["usemodules<br/>(OptionDescription)"]
        STD["std<br/>(OptionDescription)"]
        
        ROOT --> USEMODULES
        ROOT --> STD
        ROOT --> OTHER["Other Options<br/>(allworkingmodules, extmodules,<br/>translationmodules, etc.)"]
    end
    
    subgraph "Module Options"
        USEMODULES --> MOD1["BoolOption('gc')"]
        USEMODULES --> MOD2["BoolOption('cpyext')"]
        USEMODULES --> MOD3["BoolOption('micronumpy')"]
        USEMODULES --> MODN["...all_modules..."]
    end
    
    subgraph "Object Space Options"
        STD --> OPT1["BoolOption('withtproxy')"]
        STD --> OPT2["BoolOption('withliststrategies')"]
        STD --> OPT3["IntOption('methodcachesizeexp')"]
        STD --> OPT4["BoolOption('intshortcut')"]
    end
    
    subgraph "Access Points"
        SPACE["ObjSpace"]
        CONFIG["space.config"]
        
        SPACE --> CONFIG
        CONFIG --> ROOT
    end
```

**Configuration Hierarchy and Access**

Sources: [pypy/config/pypyoption.py:121-229](), [pypy/objspace/std/typeobject.py:78-84]()

## Module Selection System

PyPy's module system organizes built-in modules into categories based on stability, dependencies, and platform support. The configuration system dynamically discovers and categorizes modules at initialization time.

```mermaid
graph TB
    subgraph "Module Discovery"
        MODPATH["modulepath =<br/>pypy/module/"]
        SCAN["Scan directories<br/>with __init__.py"]
        ALLMOD["all_modules list"]
        
        MODPATH --> SCAN
        SCAN --> ALLMOD
    end
    
    subgraph "Module Categories"
        ESSENTIAL["essential_modules<br/>exceptions, sys, __builtin__,<br/>posix, _warnings, itertools"]
        DEFAULT["default_modules<br/>essential + _codecs, gc,<br/>math, time, etc."]
        WORKING["working_modules<br/>default + _socket, cpyext,<br/>micronumpy, _cffi_backend, etc."]
        TRANSLATION["translation_modules<br/>minimal set for translate.py"]
        
        ESSENTIAL --> DEFAULT
        DEFAULT --> WORKING
        DEFAULT --> TRANSLATION
    end
    
    subgraph "Platform Filtering"
        PLATFORM["sys.platform checks"]
        WIN32["Windows:<br/>remove posix modules,<br/>add _winreg"]
        SUNOS["Solaris:<br/>remove fcntl, termios"]
        IS64["IS_64_BITS:<br/>conditional cpyext"]
        
        PLATFORM --> WIN32
        PLATFORM --> SUNOS
        PLATFORM --> IS64
    end
    
    subgraph "Dependencies"
        DEPS["module_dependencies"]
        SUGG["module_suggests"]
        
        DEPS --> |"requires"| MODULES["Module BoolOptions"]
        SUGG --> |"suggests"| MODULES
    end
```

**Module Discovery and Categorization**

Sources: [pypy/config/pypyoption.py:11-96](), [pypy/config/pypyoption.py:103-118]()

### Module Categories

| Category | Purpose | Example Modules |
|----------|---------|----------------|
| `essential_modules` | Core interpreter functionality, cannot be disabled | `exceptions`, `sys`, `__builtin__`, `posix` |
| `default_modules` | Standard modules enabled by default | `_codecs`, `gc`, `math`, `_io`, `time` |
| `working_modules` | All stable modules (used with `--allworkingmodules`) | `_socket`, `cpyext`, `micronumpy`, `_cffi_backend` |
| `translation_modules` | Minimal set needed to run `translate.py` | `fcntl`, `time`, `signal`, `array`, `termios` |
| `reverse_debugger_disable_modules` | Modules incompatible with reverse debugger | `_continuation`, `_vmprof`, `micronumpy` |

Sources: [pypy/config/pypyoption.py:17-60]()

### Module Dependencies and Suggestions

The configuration system enforces module dependencies through `requires` and `suggests` relationships:

```python
# Example dependencies from pypyoption.py
module_dependencies = {
    '_multiprocessing': [('objspace.usemodules.time', True),
                         ('objspace.usemodules.thread', True)],
    'cpyext': [('objspace.usemodules.array', True)],
    '_cppyy': [('objspace.usemodules.cpyext', True)],
}

module_suggests = {
    "_rawffi": [("objspace.usemodules.struct", True)],
    "cpyext": [("translation.secondaryentrypoints", "cpyext,main")],
}
```

When a module is enabled, the configuration system automatically:
- Enables required dependencies (hard constraint)
- Suggests related options (soft suggestion)
- Validates compatibility across modules

Sources: [pypy/config/pypyoption.py:103-118]()

## Configuration Options

### Object Space Standard Options

The `objspace.std` configuration group controls object space behavior and optimizations:

```mermaid
graph LR
    subgraph "Type System Options"
        TPROXY["withtproxy<br/>(BoolOption)<br/>default: True"]
        SPTUPLE["withspecialisedtuple<br/>(BoolOption)<br/>default: False"]
    end
    
    subgraph "Integer Optimizations"
        PREBUILT["withprebuiltint<br/>(BoolOption)<br/>default: False"]
        INTFROM["prebuiltintfrom<br/>(IntOption)<br/>default: -5"]
        INTTO["prebuiltintto<br/>(IntOption)<br/>default: 100"]
        SMALLLONG["withsmalllong<br/>(BoolOption)<br/>default: False"]
        INTSHORT["intshortcut<br/>(BoolOption)<br/>default: False"]
    end
    
    subgraph "Container Optimizations"
        LISTSTRAT["withliststrategies<br/>(BoolOption)<br/>default: True"]
        OPTLIST["optimized_list_getitem<br/>(BoolOption)<br/>default: False"]
    end
    
    subgraph "Method Cache"
        CACHESZ["methodcachesizeexp<br/>(IntOption)<br/>default: 11"]
        CACHECTR["withmethodcachecounter<br/>(BoolOption)<br/>default: False"]
    end
    
    subgraph "Call Optimizations"
        NEWSHORT["newshortcut<br/>(BoolOption)<br/>default: False"]
        CALLSPEED["disable_call_speedhacks<br/>(BoolOption)<br/>default: False"]
    end
```

**Object Space Configuration Options**

Sources: [pypy/config/pypyoption.py:182-228]()

### Top-Level Options

Key configuration options at the root level:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `allworkingmodules` | BoolOption | True | Enable all stable modules |
| `extmodules` | StrOption | None | Comma-separated list of third-party modules |
| `translationmodules` | BoolOption | False | Use minimal module set for translation |
| `lonepycfiles` | BoolOption | False | Import .pyc files without .py source |
| `soabi` | StrOption | None | Tag for extension module differentiation |
| `honor__builtins__` | BoolOption | False | Honor module `__builtins__` key |
| `disable_call_speedhacks` | BoolOption | False | Force all calls through `space.call_args` |
| `disable_entrypoints` | BoolOption | False | Disable cpyext and cffi embedding |
| `hash` | ChoiceOption | "fnv" | Hash function: "fnv" or "siphash24" |

Sources: [pypy/config/pypyoption.py:132-180]()

## Configuration Access and Usage

### Creating Configuration Objects

The primary entry point is `get_pypy_config()`, which creates a combined configuration object:

```python
def get_pypy_config(overrides=None, translating=False):
    from rpython.config.translationoption import get_combined_translation_config
    return get_combined_translation_config(
            pypy_optiondescription, overrides=overrides,
            translating=translating)
```

This combines PyPy-specific options with RPython translation options into a unified configuration hierarchy.

Sources: [pypy/config/pypyoption.py:231-235]()

### Configuration in Runtime Code

Configuration options are accessed through the object space's `config` attribute:

```python
# Method cache size from configuration
SIZE = 1 << space.config.objspace.std.methodcachesizeexp

# Check if method cache counter is enabled
if space.config.objspace.std.withmethodcachecounter:
    self.hits = {}
    self.misses = {}

# Check platform configuration
if not space.config.translation.rweakref:
    # Handle systems without weakref support
    pass
```

The configuration is immutable after initialization, ensuring consistent behavior throughout execution.

Sources: [pypy/objspace/std/typeobject.py:78-84](), [pypy/objspace/std/typeobject.py:594-602]()

## Optimization Levels

The `set_pypy_opt_level()` function applies predefined optimization configurations based on level:

```mermaid
graph TB
    subgraph "Optimization Levels"
        LEVEL["set_pypy_opt_level(config, level)"]
        
        L0["Level '0'<br/>(Development)"]
        L2["Level '2'<br/>(Standard)"]
        L3["Level '3'<br/>(Maximum)"]
        LMEM["Level 'mem'<br/>(Memory-optimized)"]
        LJIT["Level 'jit'<br/>(JIT-enabled)"]
        
        LEVEL --> L0
        LEVEL --> L2
        LEVEL --> L3
        LEVEL --> LMEM
        LEVEL --> LJIT
    end
    
    subgraph "Level 2/3/jit Optimizations"
        INT["intshortcut = True<br/>(fast int ops)"]
        LIST["optimized_list_getitem = True<br/>(fast list access)"]
        TUPLE["withspecialisedtuple = True<br/>(specialized tuples)"]
        
        L2 --> INT
        L2 --> LIST
        L2 --> TUPLE
        L3 --> INT
        L3 --> LIST
        L3 --> TUPLE
        LJIT --> INT
        LJIT --> LIST
        LJIT --> TUPLE
    end
    
    subgraph "Level 3 Specific"
        PROFOPT["profopt =<br/>PGO with richards<br/>and pystone"]
        L3 --> PROFOPT
    end
    
    subgraph "Level 'mem' Specific"
        PREBUILT["withprebuiltint = True<br/>(cache common ints)"]
        STRAT["withliststrategies = True<br/>(optimized lists)"]
        SMALL["withsmalllong = True<br/>(32-bit only)"]
        
        LMEM --> PREBUILT
        LMEM --> STRAT
        LMEM --> SMALL
    end
```

**Optimization Level Configuration**

### Optimization Level Details

**Level '2', '3', 'jit'** (Performance):
- `intshortcut`: Special-case integer addition/subtraction in bytecode
- `optimized_list_getitem`: Fast path for `list[integer]` expressions
- `withspecialisedtuple`: Use specialized tuple implementations

**Level '3'** (Maximum Performance):
- All level '2' optimizations
- `profopt`: Profile-guided optimization using richards and pystone benchmarks

**Level 'mem'** (Memory Optimization):
- `withprebuiltint`: Pre-create commonly used integer objects (-5 to 100)
- `withliststrategies`: Enable list storage optimizations
- `withsmalllong`: Use C long long for Python long (32-bit only)

Sources: [pypy/config/pypyoption.py:237-266]()

## Platform-Specific Configuration

The configuration system adapts to different platforms by conditionally enabling/disabling modules:

### Windows Platform (`sys.platform == "win32"`)

```python
# Add Windows-specific modules
working_modules.add("_winreg")

# Remove Unix-only modules
for name in ["crypt", "fcntl", "pwd", "termios", "_minimal_curses"]:
    working_modules.remove(name)
    translation_modules.remove(name)

# Platform-specific limitations
if IS_64_BITS:
    # Remove modules not ported to Windows 64-bit
    for name in ["cpyext", "_cppyy", "micronumpy"]:
        working_modules.remove(name)
```

### Solaris Platform (`sys.platform == "sunos5"`)

```python
# Remove incompatible modules
working_modules.remove('fcntl')          # LOCK_NB not defined
working_modules.remove("_minimal_curses")
working_modules.remove("termios")
working_modules.remove("_cppyy")         # depends on ctypes
```

### Architecture-Specific

```python
from rpython.config.translationoption import IS_64_BITS

if not IS_64_BITS:
    # 32-bit specific optimizations
    config.objspace.std.suggest(withsmalllong=True)
```

Sources: [pypy/config/pypyoption.py:64-101]()

## Module Enablement Functions

### enable_allworkingmodules()

Enables all modules in the `working_modules` set, with platform and mode-specific filtering:

```python
def enable_allworkingmodules(config):
    modules = working_modules.copy()
    
    # Special case: sandbox mode uses only default modules
    if config.translation.sandbox:
        modules = default_modules
    
    # Reverse debugger mode disables incompatible modules
    if config.translation.reverse_debugger:
        for mod in reverse_debugger_disable_modules:
            setattr(config.objspace.usemodules, mod, False)
    
    # Filter out essential modules (always enabled)
    modules = [name for name in modules if name not in essential_modules]
    
    # Suggest (soft enable) all modules
    config.objspace.usemodules.suggest(**dict.fromkeys(modules, True))
```

The `suggest()` method enables options unless they conflict with explicitly set options or requirements.

Sources: [pypy/config/pypyoption.py:268-279]()

### enable_translationmodules()

Enables the minimal module set needed to run PyPy's translation process:

```python
def enable_translationmodules(config):
    modules = translation_modules
    modules = [name for name in modules if name not in essential_modules]
    config.objspace.usemodules.suggest(**dict.fromkeys(modules, True))
```

This is used during PyPy development when translating the interpreter itself.

Sources: [pypy/config/pypyoption.py:281-284]()

## Configuration Testing

The configuration system includes comprehensive testing to ensure:

1. **Dependency Resolution**: Required modules are automatically enabled
2. **Conflict Detection**: Incompatible options are rejected
3. **Platform Handling**: Platform-specific configurations work correctly
4. **Optimization Levels**: Each level applies correct settings

Example test patterns:

```python
# Test configuration creation
conf = get_pypy_config()
assert conf.objspace.usemodules.gc  # Essential modules always enabled

# Test optimization levels
set_pypy_opt_level(conf, '2')
assert conf.objspace.std.intshortcut

# Test platform-specific behavior
if sys.platform == "win32":
    assert "_winreg" in working_modules
    assert "pwd" not in working_modules
```

Sources: [pypy/config/test/test_pypyoption.py:1-60]()

## Configuration Flow

```mermaid
graph TB
    subgraph "Initialization Phase"
        START["PyPy Startup"]
        DISCOVER["Module Discovery<br/>(scan pypy/module/)"]
        CATEGORIES["Categorize Modules<br/>(essential, default, working)"]
        PLATFORM["Apply Platform Filters<br/>(Windows, Solaris, etc.)"]
        
        START --> DISCOVER
        DISCOVER --> CATEGORIES
        CATEGORIES --> PLATFORM
    end
    
    subgraph "Configuration Creation"
        CREATE["get_pypy_config()"]
        OVERRIDE["Apply Overrides<br/>(command-line args)"]
        OPTLEVEL["set_pypy_opt_level()<br/>(if specified)"]
        ENABLE["enable_allworkingmodules()<br/>or enable_translationmodules()"]
        VALIDATE["Validate Dependencies<br/>and Conflicts"]
        
        PLATFORM --> CREATE
        CREATE --> OVERRIDE
        OVERRIDE --> OPTLEVEL
        OPTLEVEL --> ENABLE
        ENABLE --> VALIDATE
    end
    
    subgraph "Runtime Usage"
        SPACE["ObjSpace Creation"]
        CONFIG["space.config"]
        ACCESS["Code Accesses Config<br/>(e.g., methodcachesizeexp)"]
        
        VALIDATE --> SPACE
        SPACE --> CONFIG
        CONFIG --> ACCESS
    end
    
    subgraph "Affected Systems"
        ACCESS --> MODLOAD["Module Loading"]
        ACCESS --> OBJSPACE["Object Space Behavior"]
        ACCESS --> JIT["JIT Compilation"]
        ACCESS --> GC["Garbage Collection"]
    end
```

**Configuration System Flow**

Sources: [pypy/config/pypyoption.py:1-294](), [pypy/objspace/std/typeobject.py:78-84]()

---

# Page: Built-in Type Implementations

# Built-in Type Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TODO](TODO)
- [pypy/interpreter/baseobjspace.py](pypy/interpreter/baseobjspace.py)
- [pypy/interpreter/error.py](pypy/interpreter/error.py)
- [pypy/interpreter/executioncontext.py](pypy/interpreter/executioncontext.py)
- [pypy/interpreter/function.py](pypy/interpreter/function.py)
- [pypy/interpreter/gateway.py](pypy/interpreter/gateway.py)
- [pypy/interpreter/pycode.py](pypy/interpreter/pycode.py)
- [pypy/interpreter/pyframe.py](pypy/interpreter/pyframe.py)
- [pypy/interpreter/pyopcode.py](pypy/interpreter/pyopcode.py)
- [pypy/interpreter/pyparser/parsestring.py](pypy/interpreter/pyparser/parsestring.py)
- [pypy/interpreter/pyparser/test/test_parsestring.py](pypy/interpreter/pyparser/test/test_parsestring.py)
- [pypy/interpreter/test/apptest_function.py](pypy/interpreter/test/apptest_function.py)
- [pypy/interpreter/test/test_error.py](pypy/interpreter/test/test_error.py)
- [pypy/interpreter/test/test_executioncontext.py](pypy/interpreter/test/test_executioncontext.py)
- [pypy/interpreter/test/test_function.py](pypy/interpreter/test/test_function.py)
- [pypy/interpreter/test/test_gateway.py](pypy/interpreter/test/test_gateway.py)
- [pypy/interpreter/test/test_interpreter.py](pypy/interpreter/test/test_interpreter.py)
- [pypy/interpreter/test/test_unicodehelper.py](pypy/interpreter/test/test_unicodehelper.py)
- [pypy/interpreter/unicodehelper.py](pypy/interpreter/unicodehelper.py)
- [pypy/interpreter/unicodehelper_win32.py](pypy/interpreter/unicodehelper_win32.py)
- [pypy/module/__pypy__/interp_builders.py](pypy/module/__pypy__/interp_builders.py)
- [pypy/module/__pypy__/interp_identitydict.py](pypy/module/__pypy__/interp_identitydict.py)
- [pypy/module/__pypy__/interp_os.py](pypy/module/__pypy__/interp_os.py)
- [pypy/module/__pypy__/test/test_builders.py](pypy/module/__pypy__/test/test_builders.py)
- [pypy/module/__pypy__/test/test_identitydict.py](pypy/module/__pypy__/test/test_identitydict.py)
- [pypy/module/__pypy__/test/test_os.py](pypy/module/__pypy__/test/test_os.py)
- [pypy/module/_cffi_backend/test/test_wchar_helper.py](pypy/module/_cffi_backend/test/test_wchar_helper.py)
- [pypy/module/_codecs/__init__.py](pypy/module/_codecs/__init__.py)
- [pypy/module/_codecs/interp_codecs.py](pypy/module/_codecs/interp_codecs.py)
- [pypy/module/_codecs/test/test_codecs.py](pypy/module/_codecs/test/test_codecs.py)
- [pypy/objspace/descroperation.py](pypy/objspace/descroperation.py)
- [pypy/objspace/std/benchmark/bench_dict.py](pypy/objspace/std/benchmark/bench_dict.py)
- [pypy/objspace/std/bytearrayobject.py](pypy/objspace/std/bytearrayobject.py)
- [pypy/objspace/std/bytesobject.py](pypy/objspace/std/bytesobject.py)
- [pypy/objspace/std/callmethod.py](pypy/objspace/std/callmethod.py)
- [pypy/objspace/std/celldict.py](pypy/objspace/std/celldict.py)
- [pypy/objspace/std/complexobject.py](pypy/objspace/std/complexobject.py)
- [pypy/objspace/std/dictmultiobject.py](pypy/objspace/std/dictmultiobject.py)
- [pypy/objspace/std/dictproxyobject.py](pypy/objspace/std/dictproxyobject.py)
- [pypy/objspace/std/floatobject.py](pypy/objspace/std/floatobject.py)
- [pypy/objspace/std/frame.py](pypy/objspace/std/frame.py)
- [pypy/objspace/std/intobject.py](pypy/objspace/std/intobject.py)
- [pypy/objspace/std/kwargsdict.py](pypy/objspace/std/kwargsdict.py)
- [pypy/objspace/std/listobject.py](pypy/objspace/std/listobject.py)
- [pypy/objspace/std/longobject.py](pypy/objspace/std/longobject.py)
- [pypy/objspace/std/mapdict.py](pypy/objspace/std/mapdict.py)
- [pypy/objspace/std/objectobject.py](pypy/objspace/std/objectobject.py)
- [pypy/objspace/std/objspace.py](pypy/objspace/std/objspace.py)
- [pypy/objspace/std/setobject.py](pypy/objspace/std/setobject.py)
- [pypy/objspace/std/smalllongobject.py](pypy/objspace/std/smalllongobject.py)
- [pypy/objspace/std/stringmethods.py](pypy/objspace/std/stringmethods.py)
- [pypy/objspace/std/test/apptest_complexobject.py](pypy/objspace/std/test/apptest_complexobject.py)
- [pypy/objspace/std/test/apptest_userobject.py](pypy/objspace/std/test/apptest_userobject.py)
- [pypy/objspace/std/test/test_bytesobject.py](pypy/objspace/std/test/test_bytesobject.py)
- [pypy/objspace/std/test/test_celldict.py](pypy/objspace/std/test/test_celldict.py)
- [pypy/objspace/std/test/test_complexobject.py](pypy/objspace/std/test/test_complexobject.py)
- [pypy/objspace/std/test/test_dictmultiobject.py](pypy/objspace/std/test/test_dictmultiobject.py)
- [pypy/objspace/std/test/test_dictproxy.py](pypy/objspace/std/test/test_dictproxy.py)
- [pypy/objspace/std/test/test_floatobject.py](pypy/objspace/std/test/test_floatobject.py)
- [pypy/objspace/std/test/test_intobject.py](pypy/objspace/std/test/test_intobject.py)
- [pypy/objspace/std/test/test_kwargsdict.py](pypy/objspace/std/test/test_kwargsdict.py)
- [pypy/objspace/std/test/test_listobject.py](pypy/objspace/std/test/test_listobject.py)
- [pypy/objspace/std/test/test_liststrategies.py](pypy/objspace/std/test/test_liststrategies.py)
- [pypy/objspace/std/test/test_longobject.py](pypy/objspace/std/test/test_longobject.py)
- [pypy/objspace/std/test/test_mapdict.py](pypy/objspace/std/test/test_mapdict.py)
- [pypy/objspace/std/test/test_setobject.py](pypy/objspace/std/test/test_setobject.py)
- [pypy/objspace/std/test/test_setstrategies.py](pypy/objspace/std/test/test_setstrategies.py)
- [pypy/objspace/std/test/test_unicodeobject.py](pypy/objspace/std/test/test_unicodeobject.py)
- [pypy/objspace/std/test/test_userobject.py](pypy/objspace/std/test/test_userobject.py)
- [pypy/objspace/std/transparent.py](pypy/objspace/std/transparent.py)
- [pypy/objspace/std/unicodeobject.py](pypy/objspace/std/unicodeobject.py)
- [pypy/objspace/std/util.py](pypy/objspace/std/util.py)
- [pypy/objspace/test/apptest_descriptor.py](pypy/objspace/test/apptest_descriptor.py)
- [pypy/objspace/test/test_descroperation.py](pypy/objspace/test/test_descroperation.py)
- [rpython/rlib/rarithmetic.py](rpython/rlib/rarithmetic.py)
- [rpython/rlib/rbigint.py](rpython/rlib/rbigint.py)
- [rpython/rlib/rstring.py](rpython/rlib/rstring.py)
- [rpython/rlib/runicode.py](rpython/rlib/runicode.py)
- [rpython/rlib/rutf8.py](rpython/rlib/rutf8.py)
- [rpython/rlib/test/test_rarithmetic.py](rpython/rlib/test/test_rarithmetic.py)
- [rpython/rlib/test/test_rbigint.py](rpython/rlib/test/test_rbigint.py)
- [rpython/rlib/test/test_rstring.py](rpython/rlib/test/test_rstring.py)
- [rpython/rlib/test/test_runicode.py](rpython/rlib/test/test_runicode.py)
- [rpython/rlib/test/test_rutf8.py](rpython/rlib/test/test_rutf8.py)
- [rpython/rlib/test/test_z3.py](rpython/rlib/test/test_z3.py)

</details>



## Purpose and Scope

This document provides an overview of how PyPy implements Python's built-in container types (lists, dictionaries, sets, and strings) within the interpreter core. The focus is on the **strategy pattern** architecture that enables memory-efficient storage and optimized operations based on the actual contents of containers at runtime.

For details on the underlying object model and type system infrastructure, see [Object Space and Type System](#2.1). For information on specific type implementations:
- List objects: see [List Objects](#2.3.1)
- Dictionary and set objects: see [Dictionary and Set Objects](#2.3.2)
- String types: see [String Types](#2.3.3)

## Architecture Overview

PyPy's built-in container types use a **strategy pattern** to optimize memory usage and performance. Each container object (`W_ListObject`, `W_DictMultiObject`, `W_SetObject`) delegates its storage and operations to a strategy object that can be dynamically switched based on the container's contents.

### Core Container Types

```mermaid
graph TB
    subgraph "Built-in Container Types"
        W_ListObject["W_ListObject<br/>(Lists)"]
        W_DictMultiObject["W_DictMultiObject<br/>(Dictionaries)"]
        W_SetObject["W_SetObject/W_FrozensetObject<br/>(Sets)"]
        W_UnicodeObject["W_UnicodeObject<br/>(Unicode Strings)"]
        W_BytesObject["W_BytesObject<br/>(Byte Strings)"]
        W_BytearrayObject["W_BytearrayObject<br/>(Mutable Byte Arrays)"]
    end
    
    subgraph "Strategy Implementations"
        ListStrategy["ListStrategy<br/>EmptyListStrategy<br/>IntegerListStrategy<br/>FloatListStrategy<br/>BytesListStrategy<br/>ObjectListStrategy<br/>RangeListStrategy"]
        DictStrategy["DictStrategy<br/>EmptyDictStrategy<br/>BytesDictStrategy<br/>UnicodeDictStrategy<br/>IntDictStrategy<br/>ObjectDictStrategy<br/>MapDictStrategy"]
        SetStrategy["SetStrategy<br/>EmptySetStrategy<br/>IntegerSetStrategy<br/>BytesSetStrategy<br/>ObjectSetStrategy"]
    end
    
    W_ListObject --> ListStrategy
    W_DictMultiObject --> DictStrategy
    W_SetObject --> SetStrategy
    
    style W_ListObject fill:#f9f9f9
    style W_DictMultiObject fill:#f9f9f9
    style W_SetObject fill:#f9f9f9
```

**Sources:** [pypy/objspace/std/listobject.py:1-1065](), [pypy/objspace/std/dictmultiobject.py:1-592](), [pypy/objspace/std/setobject.py:1-1076](), [pypy/objspace/std/unicodeobject.py:1-1429]()

### Strategy Pattern Architecture

The strategy pattern separates the **container interface** from the **storage implementation**. Each container maintains a reference to its current strategy, and all operations are dispatched through the strategy object.

```mermaid
graph LR
    Container["Container Object<br/>(W_ListObject, W_DictMultiObject, etc)"]
    Strategy["Strategy Object<br/>(IntegerListStrategy, BytesDictStrategy, etc)"]
    Storage["Erased Storage<br/>(Type-specialized data)"]
    
    Container -->|"delegates operations"| Strategy
    Container -->|"holds reference"| Storage
    Strategy -->|"unerases & manipulates"| Storage
    
    subgraph "Strategy Switch"
        OldStrategy["Old Strategy"]
        NewStrategy["New Strategy"]
        OldStrategy -.->|"converts storage"| NewStrategy
    end
```

**Sources:** [pypy/objspace/std/listobject.py:939-1065](), [pypy/objspace/std/dictmultiobject.py:506-592](), [pypy/objspace/std/setobject.py:644-1076]()

### Key Design Principles

| Principle | Description | Benefit |
|-----------|-------------|---------|
| **Type Specialization** | Separate strategies for homogeneous data (ints, floats, strings) | Compact memory representation, faster access |
| **Erased Storage** | Type-erased storage using `rerased` library | Type safety with minimal overhead |
| **Lazy Switching** | Strategies change only when necessary | Avoids unnecessary conversions |
| **Empty Optimization** | Special strategies for empty containers | Zero memory overhead for empty collections |
| **Range Optimization** | Special list strategy for `range()` objects | O(1) memory for large ranges |

**Sources:** [pypy/objspace/std/listobject.py:47-150](), [rpython/rlib/rerased.py]()

## List Implementation Overview

The `W_ListObject` class ([pypy/objspace/std/listobject.py:291-901]()) represents Python list objects. Lists use `ListStrategy` subclasses to optimize storage based on element types.

### List Strategy Hierarchy

| Strategy Class | Element Type | Storage Format | Use Case |
|----------------|--------------|----------------|----------|
| `EmptyListStrategy` | None | `None` | Empty lists |
| `IntegerListStrategy` | `W_IntObject` | `list[int]` | Integer-only lists |
| `FloatListStrategy` | `W_FloatObject` | `list[float]` | Float-only lists |
| `IntOrFloatListStrategy` | `W_IntObject`/`W_FloatObject` | `list[longlong]` | Mixed int/float (packed) |
| `BytesListStrategy` | `W_BytesObject` | `list[str]` | Byte string lists |
| `AsciiListStrategy` | `W_UnicodeObject` (ASCII) | `list[str]` | ASCII-only unicode lists |
| `RangeListStrategy` | Virtual | `(start, step, length)` | Range objects |
| `SimpleRangeListStrategy` | Virtual | `(length,)` | `range(n)` optimization |
| `ObjectListStrategy` | Any `W_Root` | `list[W_Root]` | General objects |

**Sources:** [pypy/objspace/std/listobject.py:939-1065](), [pypy/objspace/std/test/test_liststrategies.py:1-288]()

### List Strategy Selection

The strategy is determined at creation time based on the initial elements ([pypy/objspace/std/listobject.py:72-150]()):

```mermaid
graph TD
    Start["get_strategy_from_list_object"]
    Empty{{"Empty list?"}}
    FirstType{{"Type of first element?"}}
    CheckAll{{"Check all elements"}}
    
    Start --> Empty
    Empty -->|Yes| EmptyStrat["EmptyListStrategy"]
    Empty -->|No| FirstType
    
    FirstType -->|"W_IntObject"| CheckAll
    FirstType -->|"W_FloatObject"| CheckAll
    FirstType -->|"W_BytesObject"| CheckAll
    FirstType -->|"W_UnicodeObject (ASCII)"| CheckAll
    FirstType -->|Other| ObjectStrat["ObjectListStrategy"]
    
    CheckAll -->|"All same type"| SpecializedStrat["IntegerListStrategy/<br/>FloatListStrategy/<br/>BytesListStrategy/<br/>AsciiListStrategy"]
    CheckAll -->|"Mixed int/float"| IntFloatStrat["IntOrFloatListStrategy"]
    CheckAll -->|"Mixed types"| ObjectStrat
```

**Sources:** [pypy/objspace/std/listobject.py:72-150]()

For complete details on list operations and strategy switching, see [List Objects](#2.3.1).

## Dictionary and Set Implementation Overview

Dictionaries (`W_DictMultiObject`) and sets (`W_SetObject`, `W_FrozensetObject`) also employ strategy patterns for efficient storage based on key/element types.

### Dictionary Strategy Types

| Strategy Class | Key Type | Use Case |
|----------------|----------|----------|
| `EmptyDictStrategy` | None | Empty dictionaries |
| `BytesDictStrategy` | `str` (bytes) | String-keyed dicts (common case) |
| `UnicodeDictStrategy` | `unicode` | Unicode string keys |
| `IntDictStrategy` | `int` | Integer keys |
| `ObjectDictStrategy` | Any object | General dictionaries |
| `MapDictStrategy` | `str` | Instance `__dict__` (see below) |
| `ModuleDictStrategy` | `str` | Module globals |

**Sources:** [pypy/objspace/std/dictmultiobject.py:506-592](), [pypy/objspace/std/mapdict.py:1-1483]()

### Set Strategy Types

| Strategy Class | Element Type | Use Case |
|----------------|--------------|----------|
| `EmptySetStrategy` | None | Empty sets |
| `IntegerSetStrategy` | `int` | Integer-only sets |
| `BytesSetStrategy` | `str` (bytes) | Byte string sets |
| `AsciiSetStrategy` | `unicode` (ASCII) | ASCII unicode sets |
| `ObjectSetStrategy` | Any object | General sets |

**Sources:** [pypy/objspace/std/setobject.py:644-1076]()

### MapDict Optimization for Instance Dictionaries

The `MapDictStrategy` ([pypy/objspace/std/mapdict.py:1-1483]()) provides a specialized implementation for instance `__dict__` attributes. Instead of storing a full dictionary, it stores attributes directly in a versioned map structure that can be shared across instances of the same class.

```mermaid
graph TB
    subgraph "Traditional Instance Dict"
        Instance1["instance"]
        Dict1["W_DictObject"]
        Instance1 --> Dict1
        Dict1 --> Storage1["{'x': 1, 'y': 2}"]
    end
    
    subgraph "MapDict Optimization"
        Instance2["instance"]
        Instance3["instance"]
        Map["AbstractAttribute chain<br/>PlainAttribute('y')<br/>PlainAttribute('x')<br/>Terminator"]
        Instance2 --> Map
        Instance3 --> Map
        Instance2 --> Storage2["[1, 2]"]
        Instance3 --> Storage3["[3, 4]"]
    end
    
    style Map fill:#f0f0f0
```

**Sources:** [pypy/objspace/std/mapdict.py:39-256](), [pypy/objspace/std/test/test_mapdict.py:1-817]()

For complete details on dictionary and set implementations, see [Dictionary and Set Objects](#2.3.2).

## String Types Overview

PyPy implements three string types with different characteristics:

| Type | Class | Mutability | Internal Encoding |
|------|-------|------------|-------------------|
| `unicode` | `W_UnicodeObject` | Immutable | UTF-8 |
| `str` (bytes) | `W_BytesObject` | Immutable | Raw bytes |
| `bytearray` | `W_BytearrayObject` | Mutable | Raw bytes |

**Sources:** [pypy/objspace/std/unicodeobject.py:49-1429](), [pypy/objspace/std/bytesobject.py:1-1137](), [pypy/objspace/std/bytearrayobject.py:1-1009]()

### Unicode String Storage

`W_UnicodeObject` ([pypy/objspace/std/unicodeobject.py:49-242]()) stores unicode strings internally as UTF-8 encoded byte strings. This provides:

1. **Memory efficiency**: Compact representation for ASCII and Latin-1 text
2. **Index caching**: Lazy index storage for fast character access ([pypy/objspace/std/unicodeobject.py:59]())
3. **Fast ASCII operations**: Direct byte operations when possible

```mermaid
graph LR
    W_UnicodeObject["W_UnicodeObject"]
    UTF8["_utf8: str<br/>(UTF-8 bytes)"]
    Length["_length: int<br/>(character count)"]
    IndexStorage["_index_storage<br/>(optional, for fast indexing)"]
    
    W_UnicodeObject --> UTF8
    W_UnicodeObject --> Length
    W_UnicodeObject --> IndexStorage
    
    subgraph "Index Storage"
        IndexStorage -.->|"lazily built"| ByteToCharMap["byte pos → char index mapping"]
    end
```

**Sources:** [pypy/objspace/std/unicodeobject.py:49-123](), [rpython/rlib/rutf8.py:1-1051]()

### String Method Sharing

Common string methods are shared through the `StringMethods` mixin class ([pypy/objspace/std/stringmethods.py:1-694]()), which is imported by `W_UnicodeObject`, `W_BytesObject`, and `W_BytearrayObject`. This provides consistent implementations for operations like `split()`, `find()`, `startswith()`, etc.

**Sources:** [pypy/objspace/std/stringmethods.py:16-694](), [pypy/objspace/std/unicodeobject.py:50](), [pypy/objspace/std/bytearrayobject.py:27]()

For complete details on string implementations, see [String Types](#2.3.3).

## Strategy Switching Mechanism

Strategies can be switched dynamically when operations would violate the current strategy's constraints. This happens transparently to the user.

### When Strategy Switches Occur

```mermaid
graph TD
    Operation["Container Operation<br/>(append, setitem, etc)"]
    Compatible{{"New element compatible<br/>with current strategy?"}}
    KeepStrategy["Continue with<br/>current strategy"]
    ConvertStorage["Convert storage<br/>to new format"]
    SwitchStrategy["Switch to new<br/>strategy"]
    Complete["Operation complete"]
    
    Operation --> Compatible
    Compatible -->|Yes| KeepStrategy
    Compatible -->|No| ConvertStorage
    KeepStrategy --> Complete
    ConvertStorage --> SwitchStrategy
    SwitchStrategy --> Complete
```

**Sources:** [pypy/objspace/std/listobject.py:1007-1065](), [pypy/objspace/std/dictmultiobject.py:506-592]()

### Common Switch Patterns

| From Strategy | To Strategy | Trigger |
|---------------|-------------|---------|
| `EmptyListStrategy` | Type-specific | First element added |
| `IntegerListStrategy` | `ObjectListStrategy` | Non-integer appended |
| `IntegerListStrategy` | `IntOrFloatListStrategy` | Float appended (if packable) |
| `BytesDictStrategy` | `ObjectDictStrategy` | Non-string key added |
| `MapDictStrategy` | `BytesDictStrategy` | Too many attributes (>80) |

**Sources:** [pypy/objspace/std/listobject.py:352-359](), [pypy/objspace/std/mapdict.py:270-278]()

### Strategy Switch Implementation

For lists, the switch happens in `W_ListObject.switch_to_object_strategy()` ([pypy/objspace/std/listobject.py:352-359]()):

1. Get current items as wrapped objects via `getitems()`
2. Create new strategy instance
3. Reinitialize storage with `init_from_list_w()`

For dictionaries, strategies implement `switch_to_object_strategy()` ([pypy/objspace/std/dictmultiobject.py:342-347]()) which:

1. Extracts key-value pairs from current storage
2. Creates `ObjectDictStrategy` instance  
3. Populates new storage

**Sources:** [pypy/objspace/std/listobject.py:352-359](), [pypy/objspace/std/dictmultiobject.py:342-347](), [pypy/objspace/std/setobject.py:50-54]()

## Storage Representation

### Erased Storage Pattern

All strategies use type-erased storage via `rerased.new_erasing_pair()` for type safety with minimal overhead:

```mermaid
graph LR
    subgraph "Type-Safe Erasing"
        RawData["Raw Data<br/>(list[int], dict, etc)"]
        Erase["erase()"]
        ErasedData["Erased Storage<br/>(opaque reference)"]
        Unerase["unerase()"]
        TypedData["Typed Data<br/>(back to original type)"]
        
        RawData --> Erase
        Erase --> ErasedData
        ErasedData --> Unerase
        Unerase --> TypedData
    end
    
    Container["W_ListObject.lstorage<br/>W_DictMultiObject.dstorage<br/>W_SetObject.sstorage"]
    Container --> ErasedData
```

**Sources:** [pypy/objspace/std/listobject.py:1007-1023](), [pypy/objspace/std/dictmultiobject.py:506-535](), [rpython/rlib/rerased.py]()

### Memory Layout Examples

**IntegerListStrategy** stores unwrapped Python integers:
```
W_ListObject.lstorage → erased(list[int]) → [1, 2, 3, 4, 5]
```

**ObjectListStrategy** stores wrapped objects:
```
W_ListObject.lstorage → erased(list[W_Root]) → [W_IntObject(1), W_StrObject('a'), ...]
```

**RangeListStrategy** stores only parameters:
```
W_ListObject.lstorage → erased((start, step, length)) → (0, 1, 1000000)
# Represents range(1000000) in constant memory
```

**Sources:** [pypy/objspace/std/listobject.py:1079-1215](), [pypy/objspace/std/listobject.py:1593-1656]()

## Integration with JIT Compiler

The strategy pattern integrates with PyPy's JIT compiler to enable specialization:

1. **Type feedback**: JIT observes strategy types in hot loops
2. **Strategy guards**: JIT inserts guards on strategy type
3. **Inlined operations**: Strategy methods are inlined with specialized code
4. **Unboxing**: JIT can further optimize by keeping unboxed values in registers

For example, a loop over an `IntegerListStrategy` list can be compiled to native code that directly iterates over the `list[int]` array without boxing/unboxing overhead.

**Sources:** [pypy/objspace/std/listobject.py:99-150](), [pypy/objspace/std/listobject.py:158-179]()

## Summary

PyPy's built-in type implementations demonstrate a sophisticated use of the strategy pattern to:

- **Optimize memory**: Specialized storage for common cases (integers, strings, empty containers)
- **Improve performance**: Direct access to unboxed values, reduced pointer chasing
- **Maintain compatibility**: Transparent strategy switching preserves Python semantics
- **Enable JIT optimization**: Type stability allows aggressive specialization

The strategy pattern is applied consistently across all major container types (lists, dicts, sets), providing a unified architecture that balances memory efficiency, execution speed, and implementation complexity.

**Key Source Files:**
- [pypy/objspace/std/listobject.py:1-3693]() - List implementation
- [pypy/objspace/std/dictmultiobject.py:1-2551]() - Dictionary implementation  
- [pypy/objspace/std/setobject.py:1-2019]() - Set implementation
- [pypy/objspace/std/unicodeobject.py:1-1429]() - Unicode string implementation
- [pypy/objspace/std/mapdict.py:1-1483]() - Instance attribute optimization
- [rpython/rlib/rerased.py]() - Type-safe erasing infrastructure

---

# Page: List Objects and List Strategies

# List Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/interpreter/baseobjspace.py](pypy/interpreter/baseobjspace.py)
- [pypy/interpreter/error.py](pypy/interpreter/error.py)
- [pypy/interpreter/executioncontext.py](pypy/interpreter/executioncontext.py)
- [pypy/interpreter/function.py](pypy/interpreter/function.py)
- [pypy/interpreter/gateway.py](pypy/interpreter/gateway.py)
- [pypy/interpreter/pycode.py](pypy/interpreter/pycode.py)
- [pypy/interpreter/pyframe.py](pypy/interpreter/pyframe.py)
- [pypy/interpreter/pyopcode.py](pypy/interpreter/pyopcode.py)
- [pypy/interpreter/test/apptest_function.py](pypy/interpreter/test/apptest_function.py)
- [pypy/interpreter/test/test_error.py](pypy/interpreter/test/test_error.py)
- [pypy/interpreter/test/test_executioncontext.py](pypy/interpreter/test/test_executioncontext.py)
- [pypy/interpreter/test/test_function.py](pypy/interpreter/test/test_function.py)
- [pypy/interpreter/test/test_gateway.py](pypy/interpreter/test/test_gateway.py)
- [pypy/interpreter/test/test_interpreter.py](pypy/interpreter/test/test_interpreter.py)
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

</details>



## Purpose and Scope

This document describes PyPy's implementation of Python list objects (`list` type), focusing on the **W_ListObject** class and the **strategy pattern** used to optimize list storage. List objects dynamically switch between specialized storage strategies based on content type, enabling efficient memory usage and performance for homogeneous lists while maintaining full Python semantics.

For dictionary and set implementations using similar strategy patterns, see [Dictionary and Set Objects](#2.3.2). For the broader object space architecture, see [Object Space and Type System](#2.1).

## Core Architecture

PyPy's list implementation consists of two main components: the **W_ListObject** wrapper and multiple **ListStrategy** implementations that handle the actual storage.

```mermaid
graph TB
    subgraph "Application Level"
        PythonCode["Python Code<br/>x = [1, 2, 3]"]
    end
    
    subgraph "W_ListObject (listobject.py:291-901)"
        W_ListObject["W_ListObject<br/>Wrapper & Public API"]
        lstorage["lstorage<br/>(erased storage)"]
        strategy_ref["strategy<br/>(current strategy)"]
    end
    
    subgraph "ListStrategy Base (listobject.py:939-1108)"
        ListStrategy["ListStrategy<br/>Abstract Base"]
        erase_unerase["erase/unerase<br/>Type erasure functions"]
    end
    
    subgraph "Strategy Implementations"
        EmptyListStrategy["EmptyListStrategy<br/>listobject.py:1110-1276"]
        IntegerListStrategy["IntegerListStrategy<br/>Unwrapped int storage"]
        FloatListStrategy["FloatListStrategy<br/>Unwrapped float storage"]
        BytesListStrategy["BytesListStrategy<br/>Unwrapped bytes storage"]
        AsciiListStrategy["AsciiListStrategy<br/>Unwrapped ASCII unicode"]
        ObjectListStrategy["ObjectListStrategy<br/>Wrapped W_Root objects"]
        RangeListStrategy["RangeListStrategy<br/>(start, step, length)"]
        SimpleRangeListStrategy["SimpleRangeListStrategy<br/>(length only)"]
        IntOrFloatListStrategy["IntOrFloatListStrategy<br/>Packed int32/float"]
        SizeListStrategy["SizeListStrategy<br/>Pre-sized empty"]
    end
    
    PythonCode --> W_ListObject
    W_ListObject --> lstorage
    W_ListObject --> strategy_ref
    strategy_ref --> ListStrategy
    
    ListStrategy --> EmptyListStrategy
    ListStrategy --> IntegerListStrategy
    ListStrategy --> FloatListStrategy
    ListStrategy --> BytesListStrategy
    ListStrategy --> AsciiListStrategy
    ListStrategy --> ObjectListStrategy
    ListStrategy --> RangeListStrategy
    ListStrategy --> SimpleRangeListStrategy
    ListStrategy --> IntOrFloatListStrategy
    ListStrategy --> SizeListStrategy
    
    ListStrategy --> erase_unerase
```

**Sources:** [pypy/objspace/std/listobject.py:1-901]()

### W_ListObject

The `W_ListObject` class (lines 291-901) serves as the public interface for list objects. It delegates all operations to the current strategy:

- **lstorage**: Type-erased storage managed by the current strategy
- **strategy**: Reference to the active `ListStrategy` instance
- **space**: Reference to the object space for wrapped operations

Key characteristics:
- Inherits from `W_Root` (the base for all wrapped objects)
- Created via `__init__()` or factory methods (`from_storage_and_strategy()`, `newlist_int()`, etc.)
- Operations like `append()`, `getitem()`, `setitem()` delegate to strategy methods
- Automatically switches strategies when type requirements change

**Sources:** [pypy/objspace/std/listobject.py:291-346]()

### Storage Erasure

Each strategy uses RPython's `rerased` module to create type-erased storage pairs:

```python
erase, unerase = rerased.new_erasing_pair("strategy_name")
```

This allows storing different types (e.g., `list[int]`, `list[W_Root]`, `tuple[int, int, int]`) in the same `lstorage` field while maintaining type safety at the RPython level.

**Sources:** [pypy/objspace/std/listobject.py:1128-1130]()

## Strategy Types

PyPy provides ten specialized list strategies, each optimized for specific usage patterns:

| Strategy | Storage Type | Use Case | Example |
|----------|--------------|----------|---------|
| `EmptyListStrategy` | `None` | Empty lists | `[]` |
| `IntegerListStrategy` | `list[int]` | Homogeneous integers | `[1, 2, 3]` |
| `FloatListStrategy` | `list[float]` | Homogeneous floats | `[1.1, 2.2, 3.3]` |
| `BytesListStrategy` | `list[str]` | Homogeneous byte strings | `[b'a', b'b']` |
| `AsciiListStrategy` | `list[str]` | Homogeneous ASCII unicode | `[u'a', u'b']` |
| `ObjectListStrategy` | `list[W_Root]` | Mixed types | `[1, 'a', None]` |
| `RangeListStrategy` | `(start, step, length)` | Arithmetic progressions | `range(1, 10, 2)` |
| `SimpleRangeListStrategy` | `(length,)` | Simple ranges (0,1,n) | `range(5)` |
| `IntOrFloatListStrategy` | `list[r_longlong]` | Mixed int32/float | `[1, 2.5, 3]` |
| `SizeListStrategy` | `sizehint` | Pre-allocated empty | `list.__new__(list)` |

**Sources:** [pypy/objspace/std/listobject.py:1-1300](), [pypy/objspace/std/test/test_liststrategies.py:1-100]()

### EmptyListStrategy

The `EmptyListStrategy` (lines 1110-1276) handles empty lists with no storage allocation:

- Storage: `None` (erased)
- Operations: Most operations are no-ops or trivial
- Switching: Automatically upgrades to appropriate strategy on first append

Key methods:
- `append()`: Calls `switch_to_correct_strategy()` to select the right strategy
- `length()`: Returns 0
- `getitem()`: Raises `IndexError`

**Sources:** [pypy/objspace/std/listobject.py:1110-1276]()

### Type-Specialized Strategies

Strategies like `IntegerListStrategy`, `FloatListStrategy`, `BytesListStrategy`, and `AsciiListStrategy` store unwrapped values for performance:

```mermaid
graph LR
    IntList["IntegerListStrategy<br/>lstorage = erase([1, 2, 3])"]
    UnwrappedInts["list[int]<br/>[1, 2, 3]<br/>(RPython level)"]
    WrappedInts["[W_IntObject(1),<br/>W_IntObject(2),<br/>W_IntObject(3)]<br/>(returned to Python)"]
    
    IntList --> UnwrappedInts
    UnwrappedInts -->|"getitems()"| WrappedInts
```

Advantages:
- Reduced memory usage (no wrapper objects in storage)
- Better cache locality
- Faster JIT compilation (no boxing/unboxing in traces)

**Sources:** [pypy/objspace/std/listobject.py:1278-2100]() (approximate range for type strategies)

### RangeListStrategy and SimpleRangeListStrategy

These strategies optimize range-like lists by storing only the arithmetic progression parameters:

- **RangeListStrategy**: Stores `(start, step, length)` for `range(start, stop, step)`
- **SimpleRangeListStrategy**: Stores only `(length,)` for `range(n)` (start=0, step=1)

Operations like `getitem(i)` compute values on-the-fly: `start + i * step`. The strategy degrades to `IntegerListStrategy` when modified (e.g., `pop()` from middle).

**Sources:** [pypy/objspace/std/listobject.py:47-57](), [pypy/objspace/std/test/test_liststrategies.py:388-482]()

### IntOrFloatListStrategy

The `IntOrFloatListStrategy` handles lists containing both integers and floats by packing both types into `r_longlong` values:

- Integers (within int32 range) and floats (non-special NaN) packed together
- Uses `longlong2float` module for encoding/decoding
- Falls back to `ObjectListStrategy` for:
  - Integers outside int32 range (on 64-bit)
  - Special NaN values (specific bit patterns)
  - Non-numeric types

**Sources:** [pypy/objspace/std/listobject.py:140-149](), [pypy/objspace/std/test/test_liststrategies.py:746-1045]()

## Strategy Selection and Switching

### Initial Strategy Selection

The `get_strategy_from_list_object()` function (lines 72-98) analyzes list contents to select the optimal initial strategy:

```mermaid
flowchart TD
    Start["get_strategy_from_list_object(space, list_w, sizehint)"]
    CheckEmpty{"list_w empty?"}
    CheckSizehint{"sizehint != -1?"}
    CheckFirst["w_firstobj = list_w[0]<br/>type(w_firstobj)?"]
    CheckHomogeneous["Check remaining elements<br/>all same type?"]
    
    Start --> CheckEmpty
    CheckEmpty -->|"Yes"| CheckSizehint
    CheckSizehint -->|"Yes"| SizeStrat["SizeListStrategy"]
    CheckSizehint -->|"No"| EmptyStrat["EmptyListStrategy"]
    
    CheckEmpty -->|"No"| CheckFirst
    CheckFirst -->|"W_IntObject"| CheckInt["_get_strategy_from_list_object_int()"]
    CheckFirst -->|"W_FloatObject"| CheckFloat["_get_strategy_from_list_object_float()"]
    CheckFirst -->|"W_BytesObject"| CheckBytes["_get_strategy_from_list_object_bytes()"]
    CheckFirst -->|"W_UnicodeObject<br/>(is_ascii)"| CheckUnicode["_get_strategy_from_list_object_unicode()"]
    CheckFirst -->|"Other"| ObjectStrat["ObjectListStrategy"]
    
    CheckInt --> CheckIntHomog{"All W_IntObject?"}
    CheckIntHomog -->|"Yes"| IntStrat["IntegerListStrategy"]
    CheckIntHomog -->|"Some W_FloatObject"| IntOrFloatCheck["_get_strategy_from_list_object_int_or_float()"]
    CheckIntHomog -->|"Other"| ObjectStrat
    
    CheckFloat --> CheckFloatHomog{"All W_FloatObject?"}
    CheckFloatHomog -->|"Yes"| FloatStrat["FloatListStrategy"]
    CheckFloatHomog -->|"Some W_IntObject"| IntOrFloatCheck
    CheckFloatHomog -->|"Other"| ObjectStrat
    
    CheckBytes --> CheckBytesHomog{"All W_BytesObject?"}
    CheckBytesHomog -->|"Yes"| BytesStrat["BytesListStrategy"]
    CheckBytesHomog -->|"No"| ObjectStrat
    
    CheckUnicode --> CheckUnicodeHomog{"All W_UnicodeObject<br/>(ASCII)?"}
    CheckUnicodeHomog -->|"Yes"| AsciiStrat["AsciiListStrategy"]
    CheckUnicodeHomog -->|"No"| ObjectStrat
    
    IntOrFloatCheck --> CheckIntOrFloat{"All int32/encodable?"}
    CheckIntOrFloat -->|"Yes"| IntOrFloatStrat["IntOrFloatListStrategy"]
    CheckIntOrFloat -->|"No"| ObjectStrat
```

**Sources:** [pypy/objspace/std/listobject.py:72-149]()

The selection process uses JIT-friendly heuristics:
- Unrolls small lists (≤5 elements) with `jit.look_inside_iff()` and `jit.loop_unrolling_heuristic()`
- Checks type consistency incrementally
- Short-circuits on first incompatible type

**Sources:** [pypy/objspace/std/listobject.py:99-149]()

### Strategy Switching

Lists switch strategies when operations introduce incompatible types. The general pattern is:

```mermaid
stateDiagram-v2
    [*] --> EmptyListStrategy
    EmptyListStrategy --> IntegerListStrategy: append(W_IntObject)
    EmptyListStrategy --> FloatListStrategy: append(W_FloatObject)
    EmptyListStrategy --> BytesListStrategy: append(W_BytesObject)
    EmptyListStrategy --> AsciiListStrategy: append(W_UnicodeObject)
    EmptyListStrategy --> ObjectListStrategy: append(other)
    
    IntegerListStrategy --> IntOrFloatListStrategy: append(W_FloatObject)
    IntegerListStrategy --> ObjectListStrategy: append(other)
    
    FloatListStrategy --> IntOrFloatListStrategy: append(W_IntObject)
    FloatListStrategy --> ObjectListStrategy: append(other)
    
    IntOrFloatListStrategy --> ObjectListStrategy: append(other)
    
    BytesListStrategy --> ObjectListStrategy: append(non-bytes)
    AsciiListStrategy --> ObjectListStrategy: append(non-ascii)
    
    RangeListStrategy --> IntegerListStrategy: pop(middle)
    RangeListStrategy --> ObjectListStrategy: append(non-int)
    SimpleRangeListStrategy --> IntegerListStrategy: pop(middle)
    
    ObjectListStrategy --> ObjectListStrategy: any operation
```

**Sources:** [pypy/objspace/std/listobject.py:1172-1190](), [pypy/objspace/std/test/test_liststrategies.py:28-163]()

Strategy upgrades involve:
1. Retrieving all items via `getitems()` (wrapped form)
2. Creating new strategy instance
3. Initializing new storage via `init_from_list_w()`
4. Updating `w_list.strategy` and `w_list.lstorage`

The `switch_to_object_strategy()` method (lines 352-358) is the most common upgrade path.

**Sources:** [pypy/objspace/std/listobject.py:352-358]()

## Operation Delegation

`W_ListObject` delegates all operations to the current strategy through a consistent interface:

### Core Operations

| Operation | W_ListObject Method | ListStrategy Method | Description |
|-----------|---------------------|---------------------|-------------|
| Access | `getitem(index)` | `getitem(w_list, index)` | Get element at index |
| Modify | `setitem(index, w_item)` | `setitem(w_list, index, w_item)` | Set element at index |
| Append | `append(w_item)` | `append(w_list, w_item)` | Add element to end |
| Insert | `insert(index, w_item)` | `insert(w_list, index, w_item)` | Insert element at index |
| Pop | `pop(index)` | `pop(w_list, index)` | Remove and return element |
| Length | `length()` | `length(w_list)` | Get list length |
| Slice | `getslice(start, stop, step, length)` | `getslice(...)` | Get slice of list |
| Extend | `extend(w_iterable)` | `extend(w_list, w_iterable)` | Extend list from iterable |

**Sources:** [pypy/objspace/std/listobject.py:414-534]()

### Specialized Fast Paths

Several operations have optimized code paths for specific strategies:

1. **Fast iteration**: `getitems_fixedsize()` and `getitems_unroll()` return fixed-size lists for JIT unrolling
2. **Bulk access**: `getitems_int()`, `getitems_float()`, `getitems_bytes()`, `getitems_ascii()` return unwrapped lists when possible
3. **Fast comparison**: `list_eq()` uses JIT drivers and unrolls small lists
4. **Fast find/count**: Uses type-specialized comparisons for homogeneous strategies

**Sources:** [pypy/objspace/std/listobject.py:443-480](), [pypy/objspace/std/listobject.py:242-289](), [pypy/objspace/std/listobject.py:926-977]()

### JIT Integration

List operations integrate with PyPy's JIT through multiple mechanisms:

#### JIT Drivers

Three main JIT drivers specialize list operations:

1. **_do_extend_jitdriver** (lines 158-162): Optimizes `extend()` from iterables
   - Greens: `strategy_type`, `greenkey` (iterator type)
   - Reds: iteration state
   
2. **listrepr_jitdriver** (lines 186-190): Optimizes `repr()` generation
   - Greens: `strategy_type`, `typ` (element type)
   - Specializes on both list strategy and element type
   
3. **listeq_jitdriver** (lines 236-240): Optimizes equality comparison
   - Greens: `strategy_type1`, `strategy_type2`, `typ`
   - Specializes on both strategies and element types

**Sources:** [pypy/objspace/std/listobject.py:158-162](), [pypy/objspace/std/listobject.py:186-190](), [pypy/objspace/std/listobject.py:236-240]()

#### Unrolling Heuristics

Small lists benefit from loop unrolling:

```python
@jit.look_inside_iff(lambda w_list1, space, w_list2:
        jit.loop_unrolling_heuristic(w_list1.getitems(), 
                                     w_list1.length(), 
                                     UNROLL_CUTOFF))
```

The `UNROLL_CUTOFF` (line 44) is set to 5, meaning lists with ≤5 elements get fully unrolled in JIT traces.

**Sources:** [pypy/objspace/std/listobject.py:44](), [pypy/objspace/std/listobject.py:225-226]()

#### Strategy Virtualization

The JIT can virtualize lists when:
1. The strategy is constant across the trace
2. The list doesn't escape the trace
3. All accesses are within trace scope

Specialized strategies enable better virtualization because unwrapped storage allows the JIT to eliminate allocation entirely and operate directly on primitive values.

**Sources:** [pypy/objspace/std/listobject.py:304-307]()

## Range Optimization

Range-like lists receive special treatment through `make_range_list()`:

```python
def make_range_list(space, start, step, length):
    if length <= 0:
        strategy = space.fromcache(EmptyListStrategy)
        storage = strategy.erase(None)
    elif start == 0 and step == 1:
        strategy = space.fromcache(SimpleRangeListStrategy)
        storage = strategy.erase((length,))
    else:
        strategy = space.fromcache(RangeListStrategy)
        storage = strategy.erase((start, step, length))
    return W_ListObject.from_storage_and_strategy(space, storage, strategy)
```

**Sources:** [pypy/objspace/std/listobject.py:47-57]()

### RangeListStrategy Operations

The strategy computes values lazily:

- `getitem(i)`: Returns `start + i * step` (wrapped)
- `length()`: Returns stored `length`
- `pop(0)`: Adjusts to `(start + step, step, length - 1)` and remains a range
- `pop(length-1)`: Adjusts to `(start, step, length - 1)` and remains a range
- `pop(middle)`: Degrades to `IntegerListStrategy`

Overflow handling: When arithmetic operations would overflow, the strategy degrades to `IntegerListStrategy`.

**Sources:** [pypy/objspace/std/test/test_liststrategies.py:388-533]()

### SimpleRangeListStrategy Optimizations

`SimpleRangeListStrategy` is even more efficient for `range(n)`:

- Storage: Single integer `(length,)`
- `getitem(i)`: Returns `i` (wrapped)
- `contains(w_item)`: Fast check if `0 <= item < length`
- `sort()`: No-op (already sorted)

**Sources:** [pypy/objspace/std/test/test_liststrategies.py:417-481]()

## Example: Strategy Transitions

Consider this Python code:

```python
l = []                    # EmptyListStrategy
l.append(1)               # -> IntegerListStrategy
l.append(2)               # IntegerListStrategy (unchanged)
l.append(3.5)             # -> IntOrFloatListStrategy
l.append("hello")         # -> ObjectListStrategy
```

Internally:

1. `[]`: `lstorage = erase(None)`, `strategy = EmptyListStrategy`
2. `append(1)`: Calls `EmptyListStrategy.switch_to_correct_strategy()` → `IntegerListStrategy`, `lstorage = erase([1])`
3. `append(2)`: Stays `IntegerListStrategy`, `lstorage = erase([1, 2])`
4. `append(3.5)`: Detects float, switches to `IntOrFloatListStrategy`, converts storage to packed format
5. `append("hello")`: Incompatible with `IntOrFloatListStrategy`, switches to `ObjectListStrategy`, wraps all values

**Sources:** [pypy/objspace/std/listobject.py:1172-1190](), [pypy/objspace/std/test/test_liststrategies.py:57-93]()

---

# Page: Dictionary and Set Objects

# Dictionary and Set Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/objspace/std/callmethod.py](pypy/objspace/std/callmethod.py)
- [pypy/objspace/std/celldict.py](pypy/objspace/std/celldict.py)
- [pypy/objspace/std/dictmultiobject.py](pypy/objspace/std/dictmultiobject.py)
- [pypy/objspace/std/dictproxyobject.py](pypy/objspace/std/dictproxyobject.py)
- [pypy/objspace/std/kwargsdict.py](pypy/objspace/std/kwargsdict.py)
- [pypy/objspace/std/mapdict.py](pypy/objspace/std/mapdict.py)
- [pypy/objspace/std/setobject.py](pypy/objspace/std/setobject.py)
- [pypy/objspace/std/test/test_celldict.py](pypy/objspace/std/test/test_celldict.py)
- [pypy/objspace/std/test/test_dictmultiobject.py](pypy/objspace/std/test/test_dictmultiobject.py)
- [pypy/objspace/std/test/test_dictproxy.py](pypy/objspace/std/test/test_dictproxy.py)
- [pypy/objspace/std/test/test_kwargsdict.py](pypy/objspace/std/test/test_kwargsdict.py)
- [pypy/objspace/std/test/test_mapdict.py](pypy/objspace/std/test/test_mapdict.py)
- [pypy/objspace/std/test/test_setobject.py](pypy/objspace/std/test/test_setobject.py)
- [pypy/objspace/std/test/test_setstrategies.py](pypy/objspace/std/test/test_setstrategies.py)

</details>



This page explains how PyPy implements Python's `dict`, `set`, and `frozenset` types using the strategy pattern for optimized storage. The strategy pattern allows PyPy to dynamically switch between specialized storage representations based on the actual types of keys and elements being stored, enabling significant performance improvements for common cases.

For information about list implementations, see [2.3.1](#2.3.1). For string type implementations, see [2.3.3](#2.3.3). For the MapDict system used for instance attributes, additional details can be found in this document under the MapDict section.

## Core Dictionary Classes

PyPy's dictionary implementation is based on a hierarchy of classes that separate the dictionary interface from the underlying storage strategy.

```mermaid
graph TB
    W_Root["W_Root<br/>(base for all wrapped objects)"]
    W_DictMultiObject["W_DictMultiObject<br/>(abstract base class)"]
    W_DictObject["W_DictObject<br/>(regular dict)"]
    W_ModuleDictObject["W_ModuleDictObject<br/>(module __dict__)"]
    DictStrategy["DictStrategy<br/>(abstract strategy)"]
    
    W_Root --> W_DictMultiObject
    W_DictMultiObject --> W_DictObject
    W_DictMultiObject --> W_ModuleDictObject
    
    W_DictObject -->|"uses"| DictStrategy
    W_ModuleDictObject -->|"uses"| DictStrategy
    
    subgraph "Storage Strategies"
        EmptyDictStrategy["EmptyDictStrategy"]
        BytesDictStrategy["BytesDictStrategy<br/>(byte string keys)"]
        UnicodeDictStrategy["UnicodeDictStrategy<br/>(unicode keys)"]
        IntDictStrategy["IntDictStrategy<br/>(integer keys)"]
        ObjectDictStrategy["ObjectDictStrategy<br/>(mixed/object keys)"]
        IdentityDictStrategy["IdentityDictStrategy<br/>(identity-based)"]
        MapDictStrategy["MapDictStrategy<br/>(instance attributes)"]
        ModuleDictStrategy["ModuleDictStrategy<br/>(module globals)"]
    end
    
    DictStrategy --> EmptyDictStrategy
    DictStrategy --> BytesDictStrategy
    DictStrategy --> UnicodeDictStrategy
    DictStrategy --> IntDictStrategy
    DictStrategy --> ObjectDictStrategy
    DictStrategy --> IdentityDictStrategy
    DictStrategy --> MapDictStrategy
    DictStrategy --> ModuleDictStrategy
```

**Sources:** [pypy/objspace/std/dictmultiobject.py:45-89](), [pypy/objspace/std/dictmultiobject.py:354-384](), [pypy/objspace/std/dictmultiobject.py:506-689]()

### W_DictMultiObject and W_DictObject

`W_DictMultiObject` is the abstract base class that defines the dictionary interface at [pypy/objspace/std/dictmultiobject.py:45-353](). It stores the object space reference and `dstorage` (erased storage), and delegates all operations to a `DictStrategy` object. Key methods include:
- `get_strategy()` / `set_strategy()`: Access the current strategy
- `getitem()`, `setitem()`, `delitem()`: Item access operations
- `length()`: Dictionary size
- `iterkeys()`, `itervalues()`, `iteritems()`: Create iterators

The static method `allocate_and_init_instance()` at [pypy/objspace/std/dictmultiobject.py:56-89]() creates dictionary instances with the appropriate initial strategy based on usage context (module dict, instance dict, kwargs dict, or regular dict).

`W_DictObject` at [pypy/objspace/std/dictmultiobject.py:354-367]() is the concrete implementation for regular dictionaries, storing the strategy in the `dstrategy` field. `W_ModuleDictObject` at [pypy/objspace/std/dictmultiobject.py:369-392]() is a specialized variant for module dictionaries that stores the strategy as a quasi-immutable field (`mstrategy`) to enable better JIT optimization.

**Sources:** [pypy/objspace/std/dictmultiobject.py:45-106](), [pypy/objspace/std/dictmultiobject.py:354-367](), [pypy/objspace/std/dictmultiobject.py:369-392]()

### Dictionary Strategy Pattern

The strategy pattern implementation consists of a base `DictStrategy` class and multiple concrete strategies. Each strategy handles a specific storage representation optimized for particular key types:

| Strategy | Description | Storage Type | Use Case |
|----------|-------------|--------------|----------|
| `EmptyDictStrategy` | Empty dictionaries | None | Initial state of new dicts |
| `BytesDictStrategy` | Byte string keys | `r_dict(str, W_Root)` | String-keyed dicts (Python 2 str) |
| `UnicodeDictStrategy` | Unicode string keys | `r_dict(unicode, W_Root)` | String-keyed dicts (Python 3 str) |
| `IntDictStrategy` | Integer keys | `r_dict(int, W_Root)` | Integer-keyed dicts |
| `ObjectDictStrategy` | Mixed/object keys | `r_dict(W_Root, W_Root)` | General-purpose fallback |
| `IdentityDictStrategy` | Identity-based comparison | `r_dict(W_Root, W_Root)` | Keys compared by identity |
| `MapDictStrategy` | Instance attributes | See MapDict section | Instance `__dict__` |
| `ModuleDictStrategy` | Module globals | `dict(str, cell)` | Module `__dict__` |
| `KwargsDictStrategy` | Keyword arguments | `(list[str], list[W_Root])` | Function `**kwargs` |

**Sources:** [pypy/objspace/std/dictmultiobject.py:506-721](), [pypy/objspace/std/dictmultiobject.py:724-845]()

## Dictionary Strategy Switching

Strategies automatically switch when operations require a more general representation. The following diagram shows the typical strategy transitions:

```mermaid
graph TB
    Empty["EmptyDictStrategy"]
    Bytes["BytesDictStrategy"]
    Unicode["UnicodeDictStrategy"]
    Int["IntDictStrategy"]
    Identity["IdentityDictStrategy"]
    Object["ObjectDictStrategy"]
    
    Empty -->|"setitem with<br/>byte string key"| Bytes
    Empty -->|"setitem with<br/>unicode key"| Unicode
    Empty -->|"setitem with<br/>int key"| Int
    Empty -->|"setitem with<br/>identity type"| Identity
    Empty -->|"setitem with<br/>other type"| Object
    
    Bytes -->|"setitem with<br/>non-string key"| Object
    Unicode -->|"setitem with<br/>non-unicode key"| Object
    Int -->|"setitem with<br/>non-int key"| Object
    Identity -->|"setitem with<br/>wrong type"| Object
```

**Sources:** [pypy/objspace/std/dictmultiobject.py:732-776]()

### Strategy Selection Logic

The `EmptyDictStrategy.switch_to_correct_strategy()` method at [pypy/objspace/std/dictmultiobject.py:732-746]() selects the appropriate specialized strategy based on the key type:

1. **Type Check**: Examines `type(w_key)` of the first key being inserted
2. **String Keys**: Calls `switch_to_bytes_strategy()` for `space.StringObjectCls` or `switch_to_unicode_strategy()` for `space.UnicodeObjectCls`
3. **Integer Keys**: Calls `switch_to_int_strategy()` if `space.is_w(w_type, space.w_int)`
4. **Identity Comparison**: Calls `switch_to_identity_strategy()` if `w_type.compares_by_identity()`
5. **Fallback**: Calls `switch_to_object_strategy()` for all other cases

Each switch method at [pypy/objspace/std/dictmultiobject.py:747-776]() creates the target strategy, gets empty storage, and updates the dictionary's `strategy` and `dstorage` fields.

Once specialized, a strategy switches to `ObjectDictStrategy` when `setitem()`, `getitem()`, or other operations encounter an incompatible key type. The switch is triggered by calling the current strategy's `switch_to_object_strategy()` method.

**Sources:** [pypy/objspace/std/dictmultiobject.py:732-776]()

### Method Indirection

The `W_DictMultiObject` class uses a method indirection pattern to delegate operations to strategies. The function `_add_indirections()` at [pypy/objspace/std/dictmultiobject.py:396-413]() dynamically creates methods on `W_DictMultiObject` that forward to strategy methods:

```python
dict_methods = "getitem getitem_str setitem setdefault \
                popitem delitem clear copy \
                length w_keys values items \
                iterkeys itervalues iteritems \
                listview_bytes listview_ascii listview_int \
                view_as_kwargs".split()

def make_method(method):
    def f(self, *args):
        return getattr(self.get_strategy(), method)(self, *args)
    f.func_name = method
    return f
```

This allows the dictionary to call `w_dict.getitem(w_key)` which automatically delegates to `w_dict.get_strategy().getitem(w_dict, w_key)`. Each indirection method retrieves the current strategy and forwards the call with the dictionary instance as the first argument.

**Sources:** [pypy/objspace/std/dictmultiobject.py:396-413]()

## MapDictStrategy for Instance Attributes

`MapDictStrategy` is a specialized strategy for instance `__dict__` attributes that uses attribute maps to optimize memory usage and enable JIT optimizations.

### Attribute Maps and Terminators

Instead of storing attributes in a dictionary per instance, MapDict uses a shared attribute map structure defined by the `AbstractAttribute` class hierarchy at [pypy/objspace/std/mapdict.py:39-256]():

```mermaid
graph LR
    Instance1["Instance 1<br/>storage: [value_a, value_b]"]
    Instance2["Instance 2<br/>storage: [value_a, value_b]"]
    
    Map["PlainAttribute 'b'<br/>storageindex=1"]
    Map2["PlainAttribute 'a'<br/>storageindex=0"]
    Term["DictTerminator<br/>(class reference)"]
    
    Instance1 -->|"map"| Map
    Instance2 -->|"map"| Map
    Map -->|"back"| Map2
    Map2 -->|"back"| Term
```

Each `PlainAttribute` node at [pypy/objspace/std/mapdict.py:368-467]() in the map chain represents one attribute with:
- `name`: The attribute name (immutable field)
- `attrkind`: Distinguishes DICT (instance `__dict__`), SPECIAL (e.g., `__weakref__`), or SLOTS_STARTING_FROM (slot attributes)
- `storageindex`: Index in the instance's storage array
- `back`: Link to the previous attribute in the chain
- `ever_mutated`: Flag tracking whether the attribute was ever modified (for JIT optimization)
- `order`: Insertion order for map sharing

The chain terminates at a `Terminator` object at [pypy/objspace/std/mapdict.py:258-303]() that holds the class reference (`w_cls`). Subclasses include `DictTerminator`, `NoDictTerminator` (for `__slots__` classes), and `DevolvedDictTerminator` (for dicts that switched to regular dict storage).

**Sources:** [pypy/objspace/std/mapdict.py:39-256](), [pypy/objspace/std/mapdict.py:258-367](), [pypy/objspace/std/mapdict.py:368-467]()

### Map Sharing and Reordering

Multiple instances of the same class share attribute maps when they have the same attributes in any order. The `_reorder_and_add()` method at [pypy/objspace/std/mapdict.py:184-241]() implements the reordering algorithm to ensure map sharing:

1. **Insertion**: When adding attribute `name` to an instance with map `M`, call `add_attr()`
2. **Search**: `_find_branch_to_move_into()` at [pypy/objspace/std/mapdict.py:156-178]() walks up the map chain checking each node's `cache_attrs` to find if any ancestor already has `name` as a child
3. **Reorder**: If found, temporarily remove attributes from `M` down to that point (storing them in a stack), switch to the branch with `name` via `_switch_map_and_write_storage()`, then recursively re-add the removed attributes
4. **Result**: Instances with the same attributes end up with the same map, regardless of insertion order

The algorithm uses cached attribute holders at [pypy/objspace/std/mapdict.py:599-623]() to avoid recreating map nodes. The `CachedAttributeHolder` stores potential child attributes and their order numbers to enable efficient branching.

**Sources:** [pypy/objspace/std/mapdict.py:156-241](), [pypy/objspace/std/mapdict.py:599-623]()

### Attribute Caching

MapDict uses a cache (`MapAttrCache`) to speed up attribute lookups. The cache maps `(map_object, attribute_name, attrkind)` tuples to `PlainAttribute` nodes. This avoids walking the chain on every lookup.

**Sources:** [pypy/objspace/std/mapdict.py:74-110](), [pypy/objspace/std/mapdict.py:625-647]()

### Unboxed Storage

For type-stable numeric attributes, MapDict can store unboxed integers or floats in arrays rather than wrapped objects:

```mermaid
graph TB
    Instance["Instance<br/>storage[0]: erase_item(w_value_a)<br/>storage[1]: erase_unboxed([42, 3.14])"]
    
    Map1["UnboxedPlainAttribute 'y'<br/>storageindex=1, listindex=1<br/>typ=FloatObjectCls"]
    Map2["UnboxedPlainAttribute 'x'<br/>storageindex=1, listindex=0<br/>typ=IntObjectCls"]
    Map3["PlainAttribute 'a'<br/>storageindex=0"]
    
    Instance -->|"map"| Map1
    Map1 -->|"back"| Map2
    Map2 -->|"back"| Map3
```

When a type-stable numeric attribute is detected, an `UnboxedPlainAttribute` is used instead of `PlainAttribute`. The unboxed values are stored in a list at a single storage index.

**Sources:** [pypy/objspace/std/mapdict.py:469-597](), [pypy/objspace/std/mapdict.py:23-24]()

## ModuleDictStrategy for Module Globals

`ModuleDictStrategy` optimizes module global variable access using cells and version tags.

### Cells and Version Tags

Module dictionaries use a two-level indirection:
- **Direct Values**: Simple values stored directly (no cell)
- **Mutable Cells**: Frequently mutated values wrapped in `MutableCell` objects
- **Version Tag**: A quasi-immutable version tag that changes when the dictionary structure changes

```mermaid
graph LR
    ModuleDict["Module __dict__<br/>ModuleDictStrategy"]
    Storage["storage: dict[str, cell]"]
    
    ModuleDict --> Storage
    
    Storage -->|"key: 'CONST'"| DirectValue["w_value<br/>(no cell)"]
    Storage -->|"key: 'var'"| Cell["ObjectMutableCell<br/>w_value"]
    
    ModuleDict -.->|"version tag"| VersionTag["VersionTag<br/>(for cache invalidation)"]
```

When a value is written once, it's stored directly. On the second write to the same key, a `MutableCell` is created to reduce version tag changes.

**Sources:** [pypy/objspace/std/celldict.py:27-93](), [pypy/objspace/std/typeobject.py:16-43]()

### Global Variable Caching

`ModuleDictStrategy` provides `get_global_cache()` which returns a `GlobalCache` object. This cache integrates with the bytecode interpreter for fast global lookups:

1. **Cache Lookup**: Check if global is in module dict cache
2. **Builtin Fallback**: If not found, check builtin dict cache
3. **Version Validation**: Caches are invalidated when version tags change

The JIT can eliminate cache checks when the version tag is constant.

**Sources:** [pypy/objspace/std/celldict.py:199-226](), [pypy/objspace/std/celldict.py:232-294]()

## Core Set Classes

PyPy's set implementation mirrors the dictionary structure with a strategy pattern:

```mermaid
graph TB
    W_Root2["W_Root"]
    W_BaseSetObject["W_BaseSetObject<br/>(abstract base class)"]
    W_SetObject["W_SetObject<br/>(mutable set)"]
    W_FrozensetObject["W_FrozensetObject<br/>(immutable frozenset)"]
    SetStrategy["SetStrategy<br/>(abstract strategy)"]
    
    W_Root2 --> W_BaseSetObject
    W_BaseSetObject --> W_SetObject
    W_BaseSetObject --> W_FrozensetObject
    
    W_SetObject -->|"uses"| SetStrategy
    W_FrozensetObject -->|"uses"| SetStrategy
    
    subgraph "Set Storage Strategies"
        EmptySetStrategy["EmptySetStrategy"]
        IntegerSetStrategy["IntegerSetStrategy<br/>(integer elements)"]
        BytesSetStrategy["BytesSetStrategy<br/>(byte string elements)"]
        AsciiSetStrategy["AsciiSetStrategy<br/>(ASCII unicode elements)"]
        ObjectSetStrategy["ObjectSetStrategy<br/>(mixed/object elements)"]
        IdentitySetStrategy["IdentitySetStrategy<br/>(identity-based)"]
    end
    
    SetStrategy --> EmptySetStrategy
    SetStrategy --> IntegerSetStrategy
    SetStrategy --> BytesSetStrategy
    SetStrategy --> AsciiSetStrategy
    SetStrategy --> ObjectSetStrategy
    SetStrategy --> IdentitySetStrategy
```

**Sources:** [pypy/objspace/std/setobject.py:21-157](), [pypy/objspace/std/setobject.py:410-533](), [pypy/objspace/std/setobject.py:596-708]()

### W_BaseSetObject

`W_BaseSetObject` provides the common interface for both sets and frozensets. It stores:
- `strategy`: The current `SetStrategy` instance
- `sstorage`: Erased storage managed by the strategy

The class delegates operations like `add()`, `remove()`, `has_key()`, `length()`, etc. to the strategy.

**Sources:** [pypy/objspace/std/setobject.py:21-157]()

### W_SetObject and W_FrozensetObject

`W_SetObject` adds mutating operations (`add`, `discard`, `clear`, `update`, etc.) to the base set interface. `W_FrozensetObject` is immutable and implements `__hash__()` to allow frozensets to be used as dictionary keys or set elements.

Frozensets with length 0 are unique-ified for memory efficiency - all empty frozensets share the same identity.

**Sources:** [pypy/objspace/std/setobject.py:410-533](), [pypy/objspace/std/setobject.py:596-708]()

## Set Strategy Pattern

Set strategies follow the same pattern as dictionary strategies but operate on elements rather than key-value pairs:

### Set Strategy Types

| Strategy | Description | Storage Type | Use Case |
|----------|-------------|--------------|----------|
| `EmptySetStrategy` | Empty sets | None | Initial state |
| `IntegerSetStrategy` | Integer elements | `r_dict(int, None)` | Sets of integers |
| `BytesSetStrategy` | Byte string elements | `r_dict(str, None)` | Sets of byte strings |
| `AsciiSetStrategy` | ASCII unicode elements | `r_dict(str, None)` | Sets of ASCII strings |
| `ObjectSetStrategy` | Mixed/object elements | `r_dict(W_Root, None)` | General-purpose |
| `IdentitySetStrategy` | Identity-based comparison | `r_dict(W_Root, None)` | Identity sets |

**Sources:** [pypy/objspace/std/setobject.py:712-803](), [pypy/objspace/std/setobject.py:805-898](), [pypy/objspace/std/setobject.py:900-1039]()

### Set Strategy Switching

Similar to dictionaries, set strategies switch to `ObjectSetStrategy` when encountering incompatible element types:

```mermaid
graph TB
    EmptySet["EmptySetStrategy"]
    Integer["IntegerSetStrategy"]
    Bytes["BytesSetStrategy"]
    Ascii["AsciiSetStrategy"]
    Identity["IdentitySetStrategy"]
    ObjectSet["ObjectSetStrategy"]
    
    EmptySet -->|"add W_IntObject"| Integer
    EmptySet -->|"add W_BytesObject"| Bytes
    EmptySet -->|"add ASCII W_UnicodeObject"| Ascii
    EmptySet -->|"add identity type"| Identity
    EmptySet -->|"add other type"| ObjectSet
    
    Integer -->|"add non-int"| ObjectSet
    Bytes -->|"add non-bytes"| ObjectSet
    Ascii -->|"add non-ASCII"| ObjectSet
    Identity -->|"add wrong type"| ObjectSet
```

**Sources:** [pypy/objspace/std/setobject.py:827-840]()

### AbstractUnwrappedSetStrategy

Specialized set strategies inherit from `AbstractUnwrappedSetStrategy`, which provides common functionality for strategies that store unwrapped (non-boxed) elements:

- `is_correct_type()`: Check if an element matches the strategy's type
- `unwrap()`: Convert wrapped element to unwrapped representation
- `wrap()`: Convert unwrapped element to wrapped representation
- `get_storage_from_list()`: Initialize storage from a list of elements

This mixin handles storage creation, copying, and element conversion, leaving only type-specific logic to concrete strategies.

**Sources:** [pypy/objspace/std/setobject.py:900-1039]()

## Storage and Iteration

### Dictionary Storage

Dictionary strategies use `rerased` pairs to type-erase storage while maintaining type safety:

```python
erase, unerase = rerased.new_erasing_pair("bytes")
```

Each strategy has its own `erase`/`unerase` pair. Storage is accessed via `strategy.unerase(w_dict.dstorage)` which returns the typed dictionary.

**Sources:** [pypy/objspace/std/dictmultiobject.py:1-7]()

### Set Storage

Set strategies also use erased storage. Since sets don't need values, they store `r_dict(key_type, None)` where the value is always `None`:

```python
setdata = self.get_empty_dict()
for w_item in list_w:
    setdata[self.unwrap(w_item)] = None
return self.erase(setdata)
```

**Sources:** [pypy/objspace/std/setobject.py:917-921]()

### Iterator Implementation

Both dictionaries and sets provide iterator implementations for keys, values, and items. Iterators are created using factory functions:

```mermaid
graph LR
    Dict["W_DictMultiObject"]
    Strategy["DictStrategy"]
    Iterator["DictMultiIterKeysObject"]
    
    Dict -->|"descr_iterkeys()"| Strategy
    Strategy -->|"iterkeys()"| ImplIterator["IteratorImplementation"]
    ImplIterator -->|"wrapped in"| Iterator
    
    Iterator -->|"next_key()"| ImplIterator
    ImplIterator -->|"returns"| Key["w_key or None"]
```

The `create_iterator_classes()` function generates iterator wrapper classes for each strategy type, creating `W_DictMultiIterKeysObject`, `W_DictMultiIterValuesObject`, and `W_DictMultiIterItemsObject`.

**Sources:** [pypy/objspace/std/dictmultiobject.py:847-976]()

### Optimized List Views

Strategies provide `listview_bytes()`, `listview_ascii()`, and `listview_int()` methods that return unwrapped lists when the strategy stores homogeneous data. This enables efficient operations on dictionary keys and set elements without wrapping/unwrapping overhead.

**Sources:** [pypy/objspace/std/dictmultiobject.py:598-605](), [pypy/objspace/std/setobject.py:85-95]()

## Special Dictionary Strategies

### KwargsDictStrategy

`KwargsDictStrategy` optimizes dictionaries created from `**kwargs` in function calls. It stores keys and values in parallel lists rather than a hash table, which is faster for small dictionaries with known string keys:

```python
storage = (["key1", "key2", "key3"], [value1, value2, value3])
```

Linear search is acceptable because kwargs dictionaries are typically small. When the dictionary grows beyond 16 entries, it switches to `BytesDictStrategy`.

**Sources:** [pypy/objspace/std/kwargsdict.py:29-166]()

### EmptyKwargsDictStrategy

A variant of `EmptyDictStrategy` that switches to `KwargsDictStrategy` instead of `BytesDictStrategy` when the first string key is inserted. This ensures kwargs dictionaries start with the optimized representation.

**Sources:** [pypy/objspace/std/kwargsdict.py:17-27]()

## Summary Table: Strategy Characteristics

| Feature | Dict Strategies | Set Strategies |
|---------|----------------|----------------|
| Base class | `DictStrategy` | `SetStrategy` |
| Storage | `r_dict(key, value)` | `r_dict(element, None)` |
| Empty strategy | `EmptyDictStrategy` | `EmptySetStrategy` |
| String-optimized | `BytesDictStrategy`, `UnicodeDictStrategy` | `BytesSetStrategy`, `AsciiSetStrategy` |
| Integer-optimized | `IntDictStrategy` | `IntegerSetStrategy` |
| Fallback | `ObjectDictStrategy` | `ObjectSetStrategy` |
| Special strategies | `MapDictStrategy`, `ModuleDictStrategy`, `KwargsDictStrategy` | `IdentitySetStrategy` |
| Switching trigger | Incompatible key type | Incompatible element type |
| Memory optimization | Shared maps (MapDict), cells (ModuleDict) | N/A |

**Sources:** [pypy/objspace/std/dictmultiobject.py:506-721](), [pypy/objspace/std/setobject.py:712-1539]()

---

# Page: String and Unicode Types

# String and Unicode Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TODO](TODO)
- [pypy/interpreter/pyparser/parsestring.py](pypy/interpreter/pyparser/parsestring.py)
- [pypy/interpreter/pyparser/test/test_parsestring.py](pypy/interpreter/pyparser/test/test_parsestring.py)
- [pypy/interpreter/test/test_unicodehelper.py](pypy/interpreter/test/test_unicodehelper.py)
- [pypy/interpreter/unicodehelper.py](pypy/interpreter/unicodehelper.py)
- [pypy/interpreter/unicodehelper_win32.py](pypy/interpreter/unicodehelper_win32.py)
- [pypy/module/__pypy__/interp_builders.py](pypy/module/__pypy__/interp_builders.py)
- [pypy/module/__pypy__/interp_identitydict.py](pypy/module/__pypy__/interp_identitydict.py)
- [pypy/module/__pypy__/interp_os.py](pypy/module/__pypy__/interp_os.py)
- [pypy/module/__pypy__/test/test_builders.py](pypy/module/__pypy__/test/test_builders.py)
- [pypy/module/__pypy__/test/test_identitydict.py](pypy/module/__pypy__/test/test_identitydict.py)
- [pypy/module/__pypy__/test/test_os.py](pypy/module/__pypy__/test/test_os.py)
- [pypy/module/_cffi_backend/test/test_wchar_helper.py](pypy/module/_cffi_backend/test/test_wchar_helper.py)
- [pypy/module/_codecs/__init__.py](pypy/module/_codecs/__init__.py)
- [pypy/module/_codecs/interp_codecs.py](pypy/module/_codecs/interp_codecs.py)
- [pypy/module/_codecs/test/test_codecs.py](pypy/module/_codecs/test/test_codecs.py)
- [pypy/objspace/std/bytearrayobject.py](pypy/objspace/std/bytearrayobject.py)
- [pypy/objspace/std/bytesobject.py](pypy/objspace/std/bytesobject.py)
- [pypy/objspace/std/stringmethods.py](pypy/objspace/std/stringmethods.py)
- [pypy/objspace/std/test/test_bytesobject.py](pypy/objspace/std/test/test_bytesobject.py)
- [pypy/objspace/std/test/test_unicodeobject.py](pypy/objspace/std/test/test_unicodeobject.py)
- [pypy/objspace/std/unicodeobject.py](pypy/objspace/std/unicodeobject.py)
- [rpython/rlib/runicode.py](rpython/rlib/runicode.py)
- [rpython/rlib/rutf8.py](rpython/rlib/rutf8.py)
- [rpython/rlib/test/test_runicode.py](rpython/rlib/test/test_runicode.py)
- [rpython/rlib/test/test_rutf8.py](rpython/rlib/test/test_rutf8.py)

</details>



This document describes PyPy's implementation of Python's built-in string types: `str` (bytes), `unicode`, and `bytearray`. It covers the internal representation, type hierarchy, shared operations, and the codec system for encoding/decoding between different character encodings.

For information about numeric types and arbitrary precision arithmetic, see [Numeric Types and Arbitrary Precision Arithmetic](#2.4.4). For dictionary and set objects, see [Dictionary and Set Objects](#2.4.2).

## Type Hierarchy and Core Classes

PyPy implements three string-like types that share common functionality through mixins and inheritance:

```mermaid
graph TB
    W_Root["W_Root<br/>(base object)"]
    W_AbstractBytesObject["W_AbstractBytesObject<br/>exact_class_applevel_name='str'"]
    W_BytesObject["W_BytesObject<br/>_immutable_fields_=['_value']<br/>_value: str"]
    W_UnicodeObject["W_UnicodeObject<br/>_immutable_fields_=['_utf8', '_length']<br/>_utf8: str<br/>_length: int<br/>_index_storage"]
    W_BytearrayObject["W_BytearrayObject<br/>_data: list[char]<br/>_offset: int"]
    StringMethods["StringMethods<br/>(mixin)"]
    
    W_Root --> W_AbstractBytesObject
    W_Root --> W_UnicodeObject
    W_Root --> W_BytearrayObject
    
    W_AbstractBytesObject --> W_BytesObject
    
    StringMethods -.->|"import_from_mixin"| W_BytesObject
    StringMethods -.->|"import_from_mixin"| W_UnicodeObject
    StringMethods -.->|"import_from_mixin"| W_BytearrayObject
```

**Sources:** [pypy/objspace/std/bytesobject.py:25-27](), [pypy/objspace/std/unicodeobject.py:49-59](), [pypy/objspace/std/bytearrayobject.py:26-37](), [pypy/objspace/std/stringmethods.py:16]()

### W_BytesObject

`W_BytesObject` represents immutable byte strings (Python 2 `str` type). It stores the actual byte string in the `_value` field:

| Field | Type | Purpose |
|-------|------|---------|
| `_value` | `str` (RPython) | The actual byte string content |

Key methods:
- `str_w(space)` - unwrap to RPython string at [pypy/objspace/std/bytesobject.py:454-455]()
- `buffer_w(space, flags)` - provide buffer interface at [pypy/objspace/std/bytesobject.py:460-462]()

**Sources:** [pypy/objspace/std/bytesobject.py:439-446]()

### W_UnicodeObject

`W_UnicodeObject` represents immutable unicode strings using **UTF-8 internal encoding**. This is a key optimization in PyPy:

| Field | Type | Purpose |
|-------|------|---------|
| `_utf8` | `str` (RPython) | UTF-8 encoded representation |
| `_length` | `int` | Number of unicode codepoints (not bytes) |
| `_index_storage` | `rutf8.Utf8IndexStorage` | Optional index for fast random access |

The UTF-8 representation means that ASCII strings have the same memory representation as byte strings, but non-ASCII characters use 2-4 bytes per character.

**Sources:** [pypy/objspace/std/unicodeobject.py:49-59]()

### W_BytearrayObject

`W_BytearrayObject` represents mutable byte arrays. It uses a resizable list for efficient mutation:

| Field | Type | Purpose |
|-------|------|---------|
| `_data` | `list[char]` | Resizable list supporting raw pointer access |
| `_offset` | `int` | Offset for efficient deletion from start |

The `_offset` field enables efficient `del x[0]` operations by incrementing the offset instead of shifting the entire list.

**Sources:** [pypy/objspace/std/bytearrayobject.py:26-43]()

## UTF-8 Internal Representation

### Design Rationale

PyPy uses UTF-8 as the internal representation for unicode strings, unlike CPython 2.x (which uses UCS-2/UCS-4) and CPython 3.3+ (which uses flexible representation). This design provides:

1. **Memory efficiency** - ASCII strings use 1 byte per character
2. **Compatibility** - Direct mapping to/from UTF-8 encoded data
3. **Performance** - No conversion needed for I/O operations

```mermaid
graph LR
    subgraph "Unicode String u'Hello äöü'"
        UnicodeStr["W_UnicodeObject"]
        UTF8["_utf8='Hello \\xc3\\xa4\\xc3\\xb6\\xc3\\xbc'"]
        Length["_length=9"]
        Index["_index_storage=null_storage()"]
    end
    
    UnicodeStr --> UTF8
    UnicodeStr --> Length
    UnicodeStr --> Index
    
    subgraph "ASCII Subset u'Hello'"
        ASCIIStr["W_UnicodeObject"]
        ASCIIU8["_utf8='Hello'"]
        ASCIILen["_length=5"]
    end
    
    ASCIIStr --> ASCIIU8
    ASCIIStr --> ASCIILen
    
    Note1["1 byte = 1 char<br/>for ASCII"]
    Note2["Variable length<br/>2-4 bytes for<br/>non-ASCII"]
    
    ASCIIU8 -.-> Note1
    UTF8 -.-> Note2
```

**Sources:** [pypy/objspace/std/unicodeobject.py:53-59]()

### Index Storage for Random Access

Since UTF-8 uses variable-length encoding, accessing the nth character requires traversing from the beginning. To optimize repeated random access, PyPy lazily creates an index storage:

```mermaid
graph TB
    subgraph "First Access"
        GetItem1["w_unicode._getitem_result(space, n)"]
        CheckIndex1["_index_storage == null_storage()?"]
        CreateIndex["_compute_index_storage()<br/>rutf8.create_utf8_index_storage"]
        UseIndex1["Use index to find byte position"]
        
        GetItem1 --> CheckIndex1
        CheckIndex1 -->|"Yes"| CreateIndex
        CreateIndex --> UseIndex1
        CheckIndex1 -->|"No"| UseIndex1
    end
    
    subgraph "Subsequent Access"
        GetItem2["w_unicode._getitem_result(space, m)"]
        UseIndex2["Use cached index storage"]
        
        GetItem2 --> UseIndex2
    end
    
    CreateIndex -.->|"Cached"| UseIndex2
```

The index storage uses a compact representation that stores byte positions at intervals, reducing memory overhead while maintaining O(1) average access time.

**Sources:** [pypy/objspace/std/unicodeobject.py:958-965](), [rpython/rlib/rutf8.py:1-16]()

### rutf8 Utilities

The `rpython.rlib.rutf8` module provides low-level UTF-8 manipulation functions:

| Function | Purpose | Location |
|----------|---------|----------|
| `next_codepoint_pos(code, pos)` | Get position of next character | [rpython/rlib/rutf8.py:131-150]() |
| `prev_codepoint_pos(code, pos)` | Get position of previous character | [rpython/rlib/rutf8.py:152-173]() |
| `codepoint_at_pos(code, pos)` | Get codepoint value at position | [rpython/rlib/rutf8.py:175-199]() |
| `check_utf8(s, allow_surrogates, start, end)` | Validate UTF-8 and count codepoints | [rpython/rlib/rutf8.py:238-246]() |
| `unichr_as_utf8(code, allow_surrogates)` | Encode codepoint to UTF-8 | [rpython/rlib/rutf8.py:40-61]() |

**Sources:** [rpython/rlib/rutf8.py:1-306]()

## String Methods and Operations

### StringMethods Mixin

The `StringMethods` class provides shared implementations for string operations across `W_BytesObject`, `W_UnicodeObject`, and `W_BytearrayObject`:

```mermaid
graph LR
    subgraph "Shared Operations"
        SM["StringMethods"]
        
        Search["descr_find<br/>descr_rfind<br/>descr_index<br/>descr_rindex"]
        Modify["descr_replace<br/>descr_upper<br/>descr_lower<br/>descr_title"]
        Split["descr_split<br/>descr_rsplit<br/>descr_splitlines"]
        Check["descr_startswith<br/>descr_endswith<br/>descr_contains"]
        Format["descr_center<br/>descr_ljust<br/>descr_rjust<br/>descr_zfill"]
    end
    
    SM --> Search
    SM --> Modify
    SM --> Split
    SM --> Check
    SM --> Format
    
    W_BytesObject -.->|"uses"| SM
    W_UnicodeObject -.->|"uses"| SM
    W_BytearrayObject -.->|"uses"| SM
```

**Sources:** [pypy/objspace/std/stringmethods.py:16-700]()

### Type-Specific Customization

Each string type customizes behavior by implementing abstract methods:

| Method | Purpose | Example |
|--------|---------|---------|
| `_val(space)` | Get underlying value | Returns `_value` or `_utf8` |
| `_len()` | Get length | Character count or byte count |
| `_chr(char)` | Convert single character | Type-specific conversion |
| `_new(value)` | Create new instance | Construct new string object |
| `_empty()` | Return empty instance | Singleton or new empty object |

**Sources:** [pypy/objspace/std/stringmethods.py:16-31](), [pypy/objspace/std/unicodeobject.py:145-182]()

### Unicode-Specific Methods

`W_UnicodeObject` provides additional methods for unicode operations using the `unicodedb` module:

```python
# Character classification
_isupper(ch)  -> unicodedb.isupper(ch)
_islower(ch)  -> unicodedb.islower(ch)
_isalpha(ch)  -> unicodedb.isalpha(ch)
_isdigit(ch)  -> unicodedb.isdigit(ch)
_isdecimal(ch) -> unicodedb.isdecimal(ch)

# Case conversion
descr_upper() -> unicodedb.toupper()
descr_lower() -> unicodedb.tolower()
descr_title() -> unicodedb.totitle()
```

**Sources:** [pypy/objspace/std/unicodeobject.py:183-216](), [pypy/objspace/std/unicodeobject.py:539-706]()

## Encoding and Decoding

### Codec System Architecture

PyPy's codec system provides encoding/decoding between unicode strings and byte strings:

```mermaid
graph TB
    subgraph "Codec Registry"
        CodecState["CodecState<br/>codec_search_path<br/>codec_search_cache<br/>codec_error_registry"]
        Encodings["encodings module<br/>(Python)"]
        
        CodecState -->|"imports on first use"| Encodings
    end
    
    subgraph "Encoding Pipeline"
        W_Unicode["W_UnicodeObject<br/>_utf8 string"]
        EncodeObj["encode_object(space, w_unicode,<br/>encoding, errors)"]
        EncodeFunc["encoding-specific function<br/>(e.g., utf8_encode_ascii)"]
        W_Bytes["W_BytesObject<br/>_value bytes"]
        
        W_Unicode --> EncodeObj
        EncodeObj --> EncodeFunc
        EncodeFunc --> W_Bytes
    end
    
    subgraph "Decoding Pipeline"
        W_Bytes2["W_BytesObject<br/>_value bytes"]
        DecodeObj["decode_object(space, w_bytes,<br/>encoding, errors)"]
        DecodeFunc["encoding-specific function<br/>(e.g., str_decode_utf8)"]
        W_Unicode2["W_UnicodeObject<br/>_utf8 string"]
        
        W_Bytes2 --> DecodeObj
        DecodeObj --> DecodeFunc
        DecodeFunc --> W_Unicode2
    end
    
    CodecState -.->|"provides"| EncodeFunc
    CodecState -.->|"provides"| DecodeFunc
```

**Sources:** [pypy/module/_codecs/interp_codecs.py:15-98](), [pypy/objspace/std/unicodeobject.py:1582-1687]()

### Built-in Encoding Functions

PyPy provides fast-path implementations for common encodings:

| Encoding | Encode Function | Decode Function |
|----------|----------------|----------------|
| ASCII | `utf8_encode_ascii()` | `str_decode_ascii()` |
| Latin-1 | `utf8_encode_latin_1()` | `str_decode_latin_1()` |
| UTF-8 | Direct (already UTF-8) | `str_decode_utf8()` |
| UTF-16 | `unicode_encode_utf_16()` | `str_decode_utf_16()` |
| UTF-32 | `unicode_encode_utf_32()` | `str_decode_utf_32()` |
| MBCS (Windows) | `utf8_encode_mbcs()` | `str_decode_mbcs()` |

For UTF-8, encoding from `W_UnicodeObject` to bytes is optimized since the internal representation is already UTF-8:

```python
# Fast path for UTF-8 encoding (from unicodeobject.py)
if encoding in ('utf-8', 'utf8', 'UTF-8'):
    if not rutf8.has_surrogates(utf8, 0, len(utf8)):
        # Already valid UTF-8, return directly
        return space.newbytes(utf8)
```

**Sources:** [pypy/interpreter/unicodehelper.py:191-222](), [pypy/objspace/std/unicodeobject.py:1605-1632]()

### Error Handling

The codec system supports multiple error handling strategies through the `CodecState.codec_error_registry`:

```mermaid
graph LR
    subgraph "Error Handlers"
        Strict["strict<br/>Raise exception"]
        Ignore["ignore<br/>Skip invalid bytes"]
        Replace["replace<br/>Use replacement char"]
        XMLRef["xmlcharrefreplace<br/>Use XML entities"]
        Backslash["backslashreplace<br/>Use escape sequences"]
    end
    
    subgraph "Error Handler Flow"
        Encode["Encoding operation"]
        Error["Invalid character"]
        Handler["Look up error handler"]
        Decision["Handler decision"]
        Continue["Continue with<br/>replacement or skip"]
        
        Encode --> Error
        Error --> Handler
        Handler --> Decision
        Decision --> Continue
        Continue --> Encode
    end
    
    Handler -.->|"e.g."| Replace
```

Error handlers receive the error context and return a replacement string and position to continue:

```python
def errorhandler(errors, encoding, reason, input, startpos, endpos):
    # Custom error handling logic
    return replacement_unicode, newpos
```

**Sources:** [pypy/module/_codecs/interp_codecs.py:169-290](), [pypy/interpreter/unicodehelper.py:12-42]()

### Encode/Decode Helper Functions

The `unicodehelper` module provides convenience functions that integrate with the codec system:

```mermaid
graph TB
    subgraph "High-Level API"
        EncodeObj["encode_object(space, w_data,<br/>encoding, errors)"]
        DecodeObj["decode_object(space, w_data,<br/>encoding, errors)"]
        UnicodeFromObj["unicode_from_object(space, w_obj)"]
    end
    
    subgraph "Specialized Functions"
        DecodeUniEsc["decode_unicode_escape(space, string)"]
        DecodeRawUniEsc["decode_raw_unicode_escape(space, string)"]
        CheckASCII["check_ascii_or_raise(space, string)"]
        CheckUTF8["check_utf8_or_raise(space, string)"]
    end
    
    subgraph "Low-Level Decode"
        StrDecodeASCII["str_decode_ascii(s, errors,<br/>final, errorhandler)"]
        StrDecodeLatin1["str_decode_latin_1(s, errors,<br/>final, errorhandler)"]
        StrDecodeUTF8["str_decode_utf8(s, errors,<br/>final, errorhandler)"]
    end
    
    EncodeObj --> StrDecodeASCII
    DecodeObj --> StrDecodeLatin1
    DecodeUniEsc --> StrDecodeUTF8
```

**Sources:** [pypy/interpreter/unicodehelper.py:59-384](), [pypy/objspace/std/unicodeobject.py:1582-1687]()

## Performance Optimizations

### String Interning

PyPy interns short strings (length ≤ 2) to save memory and speed up comparisons:

```python
def is_w(self, space, w_other):
    # From W_UnicodeObject
    s1 = space.utf8_w(self)
    s2 = space.utf8_w(w_other)
    if len(s2) > 2:
        return s1 is s2  # Identity check
    else:
        return s1 == s2  # Value check (already interned)
```

**Sources:** [pypy/objspace/std/unicodeobject.py:75-87]()

### JIT Optimizations

The JIT compiler can optimize string operations through several mechanisms:

1. **Constant folding** - Slicing and indexing with constant indices uses `@jit.unroll_safe` loops
2. **Record known results** - UTF-8 validation results are recorded to avoid re-checking
3. **Elidable functions** - Many string operations are marked `@jit.elidable` for pure computation elimination

```python
@jit.elidable
def next_codepoint_pos_dont_look_inside(utf8, p):
    return rutf8.next_codepoint_pos(utf8, p)

def utf8_w(self, space):
    # Record that _utf8 is valid UTF-8
    jit.record_known_result(self._length, 
                           rutf8._check_utf8, 
                           self._utf8, True, 0, -1)
    return self._utf8
```

**Sources:** [pypy/objspace/std/unicodeobject.py:36-46](), [pypy/objspace/std/unicodeobject.py:108-110]()

### Lazy Index Storage

The UTF-8 index storage is created lazily and only when needed for random access patterns:

```python
def _get_index_storage(self):
    return jit.conditional_call_elidable(
        self._index_storage,
        W_UnicodeObject._compute_index_storage, 
        self)

def _compute_index_storage(self):
    storage = rutf8.create_utf8_index_storage(self._utf8, self._length)
    self._index_storage = storage
    return storage
```

**Sources:** [pypy/objspace/std/unicodeobject.py:958-965]()

### ASCII Fast Paths

Many operations have optimized fast paths for ASCII-only strings:

```python
def is_ascii(self):
    # Check if all bytes are < 0x80
    return self._length == len(self._utf8)

def descr_lower(self, space):
    if self.is_ascii():
        # Use fast byte-wise lower()
        return space.newutf8(self._utf8.lower(), len(self._utf8))
    return self._lower_unicode(self._utf8)
```

**Sources:** [pypy/objspace/std/unicodeobject.py:1019-1027](), [pypy/objspace/std/unicodeobject.py:539-551]()

---

# Page: Numeric Types and Arbitrary Precision Arithmetic

# Numeric Types and Arbitrary Precision Arithmetic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/objspace/std/complexobject.py](pypy/objspace/std/complexobject.py)
- [pypy/objspace/std/floatobject.py](pypy/objspace/std/floatobject.py)
- [pypy/objspace/std/frame.py](pypy/objspace/std/frame.py)
- [pypy/objspace/std/intobject.py](pypy/objspace/std/intobject.py)
- [pypy/objspace/std/longobject.py](pypy/objspace/std/longobject.py)
- [pypy/objspace/std/smalllongobject.py](pypy/objspace/std/smalllongobject.py)
- [pypy/objspace/std/test/apptest_complexobject.py](pypy/objspace/std/test/apptest_complexobject.py)
- [pypy/objspace/std/test/test_complexobject.py](pypy/objspace/std/test/test_complexobject.py)
- [pypy/objspace/std/test/test_floatobject.py](pypy/objspace/std/test/test_floatobject.py)
- [pypy/objspace/std/test/test_intobject.py](pypy/objspace/std/test/test_intobject.py)
- [pypy/objspace/std/test/test_longobject.py](pypy/objspace/std/test/test_longobject.py)
- [rpython/rlib/rarithmetic.py](rpython/rlib/rarithmetic.py)
- [rpython/rlib/rbigint.py](rpython/rlib/rbigint.py)
- [rpython/rlib/rstring.py](rpython/rlib/rstring.py)
- [rpython/rlib/test/test_rarithmetic.py](rpython/rlib/test/test_rarithmetic.py)
- [rpython/rlib/test/test_rbigint.py](rpython/rlib/test/test_rbigint.py)
- [rpython/rlib/test/test_rstring.py](rpython/rlib/test/test_rstring.py)
- [rpython/rlib/test/test_z3.py](rpython/rlib/test/test_z3.py)

</details>



## Purpose and Scope

This document explains PyPy's implementation of Python's numeric types: integers (both machine-sized and arbitrary precision), floating-point numbers, and complex numbers. The focus is on the object space representations (`W_IntObject`, `W_LongObject`, `W_FloatObject`, `W_ComplexObject`) and the underlying arbitrary-precision integer library (`rbigint`). For information about the overall object space architecture and type system, see [Object Space and Type System](#2.1). For execution and bytecode operations on these types, see [Execution Model and Bytecode Dispatch](#2.2).

## Overview of Numeric Type Hierarchy

PyPy's numeric types are organized in a hierarchy that balances performance with Python's semantic requirements:

```mermaid
graph TB
    W_Root["W_Root<br/>(base for all objects)"]
    
    W_AbstractIntObject["W_AbstractIntObject<br/>(abstract integer interface)"]
    W_IntObject["W_IntObject<br/>(machine int, sys.maxint)"]
    W_BoolObject["W_BoolObject<br/>(inherits from W_IntObject)"]
    
    W_AbstractLongObject["W_AbstractLongObject<br/>(arbitrary precision interface)"]
    W_LongObject["W_LongObject<br/>(wraps rbigint)"]
    W_SmallLongObject["W_SmallLongObject<br/>(r_longlong optimization)"]
    
    W_FloatObject["W_FloatObject<br/>(IEEE double)"]
    W_ComplexObject["W_ComplexObject<br/>(pair of floats)"]
    
    rbigint["rbigint<br/>(arbitrary precision<br/>digit array)"]
    
    W_Root --> W_AbstractIntObject
    W_Root --> W_AbstractLongObject
    W_Root --> W_FloatObject
    W_Root --> W_ComplexObject
    
    W_AbstractIntObject --> W_IntObject
    W_IntObject --> W_BoolObject
    W_AbstractLongObject --> W_LongObject
    W_AbstractLongObject --> W_SmallLongObject
    
    W_LongObject -.->|wraps| rbigint
    W_SmallLongObject -.->|converts to| rbigint
```

**Sources:** [pypy/objspace/std/intobject.py:33-106](), [pypy/objspace/std/longobject.py:33-211](), [pypy/objspace/std/floatobject.py:142-149](), [pypy/objspace/std/complexobject.py:202-208]()

## Machine Integer Type: W_IntObject

`W_IntObject` represents Python integers that fit within a machine word (up to `sys.maxint`). This type is optimized for performance with direct machine arithmetic operations.

### Storage and Representation

```mermaid
graph LR
    W_IntObject["W_IntObject"]
    intval["intval: int<br/>(machine native)"]
    
    W_IntObject --> intval
    
    ValidRange["Valid Range:<br/>-sys.maxint-1 to sys.maxint"]
    
    intval -.->|"constrained by"| ValidRange
```

The `intval` field stores a signed integer using the platform's native integer type. The valid range is enforced by `is_valid_int()` checks throughout the codebase.

**Sources:** [pypy/objspace/std/intobject.py:349-356](), [rpython/rlib/rarithmetic.py:164-169]()

### Overflow Handling

When integer operations would exceed `sys.maxint`, PyPy automatically promotes the result to `W_LongObject`:

```mermaid
graph TD
    Start["Integer Operation<br/>(e.g., add, mul, pow)"]
    Check{"Result fits<br/>in machine int?"}
    ReturnInt["Return W_IntObject"]
    Overflow["OverflowError caught"]
    Recover{"W_SmallLongObject<br/>available?"}
    SmallLong["Return W_SmallLongObject<br/>(r_longlong)"]
    BigLong["Convert to W_LongObject<br/>(rbigint)"]
    
    Start --> Check
    Check -->|Yes| ReturnInt
    Check -->|No| Overflow
    Overflow --> Recover
    Recover -->|Yes<br/>32-bit platform| SmallLong
    Recover -->|No| BigLong
```

The overflow handling is implemented using `ovfcheck()` from RPython's arithmetic library, which detects when operations overflow:

**Key functions:**
- `ovfcheck(x + y)`: Checks addition for overflow [rpython/rlib/rarithmetic.py:172-183]()
- `_make_ovf2long(opname)`: Factory for overflow handlers [pypy/objspace/std/intobject.py:321-346]()
- `_pow_ovf2long()`: Handles power overflow [pypy/objspace/std/intobject.py:303-318]()

**Sources:** [pypy/objspace/std/intobject.py:541-562](), [rpython/rlib/rarithmetic.py:172-183]()

### Arithmetic Operations

Integer arithmetic operations are implemented as descriptor methods that perform checked arithmetic:

| Operation | Method | Overflow Behavior |
|-----------|--------|-------------------|
| Addition | `descr_add` | Promotes to long |
| Subtraction | `descr_sub` | Promotes to long |
| Multiplication | `descr_mul` | Promotes to long |
| Division | `descr_floordiv`, `descr_truediv` | Float for truediv |
| Power | `descr_pow` | May promote to long |
| Bitwise | `descr_and`, `descr_or`, `descr_xor` | No overflow |
| Shifts | `descr_lshift`, `descr_rshift` | lshift promotes to long |

**Sources:** [pypy/objspace/std/intobject.py:541-681]()

## Arbitrary Precision Integer Type: W_LongObject

`W_LongObject` wraps the `rbigint` class to provide Python's unlimited-precision integer arithmetic.

### Structure

```mermaid
graph TB
    W_LongObject["W_LongObject<br/>(Python-level wrapper)"]
    num["num: rbigint<br/>(immutable)"]
    
    rbigint["rbigint<br/>(digit array)"]
    digits["_digits: list<br/>(digit storage)"]
    size["_size: int<br/>(signed length)"]
    
    W_LongObject --> num
    num --> rbigint
    rbigint --> digits
    rbigint --> size
    
    Sign["sign = intsign(_size)<br/>magnitude = abs(_size)"]
    size -.->|"encodes"| Sign
```

`W_LongObject` is an immutable wrapper around `rbigint`. All arithmetic operations create new instances rather than modifying existing ones.

**Sources:** [pypy/objspace/std/longobject.py:213-293](), [rpython/rlib/rbigint.py:154-166]()

### Operations

The `W_LongObject` class delegates most operations to `rbigint`:

**Key methods:**
- `asbigint()`: Returns the wrapped `rbigint` [pypy/objspace/std/longobject.py:289-290]()
- `descr_add()`, `descr_mul()`, etc.: Arithmetic operations [pypy/objspace/std/longobject.py:196-210]()
- `_truediv()`: Division returning float [pypy/objspace/std/longobject.py:82-91]()

**Sources:** [pypy/objspace/std/longobject.py:213-293]()

## The rbigint Implementation

`rbigint` is PyPy's core arbitrary-precision integer implementation, located in RPython's standard library. It is one of the most important components in the system (importance score: 234.54).

### Digit Representation

```mermaid
graph TB
    subgraph "Digit System"
        SHIFT["SHIFT<br/>(31 or 63 bits)"]
        MASK["MASK = (1 << SHIFT) - 1"]
        Support["SUPPORT_INT128<br/>(determines SHIFT)"]
    end
    
    subgraph "Storage Types"
        UDIGIT_TYPE["UDIGIT_TYPE<br/>(r_uint or r_ulonglong)"]
        STORE_TYPE["STORE_TYPE<br/>(Signed or LONGLONG)"]
        LONG_TYPE["LONG_TYPE<br/>(LONGLONG or __INT128_T)"]
    end
    
    subgraph "Digit Array"
        digits["_digits: list<br/>(base 2^SHIFT)"]
        digit0["digit[0]: least significant"]
        digit1["digit[1]"]
        digitN["digit[n]: most significant"]
        
        digits --> digit0
        digits --> digit1
        digits --> digitN
    end
    
    Support -.->|"determines"| SHIFT
    SHIFT -.->|"defines"| MASK
    SHIFT -.->|"selects"| UDIGIT_TYPE
    UDIGIT_TYPE -.->|"stored as"| STORE_TYPE
```

The representation is platform-dependent:
- **With `int128` support (64-bit):** `SHIFT=63`, digits are 63 bits [rpython/rlib/rbigint.py:23-37]()
- **Without `int128` support:** `SHIFT=31`, digits are 31 bits [rpython/rlib/rbigint.py:38-48]()

This allows PyPy to efficiently multiply two digits and store the result without overflow using wider types (`LONG_TYPE`).

**Sources:** [rpython/rlib/rbigint.py:18-51]()

### Digit Access Methods

The `rbigint` class provides several methods for accessing digits:

```mermaid
graph LR
    rbigint["rbigint instance"]
    
    digit["digit(x)<br/>(returns int)"]
    widedigit["widedigit(x)<br/>(returns LONG_TYPE)"]
    udigit["udigit(x)<br/>(returns unsigned)"]
    uwidedigit["uwidedigit(x)<br/>(returns ULONG_TYPE)"]
    setdigit["setdigit(x, val)<br/>(sets digit)"]
    numdigits["numdigits()<br/>(returns abs(size))"]
    
    rbigint --> digit
    rbigint --> widedigit
    rbigint --> udigit
    rbigint --> uwidedigit
    rbigint --> setdigit
    rbigint --> numdigits
```

These methods are all inlined (`_always_inline_`) for performance.

**Sources:** [rpython/rlib/rbigint.py:186-221]()

### Construction Methods

`rbigint` provides multiple static factory methods:

| Method | Purpose | Source |
|--------|---------|--------|
| `fromint(intval)` | From signed int | [rbigint.py:225-266]() |
| `frombool(b)` | From boolean | [rbigint.py:270-274]() |
| `fromfloat(dval)` | From float | [rbigint.py:283-312]() |
| `fromrarith_int(i)` | From rarithmetic int types | [rbigint.py:317-320]() |
| `fromdecimalstr(s)` | Parse decimal string | [rbigint.py:324-327]() |
| `fromstr(s, base)` | Parse with base | [rbigint.py:331-344]() |
| `frombytes(s, byteorder, signed)` | From byte string | [rbigint.py:352-389]() |

**Sources:** [rpython/rlib/rbigint.py:223-389]()

### Core Arithmetic Algorithms

#### Addition and Subtraction

Addition and subtraction are implemented by `_x_add()` and `_x_sub()` helper functions that operate on magnitudes:

```mermaid
graph TD
    add["add(other)"]
    check_signs{"Signs equal?"}
    x_add["_x_add()<br/>(digit-by-digit addition)"]
    x_sub["_x_sub()<br/>(digit-by-digit subtraction)"]
    result["Set sign<br/>Return rbigint"]
    
    add --> check_signs
    check_signs -->|Yes| x_add
    check_signs -->|No| x_sub
    x_add --> result
    x_sub --> result
```

The digit-by-digit algorithm with carry propagation:
1. Iterate through digits of both operands
2. Add/subtract digits with carry from previous position
3. Propagate carry to next position
4. Normalize result (remove leading zeros)

**Sources:** [rpython/rlib/rbigint.py:681-745]()

#### Multiplication

PyPy implements multiple multiplication algorithms based on operand size:

```mermaid
graph TD
    mul["mul(other)"]
    size_check{"Both operands<br/>small?"}
    single_digit{"One operand<br/>single digit?"}
    karatsuba_check{"Size ><br/>KARATSUBA_CUTOFF?"}
    
    x_mul_single["_x_mul(digit)<br/>(schoolbook * digit)"]
    x_mul["_x_mul()<br/>(schoolbook)"]
    k_mul["_k_mul()<br/>(Karatsuba O(n^1.585))"]
    
    mul --> size_check
    size_check -->|"Yes"| single_digit
    size_check -->|"No"| karatsuba_check
    single_digit -->|"Yes"| x_mul_single
    single_digit -->|"No"| karatsuba_check
    karatsuba_check -->|"< CUTOFF"| x_mul
    karatsuba_check -->|">= CUTOFF"| k_mul
```

Constants:
- `KARATSUBA_CUTOFF`: 38 (32-bit) or 19 (64-bit) [rpython/rlib/rbigint.py:85-90]()
- Karatsuba is O(n^1.585) vs O(n^2) for schoolbook multiplication

**Sources:** [rpython/rlib/rbigint.py:747-786]()

#### Division and Modulo

Division is the most complex operation, with multiple implementations:

```mermaid
graph TD
    divmod["divmod(other)"]
    check_size{"Operand ratio"}
    special_case{"other.numdigits() == 1?"}
    
    int_divmod["int_divmod()<br/>(optimized int divisor)"]
    divmod_small["_divmod_small()<br/>(_divrem())"]
    divmod_big["divmod_big()<br/>(recursive algorithm)"]
    
    divmod --> check_size
    check_size -->|"self > 1.2 * other"| divmod_big
    check_size -->|"otherwise"| special_case
    special_case -->|"Yes"| int_divmod
    special_case -->|"No"| divmod_small
```

**Key algorithms:**
- `_divrem()`: Standard long division [rpython/rlib/rbigint.py:990-999]()
- `_divrem1()`: Optimized single-digit divisor [rpython/rlib/rbigint.py:873-882]()
- `divmod_big()`: Recursive divide-and-conquer for large numbers [rpython/rlib/rbigint.py:982-990]()

**Sources:** [rpython/rlib/rbigint.py:954-1032]()

### Conversion Methods

`rbigint` provides conversions to native types with overflow checking:

| Method | Target Type | Overflow Behavior |
|--------|------------|-------------------|
| `toint()` | `int` | Raises `OverflowError` |
| `tolonglong()` | `r_longlong` | Raises `OverflowError` |
| `touint()` | `r_uint` | Raises `ValueError` (negative) or `OverflowError` |
| `tofloat()` | `float` | Raises `OverflowError` |
| `uintmask()` | `r_uint` | Truncates (no error) |
| `ulonglongmask()` | `r_ulonglong` | Truncates (no error) |

**Sources:** [rpython/rlib/rbigint.py:465-549]()

### String Formatting

`rbigint` supports conversion to strings in various bases:

```mermaid
graph LR
    rbigint["rbigint"]
    
    str_method["str(max_str_digits)<br/>(base 10)"]
    repr_method["repr()<br/>(base 10 + 'L')"]
    format_method["format(digits, prefix, suffix)<br/>(arbitrary base)"]
    
    _format["_format()<br/>(implements conversion)"]
    
    rbigint --> str_method
    rbigint --> repr_method
    rbigint --> format_method
    
    str_method --> _format
    repr_method --> _format
    format_method --> _format
```

The `format()` method accepts a `digits` string where each character represents the corresponding digit value in the target base.

**Sources:** [rpython/rlib/rbigint.py:552-571]()

## Small Long Optimization: W_SmallLongObject

On 32-bit platforms, `W_SmallLongObject` stores values that exceed `sys.maxint` but fit in a 64-bit `r_longlong`, avoiding the overhead of digit arrays.

```mermaid
graph TB
    subgraph "32-bit Platform"
        W_IntObject_32["W_IntObject<br/>(-2^31 to 2^31-1)"]
        W_SmallLongObject_32["W_SmallLongObject<br/>(-2^63 to 2^63-1)"]
        W_LongObject_32["W_LongObject<br/>(> 2^63)"]
    end
    
    subgraph "64-bit Platform"
        W_IntObject_64["W_IntObject<br/>(-2^63 to 2^63-1)"]
        W_LongObject_64["W_LongObject<br/>(> 2^63)"]
        NoSmallLong["W_SmallLongObject<br/>(not used)"]
    end
    
    W_IntObject_32 -.->|overflow| W_SmallLongObject_32
    W_SmallLongObject_32 -.->|overflow| W_LongObject_32
    W_IntObject_64 -.->|overflow| W_LongObject_64
```

The `W_SmallLongObject` class is only instantiated on 32-bit platforms where `LONG_BIT < 64`. The `_recover_with_smalllong()` helper function determines when to use it.

**Sources:** [pypy/objspace/std/smalllongobject.py:22-46](), [pypy/objspace/std/intobject.py:321-346]()

## Floating Point Type: W_FloatObject

`W_FloatObject` represents Python's `float` type using IEEE 754 double-precision floating point.

### Structure

```mermaid
graph LR
    W_FloatObject["W_FloatObject"]
    floatval["floatval: float<br/>(IEEE 754 double)"]
    
    W_FloatObject --> floatval
    
    Special["Special values:<br/>inf, -inf, nan"]
    floatval -.->|"may be"| Special
```

**Sources:** [pypy/objspace/std/floatobject.py:142-161]()

### Float-Integer Conversions

Converting floats to integers requires careful overflow checking:

```mermaid
graph TD
    float_to_int["Float to Integer"]
    check{"Is integer<br/>in range?"}
    isfinite{"isfinite(f)?"}
    
    use_int["Use W_IntObject<br/>(ovfcheck_float_to_int)"]
    use_long["Use W_LongObject<br/>(rbigint.fromfloat)"]
    error["Raise OverflowError<br/>(inf) or ValueError (nan)"]
    
    float_to_int --> isfinite
    isfinite -->|No| error
    isfinite -->|Yes| check
    check -->|"fits in int"| use_int
    check -->|"exceeds int"| use_long
```

**Key functions:**
- `ovfcheck_float_to_int()`: Checks if float fits in int [rpython/rlib/rarithmetic.py:201-209]()
- `rbigint.fromfloat()`: Converts float to arbitrary precision [rpython/rlib/rbigint.py:283-312]()
- `W_FloatObject.descr_trunc()`: Implements `__trunc__` [pypy/objspace/std/floatobject.py:427-433]()

**Sources:** [pypy/objspace/std/floatobject.py:427-433](), [rpython/rlib/rarithmetic.py:193-209]()

### Float-Float Comparisons with Integers

When comparing floats to integers, PyPy uses optimized comparison that avoids full conversions:

```mermaid
graph TD
    compare["Float vs Integer"]
    fits_48bit{"Int fits in<br/>48 bits?"}
    convert_to_float["Compare as floats<br/>(direct conversion)"]
    use_rbigint["Compare via rbigint<br/>(do_compare_bigint)"]
    
    compare --> fits_48bit
    fits_48bit -->|Yes| convert_to_float
    fits_48bit -->|No| use_rbigint
```

The 48-bit threshold ensures the integer can be exactly represented as a double without precision loss (since doubles have 53 bits of mantissa precision).

**Sources:** [pypy/objspace/std/floatobject.py:93-139]()

## Complex Number Type: W_ComplexObject

`W_ComplexObject` represents Python's `complex` type as a pair of IEEE 754 doubles.

```mermaid
graph LR
    W_ComplexObject["W_ComplexObject"]
    realval["realval: float"]
    imagval["imagval: float"]
    
    W_ComplexObject --> realval
    W_ComplexObject --> imagval
```

Complex arithmetic operations use helper functions from `rpython.rlib.rcomplex`:
- `rcomplex.c_div()`: Complex division [pypy/objspace/std/complexobject.py:228-230]()
- `rcomplex.c_pow()`: Complex power [pypy/objspace/std/complexobject.py:241-243]()

For integer powers, `W_ComplexObject` implements an optimized `pow_positive_int()` method that performs exponentiation by squaring.

**Sources:** [pypy/objspace/std/complexobject.py:202-262]()

## JIT Optimization of Arithmetic

PyPy's JIT compiler heavily optimizes numeric operations. The interpreter provides specialized fast paths for integer operations:

```mermaid
graph TD
    bytecode["Python Bytecode<br/>(BINARY_ADD, etc.)"]
    check_types{"Both W_IntObject?"}
    
    fast_path["int_BINARY_ADD()<br/>(direct machine add)"]
    overflow_check{"Overflow?"}
    inline_promote["Inline promotion<br/>to W_LongObject"]
    generic["Generic space.add()<br/>(handles all types)"]
    
    bytecode --> check_types
    check_types -->|Yes| fast_path
    check_types -->|No| generic
    fast_path --> overflow_check
    overflow_check -->|No| inline_promote
    overflow_check -->|Yes| inline_promote
```

The fast paths are implemented in `pypy/objspace/std/frame.py` and use `ovfcheck()` to detect overflow inline, converting to long only when necessary.

**Key optimizations:**
- `int_BINARY_ADD`: Optimized integer addition [pypy/objspace/std/frame.py:57]()
- `int_BINARY_SUBTRACT`: Optimized integer subtraction [pypy/objspace/std/frame.py:59]()
- Integer operations avoid method calls when both operands are `W_IntObject`

**Sources:** [pypy/objspace/std/frame.py:26-61]()

## Summary of Type Transitions

```mermaid
graph TD
    Int["W_IntObject<br/>(machine int)"]
    SmallLong["W_SmallLongObject<br/>(r_longlong, 32-bit only)"]
    Long["W_LongObject<br/>(rbigint)"]
    Float["W_FloatObject<br/>(double)"]
    Complex["W_ComplexObject<br/>(double pair)"]
    
    Int -->|"overflow<br/>(32-bit)"| SmallLong
    Int -->|"overflow<br/>(64-bit)"| Long
    SmallLong -->|overflow| Long
    
    Int -.->|"truediv"| Float
    Long -.->|"truediv"| Float
    Float -.->|"trunc"| Int
    Float -.->|"trunc<br/>(overflow)"| Long
    
    Int -.->|"complex(x)"| Complex
    Float -.->|"complex(x)"| Complex
    Long -.->|"complex(x)"| Complex
```

**Sources:** [pypy/objspace/std/intobject.py:154-346](), [pypy/objspace/std/longobject.py:82-91](), [pypy/objspace/std/floatobject.py:417-433]()

---

# Page: Just-In-Time (JIT) Compiler

# Just-In-Time (JIT) Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/module/pypyjit/__init__.py](pypy/module/pypyjit/__init__.py)
- [pypy/module/pypyjit/hooks.py](pypy/module/pypyjit/hooks.py)
- [pypy/module/pypyjit/interp_jit.py](pypy/module/pypyjit/interp_jit.py)
- [pypy/module/pypyjit/interp_resop.py](pypy/module/pypyjit/interp_resop.py)
- [pypy/module/pypyjit/policy.py](pypy/module/pypyjit/policy.py)
- [pypy/module/pypyjit/test/test_jit_hook.py](pypy/module/pypyjit/test/test_jit_hook.py)
- [pypy/module/pypyjit/test/test_jit_setup.py](pypy/module/pypyjit/test/test_jit_setup.py)
- [pypy/module/pypyjit/test/test_policy.py](pypy/module/pypyjit/test/test_policy.py)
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
- [rpython/jit/backend/test/test_ll_random.py](rpython/jit/backend/test/test_ll_random.py)
- [rpython/jit/backend/test/test_random.py](rpython/jit/backend/test/test_random.py)
- [rpython/jit/backend/x86/assembler.py](rpython/jit/backend/x86/assembler.py)
- [rpython/jit/backend/x86/regalloc.py](rpython/jit/backend/x86/regalloc.py)
- [rpython/jit/backend/x86/reghint.py](rpython/jit/backend/x86/reghint.py)
- [rpython/jit/backend/x86/runner.py](rpython/jit/backend/x86/runner.py)
- [rpython/jit/backend/x86/test/test_regalloc.py](rpython/jit/backend/x86/test/test_regalloc.py)
- [rpython/jit/backend/x86/test/test_runner.py](rpython/jit/backend/x86/test/test_runner.py)
- [rpython/jit/codewriter/heaptracker.py](rpython/jit/codewriter/heaptracker.py)
- [rpython/jit/codewriter/longlong.py](rpython/jit/codewriter/longlong.py)
- [rpython/jit/metainterp/blackhole.py](rpython/jit/metainterp/blackhole.py)
- [rpython/jit/metainterp/compile.py](rpython/jit/metainterp/compile.py)
- [rpython/jit/metainterp/counter.py](rpython/jit/metainterp/counter.py)
- [rpython/jit/metainterp/executor.py](rpython/jit/metainterp/executor.py)
- [rpython/jit/metainterp/history.py](rpython/jit/metainterp/history.py)
- [rpython/jit/metainterp/jitprof.py](rpython/jit/metainterp/jitprof.py)
- [rpython/jit/metainterp/memmgr.py](rpython/jit/metainterp/memmgr.py)
- [rpython/jit/metainterp/optimizeopt/autogenintrules.py](rpython/jit/metainterp/optimizeopt/autogenintrules.py)
- [rpython/jit/metainterp/optimizeopt/heap.py](rpython/jit/metainterp/optimizeopt/heap.py)
- [rpython/jit/metainterp/optimizeopt/info.py](rpython/jit/metainterp/optimizeopt/info.py)
- [rpython/jit/metainterp/optimizeopt/intbounds.py](rpython/jit/metainterp/optimizeopt/intbounds.py)
- [rpython/jit/metainterp/optimizeopt/intutils.py](rpython/jit/metainterp/optimizeopt/intutils.py)
- [rpython/jit/metainterp/optimizeopt/optimizer.py](rpython/jit/metainterp/optimizeopt/optimizer.py)
- [rpython/jit/metainterp/optimizeopt/pure.py](rpython/jit/metainterp/optimizeopt/pure.py)
- [rpython/jit/metainterp/optimizeopt/rewrite.py](rpython/jit/metainterp/optimizeopt/rewrite.py)
- [rpython/jit/metainterp/optimizeopt/shortpreamble.py](rpython/jit/metainterp/optimizeopt/shortpreamble.py)
- [rpython/jit/metainterp/optimizeopt/test/test_intbound.py](rpython/jit/metainterp/optimizeopt/test/test_intbound.py)
- [rpython/jit/metainterp/optimizeopt/test/test_optimizebasic.py](rpython/jit/metainterp/optimizeopt/test/test_optimizebasic.py)
- [rpython/jit/metainterp/optimizeopt/test/test_optimizeheap.py](rpython/jit/metainterp/optimizeopt/test/test_optimizeheap.py)
- [rpython/jit/metainterp/optimizeopt/test/test_optimizeintbound.py](rpython/jit/metainterp/optimizeopt/test/test_optimizeintbound.py)
- [rpython/jit/metainterp/optimizeopt/test/test_optimizeopt.py](rpython/jit/metainterp/optimizeopt/test/test_optimizeopt.py)
- [rpython/jit/metainterp/optimizeopt/test/test_unroll.py](rpython/jit/metainterp/optimizeopt/test/test_unroll.py)
- [rpython/jit/metainterp/optimizeopt/test/test_util.py](rpython/jit/metainterp/optimizeopt/test/test_util.py)
- [rpython/jit/metainterp/optimizeopt/test/test_virtualstate.py](rpython/jit/metainterp/optimizeopt/test/test_virtualstate.py)
- [rpython/jit/metainterp/optimizeopt/test/test_z3checktests.py](rpython/jit/metainterp/optimizeopt/test/test_z3checktests.py)
- [rpython/jit/metainterp/optimizeopt/test/test_z3intbound.py](rpython/jit/metainterp/optimizeopt/test/test_z3intbound.py)
- [rpython/jit/metainterp/optimizeopt/unroll.py](rpython/jit/metainterp/optimizeopt/unroll.py)
- [rpython/jit/metainterp/optimizeopt/virtualize.py](rpython/jit/metainterp/optimizeopt/virtualize.py)
- [rpython/jit/metainterp/optimizeopt/virtualstate.py](rpython/jit/metainterp/optimizeopt/virtualstate.py)
- [rpython/jit/metainterp/optimizeopt/vstring.py](rpython/jit/metainterp/optimizeopt/vstring.py)
- [rpython/jit/metainterp/pyjitpl.py](rpython/jit/metainterp/pyjitpl.py)
- [rpython/jit/metainterp/resoperation.py](rpython/jit/metainterp/resoperation.py)
- [rpython/jit/metainterp/ruleopt/__init__.py](rpython/jit/metainterp/ruleopt/__init__.py)
- [rpython/jit/metainterp/ruleopt/codegen.py](rpython/jit/metainterp/ruleopt/codegen.py)
- [rpython/jit/metainterp/ruleopt/generate.py](rpython/jit/metainterp/ruleopt/generate.py)
- [rpython/jit/metainterp/ruleopt/parse.py](rpython/jit/metainterp/ruleopt/parse.py)
- [rpython/jit/metainterp/ruleopt/proof.py](rpython/jit/metainterp/ruleopt/proof.py)
- [rpython/jit/metainterp/ruleopt/real.rules](rpython/jit/metainterp/ruleopt/real.rules)
- [rpython/jit/metainterp/ruleopt/test/__init__.py](rpython/jit/metainterp/ruleopt/test/__init__.py)
- [rpython/jit/metainterp/ruleopt/test/test_codegen.py](rpython/jit/metainterp/ruleopt/test/test_codegen.py)
- [rpython/jit/metainterp/ruleopt/test/test_parse.py](rpython/jit/metainterp/ruleopt/test/test_parse.py)
- [rpython/jit/metainterp/ruleopt/test/test_prove.py](rpython/jit/metainterp/ruleopt/test/test_prove.py)
- [rpython/jit/metainterp/test/support.py](rpython/jit/metainterp/test/support.py)
- [rpython/jit/metainterp/test/test_ajit.py](rpython/jit/metainterp/test/test_ajit.py)
- [rpython/jit/metainterp/test/test_counter.py](rpython/jit/metainterp/test/test_counter.py)
- [rpython/jit/metainterp/test/test_executor.py](rpython/jit/metainterp/test/test_executor.py)
- [rpython/jit/metainterp/test/test_jitiface.py](rpython/jit/metainterp/test/test_jitiface.py)
- [rpython/jit/metainterp/test/test_jitprof.py](rpython/jit/metainterp/test/test_jitprof.py)
- [rpython/jit/metainterp/test/test_tracelimit.py](rpython/jit/metainterp/test/test_tracelimit.py)
- [rpython/jit/metainterp/warmspot.py](rpython/jit/metainterp/warmspot.py)
- [rpython/jit/metainterp/warmstate.py](rpython/jit/metainterp/warmstate.py)
- [rpython/rlib/jit.py](rpython/rlib/jit.py)
- [rpython/rlib/jit_hooks.py](rpython/rlib/jit_hooks.py)
- [rpython/rlib/test/test_jit.py](rpython/rlib/test/test_jit.py)

</details>



This document describes PyPy's Just-In-Time (JIT) compiler, a meta-tracing JIT that observes Python bytecode execution at runtime, identifies hot code paths, optimizes them through a multi-pass pipeline, and generates native machine code. For details about the interpreter that the JIT observes, see [Interpreter Core](#2).

The JIT compiler is PyPy's key performance advantage over CPython, providing significant speedups for long-running Python programs through speculative optimization and adaptive compilation.

**Child Pages:**
- [JIT Driver and Meta-Tracing](#3.1): Detailed explanation of `JitDriver`, merge points, trace recording with `MetaInterp`, and `WarmEnterState`
- [Trace Optimization Pipeline](#3.2): In-depth coverage of optimization passes including integer bounds analysis, heap optimization, loop unrolling, and SIMD vectorization
- [Backend Code Generation](#3.3): Register allocation, machine code generation for x86/ARM/PPC, guard recovery mechanisms, and GC integration
- [JIT Testing and Verification](#3.4): Testing framework, `BaseTestPyPyC`, trace pattern matching with `OpMatcher`, and JIT log analysis

## Architecture Overview

PyPy's JIT uses a **meta-tracing** approach: rather than tracing Python bytecode directly, it traces the interpreter's execution of that bytecode. This allows the JIT to be largely independent of the Python language semantics, since it optimizes the lower-level interpreter operations.

**Compilation Flow Diagram**

```mermaid
graph TB
    subgraph "1. Hot Code Detection"
        PyFrame["PyFrame<br/>(bytecode execution)"]
        JitDriver["JitDriver<br/>merge points"]
        Counter["Execution counters<br/>trigger at threshold"]
    end
    
    subgraph "2. Meta-Tracing"
        MetaInterp["MetaInterp<br/>(meta-interpreter)"]
        MIFrame["MIFrame<br/>(interpreter frame)"]
        TraceRecorder["Records ResOperations<br/>INT_ADD, GETFIELD_GC,<br/>GUARD_TRUE, etc."]
    end
    
    subgraph "3. Optimization"
        CompileData["CompileData<br/>(PreambleCompileData,<br/>SimpleCompileData, etc.)"]
        Optimizer["Optimizer<br/>(orchestrates passes)"]
        OptPasses["OptIntBounds<br/>OptRewrite<br/>OptVirtualize<br/>OptHeap<br/>OptUnroll"]
    end
    
    subgraph "4. Code Generation"
        RegAlloc["RegAlloc<br/>(register allocation)"]
        Assembler["Assembler386<br/>or AssemblerARM"]
        NativeCode["Native machine code<br/>in memory"]
    end
    
    subgraph "5. Execution"
        Execute["Execute compiled code"]
        GuardFailure["Guard failure?"]
        CompileBridge["Compile bridge<br/>for failure path"]
    end
    
    PyFrame --> JitDriver
    JitDriver --> Counter
    Counter -->|"threshold reached"| MetaInterp
    MetaInterp --> MIFrame
    MIFrame --> TraceRecorder
    TraceRecorder --> CompileData
    CompileData --> Optimizer
    Optimizer --> OptPasses
    OptPasses --> RegAlloc
    RegAlloc --> Assembler
    Assembler --> NativeCode
    NativeCode --> Execute
    Execute --> GuardFailure
    GuardFailure -->|"yes"| CompileBridge
    GuardFailure -->|"no"| Execute
    CompileBridge --> CompileData
```

Sources: [rpython/jit/metainterp/pyjitpl.py:1-2500](), [rpython/jit/metainterp/compile.py:1-500](), [rpython/jit/metainterp/optimizeopt/optimizer.py:1-300](), [rpython/jit/backend/x86/assembler.py:1-200]()

## Meta-Tracing and Trace Recording

The meta-interpreter records traces of the *interpreter's* operations while it executes Python bytecode. When execution counters indicate a hot loop, the `MetaInterp` class begins recording.

**Key Classes:**
- `MetaInterp` [rpython/jit/metainterp/pyjitpl.py:1100-1800](): The meta-interpreter that coordinates trace recording
- `MIFrame` [rpython/jit/metainterp/pyjitpl.py:65-276](): Represents an interpreter frame during tracing, with registers for int/ref/float values
- `JitDriver` (conceptual): Merge points in the interpreter where tracing can start
- `ResOperation` [rpython/jit/metainterp/resoperation.py:86-250](): Individual operations in a trace (e.g., `INT_ADD`, `GETFIELD_GC`, `GUARD_TRUE`)

**Trace Recording Process:**

```mermaid
graph LR
    subgraph "Interpreter Execution"
        dispatch["dispatch_bytecode()"]
        opimpl["opimpl_* methods<br/>(e.g., opimpl_int_add)"]
    end
    
    subgraph "Meta-Interpreter Recording"
        record["metainterp._record_helper()"]
        execute["metainterp.execute()"]
        history["metainterp.history.trace"]
    end
    
    subgraph "Trace Operations"
        resops["List of ResOperations:<br/>INT_ADD<br/>GETFIELD_GC<br/>GUARD_TRUE<br/>CALL"]
    end
    
    dispatch --> opimpl
    opimpl --> execute
    execute --> record
    record --> history
    history --> resops
```

During tracing, guards are inserted at points where the JIT makes assumptions (e.g., `GUARD_CLASS` assumes an object's class, `GUARD_TRUE` assumes a condition is true). If a guard fails during execution, control returns to the interpreter, and the JIT may compile a **bridge** for that failure case.

Sources: [rpython/jit/metainterp/pyjitpl.py:65-700](), [rpython/jit/metainterp/resoperation.py:1-400](), [rpython/jit/metainterp/compile.py:250-300]()

## Compilation Pipeline

The compilation process transforms a recorded trace into optimized native code through several stages:

**Compilation Data Classes:**

```mermaid
graph TB
    CompileData["CompileData<br/>(abstract base)"]
    
    SimpleCompileData["SimpleCompileData<br/>label() ops jump<br/>with no extra info"]
    PreambleCompileData["PreambleCompileData<br/>label() ops label()<br/>with runtime_boxes"]
    UnrolledLoopData["UnrolledLoopData<br/>label() ops jump<br/>with state from preamble"]
    BridgeCompileData["BridgeCompileData<br/>ops() jump to loop<br/>with virtual state"]
    
    CompileData --> SimpleCompileData
    CompileData --> PreambleCompileData
    CompileData --> UnrolledLoopData
    CompileData --> BridgeCompileData
    
    SimpleCompileData --> |"optimize()"| Optimizer["Optimizer.optimize_loop()"]
    PreambleCompileData --> |"optimize()"| UnrollOptimizer["UnrollOptimizer.optimize_preamble()"]
    UnrolledLoopData --> |"optimize()"| UnrollOptimizer2["UnrollOptimizer.optimize_peeled_loop()"]
    BridgeCompileData --> |"optimize()"| UnrollOptimizer3["UnrollOptimizer.optimize_bridge()"]
```

Sources: [rpython/jit/metainterp/compile.py:31-141](), [rpython/jit/metainterp/optimizeopt/unroll.py:1-200]()

### Optimization Pipeline Architecture

The optimization pipeline consists of multiple passes chained together:

```mermaid
graph LR
    subgraph "Optimizer Framework"
        OptClass["Optimizer<br/>(orchestrates passes)"]
        SendOp["send_extra_operation()"]
        PropForward["propagate_forward()"]
    end
    
    subgraph "Optimization Passes (in order)"
        OptIntBounds["OptIntBounds<br/>Integer range analysis"]
        OptRewrite["OptRewrite<br/>Constant folding,<br/>strength reduction"]
        OptVirtualize["OptVirtualize<br/>Allocation elimination"]
        OptHeap["OptHeap<br/>Memory access caching"]
        OptUnroll["OptUnroll<br/>Loop peeling"]
    end
    
    subgraph "Final Output"
        SimplifyOpt["OptSimplify<br/>(always last)"]
        EmitOp["emit_operation()"]
    end
    
    SendOp --> OptIntBounds
    OptIntBounds -->|"next_optimization"| OptRewrite
    OptRewrite -->|"next_optimization"| OptVirtualize
    OptVirtualize -->|"next_optimization"| OptHeap
    OptHeap -->|"next_optimization"| OptUnroll
    OptUnroll -->|"next_optimization"| SimplifyOpt
    SimplifyOpt --> EmitOp
    
    OptIntBounds -.->|"propagate_forward(op)"| PropForward
    OptRewrite -.->|"propagate_forward(op)"| PropForward
```

Each optimization pass implements `propagate_forward(op)` and can either:
- Transform the operation and pass it to the next optimization
- Eliminate the operation entirely
- Emit multiple operations

**Key Optimization Classes:**
- `Optimizer` [rpython/jit/metainterp/optimizeopt/optimizer.py:231-600](): Orchestrates the optimization passes
- `Optimization` [rpython/jit/metainterp/optimizeopt/optimizer.py:61-230](): Base class for optimization passes
- `IntBound` [rpython/jit/metainterp/optimizeopt/intutils.py:73-800](): Abstract integer bound representation used by `OptIntBounds`

Sources: [rpython/jit/metainterp/optimizeopt/optimizer.py:1-600](), [rpython/jit/metainterp/optimizeopt/intutils.py:1-200]()

## Key Optimization Techniques

This section provides a brief overview of the main optimization techniques. For comprehensive details, see [Trace Optimization Pipeline](#3.2).

### Integer Bound Analysis (OptIntBounds)

`OptIntBounds` [rpython/jit/metainterp/optimizeopt/intbounds.py:33-250]() tracks the range and known bits of integer values using the `IntBound` abstract domain [rpython/jit/metainterp/optimizeopt/intutils.py:73-800]().

**IntBound Structure:**
```
IntBound {
    lower: MININT..MAXINT      # signed lower bound (inclusive)
    upper: MININT..MAXINT      # signed upper bound (inclusive)
    tvalue: r_uint             # known bit values (0 or 1)
    tmask: r_uint              # mask (1 = unknown, 0 = known)
}
```

The bound analysis enables:
- **Guard elimination**: If a guard's condition is known true/false from bounds, remove it
- **Operation strength reduction**: Replace expensive operations with cheaper equivalents
- **Backward reasoning**: When a guard restricts a value, propagate that knowledge backward

**Example Flow:**
```
i1 = int_add(i0, 1)       # If i0 ∈ [5, 10], then i1 ∈ [6, 11]
i2 = int_lt(i1, 100)      # Result is always true if i1.upper < 100
guard_true(i2)            # Can be eliminated if i2 is constant true
```

Sources: [rpython/jit/metainterp/optimizeopt/intbounds.py:1-400](), [rpython/jit/metainterp/optimizeopt/intutils.py:73-1000]()

### Rewrite and Constant Folding (OptRewrite)

`OptRewrite` [rpython/jit/metainterp/optimizeopt/rewrite.py:34-600]() performs algebraic simplifications and constant folding:

- **Constant folding**: `int_add(2, 3)` → `5`
- **Strength reduction**: `int_mul(x, 8)` → `int_lshift(x, 3)`
- **Identity elimination**: `int_add(x, 0)` → `x`, `int_mul(x, 1)` → `x`
- **Pure operation caching**: Reuse results of pure functions with same arguments

Sources: [rpython/jit/metainterp/optimizeopt/rewrite.py:1-800]()

### Virtual Object Elimination (OptVirtualize)

`OptVirtualize` eliminates temporary object allocations by keeping objects "virtual" (only in optimizer state) as long as possible.

**Key Classes:**
- `VirtualValue` / `VirtualStructValue` / `VirtualArrayValue`: Represent virtual objects
- Force operations when the object escapes (e.g., passed to unknown call)

Sources: [rpython/jit/metainterp/optimizeopt/virtualize.py:1-500]()

### Heap Optimization (OptHeap)

`OptHeap` [rpython/jit/metainterp/optimizeopt/heap.py:1-800]() caches memory reads and eliminates redundant stores:

- **Cached reads**: If `getfield_gc(p, 'x')` is cached, reuse the value
- **Store elimination**: Remove `setfield_gc(p, 'x', v)` if immediately overwritten
- **Alias analysis**: Track which pointers may/must alias

**Cache Entry Structure:**
```mermaid
graph TB
    AbstractCachedEntry["AbstractCachedEntry"]
    CachedField["CachedField<br/>(struct field cache)"]
    CachedArrayItem["CachedArrayItem<br/>(array index cache)"]
    
    AbstractCachedEntry --> CachedField
    AbstractCachedEntry --> CachedArrayItem
    
    CachedField --> cached_infos["cached_infos: list<br/>_lazy_set: ResOperation or None"]
    CachedArrayItem --> cached_infos
```

Sources: [rpython/jit/metainterp/optimizeopt/heap.py:1-1000]()

### Loop Peeling and Unrolling (OptUnroll)

`OptUnroll` [rpython/jit/metainterp/optimizeopt/unroll.py:20-400]() performs loop peeling: it compiles a specialized **preamble** for the first iteration, then a separate **peeled loop** for subsequent iterations. This enables:

- **Specialization**: The preamble can have more guards, specializing for common cases
- **Short preambles**: Fast entry points when jumping from bridges
- **Virtual state matching**: Use `VirtualState` to match loop arguments

Sources: [rpython/jit/metainterp/optimizeopt/unroll.py:1-500](), [rpython/jit/metainterp/optimizeopt/virtualstate.py:1-500]()

## Backend Code Generation

After optimization, the trace is compiled to native machine code by the backend. For detailed information about register allocation, instruction encoding, and platform-specific code generation, see [Backend Code Generation](#3.3).

**Backend Architecture:**

```mermaid
graph TB
    subgraph "Backend Entry Point"
        CompileLoop["compile_loop()<br/>or assemble_bridge()"]
        Setup["setup()<br/>Initialize MachineCodeBlockWrapper"]
    end
    
    subgraph "Register Allocation"
        RegAlloc["RegAlloc<br/>(register allocator)"]
        RM["RegisterManager:<br/>gpr_reg_mgr_cls<br/>xmm_reg_mgr_cls"]
        FM["FrameManager:<br/>X86FrameManager"]
    end
    
    subgraph "Code Generation"
        Perform["perform(op, arglocs, result_loc)"]
        Assembler["Assembler386<br/>or AssemblerARM"]
        MC["MachineCodeBlockWrapper<br/>(instruction encoding)"]
    end
    
    subgraph "Output"
        Materialize["materialize()<br/>Copy to executable memory"]
        Looptoken["JitCellToken<br/>with _ll_function_addr"]
    end
    
    CompileLoop --> Setup
    Setup --> RegAlloc
    RegAlloc --> RM
    RegAlloc --> FM
    RegAlloc --> Perform
    Perform --> Assembler
    Assembler --> MC
    MC --> Materialize
    Materialize --> Looptoken
```

**Key Backend Classes:**

| Class | File | Purpose |
|-------|------|---------|
| `Assembler386` | [rpython/jit/backend/x86/assembler.py:47-800]() | x86/x86-64 assembler |
| `AssemblerARM` | [rpython/jit/backend/arm/assembler.py:1-600]() | ARM assembler |
| `RegAlloc` | [rpython/jit/backend/x86/regalloc.py:169-600]() | Register allocation |
| `X86RegisterManager` | [rpython/jit/backend/x86/regalloc.py:45-65]() | Manages GPRs |
| `X86XMMRegisterManager` | [rpython/jit/backend/x86/regalloc.py:77-127]() | Manages XMM (float) registers |
| `X86FrameManager` | [rpython/jit/backend/x86/regalloc.py:132-150]() | Manages stack frame slots |

Sources: [rpython/jit/backend/x86/assembler.py:1-800](), [rpython/jit/backend/x86/regalloc.py:1-600]()

### Register Allocation

The register allocator (`RegAlloc`) assigns variables to registers or stack locations using a linear-scan algorithm:

1. **Compute longevity**: Calculate the lifetime of each variable [rpython/jit/backend/llsupport/regalloc.py:100-200]()
2. **Allocate registers**: Assign frequently-used variables to registers
3. **Spill to stack**: Move rarely-used variables to stack slots when registers are exhausted
4. **Track locations**: Maintain mappings from variables to `RegLoc` or `FrameLoc` objects

**Location Types:**
- `RegLoc` [rpython/jit/backend/x86/regloc.py:1-100](): Register (e.g., `eax`, `xmm0`)
- `FrameLoc` [rpython/jit/backend/x86/regloc.py:100-150](): Stack frame slot
- `ImmedLoc` [rpython/jit/backend/x86/regloc.py:150-200](): Immediate constant
- `AddressLoc` [rpython/jit/backend/x86/regloc.py:200-250](): Memory address

Sources: [rpython/jit/backend/x86/regalloc.py:169-600](), [rpython/jit/backend/llsupport/regalloc.py:1-400]()

### Machine Code Generation

The assembler translates high-level operations into machine instructions. On x86:

**Code Generation Process:**
```mermaid
graph LR
    RegAlloc["RegAlloc.perform(op)"]
    Dispatch["Assembler386.regalloc_perform()"]
    GenMethod["genop_* method<br/>(e.g., genop_int_add)"]
    MCMethod["MachineCodeBlockWrapper<br/>encoding method<br/>(e.g., ADD, MOV)"]
    Bytes["Machine code bytes<br/>written to buffer"]
    
    RegAlloc --> Dispatch
    Dispatch --> GenMethod
    GenMethod --> MCMethod
    MCMethod --> Bytes
```

**Example (INT_ADD on x86):**
```
Input:  i2 = int_add(i0, i1)
RegAlloc output: perform(op, [eax, edx], ecx)
Generated x86:   ADD ecx, eax, edx  (or LEA if possible)
```

The assembler also generates:
- **Guard failure trampolines**: Code to restore state and return to interpreter
- **Slowpaths**: Out-of-line code for uncommon operations (e.g., allocation)
- **Write barriers**: For garbage collector integration

Sources: [rpython/jit/backend/x86/assembler.py:500-2000](), [rpython/jit/backend/x86/arch.py:1-200]()

## Guards and Bridges

Guards are conditional checks inserted during tracing. When a guard fails at runtime:

1. **Deoptimization**: Restore interpreter state from the guard's resume data
2. **Bridge compilation**: Optionally compile a new code path for the failure case
3. **Stitching**: Link the failed guard to the newly compiled bridge

**Guard Types:**
- `GUARD_TRUE` / `GUARD_FALSE`: Boolean condition checks
- `GUARD_CLASS`: Object class checks
- `GUARD_VALUE`: Exact value checks
- `GUARD_NONNULL` / `GUARD_ISNULL`: Null pointer checks
- `GUARD_NO_EXCEPTION`: No exception was raised
- `GUARD_NOT_INVALIDATED`: Code hasn't been invalidated

**Resume Data:**
The `ResumeGuardDescr` [rpython/jit/metainterp/compile.py:400-600]() stores information needed to reconstruct interpreter state when a guard fails, including live variables and their locations.

Sources: [rpython/jit/metainterp/compile.py:400-700](), [rpython/jit/metainterp/resume.py:1-500](), [rpython/jit/backend/x86/assembler.py:800-1200]()

## Integration with Interpreter

The JIT integrates with the interpreter through `JitDriver` instances defined in the interpreter's dispatch loop:

**JitDriver Merge Points:**
```mermaid
graph LR
    subgraph "Interpreter"
        DispatchLoop["PyFrame.dispatch_bytecode()"]
        JitDriverMP["jitdriver.jit_merge_point()"]
        ExecuteOp["Execute Python opcode"]
    end
    
    subgraph "JIT System"
        CanEnter["jit_driver.can_enter_jit()"]
        MetaInterpStart["Start meta-tracing"]
        Compile["Compile trace"]
    end
    
    DispatchLoop --> JitDriverMP
    JitDriverMP --> ExecuteOp
    ExecuteOp --> CanEnter
    CanEnter -->|"counter threshold"| MetaInterpStart
    MetaInterpStart --> Compile
    Compile -->|"next iteration"| DispatchLoop
```

The `jit_merge_point()` call is where the JIT can start tracing or jump to compiled code. The interpreter's hot loop detection happens here based on execution counters.

Sources: [rpython/jit/metainterp/pyjitpl.py:1000-1500](), [pypy/interpreter/pyopcode.py:1-500]()

## Compilation Tokens and Loop Management

**Key Data Structures:**

| Class | Purpose |
|-------|---------|
| `JitCellToken` | Identifies a compiled loop/bridge, stores target tokens |
| `TargetToken` | Identifies a jump target within compiled code |
| `LoopToken` | Token for a compiled loop (legacy name) |
| `CompiledLoopToken` | Backend-specific compiled code metadata |
| `TreeLoop` | Represents a loop with operations before compilation |

**Loop Lifecycle:**
```mermaid
graph TB
    Trace["Record trace<br/>(ResOperations)"]
    Create["create_empty_loop()<br/>TreeLoop instance"]
    Optimize["Optimize trace<br/>(optimization passes)"]
    Token["make_jitcell_token()<br/>JitCellToken"]
    Compile["send_loop_to_backend()"]
    Record["record_loop_or_bridge()"]
    Execute["Execute via<br/>cpu.execute_token()"]
    
    Trace --> Create
    Create --> Token
    Token --> Optimize
    Optimize --> Compile
    Compile --> Record
    Record --> Execute
```

Sources: [rpython/jit/metainterp/compile.py:160-250](), [rpython/jit/metainterp/history.py:500-700]()

## Performance Characteristics

The JIT provides significant speedups through:

1. **Speculative optimization**: Guards enable aggressive optimizations assuming common cases
2. **Allocation elimination**: Virtual objects avoid heap allocation overhead
3. **Native code**: Compiled loops run at machine speed
4. **Type specialization**: Guards on types enable type-specific fast paths
5. **Inlining**: Function calls can be inlined during tracing

**Trade-offs:**
- **Warm-up time**: Initial compilation adds overhead
- **Memory usage**: Compiled code consumes memory
- **Guard overhead**: Too many guards can slow down compiled code
- **Blackholing**: Some code patterns resist JIT optimization

Sources: [rpython/jit/metainterp/optimizeopt/optimizer.py:230-600](), [rpython/jit/metainterp/pyjitpl.py:1-2500]()

---

# Page: JIT Driver and Meta-Tracing

# JIT Driver and Meta-Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/module/pypyjit/__init__.py](pypy/module/pypyjit/__init__.py)
- [pypy/module/pypyjit/hooks.py](pypy/module/pypyjit/hooks.py)
- [pypy/module/pypyjit/interp_jit.py](pypy/module/pypyjit/interp_jit.py)
- [pypy/module/pypyjit/interp_resop.py](pypy/module/pypyjit/interp_resop.py)
- [pypy/module/pypyjit/policy.py](pypy/module/pypyjit/policy.py)
- [pypy/module/pypyjit/test/test_jit_hook.py](pypy/module/pypyjit/test/test_jit_hook.py)
- [pypy/module/pypyjit/test/test_jit_setup.py](pypy/module/pypyjit/test/test_jit_setup.py)
- [pypy/module/pypyjit/test/test_policy.py](pypy/module/pypyjit/test/test_policy.py)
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
- [rpython/jit/codewriter/longlong.py](rpython/jit/codewriter/longlong.py)
- [rpython/jit/metainterp/blackhole.py](rpython/jit/metainterp/blackhole.py)
- [rpython/jit/metainterp/compile.py](rpython/jit/metainterp/compile.py)
- [rpython/jit/metainterp/counter.py](rpython/jit/metainterp/counter.py)
- [rpython/jit/metainterp/executor.py](rpython/jit/metainterp/executor.py)
- [rpython/jit/metainterp/history.py](rpython/jit/metainterp/history.py)
- [rpython/jit/metainterp/jitprof.py](rpython/jit/metainterp/jitprof.py)
- [rpython/jit/metainterp/memmgr.py](rpython/jit/metainterp/memmgr.py)
- [rpython/jit/metainterp/pyjitpl.py](rpython/jit/metainterp/pyjitpl.py)
- [rpython/jit/metainterp/resoperation.py](rpython/jit/metainterp/resoperation.py)
- [rpython/jit/metainterp/test/support.py](rpython/jit/metainterp/test/support.py)
- [rpython/jit/metainterp/test/test_ajit.py](rpython/jit/metainterp/test/test_ajit.py)
- [rpython/jit/metainterp/test/test_counter.py](rpython/jit/metainterp/test/test_counter.py)
- [rpython/jit/metainterp/test/test_jitiface.py](rpython/jit/metainterp/test/test_jitiface.py)
- [rpython/jit/metainterp/test/test_jitprof.py](rpython/jit/metainterp/test/test_jitprof.py)
- [rpython/jit/metainterp/test/test_tracelimit.py](rpython/jit/metainterp/test/test_tracelimit.py)
- [rpython/jit/metainterp/warmspot.py](rpython/jit/metainterp/warmspot.py)
- [rpython/jit/metainterp/warmstate.py](rpython/jit/metainterp/warmstate.py)
- [rpython/rlib/jit.py](rpython/rlib/jit.py)
- [rpython/rlib/jit_hooks.py](rpython/rlib/jit_hooks.py)
- [rpython/rlib/test/test_jit.py](rpython/rlib/test/test_jit.py)

</details>



## Purpose and Scope

This document explains PyPy's JIT driver mechanism and meta-tracing approach to dynamic compilation. The JIT driver provides the interface through which interpreter code marks hot loops for optimization, while meta-tracing records the actual execution of the interpreter itself to generate optimized machine code.

For information about the optimization passes applied to recorded traces, see [Trace Optimization Pipeline](#3.2). For backend code generation details, see [Backend Code Generation](#3.3).

## Overview

PyPy uses a **meta-tracing** JIT compiler, which differs fundamentally from traditional method-based JITs. Instead of compiling methods or functions, PyPy traces the execution of its *interpreter* as it runs user code. The `JitDriver` class provides the mechanism to mark merge points where tracing should begin and end.

```mermaid
graph TB
    subgraph "Interpreter Code"
        INTERP["Interpreter Main Loop"]
        DRIVER["JitDriver Instance<br/>jit_merge_point()"]
    end
    
    subgraph "JIT Warmup System"
        WARMSTATE["WarmEnterState"]
        CELLS["JitCell Instances"]
        COUNTERS["Threshold Counters"]
    end
    
    subgraph "Meta-Tracing"
        MIFRAME["MIFrame<br/>Tracing Interpreter"]
        HISTORY["History/Trace<br/>ResOperation List"]
    end
    
    subgraph "Compilation"
        OPTIMIZE["Optimization Pipeline"]
        BACKEND["Backend Assembler"]
    end
    
    INTERP --> DRIVER
    DRIVER --> WARMSTATE
    WARMSTATE --> CELLS
    WARMSTATE --> COUNTERS
    COUNTERS -- "threshold reached" --> MIFRAME
    MIFRAME --> HISTORY
    HISTORY --> OPTIMIZE
    OPTIMIZE --> BACKEND
    BACKEND -- "compiled code" --> CELLS
```

**Sources:** [rpython/jit/metainterp/pyjitpl.py:1-1584](), [rpython/rlib/jit.py:1-700](), [rpython/jit/metainterp/warmspot.py:1-1000]()

## JitDriver Class

The `JitDriver` class is the primary interface between interpreter code and the JIT compiler. Interpreters instantiate a `JitDriver` object with declarations of green and red variables, then call its methods at strategic points in the interpreter loop.

### Key Methods

| Method | Purpose |
|--------|---------|
| `jit_merge_point(**livevars)` | Marks the start of a loop iteration; potential trace start point |
| `can_enter_jit(**livevars)` | Hint that we're about to jump backward; increment warmup counter |
| `get_printable_location(greens)` | Optional callback providing human-readable location info |
| `get_location(greens)` | Optional callback providing structured location data for logging |

### PyPy's Python Interpreter Driver

PyPy's main Python interpreter uses a `JitDriver` defined as:

```mermaid
graph LR
    subgraph "pypyjitdriver Definition"
        DRIVER["PyPyJitDriver"]
        GREENS["greens=['next_instr',<br/>'is_being_profiled',<br/>'pycode']"]
        REDS["reds=['frame', 'ec']"]
        VIRT["virtualizables=['frame']"]
    end
    
    subgraph "Interpreter Loop"
        DISPATCH["dispatch_bytecode()"]
        MERGE["jit_merge_point()"]
        CANENTER["can_enter_jit()"]
        JUMP["JUMP_ABSOLUTE"]
    end
    
    DRIVER --> GREENS
    DRIVER --> REDS
    DRIVER --> VIRT
    
    DISPATCH --> MERGE
    JUMP --> CANENTER
```

**Sources:** [pypy/module/pypyjit/interp_jit.py:64-73](), [rpython/rlib/jit.py:138-196]()

The declaration `pypyjitdriver = PyPyJitDriver(greens=['next_instr', 'is_being_profiled', 'pycode'], reds=['frame', 'ec'], ...)` at [pypy/module/pypyjit/interp_jit.py:69-73]() shows the split between green (compile-time constant) and red (runtime variable) state.

## Green vs Red Variables

The distinction between green and red variables is fundamental to meta-tracing:

**Green Variables:**
- Must be constant during a single trace
- Changes in green variables create separate traces
- Example: `pycode` (the bytecode object), `next_instr` (program counter for a specific bytecode position)
- Used for specialization

**Red Variables:**
- Can vary during trace execution
- Example: `frame` (execution frame with local variables), `ec` (execution context)
- Tracked as operations in the trace

```mermaid
graph TB
    subgraph "Green Variables - Constant"
        PYCODE["pycode<br/>(PyCode object)"]
        PC["next_instr<br/>(bytecode position)"]
        PROFILE["is_being_profiled"]
    end
    
    subgraph "Red Variables - Runtime"
        FRAME["frame<br/>(PyFrame with locals)"]
        EC["ec<br/>(ExecutionContext)"]
    end
    
    subgraph "Trace Specialization"
        TRACE1["Trace for<br/>pycode=A, next_instr=10"]
        TRACE2["Trace for<br/>pycode=A, next_instr=25"]
        TRACE3["Trace for<br/>pycode=B, next_instr=10"]
    end
    
    PYCODE --> TRACE1
    PYCODE --> TRACE2
    PYCODE --> TRACE3
    PC --> TRACE1
    PC --> TRACE2
    PC --> TRACE3
    
    FRAME -.-> TRACE1
    FRAME -.-> TRACE2
    EC -.-> TRACE1
```

**Sources:** [rpython/rlib/jit.py:138-196](), [pypy/module/pypyjit/interp_jit.py:64-73]()

## Meta-Tracing Principles

Meta-tracing differs from traditional tracing JITs:

1. **Traditional Tracing JIT**: Traces the execution of user code directly
2. **Meta-Tracing JIT**: Traces the execution of the *interpreter* running user code

When PyPy's JIT activates, it doesn't trace Python bytecode operations directly. Instead, it traces the RPython operations that the Python interpreter performs while executing bytecode.

### Example: Integer Addition

When Python code executes `a + b`:
- Traditional JIT would record: `int_add(a, b)`
- Meta-tracing JIT records the interpreter's actions:
  - `getfield_gc(frame, 'valuestackdepth')` - get stack depth
  - `int_sub(stackdepth, 1)` - decrement for first operand
  - `getarrayitem_gc(frame.locals_cells_stack_w, index1)` - get `b`
  - `int_sub(stackdepth, 2)` - decrement for second operand
  - `getarrayitem_gc(frame.locals_cells_stack_w, index2)` - get `a`
  - `getfield_gc(w_a, 'intval')` - unwrap integer value
  - `getfield_gc(w_b, 'intval')` - unwrap integer value
  - `int_add(intval_a, intval_b)` - actual addition
  - `new_with_vtable(W_IntObject)` - allocate result object
  - `setfield_gc(result, 'intval', sum)` - store result
  - Multiple operations to push result on stack

The optimization passes then eliminate the interpreter overhead, leaving just the efficient core operations.

**Sources:** [rpython/jit/metainterp/pyjitpl.py:1-1584]()

## Warmspot and Warmup Process

The `warmspot` module orchestrates the JIT compilation process. The `WarmRunnerDesc` class transforms the interpreter to insert JIT entry points.

### WarmEnterState

`WarmEnterState` manages the warmup process and maintains JIT cells for different code locations:

```mermaid
graph TB
    subgraph "WarmEnterState"
        STATE["WarmEnterState Instance"]
        THRESHOLD["trace_eagerness threshold"]
        GETCELL["get_jitcell() method"]
    end
    
    subgraph "JitCell Management"
        CELLDICT["jitcell dictionary<br/>{greenkey: JitCell}"]
        CELL1["JitCell<br/>counter=0<br/>compiled_loop_token=None"]
        CELL2["JitCell<br/>counter=5<br/>compiled_loop_token=None"]
        CELL3["JitCell<br/>counter=threshold<br/>compiled_loop_token=TokenXYZ"]
    end
    
    subgraph "Counter Updates"
        CANENTER["can_enter_jit() call"]
        INCREMENT["increment_counter()"]
        CHECK["counter >= threshold?"]
        TRACE["start_tracing()"]
    end
    
    STATE --> THRESHOLD
    STATE --> GETCELL
    GETCELL --> CELLDICT
    CELLDICT --> CELL1
    CELLDICT --> CELL2
    CELLDICT --> CELL3
    
    CANENTER --> INCREMENT
    INCREMENT --> CHECK
    CHECK -- "yes" --> TRACE
    CHECK -- "no" --> INCREMENT
```

**Sources:** [rpython/jit/metainterp/warmstate.py:1-800](), [rpython/jit/metainterp/warmspot.py:1-1000]()

The warmup process at [rpython/jit/metainterp/warmstate.py:200-400]() works as follows:

1. Each time `can_enter_jit()` is called, the JIT system looks up or creates a `JitCell` for the current green key
2. The cell's counter is incremented
3. When the counter reaches `trace_eagerness` threshold (default ~200), tracing begins
4. After successful compilation, the `JitCell` stores the `compiled_loop_token` pointing to generated machine code

## Trace Recording with MIFrame

When tracing begins, a `MetaInterp` instance is created with an `MIFrame` (Meta-Interpreter Frame) that shadows the real interpreter's execution.

### MIFrame Structure

The `MIFrame` class at [rpython/jit/metainterp/pyjitpl.py:65-1584]() maintains:

| Field | Purpose |
|-------|---------|
| `jitcode` | Bytecode being executed |
| `registers_i`, `registers_r`, `registers_f` | Integer, reference, and float register values |
| `pc` | Program counter in the bytecode |
| `metainterp` | Reference to parent `MetaInterp` |

```mermaid
graph TB
    subgraph "MetaInterp"
        MI["MetaInterp Instance"]
        HISTORY["history<br/>(Trace object)"]
        FRAMESTACK["framestack<br/>(MIFrame list)"]
    end
    
    subgraph "MIFrame"
        FRAME["MIFrame"]
        JITCODE["jitcode<br/>(compiled bytecode)"]
        REGS_I["registers_i<br/>(int boxes)"]
        REGS_R["registers_r<br/>(ref boxes)"]
        REGS_F["registers_f<br/>(float boxes)"]
        PC["pc<br/>(position)"]
    end
    
    subgraph "Trace Recording"
        EXECUTE["execute() method"]
        RECORD["_record_helper()"]
        RESOP["ResOperation"]
        TRACELIST["trace.operations list"]
    end
    
    MI --> HISTORY
    MI --> FRAMESTACK
    FRAMESTACK --> FRAME
    FRAME --> JITCODE
    FRAME --> REGS_I
    FRAME --> REGS_R
    FRAME --> REGS_F
    FRAME --> PC
    
    FRAME --> EXECUTE
    EXECUTE --> RECORD
    RECORD --> RESOP
    RESOP --> TRACELIST
    TRACELIST --> HISTORY
```

**Sources:** [rpython/jit/metainterp/pyjitpl.py:65-277](), [rpython/jit/metainterp/pyjitpl.py:900-1584]()

### Operation Recording

When the meta-interpreter executes an operation, it records it to the trace:

The `execute()` method at [rpython/jit/metainterp/pyjitpl.py:1100-1150]() performs the actual operation and calls `_record_helper()` at [rpython/jit/metainterp/pyjitpl.py:1200-1250]() to append a `ResOperation` to the trace.

Example from integer addition opcode implementation at [rpython/jit/metainterp/pyjitpl.py:279-293]():

```
@arguments("box", "box")
def opimpl_int_add(self, b1, b2):
    return self.execute(rop.INT_ADD, b1, b2)
```

The `execute()` method:
1. Executes the operation on the CPU to get the result value
2. Creates a `ResOperation` with opcode `INT_ADD` and arguments `[b1, b2]`
3. Appends it to `self.metainterp.history.trace.operations`
4. Returns a box wrapping the result

## Trace Termination

Traces terminate when they encounter:

1. **JUMP back to the merge point**: Creates a loop trace
2. **JUMP to a different location**: Records as a bridge to another trace
3. **Guard failure**: Stops tracing; will later compile a bridge from the guard
4. **Return/exception**: Creates a trace ending with `FINISH`
5. **Call to `@dont_look_inside` function**: Records as opaque `CALL` operation

The distinction between tracing (recording operations) and blackhole interpretation (executing without recording) is handled by the `SwitchToBlackhole` exception mechanism at [rpython/jit/metainterp/pyjitpl.py:1-50]().

```mermaid
graph TB
    START["Trace Start<br/>jit_merge_point()"]
    RECORD["Record Operations<br/>(MIFrame.execute)"]
    
    JUMP_BACK["Jump to<br/>merge point?"]
    JUMP_OTHER["Jump to<br/>other location?"]
    GUARD_FAIL["Guard failure?"]
    RETURN["Return/Exception?"]
    
    LOOP["Create Loop Trace<br/>(JUMP to LABEL)"]
    BRIDGE["Create Bridge Trace<br/>(JUMP to target)"]
    GUARD_BRIDGE["Stop, compile bridge later"]
    FINISH["Trace with FINISH"]
    
    START --> RECORD
    RECORD --> JUMP_BACK
    RECORD --> JUMP_OTHER
    RECORD --> GUARD_FAIL
    RECORD --> RETURN
    
    JUMP_BACK -- "yes" --> LOOP
    JUMP_OTHER -- "yes" --> BRIDGE
    GUARD_FAIL -- "yes" --> GUARD_BRIDGE
    RETURN -- "yes" --> FINISH
    
    LOOP --> COMPILE["Send to Optimizer"]
    BRIDGE --> COMPILE
    FINISH --> COMPILE
```

**Sources:** [rpython/jit/metainterp/pyjitpl.py:900-1584](), [rpython/jit/metainterp/compile.py:1-500]()

## Integration with PyPy's Interpreter

PyPy's bytecode dispatcher at [pypy/module/pypyjit/interp_jit.py:1-200]() shows the practical integration:

The main dispatch loop calls:
- `pypyjitdriver.jit_merge_point(...)` at the top of each bytecode
- `pypyjitdriver.can_enter_jit(...)` before backward jumps (JUMP_ABSOLUTE opcode)

The `get_printable_location()` callback at [pypy/module/pypyjit/interp_jit.py:36-39]() provides human-readable trace identification like `"module.py #42 LOAD_FAST"`.

The `get_location()` callback at [pypy/module/pypyjit/interp_jit.py:45-59]() provides structured data for JitLog: filename, line number, function name, bytecode index, and opcode name.

**Sources:** [pypy/module/pypyjit/interp_jit.py:1-200]()

## Summary

The JIT driver and meta-tracing system work together:

1. **JitDriver** provides the interface for marking loops (`jit_merge_point`, `can_enter_jit`)
2. **WarmEnterState** manages JitCells and counts iterations until tracing threshold
3. **MIFrame** shadows interpreter execution and records operations to a trace
4. **MetaInterp** orchestrates the tracing process and manages the trace history
5. Recorded traces go to the optimization pipeline (see [Trace Optimization Pipeline](#3.2))

This meta-tracing approach allows PyPy to optimize *any* interpreter written in RPython without manual implementation of optimization rules for each language construct.

---

# Page: Trace Optimization Pipeline

# Trace Optimization Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/module/pypyjit/test/randomized.py](pypy/module/pypyjit/test/randomized.py)
- [rpython/jit/backend/ppc/test/test_ppcvector.py](rpython/jit/backend/ppc/test/test_ppcvector.py)
- [rpython/jit/backend/test/test_ll_random.py](rpython/jit/backend/test/test_ll_random.py)
- [rpython/jit/backend/test/test_random.py](rpython/jit/backend/test/test_random.py)
- [rpython/jit/backend/x86/test/test_x86vector.py](rpython/jit/backend/x86/test/test_x86vector.py)
- [rpython/jit/backend/zarch/detect_feature.py](rpython/jit/backend/zarch/detect_feature.py)
- [rpython/jit/backend/zarch/test/test_zarchvector.py](rpython/jit/backend/zarch/test/test_zarchvector.py)
- [rpython/jit/metainterp/optimizeopt/autogenintrules.py](rpython/jit/metainterp/optimizeopt/autogenintrules.py)
- [rpython/jit/metainterp/optimizeopt/dependency.py](rpython/jit/metainterp/optimizeopt/dependency.py)
- [rpython/jit/metainterp/optimizeopt/guard.py](rpython/jit/metainterp/optimizeopt/guard.py)
- [rpython/jit/metainterp/optimizeopt/heap.py](rpython/jit/metainterp/optimizeopt/heap.py)
- [rpython/jit/metainterp/optimizeopt/info.py](rpython/jit/metainterp/optimizeopt/info.py)
- [rpython/jit/metainterp/optimizeopt/intbounds.py](rpython/jit/metainterp/optimizeopt/intbounds.py)
- [rpython/jit/metainterp/optimizeopt/intutils.py](rpython/jit/metainterp/optimizeopt/intutils.py)
- [rpython/jit/metainterp/optimizeopt/optimizer.py](rpython/jit/metainterp/optimizeopt/optimizer.py)
- [rpython/jit/metainterp/optimizeopt/pure.py](rpython/jit/metainterp/optimizeopt/pure.py)
- [rpython/jit/metainterp/optimizeopt/rewrite.py](rpython/jit/metainterp/optimizeopt/rewrite.py)
- [rpython/jit/metainterp/optimizeopt/schedule.py](rpython/jit/metainterp/optimizeopt/schedule.py)
- [rpython/jit/metainterp/optimizeopt/shortpreamble.py](rpython/jit/metainterp/optimizeopt/shortpreamble.py)
- [rpython/jit/metainterp/optimizeopt/test/test_costmodel.py](rpython/jit/metainterp/optimizeopt/test/test_costmodel.py)
- [rpython/jit/metainterp/optimizeopt/test/test_dependency.py](rpython/jit/metainterp/optimizeopt/test/test_dependency.py)
- [rpython/jit/metainterp/optimizeopt/test/test_intbound.py](rpython/jit/metainterp/optimizeopt/test/test_intbound.py)
- [rpython/jit/metainterp/optimizeopt/test/test_optimizebasic.py](rpython/jit/metainterp/optimizeopt/test/test_optimizebasic.py)
- [rpython/jit/metainterp/optimizeopt/test/test_optimizeheap.py](rpython/jit/metainterp/optimizeopt/test/test_optimizeheap.py)
- [rpython/jit/metainterp/optimizeopt/test/test_optimizeintbound.py](rpython/jit/metainterp/optimizeopt/test/test_optimizeintbound.py)
- [rpython/jit/metainterp/optimizeopt/test/test_optimizeopt.py](rpython/jit/metainterp/optimizeopt/test/test_optimizeopt.py)
- [rpython/jit/metainterp/optimizeopt/test/test_schedule.py](rpython/jit/metainterp/optimizeopt/test/test_schedule.py)
- [rpython/jit/metainterp/optimizeopt/test/test_unroll.py](rpython/jit/metainterp/optimizeopt/test/test_unroll.py)
- [rpython/jit/metainterp/optimizeopt/test/test_util.py](rpython/jit/metainterp/optimizeopt/test/test_util.py)
- [rpython/jit/metainterp/optimizeopt/test/test_vecopt.py](rpython/jit/metainterp/optimizeopt/test/test_vecopt.py)
- [rpython/jit/metainterp/optimizeopt/test/test_virtualstate.py](rpython/jit/metainterp/optimizeopt/test/test_virtualstate.py)
- [rpython/jit/metainterp/optimizeopt/test/test_z3checktests.py](rpython/jit/metainterp/optimizeopt/test/test_z3checktests.py)
- [rpython/jit/metainterp/optimizeopt/test/test_z3intbound.py](rpython/jit/metainterp/optimizeopt/test/test_z3intbound.py)
- [rpython/jit/metainterp/optimizeopt/unroll.py](rpython/jit/metainterp/optimizeopt/unroll.py)
- [rpython/jit/metainterp/optimizeopt/vector.py](rpython/jit/metainterp/optimizeopt/vector.py)
- [rpython/jit/metainterp/optimizeopt/version.py](rpython/jit/metainterp/optimizeopt/version.py)
- [rpython/jit/metainterp/optimizeopt/virtualize.py](rpython/jit/metainterp/optimizeopt/virtualize.py)
- [rpython/jit/metainterp/optimizeopt/virtualstate.py](rpython/jit/metainterp/optimizeopt/virtualstate.py)
- [rpython/jit/metainterp/optimizeopt/vstring.py](rpython/jit/metainterp/optimizeopt/vstring.py)
- [rpython/jit/metainterp/ruleopt/__init__.py](rpython/jit/metainterp/ruleopt/__init__.py)
- [rpython/jit/metainterp/ruleopt/codegen.py](rpython/jit/metainterp/ruleopt/codegen.py)
- [rpython/jit/metainterp/ruleopt/generate.py](rpython/jit/metainterp/ruleopt/generate.py)
- [rpython/jit/metainterp/ruleopt/parse.py](rpython/jit/metainterp/ruleopt/parse.py)
- [rpython/jit/metainterp/ruleopt/proof.py](rpython/jit/metainterp/ruleopt/proof.py)
- [rpython/jit/metainterp/ruleopt/real.rules](rpython/jit/metainterp/ruleopt/real.rules)
- [rpython/jit/metainterp/ruleopt/test/__init__.py](rpython/jit/metainterp/ruleopt/test/__init__.py)
- [rpython/jit/metainterp/ruleopt/test/test_codegen.py](rpython/jit/metainterp/ruleopt/test/test_codegen.py)
- [rpython/jit/metainterp/ruleopt/test/test_parse.py](rpython/jit/metainterp/ruleopt/test/test_parse.py)
- [rpython/jit/metainterp/ruleopt/test/test_prove.py](rpython/jit/metainterp/ruleopt/test/test_prove.py)
- [rpython/jit/metainterp/test/test_executor.py](rpython/jit/metainterp/test/test_executor.py)
- [rpython/jit/tool/oparser.py](rpython/jit/tool/oparser.py)

</details>



The trace optimization pipeline transforms recorded execution traces into more efficient code before backend code generation. This page provides an overview of the major optimization passes applied to traces in PyPy's JIT compiler.

The pipeline consists of several specialized optimization passes: integer bounds analysis, heap optimization, object virtualization, loop unrolling, and rule-based transformations. Each pass analyzes and transforms the trace operations, with later passes building on the information gathered by earlier ones.

For the overall JIT architecture context, see page 3.1. For details on specific optimizations, see their dedicated sub-pages: Integer Bound Analysis (3.2.1), Heap Optimization and Virtualization (3.2.2), and Loop Unrolling (3.2.3).

## Optimization Pipeline Architecture

The optimization pipeline is implemented as a chain of `Optimization` subclasses, coordinated by the `Optimizer` class. Each optimization pass receives operations from the previous pass, applies its transformations, and emits the result to the next pass.

**Optimization Pipeline Chain**

```mermaid
flowchart LR
    Trace["Recorded Trace<br/>(ResOperation[])"] --> Chain["build_opt_chain()"]
    Chain --> IntB["OptIntBounds"]
    IntB --> Rewrite["OptRewrite"]
    Rewrite --> Virt["OptVirtualize"]
    Virt --> Str["OptString"]
    Str --> Early["OptEarlyForce"]
    Early --> Pure["OptPure"]
    Pure --> Heap["OptHeap"]
    Heap --> Unroll["OptUnroll"]
    Unroll --> Opt["Optimizer.emit()"]
    Opt --> Result["Optimized Operations"]
```

Sources: [rpython/jit/metainterp/optimizeopt/__init__.py:1-50](), [rpython/jit/metainterp/optimizeopt/optimizer.py:266-280]()

**Core Classes**

```mermaid
classDiagram
    class Optimizer {
        +Optimization[] optimizations
        +Optimization first_optimization
        +list _newoperations
        +propagate_all_forward(trace, call_pure_results)
        +send_extra_operation(op, opt)
        +emit(op)
    }
    
    class Optimization {
        <<abstract>>
        +Optimization next_optimization
        +Optimizer optimizer
        +propagate_forward(op)
        +emit(op)
        +getintbound(op)
    }
    
    class OptIntBounds {
        +propagate_forward(op)
        +propagate_bounds_backward(box)
    }
    
    class OptHeap {
        +CachedField cached_fields
        +CachedArrayItems cached_arrayitems
        +force_lazy_set(descr)
    }
    
    class OptVirtualize {
        +make_virtual(known_class, source_op)
        +make_varray(arraydescr, size)
    }
    
    Optimizer --|> Optimization
    OptIntBounds --|> Optimization
    OptHeap --|> Optimization
    OptVirtualize --|> Optimization
```

Sources: [rpython/jit/metainterp/optimizeopt/optimizer.py:231-280](), [rpython/jit/metainterp/optimizeopt/optimizer.py:61-73](), [rpython/jit/metainterp/optimizeopt/intbounds.py:33-38](), [rpython/jit/metainterp/optimizeopt/heap.py:1-20](), [rpython/jit/metainterp/optimizeopt/virtualize.py:14-25]()

### Optimization Pass Flow

Each operation flows through the optimization chain via the `send_extra_operation` method. Each `Optimization` instance can:

1. **Transform** the operation (replace with different operation)
2. **Eliminate** the operation (return None)
3. **Pass through** unchanged (call `self.emit(op)`)
4. **Emit additional operations** (call `self.emit_extra(op)`)

The `Optimizer.propagate_all_forward` method drives this process, iterating through the recorded trace operations:

```mermaid
sequenceDiagram
    participant Trace as "Trace Iterator"
    participant Opt as "Optimizer"
    participant Int as "OptIntBounds"
    participant Heap as "OptHeap"
    participant Final as "Optimizer.emit()"
    
    Trace->>Opt: next operation
    Opt->>Int: propagate_forward(op)
    Int->>Int: analyze bounds
    Int->>Heap: propagate_forward(op)
    Heap->>Heap: analyze memory
    Heap->>Final: emit(op)
    Final->>Final: _newoperations.append(op)
```

Sources: [rpython/jit/metainterp/optimizeopt/optimizer.py:517-560](), [rpython/jit/metainterp/optimizeopt/optimizer.py:567-590]()

### Optimization Passes

| Pass | Class | Primary Function | Key Data Structures |
|------|-------|------------------|---------------------|
| Integer Analysis | `OptIntBounds` | Track integer ranges and known bits | `IntBound` (lower, upper, tvalue, tmask) |
| Rewriting | `OptRewrite` | Replace operations with cheaper equivalents | Pattern matching, constant folding |
| Heap Analysis | `OptHeap` | Optimize memory operations, delay stores | `CachedField`, `CachedArrayItems` |
| Virtualization | `OptVirtualize` | Eliminate object allocations via escape analysis | `VirtualPtrInfo`, virtual objects |
| String Optimization | `OptString` | Optimize string operations and concatenations | `StrPtrInfo` |
| Early Forcing | `OptEarlyForce` | Force virtual values when needed | Force callbacks |
| Pure Operations | `OptPure` | Cache and deduplicate pure operations | Pure operation cache |
| Loop Unrolling | `OptUnroll` | Unroll loops, create preambles | `VirtualState`, short preambles |

Sources: [rpython/jit/metainterp/optimizeopt/intbounds.py:33-36](), [rpython/jit/metainterp/optimizeopt/rewrite.py:34-44](), [rpython/jit/metainterp/optimizeopt/heap.py:1-100](), [rpython/jit/metainterp/optimizeopt/virtualize.py:14-26]()

## Integer Bounds Analysis

The `OptIntBounds` pass tracks ranges and known bits for integer values, enabling guard elimination and operation simplification. See page 3.2.1 for detailed coverage.

### IntBound Abstract Domain

The `IntBound` class represents abstract integer values using two components:

**IntBound Structure**

```mermaid
classDiagram
    class IntBound {
        +int lower
        +int upper
        +r_uint tvalue
        +r_uint tmask
        +from_constant(value)
        +unbounded()
        +intersect(other)
        +make_le_const(value)
        +make_ge_const(value)
        +known_lt(other) bool
        +add_bound(other) IntBound
        +sub_bound(other) IntBound
        +mul_bound(other) IntBound
    }
```

- **Range bounds**: `lower` and `upper` represent inclusive min/max values (can be MININT/MAXINT if unbounded)
- **Known bits**: `tvalue` and `tmask` encode which bits are known to be 0, 1, or unknown

Sources: [rpython/jit/metainterp/optimizeopt/intutils.py:73-168]()

### Optimization Examples

**Guard Elimination**

```python
# Before: Redundant comparisons
i0 = int_lt(i, 10)
guard_true(i0)         # Establishes i < 10
i1 = int_lt(i, 20)
guard_true(i1)         # Redundant: i < 10 implies i < 20

# After: Second guard removed
i0 = int_lt(i, 10)
guard_true(i0)
```

**Overflow Check Elimination**

```python
# Before: i is known to be in [0, 100]
i0 = int_add_ovf(i, 5)
guard_no_overflow()

# After: No overflow possible, use regular add
i0 = int_add(i, 5)
```

Sources: [rpython/jit/metainterp/optimizeopt/intbounds.py:244-256](), [rpython/jit/metainterp/optimizeopt/test/test_optimizeintbound.py:21-49]()

## Heap Optimization

The `OptHeap` pass optimizes memory operations by caching field/array values and delaying stores. This enables elimination of redundant loads and dead stores.

### Cached Entry Management

**Heap Optimization Data Structures**

```mermaid
classDiagram
    class OptHeap {
        +dict cached_fields
        +dict cached_arrayitems
        +ResOperation postponed_op
        +force_lazy_set(descr)
        +optimize_GETFIELD_GC(op)
        +optimize_SETFIELD_GC(op)
    }
    
    class CachedField {
        +list cached_infos
        +list cached_structs
        +ResOperation _lazy_set
        +do_setfield(optheap, op)
        +getfield_from_cache(optheap, opinfo, descr)
        +force_lazy_set(optheap, descr)
    }
    
    class CachedArrayItems {
        +list cached_infos
        +list cached_structs
        +ResOperation _lazy_set
        +int _lazy_set_index
        +do_setarrayitem(optheap, op)
        +getarrayitem_from_cache(optheap, opinfo, descr, index)
    }
    
    OptHeap --> CachedField
    OptHeap --> CachedArrayItems
```

Sources: [rpython/jit/metainterp/optimizeopt/heap.py:1-50](), [rpython/jit/metainterp/optimizeopt/heap.py:168-176](), [rpython/jit/metainterp/optimizeopt/heap.py:245-290]()

### Key Optimizations

**Load Forwarding**
```python
# Before: Redundant getfield
setfield_gc(p0, 42, descr=valuedescr)
i1 = getfield_gc_i(p0, descr=valuedescr)

# After: Load eliminated, value known
setfield_gc(p0, 42, descr=valuedescr)
# i1 replaced with constant 42
```

**Store Sinking**
```python
# Before: Unnecessary store
setfield_gc(p0, i1, descr=valuedescr)
setfield_gc(p0, i2, descr=valuedescr)  # Overwrites previous

# After: First store eliminated
setfield_gc(p0, i2, descr=valuedescr)
```

**Lazy Setfield**

The `_lazy_set` mechanism delays emitting setfield operations until necessary, potentially eliminating them if the value is overwritten or the object doesn't escape:

```python
# Scenario: Virtual object never escapes
p0 = new_with_vtable(descr=nodesize)
setfield_gc(p0, 10, descr=valuedescr)   # Stored in _lazy_set
i0 = getfield_gc_i(p0, descr=valuedescr)  # Returns 10 from cache
# p0 never escapes, no setfield emitted
```

Sources: [rpython/jit/metainterp/optimizeopt/heap.py:77-101](), [rpython/jit/metainterp/optimizeopt/heap.py:122-146](), [rpython/jit/metainterp/optimizeopt/test/test_optimizeheap.py:1-50]()

### Aliasing Analysis

`OptHeap` tracks which pointers may alias and conservatively invalidates cached values when necessary:

```python
def possible_aliasing_two_infos(self, optheap, opinfo1, opinfo2):
    """Returns MUST_ALIAS, CANNOT_ALIAS, or UNKNOWN_ALIAS"""
    if opinfo1.same_info(opinfo2):
        return MUST_ALIAS
    # Check via class, length, content...
    return UNKNOWN_ALIAS
```

Sources: [rpython/jit/metainterp/optimizeopt/heap.py:67-75](), [rpython/jit/metainterp/optimizeopt/heap.py:16-18]()

## Object Virtualization

The `OptVirtualize` pass eliminates object allocations through escape analysis. If an object doesn't escape its creation scope, its fields can be tracked abstractly without actual allocation. See page 3.2.2 for detailed coverage.

### Virtual Object Info

**Virtualization Data Structures**

```mermaid
classDiagram
    class OptVirtualize {
        +make_virtual(known_class, source_op, descr)
        +make_varray(arraydescr, size, source_op)
        +optimize_NEW_WITH_VTABLE(op)
        +optimize_NEW_ARRAY(op)
        +optimize_GETFIELD_GC(op)
        +optimize_SETFIELD_GC(op)
    }
    
    class InstancePtrInfo {
        +_known_class
        +_fields
        +is_virtual() bool
        +getfield(descr, optheap)
        +setfield(descr, struct, op, optheap)
        +force_box(op, optforce)
    }
    
    class ArrayPtrInfo {
        +_items
        +IntBound lenbound
        +is_virtual() bool
        +getitem(index, optheap)
        +setitem(index, struct, op, optheap)
    }
    
    OptVirtualize --> InstancePtrInfo
    OptVirtualize --> ArrayPtrInfo
```

Sources: [rpython/jit/metainterp/optimizeopt/virtualize.py:14-39](), [rpython/jit/metainterp/optimizeopt/info.py:124-147]()

### Virtualization Example

```python
# Before: Object allocation with field accesses
p0 = new_with_vtable(descr=nodesize)
setfield_gc(p0, 10, descr=valuedescr)
setfield_gc(p0, 20, descr=nextdescr)
i1 = getfield_gc_i(p0, descr=valuedescr)
i2 = int_add(i1, 5)

# After: Virtual object, no allocation
# p0 virtualized as InstancePtrInfo with fields {valuedescr: 10, nextdescr: 20}
# i1 = 10 (from virtual state)
i2 = int_add(10, 5)
# Allocation only emitted if p0 escapes (e.g., stored to heap, passed to call)
```

If the virtual object escapes (e.g., returned or stored to another object), `force_box()` materializes it by emitting the allocation and field stores.

Sources: [rpython/jit/metainterp/optimizeopt/virtualize.py:20-26](), [rpython/jit/metainterp/optimizeopt/info.py:137-157](), [rpython/jit/metainterp/optimizeopt/test/test_optimizebasic.py:736-764]()

## Loop Unrolling and Virtual State

The `OptUnroll` pass peels one iteration of a loop to create a preamble, enabling aggressive optimization of the steady-state loop. See page 3.2.3 for detailed coverage.

### Preamble Generation

**Loop Unrolling Process**

```mermaid
flowchart TB
    Loop["Recorded Loop"] --> Peel["UnrollOptimizer.optimize_preamble()"]
    Peel --> Preamble["Preamble<br/>(first iteration)"]
    Peel --> Export["export_state()"]
    Export --> VState["VirtualState"]
    
    Loop --> OptPeeled["optimize_peeled_loop()"]
    OptPeeled --> Import["import_state(VirtualState)"]
    Import --> Optimize["Optimize with known types/virtuals"]
    Optimize --> Pick["pick_virtual_state()"]
    Pick --> Target["TargetToken + short preamble"]
    
    Preamble --> Final["Final preamble operations"]
    Target --> FinalLoop["Optimized loop body"]
```

Sources: [rpython/jit/metainterp/optimizeopt/unroll.py:100-110](), [rpython/jit/metainterp/optimizeopt/unroll.py:112-181]()

### Virtual State Matching

`VirtualState` represents the abstract state of variables at loop entry/exit, including virtualized objects and their fields:

```python
# Example: Loop with virtual object
# Entry: p0 unknown, i0 unknown
# After first iteration: p0 is virtual InstancePtrInfo with field=i0

# VirtualState captures this, allowing loop re-entry
# to assume p0 is virtual with that structure
```

Sources: [rpython/jit/metainterp/optimizeopt/virtualstate.py:1-100](), [rpython/jit/metainterp/optimizeopt/unroll.py:252-263]()

## Rule-Based Optimizations

PyPy uses a domain-specific language (DSL) to specify algebraic rewrite rules for integer operations. These rules are compiled into optimized Python code by the code generator.

### Rewrite Rules DSL

**Rule Specification in real.rules**

```python
# Example rules from real.rules
add_zero: int_add(x, 0)
    => x

sub_from_zero: int_sub(0, x)
    => int_neg(x)

add_reassoc_consts: int_add(int_add(x, C1), C2)
    C = C1 + C2
    => int_add(x, C)
```

Each rule has:
- **Pattern**: Operation structure to match (e.g., `int_add(x, 0)`)
- **Conditions**: Optional constraints on matched values (e.g., `check x.known_ge_const(0)`)
- **Result**: Replacement operation (e.g., `x` or `int_neg(x)`)

Sources: [rpython/jit/metainterp/ruleopt/real.rules:1-100]()

### Code Generation

**Rule Compilation Pipeline**

```mermaid
flowchart LR
    Rules["real.rules<br/>(DSL)"] --> Parse["parse.py<br/>Lexer/Parser"]
    Parse --> AST["Rule AST"]
    AST --> CodeGen["codegen.py<br/>Python codegen"]
    CodeGen --> AutoGen["autogenintrules.py<br/>OptIntAutoGenerated"]
    AutoGen --> IntBounds["OptIntBounds<br/>inherits rules"]
```

Sources: [rpython/jit/metainterp/ruleopt/parse.py:1-50](), [rpython/jit/metainterp/ruleopt/codegen.py:1-50](), [rpython/jit/metainterp/ruleopt/real.rules:1-10]()

The generated `OptIntAutoGenerated` class contains methods like `optimize_INT_ADD`, `optimize_INT_SUB`, etc., which apply the matching rules:

```python
class OptIntAutoGenerated(object):
    def optimize_INT_ADD(self, op):
        arg_0 = get_box_replacement(op.getarg(0))
        b_arg_0 = self.getintbound(arg_0)
        # ... pattern matching and rule application
        if <pattern matches>:
            return <replacement>
        return self.emit(op)
```

Sources: [rpython/jit/metainterp/optimizeopt/autogenintrules.py:14-30]()

### Rule Verification

The rule system includes optional Z3-based verification to ensure transformations are semantically correct:

```python
# proof.py uses Z3 SMT solver to verify rules
def verify_rule(rule, z3_solver):
    # Encode pattern and result as Z3 constraints
    # Check equivalence: pattern result == replacement result
```

Sources: [rpython/jit/metainterp/ruleopt/proof.py:1-50]()

## Key Algorithms

### Integer Bounds Propagation

The integer bounds analysis uses a sophisticated algorithm to track both ranges and known bits:

```python
# When processing an operation like int_add(x, y):
def postprocess_INT_ADD(self, op):
    arg0 = op.getarg(0)
    arg1 = op.getarg(1)
    b0 = self.getintbound(arg0)  # Get bounds for argument 0
    b1 = self.getintbound(arg1)  # Get bounds for argument 1
    b = b0.add_bound(b1)         # Compute bounds for the result
    self.getintbound(op).intersect(b)  # Update result's bounds
```

The `add_bound` method in `IntBound` computes new bounds for the sum:

```python
def add_bound(self, other):
    # Compute known bits using specialized algorithm
    tvalue, tmask = self._tnum_add(other)
    
    # Compute range information, handling possible overflow
    try:
        lower = ovfcheck(self.lower + other.lower)
    except OverflowError:
        return IntBound.from_knownbits(tvalue, tmask)
    try:
        upper = ovfcheck(self.upper + other.upper)
    except OverflowError:
        return IntBound.from_knownbits(tvalue, tmask)
    
    return IntBound(lower, upper, tvalue, tmask)
```

Sources: [rpython/jit/metainterp/optimizeopt/intutils.py:832-864](), [rpython/jit/metainterp/optimizeopt/intbounds.py:114-121]()

### Guard Optimization

Guards are crucial in PyPy's JIT - they ensure the assumptions made during optimization remain valid. The Trace Optimizer can:

1. **Eliminate redundant guards**: If a condition is already guaranteed by previous guards
2. **Simplify guards**: Convert complex conditions to simpler ones
3. **Move guards**: Position guards more efficiently in the trace

Example:

```python
# Before optimization
i0 = int_lt(x, 10)
guard_true(i0)
i1 = int_ge(x, 0)
guard_true(i1)
i2 = int_lt(x, 5)
guard_true(i2)

# After optimization
i2 = int_lt(x, 5)
guard_true(i2)
# Other guards eliminated: if x < 5, then x < 10 and x ≥ 0 is redundant
```

Sources: [rpython/jit/metainterp/optimizeopt/rewrite.py:163-187](), [rpython/jit/metainterp/optimizeopt/test/test_optimizeopt.py:94-130]()

## Integration with the JIT System

The Trace Optimizer fits into PyPy's overall JIT system as a crucial middle component:

```mermaid
flowchart LR
    subgraph "PyPy JIT Pipeline"
        direction LR
        PyCode["Python Code"] --> MetaInterp["Meta-Interpreter"]
        MetaInterp -->|"Records Trace"| TraceOpt["Trace Optimizer"]
        TraceOpt -->|"Optimized Trace"| Backend["Backend Compiler"]
        Backend -->|"Machine Code"| Execution["Execution"]
    end
```

- The **Meta-Interpreter** records a trace of the program's execution
- The **Trace Optimizer** transforms the trace to make it more efficient
- The **Backend Compiler** generates machine code from the optimized trace

Sources: [rpython/jit/metainterp/optimizeopt/optimizer.py:282-288]()

## Advanced Features

### Object Virtualization

The Trace Optimizer can "virtualize" objects - delaying their allocation until (and if) they're actually needed:

```python
# Original code
p0 = new_with_vtable(node_vtable)  # Create object
setfield_gc(p0, 10, field1)         # Set field1 to 10
setfield_gc(p0, 20, field2)         # Set field2 to 20
i0 = getfield_gc(p0, field1)        # Read field1 value
i1 = int_add(i0, 5)                 # Add 5 to it

# After virtualization
# No object created, fields tracked abstractly
i0 = 10                             # Direct value from field1
i1 = int_add(i0, 5)                 # Add 5 to it
# Object only created if it "escapes" the scope
```

Sources: [rpython/jit/metainterp/optimizeopt/virtualize.py:14-37]()

### Short Preamble Optimization

Loop optimization involves creating efficient entry points through "short preambles":

1. The main preamble handles the first entry into the loop
2. The short preamble is an optimized entry for subsequent iterations
3. This reduces overhead for repeated loop entries

Sources: [rpython/jit/metainterp/optimizeopt/unroll.py:283-301]()

## Summary

The Trace Optimizer transforms raw execution traces into highly optimized code by:

1. Analyzing integer bounds to eliminate redundant checks
2. Rewriting operations to use more efficient equivalents
3. Virtualizing objects to delay or eliminate allocations
4. Unrolling loops to enable cross-iteration optimizations
5. Constant folding and other classical optimizations

These techniques work together to significantly improve the performance of PyPy's JIT-compiled code, enabling PyPy to achieve performance comparable to or better than traditional ahead-of-time compiled implementations for many workloads.

---

# Page: Integer Bound Analysis and Rewrite Rules

# Integer Bound Analysis and Rewrite Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpython/jit/backend/test/test_ll_random.py](rpython/jit/backend/test/test_ll_random.py)
- [rpython/jit/backend/test/test_random.py](rpython/jit/backend/test/test_random.py)
- [rpython/jit/metainterp/optimizeopt/autogenintrules.py](rpython/jit/metainterp/optimizeopt/autogenintrules.py)
- [rpython/jit/metainterp/optimizeopt/heap.py](rpython/jit/metainterp/optimizeopt/heap.py)
- [rpython/jit/metainterp/optimizeopt/info.py](rpython/jit/metainterp/optimizeopt/info.py)
- [rpython/jit/metainterp/optimizeopt/intbounds.py](rpython/jit/metainterp/optimizeopt/intbounds.py)
- [rpython/jit/metainterp/optimizeopt/intutils.py](rpython/jit/metainterp/optimizeopt/intutils.py)
- [rpython/jit/metainterp/optimizeopt/optimizer.py](rpython/jit/metainterp/optimizeopt/optimizer.py)
- [rpython/jit/metainterp/optimizeopt/pure.py](rpython/jit/metainterp/optimizeopt/pure.py)
- [rpython/jit/metainterp/optimizeopt/rewrite.py](rpython/jit/metainterp/optimizeopt/rewrite.py)
- [rpython/jit/metainterp/optimizeopt/shortpreamble.py](rpython/jit/metainterp/optimizeopt/shortpreamble.py)
- [rpython/jit/metainterp/optimizeopt/test/test_intbound.py](rpython/jit/metainterp/optimizeopt/test/test_intbound.py)
- [rpython/jit/metainterp/optimizeopt/test/test_optimizebasic.py](rpython/jit/metainterp/optimizeopt/test/test_optimizebasic.py)
- [rpython/jit/metainterp/optimizeopt/test/test_optimizeheap.py](rpython/jit/metainterp/optimizeopt/test/test_optimizeheap.py)
- [rpython/jit/metainterp/optimizeopt/test/test_optimizeintbound.py](rpython/jit/metainterp/optimizeopt/test/test_optimizeintbound.py)
- [rpython/jit/metainterp/optimizeopt/test/test_optimizeopt.py](rpython/jit/metainterp/optimizeopt/test/test_optimizeopt.py)
- [rpython/jit/metainterp/optimizeopt/test/test_unroll.py](rpython/jit/metainterp/optimizeopt/test/test_unroll.py)
- [rpython/jit/metainterp/optimizeopt/test/test_util.py](rpython/jit/metainterp/optimizeopt/test/test_util.py)
- [rpython/jit/metainterp/optimizeopt/test/test_virtualstate.py](rpython/jit/metainterp/optimizeopt/test/test_virtualstate.py)
- [rpython/jit/metainterp/optimizeopt/test/test_z3checktests.py](rpython/jit/metainterp/optimizeopt/test/test_z3checktests.py)
- [rpython/jit/metainterp/optimizeopt/test/test_z3intbound.py](rpython/jit/metainterp/optimizeopt/test/test_z3intbound.py)
- [rpython/jit/metainterp/optimizeopt/unroll.py](rpython/jit/metainterp/optimizeopt/unroll.py)
- [rpython/jit/metainterp/optimizeopt/virtualize.py](rpython/jit/metainterp/optimizeopt/virtualize.py)
- [rpython/jit/metainterp/optimizeopt/virtualstate.py](rpython/jit/metainterp/optimizeopt/virtualstate.py)
- [rpython/jit/metainterp/optimizeopt/vstring.py](rpython/jit/metainterp/optimizeopt/vstring.py)
- [rpython/jit/metainterp/ruleopt/__init__.py](rpython/jit/metainterp/ruleopt/__init__.py)
- [rpython/jit/metainterp/ruleopt/codegen.py](rpython/jit/metainterp/ruleopt/codegen.py)
- [rpython/jit/metainterp/ruleopt/generate.py](rpython/jit/metainterp/ruleopt/generate.py)
- [rpython/jit/metainterp/ruleopt/parse.py](rpython/jit/metainterp/ruleopt/parse.py)
- [rpython/jit/metainterp/ruleopt/proof.py](rpython/jit/metainterp/ruleopt/proof.py)
- [rpython/jit/metainterp/ruleopt/real.rules](rpython/jit/metainterp/ruleopt/real.rules)
- [rpython/jit/metainterp/ruleopt/test/__init__.py](rpython/jit/metainterp/ruleopt/test/__init__.py)
- [rpython/jit/metainterp/ruleopt/test/test_codegen.py](rpython/jit/metainterp/ruleopt/test/test_codegen.py)
- [rpython/jit/metainterp/ruleopt/test/test_parse.py](rpython/jit/metainterp/ruleopt/test/test_parse.py)
- [rpython/jit/metainterp/ruleopt/test/test_prove.py](rpython/jit/metainterp/ruleopt/test/test_prove.py)
- [rpython/jit/metainterp/test/test_executor.py](rpython/jit/metainterp/test/test_executor.py)

</details>



## Purpose and Scope

This page documents PyPy's integer bound analysis and rewrite optimization passes, which are critical components of the JIT optimization pipeline. These passes work together to:

1. Track precise range and bit-level information about integer variables through abstract interpretation
2. Eliminate redundant guards and operations based on proven facts
3. Rewrite operations into equivalent but cheaper forms through pattern matching and constant folding

For information about the overall JIT optimization pipeline and how these passes fit in, see [3.2](#3.2). For heap-related optimizations, see [3.2.2](#3.2.2).

---

## IntBound Abstract Domain

The `IntBound` class represents an abstract domain for word-sized integers, tracking both range bounds and bit-level information simultaneously. This dual representation enables precise reasoning about integer operations in the JIT trace.

### Dual Representation: Ranges and Known-Bits

```mermaid
graph TB
    subgraph "IntBound Representation"
        IB[IntBound Instance]
        Range["Range Bounds<br/>(lower, upper)<br/>Signed Intervals"]
        Bits["Known-Bits<br/>(tvalue, tmask)<br/>Tri-state Numbers"]
    end
    
    subgraph "Tri-state Encoding"
        TS["Bit States:<br/>0: tvalue=0, tmask=0<br/>1: tvalue=1, tmask=0<br/>?: tvalue=0, tmask=1"]
    end
    
    subgraph "Interaction"
        Shrink["shrink() method<br/>Refines bounds from bits<br/>Refines bits from bounds"]
    end
    
    IB --> Range
    IB --> Bits
    Bits --> TS
    Range -.->|constrains| Bits
    Bits -.->|constrains| Range
    Shrink -.->|maintains consistency| IB
```

**Tri-state Number Encoding**: Each bit can be in one of three states:
- **Known 0**: `tvalue bit = 0, tmask bit = 0`
- **Known 1**: `tvalue bit = 1, tmask bit = 0`  
- **Unknown**: `tvalue bit = 0, tmask bit = 1`

The encoding `tvalue=1, tmask=1` is forbidden and represents an invalid state.

Sources: [rpython/jit/metainterp/optimizeopt/intutils.py:73-115]()

### IntBound Factory Methods and Operations

| Factory Method | Purpose | Example Use |
|----------------|---------|-------------|
| `IntBound.from_constant(value)` | Fully known constant | Literal integers in trace |
| `IntBound.unbounded()` | Completely unknown | Unanalyzed variables |
| `IntBound.nonnegative()` | Non-negative integers | Array indices, lengths |
| `IntBound.from_knownbits(tvalue, tmask)` | Known bit pattern | After bitwise operations |

**Key Arithmetic Transfer Functions**:
```mermaid
graph LR
    subgraph "Binary Operations"
        ADD["add_bound(other)<br/>Returns new IntBound<br/>for self + other"]
        SUB["sub_bound(other)<br/>Returns new IntBound<br/>for self - other"]
        MUL["mul_bound(other)<br/>Returns new IntBound<br/>for self * other"]
    end
    
    subgraph "Bitwise Operations"
        AND["and_bound(other)<br/>Bitwise AND"]
        OR["or_bound(other)<br/>Bitwise OR"]
        XOR["xor_bound(other)<br/>Bitwise XOR"]
        LSHIFT["lshift_bound(other)<br/>Left shift"]
        RSHIFT["rshift_bound(other)<br/>Right shift"]
    end
    
    subgraph "Overflow Handling"
        ADDOVF["add_bound_no_overflow(other)<br/>Assumes no overflow occurred"]
        SUBOVF["sub_bound_no_overflow(other)<br/>Assumes no overflow occurred"]
        MULOVF["mul_bound_no_overflow(other)<br/>Assumes no overflow occurred"]
    end
```

Sources: [rpython/jit/metainterp/optimizeopt/intutils.py:832-960](), [rpython/jit/metainterp/optimizeopt/intutils.py:1053-1250]()

### Shrinking and Consistency

The `shrink()` method maintains consistency between range bounds and known-bits by iteratively refining each from the other:

1. **From Bits to Range**: Computes minimum/maximum values allowed by known bits
2. **From Range to Bits**: Determines which bits must be constant given the range
3. **Iteration**: Repeats until a fixed point is reached

This ensures that the abstract value is as precise as possible while remaining sound.

Sources: [rpython/jit/metainterp/optimizeopt/intutils.py:1561-1641]()

---

## OptIntBounds Optimization Pass

The `OptIntBounds` class implements integer range analysis as an optimization pass in the JIT pipeline. It tracks bounds for all integer operations and uses this information to eliminate redundant guards.

### Forward and Backward Propagation

```mermaid
graph TB
    subgraph "Forward Propagation"
        OP["Operation: i2 = int_add(i0, i1)"]
        B0["IntBound for i0"]
        B1["IntBound for i1"]
        B2["IntBound for i2"]
        
        OP --> B0
        OP --> B1
        B0 --> |"add_bound()"| B2
        B1 --> |"add_bound()"| B2
    end
    
    subgraph "Backward Propagation"
        GUARD["guard_true(i2 < 100)"]
        REFINE["Refine i2.upper = 99"]
        BACK["Propagate backwards<br/>to i0, i1"]
        
        GUARD --> REFINE
        REFINE --> BACK
        BACK -.-> B0
        BACK -.-> B1
    end
    
    subgraph "Postprocessing"
        POST["postprocess_* methods<br/>Called after operation<br/>is emitted"]
    end
    
    B2 --> GUARD
    POST -.->|"refines bounds"| B2
```

**Forward Propagation**: For each operation, `OptIntBounds` computes the output bound using transfer functions:

```python
# Example: INT_ADD postprocessing
def postprocess_INT_ADD(self, op):
    arg0 = get_box_replacement(op.getarg(0))
    arg1 = get_box_replacement(op.getarg(1))
    b0 = self.getintbound(arg0)
    b1 = self.getintbound(arg1)
    b = b0.add_bound(b1)
    self.getintbound(op).intersect(b)
```

**Backward Propagation**: When guards refine knowledge, `propagate_bounds_backward()` updates argument bounds:

Sources: [rpython/jit/metainterp/optimizeopt/intbounds.py:40-51](), [rpython/jit/metainterp/optimizeopt/intbounds.py:114-147]()

### Overflow Handling and Guard Elimination

```mermaid
graph LR
    subgraph "Overflow Detection"
        ADDOVF["INT_ADD_OVF"]
        CHECK{"Can overflow?<br/>add_bound_cannot_overflow()"}
        REPLACE["Replace with INT_ADD"]
        EMIT["Emit INT_ADD_OVF"]
    end
    
    subgraph "Guard Processing"
        GUARD["GUARD_NO_OVERFLOW"]
        KILL["Kill guard<br/>(operation already safe)"]
        KEEP["Keep guard<br/>(overflow possible)"]
    end
    
    ADDOVF --> CHECK
    CHECK -->|"No overflow possible"| REPLACE
    CHECK -->|"Overflow possible"| EMIT
    REPLACE --> GUARD
    EMIT --> GUARD
    GUARD --> |"Previous op was INT_ADD"| KILL
    GUARD --> |"Previous op was INT_ADD_OVF"| KEEP
```

The pass eliminates overflow guards when bounds prove overflow is impossible:

Sources: [rpython/jit/metainterp/optimizeopt/intbounds.py:244-256](), [rpython/jit/metainterp/optimizeopt/intbounds.py:209-229]()

### Comparison Optimization

OptIntBounds optimizes integer comparisons by consulting the bounds:

| Optimization | Condition | Transformation |
|--------------|-----------|----------------|
| `INT_LT` known true | `b1.known_lt(b2)` | Replace with constant 1 |
| `INT_LT` known false | `b1.known_ge(b2)` or `arg1 is arg2` | Replace with constant 0 |
| `INT_EQ` with self | `arg1 is arg2` | Replace with constant 1 |
| `UINT_LT` same sign | Both non-negative or both negative | Use signed comparison |

Sources: [rpython/jit/metainterp/optimizeopt/intbounds.py:319-365](), [rpython/jit/metainterp/optimizeopt/intbounds.py:367-452]()

---

## OptRewrite Optimization Pass

The `OptRewrite` class performs pattern-based rewriting and constant folding. It transforms operations into equivalent but cheaper forms.

### Constant Folding Architecture

```mermaid
graph TB
    subgraph "Constant Detection"
        OP["Operation"]
        GETCONST["get_constant_box()"]
        CHECK{"All args constant?"}
    end
    
    subgraph "Execution"
        EXEC["execute_nonspec_const()<br/>Executes operation<br/>with constant args"]
        PROTECT["protect_speculative_operation()<br/>Validates memory accesses"]
    end
    
    subgraph "Result"
        CONST["ConstInt/ConstFloat/ConstPtr"]
        REPLACE["Replace operation<br/>with constant"]
    end
    
    OP --> GETCONST
    GETCONST --> CHECK
    CHECK -->|"Yes"| EXEC
    CHECK -->|"No"| EMIT["Emit operation"]
    EXEC --> PROTECT
    PROTECT --> CONST
    CONST --> REPLACE
```

Constant folding uses `execute_nonspec_const()` to evaluate operations at compile time when all arguments are known:

Sources: [rpython/jit/metainterp/optimizeopt/optimizer.py:783-789](), [rpython/jit/metainterp/optimizeopt/optimizer.py:791-833]()

### Boolean Operation Optimization

OptRewrite includes sophisticated logic for optimizing boolean operations by finding inverse and reflexive forms:

```mermaid
graph LR
    subgraph "Boolean Rewriting"
        OP["INT_LT(x, y)"]
        INV["Check inverse:<br/>INT_GE(x, y)"]
        REF["Check reflex:<br/>INT_GT(y, x)"]
        INVREF["Check inverse reflex:<br/>INT_LE(y, x)"]
    end
    
    subgraph "Pure Results Cache"
        CACHE["get_pure_result()"]
        PREV["Previously computed result"]
    end
    
    subgraph "Optimization"
        KNOWN1{"Known = 1?"}
        KNOWN0{"Known = 0?"}
        CONST1["Replace with 0"]
        CONST0["Replace with 1"]
    end
    
    OP --> INV
    OP --> REF
    OP --> INVREF
    INV --> CACHE
    REF --> CACHE
    INVREF --> CACHE
    CACHE --> PREV
    PREV --> KNOWN1
    KNOWN1 -->|"Yes"| CONST1
    PREV --> KNOWN0
    KNOWN0 -->|"Yes"| CONST0
```

Sources: [rpython/jit/metainterp/optimizeopt/rewrite.py:49-93]()

### Auto-Generated Rewrite Rules

PyPy uses a rule-based system to generate integer rewrite rules from declarative specifications:

**Rule Definition Format** (from `real.rules`):
```
add_zero: int_add(x, 0)
    => x

sub_x_x: int_sub(x, x)
    => 0

add_reassoc_consts: int_add(int_add(x, C1), C2)
    C = C1 + C2
    => int_add(x, C)
```

These rules are compiled into Python code in `autogenintrules.py` using the code generator in `ruleopt/codegen.py`:

```mermaid
graph LR
    subgraph "Rule Processing Pipeline"
        RULES["real.rules<br/>Declarative Rules"]
        PARSE["parse.py<br/>Parser"]
        AST["Rule AST"]
        CODEGEN["codegen.py<br/>Code Generator"]
        PYCODE["autogenintrules.py<br/>Python Code"]
    end
    
    subgraph "Runtime"
        OPT["OptIntAutoGenerated"]
        MATCH["Pattern Matching"]
        REWRITE["Apply Transformation"]
    end
    
    RULES --> PARSE
    PARSE --> AST
    AST --> CODEGEN
    CODEGEN --> PYCODE
    PYCODE --> OPT
    OPT --> MATCH
    MATCH --> REWRITE
```

The generated class `OptIntAutoGenerated` is mixed into the optimization passes and provides pattern-matching methods like:
- `optimize_INT_ADD()` - Matches patterns for addition
- `optimize_INT_SUB()` - Matches patterns for subtraction
- `optimize_INT_MUL()` - Matches patterns for multiplication

Sources: [rpython/jit/metainterp/ruleopt/real.rules:1-250](), [rpython/jit/metainterp/optimizeopt/autogenintrules.py:1-50](), [rpython/jit/metainterp/ruleopt/codegen.py:1-100]()

---

## Integration in the Optimization Pipeline

The optimization passes are chained together in a specific order to maximize effectiveness:

```mermaid
graph TB
    subgraph "Optimization Chain Setup"
        BUILD["build_opt_chain()"]
        ORDER["Standard Order:<br/>intbounds → rewrite → virtualize → heap → ..."]
    end
    
    subgraph "Operation Flow"
        OP["Input Operation"]
        INTB["OptIntBounds.propagate_forward()"]
        REW["OptRewrite.propagate_forward()"]
        NEXT["Next Optimization..."]
    end
    
    subgraph "Postprocessing"
        EMIT["Operation Emitted"]
        POST1["OptIntBounds.postprocess_*()"]
        POST2["OptRewrite.postprocess_*()"]
    end
    
    BUILD --> ORDER
    OP --> INTB
    INTB --> |"Updates bounds"| REW
    REW --> |"Rewrites patterns"| NEXT
    NEXT --> EMIT
    EMIT --> POST1
    POST1 --> POST2
```

**Key Class Relationships**:

| Class | Base | Role |
|-------|------|------|
| `Optimizer` | `Optimization` | Coordinates the chain, manages trace state |
| `OptIntBounds` | `Optimization` | Tracks integer bounds, eliminates redundant guards |
| `OptRewrite` | `Optimization` | Performs constant folding and pattern rewriting |
| `OptIntAutoGenerated` | N/A (mixin) | Provides auto-generated rewrite rules |

The `Optimizer` class maintains:
- `_newoperations`: List of optimized operations
- `call_pure_results`: Cache of pure operation results
- `replaces_guard`: Map of guards that can be replaced

Sources: [rpython/jit/metainterp/optimizeopt/optimizer.py:231-280](), [rpython/jit/metainterp/optimizeopt/__init__.py:20-60]()

### Postprocessing Phase

After an operation is emitted, postprocessing methods are called to:

1. **Update pure results cache**: Store result for potential constant folding
2. **Refine bounds**: Use operation result to tighten argument bounds
3. **Add reverse operations**: Enable additional constant folding opportunities

Example postprocessing for `INT_ADD`:
```python
def postprocess_INT_ADD(self, op):
    # Compute and store result bound
    b = b0.add_bound(b1)
    self.getintbound(op).intersect(b)
    
    # Add reverse operations to cache for constant folding
    self.optimizer.pure_from_args2(rop.INT_SUB, op, arg1, arg0)
    self.optimizer.pure_from_args2(rop.INT_SUB, op, arg0, arg1)
```

Sources: [rpython/jit/metainterp/optimizeopt/intbounds.py:114-147](), [rpython/jit/metainterp/optimizeopt/optimizer.py:61-93]()

---

## Formal Verification with Z3

PyPy's integer bound operations are formally verified using the Z3 SMT solver to ensure soundness:

```mermaid
graph TB
    subgraph "Test Infrastructure"
        HYPO["Hypothesis<br/>Property-based Testing"]
        GEN["Generate Random Bounds"]
        TRANS["Apply Transfer Function"]
    end
    
    subgraph "Z3 Verification"
        Z3VAR["Create Z3 Variables"]
        Z3FORM["Encode as Z3 Formulas"]
        PROVE["prove_implies()<br/>Check Soundness"]
    end
    
    subgraph "Result"
        VALID["✓ Proven Sound"]
        COUNTER["✗ Counterexample<br/>from Z3 Model"]
    end
    
    HYPO --> GEN
    GEN --> TRANS
    TRANS --> Z3VAR
    Z3VAR --> Z3FORM
    Z3FORM --> PROVE
    PROVE --> |"unsat"| VALID
    PROVE --> |"sat"| COUNTER
```

**Verification Approach**:

1. **Property Generation**: Hypothesis generates random `IntBound` instances
2. **Operation Simulation**: Apply transfer function (e.g., `add_bound()`)
3. **Z3 Encoding**: Convert bounds to Z3 bit-vector constraints
4. **Soundness Check**: Prove that for all concrete values satisfying input bounds, the concrete result satisfies the output bound

Example verification for addition:
```python
@given(bounds, bounds)
def test_add(b1, b2):
    b3 = b1.add_bound(b2)
    var1, formula1 = to_z3(b1)
    var2, formula2 = to_z3(b2)
    var3, formula3 = to_z3(b3, var1 + var2)
    # Prove: (formula1 ∧ formula2) ⟹ formula3
    prove_implies(formula1, formula2, formula3)
```

This ensures that if `b1` and `b2` are sound approximations, then `b3 = b1.add_bound(b2)` is also a sound approximation of the actual addition result.

Sources: [rpython/jit/metainterp/optimizeopt/test/test_z3intbound.py:1-50](), [rpython/jit/metainterp/optimizeopt/test/test_z3intbound.py:139-170]()

### Bounded Model Checking

The verification system also performs bounded model checking on the optimizer itself:

1. **Test Trace Generation**: Generate random optimization test cases
2. **Z3 Equivalence Checking**: Verify that optimized traces are semantically equivalent to original traces
3. **Bug Detection**: Find cases where optimization produces incorrect results

This approach has found real bugs in the optimizer (e.g., issue #3832).

Sources: [rpython/jit/metainterp/optimizeopt/test/test_z3checktests.py:1-100]()

---

## Key Data Structures and Algorithms

### IntBound Internal State

```mermaid
classDiagram
    class IntBound {
        +int lower
        +int upper
        +r_uint tvalue
        +r_uint tmask
        +__init__(lower, upper, tvalue, tmask)
        +shrink()
        +add_bound(other)
        +mul_bound(other)
        +and_bound(other)
        +make_lt_const(value)
        +intersect(other)
    }
    
    class AbstractInfo {
        <<abstract>>
        +force_box(op, optforce)
        +is_virtual()
    }
    
    IntBound --|> AbstractInfo
    
    note for IntBound "Invariants:\n- tvalue & tmask == 0\n- lower <= upper\n- All representable values\n  within [MININT, MAXINT]"
```

### Optimization Pass Dispatch

The optimization passes use a dispatcher pattern to route operations to specialized handlers:

```python
# Auto-generated dispatcher in optimizer.py
def dispatch_opt(optimizer, op):
    opnum = op.getopnum()
    if opnum == rop.INT_ADD:
        return optimizer.optimize_INT_ADD(op)
    elif opnum == rop.INT_SUB:
        return optimizer.optimize_INT_SUB(op)
    # ... hundreds of operations
```

Sources: [rpython/jit/metainterp/optimizeopt/optimizer.py:591-593](), [rpython/jit/metainterp/optimizeopt/util.py:80-150]()

---

## Summary

PyPy's integer bound analysis and rewrite system provides:

1. **Precise Abstract Domain**: Dual representation with ranges and known-bits enables reasoning about both arithmetic and bitwise operations
2. **Sound Transfer Functions**: All bound operations are formally verified with Z3
3. **Effective Optimization**: Eliminates redundant guards and operations, improving JIT performance
4. **Maintainable Rules**: Declarative rule system makes it easy to add new optimizations
5. **Strong Testing**: Property-based testing and bounded model checking ensure correctness

The system exemplifies how formal methods can be integrated into a production compiler to ensure both performance and correctness.

---

# Page: Heap Optimization and Object Virtualization

# Heap Optimization and Object Virtualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpython/jit/backend/test/test_ll_random.py](rpython/jit/backend/test/test_ll_random.py)
- [rpython/jit/backend/test/test_random.py](rpython/jit/backend/test/test_random.py)
- [rpython/jit/metainterp/optimizeopt/autogenintrules.py](rpython/jit/metainterp/optimizeopt/autogenintrules.py)
- [rpython/jit/metainterp/optimizeopt/heap.py](rpython/jit/metainterp/optimizeopt/heap.py)
- [rpython/jit/metainterp/optimizeopt/info.py](rpython/jit/metainterp/optimizeopt/info.py)
- [rpython/jit/metainterp/optimizeopt/intbounds.py](rpython/jit/metainterp/optimizeopt/intbounds.py)
- [rpython/jit/metainterp/optimizeopt/intutils.py](rpython/jit/metainterp/optimizeopt/intutils.py)
- [rpython/jit/metainterp/optimizeopt/optimizer.py](rpython/jit/metainterp/optimizeopt/optimizer.py)
- [rpython/jit/metainterp/optimizeopt/pure.py](rpython/jit/metainterp/optimizeopt/pure.py)
- [rpython/jit/metainterp/optimizeopt/rewrite.py](rpython/jit/metainterp/optimizeopt/rewrite.py)
- [rpython/jit/metainterp/optimizeopt/shortpreamble.py](rpython/jit/metainterp/optimizeopt/shortpreamble.py)
- [rpython/jit/metainterp/optimizeopt/test/test_intbound.py](rpython/jit/metainterp/optimizeopt/test/test_intbound.py)
- [rpython/jit/metainterp/optimizeopt/test/test_optimizebasic.py](rpython/jit/metainterp/optimizeopt/test/test_optimizebasic.py)
- [rpython/jit/metainterp/optimizeopt/test/test_optimizeheap.py](rpython/jit/metainterp/optimizeopt/test/test_optimizeheap.py)
- [rpython/jit/metainterp/optimizeopt/test/test_optimizeintbound.py](rpython/jit/metainterp/optimizeopt/test/test_optimizeintbound.py)
- [rpython/jit/metainterp/optimizeopt/test/test_optimizeopt.py](rpython/jit/metainterp/optimizeopt/test/test_optimizeopt.py)
- [rpython/jit/metainterp/optimizeopt/test/test_unroll.py](rpython/jit/metainterp/optimizeopt/test/test_unroll.py)
- [rpython/jit/metainterp/optimizeopt/test/test_util.py](rpython/jit/metainterp/optimizeopt/test/test_util.py)
- [rpython/jit/metainterp/optimizeopt/test/test_virtualstate.py](rpython/jit/metainterp/optimizeopt/test/test_virtualstate.py)
- [rpython/jit/metainterp/optimizeopt/test/test_z3checktests.py](rpython/jit/metainterp/optimizeopt/test/test_z3checktests.py)
- [rpython/jit/metainterp/optimizeopt/test/test_z3intbound.py](rpython/jit/metainterp/optimizeopt/test/test_z3intbound.py)
- [rpython/jit/metainterp/optimizeopt/unroll.py](rpython/jit/metainterp/optimizeopt/unroll.py)
- [rpython/jit/metainterp/optimizeopt/virtualize.py](rpython/jit/metainterp/optimizeopt/virtualize.py)
- [rpython/jit/metainterp/optimizeopt/virtualstate.py](rpython/jit/metainterp/optimizeopt/virtualstate.py)
- [rpython/jit/metainterp/optimizeopt/vstring.py](rpython/jit/metainterp/optimizeopt/vstring.py)
- [rpython/jit/metainterp/ruleopt/__init__.py](rpython/jit/metainterp/ruleopt/__init__.py)
- [rpython/jit/metainterp/ruleopt/codegen.py](rpython/jit/metainterp/ruleopt/codegen.py)
- [rpython/jit/metainterp/ruleopt/generate.py](rpython/jit/metainterp/ruleopt/generate.py)
- [rpython/jit/metainterp/ruleopt/parse.py](rpython/jit/metainterp/ruleopt/parse.py)
- [rpython/jit/metainterp/ruleopt/proof.py](rpython/jit/metainterp/ruleopt/proof.py)
- [rpython/jit/metainterp/ruleopt/real.rules](rpython/jit/metainterp/ruleopt/real.rules)
- [rpython/jit/metainterp/ruleopt/test/__init__.py](rpython/jit/metainterp/ruleopt/test/__init__.py)
- [rpython/jit/metainterp/ruleopt/test/test_codegen.py](rpython/jit/metainterp/ruleopt/test/test_codegen.py)
- [rpython/jit/metainterp/ruleopt/test/test_parse.py](rpython/jit/metainterp/ruleopt/test/test_parse.py)
- [rpython/jit/metainterp/ruleopt/test/test_prove.py](rpython/jit/metainterp/ruleopt/test/test_prove.py)
- [rpython/jit/metainterp/test/test_executor.py](rpython/jit/metainterp/test/test_executor.py)

</details>



## Purpose and Scope

This document describes two closely related JIT optimization passes in PyPy: **heap optimization** and **object virtualization**. These optimizations work together to eliminate redundant heap operations and remove unnecessary object allocations by proving that objects never escape their local scope. 

Heap optimization (implemented in `OptHeap`) caches field values, removes redundant loads/stores, and defers memory writes through lazy setfield operations. Object virtualization (implemented in `OptVirtualize`) eliminates heap allocations entirely by keeping objects "virtual" - tracking their field values in the optimizer state rather than in actual memory.

For information about integer bounds analysis and other optimization passes, see [3.2.1](#3.2.1). For loop unrolling and virtual state matching, see [3.2.3](#3.2.3). For the overall JIT optimization pipeline context, see [3.2](#3.2).

**Sources:** [rpython/jit/metainterp/optimizeopt/heap.py:1-50](), [rpython/jit/metainterp/optimizeopt/virtualize.py:1-20]()

## System Architecture Overview

```mermaid
graph TB
    subgraph "JIT Optimization Pipeline"
        INTBOUNDS["OptIntBounds<br/>Integer Analysis"]
        OPTHEAP["OptHeap<br/>Heap Optimization"]
        OPTVIRTUALIZE["OptVirtualize<br/>Object Virtualization"]
        OPTUNROLL["OptUnroll<br/>Loop Unrolling"]
    end
    
    subgraph "Virtual Object Tracking"
        ABSTRACTINFO["AbstractVirtualPtrInfo<br/>Base virtual object info"]
        VIRTUALPTR["VirtualPtrInfo<br/>Virtual instance"]
        ARRAYINFO["ArrayPtrInfo<br/>Virtual array"]
        STRUCTINFO["StructPtrInfo<br/>Virtual struct"]
    end
    
    subgraph "Heap Caching System"
        CACHEDENTRY["AbstractCachedEntry<br/>Cache base class"]
        CACHEDFIELD["CachedField<br/>Field cache"]
        CACHEDARRAYITEMS["CachedArrayItems<br/>Array item cache"]
    end
    
    subgraph "Operations"
        GETFIELD["getfield_gc"]
        SETFIELD["setfield_gc"]
        NEWINST["new_with_vtable"]
        NEWARRAY["new_array"]
    end
    
    INTBOUNDS --> OPTHEAP
    OPTHEAP --> OPTVIRTUALIZE
    OPTVIRTUALIZE --> OPTUNROLL
    
    OPTHEAP --> CACHEDFIELD
    OPTHEAP --> CACHEDARRAYITEMS
    
    OPTVIRTUALIZE --> VIRTUALPTR
    OPTVIRTUALIZE --> ARRAYINFO
    OPTVIRTUALIZE --> STRUCTINFO
    
    VIRTUALPTR --> ABSTRACTINFO
    ARRAYINFO --> ABSTRACTINFO
    STRUCTINFO --> ABSTRACTINFO
    
    GETFIELD --> OPTHEAP
    SETFIELD --> OPTHEAP
    NEWINST --> OPTVIRTUALIZE
    NEWARRAY --> OPTVIRTUALIZE
    
    CACHEDFIELD --> CACHEDENTRY
    CACHEDARRAYITEMS --> CACHEDENTRY
```

**Diagram: Heap Optimization and Virtualization Architecture**

The heap optimization system consists of two main components that work in sequence in the optimization pipeline. `OptHeap` runs first to cache field values and remove redundant operations, then `OptVirtualize` attempts to eliminate allocations entirely by keeping objects virtual.

**Sources:** [rpython/jit/metainterp/optimizeopt/heap.py:1-900](), [rpython/jit/metainterp/optimizeopt/virtualize.py:1-500](), [rpython/jit/metainterp/optimizeopt/info.py:1-200]()

## Heap Optimization (OptHeap)

The `OptHeap` class tracks field and array item values across operations to eliminate redundant reads and combine sequential writes. It maintains two primary cache structures accessed via descriptors.

### Field and Array Caching System

```mermaid
graph TB
    OPTHEAP["OptHeap"]
    
    subgraph "Cache Structures"
        CACHED_FIELDS["cached_fields<br/>Dict[FieldDescr, CachedField]"]
        CACHED_ARRAYITEMS["cached_arrayitems<br/>Dict[ArrayDescr, CachedArrayItems]"]
    end
    
    subgraph "CachedField State"
        CF_INFOS["cached_infos<br/>List[PtrInfo]"]
        CF_STRUCTS["cached_structs<br/>List[Box]"]
        CF_LAZYSET["_lazy_set<br/>ResOperation or None"]
    end
    
    subgraph "CachedArrayItems State"
        CA_ITEMS["cached_items<br/>Dict[index, (infos, boxes)]"]
        CA_LAZYSET["_lazy_setarrayitem<br/>ResOperation or None"]
    end
    
    OPTHEAP --> CACHED_FIELDS
    OPTHEAP --> CACHED_ARRAYITEMS
    
    CACHED_FIELDS --> CF_INFOS
    CACHED_FIELDS --> CF_STRUCTS
    CACHED_FIELDS --> CF_LAZYSET
    
    CACHED_ARRAYITEMS --> CA_ITEMS
    CACHED_ARRAYITEMS --> CA_LAZYSET
```

**Diagram: Heap Cache Structure**

The cache system uses two levels of indirection. The `OptHeap` instance maintains dictionaries keyed by field/array descriptors, which map to `CachedField` or `CachedArrayItems` objects. These cache objects track:

1. **cached_infos/cached_structs**: Lists of pointer info objects and their corresponding boxes that have this field cached
2. **_lazy_set**: A pending setfield/setarrayitem operation that hasn't been emitted yet

**Sources:** [rpython/jit/metainterp/optimizeopt/heap.py:20-50](), [rpython/jit/metainterp/optimizeopt/heap.py:168-200](), [rpython/jit/metainterp/optimizeopt/heap.py:202-250]()

### Lazy Setfield Optimization

Lazy setfield is a key optimization where `SETFIELD_GC` operations are not immediately emitted. Instead, they are stored in the `_lazy_set` field of the cache entry. This allows:

- Eliminating redundant stores (if the same value is written twice)
- Removing dead stores (if a field is written but never read)
- Combining multiple stores into one

```mermaid
sequenceDiagram
    participant Trace
    participant OptHeap
    participant CachedField
    
    Trace->>OptHeap: setfield_gc(p1, v1, descr)
    OptHeap->>CachedField: do_setfield(op)
    Note over CachedField: Store op in _lazy_set<br/>Don't emit yet
    
    Trace->>OptHeap: getfield_gc(p1, descr)
    OptHeap->>CachedField: getfield_from_cache()
    CachedField-->>OptHeap: Return v1 from _lazy_set
    Note over OptHeap: No getfield emitted!
    
    Trace->>OptHeap: setfield_gc(p1, v2, descr)
    OptHeap->>CachedField: do_setfield(op)
    Note over CachedField: Replace _lazy_set with new op<br/>First setfield never emitted
    
    Trace->>OptHeap: guard_true(condition)
    OptHeap->>CachedField: force_lazy_set()
    CachedField->>OptHeap: emit_extra(lazy_set_op)
    Note over OptHeap: Finally emit setfield before guard
```

**Diagram: Lazy Setfield Execution Flow**

The lazy setfield mechanism defers writes until they are necessary (before a guard, before an operation that might alias, or at the end of the trace). This eliminates many redundant stores.

**Sources:** [rpython/jit/metainterp/optimizeopt/heap.py:77-146](), [rpython/jit/metainterp/optimizeopt/heap.py:407-450]()

### Aliasing Analysis

The heap optimizer must determine whether two pointer operations might refer to the same memory location. It uses three aliasing states:

| State | Value | Meaning |
|-------|-------|---------|
| `MUST_ALIAS` | `'m'` | Pointers definitely refer to same object |
| `CANNOT_ALIAS` | `'c'` | Pointers definitely refer to different objects |
| `UNKNOWN_ALIAS` | `'?'` | Aliasing cannot be determined statically |

The aliasing analysis in `possible_aliasing_two_infos()` uses multiple strategies:

1. **Identity check**: Same info object → MUST_ALIAS
2. **Class/length check**: Different known classes or array lengths → CANNOT_ALIAS  
3. **Content check**: Different known field values → CANNOT_ALIAS
4. **Otherwise**: UNKNOWN_ALIAS

When aliasing is unknown, the optimizer must conservatively emit pending lazy setfields to preserve correctness.

**Sources:** [rpython/jit/metainterp/optimizeopt/heap.py:16-18](), [rpython/jit/metainterp/optimizeopt/heap.py:59-75](), [rpython/jit/metainterp/optimizeopt/heap.py:282-350]()

### Key OptHeap Methods

```mermaid
graph LR
    subgraph "OptHeap Main Operations"
        OPT_GETFIELD["optimize_GETFIELD_GC<br/>Check cache first"]
        OPT_SETFIELD["optimize_SETFIELD_GC<br/>Store in lazy_set"]
        OPT_GETARRAY["optimize_GETARRAYITEM_GC<br/>Check cache first"]
        OPT_SETARRAY["optimize_SETARRAYITEM_GC<br/>Store in lazy_set"]
    end
    
    subgraph "Cache Management"
        FORCE_LAZY["force_lazy_setfield<br/>Emit pending stores"]
        CLEAN["clean_caches<br/>Invalidate on side effects"]
        REGISTER["register_info<br/>Add to cached_infos"]
    end
    
    subgraph "Guard Handling"
        FORCE_BEFORE_GUARD["force_all_lazy_setfields_and_arrayitems<br/>Called before guards"]
    end
    
    OPT_GETFIELD --> FORCE_LAZY
    OPT_SETFIELD --> REGISTER
    OPT_GETARRAY --> FORCE_LAZY
    OPT_SETARRAY --> REGISTER
    
    FORCE_BEFORE_GUARD --> FORCE_LAZY
    CLEAN --> FORCE_LAZY
```

**Diagram: OptHeap Method Relationships**

**Sources:** [rpython/jit/metainterp/optimizeopt/heap.py:507-600](), [rpython/jit/metainterp/optimizeopt/heap.py:639-700]()

## Object Virtualization (OptVirtualize)

The `OptVirtualize` pass eliminates heap allocations for objects that never escape their local scope. Instead of creating actual objects in memory, it tracks virtual objects whose field values are stored in the optimizer's state.

### Virtual Object Creation

```mermaid
graph TB
    subgraph "Allocation Operations"
        NEW_VTABLE["NEW_WITH_VTABLE<br/>Create instance"]
        NEW_ARRAY["NEW_ARRAY<br/>Create array"]
        NEW_ARRAY_CLEAR["NEW_ARRAY_CLEAR<br/>Create zeroed array"]
        NEW_STRUCT["NEW<br/>Create struct"]
    end
    
    subgraph "Virtualization Decision"
        CHECK_SIZE["Check array size<br/>reasonable_array_index()"]
        MAKE_VIRTUAL["make_virtual()<br/>make_varray()<br/>make_vstruct()"]
    end
    
    subgraph "Virtual Info Types"
        INSTANCE_INFO["InstancePtrInfo<br/>is_virtual=True"]
        ARRAY_INFO["ArrayPtrInfo<br/>is_virtual=True"]
        STRUCT_INFO["StructPtrInfo<br/>is_virtual=True"]
        ARRAY_STRUCT_INFO["ArrayStructInfo<br/>is_virtual=True"]
    end
    
    NEW_VTABLE --> MAKE_VIRTUAL
    NEW_ARRAY --> CHECK_SIZE
    CHECK_SIZE --> MAKE_VIRTUAL
    NEW_ARRAY_CLEAR --> CHECK_SIZE
    NEW_STRUCT --> MAKE_VIRTUAL
    
    MAKE_VIRTUAL --> INSTANCE_INFO
    MAKE_VIRTUAL --> ARRAY_INFO
    MAKE_VIRTUAL --> STRUCT_INFO
    MAKE_VIRTUAL --> ARRAY_STRUCT_INFO
```

**Diagram: Virtual Object Creation Flow**

When an allocation operation is encountered, `OptVirtualize` attempts to create a virtual object instead. The operation is replaced with one that has virtual info attached, and the allocation itself is not emitted. Field/element values are tracked in the info object's internal state.

**Sources:** [rpython/jit/metainterp/optimizeopt/virtualize.py:20-60](), [rpython/jit/metainterp/optimizeopt/virtualize.py:90-150]()

### Escape Analysis and Forcing

Virtual objects must be "forced" (materialized into actual heap allocations) when they escape:

1. **Passed to non-pure calls**: Functions might store the object elsewhere
2. **Stored in non-virtual objects**: Creates an escape path
3. **Returned from the trace**: Must exist in memory for caller
4. **Used in operations that require real pointers**: Some operations can't work with virtual objects

The forcing mechanism is implemented in `force_box()` methods on info classes:

```mermaid
sequenceDiagram
    participant Optimizer
    participant VirtualInfo
    participant OptEarlyForce
    
    Note over Optimizer: Need real pointer for operation
    Optimizer->>VirtualInfo: force_box(op)
    
    alt Object is still virtual
        VirtualInfo->>VirtualInfo: Check if immutable + const fields
        alt Immutable with constants
            VirtualInfo->>Optimizer: constant_fold(op)
            Note over VirtualInfo: Convert to ConstPtr
        else Must materialize
            VirtualInfo->>OptEarlyForce: emit_allocation(opinfo)
            OptEarlyForce->>OptEarlyForce: Emit NEW operation
            OptEarlyForce->>OptEarlyForce: Emit SETFIELDs for all fields
            OptEarlyForce-->>VirtualInfo: Return real box
            Note over VirtualInfo: Mark as_is_virtual=False
        end
    else Already forced
        VirtualInfo-->>Optimizer: Return existing box
    end
```

**Diagram: Virtual Object Forcing Process**

**Sources:** [rpython/jit/metainterp/optimizeopt/info.py:137-200](), [rpython/jit/metainterp/optimizeopt/optimizer.py:305-365]()

### Virtual Object Field Access Optimization

When fields are accessed on virtual objects, no actual memory operations occur:

```python
# Original trace:
p1 = new_with_vtable(ConstClass(Node))  # Allocation
setfield_gc(p1, i0, descr=valuedescr)    # Store
i1 = getfield_gc(p1, descr=valuedescr)   # Load
# ... p1 never escapes ...

# After virtualization:
# (no operations emitted, i1 = i0 is tracked in optimizer state)
```

The `optimize_GETFIELD_GC` method in `OptVirtualize` checks if the target is virtual and returns the cached field value directly without emitting any operation.

**Sources:** [rpython/jit/metainterp/optimizeopt/virtualize.py:180-220](), [rpython/jit/metainterp/optimizeopt/virtualize.py:260-300]()

## Virtual Object Information System

The info classes in `info.py` represent knowledge about pointer values, including virtual object state.

### AbstractVirtualPtrInfo Hierarchy

```mermaid
classDiagram
    class AbstractInfo {
        +force_box(op, optforce)
        +is_virtual()
    }
    
    class PtrInfo {
        +is_nonnull()
        +is_null()
        +get_descr()
        +getnullness()
    }
    
    class NonNullPtrInfo {
        +last_guard_pos
        +mark_last_guard()
        +get_last_guard()
    }
    
    class AbstractVirtualPtrInfo {
        +_is_virtual
        +descr
        +force_box()
        +is_virtual()
    }
    
    class AbstractStructPtrInfo {
        +_fields
        +getfield()
        +setfield()
        +init_fields()
    }
    
    class VirtualPtrInfo {
        +_known_class
    }
    
    class ArrayPtrInfo {
        +_items
        +lenbound
        +getitem()
        +setitem()
    }
    
    AbstractInfo <|-- PtrInfo
    PtrInfo <|-- NonNullPtrInfo
    NonNullPtrInfo <|-- AbstractVirtualPtrInfo
    AbstractVirtualPtrInfo <|-- AbstractStructPtrInfo
    AbstractStructPtrInfo <|-- VirtualPtrInfo
    AbstractVirtualPtrInfo <|-- ArrayPtrInfo
```

**Diagram: Virtual Object Info Class Hierarchy**

**Sources:** [rpython/jit/metainterp/optimizeopt/info.py:17-200](), [rpython/jit/metainterp/optimizeopt/info.py:400-600]()

### Field Storage in Virtual Objects

Virtual instances and structs store their fields in the `_fields` list, indexed by field descriptor:

- Each element corresponds to a field position
- Stores the box/const representing the field value
- Initially filled with `None` (unknown) or default constants
- Updated by setfield operations during optimization

Virtual arrays store elements in the `_items` dictionary:

- Keys are integer indices
- Values are boxes/consts representing array elements
- Not all indices need to be present (sparse representation)
- Unknown indices return `None`

**Sources:** [rpython/jit/metainterp/optimizeopt/info.py:596-700](), [rpython/jit/metainterp/optimizeopt/info.py:800-900]()

## Integration with Optimization Pipeline

The heap and virtualization passes integrate tightly with other optimizer components:

### Interaction with IntBounds

The integer bounds optimizer (`OptIntBounds`) runs before heap optimization. When virtual arrays are created, their lengths are tracked as `IntBound` objects in the `lenbound` field, allowing the optimizer to:

- Eliminate bounds checks when index is provably in range
- Remove `ARRAYLEN_GC` operations on virtual arrays
- Optimize loops that iterate over virtual arrays

**Sources:** [rpython/jit/metainterp/optimizeopt/info.py:811-850]()

### Interaction with OptUnroll  

The loop unrolling pass (`OptUnroll`) needs to export and import virtual state between preamble and peeled loop. The `VirtualStateConstructor` creates abstract representations of virtual objects that can be matched across iterations.

```mermaid
graph LR
    subgraph "Preamble"
        PREAMBLE_VIRTUAL["Virtual objects<br/>in preamble"]
        EXPORT["export_state()<br/>VirtualState"]
    end
    
    subgraph "Peeled Loop"
        IMPORT["import_state()<br/>Match virtual states"]
        LOOP_VIRTUAL["Virtual objects<br/>in loop"]
    end
    
    subgraph "VirtualState Matching"
        VIRTUALSTATE["VirtualState<br/>Abstract representation"]
        MATCH["generalization_of()<br/>Check compatibility"]
    end
    
    PREAMBLE_VIRTUAL --> EXPORT
    EXPORT --> VIRTUALSTATE
    VIRTUALSTATE --> MATCH
    MATCH --> IMPORT
    IMPORT --> LOOP_VIRTUAL
```

**Diagram: Virtual State Export/Import for Loop Unrolling**

**Sources:** [rpython/jit/metainterp/optimizeopt/unroll.py:100-150](), [rpython/jit/metainterp/optimizeopt/virtualstate.py:1-100]()

### Pending Fields and Resume Data

Before emitting guard operations, the optimizer must ensure all virtual object state is properly recorded in resume data. The `pendingfields` mechanism tracks:

- Virtual objects that need to be included in the guard's failargs
- Their current field values
- Lazy setfields that must be forced

The `ResumeDataVirtualAdder` class walks virtual object graphs to generate complete resume information, allowing deoptimization to reconstruct the heap state if the guard fails.

**Sources:** [rpython/jit/metainterp/optimizeopt/optimizer.py:722-752](), [rpython/jit/metainterp/optimizeopt/heap.py:787-850]()

## Example Transformations

### Example 1: Simple Virtual Object Elimination

```
# Before optimization:
[i0]
p1 = new_with_vtable(ConstClass(Node))
setfield_gc(p1, i0, descr=valuedescr)
i1 = getfield_gc(p1, descr=valuedescr)
i2 = int_add(i1, 1)
escape_n(i2)
jump(i0)

# After virtualization:
[i0]
i2 = int_add(i0, 1)
escape_n(i2)
jump(i0)
```

The `new_with_vtable`, `setfield_gc`, and `getfield_gc` operations are completely eliminated because `p1` never escapes.

**Sources:** [rpython/jit/metainterp/optimizeopt/test/test_optimizeheap.py:100-200]()

### Example 2: Forced Virtual Object

```
# Before optimization:
[i0]
p1 = new_with_vtable(ConstClass(Node))
setfield_gc(p1, i0, descr=valuedescr)
escape_r(p1)  # p1 escapes!
jump(i0)

# After virtualization:
[i0]
p1 = new_with_vtable(ConstClass(Node))
setfield_gc(p1, i0, descr=valuedescr)
escape_r(p1)
jump(i0)
```

The virtual object must be forced because it escapes through `escape_r`. The allocation and store remain in the optimized trace.

**Sources:** [rpython/jit/metainterp/optimizeopt/test/test_optimizeheap.py:300-400]()

### Example 3: Virtual Array with Known Length

```
# Before optimization:
[i0]
p1 = new_array(3, descr=arraydescr)
setarrayitem_gc(p1, 0, i0, descr=arraydescr)
setarrayitem_gc(p1, 1, 10, descr=arraydescr)
i1 = getarrayitem_gc(p1, 0, descr=arraydescr)
i2 = getarrayitem_gc(p1, 1, descr=arraydescr)
i3 = int_add(i1, i2)
escape_n(i3)
jump(i0)

# After virtualization:
[i0]
i3 = int_add(i0, 10)
escape_n(i3)
jump(i0)
```

The array allocation and all array operations are eliminated. The length (3) and element values are tracked in the `ArrayPtrInfo` object.

**Sources:** [rpython/jit/metainterp/optimizeopt/test/test_optimizeheap.py:500-600]()

### Example 4: Lazy Setfield Elimination

```
# Before optimization:
[p0]
setfield_gc(p0, 5, descr=valuedescr)
setfield_gc(p0, 10, descr=valuedescr)  # Overwrites previous!
i0 = getfield_gc(p0, descr=valuedescr)
escape_n(i0)
jump(p0)

# After heap optimization:
[p0]
setfield_gc(p0, 10, descr=valuedescr)
escape_n(10)
jump(p0)
```

The first `setfield_gc(p0, 5)` is never emitted because it's immediately overwritten. The second one is stored in `_lazy_set` and only emitted when needed (before the jump in this case).

**Sources:** [rpython/jit/metainterp/optimizeopt/test/test_optimizeheap.py:1000-1100]()

---

# Page: Loop Unrolling and Virtual State

# Loop Unrolling and Virtual State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/module/pypyjit/test/randomized.py](pypy/module/pypyjit/test/randomized.py)

</details>



## Purpose and Scope

This document describes the `OptUnroll` optimization pass within PyPy's JIT compilation pipeline, which performs loop peeling, preamble generation, and adaptive loop specialization. The pass uses the `VirtualState` abstraction to match and merge loop entry states, enabling the JIT to generate specialized code for different loop entry conditions without creating excessive code duplication.

This is the final major optimization pass in the pipeline. For earlier passes that prepare data for loop unrolling (integer bounds, heap caching, virtual objects), see [Integer Bound Analysis and Rewrite Rules](#3.2.1) and [Heap Optimization and Object Virtualization](#3.2.2). For the overall optimization pipeline architecture, see [Trace Optimization Pipeline](#3.2).

---

## Loop Unrolling Strategy: Preamble vs Peeled Loop

PyPy's loop optimizer employs a two-phase compilation strategy for hot loops: first generating a **preamble** that handles loop entry and potential type/value guards, then generating an optimized **peeled loop** that executes the main loop body repeatedly.

### Preamble Phase

The preamble is the first compiled version of a loop. It:
- Executes once when entering the loop from outside
- Contains guards that check loop entry conditions
- Performs initial heap optimizations and object allocations
- Jumps to the peeled loop for subsequent iterations

### Peeled Loop Phase

The peeled loop is a specialized version optimized for steady-state iteration:
- Assumes conditions verified in the preamble
- Contains fewer guards due to more precise type/value information
- Allows aggressive heap caching and virtual object elimination
- Jumps back to itself for each iteration

```mermaid
graph TB
    Interp["Interpreter<br/>Detects Hot Loop"]
    Trace["Initial Trace<br/>Recording"]
    Preamble["Preamble<br/>Compilation"]
    PreambleExec["Execute<br/>Preamble"]
    PeeledLoop["Peeled Loop<br/>Compilation"]
    LoopExec["Execute<br/>Peeled Loop"]
    GuardFail["Guard<br/>Failure"]
    Bridge["Compile<br/>Bridge"]
    
    Interp --> Trace
    Trace --> Preamble
    Preamble --> PreambleExec
    PreambleExec --> PeeledLoop
    PeeledLoop --> LoopExec
    LoopExec --> |"iterations"| LoopExec
    LoopExec --> |"exit or fail"| GuardFail
    GuardFail --> Bridge
    Bridge --> PreambleExec

    Note1["Preamble:<br/>- Full guards<br/>- Initial heap state<br/>- Setup code"]
    Note2["Peeled Loop:<br/>- Optimized guards<br/>- Virtual objects<br/>- Heap caching"]
    
    Preamble -.-> Note1
    PeeledLoop -.-> Note2
```

**Diagram: Preamble and Peeled Loop Execution Flow**

Sources: Overview from architectural diagrams (Diagram 2)

---

## VirtualState Abstraction

The `VirtualState` system is the core mechanism for determining whether a loop's entry state matches previously compiled code. It represents the abstract state of all values entering a loop, including:
- Concrete types and values
- Virtual (non-materialized) objects
- Integer bounds and constant values
- Pointer relationships

### VirtualState Hierarchy

```mermaid
graph TB
    VirtualState["VirtualState<br/>Complete loop entry state"]
    VirtualStateInfo["VirtualStateInfo<br/>Base class for value state"]
    
    NotVirtualInfo["NotVirtualStateInfo<br/>Concrete runtime values"]
    VirtualInfo["VirtualStateInfo<br/>Virtual/eliminated objects"]
    VStructInfo["VStructStateInfo<br/>Virtual structures/instances"]
    VArrayInfo["VArrayStateInfo<br/>Virtual arrays/lists"]
    
    VirtualState --> |"contains list of"| VirtualStateInfo
    VirtualStateInfo --> NotVirtualInfo
    VirtualStateInfo --> VirtualInfo
    VirtualInfo --> VStructInfo
    VirtualInfo --> VArrayInfo
    
    NotVirtualInfo --> |"stores"| Type["Type information"]
    NotVirtualInfo --> |"stores"| Level["Knowledge level<br/>LEVEL_CONSTANT<br/>LEVEL_KNOWNCLASS<br/>LEVEL_NONNULL"]
    NotVirtualInfo --> |"stores"| IntBounds["Integer bounds<br/>if applicable"]
    
    VStructInfo --> |"stores"| Fields["Field values<br/>as VirtualStateInfo"]
    VArrayInfo --> |"stores"| Items["Array items<br/>as VirtualStateInfo"]
```

**Diagram: VirtualState Class Hierarchy**

Sources: `rpython/jit/metainterp/optimizeopt/virtualstate.py`

### State Matching Process

When a loop is about to execute, the JIT:
1. Constructs a `VirtualState` representing current runtime values
2. Compares this state against previously compiled loop versions
3. If a match is found, jumps to existing compiled code
4. If no match, either compiles a new specialized version or forces virtual objects to concrete values

```mermaid
graph LR
    Entry["Loop<br/>Entry Point"]
    Current["Build Current<br/>VirtualState"]
    Compare["Compare with<br/>Compiled States"]
    Match{"Match<br/>Found?"}
    Reuse["Jump to<br/>Existing Code"]
    Generate["Generate Guards<br/>for Difference"]
    CanAdapt{"Can<br/>Adapt?"}
    ShortPreamble["Compile Short<br/>Preamble"]
    Force["Force Virtual<br/>Objects"]
    NewVersion["Compile New<br/>Loop Version"]
    
    Entry --> Current
    Current --> Compare
    Compare --> Match
    Match --> |"Yes"| Reuse
    Match --> |"No"| Generate
    Generate --> CanAdapt
    CanAdapt --> |"Small diff"| ShortPreamble
    CanAdapt --> |"Too different"| Force
    Force --> NewVersion
    ShortPreamble --> Reuse
```

**Diagram: VirtualState Matching Algorithm**

Sources: `rpython/jit/metainterp/optimizeopt/virtualstate.py`, `rpython/jit/metainterp/optimizeopt/unroll.py`

---

## OptUnroll Implementation

The `OptUnroll` class is the optimization pass responsible for loop unrolling and preamble management. It inherits from the `Optimization` base class and is inserted into the optimization pipeline.

### Key Components

| Component | Purpose |
|-----------|---------|
| `OptUnroll` | Main optimization class for loop handling |
| `UnrollOptimizer` | Specialized optimizer for unroll phase |
| `VirtualState` | Abstract state representation for matching |
| `VirtualStateInfo` subclasses | State for individual values (virtual/concrete) |
| `ShortPreambleBuilder` | Generates adaptive short preambles |

### Loop Processing Pipeline

```mermaid
graph TB
    Start["Loop Trace<br/>Input"]
    OptPipeline["Earlier Optimizations<br/>IntBounds, Heap, Virtualize"]
    UnrollEntry["OptUnroll<br/>propagate_forward"]
    
    IsPreamble{"Is<br/>Preamble?"}
    PreambleOpt["Optimize Preamble<br/>First Pass"]
    BuildState["Build Target<br/>VirtualState"]
    PeeledOpt["Optimize Peeled<br/>Second Pass"]
    
    MatchLoop["Match Loop<br/>Start to End"]
    Compatible{"States<br/>Compatible?"}
    
    EmitPreamble["Emit Preamble<br/>with Jump Target"]
    EmitPeeled["Emit Peeled Loop<br/>Self-Contained"]
    
    ForceVirtuals["Force Some<br/>Virtual Objects"]
    Retry["Retry Optimization"]
    
    Start --> OptPipeline
    OptPipeline --> UnrollEntry
    UnrollEntry --> IsPreamble
    
    IsPreamble --> |"Yes"| PreambleOpt
    IsPreamble --> |"No"| PeeledOpt
    
    PreambleOpt --> BuildState
    BuildState --> PeeledOpt
    
    PeeledOpt --> MatchLoop
    MatchLoop --> Compatible
    
    Compatible --> |"Yes"| EmitPeeled
    Compatible --> |"No"| ForceVirtuals
    ForceVirtuals --> Retry
    Retry --> PreambleOpt
    
    EmitPeeled --> EmitPreamble
```

**Diagram: OptUnroll Processing Flow**

Sources: `rpython/jit/metainterp/optimizeopt/unroll.py`

### Virtual State Generation

For each value at the loop entry, `OptUnroll` generates appropriate `VirtualStateInfo`:

```mermaid
graph TB
    Value["Box/Value at<br/>Loop Entry"]
    Check["optimizer.getinfo(box)"]
    
    IsVirtual{"Is<br/>Virtual?"}
    IsStruct{"Is<br/>Struct?"}
    IsArray{"Is<br/>Array?"}
    
    NotVirtual["NotVirtualStateInfo<br/>- Store type<br/>- Store level<br/>- Store intbounds"]
    VStruct["VStructStateInfo<br/>- Recursively store fields"]
    VArray["VArrayStateInfo<br/>- Recursively store items"]
    
    Value --> Check
    Check --> IsVirtual
    
    IsVirtual --> |"No"| NotVirtual
    IsVirtual --> |"Yes"| IsStruct
    
    IsStruct --> |"Yes"| VStruct
    IsStruct --> |"No"| IsArray
    IsArray --> |"Yes"| VArray
    
    VStruct --> |"for each field"| Check
    VArray --> |"for each item"| Check
```

**Diagram: Virtual State Info Creation**

Sources: `rpython/jit/metainterp/optimizeopt/virtualstate.py`

---

## Short Preamble Optimization

Short preambles are a key technique for adaptive specialization. When a loop is encountered with a slightly different entry state than previously compiled versions, instead of forcing all virtual objects to concrete values, the JIT can generate a small **short preamble** that adapts the state and jumps to existing code.

### Short Preamble Structure

A short preamble:
- Contains minimal guards to verify the new entry state
- Performs necessary adaptations (e.g., unboxing, type checks)
- Creates or adjusts virtual objects to match target state
- Jumps to an existing preamble or peeled loop

```mermaid
graph LR
    subgraph "Main Preamble A"
        MainA["Preamble A<br/>entry state: x=int, y=virtual"]
    end
    
    subgraph "Peeled Loop A"
        LoopA["Optimized Loop A"]
    end
    
    subgraph "Short Preamble B"
        ShortB["Short Preamble B<br/>Adapts: x=int, y=concrete<br/>→ y becomes virtual"]
    end
    
    subgraph "Short Preamble C"
        ShortC["Short Preamble C<br/>Adapts: x=unknown, y=virtual<br/>→ guard x is int"]
    end
    
    Entry1["Entry with<br/>state A"]
    Entry2["Entry with<br/>state B"]
    Entry3["Entry with<br/>state C"]
    
    Entry1 --> MainA
    Entry2 --> ShortB
    Entry3 --> ShortC
    
    MainA --> LoopA
    ShortB --> LoopA
    ShortC --> LoopA
    
    LoopA --> |"iterate"| LoopA
```

**Diagram: Short Preamble Specialization**

Sources: `rpython/jit/metainterp/optimizeopt/unroll.py`

### Inlining Decision

The `OptUnroll` pass decides whether to create a short preamble based on:

| Factor | Threshold | Action |
|--------|-----------|--------|
| Number of differing values | ≤ 5-10 values | Create short preamble |
| Number of required operations | ≤ 20-30 ops | Create short preamble |
| Virtual object complexity | Simple structures | Create short preamble |
| Guard overhead | Low | Create short preamble |
| Otherwise | - | Force virtual objects, recompile full preamble |

### Benefits

Short preambles provide:
- **Adaptive specialization**: Multiple entry paths to same optimized code
- **Code size control**: Avoid exponential explosion of loop versions
- **Performance**: Minimal overhead for state adaptation
- **Flexibility**: Handle varying call sites efficiently

---

## Integration with Other Optimizations

`OptUnroll` is the final major pass in the optimization pipeline and relies heavily on information from earlier passes.

### Dependencies on Earlier Passes

```mermaid
graph TB
    subgraph "Earlier Optimizations"
        IntBounds["OptIntBounds<br/>Integer range analysis"]
        Rewrite["OptRewrite<br/>Constant folding"]
        Heap["OptHeap<br/>Heap caching"]
        Virtualize["OptVirtualize<br/>Allocation elimination"]
    end
    
    subgraph "OptUnroll"
        UnrollMain["OptUnroll<br/>Main logic"]
        StateBuilder["Build VirtualState"]
        Matcher["Match states"]
        Emitter["Emit optimized loop"]
    end
    
    IntBounds --> |"Provides intbounds for<br/>NotVirtualStateInfo"| StateBuilder
    Virtualize --> |"Provides virtual object info<br/>for VirtualStateInfo"| StateBuilder
    Heap --> |"Provides cached values<br/>for optimization decisions"| StateBuilder
    
    StateBuilder --> Matcher
    Matcher --> |"Compatible states"| Emitter
    Matcher --> |"Incompatible states"| ForceDecision["Decision:<br/>Force or Short Preamble"]
    ForceDecision --> |"Force"| Virtualize
    ForceDecision --> |"Short"| Emitter
```

**Diagram: OptUnroll Dependencies**

Sources: `rpython/jit/metainterp/optimizeopt/unroll.py`, optimization pipeline architecture

### Information Flow

| From Pass | Information | Used By OptUnroll For |
|-----------|-------------|----------------------|
| `OptIntBounds` | Integer bounds (`IntBound` objects) | Determining value knowledge level, specialization decisions |
| `OptVirtualize` | Virtual object descriptors (`VirtualValue`, `VStructValue`, `VArrayValue`) | Building `VirtualStateInfo`, deciding whether to force |
| `OptHeap` | Cached heap values (`CachedField`, `CachedArrayItems`) | State matching, optimization opportunities |
| `OptRewrite` | Constant values | State comparison, guard elimination |

### Propagation to Backend

After `OptUnroll` completes:
1. The optimized loop operations are passed to register allocation
2. Virtual objects that couldn't be eliminated are forced to concrete allocations
3. Guards are associated with resume information for deoptimization
4. The final operation sequence goes to the backend code generator

---

## Example: Loop Specialization Scenario

Consider a simple Python loop that operates on list items:

```python
def process_list(items):
    total = 0
    for item in items:
        total += item
    return total
```

### Compilation Phases

**Phase 1: Initial Preamble**
- Trace records generic list iteration
- Guards verify `items` is a list
- List strategy determined at runtime
- Iterator object allocated

**Phase 2: First Peeled Loop**
- `VirtualState` built: list is `W_ListObject`, strategy is `IntegerListStrategy`
- Iterator becomes virtual (eliminated)
- List length checks cached
- Integer bounds propagated for `total`

**Phase 3: Second Call with Different List**
- New `VirtualState`: list is `W_ListObject`, but strategy is `ObjectListStrategy`
- Mismatch detected with existing peeled loop
- Short preamble generated: guard on strategy type, adapt to existing loop if possible
- If incompatible, compile new specialized version

This demonstrates how `VirtualState` matching enables the JIT to reuse compiled code across similar but not identical execution paths.

Sources: General PyPy JIT behavior, optimization pipeline design

---

## Performance Implications

The loop unrolling optimization provides significant performance benefits:

| Benefit | Mechanism | Impact |
|---------|-----------|--------|
| Reduced guard overhead | Preamble absorbs entry guards | 10-30% fewer guards in hot loop |
| Virtual object elimination | Objects never materialized | Eliminates allocation/GC pressure |
| Improved heap caching | Loop-invariant loads hoisted | Reduces memory traffic |
| Adaptive specialization | Short preambles reuse code | Balances specialization vs code size |
| Better register allocation | Longer live ranges in peeled loop | More values kept in registers |

### Trade-offs

The optimization must balance:
- **Compilation time**: More analysis and state matching overhead
- **Code size**: Multiple specialized versions consume memory
- **Execution speed**: Highly optimized hot loops

The short preamble mechanism is crucial for controlling code size explosion while maintaining performance benefits.

Sources: PyPy optimization design philosophy, architectural diagrams

---

## Key Takeaways

1. **Two-Phase Strategy**: Preambles handle entry conditions; peeled loops execute optimized steady-state iterations
2. **VirtualState Abstraction**: Enables precise matching of loop entry states for code reuse
3. **Short Preambles**: Provide adaptive specialization without excessive code duplication
4. **Pipeline Integration**: Relies on information from earlier optimizations (bounds, virtualization, heap caching)
5. **Performance Focus**: Targets hot loops where optimization overhead is justified by execution savings

The `OptUnroll` pass represents the culmination of PyPy's optimization pipeline, leveraging all prior analyses to generate highly specialized, efficient native code for Python loops.

Sources: Overall JIT architecture (Diagram 2), optimization pipeline design

---

# Page: SIMD Vectorization

# SIMD Vectorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpython/jit/backend/ppc/test/test_ppcvector.py](rpython/jit/backend/ppc/test/test_ppcvector.py)
- [rpython/jit/backend/x86/test/test_x86vector.py](rpython/jit/backend/x86/test/test_x86vector.py)
- [rpython/jit/backend/zarch/detect_feature.py](rpython/jit/backend/zarch/detect_feature.py)
- [rpython/jit/backend/zarch/test/test_zarchvector.py](rpython/jit/backend/zarch/test/test_zarchvector.py)
- [rpython/jit/metainterp/optimizeopt/dependency.py](rpython/jit/metainterp/optimizeopt/dependency.py)
- [rpython/jit/metainterp/optimizeopt/guard.py](rpython/jit/metainterp/optimizeopt/guard.py)
- [rpython/jit/metainterp/optimizeopt/schedule.py](rpython/jit/metainterp/optimizeopt/schedule.py)
- [rpython/jit/metainterp/optimizeopt/test/test_costmodel.py](rpython/jit/metainterp/optimizeopt/test/test_costmodel.py)
- [rpython/jit/metainterp/optimizeopt/test/test_dependency.py](rpython/jit/metainterp/optimizeopt/test/test_dependency.py)
- [rpython/jit/metainterp/optimizeopt/test/test_schedule.py](rpython/jit/metainterp/optimizeopt/test/test_schedule.py)
- [rpython/jit/metainterp/optimizeopt/test/test_vecopt.py](rpython/jit/metainterp/optimizeopt/test/test_vecopt.py)
- [rpython/jit/metainterp/optimizeopt/vector.py](rpython/jit/metainterp/optimizeopt/vector.py)
- [rpython/jit/metainterp/optimizeopt/version.py](rpython/jit/metainterp/optimizeopt/version.py)
- [rpython/jit/tool/oparser.py](rpython/jit/tool/oparser.py)

</details>



## Purpose and Scope

This document describes PyPy's SIMD (Single Instruction Multiple Data) vectorization optimization pass, which transforms scalar operations in traced loops into vector operations that execute multiple data elements in parallel. This optimization is applied during the JIT compilation pipeline, specifically in the trace optimization phase. For information about the overall JIT compilation system, see [3](#3). For details on the broader optimization pipeline, see [3.2](#3.2).

The vectorization pass analyzes loop traces to identify isomorphic operations on adjacent memory locations and groups them into "packs" that can be executed using vector instructions (e.g., SSE, AVX on x86, VSX on PowerPC, or SIMD on s390x).

## Overview

The vectorization optimization operates on already-traced loops produced by the meta-tracing JIT. It performs the following high-level steps:

1. **Dependency Analysis**: Constructs a dependency graph of operations
2. **Loop Unrolling**: Unrolls the loop to expose more vectorization opportunities
3. **Pack Formation**: Identifies groups of isomorphic operations (packs) that can be vectorized
4. **Pack Extension**: Follows def-use chains to find more packable operations
5. **Pack Combination**: Merges adjacent packs into larger vector operations
6. **Scheduling**: Reorders operations to emit vector instructions
7. **Guard Strengthening**: Optimizes guard conditions for vectorized code

```mermaid
graph TD
    Input["Loop Trace<br/>(from meta-tracing)"]
    DepGraph["DependencyGraph<br/>build_dependencies()"]
    Unroll["VectorizingOptimizer<br/>unroll_loop_iterations()"]
    FindAdj["find_adjacent_memory_refs()"]
    ExtendPacks["extend_packset()"]
    CombinePacks["combine_packset()"]
    Schedule["VecScheduleState<br/>schedule()"]
    GuardOpt["GuardStrengthenOpt<br/>propagate_all_forward()"]
    Output["Vectorized Loop"]
    
    Input --> DepGraph
    DepGraph --> Unroll
    Unroll --> FindAdj
    FindAdj --> ExtendPacks
    ExtendPacks --> CombinePacks
    CombinePacks --> Schedule
    Schedule --> GuardOpt
    GuardOpt --> Output
```

**Sources:** [rpython/jit/metainterp/optimizeopt/vector.py:122-271]()

## Entry Point

The main entry point for vectorization is the `optimize_vector` function, which coordinates the entire vectorization pipeline:

```mermaid
graph LR
    Entry["optimize_vector()"]
    Setup["VectorLoop<br/>setup_vectorization()"]
    Optimizer["VectorizingOptimizer<br/>run_optimization()"]
    Teardown["teardown_vectorization()"]
    
    Entry --> Setup
    Setup --> Optimizer
    Optimizer --> Teardown
```

The function takes a traced loop and attempts to vectorize it. If vectorization fails (either because the loop is not vectorizable or not profitable), it returns the original loop unchanged.

**Sources:** [rpython/jit/metainterp/optimizeopt/vector.py:122-173]()

## Core Components

### VectorizingOptimizer

The `VectorizingOptimizer` class orchestrates the entire vectorization process:

| Method | Purpose |
|--------|---------|
| `run_optimization()` | Main driver for the vectorization pipeline |
| `linear_find_smallest_type()` | Determines the smallest data type in the loop to calculate unroll factor |
| `get_unroll_count()` | Computes how many times to unroll based on vector register size |
| `unroll_loop_iterations()` | Duplicates loop body to create more vectorization opportunities |
| `find_adjacent_memory_refs()` | Identifies memory operations with consecutive access patterns |
| `extend_packset()` | Follows dependency chains to find additional packable operations |
| `combine_packset()` | Merges packs that can be combined into larger vector operations |

**Sources:** [rpython/jit/metainterp/optimizeopt/vector.py:207-522]()

### Dependency Graph

The `DependencyGraph` class builds a graph representing data dependencies between operations:

```mermaid
graph TD
    DG["DependencyGraph"]
    Node1["Node<br/>(operation wrapper)"]
    Node2["Node"]
    Node3["Node"]
    Dep1["Dependency<br/>(edge)"]
    Dep2["Dependency"]
    
    DG --> Node1
    DG --> Node2
    DG --> Node3
    Node1 -- "provides" --> Dep1
    Dep1 -- "to" --> Node2
    Node2 -- "provides" --> Dep2
    Dep2 -- "to" --> Node3
    
    Node2 -- "depends" --> Dep1
    Node3 -- "depends" --> Dep2
```

Each `Node` wraps a ResOperation and maintains:
- **adjacent_list**: Dependencies this node provides (forward edges)
- **adjacent_list_back**: Dependencies this node depends on (backward edges)
- **memory_ref**: Associated memory reference if this is a load/store
- **pack**: Pack this node belongs to
- **priority**: Scheduling priority

**Sources:** [rpython/jit/metainterp/optimizeopt/dependency.py:131-410](), [rpython/jit/metainterp/optimizeopt/dependency.py:537-833]()

### Memory References and Index Variables

Memory references track array access patterns:

```mermaid
graph LR
    MemRef["MemoryRef"]
    IndexVar["IndexVar<br/>coefficient*(var/divisor)+offset"]
    Array["array box"]
    
    MemRef --> IndexVar
    MemRef --> Array
```

An `IndexVar` represents a linear function of a loop variable:
- **var**: The base variable (e.g., loop index)
- **coefficient**: Multiplier
- **divisor**: Divisor
- **offset**: Constant offset

This allows the system to recognize patterns like `array[i]`, `array[i+1]`, `array[2*i]`, etc., and determine which are adjacent.

**Sources:** [rpython/jit/metainterp/optimizeopt/dependency.py:866-1088]()

## Pack Formation and Extension

### Pack and Pair Classes

A `Pack` represents a group of isomorphic operations that can be vectorized together:

| Attribute | Description |
|-----------|-------------|
| `operations` | List of Node objects representing operations to pack |
| `accumulator` | For reduction operations (sum, product, etc.) |
| `operator` | Operation type (e.g., '+' for INT_ADD) |
| `position` | Position in accumulation chain |

A `Pair` is a special Pack with exactly two operations, used during pack construction.

**Sources:** [rpython/jit/metainterp/optimizeopt/schedule.py:781-1032]()

### Pack Formation Process

```mermaid
graph TD
    FindAdj["find_adjacent_memory_refs()<br/>Find adjacent loads/stores"]
    InitPairs["Create initial Pairs<br/>for adjacent memory ops"]
    ExtendFwd["follow_def_uses()<br/>Follow forward def-use chains"]
    ExtendBwd["follow_use_defs()<br/>Follow backward use-def chains"]
    Combine["combine_packset()<br/>Merge Pairs into larger Packs"]
    Split["split_overloaded_packs()<br/>Split packs exceeding vector reg size"]
    
    FindAdj --> InitPairs
    InitPairs --> ExtendFwd
    ExtendFwd --> ExtendBwd
    ExtendBwd --> Combine
    Combine --> Split
```

The `extend_packset()` method iteratively grows packs by:
1. Following **forward dependencies** (`follow_def_uses`): If operations A and B are packed, and both produce results used by operations C and D respectively, try to pack C and D
2. Following **backward dependencies** (`follow_use_defs`): If operations A and B are packed, and both use results from operations E and F respectively, try to pack E and F

**Sources:** [rpython/jit/metainterp/optimizeopt/vector.py:404-497]()

### Isomorphism Check

Two operations are isomorphic if they:
- Have the same opcode
- Have compatible types
- Have matching immediate operands (constants)
- Are not guards with different conditions

**Sources:** [rpython/jit/metainterp/optimizeopt/vector.py:670-697]()

## Scheduling

Once packs are formed, the scheduler must emit operations in dependency-respecting order while inserting vector operations.

### SchedulerState

The base `SchedulerState` class provides generic scheduling:

| Attribute | Purpose |
|-----------|---------|
| `graph` | DependencyGraph to schedule |
| `oplist` | Output list of scheduled operations |
| `worklist` | Priority queue of ready-to-emit nodes |
| `seen` | Set of emitted operations |
| `delayed` | Operations that can be delayed until needed |
| `renamer` | Renamer to handle SSA variable renaming |

**Sources:** [rpython/jit/metainterp/optimizeopt/schedule.py:30-238]()

### VecScheduleState

`VecScheduleState` extends `SchedulerState` with vectorization-specific logic:

```mermaid
graph TD
    TryEmit["try_emit_or_delay()"]
    CheckPack{Is this node<br/>part of a pack?}
    EmitPack["Turn entire pack<br/>into vector operation"]
    EmitScalar["Emit scalar operation"]
    Unpack["ensure_args_unpacked()<br/>Unpack vector boxes if needed"]
    
    TryEmit --> CheckPack
    CheckPack -- Yes --> EmitPack
    CheckPack -- No --> EmitScalar
    EmitPack --> Unpack
    EmitScalar --> Unpack
```

Key responsibilities:
- **turn_into_vector()**: Converts a pack into a single vector operation
- **prepare_arguments()**: Ensures arguments are in vector form (packing or expanding scalars)
- **ensure_args_unpacked()**: Extracts scalar values from vectors when needed by non-vectorized operations
- **expand()**: Creates vector operations that broadcast scalar values

**Sources:** [rpython/jit/metainterp/optimizeopt/schedule.py:584-780]()

### Vector Operation Creation

When turning a pack into a vector operation, the system must handle several cases:

```mermaid
graph TD
    Pack["Pack of N operations"]
    PrepArgs["prepare_arguments()"]
    CheckArg{Argument type?}
    VecArg["Already vector<br/>Check alignment/size"]
    ScalarConst["Constant<br/>expand() - broadcast"]
    ScalarVar["Variable<br/>expand() - pack into vector"]
    CreateVecOp["VecOperation<br/>VecOperationNew"]
    
    Pack --> PrepArgs
    PrepArgs --> CheckArg
    CheckArg -- Vector --> VecArg
    CheckArg -- Constant --> ScalarConst
    CheckArg -- Variable --> ScalarVar
    VecArg --> CreateVecOp
    ScalarConst --> CreateVecOp
    ScalarVar --> CreateVecOp
```

The `expand()` function handles scalar arguments by:
1. Checking if expansion already exists (reuse)
2. For uniform values (same across pack): Create `vec_expand` operation
3. For heterogeneous values: Create `vec_pack` operations to assemble vector

**Sources:** [rpython/jit/metainterp/optimizeopt/schedule.py:322-583]()

## Vector Operations

The system generates several types of vector operations:

| Operation | Purpose | Example |
|-----------|---------|---------|
| `VEC_LOAD_I/F` | Load multiple values | Load 4 floats from array |
| `VEC_STORE` | Store multiple values | Store 4 ints to array |
| `VEC_INT_ADD` | Vector arithmetic | Add two vectors element-wise |
| `VEC_FLOAT_MUL` | Vector arithmetic | Multiply two float vectors |
| `VEC_PACK` | Assemble vector | Pack 2 scalars into vector |
| `VEC_UNPACK` | Extract elements | Extract element from vector |
| `VEC_EXPAND` | Broadcast scalar | Replicate scalar to all lanes |
| `VEC_INT_SIGNEXT` | Type conversion | Sign-extend integers |
| `VEC_CAST_*` | Type casting | Cast float to int vectors |

**Sources:** [rpython/jit/metainterp/optimizeopt/schedule.py:322-583](), [rpython/jit/metainterp/resoperation.py]() (referenced)

## Cost Model

The `GenericCostModel` evaluates whether vectorization is profitable by tracking:

```mermaid
graph LR
    Savings["savings counter<br/>(starts at 0)"]
    PackBenefit["+benefit from packing<br/>N operations into 1"]
    UnpackCost["-cost of unpacking<br/>vector elements"]
    CastCost["-cost of type conversions"]
    PackCost["-cost of assembling vectors"]
    Decision{savings >= threshold?}
    
    Savings --> PackBenefit
    PackBenefit --> UnpackCost
    UnpackCost --> CastCost
    CastCost --> PackCost
    PackCost --> Decision
    Decision -- Yes --> Profitable
    Decision -- No --> NotProfitable
```

Key methods:
- `record_pack_savings()`: Adds benefit from vectorizing a pack
- `record_vector_unpack()`: Subtracts cost of extracting elements
- `record_vector_pack()`: Subtracts cost of building vectors
- `record_cast_int()`: Subtracts cost of type conversions
- `profitable()`: Returns whether `savings >= threshold`

**Sources:** [rpython/jit/metainterp/optimizeopt/vector.py:601-658]()

## Guard Strengthening

The `GuardStrengthenOpt` optimization strengthens or eliminates guards in vectorized loops:

```mermaid
graph TD
    Collect["collect_guard_information()"]
    Guards["Guards on same variable"]
    Compare{Does guard A<br/>imply guard B?}
    Strengthen["Replace B with A<br/>Mark B as not emitted"]
    Keep["Keep both guards"]
    Eliminate["eliminate_guards()<br/>Emit strengthened guards only"]
    
    Collect --> Guards
    Guards --> Compare
    Compare -- Yes --> Strengthen
    Compare -- No --> Keep
    Strengthen --> Eliminate
    Keep --> Eliminate
```

For example:
- If `guard(i < 10)` appears before `guard(i < 20)`, the second is implied by the first
- If `guard(i >= 5)` and `guard(i >= 10)` both exist, strengthen to `guard(i >= 10)`

This reduces the number of guard checks in vectorized code.

**Sources:** [rpython/jit/metainterp/optimizeopt/guard.py:165-302]()

## Loop Unrolling

Before vectorization, the loop is unrolled to create multiple iterations in the trace:

```mermaid
graph LR
    Original["Original loop:<br/>label(i)<br/>body<br/>jump(i+1)"]
    Unroll["unroll_loop_iterations(N)"]
    Unrolled["Unrolled N times:<br/>label(i)<br/>body<br/>body'<br/>body''<br/>jump(i+N)"]
    
    Original --> Unroll
    Unroll --> Unrolled
```

The unroll factor is calculated based on:
- Vector register size (e.g., 16 bytes for SSE)
- Smallest type size in loop (e.g., 4 bytes for float)
- Unroll factor = `vec_reg_size / smallest_type_size - 1`

For example, with 16-byte vectors and 4-byte floats: unroll factor = 16/4 - 1 = 3 (creating 4 total iterations).

**Sources:** [rpython/jit/metainterp/optimizeopt/vector.py:273-357]()

## Architecture Support

The vectorization system is designed to support multiple CPU architectures:

| Architecture | Vector Extension | Register Size | Test File |
|--------------|------------------|---------------|-----------|
| x86/x86-64 | SSE/AVX | 16-32 bytes | test_x86vector.py |
| PowerPC | VSX | 16 bytes | test_ppcvector.py |
| s390x | SIMD | 16 bytes | test_zarchvector.py |

Each backend provides a `vector_ext` object that defines:
- `vec_size()`: Size of vector registers
- `get_operation_restriction()`: Returns restrictions for vector operations
- Supported operations and type combinations

**Sources:** [rpython/jit/backend/x86/test/test_x86vector.py:1-170](), [rpython/jit/backend/ppc/test/test_ppcvector.py:1-31](), [rpython/jit/backend/zarch/test/test_zarchvector.py:1-27]()

## Example Transformation

Consider a simple loop that adds two arrays:

**Input trace (unrolled):**
```
f10 = raw_load_f(p0, i0, descr=double)
f11 = raw_load_f(p1, i0, descr=double)
f12 = float_add(f10, f11)
raw_store(p2, i0, f12, descr=double)
f13 = raw_load_f(p0, i1, descr=double)
f14 = raw_load_f(p1, i1, descr=double)
f15 = float_add(f13, f14)
raw_store(p2, i1, f15, descr=double)
```

**After vectorization:**
```
v10[2xf64] = vec_load_f(p0, i0, 1, 0, descr=double)
v11[2xf64] = vec_load_f(p1, i0, 1, 0, descr=double)
v12[2xf64] = vec_float_add(v10[2xf64], v11[2xf64])
vec_store(p2, i0, v12[2xf64], 1, 0, descr=double)
```

This transforms 8 scalar operations into 4 vector operations, potentially doubling throughput.

**Sources:** [rpython/jit/metainterp/optimizeopt/test/test_vecopt.py:626-653]()

## Key Data Structures Summary

```mermaid
classDiagram
    class VectorizingOptimizer {
        +PackSet packset
        +CPU cpu
        +run_optimization()
        +unroll_loop_iterations()
        +find_adjacent_memory_refs()
    }
    
    class PackSet {
        +list~Pack~ packs
        +add_pack()
        +combine()
        +split_overloaded_packs()
    }
    
    class Pack {
        +list~Node~ operations
        +numops()
        +leftmost()
        +rightmost()
    }
    
    class DependencyGraph {
        +list~Node~ nodes
        +dict memory_refs
        +build_dependencies()
    }
    
    class VecScheduleState {
        +DependencyGraph graph
        +PackSet packset
        +CostModel costmodel
        +schedule()
    }
    
    class Node {
        +ResOperation op
        +Pack pack
        +list adjacent_list
        +MemoryRef memory_ref
    }
    
    VectorizingOptimizer --> PackSet
    VectorizingOptimizer --> DependencyGraph
    VectorizingOptimizer --> VecScheduleState
    PackSet --> Pack
    Pack --> Node
    DependencyGraph --> Node
    VecScheduleState --> DependencyGraph
    VecScheduleState --> PackSet
```

**Sources:** [rpython/jit/metainterp/optimizeopt/vector.py:207-522](), [rpython/jit/metainterp/optimizeopt/schedule.py:30-1032](), [rpython/jit/metainterp/optimizeopt/dependency.py:131-833]()

---

# Page: Backend Code Generation

# Backend Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



## Purpose and Scope

This document describes PyPy's backend code generation system, which takes optimized traces from the JIT compiler and generates native machine code for execution. The backend handles register allocation, instruction selection, GC integration, and guard failure recovery.

For information about the optimization passes that produce the traces processed by the backend, see [Trace Optimization Pipeline](#3.2). For details on how the JIT system executes and records traces before optimization, see [JIT Architecture](#3.1).

## Backend Architecture Overview

The backend transforms optimized ResOperation traces into executable machine code through several coordinated phases: GC rewriting, register allocation, and assembly generation.

```mermaid
graph TB
    subgraph "Input"
        OptTrace["Optimized Trace<br/>ResOperation[]"]
        LoopToken["JitCellToken<br/>CompiledLoopToken"]
    end
    
    subgraph "AbstractLLCPU Interface"
        CompileLoop["compile_loop()<br/>compile_bridge()"]
        CPU["AbstractLLCPU<br/>Platform abstraction"]
    end
    
    subgraph "GC Rewriting Phase"
        GCRewriter["GcRewriterAssembler<br/>rewrite_assembler()"]
        NewOps["Modified operations<br/>+ write barriers<br/>+ allocation fastpath"]
    end
    
    subgraph "Register Allocation Phase"
        RegAlloc["RegAlloc<br/>walk_operations()"]
        GPRManager["RegisterManager<br/>gpr_reg_mgr_cls"]
        XMMManager["RegisterManager<br/>xmm_reg_mgr_cls"]
        FrameMgr["FrameManager<br/>Stack slots"]
    end
    
    subgraph "Assembly Generation Phase"
        Assembler["BaseAssembler<br/>_assemble()"]
        X86Asm["Assembler386<br/>x86 instructions"]
        ARMAsm["AssemblerARM<br/>ARM instructions"]
        MachineCode["Machine Code<br/>Executable bytes"]
    end
    
    subgraph "Guard Failure Handling"
        GuardTokens["GuardToken[]<br/>Recovery info"]
        FailureCode["Failure recovery<br/>trampolines"]
    end
    
    OptTrace --> CompileLoop
    LoopToken --> CompileLoop
    CompileLoop --> CPU
    CPU --> GCRewriter
    GCRewriter --> NewOps
    NewOps --> RegAlloc
    RegAlloc --> GPRManager
    RegAlloc --> XMMManager
    RegAlloc --> FrameMgr
    GPRManager --> Assembler
    XMMManager --> Assembler
    FrameMgr --> Assembler
    Assembler --> X86Asm
    Assembler --> ARMAsm
    X86Asm --> MachineCode
    ARMAsm --> MachineCode
    RegAlloc --> GuardTokens
    GuardTokens --> FailureCode
    FailureCode --> MachineCode
```

**Sources:** [rpython/jit/backend/llsupport/llmodel.py:1-100](), [rpython/jit/backend/x86/assembler.py:47-95](), [rpython/jit/backend/x86/regalloc.py:169-240]()

## AbstractLLCPU Interface

The `AbstractLLCPU` class provides the platform-independent interface for backend compilation. Platform-specific backends (x86, ARM) inherit from this class and implement the actual code generation.

### Key Methods and Flow

```mermaid
graph LR
    subgraph "AbstractLLCPU Methods"
        CompileLoop["compile_loop()<br/>inputargs, operations"]
        CompileBridge["compile_bridge()<br/>faildescr, inputargs, operations"]
        ExecuteToken["execute_token()<br/>looptoken, *args"]
    end
    
    subgraph "Platform Implementation"
        X86CPU["CPU386/CPU_X86_64"]
        ARMCPU["CPU_ARM"]
    end
    
    subgraph "Assembler Delegation"
        AssembleLoop["assemble_loop()<br/>Assembler386"]
        AssembleBridge["assemble_bridge()<br/>Assembler386"]
        Materialize["materialize()<br/>Write to memory"]
    end
    
    CompileLoop --> X86CPU
    CompileLoop --> ARMCPU
    CompileBridge --> X86CPU
    CompileBridge --> ARMCPU
    X86CPU --> AssembleLoop
    X86CPU --> AssembleBridge
    ARMCPU --> AssembleLoop
    ARMCPU --> AssembleBridge
    AssembleLoop --> Materialize
    AssembleBridge --> Materialize
```

The `AbstractLLCPU` maintains:
- **GC descriptor** (`gc_ll_descr`): Provides GC-specific operations like allocation and write barriers
- **Descriptor caches**: Field, array, call, and size descriptors for type operations
- **Memory manager** (`asmmemmgr`): Manages executable memory regions
- **Profile agent**: Optional oprofile/perf integration

**Sources:** [rpython/jit/backend/llsupport/llmodel.py:29-150](), [rpython/jit/backend/x86/runner.py:1-50]()

## Register Allocation

Register allocation assigns variables in the trace to physical registers or stack locations. PyPy uses a linear scan algorithm with lifetime tracking.

### RegisterManager and FrameManager

```mermaid
graph TB
    subgraph "RegAlloc Coordinator"
        RegAllocMain["RegAlloc<br/>walk_operations()"]
        Longevity["Lifetime tracking<br/>compute_vars_longevity()"]
    end
    
    subgraph "Register Managers"
        GPRMgr["X86RegisterManager<br/>Integer/Pointer registers"]
        XMMMgr["X86XMMRegisterManager<br/>Float/Vector registers"]
        AllRegs["all_regs = [ecx, eax, edx, ...]"]
        FreeRegs["free_regs list<br/>Available registers"]
        Bindings["reg_bindings<br/>box -> RegLoc mapping"]
    end
    
    subgraph "Frame Manager"
        FrameMgr["X86FrameManager<br/>Stack slot allocation"]
        FramePos["frame_pos(i, type)<br/>Returns FrameLoc"]
        BoxesInFrame["boxes_in_frame[]<br/>Stack slot contents"]
    end
    
    subgraph "Location Types"
        RegLoc["RegLoc<br/>Physical register"]
        FrameLoc["FrameLoc<br/>Stack slot + offset"]
        ImmedLoc["ImmedLoc<br/>Immediate constant"]
    end
    
    RegAllocMain --> Longevity
    RegAllocMain --> GPRMgr
    RegAllocMain --> XMMMgr
    RegAllocMain --> FrameMgr
    GPRMgr --> AllRegs
    GPRMgr --> FreeRegs
    GPRMgr --> Bindings
    XMMMgr --> FreeRegs
    XMMMgr --> Bindings
    FrameMgr --> FramePos
    FrameMgr --> BoxesInFrame
    Bindings --> RegLoc
    FrameMgr --> FrameLoc
```

### Register Allocation Algorithm

The `RegAlloc` class coordinates register allocation during the `walk_operations()` method:

1. **Lifetime Analysis**: `compute_vars_longevity()` determines when each variable is first defined and last used [rpython/jit/backend/llsupport/regalloc.py:240-300]()

2. **Operation Processing**: For each operation:
   - Call operation-specific `consider_*()` method (e.g., `consider_int_add`)
   - Ensure arguments are in registers: `make_sure_var_in_reg()`
   - Allocate result location: `force_allocate_reg()`
   - Free dead variables: `possibly_free_var()`

3. **Spilling**: When registers are exhausted:
   - `RegisterManager` finds best candidate using furthest-use heuristic
   - Generates spill code to save register to frame
   - Updates bindings to reflect new location

### Platform-Specific Register Sets

**x86-32:**
```python
all_regs = [ecx, eax, edx, ebx, esi, edi]  # 6 GPRs
xmm_regs = [xmm0-xmm7]  # 8 float registers
```

**x86-64:**
```python
all_regs = [ecx, eax, edx, ebx, esi, edi, r8, r9, r10, r12, r13, r14, r15]  # 13 GPRs
xmm_regs = [xmm0-xmm14]  # 15 float registers (xmm15 reserved as scratch)
```

**Sources:** [rpython/jit/backend/x86/regalloc.py:45-163](), [rpython/jit/backend/llsupport/regalloc.py:62-320]()

## Assembly Generation

The assembler takes register-allocated operations and emits actual machine instructions. Each platform has a specialized assembler class.

### Assembler Class Hierarchy

```mermaid
graph TB
    BaseAssembler["BaseAssembler<br/>Common functionality"]
    Assembler386["Assembler386<br/>x86/x86-64 backend"]
    AssemblerARM["AssemblerARM<br/>ARM backend"]
    
    BaseAssembler --> Assembler386
    BaseAssembler --> AssemblerARM
    
    subgraph "BaseAssembler Responsibilities"
        SetupOnce["setup_once()<br/>Build support code"]
        Setup["setup(looptoken)<br/>Initialize per-trace"]
        AssembleMethod["_assemble(regalloc)<br/>Main loop"]
        GuardFailure["write_pending_failure_recoveries()<br/>Guard trampolines"]
    end
    
    subgraph "Assembler386 Specifics"
        MC["MachineCodeBlockWrapper<br/>Instruction buffer"]
        CallHeader["_call_header_with_stack_check()<br/>Entry prologue"]
        CallFooter["_call_footer()<br/>Exit epilogue"]
        RegAllocPerform["regalloc_perform(op)<br/>Emit single operation"]
    end
    
    BaseAssembler --> SetupOnce
    BaseAssembler --> Setup
    BaseAssembler --> AssembleMethod
    BaseAssembler --> GuardFailure
    Assembler386 --> MC
    Assembler386 --> CallHeader
    Assembler386 --> CallFooter
    Assembler386 --> RegAllocPerform
```

### Assembly Generation Process

The main assembly loop in `_assemble()` processes operations:

```mermaid
sequenceDiagram
    participant RegAlloc
    participant Assembler
    participant MC as MachineCodeBlockWrapper
    
    RegAlloc->>Assembler: walk_operations(inputargs, ops)
    loop For each operation
        RegAlloc->>RegAlloc: consider_operation()
        RegAlloc->>RegAlloc: Allocate registers/locations
        RegAlloc->>Assembler: perform(op, arglocs, result_loc)
        Assembler->>Assembler: regalloc_perform(op, arglocs, result_loc)
        Assembler->>MC: Emit instruction(s)
    end
    RegAlloc->>Assembler: write_pending_failure_recoveries()
    Assembler->>MC: Emit guard trampolines
```

### x86 Instruction Emission Examples

For `INT_ADD` operation [rpython/jit/backend/x86/assembler.py:1150-1180]():
```python
# arglocs = [source1, source2, result]
if isinstance(arglocs[0], ImmedLoc):
    self.mc.ADD_ri(arglocs[2].value, arglocs[1].value, arglocs[0].getint())
elif isinstance(arglocs[1], ImmedLoc):
    self.mc.ADD_ri(arglocs[2].value, arglocs[0].value, arglocs[1].getint())
else:
    self.mc.ADD_rr(arglocs[2].value, arglocs[0].value, arglocs[1].value)
```

For `CALL_R` operation [rpython/jit/backend/x86/assembler.py:1800-1850]():
- Save registers using `callbuilder.CallBuilder64`
- Push arguments according to calling convention
- Emit `CALL` instruction
- Handle potential GC and exception
- Restore registers

**Sources:** [rpython/jit/backend/x86/assembler.py:47-230](), [rpython/jit/backend/llsupport/assembler.py:1-100](), [rpython/jit/backend/arm/assembler.py:34-160]()

## GC Integration via GcRewriterAssembler

The `GcRewriterAssembler` transforms high-level memory operations into GC-aware sequences before register allocation. This is crucial for proper garbage collection.

### Transformation Examples

```mermaid
graph LR
    subgraph "Original Operations"
        New["NEW_WITH_VTABLE<br/>sizedescr"]
        SetField["SETFIELD_GC<br/>obj, value, descr"]
        NewArray["NEW_ARRAY<br/>length, arraydescr"]
    end
    
    subgraph "Transformed Operations"
        MallocNursery["CALL_MALLOC_NURSERY<br/>Fast path allocation"]
        CheckMemErr["CHECK_MEMORY_ERROR<br/>If allocation failed"]
        InitFields["GC_STORE ops<br/>Initialize fields to zero"]
        WriteBarrier["COND_CALL_GC_WB<br/>Write barrier check"]
        StoreField["GC_STORE<br/>Actual store operation"]
    end
    
    New --> MallocNursery
    MallocNursery --> CheckMemErr
    CheckMemErr --> InitFields
    SetField --> WriteBarrier
    WriteBarrier --> StoreField
    NewArray --> MallocNursery
```

### Key Rewriting Operations

1. **Allocation Rewriting** [rpython/jit/backend/llsupport/rewrite.py:380-450]():
   - `NEW` → `CALL_MALLOC_NURSERY` (inline fastpath) or `CALL_R` (slowpath)
   - Combines multiple allocations into single nursery bump
   - Adds zero-initialization for GC fields

2. **Write Barrier Insertion** [rpython/jit/backend/llsupport/rewrite.py:470-550]():
   - Before `SETFIELD_GC` and `SETARRAYITEM_GC`
   - Skips barrier for freshly allocated objects
   - Emits `COND_CALL_GC_WB` conditional call

3. **Memory Operation Lowering** [rpython/jit/backend/llsupport/rewrite.py:212-270]():
   - `GETFIELD_GC` → `GC_LOAD` with offset/size
   - `SETFIELD_GC` → `GC_STORE` with offset/size
   - `GETARRAYITEM_GC` → `GC_LOAD_INDEXED` with scale/base
   - Simplifies backend by reducing operation types

### GcRewriterAssembler State

The rewriter maintains state during transformation:
- `_write_barrier_applied`: Tracks which objects don't need barriers
- `_known_lengths`: Array length knowledge for bounds check elimination
- `_setarrayitems_occurred`: Tracks initialized array indices
- `_delayed_zero_setfields`: Defers zero initialization until necessary

**Sources:** [rpython/jit/backend/llsupport/rewrite.py:24-160](), [rpython/jit/backend/llsupport/gc.py:200-350]()

## Guard Failure Handling

Guards ensure assumptions made during tracing remain valid. When a guard fails, execution must restore the interpreter state and continue.

### Guard Token Structure

```mermaid
graph TB
    subgraph "Guard During Compilation"
        GuardOp["GUARD_TRUE/GUARD_FALSE<br/>condition, descr"]
        FailArgs["failargs<br/>Live variables"]
        FailDescr["AbstractFailDescr<br/>Failure descriptor"]
    end
    
    subgraph "GuardToken"
        Token["GuardToken<br/>Recovery metadata"]
        FailLocs["fail_locs<br/>Where each failarg lives"]
        GCMap["gcmap<br/>GC pointer map"]
        Offset["offset<br/>Jump patch location"]
    end
    
    subgraph "Failure Recovery Code"
        Trampoline["Failure trampoline<br/>Generated code"]
        RestoreFrame["Restore jitframe"]
        CopyVars["Copy failargs to frame"]
        ReturnToInterp["Return to blackhole"]
    end
    
    GuardOp --> Token
    FailArgs --> Token
    FailDescr --> Token
    Token --> FailLocs
    Token --> GCMap
    Token --> Offset
    Token --> Trampoline
    Trampoline --> RestoreFrame
    RestoreFrame --> CopyVars
    CopyVars --> ReturnToInterp
```

### Guard Compilation Process

1. **Guard Emission** [rpython/jit/backend/x86/assembler.py:2100-2200]():
   - Emit comparison/test instruction
   - Emit conditional jump to recovery code
   - Record `GuardToken` with failure information

2. **Recovery Code Generation** [rpython/jit/backend/x86/assembler.py:2300-2500]():
   - `write_pending_failure_recoveries()` generates trampolines
   - Each trampoline: saves CPU state → copies failargs → returns to interpreter
   - Uses `_generate_failure_recovery()` to build recovery sequence

3. **Guard Patching** [rpython/jit/backend/x86/assembler.py:2550-2650]():
   - When bridge compiled, patch original guard jump
   - `patch_jump_for_descr()` overwrites conditional jump target
   - Points guard to new bridge code instead of recovery trampoline

### Failure Descriptor Types

- **ResumeGuardDescr**: Standard guard, compile bridge on failure
- **ResumeAtPositionDescr**: Resume at specific bytecode position
- **ResumeGuardExcDescr**: Guard with exception handling
- **ResumeGuardForcedDescr**: Guard that can be force-failed externally

**Sources:** [rpython/jit/backend/x86/assembler.py:2044-2300](), [rpython/jit/backend/llsupport/assembler.py:24-80](), [rpython/jit/metainterp/compile.py:450-520]()

## Machine Code Memory Management

Generated machine code is stored in executable memory managed by the `AsmMemoryManager`.

### Memory Organization

```mermaid
graph TB
    subgraph "Memory Manager"
        AsmMemMgr["AsmMemoryManager<br/>Allocates executable memory"]
        Blocks["MachineCodeBlock[]<br/>64KB-512KB chunks"]
    end
    
    subgraph "Per-Trace Allocation"
        Wrapper["MachineDataBlockWrapper<br/>Per-compilation wrapper"]
        CodeBuf["MachineCodeBlockWrapper<br/>Instruction buffer"]
        DataBlock["Data block<br/>Constants, jump tables"]
    end
    
    subgraph "Finalization"
        Materialize["materialize(cpu, ops)<br/>Write to memory"]
        MakeMem["make_executable()<br/>Set permissions"]
        PatchRefs["Patch relative references"]
    end
    
    AsmMemMgr --> Blocks
    Blocks --> Wrapper
    Wrapper --> CodeBuf
    Wrapper --> DataBlock
    CodeBuf --> Materialize
    DataBlock --> Materialize
    Materialize --> MakeMem
    Materialize --> PatchRefs
```

### Code Generation and Materialization

1. **Instruction Buffering**:
   - `MachineCodeBlockWrapper` accumulates instructions
   - Supports relative addressing, labels, forward references
   - Tracks operation offsets for debugging/logging

2. **Data Block Management**:
   - Float constants allocated via `datablockwrapper.malloc_aligned()`
   - Jump tables for `switch` statements
   - GC reference tables

3. **Finalization** [rpython/jit/backend/x86/assembler.py:554-620]():
   - `materialize_loop()` writes buffer to executable memory
   - Patches relative jumps and data references
   - Sets execute permissions via `mmap`
   - Returns raw start address

**Sources:** [rpython/jit/backend/llsupport/asmmemmgr.py:1-150](), [rpython/jit/backend/x86/codebuf.py:1-200]()

## Platform-Specific Code Generation

### x86/x86-64 Backend

The x86 backend uses the `rx86` module for instruction encoding [rpython/jit/backend/x86/rx86.py:1-500]():

| Instruction Category | Example Methods | Usage |
|---------------------|----------------|--------|
| Move | `MOV_rr`, `MOV_ri`, `MOV_rm` | Register/memory transfers |
| Arithmetic | `ADD_rr`, `SUB_ri`, `IMUL_rr` | Integer operations |
| Comparison | `CMP_rr`, `TEST_rr` | Set flags for conditionals |
| Control Flow | `JE`, `JMP_l`, `CALL_r` | Jumps and calls |
| SSE | `MOVSD_xr`, `ADDSD_xx` | Float operations |

**Register Conventions:**
- **Return value**: `eax` (int/ref), `xmm0` (float)
- **Arguments**: Platform calling convention (System V AMD64 on Linux, Win64 on Windows)
- **Scratch registers**: `r11` (x86-64), `ecx` (general purpose)
- **Frame pointer**: `ebp` points to jitframe

### ARM Backend

The ARM backend generates ARMv7+ instructions [rpython/jit/backend/arm/codebuilder.py:1-300]():

| Instruction Type | Method | Description |
|-----------------|--------|-------------|
| Data processing | `ADD_rr`, `SUB_ri` | ALU operations |
| Load/Store | `LDR_ri`, `STR_rr` | Memory access |
| Branch | `B_offs`, `BL` | Control flow |
| VFP | `VADD`, `VMOV` | Floating point |

**ARM-Specific Considerations:**
- Limited immediate values (8-bit + rotation)
- Conditional execution on most instructions
- Link register (`lr`) for return addresses
- VFP coprocessor for float operations

**Sources:** [rpython/jit/backend/x86/assembler.py:1000-2000](), [rpython/jit/backend/arm/assembler.py:200-500](), [rpython/jit/backend/arm/opassembler.py:46-200]()

## Loop Compilation Complete Flow

This diagram shows the complete compilation pipeline from optimization to executable code:

```mermaid
sequenceDiagram
    participant Meta as MetaInterp
    participant Compile as compile.py
    participant CPU as AbstractLLCPU
    participant GCRw as GcRewriterAssembler
    participant RA as RegAlloc
    participant Asm as Assembler386
    participant Mem as Memory
    
    Meta->>Compile: compile_loop(trace, jumpargs)
    Compile->>Compile: optimize_trace()
    Compile->>CPU: cpu.compile_loop(inputargs, ops, looptoken)
    CPU->>GCRw: gc_ll_descr.rewrite_assembler(ops)
    GCRw->>GCRw: Transform NEW, SETFIELD_GC, etc.
    GCRw-->>CPU: Modified operations
    CPU->>Asm: assembler.assemble_loop(...)
    Asm->>Asm: setup(looptoken)
    Asm->>RA: RegAlloc.prepare_loop(inputargs, ops)
    RA->>RA: compute_vars_longevity()
    RA->>RA: _set_initial_bindings()
    Asm->>Asm: _call_header_with_stack_check()
    Asm->>RA: regalloc.walk_operations()
    loop For each operation
        RA->>RA: consider_operation()
        RA->>Asm: perform(op, arglocs, result)
        Asm->>Asm: regalloc_perform() emit instructions
    end
    RA->>Asm: flush_loop() align code
    Asm->>Asm: write_pending_failure_recoveries()
    Asm->>Mem: materialize_loop()
    Mem-->>Asm: rawstart address
    Asm->>Asm: patch_stack_checks(), patch_gcref_table()
    Asm-->>CPU: AsmInfo(ops_offset, rawstart, size)
    CPU-->>Compile: looptoken with function_addr
```

**Sources:** [rpython/jit/metainterp/compile.py:471-495](), [rpython/jit/backend/x86/assembler.py:501-620](), [rpython/jit/backend/llsupport/llmodel.py:250-320]()

---

# Page: JIT Testing and Verification

# JIT Testing and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/module/pypyjit/test_pypy_c/model.py](pypy/module/pypyjit/test_pypy_c/model.py)
- [pypy/module/pypyjit/test_pypy_c/test_00_model.py](pypy/module/pypyjit/test_pypy_c/test_00_model.py)
- [pypy/module/pypyjit/test_pypy_c/test_array.py](pypy/module/pypyjit/test_pypy_c/test_array.py)
- [pypy/module/pypyjit/test_pypy_c/test_boolrewrite.py](pypy/module/pypyjit/test_pypy_c/test_boolrewrite.py)
- [pypy/module/pypyjit/test_pypy_c/test_buffers.py](pypy/module/pypyjit/test_pypy_c/test_buffers.py)
- [pypy/module/pypyjit/test_pypy_c/test_call.py](pypy/module/pypyjit/test_pypy_c/test_call.py)
- [pypy/module/pypyjit/test_pypy_c/test_containers.py](pypy/module/pypyjit/test_pypy_c/test_containers.py)
- [pypy/module/pypyjit/test_pypy_c/test_exception.py](pypy/module/pypyjit/test_pypy_c/test_exception.py)
- [pypy/module/pypyjit/test_pypy_c/test_ffi.py](pypy/module/pypyjit/test_pypy_c/test_ffi.py)
- [pypy/module/pypyjit/test_pypy_c/test_generators.py](pypy/module/pypyjit/test_pypy_c/test_generators.py)
- [pypy/module/pypyjit/test_pypy_c/test_import.py](pypy/module/pypyjit/test_pypy_c/test_import.py)
- [pypy/module/pypyjit/test_pypy_c/test_instance.py](pypy/module/pypyjit/test_pypy_c/test_instance.py)
- [pypy/module/pypyjit/test_pypy_c/test_intbound.py](pypy/module/pypyjit/test_pypy_c/test_intbound.py)
- [pypy/module/pypyjit/test_pypy_c/test_jitlogparser.py](pypy/module/pypyjit/test_pypy_c/test_jitlogparser.py)
- [pypy/module/pypyjit/test_pypy_c/test_micronumpy.py](pypy/module/pypyjit/test_pypy_c/test_micronumpy.py)
- [pypy/module/pypyjit/test_pypy_c/test_min_max.py](pypy/module/pypyjit/test_pypy_c/test_min_max.py)
- [pypy/module/pypyjit/test_pypy_c/test_misc.py](pypy/module/pypyjit/test_pypy_c/test_misc.py)
- [pypy/module/pypyjit/test_pypy_c/test_string.py](pypy/module/pypyjit/test_pypy_c/test_string.py)
- [pypy/module/pypyjit/test_pypy_c/test_thread.py](pypy/module/pypyjit/test_pypy_c/test_thread.py)
- [pypy/module/pypyjit/test_pypy_c/test_weakref.py](pypy/module/pypyjit/test_pypy_c/test_weakref.py)

</details>



## Purpose and Scope

This document describes PyPy's JIT testing and verification infrastructure, which enables developers to write precise tests that verify the quality and correctness of JIT-compiled traces. The framework provides tools for running Python code under JIT compilation, capturing the generated traces, and asserting that specific optimization patterns are present or absent.

For information about the JIT compiler architecture and optimization pipeline, see [Just-In-Time (JIT) Compiler](#3). For details on specific optimization passes, see [Trace Optimization Pipeline](#3.2).

## Testing Framework Architecture

The JIT testing infrastructure is built around three core components that work together to enable trace-based verification:

```mermaid
graph TB
    subgraph "Test Execution Layer"
        BaseTestPyPyC["BaseTestPyPyC<br/>(test_00_model.py)"]
        TestCase["Specific Test Case<br/>(test_string.py, etc.)"]
    end
    
    subgraph "Trace Analysis Layer"
        Log["Log<br/>Container for traces"]
        TraceWithIds["TraceWithIds<br/>Trace + source mapping"]
        PartialTraceWithIds["PartialTraceWithIds<br/>Loop/bridge filtering"]
    end
    
    subgraph "Pattern Matching Layer"
        OpMatcher["OpMatcher<br/>Pattern matching engine"]
        InvalidMatch["InvalidMatch<br/>Match failure exception"]
    end
    
    subgraph "Input/Output"
        SourceCode["Python Source Code<br/>with ID markers"]
        JITLog["JIT Log Files<br/>(.log, .jlog)"]
        Assertions["Test Assertions<br/>Pass/Fail"]
    end
    
    TestCase -->|inherits| BaseTestPyPyC
    BaseTestPyPyC -->|run & parse| JITLog
    JITLog -->|parse into| Log
    Log -->|contains| TraceWithIds
    TraceWithIds -->|filtered by| PartialTraceWithIds
    TraceWithIds -->|analyzed by| OpMatcher
    OpMatcher -->|raises| InvalidMatch
    SourceCode -->|marked with IDs| BaseTestPyPyC
    OpMatcher -->|validates| Assertions
```

**Sources:** [pypy/module/pypyjit/test_pypy_c/model.py:1-561](), [pypy/module/pypyjit/test_pypy_c/test_00_model.py:1-106]()

### BaseTestPyPyC Framework

The `BaseTestPyPyC` class provides the foundation for all JIT tests. It handles test execution, log collection, and result parsing:

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `BaseTestPyPyC` | [test_00_model.py:14-106]() | Base test class with execution and parsing |
| `run()` | [test_00_model.py:28-98]() | Execute Python code with JIT, capture logs |
| `run_and_check()` | [test_00_model.py:100-105]() | Run with/without JIT and compare results |
| `log_string` | [test_00_model.py:15]() | JIT logging configuration |

The framework executes tests in a subprocess with JIT logging enabled, then parses the resulting traces:

```mermaid
sequenceDiagram
    participant Test as Test Case
    participant Base as BaseTestPyPyC
    participant PyPy as PyPy Subprocess
    participant Parser as LogParser
    participant Log as Log Object
    
    Test->>Base: run(func, args, **jitopts)
    Base->>Base: Write source to .py file
    Base->>PyPy: Execute with PYPYLOG/JITLOG env
    PyPy->>PyPy: Run code with JIT
    PyPy-->>Base: stdout (result) + log files
    Base->>Parser: parse_log_file()
    Parser->>Parser: Extract 'jit-log-opt-' traces
    Parser-->>Base: rawtraces
    Base->>Log: Log(rawtraces)
    Log-->>Base: log with loops, result
    Base-->>Test: log object
```

**Sources:** [pypy/module/pypyjit/test_pypy_c/test_00_model.py:28-98]()

## Log and Trace Structure

### Log Class

The `Log` class ([model.py:46-76]()) serves as the primary container for parsed JIT traces. It provides methods to filter and query traces:

| Method | Purpose | Example Usage |
|--------|---------|---------------|
| `loops_by_filename()` | Filter loops by source file | `log.loops_by_filename(self.filepath)` |
| `loops_by_id()` | Filter loops containing specific ID marker | `log.loops_by_id('call')` |
| `opnames()` | Extract operation names from op list | `log.opnames(loop.allops())` |

```python
# Example from test_string.py:21
loop, = log.loops_by_filename(self.filepath)
```

**Sources:** [pypy/module/pypyjit/test_pypy_c/model.py:46-76]()

### TraceWithIds Class

`TraceWithIds` extends the base `Function` class to add source code ID mapping ([model.py:77-192]()):

```mermaid
graph LR
    subgraph "Source Code"
        Code["Python Code<br/>with # ID: markers"]
    end
    
    subgraph "TraceWithIds"
        IDs["ids dict<br/>{id: [opcodes]}"]
        Chunks["chunks list<br/>TraceForOpcode objects"]
        Code_obj["code<br/>PyCode object"]
    end
    
    subgraph "Operations"
        AllOps["allops()<br/>All operations"]
        OpsByID["ops_by_id(id)<br/>Filtered by ID"]
    end
    
    Code -->|parse| find_ids
    find_ids -->|populate| IDs
    Code_obj -->|bytecode| Chunks
    Chunks --> AllOps
    IDs --> OpsByID
    AllOps --> OpMatcher
    OpsByID --> OpMatcher
```

**Key Methods:**

- `flatten_chunks()` - Returns flat sequence of `TraceForOpcode` objects from nested inlined functions
- `compute_ids()` - Maps ID markers to bytecode opcodes
- `allops()` - Returns all operations, excluding debug operations
- `ops_by_id()` - Returns operations associated with specific ID marker
- `match()` / `match_by_id()` - Delegates to `OpMatcher` for pattern verification

**Sources:** [pypy/module/pypyjit/test_pypy_c/model.py:77-192]()

## ID-Based Test Location

Tests use special comment markers to identify specific locations in source code for targeted verification:

```python
# Example from test_call.py:122-123
x = a.f(i)    # ID: meth1
i = a.f(x)    # ID: meth2
```

The ID mapping workflow:

```mermaid
graph TB
    Source["Source Code Line<br/>i = f(x) # ID: call"]
    -->|parse line| find_ids_range
    find_ids_range["find_ids_range()<br/>Extract line numbers"]
    -->|map to bytecode| find_ids
    find_ids["find_ids()<br/>Find opcodes in range"]
    -->|store| IDDict["ids dict<br/>{'call': [opcode1, opcode2]}"]
    IDDict -->|filter traces| ops_by_id["ops_by_id('call')<br/>Return matching ops"]
```

**Implementation Details:**

- `find_ids_range()` ([model.py:14-30]()) - Parses source to extract ID markers and line ranges
- `find_ids()` ([model.py:32-43]()) - Maps ID markers to specific bytecode opcodes
- ID markers use the pattern `# ID: identifier` in comments
- Multiple operations can share the same ID if they span multiple lines

**Sources:** [pypy/module/pypyjit/test_pypy_c/model.py:14-43]()

## Operation Pattern Matching

### OpMatcher Class

The `OpMatcher` class ([model.py:264-544]()) implements a flexible pattern matching engine for JIT operations. It supports:

```mermaid
graph TB
    subgraph "Pattern Syntax"
        Ellipsis["... (match any ops)"]
        AnyOrder["{{{ }}} (match any order)"]
        Wildcard["_ (match any value)"]
        NumWild["# (match any number)"]
        Optional["? suffix (optional op)"]
    end
    
    subgraph "Matching Features"
        AlphaRename["Alpha Renaming<br/>v1→V1, v2→V2"]
        DescrMatch["Descriptor Matching<br/>Regex support"]
        VarMatch["Variable Matching<br/>Type-aware"]
    end
    
    subgraph "Match Operations"
        ParseOps["parse_ops()<br/>Parse expected pattern"]
        MatchLoop["match_loop()<br/>Match against trace"]
        MatchOp["match_op()<br/>Match single operation"]
    end
    
    Ellipsis --> MatchLoop
    AnyOrder --> MatchLoop
    Wildcard --> MatchOp
    NumWild --> MatchOp
    Optional --> MatchOp
    
    AlphaRename --> MatchOp
    DescrMatch --> MatchOp
    VarMatch --> MatchOp
    
    ParseOps --> MatchLoop
    MatchLoop --> MatchOp
```

**Pattern Syntax Examples:**

```python
# Basic operation matching
"i1 = int_add(i0, 1)"

# Wildcard for any variable
"i1 = int_add(_, 1)"

# Match any number
"i1 = int_add(i0, #)"

# Match any operations between
"""
i1 = int_add(i0, 1)
...
jump(..., descr=...)
"""

# Match operations in any order
"""
{{{
i1 = int_add(i0, 1)
i2 = int_mul(i0, 2)
}}}
"""

# Optional operation
"guard_not_invalidated?"

# Descriptor regex matching
"setfield_gc(p0, i1, descr=<FieldS .*W_IntObject.*>)"
```

**Sources:** [pypy/module/pypyjit/test_pypy_c/model.py:264-544]()

### Match Preprocessing

The framework provides built-in expansions for common patterns ([model.py:321-358]()):

| Macro | Expansion | Purpose |
|-------|-----------|---------|
| `--TICK--` | `ticker_check` pattern | Loop tick counter check |
| `--THREAD-TICK--` | `thread_ticker_check` | Multi-threaded tick check |
| `--EXC-TICK--` | `exc_ticker_check` | Exception handling tick check |
| `--ISINF--` | Float infinity check pattern | Floating point checks |

**Sources:** [pypy/module/pypyjit/test_pypy_c/model.py:321-358]()

### Alpha Renaming

`OpMatcher` automatically handles variable renaming between expected and actual traces:

```python
# Expected pattern uses v0, v1
# Actual trace uses i5, i7
# OpMatcher maps: v0 → i5, v1 → i7
```

The `alpha_map` dictionary ([model.py:270]()) tracks these mappings throughout the match.

**Sources:** [pypy/module/pypyjit/test_pypy_c/model.py:378-396]()

## Test Execution Workflow

A complete test execution follows this pattern:

```mermaid
sequenceDiagram
    participant Test
    participant Framework as BaseTestPyPyC
    participant Subprocess as PyPy Process
    participant LogParser
    participant Log
    participant OpMatcher
    
    Test->>Framework: self.run(main, [1000])
    Framework->>Framework: Setup temp file with source
    Framework->>Framework: Configure JIT options
    Framework->>Subprocess: Execute with PYPYLOG env
    Subprocess->>Subprocess: Run code with JIT
    Subprocess->>Subprocess: Generate trace logs
    Subprocess-->>Framework: Return stdout + logs
    Framework->>LogParser: parse_log_file()
    LogParser-->>Framework: rawtraces
    Framework->>Log: Create Log(rawtraces)
    Log->>Log: Parse traces, compute IDs
    Log-->>Framework: log object
    Framework-->>Test: log (with .result)
    
    Test->>Log: loop, = log.loops_by_id('call')
    Log-->>Test: TraceWithIds
    Test->>Test: loop.match(expected_pattern)
    Test->>OpMatcher: match(expected_src)
    OpMatcher->>OpMatcher: Parse expected ops
    OpMatcher->>OpMatcher: Match loop operations
    alt Match Success
        OpMatcher-->>Test: True
    else Match Failure
        OpMatcher->>OpMatcher: Format error with context
        OpMatcher-->>Test: InvalidMatch exception
    end
```

**Sources:** [pypy/module/pypyjit/test_pypy_c/test_00_model.py:28-98](), [pypy/module/pypyjit/test_pypy_c/model.py:477-544]()

## Common Testing Patterns

### Pattern 1: Basic Loop Verification

```python
def test_simple_loop(self):
    def main(n):
        i = 0
        while i < n:
            i += 1
        return i
    
    log = self.run(main, [1000])
    assert log.result == 1000
    loop, = log.loops_by_filename(self.filepath)
    assert loop.match("""
        i7 = int_lt(i5, i6)
        guard_true(i7, descr=...)
        guard_not_invalidated(descr=...)
        i9 = int_add(i5, 1)
        --TICK--
        jump(..., descr=...)
    """)
```

**Sources:** [pypy/module/pypyjit/test_pypy_c/test_misc.py:42-60]()

### Pattern 2: ID-Based Operation Testing

```python
def test_method_call(self):
    def fn(n):
        i = 0
        a = A(1)
        while i < n:
            x = a.f(i)    # ID: meth1
            i = a.f(x)    # ID: meth2
        return i
    
    log = self.run(fn, [1000])
    loop, = log.loops_by_filename(self.filepath)
    
    # Verify first call is present
    assert loop.match_by_id('meth1', """
        i16 = force_token()
        i17 = int_add_ovf(i10, i6)
        guard_no_overflow(descr=...)
    """)
    
    # Verify second call is inlined
    assert loop.match_by_id('meth2', """
        i18 = force_token()
        i19 = int_add_ovf(i10, i17)
        guard_no_overflow(descr=...)
    """)
```

**Sources:** [pypy/module/pypyjit/test_pypy_c/test_call.py:110-154]()

### Pattern 3: Optimization Verification

```python
def test_allocation_removed(self):
    def main(n):
        i = 0
        while i < n:
            a = A()  # Should be virtualized
            a.x = 2
            i = i + a.x
        return i
    
    log = self.run(main, [1000])
    loop, = log.loops_by_filename(self.filepath)
    
    # Verify no allocation operations
    opnames = log.opnames(loop.allops())
    assert 'new_with_vtable' not in opnames
```

**Sources:** [pypy/module/pypyjit/test_pypy_c/test_instance.py:7-32]()

### Pattern 4: Entry Bridge Testing

Tests can differentiate between the main loop and entry bridges:

```python
def test_entry_bridge_vs_loop(self):
    log = self.run(func, [1000])
    
    # Test entry bridge
    entry_bridge, = log.loops_by_id('call', is_entry_bridge=True)
    ops = entry_bridge.ops_by_id('call', opcode='LOAD_GLOBAL')
    assert log.opnames(ops) == ["guard_value", "guard_not_invalidated"]
    
    # Test main loop
    loop, = log.loops_by_id('call', is_entry_bridge=False)
    assert loop.match("""
        guard_not_invalidated(descr=...)
        i9 = int_lt(i5, i6)
        ...
    """)
```

**Sources:** [pypy/module/pypyjit/test_pypy_c/test_call.py:70-108]()

### Pattern 5: Vectorization Testing

For SIMD-optimized code, tests verify vectorization was applied:

```python
def test_vector_add(self):
    source = """
    def main():
        import _numpypy.multiarray as np
        a = np.array([1.0]*1000, dtype='float64')
        b = np.array([2.0]*1000, dtype='float64')
        for i in range(20):
            c = a + b
        return c.sum()
    """
    
    vlog = self.run(main, [], vec=1)  # With vectorization
    log = self.run(main, [], vec=0)   # Without vectorization
    
    assert log.result == vlog.result
    assert vlog.jit_summary.vecopt_tried > 0
    assert vlog.jit_summary.vecopt_success > 0
```

**Sources:** [pypy/module/pypyjit/test_pypy_c/test_micronumpy.py:70-94]()

## Filtering and Querying Traces

### PartialTraceWithIds

The `PartialTraceWithIds` class ([model.py:193-235]()) enables filtering to specific loop portions:

| Method | Purpose | Usage |
|--------|---------|-------|
| `simple_loop_ops()` | Extract main loop (without bridges) | Default for `is_entry_bridge=False` |
| `entry_bridge_ops()` | Extract entry bridge operations | Used with `is_entry_bridge=True` |

```python
# Get only the main loop, excluding entry bridge
loop, = log.loops_by_filename(self.filepath, is_entry_bridge=False)

# Get only the entry bridge
entry, = log.loops_by_filename(self.filepath, is_entry_bridge=True)

# Get everything (loop + bridges)
trace, = log.loops_by_filename(self.filepath, is_entry_bridge='*')
```

**Sources:** [pypy/module/pypyjit/test_pypy_c/model.py:193-235]()

### Operation Filtering

Operations can be filtered by various criteria:

```python
# Get operations by ID and opcode
ops = loop.ops_by_id('call', opcode='LOAD_GLOBAL')

# Exclude specific operations
ops = loop.allops(include_guard_not_invalidated=False)

# Get operation names
opnames = log.opnames(loop.allops())
assert 'new_with_vtable' not in opnames
```

**Sources:** [pypy/module/pypyjit/test_pypy_c/model.py:135-181]()

## Error Reporting

When pattern matching fails, `InvalidMatch` provides detailed error context:

```python
class InvalidMatch(Exception):
    opindex = None  # Position in trace where match failed
    
    def __init__(self, message, frame):
        # Extract source context from test
        # Provide formatted error with:
        # - Expected pattern
        # - Actual operations
        # - Location of mismatch (===== HERE =====)
```

Example output when a test fails:

```
@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
Loops don't match
=================
loop id = 'call'
('operation mismatch',)
...
Got:
    i9 = int_lt(i5, i6)
    guard_true(i9, descr=...)
    
    ===== HERE =====
    i10 = int_mul(i5, 2)  # Expected int_add
    jump(..., descr=...)

Expected:
    i9 = int_lt(i5, i6)
    guard_true(i9, descr=...)
    i10 = int_add(i5, 1)
    jump(..., descr=...)
```

**Sources:** [pypy/module/pypyjit/test_pypy_c/model.py:237-262](), [pypy/module/pypyjit/test_pypy_c/model.py:514-542]()

## Test Organization

JIT tests are organized by feature area:

| Test File | Focus Area |
|-----------|------------|
| `test_00_model.py` | Framework tests, basic verification |
| `test_string.py` | String operations and unicode handling |
| `test_call.py` | Function calls, method dispatch, closures |
| `test_misc.py` | General JIT behavior, basic loops |
| `test_micronumpy.py` | NumPy array operations, vectorization |
| `test_containers.py` | List, dict, set optimizations |
| `test_instance.py` | Object allocation, attribute access |
| `test_intbound.py` | Integer bounds analysis verification |

**Sources:** [pypy/module/pypyjit/test_pypy_c/test_00_model.py:1-543](), [pypy/module/pypyjit/test_pypy_c/test_string.py:1-425](), [pypy/module/pypyjit/test_pypy_c/test_call.py:1-721]()

---

# Page: Memory Management and Garbage Collection

# Memory Management and Garbage Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [rpython/rlib/rgc.py](rpython/rlib/rgc.py)
- [rpython/rlib/test/test_rgc.py](rpython/rlib/test/test_rgc.py)
- [rpython/rtyper/llinterp.py](rpython/rtyper/llinterp.py)
- [rpython/rtyper/lltypesystem/llheap.py](rpython/rtyper/lltypesystem/llheap.py)
- [rpython/rtyper/lltypesystem/lloperation.py](rpython/rtyper/lltypesystem/lloperation.py)
- [rpython/rtyper/lltypesystem/opimpl.py](rpython/rtyper/lltypesystem/opimpl.py)
- [rpython/translator/c/database.py](rpython/translator/c/database.py)
- [rpython/translator/c/dlltool.py](rpython/translator/c/dlltool.py)
- [rpython/translator/c/extfunc.py](rpython/translator/c/extfunc.py)
- [rpython/translator/c/funcgen.py](rpython/translator/c/funcgen.py)
- [rpython/translator/c/test/test_database.py](rpython/translator/c/test/test_database.py)
- [rpython/translator/c/test/test_newgc.py](rpython/translator/c/test/test_newgc.py)

</details>



## Purpose and Scope

This document describes PyPy's memory management and garbage collection (GC) system, focusing on the implementation details of the incremental mark-and-sweep collector and related runtime mechanisms. The GC system is responsible for automatic memory reclamation, object lifecycle management, and memory safety.

For information about the JIT's integration with the GC (write barriers in generated code), see [JIT Compiler](#3). For general RPython runtime features, see [RPython Framework](#7).

## System Overview

PyPy's garbage collector is a generational, incremental mark-and-sweep system implemented primarily in `IncrementalMiniMarkGC`. The system manages memory in two generations with support for object pinning, write barriers, and incremental collection to minimize pause times.

```mermaid
graph TB
    subgraph "User API Layer"
        RGCAPI["rgc module<br/>collect(), pin(), unpin()"]
    end
    
    subgraph "GC Transformation (Translation Time)"
        GCTRANSFORM["BaseFrameworkGCTransformer<br/>framework.py"]
        ROOTWALKER["Root Walker<br/>ShadowStackRootWalker"]
    end
    
    subgraph "GC Runtime"
        INCMINIMARK["IncrementalMiniMarkGC<br/>incminimark.py"]
        MINIMARK["MiniMarkGC<br/>minimark.py"]
        GCBASE["GCBase / MovingGCBase<br/>base.py"]
    end
    
    subgraph "Memory Allocation"
        NURSERY["Nursery<br/>(Young Generation)"]
        OLDSPACE["Old Space<br/>(Mark & Sweep)"]
        RAWMALLOC["Raw Malloc<br/>(Large Objects)"]
    end
    
    subgraph "Supporting Systems"
        LAYOUT["TypeLayoutBuilder<br/>gctypelayout.py"]
        ARENA["ArenaCollection<br/>minimarkpage.py"]
        WRITEBARRIER["Write Barriers"]
    end
    
    RGCAPI --> GCTRANSFORM
    GCTRANSFORM --> INCMINIMARK
    GCTRANSFORM --> ROOTWALKER
    INCMINIMARK --> GCBASE
    MINIMARK --> GCBASE
    
    INCMINIMARK --> NURSERY
    INCMINIMARK --> OLDSPACE
    INCMINIMARK --> RAWMALLOC
    
    INCMINIMARK --> ARENA
    GCTRANSFORM --> LAYOUT
    INCMINIMARK --> WRITEBARRIER
    
    ROOTWALKER -.provides roots.-> INCMINIMARK
```

Sources: [rpython/memory/gc/incminimark.py:1-600](), [rpython/memory/gc/base.py:1-200](), [rpython/memory/gctransform/framework.py:1-270](), [rpython/rlib/rgc.py:1-100]()

## Core GC Classes

### Class Hierarchy

```mermaid
graph TB
    GCBASE["GCBase<br/>base.py<br/>Base class for all GCs"]
    MOVINGGC["MovingGCBase<br/>base.py<br/>Base for moving collectors"]
    MINIMARK["MiniMarkGC<br/>minimark.py<br/>Two-generation GC"]
    INCMINIMARK["IncrementalMiniMarkGC<br/>incminimark.py<br/>Incremental collector"]
    SEMISPACE["SemiSpaceGC<br/>semispace.py<br/>Stop-the-world copying"]
    GENERATION["GenerationGC<br/>generation.py<br/>Generational collector"]
    
    GCBASE --> MOVINGGC
    MOVINGGC --> MINIMARK
    MOVINGGC --> SEMISPACE
    MINIMARK --> INCMINIMARK
    SEMISPACE --> GENERATION
    
    GCBASE -.defines.-> MALLOC["malloc()<br/>malloc_varsize()"]
    GCBASE -.defines.-> COLLECT["collect()<br/>setup()"]
    MOVINGGC -.adds.-> BARRIERS["write_barrier()<br/>can_move()"]
    MINIMARK -.adds.-> CARDS["card marking<br/>external_malloc()"]
    INCMINIMARK -.adds.-> INCREMENTAL["collect_step()<br/>major_collection_step()"]
```

Sources: [rpython/memory/gc/base.py:19-150](), [rpython/memory/gc/minimark.py:1-100](), [rpython/memory/gc/incminimark.py:204-283]()

### Key Properties

| Class | Moving | Generational | Incremental | Pinning Support |
|-------|--------|--------------|-------------|-----------------|
| `GCBase` | No | No | No | No |
| `SemiSpaceGC` | Yes | No | No | No |
| `GenerationGC` | Yes | Yes | No | No |
| `MiniMarkGC` | Yes | Yes | No | No |
| `IncrementalMiniMarkGC` | Yes | Yes | Yes | Yes |

Sources: [rpython/memory/gc/base.py:19-30](), [rpython/memory/gc/incminimark.py:204-214]()

## Memory Organization

### Two-Generation Model

The `IncrementalMiniMarkGC` uses a two-generation model with distinct memory regions:

```mermaid
graph LR
    subgraph "Young Generation"
        NURSERY["Nursery<br/>Fixed-size buffer<br/>Default: 4MB"]
        PINNED["Pinned Objects<br/>(stay in nursery)"]
        RAWMALLOC_YOUNG["Raw-malloced<br/>Young Objects<br/>(too large)"]
    end
    
    subgraph "Old Generation"
        MINIMARKPAGE["Small Objects<br/>minimarkpage.py<br/>ArenaCollection"]
        RAWMALLOC_OLD["Large Objects<br/>raw_malloc()"]
    end
    
    NURSERY -->|"minor collection<br/>survives"| MINIMARKPAGE
    NURSERY -->|"minor collection<br/>survives"| RAWMALLOC_OLD
    RAWMALLOC_YOUNG -->|"survives"| RAWMALLOC_OLD
    PINNED -.stays in.-> NURSERY
    
    MINIMARKPAGE -.marked during.-> MAJOR["Major Collection<br/>mark & sweep"]
    RAWMALLOC_OLD -.marked during.-> MAJOR
```

**Memory Regions:**
- **Nursery**: Fast bump-pointer allocation for small objects, cleared on minor collection
- **Pinned Objects**: Young objects that must remain at fixed addresses, stay in nursery
- **Old Space (Small)**: Managed by `ArenaCollection` in pages for efficient allocation
- **Old Space (Large)**: Direct `raw_malloc()` for objects larger than `nonlarge_max`

Sources: [rpython/memory/gc/incminimark.py:80-93](), [rpython/memory/gc/incminimark.py:640-750]()

### Object Headers and GC Flags

Every GC-managed object starts with a header containing type ID and flags:

```mermaid
graph LR
    subgraph "Object Layout"
        HDR["GC Header<br/>tid field<br/>(type ID + flags)"]
        BODY["Object Body<br/>(fields, array data)"]
    end
    
    HDR --> BODY
    
    subgraph "tid Field Structure"
        TYPEID["Lower Half:<br/>Type ID"]
        FLAGS["Upper Half:<br/>GC Flags"]
    end
    
    HDR -.contains.-> TYPEID
    HDR -.contains.-> FLAGS
```

**Key GC Flags** (from [rpython/memory/gc/incminimark.py:99-169]()):

| Flag | Bit Position | Purpose |
|------|--------------|---------|
| `GCFLAG_TRACK_YOUNG_PTRS` | `first_gcflag << 0` | Set on old objects until they contain young pointers |
| `GCFLAG_NO_HEAP_PTRS` | `first_gcflag << 1` | Set on prebuilt objects with no heap pointers |
| `GCFLAG_VISITED` | `first_gcflag << 2` | Set during major collection marking |
| `GCFLAG_HAS_SHADOW` | `first_gcflag << 3` | Nursery object has shadow for id/hash |
| `GCFLAG_HAS_CARDS` | `first_gcflag << 6` | Object uses card marking |
| `GCFLAG_CARDS_SET` | `first_gcflag << 7` | At least one card is marked |
| `GCFLAG_PINNED` | `first_gcflag << 9` | Nursery object is pinned |

Sources: [rpython/memory/gc/incminimark.py:95-169](), [rpython/memory/gc/base.py:215-230]()

## Allocation and Collection

### Allocation Flow

```mermaid
graph TD
    ALLOC_REQUEST["Allocation Request<br/>malloc_fixedsize()"]
    
    CHECK_SIZE{"Size check"}
    CHECK_FINALIZER{"Needs<br/>finalizer?"}
    CHECK_NURSERY{"Fits in<br/>nursery?"}
    
    NURSERY_ALLOC["Bump pointer<br/>in nursery"]
    EXTERNAL_ALLOC["external_malloc()<br/>raw_malloc()"]
    
    CHECK_SPACE{"Enough<br/>space?"}
    COLLECT["collect_and_reserve()<br/>Minor collection"]
    
    REGISTER_FINALIZER["register_finalizer()"]
    ADD_DESTRUCTORS["Add to<br/>young_objects_with_destructors"]
    
    RETURN["Return object"]
    
    ALLOC_REQUEST --> CHECK_FINALIZER
    CHECK_FINALIZER -->|"old-style<br/>finalizer"| EXTERNAL_ALLOC
    CHECK_FINALIZER -->|"no"| CHECK_SIZE
    
    CHECK_SIZE -->|"too large"| EXTERNAL_ALLOC
    CHECK_SIZE -->|"normal"| CHECK_NURSERY
    
    CHECK_NURSERY --> NURSERY_ALLOC
    NURSERY_ALLOC --> CHECK_SPACE
    CHECK_SPACE -->|"yes"| ADD_DESTRUCTORS
    CHECK_SPACE -->|"no"| COLLECT
    COLLECT --> NURSERY_ALLOC
    
    EXTERNAL_ALLOC --> REGISTER_FINALIZER
    REGISTER_FINALIZER --> RETURN
    ADD_DESTRUCTORS --> RETURN
```

Sources: [rpython/memory/gc/incminimark.py:640-693](), [rpython/memory/gc/incminimark.py:696-750]()

### Minor Collection Process

A minor collection evacuates surviving objects from the nursery:

```mermaid
graph TD
    START["_minor_collection()"]
    
    SCAN_ROOTS["Scan Roots<br/>root_walker.walk_roots()"]
    TRACE_PREBUILT["Trace prebuilt_root_objects"]
    
    TRACE_OLD_TO_YOUNG["Trace<br/>old_objects_pointing_to_young"]
    TRACE_PINNED["Trace<br/>old_objects_pointing_to_pinned"]
    
    PROCESS_SHADOWS["Process shadows<br/>nursery_objects_shadows"]
    HANDLE_WEAKREFS["Handle weakrefs"]
    DEAL_WITH_YOUNG_OBJS["Deal with young objects<br/>(finalizers, destructors)"]
    
    UPDATE_BARRIERS["Rebuild nursery_barriers<br/>for next collection"]
    RESET_NURSERY["Reset nursery_free<br/>to nursery start"]
    
    CHECK_THRESHOLD{"Next major<br/>collection<br/>needed?"}
    MAJOR_STEP["major_collection_step()"]
    
    END["Collection complete"]
    
    START --> SCAN_ROOTS
    SCAN_ROOTS --> TRACE_PREBUILT
    TRACE_PREBUILT --> TRACE_OLD_TO_YOUNG
    TRACE_OLD_TO_YOUNG --> TRACE_PINNED
    
    TRACE_PINNED --> PROCESS_SHADOWS
    PROCESS_SHADOWS --> HANDLE_WEAKREFS
    HANDLE_WEAKREFS --> DEAL_WITH_YOUNG_OBJS
    
    DEAL_WITH_YOUNG_OBJS --> UPDATE_BARRIERS
    UPDATE_BARRIERS --> RESET_NURSERY
    RESET_NURSERY --> CHECK_THRESHOLD
    
    CHECK_THRESHOLD -->|"yes"| MAJOR_STEP
    CHECK_THRESHOLD -->|"no"| END
    MAJOR_STEP --> END
```

**Key Functions:**
- `_minor_collection()` - Main entry point [rpython/memory/gc/incminimark.py:840-900]()
- `collect_roots_in_nursery()` - Trace from root set
- `visit_all_objects()` - Process old-to-young pointers
- `deal_with_young_objects()` - Handle finalizers/destructors

Sources: [rpython/memory/gc/incminimark.py:840-1100]()

### Major Collection Phases

The incremental major collection operates in four phases:

```mermaid
stateDiagram-v2
    [*] --> STATE_SCANNING
    STATE_SCANNING --> STATE_MARKING: scan_roots_into_objects_to_trace()
    STATE_MARKING --> STATE_MARKING: marking_step()<br/>(incremental)
    STATE_MARKING --> STATE_SWEEPING: marking complete
    STATE_SWEEPING --> STATE_FINALIZING: sweep_complete()
    STATE_FINALIZING --> STATE_SCANNING: execute_finalizers()
    STATE_SCANNING --> [*]: cycle complete
```

**Phase Descriptions:**

| State | Constant | Description |
|-------|----------|-------------|
| Scanning | `STATE_SCANNING = 0` | Scan roots and build initial gray object list |
| Marking | `STATE_MARKING = 1` | Incrementally mark reachable objects |
| Sweeping | `STATE_SWEEPING = 2` | Free unmarked objects |
| Finalizing | `STATE_FINALIZING = 3` | Execute finalizers on dead objects |

**Key Methods:**
- `major_collection_step()` - Execute one step of major collection [rpython/memory/gc/incminimark.py:1200-1300]()
- `marking_step()` - Mark objects incrementally [rpython/memory/gc/incminimark.py:1350-1450]()
- `sweep_step()` - Free unmarked objects

Sources: [rpython/memory/gc/incminimark.py:175-192](), [rpython/memory/gc/incminimark.py:1200-1450]()

## Write Barriers

Write barriers maintain generational invariants by tracking when old objects point to young objects.

### Write Barrier Mechanism

```mermaid
graph TD
    WRITE["Store pointer<br/>old_obj.field = young_obj"]
    
    CHECK_BARRIER{"GC needs<br/>write barrier?"}
    CHECK_YOUNG{"Object is<br/>in nursery?"}
    
    CALL_BARRIER["write_barrier(old_obj)"]
    CHECK_FLAG{"Has<br/>TRACK_YOUNG_PTRS?"}
    
    CLEAR_FLAG["Clear TRACK_YOUNG_PTRS"]
    ADD_TO_LIST["Add to<br/>old_objects_pointing_to_young"]
    
    STORE["Perform store"]
    END["Complete"]
    
    WRITE --> CHECK_BARRIER
    CHECK_BARRIER -->|"yes"| CHECK_YOUNG
    CHECK_BARRIER -->|"no"| STORE
    
    CHECK_YOUNG -->|"no (old obj)"| CALL_BARRIER
    CHECK_YOUNG -->|"yes"| STORE
    
    CALL_BARRIER --> CHECK_FLAG
    CHECK_FLAG -->|"yes"| CLEAR_FLAG
    CHECK_FLAG -->|"no"| STORE
    
    CLEAR_FLAG --> ADD_TO_LIST
    ADD_TO_LIST --> STORE
    STORE --> END
```

**Implementation Details:**
- JIT generates inline write barrier checks
- `write_barrier()` is inlined for performance [rpython/memory/gctransform/framework.py:531-544]()
- Fast path: check flag, slow path: call `remember_young_pointer()`
- Write barrier is only needed for stores into old objects

Sources: [rpython/memory/gc/incminimark.py:1700-1750](), [rpython/memory/gctransform/framework.py:531-544]()

### Card Marking for Large Arrays

Large arrays use card marking to avoid scanning entire arrays:

```mermaid
graph LR
    subgraph "Large Array Object"
        HDR["Header<br/>GCFLAG_HAS_CARDS"]
        CARD_BYTES["Card Bytes<br/>(bitfield)"]
        ARRAY_DATA["Array Elements"]
    end
    
    subgraph "Card Structure"
        CARD0["Card 0<br/>indices 0-127"]
        CARD1["Card 1<br/>indices 128-255"]
        CARDN["Card N<br/>indices N*128..."]
    end
    
    HDR --> CARD_BYTES
    CARD_BYTES --> ARRAY_DATA
    
    CARD_BYTES -.contains.-> CARD0
    CARD_BYTES -.contains.-> CARD1
    CARD_BYTES -.contains.-> CARDN
```

**Card Marking Properties:**
- Each card covers `card_page_indices` array elements (default: 128) [rpython/memory/gc/incminimark.py:270-275]()
- Cards are stored as bitfield before array data
- `write_barrier_from_array()` marks appropriate card
- During minor collection, only marked cards are scanned
- Reduces scanning overhead for large arrays

Sources: [rpython/memory/gc/incminimark.py:270-275](), [rpython/memory/gc/incminimark.py:1800-1900]()

## Object Pinning

Object pinning allows fixing object addresses temporarily, useful for FFI and external library integration.

### Pinning Architecture

```mermaid
graph TD
    PIN_REQUEST["rgc.pin(obj)"]
    
    CHECK_LOCATION{"Object<br/>location?"}
    CHECK_GCPTR{"Contains<br/>GC pointers?"}
    CHECK_LIMIT{"Below pin<br/>limit?"}
    
    SET_FLAG["Set GCFLAG_PINNED"]
    UPDATE_COUNT["Increment<br/>pinned_objects_in_nursery"]
    
    RETURN_TRUE["Return True<br/>(pinned)"]
    RETURN_FALSE["Return False<br/>(cannot pin)"]
    
    PIN_REQUEST --> CHECK_LOCATION
    CHECK_LOCATION -->|"in nursery"| CHECK_GCPTR
    CHECK_LOCATION -->|"old object"| RETURN_FALSE
    CHECK_LOCATION -->|"prebuilt"| RETURN_FALSE
    
    CHECK_GCPTR -->|"no GC ptrs"| CHECK_LIMIT
    CHECK_GCPTR -->|"has GC ptrs"| RETURN_FALSE
    
    CHECK_LIMIT -->|"below limit"| SET_FLAG
    CHECK_LIMIT -->|"at limit"| RETURN_FALSE
    
    SET_FLAG --> UPDATE_COUNT
    UPDATE_COUNT --> RETURN_TRUE
```

**Pinning Constraints:**
1. Only nursery objects can be pinned [rpython/memory/gc/incminimark.py:2050-2120]()
2. Pinned objects cannot contain GC pointers [rpython/memory/gc/incminimark.py:2070-2080]()
3. Limited by `max_number_of_pinned_objects` [rpython/memory/gc/incminimark.py:516-528]()
4. Pinned objects remain in nursery across minor collections
5. Old objects pointing to pinned objects tracked separately

**Data Structures:**
- `nursery_barriers` - Sorted deque of pinned object addresses [rpython/memory/gc/incminimark.py:422-426]()
- `old_objects_pointing_to_pinned` - Old objects with refs to pinned [rpython/memory/gc/incminimark.py:439-440]()
- `pinned_objects_in_nursery` - Count of currently pinned objects [rpython/memory/gc/incminimark.py:430]()

Sources: [rpython/memory/gc/incminimark.py:2050-2200](), [rpython/memory/gc/test/test_object_pinning.py:1-100]()

## Finalizers and Destructors

PyPy supports multiple finalization mechanisms with defined ordering guarantees.

### Finalizer Types

```mermaid
graph TB
    subgraph "Old-Style Finalizers"
        OLD_FINAL["__del__ method<br/>on object"]
        OLD_QUEUE["run_old_style_finalizers<br/>(deque)"]
    end
    
    subgraph "FinalizerQueue System"
        FQ_CLASS["FinalizerQueue subclass"]
        FQ_REGISTER["register_finalizer(obj)"]
        FQ_NEXT["next_dead()"]
        FQ_TRIGGER["finalizer_trigger()"]
    end
    
    subgraph "Light Finalizers (Destructors)"
        DESTRUCTOR["@must_be_light_finalizer"]
        DESTRUCTOR_LIST["young/old_objects_with_destructors"]
    end
    
    OLD_FINAL -.registered to.-> OLD_QUEUE
    FQ_CLASS -.uses.-> FQ_REGISTER
    FQ_REGISTER -.queues to.-> FQ_NEXT
    FQ_NEXT -.calls.-> FQ_TRIGGER
    
    DESTRUCTOR -.tracked in.-> DESTRUCTOR_LIST
```

**Finalization Properties:**

| Type | Ordering | Can Resurrect | Performance |
|------|----------|---------------|-------------|
| Old-Style `__del__` | Partial | Yes | Slow |
| `FinalizerQueue` | Defined by registration | No | Fast |
| Light Finalizer | None | No | Very Fast |

**Key Methods:**
- `mark_finalizer_to_run()` - Queue object for finalization [rpython/memory/gc/base.py:51-56]()
- `deal_with_young_objects()` - Process young finalizers [rpython/memory/gc/incminimark.py:1050-1100]()
- Finalizers run in `STATE_FINALIZING` phase

Sources: [rpython/memory/gc/base.py:45-65](), [rpython/rlib/rgc.py:541-710](), [rpython/memory/gc/incminimark.py:1050-1100]()

## GC Configuration

### Environment Variables

The GC behavior can be tuned via environment variables read at startup:

| Variable | Default | Purpose |
|----------|---------|---------|
| `PYPY_GC_NURSERY` | 4M or half cache | Nursery size [rpython/memory/gc/incminimark.py:5-7]() |
| `PYPY_GC_NURSERY_DEBUG` | 0 | Fill nursery with garbage for debugging [rpython/memory/gc/incminimark.py:9-10]() |
| `PYPY_GC_INCREMENT_STEP` | nursery_size * 4 | Memory marked per major step [rpython/memory/gc/incminimark.py:12-16]() |
| `PYPY_GC_MAJOR_COLLECT` | 1.82 | Major collection trigger factor [rpython/memory/gc/incminimark.py:18-22]() |
| `PYPY_GC_GROWTH` | 1.4 | Max growth rate between collections [rpython/memory/gc/incminimark.py:24-27]() |
| `PYPY_GC_MAX` | unlimited | Maximum heap size [rpython/memory/gc/incminimark.py:29-32]() |
| `PYPY_GC_MAX_DELTA` | 1/8 total RAM | Max threshold increase [rpython/memory/gc/incminimark.py:35-39]() |
| `PYPY_GC_MIN` | nursery * 8 | Don't collect below this [rpython/memory/gc/incminimark.py:41-44]() |
| `PYPY_GC_DEBUG` | 0 | Enable expensive checks (0/1/2) [rpython/memory/gc/incminimark.py:46-49]() |
| `PYPY_GC_MAX_PINNED` | auto | Max pinned objects [rpython/memory/gc/incminimark.py:51-54]() |

**Reading Configuration:**
```
# From rpython/memory/gc/incminimark.py:459-528
newsize = env.read_from_env('PYPY_GC_NURSERY')
major_coll = env.read_float_from_env('PYPY_GC_MAJOR_COLLECT')
growth = env.read_float_from_env('PYPY_GC_GROWTH')
```

Sources: [rpython/memory/gc/incminimark.py:1-55](), [rpython/memory/gc/incminimark.py:446-528]()

### Translation-Time Parameters

GC parameters can also be set during translation:

```mermaid
graph LR
    TRANSL_PARAMS["TRANSLATION_PARAMS<br/>in GC class"]
    
    subgraph "Key Parameters"
        NURSERY_SIZE["nursery_size:<br/>896*1024"]
        PAGE_SIZE["page_size:<br/>1024*WORD"]
        ARENA_SIZE["arena_size:<br/>65536*WORD"]
        SMALL_THRESHOLD["small_request_threshold:<br/>35*WORD"]
        LARGE_OBJECT["large_object:<br/>(16384+512)*WORD"]
        CARD_INDICES["card_page_indices:<br/>128"]
    end
    
    TRANSL_PARAMS --> NURSERY_SIZE
    TRANSL_PARAMS --> PAGE_SIZE
    TRANSL_PARAMS --> ARENA_SIZE
    TRANSL_PARAMS --> SMALL_THRESHOLD
    TRANSL_PARAMS --> LARGE_OBJECT
    TRANSL_PARAMS --> CARD_INDICES
```

Sources: [rpython/memory/gc/incminimark.py:232-282]()

## GC Transformation

The GC transformation process inserts GC-related operations during translation.

### Transformation Pipeline

```mermaid
graph TD
    RPYTHON["RPython Source"]
    ANNOTATE["Annotation"]
    RTYPE["RTyping"]
    
    GC_TRANSFORM["GC Transformation<br/>BaseFrameworkGCTransformer"]
    
    INSERT_WB["Insert Write Barriers<br/>find_initializing_stores()"]
    INSERT_MALLOC["Transform malloc ops<br/>gct_malloc()"]
    INSERT_COLLECT["Insert GC collect calls"]
    INSERT_ROOTS["Insert Root Stack Ops<br/>gc_enter_roots_frame()"]
    
    ROOT_WALKER["Setup Root Walker<br/>ShadowStackRootWalker"]
    TYPE_LAYOUT["Build Type Layout<br/>TypeLayoutBuilder"]
    
    BACKEND["Backend Code Gen"]
    
    RPYTHON --> ANNOTATE
    ANNOTATE --> RTYPE
    RTYPE --> GC_TRANSFORM
    
    GC_TRANSFORM --> INSERT_WB
    GC_TRANSFORM --> INSERT_MALLOC
    GC_TRANSFORM --> INSERT_COLLECT
    GC_TRANSFORM --> INSERT_ROOTS
    
    GC_TRANSFORM --> ROOT_WALKER
    GC_TRANSFORM --> TYPE_LAYOUT
    
    INSERT_WB --> BACKEND
    INSERT_MALLOC --> BACKEND
    INSERT_COLLECT --> BACKEND
    INSERT_ROOTS --> BACKEND
    ROOT_WALKER -.provides runtime.-> BACKEND
    TYPE_LAYOUT -.provides runtime.-> BACKEND
```

**Key Transformation Classes:**
- `BaseFrameworkGCTransformer` - Main transformer [rpython/memory/gctransform/framework.py:118-270]()
- `ShadowStackRootWalker` - Manages root stack for finding roots
- `TypeLayoutBuilder` - Constructs type metadata [rpython/memory/gctypelayout.py:25-100]()

**Transformation Operations:**
- `gct_malloc` - Transform `malloc` operations [rpython/memory/gctransform/transform.py:100-200]()
- `gct_setfield` - Insert write barriers for field stores
- `find_initializing_stores()` - Optimize away unnecessary barriers [rpython/memory/gctransform/framework.py:64-102]()

Sources: [rpython/memory/gctransform/framework.py:118-270](), [rpython/memory/gctransform/transform.py:1-100]()

## Testing Infrastructure

PyPy includes extensive GC testing infrastructure.

### Test Organization

```mermaid
graph TB
    subgraph "Direct GC Tests"
        DIRECT_TEST["BaseDirectGCTest<br/>test_direct.py"]
        DIRECT_MINI["TestMiniMarkGCSimple"]
        DIRECT_INC["TestIncminimark"]
    end
    
    subgraph "Translated GC Tests"
        TRANS_TEST["GCTest<br/>test_transformed_gc.py"]
        NEWGC_TEST["UsingFrameworkTest<br/>test_newgc.py"]
    end
    
    subgraph "Specialized Tests"
        PIN_TEST["PinningGCTest<br/>test_object_pinning.py"]
        RGCTEST["test_rgc.py<br/>API tests"]
    end
    
    subgraph "Test Helpers"
        ROOTWALKER["DirectRootWalker"]
        LAYOUTBUILDER["TypeLayoutBuilder"]
        LLINTERP["LLInterpreter"]
    end
    
    DIRECT_TEST --> DIRECT_MINI
    DIRECT_TEST --> DIRECT_INC
    DIRECT_TEST --> PIN_TEST
    
    DIRECT_TEST -.uses.-> ROOTWALKER
    DIRECT_TEST -.uses.-> LAYOUTBUILDER
    
    TRANS_TEST -.uses.-> LLINTERP
    NEWGC_TEST -.compiles to C.-> NEWGC_TEST
```

**Test Categories:**

1. **Direct Tests** - Instantiate GC directly without translation [rpython/memory/gc/test/test_direct.py:79-131]()
   - Manually manage root stack
   - Call GC methods directly
   - Fast iteration during development

2. **Transformed Tests** - Test with full GC transformation [rpython/memory/test/test_transformed_gc.py:49-137]()
   - Uses `LLInterpreter`
   - Includes write barriers
   - Tests GC transformer

3. **Compiled Tests** - Compile to C and test [rpython/translator/c/test/test_newgc.py:21-63]()
   - Full translation pipeline
   - Tests actual C code generation
   - Slowest but most realistic

**Key Test Patterns:**
```
# From rpython/memory/gc/test/test_direct.py
class BaseDirectGCTest:
    def setup_method(self, meth):
        self.gc = self.GCClass(config, **GC_PARAMS)
        self.gc.setup()
        self.rootwalker = DirectRootWalker(self)
        self.stackroots = []  # Manually managed roots
```

Sources: [rpython/memory/gc/test/test_direct.py:79-131](), [rpython/memory/test/test_transformed_gc.py:49-137](), [rpython/translator/c/test/test_newgc.py:21-63]()

## GC API Reference

### Public API (rpython.rlib.rgc)

| Function | Purpose | Returns |
|----------|---------|---------|
| `collect(gen=2)` | Trigger GC collection | None |
| `collect_step()` | Single incremental step | State encoding |
| `enable()` | Enable automatic GC | None |
| `disable()` | Disable automatic GC | None |
| `isenabled()` | Check if GC enabled | Bool |
| `pin(obj)` | Pin object at address | Bool (success) |
| `unpin(obj)` | Unpin object | None |
| `can_move(obj)` | Check if object movable | Bool |
| `set_max_heap_size(nbytes)` | Set heap limit | None |

**State Encoding for `collect_step()`:**
```
states = collect_step()
old = rgc.old_state(states)  # Previous state
new = rgc.new_state(states)  # New state  
done = rgc.is_done(states)   # Collection complete?
```

Sources: [rpython/rlib/rgc.py:13-65](), [rpython/rlib/rgc.py:77-158]()

### Internal GC Methods

Key methods in `IncrementalMiniMarkGC`:

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `malloc_fixedsize()` | Allocate fixed-size object | [incminimark.py:640-693]() |
| `malloc_varsize()` | Allocate variable-size object | [incminimark.py:696-750]() |
| `_minor_collection()` | Execute minor collection | [incminimark.py:840-1000]() |
| `major_collection_step()` | One major collection step | [incminimark.py:1200-1300]() |
| `write_barrier()` | Write barrier entry | [incminimark.py:1700-1750]() |
| `pin()` / `unpin()` | Object pinning | [incminimark.py:2050-2200]() |

Sources: [rpython/memory/gc/incminimark.py:640-2200]()

---

# Page: Standard Library Modules

# Standard Library Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extra_tests/test_sqlite3.py](extra_tests/test_sqlite3.py)
- [lib-python/2.7/distutils/tests/test_build_ext.py](lib-python/2.7/distutils/tests/test_build_ext.py)
- [lib-python/2.7/sqlite3/test/dbapi.py](lib-python/2.7/sqlite3/test/dbapi.py)
- [lib-python/2.7/sqlite3/test/regression.py](lib-python/2.7/sqlite3/test/regression.py)
- [lib-python/2.7/test/test_sqlite.py](lib-python/2.7/test/test_sqlite.py)
- [lib_pypy/_sqlite3.py](lib_pypy/_sqlite3.py)
- [lib_pypy/_sqlite3_build.py](lib_pypy/_sqlite3_build.py)
- [pypy/doc/architecture.rst](pypy/doc/architecture.rst)
- [pypy/doc/coding-guide.rst](pypy/doc/coding-guide.rst)
- [pypy/doc/configuration.rst](pypy/doc/configuration.rst)
- [pypy/doc/cpython_differences.rst](pypy/doc/cpython_differences.rst)
- [pypy/doc/discussion/improve-rpython.rst](pypy/doc/discussion/improve-rpython.rst)
- [pypy/doc/eventhistory.rst](pypy/doc/eventhistory.rst)
- [pypy/doc/extradoc.rst](pypy/doc/extradoc.rst)
- [pypy/doc/faq.rst](pypy/doc/faq.rst)
- [pypy/doc/index-report.rst](pypy/doc/index-report.rst)
- [pypy/doc/index.rst](pypy/doc/index.rst)
- [pypy/doc/interpreter.rst](pypy/doc/interpreter.rst)
- [pypy/doc/objspace-proxies.rst](pypy/doc/objspace-proxies.rst)
- [pypy/doc/objspace.rst](pypy/doc/objspace.rst)
- [pypy/doc/sprint-reports.rst](pypy/doc/sprint-reports.rst)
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
- [pypy/module/posix/__init__.py](pypy/module/posix/__init__.py)
- [pypy/module/posix/app_posix.py](pypy/module/posix/app_posix.py)
- [pypy/module/posix/interp_posix.py](pypy/module/posix/interp_posix.py)
- [pypy/module/posix/test/test_posix2.py](pypy/module/posix/test/test_posix2.py)
- [rpython/rlib/_os_support.py](rpython/rlib/_os_support.py)
- [rpython/rlib/rdynload.py](rpython/rlib/rdynload.py)
- [rpython/rlib/rposix.py](rpython/rlib/rposix.py)
- [rpython/rlib/rposix_environ.py](rpython/rlib/rposix_environ.py)
- [rpython/rlib/rposix_stat.py](rpython/rlib/rposix_stat.py)
- [rpython/rlib/rwin32.py](rpython/rlib/rwin32.py)
- [rpython/rlib/rwin32file.py](rpython/rlib/rwin32file.py)
- [rpython/rlib/test/ldscript_broken1.so](rpython/rlib/test/ldscript_broken1.so)
- [rpython/rlib/test/ldscript_broken2.so](rpython/rlib/test/ldscript_broken2.so)
- [rpython/rlib/test/ldscript_working1.so](rpython/rlib/test/ldscript_working1.so)
- [rpython/rlib/test/ldscript_working2.so](rpython/rlib/test/ldscript_working2.so)
- [rpython/rlib/test/test_rdynload.py](rpython/rlib/test/test_rdynload.py)
- [rpython/rlib/test/test_rposix.py](rpython/rlib/test/test_rposix.py)
- [rpython/rlib/test/test_rposix_stat.py](rpython/rlib/test/test_rposix_stat.py)
- [rpython/rlib/test/test_rwin32.py](rpython/rlib/test/test_rwin32.py)
- [rpython/rtyper/lltypesystem/rffi.py](rpython/rtyper/lltypesystem/rffi.py)
- [rpython/rtyper/lltypesystem/test/test_rffi.py](rpython/rtyper/lltypesystem/test/test_rffi.py)
- [rpython/translator/c/src/stack.c](rpython/translator/c/src/stack.c)
- [rpython/translator/c/src/stack.h](rpython/translator/c/src/stack.h)

</details>



This document provides an overview of how PyPy implements the Python standard library, with a focus on general strategies and MicroNumPy as a key example. For information about specific modules like SQLite, see [SQLite and Other Modules](#4.2).

## General Implementation Strategies

PyPy implements the Python standard library using several different approaches, each with its own advantages and trade-offs:

| Strategy | Description | Pros | Cons | Examples |
|----------|-------------|------|------|----------|
| Pure Python/RPython | Implementing modules in pure Python/RPython | - Better JIT optimization<br>- Easier maintenance | - May be slower for some operations | Most standard library modules |
| CFFI-based Wrappers | Using CFFI to interface with C libraries | - Good compatibility<br>- Avoids CPython C API penalty | - Small overhead for C calls | SQLite, SSL |
| Special Optimized Implementations | Custom implementations for performance-critical modules | - Best performance<br>- JIT-friendly | - More complex<br>- Higher maintenance effort | MicroNumPy |

```mermaid
flowchart TD
    PyPyInterpreter["PyPy Interpreter"] --> StdLib["Standard Library"]
    StdLib --> PurePython["Pure Python/RPython\nModules"]
    StdLib --> CFExtensions["CFFI-wrapped\nC Libraries"]
    StdLib --> SpecialImpl["Special Optimized\nImplementations"]
    CFExtensions --> SQLite["_sqlite3"]
    CFExtensions --> SSL["_ssl"]
    SpecialImpl --> MicroNumPy["MicroNumPy"]
    MicroNumPy --> NDArray["N-dimensional Arrays"]
    MicroNumPy --> DataTypes["Data Types"]
    MicroNumPy --> Ufuncs["Universal Functions"]
    MicroNumPy --> JIT["JIT Optimization"]
```

Sources:
- `pypy/module/micronumpy/`
- `lib_pypy/_sqlite3.py`
- `pypy/doc/cpython_differences.rst`

### Pure Python/RPython Implementations

Most of PyPy's standard library is implemented in pure Python/RPython. This allows PyPy's JIT compiler to optimize the library code along with the application code, leading to better performance.

### CFFI-based Wrappers

For modules that interface with C libraries (like `_sqlite3`, `_ssl`), PyPy uses CFFI (C Foreign Function Interface) instead of the CPython C API. This approach makes it easier to maintain compatibility with different Python versions and avoids the performance penalty of using the CPython C API in PyPy.

The CFFI approach involves:
1. Defining a Python interface to the C library using CFFI
2. Implementing the Python module using this interface
3. Wrapping the C library's functionality in a Pythonic API

For example, the SQLite module uses CFFI to interface with the SQLite C library at [lib_pypy/_sqlite3.py:51-52]():

```python
from _sqlite3_cffi import ffi as _ffi, lib as _lib
```

### Special Optimized Implementations

For performance-critical modules, PyPy provides special optimized implementations. MicroNumPy is a prime example, implementing the NumPy API in a way that works well with PyPy's JIT compiler.

## MicroNumPy: PyPy's NumPy Implementation

MicroNumPy is PyPy's implementation of NumPy, designed to be compatible with the NumPy API while taking advantage of PyPy's JIT compiler for better performance.

### Architecture

```mermaid
classDiagram
    class W_NDimArray {
        +implementation
        +get_shape()
        +get_dtype()
        +descr_get_shape()
        +descr_get_strides()
        +descr_get_dtype()
    }
    
    class BaseConcreteArray {
        +dtype
        +storage
        +shape
        +strides
        +backstrides
        +get_shape()
        +get_strides()
        +getitem()
        +setitem()
    }
    
    class W_Dtype {
        +itemtype
        +byteorder
        +elsize
        +names
        +fields
    }
    
    class BaseType {
        +box()
        +unbox()
        +coerce()
        +read()
        +store()
    }
    
    class W_Ufunc {
        +name
        +nin
        +nout
        +identity
        +call()
        +reduce()
    }
    
    W_NDimArray --> BaseConcreteArray: implementation
    BaseConcreteArray --> W_Dtype: dtype
    W_Dtype --> BaseType: itemtype
    W_Ufunc ..> W_NDimArray: operates on
```

Sources:
- `pypy/module/micronumpy/ndarray.py`
- `pypy/module/micronumpy/concrete.py`
- `pypy/module/micronumpy/descriptor.py`
- `pypy/module/micronumpy/types.py`
- `pypy/module/micronumpy/ufuncs.py`

### Data Types

MicroNumPy implements NumPy's data types as RPython classes:

- `BaseType` [pypy/module/micronumpy/types.py:137-212](): The base class for all data types, defining the core interface.
- `Primitive` [pypy/module/micronumpy/types.py:158-206](): Base class for primitive data types.
- `Integer` [pypy/module/micronumpy/types.py:461-607](): Base class for integer types.
- `Float` [pypy/module/micronumpy/types.py:739-1093](): Base class for floating-point types.
- `ComplexFloating` [pypy/module/micronumpy/types.py:1156-1294](): Base class for complex types.

Specific types are implemented as subclasses, such as:
- `Int8` [pypy/module/micronumpy/types.py:608-615]()
- `UInt8` [pypy/module/micronumpy/types.py:616-624]()
- `Float32` [pypy/module/micronumpy/types.py:1138-1146]()
- `Float64` [pypy/module/micronumpy/types.py:1147-1155]()

Sources:
- `pypy/module/micronumpy/types.py`
- `pypy/module/micronumpy/test/test_dtypes.py`
- `pypy/module/micronumpy/test/test_scalar.py`

### N-dimensional Arrays

The core array object is `W_NDimArray` [pypy/module/micronumpy/ndarray.py:54-126](), which wraps an implementation object that handles the actual storage and operations:

- `BaseConcreteArray` [pypy/module/micronumpy/concrete.py:39-85](): Base class for array implementations.
- `ConcreteArray` [pypy/module/micronumpy/concrete.py:314-403](): A concrete implementation for regular arrays.
- `SliceArray` [pypy/module/micronumpy/concrete.py:538-591](): An implementation for array slices.

This separation allows for different array implementations with the same interface.

Sources:
- `pypy/module/micronumpy/ndarray.py`
- `pypy/module/micronumpy/concrete.py`
- `pypy/module/micronumpy/test/test_ndarray.py`

### Universal Functions (ufuncs)

Universal functions (ufuncs) are implemented as RPython classes:

- `W_Ufunc` [pypy/module/micronumpy/ufuncs.py:87-159](): Base class for all ufuncs.
- `W_Ufunc1` [pypy/module/micronumpy/ufuncs.py:162-322](): Base class for unary ufuncs (like `sin`, `cos`).
- `W_Ufunc2` [pypy/module/micronumpy/ufuncs.py:325-471](): Base class for binary ufuncs (like `add`, `multiply`).

These classes implement the core functionality of NumPy's ufuncs, such as broadcasting, type promotion, and reduction operations.

Sources:
- `pypy/module/micronumpy/ufuncs.py`
- `pypy/module/micronumpy/test/test_ufuncs.py`

### JIT Optimization

MicroNumPy is designed to work well with PyPy's JIT compiler through several key techniques:

```mermaid
flowchart TD
    PythonCode["Python NumPy Code"] --> Interpreter["PyPy Interpreter"]
    Interpreter --> MicroNumPy["MicroNumPy"]
    MicroNumPy --> Operations["Array Operations"]
    Operations --> Traces["JIT Traces"]
    Traces --> Optimization["Optimization Passes"]
    Optimization --> LoopUnrolling["Loop Unrolling"]
    Optimization --> Vectorization["SIMD Vectorization"]
    Optimization --> Specialization["Type Specialization"]
    Optimization --> MachineCode["Optimized Machine Code"]
    MachineCode --> Execution["Fast Execution"]
```

The main optimization techniques are:

1. **Loop specialization** [pypy/module/micronumpy/loop.py:17-129](): Creating specialized loops for different array operations.
   
2. **JIT hints** and drivers [pypy/module/micronumpy/loop.py:131-160](): Adding hints for the JIT compiler to optimize loops:
   ```python
   call1_driver = jit.JitDriver(
       name='numpy_call1',
       greens=['shapelen', 'share_iterator', 'func', 'calc_dtype', 'res_dtype'],
       reds='auto', vectorize=True)
   ```

3. **Vectorization** [pypy/module/micronumpy/test/test_zjit.py:1-20](): Using SIMD instructions when available.

4. **Specialized iterators** [pypy/module/micronumpy/iterators.py](): Optimized for different access patterns.

Sources:
- `pypy/module/micronumpy/loop.py`
- `pypy/module/micronumpy/compile.py`
- `pypy/module/micronumpy/test/test_zjit.py`

## Other Standard Library Modules

### SQLite Module

PyPy implements the SQLite module (`_sqlite3`) using CFFI to interface with the SQLite C library. This approach avoids the CPython C API compatibility layer, resulting in better performance. The implementation can be found in [lib_pypy/_sqlite3.py]().

Key classes include:
- `Connection` [lib_pypy/_sqlite3.py:197-447]()
- `Cursor` [lib_pypy/_sqlite3.py:449-1161]()
- `Statement` [lib_pypy/_sqlite3.py:1163-1311]()

For more details, see [SQLite and Other Modules](#4.2).

Sources:
- `lib_pypy/_sqlite3.py`

## Performance Considerations

PyPy's standard library implementation is designed to work well with PyPy's JIT compiler. This leads to better performance compared to CPython for many operations.

### JIT Optimization

PyPy's JIT compiler can optimize the standard library code along with the application code. This is particularly beneficial for compute-intensive operations like array processing in NumPy. The JIT optimization is enabled by special annotations in the code, like `@jit.unroll_safe` [pypy/module/micronumpy/loop.py:76]().

### Memory Management

PyPy's garbage collector is different from CPython's reference counting approach. This affects the behavior of resources like file handles and sockets, which might not be closed immediately when they go out of scope. The implications of this for standard library modules are documented in [PyPy's documentation on differences from CPython](cpython_differences.html).

### Trade-offs

The choice of implementation strategy involves trade-offs between compatibility, performance, and maintainability. PyPy aims to be compatible with CPython's standard library while taking advantage of PyPy's unique features for better performance.

Sources:
- `pypy/doc/cpython_differences.rst`
- `pypy/doc/faq.rst`

## Conclusion

PyPy's approach to implementing the standard library is focused on leveraging its JIT compiler for better performance. It uses pure Python/RPython for most modules, CFFI for interfacing with C libraries, and special optimized implementations for performance-critical modules like NumPy.

MicroNumPy is a prime example of this approach, providing a highly optimized implementation of the NumPy API that takes full advantage of PyPy's JIT compiler.

---

# Page: MicroNumPy Array Implementation

# MicroNumPy Array Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



PyPy's micronumpy module provides a NumPy-compatible array implementation centered on `W_NDimArray`. Arrays delegate to implementation strategies (`ConcreteArray`, `SliceArray`) that handle memory layout via a stride-based system. Universal functions (`W_Ufunc`) operate on arrays through JIT-optimized loops with vectorization. The dtype system (`W_Dtype`, `BaseType`) defines element types and operations.

## Architecture Overview

```mermaid
graph TB
    subgraph "Python-Level Array Objects"
        WNDimArray["W_NDimArray<br/>ndarray.py:31-68"]
        WDtype["W_Dtype<br/>descriptor.py:55-85"]
    end
    
    subgraph "Array Implementation Strategies"
        BaseConcreteArray["BaseConcreteArray<br/>concrete.py:39-66<br/>shape, strides, backstrides"]
        ConcreteArray["ConcreteArray<br/>concrete.py:153-304<br/>owns storage buffer"]
        SliceArray["SliceArray<br/>concrete.py:307-469<br/>view with parent reference"]
        VoidBoxStorage["VoidBoxStorage<br/>concrete.py:472-506<br/>record dtype storage"]
    end
    
    subgraph "Type System and Operations"
        BaseType["BaseType<br/>types.py:137-156"]
        Primitive["Primitive mixin<br/>types.py:158-242<br/>box/unbox, read/store"]
        IntegerTypes["Int8, Int16, Int32, Int64<br/>types.py:608-705"]
        FloatTypes["Float16, Float32, Float64<br/>types.py:1093-1154"]
        ComplexTypes["Complex64, Complex128<br/>types.py:1584-1663"]
    end
    
    subgraph "Iteration and Execution"
        ArrayIter["ArrayIter<br/>iterators.py:77-156<br/>stride-based iteration"]
        Loop["loop.py functions<br/>call1, call2, reduce"]
        JITDrivers["JitDriver instances<br/>vectorize=True"]
    end
    
    WNDimArray --> |"implementation"| BaseConcreteArray
    WNDimArray --> |"dtype"| WDtype
    BaseConcreteArray --> ConcreteArray
    BaseConcreteArray --> SliceArray
    BaseConcreteArray --> VoidBoxStorage
    SliceArray --> |"parent"| BaseConcreteArray
    
    WDtype --> |"itemtype"| BaseType
    BaseType --> Primitive
    Primitive --> IntegerTypes
    Primitive --> FloatTypes
    Primitive --> ComplexTypes
    
    BaseConcreteArray --> |"create_iter()"| ArrayIter
    Loop --> ArrayIter
    Loop --> JITDrivers
    Primitive --> |"operations used by"| Loop
```

**Diagram: Array implementation architecture showing delegation from W_NDimArray to strategies and execution through JIT-optimized loops**

Sources: [pypy/module/micronumpy/ndarray.py:31-68](), [pypy/module/micronumpy/concrete.py:39-506](), [pypy/module/micronumpy/types.py:137-1663](), [pypy/module/micronumpy/descriptor.py:55-85](), [pypy/module/micronumpy/loop.py:1-194](), [pypy/module/micronumpy/iterators.py:77-156]()

## Array Implementation and Storage Strategies

### W_NDimArray: The Python-Level Array

`W_NDimArray` at [pypy/module/micronumpy/ndarray.py:31-68]() is the Python-exposed `ndarray` object. It delegates all storage and indexing operations to its `implementation` attribute, a `BaseConcreteArray` instance.

```mermaid
classDiagram
    class W_NDimArray {
        +implementation: BaseConcreteArray
        +descr_get_shape(space)
        +descr_set_shape(space, w_new_shape)
        +descr_get_dtype(space)
        +descr_get_strides(space)
        +descr_get_ndim(space)
        +descr_get_size(space)
        +getitem(space, index)
        +setitem(space, index, value)
        +descr_fill(space, w_value)
    }
    
    class BaseConcreteArray {
        <<abstract>>
        +dtype: W_Dtype
        +start: int
        +shape: list~int~
        +strides: list~int~
        +backstrides: list~int~
        +order: int
        +size: int
        +getitem(index)
        +setitem(index, value)
        +getitem_bool(index)
        +setslice(space, arr)
        +create_iter(shape=None)
        +reshape(orig_array, new_shape, order)
        +get_view(space, orig_array, dtype, new_shape)
    }
    
    class ConcreteArray {
        +storage: RAW_STORAGE
        +gcstruct: lltype.Ptr
        +flags: int
        +__init__(shape, dtype, order, strides, backstrides)
        +fill(space, box)
        +copy(space)
        +create_slice(space, chunks)
        +create_axis_iter(shape, dim, cum)
        +setslice(space, arr)
    }
    
    class SliceArray {
        +parent: BaseConcreteArray
        +__init__(start, strides, backstrides, shape, parent, orig_arr, dtype)
        +reshape(orig_array, new_shape, order)
        +get_view(space, orig_array, dtype, new_shape)
        +get_real(space, orig_array)
        +get_imag(space, orig_array)
        +set_real(space, orig_array, w_value)
        +set_imag(space, orig_array, w_value)
    }
    
    class VoidBoxStorage {
        +storage: W_GenericBox
        +dtype: W_Dtype
        +__init__(size, dtype)
        +getitem(index)
        +setitem(index, value)
    }
    
    W_NDimArray --> |"implementation"| BaseConcreteArray
    BaseConcreteArray <|-- ConcreteArray
    BaseConcreteArray <|-- SliceArray
    BaseConcreteArray <|-- VoidBoxStorage
    SliceArray --> |"parent"| BaseConcreteArray
```

**Diagram: Array class hierarchy showing W_NDimArray delegation to storage strategies**

### Storage Strategies

The module uses three primary storage strategies:

| Strategy | Class | Storage Model | Use Case |
|----------|-------|---------------|----------|
| Concrete | `ConcreteArray` [pypy/module/micronumpy/concrete.py:153-304]() | Owns `RAW_STORAGE` buffer | Newly created arrays, array copies, results of operations |
| Slice/View | `SliceArray` [pypy/module/micronumpy/concrete.py:307-469]() | References parent array with `start` offset and custom strides | Array slicing (`arr[1:10:2]`), transpose, reshape (when possible) |
| Record | `VoidBoxStorage` [pypy/module/micronumpy/concrete.py:472-506]() | Stores single `W_GenericBox` for record dtypes | Scalar record arrays, structured dtype elements |

**ConcreteArray** allocates raw memory via `alloc_raw_storage` and stores it in the `storage` field. The `gcstruct` field holds a GC-tracked pointer for proper memory management. Flags at [pypy/module/micronumpy/concrete.py:153-176]() indicate contiguity (C/F order).

**SliceArray** avoids copying by maintaining a `parent` reference. The `start` offset combined with custom `strides` defines the view. Operations that require contiguous memory (like certain ufuncs) may force a copy via `ConcreteArray.copy()` at [pypy/module/micronumpy/concrete.py:260-279]().

**VoidBoxStorage** handles record dtypes by wrapping elements in box objects. This is a special case for structured arrays with named fields.

Sources: [pypy/module/micronumpy/base.py:31-68](), [pypy/module/micronumpy/concrete.py:39-506](), [pypy/module/micronumpy/ndarray.py:54-68]()

### Stride-Based Memory Model

Array memory layout is defined by `shape`, `strides`, and `backstrides` fields on `BaseConcreteArray`:

- **shape**: `list[int]` of dimension sizes (e.g., `[2, 3]` for 2×3 array)
- **strides**: `list[int]` of byte offsets to next element in each dimension
- **backstrides**: `list[int]` of byte offsets to step back when reaching end of dimension, computed as `stride * (shape[i] - 1)`
- **start**: integer offset into storage buffer (0 for `ConcreteArray`, may be non-zero for `SliceArray`)
- **order**: `NPY.CORDER` or `NPY.FORTRANORDER` constant

```mermaid
graph TB
    subgraph "Array shape=[2,3] dtype=int32 (4 bytes/element)"
        Layout[Memory Layout]
    end
    
    subgraph "C Order (row-major)"
        CStrides["strides = [12, 4]<br/>backstrides = [12, 8]<br/>order = NPY.CORDER"]
        CMemory["[0,0][0,1][0,2][1,0][1,1][1,2]<br/>Element [i,j] at offset: start + i*12 + j*4"]
    end
    
    subgraph "F Order (column-major)"
        FStrides["strides = [4, 8]<br/>backstrides = [4, 16]<br/>order = NPY.FORTRANORDER"]
        FMemory["[0,0][1,0][0,1][1,1][0,2][1,2]<br/>Element [i,j] at offset: start + i*4 + j*8"]
    end
    
    Layout --> CStrides
    Layout --> FStrides
    CStrides --> CMemory
    FStrides --> FMemory
```

**Diagram: Stride layout for C-contiguous vs Fortran-contiguous 2×3 int32 array**

#### Stride Calculation

Function `calc_strides` at [pypy/module/micronumpy/strides.py:240-268]() computes strides from shape and order:

- **C order**: Inner dimension has smallest stride. For `shape=[d0,d1,d2]` and `elsize=4`, strides are `[d1*d2*4, d2*4, 4]`.
- **F order**: Outer dimension has smallest stride. Strides are `[4, d0*4, d0*d1*4]`.

Function `calc_backstrides` at [pypy/module/micronumpy/strides.py:270-276]() computes backstrides as `[strides[i] * max(0, shape[i] - 1) for i in range(len(shape))]`.

#### Slicing and Strides

Slicing modifies strides without copying. For example, `arr[::2, 1::3]`:
- Dimension 0: `stride *= 2`, `shape /= 2` (step by 2)
- Dimension 1: `start += 1 * old_stride[1]`, `stride *= 3`, `shape = (shape - 1) / 3` (start at 1, step by 3)

Function `new_view` at [pypy/module/micronumpy/strides.py:91-223]() creates `SliceArray` views by computing new strides from `Chunk` objects representing slice parameters.

#### Iterator Use of Strides

`ArrayIter` at [pypy/module/micronumpy/iterators.py:77-156]() iterates using strides and backstrides. The `next()` method at [pypy/module/micronumpy/iterators.py:129-144]() advances the offset:

```python
# Simplified logic from ArrayIter.next()
for i in range(ndims - 1, -1, -1):
    offset += strides[i]
    if indices[i] < shape[i] - 1:
        indices[i] += 1
        break
    indices[i] = 0
    offset -= backstrides[i]  # Reset this dimension
```

This allows efficient iteration over any strided layout without materializing index arrays.

Sources: [pypy/module/micronumpy/concrete.py:39-66](), [pypy/module/micronumpy/strides.py:91-276](), [pypy/module/micronumpy/iterators.py:1-156]()

## Data Type System (W_Dtype and BaseType)

### W_Dtype

`W_Dtype` is the Python-level dtype object. It wraps a `BaseType` implementation (from `types.py`) and adds metadata like field names for structured arrays.

```mermaid
classDiagram
    class W_Dtype {
        +itemtype: BaseType
        +w_box_type: W_Root
        +byteorder: char
        +names: list
        +fields: dict
        +elsize: int
        +shape: list
        +subdtype: W_Dtype
        +base: W_Dtype
        +num: int
        +kind: char
        +char: char
        +box(value)
        +coerce(space, w_item)
        +is_bool()
        +is_int()
        +is_float()
        +is_complex()
    }
    
    class BaseType {
        +space: ObjSpace
        +malloc(size)
        +basesize()
    }
    
    class Primitive {
        <<mixin>>
        +T: lltype
        +BoxType: class
        +get_element_size()
        +box(value)
        +unbox(box)
        +read(arr, i, offset)
        +store(arr, i, offset, box)
    }
    
    W_Dtype --> BaseType : itemtype
    BaseType <|-- Bool
    BaseType <|-- Integer
    BaseType <|-- Float
    BaseType <|-- ComplexFloating
    Primitive --|> Bool
    Primitive --|> Integer
    Primitive --|> Float
    Primitive --|> ComplexFloating
```

**Diagram: W_Dtype and BaseType relationship**

Sources: [pypy/module/micronumpy/descriptor.py:55-137](), [pypy/module/micronumpy/types.py:137-203]()

### Type Hierarchy

The type system defines operations for each primitive type. Key classes:

- **BaseType** [pypy/module/micronumpy/types.py:137-156](): Abstract base with `space` and memory allocation
- **Primitive** [pypy/module/micronumpy/types.py:158-242](): Mixin with `box()/unbox()` and storage access
- **Bool** [pypy/module/micronumpy/types.py:362-458](): Boolean type with singleton `_True/_False`
- **Integer** [pypy/module/micronumpy/types.py:461-607](): Signed/unsigned integer operations
- **Float** [pypy/module/micronumpy/types.py:739-1092](): Floating point with NaN/Inf handling
- **ComplexFloating** [pypy/module/micronumpy/types.py:1156-1582](): Complex number operations

Concrete types like `Int32`, `Float64`, `Complex128` combine `BaseType` with `Primitive`/`Integer`/`Float`/`ComplexFloating` mixins.

```mermaid
graph TB
    BaseType["BaseType<br/>(types.py:137)"]
    Primitive["Primitive mixin<br/>(types.py:158)"]
    Integer["Integer mixin<br/>(types.py:461)"]
    Float["Float mixin<br/>(types.py:739)"]
    ComplexFloating["ComplexFloating mixin<br/>(types.py:1156)"]
    
    Int8["Int8(BaseType, Integer)<br/>(types.py:608)"]
    Int16["Int16(BaseType, Integer)<br/>(types.py:625)"]
    Int32["Int32(BaseType, Integer)<br/>(types.py:642)"]
    Int64["Int64(BaseType, Integer)<br/>(types.py:672)"]
    
    Float32["Float32(Float, BaseType)<br/>(types.py:1138)"]
    Float64["Float64(Float, BaseType)<br/>(types.py:1147)"]
    
    Complex64["Complex64(ComplexFloating, BaseType)<br/>(types.py:1584)"]
    Complex128["Complex128(ComplexFloating, BaseType)<br/>(types.py:1625)"]
    
    BaseType --> Int8
    BaseType --> Int16
    BaseType --> Int32
    BaseType --> Int64
    BaseType --> Float32
    BaseType --> Float64
    BaseType --> Complex64
    BaseType --> Complex128
    
    Primitive --> Int8
    Primitive --> Float32
    Primitive --> Complex64
    
    Integer --> Int8
    Integer --> Int16
    Integer --> Int32
    Integer --> Int64
    
    Float --> Float32
    Float --> Float64
    
    ComplexFloating --> Complex64
    ComplexFloating --> Complex128
```

**Diagram: Concrete type classes and their mixins**

Each type defines:
- `T`: RPython low-level type (e.g., `rffi.INT`, `rffi.DOUBLE`)
- `BoxType`: Wrapper class (e.g., `boxes.W_Int32Box`, `boxes.W_Float64Box`)
- Operations: `add`, `sub`, `mul`, `div`, comparison ops, math functions

Sources: [pypy/module/micronumpy/types.py:137-1663](), [pypy/module/micronumpy/boxes.py:1-50]()

## Universal Functions (W_Ufunc) and Array Operations

Universal functions (`W_Ufunc`) operate element-wise on arrays via JIT-optimized loops. The module provides three ufunc implementations for different arities and broadcasting rules.

### Ufunc Class Hierarchy

```mermaid
classDiagram
    class W_Ufunc {
        <<abstract>>
        +name: str
        +nin: int
        +nout: int
        +nargs: int
        +identity: W_GenericBox
        +promote_to_largest: bool
        +promote_to_float: bool
        +promote_bools: bool
        +int_only: bool
        +allow_bool: bool
        +allow_complex: bool
        +complex_to_float: bool
        +descr_call(space, __args__)
        +descr_reduce(space, w_obj, w_axis, w_dtype, w_out, keepdims)
        +descr_accumulate(space, w_obj, w_axis, w_dtype, w_out)
        +parse_kwargs(space, kwds_w)
    }
    
    class W_Ufunc1 {
        +func: function
        +done_func: function
        +call(space, args_w, sig, casting, extobj)
        +reduce(space, w_obj, w_axis, keepdims, out, dtype, variant)
    }
    
    class W_Ufunc2 {
        +func: function
        +comparison_func: bool
        +call(space, args_w, sig, casting, extobj)
        +reduce(space, w_obj, w_axis, keepdims, out, dtype, variant)
        +find_binop_result_dtype(space, dt1, dt2)
    }
    
    class W_UfuncGeneric {
        +dtypes: list~W_Dtype~
        +signature: str
        +core_enabled: bool
        +core_num_dims: list~int~
        +core_dim_ixs: list~int~
        +core_offsets: list~int~
        +external_loop: bool
        +type_resolver(space, args_w, out_args, sig, dtypes)
        +call(space, args_w, sig, casting, extobj)
    }
    
    W_Ufunc <|-- W_Ufunc1
    W_Ufunc <|-- W_Ufunc2
    W_Ufunc <|-- W_UfuncGeneric
```

**Diagram: Ufunc class hierarchy showing three implementations for different operation types**

### Ufunc Execution Pipeline

```mermaid
flowchart TD
    Start["W_Ufunc.descr_call(space, __args__)"] --> ParseKwargs["parse_kwargs():<br/>extract out, dtype, casting, sig, extobj"]
    ParseKwargs --> ValidateArgs{"Validate arg count<br/>nin ≤ len(args) ≤ nin+nout"}
    ValidateArgs -->|"Invalid"| Error["Raise ValueError"]
    ValidateArgs -->|"Valid"| DetermineClass{"Ufunc class?"}
    
    DetermineClass -->|"W_Ufunc1"| Call1["W_Ufunc1.call(space, args_w, sig, casting, extobj)"]
    DetermineClass -->|"W_Ufunc2"| Call2["W_Ufunc2.call(space, args_w, sig, casting, extobj)"]
    DetermineClass -->|"W_UfuncGeneric"| CallG["W_UfuncGeneric.call(space, args_w, sig, casting, extobj)"]
    
    Call1 --> FindDtype1["find_unaryop_result_dtype():<br/>determine calc_dtype, res_dtype"]
    Call2 --> FindDtype2["find_binop_result_dtype():<br/>determine calc_dtype, res_dtype"]
    CallG --> TypeResolver["type_resolver():<br/>match signature to input dtypes"]
    
    FindDtype1 --> Broadcast["shape_agreement():<br/>calculate broadcast shape"]
    FindDtype2 --> Broadcast
    TypeResolver --> Broadcast
    
    Broadcast --> AllocOut{"out provided?"}
    AllocOut -->|"Yes"| ValidateOut["Validate out shape/dtype"]
    AllocOut -->|"No"| CreateOut["W_NDimArray.from_shape(shape, res_dtype)"]
    
    ValidateOut --> ExecuteLoop["Execute loop function"]
    CreateOut --> ExecuteLoop
    
    ExecuteLoop --> Loop{"Operation"}
    Loop -->|"element-wise (nin=1)"| LoopCall1["loop.call1(space, shape, func, calc_dtype, w_obj, out)"]
    Loop -->|"element-wise (nin=2)"| LoopCall2["loop.call2(space, shape, func, calc_dtype, w_lhs, w_rhs, out)"]
    Loop -->|"reduce"| LoopReduce["loop.reduce(space, func, w_arr, axis_flags, dtype, out, identity)"]
    Loop -->|"accumulate"| LoopAccum["loop.accumulate(space, func, obj, axis, dtype, out, identity)"]
    
    LoopCall1 --> ReturnResult["Return W_NDimArray result"]
    LoopCall2 --> ReturnResult
    LoopReduce --> ReturnResult
    LoopAccum --> ReturnResult
```

**Diagram: Ufunc execution flow from Python call to JIT-optimized loop execution**

### Ufunc Examples and Loop Delegation

| Ufunc | Class | Nin/Nout | Loop Function | Implementation |
|-------|-------|----------|---------------|----------------|
| `np.negative(arr)` | `W_Ufunc1` | 1/1 | `loop.call1` | `types.py:Primitive.neg()` |
| `np.add(a, b)` | `W_Ufunc2` | 2/1 | `loop.call2` | `types.py:Primitive.add()` |
| `np.sin(arr)` | `W_Ufunc1` | 1/1 | `loop.call1` | `types.py:Float.sin()` |
| `np.sum(arr, axis=0)` | `W_Ufunc2.reduce` | 2/1 | `loop.reduce` | `types.py:Primitive.add()` |
| `np.matmul(a, b)` | `W_UfuncGeneric` | 2/1 | `loop.call_many_to_one` | Custom signature `'(n?,k),(k,m?)->(n?,m?)'` |

**W_Ufunc1** at [pypy/module/micronumpy/ufuncs.py:1022-1108]() handles unary operations. Method `call()` converts input to array, determines dtype via `find_unaryop_result_dtype()` at [pypy/module/micronumpy/casting.py:298-382](), and delegates to `loop.call1()` at [pypy/module/micronumpy/loop.py:136-160]().

**W_Ufunc2** at [pypy/module/micronumpy/ufuncs.py:1110-1250]() handles binary operations. Method `call()` broadcasts inputs via `shape_agreement()` at [pypy/module/micronumpy/strides.py:149-167](), determines result dtype via `find_binop_result_dtype()`, and delegates to `loop.call2()` at [pypy/module/micronumpy/loop.py:17-42]().

**W_UfuncGeneric** at [pypy/module/micronumpy/ufuncs.py:1251-1499]() handles operations with custom signatures (like `matmul`, `outer`, generalized ufuncs). It parses the signature string at [pypy/module/micronumpy/support.py:204-298]() to extract core dimensions, matches input dtypes via `type_resolver()` at [pypy/module/micronumpy/ufuncs.py:1309-1375](), and uses `nditer.W_NDIter` for complex broadcasting.

Sources: [pypy/module/micronumpy/ufuncs.py:87-1499](), [pypy/module/micronumpy/loop.py:17-194](), [pypy/module/micronumpy/casting.py:298-382](), [pypy/module/micronumpy/strides.py:149-167]()

## JIT-Optimized Loop Execution

The `loop.py` module provides functions for iterating over arrays and applying operations. These functions use JIT drivers with vectorization enabled.

### Loop Functions and JIT Drivers

```mermaid
graph TB
    subgraph "High-Level Loop Functions"
        call1["call1(space, shape, func, calc_dtype, w_obj, w_ret)<br/>(loop.py:136)"]
        call2["call2(space, shape, func, calc_dtype, w_lhs, w_rhs, out)<br/>(loop.py:17)"]
        reduce_flat["reduce_flat(space, func, w_arr, calc_dtype, done_func, identity)<br/>(loop.py:332)"]
        reduce["reduce(space, func, w_arr, axis_flags, dtype, out, identity)<br/>(loop.py:356)"]
        accumulate["accumulate(space, func, obj, axis, dtype, out, identity)<br/>(loop.py:408)"]
    end
    
    subgraph "JIT Drivers"
        call1_driver["call1_driver<br/>(loop.py:131)<br/>greens=['shapelen','func','calc_dtype','res_dtype']<br/>vectorize=True"]
        call2_driver["call2_driver<br/>(loop.py:87)<br/>greens=['shapelen','func','calc_dtype','res_dtype']<br/>vectorize=True"]
        reduce_flat_driver["reduce_flat_driver<br/>(loop.py:327)<br/>greens=['shapelen','func','done_func','calc_dtype']<br/>vectorize=True"]
        reduce_driver["reduce_driver<br/>(loop.py:351)<br/>greens=['shapelen','func','dtype']<br/>vectorize=True"]
    end
    
    subgraph "Iterators"
        ArrayIter["ArrayIter<br/>(iterators.py:77)"]
        create_iter["arr.create_iter(shape)"]
    end
    
    call1 --> call1_driver
    call2 --> call2_driver
    reduce_flat --> reduce_flat_driver
    reduce --> reduce_driver
    
    call1 --> create_iter
    call2 --> create_iter
    reduce --> create_iter
    
    create_iter --> ArrayIter
```

**Diagram: Loop functions and their JIT drivers**

### Iterator Optimization Strategy

The `call2` function optimizes iteration by sharing iterators when possible:

```mermaid
flowchart TD
    A["call2() receives w_lhs, w_rhs, out"] --> B{"Is lhs scalar?"}
    B -->|"Yes"| C{"out and rhs share state?"}
    B -->|"No"| D{"out and lhs share state?"}
    
    C -->|"Yes"| E["call2_advance_out_left<br/>(loop.py:126)<br/>Only advance out"]
    C -->|"No"| F["call2_advance_out_left_right<br/>(loop.py:129)<br/>Advance out, left, right"]
    
    D -->|"Yes"| G{"out and rhs share state?"}
    D -->|"No"| H{"lhs and rhs share state?"}
    
    G -->|"Yes"| I["call2_advance_out<br/>(loop.py:125)<br/>Only advance out"]
    G -->|"No"| J["call2_advance_out_right<br/>(loop.py:127)<br/>Advance out, right"]
    
    H -->|"Yes"| K["call2_advance_out_left_eq_right<br/>(loop.py:128)<br/>Advance out, left"]
    H -->|"No"| F
```

**Diagram: Iterator sharing optimization in call2**

Function `try_to_share_iterators_call2` at [pypy/module/micronumpy/loop.py:44-84]() selects the optimal iteration strategy. The specialized functions at [pypy/module/micronumpy/loop.py:125-129]() are generated by `generate_call2_cases` at [pypy/module/micronumpy/loop.py:86-123]().

### JIT Vectorization

JIT drivers declare `vectorize=True` to enable SIMD vectorization. The JIT compiler:
1. Records traces during loop execution
2. Analyzes dependency graphs to detect vectorizable operations
3. Generates packed SIMD instructions (SSE/AVX on x86, NEON on ARM)

Key vectorizable operations: element-wise arithmetic (`add`, `mul`), reductions (`sum`, `prod`), boolean operations (`any`, `all`).

Example from [pypy/module/micronumpy/test/test_zjit.py:157-166]():
```python
# Test case: define_float_add()
# Input: a = |30|; b = a + a; b -> 17
# Expected: JIT vectorizes the add operation
# check_vectorized(1, 1) verifies 1 loop was attempted and 1 succeeded
```

Test `test_float_add()` at [pypy/module/micronumpy/test/test_zjit.py:174-177]() runs this code and verifies vectorization counters via `Profiler.get_counter(Counters.OPT_VECTORIZED)`.

Sources: [pypy/module/micronumpy/loop.py:17-194](), [pypy/module/micronumpy/loop.py:327-382](), [pypy/module/micronumpy/iterators.py:77-156](), [pypy/module/micronumpy/test/test_zjit.py:26-178]()

## NumPy Compile DSL

The `compile.py` module provides a domain-specific language (DSL) for writing and testing NumPy operations without full interpreter overhead. It's used primarily in `test_zjit.py` for JIT benchmarks.

### FakeSpace and Execution

```mermaid
classDiagram
    class FakeSpace {
        +w_ValueError
        +w_TypeError
        +w_IndexError
        +wrap(obj)
        +newlist(items)
        +int_w(w_obj)
        +float_w(w_obj)
        +len_w(w_obj)
    }
    
    class InterpreterState {
        +code: list
        +variables: dict
        +results: list
        +run(space)
    }
    
    class Parser {
        +parse(code_string)
    }
    
    class Execute {
        +expr
        +name
        +run(interp)
    }
    
    class Assignment {
        +expr
        +name
        +run(interp)
    }
    
    Parser --> InterpreterState : creates
    InterpreterState --> Execute : contains
    InterpreterState --> Assignment : contains
    FakeSpace --> InterpreterState : used by
```

**Diagram: NumPy compile DSL components**

### DSL Syntax Examples

The DSL supports array creation, operations, and indexing:

```python
# Array creation
a = |30|              # range(30) as float64 array
b = [1, 2, 3]         # literal array
c = astype(|30|, int32)  # typed array

# Operations
d = a + b             # element-wise add
e = sum(a)            # reduction
f = a -> 3:10:2       # slicing: a[3:10:2]

# Function calls
g = unegative(a)      # ufunc call
h = dot(a, b)         # two-arg function
```

### Test Integration

From [pypy/module/micronumpy/test/test_zjit.py:38-56]():

```python
class TestNumpyJit(LLJitMixin):
    def setup_class(cls):
        # Define test code
        default = """
        a = [1,2,3,4]
        c = a + b
        sum(c) -> 1::1
        """
        # Parse into code objects
        p = Parser()
        cls.codes = [p.parse(default)]
    
    def compile_graph(self):
        def f(i):
            interp = InterpreterState(self.codes[i])
            interp.run(FakeSpace())
            return extract_result(interp.results[-1])
        # JIT compile f with vec=True for vectorization
```

The DSL allows writing concise array operations for JIT testing. The `InterpreterState.run()` method at [pypy/module/micronumpy/compile.py:462-531]() executes parsed operations using `FakeSpace`, a minimal object space implementation at [pypy/module/micronumpy/compile.py:57-330]().

Sources: [pypy/module/micronumpy/compile.py:1-531](), [pypy/module/micronumpy/test/test_zjit.py:26-127]()

## Core Features

### Data Type System

The data type system in MicroNumPy includes primitive types like integers, floats, and complex numbers, as well as structured types. Each type has methods for boxing (converting from raw data to a Python object), unboxing (extracting raw data from a Python object), and coercion (converting between different types).

Main data type categories:
- **Bool**: Boolean values (True/False)
- **Integer**: Signed and unsigned integers of various sizes (int8, uint8, int16, uint16, etc.)
- **Float**: Floating-point numbers (float16, float32, float64)
- **Complex**: Complex numbers (complex64, complex128)

Sources: [pypy/module/micronumpy/types.py:137-1302](), [pypy/module/micronumpy/test/test_dtypes.py:42-138]()

### Array Operations

MicroNumPy provides a rich set of operations for manipulating arrays:

#### Element-wise Operations
- Arithmetic operations (add, subtract, multiply, divide)
- Comparison operations (equal, not equal, greater than, less than)
- Logical operations (and, or, not)
- Mathematical functions (sin, cos, exp, log)

#### Reduction Operations
- Sum, product, min, max
- Any, all
- Mean, std, var

#### Indexing and Slicing
- Integer indexing
- Slice indexing
- Boolean indexing
- Advanced indexing

Sources: [pypy/module/micronumpy/ndarray.py:134-180](), [pypy/module/micronumpy/ufuncs.py:177-287]()

### Broadcasting

Broadcasting is a mechanism that allows operations between arrays of different shapes. It follows rules to determine the shape of the output array and how to align the elements of the input arrays.

The rules are:
1. If the arrays do not have the same number of dimensions, prepend the shape of the lower-dimensional array with ones until both shapes have the same length.
2. The two arrays are compatible in a dimension if they have the same size in that dimension or if one of them has size 1 in that dimension.
3. The output array has a size in each dimension that is the maximum of the sizes of the input arrays in that dimension.

Sources: [pypy/module/micronumpy/strides.py:149-167](), [pypy/module/micronumpy/test/test_ndarray.py:149-168]()

## Implementation Details

### Memory Management

MicroNumPy uses a contiguous block of memory to store array data. The memory is managed by PyPy's garbage collector, with special handling for large arrays.

For array manipulation, MicroNumPy uses views to avoid copying data when possible. A view is a new array object that shares the same data buffer as the original array but with possibly different shape, strides, and data type.

Sources: [pypy/module/micronumpy/concrete.py:98-123](), [pypy/module/micronumpy/strides.py:91-106]()

### Type Coercion

Type coercion is the process of converting values from one data type to another. MicroNumPy follows rules to determine the result type of operations involving different data types.

The general rule is to promote to the more general type:
- bool → int → float → complex
- smaller size → larger size

Sources: [pypy/module/micronumpy/casting.py:1-18]()

### Ufunc Implementation

Ufuncs are implemented as classes derived from `W_Ufunc`. There are specialized implementations for unary functions (`W_Ufunc1`), binary functions (`W_Ufunc2`), and generic functions (`W_UfuncGeneric`).

Each ufunc has:
- A name
- Number of input arguments (`nin`)
- Number of output arguments (`nout`)
- Optional identity value for reductions
- Type promotion rules
- Implementation function

Sources: [pypy/module/micronumpy/ufuncs.py:87-126](), [pypy/module/micronumpy/ufuncs.py:1022-1108](), [pypy/module/micronumpy/ufuncs.py:1109-1250]()

### Array Iterator Implementation

Array iteration is a critical operation for many array operations. MicroNumPy provides several iterator classes:

- `ArrayIter`: Basic iterator for arrays
- `PureShapeIter`: Iterator that iterates over indices
- `AxisIter`: Iterator that iterates along a specific axis
- `AllButAxisIter`: Iterator that iterates over all axes except one

Iterators are used by the loop module to implement element-wise operations, reductions, and other array operations.

Sources: [pypy/module/micronumpy/iterators.py:42-77](), [pypy/module/micronumpy/loop.py:286-324]()

## Performance Optimizations

### JIT Compilation

MicroNumPy leverages PyPy's JIT compiler to optimize array operations. The JIT compiler traces the execution of array operations and generates optimized machine code for frequently executed code paths.

Key optimizations include:
- Loop unrolling
- Constant folding
- Redundant guard elimination
- Vectorization

Sources: [pypy/module/micronumpy/test/test_zjit.py:107-168]()

### Shape and Stride Optimization

MicroNumPy includes optimizations for handling different array shapes and strides:

- Contiguous arrays (C or Fortran order) can be processed more efficiently
- Specialized implementations for common shapes and strides
- View reuse to avoid unnecessary copies

Sources: [pypy/module/micronumpy/strides.py:149-172](), [pypy/module/micronumpy/concrete.py:98-123]()

### Iterator Fusion

MicroNumPy can fuse multiple iterators to reduce overhead. For example, when performing a binary operation on two arrays, a single iterator can be used if the arrays have compatible shapes and strides.

Sources: [pypy/module/micronumpy/loop.py:44-84]()

## Conclusion

MicroNumPy is a complex but well-structured implementation of NumPy for PyPy. It provides efficient array operations through a combination of careful memory management, optimized iteration strategies, and JIT compilation. The core components - data types, N-dimensional arrays, and universal functions - work together to provide a comprehensive numerical computing library.

The design prioritizes performance while maintaining compatibility with the NumPy API, allowing PyPy users to run NumPy code with good performance.

---

# Page: POSIX and Operating System Interface

# POSIX and Operating System Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/module/posix/__init__.py](pypy/module/posix/__init__.py)
- [pypy/module/posix/app_posix.py](pypy/module/posix/app_posix.py)
- [pypy/module/posix/interp_posix.py](pypy/module/posix/interp_posix.py)
- [pypy/module/posix/test/test_posix2.py](pypy/module/posix/test/test_posix2.py)
- [rpython/rlib/_os_support.py](rpython/rlib/_os_support.py)
- [rpython/rlib/rdynload.py](rpython/rlib/rdynload.py)
- [rpython/rlib/rposix.py](rpython/rlib/rposix.py)
- [rpython/rlib/rposix_environ.py](rpython/rlib/rposix_environ.py)
- [rpython/rlib/rposix_stat.py](rpython/rlib/rposix_stat.py)
- [rpython/rlib/rwin32.py](rpython/rlib/rwin32.py)
- [rpython/rlib/rwin32file.py](rpython/rlib/rwin32file.py)
- [rpython/rlib/test/ldscript_broken1.so](rpython/rlib/test/ldscript_broken1.so)
- [rpython/rlib/test/ldscript_broken2.so](rpython/rlib/test/ldscript_broken2.so)
- [rpython/rlib/test/ldscript_working1.so](rpython/rlib/test/ldscript_working1.so)
- [rpython/rlib/test/ldscript_working2.so](rpython/rlib/test/ldscript_working2.so)
- [rpython/rlib/test/test_rdynload.py](rpython/rlib/test/test_rdynload.py)
- [rpython/rlib/test/test_rposix.py](rpython/rlib/test/test_rposix.py)
- [rpython/rlib/test/test_rposix_stat.py](rpython/rlib/test/test_rposix_stat.py)
- [rpython/rlib/test/test_rwin32.py](rpython/rlib/test/test_rwin32.py)
- [rpython/rtyper/lltypesystem/rffi.py](rpython/rtyper/lltypesystem/rffi.py)
- [rpython/rtyper/lltypesystem/test/test_rffi.py](rpython/rtyper/lltypesystem/test/test_rffi.py)

</details>



## Purpose and Scope

The `rposix` module provides PyPy's platform-independent abstraction layer for operating system functionality: file I/O, process management, directory operations, and environment variables. It wraps POSIX system calls and Windows APIs behind a unified interface.

**Key modules:**
- `rpython.rlib.rposix` - Core OS abstraction with platform detection
- `rpython.rlib.rposix_stat` - File status operations (`stat`, `fstat`, `lstat`)
- `rpython.rlib.rposix_environ` - Environment variable access
- `pypy.module.posix.interp_posix` - Python interpreter integration

Related: Foreign Function Interface (RFFI) [7.1], which `rposix` uses to declare external C functions.

Sources: [rpython/rlib/rposix.py:1-100](), [pypy/module/posix/interp_posix.py:1-50]()

## Architecture Overview

The POSIX interface operates in multiple layers, bridging from Python user code down to native system calls:

```mermaid
graph TB
    subgraph "Python User Code"
        UserCode["os.open(), os.read(),<br/>os.listdir(), etc."]
    end
    
    subgraph "PyPy Interpreter Layer"
        InterpPosix["pypy.module.posix.interp_posix<br/>open(), read(), listdir()"]
        FileEncoder["FileEncoder/FileDecoder<br/>Path handling"]
        WrapError["wrap_oserror(),<br/>wrap_oserror2()"]
    end
    
    subgraph "RPython Abstraction Layer"
        Rposix["rpython.rlib.rposix<br/>Platform-independent interface"]
        RposixStat["rpython.rlib.rposix_stat<br/>stat(), fstat(), lstat()"]
        SpecializedFuncs["@specialize.argtype decorators<br/>Dispatch by type"]
        ErrorHandling["handle_posix_error()<br/>get_saved_errno()"]
    end
    
    subgraph "FFI and Platform Layer"
        RFFI["rffi.llexternal()<br/>C function declarations"]
        PlatformBranching["Platform checks:<br/>_WIN32, _LINUX, _CYGWIN"]
        ECInfo["ExternalCompilationInfo<br/>includes, libraries"]
    end
    
    subgraph "Native OS"
        PosixCalls["POSIX system calls:<br/>open, read, write, stat"]
        Win32Calls["Windows APIs:<br/>CreateFile, ReadFile,<br/>GetFileAttributes"]
    end
    
    UserCode --> InterpPosix
    InterpPosix --> FileEncoder
    InterpPosix --> Rposix
    InterpPosix --> WrapError
    
    Rposix --> SpecializedFuncs
    Rposix --> ErrorHandling
    Rposix --> RposixStat
    
    SpecializedFuncs --> RFFI
    ErrorHandling --> RFFI
    RposixStat --> RFFI
    
    RFFI --> PlatformBranching
    RFFI --> ECInfo
    
    PlatformBranching --> PosixCalls
    PlatformBranching --> Win32Calls
```

**Diagram: POSIX Interface Architecture Layers**

**Layer responsibilities:**
- **Interpreter Layer** (`interp_posix`): Python-level error wrapping, path encoding via `FileEncoder`
- **RPython Abstraction** (`rposix`): Platform-independent interface, `@specialize.argtype` dispatch
- **FFI Layer** (`rffi`): C function declarations via `llexternal()`, errno management
- **Native OS**: System calls (POSIX) or Win32 APIs

Sources: [rpython/rlib/rposix.py:1-50](), [pypy/module/posix/interp_posix.py:1-120](), [rpython/rtyper/lltypesystem/rffi.py:74-225]()

## Core File Operations

### External Function Declarations

C functions declared via `external()` wrapper [rposix.py:222-224](), which calls `rffi.llexternal()` with platform-specific `ExternalCompilationInfo`:

```mermaid
graph LR
    subgraph "Function Declaration Pattern"
        External["external() wrapper<br/>[rposix.py:222-224]"]
        LLExternal["rffi.llexternal()"]
        ECI["ExternalCompilationInfo<br/>includes, libraries"]
    end
    
    subgraph "File Operations"
        Open["c_open / c_wopen<br/>[rposix.py:355-362]"]
        Read["c_read / wrap_read<br/>[rposix.py:474-486]"]
        Write["c_write / wrap_write<br/>[rposix.py:474-486]"]
        Close["c_close<br/>[rposix.py:487-488]"]
        Lseek["c_lseek<br/>[rposix.py:514-516]"]
    end
    
    subgraph "Error Handling"
        SaveErrno["save_err=RFFI_SAVE_ERRNO<br/>Capture errno after call"]
        GetErrno["get_saved_errno()<br/>[rposix.py:113-119]"]
        HandleError["handle_posix_error()<br/>[rposix.py:431-435]"]
    end
    
    External --> LLExternal
    External --> ECI
    
    LLExternal --> Open
    LLExternal --> Read
    LLExternal --> Write
    LLExternal --> Close
    LLExternal --> Lseek
    
    Open --> SaveErrno
    Read --> SaveErrno
    Write --> SaveErrno
    
    SaveErrno --> GetErrno
    GetErrno --> HandleError
```

**Diagram: File Operation Function Declaration and Error Handling**

Sources: [rpython/rlib/rposix.py:222-224](), [rpython/rlib/rposix.py:345-528](), [rpython/rlib/rposix.py:113-147]()

### Key File Operations

| Function | C Declaration | Windows Alternative | Purpose |
|----------|---------------|---------------------|---------|
| `open()` | `c_open` [rposix.py:355-357]() | `c_wopen` [rposix.py:360-362]() | Open file, return fd |
| `read()` | `c_read` [rposix.py:481-483]() | `wrap_read` [rposix.py:474-476]() | Read from fd |
| `write()` | `c_write` [rposix.py:484-486]() | `wrap_write` [rposix.py:477-479]() | Write to fd |
| `close()` | `c_close` [rposix.py:487-488]() | Same with `_close` | Close fd |
| `lseek()` | `c_lseek` [rposix.py:514-516]() | `_lseeki64` on Win32 | Seek in file |
| `dup()` | `c_dup` [rposix.py:345-346]() | Same with `_dup` | Duplicate fd |
| `dup2()` | `c_dup2` [rposix.py:347-348]() | Same with `_dup2` | Duplicate fd to specific number |

Sources: [rpython/rlib/rposix.py:345-528]()

### Windows-Specific Wrappers

On Windows, PyPy uses custom wrappers to handle platform quirks:

**Invalid Parameter Handler (IPH) Suppression**: Windows CRT validates parameters and calls IPH on invalid input. PyPy suppresses via custom wrappers [rposix.py:42-96]():

```mermaid
graph TB
    subgraph "Windows IPH Suppression"
        EnterIPH["c_enter_suppress_iph()<br/>[rposix.py:229-233]"]
        ExitIPH["c_exit_suppress_iph()<br/>[rposix.py:231-233]"]
        SuppressIPH["SuppressIPH context manager<br/>[rposix.py:253-263]"]
    end
    
    subgraph "Custom Wrappers"
        WrapRead["wrap_read()<br/>[rposix.py:84-90]"]
        WrapWrite["wrap_write()<br/>[rposix.py:65-83]"]
        Limits["Handles console limits:<br/>32767 bytes for TTY<br/>0x7fffffff max"]
    end
    
    SuppressIPH --> EnterIPH
    SuppressIPH --> ExitIPH
    
    WrapRead --> SuppressIPH
    WrapWrite --> SuppressIPH
    WrapWrite --> Limits
```

**Diagram: Windows Invalid Parameter Handler Suppression**

**Console write limit**: `wrap_write()` caps writes to TTY at 32,767 bytes, max 0x7fffffff otherwise [rposix.py:68-79]().

Sources: [rpython/rlib/rposix.py:42-96](), [rpython/rlib/rposix.py:229-277]()

## Path and Filename Handling

Path arguments accept `str`, `unicode`, or objects with `.as_bytes()` method. The `@dispatch_filename` decorator [interp_posix.py:74-84]() generates specialized versions:

```mermaid
graph TB
    subgraph "Path Type Dispatch"
        DispatchFilename["@dispatch_filename decorator<br/>[interp_posix.py:74-84]"]
        FileEncoder["FileEncoder<br/>[interp_posix.py:42-56]"]
        FileDecoder["FileDecoder<br/>[interp_posix.py:58-72]"]
    end
    
    subgraph "RPython Layer Conversion"
        AsBytes["_as_bytes()<br/>[rposix.py:371-383]"]
        AsBytes0["_as_bytes0()<br/>[rposix.py:386-390]"]
        AsUtf8["_as_utf8()<br/>[rposix.py:393-400]"]
        AsUtf80["_as_utf80()<br/>[rposix.py:403-407]"]
    end
    
    subgraph "Platform Branching"
        Win32Check{{"_WIN32?"}}
        UnicodeAPI["c_wopen, c_waccess<br/>rffi.CWCHARP"]
        ByteAPI["c_open, c_access<br/>rffi.CCHARP"]
    end
    
    DispatchFilename --> FileEncoder
    DispatchFilename --> FileDecoder
    
    FileEncoder --> AsUtf8
    FileDecoder --> AsBytes
    
    AsBytes --> AsBytes0
    AsUtf8 --> AsUtf80
    
    AsBytes0 --> Win32Check
    AsUtf80 --> Win32Check
    
    Win32Check -->|Yes| UnicodeAPI
    Win32Check -->|No| ByteAPI
```

**Diagram: Path Handling and Type Dispatch**

**Specialization**: `@specialize.argtype(0)` generates separate compiled versions per argument type [rposix.py:371]().

Sources: [pypy/module/posix/interp_posix.py:42-84](), [rpython/rlib/rposix.py:371-407]()

## Directory Operations

### Directory Listing

```mermaid
graph LR
    subgraph "listdir Implementation"
        Listdir["listdir(path)<br/>[rposix.py:846-893]"]
        Opendir["c_opendir()<br/>[rposix.py:789-790]"]
        Readdir["c_readdir()<br/>[rposix.py:797-798]"]
        Closedir["c_closedir()<br/>[rposix.py:799]"]
    end
    
    subgraph "POSIX Structures"
        DIRP["DIRP opaque pointer"]
        DIRENT["DIRENT struct<br/>d_name, d_ino, d_type"]
    end
    
    subgraph "Windows Alternative"
        FindFirstFile["FindFirstFile<br/>[rposix.py:870]"]
        FindNextFile["FindNextFile<br/>[rposix.py:882]"]
        WIN32_FIND_DATA["WIN32_FIND_DATA<br/>cFileName field"]
    end
    
    Listdir -->|POSIX| Opendir
    Opendir --> DIRP
    DIRP --> Readdir
    Readdir --> DIRENT
    DIRENT --> Closedir
    
    Listdir -->|Windows| FindFirstFile
    FindFirstFile --> WIN32_FIND_DATA
    WIN32_FIND_DATA --> FindNextFile
```

**Diagram: Directory Listing Platform Implementations**

**POSIX**: `c_opendir()` → `c_readdir()` loop → `c_closedir()` [rposix.py:789-827]()  
**Windows**: `FindFirstFile()` → `FindNextFile()` loop → `FindClose()` [rposix.py:870-893]()

### Directory Management

| Function | POSIX | Windows | Purpose |
|----------|-------|---------|---------|
| `chdir()` | `c_chdir` [rposix.py:623-624]() | Custom implementation [rposix.py:632-678]() | Change directory |
| `fchdir()` | `c_fchdir` [rposix.py:625-626]() | Not available | Change directory by fd |
| `getcwd()` | `c_getcwd` [rposix.py:723-749]() | Same with `_getcwd` | Get current directory |
| `getcwdu()` | `c_wgetcwd` [rposix.py:726-770]() | Returns unicode | Get cwd as unicode |
| `mkdir()` | Uses `rposix.mkdir` | Uses `rposix.mkdir` | Create directory |
| `rmdir()` | Uses `rposix.rmdir` | Uses `rposix.rmdir` | Remove directory |

**Windows `chdir()` complexity**: Must set magic environment variables for per-drive CWD (e.g., `=C:`) via `SetEnvironmentVariable()` [rposix.py:674-678]().

Sources: [rpython/rlib/rposix.py:623-770](), [pypy/module/posix/interp_posix.py:479-499]()

## Process Management Operations

### Process Creation and Control

```mermaid
graph TB
    subgraph "Process Creation"
        Fork["fork()<br/>[interp_posix.py:451-459]"]
        Execv["execv(path, args)<br/>[rposix.py:910-917]"]
        Execve["execve(path, args, env)<br/>[rposix.py:919-934]"]
        Spawnv["spawnv(mode, path, args)<br/>[rposix.py:936-942]"]
    end
    
    subgraph "Process Waiting"
        Wait["wait()<br/>[app_posix.py:207-212]"]
        Waitpid["waitpid(pid, options)<br/>os.waitpid()"]
        WaitMacros["WIFEXITED, WEXITSTATUS,<br/>WIFSIGNALED, etc."]
    end
    
    subgraph "Process Control"
        Kill["kill(pid, sig)<br/>[interp_posix.py:702-708]"]
        Killpg["killpg(pgid, sig)<br/>[interp_posix.py:710-716]"]
        Abort["abort()<br/>[interp_posix.py:718-722]"]
    end
    
    subgraph "Process Info"
        Getpid["getpid()<br/>[interp_posix.py:694-700]"]
        GetSetPgrp["getpgid(), setpgid()<br/>getpgrp(), setpgrp()"]
        GetSetSid["getsid(), setsid()"]
    end
    
    Fork --> Execv
    Fork --> Execve
    Fork --> Wait
    Wait --> Waitpid
    Waitpid --> WaitMacros
    
    Getpid -.->|process id| Kill
    Getpid -.->|process id| Waitpid
```

**Diagram: Process Management Operations**

### Process Execution Details

Argument marshalling pattern in `execve()` [rposix.py:919-934]():

1. `rffi.ll_liststr2charpp(args)` → `char**` for arguments
2. `rffi.ll_liststr2charpp(envstrs)` → `char**` for environment (each `"KEY=VALUE"`)
3. `c_execve(path, l_args, l_env)` - call C function
4. `rffi.free_charpp(l_args)`, `rffi.free_charpp(l_env)` - cleanup
5. If reached: `raise OSError(get_saved_errno(), "execve failed")`

Sources: [rpython/rlib/rposix.py:897-955](), [pypy/module/posix/interp_posix.py:451-460](), [pypy/module/posix/app_posix.py:139-229]()

## Error Handling and errno

### errno Management System

PyPy's errno handling is thread-local and integrated with the FFI layer:

```mermaid
graph TB
    subgraph "C Function Call with errno"
        LLExternal["rffi.llexternal(...<br/>save_err=RFFI_SAVE_ERRNO)"]
        ErrnoBefore["_errno_before()<br/>[rposix.py:151-168]"]
        CallCFunc["Actual C function call"]
        ErrnoCafter["_errno_after()<br/>[rposix.py:170-193]"]
    end
    
    subgraph "Thread-Local Storage"
        TLSErrno["rthread.tlfield_rpy_errno<br/>Saved errno"]
        TLSLastError["rthread.tlfield_rpy_lasterror<br/>Windows LastError"]
    end
    
    subgraph "RPython Access Functions"
        GetSavedErrno["get_saved_errno()<br/>[rposix.py:113-119]"]
        SetSavedErrno["set_saved_errno()<br/>[rposix.py:121-129]"]
        HandleError["handle_posix_error(name, result)<br/>[rposix.py:431-435]"]
    end
    
    LLExternal --> ErrnoBefore
    ErrnoBefore --> CallCFunc
    CallCFunc --> ErrnoCafter
    
    ErrnoBefore --> TLSErrno
    ErrnoCafter --> TLSErrno
    ErrnoCafter --> TLSLastError
    
    TLSErrno --> GetSavedErrno
    TLSErrno --> SetSavedErrno
    
    GetSavedErrno --> HandleError
```

**Diagram: errno Management and Thread-Local Storage**

### errno Flags

`save_err` parameter to `llexternal()` [rffi.py:62-73]():

| Flag | Value | Purpose |
|------|-------|---------|
| `RFFI_SAVE_ERRNO` | 1 | Save errno after call to TLS |
| `RFFI_READSAVED_ERRNO` | 2 | Restore saved errno before call |
| `RFFI_ZERO_ERRNO_BEFORE` | 4 | Set errno to 0 before call |
| `RFFI_FULL_ERRNO` | 3 | Save + read (1\|2) |
| `RFFI_SAVE_LASTERROR` | 8 | Windows: save GetLastError() |
| `RFFI_READSAVED_LASTERROR` | 16 | Windows: restore LastError |
| `RFFI_SAVE_WSALASTERROR` | 32 | Windows: save WSAGetLastError() |
| `RFFI_ALT_ERRNO` | 64 | Use alternate TLS slot |

Sources: [rpython/rtyper/lltypesystem/rffi.py:62-73](), [rpython/rlib/rposix.py:108-193]()

### Error Handling Pattern

Standard pattern [rposix.py:437-512]():

```python
c_function = external('name', [args], result, save_err=rffi.RFFI_SAVE_ERRNO)
result = c_function(args)
handle_posix_error('name', result)  # raises OSError if result < 0
```

`handle_posix_error()`: widens to `Signed`, checks negative, raises `OSError(get_saved_errno(), 'name failed')` [rposix.py:431-435]().

Sources: [rpython/rlib/rposix.py:431-435](), [rpython/rlib/rposix.py:437-528]()

## File Status Operations (stat)

### stat Structure and Fields

The `rposix_stat` module provides platform-independent access to file status information:

```mermaid
graph TB
    subgraph "Python-Level Access"
        StatFunc["stat(path), lstat(path), fstat(fd)<br/>[rposix_stat.py:292-321]"]
        StatResult["os.stat_result object<br/>[app_posix.py:20-69]"]
        Fields["st_mode, st_ino, st_dev, st_nlink,<br/>st_uid, st_gid, st_size,<br/>st_atime, st_mtime, st_ctime"]
    end
    
    subgraph "RPython Implementation"
        CStatStruct["STAT_STRUCT<br/>[rposix_stat.py:256-310]"]
        CStatFunc["c_stat, c_lstat, c_fstat<br/>[rposix_stat.py:312-350]"]
        BuildResult["build_stat_result()<br/>[interp_posix.py:228-267]"]
    end
    
    subgraph "Platform Differences"
        StatFields["STAT_FIELDS list<br/>[rposix_stat.py:50-74]"]
        TimeSpec["TIMESPEC struct<br/>tv_sec, tv_nsec<br/>(Linux/macOS/BSD)"]
        PortableFields["N_INDEXABLE_FIELDS = 10<br/>Portable across platforms"]
    end
    
    StatFunc --> CStatFunc
    CStatFunc --> CStatStruct
    CStatStruct --> StatFields
    StatFields --> TimeSpec
    
    CStatStruct --> BuildResult
    BuildResult --> StatResult
    StatResult --> Fields
    StatFields --> PortableFields
```

**Diagram: File Status (stat) Operations**

### High-Precision Timestamps

Linux/macOS/BSD: nanosecond precision via `TIMESPEC` struct [rposix_stat.py:43-46]()

- **Fields**: `st_atim.tv_sec`, `st_atim.tv_nsec` (`st_atimespec` on macOS)
- **Access**: `get_stat_ns_as_bigint(st, "atime")` → `rbigint` nanoseconds [rposix_stat.py:94-123]()
- **Python**: `st.st_atime` → `float`, but full precision preserved internally

### Platform-Specific Fields

| Field | POSIX | Windows | Notes |
|-------|-------|---------|-------|
| `st_mode` | ✓ | ✓ | File mode/permissions |
| `st_ino` | ✓ | ✓ (Python 3) | Inode number |
| `st_dev` | ✓ | ✓ (Python 3) | Device ID |
| `st_nlink` | ✓ | ✓ | Number of hard links |
| `st_uid` | ✓ | ✗ | User ID |
| `st_gid` | ✓ | ✗ | Group ID |
| `st_size` | ✓ | ✓ | File size in bytes |
| `st_atime` | ✓ | ✓ | Access time |
| `st_mtime` | ✓ | ✓ | Modification time |
| `st_ctime` | ✓ | ✓ | Status change (POSIX) or creation (Windows) |
| `st_blksize` | ✓ | ✗ | Block size |
| `st_blocks` | ✓ | ✗ | Number of blocks |
| `st_rdev` | ✓ | ✗ | Device type (if special file) |
| `st_flags` | BSD | ✗ | User-defined flags |
| `st_file_attributes` | ✗ | ✓ | Windows file attributes |
| `st_reparse_tag` | ✗ | ✓ | Windows reparse tag |

Sources: [rpython/rlib/rposix_stat.py:50-92](), [pypy/module/posix/app_posix.py:20-69](), [pypy/module/posix/interp_posix.py:228-267]()

## Environment Variable Operations

### Environment Access Architecture

```mermaid
graph TB
    subgraph "Python Level"
        OsEnviron["os.environ[key]<br/>os.environ[key] = value<br/>del os.environ[key]"]
        EnvController["OsEnvironController<br/>[rposix_environ.py:26-64]"]
    end
    
    subgraph "RPython Functions"
        Getenv["r_getenv(name)<br/>[rposix_environ.py:123-125]"]
        Putenv["r_putenv(name, value)<br/>[rposix_environ.py:126-127]"]
        Unsetenv["r_unsetenv(name)<br/>[rposix_environ.py:208-210]"]
        Envkeys["r_envkeys()<br/>[rposix_environ.py:99-101]"]
        Envitems["r_envitems()<br/>[rposix_environ.py:120-121]"]
    end
    
    subgraph "C Function Wrappers"
        OSGetenv["os_getenv<br/>[rposix_environ.py:129]"]
        OSPutenv["os_putenv<br/>[rposix_environ.py:130-131]"]
        OSUnsetenv["os_unsetenv<br/>[rposix_environ.py:215-216]"]
        Environ["os_get_environ()<br/>extern char **environ"]
    end
    
    subgraph "Memory Management"
        EnvKeepalive["envkeepalive.byname<br/>Keep putenv strings alive<br/>[rposix_environ.py:139-189]"]
    end
    
    OsEnviron --> EnvController
    EnvController --> Getenv
    EnvController --> Putenv
    EnvController --> Unsetenv
    
    Getenv --> OSGetenv
    Putenv --> OSPutenv
    Unsetenv --> OSUnsetenv
    
    Envkeys --> Environ
    Envitems --> Environ
    
    OSPutenv --> EnvKeepalive
```

**Diagram: Environment Variable Access System**

### putenv() Memory Management

`putenv()` stores pointer without copying. PyPy keepalive strategy [rposix_environ.py:139-189]():

1. `l_string = traits.str2charp(name + '=' + value)` - allocate C string
2. `putenv(l_string)` - register with OS (stores pointer)
3. `envkeepalive.byname[name] = l_string` - prevent GC collection
4. `traits.free_charp(l_oldstring)` - free previous value if exists

**Platforms**: `putenv()` (POSIX) [rposix_environ.py:130](), `_wputenv()` (Windows unicode) [rposix_environ.py:135]()

### environ Pointer Access

Platform-specific `environ` access [rposix_environ.py:76-93]():

- **Linux/BSD**: `extern char **environ` - direct global variable
- **macOS**: `_NSGetEnviron()` - function returning `char ***`
- **Windows**: `_environ` (MBCS) or `_wenviron` (UTF-16)

Sources: [rpython/rlib/rposix_environ.py:26-236](), [pypy/module/posix/interp_posix.py:527-589]()

## Integration with PyPy Interpreter

### Interpreter-Level Wrapping

The `pypy.module.posix.interp_posix` module provides the Python-visible interface:

```mermaid
graph TB
    subgraph "Interpreter Functions"
        InterpOpen["open(space, w_fname, flag, mode)<br/>[interp_posix.py:110-120]"]
        InterpRead["read(space, fd, buffersize)<br/>[interp_posix.py:145-153]"]
        InterpListdir["listdir(space, w_dirname)<br/>[interp_posix.py:591-632]"]
    end
    
    subgraph "Argument Handling"
        UnwrapSpec["@unwrap_spec decorators<br/>Type coercion"]
        DispatchFile["dispatch_filename()<br/>Unicode/bytes handling"]
        FileEncoder["FileEncoder.as_bytes()<br/>FileEncoder.as_utf8()"]
    end
    
    subgraph "Error Wrapping"
        WrapOserror["wrap_oserror(space, e)<br/>[error.py]"]
        WrapOserror2["wrap_oserror2(space, e, w_path)<br/>Include filename in error"]
        Oefmt["oefmt(space.w_OSError, ...)<br/>Format error message"]
    end
    
    subgraph "RPython Layer"
        RposixFuncs["rposix.open(), rposix.read(),<br/>rposix.listdir()"]
    end
    
    InterpOpen --> UnwrapSpec
    InterpOpen --> DispatchFile
    DispatchFile --> FileEncoder
    
    InterpOpen --> RposixFuncs
    InterpListdir --> RposixFuncs
    
    RposixFuncs -->|OSError| WrapOserror
    RposixFuncs -->|OSError| WrapOserror2
    WrapOserror2 --> Oefmt
```

**Diagram: Interpreter Integration Pattern**

### Common Patterns

**Pattern 1: Simple wrapper** [interp_posix.py:167-173]()
```python
@unwrap_spec(fd=c_int)
def close(space, fd):
    try:
        os.close(fd)
    except OSError as e:
        raise wrap_oserror(space, e)
```

**Pattern 2: Path dispatch** [interp_posix.py:427-432]()
```python
def unlink(space, w_path):
    try:
        dispatch_filename(rposix.unlink)(space, w_path)
    except OSError as e:
        raise wrap_oserror2(space, e, w_path)  # includes filename
```

**Pattern 3: Type specialization** [rposix.py:371-383]()
```python
@specialize.argtype(0)
def _as_bytes(path):
    if isinstance(path, str):
        return path
    elif isinstance(path, unicode):
        return path.encode('ascii')
    else:
        return path.as_bytes()  # FileEncoder/FileDecoder protocol
```

Sources: [pypy/module/posix/interp_posix.py:110-632](), [rpython/rlib/rposix.py:371-407]()

## Platform Configuration System

### ExternalCompilationInfo

The `ExternalCompilationInfo` class specifies how to compile and link external C code:

```mermaid
graph LR
    subgraph "ECI Components"
        Includes["includes<br/>Header files to include"]
        IncludeDirs["include_dirs<br/>Additional include paths"]
        Libraries["libraries<br/>Libraries to link"]
        SeparateSrc["separate_module_sources<br/>Additional C code"]
        PostBits["post_include_bits<br/>Code after includes"]
    end
    
    subgraph "Platform Detection"
        WIN32["_WIN32 = sys.platform.startswith('win32')"]
        LINUX["_LINUX = sys.platform.startswith('linux')"]
        MACOS["_MACOS = sys.platform.startswith('darwin')"]
        BSD["_BSD = sys.platform.startswith('openbsd')"]
    end
    
    subgraph "Conditional Compilation"
        ECIPlatform["eci = ExternalCompilationInfo(...)"]
        RffiPlatform["rffi_platform.configure(CConfig)"]
        Constants["Platform-specific constants<br/>SEEK_SET, O_NONBLOCK, etc."]
    end
    
    Includes --> ECIPlatform
    Libraries --> ECIPlatform
    SeparateSrc --> ECIPlatform
    
    WIN32 --> ECIPlatform
    LINUX --> ECIPlatform
    
    ECIPlatform --> RffiPlatform
    RffiPlatform --> Constants
```

**Diagram: Platform Configuration System**

### Platform-Specific Include Files

**POSIX Systems** [rposix.py:205-215]():
```python
includes = ['unistd.h', 'sys/types.h', 'sys/wait.h',
            'utime.h', 'sys/time.h', 'sys/times.h',
            'sys/resource.h', 'sched.h', 'grp.h', 
            'dirent.h', 'sys/stat.h', 'fcntl.h',
            'signal.h', 'sys/utsname.h', 'pty.h']
```

**Windows** [rposix.py:195-197]():
```python
includes = ['io.h', 'sys/utime.h', 'sys/types.h', 
            'process.h', 'time.h', 'direct.h', 'Windows.h']
```

### Platform Constant Configuration

Translation-time constant introspection [rposix.py:288-337]():

```python
class CConfig:
    _compilation_info_ = eci
    SEEK_SET = rffi_platform.DefinedConstantInteger('SEEK_SET')
    O_NONBLOCK = rffi_platform.DefinedConstantInteger('O_NONBLOCK')
    OFF_T = rffi_platform.SimpleType('off_t')
    HAVE_UTIMES = rffi_platform.Has('utimes')  # feature detection
    
config = rffi_platform.configure(CConfig)
globals().update(config)  # make constants available as module globals
```

`rffi_platform.configure()` compiles a test program, extracts values, returns dict. Constants available during RPython annotation/translation.

Sources: [rpython/rlib/rposix.py:194-337](), [rpython/rtyper/tool/rffi_platform.py]()

## Summary Table: Key Modules

| Module | Purpose | Key Classes/Functions |
|--------|---------|----------------------|
| `rpython.rlib.rposix` | Core OS abstraction layer | `open()`, `read()`, `write()`, `listdir()`, `fork()`, `execve()` |
| `rpython.rlib.rposix_stat` | File status operations | `stat()`, `fstat()`, `lstat()`, `STAT_FIELDS` |
| `rpython.rlib.rposix_environ` | Environment variables | `r_getenv()`, `r_putenv()`, `r_unsetenv()` |
| `rpython.rlib.rwin32` | Windows-specific APIs | `GetLastError()`, `FormatError()`, Windows handles |
| `pypy.module.posix.interp_posix` | Python-level interface | Interpreter wrappers, error handling |
| `pypy.module.posix.app_posix` | App-level helpers | `stat_result`, `fdopen()`, `popen()` |

Sources: [rpython/rlib/rposix.py:1-100](), [rpython/rlib/rposix_stat.py:1-50](), [rpython/rlib/rposix_environ.py:1-50](), [pypy/module/posix/interp_posix.py:1-50]()

---

# Page: SQLite Database Interface

# SQLite Database Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extra_tests/test_sqlite3.py](extra_tests/test_sqlite3.py)
- [lib-python/2.7/distutils/tests/test_build_ext.py](lib-python/2.7/distutils/tests/test_build_ext.py)
- [lib-python/2.7/sqlite3/test/dbapi.py](lib-python/2.7/sqlite3/test/dbapi.py)
- [lib-python/2.7/sqlite3/test/regression.py](lib-python/2.7/sqlite3/test/regression.py)
- [lib-python/2.7/test/test_sqlite.py](lib-python/2.7/test/test_sqlite.py)
- [lib_pypy/_sqlite3.py](lib_pypy/_sqlite3.py)
- [lib_pypy/_sqlite3_build.py](lib_pypy/_sqlite3_build.py)
- [pypy/doc/architecture.rst](pypy/doc/architecture.rst)
- [pypy/doc/coding-guide.rst](pypy/doc/coding-guide.rst)
- [pypy/doc/configuration.rst](pypy/doc/configuration.rst)
- [pypy/doc/cpython_differences.rst](pypy/doc/cpython_differences.rst)
- [pypy/doc/discussion/improve-rpython.rst](pypy/doc/discussion/improve-rpython.rst)
- [pypy/doc/eventhistory.rst](pypy/doc/eventhistory.rst)
- [pypy/doc/extradoc.rst](pypy/doc/extradoc.rst)
- [pypy/doc/faq.rst](pypy/doc/faq.rst)
- [pypy/doc/index-report.rst](pypy/doc/index-report.rst)
- [pypy/doc/index.rst](pypy/doc/index.rst)
- [pypy/doc/interpreter.rst](pypy/doc/interpreter.rst)
- [pypy/doc/objspace-proxies.rst](pypy/doc/objspace-proxies.rst)
- [pypy/doc/objspace.rst](pypy/doc/objspace.rst)
- [pypy/doc/sprint-reports.rst](pypy/doc/sprint-reports.rst)
- [rpython/translator/c/src/stack.c](rpython/translator/c/src/stack.c)
- [rpython/translator/c/src/stack.h](rpython/translator/c/src/stack.h)

</details>



## Purpose and Scope

This document describes PyPy's implementation of the SQLite database interface, provided by the `_sqlite3` module. This module implements the Python DB-API 2.0 specification for SQLite database access, allowing Python programs to interact with SQLite databases through a standard interface.

For information about other standard library modules in PyPy, see the parent page [Standard Library Modules](#5). For details about POSIX interfaces, see [POSIX and Operating System Interface](#5.2). For information about PyPy's C extension compatibility layer, see [C API Compatibility Layer (CPyExt)](#6.1).

Sources: [lib_pypy/_sqlite3.py:1-50]()

## Architecture Overview

PyPy's SQLite interface is implemented as a pure-Python module using CFFI (C Foreign Function Interface) to bind to the native SQLite C library. This differs from CPython's approach, which uses a C extension module.

```mermaid
graph TB
    subgraph "Application Level"
        APP["Python Application"]
    end
    
    subgraph "lib_pypy/_sqlite3.py"
        CONNECT["connect()<br/>factory function"]
        CONNECTION["Connection<br/>database connection"]
        CURSOR["Cursor<br/>query execution"]
        STATEMENT["Statement<br/>prepared statements"]
        CACHE["_StatementCache<br/>statement pooling"]
        EXCEPTIONS["Exception Classes<br/>Error, Warning, etc."]
    end
    
    subgraph "CFFI Binding Layer"
        CFFI_BUILD["_sqlite3_build.py<br/>CFFI definitions"]
        CFFI_LIB["_sqlite3_cffi.lib<br/>SQLite C functions"]
        CFFI_FFI["_sqlite3_cffi.ffi<br/>FFI object"]
    end
    
    subgraph "Native Library"
        SQLITE["libsqlite3<br/>SQLite C Library"]
    end
    
    APP --> CONNECT
    CONNECT --> CONNECTION
    CONNECTION --> CURSOR
    CONNECTION --> CACHE
    CURSOR --> STATEMENT
    CACHE --> STATEMENT
    
    CONNECTION --> CFFI_LIB
    CURSOR --> CFFI_LIB
    STATEMENT --> CFFI_LIB
    
    CFFI_BUILD -.builds.-> CFFI_LIB
    CFFI_BUILD -.builds.-> CFFI_FFI
    
    CFFI_LIB --> SQLITE
    CFFI_FFI --> SQLITE
```

Sources: [lib_pypy/_sqlite3.py:51](), [lib_pypy/_sqlite3_build.py:26-30]()

## Core Components

### Connection Object

The `Connection` class represents a database connection and is the primary entry point for database operations. It manages the underlying SQLite database handle and provides methods for transaction control and query execution.

```mermaid
graph LR
    subgraph "Connection Lifecycle"
        INIT["__init__()<br/>open database"]
        EXEC["execute()<br/>cursor shortcut"]
        COMMIT["commit()<br/>transaction"]
        ROLLBACK["rollback()<br/>transaction"]
        CLOSE["close()<br/>cleanup"]
    end
    
    subgraph "Connection State"
        DB["_db<br/>sqlite3* handle"]
        TRANS["_in_transaction<br/>transaction flag"]
        CACHE_OBJ["_statement_cache<br/>prepared stmt cache"]
        CURSORS["__cursors<br/>cursor tracking"]
        STMTS["__statements<br/>statement tracking"]
    end
    
    subgraph "SQLite C API"
        OPEN["sqlite3_open()"]
        STEP["sqlite3_step()"]
        CLOSE_C["sqlite3_close()"]
    end
    
    INIT --> DB
    INIT --> OPEN
    EXEC --> CACHE_OBJ
    COMMIT --> STEP
    ROLLBACK --> STEP
    CLOSE --> CLOSE_C
    
    DB --> OPEN
    DB --> CLOSE_C
```

Key responsibilities:
- **Database lifecycle management**: Opening and closing database connections [lib_pypy/_sqlite3.py:201-213](), [lib_pypy/_sqlite3.py:252-269]()
- **Transaction control**: Managing BEGIN, COMMIT, and ROLLBACK operations [lib_pypy/_sqlite3.py:415-428](), [lib_pypy/_sqlite3.py:429-460](), [lib_pypy/_sqlite3.py:461-480]()
- **Cursor creation**: Factory for creating `Cursor` objects [lib_pypy/_sqlite3.py:388-397]()
- **Statement caching**: Maintaining a cache of prepared statements [lib_pypy/_sqlite3.py:227]()
- **Thread safety**: Enforcing single-thread access when configured [lib_pypy/_sqlite3.py:234-235](), [lib_pypy/_sqlite3.py:284-294]()

Sources: [lib_pypy/_sqlite3.py:197-683]()

### Cursor Object

The `Cursor` class provides methods for executing SQL statements and retrieving results. It follows the DB-API 2.0 specification and serves as the primary interface for query execution.

```mermaid
graph TB
    subgraph "Cursor Operations"
        EXECUTE["execute(sql, params)<br/>single query"]
        EXECUTEMANY["executemany(sql, seq)<br/>batch DML"]
        EXECUTESCRIPT["executescript(sql)<br/>multi-statement"]
        FETCH["fetchone/fetchmany/fetchall<br/>retrieve results"]
    end
    
    subgraph "Cursor State"
        STMT["__statement<br/>Statement object"]
        ROW["__next_row<br/>prefetched row"]
        ROWCOUNT["__rowcount<br/>affected rows"]
        LASTROWID["__lastrowid<br/>insert rowid"]
        DESC["__description<br/>column metadata"]
    end
    
    subgraph "Iteration Support"
        ITER["__iter__()<br/>iterator protocol"]
        NEXT["__next__()<br/>fetch next"]
    end
    
    EXECUTE --> STMT
    EXECUTEMANY --> STMT
    FETCH --> ROW
    ITER --> NEXT
    NEXT --> ROW
```

Key features:
- **Query execution**: Single and batch SQL execution [lib_pypy/_sqlite3.py:896-898](), [lib_pypy/_sqlite3.py:900-902]()
- **Result fetching**: Iterator protocol and fetch methods [lib_pypy/_sqlite3.py:945-970](), [lib_pypy/_sqlite3.py:976-990]()
- **Row factory support**: Customizable row representation [lib_pypy/_sqlite3.py:960-961]()
- **Column metadata**: Description of result columns [lib_pypy/_sqlite3.py:1001-1021]()

Sources: [lib_pypy/_sqlite3.py:685-1026]()

### Statement Object

The `Statement` class represents a compiled SQL statement. It is an internal implementation detail that wraps SQLite's `sqlite3_stmt*` handle and manages parameter binding and execution.

```mermaid
graph LR
    subgraph "Statement Lifecycle"
        PREPARE["Statement(conn, sql)<br/>prepare statement"]
        BIND["_set_params(params)<br/>bind parameters"]
        STEP["sqlite3_step()<br/>execute"]
        RESET["_reset()<br/>reset for reuse"]
        FINALIZE["_finalize()<br/>cleanup"]
    end
    
    subgraph "Statement Properties"
        CSTMT["_statement<br/>sqlite3_stmt*"]
        TYPE["_type<br/>statement type"]
        VALID["_valid<br/>validity flag"]
        INUSE["_in_use<br/>usage tracking"]
    end
    
    PREPARE --> CSTMT
    BIND --> CSTMT
    STEP --> CSTMT
    RESET --> CSTMT
    FINALIZE --> CSTMT
```

Statement types are classified for transaction management:
- `_STMT_TYPE_UPDATE`: UPDATE statements [lib_pypy/_sqlite3.py:102]()
- `_STMT_TYPE_DELETE`: DELETE statements [lib_pypy/_sqlite3.py:103]()
- `_STMT_TYPE_INSERT`: INSERT statements [lib_pypy/_sqlite3.py:104]()
- `_STMT_TYPE_REPLACE`: REPLACE statements [lib_pypy/_sqlite3.py:105]()
- `_STMT_TYPE_SELECT`: SELECT statements [lib_pypy/_sqlite3.py:107]()
- `_STMT_TYPE_OTHER`: DDL and other statements [lib_pypy/_sqlite3.py:106]()

Sources: [lib_pypy/_sqlite3.py:1028-1200]()

### Statement Cache

The `_StatementCache` class implements a simple LRU cache for prepared statements to improve performance by reusing compiled SQL.

```mermaid
graph TB
    subgraph "_StatementCache"
        GET["get(sql)<br/>retrieve or prepare"]
        CACHE["cache<br/>OrderedDict"]
        MAXCOUNT["maxcount<br/>cache size limit"]
    end
    
    subgraph "Cache Logic"
        HIT["Cache Hit<br/>return existing"]
        MISS["Cache Miss<br/>prepare new"]
        EVICT["Eviction<br/>remove oldest"]
        INUSE["In-Use Check<br/>create duplicate"]
    end
    
    GET --> CACHE
    CACHE --> HIT
    CACHE --> MISS
    MISS --> EVICT
    HIT --> INUSE
```

The cache uses Python's `OrderedDict` to maintain insertion order and implements simple LRU eviction when the cache exceeds `maxcount` entries. When a statement is already in use, a new statement is prepared instead of reusing the cached one.

Sources: [lib_pypy/_sqlite3.py:176-194]()

## DB-API 2.0 Compliance

PyPy's SQLite module implements the Python Database API Specification v2.0, providing standard interfaces and exception classes.

### Module-Level API

| Constant/Function | Value/Signature | Purpose |
|------------------|-----------------|---------|
| `apilevel` | "2.0" | DB-API version |
| `threadsafety` | 1 | Thread safety level (shared modules) |
| `paramstyle` | "qmark" | Parameter style (?) |
| `version` | "2.6.0" | Module version |
| `sqlite_version` | Runtime value | SQLite library version |
| `connect()` | `connect(database, timeout=5.0, ...)` | Create connection |

Sources: [lib_pypy/_sqlite3.py:93-100](), [lib_pypy/_sqlite3.py:151-159]()

### Exception Hierarchy

```mermaid
graph TD
    StandardError["StandardError<br/>(Python 2) / Exception"]
    
    Error["Error"]
    Warning["Warning"]
    
    InterfaceError["InterfaceError"]
    DatabaseError["DatabaseError"]
    
    InternalError["InternalError"]
    OperationalError["OperationalError"]
    ProgrammingError["ProgrammingError"]
    IntegrityError["IntegrityError"]
    DataError["DataError"]
    NotSupportedError["NotSupportedError"]
    
    StandardError --> Error
    StandardError --> Warning
    
    Error --> InterfaceError
    Error --> DatabaseError
    
    DatabaseError --> InternalError
    DatabaseError --> OperationalError
    DatabaseError --> ProgrammingError
    DatabaseError --> IntegrityError
    DatabaseError --> DataError
    DatabaseError --> NotSupportedError
```

All exception instances include an `error_code` attribute containing the SQLite error code when applicable.

Sources: [lib_pypy/_sqlite3.py:111-148]()

## CFFI Integration

PyPy's SQLite implementation uses CFFI to interface with the native SQLite C library. The binding is defined in `_sqlite3_build.py` and compiled during PyPy's build process.

### CFFI Definitions

The CFFI binding declares the SQLite C API functions and constants:

```mermaid
graph TB
    subgraph "CFFI Build Process"
        BUILD_SCRIPT["_sqlite3_build.py<br/>FFI().cdef()"]
        CDEF["C Declarations<br/>sqlite3_* functions"]
        COMPILE["ffi.set_source()"]
        MODULE["_sqlite3_cffi module"]
    end
    
    subgraph "Key C Functions"
        OPEN["sqlite3_open()"]
        CLOSE["sqlite3_close()"]
        PREPARE["sqlite3_prepare_v2()"]
        STEP["sqlite3_step()"]
        FINALIZE["sqlite3_finalize()"]
        BIND["sqlite3_bind_*()"]
        COLUMN["sqlite3_column_*()"]
    end
    
    BUILD_SCRIPT --> CDEF
    CDEF --> COMPILE
    COMPILE --> MODULE
    
    MODULE --> OPEN
    MODULE --> CLOSE
    MODULE --> PREPARE
    MODULE --> STEP
    MODULE --> FINALIZE
    MODULE --> BIND
    MODULE --> COLUMN
```

The module imports from the compiled CFFI module:
```python
from _sqlite3_cffi import ffi as _ffi, lib as _lib
```

All SQLite C API calls are made through `_lib`:
- `_lib.sqlite3_open()` for opening databases [lib_pypy/_sqlite3.py:208]()
- `_lib.sqlite3_prepare_v2()` for preparing statements [lib_pypy/_sqlite3.py:417]()
- `_lib.sqlite3_step()` for executing statements [lib_pypy/_sqlite3.py:850]()
- `_lib.sqlite3_finalize()` for cleaning up statements [lib_pypy/_sqlite3.py:358]()

FFI objects are created using `_ffi`:
- `_ffi.new('sqlite3 **')` for output parameters [lib_pypy/_sqlite3.py:204]()
- `_ffi.string()` for converting C strings [lib_pypy/_sqlite3.py:306]()
- `_ffi.buffer()` for accessing binary data [lib_pypy/_sqlite3.py:788]()

Sources: [lib_pypy/_sqlite3.py:51](), [lib_pypy/_sqlite3_build.py:26-150]()

## Type System and Converters

PyPy's SQLite implementation provides automatic type conversion between Python objects and SQLite values.

### Type Mapping

| SQLite Type | Python Type | Retrieval Function |
|-------------|-------------|-------------------|
| `SQLITE_NULL` | `None` | Direct |
| `SQLITE_INTEGER` | `int` | `sqlite3_column_int64()` |
| `SQLITE_FLOAT` | `float` | `sqlite3_column_double()` |
| `SQLITE_TEXT` | `str/unicode` | `sqlite3_column_text()` + text_factory |
| `SQLITE_BLOB` | `bytes/buffer` | `sqlite3_column_blob()` |

### Parameter Binding

When binding parameters to SQL statements, Python values are converted to SQLite types:

```mermaid
graph TD
    PARAM["Python Parameter"]
    
    NONE["None"]
    INT["int/long"]
    FLOAT["float"]
    TEXT["str/unicode"]
    BUFFER["buffer/bytes"]
    
    BIND_NULL["sqlite3_bind_null()"]
    BIND_INT["sqlite3_bind_int64()"]
    BIND_DOUBLE["sqlite3_bind_double()"]
    BIND_TEXT["sqlite3_bind_text()"]
    BIND_BLOB["sqlite3_bind_blob()"]
    
    PARAM --> NONE
    PARAM --> INT
    PARAM --> FLOAT
    PARAM --> TEXT
    PARAM --> BUFFER
    
    NONE --> BIND_NULL
    INT --> BIND_INT
    FLOAT --> BIND_DOUBLE
    TEXT --> BIND_TEXT
    BUFFER --> BIND_BLOB
```

### Type Detection Flags

The `detect_types` parameter controls automatic type conversion:
- `PARSE_COLNAMES` (1): Parse type hints from column names [lib_pypy/_sqlite3.py:96]()
- `PARSE_DECLTYPES` (2): Parse type hints from declared types [lib_pypy/_sqlite3.py:97]()

When enabled, registered converter functions transform SQLite values to custom Python types. The cursor builds a row cast map during query execution [lib_pypy/_sqlite3.py:740-771]().

### Text Factory

The `text_factory` attribute on `Connection` controls how TEXT values are converted to Python objects. The default is `_unicode_text_factory`, which decodes bytes as UTF-8 [lib_pypy/_sqlite3.py:162-163](), [lib_pypy/_sqlite3.py:216]().

Sources: [lib_pypy/_sqlite3.py:773-809](), [lib_pypy/_sqlite3.py:1028-1200]()

## Statement Caching

Statement caching improves performance by reusing compiled SQL statements across multiple executions.

### Cache Architecture

```mermaid
graph LR
    subgraph "Connection"
        CONN["Connection._statement_cache"]
        MAXSIZE["cached_statements<br/>default: 100"]
    end
    
    subgraph "_StatementCache"
        DICT["OrderedDict<br/>sql -> Statement"]
        GET["get(sql)"]
    end
    
    subgraph "Cache Behavior"
        LOOKUP["SQL Lookup"]
        HIT["Hit: Return cached"]
        MISS["Miss: Prepare new"]
        EVICT["Evict oldest if full"]
        INUSE["If in use: Create new"]
    end
    
    CONN --> DICT
    MAXSIZE --> DICT
    GET --> LOOKUP
    LOOKUP --> HIT
    LOOKUP --> MISS
    MISS --> EVICT
    HIT --> INUSE
```

The cache is accessed through `Connection()` which is also callable [lib_pypy/_sqlite3.py:380-383]():
```python
def __call__(self, sql):
    return self._statement_cache.get(sql)
```

### Cache Eviction

When the cache exceeds `maxcount`:
1. The oldest (first inserted) statement is removed via `popitem(0)` [lib_pypy/_sqlite3.py:189]()
2. The new statement is added to the cache
3. The removed statement is finalized by the garbage collector

### Statement Reuse

If a cached statement is already in use (`_in_use` flag), a new statement is prepared instead [lib_pypy/_sqlite3.py:191-193](). This prevents conflicts when multiple cursors execute the same SQL concurrently within a connection.

Sources: [lib_pypy/_sqlite3.py:176-194](), [lib_pypy/_sqlite3.py:826]()

## Thread Safety

PyPy's SQLite implementation enforces thread safety through optional thread checking.

### Thread Checking Mechanism

When `check_same_thread=True` (default), the connection stores the creating thread's identifier:

```mermaid
graph TB
    INIT["Connection.__init__()"]
    CHECK["check_same_thread parameter"]
    STORE["Store thread_ident"]
    
    OPERATION["Any Connection method"]
    VERIFY["_check_thread()"]
    COMPARE["Compare current thread<br/>with stored ident"]
    
    MATCH["Match: Continue"]
    MISMATCH["Mismatch: Raise<br/>ProgrammingError"]
    
    INIT --> CHECK
    CHECK -->|True| STORE
    
    OPERATION --> VERIFY
    VERIFY --> COMPARE
    COMPARE --> MATCH
    COMPARE --> MISMATCH
```

Thread checking is performed at the start of most connection and cursor operations via decorators:
- `@_check_thread_wrap` on `Connection` methods [lib_pypy/_sqlite3.py:296-301]()
- Manual `_check_thread()` calls in `Cursor` methods [lib_pypy/_sqlite3.py:702]()

The thread identifier is obtained from `threading._get_ident()` [lib_pypy/_sqlite3.py:32](), [lib_pypy/_sqlite3.py:235]().

### Disabling Thread Checks

Thread checking can be disabled by passing `check_same_thread=False` to `connect()`. This allows a connection to be used across multiple threads, but the application must handle synchronization manually.

Sources: [lib_pypy/_sqlite3.py:234-235](), [lib_pypy/_sqlite3.py:284-294]()

## Error Handling

Error handling translates SQLite C API error codes into appropriate Python exceptions.

### Error Translation

The `Connection._get_exception()` method maps SQLite error codes to exception classes:

| SQLite Error Code | Python Exception | Usage |
|------------------|------------------|-------|
| `SQLITE_INTERNAL`, `SQLITE_NOTFOUND` | `InternalError` | Internal SQLite errors |
| `SQLITE_NOMEM` | `MemoryError` | Out of memory |
| `SQLITE_ERROR`, `SQLITE_PERM`, etc. | `OperationalError` | Database locked, I/O errors, etc. |
| `SQLITE_CORRUPT` | `DatabaseError` | Database file corrupted |
| `SQLITE_TOOBIG` | `DataError` | String/blob too large |
| `SQLITE_CONSTRAINT`, `SQLITE_MISMATCH` | `IntegrityError` | Constraint violations |
| `SQLITE_MISUSE` | `ProgrammingError` | SQLite API misuse |

### Error Construction

When an SQLite error occurs:
1. The error code is retrieved via `sqlite3_errcode()` [lib_pypy/_sqlite3.py:305]()
2. The error message is retrieved via `sqlite3_errmsg()` [lib_pypy/_sqlite3.py:306]()
3. An appropriate exception is constructed with the message [lib_pypy/_sqlite3.py:331-333]()
4. The error code is attached as `exc.error_code` [lib_pypy/_sqlite3.py:332]()

### Transaction Rollback Recovery

PyPy includes special handling for `SQLITE_LOCKED` errors that may occur due to non-deterministic garbage collection. When this error is encountered during statement execution, PyPy automatically resets previously committed statements and retries [lib_pypy/_sqlite3.py:852-859]().

Sources: [lib_pypy/_sqlite3.py:303-333](), [lib_pypy/_sqlite3.py:852-859]()

## Memory Management

PyPy's non-reference-counted garbage collection requires special memory management considerations for SQLite objects.

### Statement Lifecycle

```mermaid
graph TB
    subgraph "Statement Tracking"
        CONN["Connection"]
        RAW["__rawstatements<br/>set of stmt pointers"]
        WEAK["__statements<br/>weakref list"]
        COUNTER["__statements_counter"]
    end
    
    subgraph "Statement Creation"
        PREPARE["sqlite3_prepare_v2()"]
        REMEMBER["_remember_statement()"]
        ADD_RAW["Add to __rawstatements"]
        ADD_WEAK["Add weakref to __statements"]
    end
    
    subgraph "Statement Cleanup"
        FINALIZE_METHOD["Statement._finalize()"]
        REMOVE_RAW["Remove from __rawstatements"]
        FINALIZE_C["sqlite3_finalize()"]
    end
    
    CONN --> RAW
    CONN --> WEAK
    
    PREPARE --> REMEMBER
    REMEMBER --> ADD_RAW
    REMEMBER --> ADD_WEAK
    
    FINALIZE_METHOD --> REMOVE_RAW
    REMOVE_RAW --> FINALIZE_C
```

The double tracking system ensures:
1. **Raw statements set**: Prevents premature finalization by keeping strong references to the underlying C pointers [lib_pypy/_sqlite3.py:226]()
2. **Weak references**: Allows Python-level Statement objects to be garbage collected while tracking them [lib_pypy/_sqlite3.py:224]()

### Cursor Tracking

Similarly, cursors are tracked using weak references and a periodic cleanup mechanism [lib_pypy/_sqlite3.py:222-223](), [lib_pypy/_sqlite3.py:335-341]().

### Connection Cleanup

When closing a connection:
1. All tracked statements are finalized [lib_pypy/_sqlite3.py:255]()
2. Raw statement pointers are explicitly cleaned up [lib_pypy/_sqlite3.py:260-263]()
3. The database connection is closed [lib_pypy/_sqlite3.py:265-269]()

### Memory Pressure Notification

PyPy notifies the garbage collector about SQLite database memory usage via `add_memory_pressure()` [lib_pypy/_sqlite3.py:34](), [lib_pypy/_sqlite3.py:158](). This helps the GC make better decisions about when to collect.

Sources: [lib_pypy/_sqlite3.py:222-228](), [lib_pypy/_sqlite3.py:252-269](), [lib_pypy/_sqlite3.py:343-358]()

## Key Differences from CPython

While PyPy's SQLite implementation is largely compatible with CPython's, there are some implementation differences:

### CFFI vs C Extension

- **CPython**: Implemented as a C extension module with direct C API access
- **PyPy**: Implemented in Python using CFFI to bind to SQLite C library

This architectural difference means:
- PyPy's implementation is easier to maintain and debug
- PyPy avoids the overhead of CPython's C API emulation (cpyext)
- Performance characteristics may differ, especially for small, frequent operations

### Statement Lifetime Management

Due to non-deterministic garbage collection, PyPy includes additional logic:
- Explicit tracking of raw statement pointers [lib_pypy/_sqlite3.py:226]()
- Automatic retry on `SQLITE_LOCKED` errors [lib_pypy/_sqlite3.py:857-859]()
- Special handling for statements after transaction commits [lib_pypy/_sqlite3.py:435-446]()

### Compatible Behavior

Both implementations:
- Follow DB-API 2.0 specification
- Support the same parameter binding styles
- Provide identical exception hierarchies
- Support custom converters and adapters
- Implement statement caching

Sources: [lib_pypy/_sqlite3.py:1-50](), [pypy/doc/cpython_differences.rst:617-693]()

---

# Page: CPython Compatibility

# CPython Compatibility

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
- [pypy/interpreter/interactive.py](pypy/interpreter/interactive.py)
- [pypy/module/cpyext/__init__.py](pypy/module/cpyext/__init__.py)
- [pypy/module/cpyext/api.py](pypy/module/cpyext/api.py)
- [pypy/module/cpyext/buffer.py](pypy/module/cpyext/buffer.py)
- [pypy/module/cpyext/classobject.py](pypy/module/cpyext/classobject.py)
- [pypy/module/cpyext/include/Python.h](pypy/module/cpyext/include/Python.h)
- [pypy/module/cpyext/include/memoryobject.h](pypy/module/cpyext/include/memoryobject.h)
- [pypy/module/cpyext/include/object.h](pypy/module/cpyext/include/object.h)
- [pypy/module/cpyext/include/patchlevel.h](pypy/module/cpyext/include/patchlevel.h)
- [pypy/module/cpyext/include/tupleobject.h](pypy/module/cpyext/include/tupleobject.h)
- [pypy/module/cpyext/memoryobject.py](pypy/module/cpyext/memoryobject.py)
- [pypy/module/cpyext/methodobject.py](pypy/module/cpyext/methodobject.py)
- [pypy/module/cpyext/modsupport.py](pypy/module/cpyext/modsupport.py)
- [pypy/module/cpyext/object.py](pypy/module/cpyext/object.py)
- [pypy/module/cpyext/pyerrors.py](pypy/module/cpyext/pyerrors.py)
- [pypy/module/cpyext/pyobject.py](pypy/module/cpyext/pyobject.py)
- [pypy/module/cpyext/slotdefs.py](pypy/module/cpyext/slotdefs.py)
- [pypy/module/cpyext/src/intobject.c](pypy/module/cpyext/src/intobject.c)
- [pypy/module/cpyext/src/object.c](pypy/module/cpyext/src/object.c)
- [pypy/module/cpyext/src/tupleobject.c](pypy/module/cpyext/src/tupleobject.c)
- [pypy/module/cpyext/state.py](pypy/module/cpyext/state.py)
- [pypy/module/cpyext/test/_sre.c](pypy/module/cpyext/test/_sre.c)
- [pypy/module/cpyext/test/buffer_test.c](pypy/module/cpyext/test/buffer_test.c)
- [pypy/module/cpyext/test/comparisons.c](pypy/module/cpyext/test/comparisons.c)
- [pypy/module/cpyext/test/date.c](pypy/module/cpyext/test/date.c)
- [pypy/module/cpyext/test/foo.c](pypy/module/cpyext/test/foo.c)
- [pypy/module/cpyext/test/foo3.c](pypy/module/cpyext/test/foo3.c)
- [pypy/module/cpyext/test/specmethdocstring.c](pypy/module/cpyext/test/specmethdocstring.c)
- [pypy/module/cpyext/test/test_api.py](pypy/module/cpyext/test/test_api.py)
- [pypy/module/cpyext/test/test_borrow.py](pypy/module/cpyext/test/test_borrow.py)
- [pypy/module/cpyext/test/test_classobject.py](pypy/module/cpyext/test/test_classobject.py)
- [pypy/module/cpyext/test/test_cpyext.py](pypy/module/cpyext/test/test_cpyext.py)
- [pypy/module/cpyext/test/test_import_module.c](pypy/module/cpyext/test/test_import_module.c)
- [pypy/module/cpyext/test/test_memoryobject.py](pypy/module/cpyext/test/test_memoryobject.py)
- [pypy/module/cpyext/test/test_methodobject.py](pypy/module/cpyext/test/test_methodobject.py)
- [pypy/module/cpyext/test/test_object.py](pypy/module/cpyext/test/test_object.py)
- [pypy/module/cpyext/test/test_pyerrors.py](pypy/module/cpyext/test/test_pyerrors.py)
- [pypy/module/cpyext/test/test_tupleobject.py](pypy/module/cpyext/test/test_tupleobject.py)
- [pypy/module/cpyext/test/test_typeobject.py](pypy/module/cpyext/test/test_typeobject.py)
- [pypy/module/cpyext/test/test_version.py](pypy/module/cpyext/test/test_version.py)
- [pypy/module/cpyext/tupleobject.py](pypy/module/cpyext/tupleobject.py)
- [pypy/module/cpyext/typeobject.py](pypy/module/cpyext/typeobject.py)
- [pypy/module/sys/test/test_version.py](pypy/module/sys/test/test_version.py)
- [pypy/module/sys/version.py](pypy/module/sys/version.py)
- [pypy/tool/clean_old_branches.py](pypy/tool/clean_old_branches.py)
- [pypy/tool/test/test_license.py](pypy/tool/test/test_license.py)
- [rpython/doc/conf.py](rpython/doc/conf.py)
- [rpython/doc/requirements.txt](rpython/doc/requirements.txt)
- [rpython/rlib/compilerinfo.py](rpython/rlib/compilerinfo.py)
- [rpython/rlib/test/test_compilerinfo.py](rpython/rlib/test/test_compilerinfo.py)
- [rpython/translator/c/src/commondefs.h](rpython/translator/c/src/commondefs.h)

</details>



This page documents how PyPy maintains compatibility with CPython, particularly focusing on the CPyExt module which provides a C API compatibility layer. This compatibility layer allows C extensions written for CPython to work with PyPy with minimal or no modifications.

If you're looking for information on version compatibility between PyPy and CPython, see [Version Management](#5.2).

## Overview of CPython Compatibility

PyPy aims to be compatible with CPython at both the Python language level and the C API level. While PyPy is designed from the ground up as a different implementation of Python, it provides compatibility layers to ensure that code written for CPython works correctly on PyPy.

```mermaid
graph TD
    subgraph "Python Code"
        PythonApp["Python Application"]
        PythonLibraries["Python Libraries"]
    end
    
    subgraph "Extension Modules"
        NativeExt["Native C Extensions"]
        PurePyExt["Pure Python Extensions"]
    end
    
    subgraph "PyPy Architecture"
        PyPyInterpreter["PyPy Interpreter"]
        JIT["JIT Compiler"]
        ObjSpace["Object Space"]
        CPyExt["CPyExt (C API Compatibility)"]
    end
    
    PythonApp --> PyPyInterpreter
    PythonLibraries --> PyPyInterpreter
    PurePyExt --> PyPyInterpreter
    NativeExt --> CPyExt
    CPyExt --> ObjSpace
    ObjSpace --> PyPyInterpreter
    PyPyInterpreter --> JIT
```

Sources: [pypy/module/cpyext/api.py](). [pypy/module/cpyext/__init__.py]().

## C API Compatibility Layer (CPyExt)

The CPyExt module implements CPython's C API for PyPy. It allows C extensions written for CPython to be used with PyPy without modification or recompilation.

### API Function Registration

At the core of CPyExt is the `cpython_api` decorator that registers functions as part of the CPython C API.

```python
@cpython_api(argtypes, restype, error=_NOT_SPECIFIED, header=DEFAULT_HEADER,
             gil=None, result_borrowed=False, result_is_ll=False):
    """
    Declares a function to be exported.
    - `argtypes`, `restype` are lltypes and describe the function signature.
    - `error` is the value returned when an applevel exception is raised.
    - `header` is the header file to export the function in.
    - set `gil` to "acquire", "release" or "around" to acquire the GIL,
      release the GIL, or both
    """
```

This decorator handles argument conversion, error handling, and GIL management for C API functions.

Sources: [pypy/module/cpyext/api.py:443-476]().

### Object Conversion

A critical part of the compatibility layer is the conversion between PyPy objects and CPython's C API objects:

```mermaid
graph LR
    subgraph "PyPy World"
        W_Root["W_Root (PyPy object)"]
        W_TypeObject["W_TypeObject"]
    end
    
    subgraph "Conversion Layer"
        direction LR
        as_pyobj["as_pyobj()"]
        from_ref["from_ref()"]
        track_reference["track_reference()"]
    end
    
    subgraph "C API World"
        PyObject["PyObject (C struct)"]
        PyTypeObject["PyTypeObject (C struct)"]
    end
    
    W_Root -->|"Convert to C"| as_pyobj
    as_pyobj -->|"Create/Get"| PyObject
    PyObject -->|"Convert to PyPy"| from_ref
    from_ref -->|"Get/Create"| W_Root
    
    W_Root -.->|"Link"| PyObject
```

Key functions:
- `as_pyobj(space, w_obj)`: Converts a PyPy object to a CPython PyObject
- `from_ref(space, ref)`: Converts a CPython PyObject to a PyPy object
- `track_reference(space, py_obj, w_obj)`: Links a CPython PyObject with a PyPy object

Sources: [pypy/module/cpyext/pyobject.py:211-254](), [pypy/module/cpyext/pyobject.py:291-313]().

### Reference Counting

PyPy uses a garbage collector rather than reference counting. However, for C API compatibility, it simulates reference counting for PyObjects:

```python
def track_reference(space, py_obj, w_obj):
    """
    Ties together a PyObject and an interpreter object.
    The PyObject's refcnt is increased by REFCNT_FROM_PYPY.
    """
    assert py_obj.c_ob_refcnt < rawrefcount.REFCNT_FROM_PYPY
    py_obj.c_ob_refcnt += rawrefcount.REFCNT_FROM_PYPY
    w_obj._cpyext_attach_pyobj(space, py_obj)
```

When a PyObject's reference count drops to zero, the object is deallocated:

```python
def _dealloc(space, obj):
    # This frees an object after its refcount dropped to zero
    assert obj.c_ob_refcnt == 0
    pto = obj.c_ob_type
    obj_voidp = rffi.cast(rffi.VOIDP, obj)
    try:
        generic_cpy_call(space, pto.c_tp_free, obj_voidp)
    finally:
        if pto.c_tp_flags & Py_TPFLAGS_HEAPTYPE:
            decref(space, rffi.cast(PyObject, pto))
```

Sources: [pypy/module/cpyext/pyobject.py:236-246](), [pypy/module/cpyext/object.py:50-60]().

## Type System Compatibility

### Type Objects

CPython represents Python types as PyTypeObject structures in C. PyPy provides the W_TypeObject class that is compatible with CPython's PyTypeObject:

```mermaid
graph TD
    subgraph "PyPy Type System"
        W_TypeObject["W_TypeObject"]
        Typedef["TypeDef"]
        Layout["Layout"]
    end
    
    subgraph "C API Type System"
        PyTypeObject["PyTypeObject"]
        PyTypeObjectPtr["PyTypeObjectPtr"]
        Slots["Function Slots (tp_*)"]
    end
    
    subgraph "Compatibility Layer"
        update_slots["update_all_slots()"]
        convert_method_defs["convert_method_defs()"]
        add_operators["add_operators()"]
    end
    
    W_TypeObject -->|"Associated with"| Typedef
    W_TypeObject -->|"Defines"| Layout
    
    W_TypeObject -->|"Creates/Maps to"| PyTypeObject
    PyTypeObject -->|"Pointer"| PyTypeObjectPtr
    PyTypeObject -->|"Contains"| Slots
    
    update_slots -->|"Fills"| Slots
    convert_method_defs -->|"Populates"| PyTypeObject
    add_operators -->|"Adds"| Slots
```

Sources: [pypy/module/cpyext/typeobject.py:309-340](), [pypy/module/cpyext/typeobject.py:568-607]().

### Type Slots

CPython uses function pointers called "slots" in PyTypeObject to implement type behavior. PyPy implements these slots with wrapper functions:

```python
class wrap_unaryfunc(W_PyCWrapperObject):
    def call(self, space, w_self, __args__):
        self.check_args(__args__, 0)
        func = self.get_func_to_call()
        func_unary = rffi.cast(unaryfunc, func)
        return generic_cpy_call(space, func_unary, w_self)
```

PyPy provides wrappers for different kinds of slots:
- `wrap_unaryfunc`: For unary functions like `__str__`
- `wrap_binaryfunc`: For binary functions like `__add__`
- `wrap_ternaryfunc`: For ternary functions like `__pow__`
- `wrap_inquiry`: For inquiry functions like `__nonzero__`
- And many more...

Sources: [pypy/module/cpyext/slotdefs.py:59-487]().

### Type Customization

C extensions can customize types by setting type slots. PyPy maps these customizations to its own type system:

```python
def update_all_slots(space, w_type, pto):
    # fill slots in pto
    for method_name, slot_name, slot_names, slot_apifunc in slotdefs_for_tp_slots:
        slot_func_helper = None
        w_descr = w_type.dict_w.get(method_name, None)
        if w_descr:
            # use the slot_apifunc (userslots) to lookup at runtime
            pass
        elif len(slot_names) == 1:
            # 'inherit' from tp_base
            slot_func_helper = getattr(pto.c_tp_base, slot_names[0])
        else:
            struct = getattr(pto.c_tp_base, slot_names[0])
            if struct:
                slot_func_helper = getattr(struct, slot_names[1])

        if not slot_func_helper:
            if not slot_apifunc:
                warn_missing_slot(space, method_name, slot_name, w_type)
                continue
            slot_func_helper = slot_apifunc.get_llhelper(space)
        fill_slot(space, pto, w_type, slot_names, slot_func_helper)
```

Sources: [pypy/module/cpyext/typeobject.py:309-340]().

## Method and Function Compatibility

### Method Object Representation

PyPy provides `W_PyCFunctionObject` and related classes to represent C functions in a way compatible with CPython:

```python
class W_PyCFunctionObject(W_Root):
    _immutable_fields_ = ["flags"]

    def __init__(self, space, ml, w_self, w_module=None):
        self.ml = ml
        self.name = rffi.charp2str(rffi.cast(rffi.CCHARP, self.ml.c_ml_name))
        self.flags = rffi.cast(lltype.Signed, self.ml.c_ml_flags)
        self.w_self = w_self
        self.w_module = w_module
```

Different method types are represented by specific classes:
- `W_PyCFunctionObject`: Regular C functions
- `W_PyCMethodObject`: Methods bound to a type
- `W_PyCClassMethodObject`: Class methods
- `W_PyCWrapperObject`: Wrapper for slot functions

Sources: [pypy/module/cpyext/methodobject.py:60-70](), [pypy/module/cpyext/methodobject.py:156-190]().

### Method Calling Conventions

CPython has specific calling conventions for functions. PyPy implements these conventions:

```python
def call(self, space, w_self, __args__):
    flags = self.flags & ~(METH_CLASS | METH_STATIC | METH_COEXIST)
    length = len(__args__.arguments_w)
    if not flags & METH_KEYWORDS and __args__.keywords:
        raise oefmt(space.w_TypeError,
                    "%s() takes no keyword arguments", self.name)
    if flags & METH_KEYWORDS:
        return self.call_keywords(space, w_self, __args__)
    elif flags & METH_NOARGS:
        if length == 0:
            return self.call_noargs(space, w_self, __args__)
        raise oefmt(space.w_TypeError,
                    "%s() takes no arguments", self.name)
    elif flags & METH_O:
        if length != 1:
            raise oefmt(space.w_TypeError,
                        "%s() takes exactly one argument (%d given)",
                        self.name, length)
        return self.call_o(space, w_self, __args__)
    elif flags & METH_VARARGS:
        return self.call_varargs(space, w_self, __args__)
    else:
        return self.call_oldargs(space, w_self, __args__)
```

Sources: [pypy/module/cpyext/methodobject.py:70-95]().

## Version Compatibility

PyPy maintains version information that matches CPython to ensure compatibility:

```python
CPYTHON_VERSION            = (2, 7, 18, "final", 0)
CPYTHON_API_VERSION        = 1013
```

This allows C extensions that check the Python version to find the expected version.

Sources: [pypy/module/sys/version.py:8-10](), [pypy/module/cpyext/include/patchlevel.h:21-26]().

## Testing and Verification

PyPy has a comprehensive test suite to verify its CPython compatibility:

```python
class AppTestCpythonExtensionBase(LeakCheckingTest):
    # Test base class for testing C API extensions
    # ...
```

These tests ensure that C extensions work correctly with PyPy.

Sources: [pypy/module/cpyext/test/test_cpyext.py:230-383]().

## Limitations and Differences

While PyPy strives for compatibility with CPython, there are some limitations and differences:

### Known Limitations

- Some C API functions may behave slightly differently
- Extensions that rely on CPython implementation details may not work
- Some extensions may require minor modifications
- Performance characteristics may differ from CPython

### Memory Management Differences

PyPy uses a garbage collector instead of reference counting, which can lead to differences in object lifetime behavior. CPyExt provides a compatibility layer to bridge this gap.

### Debugging and Error Handling

Error handling in PyPy's CPyExt may differ from CPython:

```python
@slot_function([PyObject], lltype.Void)
def wrapper_dealloc(space, py_obj):
    from pypy.module.cpyext.object import _dealloc
    py_descr = cts.cast('PyDescrObject*', py_obj)
    if py_descr:
        decref(space, py_descr.c_d_type)
        decref(space, py_descr.c_d_name)
        py_wrapperdescr = cts.cast('PyWrapperDescrObject*', py_obj)
        if py_wrapperdescr.c_d_base:
            lltype.free(py_wrapperdescr.c_d_base, flavor="raw", track_allocation=False)
            py_wrapperdescr.c_d_base = rffi.cast(cts.gettype('struct wrapperbase*'), 0)
    _dealloc(space, py_obj)
```

Sources: [pypy/module/cpyext/typeobject.py:259-270]().

## Best Practices for C Extension Compatibility

To maximize compatibility between CPython and PyPy for C extensions:

1. Use the Python C API as documented and avoid implementation-specific details
2. Don't assume CPython's reference counting behavior
3. Use the buffer protocol properly for memory sharing
4. Test your extension with both CPython and PyPy

## Conclusion

PyPy's CPython compatibility layer (CPyExt) provides a high level of compatibility with CPython's C API, allowing most C extensions to work with PyPy with minimal or no modifications. The compatibility layer handles object conversion, type system mapping, and reference counting in a way that bridges the gap between PyPy's architecture and CPython's API expectations.

---

# Page: C API Compatibility Layer (CPyExt)

# C API Compatibility Layer (CPyExt)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/module/cpyext/__init__.py](pypy/module/cpyext/__init__.py)
- [pypy/module/cpyext/api.py](pypy/module/cpyext/api.py)
- [pypy/module/cpyext/buffer.py](pypy/module/cpyext/buffer.py)
- [pypy/module/cpyext/classobject.py](pypy/module/cpyext/classobject.py)
- [pypy/module/cpyext/include/Python.h](pypy/module/cpyext/include/Python.h)
- [pypy/module/cpyext/include/memoryobject.h](pypy/module/cpyext/include/memoryobject.h)
- [pypy/module/cpyext/include/object.h](pypy/module/cpyext/include/object.h)
- [pypy/module/cpyext/include/tupleobject.h](pypy/module/cpyext/include/tupleobject.h)
- [pypy/module/cpyext/memoryobject.py](pypy/module/cpyext/memoryobject.py)
- [pypy/module/cpyext/methodobject.py](pypy/module/cpyext/methodobject.py)
- [pypy/module/cpyext/modsupport.py](pypy/module/cpyext/modsupport.py)
- [pypy/module/cpyext/object.py](pypy/module/cpyext/object.py)
- [pypy/module/cpyext/pyerrors.py](pypy/module/cpyext/pyerrors.py)
- [pypy/module/cpyext/pyobject.py](pypy/module/cpyext/pyobject.py)
- [pypy/module/cpyext/slotdefs.py](pypy/module/cpyext/slotdefs.py)
- [pypy/module/cpyext/src/intobject.c](pypy/module/cpyext/src/intobject.c)
- [pypy/module/cpyext/src/object.c](pypy/module/cpyext/src/object.c)
- [pypy/module/cpyext/src/tupleobject.c](pypy/module/cpyext/src/tupleobject.c)
- [pypy/module/cpyext/state.py](pypy/module/cpyext/state.py)
- [pypy/module/cpyext/test/_sre.c](pypy/module/cpyext/test/_sre.c)
- [pypy/module/cpyext/test/buffer_test.c](pypy/module/cpyext/test/buffer_test.c)
- [pypy/module/cpyext/test/comparisons.c](pypy/module/cpyext/test/comparisons.c)
- [pypy/module/cpyext/test/date.c](pypy/module/cpyext/test/date.c)
- [pypy/module/cpyext/test/foo.c](pypy/module/cpyext/test/foo.c)
- [pypy/module/cpyext/test/foo3.c](pypy/module/cpyext/test/foo3.c)
- [pypy/module/cpyext/test/specmethdocstring.c](pypy/module/cpyext/test/specmethdocstring.c)
- [pypy/module/cpyext/test/test_api.py](pypy/module/cpyext/test/test_api.py)
- [pypy/module/cpyext/test/test_borrow.py](pypy/module/cpyext/test/test_borrow.py)
- [pypy/module/cpyext/test/test_classobject.py](pypy/module/cpyext/test/test_classobject.py)
- [pypy/module/cpyext/test/test_cpyext.py](pypy/module/cpyext/test/test_cpyext.py)
- [pypy/module/cpyext/test/test_import_module.c](pypy/module/cpyext/test/test_import_module.c)
- [pypy/module/cpyext/test/test_memoryobject.py](pypy/module/cpyext/test/test_memoryobject.py)
- [pypy/module/cpyext/test/test_methodobject.py](pypy/module/cpyext/test/test_methodobject.py)
- [pypy/module/cpyext/test/test_object.py](pypy/module/cpyext/test/test_object.py)
- [pypy/module/cpyext/test/test_pyerrors.py](pypy/module/cpyext/test/test_pyerrors.py)
- [pypy/module/cpyext/test/test_tupleobject.py](pypy/module/cpyext/test/test_tupleobject.py)
- [pypy/module/cpyext/test/test_typeobject.py](pypy/module/cpyext/test/test_typeobject.py)
- [pypy/module/cpyext/tupleobject.py](pypy/module/cpyext/tupleobject.py)
- [pypy/module/cpyext/typeobject.py](pypy/module/cpyext/typeobject.py)

</details>



## Purpose and Scope

The CPyExt module provides CPython C API compatibility for PyPy, enabling the use of C extension modules originally written for CPython. This layer bridges PyPy's object model and RPython implementation with the CPython C API expectations, including reference counting emulation, type system mapping, and API function implementations.

For information about the RPython foreign function interface that underlies some of cpyext, see [Foreign Function Interface (RFFI)](#7.1). For garbage collection details, see [Memory Management and Garbage Collection](#4).

## Architecture Overview

```mermaid
graph TB
    subgraph "C Extension Module"
        CEXT["C Extension Code"]
        PYFUNC["PyXxx() API Calls"]
    end
    
    subgraph "CPyExt Layer"
        APIFUNC["@cpython_api Functions<br/>api.py"]
        PYOBJ["PyObject Bridge<br/>pyobject.py"]
        TYPEOBJ["Type System<br/>typeobject.py"]
        SLOTS["Slot Wrappers<br/>slotdefs.py"]
        STATE["State Management<br/>state.py"]
    end
    
    subgraph "PyPy Interpreter"
        WROOT["W_Root Objects"]
        WTYPE["W_TypeObject"]
        SPACE["ObjSpace"]
    end
    
    subgraph "Memory Management"
        RAWREF["rawrefcount"]
        GC["PyPy GC"]
    end
    
    CEXT --> PYFUNC
    PYFUNC --> APIFUNC
    APIFUNC --> PYOBJ
    APIFUNC --> TYPEOBJ
    TYPEOBJ --> SLOTS
    
    PYOBJ --> WROOT
    PYOBJ --> RAWREF
    TYPEOBJ --> WTYPE
    SLOTS --> SPACE
    
    RAWREF --> GC
    STATE -.-> APIFUNC
    
    APIFUNC -.error handling.-> STATE
```

**Sources:** [pypy/module/cpyext/api.py:1-1000](), [pypy/module/cpyext/pyobject.py:1-400](), [pypy/module/cpyext/typeobject.py:1-200]()

## Core Components

### PyObject Bridge and Reference Management

The bridge between PyPy's garbage-collected `W_Root` objects and CPython's reference-counted `PyObject*` pointers is managed through the `rawrefcount` module and helper functions in `pyobject.py`.

**PyObject Lifecycle:**

```mermaid
graph LR
    subgraph "PyPy Side"
        WOBJ["W_Root Object"]
    end
    
    subgraph "CPyExt Bridge"
        CREATE["create_ref()"]
        ASPYOBJ["as_pyobj()"]
        FROMREF["from_ref()"]
        TRACK["track_reference()"]
        MAKEREF["make_ref()"]
    end
    
    subgraph "C Side"
        PYOBJ["PyObject*<br/>c_ob_refcnt<br/>c_ob_type<br/>c_ob_pypy_link"]
    end
    
    subgraph "Reference Tracking"
        RAWREF["rawrefcount<br/>REFCNT_FROM_PYPY"]
    end
    
    WOBJ -->|"need PyObject*"| ASPYOBJ
    ASPYOBJ -->|"exists"| PYOBJ
    ASPYOBJ -->|"new"| CREATE
    CREATE --> TRACK
    TRACK --> PYOBJ
    TRACK --> RAWREF
    
    PYOBJ -->|"need W_Root"| FROMREF
    FROMREF -->|"exists"| WOBJ
    FROMREF -->|"realize"| WOBJ
    
    MAKEREF -->|"incref"| PYOBJ
```

**Key Functions:**
- `as_pyobj(space, w_obj)` - Returns PyObject* for a W_Root, creating if needed (no refcount increase)
- `make_ref(space, w_obj)` - Returns PyObject* with incremented refcount
- `from_ref(space, ref)` - Returns W_Root from PyObject*, realizing if needed
- `create_ref(space, w_obj)` - Allocates new PyObject* structure
- `track_reference(space, py_obj, w_obj)` - Links PyObject* to W_Root via rawrefcount

**Sources:** [pypy/module/cpyext/pyobject.py:212-370](), [pypy/module/cpyext/api.py:1-100]()

### Type Descriptor System

PyPy objects need different PyObject struct layouts. The `BaseCpyTypedescr` class and `make_typedescr()` function handle this:

```mermaid
graph TB
    subgraph "Type Descriptors"
        BASETD["BaseCpyTypedescr"]
        CUSTOMTD["Custom TypeDescriptors"]
    end
    
    subgraph "W_Root Classes"
        WOBJ["W_ObjectObject"]
        WBASE["W_BaseCPyObject"]
        WTYPE["W_TypeObject"]
        WLIST["W_ListObject"]
        WTUPLE["W_TupleObject"]
    end
    
    subgraph "PyObject Structs"
        PYOBJ["PyObject"]
        PYTYPE["PyTypeObject"]
        PYHEAP["PyHeapTypeObject"]
        PYTUPLE["PyTupleObject"]
    end
    
    subgraph "Operations"
        ALLOC["allocate()"]
        ATTACH["attach()"]
        REALIZE["realize()"]
        DEALLOC["dealloc()"]
    end
    
    BASETD --> CUSTOMTD
    CUSTOMTD -.defines.-> ALLOC
    CUSTOMTD -.defines.-> ATTACH
    CUSTOMTD -.defines.-> REALIZE
    CUSTOMTD -.defines.-> DEALLOC
    
    WOBJ --> PYOBJ
    WBASE --> PYOBJ
    WTYPE --> PYHEAP
    WTUPLE --> PYTUPLE
    
    ALLOC -.creates.-> PYOBJ
    ATTACH -.fills.-> PYOBJ
    REALIZE -.creates.-> WOBJ
```

**Sources:** [pypy/module/cpyext/pyobject.py:72-204](), [pypy/module/cpyext/typeobject.py:612-620]()

### API Function Layer

The `@cpython_api` decorator wraps RPython functions to make them callable from C extensions. It handles:
- Type conversions between W_Root and PyObject*
- Error handling and exception propagation
- GIL management
- Reference count management

**API Function Wrapper Generation:**

```mermaid
graph TB
    subgraph "Function Definition"
        RPYFUNC["RPython Function<br/>@cpython_api decorator"]
        ARGS["argtypes, restype, error"]
    end
    
    subgraph "Wrapper Generation"
        APIFUNC["ApiFunction"]
        UNWRAP["get_unwrapper()"]
        WRAP["_make_wrapper()"]
        WRAPGEN["WrapperGen"]
    end
    
    subgraph "Runtime Execution"
        CCALL["C Code Calls Function"]
        WRAPPER["wrapper()"]
        WRAPPER2["wrapper_second_level()"]
        GILCHECK["GIL Acquire/Release"]
        EXCHANDLE["Exception Handling"]
        TYPECONV["Type Conversion"]
        CALL["Call RPython Function"]
    end
    
    RPYFUNC --> APIFUNC
    ARGS --> APIFUNC
    APIFUNC --> UNWRAP
    APIFUNC --> WRAP
    WRAP --> WRAPGEN
    
    CCALL --> WRAPPER
    WRAPPER --> WRAPPER2
    WRAPPER2 --> GILCHECK
    WRAPPER2 --> TYPECONV
    TYPECONV --> CALL
    CALL --> EXCHANDLE
```

**Key Classes:**
- `ApiFunction` - Represents a C API function with signature and wrapper
- `WrapperGen` - Generates wrapper functions for specific signatures
- `BaseApiFunction` - Base class for function descriptors

**Sources:** [pypy/module/cpyext/api.py:252-476](), [pypy/module/cpyext/api.py:877-932]()

### Type Object System

PyPy's `W_TypeObject` is mapped to CPython's `PyTypeObject` structure. The cpyext layer maintains consistency between these representations.

**Type Object Mapping:**

```mermaid
graph TB
    subgraph "PyPy Type System"
        WTYPE["W_TypeObject<br/>dict_w<br/>mro_w<br/>layout"]
        TYPEDEF["TypeDef<br/>name, bases<br/>methods"]
    end
    
    subgraph "CPyExt Type System"
        PTO["PyTypeObject<br/>tp_name, tp_base<br/>tp_dict, tp_mro<br/>tp_methods, tp_getset"]
        PTOHEAP["PyHeapTypeObject<br/>ht_name, ht_slots"]
    end
    
    subgraph "Slot Functions"
        TPNEW["tp_new"]
        TPINIT["tp_init"]
        TPDEALLOC["tp_dealloc"]
        TPGETATTR["tp_getattro"]
        TPSLOTS["tp_as_number<br/>tp_as_sequence<br/>tp_as_mapping"]
    end
    
    subgraph "Descriptors"
        WMEMBER["W_MemberDescr"]
        WGETSET["W_GetSetPropertyEx"]
        WMETHOD["W_PyCMethodObject"]
        WWRAPPER["W_PyCWrapperObject"]
    end
    
    WTYPE -.mapped to.-> PTO
    WTYPE -.heaptype.-> PTOHEAP
    TYPEDEF -.defines.-> WTYPE
    
    PTO --> TPNEW
    PTO --> TPINIT
    PTO --> TPDEALLOC
    PTO --> TPGETATTR
    PTO --> TPSLOTS
    
    PTO --> WMEMBER
    PTO --> WGETSET
    PTO --> WMETHOD
    PTO --> WWRAPPER
```

**Type Creation Functions:**
- `W_PyCTypeObject.__init__()` - Creates PyPy type from PyTypeObject
- `update_all_slots()` / `update_all_slots_builtin()` - Fills tp_* slot functions
- `fill_slot()` - Sets individual slot function pointers
- `add_operators()` - Creates wrapper descriptors from slots

**Sources:** [pypy/module/cpyext/typeobject.py:568-607](), [pypy/module/cpyext/typeobject.py:309-341](), [pypy/module/cpyext/typeobject.py:382-421]()

### Slot Functions and Wrappers

CPython uses slot functions in type objects for operations. PyPy creates wrappers that call Python-level methods:

**Slot Wrapper Hierarchy:**

```mermaid
graph TB
    subgraph "Wrapper Classes in slotdefs.py"
        WBASE["W_PyCWrapperObject"]
        WINIT["wrap_init"]
        WUNARY["wrap_unaryfunc"]
        WBINARY["wrap_binaryfunc"]
        WTERNARY["wrap_ternaryfunc"]
        WLEN["wrap_lenfunc"]
        WGETATTR["wrap_getattro"]
        WSETATTR["wrap_setattr"]
        WHASH["wrap_hashfunc"]
        WRICH["wrap_richcmp<br/>Py_EQ, Py_LT, etc"]
        WNEXT["wrap_next"]
    end
    
    subgraph "Slot Types"
        UNARY["unaryfunc<br/>__neg__, __pos__<br/>__abs__, __invert__"]
        BINARY["binaryfunc<br/>__add__, __sub__<br/>__mul__, __div__"]
        TERNARY["ternaryfunc<br/>__pow__, __call__"]
        SEQ["ssizeargfunc<br/>sq_item"]
        MAP["objobjargproc<br/>mp_subscript"]
    end
    
    WBASE --> WINIT
    WBASE --> WUNARY
    WBASE --> WBINARY
    WBASE --> WTERNARY
    WBASE --> WLEN
    WBASE --> WGETATTR
    WBASE --> WSETATTR
    WBASE --> WHASH
    WBASE --> WRICH
    WBASE --> WNEXT
    
    WUNARY -.implements.-> UNARY
    WBINARY -.implements.-> BINARY
    WTERNARY -.implements.-> TERNARY
```

**Slot Function Generation:**

The `get_slot_tp_function()` function and `SLOT_FACTORIES` dictionary generate slot functions for built-in types:

**Sources:** [pypy/module/cpyext/slotdefs.py:498-573](), [pypy/module/cpyext/slotdefs.py:59-255]()

## Key Data Structures

### PyObject Layout

The base `PyObject` structure matches CPython's layout:

| Field | Type | Purpose |
|-------|------|---------|
| `c_ob_refcnt` | `Py_ssize_t` | Reference count (emulated) |
| `c_ob_pypy_link` | `Py_ssize_t` | Link for rawrefcount tracking |
| `c_ob_type` | `PyTypeObjectPtr` | Pointer to type object |

For variable-sized objects, `PyVarObject` adds:

| Field | Type | Purpose |
|-------|------|---------|
| `c_ob_size` | `Py_ssize_t` | Number of items |

**Sources:** [pypy/module/cpyext/api.py:752-769](), [pypy/module/cpyext/include/object.h:1-100]()

### PyTypeObject Structure

Key fields in `PyTypeObject`:

| Field | Purpose |
|-------|---------|
| `c_tp_name` | Type name string |
| `c_tp_basicsize`, `c_tp_itemsize` | Object size |
| `c_tp_dealloc` | Destructor function |
| `c_tp_flags` | Type flags (HEAPTYPE, READY, etc) |
| `c_tp_base`, `c_tp_bases` | Base type(s) |
| `c_tp_dict` | Type dictionary |
| `c_tp_mro` | Method resolution order |
| `c_tp_methods` | Method definitions |
| `c_tp_members` | Member definitions |
| `c_tp_getset` | GetSet definitions |
| `c_tp_new`, `c_tp_init`, `c_tp_alloc` | Creation functions |
| `c_tp_as_number`, `c_tp_as_sequence`, `c_tp_as_mapping` | Slot function groups |

**Sources:** [pypy/module/cpyext/include/object.h:200-400]()

### State Class

The `State` class manages cpyext module state:

| Field | Purpose |
|-------|---------|
| `space` | ObjSpace reference |
| `C` | CNamespace for C-level functions |
| `api_lib` | Handle to API library |
| `package_context` | Current package being imported |
| `new_method_def` | __new__ method definition |

Exception state is tracked per execution context in `ExecutionContext.cpyext_operror`.

**Sources:** [pypy/module/cpyext/state.py:17-90]()

## API Function Implementation

### Function Registration

API functions are registered using decorators and stored in `FUNCTIONS_BY_HEADER`:

```python
@cpython_api([PyObject, PyObject], PyObject)
def PyObject_GetAttr(space, w_obj, w_name):
    w_res = space.getattr(w_obj, w_name)
    return hack_for_result_often_existing_obj(space, w_res)
```

Parameters:
- `argtypes` - List of C argument types (PyObject, Py_ssize_t, etc.)
- `restype` - C return type
- `error` - Error return value (or CANNOT_FAIL)
- `header` - Header file to export in
- `gil` - GIL handling ("acquire", "release", "around", None)
- `result_borrowed` - Whether result is borrowed reference
- `result_is_ll` - Whether result is low-level (already a PyObject*)

**Sources:** [pypy/module/cpyext/api.py:443-476](), [pypy/module/cpyext/object.py:74-90]()

### Error Handling

Exceptions are handled through the `State` class:

```mermaid
graph LR
    RPYFUNC["RPython Function<br/>raises OperationError"]
    WRAPPER["Wrapper Catches<br/>Exception"]
    STATE["State.set_exception()"]
    RETVAL["Return error value"]
    
    CCODE["C Extension Code"]
    CHECK["PyErr_Occurred()"]
    FETCH["PyErr_Fetch()"]
    
    RPYFUNC -->|"exception"| WRAPPER
    WRAPPER --> STATE
    WRAPPER --> RETVAL
    RETVAL --> CCODE
    CCODE --> CHECK
    CHECK --> FETCH
    FETCH --> STATE
```

Key functions:
- `State.set_exception(operror)` - Stores exception
- `State.get_exception()` - Retrieves exception  
- `State.clear_exception()` - Clears exception
- `State.check_and_raise_exception()` - Re-raises stored exception

**Sources:** [pypy/module/cpyext/state.py:91-128](), [pypy/module/cpyext/pyerrors.py:14-76]()

### GIL Management

The wrapper handles GIL acquisition/release based on the `gil` parameter:

| gil value | Behavior |
|-----------|----------|
| None | Verify GIL is held |
| "acquire" | Acquire GIL (must not be held) |
| "release" | Release GIL after function |
| "around" | Release during, reacquire after |
| "pygilstate_ensure" | Conditional acquire (for PyGILState_Ensure) |
| "pygilstate_release" | Conditional release (for PyGILState_Release) |

**Sources:** [pypy/module/cpyext/api.py:214-247](), [pypy/module/cpyext/api.py:951-972]()

## Type and Object Creation

### Creating Type Objects

When a C extension defines a type:

1. C extension fills `PyTypeObject` structure
2. Calls `PyType_Ready()` to initialize
3. PyPy creates corresponding `W_PyCTypeObject`
4. Slots are filled via `update_all_slots()`
5. Method/member descriptors are created

**Type Ready Process:**

```mermaid
graph TB
    START["C Extension defines<br/>PyTypeObject"]
    READY["PyType_Ready()"]
    
    CHECK["Check tp_flags<br/>READY/READYING"]
    INHERIT["inherit_special()<br/>Copy from base"]
    FILLSLOTS["update_all_slots()<br/>Fill slot functions"]
    CONVERT["convert_method_defs()<br/>convert_getset_defs()<br/>convert_member_defs()"]
    CREATEW["Create W_PyCTypeObject"]
    SETREADY["Set READY flag"]
    
    START --> READY
    READY --> CHECK
    CHECK --> INHERIT
    INHERIT --> FILLSLOTS
    FILLSLOTS --> CONVERT
    CONVERT --> CREATEW
    CREATEW --> SETREADY
```

**Sources:** [pypy/module/cpyext/typeobject.py:568-607](), [pypy/module/cpyext/typeobject.py:473-505]()

### Creating Object Instances

Object allocation follows this path:

1. C extension calls `tp_new` (or `PyType_GenericNew`)
2. `BaseCpyTypedescr.allocate()` allocates PyObject memory
3. Initialize `ob_refcnt`, `ob_type`, `ob_size`
4. `attach()` callback fills type-specific fields
5. `track_reference()` links to W_Root
6. Return PyObject*

For existing PyPy objects, `as_pyobj()` creates PyObject* on demand.

**Sources:** [pypy/module/cpyext/pyobject.py:81-111](), [pypy/module/cpyext/pyobject.py:212-234]()

## Method and Descriptor Objects

### PyCFunction Objects

C functions are wrapped in `W_PyCFunctionObject`:

```mermaid
graph TB
    subgraph "PyMethodDef Definition"
        METHDEF["PyMethodDef<br/>ml_name<br/>ml_meth<br/>ml_flags<br/>ml_doc"]
    end
    
    subgraph "Wrapper Objects"
        PYCFUNC["W_PyCFunctionObject<br/>ml, w_self, w_module"]
        PYMETH["W_PyCMethodObject<br/>+ w_objclass"]
        PYCLASS["W_PyCClassMethodObject<br/>+ w_objclass"]
    end
    
    subgraph "Calling Conventions"
        NOARGS["METH_NOARGS"]
        O["METH_O"]
        VARARGS["METH_VARARGS"]
        KEYWORDS["METH_KEYWORDS"]
        OLD["METH_OLDARGS"]
    end
    
    METHDEF --> PYCFUNC
    PYCFUNC --> PYMETH
    PYCFUNC --> PYCLASS
    
    PYCFUNC --> NOARGS
    PYCFUNC --> O
    PYCFUNC --> VARARGS
    PYCFUNC --> KEYWORDS
    PYCFUNC --> OLD
```

The `call()` method dispatches based on `ml_flags`:
- `METH_NOARGS` - No arguments
- `METH_O` - Single object argument  
- `METH_VARARGS` - Tuple of arguments
- `METH_KEYWORDS` - Tuple + dict of keywords
- `METH_OLDARGS` - Old style (deprecated)

**Sources:** [pypy/module/cpyext/methodobject.py:60-136](), [pypy/module/cpyext/methodobject.py:156-229]()

### Member Descriptors

`PyMemberDef` structures are wrapped in `W_MemberDescr`:

```mermaid
graph LR
    subgraph "C Definition"
        MEMDEF["PyMemberDef<br/>name, type<br/>offset, flags, doc"]
    end
    
    subgraph "PyPy Wrapper"
        WMEM["W_MemberDescr<br/>member, w_type, name"]
    end
    
    subgraph "Access Operations"
        GET["__get__<br/>PyMember_GetOne()"]
        SET["__set__<br/>PyMember_SetOne()"]
        DEL["__delete__<br/>PyMember_SetOne(None)"]
    end
    
    MEMDEF --> WMEM
    WMEM --> GET
    WMEM --> SET
    WMEM --> DEL
```

Member types include: T_SHORT, T_INT, T_LONG, T_FLOAT, T_DOUBLE, T_STRING, T_OBJECT, T_CHAR, T_BYTE, T_UBYTE, T_USHORT, T_UINT, T_ULONG, T_BOOL, T_LONGLONG, T_ULONGLONG, T_PYSSIZET, T_OBJECT_EX.

**Sources:** [pypy/module/cpyext/typeobject.py:97-127](), [pypy/module/cpyext/structmember.py]()

### GetSet Descriptors

`PyGetSetDef` structures are wrapped in `W_GetSetPropertyEx`:

```mermaid
graph LR
    subgraph "C Definition"
        GETSETDEF["PyGetSetDef<br/>name, get, set<br/>doc, closure"]
    end
    
    subgraph "PyPy Wrapper"
        WGETSET["W_GetSetPropertyEx<br/>getset, w_type, name"]
    end
    
    subgraph "Operations"
        GETTER["getter(self, closure)"]
        SETTER["setter(self, value, closure)"]
        DELETER["setter(self, NULL, closure)"]
    end
    
    GETSETDEF --> WGETSET
    WGETSET --> GETTER
    WGETSET --> SETTER
    WGETSET --> DELETER
```

The `GettersAndSetters` class provides implementations that call the C get/set functions via `generic_cpy_call()`.

**Sources:** [pypy/module/cpyext/typeobject.py:52-94](), [pypy/module/cpyext/typeobject.py:510-567]()

## Buffer Protocol

CPyExt implements both old-style (bf_getreadbuffer) and new-style (bf_getbuffer) buffer protocols:

**Buffer Protocol Flow:**

```mermaid
graph TB
    subgraph "C Extension"
        GETBUF["PyObject_GetBuffer()"]
        RELBUF["PyBuffer_Release()"]
    end
    
    subgraph "CPyExt"
        BFGETBUF["bf_getbuffer slot"]
        FILLINFO["PyBuffer_FillInfo()"]
        PYBUF["Py_buffer struct<br/>buf, len, itemsize<br/>format, ndim<br/>shape, strides"]
        CPYBUF["CPyBuffer"]
    end
    
    subgraph "PyPy"
        WOBJ["W_MemoryView"]
        BUFVIEW["BufferView"]
    end
    
    GETBUF --> BFGETBUF
    BFGETBUF --> FILLINFO
    FILLINFO --> PYBUF
    PYBUF --> CPYBUF
    CPYBUF --> BUFVIEW
    BUFVIEW --> WOBJ
    
    RELBUF --> CPYBUF
```

Key functions:
- `PyBuffer_FillInfo()` - Fills Py_buffer from simple buffer
- `PyMemoryView_FromBuffer()` - Creates memoryview from Py_buffer
- `fill_Py_buffer()` - Fills Py_buffer from BufferView

**Sources:** [pypy/module/cpyext/memoryobject.py:101-130](), [pypy/module/cpyext/buffer.py:1-200]()

## Testing Infrastructure

### Test Framework

Tests use `AppTestCpythonExtensionBase` which provides:
- `import_module()` - Compiles and imports C module
- `import_extension()` - Builds extension from function list
- `compile_module()` - Compiles without importing

**Example Test Structure:**

```mermaid
graph TB
    subgraph "Test Class"
        APPTEST["AppTestCpythonExtensionBase"]
        SETUP["setup_method()"]
        TEARDOWN["teardown_method()"]
        TEST["test_xxx()"]
    end
    
    subgraph "Build System"
        COMPILER["SpaceCompiler"]
        BUILD["Compile C code"]
        LINK["Link with api_lib"]
        LOAD["Load extension"]
    end
    
    subgraph "Cleanup"
        UNIMPORT["unimport_module()"]
        GC["debug_collect()"]
        LEAK["LeakChecker"]
    end
    
    APPTEST --> SETUP
    SETUP --> COMPILER
    TEST --> BUILD
    BUILD --> LINK
    LINK --> LOAD
    TEST --> TEARDOWN
    TEARDOWN --> UNIMPORT
    TEARDOWN --> GC
    TEARDOWN --> LEAK
```

**Sources:** [pypy/module/cpyext/test/test_cpyext.py:230-382](), [pypy/module/cpyext/test/test_api.py:1-100]()

### Leak Detection

`LeakCheckingTest` base class tracks allocations:
- `freeze_refcnts()` - Marks baseline before test
- `cleanup()` - Checks for leaked PyObjects
- Uses `leakfinder` to detect malloc/free mismatches
- Filters allowed leaks (interned strings, built-in functions)

**Sources:** [pypy/module/cpyext/test/test_cpyext.py:122-184]()

## Implementation Notes

### Reference Counting Emulation

PyPy doesn't use reference counting internally, but C extensions expect it. The solution:

1. `rawrefcount` module provides two-way links between W_Root and PyObject*
2. PyObject.c_ob_refcnt tracks "C-side" references
3. Special value `REFCNT_FROM_PYPY` indicates PyPy holds the object
4. When refcount drops to 0, tp_dealloc is called
5. tp_dealloc may resurrect the object if PyPy still holds it

**Sources:** [pypy/module/cpyext/pyobject.py:236-247]()

### Fast Paths for Common Types

Some types use direct PyObject storage for performance:
- `W_BaseCPyObject` - C-defined types store `_cpy_ref` directly
- `W_TypeObject` - Types store reference directly  
- `W_NoneObject`, `W_BoolObject` - Singletons store reference

This avoids hashtable lookups in `rawrefcount`.

**Sources:** [pypy/module/cpyext/pyobject.py:26-70]()

### Integer Caching

`PyInt_FromLong()` uses a C-level implementation to cache small integers efficiently.

**Sources:** [pypy/module/cpyext/pyobject.py:361-365]()

### Borrowed vs. Owned References

API functions specify reference ownership:
- `result_borrowed=True` - Caller doesn't own returned reference
- `result_is_ll=True` - Result is already a PyObject* (no conversion)
- Default - Caller owns reference (incremented)

**Sources:** [pypy/module/cpyext/api.py:315-368]()

---

# Page: Version and Release Management

# Version and Release Management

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
- [pypy/interpreter/interactive.py](pypy/interpreter/interactive.py)
- [pypy/module/cpyext/include/patchlevel.h](pypy/module/cpyext/include/patchlevel.h)
- [pypy/module/cpyext/test/test_version.py](pypy/module/cpyext/test/test_version.py)
- [pypy/module/sys/test/test_version.py](pypy/module/sys/test/test_version.py)
- [pypy/module/sys/version.py](pypy/module/sys/version.py)
- [pypy/tool/clean_old_branches.py](pypy/tool/clean_old_branches.py)
- [pypy/tool/test/test_license.py](pypy/tool/test/test_license.py)
- [rpython/doc/conf.py](rpython/doc/conf.py)
- [rpython/doc/requirements.txt](rpython/doc/requirements.txt)
- [rpython/rlib/compilerinfo.py](rpython/rlib/compilerinfo.py)
- [rpython/rlib/test/test_compilerinfo.py](rpython/rlib/test/test_compilerinfo.py)
- [rpython/translator/c/src/commondefs.h](rpython/translator/c/src/commondefs.h)

</details>



This page documents how PyPy manages version information, releases, and compatibility declarations. PyPy maintains two distinct versioning systems: the CPython compatibility version (which Python version PyPy implements) and PyPy's own implementation version. This dual versioning, combined with a structured release process and changelog system, ensures clear communication of PyPy's capabilities and evolution.

## Version Types and Representation

PyPy manages two primary versions defined in `pypy/module/sys/version.py`:

1. **`CPYTHON_VERSION`**: CPython compatibility version (e.g., `(2, 7, 18, "final", 0)`)
2. **`PYPY_VERSION`**: PyPy implementation version (e.g., `(7, 3, 21, "alpha", 0)`)

Each version is a 5-tuple: `(major, minor, micro, releaselevel, serial)` where `releaselevel` is one of `"alpha"`, `"beta"`, `"candidate"`, or `"final"`.

### Version Tuple Structure

```mermaid
graph LR
    subgraph "version.py Constants"
        CPYTHON["CPYTHON_VERSION<br/>(2, 7, 18, 'final', 0)"]
        PYPY["PYPY_VERSION<br/>(7, 3, 21, 'alpha', 0)"]
        API["CPYTHON_API_VERSION<br/>1013"]
    end
    
    subgraph "Functions"
        get_version_info["get_version_info()"]
        get_pypy_version_info["get_pypy_version_info()"]
        tuple2hex["tuple2hex()"]
    end
    
    subgraph "sys Module Attributes"
        sys_version_info["sys.version_info"]
        sys_pypy_version_info["sys.pypy_version_info"]
        sys_hexversion["sys.hexversion"]
    end
    
    CPYTHON --> get_version_info
    PYPY --> get_pypy_version_info
    CPYTHON --> tuple2hex
    
    get_version_info --> sys_version_info
    get_pypy_version_info --> sys_pypy_version_info
    tuple2hex --> sys_hexversion
```

The `tuple2hex()` function encodes version tuples into hexadecimal format: `(major << 24) | (minor << 16) | (micro << 8) | (level << 4) | serial`. Release levels map to hex digits: `alpha=0xA`, `beta=0xB`, `candidate=0xC`, `final=0xF`.

Sources: [pypy/module/sys/version.py:8-15](), [pypy/module/sys/version.py:59-98](), [pypy/module/sys/version.py:114-127]()

## Core Version Files

PyPy's version information must be kept synchronized across three files:

### Version Synchronization Points

```mermaid
graph TB
    subgraph "Source Files Requiring Sync"
        version_py["pypy/module/sys/version.py<br/>CPYTHON_VERSION<br/>PYPY_VERSION<br/>CPYTHON_API_VERSION"]
        patchlevel_h["pypy/module/cpyext/include/patchlevel.h<br/>PY_MAJOR_VERSION, PY_MINOR_VERSION<br/>PYPY_VERSION, PYPY_VERSION_NUM"]
        conf_py["pypy/doc/conf.py<br/>version = '7.3'<br/>release = '7.3.21'"]
        rpython_conf["rpython/doc/conf.py<br/>version = '7.3'<br/>release = '7.3.21'"]
    end
    
    version_py -.sync.-> patchlevel_h
    version_py -.sync.-> conf_py
    conf_py -.sync.-> rpython_conf
    
    subgraph "Consumers"
        sys_module["sys module attributes"]
        c_extensions["C extension compatibility"]
        sphinx_docs["Sphinx documentation"]
    end
    
    version_py --> sys_module
    patchlevel_h --> c_extensions
    conf_py --> sphinx_docs
```

Comments in each file explicitly reference the others to maintain synchronization.

Sources: [pypy/module/sys/version.py:12-15](), [pypy/module/cpyext/include/patchlevel.h:31-36](), [pypy/doc/conf.py:97-104](), [rpython/doc/conf.py:83-85]()

### 1. pypy/module/sys/version.py

Primary source of version information. Defines version constants and functions to expose them:

| Constant | Purpose | Example Value |
|----------|---------|---------------|
| `CPYTHON_VERSION` | CPython compatibility | `(2, 7, 18, "final", 0)` |
| `CPYTHON_API_VERSION` | C API version | `1013` |
| `PYPY_VERSION` | PyPy implementation | `(7, 3, 21, "alpha", 0)` |

Key functions:
- `get_version_info(space)`: Returns `sys.version_info` as CPython version tuple
- `get_pypy_version_info(space)`: Returns `sys.pypy_version_info` as PyPy version tuple
- `get_version(space)`: Returns full version string including compiler info
- `get_repo_info(space)`: Returns repository tag and version from `get_repo_version_info()`

The `_VERSION_TEMPLATE` combines CPython version, repository info, build date/time, and PyPy version to create the complete `sys.version` string.

Sources: [pypy/module/sys/version.py:8-15](), [pypy/module/sys/version.py:59-98](), [pypy/module/sys/version.py:67-84](), [pypy/module/sys/version.py:100-112]()

### 2. pypy/module/cpyext/include/patchlevel.h

Defines version macros for C extensions. Must match `version.py`:

| Macro | Purpose | Example |
|-------|---------|---------|
| `PY_MAJOR_VERSION`, `PY_MINOR_VERSION`, `PY_MICRO_VERSION` | CPython version components | `2`, `7`, `18` |
| `PY_RELEASE_LEVEL`, `PY_RELEASE_SERIAL` | Release level constants | `PY_RELEASE_LEVEL_FINAL`, `0` |
| `PY_VERSION` | CPython version string | `"2.7.18"` |
| `PYPY_VERSION` | PyPy version string | `"7.3.21-alpha0"` |
| `PYPY_VERSION_NUM` | PyPy hex version | `0x07031500` |
| `PY_VERSION_HEX` | CPython hex version | Computed from components |

Also defines `PYPY_CPYEXT_GC` flag indicating PyPy's cpyext GC model.

Sources: [pypy/module/cpyext/include/patchlevel.h:14-53]()

### 3. Documentation Configuration

Both `pypy/doc/conf.py` and `rpython/doc/conf.py` contain Sphinx configuration with version information:

```python
# The short X.Y version.
version = '7.3'
# The full version, including alpha/beta/rc tags.
release = '7.3.21'
```

These values control the version displayed in generated documentation and must match the current `PYPY_VERSION` in `version.py`.

Sources: [pypy/doc/conf.py:97-104](), [rpython/doc/conf.py:83-85]()

## Version Access Interfaces

### Python Level (sys module)

Version information exposed through `sys` module attributes:

| Attribute | Type | Source Function | Example Value |
|-----------|------|-----------------|---------------|
| `sys.version` | str | `get_version()` | `"2.7.18 (hash, date, time)\n[PyPy 7.3.21-alpha0 with GCC]"` |
| `sys.version_info` | named tuple | `get_version_info()` | `(major=2, minor=7, micro=18, releaselevel='final', serial=0)` |
| `sys.pypy_version_info` | named tuple | `get_pypy_version_info()` | `(major=7, minor=3, micro=21, releaselevel='alpha', serial=0)` |
| `sys.hexversion` | int | `get_hexversion()` | `0x020712F0` |
| `sys.api_version` | int | `get_api_version()` | `1013` |
| `sys.implementation` | SimpleNamespace | - | Contains version and platform info |

The named tuples are defined using `structseqtype` in the `app` gateway and provide named field access (`.major`, `.minor`, etc.).

Sources: [pypy/module/sys/version.py:31-98](), [pypy/module/sys/version.py:59-65](), [pypy/module/sys/version.py:94-98]()

### C API Level (patchlevel.h)

Macros for C extension compatibility:

| Category | Macros |
|----------|--------|
| **CPython Version** | `PY_MAJOR_VERSION`, `PY_MINOR_VERSION`, `PY_MICRO_VERSION`, `PY_RELEASE_LEVEL`, `PY_RELEASE_SERIAL` |
| **Version Strings** | `PY_VERSION`, `PYPY_VERSION` |
| **Hex Versions** | `PY_VERSION_HEX`, `PYPY_VERSION_NUM` |
| **Release Levels** | `PY_RELEASE_LEVEL_ALPHA`, `PY_RELEASE_LEVEL_BETA`, `PY_RELEASE_LEVEL_GAMMA`, `PY_RELEASE_LEVEL_FINAL` |

Tests in `test_version.py` verify C API macros match Python-level values.

Sources: [pypy/module/cpyext/include/patchlevel.h:14-53](), [pypy/module/cpyext/test/test_version.py:19-54]()

## Release Process

### Release Workflow

```mermaid
flowchart TD
    A["Start Release Cycle"] --> B["Update PYPY_VERSION in<br/>pypy/module/sys/version.py"]
    B --> C["Update PYPY_VERSION and<br/>PYPY_VERSION_NUM in<br/>pypy/module/cpyext/include/patchlevel.h"]
    C --> D["Update version and release in<br/>pypy/doc/conf.py"]
    D --> E["Update version and release in<br/>rpython/doc/conf.py"]
    E --> F["Create whatsnew file<br/>(whatsnew-pypyX-Y.Z.rst)"]
    F --> G["Update index-of-whatsnew.rst"]
    G --> H["Commit Version Changes"]
    H --> I["Build and Test"]
    I --> J["Create Release Notes<br/>(release-vX.Y.Z.rst)"]
    J --> K["Update index-of-release-notes.rst"]
    K --> L["Tag Release"]
    L --> M["Build Release Binaries"]
    M --> N["Publish Release"]
```

Sources: [pypy/module/sys/version.py:12-15](), [pypy/module/cpyext/include/patchlevel.h:31-36](), [pypy/doc/conf.py:97-104]()

### Release Versioning Scheme

PyPy uses the format: `major.minor.micro[-releaselevel[serial]]`

| Component | Description | Example |
|-----------|-------------|---------|
| `major.minor` | Main release line | `7.3` |
| `micro` | Micro release number | `21` |
| `releaselevel` | Optional: `alpha`, `beta`, `candidate` | `alpha` |
| `serial` | Optional: release level iteration | `0` |

**Examples:**
- `7.3.21-alpha0` - Alpha release
- `7.3.6` - Final release (releaselevel omitted)

Each release supports specific CPython versions (e.g., 2.7, 3.7, 3.8).

Sources: [pypy/doc/release-v7.3.6.rst:1-10](), [pypy/doc/release-v7.3.4.rst:1-19]()

### Release Types

PyPy produces multiple interpreter releases for different Python versions:

| Interpreter | Python Version | Example |
|-------------|----------------|---------|
| PyPy2.7 | CPython 2.7.18+ | Security updates backported |
| PyPy3.7 | CPython 3.7.12 | Stable |
| PyPy3.8 | CPython 3.8.12+ | Initially beta quality |

Release notes (e.g., `release-v7.3.6.rst`) document which interpreters are included in each release.

Sources: [pypy/doc/release-v7.3.6.rst:5-19](), [pypy/doc/release-v7.3.4.rst:9-19]()

## Whatsnew Documentation

PyPy maintains "whatsnew" files documenting changes between releases, organized by Python version.

### Whatsnew File Organization

```mermaid
graph TB
    subgraph "Index Files"
        index_whatsnew["pypy/doc/index-of-whatsnew.rst"]
    end
    
    subgraph "Python 2.7 Whatsnew"
        wn27_736["whatsnew-pypy2-7.3.6.rst"]
        wn27_734["whatsnew-pypy2-7.3.4.rst"]
        wn27_others["...older versions"]
    end
    
    subgraph "Python 3.7 Whatsnew"
        wn37_736["whatsnew-pypy3-7.3.6.rst"]
        wn37_734["whatsnew-pypy3-7.3.4.rst"]
        wn37_others["...older versions"]
    end
    
    subgraph "Python 3.6 Whatsnew"
        wn36_733["whatsnew-pypy3-7.3.3.rst"]
        wn36_732["whatsnew-pypy3-7.3.2.rst"]
        wn36_others["...older versions"]
    end
    
    index_whatsnew --> wn27_736
    index_whatsnew --> wn27_734
    index_whatsnew --> wn37_736
    index_whatsnew --> wn37_734
    index_whatsnew --> wn36_733
    index_whatsnew --> wn36_732
```

Sources: [pypy/doc/index-of-whatsnew.rst:1-85]()

### Whatsnew File Structure

Each whatsnew file contains:
- Header indicating version (e.g., "What's new in PyPy2.7 7.3.6")
- Start revision reference (e.g., `.. startrev: 9c11d242d78c`)
- Branch-based entries documenting specific changes

**Example structure from whatsnew-pypy2-7.3.6.rst:**

```
===========================
What's new in PyPy2.7 7.3.6
===========================

.. startrev: 9c11d242d78c

.. branch: faster-rbigint-big-divmod

Speed up ``divmod`` for very large numbers...

.. branch: jit-heapcache-interiorfields

Optimize dictionary operations...
```

Each `.. branch:` entry documents a merged feature branch with a description of the changes.

Sources: [pypy/doc/whatsnew-pypy2-7.3.6.rst:1-65](), [pypy/doc/whatsnew-pypy3-7.3.3.rst:1-21]()

### Maintaining Whatsnew Files

When merging changes:
1. Add a `.. branch: branchname` entry to the appropriate whatsnew file
2. Include a concise description of the change
3. Reference issue numbers or bpo bugs where applicable
4. Update `index-of-whatsnew.rst` when creating a new whatsnew file for a new release

Sources: [pypy/doc/index-of-whatsnew.rst:1-85](), [pypy/doc/whatsnew-pypy2-7.3.6.rst:1-65]()

## Release Notes

Release notes provide comprehensive documentation for each PyPy release, including platform support, changelog, and upgrade information.

### Release Notes Organization

```mermaid
graph TB
    subgraph "Index"
        index["pypy/doc/index-of-release-notes.rst"]
    end
    
    subgraph "Combined Releases (2.7 + 3.x)"
        r736["release-v7.3.20.rst"]
        r719["release-v7.3.19.rst"]
        r_others["...through v7.0.0"]
    end
    
    subgraph "CPython 2.7 Only"
        r27_560["release-pypy2.7-v5.6.0.rst"]
        r27_others["...through v1.0.0"]
    end
    
    subgraph "CPython 3.x Specific"
        r33["release-pypy3.3-*.rst"]
        r32["release-pypy3-*.rst"]
    end
    
    index --> r736
    index --> r27_560
    index --> r33
```

Sources: [pypy/doc/index-of-release-notes.rst:1-113]()

### Release Notes Content

Each release notes file contains:

| Section | Content |
|---------|---------|
| **Header** | Version, Python versions, release date |
| **Overview** | Key highlights and improvements |
| **Platform Support** | Supported architectures and OS |
| **Changelog** | Detailed changes by category |
| **What is PyPy** | Standard project description |

**Example from release-v7.3.6.rst:**
- Header: "PyPy v7.3.6: release of python 2.7, 3.7, and 3.8-beta, released 2021-10-17"
- Highlights: HPy backend, translation speedups, conda-forge Windows support
- Changelog categories: "Bugfixes shared across versions", "Python 3.7+ bugfixes", "C-API (cpyext)"

Sources: [pypy/doc/release-v7.3.6.rst:1-247](), [pypy/doc/release-v7.3.4.rst:1-357]()

### Adding Release Notes

For a new release:
1. Create `release-vX.Y.Z.rst` in `pypy/doc/`
2. Document all changes from whatsnew files
3. Add platform support information
4. Include download links
5. Update `index-of-release-notes.rst` to include the new file

Sources: [pypy/doc/index-of-release-notes.rst:1-113]()

## Python Version Targeting

PyPy targets specific CPython versions for compatibility, with the target defined in `CPYTHON_VERSION`.

### CPython Version Compatibility

| PyPy Branch | CPython Target | Status |
|-------------|----------------|--------|
| PyPy2.7 | CPython 2.7.18+ | Maintained (security updates only) |
| PyPy3.7 | CPython 3.7.x | Stable |
| PyPy3.8 | CPython 3.8.x | Current development |
| PyPy3.9+ | Future versions | Planned |

The `+` suffix (e.g., 2.7.18+) indicates backported security updates beyond the base CPython version.

Sources: [pypy/doc/release-v7.3.6.rst:8-19](), [pypy/doc/release-v7.3.4.rst:12-25]()

### Multi-Version Support

Each PyPy release may support multiple Python versions simultaneously:

```mermaid
graph LR
    subgraph "PyPy 7.3.6 Release"
        release["PyPy v7.3.6"]
    end
    
    subgraph "Python Interpreters"
        py27["PyPy2.7<br/>CPython 2.7.18+"]
        py37["PyPy3.7<br/>CPython 3.7.12"]
        py38["PyPy3.8<br/>CPython 3.8.12<br/>(beta)"]
    end
    
    release --> py27
    release --> py37
    release --> py38
```

Each interpreter has its own:
- Stdlib from the corresponding CPython version
- Compatibility layer (cpyext) matching that CPython's C API
- Separate whatsnew documentation track

Sources: [pypy/doc/release-v7.3.6.rst:5-19](), [pypy/doc/index-of-whatsnew.rst:1-85]()

## Repository Version Information

PyPy captures repository metadata for precise version tracking. The `get_repo_version_info()` function from `rpython.tool.version` retrieves:
- Repository tag (e.g., branch name or tag name)
- Revision hash

This information is embedded in `sys.version` and `sys.implementation._repo_info` to identify the exact commit used for a build.

Example `sys.version` output:
```
2.7.18 (ffd293f31a89, May 20 2020, 12:53:40)
[PyPy 7.3.21-alpha0 with GCC 9.3.0]
```

The revision hash `ffd293f31a89` enables tracking builds to specific commits.

Sources: [pypy/module/sys/version.py:21](), [pypy/module/sys/version.py:67-82](), [pypy/module/sys/version.py:104-112]()

## Examples of Version Usage

### System Version String Construction

The system version string (returned by `sys.version`) is constructed using the `_VERSION_TEMPLATE`:

```python
template = "%d.%d.%d (%s, %s, %s)\n[PyPy %s with %%s]" % (
    CPYTHON_VERSION[0],
    CPYTHON_VERSION[1],
    CPYTHON_VERSION[2],
    get_repo_version_info(root=pypyroot)[1],
    date,
    time,
    ver)
```

This template is formatted with compiler information to produce the complete version string.

Sources: [pypy/module/sys/version.py:67-84]()

### Hexadecimal Version Encoding

Version tuples are converted to hexadecimal encoding using the `tuple2hex` function:

```python
def tuple2hex(ver):
    d = {'alpha':     0xA,
         'beta':      0xB,
         'candidate': 0xC,
         'final':     0xF,
         }
    subver = ver[4]
    if not (0 <= subver <= 9):
        subver = 0
    return (ver[0] << 24   |
            ver[1] << 16   |
            ver[2] << 8    |
            d[ver[3]] << 4 |
            subver)
```

This encoding allows for efficient version comparison and is compatible with CPython's version representation.

Sources: [pypy/module/sys/version.py:114-127]()

## Release Management

PyPy maintains a history of releases in the documentation directory, with separate files for each release. These files contain release notes documenting changes, bug fixes, and improvements in each version.

The release versioning follows the format `major.minor.micro[-releaselevel]`. For example:
- `7.3.20-alpha0` indicates an alpha release of version 7.3.20
- `7.3.6` indicates a final release of version 7.3.6

Sources: [pypy/doc/index-of-release-notes.rst:1-111](), [pypy/doc/release-v7.3.6.rst:1-247](), [pypy/doc/release-v7.3.4.rst:1-357]()

## Conclusion

Version management in PyPy is a critical aspect of the project, enabling it to maintain compatibility with specific Python versions while also tracking its own development progress. The system requires coordination across multiple files, but provides clear version information to both Python code and C extensions through consistent interfaces.

When making changes to PyPy, it's important to be aware of how versions affect compatibility and ensure that version information is properly updated when preparing releases.

---

# Page: RPython Framework

# RPython Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/module/posix/__init__.py](pypy/module/posix/__init__.py)
- [pypy/module/posix/app_posix.py](pypy/module/posix/app_posix.py)
- [pypy/module/posix/interp_posix.py](pypy/module/posix/interp_posix.py)
- [pypy/module/posix/test/test_posix2.py](pypy/module/posix/test/test_posix2.py)
- [pypy/objspace/std/complexobject.py](pypy/objspace/std/complexobject.py)
- [pypy/objspace/std/floatobject.py](pypy/objspace/std/floatobject.py)
- [pypy/objspace/std/frame.py](pypy/objspace/std/frame.py)
- [pypy/objspace/std/intobject.py](pypy/objspace/std/intobject.py)
- [pypy/objspace/std/longobject.py](pypy/objspace/std/longobject.py)
- [pypy/objspace/std/smalllongobject.py](pypy/objspace/std/smalllongobject.py)
- [pypy/objspace/std/test/apptest_complexobject.py](pypy/objspace/std/test/apptest_complexobject.py)
- [pypy/objspace/std/test/test_complexobject.py](pypy/objspace/std/test/test_complexobject.py)
- [pypy/objspace/std/test/test_floatobject.py](pypy/objspace/std/test/test_floatobject.py)
- [pypy/objspace/std/test/test_intobject.py](pypy/objspace/std/test/test_intobject.py)
- [pypy/objspace/std/test/test_longobject.py](pypy/objspace/std/test/test_longobject.py)
- [rpython/rlib/_os_support.py](rpython/rlib/_os_support.py)
- [rpython/rlib/rarithmetic.py](rpython/rlib/rarithmetic.py)
- [rpython/rlib/rbigint.py](rpython/rlib/rbigint.py)
- [rpython/rlib/rdynload.py](rpython/rlib/rdynload.py)
- [rpython/rlib/rposix.py](rpython/rlib/rposix.py)
- [rpython/rlib/rposix_environ.py](rpython/rlib/rposix_environ.py)
- [rpython/rlib/rposix_stat.py](rpython/rlib/rposix_stat.py)
- [rpython/rlib/rstring.py](rpython/rlib/rstring.py)
- [rpython/rlib/rwin32.py](rpython/rlib/rwin32.py)
- [rpython/rlib/rwin32file.py](rpython/rlib/rwin32file.py)
- [rpython/rlib/test/ldscript_broken1.so](rpython/rlib/test/ldscript_broken1.so)
- [rpython/rlib/test/ldscript_broken2.so](rpython/rlib/test/ldscript_broken2.so)
- [rpython/rlib/test/ldscript_working1.so](rpython/rlib/test/ldscript_working1.so)
- [rpython/rlib/test/ldscript_working2.so](rpython/rlib/test/ldscript_working2.so)
- [rpython/rlib/test/test_rarithmetic.py](rpython/rlib/test/test_rarithmetic.py)
- [rpython/rlib/test/test_rbigint.py](rpython/rlib/test/test_rbigint.py)
- [rpython/rlib/test/test_rdynload.py](rpython/rlib/test/test_rdynload.py)
- [rpython/rlib/test/test_rposix.py](rpython/rlib/test/test_rposix.py)
- [rpython/rlib/test/test_rposix_stat.py](rpython/rlib/test/test_rposix_stat.py)
- [rpython/rlib/test/test_rstring.py](rpython/rlib/test/test_rstring.py)
- [rpython/rlib/test/test_rwin32.py](rpython/rlib/test/test_rwin32.py)
- [rpython/rlib/test/test_z3.py](rpython/rlib/test/test_z3.py)
- [rpython/rtyper/lltypesystem/rffi.py](rpython/rtyper/lltypesystem/rffi.py)
- [rpython/rtyper/lltypesystem/test/test_rffi.py](rpython/rtyper/lltypesystem/test/test_rffi.py)

</details>



RPython (Restricted Python) is a subset of Python designed for implementing interpreters and other systems that can be translated to efficient low-level code. It serves as the foundation of the PyPy project, enabling high-performance Python implementation through automated code generation.

This page covers the RPython framework itself - the type system, standard library, and translation toolchain used to build PyPy. For information about PyPy's implementation, see [PyPy Overview](#1).

## What is RPython?

RPython is a statically typed subset of Python with restrictions that enable it to be automatically translated to low-level languages like C. Unlike Python, RPython requires that variables maintain consistent types throughout execution and imposes other constraints to make it amenable to static analysis.

```mermaid
graph TD
    subgraph "RPython Framework Components"
        TypeSystem["Type System"] --- StandardLib["Standard Library (rlib)"]
        TypeSystem --- TranslationChain["Translation Toolchain"]
        StandardLib --- TranslationChain
    end
    
    subgraph "Usage"
        PyPyInterpreter["PyPy Interpreter<br>(Written in RPython)"]
        OtherSystems["Other Language Implementations<br>(Written in RPython)"]
    end
    
    RPython["RPython Code"] --> TypeSystem
    TranslationChain --> LLCode["Low-Level Code (C/C++)"]
    LLCode --> Executable["Executable Binary"]
    
    PyPyInterpreter -.-> RPython
    OtherSystems -.-> RPython
```

Sources:
- rpython/rlib/rarithmetic.py
- rpython/rlib/rbigint.py
- rpython/rtyper/lltypesystem/rffi.py

## RPython Type System

RPython employs a type system that's more strict than Python's dynamic typing. Variables must maintain consistent types throughout execution, though explicit type declarations aren't required as the types are inferred during translation.

### Core Types

RPython supports these fundamental types:

| Type | Description | Example RPython Usage |
|------|-------------|----------------------|
| int | Machine-sized signed integers | `x = 42` |
| float | Double-precision floating point | `x = 3.14` |
| bool | Boolean values | `x = True` |
| str | Immutable byte strings | `x = "hello"` |
| unicode | Unicode strings | `x = u"こんにちは"` |
| list | Homogeneous lists | `x = [1, 2, 3]` |
| dict | Dictionaries with consistent key/value types | `x = {1: "one", 2: "two"}` |
| instance | User-defined class instances | `x = MyClass()` |

### Extended Numeric Types

RPython provides specialized numeric types through the `rarithmetic` module:

```mermaid
classDiagram
    class NumericTypes {
        <<interface>>
    }
    
    class r_uint {
        Unsigned machine-word integers
        No overflow checking
        Always positive
    }
    
    class r_longlong {
        Signed double-word integer
        64-bits on most platforms
    }
    
    class r_ulonglong {
        Unsigned double-word integer
        64-bits on most platforms
    }
    
    class rbigint {
        Arbitrary-precision integer
        Similar to Python's long
        Provides all arithmetic operations
    }
    
    NumericTypes <|-- r_uint
    NumericTypes <|-- r_longlong
    NumericTypes <|-- r_ulonglong
    NumericTypes <|-- rbigint
```

Sources:
- rpython/rlib/rarithmetic.py
- rpython/rlib/rbigint.py

## Standard Library (rlib)

RPython comes with a standard library providing essential functionality while ensuring compatibility with the translation process.

### Integer Arithmetic (rarithmetic)

The `rarithmetic` module provides functions and types for integer arithmetic that maintain consistent semantics before and after translation:

```mermaid
graph TD
    Rarithmetic["rarithmetic Module"] --> Types["Types (r_uint, r_longlong, etc.)"]
    Rarithmetic --> Functions["Functions"]
    
    Functions --> Overflow["Overflow Handling<br>ovfcheck() - detect overflow<br>intmask() - mask to int"]
    Functions --> Bitwise["Bitwise Operations"]
    Functions --> Conversion["Type Conversion"]
```

Key elements include:
- `r_uint`: Unsigned integer with no overflow checking
- `intmask()`: Convert a value back to a signed integer
- `ovfcheck()`: Check for overflow in integer operations
- `r_longlong`/`r_ulonglong`: 64-bit integer types

Sources:
- [rpython/rlib/rarithmetic.py:1-100]()

### Arbitrary Precision Integers (rbigint)

The `rbigint` module implements arbitrary-precision integers similar to Python's built-in `long` type:

```mermaid
classDiagram
    class rbigint {
        +_digits: list
        +_size: int
        +fromint(intval): rbigint
        +fromfloat(floatval): rbigint
        +fromdecimalstr(strval): rbigint
        +fromstr(strval, base): rbigint
        +add(other): rbigint
        +sub(other): rbigint
        +mul(other): rbigint
        +divmod(other): tuple
        +pow(other, modulus): rbigint
        +tolong(): long
        +tofloat(): float
        +str(): string
    }
```

The implementation uses a digit array to represent arbitrarily large integers and provides all standard arithmetic operations.

Sources:
- [rpython/rlib/rbigint.py:154-221]()
- [rpython/rlib/rbigint.py:680-821]()

### String Operations (rstring)

The `rstring` module provides string manipulation functions compatible with RPython:

```mermaid
graph TD
    Rstring["rstring Module"] --> Builders["String Builders<br>StringBuilder<br>UnicodeBuilder"]
    Rstring --> Operations["String Operations<br>split()<br>rsplit()<br>replace()<br>find()"]
    Rstring --> Parsing["String Parsing<br>ParseStringError<br>ParseStringOverflowError"]
```

Key features:
- `StringBuilder`: Efficient string concatenation
- String manipulation: `split()`, `rsplit()`, `replace()`, etc.
- String parsing functionality

Sources:
- [rpython/rlib/rstring.py:1-110]()
- [rpython/rlib/rstring.py:141-210]()

### System Interface (rposix)

The `rposix` module provides RPython-compatible wrappers around system calls:

```mermaid
graph TD
    Rposix["rposix Module"] --> FileOps["File Operations<br>open()<br>read()<br>write()<br>close()"]
    Rposix --> DirOps["Directory Operations<br>mkdir()<br>rmdir()<br>listdir()"]
    Rposix --> ProcessOps["Process Operations<br>fork()<br>waitpid()<br>execv()"]
    Rposix --> ErrorHandling["Error Handling<br>get_saved_errno()<br>set_saved_errno()"]
```

The module abstracts system calls across different platforms while ensuring proper error handling.

Sources:
- [rpython/rlib/rposix.py:107-213]()
- [rpython/rlib/rposix.py:420-507]()

### Foreign Function Interface (rffi)

The `rffi` module provides a foreign function interface for calling C functions and manipulating C data:

```mermaid
classDiagram
    class llexternal {
        Call external C functions
        Manage GIL release
        Handle error states
    }
    
    class CTypes {
        C-compatible types
        INT
        UINT
        DOUBLE
        VOIDP
        CCHARP
    }
    
    class CDataOps {
        Operations on C data
        cast()
        sizeof()
        offsetof()
    }
    
    class ErrorFlags {
        RFFI_SAVE_ERRNO
        RFFI_FULL_ERRNO
        RFFI_SAVE_LASTERROR
    }
```

Key features:
- `llexternal()`: Create Python wrappers for C functions
- C types: `INT`, `UINT`, `DOUBLE`, `VOIDP`, etc.
- Error state handling: `RFFI_SAVE_ERRNO`, etc.

Sources:
- [rpython/rtyper/lltypesystem/rffi.py:74-348]()

## Translation Process

The RPython framework includes a translation toolchain that converts RPython code to efficient C or other low-level languages:

```mermaid
graph TD
    RPythonCode["RPython Code"] --> AnnotationPhase["Annotation Phase<br>(Type Inference)"]
    AnnotationPhase --> RTypingPhase["RTyping Phase<br>(Convert to Low-Level Representation)"]
    RTypingPhase --> Optimization["Optimization<br>(Inlining, Dead Code Elimination)"]
    Optimization --> BackendGeneration["Backend Generation<br>(C/C++ Code)"]
    BackendGeneration --> Compilation["Compilation<br>(GCC/Clang)"]
    Compilation --> Executable["Executable Binary"]
```

The translation process includes:

1. **Annotation Phase**: Type inference to determine the types of all variables
2. **RTyping Phase**: Converting high-level operations to low-level equivalents
3. **Optimization**: Applying various optimizations
4. **Backend Generation**: Generating C/C++ code
5. **Compilation**: Compiling to an executable binary

Sources:
- Various import statements across provided files

## Writing RPython Code

Writing RPython code requires adhering to a set of constraints that allow the code to be statically analyzed and translated:

### Key Restrictions

1. **Type Consistency**: Variables must maintain the same type throughout their lifetime
2. **No Dynamic Features**: No `eval()`, `exec()`, or other dynamic Python features
3. **Limited Reflection**: Limited use of `getattr()`, `setattr()`, etc.
4. **No Generator Expressions**: Cannot use generator expressions or `yield`
5. **Module Structure**: Imports must be at the top level

### Common Patterns

1. **Type Specialization**: Use `@specialize.argtype()` for type-based function specialization
2. **Error Handling**: Use explicit error handling rather than exceptions where possible
3. **Memory Management**: Be mindful of memory management when interfacing with C

Example of type specialization:

```python
@specialize.argtype(0)
def as_bytes(path):
    if isinstance(path, str):
        return path
    else:
        return path.as_bytes()
```

Sources:
- [rpython/rlib/rposix.py:371-390]()
- [rpython/rlib/objectmodel.py] (implied from imports)

## Conclusion

The RPython Framework provides a powerful system for implementing interpreters and other language tools that require high performance. By restricting Python to a statically typed subset and providing a comprehensive standard library with low-level operations, RPython enables the creation of efficient implementations that can be automatically translated to C or other low-level languages.

PyPy, the alternative Python implementation with a JIT compiler, is the most prominent project built using RPython, demonstrating the framework's capabilities for creating high-performance language implementations.

---

# Page: Foreign Function Interface (RFFI)

# Foreign Function Interface (RFFI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/module/posix/__init__.py](pypy/module/posix/__init__.py)
- [pypy/module/posix/app_posix.py](pypy/module/posix/app_posix.py)
- [pypy/module/posix/interp_posix.py](pypy/module/posix/interp_posix.py)
- [pypy/module/posix/test/test_posix2.py](pypy/module/posix/test/test_posix2.py)
- [rpython/rlib/_os_support.py](rpython/rlib/_os_support.py)
- [rpython/rlib/rdynload.py](rpython/rlib/rdynload.py)
- [rpython/rlib/rposix.py](rpython/rlib/rposix.py)
- [rpython/rlib/rposix_environ.py](rpython/rlib/rposix_environ.py)
- [rpython/rlib/rposix_stat.py](rpython/rlib/rposix_stat.py)
- [rpython/rlib/rwin32.py](rpython/rlib/rwin32.py)
- [rpython/rlib/rwin32file.py](rpython/rlib/rwin32file.py)
- [rpython/rlib/test/ldscript_broken1.so](rpython/rlib/test/ldscript_broken1.so)
- [rpython/rlib/test/ldscript_broken2.so](rpython/rlib/test/ldscript_broken2.so)
- [rpython/rlib/test/ldscript_working1.so](rpython/rlib/test/ldscript_working1.so)
- [rpython/rlib/test/ldscript_working2.so](rpython/rlib/test/ldscript_working2.so)
- [rpython/rlib/test/test_rdynload.py](rpython/rlib/test/test_rdynload.py)
- [rpython/rlib/test/test_rposix.py](rpython/rlib/test/test_rposix.py)
- [rpython/rlib/test/test_rposix_stat.py](rpython/rlib/test/test_rposix_stat.py)
- [rpython/rlib/test/test_rwin32.py](rpython/rlib/test/test_rwin32.py)
- [rpython/rtyper/lltypesystem/rffi.py](rpython/rtyper/lltypesystem/rffi.py)
- [rpython/rtyper/lltypesystem/test/test_rffi.py](rpython/rtyper/lltypesystem/test/test_rffi.py)

</details>



The RFFI (RPython Foreign Function Interface) is PyPy's low-level system for calling C functions from RPython code and managing C-level data types. It provides type-safe bindings to external C libraries, handles platform-specific compilation details, and manages error codes (errno/GetLastError) in a thread-safe manner.

**Scope**: This page covers the RFFI layer in RPython's type system. For Python-level C extension support, see [C API Compatibility Layer (CPyExt)](#5.1). For OS-level operations built on RFFI, see [Operating System Abstraction (rposix)](#6.2).

---

## Overview and Architecture

RFFI sits at the boundary between RPython and C code, providing the infrastructure for:
- Declaring and calling external C functions
- Representing C types in RPython's type system
- Managing C-level memory allocation and deallocation
- Handling platform-specific errno and Windows error codes
- Converting between RPython strings and C char pointers

```mermaid
graph TB
    subgraph "RPython Code Layer"
        RPyCode["RPython Code<br/>(rposix, cpyext, etc)"]
    end
    
    subgraph "RFFI Layer (rffi.py)"
        llexternal["llexternal()<br/>Function Declaration"]
        Types["C Type Definitions<br/>CCHARP, INT, VOIDP, etc"]
        Memory["Memory Management<br/>scoped_alloc_buffer<br/>scoped_nonmovingbuffer"]
        ErrorHandling["Error Handling<br/>save_err flags<br/>errno/GetLastError"]
        StringConv["String Conversion<br/>str2charp, charp2str"]
    end
    
    subgraph "Low-Level Type System"
        LLType["lltype.FuncType<br/>Function Signatures"]
        LL2CTypes["ll2ctypes<br/>C Type Conversion"]
    end
    
    subgraph "C Libraries"
        LibC["libc<br/>POSIX functions"]
        Kernel32["kernel32.dll<br/>Windows APIs"]
        CustomC["Custom C Code<br/>ExternalCompilationInfo"]
    end
    
    RPyCode --> llexternal
    RPyCode --> Types
    RPyCode --> Memory
    RPyCode --> StringConv
    
    llexternal --> LLType
    llexternal --> ErrorHandling
    LLType --> LL2CTypes
    
    LL2CTypes --> LibC
    LL2CTypes --> Kernel32
    llexternal --> CustomC
    
    Memory --> Types
    StringConv --> Types
```

**Sources**: [rpython/rtyper/lltypesystem/rffi.py:1-200]()

---

## Core Function: llexternal()

The primary interface for declaring C functions is `rffi.llexternal()`. It creates a typed function pointer that can be called from RPython.

```mermaid
graph LR
    Input["llexternal() Parameters"] --> FuncType["lltype.FuncType<br/>args → result"]
    FuncType --> Callable["LL2CtypesCallable<br/>or macro wrapper"]
    Callable --> FuncPtr["lltype.functionptr<br/>with metadata"]
    
    CompInfo["ExternalCompilationInfo<br/>headers, libs, flags"] --> FuncPtr
    ErrorFlags["save_err flags<br/>errno handling"] --> FuncPtr
    GILControl["releasegil<br/>GIL management"] --> FuncPtr
```

**Function Signature**:
```python
def llexternal(name, args, result, 
               compilation_info=...,
               save_err=RFFI_ERR_NONE,
               releasegil='auto',
               ...)
```

**Key Parameters**:
- `name`: C function name as a string
- `args`: List of argument types (e.g., `[rffi.CCHARP, rffi.INT]`)
- `result`: Return type
- `save_err`: Error handling flags (see Error Handling section)
- `releasegil`: Whether to release the GIL during the call
- `compilation_info`: ExternalCompilationInfo with headers/libraries

**Sources**: [rpython/rtyper/lltypesystem/rffi.py:74-175]()

---

## C Type System

RFFI provides RPython representations of C types, organized by category:

### Integer Types

| RPython Type | C Type | Description |
|--------------|--------|-------------|
| `rffi.CHAR` | `char` | Signed char |
| `rffi.UCHAR` | `unsigned char` | Unsigned char |
| `rffi.SHORT` | `short` | Short integer |
| `rffi.USHORT` | `unsigned short` | Unsigned short |
| `rffi.INT` | `int` | Integer |
| `rffi.UINT` | `unsigned int` | Unsigned integer |
| `rffi.LONG` | `long` | Long integer |
| `rffi.ULONG` | `unsigned long` | Unsigned long |
| `rffi.LONGLONG` | `long long` | 64-bit integer |

### Pointer Types

| RPython Type | C Type | Description |
|--------------|--------|-------------|
| `rffi.CCHARP` | `char *` | Character pointer |
| `rffi.VOIDP` | `void *` | Generic pointer |
| `rffi.INTP` | `int *` | Integer pointer |
| `rffi.CWCHARP` | `wchar_t *` | Wide character pointer |

### Special Types

- `rffi.SIZE_T`: C `size_t` type
- `rffi.SSIZE_T`: Signed size type  
- `Py_ssize_t`: Python's signed size type (from cpyext)

**Sources**: [rpython/rtyper/lltypesystem/rffi.py:400-600](), [pypy/module/cpyext/api.py:752-770]()

---

## Memory Management

RFFI provides scoped memory allocators that automatically free memory when exiting a context:

```mermaid
graph TB
    subgraph "Scoped Allocators"
        AllocBuffer["scoped_alloc_buffer(size)<br/>Allocates movable buffer"]
        AllocArray["scoped_alloc(TYPE, count)<br/>Allocates typed array"]
        NonMoving["scoped_nonmovingbuffer(data)<br/>Pins RPython data"]
    end
    
    subgraph "String Conversion"
        Str2Charp["str2charp(string)<br/>→ CCHARP (must free)"]
        Charp2Str["charp2str(ptr)<br/>→ RPython string"]
        ScopedStr["scoped_str2charp(str)<br/>Auto-freed CCHARP"]
    end
    
    subgraph "Memory Operations"
        CastPtr["cast(TYPE, ptr)<br/>Type casting"]
        FreeCharp["free_charp(ptr)<br/>Manual free"]
        Sizeof["sizeof(TYPE)<br/>Size calculation"]
    end
    
    AllocBuffer --> CastPtr
    Str2Charp --> FreeCharp
    ScopedStr --> AllocArray
```

### Scoped Buffer Example

The `scoped_alloc_buffer` pattern is used extensively in rposix for reading data:

```python
# From rposix.py read() function
with rffi.scoped_alloc_buffer(count) as buf:
    void_buf = rffi.cast(rffi.VOIDP, buf.raw)
    got = c_read(fd, void_buf, count)
    return buf.str(got)  # Converts to RPython string
```

### String Conversion Patterns

```python
# Manual allocation (must free)
c_str = rffi.str2charp("hello")
try:
    result = c_function(c_str)
finally:
    rffi.free_charp(c_str)

# Scoped allocation (auto-freed)
with rffi.scoped_str2charp("hello") as c_str:
    result = c_function(c_str)
```

**Sources**: [rpython/rtyper/lltypesystem/rffi.py:800-1000](), [rpython/rlib/rposix.py:490-500]()

---

## Error Handling: errno and GetLastError

RFFI provides thread-safe errno handling through the `save_err` parameter. Error codes are saved to thread-local storage before/after C function calls.

```mermaid
graph TB
    subgraph "Error Handling Flags"
        SAVE["RFFI_SAVE_ERRNO<br/>Save errno after call"]
        READ["RFFI_READSAVED_ERRNO<br/>Restore errno before call"]
        ZERO["RFFI_ZERO_ERRNO_BEFORE<br/>Clear errno before call"]
        LASTERR["RFFI_SAVE_LASTERROR<br/>Save GetLastError() (Win32)"]
        READLAST["RFFI_READSAVED_LASTERROR<br/>Restore GetLastError()"]
        ALT["RFFI_ALT_ERRNO<br/>Use alternate storage"]
    end
    
    subgraph "Thread-Local Storage"
        TLErrno["tlfield_rpy_errno<br/>Current errno"]
        TLAltErrno["tlfield_alt_errno<br/>Alternate errno"]
        TLLastError["tlfield_rpy_lasterror<br/>Windows error"]
    end
    
    subgraph "API Functions"
        GetErr["get_saved_errno()<br/>Read saved errno"]
        SetErr["set_saved_errno(value)<br/>Set saved errno"]
        GetAltErr["get_saved_alterrno()<br/>Read alt errno"]
    end
    
    SAVE --> TLErrno
    READ --> TLErrno
    ALT --> TLAltErrno
    LASTERR --> TLLastError
    
    TLErrno --> GetErr
    TLErrno --> SetErr
    TLAltErrno --> GetAltErr
```

### Error Flag Combinations

| Flag Combination | Behavior |
|-----------------|----------|
| `RFFI_SAVE_ERRNO` | Save errno to thread-local after call |
| `RFFI_FULL_ERRNO` | `SAVE \| READSAVED` - Full round-trip |
| `RFFI_FULL_ERRNO_ZERO` | `SAVE \| ZERO` - Clear before, save after |
| `RFFI_ERR_ALL` | `FULL_ERRNO \| FULL_LASTERROR` - All errors |

### Error Handling Implementation

The actual error saving happens in `_errno_before()` and `_errno_after()`:

```python
# Before C call
if save_err & RFFI_READSAVED_ERRNO:
    _set_errno(tlfield_rpy_errno.getraw())
elif save_err & RFFI_ZERO_ERRNO_BEFORE:
    _set_errno(0)

# After C call  
if save_err & RFFI_SAVE_ERRNO:
    tlfield_rpy_errno.setraw(_get_errno())
```

**Sources**: [rpython/rtyper/lltypesystem/rffi.py:62-73](), [rpython/rlib/rposix.py:113-193]()

---

## Usage in rposix

The `rposix` module demonstrates typical RFFI patterns for wrapping POSIX functions:

```mermaid
graph TB
    subgraph "POSIX Function Wrapping"
        Declare["c_open = external('open',<br/>[CCHARP, INT, MODE_T], INT,<br/>save_err=RFFI_SAVE_ERRNO)"]
        Wrapper["def open(path, flags, mode):<br/>    fd = c_open(path, flags, mode)<br/>    return handle_posix_error('open', fd)"]
        ErrorCheck["handle_posix_error():<br/>    if result < 0:<br/>        raise OSError(get_saved_errno())"]
    end
    
    subgraph "Platform Detection"
        PlatCheck{"WIN32?"}
        PosixPath["c_open = external('open', ...)"]
        WinPath["c_wopen = external('_wopen', ...)"]
    end
    
    subgraph "String Handling"
        BytePath["bytes path → c_open()"]
        UnicodePath["unicode path → c_wopen()"]
        Traits["StringTraits/Utf8Traits<br/>dispatch_filename()"]
    end
    
    Declare --> Wrapper
    Wrapper --> ErrorCheck
    
    PlatCheck -->|Unix| PosixPath
    PlatCheck -->|Windows| WinPath
    
    Traits --> BytePath
    Traits --> UnicodePath
```

### Example: File Operations

```python
# Declaration
c_open = external('open', [rffi.CCHARP, rffi.INT, mode_type], rffi.INT,
                  save_err=rffi.RFFI_SAVE_ERRNO)

# Wrapper with error handling
@replace_os_function('open')
def open(path, flags, mode):
    fd = c_open(_as_bytes0(path), flags, mode)
    return handle_posix_error('open', fd)

# Error checking
def handle_posix_error(name, result):
    result = widen(result)
    if result < 0:
        raise OSError(get_saved_errno(), '%s failed' % name)
    return result
```

**Sources**: [rpython/rlib/rposix.py:345-472](), [rpython/rlib/rposix.py:430-448]()

---

## Integration with CPyExt

The cpyext module uses RFFI extensively to interface with CPython's C API:

```mermaid
graph TB
    subgraph "CPyExt Type System"
        CTS["CpyextTypeSpace<br/>C type parser"]
        PyObject["PyObject = cts.gettype('PyObject *')"]
        PyType["PyTypeObjectPtr = cts.gettype('PyTypeObject *')"]
    end
    
    subgraph "API Function Decoration"
        CPythonAPI["@cpython_api decorator"]
        ApiFunction["ApiFunction class<br/>argtypes, restype, error"]
        LLHelper["llhelper(functype, wrapper)"]
    end
    
    subgraph "C-Level Operations"
        GenericCall["generic_cpy_call()<br/>Call C function with GIL"]
        MakeRef["make_ref(space, w_obj)<br/>→ PyObject*"]
        FromRef["from_ref(space, pyobj)<br/>→ W_Root"]
    end
    
    subgraph "Memory & Refs"
        IncRef["incref(space, pyobj)"]
        DecRef["decref(space, pyobj)"]
        RawRefCount["rawrefcount module<br/>GC integration"]
    end
    
    CTS --> PyObject
    CTS --> PyType
    
    CPythonAPI --> ApiFunction
    ApiFunction --> LLHelper
    
    LLHelper --> GenericCall
    GenericCall --> MakeRef
    GenericCall --> FromRef
    
    MakeRef --> IncRef
    FromRef --> DecRef
    DecRef --> RawRefCount
```

### CPyExt RFFI Type Definitions

CPyExt defines C types using a type space parser:

```python
# Parse C header to get type definitions
cts = CpyextTypeSpace(headers=['sys/types.h', 'stdarg.h', ...])
cts.parse_header(parse_dir / 'cpyext_object.h')

# Get typed pointers
PyObject = cts.gettype('PyObject *')
PyTypeObjectPtr = cts.gettype('PyTypeObject *')
Py_ssize_t = cts.gettype('Py_ssize_t')
```

### External Function Declarations

CPyExt uses RFFI to declare C API functions:

```python
# Declare C library function
_feof = rffi.llexternal('feof', [FILEP], rffi.INT)

# Wrapper with error suppression (Windows)
def feof(fp):
    with SuppressIPH():
        return _feof(fp)
```

**Sources**: [pypy/module/cpyext/api.py:746-750](), [pypy/module/cpyext/api.py:116-124]()

---

## ExternalCompilationInfo

`ExternalCompilationInfo` provides platform-specific compilation details for external C code:

```mermaid
graph LR
    subgraph "ECI Components"
        Includes["includes<br/>Header files"]
        IncDirs["include_dirs<br/>Search paths"]
        Libraries["libraries<br/>-lfoo"]
        CompileFlags["compile_extra<br/>Compiler flags"]
        LinkFlags["link_extra<br/>Linker flags"]
        SeparateMod["separate_module_sources<br/>Custom C code"]
    end
    
    subgraph "Platform Detection"
        Platform["platform.name<br/>'linux', 'win32', etc"]
        Conditional["Conditional compilation<br/>_WIN32, _POSIX"]
    end
    
    subgraph "Usage"
        External["llexternal(compilation_info=eci)"]
        Configure["rffi_platform.configure()"]
    end
    
    Includes --> External
    IncDirs --> External
    Libraries --> External
    CompileFlags --> External
    SeparateMod --> External
    
    Platform --> Conditional
    Conditional --> External
    
    External --> Configure
```

### Example: Platform-Specific ECI

```python
# Windows-specific ECI
if os.name == 'nt':
    errno_eci = ExternalCompilationInfo(
        includes=['errno.h', 'stdio.h', 'stdlib.h'],
        separate_module_sources=['''
            void* enter_suppress_iph(void) { ... }
            void exit_suppress_iph(void* old) { ... }
        '''],
        post_include_bits=[
            'RPY_EXTERN void* enter_suppress_iph();',
            'RPY_EXTERN void exit_suppress_iph(void*);'
        ]
    )
    
    c_enter_suppress_iph = rffi.llexternal(
        "enter_suppress_iph", [], rffi.VOIDP, 
        compilation_info=errno_eci
    )
```

**Sources**: [rpython/rlib/rposix.py:40-105](), [rpython/translator/tool/cbuild.py]()

---

## Common RFFI Patterns

### Pattern 1: Read-Only String Arguments

For C functions expecting `const char*`:

```python
# C function: int foo(const char* str)
c_foo = rffi.llexternal('foo', [rffi.CCHARP], rffi.INT)

def py_foo(s):
    with rffi.scoped_str2charp(s) as c_str:
        return c_foo(c_str)
```

### Pattern 2: Output Parameters

For C functions with output pointers:

```python
# C function: int getval(int* output)
c_getval = rffi.llexternal('getval', [rffi.INTP], rffi.INT)

def py_getval():
    with lltype.scoped_alloc(rffi.INTP.TO, 1) as ptr:
        result = c_getval(ptr)
        if result == 0:
            return ptr[0]
        raise OSError("getval failed")
```

### Pattern 3: Buffer Allocation

For reading into a buffer:

```python
# C function: ssize_t read(int fd, void* buf, size_t count)
c_read = rffi.llexternal('read', 
                          [rffi.INT, rffi.VOIDP, rffi.SIZE_T],
                          rffi.SSIZE_T,
                          save_err=rffi.RFFI_SAVE_ERRNO)

def py_read(fd, count):
    with rffi.scoped_alloc_buffer(count) as buf:
        void_buf = rffi.cast(rffi.VOIDP, buf.raw)
        got = c_read(fd, void_buf, count)
        if got < 0:
            raise OSError(get_saved_errno(), 'read failed')
        return buf.str(got)  # Returns RPython string
```

### Pattern 4: Platform Dispatch

```python
# Platform-specific function selection
if _WIN32:
    c_open = external('_wopen', [rffi.CWCHARP, rffi.INT, rffi.MODE_T], 
                      rffi.INT, save_err=rffi.RFFI_SAVE_ERRNO)
else:
    c_open = external('open', [rffi.CCHARP, rffi.INT, mode_type],
                      rffi.INT, save_err=rffi.RFFI_SAVE_ERRNO)

@specialize.argtype(0)
def open(path, flags, mode):
    if _WIN32:
        # Convert to wide string
        with rffi.scoped_utf82wcharp(path) as wpath:
            return c_open(wpath, flags, mode)
    else:
        return c_open(path, flags, mode)
```

**Sources**: [rpython/rlib/rposix.py:461-530](), [rpython/rtyper/lltypesystem/rffi.py:600-850]()

---

## Thread Safety and GIL Management

RFFI handles GIL (Global Interpreter Lock) management for C calls through the `releasegil` parameter:

| Value | Behavior |
|-------|----------|
| `'auto'` | Release GIL unless function is marked `sandboxsafe` |
| `True` | Always release GIL before C call |
| `False` | Keep GIL held during C call |

```mermaid
graph TB
    CallStart["Python code calls<br/>RFFI function"]
    
    CheckGIL{"releasegil?"}
    
    ReleaseGIL["Release GIL<br/>invoke_around_handlers"]
    KeepGIL["Keep GIL held"]
    
    CallC["Execute C function"]
    
    SaveErrno{"save_err?"}
    
    SaveError["Save errno/GetLastError<br/>to thread-local"]
    NoSave["No error saving"]
    
    AcquireGIL["Re-acquire GIL"]
    
    Return["Return to Python"]
    
    CallStart --> CheckGIL
    CheckGIL -->|True| ReleaseGIL
    CheckGIL -->|False| KeepGIL
    
    ReleaseGIL --> CallC
    KeepGIL --> CallC
    
    CallC --> SaveErrno
    SaveErrno -->|Yes| SaveError
    SaveErrno -->|No| NoSave
    
    SaveError --> AcquireGIL
    NoSave --> AcquireGIL
    
    AcquireGIL --> Return
```

**Sources**: [rpython/rtyper/lltypesystem/rffi.py:142-160](), [rpython/rlib/rposix.py:150-193]()

---

## Macro Wrappers

RFFI can wrap C macros that cannot be called as regular functions:

```python
# For POSIX macros like lseek on 32-bit systems
c_lseek = external('lseek', 
                   [rffi.INT, rffi.LONGLONG, rffi.INT], 
                   rffi.LONGLONG,
                   macro=_MACRO_ON_POSIX,  # Generates wrapper
                   save_err=rffi.RFFI_SAVE_ERRNO)
```

When `macro=True` or `macro='name'`, RFFI generates a C wrapper function that calls the macro and can be linked normally.

**Sources**: [rpython/rtyper/lltypesystem/rffi.py:118-127](), [rpython/rlib/rposix.py:514-528]()

---

## Key Design Principles

1. **Type Safety**: All C types are represented in RPython's type system, checked at translation time
2. **Memory Safety**: Scoped allocators prevent leaks; manual free required only for `str2charp`
3. **Error Propagation**: Thread-local errno storage enables proper error handling across C boundaries
4. **Platform Abstraction**: ExternalCompilationInfo handles platform differences at compile time
5. **GIL Awareness**: Automatic GIL management prevents deadlocks and enables parallelism

**Sources**: [rpython/rtyper/lltypesystem/rffi.py:1-50](), [rpython/rlib/rposix.py:1-30]()

---

# Page: Low-Level Type System and Primitives

# Low-Level Type System and Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/module/posix/__init__.py](pypy/module/posix/__init__.py)
- [pypy/module/posix/app_posix.py](pypy/module/posix/app_posix.py)
- [pypy/module/posix/interp_posix.py](pypy/module/posix/interp_posix.py)
- [pypy/module/posix/test/test_posix2.py](pypy/module/posix/test/test_posix2.py)
- [pypy/objspace/std/complexobject.py](pypy/objspace/std/complexobject.py)
- [pypy/objspace/std/floatobject.py](pypy/objspace/std/floatobject.py)
- [pypy/objspace/std/frame.py](pypy/objspace/std/frame.py)
- [pypy/objspace/std/intobject.py](pypy/objspace/std/intobject.py)
- [pypy/objspace/std/longobject.py](pypy/objspace/std/longobject.py)
- [pypy/objspace/std/smalllongobject.py](pypy/objspace/std/smalllongobject.py)
- [pypy/objspace/std/test/apptest_complexobject.py](pypy/objspace/std/test/apptest_complexobject.py)
- [pypy/objspace/std/test/test_complexobject.py](pypy/objspace/std/test/test_complexobject.py)
- [pypy/objspace/std/test/test_floatobject.py](pypy/objspace/std/test/test_floatobject.py)
- [pypy/objspace/std/test/test_intobject.py](pypy/objspace/std/test/test_intobject.py)
- [pypy/objspace/std/test/test_longobject.py](pypy/objspace/std/test/test_longobject.py)
- [rpython/rlib/_os_support.py](rpython/rlib/_os_support.py)
- [rpython/rlib/rarithmetic.py](rpython/rlib/rarithmetic.py)
- [rpython/rlib/rbigint.py](rpython/rlib/rbigint.py)
- [rpython/rlib/rdynload.py](rpython/rlib/rdynload.py)
- [rpython/rlib/rposix.py](rpython/rlib/rposix.py)
- [rpython/rlib/rposix_environ.py](rpython/rlib/rposix_environ.py)
- [rpython/rlib/rposix_stat.py](rpython/rlib/rposix_stat.py)
- [rpython/rlib/rstring.py](rpython/rlib/rstring.py)
- [rpython/rlib/rwin32.py](rpython/rlib/rwin32.py)
- [rpython/rlib/rwin32file.py](rpython/rlib/rwin32file.py)
- [rpython/rlib/test/ldscript_broken1.so](rpython/rlib/test/ldscript_broken1.so)
- [rpython/rlib/test/ldscript_broken2.so](rpython/rlib/test/ldscript_broken2.so)
- [rpython/rlib/test/ldscript_working1.so](rpython/rlib/test/ldscript_working1.so)
- [rpython/rlib/test/ldscript_working2.so](rpython/rlib/test/ldscript_working2.so)
- [rpython/rlib/test/test_rarithmetic.py](rpython/rlib/test/test_rarithmetic.py)
- [rpython/rlib/test/test_rbigint.py](rpython/rlib/test/test_rbigint.py)
- [rpython/rlib/test/test_rdynload.py](rpython/rlib/test/test_rdynload.py)
- [rpython/rlib/test/test_rposix.py](rpython/rlib/test/test_rposix.py)
- [rpython/rlib/test/test_rposix_stat.py](rpython/rlib/test/test_rposix_stat.py)
- [rpython/rlib/test/test_rstring.py](rpython/rlib/test/test_rstring.py)
- [rpython/rlib/test/test_rwin32.py](rpython/rlib/test/test_rwin32.py)
- [rpython/rlib/test/test_z3.py](rpython/rlib/test/test_z3.py)
- [rpython/rtyper/lltypesystem/rffi.py](rpython/rtyper/lltypesystem/rffi.py)
- [rpython/rtyper/lltypesystem/test/test_rffi.py](rpython/rtyper/lltypesystem/test/test_rffi.py)

</details>



## Purpose and Scope

This page documents RPython's low-level type system and primitive data structures that provide controlled, predictable behavior across interpretation and translation. These components handle integer arithmetic with explicit overflow semantics, arbitrary precision integers, and bridging between RPython types and C types.

For information about calling external C functions using these types, see [Foreign Function Interface (RFFI)](#6.1). For higher-level Python object implementations, see [Built-in Type Implementations](#2.3).

## System Architecture

```mermaid
graph TB
    subgraph "Python Object Layer"
        W_IntObject["W_IntObject<br/>Small integers"]
        W_LongObject["W_LongObject<br/>Arbitrary precision"]
        W_FloatObject["W_FloatObject<br/>IEEE doubles"]
    end
    
    subgraph "RPython Type Layer"
        rbigint["rbigint<br/>Arbitrary precision<br/>digit arrays"]
        rarith["rarithmetic types<br/>r_uint, r_longlong<br/>ovfcheck"]
        intmask["intmask/widen<br/>Type conversion"]
    end
    
    subgraph "Low-Level Types (rffi)"
        INT["INT<br/>C int"]
        UINT["UINT<br/>C unsigned"]
        LONGLONG["LONGLONG<br/>C long long"]
        ULONGLONG["ULONGLONG<br/>C unsigned long long"]
    end
    
    subgraph "Native Machine"
        Hardware["Native Integers<br/>32-bit or 64-bit"]
    end
    
    W_IntObject --> rarith
    W_LongObject --> rbigint
    W_FloatObject --> rarith
    
    rbigint --> rarith
    rarith --> intmask
    
    intmask --> INT
    intmask --> UINT
    intmask --> LONGLONG
    intmask --> ULONGLONG
    
    INT --> Hardware
    UINT --> Hardware
    LONGLONG --> Hardware
    ULONGLONG --> Hardware
```

**Sources:** [rpython/rlib/rarithmetic.py:1-100](), [rpython/rlib/rbigint.py:1-50](), [rpython/rtyper/lltypesystem/rffi.py:1-50]()

## Restricted Arithmetic Types

The `rarithmetic` module provides integer types with explicit overflow behavior, ensuring consistent semantics before and after translation.

### Core Type Definitions

```mermaid
graph LR
    subgraph "Signed Types"
        r_int["r_int<br/>Native signed<br/>with overflow"]
        r_longlong["r_longlong<br/>64-bit signed"]
    end
    
    subgraph "Unsigned Types"
        r_uint["r_uint<br/>Native unsigned<br/>no overflow check<br/>always positive"]
        r_ulonglong["r_ulonglong<br/>64-bit unsigned"]
    end
    
    subgraph "Specialized Types"
        r_int32["r_int32<br/>32-bit signed"]
        r_uint32["r_uint32<br/>32-bit unsigned"]
        r_singlefloat["r_singlefloat<br/>32-bit float"]
    end
    
    subgraph "Utilities"
        intmask["intmask()<br/>mask to native signed"]
        longlongmask["longlongmask()<br/>mask to 64-bit signed"]
        widen["widen()<br/>promote small types"]
    end
    
    r_uint --> intmask
    r_ulonglong --> longlongmask
    r_int32 --> widen
    r_uint32 --> widen
```

**Key Type Properties:**

| Type | Size | Overflow Behavior | Typical Use |
|------|------|-------------------|-------------|
| `r_int` | Native word | Checked via `ovfcheck` | Standard integers |
| `r_uint` | Native word | Unchecked, truncates | Bit operations, hashes |
| `r_longlong` | 64 bits | Checked via `ovfcheck` | Large integers |
| `r_ulonglong` | 64 bits | Unchecked, truncates | File offsets, pointers |
| `r_int32` | 32 bits | Platform-dependent | Fixed-size data |
| `r_uint32` | 32 bits | Platform-dependent | Fixed-size data |

**Sources:** [rpython/rlib/rarithmetic.py:1-100](), [rpython/rlib/rarithmetic.py:200-300]()

### Overflow Checking Functions

```mermaid
graph TB
    subgraph "Checked Operations"
        ovfcheck["ovfcheck(result)<br/>Raises OverflowError<br/>if result overflowed"]
        ovfcheck_add["ovfcheck(x + y)"]
        ovfcheck_sub["ovfcheck(x - y)"]
        ovfcheck_mul["ovfcheck(x * y)"]
        ovfcheck_lshift["ovfcheck(x << y)"]
    end
    
    subgraph "Float Conversions"
        ovf_float_int["ovfcheck_float_to_int(f)<br/>float → int<br/>with overflow check"]
        ovf_float_ll["ovfcheck_float_to_longlong(f)<br/>float → longlong<br/>with overflow check"]
    end
    
    subgraph "Specialized 32-bit"
        ovf_i32_add["ovfcheck_int32_add(x, y)<br/>Assumes 32-bit inputs"]
        ovf_i32_sub["ovfcheck_int32_sub(x, y)"]
        ovf_i32_mul["ovfcheck_int32_mul(x, y)"]
    end
    
    ovfcheck_add --> ovfcheck
    ovfcheck_sub --> ovfcheck
    ovfcheck_mul --> ovfcheck
    ovfcheck_lshift --> ovfcheck
    
    ovf_i32_add --> ovfcheck
    ovf_i32_sub --> ovfcheck
    ovf_i32_mul --> ovfcheck
```

The `ovfcheck` function wraps arithmetic operations and raises `OverflowError` if the result doesn't fit in the target type. This provides explicit control over overflow behavior that works consistently in interpreted and translated code.

**Usage Example from Codebase:**

[pypy/objspace/std/intobject.py:155-159]() demonstrates typical usage:
```python
def _floordiv(space, x, y):
    try:
        z = ovfcheck(x // y)
    except ZeroDivisionError:
        raise oefmt(space.w_ZeroDivisionError, "integer division by zero")
    return wrapint(space, z)
```

**Sources:** [rpython/rlib/rarithmetic.py:300-450](), [pypy/objspace/std/intobject.py:154-195]()

### Type Conversion Utilities

```mermaid
graph LR
    subgraph "Masking Functions"
        intmask["intmask(x)<br/>Mask to native<br/>signed int"]
        longlongmask["longlongmask(x)<br/>Mask to 64-bit<br/>signed int"]
    end
    
    subgraph "Widening"
        widen["widen(x)<br/>Promote to<br/>lltype.Signed"]
    end
    
    subgraph "Sign Detection"
        most_neg["most_neg_value_of_same_type(x)<br/>Get minimum value<br/>for type"]
    end
    
    subgraph "Validation"
        is_valid_int["is_valid_int(x)<br/>Check if fits<br/>in native int"]
    end
    
    r_uint_val["r_uint value"] --> intmask
    r_ulonglong_val["r_ulonglong value"] --> longlongmask
    small_type["r_int32, etc."] --> widen
```

**Function Purposes:**

- **`intmask(x)`**: Converts possibly-long values to native signed int range. Used extensively when interfacing with C code that expects native integers.
- **`widen(x)`**: Promotes smaller integer types (like `r_int32`) to `lltype.Signed`, as the translator doesn't support arithmetic on smaller types.
- **`is_valid_int(x)`**: Checks whether a value fits within the native integer range without overflow.

**Sources:** [rpython/rlib/rarithmetic.py:450-600]()

## Arbitrary Precision Integers (rbigint)

The `rbigint` class implements Python's arbitrary precision integers (long integers) with a base-$2^{SHIFT}$ digit representation.

### Internal Representation

```mermaid
graph TB
    subgraph "rbigint Structure"
        rbigint_obj["rbigint object<br/>_immutable_"]
        digits["_digits: array<br/>Base-2^SHIFT digits"]
        size["_size: int<br/>±(number of digits)<br/>sign encoded"]
    end
    
    subgraph "Platform Configuration"
        SUPPORT_INT128{{"SUPPORT_INT128<br/>Platform has<br/>128-bit ints?"}}
        config_128["SHIFT = 63<br/>UDIGIT_TYPE = r_ulonglong<br/>LONG_TYPE = __INT128_T"]
        config_64["SHIFT = 31<br/>UDIGIT_TYPE = r_uint<br/>LONG_TYPE = LONGLONG"]
    end
    
    subgraph "Digit Operations"
        MASK["MASK = (1 << SHIFT) - 1<br/>Digit mask"]
        mask_digit["_mask_digit(x)<br/>x & MASK"]
        store_digit["_store_digit(x)<br/>Cast to STORE_TYPE"]
    end
    
    rbigint_obj --> digits
    rbigint_obj --> size
    
    SUPPORT_INT128 -->|Yes| config_128
    SUPPORT_INT128 -->|No| config_64
    
    config_128 --> MASK
    config_64 --> MASK
    
    digits --> mask_digit
    mask_digit --> MASK
    digits --> store_digit
```

**Key Constants:**

| Constant | 128-bit Platform | 32/64-bit Platform |
|----------|------------------|---------------------|
| `SHIFT` | 63 | 31 |
| `UDIGIT_TYPE` | `r_ulonglong` | `r_uint` |
| `LONG_TYPE` | `__INT128_T` | `LONGLONG` |
| `MASK` | $2^{63} - 1$ | $2^{31} - 1$ |

The sign is encoded in `_size`: positive for positive numbers, negative for negative numbers, and zero for zero. The absolute value of `_size` indicates the number of digits.

**Sources:** [rpython/rlib/rbigint.py:15-70](), [rpython/rlib/rbigint.py:154-220]()

### Construction and Conversion

```mermaid
graph TB
    subgraph "Construction Methods"
        fromint["rbigint.fromint(intval)<br/>From native int<br/>JIT elidable"]
        fromlong["rbigint.fromlong(l)<br/>From Python long<br/>Non-RPython"]
        fromfloat["rbigint.fromfloat(dval)<br/>From float<br/>JIT elidable"]
        fromstr["rbigint.fromstr(s, base)<br/>From string<br/>JIT elidable"]
        frombytes["rbigint.frombytes(s, byteorder, signed)<br/>From byte string<br/>JIT elidable"]
    end
    
    subgraph "Conversion Methods"
        toint["toint() → int<br/>Raises OverflowError"]
        tolonglong["tolonglong() → r_longlong<br/>Raises OverflowError"]
        touint["touint() → r_uint<br/>Raises ValueError<br/>if negative"]
        tofloat["tofloat() → float<br/>May lose precision"]
        str_method["str() → string<br/>Decimal representation"]
        format_method["format(digits, prefix, suffix)<br/>Custom base"]
    end
    
    fromint --> rbigint_obj["rbigint object"]
    fromlong --> rbigint_obj
    fromfloat --> rbigint_obj
    fromstr --> rbigint_obj
    frombytes --> rbigint_obj
    
    rbigint_obj --> toint
    rbigint_obj --> tolonglong
    rbigint_obj --> touint
    rbigint_obj --> tofloat
    rbigint_obj --> str_method
    rbigint_obj --> format_method
```

**Construction Logic:**

The `fromint` method handles the common case efficiently [rpython/rlib/rbigint.py:224-267]():
- For zero, returns a cached `NULLRBIGINT` constant
- For small values that fit in one or two digits, constructs directly
- Uses bit shifting and masking to extract digits in base-$2^{SHIFT}$

**Conversion Behavior:**

- `toint()` and `tolonglong()` raise `OverflowError` if the value is too large
- `touint()` and `toulonglong()` raise `ValueError` for negative values
- `uintmask()` and `ulonglongmask()` truncate to unsigned types without raising
- `tofloat()` may lose precision for very large values

**Sources:** [rpython/rlib/rbigint.py:223-550]()

### Arithmetic Operations

```mermaid
graph TB
    subgraph "Basic Operations"
        add["add(other) / int_add(int)<br/>Addition with sign handling"]
        sub["sub(other) / int_sub(int)<br/>Subtraction"]
        mul["mul(other) / int_mul(int)<br/>Multiplication<br/>Uses Karatsuba for large"]
        divmod["divmod(other)<br/>Returns (div, mod) tuple"]
    end
    
    subgraph "Division Methods"
        floordiv["floordiv(other)<br/>Floor division"]
        int_floordiv["int_floordiv(int)<br/>Fast path for int divisor"]
        mod["mod(other)<br/>Modulo"]
        int_mod["int_mod(int)<br/>Fast path for int"]
        truediv["truediv(other)<br/>Returns float"]
    end
    
    subgraph "Advanced Operations"
        pow_method["pow(exp, mod=None)<br/>Exponentiation<br/>Binary/5-ary algorithm"]
        int_pow["int_pow(int_exp, mod=None)<br/>Fast path for int exponent"]
        lshift["lshift(int) / lqshift(int)<br/>Left shift"]
        rshift["rshift(int) / rqshift(int)<br/>Right shift"]
    end
    
    subgraph "Comparison"
        eq["eq(other) / int_eq(int)<br/>Equality"]
        lt["lt(other) / int_lt(int)<br/>Less than"]
        le_ge_gt["le/ge/gt methods"]
    end
    
    subgraph "Bitwise"
        bit_and["int_and_(int)<br/>Bitwise AND"]
        bit_or["int_or_(int)<br/>Bitwise OR"]
        bit_xor["int_xor_(int)<br/>Bitwise XOR"]
        invert["invert()<br/>Bitwise NOT"]
    end
```

**Optimization Strategies:**

1. **Fast Paths for Integers**: Methods like `int_add`, `int_mul`, `int_floordiv` provide optimized paths when operating with native integers [rpython/rlib/rbigint.py:695-890]().

2. **Karatsuba Multiplication**: For large numbers (> `KARATSUBA_CUTOFF` digits), uses Karatsuba algorithm for O(n^1.585) complexity instead of O(n²) [rpython/rlib/rbigint.py:772-786]().

3. **Power-of-Two Optimization**: Multiplication, division, and modulo by powers of two use efficient bit shifts [rpython/rlib/rbigint.py:815-871]().

4. **Sign Handling**: Operations dispatch to internal `_x_add`, `_x_sub` functions that operate on absolute values, then handle sign separately [rpython/rlib/rbigint.py:681-728]().

**Sources:** [rpython/rlib/rbigint.py:676-1100]()

### Digit-Level Representation

```mermaid
graph LR
    subgraph "Digit Access"
        digit["digit(x)<br/>Get x-th digit<br/>as int"]
        udigit["udigit(x)<br/>Get x-th digit<br/>as unsigned"]
        widedigit["widedigit(x)<br/>Get as wide type<br/>for multiplication"]
        setdigit["setdigit(x, val)<br/>Set x-th digit"]
    end
    
    subgraph "Digit Storage"
        _digits_array["_digits: array<br/>of STORE_TYPE"]
    end
    
    subgraph "Digit Operations"
        _mask_digit["_mask_digit(x)<br/>Apply MASK"]
        _store_digit["_store_digit(x)<br/>Cast to STORE_TYPE"]
        _widen_digit["_widen_digit(x)<br/>Cast to LONG_TYPE"]
    end
    
    digit --> _digits_array
    udigit --> _digits_array
    widedigit --> _digits_array
    setdigit --> _digits_array
    
    setdigit --> _mask_digit
    _mask_digit --> _store_digit
    _store_digit --> _digits_array
    
    widedigit --> _widen_digit
```

The digit representation allows efficient arithmetic by operating on base-$2^{SHIFT}$ digits:
- Each digit stores values 0 to `MASK` (inclusive)
- Carries propagate between digits during addition
- Borrows propagate during subtraction
- Multiplication of two digits requires a wider type (`LONG_TYPE`) to avoid overflow

**Sources:** [rpython/rlib/rbigint.py:100-220]()

## Low-Level C Types (rffi)

The `rffi` module defines mappings between RPython types and C types for foreign function interface.

### Primitive Type Mapping

```mermaid
graph TB
    subgraph "Integer Types"
        INT["INT<br/>C int"]
        UINT["UINT<br/>C unsigned int"]
        LONG["LONG<br/>C long"]
        ULONG["ULONG<br/>C unsigned long"]
        LONGLONG["LONGLONG<br/>C long long"]
        ULONGLONG["ULONGLONG<br/>C unsigned long long"]
    end
    
    subgraph "Size Types"
        SIZE_T["SIZE_T<br/>C size_t"]
        SSIZE_T["SSIZE_T<br/>C ssize_t"]
    end
    
    subgraph "Character Types"
        CHAR["CHAR<br/>C char"]
        UCHAR["UCHAR<br/>C unsigned char"]
        WCHAR_T["WCHAR_T<br/>C wchar_t"]
    end
    
    subgraph "Pointer Types"
        CCHARP["CCHARP<br/>C char*"]
        CWCHARP["CWCHARP<br/>C wchar_t*"]
        VOIDP["VOIDP<br/>C void*"]
        INTP["INTP<br/>C int*"]
    end
    
    subgraph "Floating Point"
        DOUBLE["DOUBLE<br/>C double"]
        FLOAT["FLOAT<br/>C float"]
        LONGDOUBLE["LONGDOUBLE<br/>C long double"]
    end
    
    subgraph "Special Types"
        MODE_T["MODE_T<br/>Platform-specific"]
        PID_T["PID_T<br/>Platform-specific"]
        OFF_T["OFF_T<br/>Platform-specific"]
    end
```

These types are defined with platform-appropriate sizes and used throughout the codebase for C API calls.

**Sources:** [rpython/rtyper/lltypesystem/rffi.py:400-600]()

### Type Constants and Casting

```mermaid
graph LR
    subgraph "Constants"
        CConstant["CConstant(c_name, TP)<br/>Symbolic C constant<br/>#define values"]
    end
    
    subgraph "Casting"
        cast_func["cast(TP, value)<br/>Type conversion<br/>RPython → C type"]
        ptradd["ptradd(ptr, offset)<br/>Pointer arithmetic"]
    end
    
    subgraph "Buffers"
        str2charp["str2charp(s)<br/>Python str → char*"]
        charp2str["charp2str(p)<br/>char* → Python str"]
        free_charp["free_charp(p)<br/>Free allocated buffer"]
    end
    
    subgraph "Scoped Allocation"
        scoped_str2charp["scoped_str2charp(s)<br/>Context manager<br/>auto-frees"]
        scoped_alloc_buffer["scoped_alloc_buffer(size)<br/>Temporary buffer"]
    end
    
    cast_func --> INT
    cast_func --> VOIDP
    
    str2charp --> CCHARP
    charp2str --> python_str["Python string"]
    
    scoped_str2charp --> str2charp
    scoped_str2charp --> free_charp
```

**Key Functions:**

- **`cast(TP, value)`**: Converts between RPython and C types. Essential for interfacing with C libraries.
- **`str2charp(s)` / `charp2str(p)`**: Convert between Python strings and C character pointers. Allocated memory must be freed with `free_charp`.
- **Scoped allocators**: Context managers like `scoped_str2charp` ensure proper cleanup even if exceptions occur.

**Sources:** [rpython/rtyper/lltypesystem/rffi.py:600-1000]()

## Integration with Python Object Types

The low-level type system integrates with Python's object model through wrapper objects.

```mermaid
graph TB
    subgraph "Python Integer Objects"
        W_IntObject["W_IntObject<br/>Small integers<br/>Native int range"]
        W_LongObject["W_LongObject<br/>Large integers<br/>rbigint wrapper"]
        W_SmallLongObject["W_SmallLongObject<br/>Medium integers<br/>r_longlong storage"]
    end
    
    subgraph "Conversion Layer"
        space_int_w["space.int_w(w_obj)<br/>Extract native int"]
        space_bigint_w["space.bigint_w(w_obj)<br/>Extract rbigint"]
        wrapint["wrapint(space, intval)<br/>Create W_Int/W_SmallLong"]
        newlong["newlong(space, rbigint)<br/>Create W_Long"]
    end
    
    subgraph "Low-Level Types"
        native_int["Native int<br/>r_int"]
        r_ll["r_longlong<br/>64-bit signed"]
        rbigint_obj["rbigint<br/>Arbitrary precision"]
    end
    
    W_IntObject --> space_int_w
    W_LongObject --> space_bigint_w
    W_SmallLongObject --> space_int_w
    
    space_int_w --> native_int
    space_bigint_w --> rbigint_obj
    
    native_int --> wrapint
    r_ll --> wrapint
    rbigint_obj --> newlong
    
    wrapint --> W_IntObject
    wrapint --> W_SmallLongObject
    newlong --> W_LongObject
```

**Type Selection Logic:**

[pypy/objspace/std/intobject.py:432-448]() shows how `wrapint` chooses the appropriate wrapper:
1. If value fits in native int range → `W_IntObject`
2. If value fits in `r_longlong` → `W_SmallLongObject` (on 32-bit platforms)
3. Otherwise → convert to `rbigint` and create `W_LongObject`

This provides transparent handling of integers that may exceed native int size, with optimized storage for common cases.

**Sources:** [pypy/objspace/std/intobject.py:430-480](), [pypy/objspace/std/longobject.py:1-100]()

## Platform-Specific Considerations

### Platform Detection and Configuration

```mermaid
graph TB
    subgraph "Platform Constants"
        LONG_BIT["LONG_BIT<br/>Native int width<br/>32 or 64 bits"]
        check_support_int128["check_support_int128()<br/>Detect INT128 support"]
        platform_module["platform module<br/>Compilation info"]
    end
    
    subgraph "Integer Configuration"
        config_decision{"INT128<br/>available?"}
        use_128["SHIFT = 63<br/>Use r_ulonglong digits<br/>INT128 for operations"]
        use_64["SHIFT = 31<br/>Use r_uint digits<br/>LONGLONG for operations"]
    end
    
    subgraph "Platform-Specific Types"
        win32_types["Windows:<br/>DWORD, HANDLE<br/>ERROR_CODE"]
        posix_types["POSIX:<br/>pid_t, uid_t, gid_t<br/>mode_t, off_t"]
    end
    
    LONG_BIT --> config_decision
    check_support_int128 --> config_decision
    
    config_decision -->|Yes| use_128
    config_decision -->|No| use_64
    
    platform_module --> win32_types
    platform_module --> posix_types
```

**Platform-Specific Type Sizes:**

| Type | 32-bit Linux | 64-bit Linux | Windows 64-bit |
|------|--------------|--------------|----------------|
| `int` | 32 bits | 32 bits | 32 bits |
| `long` | 32 bits | 64 bits | 32 bits |
| `long long` | 64 bits | 64 bits | 64 bits |
| `size_t` | 32 bits | 64 bits | 64 bits |
| `off_t` | 32/64 bits | 64 bits | 32/64 bits |

The type system adapts to these differences using platform detection at translation time.

**Sources:** [rpython/rlib/rarithmetic.py:38-100](), [rpython/rlib/rbigint.py:15-50]()

### Endianness and Byte Order

[rpython/rlib/rbigint.py:352-463]() implements byte string conversion with explicit endianness:

```mermaid
graph LR
    subgraph "Byte Order"
        big_endian["'big'<br/>Most significant<br/>byte first"]
        little_endian["'little'<br/>Least significant<br/>byte first"]
    end
    
    subgraph "Signedness"
        signed["signed=True<br/>Two's complement<br/>for negatives"]
        unsigned["signed=False<br/>Raises error<br/>for negatives"]
    end
    
    rbigint_obj["rbigint"] --> frombytes["frombytes(s, byteorder, signed)"]
    rbigint_obj --> tobytes["tobytes(nbytes, byteorder, signed)"]
    
    frombytes --> big_endian
    frombytes --> little_endian
    frombytes --> signed
    frombytes --> unsigned
    
    tobytes --> big_endian
    tobytes --> little_endian
    tobytes --> signed
    tobytes --> unsigned
```

This enables serialization to/from binary formats with explicit control over representation.

**Sources:** [rpython/rlib/rbigint.py:352-463]()

## Usage Examples

### Example 1: Overflow-Checked Addition

[pypy/objspace/std/intobject.py:205-214]() demonstrates overflow-checked left shift:
```python
def _lshift(space, a, b):
    if r_uint(b) < LONG_BIT:  # 0 <= b < LONG_BIT
        c = ovfcheck(a << b)
        return wrapint(space, c)
    if b < 0:
        raise oefmt(space.w_ValueError, "negative shift count")
    # b >= LONG_BIT
    if a == 0:
        return wrapint(space, a)
    raise OverflowError
```

### Example 2: Type Conversion with Masking

[rpython/rlib/rposix.py:432-435]() shows masking return values:
```python
def handle_posix_error(name, result):
    result = widen(result)
    if result < 0:
        raise OSError(get_saved_errno(), '%s failed' % name)
    return result
```

### Example 3: rbigint Construction

[rpython/rlib/rbigint.py:225-267]() shows efficient integer construction:
```python
@staticmethod
@jit.elidable
def fromint(intval):
    check_regular_int(intval)
    
    if intval < 0:
        sign = -1
        ival = -r_uint(intval)
        carry = ival >> SHIFT
    elif intval > 0:
        sign = 1
        ival = r_uint(intval)
        carry = 0
    else:
        return NULLRBIGINT
    
    if carry:
        return rbigint([_store_digit(ival & MASK),
                       _store_digit(carry)], sign, 2)
    else:
        return rbigint([_store_digit(ival & MASK)], sign, 1)
```

**Sources:** [pypy/objspace/std/intobject.py:205-235](), [rpython/rlib/rposix.py:430-435](), [rpython/rlib/rbigint.py:223-267]()