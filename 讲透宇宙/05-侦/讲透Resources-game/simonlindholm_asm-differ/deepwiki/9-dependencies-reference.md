<!-- source: DeepWiki mcp.deepwiki.com · repo simonlindholm/asm-differ · page 9 Dependencies Reference · fetched 2026-11-16 -->

# Dependencies Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a comprehensive reference for all external Python dependencies used by asm-differ. It describes each dependency's purpose, version requirements, how it integrates into the system, and installation procedures.

For information about configuring asm-differ itself, see [Configuration Guide](#5). For development environment setup including dependency installation, see [Development Environment Setup](#8.1).

---

## Overview

asm-differ relies on four core Python dependencies and one optional dependency. All dependencies are declared in [pyproject.toml:10-15]() and locked in [poetry.lock]().

### Core Dependencies Summary

| Dependency | Version | Purpose | Primary Usage Location |
|------------|---------|---------|----------------------|
| `colorama` | ^0.4.6 | Cross-platform terminal colors | Output formatting (ANSI formatter) |
| `watchdog` | ^6.0.0 | Filesystem event monitoring | Watch mode file detection |
| `levenshtein` | ^0.27.1 | String edit distance computation | Diff algorithm scoring |
| `cxxfilt` | ^0.3.0 | C++ symbol demangling | Architecture-specific processors |

### Optional Dependencies

| Dependency | Purpose | Documentation |
|------------|---------|---------------|
| `argcomplete` | Bash tab completion | [Tab Completion Setup](#6.3) |

**Sources:** [pyproject.toml:10-15](), [README.md:7-10]()

---

## Dependency Architecture

### Dependency Graph

```mermaid
graph TB
    subgraph "Direct Dependencies"
        colorama["colorama<br/>^0.4.6"]
        watchdog["watchdog<br/>^6.0.0"]
        levenshtein["levenshtein<br/>^0.27.1"]
        cxxfilt["cxxfilt<br/>^0.3.0"]
    end
    
    subgraph "Transitive Dependencies"
        rapidfuzz["rapidfuzz<br/>^3.9.0"]
    end
    
    subgraph "Optional Dependencies"
        argcomplete["argcomplete<br/>(optional)"]
    end
    
    diffpy["diff.py"]
    
    diffpy --> colorama
    diffpy --> watchdog
    diffpy --> levenshtein
    diffpy --> cxxfilt
    diffpy -.-> argcomplete
    
    levenshtein --> rapidfuzz
```

**Sources:** [pyproject.toml:10-15](), [poetry.lock:134-135]()

### Integration Points in diff.py

```mermaid
graph LR
    subgraph "diff.py Components"
        AnsiFormatter["AnsiFormatter class<br/>(ANSI output)"]
        Display["Display class<br/>(pager management)"]
        WatchMode["watch mode<br/>(filesystem monitoring)"]
        DiffLines["diff_lines function<br/>(diffing algorithm)"]
        AsmProcessor["AsmProcessor classes<br/>(symbol parsing)"]
    end
    
    subgraph "External Dependencies"
        colorama["colorama"]
        watchdog["watchdog"]
        levenshtein["levenshtein"]
        cxxfilt["cxxfilt"]
    end
    
    AnsiFormatter --> colorama
    Display --> colorama
    WatchMode --> watchdog
    DiffLines --> levenshtein
    AsmProcessor --> cxxfilt
```

**Sources:** High-level architecture diagrams (Diagram 2), [README.md:7-10]()

---

## colorama

### Purpose

Provides cross-platform ANSI color code support for terminal output. Enables colored diff output on Windows, macOS, and Linux terminals without platform-specific code.

### Version Specification

```toml
colorama = "^0.4.6"
```

Locked version in poetry.lock: `0.4.6`

**Sources:** [pyproject.toml:12](), [poetry.lock:4-13]()

### Usage in asm-differ

The `colorama` library is used by:

1. **ANSI Formatter** - Applies color codes to diff output for terminal display
2. **Display Class** - Manages colored output to pagers (e.g., `less -R`)

According to the high-level architecture diagrams, colorama is integrated into the output formatting pipeline after diff scoring and alignment.

### Platform Support

From [poetry.lock:8]():
```
python-versions = "!=3.0.*,!=3.1.*,!=3.2.*,!=3.3.*,!=3.4.*,!=3.5.*,!=3.6.*,>=2.7"
```

Supports Python 2.7 and Python 3.7+, ensuring compatibility across asm-differ's target environments.

### Installation

```bash
python3 -m pip install colorama
```

**Sources:** [README.md:10](), [poetry.lock:4-13]()

---

## watchdog

### Purpose

Monitors filesystem events to enable automatic re-diffing when source files or binaries change. Powers the watch mode feature (`-w` flag).

### Version Specification

```toml
watchdog = "^6.0.0"
```

Locked version in poetry.lock: `6.0.0`

**Sources:** [pyproject.toml:13](), [poetry.lock:245-282]()

### Usage in asm-differ

The `watchdog` library enables watch mode functionality described in [Watch Mode](#6.1):

1. Monitors specified files and directories for modifications
2. Debounces file change events to avoid excessive re-runs
3. Triggers automatic recompilation (when `--make` flag is present)
4. Re-runs diff pipeline and updates the pager display

From Diagram 5 (Runtime Execution Modes), watchdog is used exclusively in watch mode state transitions.

### Platform Support

From [poetry.lock:249]():
```
python-versions = ">=3.9"
```

Multiple platform-specific wheels are provided for macOS (x86_64, ARM64), Linux (various architectures), and Windows.

### Optional Features

The watchdog package includes an optional `watchmedo` CLI tool:

```toml
[package.extras]
watchmedo = ["PyYAML (>=3.10)"]
```

This is not used by asm-differ.

**Sources:** [poetry.lock:245-286](), [README.md:10]()

---

## levenshtein

### Purpose

Computes Levenshtein edit distance between strings, which quantifies how similar two assembly instruction sequences are. Used by the diffing engine to score line-by-line matches.

### Version Specification

```toml
levenshtein = "^0.27.1"
```

Locked version in poetry.lock: `0.27.1`

**Sources:** [pyproject.toml:14](), [poetry.lock:31-132]()

### Transitive Dependency: rapidfuzz

The `levenshtein` package depends on `rapidfuzz` for its implementation:

```toml
[package.dependencies]
rapidfuzz = ">=3.9.0,<4.0.0"
```

From [poetry.lock:134-135](), the locked version is `rapidfuzz 3.13.0`.

### Dependency Chain Diagram

```mermaid
graph TD
    diffpy["diff.py<br/>diff_lines function"]
    lev["levenshtein package<br/>0.27.1"]
    rapid["rapidfuzz package<br/>3.13.0<br/>(transitive)"]
    
    diffpy --> lev
    lev --> rapid
    
    rapid_note["High-performance<br/>string matching<br/>implementation"]
    rapid -.-> rapid_note
```

**Sources:** [poetry.lock:31-135](), [poetry.lock:138-239]()

### Usage in asm-differ

According to Diagram 2 (Core diff.py System Architecture), `levenshtein` is called by the `diff_lines` function during the diffing engine phase:

1. **String Distance Calculation** - Computes edit distance between assembly instructions
2. **Algorithm Selection** - Provides one of two available diff algorithms (Levenshtein vs difflib)
3. **Scoring** - Feeds into `score_diff_lines` to evaluate match quality

### Platform Support

The `levenshtein` package provides pre-built wheels for:
- CPython 3.9-3.13
- PyPy 3.9-3.11
- Multiple architectures: x86_64, ARM64, i686, PPC64LE, s390x
- Multiple operating systems: macOS, Linux (glibc and musl), Windows

From [poetry.lock:35]():
```
python-versions = ">=3.9"
```

This aligns with asm-differ's Python 3.9+ requirement in [pyproject.toml:11]().

### Performance Characteristics

The underlying `rapidfuzz` library is described as "rapid fuzzy string matching" ([poetry.lock:140]()), providing optimized C++ implementations for performance-critical string operations.

**Sources:** [poetry.lock:31-239](), [README.md:10]()

---

## cxxfilt

### Purpose

Demangles C++ symbol names, converting mangled names like `_Z3foov` into readable forms like `foo()`. Essential for working with C++ binaries where function names are mangled by the compiler.

### Version Specification

```toml
cxxfilt = "^0.3.0"
```

Locked version in poetry.lock: `0.3.0`

**Sources:** [pyproject.toml:15](), [poetry.lock:16-25]()

### Package Details

From [poetry.lock:18]():
```
description = "Python interface to c++filt / abi::__cxa_demangle"
```

The package provides a Python wrapper around the standard C++ demangling function `abi::__cxa_demangle`.

### Usage in asm-differ

According to Diagram 2, `cxxfilt` is used by the architecture-specific `AsmProcessor` classes:

1. **Symbol Name Processing** - Demangles C++ function names during assembly parsing
2. **Architecture Integration** - Called by multiple AsmProcessor subclasses (MIPS, PPC, ARM, etc.)
3. **Symbol Resolution** - Enables readable symbol names in diff output

### Platform Support

From [poetry.lock:20]():
```
python-versions = "*"
```

Universal Python compatibility. Provides a pure-Python wheel:
```
{file = "cxxfilt-0.3.0-py2.py3-none-any.whl", ...}
```

### Testing Support

The package includes optional test dependencies:

```toml
[package.extras]
test = ["pytest (>=3.0.0)"]
```

These are not used by asm-differ.

**Sources:** [poetry.lock:16-28](), [README.md:10]()

---

## Optional Dependency: argcomplete

### Purpose

Enables bash tab completion for command-line arguments and symbol names. Not required for core functionality but enhances user experience.

### Installation

```bash
python3 -m pip install argcomplete
```

### Setup Requirements

From [README.md:24-40](), argcomplete requires additional shell configuration:

1. Install the package
2. Register the completion script in `.bashrc`:
   ```bash
   eval "$(register-python-argcomplete ./diff.py)"
   ```
3. Restart the shell or source `.bashrc`

### Verification

To verify correct setup:
```bash
complete | grep ./diff.py
```

Expected output:
```bash
complete -o bashdefault -o default -o nospace -F _python_argcomplete ./diff.py
```

### Debug Mode

From [README.md:40]():
```bash
export _ARC_DEBUG=
```

Enables debug output for troubleshooting tab completion issues.

For detailed setup instructions, see [Tab Completion Setup](#6.3).

**Sources:** [README.md:22-40]()

---

## Installation Methods

### Using pip (Simple)

From [README.md:10]():
```bash
python3 -m pip install --user colorama watchdog levenshtein cxxfilt
```

For Python 3.6, also install:
```bash
python3 -m pip install --user dataclasses
```

### Using Poetry (Development)

The repository uses Poetry for dependency management. To install all dependencies:

```bash
poetry install
```

This reads [pyproject.toml]() and [poetry.lock]() to install exact versions.

For detailed development setup, see [Development Environment Setup](#8.1).

**Sources:** [README.md:7-10](), [pyproject.toml]()

---

## Version Requirements

### Python Version

From [pyproject.toml:11]():
```toml
python = "^3.9"
```

Minimum Python version: **3.9**

Note: [README.md:57]() mentions Python 3.7 as the targeted version for development, but the actual Poetry configuration requires 3.9+.

### Dependency Version Matrix

```mermaid
graph LR
    subgraph "Minimum Python Versions"
        py39["Python 3.9"]
    end
    
    subgraph "Dependencies"
        col["colorama<br/>Python 2.7+"]
        wat["watchdog<br/>Python 3.9+"]
        lev["levenshtein<br/>Python 3.9+"]
        cxx["cxxfilt<br/>Any Python"]
    end
    
    py39 --> col
    py39 --> wat
    py39 --> lev
    py39 --> cxx
    
    wat_constraint["watchdog constrains<br/>minimum to 3.9"]
    wat --> wat_constraint
```

**Sources:** [pyproject.toml:11](), [poetry.lock:8](), [poetry.lock:35](), [poetry.lock:20](), [poetry.lock:249]()

### Lock File Metadata

From [poetry.lock:288-290]():
```toml
[metadata]
lock-version = "2.1"
python-versions = "^3.9"
content-hash = "aac13e3e7169894bec074c896e60217eb229bb8e5b49484a01dc42f4200b5532"
```

The `content-hash` ensures that installed dependencies match the exact versions specified in the lock file.

**Sources:** [poetry.lock:287-291]()

---

## Dependency Update Policy

### Semantic Versioning Constraints

All dependencies use caret (`^`) version requirements, allowing:
- Minor and patch version updates
- No breaking changes (major version updates)

Example: `colorama = "^0.4.6"` allows `0.4.7`, `0.4.8`, etc., but not `0.5.0`.

### Lock File Updates

To update dependencies while respecting constraints:
```bash
poetry update
```

To update to latest versions (may require constraint changes):
```bash
poetry update --latest
```

### CI Validation

From Diagram 3 (Development Workflow), GitHub Actions validates:
- Lock file synchronization with `pyproject.toml`
- All dependencies install correctly
- Tests pass with current versions

**Sources:** [pyproject.toml:10-15](), [.pre-commit-config.yaml (implied from Diagram 3)]()

---

## Troubleshooting

### Common Installation Issues

1. **Platform-specific wheels not found**
   - Ensure Python version is 3.9+
   - Check internet connectivity for downloading wheels
   - Consider upgrading pip: `python3 -m pip install --upgrade pip`

2. **Permission errors**
   - Use `--user` flag for user-level installation
   - Or use a virtual environment

3. **Conflicting dependencies**
   - Use `poetry install` to respect lock file
   - Check for conflicting system packages

### Verification

After installation, verify all dependencies are available:

```python
import colorama
import watchdog
import levenshtein
import cxxfilt

print("All dependencies imported successfully")
```

**Sources:** [README.md:7-10]()

---

