<!-- source: DeepWiki mcp.deepwiki.com · repo ziglang/zig · page 2 Compiler Pipeline · fetched 2026-11-17 -->

# Compiler Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/zig/Ast.zig](lib/std/zig/Ast.zig)
- [lib/std/zig/AstGen.zig](lib/std/zig/AstGen.zig)
- [lib/std/zig/AstRlAnnotate.zig](lib/std/zig/AstRlAnnotate.zig)
- [lib/std/zig/BuiltinFn.zig](lib/std/zig/BuiltinFn.zig)
- [lib/std/zig/Parse.zig](lib/std/zig/Parse.zig)
- [lib/std/zig/Zir.zig](lib/std/zig/Zir.zig)
- [lib/std/zig/parser_test.zig](lib/std/zig/parser_test.zig)
- [lib/std/zig/tokenizer.zig](lib/std/zig/tokenizer.zig)
- [src/Air.zig](src/Air.zig)
- [src/Compilation.zig](src/Compilation.zig)
- [src/InternPool.zig](src/InternPool.zig)
- [src/Sema.zig](src/Sema.zig)
- [src/Type.zig](src/Type.zig)
- [src/Value.zig](src/Value.zig)
- [src/Zcu.zig](src/Zcu.zig)
- [src/Zcu/PerThread.zig](src/Zcu/PerThread.zig)
- [src/codegen.zig](src/codegen.zig)
- [src/codegen/c.zig](src/codegen/c.zig)
- [src/codegen/c/Type.zig](src/codegen/c/Type.zig)
- [src/codegen/llvm.zig](src/codegen/llvm.zig)
- [src/link.zig](src/link.zig)
- [src/link/Coff.zig](src/link/Coff.zig)
- [src/link/Dwarf.zig](src/link/Dwarf.zig)
- [src/link/Elf.zig](src/link/Elf.zig)
- [src/link/Elf/Archive.zig](src/link/Elf/Archive.zig)
- [src/link/Elf/Atom.zig](src/link/Elf/Atom.zig)
- [src/link/Elf/LinkerDefined.zig](src/link/Elf/LinkerDefined.zig)
- [src/link/Elf/Object.zig](src/link/Elf/Object.zig)
- [src/link/Elf/SharedObject.zig](src/link/Elf/SharedObject.zig)
- [src/link/Elf/Symbol.zig](src/link/Elf/Symbol.zig)
- [src/link/Elf/ZigObject.zig](src/link/Elf/ZigObject.zig)
- [src/link/Elf/eh_frame.zig](src/link/Elf/eh_frame.zig)
- [src/link/Elf/file.zig](src/link/Elf/file.zig)
- [src/link/Elf/relocatable.zig](src/link/Elf/relocatable.zig)
- [src/link/Elf/synthetic_sections.zig](src/link/Elf/synthetic_sections.zig)
- [src/link/MachO.zig](src/link/MachO.zig)
- [src/link/Wasm.zig](src/link/Wasm.zig)
- [src/main.zig](src/main.zig)
- [src/print_value.zig](src/print_value.zig)
- [src/print_zir.zig](src/print_zir.zig)
- [src/register_manager.zig](src/register_manager.zig)
- [test/behavior.zig](test/behavior.zig)
- [test/behavior/x86_64.zig](test/behavior/x86_64.zig)
- [test/behavior/x86_64/build.zig](test/behavior/x86_64/build.zig)
- [test/behavior/x86_64/math.zig](test/behavior/x86_64/math.zig)

</details>



The Zig compiler transforms source code through multiple stages with distinct intermediate representations (IRs). The primary pipeline stages are: Frontend Processing → AST Generation → ZIR Generation → Semantic Analysis → AIR Generation → Code Generation → Linking.

## Pipeline Overview

The Zig compiler transforms source code through a series of intermediate representations (IRs), each progressively lower-level and more typed than the previous:

**Complete Compilation Pipeline**

