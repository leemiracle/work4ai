<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/rellic · page 3 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/angha_1k_test_settings.json](ci/angha_1k_test_settings.json)
- [include/rellic/AST/ASTBuilder.h](include/rellic/AST/ASTBuilder.h)
- [include/rellic/AST/GenerateAST.h](include/rellic/AST/GenerateAST.h)
- [include/rellic/AST/IRToASTVisitor.h](include/rellic/AST/IRToASTVisitor.h)
- [include/rellic/BC/Util.h](include/rellic/BC/Util.h)
- [lib/AST/ASTBuilder.cpp](lib/AST/ASTBuilder.cpp)
- [lib/AST/GenerateAST.cpp](lib/AST/GenerateAST.cpp)
- [lib/AST/IRToASTVisitor.cpp](lib/AST/IRToASTVisitor.cpp)
- [lib/AST/StructGenerator.cpp](lib/AST/StructGenerator.cpp)
- [lib/BC/Util.cpp](lib/BC/Util.cpp)
- [lib/Decompiler.cpp](lib/Decompiler.cpp)

</details>



This document provides an overview of Rellic's high-level architecture, its core components, and how they interact to transform LLVM bitcode into C code. It explains the decompilation pipeline and the various subsystems involved. For detailed information about specific components, please refer to the dedicated pages for the [Core Decompilation Engine](#2.1), [AST Refinement Passes](#2.2), and [User-Facing Tools](#2.3).

## High-Level Architecture Overview

Rellic follows a modular architecture that transforms LLVM bitcode into readable C code through well-defined processing stages. The system centers around `Decompiler.cpp` which orchestrates the entire pipeline.

**System Architecture**

```mermaid
graph TB
    subgraph Input["Input Sources"]
        BIN["Binary Files"]
        BC["LLVM Bitcode<br/>.bc files"]
        LL["LLVM IR<br/>.ll files"]
    end
    
    subgraph Core["Core Decompilation Engine"]
        DECOMP["rellic::Decompile()<br/>lib/Decompiler.cpp"]
        
        subgraph IRProc["IR Processing"]
            BCUTIL["BC/Util.cpp<br/>RemovePHINodes()<br/>LowerSwitches()<br/>ConvertArrayArguments()<br/>RemoveInsertValues()"]
            GENAST["GenerateAST::run()<br/>lib/AST/GenerateAST.cpp"]
        end
        
        subgraph ASTBuild["AST Construction"]
            IRTAST["IRToASTVisitor<br/>ExprGen, StmtGen"]
            ASTB["ASTBuilder<br/>Clang AST creation"]
            STRUCT["StructGenerator<br/>Type reconstruction"]
            DECCTX["DecompilationContext<br/>State & mappings"]
        end
        
        subgraph ASTRef["AST Refinement"]
            PASS1["CompositeASTPass 1<br/>DeadStmtElim<br/>LocalDeclRenamer<br/>StructFieldRenamer"]
            PASS2["CompositeASTPass 2<br/>Z3CondSimplify<br/>NestedCondProp<br/>CondBasedRefine<br/>ReachBasedRefine"]
            PASS3["CompositeASTPass 3<br/>LoopRefine<br/>NestedScopeCombine"]
            PASS4["CompositeASTPass 4<br/>MaterializeConds<br/>ExprCombine"]
        end
    end
    
    subgraph Tools["Frontend Tools"]
        CLI["rellic-decomp"]
        WEB["rellic-xref"]
        REPL["rellic-repl"]
        HEADER["rellic-headergen"]
        IDA["ida-rellic.py"]
    end
    
    subgraph Output["Output"]
        CSRC["C Source Code"]
        CHEADER["C Headers"]
        PROV["Provenance Maps<br/>IR↔AST mappings"]
    end
    
    BIN --> BCUTIL
    BC --> BCUTIL
    LL --> BCUTIL
    
    BCUTIL --> DECOMP
    DECOMP --> GENAST
    GENAST --> IRTAST
    IRTAST --> ASTB
    STRUCT --> ASTB
    ASTB --> DECCTX
    
    DECCTX --> PASS1
    PASS1 --> PASS2
    PASS2 --> PASS3
    PASS3 --> PASS4
    
    DECOMP --> CLI
    DECOMP --> WEB
    DECOMP --> REPL
    DECOMP --> HEADER
    DECOMP --> IDA
    
    PASS4 --> CSRC
    PASS4 --> CHEADER
    PASS4 --> PROV
```

