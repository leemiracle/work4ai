<!-- source: DeepWiki mcp.deepwiki.com · repo modular/modular · extra page Parser & Semantic Analysis (Decl Resolution, Overloads, Types) · fetched 2026-11-17 -->

# Parser & Semantic Analysis (Decl Resolution, Overloads, Types)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mojo/include/Mojo/LITDialect/LITAttrs.h](Mojo/include/Mojo/LITDialect/LITAttrs.h)
- [Mojo/include/Mojo/MojoParser/ASTDecl.h](Mojo/include/Mojo/MojoParser/ASTDecl.h)
- [Mojo/include/Mojo/MojoParser/ASTType.h](Mojo/include/Mojo/MojoParser/ASTType.h)
- [Mojo/include/Mojo/MojoParser/DeclResolver.h](Mojo/include/Mojo/MojoParser/DeclResolver.h)
- [Mojo/include/Mojo/MojoParser/ExprNode.h](Mojo/include/Mojo/MojoParser/ExprNode.h)
- [Mojo/include/Mojo/MojoParser/ModuleLoader.h](Mojo/include/Mojo/MojoParser/ModuleLoader.h)
- [Mojo/include/Mojo/MojoParser/SharedState.h](Mojo/include/Mojo/MojoParser/SharedState.h)
- [Mojo/lib/LITDialect/LITAttrs.cpp](Mojo/lib/LITDialect/LITAttrs.cpp)
- [Mojo/lib/MojoParser/ASTDecl.cpp](Mojo/lib/MojoParser/ASTDecl.cpp)
- [Mojo/lib/MojoParser/ASTPrinter.cpp](Mojo/lib/MojoParser/ASTPrinter.cpp)
- [Mojo/lib/MojoParser/ASTType.cpp](Mojo/lib/MojoParser/ASTType.cpp)
- [Mojo/lib/MojoParser/ClosureEmitter.cpp](Mojo/lib/MojoParser/ClosureEmitter.cpp)
- [Mojo/lib/MojoParser/ClosureEmitter.h](Mojo/lib/MojoParser/ClosureEmitter.h)
- [Mojo/lib/MojoParser/DLValues.cpp](Mojo/lib/MojoParser/DLValues.cpp)
- [Mojo/lib/MojoParser/DLValues.h](Mojo/lib/MojoParser/DLValues.h)
- [Mojo/lib/MojoParser/DeclResolution.cpp](Mojo/lib/MojoParser/DeclResolution.cpp)
- [Mojo/lib/MojoParser/DeclResolver.cpp](Mojo/lib/MojoParser/DeclResolver.cpp)
- [Mojo/lib/MojoParser/EntryPoint.cpp](Mojo/lib/MojoParser/EntryPoint.cpp)
- [Mojo/lib/MojoParser/ExprConversions.cpp](Mojo/lib/MojoParser/ExprConversions.cpp)
- [Mojo/lib/MojoParser/ExprNodePrinters.cpp](Mojo/lib/MojoParser/ExprNodePrinters.cpp)
- [Mojo/lib/MojoParser/ExprNodes.cpp](Mojo/lib/MojoParser/ExprNodes.cpp)
- [Mojo/lib/MojoParser/ExprNodes.h](Mojo/lib/MojoParser/ExprNodes.h)
- [Mojo/lib/MojoParser/ExprPatterns.cpp](Mojo/lib/MojoParser/ExprPatterns.cpp)
- [Mojo/lib/MojoParser/ExprPatterns.h](Mojo/lib/MojoParser/ExprPatterns.h)
- [Mojo/lib/MojoParser/IREmitter.cpp](Mojo/lib/MojoParser/IREmitter.cpp)
- [Mojo/lib/MojoParser/IREmitter.h](Mojo/lib/MojoParser/IREmitter.h)
- [Mojo/lib/MojoParser/IRValues.cpp](Mojo/lib/MojoParser/IRValues.cpp)
- [Mojo/lib/MojoParser/ModuleLoader.cpp](Mojo/lib/MojoParser/ModuleLoader.cpp)
- [Mojo/lib/MojoParser/ModuleStore.h](Mojo/lib/MojoParser/ModuleStore.h)
- [Mojo/lib/MojoParser/MojoUtils.cpp](Mojo/lib/MojoParser/MojoUtils.cpp)
- [Mojo/lib/MojoParser/MojoUtils.h](Mojo/lib/MojoParser/MojoUtils.h)
- [Mojo/lib/MojoParser/OverloadFitness.cpp](Mojo/lib/MojoParser/OverloadFitness.cpp)
- [Mojo/lib/MojoParser/OverloadSet.cpp](Mojo/lib/MojoParser/OverloadSet.cpp)
- [Mojo/lib/MojoParser/OverloadSet.h](Mojo/lib/MojoParser/OverloadSet.h)
- [Mojo/lib/MojoParser/ParamBindings.cpp](Mojo/lib/MojoParser/ParamBindings.cpp)
- [Mojo/lib/MojoParser/ParamBindings.h](Mojo/lib/MojoParser/ParamBindings.h)
- [Mojo/lib/MojoParser/ParamInf.cpp](Mojo/lib/MojoParser/ParamInf.cpp)
- [Mojo/lib/MojoParser/ParamMatcher.cpp](Mojo/lib/MojoParser/ParamMatcher.cpp)
- [Mojo/lib/MojoParser/ParamMatcher.h](Mojo/lib/MojoParser/ParamMatcher.h)
- [Mojo/lib/MojoParser/ParserStmts.cpp](Mojo/lib/MojoParser/ParserStmts.cpp)
- [Mojo/lib/MojoParser/SharedState.cpp](Mojo/lib/MojoParser/SharedState.cpp)
- [Mojo/lib/MojoParser/Signatures.cpp](Mojo/lib/MojoParser/Signatures.cpp)
- [Mojo/lib/MojoParser/StructEmitter.cpp](Mojo/lib/MojoParser/StructEmitter.cpp)
- [Mojo/lib/MojoParser/StructEmitter.h](Mojo/lib/MojoParser/StructEmitter.h)
- [Mojo/lib/MojoParser/Traits.cpp](Mojo/lib/MojoParser/Traits.cpp)
- [Mojo/proposals/enums.md](Mojo/proposals/enums.md)
- [Mojo/proposals/pattern-matching.md](Mojo/proposals/pattern-matching.md)
- [Mojo/stdlib/std/memory/address_space.mojo](Mojo/stdlib/std/memory/address_space.mojo)
- [Mojo/stdlib/std/testing/suite.mojo](Mojo/stdlib/std/testing/suite.mojo)
- [Mojo/test/mojo-integration/pattern_matching.mojo](Mojo/test/mojo-integration/pattern_matching.mojo)
- [Mojo/test/mojo-integration/unified_closure_fn_to_extension.mojo](Mojo/test/mojo-integration/unified_closure_fn_to_extension.mojo)
- [Mojo/test/mojo-integration/unified_closure_param_trait.mojo](Mojo/test/mojo-integration/unified_closure_param_trait.mojo)
- [Mojo/test/mojo-parser/closures/unified_closures_parametric_trait.mojo](Mojo/test/mojo-parser/closures/unified_closures_parametric_trait.mojo)
- [Mojo/test/mojo-parser/decls/fn_def_decls_errors.mojo](Mojo/test/mojo-parser/decls/fn_def_decls_errors.mojo)
- [Mojo/test/mojo-parser/decls/mutually_recursive_special_members.mojo](Mojo/test/mojo-parser/decls/mutually_recursive_special_members.mojo)
- [Mojo/test/mojo-parser/decls/struct_conditional_trait_conformance_errors.mojo](Mojo/test/mojo-parser/decls/struct_conditional_trait_conformance_errors.mojo)
- [Mojo/test/mojo-parser/exprs/expressions_errors.mojo](Mojo/test/mojo-parser/exprs/expressions_errors.mojo)
- [Mojo/test/mojo-parser/exprs/getitem_setitem_emission.mojo](Mojo/test/mojo-parser/exprs/getitem_setitem_emission.mojo)
- [Mojo/test/mojo-parser/exprs/getitem_setitem_emission_errors.mojo](Mojo/test/mojo-parser/exprs/getitem_setitem_emission_errors.mojo)
- [Mojo/test/mojo-parser/exprs/list_exprs.mojo](Mojo/test/mojo-parser/exprs/list_exprs.mojo)
- [Mojo/test/mojo-parser/exprs/transfer_into_borrowed_arg_fixit.mojo](Mojo/test/mojo-parser/exprs/transfer_into_borrowed_arg_fixit.mojo)
- [Mojo/test/mojo-parser/implicit_conversion_dependent_param_type.mojo](Mojo/test/mojo-parser/implicit_conversion_dependent_param_type.mojo)
- [Mojo/test/mojo-parser/import/import_fn_scope_no_leak.mojo](Mojo/test/mojo-parser/import/import_fn_scope_no_leak.mojo)
- [Mojo/test/mojo-parser/statements/match.mojo](Mojo/test/mojo-parser/statements/match.mojo)
- [Mojo/test/mojo-parser/statements/match_diags.mojo](Mojo/test/mojo-parser/statements/match_diags.mojo)
- [Mojo/test/test-packages/std/builtin/stubs.mojo](Mojo/test/test-packages/std/builtin/stubs.mojo)