```mermaid
graph TB
    Source["Source: [:0]const u8"] --> Tokenizer["std.zig.Tokenizer"]
    Tokenizer --> Parser["std.zig.Parse"]
    Parser --> AST["std.zig.Ast<br/>nodes, tokens"]
    
    AST --> AstGen["std.zig.AstGen"]
    AstGen --> ZIR["std.zig.Zir<br/>Untyped IR<br/>~400 instruction types"]
    
    ZIR --> Sema["Sema.zig"]
    Sema --> AIR["Air.zig<br/>Typed IR<br/>~200 instruction types"]
    
    AIR --> Liveness["Air.Liveness"]
    Liveness --> CodegenDispatch["codegen.generateFunction()"]
    
    CodegenDispatch --> BackendSwitch{"target_util.zigBackend()"}
    
    BackendSwitch -->|"use_llvm=true"| LLVMGen["codegen/llvm.zig<br/>Object.generate()<br/>LLVM IR"]
    BackendSwitch -->|"stage2_c"| CGen["codegen/c.zig<br/>generate()<br/>Mir (C source)"]
    BackendSwitch -->|"stage2_x86_64"| X86Gen["codegen/x86_64/CodeGen.zig<br/>generate()<br/>Mir (x86_64)"]
    BackendSwitch -->|"stage2_aarch64"| AArch64Gen["codegen/aarch64.zig<br/>generate()<br/>Mir (aarch64)"]
    BackendSwitch -->|"stage2_wasm"| WasmGen["codegen/wasm/CodeGen.zig<br/>generate()<br/>Mir (wasm)"]
    BackendSwitch -->|"stage2_riscv64"| RiscvGen["codegen/riscv64/CodeGen.zig<br/>generate()<br/>Mir (riscv64)"]
    
    LLVMGen --> AnyMir["AnyMir union<br/>(except LLVM)"]
    CGen --> AnyMir
    X86Gen --> AnyMir
    AArch64Gen --> AnyMir
    WasmGen --> AnyMir
    RiscvGen --> AnyMir
    
    AnyMir --> EmitFunction["codegen.emitFunction()"]
    EmitFunction --> ObjectCode["Object Code Bytes"]
    LLVMGen --> LLVMEmit["LLVM emit()"]
    LLVMEmit --> ObjectCode
    
    ObjectCode --> LinkFile["link.File<br/>(Elf/MachO/Coff/Wasm)"]
    LinkFile --> Binary["Final Binary"]
```

**Pipeline Stages Summary**

| Stage | Input Type | Output Type | Key Module | Function |
|-------|------------|-------------|------------|----------|
| Tokenization | `[:0]const u8` | `Token` stream | `std.zig.Tokenizer` | Lexical analysis |
| Parsing | `Token` stream | `std.zig.Ast` | `std.zig.Parse` | Syntax analysis |
| AstGen | `std.zig.Ast` | `std.zig.Zir` | `std.zig.AstGen` | IR generation |
| Sema | `std.zig.Zir` | `Air` | `Sema.zig` | Type checking, comptime |
| Liveness | `Air` | `Air.Liveness` | `Air/Liveness.zig` | Lifetime analysis |
| CodeGen | `Air` + `Liveness` | `AnyMir` or LLVM IR | `codegen.zig` | Backend code generation |
| Emit | Backend MIR | Object bytes | `codegen.emitFunction()` | Machine code emission |
| Link | Object files | Executable | `link.File` | Linking and relocation |

**Sources:** [src/Sema.zig:1-40](), [lib/std/zig/AstGen.zig:1-20](), [src/Air.zig:1-27](), [src/codegen.zig:136-189](), [src/Compilation.zig:1-50](), [lib/std/zig/Ast.zig:1-50](), [lib/std/zig/tokenizer.zig:1-50]()

## Frontend Processing

The frontend converts source bytes into a structured `std.zig.Ast` representation through tokenization and parsing.

### Tokenization

**Tokenizer Architecture**

```mermaid
graph TB
    Source["source: [:0]const u8"] --> Tokenizer["std.zig.Tokenizer"]
    Tokenizer --> State["index: usize<br/>pending_invalid_token: ?Token"]
    State --> Next["next() Token"]
    
    Next --> TokenStruct["Token"]
    TokenStruct --> Tag["tag: Token.Tag"]
    TokenStruct --> Loc["loc: {start, end}"]
    
    Tag --> Keywords["keyword_fn<br/>keyword_const<br/>keyword_var"]
    Tag --> Operators["plus, minus<br/>equal_equal<br/>ampersand"]
    Tag --> Structural["l_brace, r_brace<br/>semicolon<br/>eof"]
```

The tokenizer produces a flat sequence of tokens stored in `Ast.tokens` (a `MultiArrayList`). Each token contains:
- `tag: Token.Tag` - Token type from ~100 tag types
- `loc.start: u32` - Byte offset where token starts
- `loc.end: u32` - Byte offset where token ends

**Sources:** [lib/std/zig/Ast.zig:1-100]()

### Parsing

**Parser State Management**

```mermaid
graph TB
    Parse["std.zig.Parse"] --> Fields["Key Fields"]
    Fields --> Tokens["tokens: TokenList.Slice"]
    Fields --> TokI["tok_i: TokenIndex"]
    Fields --> Nodes["nodes: NodeList"]
    Fields --> Extra["extra_data: []u32"]
    
    Parse --> Methods["Parsing Methods"]
    Methods --> ParseRoot["parseRoot()"]
    Methods --> ParseFn["parseFnProto()"]
    Methods --> ParseExpr["parseExpr()"]
    
    Nodes --> NodeStructure["Ast.Node"]
    NodeStructure --> NodeTag["tag: Node.Tag"]
    NodeStructure --> MainToken["main_token: TokenIndex"]
    NodeStructure --> NodeData["data: {lhs, rhs}"]
```

**Ast.Node Structure**

Each node in the AST has this structure:

| Field | Type | Purpose |
|-------|------|---------|
| `tag` | `Node.Tag` | Node type (fn_decl, block, call, etc) |
| `main_token` | `TokenIndex` | Primary token for this node |
| `data.lhs` | `u32` | Left child node index or extra_data index |
| `data.rhs` | `u32` | Right child node index or extra_data index |