Sources: [lib/Decompiler.cpp:63-175](), [lib/BC/Util.cpp:1-448](), [lib/AST/GenerateAST.cpp:1-644](), [lib/AST/IRToASTVisitor.cpp:1-1448](), [lib/AST/ASTBuilder.cpp:1-553]()

## Decompilation Pipeline

The decompilation process follows a multi-stage pipeline implemented in `rellic::Decompile()`:

**Complete Pipeline Data Flow**

```mermaid
graph TB
    subgraph Stage1["Stage 1: Input Processing"]
        INPUT["llvm::Module*"]
        OPT1["RemovePHINodes()<br/>Optional: --remove-phi-nodes"]
        OPT2["LowerSwitches()<br/>Optional: --lower-switches"]
        REQ1["ConvertArrayArguments()<br/>Required"]
        REQ2["RemoveInsertValues()<br/>Required"]
    end
    
    subgraph Stage2["Stage 2: Debug Info Extraction"]
        DIC["DebugInfoCollector::visit()<br/>Extract DWARF types"]
        DITYPES["DITypes → struct definitions"]
        DISUBPROG["DISubprograms → function signatures"]
    end
    
    subgraph Stage3["Stage 3: AST Context Initialization"]
        ASTUNIT["clang::tooling::buildASTFromCodeWithArgs()"]
        DECCTX["DecompilationContext creation"]
        TYPEPROV["TypeProvider initialization"]
    end
    
    subgraph Stage4["Stage 4: Initial AST Generation"]
        GENAST["GenerateAST::run()"]
        
        subgraph CFG["Control Flow Analysis"]
            DOMTREE["DominatorTree"]
            REGIONS["RegionInfo"]
            LOOPS["LoopInfo"]
        end
        
        subgraph Z3["Z3 Symbolic Modeling"]
            EDGECOND["Edge Conditions<br/>GetOrCreateEdgeCond()"]
            REACHCOND["Reaching Conditions<br/>CreateReachingCond()"]
            BRVAR["Branch Variables"]
            SWVAR["Switch Variables"]
        end
        
        STRUCTREG["StructureRegion()<br/>Recursive region structuring"]
        BBSTMTS["CreateBasicBlockStmts()<br/>IRToASTVisitor"]
    end
    
    subgraph Stage5["Stage 5: AST Refinement"]
        INIT["Initial Pass:<br/>DeadStmtElim<br/>LocalDeclRenamer<br/>StructFieldRenamer"]
        
        CBR["Conditional Refinement Loop:<br/>Z3CondSimplify<br/>NestedCondProp<br/>NestedScopeCombine<br/>CondBasedRefine<br/>ReachBasedRefine"]
        
        LOOP["Loop Refinement Loop:<br/>LoopRefine<br/>NestedCondProp<br/>NestedScopeCombine"]
        
        SCOPE["Scope Refinement Loop:<br/>Z3CondSimplify<br/>NestedCondProp<br/>NestedScopeCombine"]
        
        EXPR["Expression Combination:<br/>MaterializeConds<br/>ExprCombine"]
    end
    
    subgraph Stage6["Stage 6: Output"]
        AST["clang::ASTUnit"]
        MODULE["Transformed llvm::Module"]
        PROV["Provenance Maps:<br/>stmt_provenance<br/>value_to_decl<br/>type_to_decl<br/>expr_use_map"]
    end
    
    INPUT --> OPT1
    OPT1 --> OPT2
    OPT2 --> REQ1
    REQ1 --> REQ2
    
    REQ2 --> DIC
    DIC --> DITYPES
    DIC --> DISUBPROG
    
    DITYPES --> ASTUNIT
    DISUBPROG --> ASTUNIT
    ASTUNIT --> DECCTX
    DECCTX --> TYPEPROV
    
    TYPEPROV --> GENAST
    GENAST --> CFG
    CFG --> Z3
    Z3 --> STRUCTREG
    STRUCTREG --> BBSTMTS
    
    BBSTMTS --> INIT
    INIT --> CBR
    CBR --> LOOP
    LOOP --> SCOPE
    SCOPE --> EXPR
    
    EXPR --> AST
    EXPR --> MODULE
    EXPR --> PROV
```

