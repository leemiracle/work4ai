<!-- source: DeepWiki mcp.deepwiki.com · repo VirusTotal/yara · page 1 YARA Overview · fetched 2026-11-16 -->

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