</details>



This page documents the Mojo front-end pipeline, which transforms source code into a semantically verified Abstract Syntax Tree (AST) and subsequently into the **LIT (Lightning)** MLIR dialect. The pipeline encompasses declaration resolution, type checking, overload resolution, parameter inference, closure emission, pattern matching, and diagnostic reporting.

---

## 1. Pipeline Overview & AST Building

The Mojo front-end follows a multi-phase compilation model to support circular references, forward references, and lazy name binding. The process is orchestrated by `DeclResolver` [Mojo/lib/MojoParser/DeclResolution.cpp:63-78]() and `IREmitter` [Mojo/lib/MojoParser/IREmitter.cpp:138-147]().

1.  **Parsing & AST Building**: `ParserBase` consumes tokens from the `Lexer` and constructs `ExprNode` objects for expressions and `ASTDecl` objects for declarations [Mojo/lib/MojoParser/ParserStmts.cpp:68-98]().
2.  **Declaration Resolution**: `DeclResolver` binds names to scopes and resolves signatures lazily [Mojo/lib/MojoParser/DeclResolution.cpp:63-124]().
3.  **Semantic Analysis**: `IREmitter` performs type checking, implicit conversions, overload ranking, and parameter binding [Mojo/lib/MojoParser/IREmitter.cpp:138-147]().
4.  **IR Emission**: The final front-end step lowers the AST into LIT dialect operations such as `LIT::FnOp`, `LIT::CallOp`, and control flow operators [Mojo/lib/MojoParser/ClosureEmitter.cpp:108-161]().

