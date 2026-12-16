<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/rellic · page 7 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rellic/AST/Util.h](include/rellic/AST/Util.h)
- [lib/AST/ExprCombine.cpp](lib/AST/ExprCombine.cpp)
- [lib/AST/Util.cpp](lib/AST/Util.cpp)
- [tests/tools/decomp/bool.c](tests/tools/decomp/bool.c)

</details>



This section covers advanced implementation details and internal subsystems within Rellic that are essential for developers working on the codebase or extending its capabilities. These topics build upon the foundational architecture described in Section 3 and provide deep technical insights into three key subsystems:

- **AST Utilities (7.1)**: Low-level utilities for manipulating, comparing, and cloning Clang AST nodes
- **Z3 Integration (7.2)**: Symbolic reasoning infrastructure for condition simplification and constraint solving
- **Provenance Tracking (7.3)**: Bidirectional mapping system between LLVM IR and Clang AST nodes

These subsystems work together to enable Rellic's sophisticated decompilation capabilities, particularly in recovering high-level control flow and simplifying complex expressions.

## Core Components and Architecture

Rellic's internal architecture follows a staged approach to decompilation, with several key components working together to transform LLVM bitcode into C code.

### Decompilation Pipeline Overview

```mermaid
flowchart LR
    subgraph "Input"
        LLVM_IR["LLVM Bitcode"]
    end
    
    subgraph "Core Engine"
        DecompilationContext["DecompilationContext"]
        IRToASTVisitor["IRToASTVisitor"]
        ASTBuilder["ASTBuilder"]
        ExprGen["ExprGen"]
        StmtGen["StmtGen"]
        TypeProvider["TypeProvider"]
    end
    
    subgraph "Refinement Passes"
        ASTPasses["AST Passes"]
        ExprCombine["ExprCombine"]
        Z3CondSimplify["Z3CondSimplify"]
        LoopRefine["LoopRefine"]
        DeadStmtElim["DeadStmtElim"]
    end
    
    subgraph "Output"
        C_Code["C Code"]
    end
    
    LLVM_IR --> DecompilationContext
    DecompilationContext --> IRToASTVisitor
    IRToASTVisitor --> ExprGen
    IRToASTVisitor --> StmtGen
    DecompilationContext --> TypeProvider
    DecompilationContext --> ASTBuilder
    IRToASTVisitor --> ASTPasses
    ASTPasses --> ExprCombine
    ASTPasses --> Z3CondSimplify
    ASTPasses --> LoopRefine
    ASTPasses --> DeadStmtElim
    ASTPasses --> C_Code
```

Sources: [lib/AST/IRToASTVisitor.cpp](), [lib/AST/ASTBuilder.cpp]()

### DecompilationContext

The `DecompilationContext` class is the central hub that maintains the state of the decompilation process. It stores mappings between LLVM and Clang entities, as well as other decompilation state.

```mermaid
classDiagram
    class DecompilationContext {
        +clang::ASTUnit& ast_unit
        +clang::ASTContext& ast_ctx
        +ASTBuilder ast
        +std::unique_ptr<TypeProvider> type_provider
        +std::vector<z3::expr> z3_exprs
        +ExprToUseMap use_provenance
        +StmtToStmtMap stmt_provenance
        +TypeDeclMap type_decls
        +ValueDeclMap value_decls
        +ValueDeclMap temp_decls
        +Z3SwitchVarsMap z3_sw_vars
        +Z3SwitchVarsInvMap z3_sw_vars_inv
        +Z3BrEdgesMap z3_br_edges
        +Z3BrEdgesInvMap z3_br_edges_inv
        +size_t num_literal_structs
        +size_t num_declared_structs
        +InsertZExpr(z3::expr) unsigned
        +GetQualType(llvm::Type*) clang::QualType
    }
```

The context maintains several important mappings:

- `value_decls`: Maps LLVM values to their corresponding Clang declarations
- `type_decls`: Maps LLVM types to their corresponding Clang type declarations
- `use_provenance`: Tracks the origin of each Clang expression in terms of the LLVM value it came from
- `z3_exprs`, `z3_sw_vars`, `z3_br_edges`: Maps for Z3 integration with switch statements and branch conditions

Sources: [include/rellic/AST/Util.h:11-66](), [lib/AST/Util.cpp:399-535]()

## IR to AST Translation

The translation from LLVM IR to Clang AST is handled by the `IRToASTVisitor` class, which implements a visitor pattern to traverse the LLVM IR module and generate corresponding Clang AST nodes.

