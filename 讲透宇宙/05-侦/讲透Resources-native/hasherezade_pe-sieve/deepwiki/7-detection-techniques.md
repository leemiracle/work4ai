<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/pe-sieve · page 7 Detection Techniques · fetched 2026-11-16 -->

# Detection Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/artefacts_util.cpp](utils/artefacts_util.cpp)
- [utils/artefacts_util.h](utils/artefacts_util.h)

</details>



## Purpose and Scope

This document covers the various detection methods and algorithms employed by PE-sieve to identify malicious code injection, process hollowing, shellcode, and other anomalies in running processes. The detection techniques serve as the foundation for all scanner components and provide the core analytical capabilities that enable PE-sieve to distinguish between legitimate code and malicious modifications.

For information about how these techniques are applied within specific scanner implementations, see [Scanner System](#3). For details about the pattern matching subsystem specifically, see [Pattern Matching](#7.1).

## Detection Architecture Overview

PE-sieve employs a multi-layered detection approach that combines signature-based pattern matching, statistical analysis, and heuristic techniques to identify various forms of code injection and process manipulation.

### Detection Method Classification

```mermaid
graph TD
    subgraph "Detection Categories"
        PM["Pattern-Based Detection"]
        SA["Statistical Analysis"]
        HA["Heuristic Analysis"]
        MA["Memory Analysis"]
    end
    
    subgraph "Pattern-Based Techniques"
        HC["Hardcoded Patterns"]
        CS["Custom Signatures"]
        CP["Code Prologue Detection"]
    end
    
    subgraph "Statistical Techniques"
        EP["Entropy Analysis"]
        PD["Padding Detection"]
        FR["Frequency Analysis"]
    end
    
    subgraph "Heuristic Techniques"
        MP["Memory Protection Analysis"]
        SA_TECH["Structure Analysis"]
        BH["Behavioral Heuristics"]
    end
    
    subgraph "Memory Analysis"
        WS["Working Set Analysis"]
        TS["Thread Stack Analysis"]
        MM["Memory Mapping Validation"]
    end
    
    PM --> HC
    PM --> CS
    PM --> CP
    
    SA --> EP
    SA --> PD
    SA --> FR
    
    HA --> MP
    HA --> SA_TECH
    HA --> BH
    
    MA --> WS
    MA --> TS
    MA --> MM
```

Sources: [utils/artefacts_util.cpp:1-211](), [utils/artefacts_util.h:1-61]()

## Pattern-Based Detection System

The core pattern detection system uses the `PatternMatcher` class to implement signature-based detection of code patterns and shellcode characteristics.

### Hardcoded Pattern Detection

PE-sieve maintains built-in pattern databases for both 32-bit and 64-bit code recognition, focusing primarily on function prologue patterns that are commonly found in executable code.

```mermaid
graph LR
    subgraph "Pattern Initialization"
        P32["`init_32_patterns()`"]
        P64["`init_64_patterns()`"]
        PM["`PatternMatcher`"]
    end
    
    subgraph "Pattern Storage"
        RN["`sig_finder::Node rootN`"]
        HP["`HardcodedPatterns set`"]
        MTX["`g_HardcodedPatternsMutex`"]
    end
    
    subgraph "Detection Functions"
        C32["`is_32bit_code()`"]
        C64["`is_64bit_code()`"]
        CC["`is_code()`"]
    end
    
    subgraph "Search Process"
        STP["`search_till_pattern()`"]
        FFM["`find_first_match()`"]
        FAM["`find_all_matches()`"]
    end
    
    P32 --> RN
    P64 --> RN
    PM --> RN
    RN --> HP
    HP --> MTX
    
    C32 --> STP
    C64 --> STP
    CC --> STP
    
    STP --> FFM
    PM --> FAM
```

The pattern detection workflow involves:

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `is_32bit_code()` | Detect 32-bit code patterns | Offset of first match or `PATTERN_NOT_FOUND` |
| `is_64bit_code()` | Detect 64-bit code patterns | Offset of first match or `PATTERN_NOT_FOUND` |
| `is_code()` | Detect any code patterns | Boolean indicating code presence |

Sources: [utils/artefacts_util.cpp:75-107](), [utils/artefacts_util.h:17-30]()

### Custom Signature Loading

The `PatternMatcher` class supports loading external signature files to extend detection capabilities beyond hardcoded patterns.

```mermaid
graph TD
    subgraph "Signature Loading Process"
        LPF["`loadPatternFile(filename)`"]
        LFF["`Signature::loadFromFile()`"]
        AP["`mainMatcher.addPatterns()`"]
    end
    
    subgraph "Pattern Matching Execution"
        FAP["`findAllPatterns()`"]
        SFM["`sig_finder::find_all_matches()`"]
        FC["`filterCustom()`"]
    end
    
    subgraph "Thread Safety"
        MMM["`mainMatcherMutex`"]
        HPMM["`g_HardcodedPatternsMutex`"]
    end
    
    LPF --> LFF
    LFF --> AP
    AP --> MMM
    
    FAP --> SFM
    SFM --> FC
    FC --> HPMM
```

The signature system distinguishes between hardcoded patterns and custom patterns using checksum-based filtering in the `filterCustom()` method.

Sources: [utils/artefacts_util.cpp:145-210](), [utils/artefacts_util.h:41-57]()

## Memory Protection Analysis

PE-sieve analyzes memory region properties to identify suspicious memory allocations and protection settings that may indicate code injection.

### Protection State Detection

```mermaid
graph LR
    subgraph "Memory Protection Functions"
        IE["`is_executable()`"]
        IR["`is_readable()`"]
        INI["`is_normal_inaccessible()`"]
    end
    
    subgraph "Protection Flags"
        PERW["`PAGE_EXECUTE_READWRITE`"]
        PER["`PAGE_EXECUTE_READ`"]
        PE["`PAGE_EXECUTE`"]
        PEWC["`PAGE_EXECUTE_WRITECOPY`"]
        PRW["`PAGE_READWRITE`"]
        PRO["`PAGE_READONLY`"]
        PNA["`PAGE_NOACCESS`"]
    end
    
    subgraph "Mapping Types"
        MI["`MEM_IMAGE`"]
        MM["`MEM_MAPPED`"]
        MP["`MEM_PRIVATE`"]
        MC["`MEM_COMMIT`"]
    end
    
    IE --> PERW
    IE --> PER
    IE --> PE
    IE --> PEWC
    
    IR --> PRW
    IR --> PRO
    
    INI --> PNA
    INI --> MI
    INI --> MM
    INI --> MP
    INI --> MC
```

The memory analysis functions evaluate:

| Function | Checks | Purpose |
|----------|--------|---------|
| `is_executable()` | Execute permissions | Identify executable memory regions |
| `is_readable()` | Read permissions | Identify readable memory regions |
| `is_normal_inaccessible()` | Access restrictions | Detect abnormal memory protection |

Sources: [utils/artefacts_util.cpp:109-140](), [utils/artefacts_util.h:32-36]()

## Statistical Analysis Methods

PE-sieve employs statistical techniques to distinguish between legitimate code and injected shellcode or malicious payloads.

### Padding and Entropy Analysis

The detection system uses padding detection to filter out empty or uninitialized memory regions before applying pattern matching algorithms.

```mermaid
graph TD
    subgraph "Statistical Checks"
        PD["`peconv::is_padding()`"]
        CD["`is_code()`"]
        PM["`PatternMatcher::findAllPatterns()`"]
    end
    
    subgraph "Analysis Flow"
        BD["Buffer Data"]
        PC["Padding Check"]
        EA["Entropy Analysis"]
        PM_CHECK["Pattern Matching"]
        RESULT["Detection Result"]
    end
    
    BD --> PC
    PC --> PD
    PD --> EA
    EA --> PM_CHECK
    PM_CHECK --> CD
    PM_CHECK --> PM
    CD --> RESULT
    PM --> RESULT
```

The statistical analysis prevents false positives by excluding:
- Zero-filled padding regions
- Uninitialized memory blocks
- Empty allocation spaces

Sources: [utils/artefacts_util.cpp:96-98](), [utils/artefacts_util.cpp:187-189]()

## Integration with Scanner Components

The detection techniques are integrated throughout the scanner system to provide comprehensive malware detection capabilities.

### Scanner-Detection Technique Mapping

```mermaid
graph TB
    subgraph "Scanner Components"
        WS_SCANNER["`WorkingSetScanner`"]
        AS_SCANNER["`ArtefactScanner`"]
        TS_SCANNER["`ThreadScanner`"]
        CS_SCANNER["`CodeScanner`"]
    end
    
    subgraph "Detection Techniques"
        PM_DT["`PatternMatcher`"]
        MPA["`Memory Protection Analysis`"]
        SA_DT["`Statistical Analysis`"]
        PP["`Pattern Processing`"]
    end
    
    subgraph "Utility Functions"
        IC["`is_code()`"]
        IE_FUNC["`is_executable()`"]
        FP["`find_pattern()`"]
        ISC32["`is_32bit_code()`"]
        ISC64["`is_64bit_code()`"]
    end
    
    WS_SCANNER --> PM_DT
    WS_SCANNER --> SA_DT
    AS_SCANNER --> PM_DT
    AS_SCANNER --> PP
    TS_SCANNER --> MPA
    CS_SCANNER --> FP
    
    PM_DT --> IC
    PM_DT --> ISC32
    PM_DT --> ISC64
    MPA --> IE_FUNC
    PP --> FP
```

Each scanner component leverages specific detection techniques:

| Scanner | Detection Techniques Used |
|---------|---------------------------|
| `WorkingSetScanner` | Pattern matching, statistical analysis |
| `ArtefactScanner` | Pattern detection, code analysis |
| `ThreadScanner` | Memory protection analysis, pattern matching |
| `CodeScanner` | Direct pattern searching, byte comparison |

Sources: [utils/artefacts_util.cpp:10-19](), [utils/artefacts_util.h:10-36]()

## Thread Safety and Performance

The detection system implements thread-safe access to shared pattern databases and maintains performance through static initialization and caching.

### Synchronization Mechanisms

```mermaid
graph LR
    subgraph "Mutex Protection"
        MMM_SYNC["`mainMatcherMutex`"]
        HPM_SYNC["`g_HardcodedPatternsMutex`"]
        ML["`MutexLocker guard`"]
    end
    
    subgraph "Static Initialization"
        SI["`static bool isLoaded`"]
        SRN["`static sig_finder::Node rootN`"]
        SHP["`static HardcodedPatterns`"]
    end
    
    subgraph "Performance Optimization"
        OL["One-time Loading"]
        CI["Cached Initialization"]
        SP["Shared Patterns"]
    end
    
    MMM_SYNC --> ML
    HPM_SYNC --> ML
    ML --> SI
    
    SI --> SRN
    SRN --> SHP
    SHP --> OL
    OL --> CI
    CI --> SP
```

The thread safety model ensures:
- Single initialization of pattern databases
- Protected access to shared matcher instances
- Concurrent read access to compiled patterns
- Atomic updates to pattern collections

Sources: [utils/artefacts_util.cpp:23-24](), [utils/artefacts_util.cpp:147-148](), [utils/artefacts_util.cpp:172-173]()

---

