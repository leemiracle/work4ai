<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/drmemory · page 8 Configuration and Customization · fetched 2026-11-16 -->

# Configuration and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/callstack.c](common/callstack.c)
- [common/callstack.h](common/callstack.h)
- [drmemory/options.c](drmemory/options.c)
- [drmemory/options.h](drmemory/options.h)
- [drmemory/optionsx.h](drmemory/optionsx.h)
- [drmemory/report.c](drmemory/report.c)
- [drmemory/suppress-default.win.txt](drmemory/suppress-default.win.txt)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/app_suite/default-suppressions.txt](tests/app_suite/default-suppressions.txt)
- [tests/app_suite/ntuser_tests_win.cpp](tests/app_suite/ntuser_tests_win.cpp)
- [tests/app_suite/pdh_win.cpp](tests/app_suite/pdh_win.cpp)
- [tests/gdi.suppress](tests/gdi.suppress)

</details>



This document covers how to configure and customize Dr. Memory's behavior through command-line options, suppression files, and other configuration mechanisms. It explains the option system, suppression file format, and how different configuration settings control Dr. Memory's operation.

For information about building and compiling Dr. Memory, see [Build System](#6). For details about the testing infrastructure, see [Testing Infrastructure](#7).

## Command-Line Options System

Dr. Memory provides an extensive set of command-line options that control its behavior. The options system is implemented using a macro-based approach that generates option parsing code, usage documentation, and option data structures.

### Option Definition Framework

The options are defined in a centralized header file using macros that specify the option's scope, type, default value, and documentation:

```mermaid
graph TB
    optionsx["optionsx.h<br/>Option Definitions"]
    
    subgraph "Option Processing"
        parser["options.c<br/>options_init()"]
        validator["Option Validation"]
        storage["drmemory_options_t<br/>Global Options Struct"]
    end
    
    subgraph "Option Categories"
        front["Front-end Options<br/>-logdir, -follow_children"]
        client["Client Options<br/>-light, -brief, -verbose"]
        internal["Internal Options<br/>Developer-only"]
    end
    
    subgraph "Option Types"
        bool_opts["Boolean Options<br/>-light, -brief"]
        string_opts["String Options<br/>-logdir, -suppress"]
        numeric_opts["Numeric Options<br/>-verbose, -callstack_max_frames"]
    end
    
    optionsx --> parser
    parser --> validator
    validator --> storage
    
    optionsx --> front
    optionsx --> client
    optionsx --> internal
    
    parser --> bool_opts
    parser --> string_opts
    parser --> numeric_opts
```

**Option Definition Framework**

The option system uses several key macros defined in [drmemory/optionsx.h:50-64]():

- `OPTION_CLIENT_EX`: Defines client options with aliases
- `OPTION_CLIENT_BOOL`: Defines boolean client options  
- `OPTION_CLIENT_STRING`: Defines string client options
- `OPTION_FRONT`: Defines front-end script options

### Core Configuration Options

```mermaid
graph LR
    subgraph "Essential Options"
        light["light<br/>Lightweight Mode"]
        brief["brief<br/>Simplified Reports"]
        logdir["logdir<br/>Output Directory"]
        verbose["verbose<br/>Logging Level"]
    end
    
    subgraph "Error Detection"
        uninitialized["check_uninitialized<br/>Uninit Detection"]
        leaks["count_leaks<br/>Leak Detection"]
        pattern["pattern<br/>Pattern Mode"]
        shadowing["shadowing<br/>Shadow Memory"]
    end
    
    subgraph "Callstack Control"
        max_frames["callstack_max_frames<br/>Stack Depth"]
        malloc_frames["malloc_max_frames<br/>Alloc Stacks"]
        style["callstack_style<br/>Display Format"]
    end
    
    subgraph "Suppression Control"
        suppress["suppress<br/>Suppression Files"]
        gen_suppress["gen_suppress_*<br/>Generate Suppressions"]
        blocklist["lib_blocklist<br/>Library Filtering"]
    end
```

**Core Configuration Categories**

Sources: [drmemory/optionsx.h:131-290](), [drmemory/options.c:132-139]()

### Option Processing Pipeline

The option processing follows a structured pipeline that validates and applies configuration settings:

```mermaid
flowchart TD
    input["Command Line String"]
    
    tokenize["get_option_word()<br/>Tokenize Options"]
    
    match["Option Matching<br/>-option_name"]
    
    subgraph "Type-Specific Reading"
        read_bool["option_read_bool()"]
        read_string["option_read_opstring_t()"]
        read_uint["option_read_uint()"]
        read_int["option_read_int()"]
    end
    
    validate["Range/Value Validation"]
    
    store["Store in options struct"]
    
    post_process["Post-processing<br/>Dependencies & Defaults"]
    
    input --> tokenize
    tokenize --> match
    match --> read_bool
    match --> read_string
    match --> read_uint
    match --> read_int
    
    read_bool --> validate
    read_string --> validate
    read_uint --> validate
    read_int --> validate
    
    validate --> store
    store --> post_process
```

**Option Processing Flow**

The main option parsing logic is implemented in [drmemory/options.c:340-379](), which iterates through the command-line string and matches each option against the defined option set.

Sources: [drmemory/options.c:168-320](), [drmemory/options.h:33-52]()

## Suppression System

The suppression system allows users to filter out false positive error reports by matching against callstack patterns. Suppressions are specified in text files using a structured format.

### Suppression File Format

```mermaid
graph TB
    subgraph "Suppression Entry Structure"
        error_type["ERROR_TYPE<br/>LEAK, UNINITIALIZED READ, etc."]
        name_field["name=description"]
        instruction["instruction=asm_pattern"]
        callstack["Callstack Frames<br/>module!function patterns"]
    end
    
    subgraph "Frame Pattern Types"
        module_func["module!function<br/>ntdll.dll!RtlAllocateHeap"]
        module_offset["<module+offset><br/><ntdll.dll+0x1234>"]
        wildcards["Wildcards<br/>..., *, module!*"]
        syscall["system call Name<br/>system call NtAllocateVirtualMemory"]
    end
    
    subgraph "Suppression Processing"
        parser["read_suppression_file()"]
        matcher["suppress_spec_matches()"]
        reporter["Error Filtering"]
    end
    
    error_type --> parser
    name_field --> parser
    instruction --> parser
    callstack --> parser
    
    module_func --> matcher
    module_offset --> matcher
    wildcards --> matcher
    syscall --> matcher
    
    parser --> matcher
    matcher --> reporter
```

**Suppression File Structure and Processing**

### Suppression Types and Patterns

Dr. Memory supports various suppression types corresponding to different error categories:

| Suppression Type | Purpose | Example Usage |
|------------------|---------|---------------|
| `LEAK` | Suppress memory leaks | Library initialization leaks |
| `POSSIBLE LEAK` | Suppress potential leaks | Mid-chunk pointer leaks |
| `UNINITIALIZED READ` | Suppress uninit reads | Bit manipulation false positives |
| `UNADDRESSABLE ACCESS` | Suppress unaddr access | Beyond-TOS deliberate writes |
| `INVALID HEAP ARGUMENT` | Suppress heap errors | Mismatched alloc/free pairs |
| `WARNING` | Suppress warnings | Performance-related warnings |

### Frame Pattern Matching

The suppression system supports several frame pattern types for flexible matching:

```mermaid
graph LR
    subgraph "Pattern Types"
        exact["Exact Match<br/>ntdll.dll!RtlAllocateHeap"]
        wildcard_func["Function Wildcard<br/>module!*"]
        wildcard_module["Module Wildcard<br/>*!function"]
        ellipsis["Frame Skip<br/>..."]
        modoffs["Module+Offset<br/><module+0x1234>"]
        no_module["No Module<br/><not in a module>"]
    end
    
    subgraph "Matching Logic"
        frame_compare["suppress_frame_match()"]
        string_match["Wildcard Matching"]
        instruction_match["Instruction Pattern"]
    end
    
    exact --> frame_compare
    wildcard_func --> frame_compare
    wildcard_module --> frame_compare
    ellipsis --> frame_compare
    modoffs --> frame_compare
    no_module --> frame_compare
    
    frame_compare --> string_match
    frame_compare --> instruction_match
```

**Suppression Pattern Matching System**

Sources: [drmemory/report.c:357-797](), [drmemory/suppress-default.win.txt:22-29]()

### Default Suppression Examples

Dr. Memory includes a comprehensive default suppression file for Windows that demonstrates the suppression syntax:

```mermaid
graph TB
    subgraph "Common Suppression Categories"
        random["Random Number Generation<br/>i#65: SystemFunction036"]
        activation["Activation Context Leaks<br/>i#286: Thread initialization"]
        heap_bugs["Known System Bugs<br/>i#337: RtlpLowFragHeapAlloc"]
        bit_manip["Bit Manipulation<br/>i#492: test instructions"]
    end
    
    subgraph "Suppression Examples"
        uninit_random["UNINITIALIZED READ<br/>system call NtDeviceIoControlFile<br/>ADVAPI32.dll!SystemFunction036"]
        
        leak_activation["LEAK<br/>ntdll.dll!RtlAllocateActivationContextStack"]
        
        uninit_heap["UNINITIALIZED READ<br/>ntdll.dll!*<br/>ntdll.dll!RtlAllocateHeap"]
        
        bit_test["UNINITIALIZED READ<br/>instruction=test * $0x??<br/>usp10.dll!*"]
    end
    
    random --> uninit_random
    activation --> leak_activation
    heap_bugs --> uninit_heap
    bit_manip --> bit_test
```

**Default Suppression Categories and Examples**

The default suppression file demonstrates real-world suppression patterns for system libraries and known false positives, as shown in [drmemory/suppress-default.win.txt:26-34]().

Sources: [drmemory/suppress-default.win.txt:1-29](), [drmemory/report.c:800-827]()

## Configuration Processing

Dr. Memory's configuration system processes options through multiple stages, applying defaults, validating ranges, and resolving dependencies between options.

### Option Storage and Management

```mermaid
graph TB
    subgraph "Option Data Structures"
        defaults["option_defaults<br/>Default Values"]
        current["options<br/>Current Values"]
        specified["option_specified<br/>Explicit Settings"]
    end
    
    subgraph "Processing Functions"
        init["options_init()"]
        reset["options_reset_to_defaults()"]
        validate["Range Validation"]
        post["Post-processing"]
    end
    
    subgraph "Option Dependencies"
        light_mode["Light Mode Effects<br/>Disables uninit checking"]
        brief_mode["Brief Mode Effects<br/>Enables delay_frees_stack"]
        shadow_deps["Shadowing Dependencies<br/>Requires spill slots"]
    end
    
    defaults --> init
    init --> current
    init --> specified
    
    current --> validate
    validate --> post
    
    post --> light_mode
    post --> brief_mode
    post --> shadow_deps
```

**Configuration Processing and Dependencies**

### Option Validation and Error Handling

The option system includes comprehensive validation and error reporting:

```mermaid
flowchart TD
    option_parse["Parse Option"]
    
    type_check["Type Validation"]
    range_check["Range Validation"]
    dependency_check["Dependency Validation"]
    
    error_handler["option_error()<br/>Report and Abort"]
    usage_error["usage_error()<br/>Display Help"]
    
    success["Apply Option"]
    
    option_parse --> type_check
    type_check --> range_check
    range_check --> dependency_check
    
    type_check -->|Invalid Type| error_handler
    range_check -->|Out of Range| error_handler
    dependency_check -->|Conflict| error_handler
    
    error_handler --> usage_error
    dependency_check -->|Valid| success
```

**Option Validation Flow**

The validation system ensures that options have valid types, fall within acceptable ranges, and don't conflict with other settings, as implemented in [drmemory/options.c:213-269]().

Sources: [drmemory/options.c:132-163](), [drmemory/options.c:194-208](), [drmemory/options.h:56-62]()

## Callstack Configuration

Dr. Memory provides extensive options for controlling how callstacks are recorded, symbolized, and displayed. These options affect both performance and the quality of error reports.

### Callstack Recording Options

```mermaid
graph TB
    subgraph "Recording Control"
        max_frames["callstack_max_frames<br/>Error Report Depth"]
        malloc_frames["malloc_max_frames<br/>Allocation Tracking"]
        free_frames["free_max_frames<br/>Free Tracking"]
    end
    
    subgraph "Walking Methods"
        fp_walk["Frame Pointer Walking"]
        unwind["Unwind Info Walking<br/>callstack_use_unwind"]
        scan["Stack Scanning<br/>FP_* flags"]
    end
    
    subgraph "Display Options"
        style_flags["callstack_style<br/>Format Control"]
        truncate["callstack_truncate_below<br/>Stop Points"]
        hide_modules["callstack_modname_hide<br/>Module Filtering"]
        hide_exe["callstack_exe_hide<br/>Executable Hiding"]
    end
    
    subgraph "Performance vs Accuracy"
        fast["Fast Mode<br/>FP_SEARCH_DO_NOT_DISASM"]
        accurate["Accurate Mode<br/>FP_VERIFY_CALL_TARGET"]
        balanced["Balanced Mode<br/>Default Settings"]
    end
    
    max_frames --> fp_walk
    malloc_frames --> unwind
    free_frames --> scan
    
    fp_walk --> style_flags
    unwind --> truncate
    scan --> hide_modules
    
    style_flags --> fast
    truncate --> accurate
    hide_modules --> balanced
```

**Callstack Configuration Options**

### Callstack Style Flags

The `callstack_style` option uses bitfield flags to control callstack display formatting:

| Flag | Value | Description |
|------|-------|-------------|
| `PRINT_FRAME_NUMBERS` | 0x0001 | Show frame numbers |
| `PRINT_ABS_ADDRESS` | 0x0002 | Show absolute addresses |
| `PRINT_MODULE_OFFSETS` | 0x0004 | Show module+offset |
| `PRINT_SYMBOL_OFFSETS` | 0x0008 | Show symbol+offset |
| `PRINT_SRCFILE_NEWLINE` | 0x0020 | File:line on separate line |
| `PRINT_ALIGN_COLUMNS` | 0x0100 | Align columns |
| `PRINT_MODULE_ID` | 0x0400 | Show unique module ID |

Sources: [drmemory/optionsx.h:226-245](), [common/callstack.h:176-198](), [common/callstack.c:308-317]()

## Testing Configuration

The test infrastructure demonstrates how different configuration combinations are used to validate Dr. Memory's functionality across various scenarios.

### Test Configuration Patterns

```mermaid
graph TB
    subgraph "Test Categories"
        basic["Basic Tests<br/>hello, malloc, free"]
        options["Option Tests<br/>-light, -leaks_only"]
        suppress["Suppression Tests<br/>Custom suppress files"]
        platform["Platform Tests<br/>MinGW, debug builds"]
    end
    
    subgraph "Configuration Functions"
        newtest["newtest()<br/>Standard test"]
        newtest_nobuild["newtest_nobuild()<br/>Option variant"]
        newtest_custbuild["newtest_custbuild()<br/>Custom flags"]
        newtest_gcc["newtest_gcc()<br/>MinGW tests"]
    end
    
    subgraph "Test Parameters"
        test_ops["test_ops<br/>App arguments"]
        drmem_ops["drmem_ops<br/>Dr. Memory options"]
        dr_ops["dr_ops<br/>DynamoRIO options"]
        postprocess["postprocess<br/>Results analysis"]
    end
    
    basic --> newtest
    options --> newtest_nobuild
    suppress --> newtest_custbuild
    platform --> newtest_gcc
    
    newtest --> test_ops
    newtest_nobuild --> drmem_ops
    newtest_custbuild --> dr_ops
    newtest_gcc --> postprocess
```

**Test Configuration Framework**

### Example Test Configurations

The test system demonstrates various configuration patterns:

```mermaid
flowchart LR
    subgraph "Light Mode Tests"
        leaks_only["leaks-only malloc<br/>-leaks_only"]
        addronly["addronly free<br/>-light"]
        pattern_mode["Pattern Mode<br/>-no_check_uninitialized"]
    end
    
    subgraph "Performance Tests"
        slowpath["slowpath registers<br/>-no_fastpath"]
        nosymcache["nosymcache malloc<br/>-no_use_symcache"]
        redzone["redzone16 malloc<br/>-redzone_size 16"]
    end
    
    subgraph "Suppression Tests"
        suppress_test["suppress suppress<br/>Custom suppress file"]
        blocklist["blocklist_uninit registers<br/>-check_uninit_blocklist"]
        gen_suppress["suppress-genoffs<br/>-no_gen_suppress_syms"]
    end
```

**Test Configuration Examples**

Common test patterns include testing light mode with `-leaks_only`, performance variations with `-no_fastpath`, and suppression functionality with custom suppress files, as shown in [tests/CMakeLists.txt:674-714]().

Sources: [tests/CMakeLists.txt:296-433](), [tests/CMakeLists.txt:674-714](), [tests/gdi.suppress:22-28]()

---