### Data Flow: Source to LIT IR

The following diagram bridges natural language source concepts to specific code entities and output MLIR targets within the compiler codebase.

**Diagram: Front-end Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Source["Mojo Source Code"]
        DocStr["Docstrings"]
        Decor["@decorators"]
        MatchStmt["match statement"]
    end

    subgraph "Code Entity Space"
        ParserBase["ParserBase"]
        ASTNode["ExprNode / ASTDecl"]
        DeclResolver["DeclResolver"]
        IREmitter["IREmitter"]
        SharedState["SharedState"]
        ClosureEmitter["ClosureEmitter"]
        PatternMatchBuilder["PatternMatchBuilder"]
    end

    subgraph "MLIR Target Space"
        FnOp["LIT::FnOp"]
        CallOp["LIT::CallOp"]
        StructDeclOp["LIT::StructDeclOp"]
        DocStringAttr["LIT::DocStringAttr"]
        HLCFMatchOp["HLCF::MatchOp"]
    end

    Source --> ParserBase
    ParserBase --> ASTNode
    ASTNode --> DeclResolver
    DeclResolver --> SharedState
    SharedState --> IREmitter
    IREmitter --> FnOp
    IREmitter --> CallOp
    ASTNode -- "Closure Analysis" --> ClosureEmitter
    DocStr --> DocStringAttr
    MatchStmt --> PatternMatchBuilder
    PatternMatchBuilder --> HLCFMatchOp
