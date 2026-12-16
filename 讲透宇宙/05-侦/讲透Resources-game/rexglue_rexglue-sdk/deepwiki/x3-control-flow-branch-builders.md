<!-- source: DeepWiki mcp.deepwiki.com · repo rexglue/rexglue-sdk · extra page Control Flow & Branch Builders · fetched 2026-11-16 -->

# Control Flow & Branch Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/codegen/function_graph.h](include/rex/codegen/function_graph.h)
- [include/rex/codegen/function_node.h](include/rex/codegen/function_node.h)
- [src/codegen/builders.h](src/codegen/builders.h)
- [src/codegen/builders/arithmetic.cpp](src/codegen/builders/arithmetic.cpp)
- [src/codegen/builders/builder_context.h](src/codegen/builders/builder_context.h)
- [src/codegen/builders/comparison.cpp](src/codegen/builders/comparison.cpp)
- [src/codegen/builders/context.cpp](src/codegen/builders/context.cpp)
- [src/codegen/builders/control_flow.cpp](src/codegen/builders/control_flow.cpp)
- [src/codegen/builders/floating_point.cpp](src/codegen/builders/floating_point.cpp)
- [src/codegen/builders/helpers.h](src/codegen/builders/helpers.h)
- [src/codegen/builders/logical.cpp](src/codegen/builders/logical.cpp)
- [src/codegen/builders/memory.cpp](src/codegen/builders/memory.cpp)
- [src/codegen/builders/system.cpp](src/codegen/builders/system.cpp)
- [src/codegen/builders/vector.cpp](src/codegen/builders/vector.cpp)
- [src/codegen/function_graph.cpp](src/codegen/function_graph.cpp)
- [src/codegen/instruction_dispatch.cpp](src/codegen/instruction_dispatch.cpp)
- [src/codegen/phase_merge.cpp](src/codegen/phase_merge.cpp)
- [src/codegen/phase_register.cpp](src/codegen/phase_register.cpp)
- [src/codegen/phase_validate.cpp](src/codegen/phase_validate.cpp)

</details>



## Purpose and Scope

This page provides an in-depth technical explanation of the builder functions responsible for translating PowerPC (PPC) control flow instructions into C++ code within the ReXGlue SDK. These builders cover unconditional branches (`b`), function calls (`bl`), returns (`blr`), conditional branches (`beq`, `bne`, etc.), count register branches (`bctr`), decrement counter branches (`bdz`/`bdnz`), and related indirect call constructs. Special handling for jump tables (switch statements) is also detailed. The builders generate appropriate flow control in the recompiled output, such as `goto` labels for internal jumps, direct function calls for calls, and switch-case constructs for jump tables.

For context on instruction dispatch and overall builder architecture, see [Instruction Dispatch System (2.3)](./2.3.md) and [Instruction Builders Overview (2.4)](./2.4.md). For complementary topics like memory instruction builders, see [Memory & Load/Store Builders (2.4.1)](./2.4.1.md).

Sources: [src/codegen/builders/control_flow.cpp:1-107](), [src/codegen/builders.h:160-206](), [src/codegen/instruction_dispatch.cpp:131-163]()

---

## Branch Target Classification

The instruction builders begin by classifying the target of a branch or call instruction to determine the appropriate code generation strategy. The classification distinguishes whether the target is an internal label within the current function, a known function entry point, an import (external function), or an unresolved target.

### Target Classification Method

- The core method used is `FunctionGraph::classifyTarget(target, site, isCall)` where:
  - `target` is the target branch address.
  - `site` is the current instruction address.
  - `isCall` is a boolean indicating whether the instruction is a call (e.g., `bl`) or a branch (e.g., `b`).

The classification returns one of:

- `TargetKind::InternalLabel`: The target is a label inside the current function, not a separate function entry.
- `TargetKind::Function`: The target is a known function entry.
- `TargetKind::Import`: The target is an externally imported function.
- `TargetKind::Unknown`: The target cannot be resolved.

The `isCall` flag changes interpretation:
- When `true`, the current function base is treated as recursive calls.
- When `false`, it is treated as loop back branches.

### Classification to Code Emission Mapping

