<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page IR Conversion to AIL · fetched 2026-11-16 -->

# IR Conversion to AIL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/ailment/__init__.py](angr/ailment/__init__.py)
- [angr/ailment/block.py](angr/ailment/block.py)
- [angr/ailment/block_walker.py](angr/ailment/block_walker.py)
- [angr/ailment/constant.py](angr/ailment/constant.py)
- [angr/ailment/converter_common.py](angr/ailment/converter_common.py)
- [angr/ailment/converter_pcode.py](angr/ailment/converter_pcode.py)
- [angr/ailment/converter_vex.py](angr/ailment/converter_vex.py)
- [angr/ailment/expression.py](angr/ailment/expression.py)
- [angr/ailment/manager.py](angr/ailment/manager.py)
- [angr/ailment/statement.py](angr/ailment/statement.py)
- [angr/ailment/tagged_object.py](angr/ailment/tagged_object.py)
- [angr/ailment/utils.py](angr/ailment/utils.py)
- [angr/analyses/decompiler/optimization_passes/determine_load_sizes.py](angr/analyses/decompiler/optimization_passes/determine_load_sizes.py)
- [angr/engines/vex/heavy/dirty.py](angr/engines/vex/heavy/dirty.py)
- [native/angr/scripts/gen_vexop_names.py](native/angr/scripts/gen_vexop_names.py)
- [native/angr/src/ailment/ail_expr.rs](native/angr/src/ailment/ail_expr.rs)
- [native/angr/src/ailment/ail_stmt.rs](native/angr/src/ailment/ail_stmt.rs)
- [native/angr/src/ailment/block.rs](native/angr/src/ailment/block.rs)
- [native/angr/src/ailment/const_value.rs](native/angr/src/ailment/const_value.rs)
- [native/angr/src/ailment/convert_vex.rs](native/angr/src/ailment/convert_vex.rs)
- [native/angr/src/ailment/manager.rs](native/angr/src/ailment/manager.rs)
- [native/angr/src/ailment/mod.rs](native/angr/src/ailment/mod.rs)
- [native/angr/src/ailment/tags.rs](native/angr/src/ailment/tags.rs)
- [native/angr/src/ailment/vex_ffi.rs](native/angr/src/ailment/vex_ffi.rs)
- [native/angr/src/ailment/vexop.rs](native/angr/src/ailment/vexop.rs)
- [native/angr/src/ailment/vexop_names.rs](native/angr/src/ailment/vexop_names.rs)
- [native/angr/src/automaton/python_bindings.rs](native/angr/src/automaton/python_bindings.rs)
- [tests/ailment/test_expression.py](tests/ailment/test_expression.py)
- [tests/ailment/test_irsb.py](tests/ailment/test_irsb.py)
- [tests/ailment/test_statement_markers.py](tests/ailment/test_statement_markers.py)
- [tests/ailment/test_utils.py](tests/ailment/test_utils.py)

</details>



This page documents the conversion process from low-level intermediate representations (VEX IR and P-code) to AIL (Angr Intermediate Language). For details about AIL's expression and statement types, see [AIL Expressions and Statements](#6.2.1). For information about traversing and transforming AIL structures, see [AIL Block Walker](#6.2.3).

## Purpose and Scope

The IR conversion layer transforms low-level IRs into AIL, which serves as the common intermediate representation for decompilation and analysis. This conversion abstracts away architecture-specific details while preserving program semantics. The system supports two input IR formats:

- **VEX IR**: PyVEX's intermediate representation, used for most architectures.
- **P-code IR**: Ghidra's SLEIGH-based IR, available via `pypcode`.

Both converters produce semantically equivalent AIL blocks that can be processed by the same downstream analyses.

## Conversion Architecture

```mermaid
graph TB
    subgraph "Input IRs"
        VEX["VEX IRSB<br/>pyvex.IRSB"]
        PCode["P-code IRSB<br/>angr.engines.pcode.lifter.IRSB"]
    end
    
    subgraph "Dispatcher"
        IRSBConverter["IRSBConverter.convert"]
    end
    
    subgraph "Manager Context"
        Manager["Manager<br/>- atom_ctr<br/>- ins_addr<br/>- arch<br/>- vex_stmt_idx<br/>- tyenv"]
    end
    
    subgraph "VEX Conversion Path"
        VEXIRSBConverter["VEXIRSBConverter<br/>(Rust-backed)"]
    end
    
    subgraph "P-code Conversion Path"
        PCodeIRSBConverter["PCodeIRSBConverter<br/>(Python)"]
    end
    
    subgraph "Output"
        AILBlock["Block<br/>statements list"]
        AILStmts["Statement Hierarchy<br/>Assignment, Store,<br/>Jump, Call, etc."]
        AILExprs["Expression Hierarchy<br/>Const, Register, Tmp,<br/>BinaryOp, Load, etc."]
    end
    
    VEX -->|isinstance check| IRSBConverter
    PCode -->|isinstance check| IRSBConverter
    
    IRSBConverter -->|VEX path| VEXIRSBConverter
    IRSBConverter -->|P-code path| PCodeIRSBConverter
    
    Manager -.provides context.-> VEXIRSBConverter
    Manager -.provides context.-> PCodeIRSBConverter
    
    VEXIRSBConverter --> AILBlock
    PCodeIRSBConverter --> AILBlock
    
    AILBlock --> AILStmts
    AILStmts --> AILExprs
```

