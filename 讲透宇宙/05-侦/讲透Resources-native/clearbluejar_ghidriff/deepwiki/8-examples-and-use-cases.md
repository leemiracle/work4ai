<!-- source: DeepWiki mcp.deepwiki.com · repo clearbluejar/ghidriff · page 8 Examples and Use Cases · fetched 2026-11-16 -->

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [www/diffs/Samples/Mac/_category_.json](www/diffs/Samples/Mac/_category_.json)
- [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md](www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md)
- [www/docs/guides/Diffing the Windows Kernel.md](www/docs/guides/Diffing the Windows Kernel.md)
- [www/static/img/ghidriff-learning-mac.jpeg](www/static/img/ghidriff-learning-mac.jpeg)

</details>



This document provides real-world examples and use cases for ghidriff, demonstrating how to use the tool for binary analysis and reverse engineering workflows. These examples showcase the tool's capabilities across different platforms and binary types, from system libraries to kernel components.

For information about the core diffing algorithms and engines, see [Diffing Implementations](#3). For command-line configuration details, see [Command Line Interface](#4).

## Overview of Use Cases

Ghidriff supports several primary use cases for binary analysis:

**Security Research and Vulnerability Analysis**
- Analyzing security patches to identify vulnerable functions
- Tracking changes in cryptographic libraries
- Identifying new attack surfaces in system updates

**Reverse Engineering and Software Analysis**
- Understanding software evolution between versions
- Identifying new features and deprecated functionality
- Analyzing proprietary software changes

**Malware Analysis and Threat Intelligence**
- Comparing malware variants to track evolution
- Identifying code reuse across malware families
- Analyzing packer and obfuscation changes

**System and Kernel Analysis**
- Tracking operating system security patches
- Understanding driver updates and changes
- Analyzing firmware modifications

Sources: [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md:1-50](), [www/docs/guides/Diffing the Windows Kernel.md:1-20]()

## macOS System Library Analysis

### libcorecrypto Analysis Example

The analysis of macOS libcorecrypto.dylib between versions 14.2.1 and 14.3 demonstrates ghidriff's capability to track cryptographic library changes. This example shows how to identify new cryptographic functions and security-related modifications.

```mermaid
flowchart TD
    subgraph "Binary Analysis Pipeline"
        OLD["libcorecrypto.dylib-14.2.1<br/>794544 bytes<br/>2021 functions"] 
        NEW["libcorecrypto.dylib-14.3<br/>794600 bytes<br/>2028 functions"]
        
        OLD --> ANALYSIS["Ghidra Analysis<br/>Symbol Resolution<br/>Function Decompilation"]
        NEW --> ANALYSIS
        
        ANALYSIS --> CORRELATION["Function Correlation<br/>SymbolsHash: 1978<br/>BSIM: 3<br/>StructuralGraphHash: 18"]
        
        CORRELATION --> RESULTS["Diff Results<br/>99.8% Function Match<br/>7 Added Functions<br/>13 Code Changes"]
    end
    
    subgraph "Key Changes Identified"
        KYBER["Kyber Post-Quantum Crypto<br/>_PQCLEAN_KYBER_CLEAN_*"]
        RSA["RSA Security Enhancements<br/>_ccrsa_eme_pkcs1v15_decode_safe"]
        BFV["BFV Homomorphic Encryption<br/>_CCBFV_*_WORKSPACE_N"]
        UTILS["Utility Functions<br/>_cc_xor_safe"]
    end
    
    RESULTS --> KYBER
    RESULTS --> RSA
    RESULTS --> BFV
    RESULTS --> UTILS
```

**Command Line Usage:**
```bash
ghidriff --project-location ghidra_projects --project-name ghidriff \
         --symbols-path symbols --threaded --log-level INFO \
         --bsim --max-ram-percent 60.0 --max-section-funcs 200 \
         libcorecrypto.dylib-14.2.1 libcorecrypto.dylib-14.3
```

**Key Findings:**
- **Post-Quantum Cryptography Integration**: Addition of Kyber key encapsulation mechanism functions
- **RSA Security Improvements**: New constant-time RSA decoding functions to prevent timing attacks
- **Homomorphic Encryption Support**: BFV scheme workspace calculation functions
- **Utility Enhancements**: Safe XOR operations for cryptographic contexts

The analysis identified 7 new functions including `_PQCLEAN_KYBER_CLEAN_crypto_kem_keypair_coins` and `_ccrsa_eme_pkcs1v15_decode_safe_ws`, indicating Apple's preparation for post-quantum cryptography standards.

Sources: [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md:148-165](), [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md:682-740]()

## Windows Kernel Security Analysis

### CVE Analysis Workflow

The Windows kernel analysis example demonstrates tracking security vulnerabilities through binary diffing. This workflow identifies specific functions patched for CVE-2023-23420.

```mermaid
flowchart LR
    subgraph "Kernel Analysis Pipeline"
        DOWNLOAD["Download Kernel Binaries<br/>ntoskrnl.exe.10.0.22621.1344<br/>ntoskrnl.exe.10.0.22621.1413"]
        
        DOWNLOAD --> SYMBOLS["Symbol Server Integration<br/>Microsoft Symbol Server<br/>PDB Download & Processing"]
        
        SYMBOLS --> GHIDRA_ANALYSIS["Ghidra Analysis<br/>16772 → 16809 symbols<br/>60664 total functions"]
        
        GHIDRA_ANALYSIS --> CORRELATION["Multi-Stage Correlation<br/>SymbolsHash: 27893<br/>StructuralGraphHash: 693<br/>ExactInstructionsFunctionHasher: 123"]
        
        CORRELATION --> RESULTS["Security Analysis Results<br/>99.99% Function Match<br/>5 Code Changes<br/>CVE-2023-23420 Patch"]
    end
    
    subgraph "Analysis Tools"
        VTD["VersionTrackingDiff Engine"]
        BSIM["BSIM Correlator"]
        DECOMPILER["Ghidra Decompiler"]
    end
    
    GHIDRA_ANALYSIS --> VTD
    CORRELATION --> BSIM
    RESULTS --> DECOMPILER
```

**Command Line Usage:**
```bash
# Download vulnerable and patched kernel versions
wget https://msdl.microsoft.com/download/symbols/ntoskrnl.exe/F7E31BA91047000/ntoskrnl.exe \
     -O ntoskrnl.exe.10.0.22621.1344
wget https://msdl.microsoft.com/download/symbols/ntoskrnl.exe/17B6B7221047000/ntoskrnl.exe \
     -O ntoskrnl.exe.10.0.22621.1413

# Run ghidriff with automatic symbol resolution
ghidriff ntoskrnl.exe.10.0.22621.1344 ntoskrnl.exe.10.0.22621.1413
```

**Analysis Results:**
- **High Precision Matching**: 99.9967% function match rate with 60,662 matched functions
- **Minimal Changes**: Only 5 functions with code changes, indicating targeted security fix
- **Symbol Server Integration**: Automatic PDB download and processing for full symbol information
- **CVE Identification**: Specific function changes related to CVE-2023-23420 vulnerability

The analysis revealed that the security patch modified specific kernel functions handling memory management, demonstrating how ghidriff can pinpoint exact security fixes in large binaries.

Sources: [www/docs/guides/Diffing the Windows Kernel.md:56-90](), [www/docs/guides/Diffing the Windows Kernel.md:340-375]()

## Analysis Output Formats

### Visual Diff Charts

Ghidriff generates multiple visualization formats to help understand binary changes:

```mermaid
flowchart TD
    subgraph "Output Generation Pipeline"
        PDIFF["pdiff Object<br/>Structured Results"]
        
        PDIFF --> MERMAID["Mermaid Flow Charts<br/>Function Relationships<br/>Match Visualization"]
        PDIFF --> PIE["Pie Charts<br/>Match Statistics<br/>Change Distribution"]
        PDIFF --> MARKDOWN["Markdown Reports<br/>Function Diffs<br/>Metadata Tables"]
        PDIFF --> JSON["JSON Export<br/>Structured Data<br/>Tool Integration"]
        PDIFF --> HTML["Side-by-Side HTML<br/>Code Comparison<br/>Interactive Viewer"]
    end
    
    subgraph "Visualization Types"
        FLOW["Function Flow Diagrams"]
        STATS["Statistical Charts"]
        CODE["Code Comparison"]
        META["Metadata Analysis"]
    end
    
    MERMAID --> FLOW
    PIE --> STATS
    MARKDOWN --> CODE
    JSON --> META
```

**Function Relationship Visualization:**
The libcorecrypto example generates flow charts showing function matches and similarity percentages:

- **Match Relationships**: Visual connections between old and new function versions
- **Similarity Metrics**: Percentage-based similarity scores for code changes
- **Category Grouping**: Functions grouped by added, modified, and unchanged status

**Statistical Analysis Charts:**
- **Function Match Distribution**: 99.8271% overall match rate
- **Code Change Analysis**: 13 functions with code changes, 25 with metadata changes
- **Correlator Performance**: Breakdown of which matching algorithms succeeded

Sources: [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md:62-142](), [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md:584-636]()

## Advanced Analysis Features

### Multi-Engine Correlation

Ghidriff employs multiple correlation engines to achieve high-precision function matching:

```mermaid
graph TD
    subgraph "Correlation Engine Pipeline"
        INPUT["Binary Functions<br/>Old vs New Programs"]
        
        INPUT --> SYMBOLS["SymbolsHash<br/>Fast Symbol Matching<br/>Primary Correlator"]
        
        SYMBOLS --> EXACT_BYTES["ExactBytesFunctionHasher<br/>Byte-level Comparison<br/>Unchanged Functions"]
        
        EXACT_BYTES --> EXACT_INST["ExactInstructionsFunctionHasher<br/>Instruction Sequence<br/>Minor Optimizations"]
        
        EXACT_INST --> STRUCTURAL["StructuralGraphHash<br/>Control Flow Analysis<br/>Logic Preservation"]
        
        STRUCTURAL --> BSIM["BSIM Correlator<br/>Semantic Similarity<br/>Complex Changes"]
        
        BSIM --> IMPLIED["Implied Matching<br/>Reference Analysis<br/>Context Relationships"]
        
        IMPLIED --> RESULTS["Final Match Set<br/>High Confidence Pairs<br/>Unmatched Functions"]
    end
    
    subgraph "Match Quality Metrics"
        PRECISION["Match Precision<br/>False Positive Rate"]
        RECALL["Match Recall<br/>Coverage Rate"]
        CONFIDENCE["Confidence Scores<br/>Match Reliability"]
    end
    
    RESULTS --> PRECISION
    RESULTS --> RECALL
    RESULTS --> CONFIDENCE
```

**Correlation Strategy Hierarchy:**
1. **Symbol-based Matching**: Fastest, highest confidence for unchanged functions
2. **Exact Matching**: Byte and instruction-level comparison for minor changes
3. **Structural Analysis**: Control flow graph comparison for refactored code
4. **Semantic Analysis**: BSIM-based similarity for complex transformations
5. **Implied Correlation**: Reference-based matching for remaining functions

**Performance Characteristics:**
- **SymbolsHash**: Processes thousands of functions in seconds
- **StructuralGraphHash**: Handles complex refactoring scenarios
- **BSIM Integration**: Provides semantic similarity scoring
- **Implied Matching**: Fills gaps using call relationship analysis

Sources: [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md:569-606](), [www/docs/guides/Diffing the Windows Kernel.md:245-315]()

## Best Practices and Recommendations

### Configuration Optimization

**Memory Management:**
```bash
# Large binary analysis with memory optimization
ghidriff --max-ram-percent 60.0 --max-section-funcs 200 old.bin new.bin
```

**Symbol Integration:**
```bash
# Automatic symbol server configuration
ghidriff --symbols-path .symbols --threaded old.bin new.bin
```

**Advanced Correlation:**
```bash
# Enable BSIM for semantic analysis
ghidriff --bsim --threaded old.bin new.bin
```

### Analysis Workflow Guidelines

**Pre-Analysis Preparation:**
1. Ensure adequate system resources (RAM, disk space)
2. Configure symbol servers for proprietary binaries
3. Set appropriate logging levels for debugging

**Analysis Execution:**
1. Start with default settings for initial assessment
2. Enable BSIM for complex code transformations
3. Use threading for performance on multi-core systems

**Post-Analysis Review:**
1. Examine high-level statistics for analysis quality
2. Focus on functions with low similarity scores
3. Validate security-critical changes manually

**Output Interpretation:**
- **Match percentages > 95%**: High confidence in analysis accuracy
- **Structural changes**: Indicate refactoring or optimization
- **New functions**: Potential feature additions or security patches
- **Deleted functions**: Deprecated functionality or dead code removal

Sources: [www/diffs/Samples/Mac/libcorecrypto.dylib-14.2.1-libcorecrypto.dylib-14.3.md:555-581](), [www/docs/guides/Diffing the Windows Kernel.md:56-61]()

---