Sources: [lib/Decompiler.cpp:63-175](), [lib/BC/Util.cpp:202-446](), [lib/AST/GenerateAST.cpp:400-616](), [lib/AST/IRToASTVisitor.cpp:28-1068]()

## Core Components

### DecompilationContext

The `DecompilationContext` class (defined in `include/rellic/AST/Util.h`) serves as the central state container throughout decompilation. It maintains bidirectional mappings between LLVM IR and Clang AST elements, enabling provenance tracking.

**DecompilationContext Structure**

```mermaid
classDiagram
    class DecompilationContext {
        +clang::ASTUnit& ast_unit
        +clang::ASTContext& ast_ctx
        +ASTBuilder ast
        +TypeProvider* type_provider
        +clang::Expr* marker_expr
        +z3::context z3_ctx
        +std::vector~z3::expr~ z3_exprs
        
        +stmt_provenance: map~llvm::Value*, clang::Stmt*~
        +value_decls: map~llvm::Value*, clang::ValueDecl*~
        +type_decls: map~llvm::Type*, clang::TypeDecl*~
        +use_provenance: map~clang::Expr*, llvm::Use*~
        +temp_decls: map~llvm::Argument*, clang::VarDecl*~
        
        +conds: map~clang::IfStmt*, unsigned~
        +reaching_conds: map~llvm::BasicBlock*, unsigned~
        +z3_br_edges: map~pair~llvm::BranchInst*, bool~, unsigned~
        +z3_br_edges_inv: map~unsigned, pair~llvm::BranchInst*, bool~~
        +z3_sw_vars: map~llvm::SwitchInst*, unsigned~
        +z3_sw_vars_inv: map~unsigned, llvm::SwitchInst*~
        +z3_sw_edges: map~pair~llvm::SwitchInst*, llvm::ConstantInt*~, unsigned~
        
        +InsertZExpr(z3::expr) unsigned
        +GetQualType(llvm::Type*) clang::QualType
    }
```

The `DecompilationContext` maintains several critical data structures:

| Mapping | Purpose |
|---------|---------|
| `stmt_provenance` | Maps LLVM `Value*` to generated `clang::Stmt*` |
| `value_decls` | Maps LLVM `Value*` (globals, functions, args) to `clang::ValueDecl*` |
| `type_decls` | Maps LLVM `Type*` to `clang::TypeDecl*` (structs, unions) |
| `use_provenance` | Maps `clang::Expr*` to originating `llvm::Use*` |
| `conds` | Maps `clang::IfStmt*` to Z3 condition expression index |
| `reaching_conds` | Maps `llvm::BasicBlock*` to Z3 reaching condition index |
| `z3_br_edges` | Maps branch instructions to Z3 edge condition indices |
| `z3_sw_vars` | Maps switch instructions to Z3 integer variable indices |

Sources: [lib/Decompiler.cpp:91-166](), [include/rellic/AST/Util.h](), [lib/AST/GenerateAST.cpp:140-312]()

### IR to AST Translation

The IR to AST translation is handled by `IRToASTVisitor` and two helper visitor classes: `ExprGen` and `StmtGen`. These classes use LLVM's `InstVisitor` pattern to dispatch to specialized handlers for each instruction type.