**Conversion Architecture Diagram**

The conversion process follows a two-stage architecture:

1.  **Dispatcher Stage**: `IRSBConverter` examines the input IRSB type and routes it to the appropriate converter [angr/ailment/__init__.py:43-58]().
2.  **Conversion Stage**: Specialized converters (`VEXIRSBConverter` or `PCodeIRSBConverter`) transform IR statements and expressions into AIL.

Sources: [angr/ailment/__init__.py:43-58](), [angr/ailment/converter_vex.py:3-5](), [angr/ailment/converter_pcode.py:86-166]()

## The Manager

The `Manager` class maintains conversion state and provides services during IR transformation:

```mermaid
graph LR
    subgraph "Manager Responsibilities"
        AtomGen["Atom ID Generation<br/>atom_ctr: itertools.count()"]
        InsAddr["Instruction Address<br/>_ins_addr: int"]
        ArchInfo["Architecture Info<br/>arch: archinfo.Arch"]
        VEXState["VEX-Specific State<br/>vex_stmt_idx: int<br/>tyenv: pyvex.IRTypeEnv"]
    end
    
    AtomGen -->|next_atom| Converter
    InsAddr -->|tag expressions| Converter
    ArchInfo -->|register mapping| Converter
    VEXState -->|type info| Converter
    
    Converter["VEXIRSBConverter / PCodeIRSBConverter"] --> AILExprs["AIL Expressions<br/>with unique idx"]
```

**Manager State Management**

| Property | Type | Purpose |
| :--- | :--- | :--- |
| `atom_ctr` | `itertools.count()` | Generates unique IDs for each expression/statement [native/angr/src/ailment/manager.rs:10-11]() |
| `ins_addr` | `int` | Current instruction address being converted [native/angr/src/ailment/manager.rs:12]() |
| `arch` | `archinfo.Arch` | Architecture information for register/memory layout [native/angr/src/ailment/manager.rs:13]() |
| `vex_stmt_idx` | `int` | Current VEX statement index (VEX-specific) [native/angr/src/ailment/manager.rs:14]() |
| `tyenv` | `pyvex.IRTypeEnv` | Type environment for VEX temporaries (VEX-specific) [native/angr/src/ailment/manager.rs:15]() |

The Manager is passed to all conversion functions and used via `manager.next_atom()` to generate unique identifiers [native/angr/src/ailment/manager.rs:20-22](), and `manager.ins_addr` to tag expressions with their originating instruction address.

Sources: [native/angr/src/ailment/manager.rs:1-22]()

## VEX to AIL Conversion

VEX IR conversion is implemented in Rust via `VEXIRSBConverter` [angr/ailment/converter_vex.py:3](). This converter directly interfaces with `libVEX` via FFI to lift VEX IR into AIL, avoiding the overhead of Python `pyvex.IRSB` objects for the common path [native/angr/src/ailment/convert_vex.rs:4-9](). A fallback path exists for converting existing Python `pyvex.IRSB` objects [native/angr/src/ailment/convert_vex.rs:10-11]().

The Rust `VEXIRSBConverter` internally uses a `Conv` struct that implements the `IrReader` trait, abstracting over the C and Python VEX representations [native/angr/src/ailment/convert_vex.rs:217-218](). It iterates through VEX statements, tracking instruction addresses via `IMark` statements [native/angr/src/ailment/convert_vex.rs:400-402](). Each VEX statement is converted to one or more AIL statements.

### VEX Statement Conversion (Rust)

The `Conv` struct handles the conversion of VEX statements to AIL statements [native/angr/src/ailment/convert_vex.rs:398-409]().