The parser uses recursive descent. When nodes need more than two children, `lhs` or `rhs` point into `extra_data` array instead of directly referencing child nodes. This allows the node structure to remain fixed-size while supporting arbitrary complexity.

**Sources:** [lib/std/zig/Ast.zig:1-200](), [lib/std/zig/Parse.zig:1-100]()

## AST to ZIR Generation

`AstGen` transforms the Abstract Syntax Tree into untyped Zig Intermediate Representation (ZIR). This process involves two key phases: result location analysis and instruction generation.

### Result Location Analysis

**AstRlAnnotate Pass**

```mermaid
graph TB
    AST["std.zig.Ast"] --> RlAnnotate["AstRlAnnotate.annotate()"]
    RlAnnotate --> Analyze["Traverse AST nodes"]
    
    Analyze --> CheckNodes["Check node types"]
    CheckNodes --> IfNode["if_simple<br/>if_full"]
    CheckNodes --> BlockNode["labeled_block"]
    CheckNodes --> SwitchNode["switch_simple<br/>switch_full"]
    CheckNodes --> WhileNode["while_simple<br/>while_full"]
    
    IfNode --> Decision{"Needs RL?"}
    BlockNode --> Decision
    SwitchNode --> Decision
    WhileNode --> Decision
    
    Decision -->|Yes| Mark["nodes_need_rl.put(node_idx)"]
    Decision -->|No| Continue["Continue traversal"]
    
    Mark --> Output["RlNeededSet<br/>AutoHashMapUnmanaged"]
```

`AstRlAnnotate` determines which AST nodes require result locations (RL) - pointers for in-place initialization. Nodes are marked in `nodes_need_rl` when they contain control flow that passes values through non-trivial paths (e.g., an `if` with different types in branches that need coercion).

**Sources:** [lib/std/zig/AstGen.zig:1-50]()

### AstGen: Instruction Generation

**AstGen Core Structure**

```mermaid
graph TB
    AstGen["AstGen"] --> State["State Fields"]
    State --> Tree["tree: *const Ast"]
    State --> NodesNeedRl["nodes_need_rl:<br/>*const RlNeededSet"]
    State --> Instructions["instructions:<br/>MultiArrayList(Zir.Inst)"]
    State --> Extra["extra:<br/>ArrayListUnmanaged(u32)"]
    State --> StringBytes["string_bytes:<br/>ArrayListUnmanaged(u8)"]
    
    AstGen --> Context["Context Fields"]
    Context --> FnBlock["fn_block: ?*GenZir"]
    Context --> FnRetTy["fn_ret_ty: Zir.Inst.Ref"]
    Context --> Scratch["scratch: ArenaAllocator"]
    
    AstGen --> Generation["Code Generation"]
    Generation --> GenNode["genNode()"]
    Generation --> GenDecl["genDecl()"]
    Generation --> GenExpr["expr()"]
```

**Zir.Inst Structure**

```mermaid
graph LR
    ZirInst["Zir.Inst"] --> Tag["tag: Inst.Tag"]
    Tag --> Examples["declaration<br/>fn_decl<br/>block<br/>add<br/>cmp_eq"]
    
    ZirInst --> Data["data: Inst.Data"]
    Data --> Variants["un_node<br/>bin<br/>pl_node<br/>pl_tok"]
    
    Variants --> UnNode["un_node:<br/>{operand, node}"]
    Variants --> Bin["bin:<br/>{lhs, rhs, node}"]
    Variants --> PlNode["pl_node:<br/>{payload_index, node}"]
```

**Key AstGen Fields**

| Field | Type | Purpose |
|-------|------|---------|
| `tree` | `*const Ast` | Source AST being analyzed |
| `nodes_need_rl` | `*const RlNeededSet` | Nodes requiring result locations |
| `instructions` | `MultiArrayList(Zir.Inst)` | Generated ZIR instructions |
| `extra` | `ArrayListUnmanaged(u32)` | Variable-length payload data |
| `string_bytes` | `ArrayListUnmanaged(u8)` | String literal storage |
| `fn_block` | `?*GenZir` | Current function scope context |

ZIR is **untyped** - types are not yet resolved. Instructions reference each other via `Zir.Inst.Ref`, which encodes either:
- A direct instruction index
- Special constants (`.none`, `.void_value`, `.bool_true`, `.bool_false`)

**Sources:** [lib/std/zig/AstGen.zig:1-200](), [lib/std/zig/Zir.zig:1-100]()

## Semantic Analysis (Sema)

`Sema.zig` is the heart of the Zig compiler, transforming untyped ZIR into typed AIR through type checking, comptime evaluation, and safety check generation.

### Sema Structure

**Sema Core Components**