**IR to AST Visitor Architecture**

```mermaid
classDiagram
    class IRToASTVisitor {
        -DecompilationContext& dec_ctx
        -ASTBuilder& ast
        +VisitGlobalVar(llvm::GlobalVariable&)
        +VisitFunctionDecl(llvm::Function&)
        +VisitBasicBlock(llvm::BasicBlock&, vector~clang::Stmt*~&)
        +ConvertExpr(z3::expr) clang::Expr*
        +CreateOperandExpr(llvm::Use&) clang::Expr*
        +CreateConstantExpr(llvm::Constant*) clang::Expr*
    }
    
    class ExprGen {
        -DecompilationContext& dec_ctx
        -ASTBuilder& ast
        -clang::ASTContext& ast_ctx
        -size_t num_literal_structs
        -size_t num_declared_structs
        
        +VisitGlobalVar(llvm::GlobalVariable&)
        +CreateConstantExpr(llvm::Constant*) clang::Expr*
        +CreateLiteralExpr(llvm::Constant*) clang::Expr*
        +CreateOperandExpr(llvm::Use&) clang::Expr*
        
        +visitMemCpyInst(llvm::MemCpyInst&) clang::Expr*
        +visitIntrinsicInst(llvm::IntrinsicInst&) clang::Expr*
        +visitCallInst(llvm::CallInst&) clang::Expr*
        +visitGetElementPtrInst(llvm::GetElementPtrInst&) clang::Expr*
        +visitExtractValueInst(llvm::ExtractValueInst&) clang::Expr*
        +visitLoadInst(llvm::LoadInst&) clang::Expr*
        +visitBinaryOperator(llvm::BinaryOperator&) clang::Expr*
        +visitCmpInst(llvm::CmpInst&) clang::Expr*
        +visitCastInst(llvm::CastInst&) clang::Expr*
        +visitSelectInst(llvm::SelectInst&) clang::Expr*
        +visitFreezeInst(llvm::FreezeInst&) clang::Expr*
        +visitUnaryOperator(llvm::UnaryOperator&) clang::Expr*
    }
    
    class StmtGen {
        -ExprGen& expr_gen
        -DecompilationContext& dec_ctx
        -ASTBuilder& ast
        -clang::ASTContext& ast_ctx
        
        +visitStoreInst(llvm::StoreInst&) clang::Stmt*
        +visitCallInst(llvm::CallInst&) clang::Stmt*
        +visitReturnInst(llvm::ReturnInst&) clang::Stmt*
        +visitAllocaInst(llvm::AllocaInst&) clang::Stmt*
        +visitBranchInst(llvm::BranchInst&) clang::Stmt*
        +visitSwitchInst(llvm::SwitchInst&) clang::Stmt*
        +visitUnreachableInst(llvm::UnreachableInst&) clang::Stmt*
        +visitPHINode(llvm::PHINode&) clang::Stmt*
        +visitInstruction(llvm::Instruction&) clang::Stmt*
    }
    
    IRToASTVisitor --> ExprGen : creates and uses
    IRToASTVisitor --> StmtGen : creates and uses
    StmtGen --> ExprGen : delegates expression creation
```

**Translation Process**

The translation process works as follows:

1. **Global Variable Translation** (`IRToASTVisitor::VisitGlobalVar`): Creates `clang::VarDecl` for global variables, handling string literals specially using `IsGVarAString()` [lib/AST/IRToASTVisitor.cpp:192-220]()

2. **Function Translation** (`IRToASTVisitor::VisitFunctionDecl`): Creates function declarations with parameters, handling special cases like `byval` attributes [lib/AST/IRToASTVisitor.cpp:1077-1243]()

3. **Basic Block Translation** (`IRToASTVisitor::VisitBasicBlock`): Iterates through instructions, using `StmtGen` to create statements [lib/AST/IRToASTVisitor.cpp:1245-1256]()