### Expression and Statement Generation

```mermaid
flowchart TD
    IRToASTVisitor["IRToASTVisitor"] --> ExprGen["ExprGen"]
    IRToASTVisitor --> StmtGen["StmtGen"]
    
    subgraph "ExprGen Methods"
        CreateConstantExpr["CreateConstantExpr"]
        CreateLiteralExpr["CreateLiteralExpr"]
        CreateOperandExpr["CreateOperandExpr"]
        VisitBinaryOperator["visitBinaryOperator"]
        VisitCmpInst["visitCmpInst"]
        VisitCallInst["visitCallInst"]
        VisitGetElementPtrInst["visitGetElementPtrInst"]
        VisitCastInst["visitCastInst"]
    end
    
    subgraph "StmtGen Methods"
        VisitStoreInst["visitStoreInst"]
        VisitReturnInst["visitReturnInst"]
        VisitAllocaInst["visitAllocaInst"]
        VisitBranchInst["visitBranchInst"]
        VisitSwitchInst["visitSwitchInst"]
    end
    
    ExprGen --> CreateConstantExpr
    ExprGen --> CreateLiteralExpr
    ExprGen --> CreateOperandExpr
    ExprGen --> VisitBinaryOperator
    ExprGen --> VisitCmpInst
    ExprGen --> VisitCallInst
    ExprGen --> VisitGetElementPtrInst
    ExprGen --> VisitCastInst
    
    StmtGen --> VisitStoreInst
    StmtGen --> VisitReturnInst
    StmtGen --> VisitAllocaInst
    StmtGen --> VisitBranchInst
    StmtGen --> VisitSwitchInst
```

The translation process uses two key components:

1. **ExprGen**: Handles expression generation for LLVM instructions and values
2. **StmtGen**: Handles statement generation for LLVM instructions that produce side effects

The process follows these general steps:

1. The `IRToASTVisitor` traverses the LLVM module, visiting global variables and functions
2. For each function, it creates corresponding function declaration and body 
3. Function bodies are populated by translating basic blocks into structured C code
4. LLVM instructions are mapped to Clang expressions and statements using appropriate visitor methods

Sources: [lib/AST/IRToASTVisitor.cpp:27-1067]()

### Example: Translating Binary Operations

Binary operations in LLVM IR are translated to corresponding Clang binary operations, with adjustments for type differences and operator semantics:

```
LLVM:  %result = add i32 %a, %b
Clang: result = a + b;
```

The `visitBinaryOperator` method handles this translation:

```cpp
clang::Expr *ExprGen::visitBinaryOperator(llvm::BinaryOperator &inst) {
  // Get operands
  auto lhs{CreateOperandExpr(inst.getOperandUse(0))};
  auto rhs{CreateOperandExpr(inst.getOperandUse(1))};
  
  // Create appropriate binary operation based on LLVM opcode
  switch (inst.getOpcode()) {
    case llvm::BinaryOperator::Add:
    case llvm::BinaryOperator::FAdd:
      return ast.CreateAdd(lhs, rhs);
    // ... other operations
  }
}
```

Sources: [lib/AST/IRToASTVisitor.cpp:672-752]()

## ASTBuilder

The `ASTBuilder` class provides a high-level API for creating Clang AST nodes. It handles precedence and parenthesization for expressions, which is essential for generating valid C code.

```mermaid
classDiagram
    class ASTBuilder {
        -clang::ASTUnit& unit
        -clang::ASTContext& ctx
        -clang::Sema& sema
        +GetLeastIntTypeForBitWidth(size, sign) QualType
        +GetLeastRealTypeForBitWidth(size) QualType
        +CreateIntLit(APSInt) IntegerLiteral*
        +CreateStrLit(string) StringLiteral*
        +CreateFPLit(APFloat) Expr*
        +CreateNull() Expr*
        +CreateVarDecl(DeclContext*, QualType, string) VarDecl*
        +CreateFunctionDecl(DeclContext*, QualType, string) FunctionDecl*
        +CreateStructDecl(DeclContext*, string) RecordDecl*
        +CreateFieldDecl(RecordDecl*, QualType, string) FieldDecl*
        +CreateDeclRef(ValueDecl*) DeclRefExpr*
        +CreateCStyleCast(QualType, Expr*) CStyleCastExpr*
        +CreateUnaryOp(UO_Kind, Expr*) UnaryOperator*
        +CreateBinaryOp(BO_Kind, Expr*, Expr*) BinaryOperator*
        +CreateConditional(Expr*, Expr*, Expr*) ConditionalOperator*
        +CreateArraySub(Expr*, Expr*) ArraySubscriptExpr*
        +CreateCall(Expr*, vector<Expr*>) CallExpr*
    }
```