```mermaid
graph TB
    Sema["Sema"] --> CompilationState["Compilation Context"]
    CompilationState --> PT["pt: Zcu.PerThread"]
    CompilationState --> GPA["gpa: Allocator"]
    CompilationState --> Arena["arena: Allocator"]
    
    Sema --> InputOutput["Input/Output"]
    InputOutput --> Code["code: Zir"]
    InputOutput --> AirInstructions["air_instructions:<br/>MultiArrayList(Air.Inst)"]
    InputOutput --> AirExtra["air_extra:<br/>ArrayList(u32)"]
    
    Sema --> Mapping["ZIR to AIR Mapping"]
    Mapping --> InstMap["inst_map: InstMap"]
    
    Sema --> AnalysisContext["Analysis Context"]
    AnalysisContext --> Owner["owner: AnalUnit"]
    AnalysisContext --> FuncIndex["func_index:<br/>InternPool.Index"]
    AnalysisContext --> FuncIsNaked["func_is_naked: bool"]
    AnalysisContext --> FnRetTy["fn_ret_ty: Type"]
    AnalysisContext --> FnRetTyIes["fn_ret_ty_ies:<br/>?*InferredErrorSet"]
    
    Sema --> ComptimeTracking["Comptime Tracking"]
    ComptimeTracking --> BranchQuota["branch_quota: u32"]
    ComptimeTracking --> BranchCount["branch_count: u32"]
    ComptimeTracking --> ComptimeAllocs["comptime_allocs:<br/>ArrayList(ComptimeAlloc)"]
    
    Sema --> Dependencies["Dependency Tracking"]
    Dependencies --> References["references:<br/>AutoArrayHashMap"]
    Dependencies --> TypeReferences["type_references:<br/>AutoArrayHashMap"]
    Dependencies --> Deps["dependencies:<br/>AutoArrayHashMap"]
```

**Key Sema Responsibilities**

| Responsibility | Description |
|----------------|-------------|
| **Type Checking** | Resolve and validate types for all ZIR instructions |
| **Comptime Evaluation** | Execute comptime blocks and expressions, track branch quota |
| **Safety Check Generation** | Insert runtime safety checks (bounds checks, overflow checks, etc) |
| **Control Flow Analysis** | Handle blocks, branches, loops with proper dominance |
| **Error Set Inference** | Track inferred error sets for functions returning error unions |
| **Dependency Tracking** | Record dependencies between analysis units for incremental compilation |

**Sources:** [src/Sema.zig:1-200]()

### InstMap: ZIR to AIR Translation

**InstMap Efficient Indexing**

```mermaid
graph LR
    ZirIndex["Zir.Inst.Index"] --> Get["InstMap.get(key)"]
    Get --> Calculate["index = @intFromEnum(key)<br/>- @intFromEnum(start)"]
    Calculate --> Lookup["items[index]"]
    Lookup --> Check{"Value?"}
    Check -->|".none"| Unmapped["null"]
    Check -->|"Valid"| AirRef["Air.Inst.Ref"]
```

`InstMap` provides O(1) mapping from ZIR instruction indices to AIR instruction references using a simple array-based scheme:

**InstMap Structure**

| Field | Type | Purpose |
|-------|------|---------|
| `items` | `[]Air.Inst.Ref` | Array of AIR references |
| `start` | `Zir.Inst.Index` | Starting ZIR index offset |

Rather than using a hash map, `InstMap` uses a contiguous slice indexed by `(zir_index - start)`. Unmapped entries contain `.none`. This design assumes ZIR instruction indices form a relatively dense range, which is true for function bodies.

**Sources:** [src/Sema.zig:246-333]()

### Block Structure

**Sema.Block Components**

```mermaid
graph TB
    Block["Sema.Block"] --> Hierarchy["Scope Hierarchy"]
    Hierarchy --> Parent["parent: ?*Block"]
    Hierarchy --> Sema["sema: *Sema"]
    Hierarchy --> Namespace["namespace:<br/>InternPool.NamespaceIndex"]
    
    Block --> CodeGen["Code Generation"]
    CodeGen --> Instructions["instructions:<br/>ArrayList(Air.Inst.Index)"]
    CodeGen --> Params["params:<br/>MultiArrayList(Param)"]
    
    Block --> ControlFlow["Control Flow"]
    ControlFlow --> Label["label: ?*Label"]
    ControlFlow --> Inlining["inlining: ?*Inlining"]
    
    Block --> RuntimeTracking["Runtime Context"]
    RuntimeTracking --> RuntimeCond["runtime_cond:<br/>?LazySrcLoc"]
    RuntimeTracking --> RuntimeLoop["runtime_loop:<br/>?LazySrcLoc"]
    RuntimeTracking --> RuntimeIndex["runtime_index:<br/>RuntimeIndex"]
    
    Block --> Settings["Analysis Settings"]
    Settings --> ComptimeReason["comptime_reason:<br/>?BlockComptimeReason"]
    Settings --> WantSafety["want_safety: ?bool"]
    Settings --> FloatMode["float_mode:<br/>std.builtin.FloatMode"]
```

Each `Block` represents a scope during semantic analysis. Blocks form a linked list via `parent` pointers, creating the scope chain. Each block:
- Generates its own AIR instruction list
- Tracks whether it's executing at comptime or runtime
- Maintains namespace for symbol lookups
- Can be labeled for break/continue

**Sources:** [src/Sema.zig:339-880]()

### Analysis Flow

**ZIR to AIR Transformation**

