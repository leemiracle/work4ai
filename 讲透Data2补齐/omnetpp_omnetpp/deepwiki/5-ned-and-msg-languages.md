<!-- source: DeepWiki mcp.deepwiki.com · repo omnetpp/omnetpp · page 5 NED and MSG Languages · fetched 2026-11-22 -->

# NED and MSG Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/etc/msg2.dtd](doc/etc/msg2.dtd)
- [src/nedxml/msg2.lex](src/nedxml/msg2.lex)
- [src/nedxml/msg2.y](src/nedxml/msg2.y)
- [src/nedxml/msganalyzer.cc](src/nedxml/msganalyzer.cc)
- [src/nedxml/msganalyzer.h](src/nedxml/msganalyzer.h)
- [src/nedxml/msgcodegenerator.cc](src/nedxml/msgcodegenerator.cc)
- [src/nedxml/msgcodegenerator.h](src/nedxml/msgcodegenerator.h)
- [src/nedxml/msgcompiler.cc](src/nedxml/msgcompiler.cc)
- [src/nedxml/msgcompiler.h](src/nedxml/msgcompiler.h)
- [src/nedxml/msggenerator.cc](src/nedxml/msggenerator.cc)
- [src/nedxml/msggenerator.h](src/nedxml/msggenerator.h)
- [src/nedxml/msgparser.cc](src/nedxml/msgparser.cc)
- [src/nedxml/msgparser.h](src/nedxml/msgparser.h)
- [src/nedxml/msgtypetable.cc](src/nedxml/msgtypetable.cc)
- [src/nedxml/msgtypetable.h](src/nedxml/msgtypetable.h)
- [src/nedxml/msgyyutil.cc](src/nedxml/msgyyutil.cc)
- [src/nedxml/ned2.lex](src/nedxml/ned2.lex)
- [src/nedxml/ned2.y](src/nedxml/ned2.y)
- [src/nedxml/nedparser.cc](src/nedxml/nedparser.cc)
- [src/nedxml/nedparser.h](src/nedxml/nedparser.h)
- [src/nedxml/nedyyutil.cc](src/nedxml/nedyyutil.cc)
- [src/nedxml/nedyyutil.h](src/nedxml/nedyyutil.h)
- [src/nedxml/yydefs.h](src/nedxml/yydefs.h)
- [src/nedxml/yyutil.cc](src/nedxml/yyutil.cc)
- [src/nedxml/yyutil.h](src/nedxml/yyutil.h)
- [test/core/msg_class_cplusplus_1.test](test/core/msg_class_cplusplus_1.test)
- [test/core/msg_class_recursion_1.test](test/core/msg_class_recursion_1.test)

</details>



## Introduction

The NED (Network Description) and MSG (Message Definition) languages are foundational domain-specific languages in the OMNeT++ framework. They allow modelers to describe network topologies and message structures at a high level, which the framework then translates into simulation components or C++ code. This separation of structure (NED/MSG) from behavior (C++ simple modules) is a core architectural principle of OMNeT++.

## Language Processing Architecture

The processing of these languages involves parsing source files into an Abstract Syntax Tree (AST), validating the tree, and either using it to build the network at runtime (NED) or generating C++ source code (MSG). The `nedxml` library provides the common infrastructure for both languages, including the `ASTNode` base class. The parsers are implemented using Flex and Bison, specifically `ned2.y`/`ned2.lex` [src/nedxml/ned2.y:1-15]() and `msg2.y`/`msg2.lex` [src/nedxml/msg2.y:1-15]().

### Code Entity Mapping: From Source to AST
The following diagram illustrates how the `nedxml` library components map language source files to internal code entities.

**NED/MSG Translation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Files)"
        NED_FILE[".ned file"]
        MSG_FILE[".msg file"]
    end

    subgraph "Code Entity Space (nedxml library)"
        NP["NedParser"]
        MP["MsgParser"]
        AST["ASTNode / NedElement"]
        MC["MsgCompiler"]
        MA["MsgAnalyzer"]
        CG["MsgCodeGenerator"]
        TABLE["MsgTypeTable"]
    end

    NED_FILE -->|"[src/nedxml/ned2.y]"| NP
    MSG_FILE -->|"[src/nedxml/msg2.y]"| MP
    NP --> AST
    MP --> AST
    AST -->|"[src/nedxml/msgcompiler.cc:103]"| MC
    MC -->|"[src/nedxml/msganalyzer.cc:103]"| MA
    MA -->|"[src/nedxml/msganalyzer.cc:57]"| TABLE
    TABLE -->|"[src/nedxml/msgcodegenerator.cc:23]"| CG
    CG -->|".h / .cc"| CPP["Generated C++"]
