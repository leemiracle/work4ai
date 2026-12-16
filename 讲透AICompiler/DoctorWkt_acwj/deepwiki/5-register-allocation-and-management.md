<!-- source: DeepWiki mcp.deepwiki.com · repo DoctorWkt/acwj · page 5 Register Allocation and Management · fetched 2026-11-17 -->

# Register Allocation and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [37_Switch/cgn.c](37_Switch/cgn.c)
- [38_Dangling_Else/cgn.c](38_Dangling_Else/cgn.c)
- [39_Var_Initialisation_pt1/cgn.c](39_Var_Initialisation_pt1/cgn.c)
- [40_Var_Initialisation_pt2/Makefile](40_Var_Initialisation_pt2/Makefile)
- [40_Var_Initialisation_pt2/cgn.c](40_Var_Initialisation_pt2/cgn.c)
- [40_Var_Initialisation_pt2/defs.h](40_Var_Initialisation_pt2/defs.h)
- [40_Var_Initialisation_pt2/tests/runtestsn](40_Var_Initialisation_pt2/tests/runtestsn)
- [57_Mop_up_pt3/Makefile](57_Mop_up_pt3/Makefile)
- [57_Mop_up_pt3/cgn.c](57_Mop_up_pt3/cgn.c)
- [57_Mop_up_pt3/defs.h](57_Mop_up_pt3/defs.h)
- [57_Mop_up_pt3/tests/nasmext.inc](57_Mop_up_pt3/tests/nasmext.inc)
- [57_Mop_up_pt3/tests/runtestsn](57_Mop_up_pt3/tests/runtestsn)
- [62_Cleanup/cgn.c](62_Cleanup/cgn.c)
- [62_Cleanup/defs.h](62_Cleanup/defs.h)
- [62_Cleanup/main.c](62_Cleanup/main.c)

</details>



This page documents the register allocation and stack frame management system used in the compiler. It covers how registers are allocated, freed, and spilled during code generation, as well as how stack frames are constructed for functions.

## Overview

The register allocator is a critical component that determines which CPU registers to use for operations during code generation. The compiler implements a simple allocator with register spilling capabilities for the x86-64 architecture, managing a fixed set of registers used for expression evaluation, function parameters, and temporary storage.

```mermaid
flowchart TB
    subgraph "Register Management System"
        direction LR
        RegAlloc["Register Allocation\ncgallocreg()"]
        RegFree["Register Freeing\ncgfreereg()"]
        RegSpill["Register Spilling\npushreg(), popreg()"]
        
        RegAlloc --> RegFree
        RegAlloc --> RegSpill
        RegSpill --> RegFree
    end
    
    subgraph "Stack Frame Management"
        LocalVars["Local Variables\nnewlocaloffset()"]
        StackAlign["Stack Alignment\nlocalOffset, stackOffset"]
        Params["Parameter Management\nst_posn tracking"]
        
        LocalVars --> StackAlign
        Params --> StackAlign
    end
    
    CodeGen["Code Generation\ngenAST()"] --> RegAlloc
    RegFree --> CodeGen
    StackAlign --> CodeGen
```

Sources: [62_Cleanup/cgn.c:142-197](), [62_Cleanup/cgn.c:15-21](), [62_Cleanup/cgn.c:118-124](), [62_Cleanup/cgn.c:252-295]()

## Register Set

The compiler divides the x86-64 registers into distinct categories:

```mermaid
classDiagram
    class "Register Types" {
        +General Purpose Registers
        +Parameter Registers
        +Register Size Variants
    }
    
    class "General Purpose Registers" {
        +r10 (index 0)
        +r11 (index 1)
        +r12 (index 2)
        +r13 (index 3)
    }
    
    class "Parameter Registers" {
        +rdi (1st param)
        +rsi (2nd param)
        +rdx (3rd param)
        +rcx (4th param)
        +r8 (5th param)
        +r9 (6th param)
    }
    
    class "Register Size Variants" {
        +64-bit (e.g., r10)
        +32-bit (e.g., r10d)
        +8-bit (e.g., r10b)
    }
    
    "Register Types" --> "General Purpose Registers"
    "Register Types" --> "Parameter Registers"
    "Register Types" --> "Register Size Variants"
```

* **Free Registers**: The compiler designates four registers (r10-r13) for general expression evaluation 
* **Parameter Registers**: Six registers (rdi, rsi, rdx, rcx, r8, r9) are used for function parameters
* **Size Variants**: The compiler maintains separate register lists for different operand sizes:
  * 64-bit registers (e.g., r10)
  * 32-bit registers (e.g., r10d)
  * 8-bit registers (e.g., r10b)

This organization allows the compiler to generate appropriate assembly instructions based on the data type being manipulated.