```
Sources: [Mojo/lib/MojoParser/DeclResolution.cpp:14-40](), [Mojo/lib/MojoParser/ClosureEmitter.cpp:18-29](), [Mojo/lib/MojoParser/ExprPatterns.cpp:44-52]()

---

## 2. Declaration Resolution

Declarations in Mojo (modules, structs, functions, aliases) are represented by subclasses of `ASTDecl` [Mojo/include/Mojo/MojoParser/ASTDecl.h:63-83]() and resolved lazily via `DeclResolver` [Mojo/lib/MojoParser/DeclResolution.cpp:63-78]().

### Resolution Phases and Kinds
A declaration transitions through explicit resolution states managed by virtual methods on `ASTDecl` [Mojo/include/Mojo/MojoParser/ASTDecl.h:85-97]():
*   **Signature Resolution**: `ASTDecl::resolveSignature` parses and validates parameter lists and return types before name binding [Mojo/include/Mojo/MojoParser/ASTDecl.h:86-90]().
*   **Body Resolution**: `ASTDecl::resolveBody` lowers statements and inner declarations into MLIR blocks and operations [Mojo/include/Mojo/MojoParser/ASTDecl.h:92-96]().

### Decorator Support
Decorators are categorized into signature or body decorators [Mojo/lib/MojoParser/DeclResolution.cpp:110-123]():
*   **Signature Decorators**: Applied during signature resolution before binding [Mojo/lib/MojoParser/DeclResolution.cpp:110-123]().
*   **Body Decorators**: Deferred until body resolution completes via `SharedState` [Mojo/lib/MojoParser/DeclResolution.cpp:110-123]().
*   The `ParserBase::parseDecorators` function parses decorator expressions, enforces indentation rules, and diagnoses syntax errors [Mojo/lib/MojoParser/ParserStmts.cpp:146-186]().

Sources: [Mojo/lib/MojoParser/DeclResolution.cpp:63-140](), [Mojo/include/Mojo/MojoParser/ASTDecl.h:63-96](), [Mojo/lib/MojoParser/ParserStmts.cpp:146-186]()

---

## 3. Type System, Signatures, and Refinement

Mojo's type system is encapsulated by `ASTType` and primitive MLIR types, heavily utilizing `RefType` (`!lit.ref`) to manage memory locations, lifetimes, and mutability.

### Reference Types and Origin Analysis
`RefType` tracks the underlying element type along with an `origin` attribute used for lifetime checking and borrow semantics [Mojo/lib/MojoParser/IREmitter.cpp:66-78](). 
*   `IREmitter::extractOriginOf` inspects expressions to extract origin specifiers and address spaces [Mojo/lib/MojoParser/Signatures.cpp:107-117]().
*   `maybeApplyTypeRefinement` performs store-time type refinement on finalized `VarDeclOp` operations, updating placeholder reference shapes once the store emission reveals the final storage type [Mojo/lib/MojoParser/IREmitter.cpp:63-64]().

Sources: [Mojo/lib/MojoParser/IREmitter.cpp:63-131](), [Mojo/lib/MojoParser/Signatures.cpp:107-117]()

---

## 4. Closure and Method Promotion

Nested functions capturing local variables from enclosing scopes are processed through a dedicated closure pipeline implemented in `ClosureEmitter` [Mojo/lib/MojoParser/ClosureEmitter.cpp:73-76]().

### Closure Emission
*   **Storage Structs**: `emitInitializerCall` instantiates the captured state storage struct, creating a `VarDeclOp` and invoking its constructor [Mojo/lib/MojoParser/ClosureEmitter.cpp:88-107]().
*   **Forwarding Calls**: `emitForwardingCall` generates synthetic forwarding shims to route arguments with proper conventions (`ByRefResult`, `OwnedMem`, variadic packs `*args`, `**kwargs`) [Mojo/lib/MojoParser/ClosureEmitter.cpp:109-161]().

**Diagram: Closure Transformation Flow**
```mermaid
flowchart TD
    Nested["Nested Function (Capturing)"] --> Analysis["ClosureEmitter::collectClosureExternalRefs"]
    Analysis --> Struct["Create Storage Struct (emitInitializerCall)"]
    Struct --> Lift["liftClosureIntoMethod"]
    Lift --> Wrap["createClosureTrait"]
    Wrap --> Emit["emitClosure"]
    Emit --> Result["LIT IR (Struct + Method)"]
```
Sources: [Mojo/lib/MojoParser/ClosureEmitter.cpp:73-161]()

---

## 5. Pattern Matching and Diagnostics

Pattern matching (`match`/`case`) is lowered through `PatternMatchBuilder` into access paths and check lists [Mojo/lib/MojoParser/ExprPatterns.cpp:48-52]().

### Pattern Matching Architecture
*   `PatternPath`: Represents an access path into the match subject (e.g., tuple element `$[index]`, struct field `$.fieldName`) [Mojo/lib/MojoParser/ExprPatterns.cpp:86-116]().
*   `PatternCommand`: Represents individual match actions, such as equality checks (`Equal`), enum tag checks (`EnumTag`), list length checks (`ListLength`), or binding declarations (`Bind`) [Mojo/lib/MojoParser/ExprPatterns.cpp:124-196]().
*   **Diagnostics**: The compiler reports exhaustiveness warnings, unreachable arms, and ownership/copy violations for non-copyable types (`SomeLinearType`) when bindings require implicit copies across guarded or alternative paths [Mojo/test/mojo-parser/statements/match_diags.mojo:30-36]().

**Diagram: Pattern Matching Pipeline**
```mermaid
graph TD
    SourceCode["Mojo Source: match statement"] --> ParserBase["ParserBase::parseStmt"]
    ParserBase --> MatchStmtNode["MatchStmtNode (AST)"]
    MatchStmtNode --> PatternMatchBuilder["PatternMatchBuilder::buildCheckList"]
    PatternMatchBuilder --> PatternCommands["List of PatternCommand"]
    PatternCommands --> IREmitter["IREmitter (lowers commands)"]
    IREmitter --> HLCFMatchOp["HLCF::MatchOp / HLCF::IfOp"]
    HLCFMatchOp --> LITOps["LIT::CallOp, LIT::VarDeclOp"]

    subgraph PatternCommand Details
        PatternCommands -- "PatternPath" --> PatternPathDetails["PatternPath"]
        PatternCommands -- "PatternDeclKind" --> PatternDeclKindDetails["PatternDeclKind"]
    end
```
Sources: [Mojo/lib/MojoParser/ExprPatterns.cpp:48-206](), [Mojo/test/mojo-parser/statements/match.mojo:39-99](), [Mojo/test/mojo-parser/statements/match_diags.mojo:30-58]()

---