| VEX Statement | AIL Statement | Conversion Logic |
| :--- | :--- | :--- |
| `IMark` | (Internal) | Updates current instruction address [native/angr/src/ailment/convert_vex.rs:400-402]() |
| `WrTmp` | `Assignment` | `tmp = expr` → `Assignment(Tmp, expr)` [native/angr/src/ailment/convert_vex.rs:410-415]() |
| `Put` | `Assignment` | `reg = expr` → `Assignment(Register, expr)` [native/angr/src/ailment/convert_vex.rs:416-421]() |
| `Store` | `Store` | `ST(addr) = data` → `Store(addr, data, size, endness)` [native/angr/src/ailment/convert_vex.rs:422-428]() |
| `Exit` | `ConditionalJump` | Conditional branch → `ConditionalJump(guard, dst, None)` [native/angr/src/ailment/convert_vex.rs:429-435]() |
| `LoadG` | `Assignment` | Guarded load → `Assignment(Tmp, Load(guard, alt))` [native/angr/src/ailment/convert_vex.rs:436-443]() |
| `StoreG` | `Store` | Guarded store → `Store(addr, data, guard)` [native/angr/src/ailment/convert_vex.rs:444-450]() |
| `CAS` | `CAS` | Compare-and-swap → `CAS(addr, data, expd, old)` [native/angr/src/ailment/convert_vex.rs:451-460]() |
| `Dirty` | `Assignment` / `DirtyStatement` | Depends on whether result is stored [native/angr/src/ailment/convert_vex.rs:461-468]() |
| Other | `DirtyStatement` | Unknown statement [native/angr/src/ailment/convert_vex.rs:469-471]() |

Sources: [native/angr/src/ailment/convert_vex.rs:398-471]()

### VEX Expression Conversion (Rust)

The `Conv` struct also handles the conversion of VEX expressions to AIL expressions [native/angr/src/ailment/convert_vex.rs:473-600]():

1.  **Temporaries and Registers**: Direct mapping to `Tmp` [native/angr/src/ailment/convert_vex.rs:478-483]() and `Register` [native/angr/src/ailment/convert_vex.rs:484-490]().
2.  **Unary Operations**:
    - Conversions (e.g., `Iop_32Uto64`) → `Convert` [native/angr/src/ailment/convert_vex.rs:500-505]().
    - High-half extractions → Shift right then `Convert` [native/angr/src/ailment/convert_vex.rs:506-511]().
    - Reinterpretations → `Reinterpret` [native/angr/src/ailment/convert_vex.rs:512-517]().
    - Other unary ops → `UnaryOp` [native/angr/src/ailment/convert_vex.rs:518-523]().
3.  **Binary Operations**: Arithmetic and logical operations map to `BinaryOp` [native/angr/src/ailment/convert_vex.rs:524-530](). `DivMod` is split into separate `Div` and `Mod` operations [native/angr/src/ailment/convert_vex.rs:531-540]().
4.  **Ternary Operations**: `Iop_Mux` maps to `ITE` [native/angr/src/ailment/convert_vex.rs:541-546]().
5.  **Constants**: Direct mapping to `Const` [native/angr/src/ailment/convert_vex.rs:547-550]().
6.  **CCalls**: Map to `VEXCCallExpression` [native/angr/src/ailment/convert_vex.rs:551-556]().
7.  **Unsupported**: Map to `DirtyExpression` [native/angr/src/ailment/convert_vex.rs:557-560]().

Rounding modes for floating-point conversions and binary operations are handled specially. If the rounding mode is a constant, it's represented by the `RoundingMode` enum. If it's a temporary (e.g., read from a control register), it's represented as an `Expression` within `RoundingModeOrExpr` [native/angr/src/ailment/ail_expr.rs:83-87](). This allows the decompiler to resolve it later if possible [tests/ailment/test_irsb.py:108-130]().

Sources: [native/angr/src/ailment/convert_vex.rs:473-600](), [native/angr/src/ailment/ail_expr.rs:83-87](), [tests/ailment/test_irsb.py:108-130]()

## P-code to AIL Conversion

P-code conversion is handled by `PCodeIRSBConverter` [angr/ailment/converter_pcode.py:85](). This is a Python-side converter.

### Varnode Mapping

P-code's varnode abstraction maps to AIL expressions based on address space:

| Space | P-code Varnode | AIL Expression | Notes |
| :--- | :--- | :--- | :--- |
| `const` | Constant value | `Const` | Direct value [angr/ailment/converter_pcode.py:255-263]() |
| `register` | Register access | `Register` | Mapped via `arch.translate_register_name` [angr/ailment/converter_pcode.py:282-300]() |
| `unique` | Temporary | `Tmp` | Remapped to write-once SSA form [angr/ailment/converter_pcode.py:265-280]() |
| `ram`/`mem` | Memory access | `Load` or `Store` | Depends on context [angr/ailment/converter_pcode.py:302-315]() |