4. **Expression Generation** (`ExprGen`): Handles all LLVM instructions that produce values, creating appropriate Clang expressions [lib/AST/IRToASTVisitor.cpp:28-944]()

5. **Statement Generation** (`StmtGen`): Handles side-effecting instructions like stores, calls, and returns [lib/AST/IRToASTVisitor.cpp:956-1067]()

6. **Z3 Expression Conversion** (`IRToASTVisitor::ConvertExpr`): Converts Z3 symbolic expressions back to Clang AST for conditions [lib/AST/IRToASTVisitor.cpp:64-154]()

Sources: [lib/AST/IRToASTVisitor.cpp:28-1448](), [include/rellic/AST/IRToASTVisitor.h:28-47]()

### ASTBuilder

The `ASTBuilder` class provides a clean interface for creating Clang AST nodes, wrapping Clang's `Sema` and handling operator precedence automatically.

**ASTBuilder Methods by Category**

| Category | Methods | Description |
|----------|---------|-------------|
| **Literals** | `CreateIntLit()`, `CreateCharLit()`, `CreateStrLit()`, `CreateFPLit()`, `CreateNull()`, `CreateUndefInteger()`, `CreateUndefPointer()` | Create literal values [lib/AST/ASTBuilder.cpp:136-217]() |
| **Declarations** | `CreateVarDecl()`, `CreateFunctionDecl()`, `CreateParamDecl()`, `CreateStructDecl()`, `CreateUnionDecl()`, `CreateEnumDecl()`, `CreateFieldDecl()`, `CreateEnumConstantDecl()`, `CreateTypedefDecl()` | Create declaration nodes [lib/AST/ASTBuilder.cpp:227-528]() |
| **Expressions** | `CreateDeclRef()`, `CreateCStyleCast()`, `CreateUnaryOp()`, `CreateBinaryOp()`, `CreateConditional()`, `CreateArraySub()`, `CreateCall()`, `CreateBuiltinCall()`, `CreateFieldAcc()` | Create expression nodes [lib/AST/ASTBuilder.cpp:315-430]() |
| **Statements** | `CreateDeclStmt()`, `CreateCompoundStmt()`, `CreateIf()`, `CreateWhile()`, `CreateDo()`, `CreateBreak()`, `CreateReturn()`, `CreateSwitchStmt()`, `CreateCaseStmt()`, `CreateDefaultStmt()`, `CreateNullStmt()` | Create statement nodes [lib/AST/ASTBuilder.cpp:309-551]() |
| **Type Helpers** | `GetLeastIntTypeForBitWidth()`, `GetLeastRealTypeForBitWidth()` | Infer appropriate C types for given bit widths [lib/AST/ASTBuilder.cpp:93-134]() |

**Automatic Parenthesization**

`ASTBuilder` automatically inserts `clang::ParenExpr` nodes when necessary to preserve operator precedence. The precedence system is defined in [lib/AST/ASTBuilder.cpp:26-86]():

```
Value (0) < SpecialOp < UnaryOp < BinaryOp < CondOp
```

This ensures that expressions like `(a + b) * c` are correctly parenthesized when `a + b` is used in a multiplication context.

Sources: [include/rellic/AST/ASTBuilder.h:22-318](), [lib/AST/ASTBuilder.cpp:24-553]()

### Bitcode Preprocessing

Before decompilation, Rellic applies several preprocessing transformations to the LLVM module to simplify subsequent translation. These are implemented in `lib/BC/Util.cpp`:

**Preprocessing Transformations**