The `ASTBuilder` provides methods for creating:

- Literal values (integers, floating-point, strings)
- Variable, function, and type declarations
- Expressions (unary/binary operations, casts, function calls)
- Statements (compound, if, while, return)

It also handles type conversion and inference, ensuring that the generated AST has proper types.

Sources: [include/rellic/AST/ASTBuilder.h:22-318](), [lib/AST/ASTBuilder.cpp:25-551]()

## AST Transformation Passes

After the initial AST is created, Rellic applies a series of transformation passes to improve the quality of the generated code. These passes simplify expressions, eliminate dead code, and improve control flow structure.

```mermaid
classDiagram
    class ASTPass {
        <<abstract>>
        +Run()
        #RunImpl()
    }
    
    class TransformVisitor {
        <<abstract>>
        -substitutions: map
        +RunImpl()
        +VisitStmt()
    }
    
    ASTPass <|-- TransformVisitor
    ASTPass <|-- Z3CondSimplify
    ASTPass <|-- ExprCombine
    ASTPass <|-- DeadStmtElim
    
    TransformVisitor <|-- CondBasedRefine
    TransformVisitor <|-- ReachBasedRefine
    TransformVisitor <|-- LoopRefine
    TransformVisitor <|-- NestedCondProp
    
    class ExprCombine {
        +VisitCStyleCastExpr()
        +VisitUnaryOperator()
        +VisitBinaryOperator()
        +VisitArraySubscriptExpr()
        +VisitMemberExpr()
        +VisitParenExpr()
        +RunImpl()
    }
```

### Expression Combination (ExprCombine)

The `ExprCombine` pass applies pattern-matching rules to simplify expressions. For example:

- `*&expr` → `expr`
- `(type)const` → `const` (with appropriate type)
- `!(comparison)` → negated comparison (e.g., `!(a < b)` → `a >= b`)
- `(&base)[0]` → `base`

The pass uses a rule-based approach, where each rule identifies a pattern and provides a substitution.

```cpp
class DerefAddrOfRule : public InferenceRule {
public:
  DerefAddrOfRule()
    : InferenceRule(unaryOperator(
        stmt().bind("deref"), hasOperatorName("*"),
        has(ignoringParenImpCasts(unaryOperator(hasOperatorName("&")))))) {}

  // Match function
  void run(const MatchFinder::MatchResult &result) override {
    match = result.Nodes.getNodeAs<clang::UnaryOperator>("deref");
  }

  // Substitution function
  clang::Stmt *GetOrCreateSubstitution(DecompilationContext &dec_ctx,
                                     clang::Stmt *stmt) override {
    auto deref = clang::cast<clang::UnaryOperator>(stmt);
    auto subexpr = deref->getSubExpr()->IgnoreParenImpCasts();
    auto addr_of = clang::cast<clang::UnaryOperator>(subexpr);
    return addr_of->getSubExpr();
  }
};
```

Sources: [lib/AST/ExprCombine.cpp:27-606]()

## Type System

Rellic maintains a mapping between LLVM types and Clang types through the `TypeProvider` interface and its implementations. The `GetQualType` method in `DecompilationContext` handles the conversion from LLVM types to Clang types.

```mermaid
flowchart TD
    DecompilationContext["DecompilationContext"] --> TypeProvider["TypeProvider"]
    TypeProvider --> TypeProviderCombiner["TypeProviderCombiner"]
    TypeProviderCombiner --> BuilderTypeProvider["BuilderTypeProvider"]
    TypeProviderCombiner --> DebugTypeProvider["DebugTypeProvider"]
    
    subgraph "LLVM Types"
        IntegerType["IntegerType"]
        PointerType["PointerType"]
        FunctionType["FunctionType"]
        StructType["StructType"]
        ArrayType["ArrayType"]
    end
    
    subgraph "Clang Types"
        BuiltinType["BuiltinType"]
        PointerQualType["PointerQualType"]
        FunctionProtoType["FunctionProtoType"]
        RecordType["RecordType"]
        ConstantArrayType["ConstantArrayType"]
    end
    
    IntegerType --> GetQualType["GetQualType()"] --> BuiltinType
    PointerType --> GetQualType --> PointerQualType
    FunctionType --> GetQualType --> FunctionProtoType
    StructType --> GetQualType --> RecordType
    ArrayType --> GetQualType --> ConstantArrayType
```