Sources: [62_Cleanup/cgn.c:12-32]()

## Register Allocation Strategy

The compiler uses a straightforward register allocation strategy:

1. Track free registers using a bit vector (`freereg[]`)
2. Allocate the first available register when needed
3. When registers run out, spill them to the stack
4. When registers are freed, restore spilled registers if needed

```mermaid
flowchart TD
    Start["Request Register"] --> Available{"Any\nfree registers?"}
    Available -->|"Yes"| FindReg["Find first free register"]
    Available -->|"No"| SpillReg["Spill a register to stack"]
    
    FindReg --> MarkUsed["Mark register as used"]
    SpillReg --> CycleReg["Cycle through registers\nusing modulo counter"]
    CycleReg --> PushStack["Push register to stack"]
    PushStack --> ReturnSpilled["Return spilled register"]
    
    MarkUsed --> ReturnReg["Return register"]
    ReturnSpilled --> ReturnReg
    
    ReturnReg --> Later["... Later ..."]
    Later --> FreeReg["Free register"]
    
    FreeReg --> WasSpilled{"Was a register\nspilled?"}
    WasSpilled -->|"Yes"| Unspill["Pop previously\nspilled register"]
    WasSpilled -->|"No"| MarkFree["Mark register\nas free"]
```

### Register Allocation

The `cgallocreg()` function allocates registers:

1. Scans the `freereg[]` array for an available register
2. If found, marks it as used and returns it
3. If no registers are available, spills a register to the stack using `pushreg()`
4. Returns the spilled register for use

### Register Freeing

The `cgfreereg()` function returns registers to the free pool:

1. Verifies the register wasn't already freed
2. If registers were previously spilled, pops a register from the stack
3. Otherwise, marks the register as free in the `freereg[]` array

### Register Spilling

When all registers are in use, the compiler implements a spilling mechanism:

1. Uses a rotating counter (`spillreg`) to determine which register to spill
2. Pushes the register value to the stack
3. When a register is freed later, restores the value from the stack

Sources: [62_Cleanup/cgn.c:142-197](), [62_Cleanup/cgn.c:134-140](), [62_Cleanup/cgn.c:199-213]()

## Stack Frame Management

The compiler manages stack frames for function calls, tracking local variables and parameters.

```mermaid
flowchart TB
    subgraph "Stack Frame Layout"
        direction TB
        HigherAddr["Higher Addresses"]
        CallerBP["Caller's Base Pointer"]
        ReturnAddr["Return Address"]
        SavedBP["Saved Base Pointer (rbp)"]
        ParamsOnStack["Parameters > 6\n(if any)"]
        LocalVars["Local Variables\n(negative offsets from rbp)"]
        ParamRegs["Parameters 1-6\n(stored in local space)"]
        Alignment["16-byte Boundary Alignment"]
        LowerAddr["Lower Addresses"]
        
        HigherAddr --> CallerBP
        CallerBP --> ReturnAddr
        ReturnAddr --> SavedBP
        SavedBP --> ParamsOnStack
        ParamsOnStack --> LocalVars
        LocalVars --> ParamRegs
        ParamRegs --> Alignment
        Alignment --> LowerAddr
    end
```

### Local Variable Allocation

The compiler tracks the position of local variables relative to the base pointer (rbp):

1. Maintains a running offset (`localOffset`) for the next local variable
2. Allocates space for each local variable with `newlocaloffset()`
3. Returns the negative offset from rbp for stack access

### Function Parameters

Parameters are managed differently based on their position:

1. First six parameters arrive in registers (rdi, rsi, rdx, rcx, r8, r9)
2. The compiler copies these parameters to local variable slots
3. Additional parameters (>6) are already on the stack in the caller's frame
4. Parameter positions are tracked in the symbol table's `st_posn` field

### Stack Alignment

The compiler maintains 16-byte stack alignment as required by the x86-64 ABI:

1. Calculates total space needed for locals and parameters
2. Rounds up to ensure 16-byte alignment: `stackOffset = (localOffset + 15) & ~15`
3. Adjusts the stack pointer (rsp) accordingly

Sources: [62_Cleanup/cgn.c:118-131](), [62_Cleanup/cgn.c:252-295](), [62_Cleanup/cgn.c:579-593]()

## Function Calling Conventions

The compiler follows the System V AMD64 ABI for function calls.

### Parameter Passing

Parameters are passed according to the x86-64 calling convention:

1. First six integer parameters go in registers (rdi, rsi, rdx, rcx, r8, r9)
2. Additional parameters are pushed onto the stack
3. The `cgcopyarg()` function handles this parameter placement