```mermaid
graph TB
    ZirInst["ZIR Instruction"] --> Dispatch["analyzeInst()"]
    Dispatch --> Switch["switch (zir_inst.tag)"]
    
    Switch --> ResolveOperands["Resolve operand types<br/>via inst_map.get()"]
    ResolveOperands --> TypeCheck["Type checking<br/>and coercion"]
    
    TypeCheck --> Comptime{"Comptime?"}
    Comptime -->|Yes| ComptimeEval["Evaluate at comptime<br/>Update comptime_allocs"]
    Comptime -->|No| RuntimeGen["Generate runtime AIR"]
    
    ComptimeEval --> CheckSafety{"Safety checks<br/>needed?"}
    RuntimeGen --> CheckSafety
    
    CheckSafety -->|Yes| AddSafety["Add safety check<br/>instructions"]
    CheckSafety -->|No| CreateAir["Create AIR instruction"]
    
    AddSafety --> CreateAir
    CreateAir --> MapResult["inst_map.put(<br/>zir_index, air_ref)"]
    MapResult --> AppendBlock["block.instructions<br/>.append(air_index)"]
    
    AppendBlock --> InternType["Intern type in<br/>InternPool"]
```

For each ZIR instruction, Sema follows this process:
1. **Dispatch**: Switch on ZIR instruction tag
2. **Resolve Operands**: Look up operand AIR references via `inst_map`
3. **Type Check**: Validate types and insert coercions
4. **Evaluate Comptime**: Execute comptime expressions immediately
5. **Generate Safety Checks**: Insert bounds checks, overflow checks, etc.
6. **Create AIR**: Generate one or more AIR instructions
7. **Update Mapping**: Record ZIR→AIR mapping in `inst_map`
8. **Append to Block**: Add AIR instruction to current block

**Sources:** [src/Sema.zig:1-100](), [src/InternPool.zig:1-50]()

## AIR (Analyzed Intermediate Representation)

AIR is the typed, semantically-analyzed IR produced by Sema and consumed by code generation backends.

### AIR Instruction Structure

**Air.Inst Components**

```mermaid
graph TB
    AirInst["Air.Inst"] --> Tag["tag: Tag"]
    Tag --> InstructionTypes["~200 instruction types"]
    
    InstructionTypes --> Arithmetic["add, sub, mul<br/>add_safe, sub_safe<br/>add_wrap, add_sat"]
    InstructionTypes --> Memory["load, store, alloc<br/>ptr_add, ptr_sub<br/>slice_ptr, slice_len"]
    InstructionTypes --> ControlFlow["block, br, cond_br<br/>switch_br, ret, call"]
    InstructionTypes --> TypeOps["bitcast, intcast<br/>ptrtoint, floatcast"]
    InstructionTypes --> Aggregates["struct_field_ptr<br/>struct_field_val<br/>array_elem_val"]
    
    AirInst --> Data["data: Data"]
    Data --> Payloads["union of payload types"]
    
    Payloads --> NoOp["no_op: {}"]
    Payloads --> UnOp["un_op: Ref"]
    Payloads --> BinOp["bin_op:<br/>{lhs, rhs}"]
    Payloads --> TyOp["ty_op:<br/>{ty, operand}"]
    Payloads --> TyPl["ty_pl:<br/>{ty, payload_index}"]
    Payloads --> Br["br:<br/>{block_inst, operand}"]
```

**AIR Instruction Categories**

| Category | Example Instructions | Description |
|----------|---------------------|-------------|
| **Arithmetic** | `add`, `sub`, `mul`, `div_*` | With variants: `_safe`, `_wrap`, `_sat` |
| **Memory** | `load`, `store`, `alloc`, `ptr_add` | Memory access and pointer arithmetic |
| **Control Flow** | `block`, `br`, `cond_br`, `switch_br`, `ret` | Function structure and branching |
| **Type Casts** | `bitcast`, `intcast`, `ptrtoint`, `floatcast` | Type conversions |
| **Aggregates** | `struct_field_ptr`, `array_elem_val`, `slice` | Struct and array operations |
| **Function Calls** | `call`, `call_always_tail`, `call_never_tail` | Function invocation variants |

**Sources:** [src/Air.zig:1-300]()

### AIR References

**Air.Inst.Ref Encoding**

```mermaid
graph TB
    Ref["Air.Inst.Ref: u32"] --> Decode{"Decode value"}
    
    Decode --> Special["Special Constants<br/>(low values)"]
    Special --> None[".none"]
    Special --> VoidValue[".void_value"]
    Special --> BoolTrue[".bool_true"]
    Special --> BoolFalse[".bool_false"]
    
    Decode --> TypedValue["typed_value_map range<br/>(middle values)"]
    TypedValue --> InternedConstants["InternPool.Index<br/>Interned constants"]
    
    Decode --> Instruction["Instruction Index<br/>(high values)"]
    Instruction --> InstResult["Result of Air.Inst"]
```

`Air.Inst.Ref` uses a compact encoding:
- **Low values**: Special constants (`.none`, `.void_value`, `.bool_true`, `.bool_false`)
- **Middle values**: Map to interned constant values in `InternPool`
- **High values**: Index into AIR instruction array

