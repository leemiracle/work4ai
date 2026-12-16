<!-- source: DeepWiki mcp.deepwiki.com · repo 8051Enthusiast/allyourbase · page 4 Development Information · fetched 2026-11-16 -->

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