| Transformation | Function | When Applied | Description |
|----------------|----------|--------------|-------------|
| **PHI Node Removal** | `RemovePHINodes()` | Optional (flag: `--remove-phi-nodes`) | Converts `llvm::PHINode` to stack allocations using `DemotePHIToStack()`. Preserves metadata. [lib/BC/Util.cpp:202-217]() |
| **Switch Lowering** | `LowerSwitches()` | Optional (flag: `--lower-switches`) | Converts `llvm::SwitchInst` to nested if-else branches using LLVM's `LowerSwitchPass`. [lib/BC/Util.cpp:219-245]() |
| **Array Argument Conversion** | `ConvertArrayArguments()` | **Required** | Wraps array arguments and return types in structs. ARM backends often use by-value array arguments which have no direct C equivalent. [lib/BC/Util.cpp:306-446]() |
| **InsertValue Removal** | `RemoveInsertValues()` | **Required** | Converts `llvm::InsertValueInst` to alloca/store/load sequences, as C has no direct equivalent. [lib/BC/Util.cpp:247-304]() |

**Example: Array Argument Conversion**

For a function like:
```llvm
define [4 x i32] @foo([4 x i32] %arg)
```

The transformation creates:
```llvm
%struct.aggr2struct = type { [4 x i32] }
define %struct.aggr2struct @foo(%struct.aggr2struct %arg)
```

This preserves semantics while enabling proper C translation.

Sources: [lib/BC/Util.cpp:202-446](), [include/rellic/BC/Util.h:42-69]()

## AST Refinement Passes

After initial AST generation, Rellic applies multiple refinement passes organized into four `CompositeASTPass` phases. Each phase runs to fixpoint, with some passes executing in iterative loops.

**AST Pass Hierarchy**

```mermaid
classDiagram
    class ASTPass {
        <<abstract>>
        #DecompilationContext& dec_ctx
        +Run() bool
        #RunImpl() bool
        +Stopped() bool
        +Stop()
    }
    
    class CompositeASTPass {
        -vector~unique_ptr~ASTPass~~ passes
        +GetPasses() vector&
        +Run() bool
    }
    
    class TransformVisitor~T~ {
        <<abstract>>
        -substitutions: map~T*, T*~
        #RunImpl() bool
        #VisitStmt(Stmt*) Stmt*
        #TraverseDecl(Decl*) bool
    }
    
    class RewritingVisitor~T~ {
        <<abstract>>
        #changed: bool
        #GetSubstitution(T*) T*
    }
    
    ASTPass <|-- CompositeASTPass
    ASTPass <|-- TransformVisitor
    TransformVisitor <|-- RewritingVisitor
    
    ASTPass <|-- DeadStmtElim
    ASTPass <|-- LocalDeclRenamer
    ASTPass <|-- StructFieldRenamer
    ASTPass <|-- Z3CondSimplify
    ASTPass <|-- MaterializeConds
    ASTPass <|-- ExprCombine
    
    RewritingVisitor <|-- NestedCondProp
    RewritingVisitor <|-- NestedScopeCombine
    RewritingVisitor <|-- CondBasedRefine
    RewritingVisitor <|-- ReachBasedRefine
    RewritingVisitor <|-- LoopRefine
```

**Refinement Phase Sequence**

The refinement process in `lib/Decompiler.cpp` follows this exact sequence:

**Phase 1: Initial Cleanup** (single run at [lib/Decompiler.cpp:101-109]())
```
pass_ast:
  - DeadStmtElim: Remove unreachable statements
  - LocalDeclRenamer: Rename variables using debug info (DILocalVariable)
  - StructFieldRenamer: Rename struct fields using debug info (DIDerivedType)
```

**Phase 2: Conditional Refinement** (loop to fixpoint at [lib/Decompiler.cpp:111-124]())
```
pass_cbr (while changed):
  - Z3CondSimplify: Simplify conditions using Z3 SMT solver
  - NestedCondProp: Propagate conditions into nested scopes
  - NestedScopeCombine: Merge redundant nested compound statements
  - CondBasedRefine: Refine control flow based on condition analysis
  - ReachBasedRefine: Refine based on reachability constraints
```

**Phase 3: Loop Refinement** (loop to fixpoint at [lib/Decompiler.cpp:126-136]())
```
pass_loop (while changed):
  - LoopRefine: Convert while(true) loops to do-while or while loops
  - NestedCondProp: Propagate conditions
  - NestedScopeCombine: Merge nested scopes
```