This design eliminates the need to create instruction nodes for constants, significantly reducing AIR size.

**Sources:** [src/Air.zig:780-900]()

### Liveness Analysis

**Air.Liveness Structure**

```mermaid
graph TB
    Liveness["Air.Liveness"] --> TombBits["tomb_bits: BitSet<br/>Marks last use of each instruction"]
    Liveness --> SpecialRegs["special: Special<br/>Tracks args, loop operands"]
    Liveness --> Extra["extra: []u32<br/>Additional liveness data"]
    
    TombBits --> RegisterAlloc["Enable register reuse<br/>by backends"]
    
    SpecialRegs --> FuncArgs["Function argument liveness"]
    SpecialRegs --> LoopOperands["Loop operand liveness"]
    
    Extra --> ComplexPatterns["Block liveness<br/>Conditional liveness"]
```

`Air.Liveness` determines instruction lifetimes to enable efficient register allocation:

| Field | Type | Purpose |
|-------|------|---------|
| `tomb_bits` | `DynamicBitSetUnmanaged` | Marks last use of each instruction |
| `special` | `Special` | Tracks special cases (args, loop operands) |
| `extra` | `[]u32` | Additional liveness information |

Liveness analysis allows backends to:
- Reuse registers when instruction results are no longer needed
- Determine which values must be spilled to stack
- Optimize calling conventions

**Sources:** [src/Air.zig:1-50](), [src/Air/Liveness.zig:1-100]()

## Code Generation

The `codegen.zig` module dispatches AIR and liveness information to backend-specific code generators.

### Backend Dispatcher

**codegen.generateFunction Flow**

```mermaid
graph TB
    Input["generateFunction()"] --> Params["Parameters"]
    Params --> LF["lf: *link.File"]
    Params --> PT["pt: Zcu.PerThread"]
    Params --> SrcLoc["src_loc: LazySrcLoc"]
    Params --> FuncIndex["func_index:<br/>InternPool.Index"]
    Params --> AIR["air: *const Air"]
    Params --> Liveness["liveness:<br/>*const ?Air.Liveness"]
    
    Input --> DetermineBackend["target_util.zigBackend()"]
    DetermineBackend --> Backend{"Backend Type"}
    
    Backend --> LLVM["stage2_llvm<br/>NOT via generateFunction<br/>Direct LLVM IR generation"]
    Backend --> C["stage2_c<br/>codegen/c.zig"]
    Backend --> X86["stage2_x86_64<br/>codegen/x86_64/CodeGen.zig"]
    Backend --> AArch64["stage2_aarch64<br/>codegen/aarch64.zig"]
    Backend --> WASM["stage2_wasm<br/>codegen/wasm/CodeGen.zig"]
    Backend --> RISCV["stage2_riscv64<br/>codegen/riscv64/CodeGen.zig"]
    Backend --> SPARC["stage2_sparc64<br/>codegen/sparc64/CodeGen.zig"]
    
    C --> GenC["CodeGen.generate()"]
    X86 --> GenX86["CodeGen.generate()"]
    AArch64 --> GenAArch64["CodeGen.generate()"]
    WASM --> GenWASM["CodeGen.generate()"]
    RISCV --> GenRISCV["CodeGen.generate()"]
    SPARC --> GenSPARC["CodeGen.generate()"]
    
    GenC --> MirC["AnyMir.c: Mir"]
    GenX86 --> MirX86["AnyMir.x86_64: Mir"]
    GenAArch64 --> MirAArch64["AnyMir.aarch64: Mir"]
    GenWASM --> MirWASM["AnyMir.wasm: Mir"]
    GenRISCV --> MirRISCV["AnyMir.riscv64: Mir"]
    GenSPARC --> MirSPARC["AnyMir.sparc64: Mir"]
```

The `generateFunction` function performs backend selection and dispatches to the appropriate code generator:

```zig
// Simplified from codegen.zig
pub fn generateFunction(
    lf: *link.File,
    pt: Zcu.PerThread,
    src_loc: Zcu.LazySrcLoc,
    func_index: InternPool.Index,
    air: *const Air,
    liveness: *const ?Air.Liveness,
) CodeGenError!AnyMir
```

**Sources:** [src/codegen.zig:136-167]()

### Machine IR (MIR) and AnyMir

Each self-hosted backend produces its own Machine Intermediate Representation (MIR), which is then emitted as final machine code or source. MIR is backend-specific and represents instructions at a level close to the target architecture.

**AnyMir Union Type**

```mermaid
graph TB
    AnyMir["codegen.AnyMir union"] --> Fields["Backend-Specific Fields"]
    
    Fields --> AArch64["aarch64:<br/>codegen/aarch64/Mir.zig<br/>ARM instructions"]
    Fields --> RISCV["riscv64:<br/>codegen/riscv64/Mir.zig<br/>RISC-V instructions"]
    Fields --> SPARC["sparc64:<br/>codegen/sparc64/Mir.zig<br/>SPARC instructions"]
    Fields --> X86["x86_64:<br/>codegen/x86_64/Mir.zig<br/>x86-64 instructions"]
    Fields --> WASM["wasm:<br/>codegen/wasm/Mir.zig<br/>WebAssembly instructions"]
    Fields --> C["c:<br/>codegen/c.zig Mir<br/>C source code"]
    
    AnyMir --> Methods["Common Methods"]
    Methods --> Tag["tag(backend) []const u8<br/>Returns union field name"]
    Methods --> Deinit["deinit(*AnyMir, *Zcu)<br/>Cleanup resources"]
```

