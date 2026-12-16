# Page: YARA Overview

# YARA Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [README.md](README.md)
- [cli/yara.c](cli/yara.c)
- [cli/yarac.c](cli/yarac.c)
- [configure.ac](configure.ac)
- [docs/Makefile](docs/Makefile)
- [docs/capi.rst](docs/capi.rst)
- [docs/commandline.rst](docs/commandline.rst)
- [docs/conf.py](docs/conf.py)
- [docs/gettingstarted.rst](docs/gettingstarted.rst)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [docs/modules.rst](docs/modules.rst)
- [docs/writingmodules.rst](docs/writingmodules.rst)
- [docs/writingrules.rst](docs/writingrules.rst)
- [docs/yarapython.rst](docs/yarapython.rst)
- [libyara/include/yara/libyara.h](libyara/include/yara/libyara.h)
- [libyara/modules/module_list](libyara/modules/module_list)
- [yara.man](yara.man)

</details>



YARA is a pattern matching tool designed primarily for malware identification and classification. It allows security researchers and analysts to create descriptions of malware families based on textual or binary patterns found in files or memory, enabling the identification of related samples.

This document provides a high-level overview of YARA's architecture and components. For specific details about writing YARA rules, see [Writing Rules](#2). For information about using YARA modules, see [Module System](#5).

## Purpose and Core Features

YARA provides:
- A specialized rule language for defining patterns and conditions
- Support for text strings, hex patterns, and regular expressions
- Cross-platform compatibility (Windows, Linux, macOS)
- Multiple interfaces (command-line, C API, Python)
- Extensibility through modules
- Ability to scan files, directories, or process memory

## Core Architecture

At its heart, YARA consists of several interconnected components that handle different aspects of rule processing and pattern matching:

```mermaid
graph TD
    subgraph "Core Components"
        Rules["Rules Management<br>(rules.c)"] --- Scanner["Scanner<br>(scanner.c)"]
        Scanner --- RE["Regexp Engine<br>(re.c)"]
        Scanner --- AC["Aho-Corasick<br>(ahocorasick.c)"]
        Rules --- Compiler["Compiler<br>(compiler.c, parser.c)"]
        Compiler --- Grammar["Grammar Parser<br>(grammar.y)"]
        Compiler --- Lexer["Lexical Analyzer<br>(lexer.c)"]
        Compiler --- HexGrammar["Hex Grammar<br>(hex_grammar.y)"]
        Compiler --- RegexGrammar["Regex Grammar<br>(re_grammar.y)"]
        Grammar --- Atoms["Atom Extraction<br>(atoms.c)"]
    end
    
    subgraph "Memory Management"
        Arena["Arena Allocator<br>(arena.c)"] --- Object["Object Model<br>(object.c)"]
        Arena --- Rules
        Arena --- Compiler
    end
    
    subgraph "Module System"
        Object --- Modules["Module Interface"]
        Modules --- PE["PE Module"]
        Modules --- ELF["ELF Module"]
        Modules --- DotNet["DotNet Module"]
        Modules --- OtherMods["Other Modules..."]
    end
    
    subgraph "Interfaces"
        CLI["CLI Tools<br>(yara.c, yarac.c)"] --- Rules
        PyAPI["Python API<br>(yara-python)"] --- Rules
        CAPI["C API<br>(libyara.h)"] --- Rules
    end
```

Sources:
- libyara/include/yara/rules.h
- libyara/include/yara/scanner.h
- libyara/include/yara/compiler.h
- libyara/re.c
- libyara/ahocorasick.c
- cli/yara.c
- cli/yarac.c

## Rule Structure and Processing

YARA rules follow a specific structure and undergo a multi-stage processing pipeline:

### Rule Structure

```
rule example_rule : tag1 tag2
{
    meta:
        description = "Example rule"
        author = "Example Author"
    
    strings:
        $text_string = "suspicious text"
        $hex_string = { E2 34 A1 C8 23 FB }
        $regex = /suspicious\s+pattern/
    
    condition:
        $text_string or $hex_string or $regex
}
```

A rule consists of:
- Rule identifier and optional tags
- Optional metadata section with key-value pairs
- Optional strings section defining patterns to match
- Required condition section specifying when the rule should match

### Rule Processing Pipeline

```mermaid
flowchart LR
    subgraph "Rule Definition"
        RuleText["YARA Rule Text"] --> Lexer["Lexical Analysis<br>(lexer.c)"]
        Lexer --> Parser["Parsing<br>(grammar.y)"]
    end
    
    subgraph "Compilation"
        Parser --> AST["Abstract Syntax Tree"]
        AST --> StringExtraction["String Extraction"]
        StringExtraction --> RegexParsing["Regex Parsing<br>(re_grammar.y)"]
        StringExtraction --> HexParsing["Hex Parsing<br>(hex_grammar.y)"]
        RegexParsing & HexParsing --> AtomExtraction["Atom Extraction<br>(atoms.c)"]
        AtomExtraction --> ACAutomaton["Aho-Corasick Automaton<br>(ahocorasick.c)"]
        AST --> CodeGen["Code Generation<br>(parser.c)"]
        ACAutomaton & CodeGen --> CompiledRules["Compiled Rules<br>(YR_RULES)"]
    end
    
    subgraph "Scanning"
        CompiledRules --> ScanInit["Scanner Initialization<br>(scanner.c)"]
        ScanInit --> ScanFile["Scan File/Memory/Process"]
        ScanFile --> StringMatching["String Matching<br>(AC Automaton)"]
        StringMatching --> RegexVerification["Regex Verification<br>(re.c)"]
        RegexVerification --> ConditionEval["Condition Evaluation<br>(exec.c)"]
        ConditionEval --> Results["Match Results"]
    end
```

Sources:
- libyara/lexer.l
- libyara/grammar.y
- libyara/re_grammar.y
- libyara/hex_grammar.y
- libyara/atoms.c
- libyara/parser.c
- libyara/scanner.c
- libyara/exec.c
- docs/writingrules.rst

## Module System

YARA's functionality can be extended through modules that provide additional capabilities for analyzing specific file formats or data structures.

```mermaid
graph TD
    subgraph "Module Core"
        ModuleSystem["Module System<br>(modules.c)"] --- ModuleDefinition["Module Definition<br>(YR_MODULE)"]
        ModuleSystem --- ModuleObject["Module Object<br>(object.c)"]
    end
    
    subgraph "Module Lifecycle"
        ModuleDefinition --- Initialize["module_initialize()"]
        ModuleDefinition --- Load["module_load()"]
        ModuleDefinition --- Unload["module_unload()"]
        ModuleDefinition --- Finalize["module_finalize()"]
        ModuleDefinition --- Declarations["module_declarations()"]
    end
    
    subgraph "File Format Modules"
        ModuleSystem --- PE["PE Module<br>(pe.c)"]
        ModuleSystem --- ELF["ELF Module<br>(elf.c)"]
        ModuleSystem --- DotNet["DotNet Module<br>(dotnet.c)"]
        ModuleSystem --- Macho["Macho Module<br>(macho.c)"]
        ModuleSystem --- DEX["DEX Module<br>(dex.c)"]
    end
    
    subgraph "Utility Modules"
        ModuleSystem --- Hash["Hash Module<br>(hash.c)"]
        ModuleSystem --- Magic["Magic Module<br>(magic.c)"]
        ModuleSystem --- Math["Math Module<br>(math.c)"]
        ModuleSystem --- StringMod["String Module<br>(string.c)"]
        ModuleSystem --- Time["Time Module<br>(time.c)"]
        ModuleSystem --- Console["Console Module<br>(console.c)"]
    end
    
    YaraRules["YARA Rules"] --- ModuleImport["import \"module\""]
    ModuleImport --- ModuleSystem
```

Modules are used in rules through the `import` statement:

```
import "pe"

rule detect_packed_executable
{
    condition:
        pe.is_packed()
}
```

Sources:
- libyara/modules.c
- libyara/modules/module_list
- libyara/include/yara/modules.h
- docs/writingmodules.rst

## Memory Management

YARA uses an arena-based memory allocation system for efficient memory management during rule compilation and scanning:

```mermaid
graph TD
    subgraph "Arena Allocator"
        Arena["YR_ARENA<br>(arena.c)"] --- ArenaBuffer["YR_ARENA_BUFFER"]
        Arena --- ArenaReloc["YR_RELOC"]
    end
    
    subgraph "Arena Usage"
        Compiler["Compiler<br>(compiler.c)"] --- Arena
        Rules["Rules<br>(rules.c)"] --- Arena
        SZ_POOL["String Pool"] --- Arena
        CODE["Bytecode"] --- Arena
        STRINGS["Strings Table"] --- Arena
        METAS["Metas Table"] --- Arena
        RULES["Rules Table"] --- Arena
    end
```

Sources:
- libyara/arena.c
- libyara/include/yara/arena.h
- libyara/mem.c

## Usage Methods

### Command-Line Interface

YARA provides two main command-line tools:

1. **yara**: For scanning files with rules
   ```
   yara [OPTIONS] RULES_FILE TARGET
   ```

2. **yarac**: For compiling rules
   ```
   yarac [OPTIONS] SOURCE_FILE OUTPUT_FILE
   ```

Sources:
- cli/yara.c
- cli/yarac.c
- docs/commandline.rst
- yara.man

### C API

For integrating YARA into C/C++ applications:

```c
// Initialize YARA
yr_initialize();

// Compile rules
YR_COMPILER* compiler;
yr_compiler_create(&compiler);
yr_compiler_add_file(compiler, rules_file, NULL);
YR_RULES* rules;
yr_compiler_get_rules(compiler, &rules);

// Scan a file
yr_rules_scan_file(rules, filename, flags, callback, user_data, timeout);

// Clean up
yr_rules_destroy(rules);
yr_compiler_destroy(compiler);
yr_finalize();
```

Sources:
- libyara/include/yara/libyara.h
- docs/capi.rst

### Python API

The `yara-python` extension provides Python bindings:

```python
import yara

# Compile rules
rules = yara.compile(filepath='my_rules.yar')

# Scan a file
matches = rules.match('target_file.exe')

# Process matches
for match in matches:
    print(f"Rule: {match.rule}")
    for string in match.strings:
        print(f"String: {string.identifier}")
```

Sources:
- docs/yarapython.rst

## Configuration and Build Options

YARA can be built with different configuration options to enable or disable various features:

| Module | Flag | Description |
|--------|------|-------------|
| Cuckoo | --enable-cuckoo | Integration with Cuckoo Sandbox |
| Magic | --enable-magic | File type identification |
| Macho | --enable-macho | Mac OS X executable analysis |
| DEX | --enable-dex | Android DEX file analysis |
| DotNet | --disable-dotnet | .NET file analysis (enabled by default) |

The current version of YARA is defined in [libyara/include/yara/libyara.h:35-37]():

```c
#define YR_MAJOR_VERSION 4
#define YR_MINOR_VERSION 5
#define YR_MICRO_VERSION 2
```

Sources:
- configure.ac
- Makefile.am
- libyara/include/yara/libyara.h
- docs/gettingstarted.rst

## Summary

YARA is a powerful and flexible pattern matching tool primarily used for malware detection and classification. Its core architecture is built around rules that describe patterns and conditions, with an extensible module system for specialized analysis capabilities. The tool provides multiple interfaces (command-line, C API, Python) for integration into different workflows and security solutions.

---

# Page: Key Components and Architectural Overview

# Key Components and Architectural Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [README.md](README.md)
- [configure.ac](configure.ac)
- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/gettingstarted.rst](docs/gettingstarted.rst)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [docs/modules.rst](docs/modules.rst)
- [docs/writingmodules.rst](docs/writingmodules.rst)
- [docs/writingrules.rst](docs/writingrules.rst)
- [libyara/exec.c](libyara/exec.c)
- [libyara/grammar.c](libyara/grammar.c)
- [libyara/grammar.h](libyara/grammar.h)
- [libyara/grammar.y](libyara/grammar.y)
- [libyara/include/yara/exec.h](libyara/include/yara/exec.h)
- [libyara/include/yara/libyara.h](libyara/include/yara/libyara.h)
- [libyara/include/yara/rules.h](libyara/include/yara/rules.h)
- [libyara/libyara.c](libyara/libyara.c)
- [libyara/modules/module_list](libyara/modules/module_list)
- [libyara/rules.c](libyara/rules.c)
- [tests/test-rules.c](tests/test-rules.c)

</details>



This document provides a comprehensive overview of YARA's core architecture and its main components. It outlines how these components interact with each other to enable YARA's pattern matching capabilities for malware identification and classification.

## Introduction

YARA is a tool designed for identifying and classifying malware samples through pattern matching. It allows users to create descriptions (rules) of malware families based on textual or binary patterns. The system combines a custom rule language with an efficient matching engine to provide a powerful framework for malware analysis.

Sources: [README.md:8-43](), [libyara/libyara.h:33-46]()

## High-Level Architecture

The following diagram illustrates the main components of YARA and their relationships:

```mermaid
graph TD
    subgraph "Core Architecture"
        Rules["Rules Management"]
        Scanner["Scanner"]
        Compiler["Compiler"]
        PMEngine["Pattern Matching Engines"]
        ModSys["Module System"]
        
        Rules --- Scanner
        Compiler --> Rules
        Scanner --- PMEngine
        Scanner --> ModSys
        Rules --> ModSys
    end
    
    subgraph "Pattern Matching Engines"
        PMEngine --> AC["Aho-Corasick"]
        PMEngine --> RE["Regular Expression Engine"]
        PMEngine --> Hex["Hex Pattern Matcher"]
    end
    
    subgraph "External Interfaces"
        CLI["Command Line Tools"] --> Rules
        CAPI["C API"] --> Rules
        PYAPI["Python API"] --> Rules
    end
```

Sources: [README.md:8-41](), [libyara/rules.c:172-194](), [libyara/exec.c:418-485]()

## Rule Processing Pipeline

The following diagram shows how YARA processes rules from text to execution:

```mermaid
flowchart LR
    subgraph "Rule Definition"
        RuleText["YARA Rule Text"] --> Lexer["Lexical Analysis"]
        Lexer --> Parser["Parsing"]
    end
    
    subgraph "Compilation"
        Parser --> AST["Abstract Syntax Tree"]
        AST --> StringExtraction["String Extraction"]
        StringExtraction --> AtomExtraction["Atom Extraction"]
        AtomExtraction --> ACAutomaton["Aho-Corasick Automaton"]
        AST --> CodeGen["Code Generation"]
        ACAutomaton & CodeGen --> CompiledRules["Compiled Rules"]
    end
    
    subgraph "Scanning"
        CompiledRules --> ScanInit["Scanner Initialization"]
        ScanInit --> ScanTarget["Scan File/Memory/Process"]
        ScanTarget --> StringMatching["String Matching"]
        StringMatching --> ConditionEval["Condition Evaluation"]
        ConditionEval --> Results["Match Results"]
    end
```

Sources: [libyara/grammar.y:44-146](), [libyara/exec.c:418-480]()

## Key Components

### Rules System

The rules system is the foundation of YARA. It manages the compiled rules and orchestrates the scanning process.

Key features:
- Stores compiled rules in memory
- Provides interfaces for scanning files, memory blocks, and processes
- Manages external variables used in rules
- Supports rule loading/saving to/from files

A YARA rule consists of three main sections:
1. **Meta** - Descriptive information about the rule
2. **Strings** - Pattern definitions to search for
3. **Condition** - Boolean expression determining when a rule matches

```
rule example {
    meta:
        description = "This is an example"
    
    strings:
        $a = "pattern1"
        $b = { E2 34 A1 C8 23 FB }  // Hex pattern
    
    condition:
        $a or $b
}
```

Sources: [libyara/rules.c:1-172](), [docs/writingrules.rst:1-115]()

### Compiler

The compiler transforms YARA rules from text into an executable format. The compilation process involves:

1. **Lexical Analysis** - Tokenizing the rule text (performed by the lexer)
2. **Parsing** - Building an abstract syntax tree (AST) from tokens
3. **Code Generation** - Converting the AST into bytecode for the YARA VM
4. **String Extraction** - Identifying patterns to be matched during scanning
5. **Atom Extraction** - Breaking down patterns into smaller fixed-length strings for efficient matching

The compiler also performs optimization and validation to ensure rules are correctly defined and can be efficiently executed.

```mermaid
graph TD
    subgraph "Compiler Components"
        Lexer["Lexer"]
        Parser["Parser"]
        Grammar["Grammar Processor"]
        CodeGen["Code Generator"]
        
        Lexer --> Parser
        Parser --> Grammar
        Grammar --> CodeGen
    end
    
    RuleText["Raw YARA Rule Text"] --> Lexer
    CodeGen --> CompiledRule["Compiled Rule"]
```

Sources: [libyara/grammar.y:32-206](), [libyara/grammar.h:39-221]()

### Scanner

The scanner applies compiled rules to target files, memory blocks, or processes to identify matches. The scanning process involves:

1. Initialization of the scanning context
2. Building an Aho-Corasick automaton for fast string matching
3. Scanning the target for defined patterns
4. Evaluating rule conditions based on found patterns
5. Reporting matching rules through callbacks

The scanner uses a memory-efficient approach by scanning the target in chunks, which allows it to handle large files and memory regions without excessive memory consumption.

Sources: [libyara/exec.c:418-490](), [libyara/rules.c:172-324]()

### Pattern Matching Engines

YARA employs multiple pattern matching engines to efficiently identify different types of patterns:

1. **Aho-Corasick Algorithm** - Used for fast, simultaneous matching of multiple fixed strings
2. **Regular Expression Engine** - Handles flexible pattern matching using regular expressions
3. **Hex Pattern Matcher** - Specializes in matching raw byte sequences, including wildcards and jumps

These engines work together to provide comprehensive pattern detection capabilities. The Aho-Corasick automaton, in particular, is crucial for performance as it allows matching multiple strings in a single pass through the data.

Sources: [libyara/exec.c:123-185](), [libyara/exec.c:418-490]()

### Module System

The module system extends YARA's capabilities by providing domain-specific functionality for different file formats and analysis techniques. Modules provide:

1. Data structures for accessing specific file format properties
2. Functions that can be called from within YARA rules
3. Custom scanning capabilities for specialized formats

Core modules include:
- **PE Module** - For analyzing Windows Portable Executable files
- **ELF Module** - For analyzing Linux/Unix Executable and Linkable Format files
- **Cuckoo Module** - For integrating with Cuckoo Sandbox malware analysis
- **Hash Module** - For cryptographic hash computation
- **String Module** - For advanced string operations

```mermaid
graph TD
    subgraph "Module System"
        ModCore["Module Core Interface"]
        
        ModCore --> PE["PE Module"]
        ModCore --> ELF["ELF Module"]
        ModCore --> Hash["Hash Module"]
        ModCore --> Magic["Magic Module"]
        ModCore --> String["String Module"]
        ModCore --> Others["Other Modules..."]
    end
    
    Rules["YARA Rules"] -- "import statement" --> ModCore
    ModCore -- "provides objects and functions" --> Rules
```

Sources: [libyara/modules/module_list:1-36](), [docs/modules.rst:1-28](), [docs/writingmodules.rst:1-135]()

## Memory Management

YARA utilizes a specialized memory management system centered around the "Arena" allocator, which provides efficient memory allocation for rule compilation and scanning:

```mermaid
graph TD
    subgraph "Memory Management"
        Arena["Arena Allocator"]
        Object["Object System"]
        
        Arena --> Object
        Arena --> Rules["Rule Data Structures"]
        Arena --> Strings["String Table"]
        Arena --> AC["Aho-Corasick Tables"]
        Arena --> Code["Bytecode"]
    end
```

The Arena allocator offers several advantages:
- Reduces fragmentation
- Improves allocation speed
- Simplifies cleanup (entire arenas can be freed at once)
- Provides centralized memory management

Sources: [libyara/exec.c:44-88](), [libyara/rules.c:326-388]()

## Execution Model

YARA uses a virtual machine to execute the compiled rules against the target data:

```mermaid
flowchart TD
    subgraph "YARA Virtual Machine"
        IP["Instruction Pointer"] --> Bytecode["Bytecode"]
        Bytecode --> Stack["Execution Stack"]
        Stack --> Registers["Virtual Registers"]
        
        Registers --> CondEval["Condition Evaluation"]
    end
    
    CompiledRules["Compiled Rules"] --> IP
    TargetData["Target Data (File/Memory)"] --> CondEval
    CondEval --> Results["Matching Results"]
```

The execution model follows these steps:
1. Load the compiled rule bytecode
2. Initialize the VM stack and registers
3. Execute bytecode instructions sequentially
4. Evaluate pattern matches against rule conditions
5. Report matching rules to the caller

Sources: [libyara/exec.c:418-490]()

## API Interfaces

YARA provides several interfaces for integration with other tools and systems:

1. **C API** - Native interface for embedding YARA in C/C++ applications
2. **Command Line Tools** - `yara` for scanning and `yarac` for compiling rules
3. **Python Extension** - Python bindings for incorporating YARA into Python scripts

The C API is the foundation, with other interfaces built on top of it. All interfaces provide access to the core functions:
- Rule compilation
- File/memory/process scanning
- Result handling

Sources: [libyara/include/yara/libyara.h:30-102](), [README.md:38-42]()

## Conclusion

YARA's architecture is designed for flexibility, performance, and extensibility. The modular design allows for easy customization and extension through the module system, while the efficient pattern matching engines ensure high-performance scanning capabilities. The rule language provides a powerful way to express complex detection logic, making YARA a versatile tool for malware analysis and threat intelligence.

---

# Page: Rule Compilation and Parsing

# Rule Compilation and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libyara/compiler.c](libyara/compiler.c)
- [libyara/exec.c](libyara/exec.c)
- [libyara/grammar.c](libyara/grammar.c)
- [libyara/grammar.h](libyara/grammar.h)
- [libyara/grammar.y](libyara/grammar.y)
- [libyara/hex_lexer.c](libyara/hex_lexer.c)
- [libyara/hex_lexer.l](libyara/hex_lexer.l)
- [libyara/include/yara/compiler.h](libyara/include/yara/compiler.h)
- [libyara/include/yara/error.h](libyara/include/yara/error.h)
- [libyara/include/yara/exec.h](libyara/include/yara/exec.h)
- [libyara/lexer.c](libyara/lexer.c)
- [libyara/lexer.l](libyara/lexer.l)
- [libyara/parser.c](libyara/parser.c)
- [libyara/re_lexer.c](libyara/re_lexer.c)
- [libyara/re_lexer.l](libyara/re_lexer.l)
- [tests/test-rules.c](tests/test-rules.c)

</details>



This document explains how YARA compiles and parses rules, describing the process from rule text to compiled rule objects. It covers the lexical analysis, grammar structure, parsing mechanisms, and the compilation pipeline that transforms YARA rules into executable form.

For information on executing compiled rules during scanning, see [Rule Scanning and Execution](#3). For details on pattern matching mechanisms, see [Pattern Matching Engine](#4).

## Rule Structure

YARA rules follow a specific structure that the parser must recognize and process. A rule consists of several parts:

```
rule example {
    meta:
        description = "Example rule"
        author = "Author"
    
    strings:
        $a = "text string"
        $b = { 01 02 03 ?? }
        $c = /regex pattern/
    
    condition:
        $a and $b and not $c
}
```

- **Rule header**: Contains rule name and optional modifiers (`private`, `global`)
- **Meta section**: Contains metadata about the rule (author, description, etc.)
- **Strings section**: Defines the patterns to be searched for
- **Condition section**: Specifies the logical conditions that must be satisfied

The compiler processes each section in a specific way to build an internal representation of the rule.

Sources: [libyara/grammar.y:390-424](libyara/grammar.y:390-424), [libyara/lexer.l:174-211](libyara/lexer.l:174-211)

## Lexical Analysis

Before parsing, YARA performs lexical analysis to break the input rule text into tokens. The lexical analyzer (lexer) recognizes specific patterns defined in its grammar.

### Token Types

The lexer identifies various types of tokens:

- **Keywords**: `rule`, `meta`, `strings`, `condition`, `private`, etc.
- **Identifiers**: Rule names, string identifiers
- **Operators**: `and`, `or`, `not`, `==`, `!=`, `>`, `<`, etc.
- **Literals**: String literals, hex strings, regular expressions, numbers
- **Comments**: Line comments (`//`) and block comments (`/* */`)

### Example Tokens

Here's how a simple rule is broken down into tokens:

```
rule test {
    strings:
        $s = "abc"
    condition:
        $s
}
```

Tokenized as: `RULE`, `IDENTIFIER("test")`, `{`, `STRINGS`, `:`, `STRING_IDENTIFIER("$s")`, `=`, `TEXT_STRING("abc")`, `CONDITION`, `:`, `STRING_IDENTIFIER("$s")`, `}`

Sources: [libyara/lexer.l:163-215](libyara/lexer.l:163-215), [libyara/lexer.c:664-866](libyara/lexer.c:664-866)

## Lexer Implementation

The YARA lexer is implemented using Flex, a lexical analyzer generator. The lexer definition in `lexer.l` specifies patterns for recognizing tokens using regular expressions.

The lexer handles various special cases:

- **String literals**: Processes escape sequences
- **Hex strings**: Parses hex byte patterns
- **Regular expressions**: Recognizes regex syntax
- **Includes**: Processes include directives to load other YARA rule files

When a token is recognized, the lexer passes it to the parser along with any associated values (like the text of an identifier or the value of a number).

Sources: [libyara/lexer.l:158-322](libyara/lexer.l:158-322), [libyara/lexer.c:1-500](libyara/lexer.c:1-500)

## Grammar and Parsing

YARA uses a grammar defined in `grammar.y` and processed by Bison to generate a parser. The grammar defines the structure of valid YARA rules.

### YARA Rule Grammar

The diagram below illustrates the structure of the YARA rule grammar:

```mermaid
graph TD
    subgraph "Rule Structure"
        RuleDecl["rule"] --> RuleID["identifier"]
        RuleID --> Tags["tags (optional)"]
        Tags --> RuleBody["{"]
        RuleBody --> MetaSection["meta section (optional)"]
        MetaSection --> StringsSection["strings section (optional)"]
        StringsSection --> ConditionSection["condition section"]
        ConditionSection --> RuleEnd["}"]
    end

    subgraph "Meta Section"
        Meta["meta:"] --> MetaDecl["meta_declarations"]
        MetaDecl --> MetaID["identifier"]
        MetaID --> Equals["="]
        Equals --> MetaValue["value (string/int/bool)"]
    end

    subgraph "Strings Section"
        Strings["strings:"] --> StringDecl["string_declarations"]
        StringDecl --> StringID["string_identifier ($name)"]
        StringID --> StringEquals["="]
        StringEquals --> StringType["string_type"]
        StringType --> |"text string"| TextString["\"text\""]
        StringType --> |"hex string"| HexString["{ bytes }"]
        StringType --> |"regex"| Regex["/pattern/"]
        StringType --> StringMods["modifiers (optional)"]
    end

    subgraph "Condition Section"
        Condition["condition:"] --> BoolExpr["boolean_expression"]
        BoolExpr --> |"operators"| Operators["and/or/not"]
        BoolExpr --> |"functions"| Functions["functions"]
        BoolExpr --> |"string refs"| StringRefs["$string_id"]
        BoolExpr --> |"matching ops"| MatchOps["contains/matches"]
        BoolExpr --> |"for loops"| ForLoops["for...of/in"]
    end
```

The parser processes tokens from the lexer and constructs a parse tree according to the grammar rules. It performs syntax checking and generates appropriate error messages for invalid rules.

Sources: [libyara/grammar.y:359-470](libyara/grammar.y:359-470), [libyara/grammar.y:645-702](libyara/grammar.y:645-702)

## Rule Compilation Pipeline

The rule compilation process involves multiple stages, from lexical analysis to code generation.

```mermaid
flowchart LR
    subgraph "Compilation Pipeline"
        Input["YARA Rule Text"] --> Lexer["Lexical Analysis\n(lexer.c)"]
        Lexer --> Parser["Syntax Parsing\n(grammar.c)"]
        Parser --> AST["Abstract Syntax Tree"]
        AST --> Strings["String Processing"]
        
        Strings --> |"Text Strings"| TextProc["Store String"]
        Strings --> |"Hex Strings"| HexProc["Parse Hex Pattern"]
        Strings --> |"Regex"| RegexProc["Compile Regex"]
        
        TextProc & HexProc & RegexProc --> Atoms["Atom Extraction\n(atoms.c)"]
        Atoms --> ACBuild["Build AC Automaton\n(ahocorasick.c)"]
        
        AST --> Condition["Condition Processing"]
        Condition --> CodeGen["Code Generation"]
        
        ACBuild & CodeGen --> Rule["Compiled Rule Object"]
    end
```

### 1. Lexical Analysis

The lexer (`lexer.c`) breaks the input rule text into tokens. Each token represents a meaningful element in the rule, such as keywords, identifiers, operators, or literals.

### 2. Syntax Parsing

The parser (`grammar.c`) applies grammar rules to the token stream, building a parse tree that represents the structure of the rule. It verifies that the rule syntax is correct.

### 3. String Extraction and Processing

For each string in the rule:
- Text strings: Stored directly
- Hex strings: Parsed into byte patterns, allowing for wildcards
- Regular expressions: Compiled into a form suitable for pattern matching

### 4. Atom Extraction

Atoms are small, fixed-length portions of strings used for faster pattern matching. The atom extraction process (`atoms.c`) identifies the best atoms from each string based on their frequency and uniqueness.

### 5. Automaton Construction

An Aho-Corasick automaton is built from the extracted atoms. This automaton allows for efficient pattern matching during rule execution.

### 6. Condition Compilation

The condition section is compiled into bytecode instructions that will be executed by the YARA virtual machine.

### 7. Rule Finalization

The compiled rule, including metadata, strings, and condition code, is stored in the rule object.

Sources: [libyara/compiler.c:217-286](libyara/compiler.c:217-286), [libyara/parser.c:442-566](libyara/parser.c:442-566)

## Rule Compilation Phases

The rule compilation process is divided into multiple phases that handle different aspects of rule processing.

### Phase 1: Rule Declaration

In this phase, the compiler processes the rule header, including:
- Rule name
- Rule modifiers (`private`, `global`)
- Tags

```c
// Example of rule declaration phase 1
int yr_parser_reduce_rule_declaration_phase_1(
    yyscan_t yyscanner,
    int32_t flags,
    const char* identifier,
    YR_ARENA_REF* ref)
```

This function allocates space for the rule in the arena and initializes its basic properties.

### Phase 2: Rule Body Processing

In this phase, the compiler processes:
- Meta information
- String declarations
- Condition compilation

```c
// Example of rule declaration phase 2
int yr_parser_reduce_rule_declaration_phase_2(
    yyscan_t yyscanner,
    YR_ARENA_REF* ref)
```

This function finalizes the rule compilation by linking all components together.

Sources: [libyara/grammar.y:390-424](libyara/grammar.y:390-424), [libyara/parser.c:1168-1298](libyara/parser.c:1168-1298)

## String Compilation

Strings in YARA rules are compiled differently based on their type.

### Types of Strings

1. **Text Strings**
   - Plain text enclosed in double quotes
   - Can have modifiers like `wide`, `ascii`, `nocase`, etc.

2. **Hex Strings**
   - Binary data specified in hexadecimal format
   - Can include wildcards (`??`) and jumps (`[-]`)

3. **Regular Expressions**
   - Pattern matching expressions using regex syntax
   - Can have modifiers like `wide`, `ascii`, `nocase`, etc.

### String Modifiers

Modifiers affect how strings are matched:

| Modifier   | Description                                   |
|------------|-----------------------------------------------|
| `wide`     | Match 2-byte (UTF-16LE) encoded strings       |
| `ascii`    | Match 1-byte ASCII encoded strings            |
| `nocase`   | Case-insensitive matching                     |
| `fullword` | Match only complete words                     |
| `private`  | String won't appear in reporting              |
| `xor`      | Match XOR-encoded versions of the string      |
| `base64`   | Match base64-encoded versions of the string   |

The compilation process handles these modifiers to generate the appropriate string-matching instructions.

Sources: [libyara/grammar.y:652-686](libyara/grammar.y:652-686), [libyara/grammar.y:705-880](libyara/grammar.y:705-880)

## String Processing Implementation

The string processing implementation involves several steps:

1. **Parsing String Declaration**
   - The parser identifies string identifier and type
   - It processes any modifiers
   - It allocates a `YR_STRING` structure

2. **String Storage**
   - Text strings are stored directly
   - Hex strings are parsed into byte patterns
   - Regular expressions are compiled

3. **Atom Extraction**
   - The compiler extracts "atoms" (fixed-length strings) for optimization
   - It chooses the best atoms based on quality metrics
   - Atoms are used to build an Aho-Corasick automaton

Sources: [libyara/parser.c:442-566](libyara/parser.c:442-566), [libyara/grammar.y:639-702](libyara/grammar.y:639-702)

## Condition Compilation

The condition section of a rule is compiled into bytecode that will be executed by the YARA virtual machine.

### Condition Expressions

Conditions can include various types of expressions:

- **Boolean operators**: `and`, `or`, `not`
- **Comparison operators**: `==`, `!=`, `>`, `<`, `>=`, `<=`
- **String references**: `$string_id`
- **String operators**: `contains`, `matches`, `startswith`, `endswith`
- **Functions**: `filesize()`, `entrypoint()`, etc.
- **Loops**: `for...of`, `for...in`

### Expression Types

The compiler tracks the type of each expression:

| Type        | Description                           |
|-------------|---------------------------------------|
| `INTEGER`   | Integer value                         |
| `FLOAT`     | Floating-point value                  |
| `BOOLEAN`   | Boolean value                         |
| `STRING`    | String value                          |
| `REGEXP`    | Regular expression                    |
| `OBJECT`    | Module object                         |
| `UNDEFINED` | Undefined value                       |

Type checking ensures that operations are performed on compatible types.

### Code Generation

The condition is compiled into bytecode instructions that implement the condition logic. These instructions will be executed by the YARA virtual machine during rule evaluation.

The `exec.c` file contains the implementation of the virtual machine that executes these instructions.

Sources: [libyara/grammar.y:466-470](libyara/grammar.y:466-470), [libyara/exec.c:418-586](libyara/exec.c:418-586)

## Internal Rule Representation

After compilation, rules are stored in a structured format that consists of several tables:

```mermaid
graph TD
    subgraph "Compiled Rule Structure"
        Rules["Rules Table"] --> Rule1["Rule 1"]
        Rules --> Rule2["Rule 2"]
        Rules --> RuleN["Rule N..."]
        
        Rule1 --> RuleProps["Properties\n- name\n- flags\n- tags"]
        Rule1 --> MetaTable["Meta Table"]
        Rule1 --> StringTable["Strings Table"]
        Rule1 --> Code["Condition Code"]
        
        MetaTable --> Meta1["Meta 1"]
        MetaTable --> Meta2["Meta 2"]
        MetaTable --> MetaN["Meta N..."]
        
        StringTable --> String1["String 1"]
        StringTable --> String2["String 2"]
        StringTable --> StringN["String N..."]
        
        String1 --> StringProps["String Properties\n- identifier\n- flags\n- pattern"]
        String1 --> Atoms["Atoms"]
        
        Atoms --> AC["Aho-Corasick Automaton"]
    end
```

### Rules Table

The rules table contains all compiled rules, each with:
- Rule identifier and flags
- Pointers to meta information
- Pointers to strings
- Compiled condition code

### Strings Table

The strings table contains all string patterns, each with:
- String identifier
- Flags (wide, ascii, nocase, etc.)
- Pattern data
- References to atoms for fast matching

### Meta Table

The meta table contains all metadata for rules, like author, description, etc.

### Aho-Corasick Automaton

All atoms extracted from strings are organized into an Aho-Corasick automaton for efficient matching.

Sources: [libyara/grammar.y:392-423](libyara/grammar.y:392-423), [libyara/compiler.c:217-286](libyara/compiler.c:217-286)

## Error Handling

The compiler handles various types of errors that can occur during rule compilation:

### Syntax Errors

Syntax errors occur when the rule text doesn't conform to the YARA grammar. Examples include:
- Missing braces or semicolons
- Invalid identifiers
- Invalid expressions

### Semantic Errors

Semantic errors occur when a rule is syntactically correct but has logical problems:
- Undefined identifiers
- Type mismatches
- Duplicate identifiers
- Unreferenced strings

### Error Reporting

When an error occurs, the compiler:
1. Sets an error code
2. Often includes additional information (like the name of an undefined identifier)
3. Reports the error to the user with line number information
4. Continues parsing when possible to report multiple errors

Sources: [libyara/error.h:47-90](libyara/error.h:47-90), [libyara/grammar.y:80-95](libyara/grammar.y:80-95)

## Conclusion

The YARA rule compilation and parsing system uses a flexible and powerful approach to transform text-based rules into an efficient internal representation. Key aspects include:

1. **Lexical analysis** to break rules into tokens
2. **Grammar-based parsing** to verify syntax and build a parse tree
3. **String processing** to handle different types of string patterns
4. **Atom extraction** to optimize string matching
5. **Condition compilation** to generate executable bytecode
6. **Structured storage** of the compiled rule components

This pipeline enables YARA to efficiently compile complex pattern matching rules that can then be applied to target files or memory regions during scanning.

---

# Page: Grammar and Syntax

# Grammar and Syntax

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Makefile](docs/Makefile)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [docs/modules.rst](docs/modules.rst)
- [docs/writingmodules.rst](docs/writingmodules.rst)
- [docs/writingrules.rst](docs/writingrules.rst)
- [libyara/exec.c](libyara/exec.c)
- [libyara/grammar.c](libyara/grammar.c)
- [libyara/grammar.h](libyara/grammar.h)
- [libyara/grammar.y](libyara/grammar.y)
- [libyara/hex_grammar.c](libyara/hex_grammar.c)
- [libyara/hex_grammar.h](libyara/hex_grammar.h)
- [libyara/hex_grammar.y](libyara/hex_grammar.y)
- [libyara/include/yara/exec.h](libyara/include/yara/exec.h)
- [libyara/re_grammar.c](libyara/re_grammar.c)
- [libyara/re_grammar.h](libyara/re_grammar.h)
- [libyara/re_grammar.y](libyara/re_grammar.y)
- [tests/test-rules.c](tests/test-rules.c)

</details>



This document explains the grammar and syntax of YARA rules - how they are structured, parsed, and processed by the YARA engine. Understanding the grammar is essential for creating effective and efficient rules. For information about the rule compilation process as a whole, see [Rule Compilation Pipeline](#2.3).

## Rule Structure

A YARA rule consists of several components, organized in a specific structure. The basic anatomy of a YARA rule looks like this:

```
rule [modifier] rule_identifier [tags]
{
    meta:
        [key = value pairs]
    
    strings:
        [string identifiers and definitions]
    
    condition:
        [boolean expression]
}
```

Let's break down each component:

```mermaid
flowchart TD
    Rule["Rule Structure"]
    Header["Rule Header"]
    Meta["Meta Section"]
    Strings["Strings Section"]
    Condition["Condition Section"]
    
    Rule --> Header
    Rule --> Meta
    Rule --> Strings
    Rule --> Condition
    
    Header --> Identifier["Rule Identifier"]
    Header --> Modifiers["Modifiers (private/global)"]
    Header --> Tags["Tags"]
    
    Meta --> MetaEntries["Key-Value Pairs"]
    
    Strings --> TextStrings["Text Strings"]
    Strings --> HexStrings["Hex Strings"]
    Strings --> RegexStrings["Regular Expressions"]
    
    Condition --> BooleanExpr["Boolean Expression"]
    Condition --> StringRefs["String References"]
    Condition --> Operators["Operators"]
    Condition --> Functions["Functions"]
```

Sources: [libyara/grammar.y:473-485](), [docs/writingrules.rst:1-21]()

### Rule Header

Every rule must begin with the keyword `rule` followed by an identifier. The identifier must follow C language conventions - it can include alphanumeric characters and underscores, but must not start with a digit.

Optional modifiers can precede the rule identifier:
- `private`: Rule results won't be included in YARA output unless it's explicitly requested
- `global`: The rule will be evaluated against all blocks in the target, even after a match is found

After the identifier, you can include tags, which are simple identifiers preceded by a colon.

Example:
```
rule private example_rule : tag1 tag2 tag3
```

Sources: [libyara/grammar.y:479-482](), [libyara/grammar.y:492-515]()

### Meta Section

The meta section provides additional information about the rule. It's optional and consists of key-value pairs where:
- Keys are identifiers
- Values can be strings, integers, booleans (`true`/`false`)

Example:
```
meta:
    description = "This is an example rule"
    author = "YARA Author"
    severity = 10
    is_dangerous = true
```

Sources: [libyara/grammar.y:427-442](), [libyara/grammar.y:557-635]()

### Strings Section

The strings section defines the patterns to search for. These strings can be referenced in the condition section. Three types of strings are supported:

1. **Text strings**: ASCII or Unicode text enclosed in double quotes
2. **Hexadecimal strings**: Byte sequences in hexadecimal format enclosed in curly braces
3. **Regular expressions**: Patterns enclosed in forward slashes

Each string definition must have an identifier starting with `$`.

Example:
```
strings:
    $text_string = "This is a text string"
    $hex_string = { 45 78 61 6D 70 6C 65 }
    $regex = /[0-9a-fA-F]{8}/
```

String definitions can include modifiers such as `nocase`, `wide`, `ascii`, `fullword`, etc.

Sources: [libyara/grammar.y:446-462](), [libyara/grammar.y:639-702](), [docs/writingrules.rst:136-340]()

### Condition Section

The condition section contains a boolean expression that determines whether the rule matches. This is the only mandatory section in a YARA rule. The expression can reference strings, use logical operators, numerical comparisons, and various functions.

Example:
```
condition:
    $text_string and ($hex_string or $regex)
```

Sources: [libyara/grammar.y:465-469](), [docs/writingrules.rst:110-116]()

## Grammar Elements

### Lexical Elements

YARA's grammar is defined using tokens that represent different elements of the language. These tokens are recognized by the lexical analyzer before being processed by the parser.

Key lexical elements include:

```mermaid
graph TD
    subgraph "YARA Lexical Elements"
        Identifiers["Identifiers"]
        Keywords["Keywords"]
        Literals["Literals"]
        Operators["Operators"]
    end
    
    Identifiers --> RuleIds["Rule Identifiers"]
    Identifiers --> StringIds["String Identifiers"]
    Identifiers --> MetaKeys["Meta Keys"]
    
    Keywords --> RuleKw["rule, private, global"]
    Keywords --> SectionKw["meta, strings, condition"]
    Keywords --> LogicKw["and, or, not"]
    
    Literals --> TextStr["Text Strings"]
    Literals --> HexStr["Hex Strings"]
    Literals --> RegexStr["Regular Expressions"]
    Literals --> Numbers["Numbers"]
    
    Operators --> Logical["and, or, not"]
    Operators --> Comparison["==, !=, <, >, <=, >="]
    Operators --> Arithmetic["+, -, *, \\, %"]
    Operators --> Bitwise["|, &, ~, <<, >>"]
```

Sources: [libyara/grammar.y:182-249](), [libyara/grammar.y:253-264]()

### Reserved Keywords

YARA has a set of reserved keywords that cannot be used as identifiers. These include:

| | | | | |
|------|------|-------|-------|-------|
| all | and | any | ascii | at |
| base64 | base64wide | condition | contains | endswith |
| entrypoint | false | filesize | for | fullword |
| global | import | icontains | iendswith | iequals |
| in | include | int16 | int16be | int32 |
| int32be | int8 | int8be | istartswith | matches |
| meta | nocase | none | not | of |
| or | private | rule | startswith | strings |
| them | true | uint16 | uint16be | uint32 |
| uint32be | uint8 | uint8be | wide | xor |
| defined | | | | |

Sources: [docs/writingrules.rst:25-83]()

## Expressions and Operators

YARA's condition section can contain complex expressions with various operators and precedence rules.

### Expression Types

YARA supports several expression types:

1. **Boolean expressions**: Evaluate to true or false
2. **Arithmetic expressions**: Perform numerical calculations
3. **String operations**: Match and manipulate strings
4. **Function calls**: Invoke built-in or module functions

### Operators and Precedence

Operators in YARA follow a specific precedence order, from highest to lowest:

```mermaid
graph TD
    subgraph "Operator Precedence"
        direction TB
        Unary["Unary Operators (-, ~, not, defined)"]
        Mult["Multiplicative (*, /, %)"]
        Add["Additive (+, -)"]
        Shift["Bitwise Shift (<<, >>)"]
        Bit["Bitwise (&, |, ^)"]
        Comp["Comparison (<, >, <=, >=)"]
        Eq["Equality (==, !=, contains, matches)"]
        And["Logical AND (and)"]
        Or["Logical OR (or)"]
    end
    
    Unary --> Mult
    Mult --> Add
    Add --> Shift
    Shift --> Bit
    Bit --> Comp
    Comp --> Eq
    Eq --> And
    And --> Or
```

Sources: [libyara/grammar.y:253-264](), [tests/test-rules.c:159-232](), [tests/test-rules.c:234-346](), [tests/test-rules.c:348-380]()

### String Operators

YARA provides specialized operators for working with strings:

| Operator | Description |
|----------|-------------|
| `contains` | Checks if a string contains a substring |
| `icontains` | Case-insensitive contains |
| `startswith` | Checks if a string starts with a substring |
| `istartswith` | Case-insensitive startswith |
| `endswith` | Checks if a string ends with a substring |
| `iendswith` | Case-insensitive endswith |
| `iequals` | Case-insensitive equality |
| `matches` | Checks if a string matches a regex pattern |

Sources: [tests/test-rules.c:382-446](), [libyara/grammar.y:1945-2055]()

## String Definition Syntax

YARA supports three types of string definitions:

### Text Strings

Text strings are enclosed in double quotes and can include escape sequences similar to C:

```
$text = "Example text string with \"quotes\" and \n newlines"
```

Modifiers that can be applied to text strings include:
- `nocase`: Case-insensitive matching
- `wide`: Match wide (UTF-16) characters
- `ascii`: Match ASCII characters
- `fullword`: Match only if the string is a complete word

Sources: [docs/writingrules.rst:280-330](), [libyara/grammar.y:704-879]()

### Hex Strings

Hex strings represent byte sequences and are enclosed in curly braces:

```
$hex = { 45 78 61 6D 70 6C 65 }
```

Hex strings can include:
- Wild-cards (`?`): Match any byte
- Not operator (`~`): Match any byte except the specified one
- Jumps (`[n]` or `[n-m]`): Skip a variable number of bytes
- Alternatives (`(XX|YY|ZZ)`): Match any of the alternatives

Sources: [docs/writingrules.rst:146-196](), [libyara/hex_grammar.y:104-396]()

### Regular Expressions

Regular expressions are enclosed in forward slashes and follow a syntax similar to PCRE:

```
$regex = /[0-9a-f]{8}/
```

YARA's regex engine supports most common regex operations including:
- Character classes
- Quantifiers
- Anchors
- Alternation

Modifiers like `nocase`, `wide`, and `ascii` can also be applied to regular expressions.

Sources: [libyara/re_grammar.y:104-408]()

## Compilation Pipeline

The rule parsing and compilation process follows these steps:

```mermaid
flowchart LR
    subgraph "YARA Rule Compilation"
        direction LR
        RuleText["Rule Text"]
        Lexer["Lexical Analysis"]
        Parser["Parser"]
        AST["Abstract Syntax Tree"]
        StringExt["String Extraction"]
        HexParsing["Hex Pattern Parsing"]
        RegexParsing["Regex Pattern Parsing"]
        Atoms["Atom Extraction"]
        AC["Aho-Corasick Automaton"]
        CodeGen["Code Generation"]
        CompiledRule["Compiled Rule"]
    end
    
    RuleText --> Lexer
    Lexer --> Parser
    Parser --> AST
    AST --> StringExt
    AST --> CodeGen
    StringExt --> HexParsing
    StringExt --> RegexParsing
    HexParsing --> Atoms
    RegexParsing --> Atoms
    Atoms --> AC
    AC --> CompiledRule
    CodeGen --> CompiledRule
```

Sources: [libyara/grammar.y:1-358](), [libyara/grammar.c:75-203](), [libyara/hex_grammar.y:30-67](), [libyara/re_grammar.y:32-65]()

### Lexical Analysis

The lexical analyzer tokenizes the input, converting the raw text into a sequence of tokens. YARA uses a flex-generated lexer for this purpose. The tokens include keywords, identifiers, operators, and literals.

Sources: [libyara/grammar.y:182-249]()

### Parsing

The parser takes the token stream and builds an Abstract Syntax Tree (AST) according to the grammar rules. YARA uses a Bison-generated parser that implements a LALR(1) parsing algorithm.

Sources: [libyara/grammar.y:361-4800]()

### String Processing

String patterns (text, hex, and regex) go through specialized parsers:
- Hex patterns are parsed by hex_grammar.y
- Regular expressions are parsed by re_grammar.y

These patterns are converted into finite automata for efficient matching.

Sources: [libyara/hex_grammar.y:104-396](), [libyara/re_grammar.y:104-408]()

### Atom Extraction

For performance optimization, YARA extracts "atoms" (fixed strings) from complex patterns. These atoms are used to build an Aho-Corasick automaton, which provides fast preliminary matching before more expensive pattern verification.

Sources: [libyara/grammar.y:1-358]()

### Code Generation

The final step translates the AST into bytecode that can be executed by YARA's virtual machine (VM). This bytecode performs the actual pattern matching and condition evaluation at runtime.

Sources: [libyara/exec.c:418-485](), [libyara/include/yara/exec.h:45-176]()

## Execution Model

When a rule is evaluated, YARA follows this process:

1. String matching is performed first, finding all occurrences of defined strings
2. The condition expression is evaluated using a stack-based virtual machine
3. Logical operations, string references, and function calls are processed according to their precedence
4. The rule matches if the condition evaluates to true

```mermaid
flowchart TD
    subgraph "YARA Rule Execution"
        direction TB
        Input["Input File/Memory"]
        ACMatch["Aho-Corasick Matching"]
        VerifyMatches["Verify Pattern Matches"]
        EvalCondition["Evaluate Condition"]
        Match["Match Result"]
    end
    
    Input --> ACMatch
    ACMatch --> VerifyMatches
    VerifyMatches --> EvalCondition
    EvalCondition --> Match
    
    subgraph "Condition Evaluation"
        direction TB
        StackVM["Stack-based VM"]
        PushOperands["Push Operands"]
        ExecuteOps["Execute Operations"]
        BoolResult["Boolean Result"]
    end
    
    EvalCondition --> StackVM
    StackVM --> PushOperands
    PushOperands --> ExecuteOps
    ExecuteOps --> BoolResult
    BoolResult --> Match
```

Sources: [libyara/exec.c:418-485](), [libyara/include/yara/exec.h:45-176]()

## Common Syntax Patterns and Examples

### Simple Rule

```
rule ExampleRule
{
    strings:
        $a = "suspicious string"
    
    condition:
        $a
}
```

### Rule with Multiple String Types

```
rule MixedStringTypes
{
    strings:
        $text = "plain text"
        $hex = { 45 78 61 6D 70 6C 65 }
        $regex = /[0-9a-f]{8}/
    
    condition:
        $text and ($hex or $regex)
}
```

### Complex Condition with Operators

```
rule ComplexCondition
{
    strings:
        $a = "string one"
        $b = "string two"
        $c = "string three"
    
    condition:
        2 of ($a, $b, $c) and filesize < 1MB and not (#a > 10)
}
```

### Rule with Meta Information

```
rule MetaExample
{
    meta:
        description = "Example with meta"
        author = "YARA Author"
        date = "2023-01-01"
        version = 1
    
    strings:
        $s = "example"
    
    condition:
        $s
}
```

Sources: [docs/writingrules.rst:1-21](), [README.md:16-30](), [tests/test-rules.c:532-583]()

## Conclusion

YARA's grammar and syntax provide a powerful and flexible language for defining pattern-matching rules. Understanding the structure, components, and execution model of YARA rules is essential for creating efficient and effective rules for malware detection and other security applications.

---

# Page: Lexical Analysis

# Lexical Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libyara/hex_grammar.c](libyara/hex_grammar.c)
- [libyara/hex_grammar.h](libyara/hex_grammar.h)
- [libyara/hex_grammar.y](libyara/hex_grammar.y)
- [libyara/hex_lexer.c](libyara/hex_lexer.c)
- [libyara/hex_lexer.l](libyara/hex_lexer.l)
- [libyara/lexer.c](libyara/lexer.c)
- [libyara/lexer.l](libyara/lexer.l)
- [libyara/re_grammar.c](libyara/re_grammar.c)
- [libyara/re_grammar.h](libyara/re_grammar.h)
- [libyara/re_grammar.y](libyara/re_grammar.y)
- [libyara/re_lexer.c](libyara/re_lexer.c)
- [libyara/re_lexer.l](libyara/re_lexer.l)

</details>



This document details the lexical analysis component of YARA, which is responsible for breaking down YARA rule text into tokens that can be processed by the parser. The lexical analyzer (also called the lexer or scanner) reads the input text character by character and groups them into tokens according to defined patterns. YARA employs multiple lexical analyzers for different contexts: the main rule lexer, regular expression lexer, and hex string lexer.

For information about the next stage in rule processing, see [Rule Compilation Pipeline](#2.3).

## Overview of YARA's Lexical Analysis System

The lexical analysis process is the first step in the rule compilation pipeline. It converts raw text input from YARA rule files into a series of tokens that the parser can understand and process. YARA uses the Flex (Fast Lexical Analyzer Generator) tool to generate its lexers, which are defined in `.l` files and compiled into C code.

```mermaid
flowchart TD
    subgraph "Lexical Analysis"
        RuleText["YARA Rule Text"]
        Lexer["Main Lexer\n(lexer.l)"]
        Tokens["Token Stream"]
        
        RuleText --> Lexer
        Lexer --> Tokens
        
        subgraph "Specialized Lexers"
            RELexer["Regex Lexer\n(re_lexer.l)"]
            HexLexer["Hex String Lexer\n(hex_lexer.l)"]
        end
        
        Lexer --> RELexer
        Lexer --> HexLexer
    end
    
    subgraph "Next Stage"
        Parser["Grammar Parser\n(grammar.y)"]
        Tokens --> Parser
    end
```

Sources: [libyara/lexer.l](), [libyara/re_lexer.l](), [libyara/hex_lexer.l]()

## Main Lexical Analyzer

The main lexical analyzer is defined in `lexer.l` and is compiled into `lexer.c`. It breaks down YARA rule text into tokens such as identifiers, strings, numbers, and operators. The analyzer recognizes YARA language keywords, identifiers, and other elements defined in the YARA grammar.

### Lexer Initialization and Execution

The main lexer is initialized and executed through functions provided in the generated code:

```mermaid
flowchart TD
    RuleStr["Rule Text\n(String/File/Bytes)"]
    Init["yylex_init()\nInitialize Scanner"]
    Scan["yy_scan_string/bytes/file()\nSetup Input"]
    Parse["yyparse()\nParse Tokens"]
    Destroy["yylex_destroy()\nCleanup"]
    
    RuleStr --> Init
    Init --> Scan
    Scan --> Parse
    Parse --> Destroy
```

Sources: [libyara/lexer.l:886-988]()

### Token Types

The main lexer recognizes various token types that are passed to the parser:

| Token Type | Description | Example in YARA |
|------------|-------------|-----------------|
| Operators | Mathematical and logical operators | `==`, `!=`, `<=`, `>=`, `<<`, `>>` |
| Keywords | YARA language keywords | `rule`, `private`, `global`, `meta`, `strings`, `condition` |
| String Modifiers | Modifiers for string definitions | `wide`, `ascii`, `nocase`, `fullword`, `xor` |
| Constants | Boolean constants | `true`, `false` |
| Logical Operators | Logical operations | `and`, `or`, `not` |
| Functions | YARA built-in functions | `matches`, `contains`, `startswith`, `endswith` |
| Identifiers | User-defined names | Rule names, variable names |
| String Identifiers | String identifiers (start with $) | `$string1`, `$hex_string` |
| String Count | Count of string occurrences (start with #) | `#string1` |
| String Offset | String offsets (start with @) | `@string1` |
| Text Strings | Quoted text | `"This is a string"` |
| Hex Strings | Hex pattern definitions | `{ 01 02 03 ?? }` |
| Regular Expressions | Regular expression patterns | `/abc[0-9]+/i` |
| Numbers | Decimal or hexadecimal numbers | `1024`, `0x400` |

Sources: [libyara/lexer.l:165-210](), [libyara/lexer.l:375-576]()

### State-Based Processing

The lexer employs multiple states to handle different parsing contexts:

```mermaid
stateDiagram-v2
    [*] --> INITIAL
    INITIAL --> str: "
    str --> INITIAL: "
    INITIAL --> regexp: /
    regexp --> INITIAL: /i?s?
    INITIAL --> include: include
    include --> INITIAL: "
    INITIAL --> comment: /*
    comment --> INITIAL: */
```

Sources: [libyara/lexer.l:153-156](), [libyara/lexer.l:579-745]()

### String Handling

The lexer has specialized handling for different types of strings:

1. **Text strings**: Enclosed in double quotes, with support for escape sequences
   ```
   "This is a text string with \n newline"
   ```

2. **Regular expressions**: Enclosed in forward slashes, with optional modifiers
   ```
   /regex pattern/i
   ```

3. **Hex strings**: Enclosed in curly braces, containing hex bytes, wildcards, and jumps
   ```
   { 01 02 ?? 04 [2-4] 05 06 }
   ```

When a string token is encountered, the lexer shifts to the appropriate state and processes the string content accordingly.

Sources: [libyara/lexer.l:579-745]()

## Regular Expression Lexical Analyzer

The regular expression lexer (`re_lexer.l`) is responsible for tokenizing regular expression patterns within YARA rules. Regular expressions in YARA serve a different purpose than hex strings, allowing textual pattern matching with traditional regex syntax.

### Token Types for Regex

The regex lexer recognizes these specific token types:

| Token Type | Description | Example |
|------------|-------------|---------|
| _CHAR_ | Regular character | a, b, 1, etc. |
| _ANY_ | Any character (dot) | . |
| _RANGE_ | Repetition range | {1,5}, {2,} |
| _CLASS_ | Character class | [a-z], [^0-9] |
| _WORD_CHAR_ | Word character | \w |
| _NON_WORD_CHAR_ | Non-word character | \W |
| _SPACE_ | Whitespace | \s |
| _NON_SPACE_ | Non-whitespace | \S |
| _DIGIT_ | Digit | \d |
| _NON_DIGIT_ | Non-digit | \D |
| _WORD_BOUNDARY_ | Word boundary | \b |
| _NON_WORD_BOUNDARY_ | Non-word boundary | \B |

The regex lexer also handles character classes with a specialized state:

```mermaid
stateDiagram-v2
    [*] --> INITIAL
    INITIAL --> char_class: [
    INITIAL --> char_class: "[^"
    char_class --> INITIAL: ]
```

Sources: [libyara/re_lexer.l:108-156](), [libyara/re_lexer.l:297-474]()

## Hex String Lexical Analyzer

The hex string lexer (`hex_lexer.l`) tokenizes hex string patterns, which are a unique feature of YARA for defining byte patterns in binaries. Hex strings allow for wildcards, jumps, and alternations.

### Hex String Tokens

The hex string lexer generates the following token types:

| Token Type | Description | Example |
|------------|-------------|---------|
| _BYTE_ | A specific byte | 01, FF |
| _MASKED_BYTE_ | Byte with wildcard nibble | 0?, ?0 |
| _NOT_BYTE_ | Negated byte | ~01 |
| _MASKED_NOT_BYTE_ | Negated byte with wildcard | ~0? |
| _NUMBER_ | Number for jumps | 5 (in [5]) |

The hex lexer also has a special state for handling jumps and ranges:

```mermaid
stateDiagram-v2
    [*] --> INITIAL
    INITIAL --> range: [
    range --> INITIAL: ]
    INITIAL --> comment: /*
    comment --> INITIAL: */
```

Sources: [libyara/hex_lexer.l:92-94](), [libyara/hex_lexer.l:98-201]()

## Integration with the Parser

After lexical analysis, the tokens are passed to the YARA parser, which is responsible for constructing an abstract syntax tree (AST) based on the YARA grammar.

### Error Handling

The lexer includes error handling mechanisms for various error conditions:

```mermaid
flowchart TD
    Error["Error Detection in Lexer"]
    SetError["Set Error Information\nyr_compiler_set_error_extra_info()"]
    Callback["Call Error Callback\ncompiler->callback()"]
    Terminate["Terminate Lexing\nyyterminate()"]
    
    Error --> SetError
    SetError --> Callback
    Callback --> Terminate
```

The lexer also provides contextual error messages for syntax errors, including information about the file and line number where the error occurred.

Sources: [libyara/lexer.l:75-86](), [libyara/lexer.l:820-886]()

## Context-Based Lexing

A key feature of YARA's lexical analysis system is its context-based approach. The main lexer delegates to specialized lexers when specific patterns are encountered:

```mermaid
flowchart TD
    MainLexer["Main Lexer\n(lexer.l)"]
    
    MainLexer --> |"/ (regular expression start)"| RELexer
    MainLexer --> |"{ (hex string start)"| HexLexer
    MainLexer --> |"\" (string start)"| StringState
    
    RELexer["Regular Expression Lexer\n(re_lexer.l)"]
    HexLexer["Hex String Lexer\n(hex_lexer.l)"]
    StringState["String Processing State\n(within main lexer)"]
    
    RELexer --> |"/ (regex end)"| MainLexer
    HexLexer --> |"} (hex string end)"| MainLexer
    StringState --> |"\" (string end)"| MainLexer
```

Sources: [libyara/lexer.l:714-728](), [libyara/lexer.l:579-591](), [libyara/lexer.l:732-746]()

## API Functions for Lexical Analysis

YARA provides several functions to handle the lexical analysis process:

| Function | Purpose |
|----------|---------|
| `yr_lex_parse_rules_string` | Parse rules from a string |
| `yr_lex_parse_rules_file` | Parse rules from a file |
| `yr_lex_parse_rules_fd` | Parse rules from a file descriptor |
| `yr_lex_parse_rules_bytes` | Parse rules from a byte array |

These functions initialize the lexer, set up the input source, invoke the parser, and clean up resources afterward.

Sources: [libyara/lexer.l:889-988]()

## Summary

The lexical analysis system in YARA is a sophisticated component that handles the tokenization of YARA rules, regular expressions, and hex patterns. It employs state-based processing to handle different contexts and provides comprehensive error reporting. The system is implemented using Flex, which generates efficient C code for lexical analysis.

The lexers work together to provide a complete tokenization solution that feeds into the parser, which then builds the abstract syntax tree used for rule compilation.

---

# Page: Rule Compilation Pipeline

# Rule Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libyara/compiler.c](libyara/compiler.c)
- [libyara/exec.c](libyara/exec.c)
- [libyara/grammar.c](libyara/grammar.c)
- [libyara/grammar.h](libyara/grammar.h)
- [libyara/grammar.y](libyara/grammar.y)
- [libyara/hex_lexer.c](libyara/hex_lexer.c)
- [libyara/hex_lexer.l](libyara/hex_lexer.l)
- [libyara/include/yara/compiler.h](libyara/include/yara/compiler.h)
- [libyara/include/yara/error.h](libyara/include/yara/error.h)
- [libyara/include/yara/exec.h](libyara/include/yara/exec.h)
- [libyara/lexer.c](libyara/lexer.c)
- [libyara/lexer.l](libyara/lexer.l)
- [libyara/parser.c](libyara/parser.c)
- [libyara/re_lexer.c](libyara/re_lexer.c)
- [libyara/re_lexer.l](libyara/re_lexer.l)
- [tests/test-rules.c](tests/test-rules.c)

</details>



The Rule Compilation Pipeline is the process that transforms YARA rule source code into compiled rule objects that can be efficiently executed against target data. This page explains how YARA processes rule text through lexical analysis, parsing, string compilation, and bytecode generation to create optimized rule structures.

For information about rule scanning and execution after compilation, see [Rule Scanning and Execution](#3).

## Overview of the Compilation Pipeline

The YARA rule compilation process involves several stages that transform text-based rules into an efficient internal representation:

```mermaid
flowchart TD
    subgraph "Rule Compilation Pipeline"
        RuleText["Rule Text"] --> Lexer["Lexical Analysis\n(lexer.c)"]
        Lexer --> Parser["Parsing\n(grammar.c)"]
        Parser --> RulePhase1["Rule Declaration\nPhase 1"]
        RulePhase1 --> StringDecl["String Declaration\nProcessing"]
        StringDecl --> StringExtr["String Extraction"]
        
        StringExtr --> RegexParsing["Regex Parsing\n(re_grammar.y)"]
        StringExtr --> HexParsing["Hex Parsing\n(hex_grammar.y)"]
        
        RegexParsing --> AtomExtr["Atom Extraction\n(atoms.c)"]
        HexParsing --> AtomExtr
        StringExtr --> AtomExtr
        
        AtomExtr --> Automaton["Aho-Corasick Automaton\n(ahocorasick.c)"]
        
        StringDecl --> CondProc["Condition Processing"]
        CondProc --> CodeGen["Code Generation\n(parser.c)"]
        
        Automaton --> RulePhase2["Rule Declaration\nPhase 2"]
        CodeGen --> RulePhase2
        
        RulePhase2 --> CompiledRule["Compiled Rule\n(YR_RULES)"]
    end
```

Sources: [libyara/grammar.y:392-428](), [libyara/compiler.c:217-286](), [libyara/parser.c:446-564]()

## Compiler Initialization

Before rule compilation begins, a `YR_COMPILER` object must be initialized. This structure maintains all state information during the compilation process.

```mermaid
flowchart TD
    Initialize["yr_compiler_create()"] --> Compiler["YR_COMPILER"]
    Compiler --> Arena["Arena (memory manager)"]
    Compiler --> HashTables["Hash Tables:\nrules_table\nstrings_table\nobjects_table\nsz_table"]
    Compiler --> Automaton["AC Automaton\n(string matching)"]
    Compiler --> Settings["Compiler Settings\n- include_callback\n- re_ast_callback\n- strict_escape"]
```

The compiler's arena is divided into multiple sections, each storing different types of data:

| Section ID | Name | Purpose |
|------------|------|---------|
| 0 | YR_NAMESPACES_TABLE | Namespace definitions |
| 1 | YR_RULES_TABLE | Rule structures |
| 2 | YR_METAS_TABLE | Metadata definitions |
| 3 | YR_STRINGS_TABLE | String definitions |
| 4 | YR_EXTERNAL_VARIABLES_TABLE | External variables |
| 5 | YR_SZ_POOL | String data pool |
| 6 | YR_CODE_SECTION | Compiled bytecode |
| 7 | YR_RE_CODE_SECTION | Regex bytecode |
| 8 | YR_AC_TRANSITION_TABLE | Automaton transitions |
| 9 | YR_AC_STATE_MATCHES_TABLE | Automaton match states |
| 10 | YR_AC_STATE_MATCHES_POOL | Automaton match pool |
| 11 | YR_SUMMARY_SECTION | Summary data |

Sources: [libyara/compiler.c:217-286](), [libyara/include/yara/compiler.h:57-68]()

## Lexical Analysis

The first stage of compilation is lexical analysis, where the raw rule text is transformed into a sequence of tokens. This is handled by a Flex-generated lexer in `lexer.c`.

```mermaid
flowchart LR
    subgraph "Lexical Analysis"
        direction TB
        RuleText["Rule Text"] --> Lexer["YARA Lexer\n(lexer.c)"]
        Lexer --> Tokens["Token Stream"]
        
        Lexer --- LexerStates["Lexer States:\n- INITIAL\n- str (string)\n- regexp\n- include\n- comment"]
    end
    
    Tokens --> Grammar["Grammar Parser\n(grammar.c)"]
```

The lexer recognizes:
- Keywords (`rule`, `private`, `global`, `strings`, `condition`, etc.)
- Operators (`and`, `or`, `not`, etc.)
- Identifiers (variable and rule names)
- String literals (text and hex strings)
- Regular expressions
- Numbers and other literals

Sources: [libyara/lexer.l:163-832]()

## Parsing

The parser, generated from `grammar.y` by Bison, processes the token stream and builds the rule structures according to the grammar rules.

```mermaid
flowchart TD
    Tokens["Token Stream"] --> Parser["YARA Parser\n(grammar.c)"]
    
    Parser --> RuleDef["Rule Definition\nProcessing"]
    Parser --> StringDef["String Definition\nProcessing"]
    Parser --> MetaDef["Metadata\nProcessing"]
    Parser --> TagDef["Tag Processing"]
    Parser --> CondDef["Condition\nProcessing"]
    
    RuleDef --> RuleTable["Rules Table"]
    StringDef --> StringTable["Strings Table"]
    MetaDef --> MetaTable["Meta Table"]
    TagDef --> TagList["Tag List"]
    CondDef --> CodeSection["Code Section"]
```

Sources: [libyara/grammar.y:359-427](), [libyara/grammar.c]()

## Rule Declaration Processing

Rule declarations are processed in two phases:

1. **Phase 1**: Creates the basic rule structure and records the rule in the rule table.
2. **Phase 2**: Finalizes the rule by linking strings, conditions, and other components.

```mermaid
flowchart TD
    subgraph "Rule Declaration Phase 1"
        P1Start["yr_parser_reduce_rule_declaration_phase_1"] --> CreateRule["Create Rule Structure"]
        CreateRule --> StoreID["Store Rule Identifier"]
        StoreID --> AddHash["Add to Hash Table"]
    end
    
    subgraph "Between Phases"
        BP1["Process Tags"] --> BP2["Process Metas"]
        BP2 --> BP3["Process Strings"]
        BP3 --> BP4["Process Condition"]
    end
    
    subgraph "Rule Declaration Phase 2"
        P2Start["yr_parser_reduce_rule_declaration_phase_2"] --> P2A["Link Components"]
        P2A --> P2B["Set Required Strings"]
        P2B --> P2C["Finalize Rule"]
    end
    
    "Rule Declaration Phase 1" --> "Between Phases"
    "Between Phases" --> "Rule Declaration Phase 2"
```

Sources: [libyara/grammar.y:392-428](), [libyara/parser.c:446-564]()

## String Declaration and Compilation

String declarations are a crucial part of YARA rules. The compilation process handles text strings, hex patterns, and regular expressions.

```mermaid
flowchart TD
    StringDecl["String Declaration"] --> StringType{"String Type"}
    
    StringType -->|"Text String"| TextProc["Text String\nProcessing"]
    StringType -->|"Hex String"| HexProc["Hex String\nProcessing\n(hex_grammar.y)"]
    StringType -->|"Regex"| RegexProc["Regex Processing\n(re_grammar.y)"]
    
    TextProc & HexProc & RegexProc --> Modifiers["Apply Modifiers\n- wide\n- ascii\n- nocase\n- fullword\n- xor\n- base64"]
    
    Modifiers --> AtomExtract["Atom Extraction\n(atoms.c)"]
    AtomExtract --> Optimize["Optimize Atoms"]
    Optimize --> AddToAC["Add to Aho-Corasick\nAutomaton"]
```

String declarations are processed by `yr_parser_reduce_string_declaration()`, which handles different types of strings and their modifiers. Each string is added to the `YR_STRINGS_TABLE` section in the arena.

Sources: [libyara/grammar.y:644-702](), [libyara/parser.c:446-564]()

### Atom Extraction

Atoms are small patterns (typically 2-4 bytes) extracted from strings and regular expressions that are used for faster matching. The Aho-Corasick algorithm efficiently searches for these atoms in the target data.

```mermaid
flowchart TD
    String["String Pattern"] --> Literal{"Is Literal?"}
    
    Literal -->|"Yes"| ExtractFromString["yr_atoms_extract_from_string()"]
    Literal -->|"No"| ExtractFromRE["yr_atoms_extract_from_re()"]
    
    ExtractFromString & ExtractFromRE --> QualityHeuristic["Atom Quality\nHeuristic"]
    QualityHeuristic --> ChooseBest["Choose Best Atoms"]
    ChooseBest --> BuildAC["Build Aho-Corasick\nAutomaton"]
```

The `YR_ATOMS_CONFIG` structure configures how atoms are extracted and evaluated for quality. Better quality atoms lead to more efficient scanning.

Sources: [libyara/parser.c:455-564]()

## Condition Compilation

Conditions are compiled into bytecode that will be executed by the YARA virtual machine during scanning.

```mermaid
flowchart LR
    CondExpr["Condition Expression"] --> Parser["Condition Parser"]
    
    Parser --> BoolExpr["Boolean Expressions"]
    Parser --> RelExpr["Relational Expressions"]
    Parser --> ArithExpr["Arithmetic Expressions"]
    Parser --> StringOps["String Operations"]
    Parser --> Loops["Loop Constructs"]
    
    BoolExpr & RelExpr & ArithExpr & StringOps & Loops --> EmitCode["Emit Bytecode\n(yr_parser_emit)"]
    
    EmitCode --> CodeSection["YR_CODE_SECTION"]
```

The `yr_parser_emit()` function and its variants emit bytecode instructions into the `YR_CODE_SECTION` of the arena. These instructions operate on a stack-based virtual machine.

Sources: [libyara/parser.c:51-176](), [libyara/exec.c:418-430]()

## Bytecode Generation

YARA uses a stack-based virtual machine to execute rule conditions. The compiler generates bytecode instructions that manipulate values on this stack.

```mermaid
flowchart TD
    Expression["Expression"] --> ExprType{"Expression Type"}
    
    ExprType -->|"Boolean"| BoolOps["Boolean Operations\n(AND, OR, NOT)"]
    ExprType -->|"Arithmetic"| ArithOps["Arithmetic Operations\n(+, -, *, /, etc.)"]
    ExprType -->|"Relational"| RelOps["Relational Operations\n(==, !=, <, >, etc.)"]
    ExprType -->|"String"| StrOps["String Operations\n(contains, matches, etc.)"]
    
    BoolOps & ArithOps & RelOps & StrOps --> Emit["Emit Bytecode"]
    
    Emit --> Push["Push Operations"]
    Emit --> Comparison["Comparison Operations"]
    Emit --> Logic["Logical Operations"]
    Emit --> StringInstr["String Instructions"]
    Emit --> ControlFlow["Control Flow"]
```

Common bytecode operations include:
- `OP_PUSH`: Pushes constants onto the stack
- `OP_AND`, `OP_OR`, `OP_NOT`: Boolean operations
- `OP_EQ`, `OP_NEQ`, `OP_LT`, etc.: Comparison operations
- `OP_MATCHES`, `OP_CONTAINS`: String operations
- `OP_FOUND`, `OP_FOUND_AT`: String matching operations

Sources: [libyara/exec.c:45-114](), [libyara/include/yara/exec.h:45-123]()

## Rule Finalization

The final stage of the compilation pipeline is rule finalization, where all components are linked together and optimized.

```mermaid
flowchart TD
    subgraph "Rule Finalization"
        Phase2["yr_parser_reduce_rule_declaration_phase_2"] --> ReqStrings["Set Required Strings"]
        ReqStrings --> LinkComp["Link Components"]
        LinkComp --> BuildAC["Build Final AC Automaton"]
        BuildAC --> OptRules["Optimize Rules"]
        OptRules --> FinalStruct["Final YR_RULES Structure"]
    end
    
    FinalStruct --> RulesObj["YR_RULES Object"]
```

The final `YR_RULES` structure contains:
- Compiled rules with their strings, metas, and tags
- The Aho-Corasick automaton for string matching
- External variables
- Compiled bytecode for condition evaluation

Sources: [libyara/grammar.y:412-423](), [libyara/compiler.c:217-286]()

## Error Handling

Throughout the compilation pipeline, error handling is managed through error codes and the `fail_with_error()` and `fail_if_error()` macros.

```mermaid
flowchart TD
    Error["Error Detection"] --> ErrorType{"Error Type"}
    
    ErrorType -->|"Recoverable"| RecoverableErr["Syntax Error\n(continue parsing)"]
    ErrorType -->|"Fatal"| FatalErr["Memory Error\n(abort parsing)"]
    
    RecoverableErr --> NextRule["Continue with\nNext Rule"]
    FatalErr --> Abort["Abort Compilation"]
    
    NextRule --> CompilerErrs["Increment Compiler\nError Count"]
```

Common error codes include:
- `ERROR_SYNTAX_ERROR`: Rule syntax errors
- `ERROR_INSUFFICIENT_MEMORY`: Memory allocation failures
- `ERROR_DUPLICATED_IDENTIFIER`: Duplicate rule or variable names
- `ERROR_INVALID_REGULAR_EXPRESSION`: Regex syntax errors

Sources: [libyara/grammar.y:71-95](), [libyara/include/yara/error.h:46-93]()

## Complete Pipeline Example

Let's trace a simple YARA rule through the complete compilation pipeline:

```
rule ExampleRule {
    strings:
        $text_string = "suspicious text"
        $hex_string = { 00 11 22 33 }
        $regex = /suspicious[0-9]+/
    condition:
        any of them
}
```

1. **Lexical Analysis**: The lexer tokenizes the rule text into a sequence of tokens like `_RULE_`, `_IDENTIFIER_`, `_STRINGS_`, etc.

2. **Parsing**: The parser recognizes the rule structure and calls `yr_parser_reduce_rule_declaration_phase_1` to create the initial rule structure.

3. **String Compilation**:
   - Text string: Stored directly and atoms are extracted
   - Hex string: Parsed with the hex grammar and converted to binary
   - Regex: Parsed with the regex grammar and compiled to a pattern

4. **Atom Extraction**: From each string, the best atoms are selected:
   - "suspicious" from the text string
   - "\x00\x11\x22" from the hex string
   - Suitable atoms from the regex pattern

5. **Automaton Building**: The atoms are added to the Aho-Corasick automaton for efficient matching.

6. **Condition Compilation**: The condition "any of them" is compiled into bytecode:
   - Push the number of strings (3)
   - Push the string set
   - Call the `OP_OF` instruction with argument 1 (ANY)

7. **Rule Finalization**: `yr_parser_reduce_rule_declaration_phase_2` finalizes the rule, linking all components together.

Sources: [libyara/grammar.y:392-428](), [libyara/parser.c:446-564](), [libyara/exec.c:418-5096]()

## Performance Considerations

The compilation pipeline includes several optimizations to improve both compilation and execution performance:

1. **Atom Quality**: Better atoms lead to faster scanning. The compiler selects atoms based on quality heuristics.

2. **String Flags**: Special flags like `STRING_FLAGS_FITS_IN_ATOM` or `STRING_FLAGS_LITERAL` are set for strings that can be optimized.

3. **Memory Management**: The arena allocator efficiently manages memory during compilation.

4. **String Deduplication**: Identical strings are stored only once using the `sz_table` hash table.

5. **Bytecode Optimization**: Simple operations are encoded with specific opcodes (e.g., `OP_PUSH_8` for small integers) to reduce bytecode size.

Sources: [libyara/parser.c:455-564](), [libyara/compiler.c:172-215]()

## Conclusion

The YARA Rule Compilation Pipeline transforms human-readable rule text into an optimized internal representation that can be efficiently executed against target data. The pipeline employs lexical analysis, parsing, atom extraction, and bytecode generation to create rule objects that balance flexibility with performance.

Understanding this pipeline is essential for YARA rule authors who want to write efficient rules, as well as for developers extending YARA's functionality.

---

# Page: Rule Scanning and Execution

# Rule Scanning and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libyara/include/yara/proc.h](libyara/include/yara/proc.h)
- [libyara/include/yara/re.h](libyara/include/yara/re.h)
- [libyara/include/yara/rules.h](libyara/include/yara/rules.h)
- [libyara/include/yara/types.h](libyara/include/yara/types.h)
- [libyara/libyara.c](libyara/libyara.c)
- [libyara/proc.c](libyara/proc.c)
- [libyara/re.c](libyara/re.c)
- [libyara/rules.c](libyara/rules.c)
- [libyara/scan.c](libyara/scan.c)
- [libyara/scanner.c](libyara/scanner.c)
- [tests/test-alignment.c](tests/test-alignment.c)

</details>



This document explains how YARA scans targets (files, memory regions, processes) using compiled rules to identify matches. It covers the scanning architecture, execution flow, and different scanning methods available in YARA. For information about rule compilation and parsing, see [Rule Compilation and Parsing](#2).

## Scanning Architecture Overview

YARA's scanning system is designed to efficiently match patterns against various data sources. The architecture consists of several key components that work together to perform fast pattern matching while maintaining flexibility for different scanning targets.

```mermaid
flowchart TD
    subgraph "Scanning API"
        RulesScanMem["yr_rules_scan_mem()"]
        RulesScanFile["yr_rules_scan_file()"]
        RulesScanProc["yr_rules_scan_proc()"]
        RulesScanMemBlocks["yr_rules_scan_mem_blocks()"]
    end
    
    subgraph "Scanner Engine"
        ScannerCreate["yr_scanner_create()"]
        ScannerScanMem["yr_scanner_scan_mem()"]
        ScannerScanMemBlocks["yr_scanner_scan_mem_blocks()"]
        ScannerDestroy["yr_scanner_destroy()"]
    end
    
    subgraph "Core Scanning Process"
        ScanMemBlock["_yr_scanner_scan_mem_block()"]
        VerifyMatch["yr_scan_verify_match()"]
        EvalRules["yr_execute_code()"]
    end
    
    subgraph "Target Data"
        File["File"]
        Memory["Memory Buffer"]
        Process["Process Memory"]
        MemBlocks["Memory Blocks"]
    end
    
    RulesScanMem --> ScannerCreate
    RulesScanFile --> ScannerCreate
    RulesScanProc --> ScannerCreate
    RulesScanMemBlocks --> ScannerCreate
    
    ScannerCreate --> ScannerScanMem
    ScannerCreate --> ScannerScanMemBlocks
    
    File --> RulesScanFile
    Memory --> RulesScanMem
    Process --> RulesScanProc
    MemBlocks --> RulesScanMemBlocks
    
    ScannerScanMem --> ScanMemBlock
    ScannerScanMemBlocks --> ScanMemBlock
    
    ScanMemBlock --> VerifyMatch
    VerifyMatch --> EvalRules
    
    EvalRules --> Callback["User Callback"]
    
    ScannerScanMem --> ScannerDestroy
    ScannerScanMemBlocks --> ScannerDestroy
```

Sources: [libyara/scanner.c:465-560](libyara/scanner.c), [libyara/rules.c:172-324](libyara/rules.c)

## Core Data Structures

The scanning process relies on several key data structures that manage the rules, scanning state, and match results.

```mermaid
classDiagram
    class YR_RULES {
        YR_ARENA* arena
        YR_RULE* rules_table
        YR_STRING* strings_table
        YR_EXTERNAL_VARIABLE* ext_vars_table
        YR_AC_TRANSITION* ac_transition_table
        uint32_t* ac_match_table
        YR_AC_MATCH* ac_match_pool
        const uint8_t* code_start
        YR_BITMASK* no_required_strings
        uint32_t num_rules
        uint32_t num_strings
        uint32_t num_namespaces
    }
    
    class YR_SCANNER {
        YR_RULES* rules
        YR_CALLBACK_FUNC callback
        void* user_data
        int flags
        int timeout
        YR_NOTEBOOK* matches_notebook
        YR_BITMASK* rule_matches_flags
        YR_BITMASK* required_eval
        YR_BITMASK* ns_unsatisfied_flags
        YR_BITMASK* strings_temp_disabled
        YR_MATCHES* matches
        YR_MATCHES* unconfirmed_matches
    }
    
    class YR_SCAN_CONTEXT {
        uint64_t file_size
        uint64_t entry_point
        int flags
        int canary
        uint64_t timeout
        YR_RULES* rules
        YR_CALLBACK_FUNC callback
        void* user_data
        YR_MEMORY_BLOCK_ITERATOR* iterator
        YR_NOTEBOOK* matches_notebook
        YR_STOPWATCH stopwatch
        YR_MATCHES* matches
        YR_MATCHES* unconfirmed_matches
    }
    
    class YR_MATCHES {
        YR_MATCH* head
        YR_MATCH* tail
        int32_t count
    }
    
    class YR_MATCH {
        int64_t base
        int64_t offset
        int32_t match_length
        int32_t data_length
        const uint8_t* data
        YR_MATCH* prev
        YR_MATCH* next
        int32_t chain_length
        bool is_private
    }
    
    YR_RULES --o YR_SCANNER : contains
    YR_SCANNER --o YR_SCAN_CONTEXT : creates
    YR_SCAN_CONTEXT --o YR_MATCHES : tracks
    YR_MATCHES --o YR_MATCH : linked list
```

Sources: [libyara/include/yara/types.h:559-633](libyara/include/yara/types.h), [libyara/scanner.c:238-332](libyara/scanner.c)

## Scanning Methods

YARA provides several scanning methods to handle different types of targets:

### Memory Scanning

Memory scanning allows you to scan a memory buffer directly:

```mermaid
sequenceDiagram
    participant App as Application
    participant Rules as YR_RULES
    participant Scanner as YR_SCANNER
    participant Engine as Scanning Engine
    
    App->>Rules: yr_rules_scan_mem(rules, buffer, buffer_size, flags, callback, user_data, timeout)
    Rules->>Scanner: yr_scanner_create(rules, &scanner)
    Rules->>Scanner: yr_scanner_set_callback(scanner, callback, user_data)
    Rules->>Scanner: yr_scanner_set_timeout(scanner, timeout)
    Rules->>Scanner: yr_scanner_set_flags(scanner, flags)
    Rules->>Scanner: yr_scanner_scan_mem(scanner, buffer, buffer_size)
    Scanner->>Engine: _yr_scanner_scan_mem_block(scanner, buffer, &block)
    Engine-->>Scanner: Returns matches
    Scanner-->>Rules: Returns result
    Rules-->>App: Returns result
```

Sources: [libyara/rules.c:196-238](libyara/rules.c)

### File Scanning

File scanning reads a file into memory and then scans it:

```mermaid
sequenceDiagram
    participant App as Application
    participant Rules as YR_RULES
    participant MapFile as YR_MAPPED_FILE
    
    App->>Rules: yr_rules_scan_file(rules, filename, flags, callback, user_data, timeout)
    Rules->>MapFile: yr_filemap_map(filename, &mfile)
    Note over MapFile: Maps file into memory
    Rules->>Rules: yr_rules_scan_mem(rules, mfile.data, mfile.size, flags, callback, user_data, timeout)
    Rules->>MapFile: yr_filemap_unmap(&mfile)
    Rules-->>App: Returns result
```

Sources: [libyara/rules.c:241-262](libyara/rules.c)

### Process Memory Scanning

Process memory scanning allows scanning the memory of a running process:

```mermaid
sequenceDiagram
    participant App as Application
    participant Rules as YR_RULES
    participant ProcIt as YR_MEMORY_BLOCK_ITERATOR
    
    App->>Rules: yr_rules_scan_proc(rules, pid, flags, callback, user_data, timeout)
    Rules->>ProcIt: yr_process_open_iterator(pid, &iterator)
    Note over ProcIt: Opens process and prepares iterator
    Rules->>Rules: yr_rules_scan_mem_blocks(rules, &iterator, flags | SCAN_FLAGS_PROCESS_MEMORY, callback, user_data, timeout)
    Rules->>ProcIt: yr_process_close_iterator(&iterator)
    Rules-->>App: Returns result
```

Sources: [libyara/rules.c:287-324](libyara/rules.c), [libyara/proc.c:40-104](libyara/proc.c)

## Scanning Execution Flow

The actual scanning process consists of several steps that work together to identify matches efficiently:

```mermaid
flowchart TD
    Start["Start Scan"] --> InitScanner["Initialize Scanner"]
    InitScanner --> PrepareMemoryBlocks["Prepare Memory Blocks"]
    PrepareMemoryBlocks --> ScanLoop["For Each Memory Block"]
    
    ScanLoop --> ACSearch["Aho-Corasick Search"]
    ACSearch --> MatchFound{Match Found?}
    
    MatchFound -- Yes --> VerifyMatch["Verify Match"]
    VerifyMatch --> IsRegex{Is Regex?}
    
    IsRegex -- Yes --> RegexVerify["Regex Verification"]
    IsRegex -- No --> AddMatch["Add Match"]
    
    RegexVerify --> RegexMatched{Matched?}
    RegexMatched -- Yes --> AddMatch
    RegexMatched -- No --> NextState
    
    MatchFound -- No --> NextState["Next State"]
    
    NextState --> ScanComplete{Scan Complete?}
    ScanComplete -- No --> ACSearch
    
    AddMatch --> UpdateRequired["Update Required Rules"]
    UpdateRequired --> NextState
    
    ScanComplete -- Yes --> EvaluateRules["Evaluate Rules"]
    EvaluateRules --> NotifyResults["Notify Results via Callback"]
    NotifyResults --> CleanupScanner["Cleanup Scanner"]
    CleanupScanner --> End["End Scan"]
```

Sources: [libyara/scanner.c:45-204](libyara/scanner.c), [libyara/scan.c:638-771](libyara/scan.c)

### Pattern Matching with Aho-Corasick

YARA uses the Aho-Corasick algorithm to efficiently find potential string matches:

1. The compiled rules contain an Aho-Corasick automaton (`ac_transition_table` and `ac_match_table`)
2. The scanner traverses through each byte of the input, transitioning between states in the automaton
3. When a match state is reached, the potential matches associated with that state are verified

```mermaid
flowchart LR
    subgraph "Aho-Corasick Scanning"
        direction TB
        InputData[("Input Data\nBlock")]
        State["Current State"]
        TransTable["AC Transition Table"]
        MatchTable["AC Match Table"]
        
        InputData -- "Read Byte" --> Transition["Get Transition"]
        State -- "Current State" --> Transition
        Transition -- "Look Up" --> TransTable
        TransTable -- "New State" --> State
        
        State -- "Check for Matches" --> MatchTable
        MatchTable -- "Has Match?" --> VerifyMatch["Verify Potential Matches"]
    end
```

Sources: [libyara/scanner.c:45-174](libyara/scanner.c)

### Match Verification

When a potential match is found, YARA must verify that the actual pattern matches:

1. For literal strings, it performs a direct comparison
2. For regular expressions, it runs the regex engine
3. For hex patterns, it verifies the hex pattern matches
4. For strings with modifiers (case-insensitive, wide, etc.), it applies the appropriate comparison

```mermaid
flowchart TD
    MatchFound["Match Found in AC"] --> VerifyMatch["yr_scan_verify_match()"]
    
    VerifyMatch --> MatchType{Match Type?}
    
    MatchType -- "Literal" --> LiteralVerify["Compare bytes"]
    MatchType -- "Regex" --> RegexVerify["Run regex engine"]
    MatchType -- "Hex Pattern" --> HexVerify["Verify hex pattern"]
    
    LiteralVerify --> CheckModifiers{Has Modifiers?}
    RegexVerify --> ProcessMatch["Process Match"]
    HexVerify --> ProcessMatch
    
    CheckModifiers -- "Case-insensitive" --> CaseInsensitiveCompare["Compare case-insensitive"]
    CheckModifiers -- "Wide" --> WideCompare["Compare wide characters"]
    CheckModifiers -- "XOR" --> XORCompare["Compare with XOR"]
    CheckModifiers -- "None" --> ProcessMatch
    
    CaseInsensitiveCompare --> ProcessMatch
    WideCompare --> ProcessMatch
    XORCompare --> ProcessMatch
    
    ProcessMatch --> IsChained{Is Chained?}
    IsChained -- "Yes" --> VerifyChain["Verify chained match"]
    IsChained -- "No" --> AddToList["Add to matches list"]
    
    VerifyChain --> AddToList
```

Sources: [libyara/scan.c:142-636](libyara/scan.c), [libyara/scan.c:784-836](libyara/scan.c)

### Chained String Matching

YARA supports chained strings, where multiple strings must appear in sequence with specific gap constraints:

```mermaid
flowchart TD
    StringMatch["String Match Found"] --> IsChainPart{Is Chain Part?}
    
    IsChainPart -- "Yes" --> IsChainHead{Is Chain Head?}
    IsChainPart -- "No" --> AddNormalMatch["Add to normal matches"]
    
    IsChainHead -- "Yes" --> AddUnconfirmedMatch["Add to unconfirmed matches"]
    IsChainHead -- "No" --> IsChainTail{Is Chain Tail?}
    
    IsChainTail -- "Yes" --> FindChainMembers["Find preceding chain members"]
    IsChainTail -- "No" --> AddUnconfirmedMatch
    
    FindChainMembers --> VerifyDistance["Verify distance constraints"]
    VerifyDistance --> CompleteChain["Complete chain matched"]
    CompleteChain --> AddToConfirmedMatch["Add to confirmed matches"]
```

Sources: [libyara/scan.c:406-636](libyara/scan.c)

## Rule Evaluation

After all string matches are found, YARA evaluates rule conditions to determine which rules match:

```mermaid
flowchart TD
    ScanComplete["Scanning Complete"] --> RequiredEval["Determine rules to evaluate"]
    RequiredEval --> ExecuteRules["Execute rule conditions"]
    ExecuteRules --> MatchResults["Collect match results"]
    MatchResults --> CallbackMatching["Callback for matching rules"]
    CallbackMatching --> CallbackNonMatching["Callback for non-matching rules"]
    CallbackNonMatching --> ScanFinished["Scan finished"]
```

Sources: [libyara/scanner.c:545-749](libyara/scanner.c)

## Regular Expression Engine

YARA's regular expression engine is a core component of string matching. It uses a Thompson NFA algorithm for efficient pattern matching:

```mermaid
flowchart LR
    subgraph "Regex Execution"
        RegexInput["Input to match"]
        CompiledCode["Compiled regex code"]
        
        RegexInput --> EngineSelection{Engine Selection}
        
        EngineSelection -- "Fast path" --> FastExec["yr_re_fast_exec()"]
        EngineSelection -- "Standard path" --> StandardExec["yr_re_exec()"]
        
        FastExec --> CreateFibers["Create fibers"]
        StandardExec --> CreateFibers
        
        CreateFibers --> RunFibers["Run fibers through input"]
        RunFibers --> MatchFound{Match Found?}
        
        MatchFound -- "Yes" --> InvokeCallback["Invoke match callback"]
        MatchFound -- "No" --> ReturnNoMatch["Return no match"]
    end
```

Sources: [libyara/re.c:1321-2040](libyara/re.c)

## API Usage Examples

Here's a typical workflow for scanning a file with YARA rules:

1. Load compiled rules
2. Set up a callback function
3. Choose a scanning method based on the target
4. Process the results

```c
YR_RULES* rules;
int result;

// Load compiled rules
result = yr_rules_load("my_rules.yarc", &rules);
if (result != ERROR_SUCCESS) {
    // Handle error
}

// Scan a file
result = yr_rules_scan_file(
    rules,                    // Rules to use
    "target_file.exe",        // File to scan
    SCAN_FLAGS_REPORT_RULES_MATCHING, // Only report matching rules
    callback_function,        // Callback function
    user_data,                // User data passed to callback
    timeout                   // Timeout in seconds
);

// Free the rules when done
yr_rules_destroy(rules);
```

Sources: [libyara/rules.c:241-262](libyara/rules.c), [libyara/include/yara/rules.h:73-154](libyara/include/yara/rules.h)

## Scanner Configuration

The scanner can be configured with various options:

```mermaid
flowchart TD
    ScannerCreate["yr_scanner_create()"] --> ConfigureScanner["Configure Scanner"]
    
    ConfigureScanner --> SetFlags["yr_scanner_set_flags()"]
    ConfigureScanner --> SetTimeout["yr_scanner_set_timeout()"]
    ConfigureScanner --> SetCallback["yr_scanner_set_callback()"]
    ConfigureScanner --> DefineVars["Define External Variables"]
    
    DefineVars --> DefineInteger["yr_scanner_define_integer_variable()"]
    DefineVars --> DefineBoolean["yr_scanner_define_boolean_variable()"]
    DefineVars --> DefineFloat["yr_scanner_define_float_variable()"]
    DefineVars --> DefineString["yr_scanner_define_string_variable()"]
    
    SetFlags --> StartScan["Start Scanning"]
    SetTimeout --> StartScan
    SetCallback --> StartScan
    DefineVars --> StartScan
```

Sources: [libyara/scanner.c:376-463](libyara/scanner.c)

## Callback Mechanism

YARA uses a callback mechanism to report scanning results:

```c
int callback_function(
    YR_SCAN_CONTEXT* context,
    int message,
    void* message_data,
    void* user_data)
{
    // message can be:
    // CALLBACK_MSG_RULE_MATCHING
    // CALLBACK_MSG_RULE_NOT_MATCHING
    // CALLBACK_MSG_SCAN_FINISHED
    // CALLBACK_MSG_IMPORT_MODULE
    // and others
    
    if (message == CALLBACK_MSG_RULE_MATCHING) {
        YR_RULE* rule = (YR_RULE*) message_data;
        // Process matching rule
    }
    
    // Return CALLBACK_CONTINUE to continue scanning
    // or CALLBACK_ABORT to abort
    return CALLBACK_CONTINUE;
}
```

Sources: [libyara/include/yara/rules.h:38-50](libyara/include/yara/rules.h)

## Performance Considerations

YARA scanning has several performance optimizations:

1. **Aho-Corasick Algorithm**: Efficiently searches for multiple string patterns simultaneously
2. **Fast Regex Engine**: Optimized regex engine for common patterns
3. **Timeout Mechanism**: Prevents scans from running too long
4. **Memory Block Scanning**: Allows processing large files or memory regions in chunks
5. **String Deduplication**: Identical strings are only searched for once

Regular performance bottlenecks include:

1. Complex regular expressions, especially with unbounded wildcards
2. Very large rule sets with many strings
3. Scanning large files or memory regions

Sources: [libyara/scanner.c:75-82](libyara/scanner.c), [libyara/re.c:363-399](libyara/re.c)

## Summary

YARA's rule scanning and execution system provides a flexible and efficient framework for matching patterns in various data sources. It combines fast Aho-Corasick string matching with a powerful regex engine to identify matches, which are then used to evaluate rule conditions. The system supports different scanning targets (files, memory buffers, processes) and provides configuration options for performance and behavior.

Sources: [libyara/scanner.c](libyara/scanner.c), [libyara/rules.c](libyara/rules.c), [libyara/scan.c](libyara/scan.c), [libyara/re.c](libyara/re.c)

---

# Page: Scanner Architecture

# Scanner Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/yara.c](cli/yara.c)
- [cli/yarac.c](cli/yarac.c)
- [docs/capi.rst](docs/capi.rst)
- [docs/commandline.rst](docs/commandline.rst)
- [docs/yarapython.rst](docs/yarapython.rst)
- [libyara/include/yara/re.h](libyara/include/yara/re.h)
- [libyara/include/yara/rules.h](libyara/include/yara/rules.h)
- [libyara/include/yara/types.h](libyara/include/yara/types.h)
- [libyara/libyara.c](libyara/libyara.c)
- [libyara/re.c](libyara/re.c)
- [libyara/rules.c](libyara/rules.c)
- [libyara/scan.c](libyara/scan.c)
- [libyara/scanner.c](libyara/scanner.c)
- [tests/test-alignment.c](tests/test-alignment.c)
- [yara.man](yara.man)

</details>



This document describes the YARA scanner architecture, which is responsible for executing compiled YARA rules against files, memory, or processes. The scanner is the core component that applies pattern matching algorithms to find rule matches in target data.

## Overview

YARA's scanner is designed to efficiently search for patterns across various data sources while maintaining a consistent API. The architecture consists of several key components that work together to provide flexible and efficient pattern matching capabilities.

```mermaid
flowchart TD
    subgraph "Scanner Architecture"
        Scanner["YR_SCANNER"] --> ScanContext["YR_SCAN_CONTEXT"]
        Scanner --> Rules["YR_RULES"]
        ScanContext --> MemBlockIterator["YR_MEMORY_BLOCK_ITERATOR"]
        ScanContext --> Matches["YR_MATCHES"]
        ScanContext --> ACEngine["Aho-Corasick Engine"]
        ScanContext --> REEngine["Regex Engine"]
        MemBlockIterator --> MemBlock["YR_MEMORY_BLOCK"]
    end
    
    subgraph "Data Sources"
        File["File"] --> MemBlockIterator
        Memory["Memory Buffer"] --> MemBlockIterator
        Process["Process Memory"] --> MemBlockIterator
    end
    
    Scanner --> Callback["User Callback"]
```

Sources: [libyara/scanner.c:238-332](), [libyara/scan.c:195-239]()

## Scanner Components

### YR_SCANNER

The `YR_SCANNER` structure is the main entry point for the scanning functionality. It encapsulates all the state and configuration needed for scanning operations.

Key fields of the scanner include:
- Rules reference
- Callback function
- Timeout settings
- Scanning flags
- Memory for tracking matches
- Objects table for external variables

```mermaid
classDiagram
    class YR_SCANNER {
        YR_RULES* rules
        YR_CALLBACK_FUNC callback
        void* user_data
        int timeout
        int flags
        YR_MATCHES* matches
        YR_MATCHES* unconfirmed_matches
        YR_HASH_TABLE* objects_table
    }
```

Sources: [libyara/scanner.c:238-332](), [libyara/types.h:753-838]()

### Scanner Creation and Destruction

The scanner's lifecycle begins with `yr_scanner_create()` which:
1. Allocates memory for the scanner
2. Initializes data structures for matches, rule flags, etc.
3. Sets up default configuration values
4. Creates objects for any external variables

When scanning is complete, `yr_scanner_destroy()` frees all allocated resources.

Sources: [libyara/scanner.c:238-332](), [libyara/scanner.c:334-374]()

### Scanning Flow

The scanning process follows these steps:

1. Initialize the scanner with rules and configuration
2. Obtain memory blocks from the target source
3. For each memory block:
   - Scan using Aho-Corasick automaton for fast string matching
   - Verify potential matches with full pattern verification
   - Report matches via callback function
4. Cleanup resources

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Scanner as "YR_SCANNER"
    participant Rules as "YR_RULES"
    participant AC as "Aho-Corasick"
    participant RE as "Regex Engine"
    participant Callback as "User Callback"
    
    App->>Scanner: yr_scanner_create()
    App->>Scanner: yr_scanner_set_callback()
    App->>Scanner: yr_scanner_set_timeout()
    App->>Scanner: yr_scanner_scan_XXX()
    
    Scanner->>Rules: Access compiled rules
    Scanner->>AC: Initialize automaton
    
    loop For each memory block
        Scanner->>AC: Find potential matches
        
        loop For each potential match
            Scanner->>RE: Verify match
            
            alt Match verified
                Scanner->>Callback: CALLBACK_MSG_RULE_MATCHING
            end
        end
    end
    
    Scanner->>Callback: CALLBACK_MSG_SCAN_FINISHED
    App->>Scanner: yr_scanner_destroy()
```

Sources: [libyara/scanner.c:465-647](), [libyara/scan.c:640-771]()

## Memory Block Iteration

YARA uses a memory block abstraction to scan different types of data sources uniformly. The `YR_MEMORY_BLOCK_ITERATOR` provides an interface for accessing blocks of memory from files, memory buffers, or process memory.

Key components:
- `YR_MEMORY_BLOCK_ITERATOR`: Interface for iterating over blocks
- `YR_MEMORY_BLOCK`: Represents a single block of memory

This abstraction allows YARA to use the same scanning logic regardless of the data source.

```mermaid
classDiagram
    class YR_MEMORY_BLOCK_ITERATOR {
        void* context
        YR_MEMORY_BLOCK_ITERATOR_FUNC first
        YR_MEMORY_BLOCK_ITERATOR_FUNC next
        YR_MEMORY_BLOCK_ITERATOR_SIZE_FUNC file_size
        int last_error
    }
    
    class YR_MEMORY_BLOCK {
        size_t size
        uint64_t base
        void* context
        YR_MEMORY_BLOCK_FETCH_DATA_FUNC fetch_data
    }
    
    YR_MEMORY_BLOCK_ITERATOR -- YR_MEMORY_BLOCK : returns
```

Sources: [libyara/types.h:704-745](), [libyara/scanner.c:465-564]()

## Core Scanning Algorithm

The core scanning algorithm is implemented in `_yr_scanner_scan_mem_block()` and follows these steps:

1. Use the Aho-Corasick automaton to quickly identify potential string matches
2. For each potential match:
   - Verify the match using more detailed pattern matching if needed
   - If verified, update match information
3. Check for timeout conditions periodically
4. Report matches through the callback mechanism

```mermaid
flowchart TD
    Start["Start Scan"] --> InitState["Initialize State"]
    InitState --> ScanLoop["Scan Next Byte"]
    ScanLoop --> CheckMatch{"Match Table\nEntry?"}
    
    CheckMatch -->|"No"| GetTransition["Get AC Transition"]
    CheckMatch -->|"Yes"| ProcessMatch["Process Matches"]
    
    ProcessMatch --> VerifyMatch["Verify Match"]
    VerifyMatch --> UpdateMatches["Update Match Info"]
    UpdateMatches --> ScanLoop
    
    GetTransition --> UpdateState["Update State"]
    UpdateState --> CheckTimeout{"Timeout?"}
    
    CheckTimeout -->|"Yes"| Error["Return Error"]
    CheckTimeout -->|"No"| NextByte{"More Bytes?"}
    
    NextByte -->|"Yes"| ScanLoop
    NextByte -->|"No"| FinalMatches["Process Final Matches"]
    FinalMatches --> Done["Done"]
```

Sources: [libyara/scanner.c:45-204](), [libyara/scan.c:172-636]()

## Match Verification

When the Aho-Corasick automaton finds a potential match, YARA verifies it with more detailed checking:

1. For literal strings: Direct comparison
2. For regular expressions: Regex engine verification
3. For hex patterns: Exact pattern matching
4. For strings with modifiers (case-insensitive, wide, etc.): Special comparison functions

For chained strings (e.g., `$a $b`), YARA maintains a list of "unconfirmed matches" until all parts of the chain are found with the correct offsets.

Sources: [libyara/scan.c:406-636](), [libyara/scan.c:143-171]()

## Callback Mechanism

YARA communicates scan results through a callback function provided by the user:

```c
int callback_function(
    YR_SCAN_CONTEXT* context,
    int message,
    void* message_data,
    void* user_data);
```

The callback receives messages such as:
- `CALLBACK_MSG_RULE_MATCHING`: A rule matched
- `CALLBACK_MSG_RULE_NOT_MATCHING`: A rule did not match
- `CALLBACK_MSG_SCAN_FINISHED`: Scanning is complete
- `CALLBACK_MSG_IMPORT_MODULE`: A module is being imported
- `CALLBACK_MSG_MODULE_IMPORTED`: A module was imported
- `CALLBACK_MSG_TOO_MANY_MATCHES`: Too many matches for a string

The callback function returns `CALLBACK_CONTINUE` to continue scanning or `CALLBACK_ABORT` to stop.

Sources: [libyara/include/yara/rules.h:38-49](), [libyara/rules.c:172-294]()

## Public Scanning APIs

YARA provides several high-level scanning functions:

| Function | Purpose |
|----------|---------|
| `yr_rules_scan_mem()` | Scan a memory buffer |
| `yr_rules_scan_file()` | Scan a file on disk |
| `yr_rules_scan_fd()` | Scan a file descriptor |
| `yr_rules_scan_proc()` | Scan a process memory |
| `yr_rules_scan_mem_blocks()` | Scan using a custom memory block iterator |

These functions are thin wrappers around the scanner API that:
1. Create a scanner
2. Configure it with the provided parameters
3. Perform the scan
4. Destroy the scanner

Sources: [libyara/rules.c:172-324](), [libyara/scanner.c:465-647]()

## Performance Optimizations

YARA uses several optimizations to achieve efficient scanning:

1. **Aho-Corasick Automaton**: Fast multi-pattern search algorithm
2. **Atom-based filtering**: Extracts "atoms" (fixed strings) from patterns for faster scanning
3. **Multi-threading**: Can scan directories with multiple threads
4. **Fast-scanning mode**: First-match-only mode for quicker scanning
5. **Timeout mechanism**: Prevents excessive CPU usage
6. **Early termination**: Can stop after a specified number of matches

```mermaid
flowchart LR
    subgraph "Pattern Matching Optimization"
        Patterns["YARA Rules"] --> Atoms["Atom Extraction"]
        Atoms --> ACAutomaton["Aho-Corasick Automaton"]
        ACAutomaton --> FastFilter["Fast Initial Filtering"]
        FastFilter --> DetailedVerification["Detailed Verification"]
    end
```

Sources: [libyara/scan.c:640-771](), [libyara/scanner.c:45-204]()

## Error Handling and Resource Management

YARA's scanner implements robust error handling and resource management:

1. **Timeouts**: Can abort scanning after a specified time
2. **Memory limits**: Controls memory usage during scanning
3. **Error propagation**: Returns error codes to caller
4. **Resource cleanup**: Frees all resources even in error conditions
5. **Maximum match limits**: Can limit the number of matches per string

Sources: [libyara/scanner.c:334-374](), [libyara/scan.c:290-402]()

## Integration with External Code

The scanner architecture is designed to be embedded in other applications:

1. **C API**: Clean interface for C/C++ applications
2. **Python bindings**: High-level API for Python 
3. **Command-line tools**: `yara` and `yarac` utilities
4. **Module system**: Extensible with custom modules

Sources: [docs/capi.rst:198-321](), [docs/yarapython.rst:170-207]()

---

# Page: Process Memory Scanning

# Process Memory Scanning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libyara/include/yara/proc.h](libyara/include/yara/proc.h)
- [libyara/include/yara/rules.h](libyara/include/yara/rules.h)
- [libyara/libyara.c](libyara/libyara.c)
- [libyara/proc.c](libyara/proc.c)
- [libyara/rules.c](libyara/rules.c)

</details>



Process memory scanning in YARA allows you to scan the memory of running processes for patterns defined in your YARA rules. This functionality is particularly useful for malware detection and forensic analysis, enabling you to identify malicious code patterns that may only be visible in memory after unpacking or decryption.

This document covers the architecture and implementation of process memory scanning in YARA, including the API functions, memory block iteration, and platform-specific considerations.

For information about scanning files or in-memory buffers, see [Scanner Architecture](#3.1).

## Process Scanning Architecture

YARA's process memory scanning system uses a layer of abstraction called memory block iterators to access and scan process memory. This architecture allows YARA to handle different operating systems' process memory models through a unified interface.

```mermaid
flowchart TD
    subgraph "Process Scanning API"
        yr_rules_scan_proc["yr_rules_scan_proc()"]
    end
    
    subgraph "Memory Block Iteration"
        iterator["YR_MEMORY_BLOCK_ITERATOR"]
        yr_process_open_iterator["yr_process_open_iterator()"]
        yr_process_get_first_memory_block["yr_process_get_first_memory_block()"]
        yr_process_get_next_memory_block["yr_process_get_next_memory_block()"]
        yr_process_close_iterator["yr_process_close_iterator()"]
    end
    
    subgraph "Memory Block Access"
        memory_block["YR_MEMORY_BLOCK"]
        fetch_data["yr_process_fetch_memory_block_data()"]
    end
    
    subgraph "Internal Scanning"
        yr_rules_scan_mem_blocks["yr_rules_scan_mem_blocks()"]
        scanner["YR_SCANNER"]
        pattern_matching["Pattern Matching Engine"]
    end
    
    yr_rules_scan_proc --> yr_process_open_iterator
    yr_rules_scan_proc --> yr_rules_scan_mem_blocks
    yr_rules_scan_mem_blocks --> scanner
    scanner --> pattern_matching
    yr_process_open_iterator --> iterator
    iterator --> yr_process_get_first_memory_block
    iterator --> yr_process_get_next_memory_block
    yr_process_get_first_memory_block --> memory_block
    yr_process_get_next_memory_block --> memory_block
    memory_block --> fetch_data
    yr_rules_scan_proc --> yr_process_close_iterator
```

Sources: [libyara/rules.c:287-324](), [libyara/proc.c:40-104](), [libyara/include/yara/proc.h:43-56]()

The process scanning architecture consists of several key components:

1. **Process Scanning API**: The `yr_rules_scan_proc` function provides the main entry point for scanning process memory.
2. **Memory Block Iteration**: A set of functions for creating, using, and closing memory block iterators.
3. **Memory Block Access**: Functions for accessing the data within memory blocks.
4. **Internal Scanning**: The internal scanning machinery that applies YARA rules to memory blocks.

## Process Scanning API

YARA provides a simple API for scanning process memory through the `yr_rules_scan_proc` function.

```c
YR_API int yr_rules_scan_proc(
    YR_RULES* rules,
    int pid,
    int flags,
    YR_CALLBACK_FUNC callback,
    void* user_data,
    int timeout);
```

This function takes the following parameters:

| Parameter | Description |
|-----------|-------------|
| `rules` | Pointer to a compiled rules object |
| `pid` | Process ID to scan |
| `flags` | Scanning flags that control behavior |
| `callback` | Function called for each matching rule and when scanning finishes |
| `user_data` | User-defined data passed to the callback function |
| `timeout` | Maximum time (in seconds) allowed for scanning |

Sources: [libyara/rules.c:287-324](), [libyara/include/yara/rules.h:109-115]()

### Implementation Details

The `yr_rules_scan_proc` function performs several operations:

1. Opens a memory block iterator for the specified process ID
2. Sets the `SCAN_FLAGS_PROCESS_MEMORY` flag to indicate that we're scanning process memory
3. Calls `yr_rules_scan_mem_blocks` to scan the memory blocks
4. Closes the memory block iterator

Here's the implementation from [libyara/rules.c:287-324]():

```c
YR_API int yr_rules_scan_proc(
    YR_RULES* rules,
    int pid,
    int flags,
    YR_CALLBACK_FUNC callback,
    void* user_data,
    int timeout)
{
  YR_MEMORY_BLOCK_ITERATOR iterator;
  
  int result = yr_process_open_iterator(pid, &iterator);
  
  if (result == ERROR_SUCCESS)
  {
    result = yr_rules_scan_mem_blocks(
        rules,
        &iterator,
        flags | SCAN_FLAGS_PROCESS_MEMORY,
        callback,
        user_data,
        timeout);
        
    yr_process_close_iterator(&iterator);
  }
  
  return result;
}
```

Sources: [libyara/rules.c:287-324]()

## Memory Block Iterator System

The memory block iterator system is a key abstraction that allows YARA to access process memory regardless of the underlying operating system. It consists of an iterator context structure and functions to create, use, and close iterators.

```mermaid
classDiagram
    class YR_MEMORY_BLOCK_ITERATOR {
        +void* context
        +YR_MEMORY_BLOCK* first()
        +YR_MEMORY_BLOCK* next()
        +size_t file_size()
        +int last_error
    }
    
    class YR_PROC_ITERATOR_CTX {
        +const uint8_t* buffer
        +size_t buffer_size
        +YR_MEMORY_BLOCK current_block
        +void* proc_info
    }
    
    class YR_MEMORY_BLOCK {
        +size_t size
        +uint64_t base
        +void* context
        +const uint8_t* fetch_data()
    }
    
    YR_MEMORY_BLOCK_ITERATOR *-- YR_PROC_ITERATOR_CTX : contains
    YR_PROC_ITERATOR_CTX *-- YR_MEMORY_BLOCK : contains current_block
```

Sources: [libyara/include/yara/proc.h:35-41](), [libyara/proc.c:40-104]()

### Opening an Iterator

The `yr_process_open_iterator` function creates and initializes a memory block iterator for a specific process:

```c
YR_API int yr_process_open_iterator(int pid, YR_MEMORY_BLOCK_ITERATOR* iterator)
{
  YR_PROC_ITERATOR_CTX* context = (YR_PROC_ITERATOR_CTX*) yr_malloc(
      sizeof(YR_PROC_ITERATOR_CTX));
      
  // Initialize context and iterator
  iterator->context = context;
  iterator->first = yr_process_get_first_memory_block;
  iterator->next = yr_process_get_next_memory_block;
  iterator->last_error = ERROR_SUCCESS;
  iterator->file_size = NULL;  // Process memory has no defined size
  
  // Initialize context fields
  context->buffer = NULL;
  context->buffer_size = 0;
  context->current_block.base = 0;
  context->current_block.size = 0;
  context->current_block.context = context;
  context->current_block.fetch_data = yr_process_fetch_memory_block_data;
  context->proc_info = NULL;
  
  // Attach to the process - platform-specific implementation
  return _yr_process_attach(pid, context);
}
```

Sources: [libyara/proc.c:40-82]()

### Closing an Iterator

After scanning is complete, the iterator must be closed to release resources:

```c
YR_API int yr_process_close_iterator(YR_MEMORY_BLOCK_ITERATOR* iterator)
{
  YR_PROC_ITERATOR_CTX* context = (YR_PROC_ITERATOR_CTX*) iterator->context;
  
  if (context != NULL)
  {
    _yr_process_detach(context);  // Platform-specific detachment
    
    if (context->buffer != NULL)
      yr_free((void*) context->buffer);
      
    yr_free(context->proc_info);
    yr_free(context);
    
    iterator->context = NULL;
  }
  
  return ERROR_SUCCESS;
}
```

Sources: [libyara/proc.c:84-104]()

## Memory Block Iteration Process

When scanning process memory, YARA iterates through memory blocks belonging to the target process. This is done using the memory block iterator functions `yr_process_get_first_memory_block` and `yr_process_get_next_memory_block`.

```mermaid
sequenceDiagram
    participant Scanner as "Scanner"
    participant API as "yr_rules_scan_proc()"
    participant Iterator as "Memory Block Iterator"
    participant Process as "Target Process Memory"
    
    Scanner->>API: Call with process ID
    API->>Iterator: Open iterator
    Iterator->>Process: Attach to process
    
    loop For each memory block
        API->>Iterator: Get first/next block
        Iterator->>Process: Read memory block info
        Process-->>Iterator: Return block info
        Iterator-->>API: Return memory block
        API->>Iterator: Fetch block data
        Iterator->>Process: Read block content
        Process-->>Iterator: Return block content
        Iterator-->>API: Return block data
        API->>Scanner: Scan block data
    end
    
    API->>Iterator: Close iterator
    Iterator->>Process: Detach from process
    Iterator-->>API: Cleanup complete
    API-->>Scanner: Return scan results
```

Sources: [libyara/rules.c:287-324](), [libyara/proc.c:40-104]()

## Error Handling

Process memory scanning can encounter various errors, such as:

- `ERROR_COULD_NOT_ATTACH_TO_PROCESS`: Failed to attach to the target process
- `ERROR_COULD_NOT_READ_PROCESS_MEMORY`: Failed to read process memory
- `ERROR_SCAN_TIMEOUT`: Scan operation exceeded the timeout period
- `ERROR_INSUFFICIENT_MEMORY`: Not enough memory for the scan operation

YARA's API functions return error codes that should be checked by the caller to ensure proper error handling.

Sources: [libyara/libyara.c:137-204]()

## Configuration Options

YARA provides configuration options that affect process memory scanning. The most important one is `YR_CONFIG_MAX_PROCESS_MEMORY_CHUNK`, which limits the maximum size of memory chunks read from processes.

This option can be set using the `yr_set_configuration_uint64` function:

```c
uint64_t max_chunk_size = 1024 * 1024 * 100;  // 100 MB
yr_set_configuration_uint64(YR_CONFIG_MAX_PROCESS_MEMORY_CHUNK, max_chunk_size);
```

By default, YARA sets this value to `DEFAULT_MAX_PROCESS_MEMORY_CHUNK`, which is defined internally.

Sources: [libyara/libyara.c:453-458]()

## Platform-Specific Implementations

YARA implements process memory access differently for each supported platform:

1. **Windows**: Uses the Windows API functions like `OpenProcess`, `VirtualQueryEx`, and `ReadProcessMemory`
2. **Linux**: Uses the `/proc/<pid>/maps` file to enumerate memory regions and `/proc/<pid>/mem` to read memory
3. **macOS/Darwin**: Uses Mach-specific APIs to access process memory

These platform-specific implementations are abstracted by the memory block iterator system, allowing the higher-level code to work the same way regardless of platform.

## Example Usage

Here's an example of how to use YARA's process scanning API:

```c
#include <yara.h>

int callback(
    YR_SCAN_CONTEXT* context,
    int message,
    void* message_data,
    void* user_data)
{
    if (message == CALLBACK_MSG_RULE_MATCHING)
    {
        YR_RULE* rule = (YR_RULE*)message_data;
        printf("Rule matched: %s\n", rule->identifier);
    }
    return CALLBACK_CONTINUE;
}

int main(int argc, char* argv[])
{
    YR_RULES* rules;
    int pid;
    int result;
    
    /* Initialize YARA */
    yr_initialize();
    
    /* Load compiled rules from file */
    result = yr_rules_load("rules.yarc", &rules);
    if (result != ERROR_SUCCESS)
    {
        fprintf(stderr, "Error loading rules\n");
        exit(1);
    }
    
    /* Get process ID to scan */
    pid = atoi(argv[1]);
    
    /* Scan process memory */
    result = yr_rules_scan_proc(
        rules,
        pid,
        0,             /* flags */
        callback,
        NULL,          /* user_data */
        60);           /* timeout in seconds */
    
    if (result != ERROR_SUCCESS)
    {
        fprintf(stderr, "Error scanning process: %d\n", result);
    }
    
    /* Clean up */
    yr_rules_destroy(rules);
    yr_finalize();
    
    return 0;
}
```

## Summary

YARA's process memory scanning provides a powerful mechanism for identifying patterns in running processes. The system uses memory block iterators to access process memory in a platform-independent way, while providing platform-specific implementations under the hood. This allows YARA to scan process memory on different operating systems using a consistent API.

Key points:

1. The main API function is `yr_rules_scan_proc`
2. Process memory is accessed through memory block iterators
3. Platform-specific code handles the actual memory access
4. Configuration options allow tuning performance and resource usage
5. Error handling is important for dealing with access restrictions and other issues

By understanding the architecture and implementation details of YARA's process memory scanning, you can effectively use this feature for advanced malware detection and forensic analysis.

---

# Page: Pattern Matching Engine

# Pattern Matching Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libyara/ahocorasick.c](libyara/ahocorasick.c)
- [libyara/atoms.c](libyara/atoms.c)
- [libyara/hex_grammar.c](libyara/hex_grammar.c)
- [libyara/hex_grammar.h](libyara/hex_grammar.h)
- [libyara/hex_grammar.y](libyara/hex_grammar.y)
- [libyara/include/yara/ahocorasick.h](libyara/include/yara/ahocorasick.h)
- [libyara/include/yara/atoms.h](libyara/include/yara/atoms.h)
- [libyara/include/yara/limits.h](libyara/include/yara/limits.h)
- [libyara/include/yara/re.h](libyara/include/yara/re.h)
- [libyara/include/yara/types.h](libyara/include/yara/types.h)
- [libyara/re.c](libyara/re.c)
- [libyara/re_grammar.c](libyara/re_grammar.c)
- [libyara/re_grammar.h](libyara/re_grammar.h)
- [libyara/re_grammar.y](libyara/re_grammar.y)
- [libyara/scan.c](libyara/scan.c)
- [libyara/scanner.c](libyara/scanner.c)
- [tests/test-alignment.c](tests/test-alignment.c)
- [tests/test-api.c](tests/test-api.c)
- [tests/test-atoms.c](tests/test-atoms.c)
- [tests/util.c](tests/util.c)
- [tests/util.h](tests/util.h)

</details>



The Pattern Matching Engine is the core component of YARA responsible for efficiently locating patterns within the data being scanned. It implements several algorithms and techniques to quickly identify potential matches and then verify them. This page explains how the pattern matching engine works, its key components, and the underlying algorithms that make efficient pattern matching possible.

For information about the Rule Compilation process that prepares patterns for matching, see [Rule Compilation and Parsing](#2). For details on how YARA scans files and memory, see [Rule Scanning and Execution](#3).

## Architecture Overview

The Pattern Matching Engine combines several techniques to achieve efficient pattern matching:

```mermaid
flowchart TD
    subgraph "Pattern Matching Process"
        Input["Input Data"] --> AC["Aho-Corasick Automaton"]
        AC --> PotentialMatches["Potential Matches"]
        PotentialMatches --> Verification["Match Verification"]
        Verification --> RE["Regular Expression Engine"]
        Verification --> HEX["Hex Pattern Verification"]
        RE & HEX --> Matches["Confirmed Matches"]
    end

    subgraph "Preprocessing"
        Rules["YARA Rules"] --> Compiler["Rule Compiler"]
        Compiler --> AtomExtraction["Atom Extraction"]
        AtomExtraction --> AhoCorasick["Build Aho-Corasick Automaton"]
        Compiler --> RegexCompilation["Regex Compilation"]
    end

    AtomExtraction -.-> AC
    RegexCompilation -.-> RE
```

Sources: [libyara/re.c:30-38](), [libyara/atoms.c:30-78](), [libyara/ahocorasick.c:1-28](), [libyara/scanner.c:45-204]()

The pattern matching process consists of two main phases:
1. **Filtering Phase**: Using the Aho-Corasick automaton to quickly identify potential matches
2. **Verification Phase**: Verifying potential matches using more detailed pattern matching

## Atoms: The Foundation of Efficient Matching

### What Are Atoms?

Atoms are small, fixed-length substrings extracted from patterns that are used as anchors for the initial matching phase. They function as a filtering mechanism - if an atom isn't found in the input data, the pattern it belongs to cannot possibly match.

```mermaid
flowchart LR
    subgraph "Atom Examples"
        direction LR
        Pattern1["Hex Pattern: { 01 02 03 04 05 ?? 06 07 08 [1-2] 09 0A }"]
        Atoms1["Atoms: '01 02 03 04 05', '06 07 08', '09 0A'"]
        
        Pattern2["Regexp: /abc.*ed[0-9]+fgh/"]
        Atoms2["Atoms: 'abc', 'ed', 'fgh'"]
    end
    
    Pattern1 --> Atoms1
    Pattern2 --> Atoms2
```

Sources: [libyara/atoms.c:30-58]()

Atoms have a maximum length of `YR_MAX_ATOM_LENGTH` (defined as 4 in [libyara/include/yara/limits.h:67]()), which is a configurable parameter. The engine always tries to use the most distinctive atoms possible to minimize false positives during the filtering phase.

### Atom Extraction

Atoms are extracted from both regular expressions and hex strings:

```mermaid
flowchart TD
    subgraph "Atom Extraction Process"
        RegexOrHex["Regex or Hex Pattern"] --> Parse["Parse Pattern"]
        Parse --> Extract["Extract Atoms"]
        Extract --> Assess["Assess Atom Quality"]
        Assess --> Select["Select Best Atoms"]
        Select --> AtomTree["Build Atom Tree"]
    end
```

Sources: [libyara/atoms.c:80-626]()

When multiple atoms are possible, YARA builds an atom tree to represent the possible combinations of atoms that can be searched:

```mermaid
flowchart TD
    subgraph "Atom Tree Example"
        OR["OR"] --> A["Atom 'Look'"]
        OR --> AND["AND"]
        OR --> C["Atom 'this'"]
        AND --> B1["Atom 'at'"]
        AND --> B2["Atom 'into'"]
    end
```

Sources: [libyara/atoms.c:59-77]()

### Atom Quality

Not all atoms are equally useful for efficient matching. YARA assigns a quality score to atoms based on:

1. Length of the atom
2. Byte diversity within the atom
3. Presence of common bytes (like 0x00, 0xFF)
4. Number of masked bytes (wildcards)

```mermaid
flowchart TD
    subgraph "Atom Quality Assessment"
        Atom["Atom"] --> Length["Length Assessment"]
        Atom --> Diversity["Byte Diversity"]
        Atom --> CommonBytes["Common Byte Check"]
        Atom --> Wildcards["Wildcard Analysis"]
        
        Length & Diversity & CommonBytes & Wildcards --> Score["Quality Score"]
    end
```

Sources: [libyara/atoms.c:106-202]()

Atoms with higher quality scores provide more efficient filtering. For example, an atom consisting of four unique bytes has a higher quality than an atom with four identical bytes or an atom containing common values like 0x00.

## Aho-Corasick Algorithm

The Aho-Corasick algorithm is a string-searching algorithm that efficiently locates multiple patterns in a text simultaneously. YARA uses this algorithm to search for all the atoms extracted from patterns in a single pass through the input data.

### Automaton Construction

```mermaid
flowchart TD
    subgraph "Aho-Corasick Automaton Construction"
        Atoms["Atom Collection"] --> BuildTrie["Build Trie Structure"]
        BuildTrie --> CreateFailureLinks["Create Failure Links"]
        CreateFailureLinks --> OptimizeLinks["Optimize Failure Links"]
        OptimizeLinks --> BuildTable["Build Transition Table"]
    end
```

Sources: [libyara/ahocorasick.c:216-326](), [libyara/ahocorasick.c:360-398]()

The Aho-Corasick automaton is built in several steps:
1. Construction of a trie from all atoms
2. Creation of failure links that indicate where to continue matching when a character doesn't match
3. Optimization of failure links to improve performance
4. Construction of an efficient transition table

### Matching Process

During scanning, the Aho-Corasick algorithm efficiently processes the input data one byte at a time:

```mermaid
flowchart TD
    subgraph "Aho-Corasick Scanning"
        Start["Start State"] --> ReadByte["Read Input Byte"]
        ReadByte --> Transition["Transition to Next State"]
        Transition --> CheckMatch["Check for Match"]
        CheckMatch --> |"No Match"|ReadNext["Read Next Byte"]
        CheckMatch --> |"Match Found"|ReportMatch["Report Potential Match"]
        ReadNext --> Transition
        ReportMatch --> ReadNext
    end
```

Sources: [libyara/scanner.c:74-152]()

Each time a match is found in the Aho-Corasick automaton, it represents a potential match for one or more patterns. These potential matches are then verified using more detailed pattern matching.

## Regular Expression Engine

YARA implements a regular expression engine based on Thompson's algorithm, which constructs a non-deterministic finite automaton (NFA) to represent the regular expression.

### Regex Compilation

```mermaid
flowchart TD
    subgraph "Regular Expression Compilation"
        RegexPattern["Regex Pattern"] --> Parse["Parse Regex"]
        Parse --> AST["Build Abstract Syntax Tree"]
        AST --> EmitCode["Emit Bytecode"]
        EmitCode --> CompiledRegex["Compiled Regex"]
    end
```

Sources: [libyara/re.c:202-220](), [libyara/re.c:1203-1220]()

The regex compilation process transforms a pattern string into executable bytecode:
1. The pattern is parsed into an abstract syntax tree (AST)
2. The AST is traversed to emit bytecode
3. The bytecode is used by the matcher to perform matching

### Regex Execution

```mermaid
flowchart TD
    subgraph "Regex Matching Process"
        Input["Input Data"] --> Initialize["Initialize Fibers"]
        Initialize --> Execute["Execute NFA"]
        Execute --> Fibers["Create/Destroy Fibers"]
        Fibers --> ExecuteMore["Continue Execution"]
        ExecuteMore --> MatchFound["Match Found"]
        ExecuteMore --> NoMatch["No Match"]
    end
```

Sources: [libyara/re.c:1222-1322]()

The regular expression engine uses a "fiber" (thread) based execution model:
1. Each active state in the NFA is represented by a fiber
2. Fibers are created and destroyed as needed during matching
3. When a fiber reaches an accept state, a match is reported

## Match Verification Process

When the Aho-Corasick automaton identifies a potential match, further verification is required to confirm if the full pattern matches:

```mermaid
flowchart TD
    subgraph "Match Verification Process"
        PotentialMatch["Potential Match from Aho-Corasick"] --> CheckType["Check Pattern Type"]
        CheckType --> |"Regex"|VerifyRegex["Verify with Regex Engine"]
        CheckType --> |"Hex String"|VerifyHex["Verify Hex Pattern"]
        CheckType --> |"Exact String"|VerifyString["Verify String Match"]
        
        VerifyRegex & VerifyHex & VerifyString --> |"Success"|ConfirmMatch["Confirm Match"]
        VerifyRegex & VerifyHex & VerifyString --> |"Failure"|Discard["Discard Match"]
        
        ConfirmMatch --> Chained{Is Chained?}
        Chained --> |"Yes"|VerifyChain["Verify Chain Conditions"]
        Chained --> |"No"|RecordMatch["Record Match"]
        VerifyChain --> |"Success"|RecordMatch
        VerifyChain --> |"Failure"|Discard
    end
```

Sources: [libyara/scan.c:784-920](), [libyara/scan.c:406-636]()

The verification process depends on the pattern type:
1. **Regular Expressions**: The regex engine verifies if the pattern matches at the given position
2. **Hex Patterns**: The hex pattern matching code verifies if the pattern matches at the position
3. **Exact Strings**: A direct comparison verifies if the string matches

For chained patterns (e.g., `{ 01 02 03 [0-10] 04 05 06 }`), additional verification ensures that all parts of the chain match with the correct distances between them.

## Performance Considerations

The Pattern Matching Engine includes several optimizations to maximize performance:

1. **Atom Selection**: Choosing high-quality atoms reduces false positives
2. **Aho-Corasick Optimization**: Optimizing failure links and transition tables
3. **Fast Path for Simple Patterns**: Simple patterns can bypass the regular expression engine
4. **Memory Management**: Efficient memory management with fiber pools

```mermaid
flowchart TD
    subgraph "Performance Optimizations"
        Atom["Atom Quality Assessment"] --> Filter["Minimize False Positives"]
        AC["Aho-Corasick Optimizations"] --> Transitions["Efficient Transitions"]
        FastPath["Fast Path Execution"] --> SkipRE["Skip Full Regex for Simple Patterns"]
        MemPool["Memory Pooling"] --> Reuse["Reuse Allocations"]
    end
```

Sources: [libyara/atoms.c:106-305](), [libyara/ahocorasick.c:360-398](), [libyara/re.c:1222-1350]()

The engine also includes mechanisms to detect when matching is becoming too slow or consuming too many resources, allowing for timely termination of problematic scans.

## String Matching Types

YARA supports several types of string matching:

| String Type | Description | Matching Mechanism |
|-------------|-------------|-------------------|
| Text String | Plain text string | Direct comparison or case-insensitive comparison |
| Hex String | Binary pattern with wildcards | Specialized hex pattern matcher |
| Regular Expression | PCRE-like patterns | Thompson NFA-based regexp engine |
| Wide String | UTF-16LE encoded strings | Specialized wide string matching |
| XOR String | Strings encoded with XOR | XOR-aware matching |
| Base64 String | Base64 encoded strings | Converted to regex alternatives |

Sources: [libyara/scan.c:142-255]()

Each string type has specialized matching functions optimized for the specific characteristics of that type.

## Integration with Scanning Process

The Pattern Matching Engine integrates with the scanner module to perform complete file/memory scans:

```mermaid
flowchart TD
    subgraph "Scanning Process"
        Input["Input Data"] --> Blocks["Memory Blocks"]
        Blocks --> ForEachBlock["For Each Block"]
        ForEachBlock --> ScanBlock["Scan Block"]
        ScanBlock --> ACMatch["Aho-Corasick Matching"]
        ACMatch --> Verify["Verify Matches"]
        Verify --> CollectResults["Collect Results"]
        CollectResults --> EvalRules["Evaluate Rules"]
    end
```

Sources: [libyara/scanner.c:464-555]()

The scanning process handles:
1. Breaking input into manageable blocks
2. Applying the pattern matching engine to each block
3. Collecting and organizing match results
4. Evaluating rule conditions based on matches

## Conclusion

YARA's Pattern Matching Engine combines multiple techniques to achieve efficient and accurate pattern matching across a variety of pattern types. By using atom extraction, the Aho-Corasick algorithm, and a specialized regular expression engine, it can quickly identify patterns in large amounts of data while minimizing false positives.

The engine is designed with flexibility and performance in mind, allowing it to handle complex pattern matching tasks efficiently while providing detailed match information that can be used for rule evaluation and threat detection.

Sources: [libyara/re.c](), [libyara/atoms.c](), [libyara/ahocorasick.c](), [libyara/scanner.c]()

---

# Page: Regular Expression Engine

# Regular Expression Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libyara/exec.c](libyara/exec.c)
- [libyara/grammar.c](libyara/grammar.c)
- [libyara/grammar.h](libyara/grammar.h)
- [libyara/grammar.y](libyara/grammar.y)
- [libyara/include/yara/exec.h](libyara/include/yara/exec.h)
- [libyara/include/yara/re.h](libyara/include/yara/re.h)
- [libyara/include/yara/types.h](libyara/include/yara/types.h)
- [libyara/re.c](libyara/re.c)
- [libyara/scan.c](libyara/scan.c)
- [libyara/scanner.c](libyara/scanner.c)
- [tests/test-alignment.c](tests/test-alignment.c)
- [tests/test-rules.c](tests/test-rules.c)

</details>



This document explains the regular expression engine in YARA, which provides pattern matching capabilities for YARA rules. The engine is responsible for parsing, compiling, and executing regular expressions against target data. For information about the Aho-Corasick algorithm used for string matching, see [Atom Extraction and Aho-Corasick](#4.2).

## Overview

YARA's regular expression engine implements Thompson's algorithm as described by Russ Cox. This approach uses a non-deterministic finite automaton (NFA) for matching patterns without backtracking, making it efficient even with complex patterns that cause traditional backtracking engines to suffer from exponential time complexity.

The engine follows these key steps:
1. Parse the regular expression into an abstract syntax tree (AST)
2. Optimize the AST when possible
3. Emit bytecode from the AST
4. Execute the bytecode against input data using a virtual machine

```mermaid
flowchart TD
    subgraph "User Interface"
        regex["Regular Expression Input"]
    end
    
    subgraph "Parsing"
        parse["yr_re_parse()"]
        ast["RE_AST Structure"]
        regex --> parse
        parse --> ast
    end
    
    subgraph "Compilation"
        optimize["AST Optimizations"]
        emit["yr_re_ast_emit_code()"]
        bytecode["RE Bytecode"]
        ast --> optimize
        optimize --> emit
        emit --> bytecode
    end
    
    subgraph "Execution"
        exec["yr_re_exec()"]
        fast_exec["yr_re_fast_exec()"]
        match["Match Results"]
        bytecode --> exec
        bytecode --> fast_exec
        exec --> match
        fast_exec --> match
    end
```

Sources: [libyara/re.c:30-38](), [libyara/re.c:213-233](), [libyara/re.c:279-296]()

## Regular Expression Representation

### Node Structure

Regular expressions are represented as trees of `RE_NODE` structures. Each node has a type that describes what it represents in the pattern.

```mermaid
classDiagram
    direction TB
    class RE_NODE {
        int type
        int value/count/start
        int mask/end
        int greedy
        RE_CLASS* re_class
        RE_NODE* children_head
        RE_NODE* children_tail
        RE_NODE* prev_sibling
        RE_NODE* next_sibling
        YR_ARENA_REF forward_code_ref
        YR_ARENA_REF backward_code_ref
    }
    
    class RE_AST {
        uint32_t flags
        RE_NODE* root_node
    }
    
    class RE_CLASS {
        uint8_t negated
        uint8_t bitmap[32]
    }
    
    RE_AST --> "1" RE_NODE : root_node
    RE_NODE --> "*" RE_NODE : children
    RE_NODE --> "0..1" RE_CLASS : re_class
```

Sources: [libyara/include/yara/types.h:359-393](), [libyara/re.c:124-160]()

### Node Types

YARA's regex engine supports various node types to represent different pattern elements:

| Type | Description | Example |
|------|-------------|---------|
| RE_NODE_LITERAL | Single character | "a" |
| RE_NODE_MASKED_LITERAL | Masked character | "(a \| b)" |
| RE_NODE_ANY | Any character | "." |
| RE_NODE_CLASS | Character class | "[abc]" |
| RE_NODE_CONCAT | Sequence of nodes | "ab" |
| RE_NODE_ALT | Alternative patterns | "a\|b" |
| RE_NODE_RANGE | Quantifier range | "a{2,5}" |
| RE_NODE_STAR | Zero or more | "a*" |
| RE_NODE_PLUS | One or more | "a+" |
| RE_NODE_WORD_CHAR | Word character | "\w" |
| RE_NODE_NON_WORD_CHAR | Non-word character | "\W" |
| RE_NODE_DIGIT | Digit | "\d" |
| RE_NODE_NON_DIGIT | Non-digit | "\D" |
| RE_NODE_SPACE | Whitespace | "\s" |
| RE_NODE_NON_SPACE | Non-whitespace | "\S" |
| RE_NODE_ANCHOR_START | Start of text | "^" |
| RE_NODE_ANCHOR_END | End of text | "$" |
| RE_NODE_WORD_BOUNDARY | Word boundary | "\b" |
| RE_NODE_NON_WORD_BOUNDARY | Non-word boundary | "\B" |
| RE_NODE_RANGE_ANY | Range of any char | ".{2,5}" |

Sources: [libyara/include/yara/re.h:41-63]()

## Compiling Regular Expressions

The compilation process transforms a regex pattern string into an executable bytecode representation.

### Parsing

The `yr_re_parse` function parses a regular expression string into an abstract syntax tree (AST). The AST represents the structure of the regular expression as a tree of nodes.

```mermaid
flowchart TD
    subgraph "Parsing Process"
        input["Regular Expression String"] --> parse["yr_parse_re_string()"]
        parse --> ast["RE_AST Structure"]
    end
    
    subgraph "Example AST for 'a(b|c)*d'"
        root["RE_NODE_CONCAT"] --- a["RE_NODE_LITERAL (a)"]
        root --- star["RE_NODE_STAR"]
        root --- d["RE_NODE_LITERAL (d)"]
        star --- alt["RE_NODE_ALT"]
        alt --- b["RE_NODE_LITERAL (b)"]
        alt --- c["RE_NODE_LITERAL (c)"]
    end
```

Sources: [libyara/re.c:213-224]()

### Optimizations

During compilation, several optimizations are applied:

1. **Literal Extraction**: The engine can identify pure literal strings in regular expressions for faster matching.
2. **Unbounded Quantifier Detection**: The engine detects patterns like `.*` or `.+` that can cause performance issues.
3. **Chain Point Splitting**: Complex expressions can be split at certain points to optimize matching.

```mermaid
flowchart TD
    ast["RE_AST"] --> lit_check["yr_re_ast_extract_literal()"]
    ast --> unbound_check["yr_re_ast_has_unbounded_quantifier_for_dot()"]
    ast --> split_check["yr_re_ast_split_at_chaining_point()"]
    
    lit_check --> |"Literal found"| literal["Pure Literal String"]
    lit_check --> |"Not literal"| regex_vm["Regular Expression VM"]
    
    unbound_check --> |"Has .* or .+"| warn["Performance Warning"]
    
    split_check --> |"Can be split"| part1["First Part"]
    split_check --> |"Can be split"| part2["Second Part"]
```

Sources: [libyara/re.c:306-398](), [libyara/re.c:460-520]()

### Bytecode Generation

The function `yr_re_ast_emit_code` generates bytecode from the AST. This bytecode consists of instructions for a virtual machine that will perform the actual matching.

The bytecode is composed of opcodes that represent matching operations and control flow:

| Opcode Type | Examples | Description |
|-------------|----------|-------------|
| Matching Opcodes | RE_OPCODE_LITERAL, RE_OPCODE_ANY | Match specific input patterns |
| Control Flow Opcodes | RE_OPCODE_SPLIT_A, RE_OPCODE_JUMP | Control execution flow |
| Special Matchers | RE_OPCODE_WORD_BOUNDARY | Match special conditions |
| Repetition Opcodes | RE_OPCODE_REPEAT_ANY_GREEDY | Handle repetition quantifiers |

Sources: [libyara/re.c:521-1098](), [libyara/include/yara/re.h:65-102]()

## Execution Engine

### Thompson's NFA Algorithm

YARA's regex engine uses Thompson's algorithm, which constructs a non-deterministic finite automaton (NFA) and simulates it in a way that avoids the exponential backtracking of traditional engines.

The key implementation detail is the use of "fibers" (referred to as "threads" in Thompson's original algorithm) that represent active states in the NFA. The engine creates and manages these fibers to track all possible match paths simultaneously.

```mermaid
flowchart TD
    start["Input Start"] --> initialize["Initialize Fiber List"]
    initialize --> process["Process Next Character"]
    process --> |"For each active fiber"| match_check["Check for Matches"]
    match_check --> |"Match found"| report["Report Match"]
    match_check --> |"Continue"| next_state["Advance to Next States"]
    next_state --> |"More input"| process
    next_state --> |"End of input"| final_check["Check Final States"]
    final_check --> |"Match in final state"| report
    final_check --> |"No match"| done["Done"]
    report --> done
```

Sources: [libyara/re.c:1099-3142]()

### Execution States

During execution, the regex engine maintains these key data structures:

1. **RE_FIBER**: Represents a single execution path in the NFA
2. **RE_FIBER_LIST**: A list of currently active fibers
3. **RE_FIBER_POOL**: A pool of pre-allocated fibers for efficiency

The main execution function `yr_re_exec` processes the bytecode against input data, managing these fibers to find matches efficiently.

Sources: [libyara/re.c:1099-3142]()

### Fast Execution Path

The engine also provides a specialized execution path (`yr_re_fast_exec`) for certain regular expressions that can be executed more efficiently with a simpler algorithm.

```mermaid
flowchart TD
    input["Input Data"] --> check["Check RE_FLAGS_FAST_REGEXP"]
    check --> |"Fast path available"| fast["yr_re_fast_exec()"]
    check --> |"Complex pattern"| standard["yr_re_exec()"]
    fast --> result["Match Results"]
    standard --> result
```

Sources: [libyara/re.c:3143-3254]()

## Flags and Options

The regex engine supports various flags to modify its behavior:

| Flag | Description |
|------|-------------|
| RE_FLAGS_FAST_REGEXP | Use fast execution path when possible |
| RE_FLAGS_BACKWARDS | Match backwards through input |
| RE_FLAGS_EXHAUSTIVE | Find all possible matches |
| RE_FLAGS_WIDE | Match wide (2-byte) characters |
| RE_FLAGS_NO_CASE | Case-insensitive matching |
| RE_FLAGS_SCAN | Scan for matches anywhere in input |
| RE_FLAGS_DOT_ALL | Allow dot to match newlines |
| RE_FLAGS_GREEDY | Use greedy quantifiers |
| RE_FLAGS_UNGREEDY | Use non-greedy quantifiers |

Sources: [libyara/include/yara/re.h:94-102]()

## Integration with YARA Rules

Regular expressions in YARA are used in two main ways:

1. **String Patterns**: Directly as string patterns in rules
2. **Condition Matching**: Using the `matches` operator in conditions

Example of regex usage in YARA rules:

```
rule ExampleRegex {
    strings:
        $a = /http:\/\/[a-z0-9.]+\.evil\.com/
    condition:
        $a
}
```

When the `matches` operator is used, the regex engine is invoked during rule condition evaluation:

```
rule ExampleMatches {
    strings:
        $s = "suspicious"
    condition:
        $s matches /[a-z]+/
}
```

Sources: [libyara/exec.c:419-1073](), [libyara/exec.c:1741-1798]()

## Performance Considerations

The regex engine includes several mechanisms to identify and warn about potentially slow patterns:

1. **Unbounded Dot Quantifiers**: Patterns like `.*` and `.+` are detected and may generate warnings
2. **Complex Backtracking**: Thompson's algorithm avoids the exponential backtracking of traditional engines
3. **Chaining**: Long patterns with gaps can be split into multiple smaller patterns

Sources: [libyara/re.c:363-398](), [libyara/re.c:460-520]()

---

# Page: Atom Extraction and Aho-Corasick

# Atom Extraction and Aho-Corasick

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libyara/ahocorasick.c](libyara/ahocorasick.c)
- [libyara/atoms.c](libyara/atoms.c)
- [libyara/include/yara/ahocorasick.h](libyara/include/yara/ahocorasick.h)
- [libyara/include/yara/atoms.h](libyara/include/yara/atoms.h)
- [libyara/include/yara/limits.h](libyara/include/yara/limits.h)
- [libyara/include/yara/re.h](libyara/include/yara/re.h)
- [libyara/include/yara/types.h](libyara/include/yara/types.h)
- [libyara/re.c](libyara/re.c)
- [libyara/scan.c](libyara/scan.c)
- [libyara/scanner.c](libyara/scanner.c)
- [tests/test-alignment.c](tests/test-alignment.c)
- [tests/test-api.c](tests/test-api.c)
- [tests/test-atoms.c](tests/test-atoms.c)
- [tests/util.c](tests/util.c)
- [tests/util.h](tests/util.h)

</details>



This document explains YARA's atom extraction process and Aho-Corasick automaton, which together form a critical part of YARA's pattern matching system. These components significantly improve YARA's scanning performance by quickly identifying potential matches before performing more expensive verification operations.

## Overview

When YARA scans files or memory for matches, performing full pattern matching (especially with regular expressions) on every byte would be prohibitively slow. Instead, YARA uses a two-phase approach:

1. **Fast Filtering**: Use an Aho-Corasick automaton to efficiently identify locations where patterns might match
2. **Verification**: Only perform full pattern matching at locations identified during filtering

The key insight is that every string pattern (whether literal, hex, or regular expression) contains fixed substrings called "atoms" that must be present for the pattern to match. By searching for these atoms first, YARA can quickly eliminate areas that cannot possibly contain a match.

Sources: [libyara/atoms.c:29-78]()

## Atom Extraction Process

### What is an Atom?

An atom is a fixed substring extracted from a pattern. For example:

- From the hex pattern `{ 01 02 03 04 05 ?? 06 07 08 [1-2] 09 0A }`, the atoms are the byte sequences `0102030405`, `060708`, and `090A`.
- From the regular expression `/abc.*ed[0-9]+fgh/`, the atoms are `abc`, `ed`, and `fgh`.

Each atom is represented by the `YR_ATOM` structure, which contains:

```
struct YR_ATOM {
  uint8_t length;
  uint8_t bytes[YR_MAX_ATOM_LENGTH];
  uint8_t mask[YR_MAX_ATOM_LENGTH];
};
```

The maximum atom length is defined in `limits.h`, typically 4 bytes.

Sources: [libyara/include/yara/atoms.h:49-54](), [libyara/include/yara/limits.h:64-68]()

### Extraction Workflow

```mermaid
flowchart TD
    subgraph "Input Patterns"
        hex["Hex string: { 01 02 03 04 ?? 05 }"]
        regex["Regexp: /abc.*def/"]
        lit["Literal: 'password'"]
    end
    
    subgraph "Atom Extraction"
        extract["Extract fixed substrings"]
        tree["Build atom tree"]
        quality["Evaluate atom quality"]
        choose["Choose best atoms"]
    end
    
    subgraph "Result"
        atoms["Selected atoms"]
    end
    
    hex --> extract
    regex --> extract
    lit --> extract
    extract --> tree
    tree --> quality
    quality --> choose
    choose --> atoms
```

**Diagram: Atom Extraction Process**

Sources: [libyara/atoms.c:516-626]()

### Atom Quality Assessment

Not all atoms are equally valuable for efficient scanning. For example, an atom consisting of common bytes like `00 00 00 00` will appear frequently in most files, leading to many false positives and reduced performance.

YARA evaluates atom quality using either:

1. **Heuristic quality function** (`yr_atoms_heuristic_quality`): Assigns quality scores based on atom length, byte diversity, and commonness of bytes.
2. **Table-based quality function** (`yr_atoms_table_quality`): Uses a pre-computed quality table that assigns scores to specific byte sequences.

Higher quality atoms (less common sequences) receive higher scores, while atoms with common bytes or repeated patterns get lower scores.

Sources: [libyara/atoms.c:106-202](), [libyara/atoms.c:254-305]()

### Atom Selection

When multiple potential atoms are extracted from a pattern, YARA builds an atom tree and selects the best combination of atoms to use for scanning:

```mermaid
graph TD
    subgraph "Atom Tree Example for /Look(at|into)this/"
        root["OR"]
        look["Look"]
        and["AND"]
        this["this"]
        at["at"]
        into["into"]
        
        root --- look
        root --- and
        root --- this
        and --- at
        and --- into
    end
```

**Diagram: Example Atom Tree**

YARA aims to minimize the number of required atoms while maximizing their quality. In some cases, a single high-quality atom is sufficient; in others, multiple atoms must be used together.

Sources: [libyara/atoms.c:516-626]()

## Aho-Corasick Algorithm

Once atoms are extracted and selected, YARA builds an Aho-Corasick automaton to efficiently search for them during scanning.

### Automaton Structure

The Aho-Corasick automaton is a finite state machine represented by:

- `YR_AC_STATE`: Represents a state in the automaton
- `YR_AC_AUTOMATON`: The entire automaton structure
- `YR_AC_MATCH`: Represents a match at a particular state
- Transition table: Maps state+byte combinations to next states

```mermaid
classDiagram
    class YR_AC_AUTOMATON {
        +YR_ARENA* arena
        +uint32_t tables_size
        +YR_BITMASK* bitmask
        +YR_AC_STATE* root
    }
    
    class YR_AC_STATE {
        +YR_AC_STATE* failure
        +YR_AC_STATE* first_child
        +YR_AC_STATE* siblings
        +YR_ARENA_REF matches_ref
        +uint8_t depth
        +uint8_t input
    }
    
    class YR_AC_MATCH {
        +YR_STRING* string
        +forward_code
        +backward_code
        +YR_AC_MATCH* next
        +uint16_t backtrack
    }
    
    YR_AC_AUTOMATON "1" --> "1" YR_AC_STATE : root
    YR_AC_STATE "1" --> "*" YR_AC_STATE : children
    YR_AC_STATE "1" --> "*" YR_AC_MATCH : matches
    YR_AC_MATCH "1" --> "*" YR_AC_MATCH : next
```

**Diagram: Aho-Corasick Data Structures**

Sources: [libyara/include/yara/types.h:510-523](), [libyara/include/yara/types.h:331-351](), [libyara/include/yara/types.h:538-557]()

### Automaton Construction

The process of building the Aho-Corasick automaton involves:

1. Creating states for each atom
2. Building the trie structure
3. Creating failure links
4. Optimizing the automaton

```mermaid
flowchart TD
    subgraph "Input"
        atoms["Selected atoms"]
    end
    
    subgraph "Automaton Construction"
        create["Create automaton"]
        addstrings["Add strings (atoms) to automaton"]
        trie["Build basic trie structure"]
        failure["Create failure links"]
        optimize["Optimize failure links"]
        tables["Build transition tables"]
    end
    
    atoms --> create
    create --> addstrings
    addstrings --> trie
    trie --> failure
    failure --> optimize
    optimize --> tables
```

**Diagram: Aho-Corasick Automaton Construction**

The most critical part is the failure link creation. When a partial match fails, the failure link points to the longest suffix state that is also a valid prefix of another pattern. This allows the algorithm to efficiently transition to the next potential match without backtracking.

Sources: [libyara/ahocorasick.c:217-326](), [libyara/ahocorasick.c:363-398]()

## Scanning Process

During scanning, YARA uses the Aho-Corasick automaton to identify potential matches, then performs full pattern matching at those locations.

```mermaid
flowchart TD
    scan["Start scan"]
    acstate["Initialize AC state to root"]
    byte["Get next byte"]
    transition["Transition to next state"]
    hasmatch{"State has matches?"}
    verify["Verify full pattern match"]
    report{"Pattern matched?"}
    add["Add to matched rules"]
    more{"More bytes?"}
    done["Finish scan"]
    
    scan --> acstate
    acstate --> byte
    byte --> transition
    transition --> hasmatch
    hasmatch -- "Yes" --> verify
    hasmatch -- "No" --> more
    verify --> report
    report -- "Yes" --> add
    report -- "No" --> more
    add --> more
    more -- "Yes" --> byte
    more -- "No" --> done
```

**Diagram: Scanning Process**

The scanning process is implemented in `_yr_scanner_scan_mem_block`, which:

1. Initializes the automaton state to the root state
2. For each byte in the input:
   - Transitions to the next state based on the byte
   - If the state has matches, verifies each match
   - If a match is verified, marks the corresponding rule for evaluation

Sources: [libyara/scanner.c:45-174]()

## Match Verification

When the Aho-Corasick automaton finds a potential match (an atom), YARA performs verification to check if the full pattern matches:

1. For literal strings: Direct comparison
2. For hex patterns: Apply masks and check gap constraints
3. For regular expressions: Execute the regex engine at the match location

```mermaid
flowchart TD
    acmatch["AC automaton finds atom match"]
    type{"Pattern type?"}
    literal["Direct byte comparison"]
    hex["Apply masks and check gaps"]
    regex["Execute regex engine"]
    success{"Match successful?"}
    report["Report match"]
    continue["Continue scanning"]
    
    acmatch --> type
    type -- "Literal" --> literal
    type -- "Hex" --> hex
    type -- "Regex" --> regex
    literal --> success
    hex --> success
    regex --> success
    success -- "Yes" --> report
    success -- "No" --> continue
    report --> continue
```

**Diagram: Match Verification Process**

Sources: [libyara/scan.c:638-771]()

## Performance Considerations

The two-phase matching approach with atom filtering provides significant performance benefits:

1. **Efficient filtering**: Aho-Corasick can match multiple patterns simultaneously in linear time
2. **Reduced verification**: Expensive verification is only performed at potential match locations
3. **Quality-based selection**: Using high-quality atoms reduces false positives

YARA also implements several optimizations:

1. **Atom quality assessment**: Prioritizes atoms that provide the best filtering
2. **Failure link optimization**: Reduces unnecessary state transitions
3. **Transition table optimization**: Efficient memory layout and access patterns

Sources: [libyara/atoms.c:96-202](), [libyara/ahocorasick.c:363-398](), [libyara/ahocorasick.c:400-436]()

## Limitations and Edge Cases

1. **Maximum atom length**: Limited to `YR_MAX_ATOM_LENGTH` (typically 4 bytes)
2. **Pattern fragmentation**: Patterns with no good atoms may perform poorly
3. **Memory usage**: The Aho-Corasick automaton can consume significant memory for large rulesets

For patterns that yield low-quality atoms, YARA issues warnings to alert users about potential performance issues.

Sources: [libyara/include/yara/limits.h:64-68](), [libyara/atoms.c:390-399]()

## Conclusion

The combination of atom extraction and Aho-Corasick automaton is a crucial optimization that enables YARA to efficiently scan files and memory for complex patterns. By first identifying potential match locations using fixed substrings, YARA avoids the expensive process of evaluating full patterns at every position in the input data.

---

# Page: Hex Strings and Complex Patterns

# Hex Strings and Complex Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libyara/hex_grammar.c](libyara/hex_grammar.c)
- [libyara/hex_grammar.h](libyara/hex_grammar.h)
- [libyara/hex_grammar.y](libyara/hex_grammar.y)
- [libyara/include/yara/re.h](libyara/include/yara/re.h)
- [libyara/include/yara/types.h](libyara/include/yara/types.h)
- [libyara/re.c](libyara/re.c)
- [libyara/re_grammar.c](libyara/re_grammar.c)
- [libyara/re_grammar.h](libyara/re_grammar.h)
- [libyara/re_grammar.y](libyara/re_grammar.y)
- [libyara/scan.c](libyara/scan.c)
- [libyara/scanner.c](libyara/scanner.c)
- [tests/test-alignment.c](tests/test-alignment.c)

</details>



This page describes how YARA handles hex strings and complex pattern matching capabilities. Hex strings provide a way to search for binary patterns in data, with support for wildcards, jumps, and alternations. For information about regular expression patterns, see [Regular Expression Engine](#4.1).

## Overview of Hex Strings

YARA hex strings are enclosed in curly braces and allow you to specify binary patterns with various special constructs. They're particularly useful for identifying binary file signatures or malware patterns.

Basic hex string syntax:

```
rule Example {
    strings:
        $hex1 = { 45 78 61 6D 70 6C 65 }  // "Example" in hex
    condition:
        $hex1
}
```

Sources: [libyara/hex_grammar.y:106-112]()

## Hex String Components

Hex strings can contain several different types of elements:

| Element | Description | Example |
|---------|-------------|---------|
| Byte | Single hexadecimal byte | `45` |
| Wildcard | Any byte (masked byte) | `??` |
| Negated byte | Any byte except the specified one | `~45` |
| Negated wildcard | Any byte except those matching the mask | `~??` |
| Jump | Skip a specified number of bytes | `[5]` |
| Jump range | Skip a variable number of bytes | `[2-5]` |
| Unbounded jump | Skip any number of bytes | `[-]` or `[0-]` |
| Alternation | Alternative patterns | `( 45 | 46 | 47 )` |

Sources: [libyara/hex_grammar.y:159-170](), [libyara/hex_grammar.y:190-297](), [libyara/hex_grammar.y:321-374]()

### Internal Representation

Hex strings are parsed using a YACC-based grammar defined in `hex_grammar.y` and converted into a regular expression Abstract Syntax Tree (AST). This allows YARA to process hex strings using the same matching engine as regular expressions.

```mermaid
graph TD
    subgraph "Hex String Parsing"
        HexString["Hex String Input"]
        HexLexer["Hex Lexer"]
        HexParser["Hex Parser"]
        AST["Regular Expression AST"]
        
        HexString --> HexLexer
        HexLexer --> HexParser
        HexParser --> AST
    end

    subgraph "AST Node Types"
        Literal["RE_NODE_LITERAL<br>Single byte"]
        MaskedLiteral["RE_NODE_MASKED_LITERAL<br>Byte with mask"]
        NotLiteral["RE_NODE_NOT_LITERAL<br>Negated byte"]
        MaskedNotLiteral["RE_NODE_MASKED_NOT_LITERAL<br>Negated masked byte"]
        Concat["RE_NODE_CONCAT<br>Sequence of nodes"]
        Alt["RE_NODE_ALT<br>Alternation"]
        RangeAny["RE_NODE_RANGE_ANY<br>Jump or skip"]
    end

    AST --> Literal
    AST --> MaskedLiteral
    AST --> NotLiteral
    AST --> MaskedNotLiteral
    AST --> Concat
    AST --> Alt
    AST --> RangeAny
```

Sources: [libyara/hex_grammar.y:106-112](), [libyara/include/yara/re.h:41-63](), [libyara/re.c:123-160]()

## Byte Patterns and Wildcards

### Basic Bytes and Wildcards

The simplest elements in hex strings are bytes and wildcards:
- A byte is represented by two hexadecimal digits (e.g., `45`)
- A wildcard is represented by two question marks `??` and matches any byte

```
{ 45 ?? 61 }  // Matches 45 followed by any byte, followed by 61
```

Internally, bytes are converted to `RE_NODE_LITERAL` nodes, while wildcards are converted to `RE_NODE_MASKED_LITERAL` nodes with a mask value of `0x00`.

Sources: [libyara/hex_grammar.y:321-362](), [libyara/re.c:732-756]()

### Negated Bytes

Negated bytes match any byte except the specified one:

```
{ ~45 ?? 61 }  // Matches any byte except 45, followed by any byte, followed by 61
```

Negated bytes are represented internally as `RE_NODE_NOT_LITERAL` nodes.

Sources: [libyara/hex_grammar.y:321-374](), [libyara/re.c:740-747]()

### Masked Bytes

Masked bytes allow partial matching with a specific bit pattern:

```
{ 4? }  // Matches any byte where the high nibble is 4 (40-4F)
```

Masked bytes are represented as `RE_NODE_MASKED_LITERAL` nodes with an appropriate mask value.

Sources: [libyara/hex_grammar.y:340-362](), [libyara/re.c:749-756]()

## Jumps and Ranges

Jumps and ranges allow for more flexible pattern matching by specifying variable offsets between parts of a pattern.

### Fixed Jumps

Fixed jumps skip a specific number of bytes:

```
{ 45 [5] 61 }  // Matches 45, followed by any 5 bytes, followed by 61
```

Sources: [libyara/hex_grammar.y:190-226]()

### Jump Ranges

Jump ranges specify a variable number of bytes to skip:

```
{ 45 [2-5] 61 }  // Matches 45, followed by 2 to 5 bytes, followed by 61
```

Sources: [libyara/hex_grammar.y:227-258]()

### Unbounded Jumps

Unbounded jumps allow skipping any number of bytes:

```
{ 45 [-] 61 }    // Matches 45, followed by any number of bytes, followed by 61
{ 45 [0-] 61 }   // Same as above
```

Note that unbounded jumps are not allowed inside alternations.

Sources: [libyara/hex_grammar.y:259-296]()

### Internal Representation of Jumps

Jumps are converted to `RE_NODE_RANGE_ANY` nodes with appropriate start and end values.

```mermaid
graph TD
    subgraph "Jump Types in Hex Strings"
        FixedJump["Fixed Jump <br> [n]"]
        RangeJump["Range Jump <br> [min-max]"]
        UnboundedJump["Unbounded Jump <br> [-] or [min-]"]
    end

    subgraph "Internal Representation"
        FixedNode["RE_NODE_RANGE_ANY <br> start=n, end=n"]
        RangeNode["RE_NODE_RANGE_ANY <br> start=min, end=max"]
        UnboundedNode["RE_NODE_RANGE_ANY <br> start=min, end=INT_MAX"]
    end

    FixedJump --> FixedNode
    RangeJump --> RangeNode
    UnboundedJump --> UnboundedNode
```

Sources: [libyara/hex_grammar.y:190-296](), [libyara/re.c:991-1004]()

## Alternation in Hex Strings

Alternation allows defining multiple alternative patterns within a hex string.

```
{ 45 (61 | 62 | 63) 64 }  // Matches 45, followed by either 61, 62, or 63, followed by 64
```

Internally, alternations are represented as `RE_NODE_ALT` nodes with multiple child nodes.

Sources: [libyara/hex_grammar.y:178-187](), [libyara/hex_grammar.y:300-318](), [libyara/re.c:854-989]()

## String Chaining

For large gaps in patterns, YARA uses a technique called string chaining. When a jump is larger than a threshold value (default is 200 bytes), the pattern is split into multiple strings that are chained together:

```
{ 01 02 03 [0-1000] 04 05 06 }
```

This gets split into two strings: `{ 01 02 03 }` and `{ 04 05 06 }`, which are then searched for independently. If both are found, YARA verifies if they satisfy the gap constraint.

```mermaid
flowchart TB
    subgraph "String Chaining Process"
        HexString["Hex String with Large Gap<br>{ 01 02 03 [0-1000] 04 05 06 }"]
        
        subgraph "Split Strings"
            String1["String 1<br>{ 01 02 03 }"]
            String2["String 2<br>{ 04 05 06 }"]
        end
        
        subgraph "Matching Process"
            Find1["Find matches for String 1"]
            Find2["Find matches for String 2"]
            Verify["Verify distance constraints"]
            Result["Final matches"]
        end
        
        HexString --> String1
        HexString --> String2
        String1 --> Find1
        String2 --> Find2
        Find1 --> Verify
        Find2 --> Verify
        Verify --> Result
    end
```

Sources: [libyara/re.c:401-459](), [libyara/scan.c:400-636]()

## Pattern Matching Process

When YARA scans for hex strings, it goes through several stages:

1. The hex string is parsed and converted to a regular expression AST
2. The AST is compiled into bytecode for efficient matching
3. Atoms (fixed strings) are extracted from the pattern for fast filtering
4. The Aho-Corasick algorithm is used to find potential matches for atoms
5. When an atom is found, the full pattern is verified around that position

```mermaid
sequenceDiagram
    participant Source as "Hex String"
    participant Lexer as "Hex Lexer"
    participant Parser as "Hex Parser"
    participant AST as "RE AST"
    participant Compiler as "Code Generator"
    participant Scanner as "Scanner"
    
    Source->>Lexer: Tokenize
    Lexer->>Parser: Tokens
    Parser->>AST: Build AST
    AST->>Compiler: Generate bytecode
    Compiler->>Scanner: Compiled pattern
    Scanner->>Scanner: Extract atoms
    Scanner->>Scanner: Find atom matches
    Scanner->>Scanner: Verify full pattern
```

Sources: [libyara/re.c:203-233](), [libyara/re.c:1202-1220](), [libyara/scanner.c:44-173]()

## Opcodes and Execution

The compiled hex string patterns are executed by YARA's pattern matching engine. The engine uses a set of opcodes to represent different matching operations:

| Opcode | Description |
|--------|-------------|
| `RE_OPCODE_LITERAL` | Match a specific byte |
| `RE_OPCODE_MASKED_LITERAL` | Match a byte with a mask |
| `RE_OPCODE_NOT_LITERAL` | Match any byte except the specified one |
| `RE_OPCODE_MASKED_NOT_LITERAL` | Match any byte that doesn't match a masked pattern |
| `RE_OPCODE_ANY` | Match any byte |
| `RE_OPCODE_REPEAT_ANY_GREEDY` | Match a variable number of bytes greedily |
| `RE_OPCODE_REPEAT_ANY_UNGREEDY` | Match a variable number of bytes non-greedily |
| `RE_OPCODE_SPLIT_A` | Fork execution path (alternation) |
| `RE_OPCODE_SPLIT_B` | Fork execution path (alternation) |
| `RE_OPCODE_JUMP` | Jump to another instruction |

Sources: [libyara/include/yara/re.h:65-92](), [libyara/re.c:695-1201]()

## Performance Considerations

Hex strings with large jumps or many alternations can impact performance. Some guidelines to follow:

1. Avoid using unbounded jumps (`[-]`) when a reasonable bound can be specified
2. Large jump ranges (e.g., `[0-1000]`) can cause performance issues
3. Complex alternations can slow down matching
4. When possible, use fixed strings at the beginning or end of patterns
5. Very large patterns might be split into multiple strings by YARA

Sources: [libyara/re.c:363-399](), [libyara/re.c:460-520]()

## Limitations

1. Unbounded jumps are not allowed inside alternations
2. Jumps over 200 bytes aren't allowed inside alternations (this is the chaining threshold)
3. Negative jump lengths are not allowed
4. The maximum range value is limited by `INT16_MAX`

Sources: [libyara/hex_grammar.y:198-205](), [libyara/hex_grammar.y:229-250](), [libyara/hex_grammar.y:262-287](), [libyara/re.c:59-61]()

---

# Page: Module System

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Makefile](docs/Makefile)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [docs/modules.rst](docs/modules.rst)
- [docs/modules/pe.rst](docs/modules/pe.rst)
- [docs/writingmodules.rst](docs/writingmodules.rst)
- [docs/writingrules.rst](docs/writingrules.rst)
- [libyara/include/yara/modules.h](libyara/include/yara/modules.h)
- [libyara/include/yara/object.h](libyara/include/yara/object.h)
- [libyara/include/yara/pe.h](libyara/include/yara/pe.h)
- [libyara/include/yara/pe_utils.h](libyara/include/yara/pe_utils.h)
- [libyara/modules.c](libyara/modules.c)
- [libyara/modules/pe/pe.c](libyara/modules/pe/pe.c)
- [libyara/modules/pe/pe_utils.c](libyara/modules/pe/pe_utils.c)
- [libyara/object.c](libyara/object.c)
- [tests/data/6c2abf4b80a87e63eee2996e5cea8f004d49ec0c1806080fa72e960529cba14c](tests/data/6c2abf4b80a87e63eee2996e5cea8f004d49ec0c1806080fa72e960529cba14c)
- [tests/data/e3d45a2865818756068757d7e319258fef40dad54532ee4355b86bc129f27345](tests/data/e3d45a2865818756068757d7e319258fef40dad54532ee4355b86bc129f27345)
- [tests/test-pe.c](tests/test-pe.c)

</details>



The Module System in YARA provides a powerful extension mechanism that allows developers to add specialized functionality for analyzing specific file formats or performing complex operations. Modules are written in C and compiled into YARA, providing functions and data structures that can be accessed from within YARA rules using the `import` directive.

## Purpose and Scope

The Module System serves as the foundation for extending YARA's capabilities beyond basic pattern matching. It enables developers to write modules that can analyze various file formats (like PE, ELF, Mach-O), perform calculations (such as hashes), and provide additional utilities to enhance YARA's detection capabilities.

For information about specific modules, see [PE Module](#5.2), [ELF Module](#5.3), and [Other File Format Modules](#5.3), or refer to the module-specific documentation.

## Module Architecture

```mermaid
graph TD
    subgraph "Module System Core"
        ModSystem["Module System<br>(modules.c)"] --- ModDef["Module Definition<br>(YR_MODULE)"]
        ModDef --- ModDecl["module_declarations()"]
        ModDef --- ModLife["Module Lifecycle"]
        ModSystem --- ModObj["Module Objects<br>(object.c)"]
    end
    
    subgraph "Module Lifecycle"
        Init["module_initialize()"] --> Load["module_load()"]
        Load --> Unload["module_unload()"]
        Unload --> Final["module_finalize()"]
    end
    
    subgraph "Data Types"
        ModObj --- Integer["Integer"]
        ModObj --- String["String"]
        ModObj --- Float["Float"]
        ModObj --- Structure["Structure"]
        ModObj --- Array["Array"]
        ModObj --- Dictionary["Dictionary"]
        ModObj --- Function["Function"]
    end
    
    subgraph "Modules"
        ModSystem --- PE["PE Module<br>(pe.c)"]
        ModSystem --- ELF["ELF Module<br>(elf.c)"]
        ModSystem --- Hash["Hash Module<br>(hash.c)"]
        ModSystem --- Magic["Magic Module<br>(magic.c)"]
        ModSystem --- Other["Other Modules..."]
    end
    
    YaraRule["YARA Rule"] -->|"import \"module\""| ModSystem
```

Sources: [libyara/modules.c](), [libyara/include/yara/modules.h](), [libyara/object.c]()

## Module Registration and Lifecycle

Modules are registered with YARA through the `modules/module_list` file and are managed through a well-defined lifecycle:

```mermaid
sequenceDiagram
    participant YaraCore as "YARA Core"
    participant ModSys as "Module System"
    participant Module as "Specific Module"
    
    Note over YaraCore, Module: Initialization Phase
    YaraCore->>ModSys: yr_modules_initialize()
    ModSys->>Module: module_initialize()
    Module-->>ModSys: Return ERROR_SUCCESS
    
    Note over YaraCore, Module: Rule Import Phase
    YaraCore->>ModSys: yr_modules_do_declarations("module", obj)
    ModSys->>Module: module_declarations(obj)
    Module-->>ModSys: Populate object structure
    
    Note over YaraCore, Module: Scanning Phase
    YaraCore->>ModSys: yr_modules_load("module", context)
    ModSys->>Module: module_load(context, obj, data, size)
    Module-->>ModSys: Analyze file and populate objects
    
    Note over YaraCore, Module: Cleanup Phase
    YaraCore->>ModSys: yr_modules_unload_all(context)
    ModSys->>Module: module_unload(obj)
    Module-->>ModSys: Release resources
    
    Note over YaraCore, Module: Termination Phase
    YaraCore->>ModSys: yr_modules_finalize()
    ModSys->>Module: module_finalize()
    Module-->>ModSys: Release global resources
```

Sources: [libyara/modules.c:63-194](), [docs/writingmodules.rst:46-172]()

### Module Initialization

Each module must implement an `initialize` function that sets up any global resources needed by the module:

```c
int module_initialize(YR_MODULE* module)
{
  // Initialize global resources
  return ERROR_SUCCESS;
}
```

This function is called once when YARA starts up.

### Module Declarations

The declaration section defines the data structures and functions that the module exposes to YARA rules:

```c
begin_declarations;
  declare_integer("example_integer");
  declare_string("example_string");
  
  begin_struct("example_structure");
    declare_integer("field1");
    declare_string("field2");
  end_struct("example_structure");
  
  declare_function("example_function", "i", "i", example_function_impl);
end_declarations;
```

### Module Loading and Unloading

The `load` function is called for each file scanned with a rule that imports the module:

```c
int module_load(
    YR_SCAN_CONTEXT* context,
    YR_OBJECT* module_object,
    void* module_data,
    size_t module_data_size)
{
  // Analyze the file and populate module_object
  yr_set_integer(42, module_object, "example_integer");
  yr_set_string("example value", module_object, "example_string");
  return ERROR_SUCCESS;
}
```

The corresponding `unload` function releases resources:

```c
int module_unload(YR_OBJECT* module_object)
{
  // Release resources allocated during load
  return ERROR_SUCCESS;
}
```

Sources: [docs/writingmodules.rst:110-171](), [libyara/modules.c:105-194]()

## Object System

The Module System relies heavily on YARA's object system to represent and manipulate data. Objects have types, identifiers, and can be organized in hierarchies.

```mermaid
graph TD
    subgraph "Object Hierarchy"
        YRObject["YR_OBJECT"] --> YRStructure["YR_OBJECT_STRUCTURE"]
        YRObject --> YRArray["YR_OBJECT_ARRAY"]
        YRObject --> YRDictionary["YR_OBJECT_DICTIONARY"]
        YRObject --> YRFunction["YR_OBJECT_FUNCTION"]
        YRObject --> YRSimple["Simple Types<br>(INTEGER, FLOAT, STRING)"]
        
        YRStructure -->|"has_members"| StructMembers["Structure Members"]
        YRArray -->|"has_prototype"| ArrayPrototype["Array Prototype Item"]
        YRArray -->|"has_items"| ArrayItems["Array Items"]
        YRDictionary -->|"has_prototype"| DictPrototype["Dictionary Prototype Item"]
        YRDictionary -->|"has_items"| DictItems["Dictionary Items"]
        YRFunction -->|"has_return"| ReturnObj["Return Object"]
        YRFunction -->|"has_prototypes"| FuncPrototypes["Function Prototypes"]
    end
```

Sources: [libyara/object.c:46-628](), [libyara/include/yara/object.h:51-152]()

### Object Types and Creation

YARA supports several object types:

- **OBJECT_TYPE_INTEGER**: For integer values
- **OBJECT_TYPE_FLOAT**: For floating-point values
- **OBJECT_TYPE_STRING**: For string values
- **OBJECT_TYPE_STRUCTURE**: For structured data with named fields
- **OBJECT_TYPE_ARRAY**: For indexed collections of objects
- **OBJECT_TYPE_DICTIONARY**: For key-value collections
- **OBJECT_TYPE_FUNCTION**: For callable functions

Objects are created using the `yr_object_create` function:

```c
YR_OBJECT* structure;
yr_object_create(
    OBJECT_TYPE_STRUCTURE, 
    "example", 
    parent_object, 
    &structure);
```

### Setting and Getting Values

Modules set values in objects using functions like:

```c
// Set integer value
yr_set_integer(42, module_object, "example_integer");

// Set string value
yr_set_string("example", module_object, "example_string");

// Set nested values
yr_set_integer(123, module_object, "example_structure.field1");
```

Within rules, these values can be accessed directly:

```yara
import "example"

rule ExampleRule
{
    condition:
        example.example_integer == 42 and
        example.example_string == "example" and
        example.example_structure.field1 == 123
}
```

Sources: [libyara/object.c:395-751](), [docs/writingmodules.rst:249-414]()

## Creating a New Module

To create a new module for YARA, follow these steps:

1. Create a source file in the `libyara/modules` directory (e.g., `mymodule.c`)
2. Implement the required functions and declarations
3. Add your module to the `module_list` file in the `libyara/modules` directory
4. Update the `Makefile.am` to include your module
5. Build YARA with your new module

Here's a minimal example of a module that provides a greeting:

```c
#include <yara/modules.h>

#define MODULE_NAME greeting

begin_declarations;
  declare_string("message");
end_declarations;

int module_initialize(YR_MODULE* module)
{
  return ERROR_SUCCESS;
}

int module_finalize(YR_MODULE* module)
{
  return ERROR_SUCCESS;
}

int module_load(
    YR_SCAN_CONTEXT* context,
    YR_OBJECT* module_object,
    void* module_data,
    size_t module_data_size)
{
  yr_set_string("Hello from YARA module!", module_object, "message");
  return ERROR_SUCCESS;
}

int module_unload(YR_OBJECT* module_object)
{
  return ERROR_SUCCESS;
}

#undef MODULE_NAME
```

After adding to `module_list` and `Makefile.am`, you can use your module in YARA rules:

```yara
import "greeting"

rule GreetingRule
{
    condition:
        greeting.message contains "Hello"
}
```

Sources: [docs/writingmodules.rst:173-246](), [docs/writingmodules.rst:414-556]()

## Integration with YARA

The following diagram illustrates how modules are integrated into YARA's scanning process:

```mermaid
flowchart TD
    subgraph "YARA Scanning Process"
        Rule["YARA Rule with<br>import \"module\""] --> Scanner["YARA Scanner"]
        Scanner --> ScanFile["Scan File"]
        ScanFile --> LoadMod["Load Required Modules"]
        LoadMod --> Process["Process Rules"]
        Process --> Report["Report Matches"]
    end
    
    subgraph "Module Loading Process"
        LoadMod --> CheckImport["Check if module<br>is imported"]
        CheckImport --> CheckLoaded["Check if module<br>is already loaded"]
        CheckLoaded -->|"Not loaded"| CreateObj["Create module object"]
        CreateObj --> DoDecl["Call module_declarations"]
        DoDecl --> CallLoad["Call module_load"]
        CallLoad --> StoreObj["Store module object"]
    end
    
    subgraph "Rule Evaluation"
        Process --> EvalCond["Evaluate Rule Conditions"]
        EvalCond --> AccessMod["Access Module Objects"]
        AccessMod --> CallFunc["Call Module Functions"]
    end
```

Sources: [libyara/modules.c:90-194](), [docs/writingmodules.rst:32-110]()

## Built-in Modules

YARA includes several built-in modules for various purposes:

| Module | Purpose | Key Features |
|--------|---------|--------------|
| PE | Analyze Portable Executable files | Sections, imports, exports, resources |
| ELF | Analyze ELF files | Sections, segments, dynamic entries |
| Dotnet | Analyze .NET assemblies | Metadata, streams, tables |
| Hash | Calculate file hashes | MD5, SHA1, SHA256, etc. |
| Magic | Identify file types | Similar to Unix `file` command |
| Math | Mathematical operations | Routines for mathematics |
| String | String operations | Manipulation functions |
| Time | Time-related operations | Current time, formatting |
| Cuckoo | Integration with Cuckoo Sandbox | Behavioral analysis |

Each module provides specialized functionality that can be accessed from YARA rules to perform more complex detection logic.

Sources: [docs/modules.rst:1-28](), [docs/modules/pe.rst:1-1106]()

## Internal Implementation

The Module System is implemented in several key files:

- `libyara/modules.c`: Core implementation of the module system
- `libyara/include/yara/modules.h`: Public API and macros for module development
- `libyara/object.c`: Implementation of the object system
- `libyara/include/yara/object.h`: Object system API

The module system uses a macro-based approach to simplify module development. The core of this system is in `modules.h`, which defines macros like `begin_declarations`, `end_declarations`, `declare_integer`, etc., that expand to C code that creates and manipulates objects.

When YARA initializes, it populates a table of modules (`yr_modules_table`) and calls each module's `initialize` function. When a rule imports a module, YARA calls the module's `declarations` function to set up the object structure, and then calls the `load` function to populate the objects with data from the scanned file.

Sources: [libyara/modules.c:30-199](), [libyara/include/yara/modules.h:29-102]()

## Conclusion

The Module System is a fundamental component of YARA that enables it to go beyond simple pattern matching. By providing a flexible and extensible architecture for analyzing files and performing specialized operations, modules significantly enhance YARA's detection capabilities.

Whether you're using built-in modules like PE and ELF, or developing your own custom modules, understanding the Module System is essential for leveraging YARA's full potential.

---

# Page: Module Architecture

# Module Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Makefile](docs/Makefile)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [docs/modules.rst](docs/modules.rst)
- [docs/writingmodules.rst](docs/writingmodules.rst)
- [docs/writingrules.rst](docs/writingrules.rst)
- [libyara/include/yara/modules.h](libyara/include/yara/modules.h)
- [libyara/include/yara/object.h](libyara/include/yara/object.h)
- [libyara/modules.c](libyara/modules.c)
- [libyara/object.c](libyara/object.c)

</details>



This page documents the architecture of YARA's module system, which provides the extensibility framework that allows YARA to analyze file formats and access additional functionality beyond basic pattern matching. For information about specific built-in modules, see [Module System](#5).

## Introduction to the Module System

YARA modules extend the pattern matching capabilities of the core engine by providing structured data and functions that can be used in YARA rules. Modules allow users to express more complex detection logic based on file format properties (like PE or ELF headers), cryptographic hashes, or other specialized analysis.

When a user imports a module in a YARA rule using the `import` statement, they gain access to a collection of predefined variables, structures, and functions that can be used in rule conditions to make determinations about the scanned file.

```mermaid
graph TD
    subgraph "YARA Rule"
        Import["import statement"] --> ModuleUsage["module.property or module.function()"]
    end

    subgraph "Module System"
        Module["YR_MODULE"] --> Declarations["Declare data structures/functions"]
        Module --> Load["Load data from file"]
        Module --> Unload["Cleanup resources"]
    end

    Import --> Module
    ModuleUsage --> Declarations
```

Sources: [libyara/include/yara/modules.h:296-304](), [docs/writingmodules.rst:7-15]()

## Module Structure and Registration

Each module in YARA is represented by a `YR_MODULE` structure which contains function pointers for the key operations of the module lifecycle. Modules are registered in a global table, making them available to the YARA engine.

```mermaid
classDiagram
    class YR_MODULE {
        char* name
        YR_EXT_DECLARATIONS_FUNC declarations
        YR_EXT_LOAD_FUNC load
        YR_EXT_UNLOAD_FUNC unload
        YR_EXT_INITIALIZE_FUNC initialize
        YR_EXT_FINALIZE_FUNC finalize
    }
```

The core module functions are:

- **initialize**: Called once when YARA is initialized
- **finalize**: Called once when YARA is finalized
- **declarations**: Defines the module's data structures and functions
- **load**: Called for each scanned file to populate the module's data
- **unload**: Called to free resources after scanning a file

Modules are registered in the `yr_modules_table` array, which is populated using a macro-based approach that reads from the module_list file.

Sources: [libyara/include/yara/modules.h:295-304](), [libyara/modules.c:57-59](), [libyara/modules.c:30-45]()

## Module Lifecycle

The module system follows a clear lifecycle that organizes how modules are initialized, loaded, used, and finalized.

```mermaid
sequenceDiagram
    participant YARA as YARA Engine
    participant Module as Module System
    participant Specific as Individual Module
    
    Note over YARA: YARA Initialization
    YARA->>Module: yr_modules_initialize()
    Module->>Specific: module_initialize()
    
    Note over YARA: Rule Scanning
    YARA->>Module: yr_modules_do_declarations()
    Module->>Specific: module_declarations()
    
    Note over YARA: Processing a File
    YARA->>Module: yr_modules_load()
    Module->>Specific: module_load()
    
    Note over YARA: After File Processing
    YARA->>Module: yr_modules_unload_all()
    Module->>Specific: module_unload()
    
    Note over YARA: YARA Finalization
    YARA->>Module: yr_modules_finalize()
    Module->>Specific: module_finalize()
```

1. **Initialization Phase**: When YARA starts, `yr_modules_initialize()` is called, which in turn calls the `initialize` function of each registered module.

2. **Declaration Phase**: When a module is imported in a rule, its `declarations` function is called to define the module's data structures and functions.

3. **Load/Unload Phase**: For each scanned file, the `load` function of imported modules is called to analyze the file and populate the module's data structures. After scanning, the `unload` function is called to free resources.

4. **Finalization Phase**: When YARA shuts down, `yr_modules_finalize()` is called, which in turn calls the `finalize` function of each registered module.

Sources: [libyara/modules.c:63-88](), [libyara/modules.c:90-176](), [libyara/modules.c:177-194](), [docs/writingmodules.rst:486-511]()

## Module Object Model

YARA modules use an object-based architecture to represent data. The object model consists of various types like integers, strings, structures, arrays, and dictionaries, all represented by the `YR_OBJECT` structure.

```mermaid
graph TD
    subgraph "Object Types"
        YR_OBJECT["YR_OBJECT Base Type"]
        YR_OBJECT --> INTEGER["INTEGER"]
        YR_OBJECT --> STRING["STRING"]
        YR_OBJECT --> FLOAT["FLOAT"]
        YR_OBJECT --> STRUCTURE["STRUCTURE"]
        YR_OBJECT --> ARRAY["ARRAY"]
        YR_OBJECT --> DICTIONARY["DICTIONARY"]
        YR_OBJECT --> FUNCTION["FUNCTION"]
    end

    subgraph "Object Hierarchy Example"
        ModuleObject["Module Object (STRUCTURE)"]
        Member1["Integer Member"]
        Member2["String Member"]
        NestedStruct["Nested Structure"]
        NestedMember["Nested Member"]
        
        ModuleObject --> Member1
        ModuleObject --> Member2
        ModuleObject --> NestedStruct
        NestedStruct --> NestedMember
    end
```

When a module is loaded, it creates a hierarchical tree of objects:

1. The root is a structure object with the module's name
2. Members of this structure can be: 
   - Primitive types (integers, strings, floats)
   - Complex types (structures, arrays, dictionaries)
   - Functions

This hierarchy directly reflects how users access module properties in rules. For example, if a module named "example" has a structure named "header" with an integer field "size", users can access it as `example.header.size`.

Sources: [libyara/object.c:46-176](), [libyara/include/yara/object.h:58-64](), [docs/writingmodules.rst:535-570]()

## Module Declarations

The declaration section is where a module defines its data structures and functions, which will be available to YARA rules. Declarations use a domain-specific language implemented as C macros.

```mermaid
graph TD
    subgraph "Declaration Types"
        Integer["declare_integer()"]
        String["declare_string()"]
        Float["declare_float()"]
        Structure["begin_struct()/end_struct()"]
        Array["declare_X_array()"]
        Dictionary["declare_X_dictionary()"]
        Function["declare_function()"]
    end

    subgraph "Declaration Example"
        Begin["begin_declarations"]
        DeclInt["declare_integer('version')"]
        BeginStruct["begin_struct('header')"]
        DeclSize["declare_integer('size')"]
        DeclName["declare_string('name')"]
        EndStruct["end_struct('header')"]
        DeclFunc["declare_function('calculate', 'ii', 'i', func)"]
        End["end_declarations"]
        
        Begin --> DeclInt
        Begin --> BeginStruct
        BeginStruct --> DeclSize
        BeginStruct --> DeclName
        BeginStruct --> EndStruct
        Begin --> DeclFunc
        Begin --> End
    end
```

The declaration section is executed when a module is imported in a YARA rule and sets up the object hierarchy that will be available to rule conditions.

Sources: [libyara/include/yara/modules.h:57-195](), [docs/writingmodules.rst:251-327]()

## Module Data Access

One of the key functions of modules is to provide access to data from the scanned file. The `module_load` function is responsible for parsing the file and populating the module's data structures.

```mermaid
graph TD
    subgraph "Data Access Flow"
        Context["YR_SCAN_CONTEXT"]
        Blocks["Memory Blocks"]
        BlockData["Block Data"]
        ModuleObject["Module Object Tree"]
        
        Context --> Blocks
        Blocks --> BlockData
        BlockData --> Parsing["Parse File Format"]
        Parsing --> ModuleObject
    end

    subgraph "Memory Block Access"
        Iterator["foreach_memory_block()"]
        Fetch["yr_fetch_block_data()"]
        Process["Process Block Data"]
        
        Iterator --> Fetch
        Fetch --> Process
    end
```

Modules access file data through memory blocks provided by the YARA engine. For each block:

1. The module can examine the data to identify file format structures
2. Extract relevant information from those structures
3. Populate the module's object tree with the extracted data

After the module's object tree is populated, YARA rules can query this data using the module's interface.

Sources: [docs/writingmodules.rst:586-696](), [libyara/modules.c:105-175]()

## Module Functions

Modules can also provide functions that can be called from YARA rules. These functions allow for more complex operations than simple data access.

```mermaid
graph TD
    subgraph "Function Declaration"
        DeclareFunc["declare_function()"]
        FuncName["Function Name"]
        ArgTypes["Argument Types (s,i,f,r)"]
        RetType["Return Type (s,i,f)"]
        CFunc["C Implementation"]
        
        DeclareFunc --> FuncName
        DeclareFunc --> ArgTypes
        DeclareFunc --> RetType
        DeclareFunc --> CFunc
    end

    subgraph "Function Implementation"
        DefineFunc["define_function()"]
        GetArgs["Get Arguments"]
        Compute["Perform Computation"]
        Return["Return Value"]
        
        DefineFunc --> GetArgs
        GetArgs --> Compute
        Compute --> Return
    end
```

Module functions are implemented in C but can be called from YARA rules. They can:

1. Accept arguments (strings, integers, floats, regexps)
2. Perform computations or analysis
3. Return a value (string, integer, float)

Functions can be overloaded based on argument types, allowing for multiple implementations with the same name but different parameter signatures.

Sources: [docs/writingmodules.rst:407-485](), [libyara/include/yara/modules.h:190-279](), [libyara/object.c:183-251]()

## Module Data Model

The module system uses a consistent approach to represent and manage data:

```mermaid
graph TD
    subgraph "Data Types"
        Integer["Integer (64-bit)"]
        Float["Float (double)"]
        String["String (SIZED_STRING)"]
        Structure["Structure (key-value)"]
        Array["Array (indexed)"]
        Dictionary["Dictionary (key-based)"]
    end

    subgraph "Value Setting"
        SetInteger["yr_set_integer()"]
        SetFloat["yr_set_float()"]
        SetString["yr_set_string()"]
    end

    subgraph "Value Retrieval"
        GetInteger["yr_get_integer()"]
        GetFloat["yr_get_float()"]
        GetString["yr_get_string()"]
    end
```

Data values can be:
- Set by modules during the load phase
- Accessed by YARA rules during the scanning phase
- Undefined (special YR_UNDEFINED value or NaN for floats)

This data model ensures that modules can represent complex data structures while maintaining a consistent interface for YARA rules.

Sources: [libyara/object.c:840-1059](), [libyara/include/yara/modules.h:224-246]()

## Module Integration with YARA Rules

The connection between modules and YARA rules happens through the import statement and the object model.

```mermaid
graph TD
    subgraph "YARA Rule Flow"
        Import["import 'module'"]
        Access["module.property"]
        Function["module.function()"]
        Condition["Property/Function in Condition"]
    end

    subgraph "Module System Flow"
        DoDeclarations["yr_modules_do_declarations()"]
        ModuleLoad["yr_modules_load()"]
        ObjectCreation["Create Object Tree"]
        Populate["Populate Data"]
    end

    Import --> DoDeclarations
    DoDeclarations --> ObjectCreation
    Access --> ObjectCreation
    Import --> ModuleLoad
    ModuleLoad --> Populate
    Function --> Populate
    Populate --> Condition
```

When a module is imported:

1. YARA executes the module's declarations to create the object tree
2. When a file is scanned, the module's load function is called to populate the object tree
3. YARA rules can access the module's properties and functions in their conditions
4. After scanning, the module's unload function is called to clean up resources

This integration allows YARA rules to leverage specialized analysis capabilities while maintaining the simplicity of the rule language.

Sources: [libyara/modules.c:90-175](), [docs/writingmodules.rst:524-585]()

## Built-in Modules

YARA comes with several built-in modules that provide various capabilities:

| Module | Purpose | Key Features |
|--------|---------|--------------|
| PE | Analyze PE files | Headers, sections, imports, exports |
| ELF | Analyze ELF files | Headers, sections, dynamic entries |
| DotNet | .NET metadata | Assembly info, streams, metadata |
| Cuckoo | Integration with Cuckoo sandbox | Behavioral analysis |
| Hash | Cryptographic hashes | MD5, SHA1, SHA256 |
| Magic | File type identification | MIME types, file descriptions |
| Math | Mathematical operations | Random numbers, operations |
| String | String manipulation | Regular expressions, string operations |
| Time | Time-related functions | Current time, time manipulation |

Each built-in module follows the same architecture described in this document, providing a consistent interface for rule writers.

Sources: [docs/modules.rst:1-25]()

## Module Development Process

To create a new module for YARA, developers need to:

1. Create a source file in the `libyara/modules` directory
2. Implement the required functions (initialize, finalize, declarations, load, unload)
3. Add the module to the `module_list` file
4. Add the module source to the build system

This process allows for extending YARA's capabilities while maintaining a consistent architecture and interface.

Sources: [docs/writingmodules.rst:172-240]()

---

# Page: PE Module

# PE Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/pe.rst](docs/modules/pe.rst)
- [libyara/include/yara/pe.h](libyara/include/yara/pe.h)
- [libyara/include/yara/pe_utils.h](libyara/include/yara/pe_utils.h)
- [libyara/modules/pe/pe.c](libyara/modules/pe/pe.c)
- [libyara/modules/pe/pe_utils.c](libyara/modules/pe/pe_utils.c)
- [tests/data/6c2abf4b80a87e63eee2996e5cea8f004d49ec0c1806080fa72e960529cba14c](tests/data/6c2abf4b80a87e63eee2996e5cea8f004d49ec0c1806080fa72e960529cba14c)
- [tests/data/e3d45a2865818756068757d7e319258fef40dad54532ee4355b86bc129f27345](tests/data/e3d45a2865818756068757d7e319258fef40dad54532ee4355b86bc129f27345)
- [tests/test-pe.c](tests/test-pe.c)

</details>



The PE module enables YARA users to create detailed rules targeting Portable Executable (PE) files by exposing their structural elements and characteristics. This module provides access to most fields within PE headers and offers specialized functions for writing expressive detection rules for Windows executables, DLLs, and other PE format files.

## Overview

The PE module allows rules to inspect PE file components including headers, sections, imports, exports, resources, and digital signatures. By importing this module, YARA rules can check for specific PE characteristics that are common indicators of malicious behavior or identify specific software.

```mermaid
graph TD
    subgraph "YARA Rule Processing Pipeline"
        Rule["YARA Rule with PE module"]
        Compiler["Rule Compiler"]
        Scanner["Scanner"]
        Result["Match Results"]
    end
    
    subgraph "PE Module Components"
        PEModule["PE Module"]
        PEParsers["PE Parsers"]
        PEStructures["PE Data Structures"]
    end
    
    PEParsers --> Headers["Header Parser"]
    PEParsers --> Sections["Section Parser"]
    PEParsers --> Resources["Resource Parser"]
    PEParsers --> Imports["Import Parser"]
    PEParsers --> Exports["Export Parser"]
    PEParsers --> Debug["Debug Info Parser"]
    PEParsers --> RichSig["Rich Signature Parser"]
    PEParsers --> DigitalSig["Digital Signature Parser"]
    
    Rule --> Compiler
    Compiler --> Scanner
    Scanner --> PEModule
    PEModule --> PEParsers
    PEModule --> PEStructures
    PEModule --> Result
```

Sources: [libyara/modules/pe/pe.c](), [docs/modules/pe.rst]()

## Integration with YARA

The PE module is one of several file format-specific modules in YARA. When a rule includes `import "pe"`, the module's capabilities become available within rule conditions.

```mermaid
graph TD
    subgraph "YARA Module System"
        ModuleSystem["Module System (modules.c)"]
        ModuleInterface["Module Interface"]
    end
    
    subgraph "File Format Modules"
        PEModule["PE Module (pe.c)"]
        ELFModule["ELF Module (elf.c)"]
        DotNetModule["DotNet Module (dotnet.c)"]
        MachoModule["Macho Module (macho.c)"]
    end
    
    subgraph "Utility Modules"
        Hash["Hash Module (hash.c)"]
        Magic["Magic Module (magic.c)"]
        Other["Other Utility Modules"]
    end
    
    ModuleSystem --- ModuleInterface
    ModuleInterface --- PEModule
    ModuleInterface --- ELFModule
    ModuleInterface --- DotNetModule
    ModuleInterface --- MachoModule
    ModuleInterface --- Hash
    ModuleInterface --- Magic
    ModuleInterface --- Other
    
    PEModule --- PEUtils["PE Utilities (pe_utils.c)"]
    PEModule --- PEHeaders["PE Headers (pe.h)"]
```

Sources: [libyara/include/yara/pe.h](), [libyara/include/yara/pe_utils.h]()

## Key Data Structures

The PE module uses several data structures to represent PE file components:

### PE Structure

The main `PE` structure holds the file data, parsed headers, and various analyzed components:

```
typedef struct _PE {
  const uint8_t* data;        // Pointer to the file data
  size_t data_size;           // Size of the file data
  
  union {                     // PE header (32/64 bit)
    PIMAGE_NT_HEADERS32 header;
    PIMAGE_NT_HEADERS64 header64;
  };
  
  YR_HASH_TABLE* hash_table;  // Hash table for lookups
  YR_OBJECT* object;          // YARA object for this PE
  IMPORTED_DLL* imported_dlls;           // Standard imports
  IMPORTED_DLL* delay_imported_dlls;     // Delay-loaded imports
  
  uint32_t resources;         // Number of resources
  uint32_t version_infos;     // Number of version info resources
} PE;
```

Sources: [libyara/include/yara/pe_utils.h:51-70]()

### Import Structures

Imported DLLs and functions are tracked using linked list structures:

```
typedef struct _IMPORTED_DLL {
  char* name;                      // DLL name
  struct _IMPORT_FUNCTION* functions;  // List of imported functions
  struct _IMPORTED_DLL* next;      // Next imported DLL
} IMPORTED_DLL;

typedef struct _IMPORT_FUNCTION {
  char* name;                      // Function name (if available)
  uint8_t has_ordinal;             // Flag indicating if imported by ordinal
  uint16_t ordinal;                // Ordinal value (if imported by ordinal)
  uint64_t rva;                    // RVA of the function
  struct _IMPORT_FUNCTION* next;   // Next imported function
} IMPORT_FUNCTION;
```

Sources: [libyara/include/yara/pe_utils.h:23-49]()

## Key Functions

The PE module implements several functions for parsing and analyzing PE files:

### PE File Analysis

| Function | Purpose |
|----------|---------|
| `pe_get_header` | Retrieves the PE header from the file data |
| `pe_get_directory_entry` | Gets a specific data directory entry |
| `pe_rva_to_offset` | Converts Relative Virtual Address (RVA) to file offset |
| `pe_parse_rich_signature` | Parses the Rich header from Microsoft build tools |
| `pe_parse_debug_directory` | Extracts debug information including PDB paths |
| `pe_iterate_resources` | Enumerates resources in the PE file |
| `pe_parse_version_info` | Extracts version information from resources |
| `pe_parse_imports` | Parses the import directory and extracts imported functions |

Sources: [libyara/modules/pe/pe.c:108-1211](), [libyara/modules/pe/pe_utils.c:41-211]()

## Features and Capabilities

The PE module exposes numerous features for analyzing PE files:

### Basic PE Information

* File headers (DOS, NT, Optional Header)
* Machine architecture types
* Subsystem information
* Timestamps
* Entry point location
* Image base address
* File and section alignment
* DLL characteristics
* PE checksum validation

Sources: [docs/modules/pe.rst:43-441]()

### Section Analysis

* Section names and characteristics
* Section permissions (execute, read, write)
* Section size and alignment information
* Virtual and raw data addresses
* Number of sections

```mermaid
graph TD
    subgraph "PE File Structure"
        DOSHeader["DOS Header (MZ)"]
        NTHeader["NT Header (PE)"]
        FileHeader["File Header"]
        OptionalHeader["Optional Header"]
        DataDirectories["Data Directories"]
        SectionTable["Section Table"]
        Section1["Section 1 (.text)"]
        Section2["Section 2 (.data)"]
        Section3["Section 3 (.rdata)"]
        Section4["Section N (...)"]
    end
    
    DOSHeader --> NTHeader
    NTHeader --> FileHeader
    NTHeader --> OptionalHeader
    OptionalHeader --> DataDirectories
    NTHeader --> SectionTable
    SectionTable --> Section1
    SectionTable --> Section2
    SectionTable --> Section3
    SectionTable --> Section4
    
    DataDirectories --> ImportDir["Import Directory"]
    DataDirectories --> ExportDir["Export Directory"]
    DataDirectories --> ResourceDir["Resource Directory"]
    DataDirectories --> DebugDir["Debug Directory"]
    DataDirectories --> SecurityDir["Security Directory"]
```

Sources: [docs/modules/pe.rst:547-661]()

### Import and Export Analysis

* Imported DLLs and functions
* Export table information
* Ability to search for specific imports or exports 
* Support for both named imports and ordinal imports
* Delayed imports

Examples of import checking in rules:
```
import "pe"

rule has_specific_import {
    condition:
        pe.imports("KERNEL32.dll", "DeleteCriticalSection")
}

rule has_regex_import {
    condition:
        pe.imports(/kernel32\.dll/i, /.*CriticalSection/)
}
```

Sources: [docs/modules/pe.rst:1077-1211](), [tests/test-pe.c:19-209]()

### Resource Analysis

* Resource enumeration by type, name, and language
* Standard resource types (RCDATA, icons, version info, etc.)
* Version information extraction
* String and manifest resources

Sources: [libyara/modules/pe/pe.c:382-705](), [docs/modules/pe.rst:682-781]()

### Rich Signature Analysis

The module can parse the Rich signature found in PE files compiled with Microsoft tools, which provides information about the build environment:

* Rich signature offset and length
* XOR key used in the signature
* Decrypted content
* Compiler and tool versions

Sources: [libyara/modules/pe/pe.c:135-280](), [docs/modules/pe.rst:1020-1060]()

### Digital Signature Verification

When enabled with OpenSSL support, the module can verify digital signatures:

* Signature verification
* Certificate information (issuer, subject, validity dates)
* Thumbprints and algorithms
* Countersignatures (timestamps)

Sources: [docs/modules/pe.rst:819-1018]()

### Debug Information

* PDB path extraction
* CodeView debug information
* Debug directory information

Sources: [libyara/modules/pe/pe.c:282-379]()

## Usage Examples

The PE module is used in YARA rules by importing it with the `import "pe"` directive:

### Basic PE Detection

```
import "pe"

rule is_pe {
    condition:
        pe.is_pe
}
```

### Checking DLL Files

```
import "pe"

rule is_dll {
    condition:
        pe.characteristics & pe.DLL
}
```

### Section Analysis

```
import "pe"

rule single_section {
    condition:
        pe.number_of_sections == 1
}
```

### Import Detection

```
import "pe"

rule control_panel_applet {
    condition:
        pe.exports("CPlApplet")
}
```

Sources: [docs/modules/pe.rst:14-39](), [tests/test-pe.c:19-456]()

## PE Module vs. DotNet Module

The PE module focuses on the general PE file format structure, while the [DotNet Module](#5.3) is specialized for .NET applications that use the PE format with additional .NET-specific structures. For analyzing .NET-specific metadata, classes, and features, the DotNet module should be used together with the PE module.

Sources: [docs/modules/pe.rst:535-546]()

---

# Page: Other File Format Modules

# Other File Format Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libyara/exefiles.c](libyara/exefiles.c)
- [libyara/include/yara/exefiles.h](libyara/include/yara/exefiles.h)
- [libyara/include/yara/modules.h](libyara/include/yara/modules.h)
- [libyara/include/yara/object.h](libyara/include/yara/object.h)
- [libyara/modules.c](libyara/modules.c)
- [libyara/modules/console/console.c](libyara/modules/console/console.c)
- [libyara/modules/dex/dex.c](libyara/modules/dex/dex.c)
- [libyara/modules/dotnet/dotnet.c](libyara/modules/dotnet/dotnet.c)
- [libyara/modules/elf/elf.c](libyara/modules/elf/elf.c)
- [libyara/modules/hash/hash.c](libyara/modules/hash/hash.c)
- [libyara/modules/macho/macho.c](libyara/modules/macho/macho.c)
- [libyara/modules/magic/magic.c](libyara/modules/magic/magic.c)
- [libyara/object.c](libyara/object.c)
- [tests/blob.h](tests/blob.h)
- [tests/data/elf_with_imports](tests/data/elf_with_imports)
- [tests/test-dotnet.c](tests/test-dotnet.c)
- [tests/test-elf.c](tests/test-elf.c)
- [tests/test-macho.c](tests/test-macho.c)

</details>



This page provides an overview of YARA's file format modules other than the PE module. These modules enable YARA to analyze various executable file formats including ELF (Linux), Mach-O (macOS/iOS), .NET, and DEX (Android). For information about the PE module, see [PE Module](#5.2).

## Overview of File Format Modules

YARA's file format modules extend the core engine's capabilities to parse and analyze specific file formats. Each module:

1. Exposes file format structures as YARA objects
2. Provides specialized functions for analyzing format-specific features
3. Enables rules to reference format-specific properties and metadata

All modules follow a common structure defined in the modules system (see [Module Architecture](#5.1)).

```mermaid
flowchart LR
    Scanner["Scanner"] --> Modules["Module System"]
    Modules --> PE["PE Module"]
    Modules --> ELF["ELF Module"]
    Modules --> MachO["Mach-O Module"]
    Modules --> DotNet[".NET Module"]
    Modules --> DEX["DEX Module"]
    Modules --> Magic["Magic Module"]
    Modules --> Hash["Hash Module"]
    
    classDef module stroke-width:2px;
    class PE,ELF,MachO,DotNet,DEX module;
```

Sources: [libyara/modules.c:56-58](), [libyara/include/yara/modules.h:295-304]()

## Common Implementation Pattern

All file format modules follow a similar implementation pattern:

```mermaid
flowchart TD
    subgraph "Module Implementation"
        Init["module_initialize()"] --> Decl["module_declarations()"]
        Decl --> Load["module_load()"]
        Load --> Unload["module_unload()"]
        Unload --> Final["module_finalize()"]
    end
    
    Load --> Parse["Format-specific parsing"]
    Parse --> Expose["Expose parsed data as YARA objects"]
```

Sources: [libyara/modules.c:171-196](), [libyara/include/yara/modules.h:52-55](), [libyara/include/yara/modules.h:282-293]()

## ELF Module

The ELF (Executable and Linkable Format) module handles Linux/Unix executable files.

### Features

- Parses ELF headers, sections, and segments
- Supports both 32-bit and 64-bit ELF files
- Handles different endianness
- Exposes section names, types, and flags
- Provides entry point information
- Exposes symbol information (functions, variables)
- Calculates TelfHash and import hashing for similarity matching

### Key Structures

The module exposes several structures from ELF files including:

| Structure | Description |
|-----------|-------------|
| Header    | Basic file information, architecture, and entry point |
| Sections  | File sections (.text, .data, etc.) |
| Segments  | Memory segments (code, data, etc.) |
| Symbols   | Exported and imported symbols |

### Example Usage

```yara
import "elf"
rule detect_elf_mips {
    condition:
        elf.is_elf and
        elf.machine == elf.EM_MIPS
}
```

Sources: [libyara/modules/elf/elf.c:53-183](), [libyara/exefiles.c:127-161](), [tests/test-elf.c:17-119]()

## Mach-O Module

The Mach-O module handles macOS and iOS executable files.

### Features

- Parses Mach-O headers, load commands, segments, and sections
- Supports both 32-bit and 64-bit Mach-O files
- Handles different endianness
- Handles fat binaries (universal binaries) containing multiple architectures
- Extracts entry point information from LC_MAIN or LC_UNIXTHREAD commands
- Provides access to segment and section information

### Key Structures

| Structure | Description |
|-----------|-------------|
| Header    | Contains basic file information, including CPU type |
| Segments  | Memory segments (__TEXT, __DATA, etc.) |
| Sections  | Code and data sections within segments |
| Fat Info  | Information about multiple architectures in fat binaries |

```mermaid
flowchart TD
    MachO["Mach-O File"] --> Header["Header"]
    MachO --> LoadCommands["Load Commands"]
    LoadCommands --> Segments["Segments"]
    LoadCommands --> EntryPoint["Entry Point Info"]
    Segments --> Sections["Sections"]
    
    MachO -->|"Fat Binary"| FatHeader["Fat Header"]
    FatHeader --> Arch1["Architecture 1"]
    FatHeader --> Arch2["Architecture 2"]
    Arch1 --> SubFile1["Contained Mach-O File"]
    Arch2 --> SubFile2["Contained Mach-O File"]
```

Sources: [libyara/modules/macho/macho.c:38-765](), [tests/test-macho.c:21-211]()

## .NET Module

The .NET module handles Microsoft .NET executables, including analysis of metadata, classes, and methods.

### Features

- Parses .NET metadata tables
- Extracts assembly information
- Provides access to classes, methods, and properties
- Supports generic type analysis
- Extracts resources and string information
- Parses method signatures

### Key Structures

| Structure | Description |
|-----------|-------------|
| Header    | .NET header information |
| Assembly  | Assembly name, version, and attributes |
| Classes   | Class definitions, including methods and properties |
| Resources | Embedded resources |
| Strings   | String constants |

```mermaid
flowchart TD
    DotNet[".NET File"] --> Metadata["Metadata Tables"]
    Metadata --> Assembly["Assembly Info"]
    Metadata --> TypeDef["Type Definitions"]
    Metadata --> MethodDef["Method Definitions"]
    TypeDef --> ClassInfo["Class Information"]
    TypeDef --> BaseTypes["Base Types/Interfaces"]
    MethodDef --> Parameters["Parameters"]
    MethodDef --> Signature["Method Signature"]
```

The parsing process involves complex traversal of .NET metadata tables:

1. Parse the .NET directory in the PE file
2. Read metadata stream headers
3. Parse the various tables (TypeDef, MethodDef, etc.)
4. Resolve references between tables
5. Build class and method hierarchies

Sources: [libyara/modules/dotnet/dotnet.c:34-730](), [tests/test-dotnet.c:19-146]()

## DEX Module

The DEX (Dalvik Executable) module handles Android application bytecode files.

### Features

- Parses DEX file headers and structures
- Extracts class information
- Provides access to methods and fields
- Supports string and type lookup
- Offers functions for searching methods by name or regular expressions

### Key Structures

| Structure | Description |
|-----------|-------------|
| Header    | File format information |
| Strings   | Constant strings in the file |
| Types     | Type definitions |
| Classes   | Class definitions |
| Methods   | Method definitions |
| Fields    | Field definitions |

The module provides several helper functions to assist in analyzing DEX files:

```yara
import "dex"
rule detect_suspicious_method {
    condition:
        dex.has_method("decrypt") or
        dex.has_class("com.malware.Loader")
}
```

Sources: [libyara/modules/dex/dex.c:40-415](), [libyara/modules/dex/dex.c:337-343]()

## Utility Modules

In addition to the main file format modules, YARA provides utility modules that work with various file formats:

### Magic Module

The Magic module uses libmagic to identify file types, similar to the Unix `file` command.

- Provides file type identification
- Offers MIME type detection
- Works with any file format

```yara
import "magic"
rule detect_compressed_file {
    condition:
        magic.type() contains "compressed"
}
```

Sources: [libyara/modules/magic/magic.c:42-215]()

### Hash Module

The Hash module provides various hash functions for file content.

- Calculates MD5, SHA1, SHA256 checksums
- Supports CRC32 and other checksumming algorithms
- Can hash entire files or specific portions
- Works with any file format

```yara
import "hash"
rule detect_known_malware {
    condition:
        hash.md5(0, filesize) == "d41d8cd98f00b204e9800998ecf8427e"
}
```

Sources: [libyara/modules/hash/hash.c:38-196]()

## Module Integration

File format modules are integrated into the YARA scanning process through a common module interface. When a scan starts, YARA:

1. Initializes each requested module
2. Loads the module for the specific scanned file
3. Makes module data available to rules
4. Unloads modules after scanning completes

```mermaid
sequenceDiagram
    Scanner->>ModuleSystem: Initialize modules
    Scanner->>ModuleSystem: Load module for file
    ModuleSystem->>FormatModule: Parse file
    FormatModule-->>ModuleSystem: Return parsed objects
    ModuleSystem-->>Scanner: Make objects available
    Scanner->>Rules: Evaluate rules
    Rules->>ModuleSystem: Access module data
    Scanner->>ModuleSystem: Unload modules
```

Sources: [libyara/modules.c:63-196](), [libyara/include/yara/modules.h:313-326]()

## Summary

YARA's file format modules extend its capabilities beyond simple pattern matching, enabling context-aware analysis of various executable formats. These modules:

1. Parse complex file structures
2. Expose format-specific information to rules
3. Enable sophisticated detection based on file format features
4. Support a wide range of platforms and file types

Together with the PE module, these modules form a comprehensive system for analyzing executable files across all major platforms.

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libyara/arena.c](libyara/arena.c)
- [libyara/include/yara/arena.h](libyara/include/yara/arena.h)
- [libyara/include/yara/modules.h](libyara/include/yara/modules.h)
- [libyara/include/yara/object.h](libyara/include/yara/object.h)
- [libyara/modules.c](libyara/modules.c)
- [libyara/object.c](libyara/object.c)

</details>



This document describes YARA's memory management system, focusing on how memory is allocated, tracked, and released throughout the application lifecycle. YARA implements two primary systems for memory management: the Arena Allocator and the Object System. Together, these provide efficient memory handling for YARA's pattern matching operations.

For information about YARA's module system that builds on these memory management facilities, see [Module System](#5).

## Arena Allocator

The Arena Allocator is YARA's custom memory management system designed to efficiently allocate memory in chunks (buffers) and track references between them.

### Arena Architecture

The Arena Allocator provides several key features:
- Multiple memory buffers managed as a group
- Automatic buffer resizing when needed
- A reference system for safely pointing to memory locations
- Tracking of relocatable pointers that remain valid when buffers are moved

```mermaid
classDiagram
    class "YR_ARENA" {
        +uint32_t xrefs
        +uint32_t num_buffers
        +YR_ARENA_BUFFER buffers[YR_MAX_BUFFERS]
        +size_t initial_buffer_size
        +YR_RELOC* reloc_list_head
        +YR_RELOC* reloc_list_tail
    }
    
    class "YR_ARENA_BUFFER" {
        +uint8_t* data
        +size_t size
        +size_t used
    }
    
    class "YR_ARENA_REF" {
        +uint32_t buffer_id
        +yr_arena_off_t offset
    }
    
    class "YR_RELOC" {
        +uint32_t buffer_id
        +yr_arena_off_t offset
        +YR_RELOC* next
    }
    
    "YR_ARENA" "1" -- "many" "YR_ARENA_BUFFER": contains
    "YR_ARENA" "1" -- "many" "YR_RELOC": tracks
    "YR_ARENA_REF" -- "YR_ARENA_BUFFER": references
```

Sources: [libyara/arena.c:143-165](), [libyara/include/yara/arena.h:50-102](), [libyara/include/yara/arena.h:143-165]()

### How Arena Allocation Works

When a memory allocation is requested in an arena:

1. The system checks if there's enough space in the target buffer
2. If needed, the buffer is resized (typically doubled in size)
3. When a buffer is resized, all relocatable pointers are adjusted
4. The allocated memory is returned as a reference (YR_ARENA_REF)

```mermaid
flowchart TD
    A["Request Memory\n(yr_arena_allocate_memory)"] --> B["Enough Space\nin Buffer?"]
    B -- "Yes" --> C["Allocate and Return Reference"]
    B -- "No" --> D["Resize Buffer\n(double size)"]
    D --> E["Fix Relocatable Pointers"]
    E --> C
    
    F["Create Relocatable Pointer\n(yr_arena_make_ptr_relocatable)"] --> G["Add to Relocation List"]
    
    H["Reference to Pointer\n(yr_arena_ref_to_ptr)"] --> I["Convert Buffer ID/Offset\nto Memory Address"]
    
    J["Pointer to Reference\n(yr_arena_ptr_to_ref)"] --> K["Find Buffer Containing\nPointer and Calculate Offset"]
```

Sources: [libyara/arena.c:132-219](), [libyara/arena.c:412-474](), [libyara/arena.c:487-499]()

### Arena Lifecycle

Arenas in YARA use reference counting for memory management:

1. Creation - `yr_arena_create` initializes an arena with specified buffers
2. Acquisition - `yr_arena_acquire` increments the reference count
3. Release - `yr_arena_release` decrements the reference count and frees memory when no references remain

This enables safe sharing of arena memory across different parts of the codebase.

Sources: [libyara/arena.c:233-296]()

## Object System

The Object System builds on the Arena Allocator to provide a structured approach for representing different data types within YARA.

### Object Types and Hierarchy

The Object System supports various data types and complex data structures:

```mermaid
classDiagram
    class "YR_OBJECT" {
        +int8_t type
        +const char* identifier
        +YR_OBJECT* parent
        +void* data
        +int canary
    }
    
    class "YR_OBJECT_STRUCTURE" {
        +YR_STRUCTURE_MEMBER* members
    }
    
    class "YR_OBJECT_ARRAY" {
        +YR_ARRAY_ITEMS* items
        +YR_OBJECT* prototype_item
    }
    
    class "YR_OBJECT_DICTIONARY" {
        +YR_DICTIONARY_ITEMS* items
        +YR_OBJECT* prototype_item
    }
    
    class "YR_OBJECT_FUNCTION" {
        +YR_OBJECT* return_obj
        +YR_FUNCTION_PROTOTYPE prototypes[]
    }
    
    "YR_OBJECT" <|-- "YR_OBJECT_STRUCTURE"
    "YR_OBJECT" <|-- "YR_OBJECT_ARRAY"
    "YR_OBJECT" <|-- "YR_OBJECT_DICTIONARY" 
    "YR_OBJECT" <|-- "YR_OBJECT_FUNCTION"
    "YR_OBJECT_STRUCTURE" o-- "YR_OBJECT": members
    "YR_OBJECT_ARRAY" o-- "YR_OBJECT": items
    "YR_OBJECT_DICTIONARY" o-- "YR_OBJECT": items
```

Sources: [libyara/object.c:51-176](), [libyara/include/yara/object.h:58-65]()

### Object Creation and Value Management

Objects are created with type-specific initialization and can have parent-child relationships:

1. `yr_object_create` allocates and initializes a new object
2. Type-specific initialization prepares the object based on its type
3. Child objects inherit the parent's "canary" security value
4. Objects with parents are attached to the parent's structure

Value management functions:
- `yr_object_set_integer/float/string` - Set object values
- `yr_object_get_integer/float/string` - Retrieve object values
- `yr_object_has_undefined_value` - Check if a value is undefined

Sources: [libyara/object.c:51-176](), [libyara/object.c:840-1059]()

## Integration of Arena Allocator and Object System

The Arena Allocator and Object System work together to provide YARA's memory management:

```mermaid
flowchart TD
    subgraph "YARA Memory Management"
        direction TB
        
        subgraph "Arena Allocator"
            direction TB
            A["YR_ARENA"] --> B["Buffer 1"]
            A --> C["Buffer 2"]
            A --> D["Buffer N"]
            E["Relocation List"] --> F["YR_RELOC 1"]
            E --> G["YR_RELOC 2"]
            A --- E
        end
        
        subgraph "Object System"
            direction TB
            H["Root Object"] --> I["Structure Object"]
            I --> J["Array Object"]
            I --> K["Integer Object"]
            I --> L["String Object"]
            J --> M["Item 1"]
            J --> N["Item 2"]
        end
        
        A -.-> H
        B -.-> I
        C -.-> J
        D -.-> K
    end
```

In this integration:
1. The Arena Allocator provides the underlying memory management
2. Objects are allocated within arena buffers
3. Objects can contain references to other objects in different buffers
4. The relocatable pointer system ensures objects remain valid when buffers are resized

Sources: [libyara/arena.c](), [libyara/object.c]()

## Module System Memory Management

YARA's Module System builds on the Object and Arena systems to create and manage module data:

```mermaid
flowchart TB
    A["Module Load Request"] --> B["Create Module Structure Object"]
    B --> C["Set Canary Value for Security"]
    C --> D["Do Module Declarations"]
    D --> E["Module-specific Load Function"]
    
    subgraph "Object Creation in Modules"
        F["begin_declarations"] --> G["declare_integer/string/float"]
        G --> H["begin_struct"]
        H --> I["declare_structure_members"]
        I --> J["end_struct"]
    end
    
    E --- F
```

When a module is loaded:
1. A structure object is created for the module
2. The module's declaration function creates all needed objects
3. The module's load function populates objects with data
4. All objects inherit the module structure's canary value for security

Sources: [libyara/modules.c:105-175](), [libyara/include/yara/modules.h:57-122]()

## Memory Management Best Practices

When working with YARA's memory management system:

1. **Use references instead of pointers** - Direct pointers can become invalid when buffers are resized
2. **Understand object ownership** - Objects with parents are destroyed when their parent is destroyed
3. **Reference counting** - Use `yr_arena_acquire` and `yr_arena_release` for shared arenas
4. **Relocatable pointers** - Register pointers that need to remain valid with `yr_arena_make_ptr_relocatable`
5. **Explicit cleanup** - Always release arenas and destroy objects without parents

Sources: [libyara/arena.c:233-296](), [libyara/object.c:320-393]()

## Memory Serialization and Persistence

YARA provides functions to save arenas to streams and load them back:

1. `yr_arena_save_stream` - Converts an arena to a serialized format:
   - Replaces relocatable pointers with references
   - Writes buffer sizes and contents
   - Writes relocation information

2. `yr_arena_load_stream` - Reconstructs an arena from a serialized format:
   - Reads buffer information and contents
   - Recreates the relocation list
   - Converts references back to pointers

This enables persistent storage of YARA's compiled rules.

Sources: [libyara/arena.c:543-746]()

---

# Page: Arena Allocator

# Arena Allocator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libyara/arena.c](libyara/arena.c)
- [libyara/include/yara/arena.h](libyara/include/yara/arena.h)

</details>



## Purpose and Overview

The Arena Allocator is YARA's memory management system that provides efficient allocation, tracking, and relocation of memory blocks. It serves as the foundation for storing compiled rules, strings, and other data structures during YARA's operation. For information about the object system that builds on top of the arena allocator, see [Object System](#6.2).

The Arena Allocator solves several challenges in YARA's memory management:
- Efficient allocation of variable-sized data structures
- Tracking and adjusting pointers when memory is relocated
- Providing stable references to data even when their physical locations change
- Supporting serialization of memory contents to persistent storage

Sources: [libyara/include/yara/arena.h:105-141]()

## Arena Structure

The Arena Allocator is centered around the `YR_ARENA` structure, which manages a collection of buffers. Each buffer can store arbitrary data and is dynamically resized as needed.

```mermaid
classDiagram
    class "YR_ARENA" {
        uint32_t xrefs
        uint32_t num_buffers
        YR_ARENA_BUFFER buffers[YR_MAX_ARENA_BUFFERS]
        size_t initial_buffer_size
        YR_RELOC* reloc_list_head
        YR_RELOC* reloc_list_tail
    }
    
    class "YR_ARENA_BUFFER" {
        uint8_t* data
        size_t size
        size_t used
    }
    
    class "YR_RELOC" {
        uint32_t buffer_id
        yr_arena_off_t offset
        YR_RELOC* next
    }
    
    class "YR_ARENA_REF" {
        uint32_t buffer_id
        yr_arena_off_t offset
    }
    
    "YR_ARENA" "1" --* "1..*" "YR_ARENA_BUFFER" : contains
    "YR_ARENA" "1" --* "0..*" "YR_RELOC" : tracks
    "YR_RELOC" --> "YR_RELOC" : next
```

Sources: [libyara/include/yara/arena.h:53-165]()

### Key Components

1. **YR_ARENA**: The main structure that manages multiple buffers and tracks relocatable pointers.
   - `xrefs`: Reference counter for managing the arena's lifetime
   - `num_buffers`: Number of buffers in the arena
   - `initial_buffer_size`: Starting size for newly allocated buffers
   - `reloc_list_head` and `reloc_list_tail`: Linked list of relocatable pointers

2. **YR_ARENA_BUFFER**: Represents a single memory buffer in the arena.
   - `data`: Pointer to the actual memory block
   - `size`: Total allocated size
   - `used`: Amount of memory currently in use

3. **YR_RELOC**: Tracks a relocatable pointer within the arena.
   - `buffer_id`: ID of the buffer containing the relocatable pointer
   - `offset`: Offset within the buffer where the pointer is stored
   - `next`: Pointer to the next relocation entry

4. **YR_ARENA_REF**: A stable reference to data within the arena.
   - `buffer_id`: ID of the buffer containing the referenced data
   - `offset`: Offset within the buffer where the data is located

Sources: [libyara/include/yara/arena.h:70-102]()

## Memory Management

### Buffer Allocation and Resizing

Buffers in the Arena Allocator are dynamically allocated and resized as needed. When a buffer needs to grow, the Arena Allocator:

1. Calculates a new size (typically doubles the current size)
2. Allocates a new memory block
3. Copies the existing data to the new location
4. Adjusts any relocatable pointers that point into the buffer
5. Frees the old memory block

This process is transparent to the user of the Arena Allocator.

```mermaid
flowchart TD
    A["Memory Allocation Request"] --> B["Check Available Space"]
    B -->|"Sufficient Space"| C["Allocate from Current Buffer"]
    B -->|"Insufficient Space"| D["Calculate New Buffer Size"]
    D --> E["Allocate New Buffer"]
    E --> F["Copy Data to New Buffer"]
    F --> G["Update Relocatable Pointers"]
    G --> H["Free Old Buffer"]
    H --> C
    C --> I["Return Memory Reference"]
```

Sources: [libyara/arena.c:132-219]()

### Reference Counting

The Arena Allocator uses reference counting to manage the lifetime of arenas:

- When an arena is created, its reference count (`xrefs`) is set to 1
- Additional owners can acquire the arena, incrementing the reference count
- When an owner is done with the arena, it releases its reference
- When the reference count reaches zero, the arena and all its buffers are freed

This allows different components to share the same arena without worrying about when to free it.

Sources: [libyara/arena.c:232-296]()

## Relocation Mechanism

A key feature of the Arena Allocator is its ability to track and adjust pointers when memory is relocated. This is crucial because when a buffer is resized, it might be moved to a different memory location, which would invalidate any pointers to its contents.

### How Relocation Works

1. Pointers that need to be tracked are registered using `yr_arena_make_ptr_relocatable()` or automatically with `yr_arena_allocate_struct()`
2. These pointers are added to a linked list of relocation entries (`YR_RELOC`)
3. When a buffer is resized and relocated, the Arena Allocator iterates through this list
4. For each entry, if the pointer it tracks is pointing into the relocated buffer, the pointer is adjusted to point to the corresponding location in the new buffer

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Arena as "YR_ARENA"
    participant Buffer as "Buffer"
    participant RelocationList as "Relocation List"
    
    User->>Arena: Allocate memory
    Arena->>Buffer: Allocate in buffer
    User->>Arena: Make pointer relocatable
    Arena->>RelocationList: Add relocation entry
    
    Note over Arena,Buffer: Later, when buffer needs to grow
    
    Arena->>Buffer: Resize buffer
    Buffer-->>Arena: New buffer location
    Arena->>RelocationList: Get relocation entries
    loop For each relocatable pointer
        Arena->>Arena: Adjust pointer if it points to the relocated buffer
    end
```

Sources: [libyara/arena.c:75-111](), [libyara/arena.c:173-204]()

## Arena References

Since direct pointers to data within an arena can become invalid when buffers are relocated, the Arena Allocator provides a mechanism for stable references through the `YR_ARENA_REF` structure.

### Working with References

- A `YR_ARENA_REF` consists of a buffer ID and an offset within that buffer
- References remain valid even when buffers are relocated
- When access to the data is needed, a reference can be converted to a pointer using `yr_arena_ref_to_ptr()`
- Such pointers should only be used temporarily, as they can become invalid after the next buffer reallocation

The Arena Allocator provides functions for:
- Converting references to pointers: `yr_arena_ref_to_ptr()`
- Converting pointers to references: `yr_arena_ptr_to_ref()`
- Getting a pointer directly using buffer ID and offset: `yr_arena_get_ptr()`

Sources: [libyara/arena.c:412-474](), [libyara/include/yara/arena.h:182-206]()

## Serialization and Deserialization

The Arena Allocator supports serializing its contents to a stream and loading it back, which is essential for saving compiled YARA rules to disk.

```mermaid
flowchart TD
    subgraph "Serialization"
        A1["Write Arena Header"] --> B1["Write Buffer Table"]
        B1 --> C1["Convert Relocatable Pointers to References"]
        C1 --> D1["Write Buffer Contents"]
        D1 --> E1["Write Relocation List"]
        E1 --> F1["Restore Relocatable Pointers"]
    end
    
    subgraph "Deserialization"
        A2["Read Arena Header"] --> B2["Read Buffer Table"]
        B2 --> C2["Allocate Buffers"]
        C2 --> D2["Read Buffer Contents"]
        D2 --> E2["Read Relocation List"]
        E2 --> F2["Convert References to Pointers"]
    end
```

During serialization:
1. Relocatable pointers are converted to references (buffer ID + offset)
2. These references are written to the stream along with the buffer contents
3. The relocation list is written to allow reconstruction of relocatable pointers

During deserialization:
1. References are read from the stream
2. The arena structure is recreated
3. References are converted back to pointers

This process allows YARA rules to be compiled once and reused multiple times without recompilation.

Sources: [libyara/arena.c:543-746]()

## Key API Functions

The Arena Allocator provides the following key functions:

| Function | Description |
|----------|-------------|
| `yr_arena_create()` | Creates a new arena with the specified number of buffers |
| `yr_arena_acquire()` | Increments the reference count for an arena |
| `yr_arena_release()` | Decrements the reference count and frees the arena if it reaches zero |
| `yr_arena_allocate_memory()` | Allocates memory in a specified buffer |
| `yr_arena_allocate_zeroed_memory()` | Allocates memory initialized to zero |
| `yr_arena_allocate_struct()` | Allocates a structure and registers its relocatable pointer fields |
| `yr_arena_make_ptr_relocatable()` | Marks a pointer as relocatable |
| `yr_arena_write_data()` | Writes data to a buffer |
| `yr_arena_write_string()` | Writes a string to a buffer |
| `yr_arena_ref_to_ptr()` | Converts a reference to a pointer |
| `yr_arena_ptr_to_ref()` | Converts a pointer to a reference |
| `yr_arena_save_stream()` | Serializes the arena to a stream |
| `yr_arena_load_stream()` | Loads an arena from a stream |

Sources: [libyara/include/yara/arena.h:170-252]()

## Usage in YARA

The Arena Allocator is used throughout YARA for various purposes:

1. **Compiler**: Stores compiled rules, strings, and related data structures
2. **String Pool**: Maintains efficiently searchable string patterns
3. **Pattern Matching**: Stores Aho-Corasick automaton and other pattern matching structures
4. **Module Data**: Stores data from modules like PE, ELF, etc.

By providing efficient memory management with relocatable pointers and serialization capabilities, the Arena Allocator plays a crucial role in enabling YARA's rule compilation, storage, and execution functionality.

Sources: [libyara/include/yara/arena.h:105-141]()

---

# Page: Object System

# Object System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libyara/include/yara/modules.h](libyara/include/yara/modules.h)
- [libyara/include/yara/object.h](libyara/include/yara/object.h)
- [libyara/modules.c](libyara/modules.c)
- [libyara/object.c](libyara/object.c)

</details>



The Object System is YARA's type system for representing structured data during rule scanning. It provides a foundation for both internal data structures and external module interfaces, allowing YARA to work with various data types that can be organized hierarchically. This system is particularly crucial for the [Module System](#5) as it enables modules to expose structured data and functions to YARA rules.

## Purpose and Key Concepts

The Object System provides:

1. A hierarchy of typed objects (integer, float, string, structure, array, dictionary, function)
2. Parent-child relationships between objects
3. Efficient value storage and retrieval
4. Memory management for complex data structures
5. A common interface for modules to expose data to rules

Sources: [libyara/include/yara/object.h:57-64]()

## Object Types

The Object System supports the following data types:

| Type       | ID | Description                                     |
|------------|----|-------------------------------------------------|
| Integer    | 1  | 64-bit integer values                           |
| String     | 2  | Character strings with length information       |
| Structure  | 3  | Container for named members of different types  |
| Array      | 4  | Indexed collection of objects of the same type  |
| Function   | 5  | Callable function with arguments and return type|
| Dictionary | 6  | Key-value collection with string keys           |
| Float      | 7  | Double-precision floating-point values          |

Each object type has specific behaviors and storage mechanisms to represent different kinds of data efficiently.

Sources: [libyara/include/yara/object.h:58-64]()

## Object Architecture

```mermaid
classDiagram
    class YR_OBJECT {
        <<base>>
        +int8_t type
        +const char* identifier
        +YR_OBJECT* parent
        +void* data
        +int canary
        +union value
    }
    
    class YR_OBJECT_STRUCTURE {
        +YR_STRUCTURE_MEMBER* members
    }
    
    class YR_OBJECT_ARRAY {
        +YR_ARRAY_ITEMS* items
        +YR_OBJECT* prototype_item
    }
    
    class YR_OBJECT_DICTIONARY {
        +YR_DICTIONARY_ITEMS* items
        +YR_OBJECT* prototype_item
    }
    
    class YR_OBJECT_FUNCTION {
        +YR_OBJECT* return_obj
        +YR_FUNCTION_PROTOTYPE prototypes[MAX]
    }
    
    YR_OBJECT <|-- YR_OBJECT_STRUCTURE
    YR_OBJECT <|-- YR_OBJECT_ARRAY
    YR_OBJECT <|-- YR_OBJECT_DICTIONARY  
    YR_OBJECT <|-- YR_OBJECT_FUNCTION
```

The `YR_OBJECT` structure is the base for all object types. It contains:
- `type`: Identifies the object type
- `identifier`: String name of the object
- `parent`: Pointer to parent object
- `data`: Optional pointer to additional data
- `canary`: Security value to detect memory corruption
- `value`: Union holding the actual value based on type

Objects are organized in hierarchical relationships. For example, a structure object contains member objects, an array contains indexed items, and a dictionary contains key-value pairs.

Sources: [libyara/object.c:45-176](), [libyara/include/yara/object.h:57-64]()

## Parent-Child Relationships

```mermaid
graph TD
    subgraph "Module Object Hierarchy"
        Module["Module Object<br>(STRUCTURE)"] --> PE["pe (STRUCTURE)"]
        Module --> Hash["hash (STRUCTURE)"]
        PE --> Exports["exports (STRUCTURE)"]
        PE --> Imports["imports (STRUCTURE)"]
        PE --> Sections["sections (ARRAY)"]
        Sections --> Section["section (STRUCTURE)"]
        Section --> Name["name (STRING)"]
        Section --> Size["size (INTEGER)"]
        Section --> Entropy["entropy (FLOAT)"]
    end
```

Objects maintain parent-child relationships that define ownership and access paths. When an object has a parent:

1. The object inherits the parent's canary value
2. The parent is responsible for the child's memory management
3. The child can be accessed through the parent via lookup functions

When a parent object is destroyed, all its children are automatically destroyed as well.

Sources: [libyara/object.c:145-169](), [libyara/object.c:320-393]()

## Creating and Manipulating Objects

The Object System provides functions for creating, destroying, and manipulating objects:

### Object Creation

Objects are created using `yr_object_create()` with the appropriate type, identifier, and optional parent:

```
yr_object_create(OBJECT_TYPE_INTEGER, "count", parent_obj, &integer_obj);
```

For function objects, `yr_object_function_create()` is used to create functions with specific argument formats and return types.

Sources: [libyara/object.c:51-176](), [libyara/object.c:183-251]()

### Value Access and Manipulation

The system provides functions to get and set values:

- `yr_object_set_integer()` / `yr_object_get_integer()`
- `yr_object_set_float()` / `yr_object_get_float()`
- `yr_object_set_string()` / `yr_object_get_string()`

Each function can directly modify a specific object or use a path-based lookup to find a nested object.

Sources: [libyara/object.c:870-1059]()

### Object Lookup

Objects can be looked up in several ways:

- `yr_object_lookup_field()`: Find a direct member by name
- `yr_object_lookup()`: Find objects using a path-like syntax
- `yr_object_array_get_item()`: Get array items by index
- `yr_object_dict_get_item()`: Get dictionary items by key

The lookup functions support creating objects on-the-fly if they don't exist (with the `OBJECT_CREATE` flag).

Sources: [libyara/object.c:395-534](), [libyara/object.c:658-838]()

## Object System in Modules

The Object System is extensively used by YARA modules to expose their functionality and data to rules.

```mermaid
graph TD
    subgraph "Module Integration"
        Rule["YARA Rule<br>import \"pe\""] --> ModuleSystem["Module System"]
        ModuleSystem --> ModuleDeclarations["Module Declarations<br>pe__declarations()"]
        ModuleDeclarations --> ObjectCreation["Create Module Objects<br>yr_object_create()"]
        Rule --> RuleExecution["Rule Execution"]
        RuleExecution --> ModuleLoad["Module Load<br>pe__load()"]
        ModuleLoad --> PopulateObjects["Populate Objects<br>yr_object_set_*()"]
        RuleExecution --> ObjectAccess["Access Objects<br>pe.section[0].name"]
    end
```

Each module follows a common pattern:

1. The module declares its object structure using `yr_object_create()` in its `_declarations()` function
2. When a rule is evaluated, the module's `_load()` function populates the objects with actual data
3. YARA rules can then access this data through the module's objects

The Object System provides a common interface for all modules, allowing them to expose different types of data in a consistent way.

Sources: [libyara/modules.c:90-175](), [libyara/include/yara/modules.h:46-245]()

## Simplified Object Creation for Modules

Modules use helper macros to simplify object creation:

```c
begin_struct("pe")
  declare_integer("machine");
  declare_string("subsystem");
  
  begin_struct("sections")
    declare_string("name");
    declare_integer("size");
  end_struct("sections")
end_struct("pe")
```

These macros build complex object hierarchies without manually calling the object creation functions.

Sources: [libyara/include/yara/modules.h:57-188]()

## Memory Management

The Object System handles memory management through ownership relationships:

1. Objects with no parent must be explicitly destroyed using `yr_object_destroy()`
2. Objects with a parent are automatically destroyed when their parent is destroyed
3. When destroying an object, all its children are recursively destroyed

This simplifies memory management for complex object hierarchies like those created by modules.

Sources: [libyara/object.c:320-393]()

## Integration with YARA Rules

In YARA rules, module objects are accessed using dot notation and array/dictionary accessors:

```
rule example {
    condition:
        pe.number_of_sections > 10 and
        pe.sections[0].name == ".text"
}
```

The Object System provides the underlying infrastructure that makes this syntax possible, performing lookups and type checking when rules are evaluated.

Sources: [libyara/include/yara/modules.h:224-245]()

---

# Page: API and Interfaces

# API and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/yara.c](cli/yara.c)
- [cli/yarac.c](cli/yarac.c)
- [docs/Makefile](docs/Makefile)
- [docs/capi.rst](docs/capi.rst)
- [docs/commandline.rst](docs/commandline.rst)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [docs/modules.rst](docs/modules.rst)
- [docs/writingmodules.rst](docs/writingmodules.rst)
- [docs/writingrules.rst](docs/writingrules.rst)
- [docs/yarapython.rst](docs/yarapython.rst)
- [yara.man](yara.man)

</details>



This document provides an overview of the various ways to interact with YARA, including its application programming interfaces (APIs) and command-line tools. YARA offers multiple interfaces to accommodate different usage scenarios, from scripting and integration into other applications to direct command-line usage.

For detailed information about the C API, see [C API](#7.1). For in-depth documentation of command-line tools, refer to [Command Line Tools](#7.2).

## Overview of YARA's APIs and Interfaces

YARA provides several interfaces that allow users to leverage its pattern matching capabilities:

```mermaid
flowchart TD
    subgraph "End User Interfaces"
        CLI["Command Line Tools<br>(yara, yarac)"]
        PythonAPI["Python API<br>(yara-python)"]
    end
    
    subgraph "Core API"
        CAPI["C API<br>(libyara)"]
    end
    
    subgraph "Scanning Targets"
        Files["Files"]
        Memory["Process Memory"]
        Data["In-memory Data"]
    end
    
    CLI --> CAPI
    PythonAPI --> CAPI
    CAPI --> Files
    CAPI --> Memory
    CAPI --> Data
    
    ModSys["Module System"] --> CAPI
```

Sources: [docs/index.rst](), [docs/capi.rst](), [docs/yarapython.rst](), [docs/commandline.rst]()

## C API (libyara)

The C API is the foundation of YARA, providing core functionality through the `libyara` library. This API allows you to integrate YARA's capabilities directly into C/C++ applications.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant LY as "libyara API"
    participant Rules as "Rules"
    participant Target as "Scan Target"
    
    App->>LY: yr_initialize()
    App->>LY: yr_compiler_create()
    App->>LY: yr_compiler_add_string/file()
    LY->>Rules: Compile Rules
    App->>LY: yr_compiler_get_rules()
    LY-->>App: YR_RULES*
    App->>LY: yr_rules_scan_file/mem/proc()
    LY->>Target: Scan
    LY-->>App: Callback invocation
    App->>LY: yr_rules_destroy()
    App->>LY: yr_finalize()
```

Sources: [docs/capi.rst:9-21](), [docs/capi.rst:23-120](), [docs/capi.rst:198-276]()

The typical workflow with the C API involves:

1. **Initialization**: Call `yr_initialize()` to set up the library
2. **Rule Compilation**: Create a compiler, add rules, and compile them
3. **Scanning**: Use compiled rules to scan files, memory, or processes
4. **Processing Results**: Through callbacks
5. **Cleanup**: Free resources and finalize the library

For a comprehensive reference of the C API functions and data structures, see [C API](#7.1).

## Python API (yara-python)

The Python API provides a Python-friendly interface to YARA through the `yara-python` module. This is often the most convenient way to integrate YARA into Python applications or scripts.

```mermaid
sequenceDiagram
    participant PyApp as "Python Application"
    participant PyAPI as "yara-python"
    participant Target as "Scan Target"
    
    PyApp->>PyAPI: import yara
    PyApp->>PyAPI: yara.compile(filepath/source/file)
    PyAPI-->>PyApp: Rules object
    PyApp->>PyAPI: rules.match(filepath/pid/data)
    PyAPI->>Target: Scan
    PyAPI-->>PyApp: Match results
    Note over PyApp,PyAPI: Optional: Save compiled rules
    PyApp->>PyAPI: rules.save(filepath)
```

Sources: [docs/yarapython.rst:9-40](), [docs/yarapython.rst:171-196]()

### Key Components of the Python API

| Component | Description | Example |
|-----------|-------------|---------|
| `yara.compile()` | Compiles YARA rules from files, strings, or file objects | `rules = yara.compile('/path/to/rules')` |
| `yara.load()` | Loads pre-compiled rules | `rules = yara.load('/path/to/compiled')` |
| `rules.match()` | Scans a file, process, or data with compiled rules | `matches = rules.match('/path/to/file')` |
| `rules.save()` | Saves compiled rules to a file | `rules.save('/path/to/save')` |
| `yara.set_config()` | Sets configuration options | `yara.set_config(stack_size=65536)` |

Sources: [docs/yarapython.rst:361-421]()

### Python API Callbacks

The Python API supports several callback mechanisms:

1. **Match Callbacks**: Process each rule match during scanning
2. **Module Callbacks**: Receive information from imported modules
3. **Warning Callbacks**: Handle warnings like too many matches
4. **Console Callbacks**: Handle log messages from the console module

```python
def match_callback(data):
    print(data)
    return yara.CALLBACK_CONTINUE

matches = rules.match('/path/to/file', callback=match_callback)
```

Sources: [docs/yarapython.rst:214-304]()

## Command-line Tools

YARA provides two main command-line tools:

```mermaid
flowchart LR
    subgraph "Command Line Tools"
        yara["yara<br>(Scanner)"]
        yarac["yarac<br>(Compiler)"]
    end
    
    Rules["Rules Source<br>(.yar files)"] --> yarac
    yarac --> CompiledRules["Compiled Rules<br>(.yarc files)"]
    CompiledRules --> yara
    Rules --> yara
    Files["Files/Directories/PIDs"] --> yara
    yara --> Results["Scan Results"]
```

Sources: [cli/yara.c](), [cli/yarac.c](), [docs/commandline.rst](), [yara.man]()

### yara

The `yara` tool is used to scan files, directories, or processes with YARA rules:

```
yara [OPTIONS] RULES_FILE TARGET
```

Key features:
- Scanning files, directories, or processes
- Multi-threading support for scanning directories
- Recursive directory scanning
- Various output formatting options
- Rule filtering by tags or identifiers
- External variable definition

Sources: [cli/yara.c:170-380](), [docs/commandline.rst:9-46]()

### yarac

The `yarac` tool compiles YARA rules into a binary format for faster loading:

```
yarac [OPTIONS] SOURCE_FILE OUTPUT_FILE
```

Compiling rules with `yarac` provides:
- Faster loading of rules
- Validation of rule syntax at compile time
- Option to define external variables

Sources: [cli/yarac.c:76-129](), [docs/commandline.rst:23-32]()

For a comprehensive list of options and examples for both tools, see [Command Line Tools](#7.2).

## Module System

YARA can be extended through modules that provide additional functionality for rules. Modules can define data structures and functions that can be used in YARA rules.

```mermaid
flowchart TD
    subgraph "YARA Rule"
        Import["import \"module\""]
        Usage["module.function()"]
    end
    
    subgraph "Module System"
        ModuleInterface["Module Interface"]
        
        subgraph "Built-in Modules"
            PE["PE Module"]
            ELF["ELF Module"]
            Hash["Hash Module"]
            Magic["Magic Module"]
            Time["Time Module"]
            Math["Math Module"]
            Dotnet["Dotnet Module"]
            String["String Module"]
            Console["Console Module"]
        end
    end
    
    Import --> ModuleInterface
    ModuleInterface --> PE
    ModuleInterface --> ELF
    ModuleInterface --> Hash
    ModuleInterface --> Magic
    ModuleInterface --> Time
    ModuleInterface --> Math
    ModuleInterface --> Dotnet
    ModuleInterface --> String
    ModuleInterface --> Console
    
    PE --> Usage
    ELF --> Usage
    Hash --> Usage
    Magic --> Usage
    Time --> Usage
    Math --> Usage
    Dotnet --> Usage
    String --> Usage
    Console --> Usage
```

Sources: [docs/modules.rst](), [docs/writingmodules.rst:7-16]()

### Built-in Modules

YARA includes several built-in modules:

| Module | Description |
|--------|-------------|
| PE | Parsing and analysis of Portable Executable files |
| ELF | Parsing and analysis of ELF files |
| Cuckoo | Integration with Cuckoo Sandbox analysis results |
| Magic | File type identification based on magic numbers |
| Hash | Cryptographic hash calculation |
| Math | Mathematical operations |
| Dotnet | Parsing and analysis of .NET assemblies |
| Time | Time-related functions |
| Console | Logging to console during scanning |
| String | String manipulation functions |

Sources: [docs/modules.rst:12-25]()

### Custom Module Development

YARA allows the development of custom modules to extend its functionality. Modules are written in C and built into YARA during compilation.

The key components of a YARA module include:

1. **Declaration Section**: Defines variables, structures, and functions available to rules
2. **Module Lifecycle Functions**:
   - `module_initialize`: Called during YARA initialization
   - `module_finalize`: Called during YARA finalization
   - `module_load`: Called when scanning a file
   - `module_unload`: Called after scanning a file

For detailed information on writing custom modules, refer to [Writing your own modules](http://yara.readthedocs.io/en/latest/writingmodules.html).

Sources: [docs/writingmodules.rst:17-245](), [docs/writingmodules.rst:486-512]()

## Integration Patterns

### C API Integration

```mermaid
sequenceDiagram
    participant App as "Application"
    participant YARA as "YARA C API"
    
    App->>YARA: Initialize YARA (yr_initialize)
    App->>YARA: Create compiler (yr_compiler_create)
    App->>YARA: Add rules (yr_compiler_add_string/file)
    App->>YARA: Get compiled rules (yr_compiler_get_rules)
    App->>YARA: Scan target (yr_rules_scan_file/mem/proc)
    YARA-->>App: Callback with match results
    App->>YARA: Clean up resources (yr_rules_destroy)
    App->>YARA: Finalize YARA (yr_finalize)
```

Sources: [docs/capi.rst:9-21](), [docs/capi.rst:23-120](), [docs/capi.rst:198-276]()

### Python API Integration

```mermaid
sequenceDiagram
    participant PyApp as "Python Application"
    participant YARA as "YARA Python API"
    
    PyApp->>YARA: Import module (import yara)
    PyApp->>YARA: Compile rules (yara.compile)
    PyApp->>YARA: Match targets (rules.match)
    YARA-->>PyApp: Return match results
    Note over PyApp,YARA: Optional callback processing
    PyApp->>YARA: (Optional) Save compiled rules (rules.save)
```

Sources: [docs/yarapython.rst:9-40](), [docs/yarapython.rst:171-196]()

## Best Practices

### Performance Optimization

1. **Compile rules once, use them multiple times**
   - In C: Get rules with `yr_compiler_get_rules()` and reuse them
   - In Python: Use `rules.save()` and `yara.load()`
   - In CLI: Use `yarac` to compile rules before scanning

2. **Use scanner objects in multi-threaded environments**
   - Create a scanner with `yr_scanner_create()`
   - Set external variables with `yr_scanner_define_*_variable()`
   - Share the same `YR_RULES` across scanners

3. **Configure optimal stack and string limits**
   - In C: Use `yr_set_configuration_uint32()`
   - In Python: Use `yara.set_config()`
   - In CLI: Use `--stack-size` and `--max-strings-per-rule` options

Sources: [docs/capi.rst:326-348](), [docs/yarapython.rst:334-358]()

### Memory Management

1. **Always destroy resources when finished**
   - Call `yr_rules_destroy()` for each `YR_RULES` instance
   - Call `yr_compiler_destroy()` for each `YR_COMPILER` instance
   - Call `yr_finalize()` at program termination

2. **Use fast scan mode when appropriate**
   - Set `SCAN_FLAGS_FAST_MODE` in C API
   - Use `fast=True` in Python API
   - Use `-f` option in command-line

Sources: [docs/capi.rst:303-316]()

### External Variable Handling

1. **Define variables at compile time when possible**
   - In C: Use `yr_compiler_define_*_variable()`
   - In Python: Use `externals` parameter in `yara.compile()`
   - In CLI: Use `-d` option

2. **Override variables at scan time when needed**
   - In C: Use `yr_rules_define_*_variable()`
   - In Python: Use `externals` parameter in `rules.match()`
   - With scanner: Use `yr_scanner_define_*_variable()`

Sources: [docs/capi.rst:121-135](), [docs/yarapython.rst:109-120]()

## Summary

YARA provides a range of APIs and interfaces to suit different use cases:

- **C API**: For deep integration into C/C++ applications
- **Python API**: For scripting and integration with Python applications
- **Command-line Tools**: For direct use from the terminal
- **Module System**: For extending YARA's functionality

Each interface provides access to YARA's powerful pattern matching capabilities while catering to different integration needs and programming environments.

---

# Page: C API

# C API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/yara.c](cli/yara.c)
- [cli/yarac.c](cli/yarac.c)
- [docs/capi.rst](docs/capi.rst)
- [docs/commandline.rst](docs/commandline.rst)
- [docs/yarapython.rst](docs/yarapython.rst)
- [libyara/include/yara/rules.h](libyara/include/yara/rules.h)
- [libyara/libyara.c](libyara/libyara.c)
- [libyara/rules.c](libyara/rules.c)
- [yara.man](yara.man)

</details>



The C API provides programmatic access to YARA's functionality through the `libyara` library. It allows developers to integrate YARA's pattern matching capabilities directly into their C/C++ applications. This page documents the key components, usage patterns, and functions available in the YARA C API.

For information about using YARA from Python, see [Using YARA from Python](#7.2). For command-line usage, see [Running YARA from the command-line](#7.3).

## Library Lifecycle

Any application using the YARA C API must properly initialize and finalize the library.

### Initialization and Finalization

Before using any YARA functionality, the library must be initialized by calling `yr_initialize()`. When finished, `yr_finalize()` must be called to free resources.

```c
// Initialize YARA library
int result = yr_initialize();
if (result != ERROR_SUCCESS) {
    // Handle initialization error
}

// Use YARA here...

// Finalize when done
yr_finalize();
```

Important considerations:
- Only the main thread should call `yr_initialize()` and `yr_finalize()`
- Additional threads can use the library without any thread-specific initialization
- The library maintains an initialization count, so paired calls to initialize/finalize can be nested
- Initialization sets up memory management, threading, and cryptographic subsystems

Sources: [libyara/libyara.c:241-368]()

### Configuration Options

YARA allows configuring several runtime parameters using the `yr_set_configuration` family of functions:

```c
// Set maximum stack size (using the typed interface)
uint32_t stack_size = 32768;
yr_set_configuration_uint32(YR_CONFIG_STACK_SIZE, stack_size);

// Get configuration value
uint32_t current_max_strings;
yr_get_configuration_uint32(YR_CONFIG_MAX_STRINGS_PER_RULE, &current_max_strings);
```

Available configuration options:

| Option | Type | Description | Default |
|--------|------|-------------|---------|
| `YR_CONFIG_STACK_SIZE` | uint32_t | Stack size for scanning operations | 16384 |
| `YR_CONFIG_MAX_STRINGS_PER_RULE` | uint32_t | Maximum strings per rule | 10000 |
| `YR_CONFIG_MAX_MATCH_DATA` | uint32_t | Maximum data stored for matches | 512 |
| `YR_CONFIG_MAX_PROCESS_MEMORY_CHUNK` | uint64_t | Maximum chunk size when reading process memory | 1073741824 |

Sources: [libyara/libyara.c:395-548]()

## API Architecture

The following diagram illustrates the key components of the C API and their relationships.

```mermaid
flowchart TD
    subgraph "Application"
        App["Application Code"]
    end
    
    subgraph "YARA C API"
        LibInit["yr_initialize()
        yr_finalize()"]
        
        subgraph "Rules Management"
            Compiler["YR_COMPILER
            yr_compiler_create()
            yr_compiler_add_file()
            yr_compiler_add_string()"]
            
            Rules["YR_RULES
            yr_rules_load()
            yr_rules_save()
            yr_rules_destroy()"]
            
            ExtVars["External Variables
            yr_rules_define_integer_variable()
            yr_rules_define_string_variable()"]
        end
        
        subgraph "Scanning"
            Scanner["YR_SCANNER
            yr_scanner_create()
            yr_scanner_scan_mem()"]
            
            DirectScan["Direct Scanning
            yr_rules_scan_file()
            yr_rules_scan_mem()
            yr_rules_scan_proc()"]
            
            Callback["YR_CALLBACK_FUNC
            CALLBACK_MSG_*"]
        end
    end
    
    App --> LibInit
    App --> Compiler
    App --> Rules
    App --> Scanner
    App --> DirectScan
    
    Compiler --> Rules
    Rules --> Scanner
    Rules --> DirectScan
    Scanner --> Callback
    DirectScan --> Callback
    Rules --> ExtVars
```

Sources: [libyara/rules.c:44-324](), [docs/capi.rst:9-367]()

## Rules Compilation and Management

### Compiling Rules

Rules must be compiled before they can be used for scanning. The compilation process involves:

1. Creating a compiler with `yr_compiler_create()`
2. Adding rule sources with `yr_compiler_add_file()`, `yr_compiler_add_string()`, or `yr_compiler_add_fd()`
3. Handling any compilation errors via callbacks
4. Getting the compiled rules with `yr_compiler_get_rules()`

```c
YR_COMPILER* compiler;
YR_RULES* rules;

// Create compiler
if (yr_compiler_create(&compiler) != ERROR_SUCCESS)
    return ERROR_INSUFFICIENT_MEMORY;

// Set callback for error handling
yr_compiler_set_callback(compiler, error_callback, NULL);

// Add rules from file
FILE* rule_file = fopen("/path/to/rules.yar", "r");
if (yr_compiler_add_file(compiler, rule_file, NULL, "rule_file.yar") > 0) {
    // Compilation errors occurred
}
fclose(rule_file);

// Get compiled rules
if (yr_compiler_get_rules(compiler, &rules) != ERROR_SUCCESS) {
    // Handle error
}

// Clean up compiler
yr_compiler_destroy(compiler);

// Use the rules for scanning...

// Clean up rules when done
yr_rules_destroy(rules);
```

Sources: [docs/capi.rst:23-119]()

### Rule Compilation Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant Comp as YR_COMPILER
    participant Rules as YR_RULES
    
    App->>Comp: yr_compiler_create()
    Note over Comp: Compiler created
    
    App->>Comp: yr_compiler_set_callback()
    Note over Comp: Error callback set
    
    App->>Comp: yr_compiler_add_file() / yr_compiler_add_string()
    Note over Comp: Rules parsed and compiled
    
    alt Errors during compilation
        Comp-->>App: Error callback invoked
        App-->>App: Handle errors
    end
    
    App->>Comp: yr_compiler_get_rules()
    Comp->>Rules: Create rules structure
    Comp-->>App: Return YR_RULES pointer
    
    App->>Comp: yr_compiler_destroy()
    Note over Comp: Compiler destroyed
    
    App->>Rules: Use rules for scanning
    
    App->>Rules: yr_rules_destroy()
    Note over Rules: Rules destroyed
```

Sources: [docs/capi.rst:23-120](), [libyara/rules.c:326-388]()

### Saving and Loading Rules

Compiled rules can be saved to disk and loaded later to avoid recompilation:

```c
// Save compiled rules to file
yr_rules_save(rules, "compiled_rules.bin");

// Load compiled rules from file
YR_RULES* loaded_rules;
yr_rules_load("compiled_rules.bin", &loaded_rules);
```

For custom data streams, use `yr_rules_save_stream()` and `yr_rules_load_stream()`.

Sources: [libyara/rules.c:390-449](), [docs/capi.rst:138-196]()

### External Variables

Rules can use external variables whose values are defined at runtime:

```c
// Define variables at compilation time
yr_compiler_define_integer_variable(compiler, "my_var", 100);
yr_compiler_define_string_variable(compiler, "my_string", "value");
yr_compiler_define_boolean_variable(compiler, "my_bool", 1);

// Or define after compilation
yr_rules_define_integer_variable(rules, "my_var", 100);
yr_rules_define_string_variable(rules, "my_string", "value");
yr_rules_define_boolean_variable(rules, "my_bool", 1);
```

Sources: [libyara/rules.c:44-170](), [docs/capi.rst:121-136]()

## Scanning Operations

### Basic Scanning Methods

The C API provides several functions for scanning different targets:

```c
// Scan a file
yr_rules_scan_file(rules, "file.exe", flags, callback_func, user_data, timeout);

// Scan memory
yr_rules_scan_mem(rules, buffer, buffer_size, flags, callback_func, user_data, timeout);

// Scan a process
yr_rules_scan_proc(rules, process_id, flags, callback_func, user_data, timeout);

// Scan a file descriptor
yr_rules_scan_fd(rules, fd, flags, callback_func, user_data, timeout);
```

All scanning functions receive similar parameters:
- The compiled rules
- The scan target (file, memory, process ID, etc.)
- Flags controlling the scan behavior
- A callback function that receives notifications about matches
- User data passed to the callback
- A timeout in seconds (0 for no timeout)

Sources: [libyara/rules.c:172-324](), [docs/capi.rst:198-325]()

### Scanning Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant Rules as YR_RULES
    participant Scan as Scanner
    participant CB as Callback Function
    
    App->>Rules: yr_rules_scan_file(rules, file, flags, callback, user_data, timeout)
    Rules->>Scan: Create internal scanner
    
    loop For each rule
        Scan->>Scan: Process rule against target
        
        alt Rule matches
            Scan->>CB: CALLBACK_MSG_RULE_MATCHING
            CB-->>Scan: Return CALLBACK_CONTINUE or CALLBACK_ABORT
        else Rule doesn't match
            Scan->>CB: CALLBACK_MSG_RULE_NOT_MATCHING
            CB-->>Scan: Return CALLBACK_CONTINUE or CALLBACK_ABORT
        end
    end
    
    Scan->>CB: CALLBACK_MSG_SCAN_FINISHED
    CB-->>Scan: Return result
    Scan-->>Rules: Clean up scanner
    Rules-->>App: Return scan result
```

Sources: [libyara/rules.c:172-239](), [docs/capi.rst:198-325]()

### Scan Flags

The `flags` parameter for scanning functions controls aspects of the scanning process:

| Flag | Description |
|------|-------------|
| `SCAN_FLAGS_FAST_MODE` | Stop after first match for each string (faster but incomplete results) |
| `SCAN_FLAGS_REPORT_RULES_MATCHING` | Report matching rules to callback |
| `SCAN_FLAGS_REPORT_RULES_NOT_MATCHING` | Report non-matching rules to callback |
| `SCAN_FLAGS_PROCESS_MEMORY` | Used when scanning process memory |

By default, both matching and non-matching rules are reported.

Sources: [docs/capi.rst:295-320]()

### Callback Function

The callback function is invoked during scanning with information about matches:

```c
int callback_function(
    YR_SCAN_CONTEXT* context,
    int message,
    void* message_data,
    void* user_data)
{
    if (message == CALLBACK_MSG_RULE_MATCHING) {
        YR_RULE* rule = (YR_RULE*) message_data;
        // Process matching rule
    }
    return CALLBACK_CONTINUE;
}
```

Possible callback messages:
- `CALLBACK_MSG_RULE_MATCHING`: A rule matched
- `CALLBACK_MSG_RULE_NOT_MATCHING`: A rule didn't match
- `CALLBACK_MSG_SCAN_FINISHED`: Scanning finished
- `CALLBACK_MSG_IMPORT_MODULE`: A module is being imported
- `CALLBACK_MSG_MODULE_IMPORTED`: A module was imported
- `CALLBACK_MSG_TOO_MANY_MATCHES`: Too many matches for a string
- `CALLBACK_MSG_CONSOLE_LOG`: Log message from the console module

The callback function should return:
- `CALLBACK_CONTINUE`: Continue scanning
- `CALLBACK_ABORT`: Abort scanning with success status
- `CALLBACK_ERROR`: Abort scanning with error status

Sources: [docs/capi.rst:211-291](), [libyara/include/yara/rules.h:38-50]()

## Using the Scanner Interface

For more control over scanning, you can use the scanner interface:

```c
YR_SCANNER* scanner;

// Create scanner from rules
yr_scanner_create(rules, &scanner);

// Configure scanner
yr_scanner_set_callback(scanner, callback_function, user_data);
yr_scanner_set_timeout(scanner, timeout_seconds);
yr_scanner_set_flags(scanner, flags);

// Define variables specifically for this scan
yr_scanner_define_integer_variable(scanner, "var", 100);

// Perform scan
yr_scanner_scan_file(scanner, "file.bin");
// or
yr_scanner_scan_mem(scanner, buffer, size);
// or
yr_scanner_scan_proc(scanner, process_id);

// Clean up
yr_scanner_destroy(scanner);
```

The scanner provides a lightweight wrapper around rules that allows setting scan-specific configurations without affecting the underlying rules.

Sources: [docs/capi.rst:327-349]()

## Memory Management and Resources

```mermaid
flowchart TD
    subgraph "YARA Memory Management"
        Initialize["yr_initialize()"]
        Compiler["YR_COMPILER"]
        Rules["YR_RULES"]
        Scanner["YR_SCANNER"]
        Finalize["yr_finalize()"]
    end
    
    Initialize --> Compiler
    Initialize --> Rules
    Rules --> Scanner
    
    Compiler -- "yr_compiler_destroy()" --> Cleanup1["Resources freed"]
    Rules -- "yr_rules_destroy()" --> Cleanup2["Resources freed"]
    Scanner -- "yr_scanner_destroy()" --> Cleanup3["Resources freed"]
    
    Cleanup1 --> Finalize
    Cleanup2 --> Finalize
    Cleanup3 --> Finalize
```

Proper resource management is critical when using the YARA C API:

1. Create resources in this order: initialize → compiler → rules → scanner
2. Destroy resources in the reverse order: scanner → rules → compiler → finalize
3. Always check return codes from API functions
4. Never use resources after they've been destroyed

Sources: [libyara/rules.c:533-551](), [docs/capi.rst:9-21]()

## Iterating Rules and Matches

The C API provides macros for iterating through various YARA structures:

```c
// Iterate through all rules
YR_RULE* rule;
yr_rules_foreach(rules, rule) {
    // Process each rule
}

// Iterate through tags in a rule
const char* tag;
yr_rule_tags_foreach(rule, tag) {
    // Process each tag
}

// Iterate through metas in a rule
YR_META* meta;
yr_rule_metas_foreach(rule, meta) {
    // Process each metadata entry
}

// Iterate through strings in a rule
YR_STRING* string;
yr_rule_strings_foreach(rule, string) {
    // Process each string
}

// Iterate through matches for a string
YR_MATCH* match;
yr_string_matches_foreach(context, string, match) {
    // Process each match
}
```

Sources: [libyara/include/yara/rules.h:51-71](), [docs/capi.rst:724-791]()

## Complete Usage Example

Here's a complete example showing how to use the YARA C API:

```c
#include <stdio.h>
#include <yara.h>

int callback(
    YR_SCAN_CONTEXT* context,
    int message,
    void* message_data,
    void* user_data)
{
    if (message == CALLBACK_MSG_RULE_MATCHING) {
        YR_RULE* rule = (YR_RULE*) message_data;
        printf("Rule matched: %s\n", rule->identifier);
        
        YR_META* meta;
        yr_rule_metas_foreach(rule, meta) {
            printf("  Meta: %s = ", meta->identifier);
            if (meta->type == META_TYPE_STRING)
                printf("%s\n", meta->string);
            else if (meta->type == META_TYPE_INTEGER)
                printf("%d\n", meta->integer);
            else if (meta->type == META_TYPE_BOOLEAN)
                printf("%s\n", meta->integer ? "true" : "false");
        }
        
        YR_STRING* string;
        yr_rule_strings_foreach(rule, string) {
            YR_MATCH* match;
            yr_string_matches_foreach(context, string, match) {
                printf("  String \"%s\" matched at: %llx\n", 
                       string->identifier, 
                       match->offset);
            }
        }
    }
    return CALLBACK_CONTINUE;
}

int main(int argc, char* argv[])
{
    YR_COMPILER* compiler = NULL;
    YR_RULES* rules = NULL;
    int result;
    
    // Initialize YARA
    if ((result = yr_initialize()) != ERROR_SUCCESS) {
        fprintf(stderr, "Failed to initialize YARA\n");
        return 1;
    }
    
    // Create compiler
    if ((result = yr_compiler_create(&compiler)) != ERROR_SUCCESS) {
        fprintf(stderr, "Failed to create compiler\n");
        yr_finalize();
        return 1;
    }
    
    // Add rule
    const char* rule_str = "rule example { \
        strings: \
            $a = \"hello\" \
        condition: \
            $a \
    }";
    
    if (yr_compiler_add_string(compiler, rule_str, NULL) > 0) {
        fprintf(stderr, "Failed to compile rule\n");
        yr_compiler_destroy(compiler);
        yr_finalize();
        return 1;
    }
    
    // Get compiled rules
    if ((result = yr_compiler_get_rules(compiler, &rules)) != ERROR_SUCCESS) {
        fprintf(stderr, "Failed to get rules\n");
        yr_compiler_destroy(compiler);
        yr_finalize();
        return 1;
    }
    
    // Destroy compiler as it's no longer needed
    yr_compiler_destroy(compiler);
    
    // Scan a file
    if (argc > 1) {
        result = yr_rules_scan_file(
            rules, 
            argv[1], 
            SCAN_FLAGS_REPORT_RULES_MATCHING, 
            callback, 
            NULL, 
            0);
            
        if (result != ERROR_SUCCESS) {
            fprintf(stderr, "Scan failed with error: %d\n", result);
        }
    }
    
    // Clean up
    yr_rules_destroy(rules);
    yr_finalize();
    
    return 0;
}
```

Sources: [docs/capi.rst:499-826]()

## API Reference

The following table summarizes the key data structures in the YARA C API:

| Structure | Description |
|-----------|-------------|
| `YR_COMPILER` | Compiles rules from source into binary form |
| `YR_RULES` | Represents a set of compiled rules |
| `YR_SCANNER` | Wraps rules with scan-specific configurations |
| `YR_RULE` | Represents a single rule |
| `YR_STRING` | Represents a string pattern in a rule |
| `YR_META` | Represents metadata in a rule |
| `YR_MATCH` | Represents a match found during scanning |
| `YR_STREAM` | Interface for custom I/O operations |

The most commonly used functions are:

| Function | Description |
|----------|-------------|
| `yr_initialize()` | Initialize the YARA library |
| `yr_finalize()` | Finalize the YARA library |
| `yr_compiler_create()` | Create a compiler |
| `yr_compiler_destroy()` | Destroy a compiler |
| `yr_compiler_add_file()` | Add rule file to compilation |
| `yr_compiler_add_string()` | Add rule string to compilation |
| `yr_compiler_get_rules()` | Get compiled rules |
| `yr_rules_scan_file()` | Scan a file |
| `yr_rules_scan_mem()` | Scan memory buffer |
| `yr_rules_scan_proc()` | Scan a process |
| `yr_rules_destroy()` | Destroy rules |
| `yr_scanner_create()` | Create a scanner |
| `yr_scanner_scan_file()` | Scan a file using a scanner |
| `yr_scanner_destroy()` | Destroy a scanner |

Sources: [docs/capi.rst:353-826](), [libyara/include/yara/rules.h:1-155]()

---

# Page: Command Line Tools

# Command Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/yara.c](cli/yara.c)
- [cli/yarac.c](cli/yarac.c)
- [docs/Makefile](docs/Makefile)
- [docs/capi.rst](docs/capi.rst)
- [docs/commandline.rst](docs/commandline.rst)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [docs/modules.rst](docs/modules.rst)
- [docs/writingmodules.rst](docs/writingmodules.rst)
- [docs/writingrules.rst](docs/writingrules.rst)
- [docs/yarapython.rst](docs/yarapython.rst)
- [yara.man](yara.man)

</details>



This page explains the two primary command-line utilities provided with YARA: `yara` for scanning files with rules, and `yarac` for compiling rules. These tools allow you to use YARA's pattern matching capabilities directly from the command line without writing any code. For information about using YARA through its programming APIs, see [C API](#7.1) and [Using YARA from Python](#7.3).

## Overview of Command Line Tools

YARA provides two main command-line tools:

```mermaid
flowchart TD
    subgraph "YARA Command Line Tools"
        yara["yara\nScanning Tool"]
        yarac["yarac\nRule Compiler"]
        
        rules["Rules File\n(Source Format)"]
        compiled["Compiled Rules\n(.yarac)"]
        targets["Target Files\nDirectories\nProcesses"]
        results["Results\n(Matches)"]
        
        rules -- "Compilation" --> yarac
        yarac -- "Generates" --> compiled
        rules -- "Direct Use" --> yara
        compiled -- "Load with -C" --> yara
        targets -- "Scan" --> yara
        yara -- "Generate" --> results
    end
```

Sources: [cli/yara.c](). [cli/yarac.c](). [docs/commandline.rst:3-41]().

## The `yara` Command

The `yara` command is the primary scanning tool that applies YARA rules to files, directories, or processes.

### Basic Usage

```
yara [OPTIONS] RULES_FILE TARGET
yara [OPTIONS] RULES_FILE_1 RULES_FILE_2 ... TARGET
yara [OPTIONS] NAMESPACE:RULES_FILE ... TARGET
yara [OPTIONS] -C COMPILED_RULES_FILE TARGET
```

Where:
- `RULES_FILE` is a file containing YARA rules in source format
- `TARGET` is a file, directory, or process ID to scan
- `NAMESPACE` is an optional namespace for the rules
- `-C` flag indicates that the rules file contains compiled rules

Sources: [docs/commandline.rst:9-41](). [cli/yara.c:170-174]().

### Command-Line Options

The `yara` command accepts numerous options that control its behavior:

#### Input/Output Options
| Option | Description |
|--------|-------------|
| `-C, --compiled-rules` | RULES_FILE contains rules already compiled with yarac |
| `-c, --count` | Print only number of matches |
| `-m, --print-meta` | Print metadata associated with the rule |
| `-s, --print-strings` | Print matching strings found in the file |
| `-L, --print-string-length` | Print length of matching strings |
| `-X, --print-xor-key` | Print xor key and plaintext of matched strings |
| `-g, --print-tags` | Print tags associated with the rule |
| `-e, --print-namespace` | Print namespace associated with the rule |
| `-D, --print-module-data` | Print module data |
| `-M, --module-names` | Show module names |
| `-S, --print-stats` | Print rules' statistics |
| `-n, --negate` | Print only not satisfied rules (negate) |

#### Scanning Options
| Option | Description |
|--------|-------------|
| `-r, --recursive` | Recursively search directories |
| `-f, --fast-scan` | Fast matching mode (first occurrence only) |
| `-p N, --threads=N` | Use N threads to scan a directory |
| `-l N, --max-rules=N` | Abort scanning after matching N rules |
| `-a N, --timeout=N` | Abort scanning after N seconds |
| `-k N, --stack-size=N` | Set maximum stack size to N slots |
| `-z N, --skip-larger=N` | Skip files larger than N bytes when scanning directories |
| `-N, --no-follow-symlinks` | Do not follow symlinks when scanning |
| `--max-process-memory-chunk=N` | Set maximum chunk size when reading process memory |
| `--scan-list` | Scan files listed in a file, one per line |

#### Rule Definition Options
| Option | Description |
|--------|-------------|
| `-d VAR=VALUE, --define=VAR=VALUE` | Define external variable |
| `-t TAG, --tag=TAG` | Print only rules tagged as TAG |
| `-i ID, --identifier=ID` | Print only rules named ID |
| `-x MODULE=FILE, --module-data=MODULE=FILE` | Pass file's content as extra data to module |
| `--atom-quality-table=FILE` | Path to atom quality table |

#### Warning and Error Handling
| Option | Description |
|--------|-------------|
| `-w, --no-warnings` | Disable warnings |
| `--fail-on-warnings` | Treat warnings as errors |
| `-E, --strict-escape` | Warn on unknown escape sequences |
| `-q, --disable-console-logs` | Disable printing console log messages |

#### Other Options
| Option | Description |
|--------|-------------|
| `-h, --help` | Show help message |
| `-v, --version` | Show version information |

Sources: [cli/yara.c:172-379](). [docs/commandline.rst:48-184](). [yara.man:15-125]().

### Workflow Diagram

The following diagram illustrates the workflow when using the `yara` command:

```mermaid
flowchart TB
    subgraph "Scanning Process"
        input["Input\n- Rules files\n- Target files/dirs/PIDs\n- Command-line options"]
        init["Initialize YARA\nLoad and parse rules"]
        scan["Scan target files/memory"]
        match["Match evaluation\nRules against content"]
        output["Output results\nBased on command-line options"]
        
        input --> init
        init --> scan
        scan --> match
        match --> output
    end

    subgraph "Multi-threading" 
        dir["Directory scanning"]
        queue["File queue"]
        thread1["Worker thread 1"]
        thread2["Worker thread 2"]
        threadN["Worker thread N"]
        
        dir --> queue
        queue --> thread1
        queue --> thread2
        queue --> threadN
        
        thread1 --> match
        thread2 --> match
        threadN --> match
    end
```

Sources: [cli/yara.c:386-472](). [cli/yara.c:474-794]().

## The `yarac` Command

The `yarac` tool compiles YARA rules into a binary format that can be loaded more quickly by the `yara` command.

### Basic Usage

```
yarac [OPTIONS] [NAMESPACE:]SOURCE_FILE... OUTPUT_FILE
```

Where:
- `SOURCE_FILE` is a file containing YARA rules in source form
- `OUTPUT_FILE` is the destination for the compiled rules
- `NAMESPACE` is an optional namespace for the rules

Sources: [cli/yarac.c:77-78](). [cli/yarac.c:174-301]().

### Command-Line Options

The `yarac` command accepts the following options:

| Option | Description |
|--------|-------------|
| `-d VAR=VALUE, --define=VAR=VALUE` | Define external variable |
| `-w, --no-warnings` | Disable warnings |
| `--fail-on-warnings` | Treat warnings as errors |
| `-E, --strict-escape` | Warn on unknown escape sequences |
| `--max-strings-per-rule=N` | Set maximum number of strings per rule (default=10000) |
| `--atom-quality-table=FILE` | Path to atom quality table |
| `-h, --help` | Show help message |
| `-v, --version` | Show version information |

Sources: [cli/yarac.c:77-128](). [docs/commandline.rst:14-22]().

### Compilation Process

```mermaid
flowchart LR
    source["Source Rules\n(.yar files)"] --> compiler["yarac\nCompiler"]
    compiler --> compiled["Compiled Rules\n(.yarac file)"]
    
    subgraph "Compilation Steps"
        lexer["Lexical Analysis"]
        parser["Parsing"]
        atoms["Atom Extraction"]
        code["Code Generation"]
        
        lexer --> parser
        parser --> atoms
        atoms --> code
    end
    
    source --> lexer
    code --> compiled
```

Sources: [cli/yarac.c:216-257](). [docs/writingrules.rst:85-108]().

## Common Usage Examples

### Scanning a Single File

```bash
# Scan a file with rules
yara /path/to/rules.yar suspicious_file.exe

# Scan with compiled rules
yarac /path/to/rules.yar compiled_rules.yarac
yara -C compiled_rules.yarac suspicious_file.exe
```

### Scanning Directories

```bash
# Scan all files in a directory
yara /path/to/rules.yar /path/to/directory

# Scan recursively
yara -r /path/to/rules.yar /path/to/directory

# Scan with multiple threads
yara -r -p 4 /path/to/rules.yar /path/to/directory
```

### Filtering Rules and Output

```bash
# Use only rules with specific tags
yara -t Trojan -t Backdoor rules.yar suspicious_file.exe

# Use only rules with specific identifiers
yara -i Rule1 -i Rule2 rules.yar suspicious_file.exe

# Show matching strings
yara -s rules.yar suspicious_file.exe

# Show metadata
yara -m rules.yar suspicious_file.exe
```

### Using External Variables

```bash
# Define external variables
yara -d filename="test.exe" -d filetype=1 rules.yar suspicious_file.exe
```

### Module Data

```bash
# Pass data to a module
yara -x cuckoo=cuckoo_report.json rules.yar suspicious_file.exe
```

Sources: [docs/commandline.rst:187-210](). [yara.man:126-176]().

## Performance Considerations

- Use compiled rules (`yarac`) for faster loading of large rule sets
- Use multiple threads (`-p`) when scanning directories with many files
- Use fast scanning mode (`-f`) when you only need to know if a rule matches, not all occurrences
- Use the `--skip-larger` option to avoid scanning very large files that might be time-consuming
- Set appropriate timeout (`-a`) to prevent runaway scans
- Adjust stack size (`-k`) for complex rules that might cause stack overflows

Sources: [cli/yara.c:162-167](). [docs/commandline.rst:72-169]().

## Command Line Tools in the YARA Architecture

```mermaid
flowchart TD
    subgraph "User Interfaces"
        cli["Command Line Tools\n(yara, yarac)"]
        py["Python API\n(yara-python)"]
        c["C API\n(libyara.h)"]
    end
    
    subgraph "YARA Core"
        compiler["Compiler\n(parser.c, lexer.c)"]
        scanner["Scanner\n(scanner.c)"]
        rules["Rules Management\n(rules.c)"]
        re["Regexp Engine\n(re.c)"]
    end
    
    subgraph "Module System"
        modules["Module Interface"]
        pe["PE Module"]
        elf["ELF Module"]
        hash["Hash Module"]
        other["Other Modules..."]
    end
    
    cli --> compiler
    cli --> scanner
    cli --> rules
    py --> rules
    c --> rules
    
    compiler --> rules
    scanner --> re
    scanner --> rules
    
    rules --> modules
    modules --> pe
    modules --> elf
    modules --> hash
    modules --> other
```

Sources: [README.md:39-41](). [docs/capi.rst:5-8](). [docs/index.rst:33-44]().

---

# Page: Build and Configuration

# Build and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [docs/conf.py](docs/conf.py)
- [docs/gettingstarted.rst](docs/gettingstarted.rst)
- [libyara/include/yara/libyara.h](libyara/include/yara/libyara.h)
- [libyara/modules/module_list](libyara/modules/module_list)
- [windows/vs2015/libyara/libyara.vcxproj](windows/vs2015/libyara/libyara.vcxproj)
- [windows/vs2017/NuGet.Config](windows/vs2017/NuGet.Config)
- [windows/vs2017/libyara/libyara.vcxproj](windows/vs2017/libyara/libyara.vcxproj)
- [windows/vs2017/libyara/packages.config](windows/vs2017/libyara/packages.config)

</details>



This document explains how to build YARA from source code and configure its various features. It covers build processes for different platforms, configuration options, and module system configuration.

## Overview of YARA's Build System

YARA uses different build systems depending on the platform:

1. **Unix/Linux/macOS**: Uses the GNU Autotools system (automake, autoconf, libtool)
2. **Windows**: Uses Visual Studio project files or package managers

The following diagram shows the high-level build architecture:

```mermaid
flowchart TD
    subgraph "Source Code"
        SRC["YARA Source Code"]
    end

    subgraph "Build Systems"
        AUTO["GNU Autotools<br>configure.ac, Makefile.am"]
        VS["Visual Studio Projects<br>windows/vs2015, windows/vs2017"]
        PKG["Package Managers<br>vcpkg, Scoop, Chocolatey"]
    end

    subgraph "Build Products"
        LIB["libyara Library"]
        TOOLS["Command-line Tools<br>yara, yarac"]
        TESTS["Test Suite"]
    end

    SRC --> AUTO
    SRC --> VS
    SRC --> PKG
    
    AUTO --> LIB
    AUTO --> TOOLS
    AUTO --> TESTS
    
    VS --> LIB
    VS --> TOOLS
    
    PKG --> LIB
    PKG --> TOOLS
```

Sources: [configure.ac](), [Makefile.am](), [docs/gettingstarted.rst]()

## Building on Unix/Linux/macOS

### Prerequisites

Before building YARA, make sure you have the following tools installed:

| Requirement | Purpose | Installation (Debian/Ubuntu) |
|-------------|---------|------------------------------|
| automake    | Build automation | `apt-get install automake` |
| libtool     | Library tools | `apt-get install libtool` |
| make        | Build utility | `apt-get install make` |
| gcc         | C compiler | `apt-get install gcc` |
| pkg-config  | Package configuration | `apt-get install pkg-config` |
| flex, bison | Parser generators (for source modifications) | `apt-get install flex bison` |

Sources: [docs/gettingstarted.rst:18-26]()

### Basic Build Process

The standard build process involves these steps:

```
tar -zxf yara-4.5.0.tar.gz
cd yara-4.5.0
./bootstrap.sh
./configure
make
sudo make install
```

To validate the build, run the test suite:

```
make check
```

Sources: [docs/gettingstarted.rst:14-37]()

### Configuration Options

YARA provides many configuration options that can be passed to the `./configure` script. The following diagram shows the main categories:

```mermaid
flowchart TD
    CONFIG["./configure Options"]
    
    subgraph "Module Enablement"
        MODS["Optional Modules"]
        CUCKOO["--enable-cuckoo<br>Cuckoo sandbox support"]
        MAGIC["--enable-magic<br>Magic database support"]
        MACHO["--enable-macho<br>Mach-O file support"]
        DEX["--enable-dex<br>DEX file support"]
        DOTNET["--enable/disable-dotnet<br>DotNet support (enabled by default)"]
        PBTEST["--enable-pb-tests<br>Protobuf test module"]
    end
    
    subgraph "Build Type"
        BT["Build Configuration"]
        DEBUG["--enable-debug<br>Debug symbols"]
        PROF["--enable-profiling<br>Rule profiling"]
        GCOV["--enable-gcov<br>Code coverage"]
        OPT["--disable-optimization<br>Disable compiler optimizations"]
        SANS["--enable-address-sanitizer<br>Address Sanitization"]
        UBS["--enable-undefined-behaviour-sanitizer<br>UB Sanitization"]
    end
    
    subgraph "Process Scanning"
        PROC["Process Scanning"]
        DPROC["--disable-proc-scan<br>Disable process scanning"]
    end
    
    subgraph "Memory Allocators"
        MEM["Memory Allocators"]
        JEMALLOC["--with-jemalloc<br>Use jemalloc"]
        TCMALLOC["--with-tcmalloc<br>Use tcmalloc"]
        MIMALLOC["--with-mimalloc<br>Use mimalloc"]
    end

    CONFIG --> MODS
    CONFIG --> BT
    CONFIG --> PROC
    CONFIG --> MEM
    
    MODS --> CUCKOO
    MODS --> MAGIC
    MODS --> MACHO
    MODS --> DEX
    MODS --> DOTNET
    MODS --> PBTEST
    
    BT --> DEBUG
    BT --> PROF
    BT --> GCOV
    BT --> OPT
    BT --> SANS
    BT --> UBS

    PROC --> DPROC
    
    MEM --> JEMALLOC
    MEM --> TCMALLOC
    MEM --> MIMALLOC
```

Sources: [configure.ac:39-271]()

### Module System Configuration

YARA has a modular architecture that allows enabling or disabling specific file format support and functionalities. The following table lists the available modules and their configuration options:

| Module | Configuration Option | Functionality | Dependencies |
|--------|---------------------|---------------|--------------|
| cuckoo | `--enable-cuckoo` | Cuckoo sandbox integration | Jansson library |
| magic | `--enable-magic` | File type identification | libmagic library |
| macho | `--enable-macho` | Mach-O file format support | None |
| dex | `--enable-dex` | Android DEX file support | None |
| dotnet | `--disable-dotnet` | .NET format support (enabled by default) | None |
| hash | Auto-enabled with OpenSSL | Cryptographic hash functions | OpenSSL or OS-specific crypto API |
| pb_tests | `--enable-pb-tests` | Protobuf tests | protobuf-c compiler and library |

The modules are conditionally compiled based on these configuration options:

```mermaid
flowchart TD
    subgraph "Module System"
        CORE["YARA Core"]
        MODS["Module Interface<br>libyara/modules.c"]
    end
    
    subgraph "Default Modules"
        DEF["Always Enabled"]
        ELF["ELF Module<br>libyara/modules/elf/elf.c"]
        MATH["Math Module<br>libyara/modules/math/math.c"]
        TIME["Time Module<br>libyara/modules/time/time.c"]
        PE["PE Module<br>libyara/modules/pe/pe.c"]
        CONSOLE["Console Module<br>libyara/modules/console/console.c"]
        STRING["String Module<br>libyara/modules/string/string.c"]
    end
    
    subgraph "Optional Modules"
        OPT["Conditionally Compiled"]
        CUCKOO["Cuckoo Module<br>libyara/modules/cuckoo/cuckoo.c"]
        MAGIC["Magic Module<br>libyara/modules/magic/magic.c"]
        HASH["Hash Module<br>libyara/modules/hash/hash.c"]
        DOTNET["DotNet Module<br>libyara/modules/dotnet/dotnet.c"]
        MACHO["Macho Module<br>libyara/modules/macho/macho.c"]
        DEX["DEX Module<br>libyara/modules/dex/dex.c"]
        PBTEST["PB Tests Module<br>libyara/modules/pb_tests/pb_tests.c"]
    end
    
    CORE --> MODS
    MODS --> DEF
    MODS --> OPT
    
    DEF --> ELF
    DEF --> MATH
    DEF --> TIME
    DEF --> PE
    DEF --> CONSOLE
    DEF --> STRING
    
    OPT --> CUCKOO
    OPT --> MAGIC
    OPT --> HASH
    OPT --> DOTNET
    OPT --> MACHO
    OPT --> DEX
    OPT --> PBTEST
```

Sources: [libyara/modules/module_list](), [Makefile.am:86-128](), [configure.ac:148-194]()

## Building on Windows

### Using Visual Studio

YARA includes project files for Visual Studio 2015 and 2017 in the `windows/vs2015` and `windows/vs2017` directories. To build YARA using Visual Studio:

1. Open the solution file (`.sln`) in the corresponding directory
2. Select the desired configuration (Debug/Release) and platform (x86/x64)
3. Build the solution

The Visual Studio projects use NuGet to manage dependencies such as OpenSSL and Jansson. The NuGet configuration is specified in `windows/vs2017/NuGet.Config`.

Sources: [windows/vs2015/libyara/libyara.vcxproj](), [windows/vs2017/libyara/libyara.vcxproj](), [windows/vs2017/NuGet.Config]()

### Using Package Managers

Alternative methods to install YARA on Windows include:

1. **vcpkg**: 
   ```
   git clone https://github.com/microsoft/vcpkg.git
   cd vcpkg
   .\bootstrap-vcpkg.bat
   .\vcpkg integrate install
   vcpkg install yara
   ```

2. **Scoop**: `scoop install yara`

3. **Chocolatey**: `choco install yara`

4. **Pre-compiled binaries**: Download from the [GitHub releases page](https://github.com/VirusTotal/yara/releases/latest)

Sources: [docs/gettingstarted.rst:79-105]()

## Advanced Configuration Options

### Configuring Process Scanning

YARA can scan processes in memory, but the implementation is platform-specific. The build system automatically selects the appropriate process scanning implementation based on the detected platform:

```mermaid
flowchart TD
    subgraph "Process Scanning"
        PROC["proc.c<br>Platform-independent interface"]
        
        subgraph "Platform-specific Implementations"
            WIN["windows.c<br>Windows implementation"]
            LINUX["linux.c<br>Linux implementation"]
            FREEBSD["freebsd.c<br>FreeBSD implementation"]
            OPENBSD["openbsd.c<br>OpenBSD implementation"]
            MACH["mach.c<br>macOS implementation"]
            NONE["none.c<br>Null implementation"]
        end
    end
    
    PROC --> WIN
    PROC --> LINUX
    PROC --> FREEBSD
    PROC --> OPENBSD
    PROC --> MACH
    PROC --> NONE
```

The process scanning can be disabled using the `--disable-proc-scan` option, which will use the null implementation.

Sources: [configure.ac:39-84](), [Makefile.am:254-276]()

### Crypto Configuration

YARA uses OpenSSL for cryptographic operations, but can fall back to platform-specific cryptographic APIs if OpenSSL is not available:

```mermaid
flowchart TD
    subgraph "Crypto Configuration"
        CHECK["Check for OpenSSL"]
        OPENSSL["OpenSSL Available"]
        NO_OPENSSL["OpenSSL Not Available"]
        
        subgraph "Alternative APIs"
            WINCRYPT["Windows Crypto API"]
            MACOS["macOS Common Crypto API"]
            NO_CRYPTO["No Crypto Functions"]
        end
        
        subgraph "Features"
            HASH_MOD["Hash Module Enabled"]
            AUTH_MOD["Authenticode Module Enabled"]
            PE_FEATURES["Advanced PE Features"]
        end
    end
    
    CHECK --> OPENSSL
    CHECK --> NO_OPENSSL
    
    OPENSSL --> HASH_MOD
    OPENSSL --> AUTH_MOD
    OPENSSL --> PE_FEATURES
    
    NO_OPENSSL --> WINCRYPT
    NO_OPENSSL --> MACOS
    NO_OPENSSL --> NO_CRYPTO
    
    WINCRYPT --> HASH_MOD
    MACOS --> HASH_MOD
    NO_CRYPTO -.-> NO_HASH["Hash Module Disabled"]
```

You can explicitly require OpenSSL with the `--with-crypto` option.

Sources: [configure.ac:282-364]()

## Build Configurations for Different Platforms

The following diagram shows the platform-specific build configurations and preprocessor definitions:

```mermaid
flowchart TD
    subgraph "Platform Detection"
        HOST["Host Platform Detection<br>AC_CANONICAL_HOST"]
    end
    
    subgraph "Platform-specific Configuration"
        WIN["Windows<br>CFLAGS += -DUSE_WINDOWS_PROC"]
        LINUX["Linux<br>CFLAGS += -DUSE_LINUX_PROC"]
        FREEBSD["FreeBSD<br>CFLAGS += -DUSE_FREEBSD_PROC"]
        OPENBSD["OpenBSD<br>CFLAGS += -DUSE_OPENBSD_PROC"]
        MACOS["macOS<br>CFLAGS += -DUSE_MACH_PROC"]
        OTHER["Other Platforms<br>CFLAGS += -DUSE_NO_PROC"]
    end
    
    HOST --> WIN
    HOST --> LINUX
    HOST --> FREEBSD
    HOST --> OPENBSD
    HOST --> MACOS
    HOST --> OTHER
```

Sources: [configure.ac:39-84]()

## Testing

YARA includes a comprehensive test suite that can be run with the `make check` command. The tests are defined in the `Makefile.am` file and include:

| Test | Purpose |
|------|---------|
| test-arena | Tests the arena allocator |
| test-alignment | Tests memory alignment issues |
| test-atoms | Tests atom extraction |
| test-api | Tests the C API |
| test-rules | Tests rule compilation and matching |
| test-pe | Tests the PE module |
| test-elf | Tests the ELF module |
| test-version | Tests version information |
| test-bitmask | Tests bitmask operations |
| test-math | Tests the math module |
| test-stack | Tests the stack implementation |
| test-re-split | Tests regex splitting |
| test-async | Tests asynchronous scanning |
| test-string | Tests string operations |

Additional module-specific tests are run if the corresponding modules are enabled.

Sources: [Makefile.am:306-405](), [.github/workflows/build.yml]()

## Version Information

YARA version information is defined in `libyara/include/yara/libyara.h`:

```c
#define YR_MAJOR_VERSION 4
#define YR_MINOR_VERSION 5
#define YR_MICRO_VERSION 2
```

The version is used in various places, including the `configure.ac` file and documentation.

Sources: [libyara/include/yara/libyara.h:35-37](), [configure.ac:1](), [docs/conf.py:54-56]()

## Common Configuration Scenarios

Here are some common build configurations:

### Basic Build with Default Options

```
./configure
make
sudo make install
```

### Build with All Optional Modules

```
./configure --enable-cuckoo --enable-magic --enable-macho --enable-dex
make
sudo make install
```

### Debug Build with Address Sanitizer

```
./configure --enable-debug --enable-address-sanitizer
make
```

### Build for Production with Profiling

```
./configure --enable-profiling --disable-debug
make
```

Sources: [.github/workflows/build.yml:14-15](), [docs/gettingstarted.rst:28-60]()

---

# Page: Unix/Linux Build

# Unix/Linux Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [docs/conf.py](docs/conf.py)
- [docs/gettingstarted.rst](docs/gettingstarted.rst)
- [libyara/include/yara/libyara.h](libyara/include/yara/libyara.h)
- [libyara/modules/module_list](libyara/modules/module_list)

</details>



This document provides comprehensive instructions for building YARA on Unix/Linux systems from source code. For building on Windows systems, see [Windows Build](#8.2).

## Overview

YARA uses the GNU Build System (autotools) for its build process on Unix/Linux platforms. This document covers:

- Required dependencies and prerequisites
- Basic build steps
- Available configuration options
- Module system and how to enable specific modules
- Troubleshooting common build issues

## Build Process Diagram

```mermaid
flowchart TD
    subgraph "Prerequisites"
        A["Install Build Tools<br>and Dependencies"]
    end
    
    subgraph "Source Preparation"
        B["Download Source<br>Code"]
        C["Run bootstrap.sh"]
    end
    
    subgraph "Configuration"
        D["Run configure<br>with desired options"]
        E["Module Selection"]
    end
    
    subgraph "Compilation"
        F["Run make"]
        G["Run make check<br>(test suite)"]
    end
    
    subgraph "Installation"
        H["Run make install"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    
    classDef main font-weight:bold;
    class C,D,F,H main;
```

Sources: [configure.ac:1-406](), [Makefile.am:1-379](), [docs/gettingstarted.rst:10-33]()

## Prerequisites

Before building YARA, you need to install the following dependencies:

| Dependency | Purpose | Package Name (Debian/Ubuntu) |
|------------|---------|------------------------------|
| automake   | Build system | automake |
| libtool    | Build system | libtool |
| make       | Build system | make |
| gcc        | Compiler | gcc |
| pkg-config | Dependency management | pkg-config |
| OpenSSL    | Cryptographic features | libssl-dev |

For Debian/Ubuntu users, you can install these dependencies with:

```bash
sudo apt-get install automake libtool make gcc pkg-config libssl-dev
```

If you plan to modify the source code, you'll also need:

```bash
sudo apt-get install flex bison
```

Sources: [docs/gettingstarted.rst:18-26]()

## Basic Build Process

The basic steps to build and install YARA are:

1. Download and extract the source code
2. Run the bootstrap script
3. Configure the build
4. Compile the code
5. Install the binaries

Here's the complete process:

```bash
tar -zxf yara-4.5.2.tar.gz
cd yara-4.5.2
./bootstrap.sh
./configure
make
sudo make install
```

To verify the build was successful, run the test suite:

```bash
make check
```

Sources: [docs/gettingstarted.rst:28-37](), [libyara/include/yara/libyara.h:35-37]()

## Module System Architecture

YARA's functionality can be extended through modules. These modules are compiled conditionally based on your configuration options.

```mermaid
flowchart TD
    subgraph "Core Modules (Always Enabled)"
        PE["PE Module<br>(pe.c)"]
        ELF["ELF Module<br>(elf.c)"]
        MATH["Math Module<br>(math.c)"]
        TIME["Time Module<br>(time.c)"]
        CONSOLE["Console Module<br>(console.c)"]
        STRING["String Module<br>(string.c)"]
    end
    
    subgraph "Optional Modules"
        DOTNET["DotNet Module<br>(enabled by default)"]
        CUCKOO["Cuckoo Module<br>(--enable-cuckoo)"]
        MAGIC["Magic Module<br>(--enable-magic)"]
        HASH["Hash Module<br>(requires OpenSSL)"]
        MACHO["Macho Module<br>(--enable-macho)"]
        DEX["Dex Module<br>(--enable-dex)"]
    end
    
    subgraph "Dependencies"
        OPENSSL["OpenSSL<br>(libssl-dev)"]
        JANSSON["Jansson<br>(libjansson-dev)"]
        LIBMAGIC["libmagic<br>(libmagic-dev)"]
        PROTOBUF["Protobuf<br>(for pb_tests)"]
    end
    
    OPENSSL --> HASH
    JANSSON --> CUCKOO
    LIBMAGIC --> MAGIC
    PROTOBUF --> PBTESTS["PB Tests Module<br>(--enable-pb-tests)"]
```

Sources: [libyara/modules/module_list:1-35](), [Makefile.am:86-136](), [configure.ac:148-208]()

## Configuration Options

YARA offers a variety of configuration options to customize your build. The basic syntax is:

```bash
./configure [OPTIONS]
```

### Enabling Modules

By default, YARA includes these modules: tests, pe, elf, math, time, console, string, and dotnet. Other modules need to be enabled explicitly:

| Module | Configure Option | Required Dependency |
|--------|-----------------|---------------------|
| cuckoo | `--enable-cuckoo` | libjansson-dev |
| magic | `--enable-magic` | libmagic-dev |
| macho | `--enable-macho` | none |
| dex | `--enable-dex` | none |
| pb_tests | `--enable-pb-tests` | protobuf-c-compiler, libprotobuf-c-dev |

Example of enabling modules:

```bash
./configure --enable-cuckoo --enable-magic
```

Sources: [configure.ac:148-208](), [Makefile.am:86-136](), [docs/gettingstarted.rst:47-60]()

### Debug and Performance Options

| Option | Purpose |
|--------|---------|
| `--enable-debug` | Compile with debugging symbols |
| `--enable-profiling` | Enable rules profiling support |
| `--enable-gcov` | Enable code coverage tracking |
| `--disable-optimization` | Disable compiler optimizations |
| `--enable-address-sanitizer` | Compile with address sanitizer |
| `--enable-undefined-behaviour-sanitizer` | Compile with undefined behavior sanitizer |

Sources: [configure.ac:101-131](), [Makefile.am:32-60]()

### Memory Allocator Options

YARA can be built with alternative memory allocators for debugging or performance:

| Option | Purpose |
|--------|---------|
| `--with-jemalloc` | Use jemalloc for debugging heap issues |
| `--with-tcmalloc` | Use tcmalloc as the default allocator |
| `--with-mimalloc` | Use mimalloc as the default allocator |

Sources: [configure.ac:231-271]()

### Process Scanning Options

Process scanning is enabled by default for all supported platforms. You can disable it with:

```bash
./configure --disable-proc-scan
```

Sources: [configure.ac:40-84]()

## Platform-Specific Configurations

YARA automatically detects your platform and configures process scanning accordingly:

```mermaid
flowchart TD
    OS["Operating System<br>Detection"] --> Decision
    
    Decision{Platform?} -->|"Darwin<br>(macOS)"| MACH["USE_MACH_PROC<br>-DUSE_MACH_PROC"]
    Decision -->|"Windows<br>(MinGW/MSYS/Cygwin)"| WIN["USE_WINDOWS_PROC<br>-DUSE_WINDOWS_PROC"]
    Decision -->|"Linux/NetBSD/<br>DragonFly/kFreeBSD"| LINUX["USE_LINUX_PROC<br>-DUSE_LINUX_PROC"]
    Decision -->|"FreeBSD"| FREEBSD["USE_FREEBSD_PROC<br>-DUSE_FREEBSD_PROC"]
    Decision -->|"OpenBSD"| OPENBSD["USE_OPENBSD_PROC<br>-DUSE_OPENBSD_PROC"]
    Decision -->|"Other"| NONE["USE_NO_PROC<br>-DUSE_NO_PROC"]
    
    MACH --> COMPILE["Compile with<br>platform-specific code"]
    WIN --> COMPILE
    LINUX --> COMPILE
    FREEBSD --> COMPILE
    OPENBSD --> COMPILE
    NONE --> COMPILE
```

Sources: [configure.ac:40-84](), [Makefile.am:254-276]()

## OpenSSL Integration

YARA uses OpenSSL for cryptographic features. If OpenSSL is not found, certain features will be disabled:

1. The crypto-related functionality in the PE module will be disabled
2. The Hash module may use alternative implementations (Windows CryptoAPI or MacOS Common Crypto API) if available

To enforce OpenSSL dependency (fails if not found):

```bash
./configure --with-crypto
```

Sources: [configure.ac:282-364](), [docs/gettingstarted.rst:39-45]()

## Common Build Issues and Solutions

### Library Loading Issues

If after installation you get an error like:

```
yara: error while loading shared libraries: libyara.so.2: cannot open shared object file: No such file or directory
```

This means the loader cannot find the YARA library. To fix this:

```bash
sudo sh -c 'echo "/usr/local/lib" >> /etc/ld.so.conf'
sudo ldconfig
```

On newer Ubuntu releases (22.04 LTS and later), only the second command is needed:

```bash
sudo ldconfig
```

Sources: [docs/gettingstarted.rst:146-162]()

### Missing Dependencies

If `configure` fails with an error about missing dependencies, make sure you've installed all required packages. For module-specific dependencies:

| Module | Required Package |
|--------|-----------------|
| cuckoo | libjansson-dev |
| magic | libmagic-dev |
| crypto features | libssl-dev |
| pb_tests | protobuf-compiler, protobuf-c-compiler, libprotobuf-c-dev |

Sources: [configure.ac:148-208](), [docs/gettingstarted.rst:61-77]()

## Continuous Integration Testing

YARA's codebase is routinely tested on various Unix/Linux platforms through GitHub Actions workflows. The standard build tests include:

- Multiple configurations with different module combinations
- Debug and address sanitizer builds
- macOS builds
- Big-endian architecture builds (s390x)

This ensures YARA builds correctly across a variety of Unix/Linux environments.

Sources: [.github/workflows/build.yml:1-130]()

## Conclusion

Following the steps in this guide should result in a successful YARA build on Unix/Linux systems. For more advanced use cases, refer to the individual module documentation pages or check the output of `./configure --help` for all available options.

---

# Page: Windows Build

# Windows Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [docs/conf.py](docs/conf.py)
- [docs/gettingstarted.rst](docs/gettingstarted.rst)
- [libyara/include/yara/libyara.h](libyara/include/yara/libyara.h)
- [libyara/modules/module_list](libyara/modules/module_list)
- [windows/vs2015/libyara/libyara.vcxproj](windows/vs2015/libyara/libyara.vcxproj)
- [windows/vs2017/NuGet.Config](windows/vs2017/NuGet.Config)
- [windows/vs2017/libyara/libyara.vcxproj](windows/vs2017/libyara/libyara.vcxproj)
- [windows/vs2017/libyara/packages.config](windows/vs2017/libyara/packages.config)

</details>



This document details the process of building YARA on Windows platforms using Visual Studio. For information about building YARA on Unix/Linux systems, see [Unix/Linux Build](#8.1).

## Overview

YARA provides Visual Studio project files for building on Windows. These files are set up to compile the core YARA library and its command-line tools with support for various modules and functionality.

## Prerequisites

To build YARA on Windows, you need:

1. **Visual Studio**:
   - Visual Studio 2015 or 2017 (preferred)
   - Later versions should work but may require project upgrades

2. **NuGet Package Manager** (included with Visual Studio)

3. **Dependencies** (managed via NuGet):
   - Jansson (JSON library)
   - OpenSSL (Cryptographic library)

## Build System Architecture

```mermaid
graph TD
    VS["Visual Studio<br>IDE"] --> |"Build Process"| Solution["YARA VS Solution<br>(windows/vs*)"]
    Solution --> LibYARA["libyara<br>Static Library"]
    Solution --> CLI["Command Line Tools<br>(yara.exe, yarac.exe)"]
    
    subgraph "Dependencies"
        NuGet["NuGet Package Manager"] --> Jansson["Jansson<br>JSON Library"]
        NuGet --> OpenSSL["OpenSSL<br>Crypto Library"]
        WinAPI["Windows API<br>Libraries"]
    end
    
    Jansson --> LibYARA
    OpenSSL --> LibYARA
    WinAPI --> LibYARA
    LibYARA --> CLI
```

Sources: [windows/vs2015/libyara/libyara.vcxproj](), [windows/vs2017/libyara/libyara.vcxproj](), [windows/vs2017/NuGet.Config]()

## Solution Structure

The YARA repository contains Visual Studio solutions in the `windows` directory:

- `windows/vs2015/` - Visual Studio 2015 solution
- `windows/vs2017/` - Visual Studio 2017 solution

Each solution contains projects for:
- `libyara` - The core YARA library
- `yara` - The command-line scanner
- `yarac` - The rule compiler

## Module System

YARA's modular architecture allows for specific functionality to be included or excluded from the build. The Visual Studio projects are pre-configured with a set of modules:

```mermaid
graph TD
    LibYARA["libyara Library"] --> CoreModules["Core Modules"]
    LibYARA --> OptionalModules["Optional Modules"]
    
    subgraph "Core Modules"
        PE["PE Module"]
        ELF["ELF Module"]
        Math["Math Module"]
        Time["Time Module"]
        Console["Console Module"]
        String["String Module"]
        Tests["Tests Module"]
    end
    
    subgraph "Optional Modules"
        DotNet["DotNet Module<br>(DOTNET_MODULE)"]
        Cuckoo["Cuckoo Module<br>(CUCKOO_MODULE)<br>Requires Jansson"]
        Magic["Magic Module<br>(MAGIC_MODULE)"]
        Hash["Hash Module<br>(HASH_MODULE)<br>Requires OpenSSL"]
        Macho["Macho Module<br>(MACHO_MODULE)"]
        Dex["Dex Module<br>(DEX_MODULE)"]
    end
```

Sources: [libyara/modules/module_list](), [windows/vs2015/libyara/libyara.vcxproj](), [windows/vs2017/libyara/libyara.vcxproj]()

## Step-by-Step Build Process

```mermaid
flowchart LR
    Start["Start Build"] --> Clone["Clone Repository"]
    Clone --> OpenSolution["Open Visual Studio Solution"]
    OpenSolution --> RestorePackages["Restore NuGet Packages"]
    RestorePackages --> SelectConfig["Select Configuration<br>(Debug/Release, x86/x64)"]
    SelectConfig --> BuildSolution["Build Solution"]
    BuildSolution --> Output["Output Files:<br>libyara.lib, yara.exe, yarac.exe"]
```

1. **Clone the Repository**:
   ```
   git clone https://github.com/VirusTotal/yara.git
   cd yara
   ```

2. **Open the Solution**:
   - For Visual Studio 2015: Open `windows/vs2015/yara.sln`
   - For Visual Studio 2017: Open `windows/vs2017/yara.sln`

3. **Restore NuGet Packages**:
   - Visual Studio should automatically prompt to restore packages
   - If not, right-click on the solution and select "Restore NuGet Packages"

4. **Select Build Configuration**:
   - Choose platform: Win32 (x86) or x64
   - Choose configuration: Debug or Release

5. **Build the Solution**:
   - Press F7 or select Build > Build Solution

6. **Locate Output Files**:
   - The compiled binaries will be in the corresponding configuration folder:
     - `windows/vs2015/Release/` or `windows/vs2015/Debug/`
     - `windows/vs2017/Release/` or `windows/vs2017/Debug/`

Sources: [windows/vs2015/libyara/libyara.vcxproj](), [windows/vs2017/libyara/libyara.vcxproj](), [windows/vs2017/NuGet.Config](), [windows/vs2017/libyara/packages.config]()

## Build Configuration Details

### Project Settings

The Visual Studio projects are pre-configured with the following settings:

| Setting | Description |
|---------|-------------|
| Configuration Type | Static Library (.lib) for libyara |
| Platform Toolset | v140 (VS2015) or v141 (VS2017) |
| Output Name | libyara32 (x86) or libyara64 (x64) |
| Character Set | Unicode (x64 only) |

### Preprocessor Definitions

The following preprocessor definitions are included in the build:

| Definition | Purpose |
|------------|---------|
| `_CRT_SECURE_NO_WARNINGS` | Suppresses CRT security warnings |
| `CUCKOO_MODULE` | Enables Cuckoo module |
| `HASH_MODULE` | Enables Hash module |
| `DOTNET_MODULE` | Enables .NET module |
| `HAVE_LIBCRYPTO` | Enables OpenSSL features |
| `USE_WINDOWS_PROC` | Enables Windows process scanning |
| `YR_BUILDING_STATIC_LIB` | Configures for static library build |
| `BUCKETS_128` | TLSH configuration parameter |
| `CHECKSUM_1B` | TLSH configuration parameter |

### Include Directories

- `..\..\..\libyara`
- `..\..\..\libyara\include`
- `..\..\..\`
- `..\packages\YARA.Jansson.x64.1.1.0\include`
- `..\packages\YARA.OpenSSL.x64.1.1.1\include`

### Library Dependencies

- **For all builds**:
  - jansson.lib
  - libcrypto.lib
  - advapi32.lib

- **Additional for x64 builds**:
  - crypt32.lib
  - ws2_32.lib

Sources: [windows/vs2015/libyara/libyara.vcxproj](), [windows/vs2017/libyara/libyara.vcxproj]()

## Common Issues and Solutions

### NuGet Package Restoration Failures

If NuGet package restoration fails:

1. Check your internet connection
2. Manually configure the NuGet package sources:
   - YARA.OpenSSL: https://ci.appveyor.com/nuget/openssl-oaib8n7lvvtp
   - YARA.Jansson: https://ci.appveyor.com/nuget/jansson-41we82mn284d

### Compilation or Linking Errors

1. Ensure all NuGet packages are properly restored
2. Verify you're using a compatible Visual Studio version
3. Check that the Windows SDK is installed
4. For x64 builds, ensure crypt32.lib and ws2_32.lib are available

## Customizing the Build

### Enabling or Disabling Modules

To enable or disable modules:

1. Right-click the libyara project and select Properties
2. Navigate to C/C++ > Preprocessor
3. Modify the Preprocessor Definitions to add or remove module defines:
   - `CUCKOO_MODULE` - Cuckoo module
   - `MAGIC_MODULE` - Magic module 
   - `MACHO_MODULE` - Macho module
   - `DEX_MODULE` - Dex module

### Adding Custom Code

To add custom code or modules:

1. Add your source files to the libyara project
2. Update include paths if necessary
3. If adding a new module, follow the pattern in [libyara/modules/module_list]()

## Using the Built Binaries

After building YARA, you can:

1. **Use the command-line tools**:
   - `yara.exe` - Scan files with YARA rules
   - `yarac.exe` - Compile YARA rules

2. **Use the library in your own projects**:
   - Include the `libyara.lib` file in your project
   - Add the YARA include directories
   - Include the YARA headers: `#include <yara.h>`
   - Initialize YARA with `yr_initialize()` and clean up with `yr_finalize()`

Sources: [libyara/include/yara/libyara.h]()

## Version Information

The current version information for YARA can be found in [libyara/include/yara/libyara.h]():

```
#define YR_MAJOR_VERSION 4
#define YR_MINOR_VERSION 5
#define YR_MICRO_VERSION 2
```

Sources: [libyara/include/yara/libyara.h:35-37]()

## Conclusion

Building YARA on Windows using Visual Studio is straightforward with the provided project files. The build process handles dependencies through NuGet and produces both the YARA library and command-line tools. By following this guide, you should be able to successfully build YARA on Windows and customize it to your needs.

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [docs/conf.py](docs/conf.py)
- [docs/gettingstarted.rst](docs/gettingstarted.rst)
- [libyara/include/yara/libyara.h](libyara/include/yara/libyara.h)
- [libyara/include/yara/strutils.h](libyara/include/yara/strutils.h)
- [libyara/modules/module_list](libyara/modules/module_list)
- [libyara/strutils.c](libyara/strutils.c)

</details>



This page documents the configuration options available in YARA, covering both build-time options (when compiling from source) and runtime options (through the YARA API). These options allow you to customize YARA's behavior, performance characteristics, and feature set.

## Runtime Configuration Options

YARA provides several runtime configuration options that can be modified through the C API. These settings control various aspects of YARA's execution behavior and resource usage.

### Available Runtime Options

The available runtime configuration options are defined in [libyara/include/yara/libyara.h:70-79]():

```
typedef enum _YR_CONFIG_NAME
{
  YR_CONFIG_STACK_SIZE,
  YR_CONFIG_MAX_STRINGS_PER_RULE,
  YR_CONFIG_MAX_MATCH_DATA,
  YR_CONFIG_MAX_PROCESS_MEMORY_CHUNK,

  YR_CONFIG_LAST  // End-of-enum marker, not a configuration
} YR_CONFIG_NAME;
```

Each option has a default value defined in the same file:

| Option | Type | Default Value | Description |
|--------|------|---------------|-------------|
| `YR_CONFIG_STACK_SIZE` | uint32_t | 16384 | Size of the stack used during pattern matching |
| `YR_CONFIG_MAX_STRINGS_PER_RULE` | uint32_t | 10000 | Maximum number of strings allowed in a single rule |
| `YR_CONFIG_MAX_MATCH_DATA` | uint32_t | 512 | Maximum amount of data associated with a string match |
| `YR_CONFIG_MAX_PROCESS_MEMORY_CHUNK` | uint64_t | 1073741824 (1GB) | Maximum size of memory chunk scanned at once when scanning processes |

Sources: [libyara/include/yara/libyara.h:81-84]()

### Setting and Getting Configuration Values

You can modify these options using the following API functions:

```c
// For 32-bit unsigned integer values
int yr_set_configuration_uint32(YR_CONFIG_NAME name, uint32_t value);

// For 64-bit unsigned integer values
int yr_set_configuration_uint64(YR_CONFIG_NAME name, uint64_t value);

// Generic function that takes a pointer
int yr_set_configuration(YR_CONFIG_NAME name, void* value);
```

Similarly, you can retrieve current configuration values with these functions:

```c
int yr_get_configuration_uint32(YR_CONFIG_NAME name, uint32_t* value);
int yr_get_configuration_uint64(YR_CONFIG_NAME name, uint64_t* value);
int yr_get_configuration(YR_CONFIG_NAME name, void* value);
```

Sources: [libyara/include/yara/libyara.h:90-96]()

## Runtime Configuration System

The following diagram illustrates how the runtime configuration system is structured:

```mermaid
graph TD
    subgraph "Configuration Interface"
        API["YARA C API"] --> SetFunctions["yr_set_configuration_*()"]
        API --> GetFunctions["yr_get_configuration_*()"]
    end
    
    subgraph "Configuration Parameters"
        SetFunctions --> ConfigOptions["YR_CONFIG_NAME enum"]
        GetFunctions --> ConfigOptions
        
        ConfigOptions --> StackSize["YR_CONFIG_STACK_SIZE<br>Default: 16384"]
        ConfigOptions --> MaxStrings["YR_CONFIG_MAX_STRINGS_PER_RULE<br>Default: 10000"]
        ConfigOptions --> MaxMatchData["YR_CONFIG_MAX_MATCH_DATA<br>Default: 512"]
        ConfigOptions --> MaxMemChunk["YR_CONFIG_MAX_PROCESS_MEMORY_CHUNK<br>Default: 1073741824"]
    end
    
    subgraph "Application Components"
        StackSize --> Scanner["Scanner execution"]
        MaxStrings --> Compiler["Rule compiler"]
        MaxMatchData --> MatchReporting["Match data reporting"]
        MaxMemChunk --> ProcessScanner["Process memory scanner"]
    end
```

Sources: [libyara/include/yara/libyara.h:70-96]()

## Build-Time Configuration Options

YARA provides numerous build-time configuration options through its `configure` script that allow you to customize which features are included in your YARA build.

### Module Options

One of the primary customization areas is enabling or disabling specific YARA modules. The following diagram shows the module system and how build options affect it:

```mermaid
graph TD
    subgraph "Build Configuration"
        ConfigureScript["./configure script"] --> ModuleOptions["Module Build Options"]
    end
    
    subgraph "Module System"
        ModuleOptions --> CoreModules["Core Modules<br>(Always Included)"]
        ModuleOptions --> OptionalModules["Optional Modules<br>(Configurable)"]
        
        CoreModules --> PE["PE Module<br>pe.c"]
        CoreModules --> ELF["ELF Module<br>elf.c"]
        CoreModules --> Math["Math Module<br>math.c"]
        CoreModules --> Time["Time Module<br>time.c"]
        CoreModules --> String["String Module<br>string.c"]
        CoreModules --> Console["Console Module<br>console.c"]
        
        OptionalModules --> DotNet["DotNet Module<br>--disable-dotnet"]
        OptionalModules --> Cuckoo["Cuckoo Module<br>--enable-cuckoo"]
        OptionalModules --> Magic["Magic Module<br>--enable-magic"]
        OptionalModules --> Macho["Macho Module<br>--enable-macho"]
        OptionalModules --> Dex["DEX Module<br>--enable-dex"]
        OptionalModules --> Hash["Hash Module<br>(OpenSSL dependent)"]
        OptionalModules --> PBTests["Protobuf Tests<br>--enable-pb-tests"]
    end
    
    subgraph "Module Registration System"
        ModuleList["libyara/modules/module_list"] --> ModuleRegistration["MODULE() macro<br>Registration at compile time"]
        ModuleRegistration --> YaraModules["Available modules<br>at runtime"]
    end
```

Sources: [libyara/modules/module_list:1-35](), [Makefile.am:86-136](), [configure.ac:148-208]()

### Available Module Options

The following table lists the available module configuration options:

| Module | Configure Option | Default | Required Dependencies |
|--------|-----------------|---------|------------------------|
| dotnet | `--disable-dotnet` | Enabled | None |
| cuckoo | `--enable-cuckoo` | Disabled | Jansson JSON library |
| magic | `--enable-magic` | Disabled | libmagic |
| hash | (auto-enabled with OpenSSL) | Depends on OpenSSL | OpenSSL |
| macho | `--enable-macho` | Disabled | None |
| dex | `--enable-dex` | Disabled | None |
| pb_tests | `--enable-pb-tests` | Disabled | protobuf-c, protoc |

Sources: [configure.ac:148-208](), [Makefile.am:101-136]()

### Process Scanning Options

YARA supports scanning running processes, with platform-specific implementations:

```sh
# Disable process scanning completely
./configure --disable-proc-scan
```

By default, YARA selects the appropriate implementation for your platform:

| Platform | Implementation | Define |
|----------|---------------|--------|
| Windows | Windows API | `USE_WINDOWS_PROC` |
| Linux/NetBSD/DragonFly/kFreeBSD | Linux /proc | `USE_LINUX_PROC` |
| FreeBSD | FreeBSD procfs | `USE_FREEBSD_PROC` |
| OpenBSD | OpenBSD procfs | `USE_OPENBSD_PROC` |
| Mac OS X | Mach API | `USE_MACH_PROC` |
| Other platforms | None | `USE_NO_PROC` |

Sources: [configure.ac:40-84](), [Makefile.am:254-276]()

### Debug and Development Options

Options for debugging and development purposes:

| Option | Description |
|--------|-------------|
| `--enable-debug` | Compile with debug symbols (`-g`) |
| `--enable-gcov` | Enable code coverage analysis (`-ftest-coverage -fprofile-arcs`) |
| `--disable-optimization` | Disable compiler optimizations (`-O0` instead of `-O3`) |
| `--enable-address-sanitizer` | Compile with AddressSanitizer (`-fsanitize=address`) |
| `--enable-undefined-behaviour-sanitizer` | Compile with UBSan (`-fsanitize=undefined`) |
| `--enable-profiling` | Enable rules profiling support (`-DYR_PROFILING_ENABLED`) |
| `--with-debug-verbose=NUM` | Set verbosity level for runtime debugging |

Sources: [configure.ac:101-146](), [Makefile.am:32-60]()

### Memory Allocator Options

YARA allows you to select alternative memory allocators for improved performance or debugging:

| Option | Description |
|--------|-------------|
| `--with-jemalloc` | Use jemalloc for memory allocation |
| `--with-tcmalloc` | Use Google's tcmalloc |
| `--with-mimalloc` | Use Microsoft's mimalloc |

Note: These options are mutually exclusive - you can only select one allocator.

Sources: [configure.ac:231-271]()

### OpenSSL Integration

YARA can use OpenSSL for cryptographic functions:

```sh
# Force use of OpenSSL
./configure --with-crypto

# Explicitly disable OpenSSL
./configure --without-crypto
```

If OpenSSL is not available, YARA will check for platform-specific alternatives (Windows CryptoAPI or MacOS Common Crypto API) for the hash module.

Sources: [configure.ac:282-364]()

## Build Configuration System Architecture

The following diagram illustrates how the build configuration system works:

```mermaid
graph TD
    subgraph "Build System Components"
        ConfigureAC["configure.ac"]
        ConfigureAC --> AutoconfMacros["Autoconf Macros<br>AC_ARG_ENABLE, AC_ARG_WITH"]
        AutoconfMacros --> Conditionals["AM_CONDITIONAL<br>Build conditionals"]
        
        ConfigScript["./configure script<br>(generated)"]
        ConfigureAC --> ConfigScript
        
        MakefileAM["Makefile.am"] --> ConditionalBlocks["Conditional blocks<br>if MODULE...endif"]
        Conditionals --> MakefileAM
        
        ConfigScript --> BuildOptions["User-specified<br>Build Options"]
        BuildOptions --> CFLAGS["CFLAGS<br>Compiler flags and defines"]
        BuildOptions --> ModuleSelection["Module selection"]
        
        CFLAGS --> Compiler["Compiler (gcc/clang)"]
        ModuleSelection --> ModuleList["libyara/modules/module_list"]
        ModuleList --> Preprocessor["C Preprocessor<br>#ifdef MODULE_*"]
    end
    
    subgraph "Resulting Binary Components"
        Compiler --> YaraExecutable["YARA Executable<br>(yara, yarac)"]
        Compiler --> LibYARA["YARA Library<br>(libyara.so/libyara.dll)"]
        
        ModuleSystem["Module System<br>(modules.c)"] --> CompiledModules["Compiled Module Code"]
        Preprocessor --> ModuleSystem
        CompiledModules --> LibYARA
    end
```

Sources: [configure.ac:1-406](), [Makefile.am:1-425]()

## How Configuration Affects YARA's Runtime Behavior

The configuration options impact various aspects of YARA's functionality:

1. **Module availability**: Determines which YARA modules are available for use in rules
   
2. **Memory usage**: 
   - `YR_CONFIG_STACK_SIZE` affects memory used during rule matching
   - `YR_CONFIG_MAX_PROCESS_MEMORY_CHUNK` limits how much memory is processed at once
   
3. **Performance**:
   - Custom memory allocators can improve performance
   - Compiler optimizations affect execution speed
   
4. **Resource limits**:
   - `YR_CONFIG_MAX_STRINGS_PER_RULE` prevents excessive resource usage
   - `YR_CONFIG_MAX_MATCH_DATA` limits memory used for match data

5. **Platform support**:
   - Process scanning capabilities depend on platform-specific implementations
   - Crypto functionality adapts based on available libraries

## Conclusion

YARA offers a flexible configuration system that allows you to tailor both build-time and runtime behavior to your specific needs. Build-time options primarily control which modules and features are included in your YARA build, while runtime options allow fine-tuning of resource usage and performance characteristics.