<!-- source: DeepWiki mcp.deepwiki.com · repo VirusTotal/yara · page 3 Rule Scanning and Execution · fetched 2026-11-16 -->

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