```mermaid
sequenceDiagram
    participant Caller
    participant Callee
    participant Stack
    
    Note over Caller: Prepare function call
    
    loop For each argument (1-6)
        Caller->>Caller: Place in appropriate register<br>(rdi, rsi, rdx, rcx, r8, r9)
    end
    
    loop For each argument (>6)
        Caller->>Stack: Push onto stack
    end
    
    Caller->>Callee: call function
    
    Note over Callee: Function prologue
    Callee->>Stack: push rbp
    Callee->>Stack: mov rbp, rsp
    
    loop For each parameter (1-6)
        Callee->>Stack: Store register value to local stack slot
    end
    
    Note over Callee: Function body
    Callee->>Caller: Return value in rax
```

### Function Preamble and Postamble

The compiler generates standard function entry and exit code:

#### Function Preamble (`cgfuncpreamble`):

1. Saves the base pointer: `push rbp`
2. Sets up a new stack frame: `mov rbp, rsp`
3. Copies register parameters to stack slots
4. Allocates space for local variables
5. Aligns the stack pointer to a 16-byte boundary

#### Function Postamble (`cgfuncpostamble`):

1. Restores the stack pointer: `add rsp, stackOffset`
2. Restores the base pointer: `pop rbp`
3. Returns to the caller: `ret`
4. Frees all registers

### Spilling Registers During Calls

When making function calls, the compiler must preserve registers:

1. The `cgcall()` function handles function calls
2. After a call, registers are unspilled using `cgunspillregs()`
3. The return value from the function is copied from `rax` to a new register

Sources: [62_Cleanup/cgn.c:252-302](), [62_Cleanup/cgn.c:552-572](), [62_Cleanup/cgn.c:579-593]()

## Register Usage in Code Generation

The register allocator plays a central role in code generation:

1. The generic AST code generator requests registers for expressions
2. Operations typically:
   - Allocate registers for operands
   - Perform operations using those registers
   - Free registers when no longer needed
3. Binary operations often free the second operand's register and return the first

### Example: Addition Operation

```mermaid
flowchart TD
    AST["Evaluate a + b"] --> EvalLeft["Evaluate left operand\nallocate register r1"]
    EvalLeft --> EvalRight["Evaluate right operand\nallocate register r2"]
    EvalRight --> GenAdd["Generate add instruction\nadd r1, r2"]
    GenAdd --> FreeReg["Free register r2"]
    FreeReg --> ReturnReg["Return register r1\ncontaining result"]
```

The `cgadd()` function demonstrates this pattern:

```c
// Add two registers together and return
// the number of the register with the result
int cgadd(int r1, int r2) {
  fprintf(Outfile, "\tadd\t%s, %s\n", reglist[r1], reglist[r2]);
  cgfreereg(r2);
  return (r1);
}
```

This pattern is followed by most binary operations, ensuring efficient register usage.

Sources: [62_Cleanup/cgn.c:428-442](), [62_Cleanup/cgn.c:142-162]()

## Integration with Type System

The register allocator works with the compiler's type system to handle different data sizes:

1. `cgprimsize()` determines the size of primitive types
2. Different register lists (64-bit, 32-bit, 8-bit) are used based on types
3. Load and store operations use appropriate registers based on data sizes

Example of type-aware register usage in `cgstorlocal()`:

```c
// Store a register's value into a local variable
int cgstorlocal(int r, struct symtable *sym) {
  if (cgprimsize(sym->type) == 8) {
    fprintf(Outfile, "\tmov\tqword\t[rbp+%d], %s\n", sym->st_posn,
            reglist[r]);
  } else
  switch (sym->type) {
    case P_CHAR:
      fprintf(Outfile, "\tmov\tbyte\t[rbp+%d], %s\n", sym->st_posn,
              breglist[r]);
      break;
    case P_INT:
      fprintf(Outfile, "\tmov\tdword\t[rbp+%d], %s\n", sym->st_posn,
              dreglist[r]);
      break;
    default:
      fatald("Bad type in cgstorlocal:", sym->type);
  }
  return (r);
}
```

This ensures appropriate assembly code is generated for different data types.

Sources: [62_Cleanup/cgn.c:74-92](), [62_Cleanup/cgn.c:57-71]()

## Conclusion

The register allocation system in this compiler provides efficient management of CPU registers during code generation. The key features include:

1. Management of a fixed set of registers for various purposes
2. Simple allocation strategy with register spilling capability
3. Stack frame management for functions and local variables
4. Support for x86-64 calling conventions
5. Integration with the type system for appropriate register usage

While not implementing advanced techniques like graph coloring or linear scan allocation, this system provides a straightforward and effective approach to register management that is sufficient for the compiler's needs.

Sources: [62_Cleanup/cgn.c:1-907]()

---