**MIR Structure by Backend**

| Backend | MIR Type Path | Representation | Emission Target |
|---------|---------------|----------------|-----------------|
| `aarch64` | `codegen/aarch64/Mir.zig` | ARM 64-bit pseudo-instructions | Machine code bytes |
| `riscv64` | `codegen/riscv64/Mir.zig` | RISC-V pseudo-instructions | Machine code bytes |
| `sparc64` | `codegen/sparc64/Mir.zig` | SPARC pseudo-instructions | Machine code bytes |
| `x86_64` | `codegen/x86_64/Mir.zig` | x86-64 pseudo-instructions | Machine code bytes |
| `wasm` | `codegen/wasm/Mir.zig` | WebAssembly instructions | Wasm bytecode |
| `c` | `codegen/c.zig` | C type/expression trees | C source code |

Each MIR type contains:
- **instructions**: List of backend-specific pseudo-instructions
- **extra**: Additional instruction data (operands, immediates, etc.)
- **frame_allocs** (native backends): Stack frame allocation info

The C backend's MIR is unique: it stores generated C source code in buffers (`code_header`, `code`, `fwd_decl`) rather than machine instructions.

**Sources:** [src/codegen.zig:98-134](), [src/codegen/c.zig:44-74]()

### Self-Hosted Native Backends

Self-hosted backends transform AIR directly into backend-specific MIR, then emit machine code without relying on external toolchains.

**Native Backend Two-Phase Pipeline**

```mermaid
graph TB
    subgraph Phase1["Phase 1: Generate MIR"]
        AIR["Air<br/>instructions: []Air.Inst"] --> Generate["CodeGen.generate()"]
        Liveness["Air.Liveness<br/>tomb_bits, special"] --> Generate
        
        Generate --> IterateAIR["Iterate AIR instructions"]
        IterateAIR --> DispatchAIR["Switch on Air.Inst.Tag"]
        
        DispatchAIR --> GenMirInst["Generate backend MIR"]
        GenMirInst --> AllocRegs["Register allocation"]
        AllocRegs --> TrackFrame["Track stack frame usage"]
        
        TrackFrame --> MIR["Backend Mir struct"]
    end
    
    subgraph Phase2["Phase 2: Emit Machine Code"]
        MIR --> EmitFunction["codegen.emitFunction()"]
        
        EmitFunction --> IterateMIR["Iterate MIR instructions"]
        IterateMIR --> EncodeInst["Encode each instruction"]
        EncodeInst --> EmitBytes["Write instruction bytes"]
        EmitBytes --> Relocations["Track relocations"]
        
        Relocations --> Output["std.Io.Writer<br/>Machine code bytes"]
    end
    
    MIR --> MirFields["MIR Fields"]
    MirFields --> Instructions["instructions:<br/>MultiArrayList(Inst)"]
    MirFields --> Extra["extra:<br/>ArrayListUnmanaged(u32)"]
    MirFields --> FrameAllocs["frame_allocs:<br/>[]FrameAlloc"]
```

**Backend Processing Steps**

| Step | Function | Input | Output | Purpose |
|------|----------|-------|--------|---------|
| 1 | `CodeGen.generate()` | AIR, Liveness | Backend MIR | Transform AIR to architecture instructions |
| 2 | `codegen.emitFunction()` | MIR | Machine code bytes | Encode instructions to binary |

Each native backend (`x86_64`, `aarch64`, `wasm`, `riscv64`, `sparc64`) implements:
- **generate()**: AIR → MIR transformation with register allocation
- Backend-specific instruction encoding in `emitFunction()`

**Sources:** [src/codegen.zig:136-189](), [src/codegen/aarch64.zig:1-100](), [src/codegen/x86_64/CodeGen.zig:1-100]()

### LLVM Backend

**LLVM Backend Architecture**

```mermaid
graph TB
    LLVMBackend["llvm.zig"] --> Object["Object struct"]
    Object --> Builder["builder: Builder<br/>LLVM IR builder wrapper"]
    Object --> DebugInfo["Debug Info"]
    Object --> Maps["Type & Value Maps"]
    
    DebugInfo --> CompileUnit["debug_compile_unit"]
    DebugInfo --> DebugEnums["debug_enums"]
    DebugInfo --> DebugGlobals["debug_globals"]
    
    Maps --> NavMap["nav_map:<br/>Nav.Index → Global.Index"]
    Maps --> UavMap["uav_map:<br/>InternPool.Index → Global.Index"]
    Maps --> TypeMap["type_map:<br/>InternPool.Index → Builder.Type"]
    
    Object --> Generate["generate()"]
    Generate --> ProcessAIR["Process AIR instructions"]
    ProcessAIR --> BuildLLVMIR["Build LLVM IR"]
    BuildLLVMIR --> LLVMModule["LLVM Module"]
    
    LLVMModule --> LLVMOptimize["LLVM Optimization"]
    LLVMOptimize --> LLVMCodegen["LLVM Codegen"]
    LLVMCodegen --> ObjectFile["Object File"]
```

