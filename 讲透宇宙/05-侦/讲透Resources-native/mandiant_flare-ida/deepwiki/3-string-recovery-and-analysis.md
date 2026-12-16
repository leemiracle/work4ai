<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-ida · page 3 String Recovery and Analysis · fetched 2026-11-16 -->

# String Recovery and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [decompiler_scripts/find_get_proc_address.py](decompiler_scripts/find_get_proc_address.py)
- [decompiler_scripts/stack_strings_helper.py](decompiler_scripts/stack_strings_helper.py)
- [plugins/stackstrings_plugin.py](plugins/stackstrings_plugin.py)
- [python/flare/ironstrings/README.md](python/flare/ironstrings/README.md)
- [python/flare/ironstrings/ironstrings.py](python/flare/ironstrings/ironstrings.py)
- [python/flare/ironstrings/strings.py](python/flare/ironstrings/strings.py)
- [python/flare/stackstrings.py](python/flare/stackstrings.py)

</details>



This document covers the string recovery and analysis capabilities within the FLARE IDA toolkit. These tools are designed to identify and recover obfuscated strings that are constructed dynamically during malware execution, including stackstrings built character-by-character on the stack and strings constructed in global memory.

The string recovery systems complement static string analysis by using emulation and code analysis to reveal strings that would otherwise remain hidden. For information about shellcode hash analysis, see [Shellcode Analysis](#2). For code emulation infrastructure used by these tools, see [Code Emulation and Preparation](#5).

## System Architecture

The string recovery functionality is implemented through three primary approaches, each targeting different aspects of dynamic string construction:

### String Recovery Architecture Overview

```mermaid
graph TB
    subgraph "Analysis Targets"
        MALWARE["Malware Samples"]
        STACK_OBF["Stack-based Obfuscation"] 
        GLOBAL_OBF["Global Memory Strings"]
        DECOMPILER["Hex-Rays Pseudocode"]
    end
    
    subgraph "String Recovery Systems"
        IRONSTRINGS["ironstrings.py<br/>Emulation-based Recovery"]
        STACKSTRINGS["stackstrings.py<br/>Vivisect-based Analysis"]
        DECOMPILER_HELPER["stack_strings_helper.py<br/>Decompiler Enhancement"]
    end
    
    subgraph "Emulation Engines"
        FLARE_EMU["flare-emu Framework"]
        UNICORN["Unicorn Engine"]
        VIVISECT["Vivisect Emulator"]
    end
    
    subgraph "Output & Annotation"
        IDA_COMMENTS["IDA Comments"]
        CONSOLE_OUTPUT["Console Listings"]
        ENHANCED_PSEUDO["Enhanced Pseudocode"]
    end
    
    MALWARE --> IRONSTRINGS
    STACK_OBF --> STACKSTRINGS
    GLOBAL_OBF --> IRONSTRINGS
    DECOMPILER --> DECOMPILER_HELPER
    
    IRONSTRINGS --> FLARE_EMU
    FLARE_EMU --> UNICORN
    STACKSTRINGS --> VIVISECT
    
    IRONSTRINGS --> IDA_COMMENTS
    IRONSTRINGS --> CONSOLE_OUTPUT
    STACKSTRINGS --> IDA_COMMENTS
    STACKSTRINGS --> CONSOLE_OUTPUT
    DECOMPILER_HELPER --> ENHANCED_PSEUDO
```

Sources: [python/flare/ironstrings/ironstrings.py:1-614](), [python/flare/stackstrings.py:1-311](), [decompiler_scripts/stack_strings_helper.py:1-141]()

## Core String Recovery Methods

The toolkit implements three distinct approaches to string recovery, each optimized for different scenarios and emulation engines:

| Method | Engine | Target | Scope |
|--------|--------|--------|-------|
| IronStrings | flare-emu + Unicorn | Stack & Global Strings | All functions or selected |
| StackStrings | Vivisect | Stack Strings | Function-level analysis |
| Decompiler Helper | Direct AST | Pseudocode Enhancement | Interactive decompiler |

### IronStrings Emulation Workflow

```mermaid
graph TD
    subgraph "Function Analysis Loop"
        FUNC_START["Function Start"]
        SETUP_EMU["Setup EmuHelper<br/>Initialize userData"]
        PATH_ITERATION["iterateAllPaths()<br/>MAX_CODE_PATHS=10"]
    end
    
    subgraph "Emulation Hooks"
        INSTR_HOOK["instr_hook()<br/>Before each instruction"]
        MEM_HOOK["hook_mem_write()<br/>Memory write tracking"]
        CALL_HOOK["call_hook()<br/>Function call detection"]
    end
    
    subgraph "String Extraction"
        BB_END_CHECK["Basic Block End?<br/>MIN_MEM_WRITE_COUNT=5"]
        UPDATE_STACK["update_stackstrings()<br/>Extract from stack memory"]
        UPDATE_GLOBAL["update_globalstrings()<br/>Extract from global memory"]
        STRING_CONSOLIDATION["consolidate()<br/>Merge adjacent ranges"]
    end
    
    subgraph "Output Generation"
        COMMENT_STRINGS["Add IDA Comments<br/>COMMENT_STACKSTRINGS=True"]
        PRINT_RESULTS["Print Console Output<br/>Function/Written/Offset/String"]
    end
    
    FUNC_START --> SETUP_EMU
    SETUP_EMU --> PATH_ITERATION
    PATH_ITERATION --> INSTR_HOOK
    PATH_ITERATION --> MEM_HOOK
    PATH_ITERATION --> CALL_HOOK
    
    INSTR_HOOK --> BB_END_CHECK
    BB_END_CHECK --> UPDATE_STACK
    BB_END_CHECK --> UPDATE_GLOBAL
    MEM_HOOK --> STRING_CONSOLIDATION
    CALL_HOOK --> UPDATE_STACK
    CALL_HOOK --> UPDATE_GLOBAL
    
    UPDATE_STACK --> COMMENT_STRINGS
    UPDATE_GLOBAL --> COMMENT_STRINGS
    UPDATE_STACK --> PRINT_RESULTS
    UPDATE_GLOBAL --> PRINT_RESULTS
```

Sources: [python/flare/ironstrings/ironstrings.py:92-220](), [python/flare/ironstrings/ironstrings.py:222-291]()

## String Extraction and Processing

The string recovery systems share common string extraction and processing logic, implemented through specialized data structures and algorithms:

### String Data Structures

The systems use structured representations to track recovered strings and their metadata:

```mermaid
graph LR
    subgraph "IronStrings Data Model"
        STACKSTRING["StackString namedtuple<br/>fva, pc, s, offset, written_at"]
        USERDATA["userData dict<br/>stackstrings[], globalstrings[]<br/>mem_writes{}, writelog{}"]
    end
    
    subgraph "StackStrings Data Model"  
        STRINGACC["StringAccumulator<br/>stringDict{}, stackDict{}"]
        WRITELOGENTRY["Write Log Entry<br/>(eip, va, bytes)"]
    end
    
    subgraph "Common String Processing"
        EXTRACT_ASCII["extract_ascii_strings()<br/>ASCII_RE_4 pattern"]
        EXTRACT_UNICODE["extract_unicode_strings()<br/>UNICODE_RE_4 pattern"]
        STRING_NAMEDTUPLE["String namedtuple<br/>s, offset"]
    end
    
    STACKSTRING --> EXTRACT_ASCII
    STACKSTRING --> EXTRACT_UNICODE
    STRINGACC --> WRITELOGENTRY
    WRITELOGENTRY --> EXTRACT_ASCII
    WRITELOGENTRY --> EXTRACT_UNICODE
    EXTRACT_ASCII --> STRING_NAMEDTUPLE
    EXTRACT_UNICODE --> STRING_NAMEDTUPLE
```

Sources: [python/flare/ironstrings/ironstrings.py:76-89](), [python/flare/stackstrings.py:116-144](), [python/flare/ironstrings/strings.py:16-82]()

## Plugin Integration

The string recovery tools integrate with IDA Pro through both direct script execution and plugin interfaces:

### Plugin Architecture

```mermaid
graph TB
    subgraph "IDA Pro Plugin System"
        PLUGIN_ENTRY["PLUGIN_ENTRY()<br/>stackstrings_plugin_t"]
        PLUGIN_CLASS["stackstrings_plugin_t<br/>flags=PLUGIN_KEEP"]
        MENU_INTEGRATION["IDA Menu Integration<br/>Alt-0 hotkey"]
    end
    
    subgraph "Core Implementation"
        STACKSTRINGS_MAIN["flare.stackstrings.main()<br/>Python 2 only"]
        VIVISECT_ANALYSIS["Vivisect Emulation<br/>stack_track_visitor()"]
    end
    
    subgraph "Decompiler Integration"
        HEXRAYS_CALLBACK["hexrays_callback<br/>hxe_populating_popup"]
        ACTION_HANDLER["stack_strings_ah_t<br/>Action Handler"]
        CTREE_VISITOR["char_converter_visitor_t<br/>AST Transformation"]
    end
    
    PLUGIN_ENTRY --> PLUGIN_CLASS
    PLUGIN_CLASS --> MENU_INTEGRATION
    MENU_INTEGRATION --> STACKSTRINGS_MAIN
    STACKSTRINGS_MAIN --> VIVISECT_ANALYSIS
    
    HEXRAYS_CALLBACK --> ACTION_HANDLER
    ACTION_HANDLER --> CTREE_VISITOR
```

Sources: [plugins/stackstrings_plugin.py:53-87](), [decompiler_scripts/stack_strings_helper.py:72-98]()

## Configuration and Customization

The string recovery systems provide extensive configuration options to tune analysis behavior:

### Configuration Parameters

| System | Parameter | Default | Purpose |
|--------|-----------|---------|---------|
| IronStrings | `MAX_CODE_PATHS` | 10 | Maximum paths through each function |
| IronStrings | `MIN_MEM_WRITE_COUNT` | 5 | Minimum writes to trigger extraction |
| IronStrings | `MAX_INSTR_REP` | 0x100 | Maximum instruction repetitions |
| IronStrings | `MAX_STACK_SIZE` | 0x10000 | Maximum stack frame size |
| IronStrings | `COMMENT_STACKSTRINGS` | True | Add IDA comments for strings |
| StackStrings | `uselocalagg` | User prompt | Use local vs global aggregation |

The systems also support runtime configuration through user prompts and command-line options, allowing analysts to adjust behavior based on the specific malware sample being analyzed.

Sources: [python/flare/ironstrings/ironstrings.py:37-74](), [python/flare/stackstrings.py:280-286]()

---

