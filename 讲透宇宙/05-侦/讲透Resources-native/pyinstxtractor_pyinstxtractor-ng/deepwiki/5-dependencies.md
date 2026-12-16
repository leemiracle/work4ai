<!-- source: DeepWiki mcp.deepwiki.com · repo pyinstxtractor/pyinstxtractor-ng · page 5 Dependencies · fetched 2026-11-16 -->

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive overview of the dependencies used by PyInstxtractor-NG. It covers both runtime and development dependencies, explaining their purpose and role within the system. For information about the build system that uses these dependencies, see [Build System](#6).

## Dependency Overview

PyInstxtractor-NG relies on a minimal set of core dependencies to deliver its functionality. These dependencies are carefully selected to provide essential features like bytecode disassembly and cryptographic operations while maintaining simplicity.

```mermaid
flowchart TD
    subgraph "PyInstxtractor-NG Dependencies"
        A["PyInstxtractor-NG"] --> B["Runtime Dependencies"]
        A --> C["Development Dependencies"]
        
        B --> D["xdis v6.1.3"]
        B --> E["PyCryptoDome v3.17"]
        
        D --> F["click"]
        D --> G["six"]
        F --> H["colorama\n(Windows only)"]
        
        C --> I["PyInstaller v5.10.1"]
        C --> D
        C --> E
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [requirements.txt:1-2](), [requirements-dev.txt:1-3](), [pyproject.toml:9](), [poetry.lock:1-106]()

## Runtime Dependencies

PyInstxtractor-NG requires two primary runtime dependencies to function:

| Dependency | Version | Purpose |
|------------|---------|---------|
| xdis | 6.1.3 | Cross-version Python bytecode disassembly |
| PyCryptoDome | 3.17 | Cryptographic operations for handling encrypted PyInstaller archives |

### xdis

The xdis library is a crucial component for PyInstxtractor-NG's ability to work with Python bytecode across different Python versions. It provides:

1. Python cross-version byte-code disassembly
2. Marshal routines for parsing byte-code
3. Support for a wide range of Python versions (from old to current)

xdis itself depends on:
- `click` - A command-line interface toolkit
- `six` - Python 2 and 3 compatibility utilities

The `click` dependency additionally requires `colorama` on Windows platforms for proper terminal color support.

```mermaid
flowchart LR
    subgraph "xdis Usage in PyInstxtractor-NG"
        A["PyInstxtractor-NG"] -->|"uses"| B["xdis"]
        B -->|"disassembles"| C["Python Bytecode\nfrom extracted files"]
        B -->|"provides"| D["Cross-version\ncompatibility"]
        B -->|"helps analyze"| E["PyInstaller-compiled\nPython modules"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [requirements.txt:1](), [poetry.lock:87-106]()

### PyCryptoDome

PyCryptoDome is essential for handling encrypted PyInstaller archives. It provides:

1. Cryptographic primitives required for decryption
2. Support for various encryption algorithms
3. Efficient implementation of cryptographic operations

```mermaid
flowchart LR
    subgraph "PyCryptoDome Usage in PyInstxtractor-NG"
        A["PyInstxtractor-NG"] -->|"uses"| B["PyCryptoDome"]
        B -->|"decrypts"| C["Encrypted PYZ archives"]
        B -->|"handles"| D["PyInstaller's encryption\nmechanisms"]
        B -->|"enables extraction of"| E["Protected Python\nbytecode"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [requirements.txt:2](), [poetry.lock:31-72]()

## Development Dependencies

For development and building purposes, PyInstxtractor-NG utilizes an additional dependency:

| Dependency | Version | Purpose |
|------------|---------|---------|
| PyInstaller | 5.10.1 | Building standalone executables for distribution |

PyInstaller is used specifically for creating standalone executables of PyInstxtractor-NG itself. This is somewhat meta, as PyInstxtractor-NG is a tool for extracting PyInstaller-packaged executables.

```mermaid
flowchart LR
    subgraph "Development Dependency Flow"
        A["PyInstxtractor-NG\nSource Code"] -->|"packaged with"| B["PyInstaller v5.10.1"]
        B -->|"creates"| C["Standalone PyInstxtractor-NG\nExecutables"]
        C -->|"can extract"| D["Other PyInstaller\nExecutables"]
        
        E["GitHub Actions"] -->|"uses"| B
        E -->|"automates building"| C
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [requirements-dev.txt:1]()

## Dependency Management

PyInstxtractor-NG uses two approaches to dependency management:

1. **Simple requirements files** for direct installation:
   - `requirements.txt` for runtime dependencies
   - `requirements-dev.txt` for development dependencies

2. **Poetry** for more sophisticated dependency management:
   - `pyproject.toml` defines the primary project metadata and dependencies
   - `poetry.lock` ensures reproducible installations with exact versions

### Python Version Compatibility

PyInstxtractor-NG is designed to run on Python versions:
- Minimum: Python 3.8
- Maximum: Python 3.12 (< 3.13)

This range ensures compatibility with modern Python features while maintaining broad OS support.

```mermaid
flowchart TD
    subgraph "Dependency Management"
        A["Dependency Management\nApproaches"]
        
        A --> B["Simple Requirements"]
        A --> C["Poetry System"]
        
        B --> D["requirements.txt\n(Runtime)"]
        B --> E["requirements-dev.txt\n(Development)"]
        
        C --> F["pyproject.toml\n(Project definition)"]
        C --> G["poetry.lock\n(Exact versions)"]
        
        F -->|"specifies"| H["Python >=3.8,<3.13"]
        F -->|"declares"| I["xdis==6.1.3\nPyCryptoDome==3.17"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [pyproject.toml:1-22](), [requirements.txt:1-3](), [requirements-dev.txt:1-4](), [poetry.lock:1-111]()

## Impact on System Architecture

The dependencies directly support the core extraction functionality of PyInstxtractor-NG:

1. **xdis** enables cross-version Python bytecode analysis, which is central to the extraction process for Python modules and bytecode inspection.

2. **PyCryptoDome** provides the cryptographic capabilities needed to handle encrypted PyInstaller archives, addressing the security features added in newer PyInstaller versions.

These dependencies allow PyInstxtractor-NG to maintain a focused codebase while leveraging specialized libraries for complex operations, resulting in a more maintainable and reliable tool.

Sources: [requirements.txt:1-2](), [pyproject.toml:9]()

---