```mermaid
graph TB
    BranchInsn["Branch Instruction<br>(b, bl, beq, etc.)"]
    ClassifyTarget["FunctionGraph::classifyTarget(target, site, isCall)"]
    
    InternalLabel["TargetKind::InternalLabel"]
    Function["TargetKind::Function"]
    Import["TargetKind::Import"]
    Unknown["TargetKind::Unknown"]
    
    EmitGoto["Emit: goto loc_{\ntarget\n};"]
    EmitCall["Emit: function_name(ctx, base); return;"]
    EmitImport["Emit: __imp__symbol(ctx, base); return;"]
    EmitError["Emit: REX_FATAL(\"Unresolved target\")"]
    
    BranchInsn --> ClassifyTarget
    
    ClassifyTarget --> InternalLabel
    ClassifyTarget --> Function
    ClassifyTarget --> Import
    ClassifyTarget --> Unknown
    
    InternalLabel --> EmitGoto
    Function --> EmitCall
    Import --> EmitImport
    Unknown --> EmitError
```

**Table: Branch Target Classification**

| Target Kind     | Condition                                          | Emitted Code                                     |
|-----------------|--------------------------------------------------|-------------------------------------------------|
| InternalLabel   | Target is inside current function, not a function entry | `goto loc_XXXXXXXX;`                             |
| Function        | Target is a known function entry point            | `function_name(ctx, base); return;`              |
| Import          | Target is an externally imported function         | `__imp__symbol(ctx, base); return;`              |
| Unknown         | Target cannot be resolved                          | `REX_FATAL("Unresolved target ...");`             |

Sources: [src/codegen/builders/control_flow.cpp:27-59](), [src/codegen/builders/control_flow.cpp:70-71]()

---

## Unconditional Branch Instructions

### `build_b` — Unconditional Branch (b)

The `build_b` builder handles unconditional branch instructions (`b`). It classifies the target with `isCall = false`:

- For `InternalLabel` targets (e.g., forward/backward within the function), it emits a C++ `goto` label to jump locally.
- For `Function` or `Import` targets, it treats the branch as a tail call by emitting a direct function call followed by `return`.
- For `Unknown` targets that lie within the current function's address range, it safely emits a local `goto`.
- Otherwise, it logs a warning, emits a fallback call and `return`.

**Code Example:**

```cpp
bool build_b(BuilderContext& ctx) {
  uint32_t target = ctx.insn.operands[0];
  auto kind = ctx.graph().classifyTarget(target, ctx.base, false);
  switch(kind) {
    case TargetKind::InternalLabel:
      ctx.println("\tgoto loc_{:X};", target);
      break;
    case TargetKind::Function:
    case TargetKind::Import:
      ctx.emit_function_call(target);
      ctx.println("\treturn;");
      break;
    case TargetKind::Unknown:
      if (target >= ctx.fn.base() && target < ctx.fn.end()) {
        ctx.println("\tgoto loc_{:X};", target);
      } else {
        REXCODEGEN_WARN("Unresolved b target 0x{:08X} from 0x{:08X}", target, ctx.base);
        ctx.emit_function_call(target);
        ctx.println("\treturn;");
      }
      break;
  }
  return true;
}
```

Sources: [src/codegen/builders/control_flow.cpp:27-59]()

---

### `build_bl` — Branch and Link (bl, call)

The `build_bl` builder implements function call instructions (`bl`). This instruction sets up the Link Register (LR) with the return address (current instruction address + 4) unless disabled in the configuration (`skipLr`).

It classifies the target with `isCall = true`:

- If the target is an internal label, it emits a `goto` to the label (typical position-independent code "PIC" pattern) after setting LR.
- For `Function` and `Import` targets, it emits a direct function call and sets CSR state to unknown because calls can alter floating point control states.
- For unresolved targets, it logs an error and emits fatal error code.

**Code Example:**

```cpp
bool build_bl(BuilderContext& ctx) {
  uint32_t target = ctx.insn.operands[0];
  if (!ctx.config().skipLr)
    ctx.println("\tctx.lr = 0x{:X};", ctx.base + 4);
  auto kind = ctx.graph().classifyTarget(target, ctx.base, true);
  switch(kind) {
    case TargetKind::InternalLabel:
      ctx.println("\tgoto loc_{:X};", target);
      break;
    case TargetKind::Function:
    case TargetKind::Import:
      ctx.emit_function_call(target);
      ctx.csrState = CSRState::Unknown;
      break;
    case TargetKind::Unknown:
      REXCODEGEN_ERROR("Unresolved bl target 0x{:08X} from 0x{:08X}", target, ctx.base);
      ctx.println("\t// ERROR: unresolved bl target 0x{:08X}", target);
      ctx.println("\tREX_FATAL(\"Unresolved call from 0x{:08X} to 0x{:08X}\");", ctx.base, target);
      break;
  }
  return true;
}
```

