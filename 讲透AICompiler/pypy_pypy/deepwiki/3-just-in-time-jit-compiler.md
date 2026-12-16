<!-- source: DeepWiki mcp.deepwiki.com · repo pypy/pypy · page 3 Just-In-Time (JIT) Compiler · fetched 2026-11-17 -->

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

