<!-- source: DeepWiki mcp.deepwiki.com · repo steveicarus/iverilog · page 5 VHDL Support · fetched 2026-11-19 -->

# VHDL Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vhdlpp/architec.cc](vhdlpp/architec.cc)
- [vhdlpp/architec.h](vhdlpp/architec.h)
- [vhdlpp/architec_elaborate.cc](vhdlpp/architec_elaborate.cc)
- [vhdlpp/architec_emit.cc](vhdlpp/architec_emit.cc)
- [vhdlpp/debug.cc](vhdlpp/debug.cc)
- [vhdlpp/expression.cc](vhdlpp/expression.cc)
- [vhdlpp/expression.h](vhdlpp/expression.h)
- [vhdlpp/expression_debug.cc](vhdlpp/expression_debug.cc)
- [vhdlpp/expression_elaborate.cc](vhdlpp/expression_elaborate.cc)
- [vhdlpp/expression_emit.cc](vhdlpp/expression_emit.cc)
- [vhdlpp/expression_evaluate.cc](vhdlpp/expression_evaluate.cc)
- [vhdlpp/expression_stream.cc](vhdlpp/expression_stream.cc)
- [vhdlpp/library.cc](vhdlpp/library.cc)
- [vhdlpp/package.cc](vhdlpp/package.cc)
- [vhdlpp/package.h](vhdlpp/package.h)
- [vhdlpp/package_emit.cc](vhdlpp/package_emit.cc)
- [vhdlpp/parse.y](vhdlpp/parse.y)
- [vhdlpp/parse_misc.cc](vhdlpp/parse_misc.cc)
- [vhdlpp/parse_misc.h](vhdlpp/parse_misc.h)
- [vhdlpp/scope.cc](vhdlpp/scope.cc)
- [vhdlpp/scope.h](vhdlpp/scope.h)
- [vhdlpp/vtype.cc](vhdlpp/vtype.cc)
- [vhdlpp/vtype.h](vhdlpp/vtype.h)
- [vhdlpp/vtype_emit.cc](vhdlpp/vtype_emit.cc)
- [vhdlpp/vtype_stream.cc](vhdlpp/vtype_stream.cc)

</details>



This document describes the VHDL support in Icarus Verilog. Icarus Verilog includes a VHDL preprocessor and parser system that allows it to process VHDL source code alongside Verilog. This enables simulation of mixed-language designs where some modules are written in VHDL and others in Verilog.

## VHDL Compilation Flow

The VHDL support in Icarus Verilog follows a multi-stage compilation process that transforms VHDL source code into a form that can be processed by the Icarus Verilog simulation engine.

```mermaid
flowchart LR
    A["VHDL Source"] --> B["Parser\n(parse.y)"]
    B --> C["Parse Tree\n(Expressions, Entities, etc.)"]
    C --> D["Elaboration\n(Type Resolution, Semantic Checks)"]
    D --> E["Verilog Code Emission"]
    E --> F["Integration with Verilog Compilation"]
```

The VHDL code first passes through the VHDL parser, which creates a parse tree representing the VHDL constructs. This parse tree is then elaborated to resolve types and check semantics. Finally, the elaborated VHDL is converted to equivalent Verilog code, which is then processed by the Icarus Verilog compiler alongside any native Verilog code in the design.

Sources: [vhdlpp/parse.y:1-210](), [vhdlpp/expression_elaborate.cc:1-50](), [vhdlpp/expression_emit.cc:1-40]()

## VHDL Parser

The VHDL parser is implemented using Bison/Yacc and is defined in `parse.y`. It recognizes VHDL syntax and builds up expressions, entities, architectures, and other VHDL constructs into an internal representation.

The parser processes VHDL language constructs including:

| VHDL Construct | Description | Implementation |
|----------------|-------------|----------------|
| Entity Declarations | Defines module interfaces | Entity and InterfacePort classes |
| Architecture Bodies | Implements entity functionality | Architecture class |
| Processes | Sequential behavior | ProcessStatement class |
| Concurrent Statements | Parallel behavior | Various Statement classes |
| Type Declarations | Custom data types | VType hierarchy |
| Package Declarations | Shared definitions | Package class |

The parser maintains a current scope context to track declarations and bindings within the VHDL code structure.

```mermaid
flowchart TD
    A["VHDL Source"] --> B["Lexical Analysis\n(identify tokens)"]
    B --> C["Syntactic Analysis\n(build parse tree)"]
    C --> D["Named Entity Resolution\n(scoping)"]
    D --> E["Create Expression Trees"]
    E --> F["Create Architectural Elements"]
```

Sources: [vhdlpp/parse.y:72-143](), [vhdlpp/parse.y:394-447]()

## Expression System