Sources: [angr/ailment/converter_pcode.py:246-342]()

### Operation Mapping

P-code opcodes map to AIL operations using `opcode_to_generic_name` [angr/ailment/converter_pcode.py:20-82]().

- **Arithmetic**: `INT_ADD` → `Add`, `INT_SUB` → `Sub`, `INT_MULT` → `Mul`, `INT_DIV` → `Div`.
- **Logical**: `INT_AND` → `And`, `INT_OR` → `Or`, `INT_XOR` → `Xor`.
- **Comparison**: `INT_EQUAL` → `CmpEQ`, `INT_SLESS` → `CmpLTs` (signed), `INT_LESS` → `CmpLT` (unsigned).

Sources: [angr/ailment/converter_pcode.py:21-83](), [angr/ailment/converter_pcode.py:208-244]()

## Expression and Statement Tagging

Both converters tag AIL objects with metadata. AIL expressions and statements are `angr.rustylib.ailment.Expression` and `angr.rustylib.ailment.Statement` respectively [angr/ailment/expression.py:1-2](), [angr/ailment/statement.py:1-2](). These are Rust pyclasses that wrap `AilExpression` and `AilStatement` enums [native/angr/src/ailment/ail_expr.rs:1-2](), [native/angr/src/ailment/ail_stmt.rs:1-2](). They carry a shared header `ExprHeader` or `StmtHeader` which includes `idx` and `tags` [native/angr/src/ailment/ail_expr.rs:45-51](), [native/angr/src/ailment/ail_stmt.rs:45-51]().

| Tag | Type | Purpose |
| :--- | :--- | :--- |
| `idx` | `i64` | Unique identifier from `manager.next_atom()` [native/angr/src/ailment/ail_expr.rs:46]() |
| `ins_addr` | `int` | Machine code instruction address [angr/ailment/tagged_object.py:29]() |
| `vex_block_addr` | `int` | VEX block address (VEX only) [angr/ailment/tagged_object.py:36]() |
| `vex_stmt_idx` | `int` | Statement index within VEX block (VEX only) [angr/ailment/tagged_object.py:37]() |
| `reg_name` | `str` | Human-readable register name [angr/ailment/tagged_object.py:33]() |

Sources: [angr/ailment/expression.py:1-2](), [angr/ailment/statement.py:1-2](), [native/angr/src/ailment/ail_expr.rs:45-51](), [native/angr/src/ailment/ail_stmt.rs:45-51](), [angr/ailment/tagged_object.py:1-62](), [native/angr/src/ailment/convert_vex.rs:484-490]()

## Conversion Entry Points

### IRSBConverter Dispatcher

The main entry point automatically selects the appropriate converter based on the input IRSB type [angr/ailment/__init__.py:43-58]().

```python
# From angr/ailment/__init__.py
class IRSBConverter(Converter):
    @staticmethod
    def convert(irsb, manager):
        if "pcode" in available_converters and isinstance(irsb, pcode.lifter.IRSB):
            return PCodeIRSBConverter.convert(irsb, manager)
        if "vex" in available_converters and isinstance(irsb, pyvex.IRSB):
            return VEXIRSBConverter.convert(irsb, manager)
```

Sources: [angr/ailment/__init__.py:43-58]()

## Error Handling

Converters handle unsupported operations by returning `DirtyExpression` or `DirtyStatement` instead of crashing. In the Rust `VEXIRSBConverter`, `ConvErr::Unsupported` is used to signal an unsupported operation, which is then caught and converted into a `DirtyExpression` [native/angr/src/ailment/convert_vex.rs:37-42](), [native/angr/src/ailment/convert_vex.rs:557-560]().

```python
# Example VEX error handling in VEXExprConverter.convert (Python-side equivalent for conceptual understanding)
try:
    return func(expr, manager)
except UnsupportedIROpError: # This is now handled in Rust
    log.warning("VEXExprConverter: Unsupported IROp %s.", expr.op)
    return DirtyExpression(
        manager.next_atom(),
        f"unsupported_{expr.op}",
        [],
        bits=expr.result_size(manager.tyenv),
        ins_addr=manager.ins_addr,
        vex_block_addr=manager.block_addr,
        vex_stmt_idx=manager.vex_stmt_idx,
    )
```

Sources: [native/angr/src/ailment/convert_vex.rs:37-42](), [native/angr/src/ailment/convert_vex.rs:557-560]()

---

