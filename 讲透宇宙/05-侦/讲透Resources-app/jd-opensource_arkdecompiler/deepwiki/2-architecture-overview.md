<!-- source: DeepWiki mcp.deepwiki.com · repo jd-opensource/arkdecompiler · page 2 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast.h](ast.h)
- [astgen.h](astgen.h)
- [xabc.cpp](xabc.cpp)

</details>



This document describes the overall system architecture of arkdecompiler, a tool that decompiles Panda bytecode files (`.abc`) into human-readable ArkTS source code (`.ts`). The architecture follows a multi-stage pipeline design, transforming bytecode through intermediate representations before generating the final source output.

For detailed information about the core decompilation engine, see [Core Decompilation System](#3). For specifics about the main executable orchestration, see [Decompilation Pipeline](#4).

## System Purpose and Components

The arkdecompiler system consists of four main stages: input processing, IR construction, AST generation, and output generation. Each stage transforms the data through well-defined intermediate representations, allowing for modular processing and optimization.

### Overall Data Flow Architecture

```mermaid
graph TD
    subgraph "Stage 1: Input Processing"
        ABC["demo.abc<br/>(Panda Bytecode File)"]
        DISASM["panda::disasm::Disassembler"]
        PANDASM["pandasm::Program<br/>(Assembly Representation)"]
        MAPS["PandaFileToPandaAsmMaps<br/>(Symbol Resolution)"]
    end
    
    subgraph "Stage 2: IR Construction"
        IRBUILDER["compiler::IrBuilder<br/>(Bytecode to IR)"]
        GRAPH["compiler::Graph<br/>(SSA Form IR)"]
        OPTPASS["Optimization Pipeline<br/>(ValNum, Lowering, RegAlloc)"]
    end
    
    subgraph "Stage 3: AST Generation"
        ASTGEN["AstGen Class<br/>(IR to AST Translator)"]
        VISITOR["GraphVisitor Pattern<br/>(Instruction Dispatch)"]
        ASTNODES["es2panda::ir Nodes<br/>(ECMAScript AST)"]
        PARSERPROG["es2panda::parser::Program<br/>(AST Container)"]
    end
    
    subgraph "Stage 4: Output Generation"
        ARKTSGEN["ArkTSGen<br/>(AST Traverser)"]
        TSOUTPUT["demo.ts<br/>(ArkTS Source Code)"]
    end
    
    ABC --> DISASM
    DISASM --> PANDASM
    DISASM --> MAPS
    PANDASM --> IRBUILDER
    MAPS --> IRBUILDER
    IRBUILDER --> GRAPH
    GRAPH --> OPTPASS
    OPTPASS --> ASTGEN
    ASTGEN --> VISITOR
    VISITOR --> ASTNODES
    ASTNODES --> PARSERPROG
    PARSERPROG --> ARKTSGEN
    ARKTSGEN --> TSOUTPUT
```

Sources: [xabc.cpp:1-449](), [astgen.h:1-537]()

## Main System Components

### Orchestration Layer

The `xabc` executable serves as the main orchestrator, coordinating all decompilation stages. The primary entry point processes input files and manages the transformation pipeline.

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `main()` | Entry point and argument processing | File I/O setup, disassembler initialization |
| `DecompileBytecode()` | High-level decompilation control | Memory management, result coordination |
| `DecompileFunction()` | Per-function decompilation | IR building, optimization, AST generation |

Sources: [xabc.cpp:403-448](), [xabc.cpp:356-373](), [xabc.cpp:193-271]()

### Core Processing Engine

The `AstGen` class implements the core decompilation logic, converting compiler IR graphs into ECMAScript AST nodes using the visitor pattern.

```mermaid
graph TB
    subgraph "AstGen Core System"
        ASTGENCLASS["AstGen<br/>(Main Coordinator)"]
        GRAPHVISITOR["GraphVisitor<br/>(Base Pattern)"]
        
        subgraph "Instruction Visitors"
            VISITECMA["VisitEcma<br/>(~300+ Intrinsics)"]
            VISITIF["VisitIf/VisitIfImm<br/>(Control Flow)"]
            VISITPHI["VisitPhi<br/>(SSA Merges)"]
            VISITCONST["VisitConstant<br/>(Literals)"]
            VISITRET["VisitReturn<br/>(Function Returns)"]
            VISITTRY["VisitTry<br/>(Exception Handling)"]
        end
        
        subgraph "State Management"
            REGMAP["reg2expression<br/>(Register Mappings)"]
            BBMAP["bb2lexicalenvstack<br/>(Scope Tracking)"]
            IDMAP["id2expression<br/>(Instruction Cache)"]
            LOOPMAP["loop2type<br/>(Loop Analysis)"]
        end
    end
    
    ASTGENCLASS --> GRAPHVISITOR
    GRAPHVISITOR --> VISITECMA
    GRAPHVISITOR --> VISITIF
    GRAPHVISITOR --> VISITPHI
    GRAPHVISITOR --> VISITCONST
    GRAPHVISITOR --> VISITRET
    GRAPHVISITOR --> VISITTRY
    
    ASTGENCLASS -.-> REGMAP
    ASTGENCLASS -.-> BBMAP
    ASTGENCLASS -.-> IDMAP
    ASTGENCLASS -.-> LOOPMAP
```

Sources: [astgen.h:18-146](), [astgen.h:455-533]()

### AST Node Generation System

The system generates ECMAScript-compatible AST nodes using the es2panda framework. Each visitor method creates specific node types based on the IR instruction being processed.

| Instruction Type | Visitor Method | AST Node Output |
|------------------|----------------|-----------------|
| ECMA Intrinsics | `VisitEcma` | BinaryExpression, CallExpression, etc. |
| Control Flow | `VisitIf`, `VisitIfImm` | IfStatement, ConditionalExpression |
| Constants | `VisitConstant` | NumberLiteral, StringLiteral, BooleanLiteral |
| Variables | `VisitPhi` | Identifier, AssignmentExpression |
| Functions | `VisitReturn` | ReturnStatement |
| Exceptions | `VisitTry` | TryStatement, CatchClause |

Sources: [astgen.h:107-126](), [ast.h:1-111]()

## Memory and State Management

### Expression and Register Mapping

The `AstGen` system maintains several mapping structures to track the relationship between IR elements and generated AST nodes.

```mermaid
graph LR
    subgraph "Input Tracking"
        IRREG["IR Registers<br/>(compiler::Register)"]
        IRID["Instruction IDs<br/>(uint32_t)"]
        IRBB["Basic Blocks<br/>(BasicBlock*)"]
    end
    
    subgraph "Mapping Tables"
        REG2EXPR["reg2expression<br/>Map<Register, Expression*>"]
        ID2EXPR["id2expression<br/>Map<uint32_t, Expression*>"]
        BB2ACC["bb2acc2expression<br/>Map<BasicBlock*, Expression*>"]
        BB2LEX["bb2lexicalenvstack<br/>Map<BasicBlock*, LexicalEnvStack*>"]
    end
    
    subgraph "AST Output"
        EXPRESSIONS["es2panda::ir::Expression*"]
        IDENTIFIERS["es2panda::ir::Identifier*"]
        LITERALS["es2panda::ir Literals"]
    end
    
    IRREG --> REG2EXPR
    IRID --> ID2EXPR
    IRBB --> BB2ACC
    IRBB --> BB2LEX
    
    REG2EXPR --> EXPRESSIONS
    ID2EXPR --> EXPRESSIONS
    BB2ACC --> EXPRESSIONS
    BB2LEX --> IDENTIFIERS
    
    EXPRESSIONS --> IDENTIFIERS
    EXPRESSIONS --> LITERALS
```

Sources: [astgen.h:242-282](), [astgen.h:503-510]()

### Control Flow and Loop Handling

The system tracks control flow structures and converts them into appropriate AST constructs, with special handling for loops and conditional statements.

| Control Structure | IR Representation | AST Output | Tracking Method |
|-------------------|-------------------|------------|-----------------|
| While Loops | `IsLoopHeader()` | `WhileStatement` | `loop2type[Loop] = 0` |
| Do-While Loops | Back edge analysis | `DoWhileStatement` | `loop2type[Loop] = 1` |
| If Statements | `IfInst`, `IfImmInst` | `IfStatement` | `specialblockid` set |
| Try-Catch | `TryInst` | `TryStatement` | `tyrid2trystatement` map |

Sources: [astgen.h:355-379](), [astgen.h:487-514]()

## Integration Points

### ES2PANDA Framework Integration

The system integrates with the es2panda parser framework to generate standards-compliant ECMAScript AST nodes.

```mermaid
graph TB
    subgraph "es2panda Integration"
        PROGRAM["es2panda::parser::Program<br/>(AST Container)"]
        ALLOCATOR["ArenaAllocator<br/>(Memory Management)"]
        ASTROOT["es2panda::ir::BlockStatement<br/>(Program Root)"]
        
        subgraph "AST Node Types"
            STATEMENTS["ir::Statement Types<br/>(Function, Block, Return)"]
            EXPRESSIONS["ir::Expression Types<br/>(Binary, Call, Member)"]
            LITERALS["ir::Literal Types<br/>(Number, String, Boolean)"]
        end
    end
    
    subgraph "AstGen Methods"
        ALLOCNODE["AllocNode<T><br/>(Node Factory)"]
        SETEXPR["set_expression_by_register<br/>(State Update)"]
        ADDSTMT["add_insAst_to_blockstatemnt<br/>(Tree Building)"]
    end
    
    PROGRAM --> ALLOCATOR
    ALLOCATOR --> ASTROOT
    ASTROOT --> STATEMENTS
    ASTROOT --> EXPRESSIONS
    ASTROOT --> LITERALS
    
    ALLOCNODE --> STATEMENTS
    ALLOCNODE --> EXPRESSIONS
    ALLOCNODE --> LITERALS
    SETEXPR --> ALLOCNODE
    ADDSTMT --> ASTROOT
```

Sources: [astgen.h:130-139](), [astgen.h:323-338](), [xabc.cpp:314-320]()

### Compiler IR Interface

The system interfaces with the Panda compiler's intermediate representation through well-defined visitor patterns and graph traversal mechanisms.

| Interface Component | Purpose | Key Methods |
|---------------------|---------|-------------|
| `BytecodeOptIrInterface` | Symbol resolution and metadata | `GetMethodIdByOffset()` |
| `compiler::Graph` | IR graph representation | `GetBlocksRPO()`, `RunPass<T>()` |
| `compiler::GraphVisitor` | Traversal pattern | `VisitDefault()`, instruction visitors |
| `compiler::BasicBlock` | Control flow representation | `GetPredsBlocks()`, `GetSuccsBlocks()` |

Sources: [xabc.cpp:204-206](), [astgen.h:103-106](), [astgen.h:141-146]()

---