VHDL expressions are represented by a comprehensive class hierarchy rooted at the `Expression` class. This hierarchy captures the full range of VHDL expressions from simple literals to complex function calls and aggregates.

```mermaid
classDiagram
    class Expression {
        <<abstract>>
        +elaborate_expr()
        +emit()
        +evaluate()
        +probe_type()
    }
    
    Expression <|-- ExpUnary
    Expression <|-- ExpBinary
    Expression <|-- ExpName
    Expression <|-- ExpAggregate
    Expression <|-- ExpFunc
    Expression <|-- ExpInteger
    Expression <|-- ExpReal
    Expression <|-- ExpAttribute
    Expression <|-- ExpConditional
    
    ExpUnary <|-- ExpUAbs
    ExpUnary <|-- ExpUNot
    ExpUnary <|-- ExpEdge
    
    ExpBinary <|-- ExpArithmetic
    ExpBinary <|-- ExpLogical
    ExpBinary <|-- ExpRelation
    
    ExpAttribute <|-- ExpObjAttribute
    ExpAttribute <|-- ExpTypeAttribute

    class ExpBinary {
        +operand1_: Expression*
        +operand2_: Expression*
    }
    
    class ExpName {
        +name_: perm_string
        +indices_: list<Expression*>*
    }
    
    class ExpAggregate {
        +elements_: vector<element_t*>
        +aggregate_: vector<choice_element>
    }
```

Key aspects of the expression system:

1. **Elaboration**: Each expression can elaborate itself in a given context to resolve types and check semantics
2. **Emission**: Each expression can emit Verilog code equivalent to the VHDL expression
3. **Evaluation**: Constant expressions can be evaluated at compile time
4. **Type Probing**: Expressions can determine their result type in a given context

Sources: [vhdlpp/expression.h:72-164](), [vhdlpp/expression_elaborate.cc:38-213](), [vhdlpp/expression_emit.cc:65-104]()

## Type System

The VHDL type system is implemented through a hierarchy of classes derived from the `VType` base class. This system represents the rich type system of VHDL, including primitive types, arrays, records, and enumerations.

```mermaid
classDiagram
    class VType {
        <<abstract>>
        +clone(): VType*
        +elaborate()
        +emit_def()
        +type_match()
        +write_to_stream()
    }
    
    VType <|-- VTypePrimitive
    VType <|-- VTypeArray
    VType <|-- VTypeRecord
    VType <|-- VTypeEnum
    VType <|-- VTypeRange
    VType <|-- VTypeDef
    
    VTypeRange <|-- VTypeRangeConst
    VTypeRange <|-- VTypeRangeExpr
    
    VTypeDef <|-- VSubTypeDef
    
    class VTypePrimitive {
        +enum type_t {BIT, INTEGER, NATURAL, REAL, STDLOGIC, TIME}
        +type_: type_t
    }
    
    class VTypeArray {
        +etype_: const VType*
        +ranges_: vector<range_t>
        +element_type()
    }
    
    class VTypeRecord {
        +elements_: vector<element_t*>
        +element_by_name()
    }
    
    class VTypeDef {
        +name_: perm_string
        +type_: const VType*
    }
```

The type system handles:

- **Primitive Types**: Basic types like BIT, INTEGER, REAL, etc.
- **Array Types**: Multi-dimensional arrays with range specifications
- **Record Types**: Composite types with named fields
- **Enumeration Types**: User-defined enumerated values
- **Type Definitions**: Named type declarations and subtypes
- **Range Types**: Types with specific range constraints

Types are used throughout the compilation process to check semantics, determine expression results, and generate appropriate Verilog code.

Sources: [vhdlpp/vtype.h:48-437](), [vhdlpp/vtype.cc:30-407](), [vhdlpp/vtype_emit.cc:33-292]()

## Architecture and Entity System

VHDL architectures and entities are represented by dedicated classes that capture the structure and behavior of VHDL designs.

```mermaid
classDiagram
    class Entity {
        +name_: perm_string
        +ports_: vector<InterfacePort*>
        +generics_: vector<InterfacePort*>
        +find_port()
        +find_generic()
    }
    
    class Architecture {
        +name_: perm_string
        +statements_: list<Statement*>
        +elaborate()
        +emit()
    }
    
    Architecture o-- "0..*" Statement
    
    class Statement {
        <<abstract>>
        +elaborate()
        +emit()
    }
    
    Statement <|-- ComponentInstantiation
    Statement <|-- ProcessStatement
    Statement <|-- SignalAssignment
    Statement <|-- GenerateStatement
    Statement <|-- ConcurrentAssignment
    
    GenerateStatement <|-- ForGenerate
    GenerateStatement <|-- IfGenerate
    
    class ProcessStatement {
        +sensitivity_list_: list<Expression*>*
        +statements_: list<SequentialStmt*>
    }
    
    class ComponentInstantiation {
        +iname_: perm_string
        +cname_: perm_string
        +port_map_: map<perm_string, Expression*>
        +generic_map_: map<perm_string, Expression*>
    }
```

