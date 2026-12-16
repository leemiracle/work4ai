<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/Yagi · page 10 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/6502_payload_test.cc](tests/6502_payload_test.cc)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/mock_symbol_test.h](tests/mock_symbol_test.h)
- [tests/x86_payload_32bits_test_local_var.cc](tests/x86_payload_32bits_test_local_var.cc)

</details>



This page provides resources for developers who want to extend, test, or contribute to the Yagi project. It covers the testing framework, mock infrastructure, architecture validation, and build system configuration for development workflows.

For information about the core build process and installation, see [Building from Source](#2.1). For details about the plugin architecture being tested, see [Core Decompilation Engine](#3).

## Testing Framework Architecture

Yagi uses Google Test (gtest) as its primary testing framework, integrated through CMake's FetchContent mechanism. The test suite is designed around mock objects that isolate components for unit testing and architecture-specific payload tests that validate decompilation accuracy.

### Test Infrastructure Components

```mermaid
graph TB
    subgraph "Test Executable"
        UNITTEST["yagi_unit_test"]
        GTEST["gtest_main"]
        YAGISTATIC["yagi_static"]
    end
    
    subgraph "Mock Infrastructure"
        MOCKLOG["MockLogger"]
        MOCKSYMB["MockSymbolInfoFactory"]
        MOCKTYPE["MockTypeInfoFactory"] 
        MOCKLOAD["MockLoaderFactory"]
    end
    
    subgraph "Architecture Tests"
        X86_16["x86_payload_16bits_test"]
        X86_32["x86_payload_32bits_test"]
        X86_64["x86_payload_64bits_test"]
        ARM_32["ARM_payload_32bits_test"]
        PPC_32["PPC_payload_32bits_test"]
        MIPS_32["MIPS_payload_32bits_test"]
        SPARC_32["Sparc_payload_32bits_test"]
        CHIP_6502["6502_payload_test"]
        Z80_TEST["z80_payload_test"]
    end
    
    subgraph "Test Resources"
        SLAFILES["Compiled .sla Files"]
        GHIDRAPROC["Ghidra/Processors Directory"]
        TESTENV["GHIDRADIRTEST Environment"]
    end
    
    UNITTEST --> GTEST
    UNITTEST --> YAGISTATIC
    
    UNITTEST --> MOCKLOG
    UNITTEST --> MOCKSYMB
    UNITTEST --> MOCKTYPE
    UNITTEST --> MOCKLOAD
    
    UNITTEST --> X86_16
    UNITTEST --> X86_32
    UNITTEST --> X86_64
    UNITTEST --> ARM_32
    UNITTEST --> PPC_32
    UNITTEST --> MIPS_32
    UNITTEST --> SPARC_32
    UNITTEST --> CHIP_6502
    UNITTEST --> Z80_TEST
    
    X86_16 --> SLAFILES
    X86_32 --> SLAFILES
    X86_64 --> SLAFILES
    ARM_32 --> SLAFILES
    PPC_32 --> SLAFILES
    MIPS_32 --> SLAFILES
    SPARC_32 --> SLAFILES
    CHIP_6502 --> SLAFILES
    Z80_TEST --> SLAFILES
    
    SLAFILES --> GHIDRAPROC
    GHIDRAPROC --> TESTENV
```

Sources: [tests/CMakeLists.txt:1-96]()

## Mock Testing Infrastructure

The testing framework provides comprehensive mock objects that simulate IDA Pro's interfaces, allowing isolated testing of decompilation components without requiring a full IDA environment.

### Mock Object Hierarchy

```mermaid
graph TB
    subgraph "Factory Interfaces"
        SYMBFACTORY["SymbolInfoFactory"]
        TYPEFACTORY["TypeInfoFactory"]
        LOADERFACTORY["LoaderFactory"]
        LOGGER["Logger"]
    end
    
    subgraph "Mock Implementations"
        MOCKSYMBFACT["MockSymbolInfoFactory"]
        MOCKTYPEFACT["MockTypeInfoFactory"]
        MOCKLOADFACT["MockLoaderFactory"]
        MOCKLOG["MockLogger"]
    end
    
    subgraph "Symbol Mock Classes"
        MOCKSYMB["MockSymbolInfo"]
        MOCKFUNCSYMB["MockFunctionSymbolInfo"]
    end
    
    subgraph "Type Mock Classes"
        MOCKTYPE["MockTypeInfo"]
    end
    
    subgraph "Callback Functions"
        FINDCB["MockSymbolInfoFactoryFind"]
        FINDFUNCCB["MockSymbolInfoFactoryFindFunction"]
        TYPECB["TypeInfoFactory callbacks"]
        LOADCB["LoaderFactory callback"]
    end
    
    SYMBFACTORY --> MOCKSYMBFACT
    TYPEFACTORY --> MOCKTYPEFACT
    LOADERFACTORY --> MOCKLOADFACT
    LOGGER --> MOCKLOG
    
    MOCKSYMBFACT --> MOCKSYMB
    MOCKSYMBFACT --> MOCKFUNCSYMB
    MOCKTYPEFACT --> MOCKTYPE
    
    MOCKSYMBFACT --> FINDCB
    MOCKSYMBFACT --> FINDFUNCCB
    MOCKTYPEFACT --> TYPECB
    MOCKLOADFACT --> LOADCB
```

### Mock Symbol Infrastructure

The `MockSymbolInfoFactory` class provides controllable symbol resolution through callback functions, enabling precise testing scenarios:

| Mock Class | Purpose | Key Methods |
|------------|---------|-------------|
| `MockSymbolInfoFactory` | Factory for creating symbol info objects | `find()`, `find_function()` |
| `MockSymbolInfo` | Basic symbol information | `getFunctionSize()`, `isFunction()`, `isLabel()` |
| `MockFunctionSymbolInfo` | Function-specific symbol data | `findStackVar()`, `findName()`, `saveType()` |

The mock system uses `std::function` callbacks to allow test cases to define custom behavior:

```cpp
using MockSymbolInfoFactoryFind = std::function<std::optional<std::unique_ptr<yagi::SymbolInfo>>(uint64_t)>;
using MockSymbolInfoFactoryFindFunction = std::function<std::optional<std::unique_ptr<yagi::FunctionSymbolInfo>>(uint64_t)>;
```

Sources: [tests/mock_symbol_test.h:1-143]()

## Architecture Testing with Payload Validation

Architecture-specific tests use binary payloads to validate decompilation accuracy across different processor architectures. Each test creates a controlled environment with known input and expected output.

### Payload Test Structure

```mermaid
sequenceDiagram
    participant TEST["Test Case"]
    participant ARCH["YagiArchitecture"]
    participant MOCK["Mock Factories"]
    participant GHIDRA["Ghidra Engine"]
    participant ASSERT["Assertions"]
    
    TEST->>MOCK: "Setup mock callbacks"
    TEST->>ARCH: "Create YagiArchitecture"
    ARCH->>MOCK: "Initialize with mocks"
    
    TEST->>ARCH: "init(DocumentStorage)"
    TEST->>ARCH: "findFunction(address)"
    TEST->>ARCH: "performActions(function)"
    
    ARCH->>GHIDRA: "Decompile payload"
    GHIDRA-->>ARCH: "Generated C code"
    
    TEST->>ARCH: "setPrintLanguage('c-language')"
    TEST->>ARCH: "print->docFunction(func)"
    
    ARCH-->>TEST: "Decompiled output string"
    TEST->>ASSERT: "ASSERT_STREQ(expected, actual)"
```

### Test Configuration Parameters

Each payload test configures specific parameters for the target architecture:

| Parameter | Example Value | Purpose |
|-----------|---------------|---------|
| Architecture String | `"x86:LE:32:default:windows"` | Defines processor, endianness, word size |
| Function Address | `0x401fa0` | Start address of test function |
| Function Size | `34` | Size in bytes of test function |
| Calling Convention | `"__stdcall"` | Expected calling convention |

Example test setup from x86 32-bit local variable test:

```cpp
auto arch = std::make_unique<yagi::YagiArchitecture>(
    "test",
    "x86:LE:32:default:windows",
    std::make_unique<MockLoaderFactory>([](uint1* ptr, int4 size, const Address& addr) {
        memcpy(ptr, PAYLOAD + addr.getOffset() - FUNC_ADDR, size);
    }),
    // ... other mock factories
    "__stdcall"
);
```

Sources: [tests/x86_payload_32bits_test_local_var.cc:1-128](), [tests/6502_payload_test.cc:1-67]()

## Build System Integration

The CMake build system handles test compilation, dependency management, and resource preparation for the development environment.

### Test Build Dependencies

```mermaid
graph TB
    subgraph "External Dependencies"
        GTEST["Google Test (FetchContent)"]
        GHIDRAREPO["Ghidra Source Repository"]
        SLEIGHCOMP["Sleigh Compiler"]
    end
    
    subgraph "Core Libraries"
        YAGISTATIC["yagi_static"]
        LIBBASE["libbase.lib"]
        LIBDECOMP["libdecomp"]
    end
    
    subgraph "Test Resources"
        SLATARGETS["SLA Build Targets"]
        COPYSLA["copy_sla_files Target"]
        PROCESSORS["Ghidra/Processors Copy"]
    end
    
    subgraph "Test Executable"
        UNITTESTS["yagi_unit_test"]
        TESTDISCOVERY["gtest_discover_tests"]
    end
    
    GTEST --> UNITTESTS
    YAGISTATIC --> UNITTESTS
    LIBBASE --> UNITTESTS
    
    GHIDRAREPO --> PROCESSORS
    SLEIGHCOMP --> SLATARGETS
    SLATARGETS --> COPYSLA
    COPYSLA --> UNITTESTS
    PROCESSORS --> UNITTESTS
    
    UNITTESTS --> TESTDISCOVERY
```

### SLA File Management

The build system automatically compiles Sleigh language definitions and copies them to the test environment:

| Architecture | SLA File | Target Directory |
|--------------|----------|------------------|
| x86 32-bit | `x86.sla` | `Ghidra/Processors/x86/data/languages/` |
| x86 64-bit | `x86-64.sla` | `Ghidra/Processors/x86/data/languages/` |
| ARM | `ARM7_le.sla`, `ARM7_be.sla` | `Ghidra/Processors/ARM/data/languages/` |
| MIPS | `mips32le.sla`, `mips32be.sla` | `Ghidra/Processors/PowerPC/data/languages/` |
| 6502 | `6502.sla` | `Ghidra/Processors/6502/data/languages/` |

The `copy_sla_files` target ensures all compiled language definitions are available before tests run, with dependencies on individual SLA build targets like `sla_x86`, `sla_x86_64`, etc.

### Test Environment Configuration

Tests run with the `GHIDRADIRTEST` environment variable pointing to the build directory containing copied Ghidra processor definitions:

```cmake
gtest_discover_tests(yagi_unit_test
    PROPERTIES ENVIRONMENT "GHIDRADIRTEST=${CMAKE_CURRENT_BINARY_DIR}"
)
```

Sources: [tests/CMakeLists.txt:62-95]()

---

