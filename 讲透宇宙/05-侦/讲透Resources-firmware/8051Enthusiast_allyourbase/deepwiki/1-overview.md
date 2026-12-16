<!-- source: DeepWiki mcp.deepwiki.com · repo 8051Enthusiast/allyourbase · page 1 Overview · fetched 2026-11-16 -->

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

