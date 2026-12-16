<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/capa · page 2 Rule System · fetched 2026-11-16 -->

# Rule System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [capa/engine.py](capa/engine.py)
- [capa/features/common.py](capa/features/common.py)
- [capa/features/insn.py](capa/features/insn.py)
- [capa/ida/plugin/README.md](capa/ida/plugin/README.md)
- [capa/rules/__init__.py](capa/rules/__init__.py)
- [doc/limitations.md](doc/limitations.md)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_rules.py](tests/test_rules.py)

</details>



The Rule System is the core engine driving capa's capability detection. It defines how rules are structured, validated, and evaluated against features extracted from programs. This page explains the architecture and operation of the rule system, showing how rules are represented internally and how the matching engine works.

For information about the specific format of rules and how to write them, see [Rule Format](#2.1). For details on the matching engine's implementation, see [Rule Matching Engine](#2.2).

## Overview of the Rule System

The rule system consists of several key components that work together to match program capabilities:

```mermaid
flowchart TD
    subgraph "Rule System Components"
        R["Rules (YAML)"] --> RP["Rule Parser"]
        RP --> RS["Rule Set"]
        
        subgraph "Rule Structure"
            M["Metadata"] --- S["Scopes"]
            S --- F["Features"]
            F --- ST["Statements"]
        end
        
        subgraph "Matching Engine"
            ME["Matcher"] --> RES["Results"]
            ST --> LOps["Logical Operators"]
            LOps --- AND["And"]
            LOps --- OR["Or"]
            LOps --- NOT["Not"]
            LOps --- SOME["Some"]
            LOps --- RNG["Range"]
        end
        
        FS["Feature Set"] --> ME
    end
```

Sources: [capa/rules/__init__.py:85-121](capa/rules/__init__.py:85-121), [capa/engine.py:39-73](capa/engine.py:39-73)

The rule system takes YAML-formatted rules, parses them into structured rule objects, and evaluates them against features extracted from binaries to determine which capabilities are present.

## Rule Components and Structure

A rule in capa consists of metadata and a logical structure of features that need to be present to identify a capability.

```mermaid
classDiagram
    class Rule {
        +name: string
        +meta: Metadata
        +scopes: Scopes
        +statement: Statement
        +evaluate()
    }
    
    class Scopes {
        +static: Scope|None
        +dynamic: Scope|None
        +from_dict()
    }
    
    class Scope {
        <<enum>>
        FILE
        PROCESS
        THREAD
        SPAN_OF_CALLS
        CALL
        FUNCTION
        BASIC_BLOCK
        INSTRUCTION
        GLOBAL
    }
    
    class Statement {
        +name: string
        +description: string
        +evaluate()
    }
    
    class Feature {
        +name: string
        +value: Any
        +description: string
        +evaluate()
    }
    
    class LogicalOperator {
        +children: List
        +evaluate()
    }
    
    Statement <|-- LogicalOperator
    Statement <|-- Feature
    LogicalOperator <|-- And
    LogicalOperator <|-- Or
    LogicalOperator <|-- Not
    LogicalOperator <|-- Some
    LogicalOperator <|-- Range
    LogicalOperator <|-- Subscope
    
    Rule *-- Scopes
    Rule *-- Statement
    Scopes *-- Scope
```

Sources: [capa/rules/__init__.py:123-178](capa/rules/__init__.py:123-178), [capa/engine.py:40-133](capa/engine.py:40-133)

### Rule Metadata

Each rule contains metadata that describes its purpose, scope, and attribution:

```
rule:
  meta:
    name: create TCP socket
    namespace: communication/socket/tcp
    authors:
      - william.ballenthin@mandiant.com
      - joakim@intezer.com
    scopes:
      static: basic block
      dynamic: call
    mbc:
      - Communication::Socket Communication::Create TCP Socket [C0001.011]
    examples:
      - Practical Malware Analysis Lab 01-01.dll_:0x10001010
```

The metadata helps organize rules and provides context about what capabilities they detect.

Sources: [README.md:254-284](README.md:254-284), [capa/rules/__init__.py:61-82](capa/rules/__init__.py:61-82)

### Scopes

Capa supports two main types of scopes: static and dynamic. The scope determines at what level of granularity the rule applies.

```mermaid
flowchart TD
    subgraph "Static Scopes"
        direction TB
        file_static["File"] --> function["Function"]
        function --> basic_block["Basic Block"]
        basic_block --> instruction["Instruction"]
    end
    
    subgraph "Dynamic Scopes"
        direction TB
        file_dynamic["File"] --> process["Process"]
        process --> thread["Thread"]
        thread --> span_of_calls["Span of Calls"]
        span_of_calls --> call["Call"]
    end
```

Sources: [capa/rules/__init__.py:85-121](capa/rules/__init__.py:85-121), [capa/rules/__init__.py:600-634](capa/rules/__init__.py:600-634)

Each scope has specific features that can be used within it. For example, API calls can be matched at the instruction level in static analysis or at the call level in dynamic analysis.

### Features

Features are the basic elements that capa extracts from a program and matches against rules. Different types of features are supported:

| Feature Type | Description | Example in Rule | Scope |
|--------------|-------------|----------------|-------|
| API | API function call | `api: CreateFileA` | instruction, call |
| String | Text string | `string: "hello world"` | instruction, call, file, etc. |
| Number | Numeric constant | `number: 0x40` | instruction, call |
| Bytes | Byte sequence | `bytes: DE AD BE EF` | instruction |
| Characteristic | Program property | `characteristic: stack string` | instruction, basic block, etc. |
| Mnemonic | Assembly instruction | `mnemonic: xor` | instruction |
| Offset | Memory offset | `offset: 0x20` | instruction |
| OS/Format/Arch | Program attributes | `os: windows` | all |

Sources: [capa/rules/__init__.py:180-258](capa/rules/__init__.py:180-258), [capa/features/common.py:128-533](capa/features/common.py:128-533), [capa/features/insn.py:30-177](capa/features/insn.py:30-177)

## Rule Statements and Logical Structure

Rules use logical statements to combine features in meaningful ways. The rule system supports:

```mermaid
flowchart TD
    subgraph "Rule Statements"
        start["Statement"] --> and["and"]
        start --> or["or"]
        start --> not["not"]
        start --> some["n or more"]
        start --> range["count(feature): range"]
        start --> subscope["subscope"]
        
        and --> f1["feature1"]
        and --> f2["feature2"]
        or --> f3["feature3"]
        or --> f4["feature4"]
        not --> f5["feature5"]
        some --> f6["feature6"]
        some --> f7["feature7"]
        range --> f8["feature8"]
        subscope --> f9["nested statements"]
    end
```

Sources: [capa/engine.py:39-289](capa/engine.py:39-289), [capa/rules/__init__.py:637-839](capa/rules/__init__.py:637-839)

### Logical Operators

The rule system supports these core logical operators:

1. **And**: Matches when all child statements are true
2. **Or**: Matches when any child statement is true  
3. **Not**: Matches when the child statement is false
4. **Some**: Matches when at least N child statements are true
5. **Range**: Matches when a feature appears within a specified count range
6. **Subscope**: Creates a hierarchical match context

Here's a simplified example of how these are represented in a rule:

```
features:
  - or:
    - and:
      - api: CreateFileA
      - string: "log.txt"
    - and:
      - api: fopen
      - string: "w+"
```

Sources: [capa/engine.py:99-262](capa/engine.py:99-262), [tests/test_engine.py:31-157](tests/test_engine.py:31-157)

## Rule Matching Process

The rule matching process evaluates rule statements against a set of extracted features.

```mermaid
sequenceDiagram
    participant Extractor as "Feature Extractor"
    participant FeatureSet as "Feature Set"
    participant Matcher as "Rule Matcher"
    participant Rule as "Rule"
    participant Result as "Result Document"
    
    Extractor->>FeatureSet: Extract features from program
    Matcher->>FeatureSet: Get features
    Matcher->>Rule: Evaluate rule
    Rule->>Rule: Evaluate statement tree
    Rule->>FeatureSet: Check features
    FeatureSet-->>Rule: Return matching features
    Rule-->>Matcher: Return result (Success/Failure)
    Matcher->>Result: Add matches to result document
```

Sources: [capa/engine.py:302-346](capa/engine.py:302-346), [capa/features/common.py:70-125](capa/features/common.py:70-125)

### Evaluation Strategy

The rule matching engine uses a short-circuit evaluation strategy to efficiently process rules:

1. For `And` operators: Stop evaluating as soon as a child statement fails
2. For `Or` operators: Stop evaluating as soon as a child statement succeeds
3. For `Some` operators: Count successes and stop when the required count is reached

This strategy improves performance, especially for complex rules with many statements.

```mermaid
flowchart TD
    subgraph "Rule Evaluation"
        R["Rule"] --> S["Statement Tree"]
        S --> E["Evaluate"]
        E --> SC{"Short Circuit?"}
        SC -->|"Yes"| SCE["Evaluate with early return"]
        SC -->|"No"| FCE["Evaluate all children"]
        SCE --> RES["Result"]
        FCE --> RES
    end
```

Sources: [capa/engine.py:113-162](capa/engine.py:113-162), [tests/test_engine.py:134-157](tests/test_engine.py:134-157)

## Rule Set Management

Capa organizes rules into rule sets, which handle rule loading, caching, and dependency management.

```mermaid
classDiagram
    class RuleSet {
        +file_rules: List[Rule]
        +function_rules: List[Rule]
        +basic_block_rules: List[Rule]
        +instruction_rules: List[Rule]
        +process_rules: List[Rule]
        +thread_rules: List[Rule]
        +span_of_calls_rules: List[Rule]
        +call_rules: List[Rule]
        +load_rules_from_directory(path)
        +load_rule(path)
    }
    
    class Rule {
        +name: string
        +meta: dict
        +scopes: Scopes
        +statement: Statement
        +from_yaml(text)
        +evaluate(features)
    }
    
    RuleSet o-- Rule : contains
```

Rules are organized by scope for efficient application during analysis. The rule set also handles rule dependencies to ensure that rules are evaluated in the correct order.

Sources: [capa/rules/__init__.py:1000-1500](capa/rules/__init__.py:1000-1500) (approximate lines)

## Integration with Feature Extractors

The rule system is designed to work with various feature extractors that extract information from different program formats:

```mermaid
flowchart LR
    subgraph "Feature Extractors"
        PE["PE Extractor"]
        ELF["ELF Extractor"]
        DOT["DotNet Extractor"]
        IDA["IDA Extractor"]
        VIV["Vivisect Extractor"]
        BIN["BinNinja Extractor"]
        GHID["Ghidra Extractor"]
        DYN["Dynamic Extractors"]
    end
    
    subgraph "Features"
        API["API Calls"]
        STR["Strings"]
        NUM["Numbers"]
        BYTE["Bytes"]
        CHAR["Characteristics"]
        MNE["Mnemonics"]
    end
    
    subgraph "Rule System"
        RULE["Rule Parser"]
        MATCH["Matcher"]
        RESULT["Result Document"]
    end
    
    PE --> Features
    ELF --> Features
    DOT --> Features
    IDA --> Features
    VIV --> Features
    BIN --> Features
    GHID --> Features
    DYN --> Features
    
    Features --> MATCH
    RULE --> MATCH
    MATCH --> RESULT
```

This modular design allows capa to support multiple binary formats and analysis backends while using the same rule system.

Sources: [capa/rules/__init__.py:180-258](capa/rules/__init__.py:180-258)

## Limitations of the Rule System

The rule system has some inherent limitations:

1. **Wrapper Functions**: Capa doesn't automatically detect capabilities across multiple nested function calls
2. **Loop Scope**: There's no dedicated scope for detecting patterns within loops
3. **Packers and Obfuscation**: The rule system may miss capabilities in obfuscated code

These limitations are documented to help users understand when capa might not detect certain capabilities.

Sources: [doc/limitations.md:1-52](doc/limitations.md:1-52)

## Explorer Integration

The rule system integrates with the capa explorer plugin for IDA Pro, allowing analysts to interactively explore rule matches:

```mermaid
flowchart TD
    subgraph "capa Rule System"
        RS["Rule Set"]
        ME["Matching Engine"]
        RD["Result Document"]
    end
    
    subgraph "capa Explorer Plugin"
        UI["Explorer UI"]
        FE["Feature Extractor"]
        RV["Result Viewer"]
        RG["Rule Generator"]
    end
    
    RS --> ME
    FE --> ME
    ME --> RD
    RD --> RV
    UI --- RV
    UI --- RG
    RG --> RS
```

This integration allows analysts to see exactly why a rule matched and what features contributed to the match.

Sources: [capa/ida/plugin/README.md:1-129](capa/ida/plugin/README.md:1-129)

## Summary

The capa rule system provides a powerful and flexible way to define and match capabilities in executable files. It combines a rich feature set with logical operators to create rules that can detect complex behaviors. The system supports both static and dynamic analysis, with different scopes for each analysis type.

Understanding the rule system is essential for both using capa effectively and for writing new rules to detect additional capabilities.

---

