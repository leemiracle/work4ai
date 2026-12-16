# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level introduction to the allyourbase repository, explaining its purpose as a firmware base address detection tool and how its mathematical approach solves the computational challenges of binary analysis. For detailed usage instructions, see [Quick Start Guide](#1.2) and [Command Line Interface](#2.1). For in-depth technical implementation details, see [Technical Implementation](#3).

## What is allyourbase

allyourbase is a Python-based firmware analysis tool that automatically determines the base loading address of binary images. The tool implements a sophisticated mathematical approach using Fast Fourier Transform (FFT) cross-correlation combined with the Chinese Remainder Theorem to efficiently solve what would otherwise be a computationally intractable brute-force search problem.

The primary implementation resides in `allyourbase.py`, which can analyze firmware images in the tens of megabytes while maintaining linear memory scaling with file size. The tool is specifically designed for simplicity and extensibility, allowing security researchers and firmware analysts to modify the core heuristics for specialized analysis scenarios.

**Sources:** [README.md:1-54]()

## Problem Domain and Solution Approach

Firmware base address detection is a critical step in binary analysis, particularly for embedded systems and reverse engineering workflows. Traditional brute-force approaches become computationally infeasible for 64-bit address spaces, requiring innovative mathematical techniques to achieve practical performance.

### Core Algorithm Architecture

```mermaid
flowchart TB
    subgraph "Input Processing"
        firmware_file["Firmware Binary"]
        string_extractor["String Pattern Extraction"]
        pointer_interpreter["Pointer Value Interpretation"]
    end
    
    subgraph "Mathematical Processing"
        string_addresses["String Address Set"]
        pointer_targets["Pointer Target Set"]
        modulo_reduction["Modulo Space Reduction"]
        fft_correlation["FFT Cross-Correlation"]
        crt_solver["Chinese Remainder Theorem"]
    end
    
    subgraph "Output Generation"
        base_offset["Calculated Base Offset"]
        validation["Range Validation"]
    end
    
    firmware_file --> string_extractor
    firmware_file --> pointer_interpreter
    string_extractor --> string_addresses
    pointer_interpreter --> pointer_targets
    string_addresses --> modulo_reduction
    pointer_targets --> modulo_reduction
    modulo_reduction --> fft_correlation
    fft_correlation --> crt_solver
    crt_solver --> base_offset
    base_offset --> validation
```

The algorithm correlates string locations with pointer target addresses by treating overlap detection as a cross-correlation problem. This mathematical transformation enables the use of FFT-based convolution theorem implementation, reducing computational complexity from exponential to logarithmic scaling.

**Sources:** [README.md:32-50]()

## System Architecture and Code Structure

### Implementation Components

```mermaid
graph TB
    subgraph "allyourbase.py Main Module"
        main_function["main() entry point"]
        string_finder["String extraction logic"]
        pointer_parser["Pointer interpretation"]
        correlation_engine["FFT correlation engine"]
        crt_calculator["CRT solver implementation"]
    end
    
    subgraph "External Dependencies"
        numpy_fft["numpy.fft module"]
        numpy_arrays["numpy arrays"]
        python_math["Python math library"]
    end
    
    subgraph "Command Line Interface"
        argparse_params["CLI parameter parsing"]
        progress_output["Progress indicators"]
        result_formatter["Output formatting"]
    end
    
    main_function --> string_finder
    main_function --> pointer_parser
    string_finder --> correlation_engine
    pointer_parser --> correlation_engine
    correlation_engine --> crt_calculator
    correlation_engine --> numpy_fft
    correlation_engine --> numpy_arrays
    crt_calculator --> python_math
    main_function --> argparse_params
    main_function --> progress_output
    crt_calculator --> result_formatter
```

The system maintains clear separation between data extraction, mathematical processing, and result presentation phases. The `allyourbase.py` script serves as both the implementation module and command-line interface, with numpy providing the underlying mathematical operations for FFT computation.

**Sources:** [README.md:1-54]()

## Key Capabilities and Features

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| String Detection | UTF-8 NUL-terminated pattern matching | Identify string locations in firmware |
| Pointer Analysis | Configurable endianness and size support | Extract potential pointer values |
| FFT Correlation | numpy rfft/irfft operations | Efficient overlap detection |
| CRT Solving | Coprime modulo space reduction | Global offset reconstruction |
| Memory Efficiency | Linear scaling with file size | Handle large firmware images |
| Extensibility | Simple, modifiable codebase | Custom heuristic implementation |

The tool supports multiple pointer configurations through command-line parameters:
- `-n`: Minimum string length in unicode codepoints
- `-l`: Pointer length in bytes (supports 32-bit and 64-bit)
- `-e`: Endianness specification (little/big)
- `-a`: Pointer alignment requirements
- `-f`: Slack factor for accuracy/performance tuning

**Sources:** [README.md:20-29]()

## Dependencies and Requirements

The system requires Python 3.x with numpy >= 1.0.0 for mathematical operations. The dependency footprint is intentionally minimal to maintain portability and ease of deployment in various analysis environments.

```mermaid
graph LR
    subgraph "Core System"
        allyourbase_py["allyourbase.py"]
    end
    
    subgraph "Runtime Dependencies"
        python3["Python 3.x"]
        numpy_lib["numpy >= 1.0.0"]
    end
    
    subgraph "Development Dependencies"
        requirements_txt["requirements.txt"]
        mit_license["MIT LICENSE"]
    end
    
    allyourbase_py --> python3
    allyourbase_py --> numpy_lib
    requirements_txt --> numpy_lib
    mit_license --> allyourbase_py
```

The MIT license provides broad usage permissions for both commercial and non-commercial applications, making the tool suitable for integration into larger firmware analysis workflows.

**Sources:** [README.md:51-54](), requirements.txt, LICENSE

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides instructions for installing and configuring the allyourbase firmware analysis tool. It covers system requirements, dependency installation, and initial setup verification to ensure the tool is ready for firmware base address detection.