The type conversion handles various LLVM types:

- Integer types: Mapped to Clang integer types with appropriate width and signedness
- Pointer types: Mapped to Clang pointer types
- Function types: Mapped to Clang function prototype types
- Structure types: Generated as Clang record types with fields
- Array types: Mapped to Clang constant array types

Sources: [lib/AST/Util.cpp:414-535]()

## Z3 Integration

Rellic uses the Z3 theorem prover for symbolic reasoning and condition simplification. This is particularly important for recovering high-level control flow from the lower-level LLVM control flow.

```mermaid
flowchart TD
    subgraph "Z3 Integration"
        Z3Expr["Z3 Expression"]
        HeavySimplify["HeavySimplify()"]
        Prove["Prove()"]
        OrderById["OrderById()"]
        ConvertExpr["ConvertExpr()"]
    end
    
    subgraph "Branch Conditions"
        BranchInst["Branch Instruction"]
        SwitchInst["Switch Instruction"]
        Z3BrEdges["z3_br_edges"]
        Z3SwVars["z3_sw_vars"]
    end
    
    BranchInst --> Z3BrEdges --> Z3Expr
    SwitchInst --> Z3SwVars --> Z3Expr
    
    Z3Expr --> HeavySimplify
    Z3Expr --> Prove
    Z3Expr --> OrderById
    Z3Expr --> ConvertExpr --> ClangExpr["Clang Expression"]
```

The Z3 integration provides:

1. Conversion between Z3 expressions and Clang expressions
2. Simplification of logical conditions
3. Proving logical relations between conditions
4. Ordering of expressions to maintain consistent representation

The `ConvertExpr` method translates Z3 expressions back to Clang expressions:

```cpp
clang::Expr *IRToASTVisitor::ConvertExpr(z3::expr expr) {
  if (expr.decl().decl_kind() == Z3_OP_EQ) {
    // Handle switch case conditions
    // ...
  }
  
  // Handle branch edge conditions
  if (dec_ctx.z3_br_edges_inv.find(hash) != dec_ctx.z3_br_edges_inv.end()) {
    // ...
  }

  switch (expr.decl().decl_kind()) {
    case Z3_OP_TRUE:
      return ast.CreateTrue();
    case Z3_OP_FALSE:
      return ast.CreateFalse();
    case Z3_OP_AND: {
      // Build binary AND expressions
      // ...
    }
    case Z3_OP_OR: {
      // Build binary OR expressions
      // ...
    }
    // ... other operations
  }
}
```

Sources: [lib/AST/IRToASTVisitor.cpp:64-154](), [lib/AST/Util.cpp:339-397]()

## Provenance Tracking

Rellic maintains "provenance" information to track the origin of each AST node in terms of the LLVM instruction or value that produced it. This is essential for various transformations and for debugging the decompilation process.

```mermaid
flowchart TD
    LLVMValue["LLVM Value"] --> CreateOperandExpr["CreateOperandExpr()"]
    LLVMInst["LLVM Instruction"] --> Visit["visit()"]
    
    CreateOperandExpr --> ClangExpr["Clang Expression"]
    Visit --> ClangExpr
    
    ClangExpr --> UseProvenance["use_provenance map"]
    UseProvenance --> LLVMValue
    UseProvenance --> LLVMInst
    
    subgraph "Transformation Passes"
        ExprCombine["ExprCombine"]
        Z3CondSimplify["Z3CondSimplify"]
    end
    
    ExprCombine --> CopyProvenance["CopyProvenance()"]
    Z3CondSimplify --> CopyProvenance
    
    CopyProvenance --> UseProvenance
```

The `use_provenance` map in `DecompilationContext` stores this mapping, and the `CopyProvenance` function ensures that provenance information is maintained during transformations.

Sources: [include/rellic/AST/Util.h:45-49](), [lib/AST/IRToASTVisitor.cpp:397](), [lib/AST/ExprCombine.cpp:49]()

## Conclusion

Rellic's internal architecture follows a staged pipeline approach to decompile LLVM bitcode to C code. The key components are:

1. **IRToASTVisitor**: Translates LLVM IR to Clang AST
2. **ASTBuilder**: Provides utilities for creating Clang AST nodes
3. **AST Transformation Passes**: Refine and simplify the generated AST
4. **Type System**: Maps between LLVM and Clang types
5. **Z3 Integration**: Provides symbolic reasoning for control flow recovery

Understanding these components is essential for contributing to or extending Rellic's capabilities.

---