```
Sources: [src/nedxml/ned2.y:70-75](), [src/nedxml/msg2.y:55-60](), [src/nedxml/msgcompiler.cc:103-105](), [src/nedxml/msganalyzer.cc:103-105](), [src/nedxml/msgcodegenerator.cc:65-78](), [src/nedxml/msgtypetable.h:39-41]()

## The NED Language

NED allows for the hierarchical description of a network. It defines `simple` modules (the C++ atoms), `compound` modules (the containers), and `channels` (the links).

- **Network Building**: At runtime, the network builder instantiates `cModule` and `cChannel` objects based on NED declarations. Built-in channels like `IdealChannel`, `DelayChannel`, and `DatarateChannel` are predefined in `NedParser` [src/nedxml/nedparser.cc:45-78]().
- **Parsing**: The grammar is defined in `ned2.y` [src/nedxml/ned2.y:27-45](). It supports keywords for topology definition such as `submodules`, `connections`, and `gates` [src/nedxml/ned2.y:30]().
- **Lexical Analysis**: The `ned2.lex` file defines tokens for NED, including complex types like `volatile` parameters and `xml` types [src/nedxml/ned2.lex:88-94]().
- **Expressions**: NED parameters support a rich expression system, including units and operators like `spaceship` (`<=>`) [src/nedxml/ned2.y:41]().

For details on syntax and the runtime builder, see **[NED Language and Network Building](#5.1)**.

## The MSG Language

The MSG language defines the data structures that travel between modules. The `opp_msgtool` utility compiles these into C++ classes derived from `cMessage` or `cPacket` [src/nedxml/msgcodegenerator.cc:43]().

### Message Compilation Pipeline
The compiler performs a multi-stage analysis using `MsgAnalyzer` to populate a `MsgTypeTable`, which `MsgCodeGenerator` then uses to produce C++ files [src/nedxml/msganalyzer.cc:103-105]()[src/nedxml/msgcodegenerator.cc:65-78]().

**MSG Compilation Flow**
```mermaid
flowchart LR
    subgraph "Analysis Stage"
        TABLE["MsgTypeTable"]
        ANALYZER["MsgAnalyzer"]
    end

    subgraph "Generation Stage"
        GEN["MsgCodeGenerator"]
        BASE["_Base Class"]
    end

    ANALYZER -->|"[src/nedxml/msganalyzer.cc:107]"| TABLE
    TABLE -->|"[src/nedxml/msgtypetable.h:76]"| GEN
    GEN -->|"[src/nedxml/msgcompiler.cc:38]"| BASE
    GEN -->|"[src/nedxml/msgcodegenerator.cc:70]"| HEADER["Class_m.h"]
    GEN -->|"[src/nedxml/msgcodegenerator.cc:74]"| SOURCE["Class_m.cc"]
```
Sources: [src/nedxml/msganalyzer.cc:107-122](), [src/nedxml/msgtypetable.h:76-96](), [src/nedxml/msgcompiler.cc:38-40](), [src/nedxml/msgcodegenerator.cc:65-78]()

- **C++ Modernization**: The MSG compiler supports properties like `@enum` for `enum class` declarations [src/nedxml/msgcompiler.cc:47]() and `@baseType` for underlying types [src/nedxml/msgcompiler.cc:48]().
- **Customization**: Using the `@customize` property allows developers to extend generated classes by generating a `_Base` class where logic can be overridden [src/nedxml/msgcompiler.cc:38]().
- **Parsim Support**: The generator produces boilerplate for `doParsimPacking` and `doParsimUnpacking` for standard containers like `std::vector`, `std::list`, and `std::map` to support parallel simulation [src/nedxml/msgcodegenerator.cc:95-215]().

For details on the compiler pipeline and code generation, see **[MSG Compiler and Code Generation](#5.2)**.

## IDE Tooling

The OMNeT++ IDE provides specialized Eclipse-based editors:
- **NED Editor**: Supports a graphical view for drawing topologies and a text view with syntax highlighting.
- **MSG Editor**: Provides syntax highlighting and validation for message definitions.
- **Documentation**: The documentation generator (`opp_neddoc`) uses the AST to produce hyperlinked HTML references for NED and MSG types.

For details on the Eclipse-based editors and documentation generator, see **[IDE NED and MSG Editors](#5.3)**.

## Command-Line Utilities

Primary tools are provided for CLI-based workflows:
- `opp_nedtool`: Used for validating NED files and converting between NED and XML.
- `opp_msgtool`: The primary message compiler utility [src/nedxml/msgcodegenerator.cc:43](). It handles the full pipeline from parsing `.msg` files to generating `.h` and `.cc` files.

Sources: [src/nedxml/msgcodegenerator.cc:43](), [src/nedxml/msgcompiler.cc:35-70]()

---