For information about using the tool after installation, see [Quick Start Guide](#1.2). For detailed command-line parameter reference, see [Command Line Interface](#2.1).

## System Requirements

The allyourbase tool has minimal system requirements and is designed to be lightweight and portable:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Python | 3.x | Required for script execution |
| Memory | Varies with file size | RAM usage grows linearly with firmware image size |
| Storage | < 50 KB | For script and minimal dependencies |
| Platform | Cross-platform | Works on Linux, macOS, Windows |

### Memory Considerations

As noted in the documentation, memory usage grows linearly with filesize but has a high constant factor. For firmware images in the 10s of MBs, ensure sufficient available RAM (typically 1-2 GB recommended for comfortable operation).

**Sources:** [README.md:6-6]()

## Dependency Installation

The allyourbase tool has a single external dependency that must be installed before use.

### Required Dependencies

```mermaid
graph TB
    subgraph "allyourbase Dependencies"
        A["allyourbase.py<br/>Main Script"]
        B["numpy>=1<br/>Numerical Computing"]
        C["Python 3.x<br/>Runtime Environment"]
    end
    
    subgraph "Installation Sources"
        D["requirements.txt<br/>Dependency Specification"]
        E["PyPI Repository<br/>Package Source"]
    end
    
    A --> B
    A --> C
    D --> B
    E --> B
    
    style A fill:#e8f5e8
    style B fill:#fff3e0
    style D fill:#e3f2fd
```

### Installing numpy

The primary dependency is specified in the requirements file:

**Option 1: Using pip with requirements file**
```bash
pip install -r requirements.txt
```

**Option 2: Direct installation**
```bash
pip install "numpy>=1"
```

**Option 3: Using conda (alternative)**
```bash
conda install numpy
```

The minimum version requirement is numpy 1.0, though any modern version will work. The tool uses numpy for FFT operations critical to its cross-correlation algorithm.

**Sources:** [requirements.txt:1-1]()

## Installation Process

### Step 1: Download the Script

The allyourbase tool is distributed as a single Python script. Download or clone the repository:

```bash
git clone https://github.com/8051Enthusiast/allyourbase
cd allyourbase
```

### Step 2: Install Dependencies

Install the required numpy package:

```bash
pip install -r requirements.txt
```

### Step 3: Make Script Executable (Linux/macOS)

```bash
chmod +x allyourbase.py
```

### Installation Verification Flow

```mermaid
flowchart TD
    A["Start Installation"] --> B["Check Python 3.x"]
    B --> C["Install numpy>=1"]
    C --> D["Download allyourbase.py"]
    D --> E["Set Execute Permissions"]
    E --> F["Run Test Command"]
    F --> G{"Successful Output?"}
    G -->|Yes| H["Installation Complete"]
    G -->|No| I["Check Dependencies"]
    I --> J["Verify Python Path"]
    J --> K["Reinstall numpy"]
    K --> F
    
    style H fill:#e8f5e8
    style I fill:#ffebee
```

**Sources:** [README.md:14-18](), [requirements.txt:1-1]()

## Verification

### Basic Functionality Test

Verify the installation by running the tool with the example from the documentation:

```bash
./allyourbase.py -n 5 -l 8 -e little /usr/bin/ls
```

Expected output format:
```
Found 630 strings
4/4
Offset: 0x11ffffefc0
```

The exact offset value will vary depending on your system, but the tool should:
1. Report finding strings in the target file
2. Show progress indicators (e.g., "4/4")
3. Output a calculated offset in hexadecimal format

### Dependency Verification

Verify numpy is properly installed and accessible:

```bash
python -c "import numpy; print(f'numpy version: {numpy.__version__}')"
```

### Command-Line Parameter Test

Test that all command-line parameters are recognized:

```bash
./allyourbase.py --help
```

This should display usage information without errors, confirming the script is properly executable and can parse command-line arguments.

**Sources:** [README.md:14-18](), [README.md:23-29]()

## Post-Installation Configuration

### Script Path Setup

For convenience, you may want to add the allyourbase script to your system PATH or create an alias:

**Option 1: Add to PATH**
```bash
export PATH="$PATH:/path/to/allyourbase"
```

**Option 2: Create alias**
```bash
alias allyourbase='/path/to/allyourbase/allyourbase.py'
```

### Parameter Configuration

```mermaid
graph LR
    subgraph "Core Parameters"
        A["n: min_string_length<br/>Default varies"]
        B["l: pointer_length<br/>4 or 8 bytes"]
        C["e: endianness<br/>little or big"]
    end
    
    subgraph "Advanced Parameters"
        D["a: alignment<br/>Defaults to pointer length"]
        E["f: slack_factor<br/>Accuracy vs performance"]
    end
    
    subgraph "allyourbase.py Processing"
        F["String Extraction"]
        G["Pointer Analysis"]
        H["Cross-Correlation"]
    end
    
    A --> F
    B --> G
    C --> G
    D --> G
    E --> H
    F --> H
    G --> H
```

The tool requires no permanent configuration files. All parameters are specified at runtime via command-line arguments. Review the parameter meanings:

- `-n`: Minimum string length in Unicode codepoints
- `-l`: Pointer size in bytes (typically 4 for 32-bit, 8 for 64-bit)
- `-e`: Endianness (little/big)
- `-a`: Pointer alignment (optional)
- `-f`: Slack factor for accuracy tuning (optional)

**Sources:** [README.md:23-29]()

## Common Installation Issues

| Issue | Symptoms | Solution |
|-------|----------|----------|
| numpy not found | ImportError when running script | Install numpy: `pip install numpy` |
| Permission denied | Cannot execute script | Run `chmod +x allyourbase.py` |
| Python not found | Command not recognized | Ensure Python 3.x is installed and in PATH |
| Memory errors | Script crashes on large files | Increase available RAM or use smaller test files |

The tool is designed to be simple and self-contained, so most issues relate to basic Python environment setup rather than complex configuration problems.

**Sources:** [README.md:6-8](), [requirements.txt:1-1]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides a simple walkthrough for running the `allyourbase.py` tool with basic examples and interpreting results. It covers the essential steps to analyze a firmware binary and determine its base address using string-pointer correlation.

For installation instructions, see [Installation and Setup](#1.1). For detailed command line options, see [Command Line Interface](#2.1). For understanding how the algorithm works, see [Algorithm Overview](#3.1).

## Basic Usage Workflow

The following diagram shows the essential steps for using allyourbase:

```mermaid
flowchart TD
    A["User selects firmware binary file"] --> B["Choose pointer parameters<br/>(-l for size, -e for endianness)"]
    B --> C["Set string parameters<br/>(-n for minimum length)"]
    C --> D["Execute allyourbase.py command"]
    D --> E["Review string count output"]
    E --> F["Monitor progress indicators"]
    F --> G["Interpret calculated offset"]
    G --> H["Validate result reasonableness"]
    
    style A fill:#f9f9f9
    style G fill:#e8f5e9
    style H fill:#e8f5e9
```

Sources: [README.md:11-18](), [README.md:20-29]()

## Simple Example

The most straightforward way to start is with a common binary file. Here's the basic command pattern using the example from the documentation:

```bash
./allyourbase.py -n 5 -l 8 -e little /usr/bin/ls
```

This command analyzes the `/usr/bin/ls` binary with these parameters:
- `-n 5`: Look for strings at least 5 Unicode codepoints long
- `-l 8`: Treat data as 8-byte (64-bit) pointers  
- `-e little`: Use little-endian byte ordering

**Expected Output:**
```
Found 630 strings
4/4
Offset: 0x11ffffefc0
```

Sources: [README.md:13-18]()

## Understanding Basic Output

The output provides three key pieces of information:

| Output Element | Meaning | Example Value |
|---|---|---|
| `Found X strings` | Number of valid string sequences extracted from binary | `Found 630 strings` |
| `N/M` | Progress indicator showing current/total processing steps | `4/4` |
| `Offset: 0xHEX` | Calculated base address offset in hexadecimal | `Offset: 0x11ffffefc0` |

The offset represents the difference between where the binary expects to be loaded in memory versus its position in the file. This is the primary result of the analysis.

Sources: [README.md:15-17]()

## Data Flow Through allyourbase.py

This diagram shows how the main script processes input data to produce the base address:

```mermaid
flowchart LR
    A["firmware_binary"] --> B["string_extraction"]
    A --> C["pointer_extraction"] 
    D["-n parameter"] --> B
    E["-l parameter"] --> C
    F["-e parameter"] --> C
    G["-a parameter"] --> C
    B --> H["string_addresses_set"]
    C --> I["pointer_targets_set"]
    H --> J["cross_correlation_engine"]
    I --> J
    H --> K["progress_output"]
    J --> L["base_offset_calculation"]
    L --> M["final_offset_result"]
    
    style A fill:#f9f9f9
    style M fill:#e8f5e9
```

Sources: [README.md:32-46]()

## Common Usage Patterns

### 32-bit ARM Firmware (Little Endian)
```bash
./allyourbase.py -n 4 -l 4 -e little firmware.bin
```

### 64-bit x86 Binary (Little Endian)  
```bash
./allyourbase.py -n 5 -l 8 -e little binary_file
```

### MIPS Firmware (Big Endian)
```bash
./allyourbase.py -n 4 -l 4 -e big mips_firmware.bin
```

### High Accuracy Analysis (Slower)
```bash
./allyourbase.py -n 3 -l 4 -e little -f 10 firmware.bin
```

Sources: [README.md:23-29]()

## Parameter Selection Guidelines

| Parameter | Typical Values | When to Adjust |
|---|---|---|
| `-n` (string length) | 4-6 for firmware, 5+ for applications | Lower for more strings, higher for fewer false positives |
| `-l` (pointer size) | 4 for 32-bit, 8 for 64-bit | Match target architecture |
| `-e` (endianness) | `little` for x86/ARM, `big` for some MIPS | Match target architecture |
| `-a` (alignment) | Usually matches `-l` value | Adjust if pointers have unusual alignment |
| `-f` (slack factor) | Default is sufficient | Increase for noisy binaries |

Sources: [README.md:23-29](), [README.md:48-49]()

## Next Steps

After getting a basic result:

1. **Validate the offset**: Check if the calculated offset makes sense for your target architecture
2. **Experiment with parameters**: Try different `-n` values if results seem unreliable  
3. **Use in analysis tools**: Apply the offset in disassemblers or debuggers
4. **Understand limitations**: See [Understanding Results](#2.2) for interpreting reliability

For advanced usage and parameter tuning, see [Command Line Interface](#2.1). For troubleshooting unexpected results, see [Understanding Results](#2.2).

Sources: [README.md:8-9]()

---

# Page: User Guide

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

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [allyourbase.py](allyourbase.py)

</details>



This document provides comprehensive reference material for the command line interface of the allyourbase tool. It covers all available parameters, their effects on analysis behavior, and practical usage patterns.

For information about interpreting the results produced by these commands, see [Understanding Results](#2.2). For the underlying technical implementation of how these parameters affect the analysis algorithm, see [Technical Implementation](#3).

## Basic Usage Syntax

The allyourbase tool is invoked as a command line script with the following general syntax:

```bash
./allyourbase.py [OPTIONS] <file>
```

The tool requires a binary file path and the pointer length parameter (`-l`) as mandatory inputs. All other parameters have sensible defaults but can be customized based on the target firmware characteristics.

**Sources:** [allyourbase.py:91-103](), [README.md:14-18]()

## Command Line Parameters

### Parameter Reference Table

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `file` | string | Yes | - | Path to the binary firmware file to analyze |
| `-n N` | integer | No | 5 | Minimum length of strings to search for (in Unicode codepoints) |
| `-l L` | integer | Yes | - | Length of pointers in bytes (4 for 32-bit, 8 for 64-bit) |
| `-e {little,big}` | choice | No | `little` | Endianness of pointer interpretation |
| `-a A` | integer | No | `args.l` | Alignment requirement for pointers in bytes |
| `-f F` | float | No | calculated | Slack factor affecting accuracy vs performance tradeoff |

**Sources:** [allyourbase.py:92-102](), [README.md:23-29]()

### Parameter Details

#### File Path (Positional)
The target binary file for analysis. This should be a firmware image, executable, or any binary file containing both string data and pointer references.

#### String Length (`-n`)
Controls the minimum length threshold for string detection by the `get_string_addresses` function. Shorter strings are ignored to reduce noise from random byte sequences that might accidentally match UTF-8 patterns.

#### Pointer Length (`-l`) 
Specifies the size of memory addresses in the target architecture. This directly affects how the `get_pointed_addresses` function interprets byte sequences as memory addresses.

- `4`: 32-bit pointers (addresses up to 0xFFFFFFFF)
- `8`: 64-bit pointers (addresses up to 0xFFFFFFFFFFFFFFFF)

#### Endianness (`-e`)
Determines byte order interpretation for multi-byte pointer values in the `int.from_bytes` call within `get_pointed_addresses`.

#### Alignment (`-a`)
Sets the byte alignment requirement for pointer locations. The analysis will only consider pointer candidates at offsets that are multiples of this value. Defaults to the pointer length to match typical architectural alignment requirements.

#### Slack Factor (`-f`)
Controls the size of modular arithmetic operations in the correlation analysis. Higher values increase memory usage and computation time but improve accuracy by reducing noise floor in the cross-correlation.

**Sources:** [allyourbase.py:105-111](), [allyourbase.py:26-36](), [README.md:48-50]()

## CLI Argument Processing Flow

```mermaid
flowchart TD
    A["argparse.ArgumentParser()"] --> B["parser.add_argument('file')"]
    A --> C["parser.add_argument('-n', default=5)"]
    A --> D["parser.add_argument('-l', required=True)"]
    A --> E["parser.add_argument('-e', default='little')"]
    A --> F["parser.add_argument('-a')"]
    A --> G["parser.add_argument('-f')"]
    
    H["args = parser.parse_args()"] --> I{"args.a is None?"}
    I -->|Yes| J["args.a = args.l"]
    I -->|No| K["Use provided alignment"]
    
    J --> L{"args.f is None?"}
    K --> L
    L -->|Yes| M["args.f = min(1.0, 16.0 / args.a)"]
    L -->|No| N["Use provided slack factor"]
    
    M --> O["get_string_addresses(b, args.n)"]
    N --> O
    O --> P["get_pointed_addresses(b, args.e, args.l, args.a)"]
    P --> Q["find_coprime_numbers(len(b) * args.f, 2**(args.l*8) + len(b))"]
```

**Sources:** [allyourbase.py:91-120]()

## Parameter Impact on Core Functions

```mermaid
flowchart LR
    subgraph "CLI Parameters"
        A["-n: string_length"]
        B["-l: pointer_length"] 
        C["-e: endianness"]
        D["-a: alignment"]
        E["-f: slack_factor"]
        F["file: binary_path"]
    end
    
    subgraph "Core Functions"
        G["get_string_addresses()"]
        H["get_pointed_addresses()"]
        I["find_coprime_numbers()"]
        J["find_max_overlap()"]
    end
    
    F --> G
    A --> G
    F --> H
    B --> H
    C --> H
    D --> H
    E --> I
    B --> I
    
    G --> J
    H --> J
    I --> J
```

**Sources:** [allyourbase.py:10-88]()

## Usage Examples

### Basic 32-bit Analysis
```bash
./allyourbase.py -l 4 firmware.bin
```
Analyzes a firmware binary assuming 32-bit little-endian pointers with default string length (5 characters) and natural alignment.

### 64-bit Big-Endian Analysis  
```bash
./allyourbase.py -l 8 -e big firmware.bin
```
Configures the tool for 64-bit big-endian architecture analysis.

### High-Accuracy Analysis
```bash
./allyourbase.py -n 8 -l 4 -f 0.5 firmware.bin
```
Uses longer minimum string length and higher slack factor for improved accuracy at the cost of performance.

### Unaligned Pointer Analysis
```bash
./allyourbase.py -l 4 -a 1 firmware.bin
```
Searches for pointers at every byte offset rather than only aligned locations.

**Sources:** [README.md:13-18]()

## Default Value Calculation Logic

The tool implements intelligent defaults for optional parameters:

### Alignment Default
```python
if args.a is None:
    args.a = args.l
```
When alignment is not specified, it defaults to the pointer length, matching typical architectural requirements where N-byte pointers are N-byte aligned.

### Slack Factor Default
```python
if args.f is None:
    args.f = min(1.0, 16.0 / args.a)
```
The default slack factor ensures the ratio of potential pointers to modulus size stays below 1/16, maintaining acceptable noise levels in the cross-correlation analysis.

**Sources:** [allyourbase.py:105-111]()

## Output and Progress Reporting

The CLI interface provides progress feedback during analysis:

- **String count**: Reports the number of valid strings found with `Found {len(strings)} strings`
- **Progress counter**: Shows modulus processing progress as `{current}/{total}`
- **Final result**: Displays the calculated offset in hexadecimal format or reports failure

Progress information is sent to stderr while the final result goes to stdout, allowing for easy redirection in shell scripts.

**Sources:** [allyourbase.py:66-128]()

---

# Page: Understanding Results

# Understanding Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [allyourbase.py](allyourbase.py)

</details>



This page explains how to interpret the output from allyourbase, including what the calculated offset represents, the different types of results you may encounter, and indicators that suggest when results might be unreliable. For information about command line parameters that affect the analysis, see [Command Line Interface](#2.1). For technical details about how the algorithm works, see [Algorithm Overview](#3.1).

## Output Components

The allyourbase tool produces several types of output during execution, each providing different information about the analysis process and results.

### Progress Information

During execution, allyourbase displays progress information to help you understand what the tool is doing:

| Output Type | Example | Meaning |
|-------------|---------|---------|
| String Count | `Found 630 strings` | Number of valid UTF-8 strings discovered in the binary |
| Correlation Progress | `4/4` | Current/total modulo calculations for cross-correlation |

The string count comes from the `get_string_addresses()` function and indicates how many NUL-terminated UTF-8 strings of the specified minimum length were found. A very low count (< 10) may indicate the binary has few embedded strings or the minimum length parameter is too high.

The correlation progress shows the current modulo being processed out of the total number of coprime modulos needed for the Chinese Remainder Theorem calculation.

Sources: [allyourbase.py:116](), [allyourbase.py:79-81]()

### Result Categories

The final offset calculation can produce three distinct types of results:

```mermaid
flowchart TD
    A["`offset = find_max_overlap(pointers, strings, modulos)`"]
    B["`negative_offset = math.prod(modulos) - offset`"]
    C{"`negative_offset < len(b)`"}
    D{"`offset < 2**(args.l*8)`"}
    E["`Offset: -{negative_offset:#x}`"]
    F["`Offset: {offset:#x}`"]
    G["`Offset: not found`"]
    
    A --> B
    B --> C
    C -->|Yes| E
    C -->|No| D
    D -->|Yes| F
    D -->|No| G
```

Sources: [allyourbase.py:120-128]()

## Interpreting Offset Values

### Positive Offsets

When allyourbase outputs a positive offset like `Offset: 0x11ffffefc0`, this represents the base address where the firmware image should be loaded in memory. This value indicates that:

- The binary was likely designed to run at this specific memory address
- Pointers within the binary reference memory locations relative to this base
- The correlation algorithm found strong alignment between string locations and pointer targets

### Negative Offsets

A negative offset like `Offset: -0x1000` indicates the tool calculated a base address that, when represented in the available address space, appears as a negative number. This typically means:

- The firmware uses memory mapping that results in high memory addresses
- The calculated offset wraps around the address space defined by the pointer size
- The result should be interpreted as `address_space_size - displayed_value`

### "Not Found" Results

When allyourbase outputs `Offset: not found`, the algorithm could not determine a reliable base address. This occurs when:

- The calculated offset exceeds the maximum address space for the pointer size
- No clear correlation peak was detected between string and pointer addresses
- The binary may not follow expected pointer/string patterns

Sources: [allyourbase.py:122-128]()

## Result Reliability Indicators

### String Count Analysis

The number of strings found provides the first reliability indicator:

| String Count Range | Reliability Assessment |
|-------------------|----------------------|
| 0-10 | Low reliability - insufficient data for correlation |
| 10-100 | Moderate reliability - may work for simple binaries |
| 100+ | High reliability - sufficient data for robust analysis |

Low string counts may indicate:
- Binary uses different string encoding (not UTF-8)
- Strings are shorter than the minimum length parameter
- Binary has been stripped or compressed
- Incorrect minimum string length setting

Sources: [allyourbase.py:115-116]()

### Mathematical Convergence

The tool uses the Chinese Remainder Theorem to combine results from multiple modulo calculations. Strong results typically show:

- Consistent correlation peaks across all modulo values
- Clear distinction between signal and noise in FFT correlation
- Convergence to a single offset value within the address space

```mermaid
flowchart LR
    A["`A: set[int]` (strings)"]
    B["`B: set[int]` (pointers)"]
    C["`modulos: list[int]`"]
    D["`find_max_overlap(A, B, modulos)`"]
    E["`np.fft.rfft(a) * np.fft.rfft(b)`"]
    F["`np.argmax(corr)`"]
    G["`Chinese Remainder Theorem`"]
    H["`Final Offset`"]
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

Sources: [allyourbase.py:59-87]()

## Troubleshooting Common Issues

### False Positives

Results may be unreliable when:

- **Sparse pointer distribution**: Few actual pointers in the binary create weak correlation signals
- **Regular patterns**: Repeated data structures may create artificial correlation peaks
- **Compressed data**: Packed or encrypted sections interfere with string/pointer detection

### Parameter Sensitivity

Result accuracy depends heavily on correct parameter selection:

- **Pointer length (`-l`)**: Must match the target architecture (4 for 32-bit, 8 for 64-bit)
- **Endianness (`-e`)**: Must match the target processor byte order
- **String length (`-n`)**: Too low creates noise, too high reduces available data
- **Slack factor (`-f`)**: Higher values improve accuracy but increase processing time

### Address Space Constraints

The algorithm assumes the base address falls within the addressable space defined by the pointer size. For unusual memory layouts or specialized embedded systems, manual verification of the calculated offset may be necessary.

Sources: [allyourbase.py:90-128](), [README.md:20-29]()

---

# Page: Technical Implementation

# Technical Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [allyourbase.py](allyourbase.py)

</details>



This document provides a comprehensive technical overview of how the allyourbase system works internally, covering the core algorithms, data structures, and implementation details. This material is intended for developers who need to understand the technical foundation of the system, whether for modification, debugging, or educational purposes.

For detailed explanations of the underlying mathematical concepts, see [Mathematical Foundations](#3.2). For step-by-step algorithm details, see [Algorithm Overview](#3.1). For specific function documentation, see [Function Reference](#3.4).

## System Overview

The allyourbase system implements a firmware base address detection algorithm using statistical correlation between string locations and pointer target addresses. The core insight is that strings embedded in firmware often have pointers referencing them, and the correlation pattern reveals the base address where the firmware is loaded in memory.

The system operates on raw binary data and uses advanced mathematical techniques to efficiently solve what would otherwise be a computationally intractable brute-force search problem across 64-bit address spaces.

**Core Data Processing Pipeline**

```mermaid
flowchart TD
    A[Binary File Input] --> B["get_string_addresses()"]
    A --> C["get_pointed_addresses()"]
    B --> D["String Address Set"]
    C --> E["Pointer Target Set"]
    F["find_coprime_numbers()"] --> G["Modulo List"]
    D --> H["find_max_overlap()"]
    E --> H
    G --> H
    H --> I["Chinese Remainder Theorem"]
    I --> J["Base Address Offset"]
    
    subgraph "FFT Processing"
        H --> K["numpy.fft.rfft()"]
        K --> L["Convolution"]
        L --> M["numpy.fft.irfft()"]
        M --> N["numpy.argmax()"]
    end
    
    N --> I
```

Sources: [allyourbase.py:90-129](), [README.md:31-50]()

## Core Algorithm Components

The implementation consists of four primary functional components that map directly to the mathematical approach described in the algorithm documentation:

| Component | Function | Purpose |
|-----------|----------|---------|
| String Extraction | `get_string_addresses()` | Identifies UTF-8 NUL-terminated strings using regex |
| Pointer Analysis | `get_pointed_addresses()` | Interprets aligned byte sequences as memory pointers |
| Modular Arithmetic Setup | `find_coprime_numbers()` | Generates coprime moduli for Chinese Remainder Theorem |
| Correlation Engine | `find_max_overlap()` | Performs FFT-based cross-correlation and CRT reconstruction |

**Function Interaction Architecture**

```mermaid
graph TB
    subgraph "main execution"
        A["argparse"] --> B["file read"]
        B --> C["get_string_addresses"]
        B --> D["get_pointed_addresses"]
        E["find_coprime_numbers"] --> F["find_max_overlap"]
        C --> F
        D --> F
        F --> G["offset calculation"]
    end
    
    subgraph "get_string_addresses"
        H["re.finditer"] --> I["UTF-8 regex pattern"]
        I --> J["set comprehension"]
    end
    
    subgraph "get_pointed_addresses"
        K["range iteration"] --> L["int.from_bytes"]
        L --> M["endianness handling"]
        M --> N["set collection"]
    end
    
    subgraph "find_coprime_numbers"
        O["math.gcd"] --> P["coprimality test"]
        P --> Q["product calculation"]
    end
    
    subgraph "find_max_overlap"
        R["numpy.zeros"] --> S["indicator vectors"]
        S --> T["numpy.fft.rfft"]
        T --> U["element-wise multiplication"]
        U --> V["numpy.fft.irfft"]
        V --> W["numpy.argmax"]
        W --> X["Chinese Remainder Theorem"]
    end
    
    C --> H
    D --> K
    E --> O
    F --> R
```

Sources: [allyourbase.py:10-88](), [allyourbase.py:90-129]()

## Data Structures and Memory Management

The system uses several key data structures optimized for the correlation algorithm:

**Primary Data Types**

- **String Address Set** (`set[int]`): Contains file offsets where valid UTF-8 strings begin
- **Pointer Target Set** (`set[int]`): Contains all possible memory addresses that pointers could reference
- **Indicator Vectors** (`numpy.ndarray`): Dense arrays representing address presence modulo prime numbers
- **Modulo List** (`list[int]`): Sequence of pairwise coprime integers for Chinese Remainder Theorem

The memory footprint scales linearly with file size due to the indicator vector allocation, with the constant factor determined by the slack factor parameter (`-f`).

Sources: [allyourbase.py:10-36](), [allyourbase.py:59-88]()

## String Detection Implementation

The string detection component uses a carefully crafted regular expression to identify UTF-8 encoded strings with specific characteristics required for reliable base address detection.

**String Pattern Matching Process**

```mermaid
flowchart LR
    A["Binary Data"] --> B["UTF-8 Regex"]
    B --> C["Character Classes"]
    C --> D["Length Validation"]
    D --> E["NUL Termination"]
    E --> F["Offset Collection"]
    
    subgraph "Regex Components"
        G["ASCII printable: 0x20-0x7E"]
        H["2-byte UTF-8: 0xC2-0xDF"]
        I["3-byte UTF-8: 0xE0-0xEF"]
        J["4-byte UTF-8: 0xF0-0xF4"]
        K["Control chars: \\n\\r\\t\\f"]
    end
    
    C --> G
    C --> H
    C --> I
    C --> J
    C --> K
```

The regex pattern at [allyourbase.py:17-22]() deliberately includes overlong encodings and surrogates since the detection is heuristic rather than strict UTF-8 validation.

Sources: [allyourbase.py:10-23]()

## Pointer Interpretation System

The pointer analysis component treats the binary data as a sequence of potential memory pointers, configurable for different architectures and alignment requirements.

**Pointer Processing Configuration**

| Parameter | Variable | Default | Purpose |
|-----------|----------|---------|---------|
| Length | `args.l` | Required | Pointer size in bytes (4 for 32-bit, 8 for 64-bit) |
| Endianness | `args.e` | `little` | Byte order interpretation |
| Alignment | `args.a` | `args.l` | Address alignment constraint |

The `get_pointed_addresses()` function at [allyourbase.py:26-36]() iterates through the binary data at the specified alignment intervals, interpreting each sequence as a pointer value using Python's `int.from_bytes()` with the configured endianness.

Sources: [allyourbase.py:26-36](), [allyourbase.py:105-107]()

## Performance and Scalability Characteristics

The implementation achieves efficiency through several key design decisions:

1. **Linear Memory Scaling**: Memory usage grows linearly with file size due to indicator vector allocation
2. **FFT Optimization**: Cross-correlation uses FFT for O(n log n) complexity instead of O(n²) brute force
3. **Modular Reduction**: Address space reduction via coprime moduli makes large address spaces tractable
4. **Configurable Precision**: Slack factor (`-f`) allows trading memory/time for accuracy

The system can handle firmware images in the tens of megabytes, with the primary limitation being available RAM for the indicator vectors used in the FFT calculations.

Sources: [README.md:6-7](), [allyourbase.py:108-112](), [allyourbase.py:118-119]()

---

# Page: Algorithm Overview

# Algorithm Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [allyourbase.py](allyourbase.py)

</details>



This document explains the high-level algorithmic approach used by allyourbase to determine the base loading address of firmware images through string-pointer correlation analysis. For detailed mathematical foundations including FFT-based cross-correlation and the Chinese Remainder Theorem, see [Mathematical Foundations](#3.2). For implementation details and code structure, see [Code Architecture](#3.3).

## Core Problem and Solution Approach

The fundamental challenge in firmware analysis is determining the base address where a binary image will be loaded in memory. Without this information, absolute addresses within the firmware cannot be correctly interpreted.

The allyourbase algorithm solves this by exploiting a key insight: firmware binaries typically contain both string literals and pointers that reference those strings. When the firmware is loaded at its correct base address, these pointer values will align with the actual memory locations of the strings they reference.

## Algorithm Components and Data Flow

The algorithm operates through four main phases, each implemented by specific functions in the codebase:

```mermaid
flowchart TD
    Input["Binary Firmware Image"]
    
    StringExtraction["get_string_addresses()"]
    PointerExtraction["get_pointed_addresses()"]
    
    StringSet["String Address Set"]
    PointerSet["Pointer Target Set"]
    
    ModuloReduction["find_coprime_numbers()"]
    CoprimeList["Coprime Moduli List"]
    
    CrossCorrelation["find_max_overlap()"]
    BaseAddress["Calculated Base Address"]
    
    Input --> StringExtraction
    Input --> PointerExtraction
    
    StringExtraction --> StringSet
    PointerExtraction --> PointerSet
    
    StringSet --> CrossCorrelation
    PointerSet --> CrossCorrelation
    CoprimeList --> CrossCorrelation
    
    ModuloReduction --> CoprimeList
    CrossCorrelation --> BaseAddress
```

**Sources:** [allyourbase.py:10-129](), [README.md:31-50]()

### Phase 1: String Address Extraction

The `get_string_addresses()` function identifies UTF-8 encoded, NUL-terminated strings within the binary and records their file offsets. This creates a set of addresses where string literals are stored in the firmware image.

```mermaid
graph LR
    Binary["Firmware Binary"]
    Regex["UTF-8 String Regex Pattern"]
    StringSet["Set of String Addresses"]
    
    Binary --> Regex
    Regex --> StringSet
    
    RegexPattern["rb'(?:[\n\r\t\f\x20-\x7E\n]|[\xC2-\xDF][\x80-\xBF]|[\xE0-\xEF][\x80-\xBF]{2}|[\xF0-\xF4][\x80-\xBF]{3}){n,}\x00'"]
```

**Sources:** [allyourbase.py:10-23](), [README.md:33]()

### Phase 2: Pointer Target Address Extraction

The `get_pointed_addresses()` function interprets aligned byte sequences throughout the binary as potential pointers, extracting the target addresses they would point to when loaded in memory. This creates a set of addresses that pointers within the firmware reference.

| Parameter | Purpose | Code Reference |
|-----------|---------|----------------|
| `endian` | Byte order for pointer interpretation | [allyourbase.py:26-36]() |
| `length` | Pointer size in bytes (4 for 32-bit, 8 for 64-bit) | [allyourbase.py:26-36]() |
| `align` | Alignment boundary for pointer scanning | [allyourbase.py:26-36]() |

**Sources:** [allyourbase.py:26-36](), [README.md:34]()

### Phase 3: Overlap Correlation Analysis

The core algorithmic insight is that the correct base address will maximize the overlap between the string address set and the pointer target address set. However, brute-force testing of all possible base addresses is computationally infeasible for large address spaces.

```mermaid
graph TB
    subgraph "Conceptual Problem"
        StringAddrs["String Addresses<br/>{0x1000, 0x2000, 0x3000}"]
        PointerTargets["Pointer Targets<br/>{0x401000, 0x402000, 0x403000}"]
        BaseOffset["Base Address Offset<br/>0x400000"]
    end
    
    subgraph "Mathematical Solution"
        ModularReduction["find_coprime_numbers()"]
        FFTCorrelation["FFT Cross-Correlation<br/>np.fft.rfft() × np.fft.rfft()"]
        ChineseRemainder["Chinese Remainder Theorem<br/>Combine modular results"]
    end
    
    StringAddrs --> FFTCorrelation
    PointerTargets --> FFTCorrelation
    ModularReduction --> ChineseRemainder
    FFTCorrelation --> ChineseRemainder
    ChineseRemainder --> BaseOffset
```

**Sources:** [allyourbase.py:59-88](), [README.md:36-49]()

### Phase 4: Modular Arithmetic Optimization

To make the correlation analysis computationally tractable, the algorithm employs modular arithmetic. The `find_coprime_numbers()` function generates a set of pairwise coprime moduli, and correlation is performed in each modular space separately.

The `find_max_overlap()` function then uses the Chinese Remainder Theorem to reconstruct the global offset from the individual modular results.

**Sources:** [allyourbase.py:39-56](), [allyourbase.py:59-88](), [README.md:45-46]()

## Why This Approach Works

The algorithm leverages several key properties of firmware binaries:

1. **String-Pointer Correlation**: Firmware typically contains string literals referenced by pointers elsewhere in the code
2. **Address Space Sparsity**: Valid pointer targets and string locations occupy only a small fraction of the total address space
3. **Mathematical Efficiency**: Cross-correlation via FFT reduces computational complexity from O(n²) to O(n log n)
4. **Modular Decomposition**: Using coprime moduli allows reconstruction of results in the full address space while working in smaller modular spaces

## Noise Handling and Accuracy

The algorithm accounts for spurious correlations through the slack factor parameter (`-f` flag), which controls the ratio of potential pointers to modulus size. This helps distinguish genuine string-pointer correlations from random alignments in the binary data.

```mermaid
graph LR
    SlackFactor["Slack Factor (-f)"]
    ModulusSize["Modulus Size"]
    NoiseFloor["Correlation Noise Floor"]
    Accuracy["Detection Accuracy"]
    
    SlackFactor --> ModulusSize
    ModulusSize --> NoiseFloor
    NoiseFloor --> Accuracy
```

**Sources:** [allyourbase.py:108-112](), [README.md:48-49]()

---

# Page: Mathematical Foundations

# Mathematical Foundations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [allyourbase.py](allyourbase.py)

</details>



This page provides a detailed explanation of the mathematical techniques underlying the allyourbase base address detection algorithm. The content covers the theoretical foundations of Fast Fourier Transform (FFT) based cross-correlation, the Chinese Remainder Theorem, and modular arithmetic as applied to efficient binary analysis.

For the high-level algorithmic approach and conceptual overview, see [Algorithm Overview](#3.1). For implementation details and code structure, see [Code Architecture](#3.3).

## Problem Formulation

The base address detection problem can be formulated mathematically as finding the optimal offset `k` that maximizes the overlap between two sets of addresses:

- **String Address Set (S)**: Positions where valid UTF-8 strings begin in the binary
- **Pointer Target Set (P)**: Memory addresses referenced by potential pointers in the binary

The objective function is:
```
maximize |{s ∈ S : (s + k) ∈ P}|
```

Where `k` represents the base address offset. A brute-force approach would require evaluating this function for all possible values of `k` in the address space, which is computationally infeasible for 64-bit systems.

Sources: [README.md:36-39](), [allyourbase.py:59-64]()

## Cross-Correlation Theory and FFT Implementation

### Mathematical Foundation

The overlap counting problem is mathematically equivalent to computing the cross-correlation of indicator vectors. For sets A and B, the cross-correlation at offset `τ` is:

```
(A ★ B)[τ] = Σ A[i] · B[i + τ]
```

This transformation allows leveraging the **convolution theorem**: cross-correlation in the time domain equals pointwise multiplication in the frequency domain.

### FFT Implementation Strategy

The core mathematical engine implements this through the following sequence:

```mermaid
graph TD
    A["get_string_addresses()"] --> B["String Set S"]
    C["get_pointed_addresses()"] --> D["Pointer Set P"]
    B --> E["find_max_overlap()"]
    D --> E
    E --> F["Create indicator arrays<br/>a[x % p] += 1 for x in S"]
    E --> G["Create reversed indicator arrays<br/>b[-(x % p)] += 1 for x in P"]
    F --> H["np.fft.rfft(a)"]
    G --> I["np.fft.rfft(b)"]
    H --> J["Element-wise multiplication<br/>rfft(a) * rfft(b)"]
    I --> J
    J --> K["np.fft.irfft(product, p)"]
    K --> L["np.argmax(correlation)"]
    L --> M["Offset modulo p"]
```

The reversal of array B in [allyourbase.py:74]() converts cross-correlation into convolution, enabling the use of FFT-based acceleration.

Sources: [allyourbase.py:68-81](), [README.md:41-42]()

## Modular Arithmetic and Dimensionality Reduction

### Theoretical Basis

Instead of computing correlation across the entire address space, the algorithm reduces the problem modulo a set of carefully chosen integers. For modulus `p`, the correlation is computed in a circular buffer of size `p`:

```
correlation_p[τ] = |{s ∈ S, t ∈ P : (s - t) ≡ τ (mod p)}|
```

This reduction is mathematically sound because:
1. The file size provides an upper bound for meaningful offsets
2. Address patterns in firmware typically don't exhibit strong periodic structure at large moduli

### Implementation Details

The modular reduction is implemented through the indicator vector construction:

```mermaid
flowchart LR
    A["Address Set"] --> B["Modulo Operation<br/>x % p"]
    B --> C["Indicator Vector<br/>size p"]
    C --> D["FFT Processing"]
    
    subgraph "Mathematical Properties"
        E["Preserves relative offsets"]
        F["Reduces computational complexity"]
        G["Maintains correlation structure"]
    end
    
    B -.-> E
    C -.-> F
    D -.-> G
```

Sources: [allyourbase.py:68-74](), [README.md:45-46]()

## Chinese Remainder Theorem Reconstruction

### Theoretical Framework

The Chinese Remainder Theorem (CRT) enables reconstruction of the global offset from modular results. Given coprime moduli `p₁, p₂, ..., pₙ` and corresponding offsets `k₁, k₂, ..., kₙ`, the unique solution modulo `M = ∏pᵢ` is:

```
k ≡ Σᵢ kᵢ · (M/pᵢ) · [(M/pᵢ)⁻¹ mod pᵢ] (mod M)
```

### Implementation

The CRT reconstruction is implemented in [allyourbase.py:84-87]():

```python
M = math.prod(modulos)
k = sum(offset * (M // p) * pow(M // p, -1, p)
        for p, offset in zip(modulos, offsets)) % M
```

The `pow(M // p, -1, p)` computes the modular multiplicative inverse using Python's built-in extended Euclidean algorithm.

```mermaid
graph TB
    subgraph "CRT Input Data"
        A["modulos = [p₁, p₂, ..., pₙ]"]
        B["offsets = [k₁, k₂, ..., kₙ]"]
    end
    
    subgraph "CRT Computation"
        C["M = ∏ pᵢ"]
        D["For each i:<br/>Mᵢ = M / pᵢ"]
        E["yᵢ = Mᵢ⁻¹ mod pᵢ"]
        F["Σ kᵢ · Mᵢ · yᵢ mod M"]
    end
    
    subgraph "Output"
        G["Global offset k"]
    end
    
    A --> C
    A --> D
    B --> F
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources: [allyourbase.py:83-87](), [README.md:46]()

## Coprime Selection Strategy

### Mathematical Requirements

The algorithm requires a set of pairwise coprime integers whose product exceeds the address space. The `find_coprime_numbers` function implements a greedy selection strategy with specific optimizations:

### Selection Algorithm

```mermaid
flowchart TD
    A["Start with n + 1 + (n % 2)<br/>Ensure odd starting point"] --> B["Initialize coprimes = [first_odd]"]
    B --> C["product = first_odd"]
    C --> D["Increment by 2<br/>(only odd numbers)"]
    D --> E["Check gcd(candidate, product) == 1"]
    E --> F{"Is coprime?"}
    F -->|Yes| G["Add to coprimes list<br/>product *= candidate"]
    F -->|No| H["Skip candidate"]
    G --> I{"product > target?"}
    H --> D
    I -->|No| D
    I -->|Yes| J["Return coprimes list"]
```

### Theoretical Justification

The algorithm uses only odd numbers [allyourbase.py:44-47]() because:
1. Unaligned pointers create many addresses differing by multiples of 256
2. Even moduli would create aliasing effects in the correlation
3. Odd moduli avoid these systematic biases

The noise modeling assumes pointer targets follow a binomial distribution modulo each prime, with the `-f` flag controlling the signal-to-noise ratio by adjusting the modulus size relative to the number of pointers.

Sources: [allyourbase.py:39-56](), [README.md:44-49]()

## Mathematical Complexity Analysis

### Time Complexity

The overall algorithm complexity is:
- **FFT Operations**: O(p log p) for each modulus p
- **Total Correlation**: O(Σᵢ pᵢ log pᵢ) where pᵢ are the chosen moduli
- **CRT Reconstruction**: O(n) where n is the number of moduli

### Space Complexity

Memory requirements scale as:
- **Indicator Vectors**: O(Σᵢ pᵢ) for all moduli
- **FFT Workspace**: O(max(pᵢ)) additional temporary space
- **Address Sets**: O(file_size / alignment) for pointer extraction

The linear scaling with file size mentioned in [README.md:6]() comes from the address set storage, while the logarithmic FFT scaling makes large correlations feasible.

### Convergence Properties

The algorithm's accuracy depends on:
1. **Signal Strength**: Number of valid string-pointer correlations
2. **Noise Floor**: Controlled by the `-f` parameter and modulus selection
3. **Address Space Coverage**: Product of coprime moduli must exceed the target address range

Sources: [README.md:6](), [allyourbase.py:108-111](), [README.md:48-49]()

---

# Page: Code Architecture

# Code Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [allyourbase.py](allyourbase.py)

</details>



This document explains the internal code structure and execution flow of the allyourbase tool. It covers how the main functions work together, the data flow through the system, and the architectural patterns used in the implementation. For the mathematical foundations behind the algorithms, see [Mathematical Foundations](#3.2). For detailed function specifications, see [Function Reference](#3.4).

## System Overview

The allyourbase tool is implemented as a single Python module (`allyourbase.py`) with a linear execution architecture. The system follows a pipeline pattern where binary data flows through sequential processing stages: string extraction, pointer extraction, mathematical analysis, and result calculation.

**Execution Flow**
```mermaid
flowchart TD
    A["main entry point"] --> B["argparse.ArgumentParser()"]
    B --> C["open(args.file, 'rb')"]
    C --> D["get_string_addresses()"]
    C --> E["get_pointed_addresses()"]
    D --> F["find_coprime_numbers()"]
    E --> F
    F --> G["find_max_overlap()"]
    G --> H["offset calculation & output"]
    
    D --> I["strings: set[int]"]
    E --> J["pointers: set[int]"]
    F --> K["modulos: list[int]"]
    G --> L["offset: int"]
```

Sources: [allyourbase.py:90-129]()

## Core Function Architecture

The system is organized around four primary processing functions, each with distinct responsibilities and clear input/output contracts.

**Function Dependency Graph**
```mermaid
graph TB
    subgraph "Main Execution Context"
        A["__main__ block"]
        B["argparse argument parsing"]
        C["file I/O operations"]
    end
    
    subgraph "Data Extraction Layer"
        D["get_string_addresses()"]
        E["get_pointed_addresses()"]
    end
    
    subgraph "Mathematical Processing Layer"
        F["find_coprime_numbers()"]
        G["find_max_overlap()"]
    end
    
    subgraph "External Dependencies"
        H["numpy.fft operations"]
        I["math.gcd, math.prod"]
        J["re.finditer"]
    end
    
    A --> B
    A --> C
    C --> D
    C --> E
    B --> F
    D --> G
    E --> G
    F --> G
    
    D --> J
    F --> I
    G --> H
    G --> I
```

Sources: [allyourbase.py:10-87](), [allyourbase.py:90-129]()

## Data Processing Pipeline

The system processes binary firmware data through a well-defined pipeline where each stage transforms the data representation.

| Stage | Input Type | Output Type | Primary Function | Key Parameters |
|-------|------------|-------------|------------------|----------------|
| String Extraction | `bytes` | `set[int]` | `get_string_addresses()` | `n` (min length) |
| Pointer Extraction | `bytes` | `set[int]` | `get_pointed_addresses()` | `endian`, `length`, `align` |
| Modulo Generation | `int`, `int` | `list[int]` | `find_coprime_numbers()` | file size, slack factor |
| Correlation Analysis | `set[int]`, `set[int]`, `list[int]` | `int` | `find_max_overlap()` | A, B, modulos |

**Detailed Data Flow**
```mermaid
flowchart LR
    subgraph "Input Processing"
        A["bytes b"]
        B["args.n"]
        C["args.e, args.l, args.a"]
        D["args.f"]
    end
    
    subgraph "Intermediate Representations"
        E["strings: set[int]<br/>String start offsets"]
        F["pointers: set[int]<br/>Pointer target addresses"]
        G["modulos: list[int]<br/>Coprime numbers"]
    end
    
    subgraph "Processing Functions"
        H["get_string_addresses(b, n)"]
        I["get_pointed_addresses(b, e, l, a)"]
        J["find_coprime_numbers(size, range)"]
    end
    
    subgraph "Analysis Phase"
        K["find_max_overlap(pointers, strings, modulos)"]
        L["FFT correlation per modulo"]
        M["Chinese Remainder Theorem"]
    end
    
    A --> H
    B --> H
    H --> E
    
    A --> I
    C --> I
    I --> F
    
    D --> J
    J --> G
    
    E --> K
    F --> K
    G --> K
    K --> L
    L --> M
```

Sources: [allyourbase.py:10-36](), [allyourbase.py:39-56](), [allyourbase.py:59-87]()

## Key Architectural Patterns

### Functional Programming Style
The system follows a functional programming approach with pure functions that have no side effects (except for progress output in `find_max_overlap()`).

- **Pure Functions**: `get_string_addresses()`, `get_pointed_addresses()`, `find_coprime_numbers()`
- **Immutable Data Structures**: Uses `set[int]` and `list[int]` types without modification
- **Type Annotations**: All functions include complete type hints using modern Python syntax

### Mathematical Abstraction Layer
The correlation analysis is abstracted into a single function that encapsulates complex mathematical operations:

```mermaid
flowchart TB
    subgraph "find_max_overlap() Internal Architecture"
        A["Input: A, B sets, modulos list"]
        B["For each modulo p:"]
        C["Create indicator vectors a, b"]
        D["np.fft.rfft() transforms"]
        E["Element-wise multiplication"]
        F["np.fft.irfft() inverse transform"]
        G["np.argmax() peak detection"]
        H["Collect offsets list"]
        I["Chinese Remainder Theorem"]
        J["Return global offset"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

Sources: [allyourbase.py:59-87]()

### Error Handling and Validation
The system uses implicit validation through Python's type system and numpy operations rather than explicit error checking:

- **File I/O**: Uses context manager (`with open()`) for automatic resource cleanup
- **Numeric Overflow**: Relies on Python's arbitrary precision integers and numpy's numeric stability
- **Invalid Results**: Uses range checking in final output logic to detect failed analysis

### Command Line Interface Design
The argument parsing follows standard Unix conventions with clear parameter semantics:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `file` | `str` | Required | Input binary file path |
| `-n` | `int` | `5` | Minimum string length in codepoints |
| `-l` | `int` | Required | Pointer size in bytes |
| `-e` | `Literal['little', 'big']` | `'little'` | Pointer endianness |
| `-a` | `int` | `args.l` | Pointer alignment in bytes |
| `-f` | `float` | Calculated | Slack factor for accuracy/performance trade-off |

Sources: [allyourbase.py:91-103](), [allyourbase.py:105-112]()

## Memory and Performance Characteristics

The architecture is designed for linear memory scaling and efficient processing of large firmware images:

- **Memory Usage**: O(file_size) for string/pointer sets, O(max_modulo) for FFT operations
- **Time Complexity**: O(file_size) for extraction, O(modulo_count × max_modulo × log(max_modulo)) for correlation
- **Streaming**: File is read entirely into memory as `bytes` object for random access pattern matching

Sources: [allyourbase.py:113-129]()

---

# Page: Function Reference

# Function Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [allyourbase.py](allyourbase.py)

</details>



## Purpose and Scope

This page provides detailed technical documentation for all functions implemented in the allyourbase codebase. It serves as a comprehensive reference for developers who need to understand the internal API, function signatures, parameters, and implementation details.

For algorithmic concepts and mathematical theory, see [Algorithm Overview](#3.1) and [Mathematical Foundations](#3.2). For understanding how these functions work together in the execution flow, see [Code Architecture](#3.3). For command-line parameter details, see [Command Line Interface](#2.1).

## Function Overview

The allyourbase implementation consists of four core functions that work together to detect firmware base addresses through string-pointer correlation analysis.

### Core Function Architecture

```mermaid
graph TB
    subgraph "Data Extraction Functions"
        A[get_string_addresses] --> |"set[int]"| E[find_max_overlap]
        B[get_pointed_addresses] --> |"set[int]"| E
    end
    
    subgraph "Mathematical Support Functions"
        C[find_coprime_numbers] --> |"list[int]"| E
    end
    
    subgraph "Core Analysis Function"
        E[find_max_overlap] --> |"int"| F["Base Offset Result"]
    end
    
    subgraph "Input Parameters"
        G["bytes (binary data)"] --> A
        G --> B
        H["CLI args (n, l, e, a)"] --> A
        H --> B
        I["Computed values"] --> C
    end
    
    subgraph "External Dependencies"
        J["numpy.fft (rfft, irfft)"] --> E
        K["re module"] --> A
        L["math module"] --> C
        L --> E
    end
```

Sources: [allyourbase.py:1-129]()

## Function Documentation

### get_string_addresses

**Purpose**: Extracts UTF-8 string locations from binary data using regex pattern matching.

**Signature**: `get_string_addresses(b: bytes, n: int) -> set[int]`

**Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| `b` | `bytes` | Binary data to search for strings |
| `n` | `int` | Minimum string length in Unicode codepoints |

**Returns**: `set[int]` - Set of byte offsets where qualifying strings begin

**Implementation Details**:
- Uses regex pattern to match UTF-8 sequences: `[\x20-\x7E]`, `[\xC2-\xDF][\x80-\xBF]`, `[\xE0-\xEF][\x80-\xBF]{2}`, `[\xF0-\xF4][\x80-\xBF]{3}`
- Requires NUL termination (`\x00`)
- Accepts overlong encodings and surrogates as heuristic trade-off
- Returns start positions using `re.finditer()`

Sources: [allyourbase.py:10-23]()

### get_pointed_addresses

**Purpose**: Interprets binary data as pointer arrays and extracts target addresses.

**Signature**: `get_pointed_addresses(b: bytes, endian: Literal['little', 'big'], length: int, align: int) -> set[int]`

**Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| `b` | `bytes` | Binary data containing potential pointers |
| `endian` | `Literal['little', 'big']` | Byte order for pointer interpretation |
| `length` | `int` | Pointer size in bytes (typically 4 or 8) |
| `align` | `int` | Alignment boundary for pointer scanning |

**Returns**: `set[int]` - Set of addresses that pointers reference

**Implementation Details**:
- Scans binary data in `align`-byte increments
- Uses `int.from_bytes()` with specified endianness
- Extracts `length`-byte sequences as potential pointers
- No validation of pointer validity (heuristic approach)

Sources: [allyourbase.py:26-36]()

### find_coprime_numbers

**Purpose**: Generates pairwise coprime numbers for Chinese Remainder Theorem application.

**Signature**: `find_coprime_numbers(n: int, m: int) -> list[int]`

**Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| `n` | `int` | Minimum value for coprime numbers |
| `m` | `int` | Target minimum product threshold |

**Returns**: `list[int]` - List of pairwise coprime integers

**Implementation Details**:
- Starts from first odd number greater than `n`
- Uses only odd numbers to avoid alignment artifacts
- Builds product iteratively using `math.gcd()` validation
- Continues until product exceeds threshold `m`

Sources: [allyourbase.py:39-56]()

### find_max_overlap

**Purpose**: Determines optimal offset between string and pointer sets using FFT-based cross-correlation and Chinese Remainder Theorem.

**Signature**: `find_max_overlap(A: set[int], B: set[int], modulos: list[int]) -> int`

**Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| `A` | `set[int]` | First set of addresses (typically pointers) |
| `B` | `set[int]` | Second set of addresses (typically strings) |
| `modulos` | `list[int]` | Coprime moduli for correlation analysis |

**Returns**: `int` - Calculated offset for optimal alignment

**Implementation Details**:

#### Modular Correlation Process

```mermaid
flowchart TD
    subgraph "Per-Modulus Processing"
        A["Create numpy arrays a, b"] --> B["Populate frequency counts"]
        B --> C["Reverse array b for convolution"]
        C --> D["Apply FFT: rfft(a) * rfft(b)"]
        D --> E["Inverse FFT: irfft(result)"]
        E --> F["Find argmax for offset"]
    end
    
    subgraph "Chinese Remainder Theorem"
        G["Collect all modular offsets"] --> H["Calculate M = product of moduli"]
        H --> I["Apply CRT formula with modular inverse"]
        I --> J["Return final offset"]
    end
    
    F --> G
```

- Creates indicator arrays modulo each prime
- Applies convolution theorem: `np.fft.irfft(np.fft.rfft(a) * np.fft.rfft(b), p)`
- Finds peak correlation using `np.argmax()`
- Combines results using Chinese Remainder Theorem
- Includes progress reporting to stderr

Sources: [allyourbase.py:59-87]()

## Function Call Flow

### Main Execution Sequence

```mermaid
sequenceDiagram
    participant Main as "main execution"
    participant GSA as "get_string_addresses"
    participant GPA as "get_pointed_addresses"
    participant FCN as "find_coprime_numbers"
    participant FMO as "find_max_overlap"
    
    Main->>GSA: get_string_addresses(b, args.n)
    GSA-->>Main: strings: set[int]
    
    Main->>GPA: get_pointed_addresses(b, args.e, args.l, args.a)
    GPA-->>Main: pointers: set[int]
    
    Main->>FCN: find_coprime_numbers(len(b)*args.f, 2**(args.l*8)+len(b))
    FCN-->>Main: modulos: list[int]
    
    Main->>FMO: find_max_overlap(pointers, strings, modulos)
    FMO-->>Main: offset: int
    
    Note over Main: Calculate negative_offset<br/>and output result
```

Sources: [allyourbase.py:90-129]()

## Parameter Types and Constants

### Type Definitions

| Type | Usage | Source Location |
|------|-------|-----------------|
| `Literal['little', 'big']` | Endianness specification | [allyourbase.py:6](), [allyourbase.py:26]() |
| `set[int]` | Address collections | [allyourbase.py:10](), [allyourbase.py:26]() |
| `list[int]` | Coprime number sequences | [allyourbase.py:39]() |
| `numpy.ndarray` | FFT computation arrays | [allyourbase.py:68-69]() |

### Key Constants and Formulas

| Constant/Formula | Purpose | Location |
|------------------|---------|----------|
| `{{{n},}}` | Regex quantifier for minimum string length | [allyourbase.py:21]() |
| `rb'\x00'` | NUL termination requirement | [allyourbase.py:22]() |
| `M // p` | Chinese Remainder Theorem coefficient | [allyourbase.py:85]() |
| `pow(M // p, -1, p)` | Modular multiplicative inverse | [allyourbase.py:85]() |

Sources: [allyourbase.py:1-129]()

## Error Handling and Edge Cases

The functions implement minimal error handling, following a "fail-fast" philosophy:

- No validation of input parameters
- Assumes well-formed binary data
- Relies on Python's built-in exceptions for error conditions
- Progress reporting only in `find_max_overlap`

**Critical Dependencies**:
- `numpy` for FFT operations
- `re` module for regex processing
- `math` module for GCD and modular arithmetic

Sources: [allyourbase.py:2-7]()

---

# Page: Development Information

# Development Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [allyourbase.py](allyourbase.py)

</details>



This page provides technical information for developers who want to understand, modify, or contribute to the allyourbase codebase. It covers code organization, extension points, development environment setup, and guidance for implementing custom analysis heuristics.

For general usage instructions, see [User Guide](#2). For detailed algorithm explanations, see [Technical Implementation](#3). For licensing terms, see [Legal and Licensing](#4.1).

## Code Organization

The allyourbase repository follows a minimalist architecture with all core functionality contained in a single Python script. This design prioritizes simplicity and ease of modification over traditional software engineering patterns.

### Project Structure

```mermaid
graph TD
    subgraph "Repository Root"
        A["allyourbase.py"]
        B["requirements.txt"]
        C["LICENSE"]
        D["README.md"]
    end
    
    subgraph "Core Functions"
        E["get_string_addresses()"]
        F["get_pointed_addresses()"]
        G["find_coprime_numbers()"]
        H["find_max_overlap()"]
        I["main execution block"]
    end
    
    subgraph "External Dependencies"
        J["numpy"]
        K["argparse"]
        L["re"]
        M["math"]
        N["sys"]
    end
    
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    A --> K
    A --> L
    A --> M
    A --> N
```

**Sources:** [allyourbase.py:1-129](), [requirements.txt](), [LICENSE:1-22]()

### Function Responsibilities

| Function | Lines | Purpose | Extension Points |
|----------|-------|---------|------------------|
| `get_string_addresses()` | [allyourbase.py:10-23]() | UTF-8 string detection | Modify regex pattern for different string types |
| `get_pointed_addresses()` | [allyourbase.py:26-36]() | Pointer value extraction | Add architecture-specific pointer formats |
| `find_coprime_numbers()` | [allyourbase.py:39-56]() | Mathematical parameter selection | Adjust for different correlation strategies |
| `find_max_overlap()` | [allyourbase.py:59-88]() | Cross-correlation engine | Replace FFT with alternative algorithms |
| Main execution | [allyourbase.py:90-129]() | CLI interface and workflow | Add preprocessing or postprocessing steps |

**Sources:** [allyourbase.py:10-129]()

## Development Environment Setup

### Dependencies

The codebase has minimal external dependencies to facilitate easy development and deployment:

```mermaid
graph LR
    subgraph "Required Dependencies"
        A["numpy >= 1.0"]
        B["Python 3.6+"]
    end
    
    subgraph "Standard Library Modules"
        C["argparse"]
        D["re"]
        E["math"]
        F["sys"]
        G["typing"]
    end
    
    subgraph "Development Tools (Optional)"
        H["pytest"]
        I["mypy"]
        J["black"]
        K["flake8"]
    end
    
    A --> B
    C --> B
    D --> B
    E --> B
    F --> B
    G --> B
```

**Sources:** [requirements.txt](), [allyourbase.py:1-7]()

### Setting Up Development Environment

1. **Clone the repository:**
   ```bash
   git clone https://github.com/8051Enthusiast/allyourbase
   cd allyourbase
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify installation:**
   ```bash
   python3 allyourbase.py --help
   ```

**Sources:** [requirements.txt]()

## Extension Points and Customization

### String Detection Customization

The `get_string_addresses()` function uses a UTF-8 regex pattern that can be modified for different string types:

```mermaid
graph TD
    subgraph "String Detection Pipeline"
        A["Binary Input"]
        B["Regex Pattern<br/>rb'(?:[\\n\\r\\t\\f\\x20-\\x7E\\n]|[\\xC2-\\xDF][\\x80-\\xBF]|[\\xE0-\\xEF][\\x80-\\xBF]{2}|[\\xF0-\\xF4][\\x80-\\xBF]{3})'"]
        C["Minimum Length Filter<br/>args.n parameter"]
        D["NUL Termination<br/>rb'\\x00'"]
        E["String Addresses Set"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    subgraph "Customization Points"
        F["Character Set Modification"]
        G["Encoding Support"]
        H["Termination Patterns"]
        I["Length Heuristics"]
    end
    
    B -.-> F
    B -.-> G
    D -.-> H
    C -.-> I
```

**Sources:** [allyourbase.py:10-23]()

### Pointer Format Extensions

The `get_pointed_addresses()` function supports configurable endianness and alignment but can be extended for architecture-specific formats:

| Parameter | Current Support | Extension Opportunities |
|-----------|-----------------|-------------------------|
| Endianness | `little`, `big` | Mixed-endian architectures |
| Length | 1-8 bytes | Variable-length pointers |
| Alignment | Configurable | Architecture-specific constraints |
| Format | Raw integers | Compressed or encoded pointers |

**Sources:** [allyourbase.py:26-36](), [allyourbase.py:95-101]()

### Mathematical Algorithm Replacement

The cross-correlation engine in `find_max_overlap()` can be replaced with alternative algorithms:

```mermaid
graph TB
    subgraph "Current Implementation"
        A["Set A (Pointer Targets)"]
        B["Set B (String Addresses)"]
        C["Modular Reduction<br/>find_coprime_numbers()"]
        D["FFT Cross-Correlation<br/>np.fft.rfft()"]
        E["Chinese Remainder Theorem<br/>pow(M // p, -1, p)"]
        F["Global Offset"]
    end
    
    subgraph "Alternative Approaches"
        G["Brute Force Search"]
        H["Statistical Methods"]
        I["Machine Learning"]
        J["Heuristic Filters"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    
    A -.-> G
    B -.-> G
    A -.-> H
    B -.-> H
    A -.-> I
    B -.-> I
    A -.-> J
    B -.-> J
```

**Sources:** [allyourbase.py:59-88](), [allyourbase.py:39-56]()

## Performance Considerations for Development

### Memory Usage Patterns

The algorithm's memory consumption is primarily driven by:

| Component | Memory Usage | Scaling Factor |
|-----------|--------------|----------------|
| Binary loading | `len(b)` bytes | Linear with file size |
| String set | `O(num_strings)` | Linear with string count |
| Pointer set | `O(len(b) / alignment)` | Linear with file size |
| FFT arrays | `O(max(modulos))` | Dependent on coprime selection |

**Sources:** [allyourbase.py:113-120]()

### Computational Complexity

```mermaid
graph TD
    subgraph "Time Complexity Analysis"
        A["String Extraction<br/>O(n) regex scan"]
        B["Pointer Extraction<br/>O(n/a) where a=alignment"]
        C["Coprime Generation<br/>O(sqrt(max_modulo))"]
        D["FFT Operations<br/>O(m * p * log(p))"]
        E["CRT Reconstruction<br/>O(m)"]
    end
    
    subgraph "Variables"
        F["n = file size"]
        G["m = number of modulos"]
        H["p = largest modulo"]
        I["a = pointer alignment"]
    end
    
    A --> F
    B --> F
    B --> I
    C --> H
    D --> G
    D --> H
    E --> G
```

**Sources:** [allyourbase.py:10-88]()

### Optimization Opportunities

1. **Parallel Processing:** The FFT operations in `find_max_overlap()` can be parallelized across modulos
2. **Memory Optimization:** String and pointer sets can be replaced with more memory-efficient data structures
3. **Early Termination:** Add confidence metrics to stop correlation early when results converge
4. **Caching:** Cache coprime numbers for repeated analyses with similar parameters

**Sources:** [allyourbase.py:59-81]()

## Testing and Validation

### Test Data Requirements

For effective testing, developers should prepare:

| Test Case Type | Requirements | Purpose |
|----------------|--------------|---------|
| Synthetic binaries | Known base addresses | Algorithm validation |
| Real firmware samples | Diverse architectures | Compatibility testing |
| Edge cases | Empty files, no strings | Robustness testing |
| Performance benchmarks | Large files (>100MB) | Scalability validation |

**Sources:** [allyourbase.py:113-128]()

### Validation Strategies

```mermaid
graph TD
    subgraph "Testing Pipeline"
        A["Unit Tests<br/>Individual functions"]
        B["Integration Tests<br/>End-to-end workflow"]
        C["Performance Tests<br/>Memory and time limits"]
        D["Regression Tests<br/>Known firmware samples"]
    end
    
    subgraph "Validation Methods"
        E["Ground Truth Comparison"]
        F["Cross-Validation"]
        G["Statistical Analysis"]
        H["Manual Verification"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
```

The codebase currently lacks automated tests, presenting an opportunity for contributors to add comprehensive test coverage.

**Sources:** [allyourbase.py:1-129]()

## Contributing Guidelines

### Code Style

The existing codebase follows these conventions:
- Functions use snake_case naming
- Type hints are provided for function parameters and return values
- Docstrings describe function purposes and parameters
- Error handling is minimal but functional

**Sources:** [allyourbase.py:10-13](), [allyourbase.py:26-30]()

### Modification Workflow

1. **Identify Extension Point:** Choose from string detection, pointer extraction, or correlation algorithm
2. **Preserve Interface:** Maintain function signatures for compatibility
3. **Add Parameters:** Extend command-line arguments as needed
4. **Test Thoroughly:** Validate against known firmware samples
5. **Document Changes:** Update function docstrings and parameter descriptions

**Sources:** [allyourbase.py:91-103]()

---

# Page: Legal and Licensing

# Legal and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the legal framework governing the use, modification, and distribution of the allyourbase codebase. It covers the MIT license terms, copyright information, and practical implications for users and contributors.

For information about the technical implementation details, see [Technical Implementation](#3). For development workflows and contribution guidelines, see [Development Information](#4).

## License Overview

The allyourbase project is released under the MIT License, one of the most permissive open source licenses available. This license provides broad freedoms for both commercial and non-commercial use while requiring minimal obligations from users.

**License Type**: MIT License  
**Copyright Year**: 2023  
**Copyright Holder**: 8051Enthusiast  
**License File**: [LICENSE:1-22]()

The MIT license grants users extensive rights to use, modify, and distribute the software with minimal restrictions, making it suitable for integration into both open source and proprietary projects.

Sources: [LICENSE:1-22]()

## License Permissions and Requirements

### License Permissions Matrix

| Use Case | Commercial Use | Modification | Distribution | Private Use | Sublicensing |
|----------|----------------|--------------|--------------|-------------|--------------|
| **Permitted** | ✓ | ✓ | ✓ | ✓ | ✓ |
| **Requirements** | Include license | Include license | Include license | None | Include license |

### Core License Requirements

The MIT license imposes only two fundamental requirements on users:

1. **Copyright Notice Preservation**: The original copyright notice must be included in all copies or substantial portions of the software [LICENSE:12-13]()
2. **License Text Inclusion**: The complete license text must be included with distributions [LICENSE:12-13]()

### User Rights Under MIT License

The license explicitly grants the following rights [LICENSE:5-10]():

- **Use**: Execute the software for any purpose
- **Copy**: Create copies of the software
- **Modify**: Alter the source code as needed
- **Merge**: Combine with other software projects
- **Publish**: Make the software publicly available
- **Distribute**: Share copies with others
- **Sublicense**: Grant sublicenses to third parties
- **Sell**: Commercialize the software or derivatives

Sources: [LICENSE:5-13]()

## License Application Workflow

**License Rights and Obligations Flow**

```mermaid
flowchart TD
    subgraph "allyourbase Repository"
        A[LICENSE] --> B["MIT License Text"]
        C[allyourbase.py] --> D["Source Code"]
        E[README.md] --> F["Documentation"]
    end
    
    subgraph "User Actions"
        G["Download/Clone"] --> H["Use Software"]
        H --> I["Modify Code"]
        I --> J["Distribute/Publish"]
    end
    
    subgraph "License Requirements"
        K["Include Copyright Notice"]
        L["Include License Text"]
        M["No Warranty Disclaimer"]
    end
    
    subgraph "Permitted Outcomes"
        N["Commercial Products"]
        O["Open Source Projects"]
        P["Internal Tools"]
        Q["Modified Versions"]
    end
    
    B --> G
    G --> K
    H --> P
    I --> L
    J --> N
    J --> O
    J --> Q
    K --> N
    K --> O
    K --> Q
    L --> N
    L --> O
    L --> Q
    B --> M
    M --> N
    M --> O
    M --> P
    M --> Q
```

Sources: [LICENSE:1-22]()

## Warranty and Liability Disclaimers

The MIT license includes comprehensive disclaimers that protect the copyright holder from legal liability:

### No Warranty Provision

The software is provided "AS IS" without any warranties [LICENSE:15-17]():
- **No Express Warranties**: No guarantees about functionality or performance
- **No Implied Warranties**: No warranties of merchantability or fitness for purpose
- **No Warranty of Non-infringement**: No guarantee that use won't infringe third-party rights

### Liability Limitations

The license limits the copyright holder's liability [LICENSE:17-21]():
- **No Liability for Claims**: Protection from legal claims arising from software use
- **No Liability for Damages**: No responsibility for direct or indirect damages
- **No Liability for Other Issues**: Comprehensive protection from tort or contract claims

Sources: [LICENSE:15-21]()

## Copyright and Attribution

**Copyright Information Structure**

```mermaid
graph TB
    subgraph "Copyright Framework"
        A["Copyright (c) 2023"] --> B["8051Enthusiast"]
        B --> C["Original Author Rights"]
    end
    
    subgraph "Attribution Requirements"
        D["Source Code Files"] --> E["Must Include Copyright Notice"]
        F["Derivative Works"] --> G["Must Include Original Copyright"]
        H["Documentation"] --> I["Must Include License Reference"]
    end
    
    subgraph "Distribution Scenarios"
        J["Binary Distribution"] --> K["Include License File"]
        L["Source Distribution"] --> M["Preserve All Notices"]
        N["Modified Distribution"] --> O["Include Original + New Copyright"]
    end
    
    C --> E
    C --> G
    C --> I
    E --> K
    G --> M
    I --> O
```

### Copyright Holder Information

- **Primary Copyright**: 8051Enthusiast (2023) [LICENSE:3]()
- **Copyright Scope**: Covers all original source code, documentation, and associated files
- **Copyright Duration**: Follows applicable copyright law (typically lifetime + 70 years)

### Attribution Best Practices

When redistributing or modifying allyourbase:

1. **Preserve Original Copyright**: Keep the existing copyright notice intact [LICENSE:3]()
2. **Include License Text**: Provide the complete MIT license text [LICENSE:1-22]()
3. **Add Your Copyright**: For substantial modifications, add your own copyright notice alongside the original
4. **Document Changes**: Clearly indicate what modifications were made (recommended practice)

Sources: [LICENSE:1-22]()

## Integration and Compliance Guidelines

### For Software Integration

When incorporating allyourbase into other projects:

- **Source Code Integration**: Include copyright notice in source headers or prominent location
- **Binary Distribution**: Include LICENSE file in distribution package
- **Documentation**: Reference the MIT license in project documentation
- **Package Managers**: Ensure license metadata is correctly specified

### For Commercial Use

The MIT license explicitly permits commercial use without royalties:

- **No Commercial Restrictions**: Software can be used in commercial products
- **No Revenue Sharing**: No obligation to share profits with copyright holder
- **Proprietary Derivatives**: Modified versions can be kept proprietary
- **Support Obligations**: No requirement to provide support or maintenance

### For Open Source Projects

When using allyourbase in open source projects:

- **License Compatibility**: MIT license is compatible with most other open source licenses
- **Dual Licensing**: Can be combined with GPL, Apache, BSD, and other licenses
- **Contribution Guidelines**: Contributors should understand they're contributing under MIT terms

Sources: [LICENSE:1-22]()