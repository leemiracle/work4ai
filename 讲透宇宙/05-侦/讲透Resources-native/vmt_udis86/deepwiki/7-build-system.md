<!-- source: DeepWiki mcp.deepwiki.com · repo vmt/udis86 · page 7 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [tests/Makefile.am](tests/Makefile.am)

</details>



This document covers the build configuration system for udis86, including dependency management, cross-platform support, and the orchestration of code generation and compilation processes. For information about the code generation pipeline that transforms XML definitions into C code, see [Code Generation Pipeline](#5.2). For details about test execution and validation, see [Testing Framework](#8).

## Overview

The udis86 build system uses GNU Autotools (autoconf/automake) to provide cross-platform compilation support and manage the complex dependencies between generated code, external tools, and multiple build targets. The system handles library compilation, command-line tool building, test execution, and documentation generation.

**Build Configuration Flow**
```mermaid
flowchart TD
    subgraph "Configuration Phase"
        AC["configure.ac<br/>Build Configuration"]
        M4["m4/ macros<br/>AX_* custom macros"]
        CFG["./configure<br/>Generated configure script"]
        
        AC --> CFG
        M4 --> CFG
    end
    
    subgraph "Dependency Detection"
        PYTHON_CHECK["AX_WITH_PYTHON<br/>Python detection"]
        YASM_CHECK["AX_PROG_YASM_VERSION<br/>YASM >= 1.2.0"]
        SPHINX_CHECK["AX_PROG_SPHINX<br/>Sphinx >= 1.1.3"]
        
        CFG --> PYTHON_CHECK
        CFG --> YASM_CHECK
        CFG --> SPHINX_CHECK
    end
    
    subgraph "Generated Makefiles"
        MAIN_MK["Makefile<br/>Top-level orchestration"]
        SCRIPTS_MK["scripts/Makefile<br/>Code generation"]
        LIB_MK["libudis86/Makefile<br/>Library build"]
        CLI_MK["udcli/Makefile<br/>Tool build"]
        TEST_MK["tests/Makefile<br/>Test execution"]
        
        PYTHON_CHECK --> SCRIPTS_MK
        SCRIPTS_MK --> LIB_MK
        LIB_MK --> CLI_MK
        LIB_MK --> TEST_MK
        MAIN_MK --> SCRIPTS_MK
        MAIN_MK --> LIB_MK
        MAIN_MK --> CLI_MK
        MAIN_MK --> TEST_MK
    end
```

Sources: [configure.ac:1-84](), [Makefile.am:1-39]()

## Configuration System

The build configuration is managed through `configure.ac`, which defines package metadata, detects build environment capabilities, and generates appropriate Makefiles for the target platform.

### Package Definition and Metadata

The configuration begins with package identification and version management:

```
AC_INIT([udis86], [1.7.2], [vivek.mt@gmail.com])
```

The system uses autoconf 2.60 or higher and configures several build directories and macro locations for consistent builds across platforms.

Sources: [configure.ac:4-8]()

### Platform Detection and Support

The build system detects the target operating system and applies platform-specific configuration:

**Platform Detection Logic**
```mermaid
flowchart LR
    subgraph "Host Detection"
        CANONICAL["AC_CANONICAL_HOST<br/>Platform detection"]
        HOST_OS["host_os variable<br/>Operating system type"]
        
        CANONICAL --> HOST_OS
    end
    
    subgraph "Windows Support"
        MINGW_CHECK["mingw32* pattern match"]
        TARGET_OS["TARGET_OS=windows"]
        WIN32_DLL["AC_LIBTOOL_WIN32_DLL<br/>DLL build support"]
        
        HOST_OS --> MINGW_CHECK
        MINGW_CHECK --> TARGET_OS
        MINGW_CHECK --> WIN32_DLL
    end
    
    subgraph "Automake Conditionals"
        TARGET_WINDOWS["AM_CONDITIONAL<br/>TARGET_WINDOWS"]
        
        TARGET_OS --> TARGET_WINDOWS
    end
```

The `TARGET_WINDOWS` conditional is used throughout the build system to enable Windows-specific build rules and DLL generation support.

Sources: [configure.ac:20-31](), [configure.ac:41]()

### Compiler Configuration

The system configures the C compiler with appropriate flags and enables libtool for shared library support:

- Enables GNU compiler warnings with `-Wall` for gcc
- Configures libtool for shared library building
- Disables static library generation by default
- Enables automake silent rules for cleaner build output

Sources: [configure.ac:43-51]()

## Dependency Management

The build system uses custom autoconf macros to detect and validate external tool dependencies required for different aspects of the build process.

### Required Dependencies

**Python Detection and Validation**
```mermaid
flowchart TD
    subgraph "Python Requirement"
        PYTHON_MACRO["AX_WITH_PYTHON<br/>Python detection macro"]
        PYTHON_VAR["PYTHON variable<br/>Path to python binary"]
        PYTHON_ERROR["AC_MSG_ERROR<br/>Build failure if not found"]
        
        PYTHON_MACRO --> PYTHON_VAR
        PYTHON_VAR --> PYTHON_ERROR
    end
    
    subgraph "Usage in Build"
        SCRIPTS_BUILD["scripts/Makefile<br/>Code generation rules"]
        OPRGEN["tests/oprgen.py<br/>Test generation"]
        
        PYTHON_VAR --> SCRIPTS_BUILD
        PYTHON_VAR --> OPRGEN
    end
```

Python is a hard requirement because the code generation system depends on Python scripts to transform XML instruction definitions into C lookup tables.

Sources: [configure.ac:54-57]()

### Optional Dependencies

**YASM Assembler Detection**
The build system checks for YASM version 1.2.0 or higher for assembly test validation:

```
AX_PROG_YASM_VERSION([1.2.0],[ac_have_yasm_version=1],[])
AM_CONDITIONAL(HAVE_YASM, [test -n "$ac_have_yasm_version"])
```

When YASM is available, the test system can assemble test cases and validate disassembly output. Without YASM, tests run with reduced coverage.

**Sphinx Documentation Generator**
Sphinx version 1.1.3 or higher is detected for documentation building:

```
AX_PROG_SPHINX([1.1.3],[ac_have_sphinx_version=1],[])
AM_CONDITIONAL(HAVE_SPHINX_DOC, [test -n "$ac_have_sphinx_version"])
```

Sources: [configure.ac:59-67]()

## Build Orchestration

The top-level Makefile coordinates building across multiple subdirectories with proper dependency ordering.

### Subdirectory Build Order

**Build Dependency Chain**
```mermaid
flowchart TD
    subgraph "Build Phases"
        SCRIPTS["scripts/<br/>XML to C generation"]
        LIBUDIS86["libudis86/<br/>Core library build"]
        UDCLI["udcli/<br/>Command-line tool"]
        TESTS["tests/<br/>Test execution"]
        DOCS["docs/<br/>Documentation"]
    end
    
    subgraph "Dependencies"
        SCRIPTS --> LIBUDIS86
        LIBUDIS86 --> UDCLI
        LIBUDIS86 --> TESTS
    end
    
    subgraph "Parallel Builds"
        LIBUDIS86 -.-> DOCS
    end
```

The build order ensures that:
1. Code generation happens first to create required C files
2. The core library builds with generated files
3. Command-line tool and tests build against the library
4. Documentation can build independently

Sources: [Makefile.am:3](), [Makefile.am:27-32]()

### Generated File Management

The build system includes comprehensive cleanup rules for different maintenance scenarios:

| Cleanup Level | Files Removed | Purpose |
|---------------|---------------|---------|
| `clean` | Build artifacts (*.o, *.la) | Normal cleanup |
| `distclean` | + configured files | Prepare for distribution |
| `maintainerclean` | + generated autotools files | Full reset to source state |

The `MAINTAINERCLEANFILES` variable lists all autotools-generated files that should be removed during maintainer cleanup.

Sources: [Makefile.am:5-20](), [Makefile.am:35-38]()

## Test System Integration

The test build system integrates multiple testing approaches and handles conditional compilation based on available tools.

### Test Program Compilation

**Test Executable Build**
```mermaid
flowchart LR
    subgraph "Test Programs"
        SYMRESOLVE["symresolve<br/>Symbol resolution test"]
        LIBCHECK["libcheck<br/>Library validation test"]
    end
    
    subgraph "Build Configuration"
        SOURCES["*.c source files"]
        LDADD["libudis86.la linkage"]
        CFLAGS["Include paths"]
        
        SOURCES --> SYMRESOLVE
        SOURCES --> LIBCHECK
        LDADD --> SYMRESOLVE
        LDADD --> LIBCHECK
        CFLAGS --> SYMRESOLVE
        CFLAGS --> LIBCHECK
    end
```

Both test programs link against the main udis86 library and include the library headers for API access.

### Conditional Test Execution

The test system adapts to available tools:

```makefile
if HAVE_YASM
tests: difftest test-sym-resolver test-libcheck
else
tests: warn_no_yasm test-sym-resolver test-libcheck
endif
```

When YASM is not available, the system displays a warning about reduced test coverage but continues with available tests.

Sources: [tests/Makefile.am:4-15](), [tests/Makefile.am:31-35]()

### Test Generation Pipeline

**Assembly Test Generation Flow**
```mermaid
flowchart TD
    subgraph "Test Generation"
        OPRGEN_PY["oprgen.py<br/>Test case generator"]
        OPTABLE_XML["optable.xml<br/>Instruction definitions"]
        SEED["SEED=1984<br/>Deterministic generation"]
        
        OPTABLE_XML --> OPRGEN_PY
        SEED --> OPRGEN_PY
    end
    
    subgraph "Architecture-Specific Tests"
        ASM_16["_results/asm/16/<br/>16-bit test cases"]
        ASM_32["_results/asm/32/<br/>32-bit test cases"]
        ASM_64["_results/asm/64/<br/>64-bit test cases"]
        
        OPRGEN_PY --> ASM_16
        OPRGEN_PY --> ASM_32
        OPRGEN_PY --> ASM_64
    end
    
    subgraph "Test Execution"
        DIFFTEST_SH["difftest.sh<br/>Validation script"]
        
        ASM_16 --> DIFFTEST_SH
        ASM_32 --> DIFFTEST_SH
        ASM_64 --> DIFFTEST_SH
    end
```

The test generation uses a fixed seed for reproducible test cases and generates architecture-specific assembly tests that exercise different instruction encodings and operand combinations.

Sources: [tests/Makefile.am:52-68](), [tests/Makefile.am:37]()

## Installation and Distribution

The build system provides installation and distribution validation through specialized targets that verify the built library can be properly installed and used by external applications.

### Installation Validation

The `installcheck-local` target compiles a test program against the installed library to verify correct installation:

```makefile
installcheck-local:
	@$(CC) $(srcdir)/installcheck.c -o installcheck.bin -I$(includedir) -L$(libdir) -ludis86
	@echo "$@: passed"
```

This ensures that header files are installed in the correct location and the library can be linked by external applications.

Sources: [tests/Makefile.am:82-84]()

---