**Phase 4: Scope Cleanup** (loop to fixpoint at [lib/Decompiler.cpp:138-148]())
```
pass_scope (while changed):
  - Z3CondSimplify: Final condition simplification
  - NestedCondProp: Final condition propagation
  - NestedScopeCombine: Final scope merging
```

**Phase 5: Expression Combination** (single run at [lib/Decompiler.cpp:150-155]())
```
pass_ec:
  - MaterializeConds: Convert marker expressions to actual conditions
  - ExprCombine: Combine statements into expressions (e.g., `x = y; return x;` → `return y;`)
```

**Key Pass Descriptions**

| Pass | Purpose | Key Technique |
|------|---------|---------------|
| `Z3CondSimplify` | Simplify boolean conditions | Uses Z3 SMT solver to prove logical equivalences and simplify |
| `CondBasedRefine` | Simplify control flow | Identifies and eliminates redundant if statements based on reaching conditions |
| `ReachBasedRefine` | Remove unreachable code | Uses Z3 to prove certain branches are never taken |
| `LoopRefine` | Recover natural loops | Converts `while(1) { if(c) break; }` to `while(!c)` or `do-while` |
| `NestedCondProp` | Propagate conditions | Moves conditions from outer to inner scopes when safe |
| `NestedScopeCombine` | Flatten nested scopes | Merges `{ { stmt; } }` to `{ stmt; }` |
| `ExprCombine` | Combine statements | Converts statement sequences to expressions (e.g., assignments into return) |

Sources: [lib/Decompiler.cpp:101-155](), [include/rellic/AST/ASTPass.h](), [lib/AST/Z3CondSimplify.cpp](), [lib/AST/CondBasedRefine.cpp](), [lib/AST/LoopRefine.cpp]()

## User-Facing Tools

Rellic provides several tools for users to interact with its decompilation capabilities:

```mermaid
graph TD
    subgraph "Command-Line Tools"
        Decomp["rellic-decomp
        Batch decompilation"]
        HeaderGen["rellic-headergen
        C header generation"]
    end
    
    subgraph "Interactive Interfaces"
        Xref["rellic-xref
        Web interface for 
        interactive exploration"]
        Repl["rellic-repl
        Interactive command line"]
    end
    
    subgraph "Core Library"
        RelicLib["librellic"]
    end
    
    Decomp --> RelicLib
    HeaderGen --> RelicLib
    Xref --> RelicLib
    Repl --> RelicLib
    
    Xref --> Web["Browser UI"]
```

### rellic-decomp

A command-line tool for batch decompilation of LLVM bitcode files. It provides options for controlling the decompilation process, such as disabling Z3-based transformations, removing PHI nodes, or lowering switch statements.

Sources: [tools/decomp/Decomp.cpp:82-137]()

### rellic-xref

A web-based interface that allows users to interactively explore and refine decompiled code. It provides a REST API for operations like loading modules, decompiling, and applying specific refinement passes.

Sources: [tools/xref/Xref.cpp:119-776]()

### rellic-repl

An interactive command-line interface that allows users to gradually decompile and refine code through a series of commands. It supports operations like loading bitcode, applying preprocessing passes, decompiling, and running refinement passes.

Sources: [tools/repl/Repl.cpp:61-538]()

## Example Decompilation Flow

The typical decompilation process in Rellic follows this sequence:

1. Load LLVM bitcode file
2. Apply bitcode preprocessing (remove PHI nodes, lower switches)
3. Create a Clang AST context
4. Translate LLVM IR to initial Clang AST
5. Apply AST refinement passes in multiple phases
6. Output the resulting C code

This modular design allows users to customize the decompilation process for their specific needs, whether through batch processing, interactive refinement, or integration into other tools.

Sources: [lib/Decompiler.cpp:63-175](), [tools/decomp/Decomp.cpp:113-131]()

---