Sources: [src/codegen/builders/control_flow.cpp:61-92]()

---

### `build_blr` & `build_blrl` — Return and Indirect Calls via LR

- `build_blr()` emits a simple `return;` because return via LR corresponds to function return in C++.

- `build_blrl()` implements an indirect call via the LR register:
  1. Stores current LR in a local.
  2. Updates LR to the next instruction address.
  3. Invokes an indirect call macro `REX_CALL_INDIRECT_FUNC` with the saved LR.
  4. Marks the CSR state unknown due to side effects.

```cpp
bool build_blr(BuilderContext& ctx) {
  ctx.println("\treturn;");
  return true;
}

bool build_blrl(BuilderContext& ctx) {
  ctx.println("\t{{ auto old_lr = ctx.lr;");
  if (!ctx.config().skipLr)
    ctx.println("\tctx.lr = 0x{:X};", ctx.base + 4);
  ctx.println("\tREX_CALL_INDIRECT_FUNC(uint32_t(old_lr)); }}");
  ctx.csrState = CSRState::Unknown;
  return true;
}
```

Sources: [src/codegen/builders/control_flow.cpp:94-107]()

---

## Count Register Branch Instructions and Jump Tables

### `build_bctr` — Branch to Count Register (bctr)

The `bctr` instruction dispatches control flow through the PowerPC Count Register (CTR). It is commonly used for jump tables (switch dispatch) or indirect tail calls.

#### Jump Table Handling

- The builder first tries to acquire the active jump table via `BuilderContext::activeJumpTable`.
- If `activeJumpTable` is null, it scans the current function's jump tables for one matching the current instruction address (`bctrAddress`).

When a jump table is found:

- Emits code in the form:

  ```cpp
  switch(ctx.r(indexRegister).u32) {
  case 0:
      goto loc_XXXXXXXX;
  case 1:
      function_name(ctx, base);
      return;
  default:
      __builtin_trap();
  }
  ```

- The cases correspond to the jump table's target addresses.
- Internal label targets generate local `goto` statements.
- Function or import targets generate direct calls and return.
- The default case traps on out-of-range indices.

When no jump table is found:

- Emits an indirect call thunk via:

  ```cpp
  REX_CALL_INDIRECT_FUNC(ctx.ctr.u32);
  return;
  ```

**Diagram for `bctr` Jump Table Handling:**

```mermaid
graph TB
    BCTR["bctr Instruction"]
    CheckJT["Check activeJumpTable or fn.jumpTables()"]
    
    HasJT["Jump Table Found"]
    NoJT["No Jump Table"]
    
    EmitSwitch["Emit switch(ctx.r(indexRegister).u32) {...}"]
    EmitCases["Emit cases for each target label"]
    EmitDefault["Emit default: __builtin_trap()"]
    
    EmitIndirect["Emit indirect call: REX_CALL_INDIRECT_FUNC(ctx.ctr.u32); return;"]
    
    BCTR --> CheckJT
    CheckJT --> HasJT
    CheckJT --> NoJT
    HasJT --> EmitSwitch --> EmitCases --> EmitDefault
    NoJT --> EmitIndirect
```

Sources: [src/codegen/builders/control_flow.cpp:113-183]()

---

### Other Count Register Branch Instructions

- `build_bctrl()` — Branch and link to CTR: Sets `ctx.lr` and calls indirectly via CTR register pointer, setting CSR state unknown for safety.

- `build_bnectr()` — Conditional branch that calls indirectly via CTR if a condition register bit is not set.

```cpp
bool build_bctrl(BuilderContext& ctx) {
  if (!ctx.config().skipLr)
    ctx.println("\tctx.lr = 0x{:X};", ctx.base + 4);
  ctx.println("\tREX_CALL_INDIRECT_FUNC({}.u32);", ctx.ctr());
  ctx.csrState = CSRState::Unknown;
  return true;
}
```

Sources: [src/codegen/builders/control_flow.cpp:185-199]()

---

## Decrement Counter and Branch Instructions (bdz, bdnz, etc.)

These instructions decrement the CTR and conditionally branch or return based on the counter and condition register bits.

- Examples: `bdz`, `bdnz`, `bdzlr`, `bdnzlr`, `bdnzf`, `bdnzt`.

**Example emitted code for `bdnz`:**

```cpp
--ctx.ctr.u64;
if (ctx.ctr.u32 != 0) goto loc_target;
```