The architecture and entity system represents the structural and behavioral aspects of VHDL designs:

1. **Entities** define module interfaces with ports and generics
2. **Architectures** implement entity functionality with concurrent statements
3. **Component Instantiations** instantiate entities within architectures
4. **Processes** define sequential behavior with sensitivity lists
5. **Generate Statements** create parameterized designs with conditional and iterative constructs

Sources: [vhdlpp/architec.h:39-200](), [vhdlpp/architec_elaborate.cc:30-164](), [vhdlpp/architec_emit.cc:33-97]()

## Library Support

The VHDL support includes a library system that handles package declarations, library clauses, and use clauses. This system allows VHDL code to import definitions from libraries such as the IEEE library.

```mermaid
flowchart TD
    A["library IEEE;
use IEEE.std_logic_1164.all;"] --> B["Library Search Path"]
    B --> C["Locate Library"]
    C --> D["Load Package"]
    D --> E["Import Declarations into Scope"]
```

Key features of the library system:

1. **Library Search Path**: Directories to search for libraries
2. **Library Clauses**: Declaring which libraries to use
3. **Use Clauses**: Importing specific packages from libraries
4. **Package Declarations**: User-defined packages
5. **Standard Libraries**: Built-in support for IEEE and STD libraries

The library system helps manage the scoping of declarations across VHDL compilation units and provides access to standard VHDL libraries like IEEE.std_logic_1164.

Sources: [vhdlpp/library.cc:40-146](), [vhdlpp/scope.h:51-110](), [vhdlpp/scope.cc:40-75]()

## Supported VHDL Constructs

The VHDL support in Icarus Verilog includes a substantial subset of the VHDL language. The table below outlines the main supported constructs:

| Category | Supported Constructs | Notes |
|----------|----------------------|-------|
| **Design Units** | Entity, Architecture, Package | Basic design structuring |
| **Types** | Bit, Integer, Natural, Real, StdLogic, Time | Primary primitive types |
| **Composite Types** | Arrays, Records, Enumerations | Complex data structures |
| **Objects** | Signal, Variable, Constant | State and value representation |
| **Expressions** | Arithmetic, Logical, Relational, Concatenation | Expression handling |
| **Statements** | Process, Assignment, If, Case, Loop | Behavioral descriptions |
| **Concurrent Statements** | Process, Component Instantiation, Generate | Parallel constructs |
| **Libraries** | IEEE, STD | Standard VHDL libraries |

The implementation focuses on constructs needed for simulation and does not necessarily support the full VHDL language specification. For comprehensive VHDL support, dedicated VHDL simulators may be more appropriate.

Sources: [vhdlpp/parse.y:274-310](), [vhdlpp/vtype.h:158-183](), [vhdlpp/library.cc:113-115]()

## Integration with Verilog

The VHDL support in Icarus Verilog is designed to integrate with the existing Verilog compilation and simulation infrastructure. VHDL code is translated to Verilog, allowing mixed-language designs to be simulated together.

```mermaid
flowchart LR
    subgraph "VHDL Flow"
        A["VHDL Source"] --> B["VHDL Parser"]
        B --> C["Elaboration"]
        C --> D["Verilog Emission"]
    end
    
    subgraph "Verilog Flow"
        E["Verilog Source"] --> F["Verilog Parser"]
        F --> G["Netlist"]
    end
    
    D --> G
    G --> H["VVP Runtime"]
```

The integration provides several benefits:

1. **Mixed-Language Simulation**: Simulate designs with both VHDL and Verilog components
2. **Unified Simulation Environment**: Use the same simulator for both languages
3. **Leverage Existing Tools**: Utilize Icarus Verilog's established simulation infrastructure
4. **Consistency**: Same simulation semantics across languages

The integration is implemented by translating VHDL constructs to their Verilog equivalents rather than maintaining separate compilation paths.

Sources: [vhdlpp/expression_emit.cc:65-104](), [vhdlpp/architec_emit.cc:57-97]()

## Limitations

The VHDL support in Icarus Verilog has some limitations compared to dedicated VHDL simulators:

1. **VHDL Standard Compliance**: May not support all features of recent VHDL standards
2. **Performance**: Translation to Verilog may introduce overhead
3. **Complex VHDL Constructs**: Some advanced VHDL features may have limited support
4. **Tool Integration**: Limited integration with VHDL-specific tools and workflows

The implementation focuses on providing practical VHDL support for mixed-language simulation rather than full VHDL language compliance.

Sources: [vhdlpp/parse.y:397-453](), [vhdlpp/expression_elaborate.cc:335-338]()

---

