<!-- source: DeepWiki mcp.deepwiki.com · repo pypy/pypy · extra page Integer Bound Analysis and Rewrite Rules · fetched 2026-11-17 -->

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