**Example emitted code for `bdnzlr`:**

```cpp
--ctx.ctr.u64;
if (ctx.ctr.u32 != 0) return;
```

**Example emitted code for `bdnzf`:**

```cpp
--ctx.ctr.u64;
if (ctx.ctr.u32 != 0 && !ctx.cr0.lt) goto loc_target;
```

Sources: [src/codegen/builders/control_flow.cpp:205-259]()

---

## Conditional Branch Instructions

Conditional branches test bits in the condition register (`cr`) fields to decide whether to branch.

### Condition Register Fields and Bit Meanings

PowerPC condition register contains 8 fields (`cr0` to `cr7`), each with bits:

| Bit | Name | Meaning                                              |
|------|-------|----------------------------------------------------|
| 0    | lt    | Less than                                           |
| 1    | gt    | Greater than                                        |
| 2    | eq    | Equal                                              |
| 3    | so    | Summary overflow / unordered (floating-point)      |

Bits are accessed in code as e.g. `ctx.cr(0).lt`, `ctx.cr(0).eq` etc.

### Conditional Branch Builder Functions and Conditions

| Instruction | Condition Tested       | Inversion | Builder Function |
|-------------|-----------------------|-----------|------------------|
| `beq`       | `cr0.eq`              | no        | `build_beq`      |
| `bne`       | `cr0.eq`              | yes       | `build_bne`      |
| `beqlr`     | `cr0.eq`              | no        | `build_beqlr`    |
| `bnelr`     | `cr0.eq`              | yes       | `build_bnelr`    |
| `blt`       | `cr0.lt`              | no        | `build_blt`      |
| `bge`       | `cr0.lt`              | yes       | `build_bge`      |
| `bgt`       | `cr0.gt`              | no        | `build_bgt`      |
| `ble`       | `cr0.gt`              | yes       | `build_ble`      |
| `bso`       | `cr0.so`              | no        | `build_bso`      |
| `bns`       | `cr0.so`              | yes       | `build_bns`      |

**Sample emitted code for `beq`:**

```cpp
if (ctx.cr0.eq) goto loc_target;
```

**Sample emitted code for reversed condition (`bne`):**

```cpp
if (!ctx.cr0.eq) {
    function_call(ctx, base);
    return;
}
```

Sources: [src/codegen/builders/control_flow.cpp:262-356](), [src/codegen/builders/helpers.h:46-49]()

---

## CSR State and Call Side Effects

Function calls may modify the floating-point control/status register state (`CSRState`). To conservatively handle this, builder functions mark the CSR state as `Unknown` upon emitting calls and indirect calls. This forces subsequent floating point instructions to emit necessary flush mode management.

Example after call emission:

```cpp
ctx.csrState = CSRState::Unknown;
```

Sources: [src/codegen/builders/control_flow.cpp:82](), [src/codegen/builders/control_flow.cpp:105](), [src/codegen/builders/control_flow.cpp:189]()

---

## Summary Table of Control Flow Builder Functions

| Instruction    | Builder Function | Description                                |
|----------------|------------------|--------------------------------------------|
| `b`            | `build_b()`      | Unconditional branch or tail call          |
| `bl`           | `build_bl()`     | Branch and link (function call)             |
| `blr`          | `build_blr()`    | Return from function                        |
| `blrl`         | `build_blrl()`   | Indirect call via Link Register             |
| `bctr`         | `build_bctr()`   | Jump table dispatch or tail call via CTR    |
| `bctrl`        | `build_bctrl()`  | Indirect call via Count Register            |
| `bnectr`       | `build_bnectr()` | Conditional indirect tail call              |
| `bdz`          | `build_bdz()`    | Decrement CTR, branch if zero               |
| `bdnz`         | `build_bdnz()`   | Decrement CTR, branch if non-zero           |
| Various conditional branches | `build_beq()`, `build_bne()`, etc. | Branch based on CR bit conditions            |

Sources: [src/codegen/instruction_dispatch.cpp:131-163](), [src/codegen/builders.h:160-206](), [src/codegen/builders/control_flow.cpp:27-356]()

---

## Code Data Flow and Key Objects

- **`BuilderContext`**: Central object passed to all builder functions containing:
  - Buffer and API for emitting C++ output code.
  - `insn` (instruction details and operands).
  - `base` (guest instruction address) and raw instruction data.
  - Reference to the `FunctionNode` for the current function.
  - Reference to the `FunctionGraph` for target classification and function lookups.
  - Local variable and register tracking state.
  - CSR flush mode state management.
  - Pointer to `activeJumpTable` if currently generating a jump table block.

