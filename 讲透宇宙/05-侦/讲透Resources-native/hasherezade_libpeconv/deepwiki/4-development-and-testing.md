<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/libpeconv · page 4 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [run_pe/CMakeLists.txt](run_pe/CMakeLists.txt)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/main.cpp](tests/main.cpp)

</details>



This document covers the development workflow, build system configuration, and comprehensive testing infrastructure for libpeconv. It explains how to build the library, run tests, and contribute to development. For information about the core library functionality, see [Core Library Architecture](#2). For details about the applications built with libpeconv, see [Tools and Applications](#3).

## Build System Architecture

The libpeconv project uses a CMake-based build system with a modular structure that supports multiple compilation targets and testing configurations.

### Project Structure and Modules

```mermaid
graph TB
    subgraph "Root CMake Configuration"
        A[CMakeLists.txt]
    end
    
    subgraph "Core Library Module"
        B[libpeconv/CMakeLists.txt]
        C[libpeconv_static_lib]
    end
    
    subgraph "Application Modules"
        D[run_pe/CMakeLists.txt]
        E[run_pe_executable]
        F[pe_unmapper/CMakeLists.txt]
        G[pe_unmapper_executable]
    end
    
    subgraph "Testing Module"
        H[tests/CMakeLists.txt]
        I[tests_executable]
        J[test_case1/CMakeLists.txt]
        K[test_case3/CMakeLists.txt]
        L[test_case4/CMakeLists.txt]
        M[test_case5/CMakeLists.txt]
        N[test_case6/CMakeLists.txt]
        O[test_case7/CMakeLists.txt]
    end
    
    A --> B
    A --> D
    A --> F
    A --> H
    
    B --> C
    D --> E
    F --> G
    H --> I
    H --> J
    H --> K
    H --> L
    H --> M
    H --> N
    H --> O
    
    C --> E
    C --> G
    C --> I
```

**Sources:** [CMakeLists.txt:1-43](), [tests/CMakeLists.txt:1-175](), [run_pe/CMakeLists.txt:1-31]()

### Build Configuration Options

The main CMake configuration provides several build options:

| Option | Default | Purpose |
|--------|---------|---------|
| `PECONV_BUILD_TESTING` | `ON` | Enable test suite compilation and execution |
| `PECONV_LIB_INSTALL` | `ON` | Enable installation of library and tools |
| `PECONV_UNICODE` | `OFF` | Enable Unicode support throughout the codebase |

The build system defines key module constants and paths:

```mermaid
graph LR
    subgraph "Module Constants"
        A["M_PECONV_LIB = libpeconv"]
        B["M_PECONV_TEST = tests"]
        C["M_PE_UNMAPPER = pe_unmapper"]
        D["M_RUN_PE = run_pe"]
    end
    
    subgraph "Path Variables"
        E["PECONV_DIR"]
        F["UNMAPPER_DIR"]
        G["RUNPE_DIR"]
        H["PECONV_LIB"]
    end
    
    A --> E
    B --> E
    C --> F
    D --> G
    E --> H
```

**Sources:** [CMakeLists.txt:8-28]()

## Testing Framework Architecture

The testing system provides comprehensive validation of libpeconv functionality through automated test execution and specialized test applications.

### Test Runner Implementation

```mermaid
graph TB
    subgraph "Test Execution Flow"
        A[main.cpp]
        B[make_test_function]
        C[test_id_switch_statement]
    end
    
    subgraph "Test Categories"
        D[load_self]
        E[deploy_self]
        F[brutforce_crackme_f4_3]
        G[hook_testcase]
        H[decode_crackme_f4_6]
        I[replace_func_testcase]
        J[replace_delayed_imps]
        K[hook_self_local]
        L[check_modules]
        M[imports_mix]
        N[test_load_with_tls_callbacks]
        O[test_load_with_exception_table]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    C --> J
    C --> K
    C --> L
    C --> M
    C --> N
    C --> O
```

**Sources:** [tests/main.cpp:23-52]()

The test runner accepts command-line arguments in the format: `tests.exe <test_id> [test_argument]`

### Test Case Applications

The testing framework includes specialized applications that serve as targets for various testing scenarios:

```mermaid
graph TB
    subgraph "Test Applications Built"
        A[test_case1_exe]
        B[test_case3_32_exe]
        C[test_case3_64_exe]
        D[test_case4_exe]
        E[test_case5_exe_exe]
        F[test_case6_exe]
        G[test_case7_exe]
        H[payload_dll]
    end
    
    subgraph "Test Categories Using Applications"
        I["TestHookMessageBox (test_id: 5)"]
        J["TestReplaceFunc32/64 (test_id: 8)"]
        K["TestDelayedImps (test_id: 9)"]
        L["TestMixImp (test_id: 13)"]
        M["TestFindBase (test_id: 14)"]
        N["TestTLSCallbacks (test_id: 17)"]
        O["TestExceptionTbl (test_id: 18)"]
    end
    
    A --> I
    B --> J
    C --> J
    D --> K
    E --> L
    E --> M
    F --> N
    G --> O
    H --> |64-bit only| O
```

**Sources:** [tests/CMakeLists.txt:65-70](), [tests/CMakeLists.txt:101-174]()

## Test Execution and Categories

### Automated Test Suite Configuration

The CMake testing configuration defines 18 distinct test categories with specific pass/fail criteria:

| Test ID | Test Name | Architecture | Purpose |
|---------|-----------|-------------|---------|
| 1 | `TestLoadSelf` | Both | Compare relocations with Windows Loader |
| 2 | `TestDeploySelf` | Both | Load and deploy current process image |
| 3 | `TestCrackmeF4_3` | 32-bit only | FlareOn4 Crackme 3 bruteforcer |
| 4 | `TestDeploySelfExpResolver` | Both | Deploy with export-based resolver |
| 5 | `TestHookMessageBox` | Both | Hook test_case1 application |
| 6 | `TestCrackmeF4_6` | 64-bit only | FlareOn2017 Challenge6 solver |
| 8 | `TestReplaceFunc32/64` | Arch-specific | Function replacement testing |
| 9 | `TestDelayedImps` | Both | Delay-load import hooking |
| 11 | `TestLocalRedirect` | Both | Local function redirection |
| 12 | `TestPEBLookup` | Both | Process Environment Block lookup |
| 13 | `TestMixImp` | Both | Mixed import testing |
| 14 | `TestFindBase` | Both | Base address detection |
| 15 | `TestFindJumpToDotNet` | Both | .NET jump detection |
| 16 | `TestDetectMode32/64` | Arch-specific | Virtual/raw format detection |
| 17 | `TestTLSCallbacks` | Both | TLS callback execution |
| 18 | `TestExceptionTbl` | 64-bit only | Exception table handling |

**Sources:** [tests/CMakeLists.txt:78-174]()

### Test Source Organization

```mermaid
graph LR
    subgraph "Test Implementation Files"
        A[test_loading.cpp]
        B[test_loading_imps.cpp] 
        C[test_crackme_f4_3.cpp]
        D[test_hooking_imps.cpp]
        E[test_crackme_f4_6.cpp]
        F[test_load_ntdll.cpp]
        G[test_replacing_func.cpp]
        H[test_delayed_imps.cpp]
        I[test_imp_list.cpp]
        J[test_hooking_local.cpp]
        K[test_peb_lookup.cpp]
        L[test_imports_mix.cpp]
        M[test_found_base.cpp]
        N[test_fix_dotnet.cpp]
        O[test_format_detect.cpp]
        P[test_tls_callbacks.cpp]
        Q[test_exceptions.cpp]
    end
    
    subgraph "Test Headers"
        AA[test_loading.h]
        BB[test_loading_imps.h]
        CC[test_crackme_f4_3.h]
        DD[test_hooking_imps.h]
        EE[test_crackme_f4_6.h]
        FF[test_load_ntdll.h]
        GG[test_replacing_func.h]
        HH[test_delayed_imps.h]
        II[test_imp_list.h]
        JJ[test_hooking_local.h]
        KK[test_peb_lookup.h]
        LL[test_imports_mix.h]
        MM[test_found_base.h]
        NN[test_fix_dotnet.h]
        OO[test_format_detect.h]
        PP[test_tls_callbacks.h]
        QQ[test_exceptions.h]
    end
    
    A --> AA
    B --> BB
    C --> CC
    D --> DD
    E --> EE
    F --> FF
    G --> GG
    H --> HH
    I --> II
    J --> JJ
    K --> KK
    L --> LL
    M --> MM
    N --> NN
    O --> OO
    P --> PP
    Q --> QQ
```

**Sources:** [tests/CMakeLists.txt:11-54]()

### Architecture-Specific Testing

The framework handles architecture-specific tests through conditional compilation:

- **32-bit specific tests**: FlareOn4 Crackme 3 (`test_id: 3`) tests 32-bit PE manipulation
- **64-bit specific tests**: FlareOn2017 Challenge6 (`test_id: 6`) and exception table testing (`test_id: 18`) 
- **Architecture-aware tests**: Function replacement tests (`test_id: 8`) and format detection tests (`test_id: 16`) use different executables based on target architecture

**Sources:** [tests/CMakeLists.txt:88-93](), [tests/CMakeLists.txt:104-109](), [tests/CMakeLists.txt:112-121](), [tests/CMakeLists.txt:169-174]()

## Development Workflow

### Build Dependencies and Targets

The build system establishes clear dependency relationships ensuring proper compilation order:

```mermaid
graph TB
    subgraph "Library Dependencies"
        A[libpeconv_static_library]
    end
    
    subgraph "Application Dependencies"
        B[run_pe_executable]
        C[pe_unmapper_executable]
        D[tests_executable]
    end
    
    subgraph "Test Case Dependencies"
        E[test_case1]
        F[test_case3]
        G[test_case4]
        H[test_case5]
        I[test_case6]
        J[test_case7]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    E --> D
    F --> D
```

**Sources:** [CMakeLists.txt:33-41](), [tests/CMakeLists.txt:62](), [run_pe/CMakeLists.txt:24]()

### Test Execution Patterns

Test execution follows consistent patterns with standardized output validation:

- **Success Pattern**: Tests output `"Test passed"` for successful completion
- **Failure Detection**: Regular expressions match specific failure patterns like `"Failed"` or `"Loaded proc is not matching the default one!"`
- **Specialized Outputs**: Some tests expect specific strings like `"Hooking test passed"`, `"Password: NR7YcqGFUn0"`, or `"Exception handled:"`

**Sources:** [tests/CMakeLists.txt:82](), [tests/CMakeLists.txt:102](), [tests/CMakeLists.txt:124](), [tests/CMakeLists.txt:165](), [tests/CMakeLists.txt:172]()

### Installation and Packaging

The build system supports optional installation through the `PECONV_LIB_INSTALL` flag, installing executables to standard system directories using `GNUInstallDirs`.

**Sources:** [run_pe/CMakeLists.txt:26-30](), [tests/CMakeLists.txt:73]()

---

