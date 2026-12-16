<!-- source: DeepWiki mcp.deepwiki.com · repo 8051Enthusiast/allyourbase · page 2 User Guide · fetched 2026-11-16 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [allyourbase.py](allyourbase.py)

</details>



This document provides comprehensive guidance for end users on how to effectively use the allyourbase tool to determine base addresses of firmware images. It covers practical usage patterns, input requirements, common scenarios, and best practices for achieving reliable results.

For basic installation and initial setup, see [Installation and Setup](#1.1). For a simple first-time walkthrough, see [Quick Start Guide](#1.2). For detailed command line parameter reference, see [Command Line Interface](#2.1). For help interpreting tool output, see [Understanding Results](#2.2).

## Input Requirements and Preparation

The allyourbase tool analyzes binary firmware images by correlating string locations with pointer targets. To achieve reliable results, your input files should meet certain characteristics:

### File Types and Formats

The tool accepts any binary file format, but works best with:

| File Type | Suitability | Notes |
|-----------|-------------|-------|
| Raw firmware dumps | Excellent | Direct memory layout analysis |
| Executable binaries | Good | Contains strings and pointers |
| Library files (.so, .dll) | Good | Rich pointer relationships |
| Kernel images | Excellent | High string/pointer density |
| Bootloader images | Good | Compact but structured |

### Size Considerations

Memory usage grows linearly with file size due to the indicator vector processing in `find_max_overlap()`. The tool handles files in the 10-50 MB range efficiently on typical systems with 8+ GB RAM.

| File Size | Memory Usage (Approx) | Processing Time |
|-----------|----------------------|-----------------|
| 1-5 MB | 100-500 MB | 10-30 seconds |
| 5-20 MB | 500 MB - 2 GB | 30-120 seconds |
| 20-50 MB | 2-8 GB | 2-10 minutes |

### Content Requirements

For successful analysis, firmware images should contain:
- **UTF-8 strings**: At least 50-100 null-terminated strings of 5+ characters
- **Pointer structures**: Memory addresses referencing string locations
- **Consistent endianness**: Mixed endianness reduces correlation accuracy

Sources: [README.md:6-8](), [allyourbase.py:113-119]()

## Basic Usage Workflow

The typical analysis workflow follows a systematic pattern that maps directly to the tool's internal processing stages:

### User Analysis Workflow

```mermaid
flowchart TD
    A[user_input] --> B["Specify target architecture"]
    B --> C["Set pointer parameters"]
    C --> D["Choose string sensitivity"]
    D --> E["Execute allyourbase.py"]
    E --> F["Analyze output offset"]
    F --> G["Validate against known addresses"]
    
    B --> B1["args.l (pointer length)"]
    B --> B2["args.e (endianness)"] 
    B --> B3["args.a (alignment)"]
    
    C --> C1["get_pointed_addresses()"]
    D --> D1["get_string_addresses()"]
    D --> D2["args.n (min string length)"]
    
    E --> E1["find_coprime_numbers()"]
    E --> E2["find_max_overlap()"]
    E --> E3["Chinese Remainder Theorem"]
    
    F --> F1["offset < 2**(args.l*8)"]
    F --> F2["negative_offset < len(b)"]
```

### Parameter Selection Strategy

Choose parameters based on target architecture analysis:

```mermaid
flowchart LR
    A["Target Architecture"] --> B["32-bit ARM"]
    A --> C["64-bit x86"]  
    A --> D["8-bit MCU"]
    A --> E["Custom RISC"]
    
    B --> B1["-l 4 -e little -a 4"]
    C --> C1["-l 8 -e little -a 8"]
    D --> D1["-l 2 -e big -a 1"]
    E --> E1["-l 4 -e big -a 2"]
    
    B1 --> F["get_pointed_addresses(b, 'little', 4, 4)"]
    C1 --> G["get_pointed_addresses(b, 'little', 8, 8)"]
    D1 --> H["get_pointed_addresses(b, 'big', 2, 1)"]
    E1 --> I["get_pointed_addresses(b, 'big', 4, 2)"]
```

Sources: [allyourbase.py:91-103](), [allyourbase.py:26-36](), [README.md:23-29]()

## Common Use Cases and Scenarios

### Standard Firmware Analysis

Most firmware analysis follows this pattern:

```bash
# 32-bit ARM firmware (little-endian, 4-byte pointers)
./allyourbase.py -l 4 -e little firmware.bin

# 64-bit x86 firmware (little-endian, 8-byte pointers)  
./allyourbase.py -l 8 -e little firmware.bin

# MIPS firmware (big-endian, 4-byte pointers)
./allyourbase.py -l 4 -e big firmware.bin
```

### Memory-Constrained Analysis

For large files on systems with limited RAM, use the slack factor to reduce memory usage:

```bash
# Higher slack factor reduces memory but may decrease accuracy
./allyourbase.py -l 4 -e little -f 0.5 large_firmware.bin

# Conservative analysis for very large files
./allyourbase.py -l 4 -e little -f 0.25 huge_firmware.bin
```

The slack factor controls the ratio calculation in [allyourbase.py:109-111]() where `args.f` scales the modulo size relative to file length.

### Custom String Sensitivity

Adjust string detection based on firmware characteristics:

```bash
# Embedded systems with short strings
./allyourbase.py -l 4 -e little -n 3 embedded.bin

# Systems with verbose logging (longer strings)
./allyourbase.py -l 4 -e little -n 8 verbose_firmware.bin
```

### Unaligned Pointer Analysis

Some architectures allow unaligned memory access:

```bash
# Check byte-aligned pointers (slower but comprehensive)
./allyourbase.py -l 4 -e little -a 1 firmware.bin

# Half-word aligned pointers
./allyourbase.py -l 4 -e little -a 2 firmware.bin
```

Sources: [README.md:13-18](), [allyourbase.py:105-111](), [allyourbase.py:93-102]()

## Performance Optimization Strategies

### Memory Usage Control

The tool's memory consumption is dominated by the FFT operations in `find_max_overlap()`. Control memory usage through:

| Parameter | Effect on Memory | Effect on Accuracy |
|-----------|------------------|-------------------|
| `-f 1.0` | Maximum usage | Highest accuracy |
| `-f 0.5` | ~50% reduction | Good accuracy |
| `-f 0.25` | ~75% reduction | Acceptable accuracy |
| `-f 0.1` | ~90% reduction | Limited accuracy |

### Processing Time Optimization

The cross-correlation computation in [allyourbase.py:75-77]() dominates execution time. Optimize by:

1. **Reducing modulo count**: Smaller files need fewer coprime numbers
2. **Increasing alignment**: Higher alignment values reduce pointer candidates
3. **Filtering string length**: Longer minimum strings reduce correlation size

### Accuracy vs Performance Trade-offs

```mermaid
graph TB
    A["Performance Requirements"] --> B["High Speed Priority"]
    A --> C["High Accuracy Priority"]
    A --> D["Balanced Approach"]
    
    B --> B1["-f 0.25 -a 4 -n 6"]
    C --> C1["-f 1.0 -a 1 -n 3"]
    D --> D1["-f 0.5 -a 2 -n 5"]
    
    B1 --> B2["find_coprime_numbers(int(len(b) * 0.25))"]
    C1 --> C2["find_coprime_numbers(int(len(b) * 1.0))"]
    D1 --> D2["find_coprime_numbers(int(len(b) * 0.5))"]
```

Sources: [allyourbase.py:108-111](), [allyourbase.py:59-87](), [allyourbase.py:39-56]()

## Troubleshooting and Best Practices

### Common Issues and Solutions

| Issue | Symptom | Solution |
|-------|---------|----------|
| "Offset: not found" | No valid offset calculated | Adjust parameters, check file format |
| Very long processing | High memory usage, slow progress | Increase `-f` value, reduce file size |
| Inconsistent results | Different offsets on re-runs | Check for insufficient string density |
| Memory errors | Process killed/crashes | Increase `-f` or use smaller file chunks |

### Validation Techniques

Always validate results against known reference points:

1. **Cross-reference with disassemblers**: Compare with tools like Ghidra, IDA Pro
2. **Test multiple parameter sets**: Consistent results across settings indicate reliability  
3. **Verify with known strings**: Check if calculated offset places strings at logical addresses
4. **Architecture consistency**: Ensure offset aligns with target platform constraints

### Best Practices

1. **Start with conservative parameters**: Use default alignment and moderate slack factors
2. **Iterate parameter refinement**: Gradually adjust based on initial results
3. **Document successful configurations**: Keep notes on parameter sets that work for specific firmware families
4. **Validate external references**: Cross-check with manufacturer documentation when available

### Interpreting Progress Output

The tool outputs progress during cross-correlation processing:
- `Found X strings` - Number of valid UTF-8 strings detected by `get_string_addresses()`
- `N/M` - Current modulo being processed in `find_max_overlap()`
- Progress indicates completion of FFT operations for each coprime modulus

Sources: [allyourbase.py:116](), [allyourbase.py:66-81](), [allyourbase.py:122-128](), [README.md:47-49]()

---