The LLVM backend builds LLVM IR directly from AIR, then leverages LLVM's optimization and code generation:

**Key LLVM Backend Fields**

| Field | Type | Purpose |
|-------|------|---------|
| `builder` | `Builder` | LLVM IR builder wrapper |
| `nav_map` | `AutoHashMap` | Maps Nav indices to LLVM globals |
| `uav_map` | `AutoHashMap` | Maps UAV indices to LLVM globals |
| `type_map` | `TypeMap` | Caches Zig→LLVM type conversions |
| `error_name_table` | `Variable.Index` | Global table of error names |

**Sources:** [src/codegen/llvm.zig:517-600]()

### C Backend

**C Backend Components**

```mermaid
graph TB
    CBackend["c.zig"] --> Mir["Mir struct"]
    Mir --> CodeComponents["Generated Code"]
    CodeComponents --> CodeHeader["code_header: []u8"]
    CodeComponents --> Code["code: []u8"]
    CodeComponents --> FwdDecl["fwd_decl: []u8"]
    
    Mir --> TypeSystem["Type System"]
    TypeSystem --> CtypePool["ctype_pool: CType.Pool"]
    
    Mir --> Functions["Functions"]
    Functions --> LazyFns["lazy_fns: LazyFnMap"]
    
    Mir --> Values["Value Tracking"]
    Values --> Uavs["uavs: AutoArrayHashMap"]
    
    CBackend --> CValue["CValue enum"]
    CValue --> LocalRef["local, local_ref"]
    CValue --> Constant["constant: Value"]
    CValue --> NavRef["nav, nav_ref"]
    CValue --> Identifier["identifier, payload_identifier"]
    
    CBackend --> CType["CType representation"]
    CType --> CTypePool["CType.Pool"]
    CTypePool --> Dedup["Deduplicates C type strings"]
```

The C backend generates C source code for maximum portability:

**C Backend Key Structures**

| Structure | Purpose |
|-----------|---------|
| `Mir` | Contains generated C code (header, body, forward declarations) |
| `CValue` | Represents C expressions and l-values |
| `CType` | Represents C type expressions with deduplication |
| `LazyFnMap` | Tracks lazily-generated helper functions |

The C backend must:
- Translate Zig types to valid C types
- Generate correct C syntax with proper precedence
- Escape identifiers to avoid C keyword conflicts
- Preserve Zig semantics (safety checks, overflow behavior, etc.)

**Sources:** [src/codegen/c.zig:44-176]()

## Intermediate Representations Summary

### ZIR Characteristics

| Property | Value |
|----------|-------|
| **Instruction Count** | ~400 instruction types |
| **Type Information** | Untyped - types not yet resolved |
| **Control Flow** | Explicit blocks and breaks |
| **Source Mapping** | Maintains AST node references |
| **Purpose** | Semantic analysis input |

ZIR instructions include:
- Declaration instructions: `declaration`, `fn_decl`, `struct_decl`
- Type construction: `array_type`, `ptr_type`, `optional_type`
- Control flow: `block`, `break_inline`, `condbr`
- Operations: `add`, `sub`, `cmp_*`, etc.

**Sources:** [lib/std/zig/Zir.zig:1-100]()

### AIR Characteristics

| Property | Value |
|----------|-------|
| **Instruction Count** | ~200 instruction types |
| **Type Information** | Fully typed - all types resolved |
| **Control Flow** | Structured blocks with dominance |
| **Optimization** | Some optimizations applied |
| **Purpose** | Code generation input |

AIR instructions include:
- Function structure: `arg`, `ret`, `call`
- Memory operations: `alloc`, `load`, `store`, `ptr_add`
- Arithmetic with variants: `add`, `add_safe`, `add_wrap`, `add_sat`
- Type casts: `bitcast`, `intcast`, `ptrtoint`, `floatcast`

**Sources:** [src/Air.zig:1-230]()

### Comparison

```mermaid
graph TB
    subgraph ZIR["ZIR (Untyped)"]
        Z1["~400 instruction types"]
        Z2["Maintains source locations"]
        Z3["Unresolved types"]
        Z4["Generic code preserved"]
    end
    
    subgraph AIR["AIR (Typed)"]
        A1["~200 instruction types"]
        A2["Fully typed"]
        A3["Generic code instantiated"]
        A4["Safety checks inserted"]
    end
    
    ZIR --> Sema["Sema.zig"]
    Sema --> AIR
    
    Sema --> TC["Type Checking"]
    Sema --> CE["Comptime Evaluation"]
    Sema --> SC["Safety Check Generation"]
```

**Sources:** [src/Sema.zig:1-6](), [src/Air.zig:1-6](), [lib/std/zig/Zir.zig:1-14]()

---