- **Branch Target Classification**: `FunctionGraph::classifyTarget()` enables deciding whether to jump to local label, call a function/import, or emit error.

- **Jump Tables**: Represented by `JumpTable` struct containing:
  - `indexRegister`: GPR used as jump table index.
  - `targets`: vector of target addresses.
  - `bctrAddress`: base address of the `bctr` instruction triggering the switch.

- **Emission Helpers**:
  - `emit_function_call(address)`: Emit a direct call to known function/import with appropriate setup.
  - `println()`: Emit a line of code with formatting into output buffer.
  - Register accessor functions `r()`, `cr()`, and others to get properly qualified C++ variable names.

---

## Summary Diagram: Mapping Control Flow Instructions to Builder Functions and Code Emission Paths

```mermaid
graph TD
    PPC_Instruction["PPC Instruction"]
    BuilderContext["BuilderContext"]
    TargetClassification["FunctionGraph::classifyTarget()"]
    JumpTableDetection["Detect Jump Table (activeJumpTable / fn.jumpTables)"]
    CodeEmission["Code Emission Logic"]

    PPC_Instruction --> BuilderContext
    BuilderContext --> TargetClassification
    TargetClassification -->|InternalLabel| CodeEmission_InternalLabel["Emit goto loc_X"]
    TargetClassification -->|Function/Import| CodeEmission_FunctionCall["Emit function/import call & return"]
    TargetClassification -->|Unknown| CodeEmission_Error["Emit REX_FATAL / trap"]

    PPC_Instruction -->|bctr and variants| JumpTableDetection
    JumpTableDetection -->|Found| CodeEmission_Switch["Emit switch-case jump table"]
    JumpTableDetection -->|Not Found| CodeEmission_IndirectCall["Emit indirect call via CTR"]

    CodeEmission_InternalLabel --> CodeEmission
    CodeEmission_FunctionCall --> CodeEmission
    CodeEmission_Error --> CodeEmission
    CodeEmission_Switch --> CodeEmission
    CodeEmission_IndirectCall --> CodeEmission
```

Sources: [src/codegen/builders/control_flow.cpp:1-356](), [src/codegen/builders.h:160-206](), [src/codegen/instruction_dispatch.cpp:131-163]()

---

## Summary Diagram: Natural Language to Code Entities Mapping for Branch Handling

```mermaid
graph LR
    "Unconditional Branch (b)" -->|"Calls"| build_b["build_b() @ control_flow.cpp:27-59"]
    "Function Call (bl)" -->|"Calls"| build_bl["build_bl() @ control_flow.cpp:61-92"]
    "Return (blr)" -->|"Calls"| build_blr["build_blr() @ control_flow.cpp:94-97"]
    "Indirect Call via LR (blrl)" -->|"Calls"| build_blrl["build_blrl() @ control_flow.cpp:99-107"]
    "Branch to Count Register (bctr)" -->|"Calls"| build_bctr["build_bctr() @ control_flow.cpp:113-183"]
    "Indirect Call via CTR (bctrl)" -->|"Calls"| build_bctrl["build_bctrl() @ control_flow.cpp:185-191"]
    "Decrement and Branch (bdz, bdnz)" -->|"Calls"| build_bdz_bdnz["build_bdz(), build_bdnz() @ control_flow.cpp:205-259"]
    "Conditional Branch (beq, bne, blt etc.)" -->|"Calls"| cond_branch_builders["build_beq(), build_bne(), build_blt(), etc. @ control_flow.cpp:262-356"]
```

---

# References and Sources

- Control flow instruction implementations: [src/codegen/builders/control_flow.cpp:1-356]()
- Control flow builder declarations: [src/codegen/builders.h:160-206]()
- Instruction dispatch entries for control flow: [src/codegen/instruction_dispatch.cpp:131-163]()
- Helper functions related to CR bit operations and emission: [src/codegen/builders/helpers.h:46-83]()
- BuilderContext interface and helper methods: [src/codegen/builders/context.cpp:1-211]()
- Overall instruction dispatch system: [src/codegen/instruction_dispatch.cpp:11-61]()

This page provides the complete technical detail on how ReXGlue SDK implements static recompilation for control flow and branch instructions, serving advanced engineers aiming to understand or extend the SDK's code generation pipeline.

---

