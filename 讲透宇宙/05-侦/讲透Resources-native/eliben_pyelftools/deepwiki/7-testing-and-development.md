<!-- source: DeepWiki mcp.deepwiki.com · repo eliben/pyelftools · page 7 Testing and Development · fetched 2026-11-16 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [elftools/dwarf/callframe.py](elftools/dwarf/callframe.py)
- [elftools/dwarf/constants.py](elftools/dwarf/constants.py)
- [elftools/dwarf/descriptions.py](elftools/dwarf/descriptions.py)
- [scripts/readelf.py](scripts/readelf.py)
- [test/run_readelf_tests.py](test/run_readelf_tests.py)
- [test/test_arm_support.py](test/test_arm_support.py)
- [test/test_callframe.py](test/test_callframe.py)
- [test/test_dwarf_lineprogram.py](test/test_dwarf_lineprogram.py)
- [test/test_dwarf_structs.py](test/test_dwarf_structs.py)
- [test/test_elffile.py](test/test_elffile.py)
- [test/test_utils.py](test/test_utils.py)

</details>



This document covers the comprehensive testing infrastructure and development practices used in pyelftools. The testing framework ensures compatibility with reference implementations, validates core functionality through unit tests, and maintains code quality through automated continuous integration.

For information about the core library architecture being tested, see [Core Architecture](#2). For usage examples that demonstrate the library's capabilities, see [Usage Examples](#6).

## Testing Framework Overview

The pyelftools testing infrastructure is built around three main pillars: comparison testing against reference implementations, comprehensive unit testing, and automated validation of examples. This multi-layered approach ensures both functional correctness and compatibility with established tools.

**Testing Infrastructure Components**

```mermaid
graph TB
    subgraph "Comparison Testing"
        ReadElfTests["test/run_readelf_tests.py<br/>GNU readelf Comparison"]
        DwarfDumpTests["test/run_dwarfdump_tests.py<br/>llvm-dwarfdump Comparison"]
    end
    
    subgraph "Unit Testing"
        AllUnittests["test/run_all_unittests.py<br/>Unit Test Runner"]
        TestDwarfLineprogram["test/test_dwarf_lineprogram.py<br/>LineProgram Tests"]
        TestCallframe["test/test_callframe.py<br/>CallFrame Tests"]
        TestUtils["test/test_utils.py<br/>Utilities Tests"]
        TestElffile["test/test_elffile.py<br/>ELF File Tests"]
        TestArmSupport["test/test_arm_support.py<br/>ARM Architecture Tests"]
        TestDwarfStructs["test/test_dwarf_structs.py<br/>DWARF Structure Tests"]
    end
    
    subgraph "Example Validation"
        ExampleTests["test/run_examples_test.py<br/>Example Script Validation"]
    end
    
    subgraph "Reference Tools"
        GNUReadElf["GNU readelf<br/>System Binary"]
        LLVMDwarfDump["llvm-dwarfdump<br/>System Binary"]
    end
    
    subgraph "Test Data"
        TestFiles["test/testfiles_for_*/<br/>Sample ELF Binaries"]
    end
    
    subgraph "CI Pipeline"
        GitHubActions[".github/workflows/ci.yml<br/>Automated Testing"]
    end
    
    ReadElfTests --> GNUReadElf
    ReadElfTests --> TestFiles
    DwarfDumpTests --> LLVMDwarfDump
    DwarfDumpTests --> TestFiles
    AllUnittests --> TestDwarfLineprogram
    AllUnittests --> TestCallframe
    AllUnittests --> TestUtils
    AllUnittests --> TestElffile
    AllUnittests --> TestArmSupport
    AllUnittests --> TestDwarfStructs
    ExampleTests --> TestFiles
    GitHubActions --> ReadElfTests
    GitHubActions --> AllUnittests
    GitHubActions --> ExampleTests
```

Sources: [test/run_readelf_tests.py:1-327](), [.github/workflows/ci.yml:1-28]()

## Comparison Testing Infrastructure

The backbone of pyelftools testing is the comparison against reference implementations, particularly GNU readelf. The `run_readelf_tests.py` script orchestrates this process by executing both the reference tool and the pyelftools implementation on the same test files, then comparing their outputs.

**Comparison Testing Workflow**

```mermaid
graph LR
    subgraph "Test Discovery"
        DiscoverTestfiles["discover_testfiles()"]
        TestFilesDir["test/testfiles_for_readelf/"]
    end
    
    subgraph "Test Execution"
        RunTestOnFile["run_test_on_file()"]
        ReadelfPath["READELF_PATH<br/>(GNU readelf)"]
        ScriptsReadelf["scripts/readelf.py<br/>(pyelftools)"]
    end
    
    subgraph "Output Comparison"
        CompareOutput["compare_output()"]
        PrepareLines["prepare_lines()"]
        OutputNormalization["Output Normalization<br/>Whitespace, Hex Format"]
    end
    
    subgraph "Test Options"
        ElfHeader["-e (ELF Header)"]
        DynamicSection["-d (Dynamic Section)"]
        SymbolTables["-s (Symbol Tables)"]
        Notes["-n (Notes)"]
        Relocations["-r (Relocations)"]
        HexDump["-x.text (Hex Dump)"]
        DebugInfo["--debug-dump=info"]
        DebugFrames["--debug-dump=frames"]
    end
    
    DiscoverTestfiles --> TestFilesDir
    TestFilesDir --> RunTestOnFile
    RunTestOnFile --> ReadelfPath
    RunTestOnFile --> ScriptsReadelf
    ReadelfPath --> CompareOutput
    ScriptsReadelf --> CompareOutput
    CompareOutput --> PrepareLines
    PrepareLines --> OutputNormalization
    RunTestOnFile --> ElfHeader
    RunTestOnFile --> DynamicSection
    RunTestOnFile --> SymbolTables
    RunTestOnFile --> Notes
    RunTestOnFile --> Relocations
    RunTestOnFile --> HexDump
    RunTestOnFile --> DebugInfo
    RunTestOnFile --> DebugFrames
```

The comparison testing supports a comprehensive set of readelf options, defined in the `options` list within `run_test_on_file()`. Key features include:

| Option | Purpose | Implementation |
|--------|---------|----------------|
| `-e` | ELF header information | [scripts/readelf.py:118-175]() |
| `-d` | Dynamic section contents | [scripts/readelf.py:502-558]() |
| `-s` | Symbol table information | [scripts/readelf.py:428-501]() |
| `-r` | Relocation information | [scripts/readelf.py:573-657]() |
| `--debug-dump=info` | DWARF debug information | [scripts/readelf.py:1184-1284]() |
| `--debug-dump=frames` | Call frame information | [scripts/readelf.py:1640-1790]() |

Sources: [test/run_readelf_tests.py:53-142](), [scripts/readelf.py:98-3158]()

## Unit Testing Framework

The unit testing framework uses Python's standard `unittest` module to validate individual components. Each major subsystem has dedicated test modules that verify functionality in isolation.

**Unit Test Architecture**

```mermaid
graph TB
    subgraph "Test Organization"
        TestRunner["test/run_all_unittests.py"]
    end
    
    subgraph "DWARF Testing"
        TestDwarfLineprogram["TestLineProgram"]
        TestCallframe["TestCallFrame"]
        TestDwarfStructs["TestDWARFStructs"]
        MakeProgramInStream["_make_program_in_stream()"]
        AssertLineState["assertLineState()"]
        AssertInstruction["assertInstruction()"]
    end
    
    subgraph "ELF Testing"
        TestElffile["TestMap<br/>TestSectionFilter"]
        TestArmSupport["TestARMSupport"]
        MockELF["MockELF<br/>(Test Double)"]
        AddressOffsets["address_offsets()"]
    end
    
    subgraph "Utility Testing"
        TestUtils["TestUtils"]
        TestParseCstring["Test_parse_cstring_from_stream"]
        TestPreserveStreamPos["Test_preserve_stream_pos"]
        TestMergeDicts["Test_merge_dicts"]
    end
    
    subgraph "Test Data"
        TestFilesUnittests["test/testfiles_for_unittests/"]
        SimpleGccElfArm["simple_gcc.elf.arm"]
        ArmExidxTestSo["arm_exidx_test.so"]
        SimpleMipselElf["simple_mipsel.elf"]
    end
    
    TestRunner --> TestDwarfLineprogram
    TestRunner --> TestCallframe
    TestRunner --> TestDwarfStructs
    TestRunner --> TestElffile
    TestRunner --> TestArmSupport
    TestRunner --> TestUtils
    TestDwarfLineprogram --> MakeProgramInStream
    TestDwarfLineprogram --> AssertLineState
    TestCallframe --> AssertInstruction
    TestElffile --> MockELF
    TestElffile --> AddressOffsets
    TestUtils --> TestParseCstring
    TestUtils --> TestPreserveStreamPos
    TestUtils --> TestMergeDicts
    TestDwarfLineprogram --> TestFilesUnittests
    TestArmSupport --> SimpleGccElfArm
    TestElffile --> ArmExidxTestSo
    TestCallframe --> SimpleMipselElf
```

Key unit test patterns include:

**Test Helper Methods**: Many test classes implement custom assertion methods for domain-specific validation:
- `assertLineState()` in `TestLineProgram` for validating DWARF line program states
- `assertInstruction()` in `TestCallFrame` for verifying call frame instructions
- `_make_program_in_stream()` for creating test DWARF line programs

**Mock Objects**: The framework uses mock objects like `MockELF` in `TestMap` to test specific functionality without requiring full ELF files.

**Test Data Files**: Unit tests reference specific test files in `test/testfiles_for_unittests/` for architecture-specific and feature-specific testing.

Sources: [test/test_dwarf_lineprogram.py:15-126](), [test/test_callframe.py:21-223](), [test/test_elffile.py:13-65](), [test/test_utils.py:15-68]()

## Test Data Management

The testing framework relies on carefully curated test data organized into specific directories based on testing type and reference tools.

**Test Data Organization**

```mermaid
graph TB
    subgraph "Test File Directories"
        TestfilesReadelf["test/testfiles_for_readelf/<br/>Comparison Test Data"]
        TestfilesDwarfdump["test/testfiles_for_dwarfdump/<br/>DWARF Comparison Data"]
        TestfilesUnittests["test/testfiles_for_unittests/<br/>Unit Test Data"]
    end
    
    subgraph "File Discovery"
        DiscoverTestfiles["discover_testfiles(rootdir)"]
        ElfExtension["*.elf filter"]
    end
    
    subgraph "Specialized Test Files"
        DwarfDebugTypes["dwarf_debug_types.elf<br/>(Skip frames tests)"]
        DwarfV4cie["dwarf_v4cie*<br/>(Skip frames-interp)"]
        CoreFiles["core* files<br/>(Skip notes tests)"]
        EabiFiles["*-eabi-* files<br/>(ARM-specific tests)"]
    end
    
    subgraph "Test File Properties"
        ElfFormat["ELF Binary Format"]
        DwarfSections["DWARF Debug Sections"]
        ArchSpecific["Architecture-Specific"]
        SpecialCases["Edge Cases & Regressions"]
    end
    
    DiscoverTestfiles --> TestfilesReadelf
    DiscoverTestfiles --> ElfExtension
    TestfilesReadelf --> DwarfDebugTypes
    TestfilesReadelf --> DwarfV4cie
    TestfilesReadelf --> CoreFiles
    TestfilesReadelf --> EabiFiles
    DwarfDebugTypes --> SpecialCases
    DwarfV4cie --> SpecialCases
    CoreFiles --> SpecialCases
    EabiFiles --> ArchSpecific
    TestfilesReadelf --> ElfFormat
    TestfilesReadelf --> DwarfSections
```

The test data management includes special handling for problematic files:

| File Pattern | Issue | Workaround |
|-------------|--------|------------|
| `dwarf_debug_types.elf` | Binutils bug #31973 in FDE length calculation | Skip `--debug-dump=frames*` tests |
| `dwarf_v4cie*` files | Binutils bug #31975 with CIE ahead of FDE | Skip `--debug-dump=frames-interp` |
| `core*` files | Incomplete note section implementation | Skip `-n` option tests |
| Non-EABI ARM files | Architecture-specific features | Skip `--arch-specific` tests |

Sources: [test/run_readelf_tests.py:44-84](), [test/run_readelf_tests.py:74-103]()

## Continuous Integration

The CI pipeline uses GitHub Actions to automatically test pyelftools across multiple Python versions, ensuring compatibility and preventing regressions.

**CI/CD Pipeline Configuration**

```mermaid
graph LR
    subgraph "Trigger Events"
        PushMain["Push to main branch"]
        PullRequest["Pull Request to main"]
    end
    
    subgraph "Test Matrix"
        Python39["Python 3.9"]
        Python310["Python 3.10"]  
        Python311["Python 3.11"]
        Python312["Python 3.12"]
        Python313["Python 3.13"]
        UbuntuLatest["ubuntu-latest OS"]
    end
    
    subgraph "CI Steps"
        Checkout["actions/checkout@v4"]
        SetupPython["actions/setup-python@v4"]
        RunTests["python test/all_tests.py"]
    end
    
    subgraph "Test Execution"
        AllTestsPy["test/all_tests.py<br/>Master Test Runner"]
        UnittestSuite["Unit Test Suite"]
        ComparisonTests["Comparison Tests"]
        ExampleTests["Example Validation"]
    end
    
    PushMain --> Python39
    PullRequest --> Python39
    PushMain --> Python310
    PushMain --> Python311
    PushMain --> Python312
    PushMain --> Python313
    Python39 --> UbuntuLatest
    Python310 --> UbuntuLatest
    Python311 --> UbuntuLatest
    Python312 --> UbuntuLatest
    Python313 --> UbuntuLatest
    UbuntuLatest --> Checkout
    Checkout --> SetupPython
    SetupPython --> RunTests
    RunTests --> AllTestsPy
    AllTestsPy --> UnittestSuite
    AllTestsPy --> ComparisonTests
    AllTestsPy --> ExampleTests
```

The CI configuration is minimal but comprehensive, testing across the full range of supported Python versions. The `test/all_tests.py` script serves as the entry point that orchestrates all test suites.

Key CI characteristics:
- **Multi-version testing**: Ensures compatibility across Python 3.9-3.13
- **Single OS focus**: Uses Ubuntu latest, which covers the primary deployment environment
- **Comprehensive test coverage**: Runs all test types through a single command
- **Fast feedback**: Lightweight configuration ensures quick build times

Sources: [.github/workflows/ci.yml:1-28]()

## Development Practices

The testing infrastructure embodies several key development practices that ensure code quality and maintainability.

**Output Comparison Methodology**

The comparison testing includes sophisticated output normalization to handle differences between GNU readelf and pyelftools that don't indicate functional problems:

```mermaid
graph TB
    subgraph "Output Processing"
        PrepareLines["prepare_lines()<br/>Normalize whitespace"]
        RemoveEmpty["Remove empty lines"]
        Lowercase["Convert to lowercase"]
    end
    
    subgraph "Comparison Logic"
        ExactMatch["Exact string comparison"]
        HexPrecision["Handle hex precision differences<br/>(008f3b vs 8f3b)"]
        Truncation["Handle symbol truncation<br/>([...] patterns)"]
        ArchSpecific["Architecture-specific differences"]
    end
    
    subgraph "Special Cases"
        ViewColumn["DWARF line table View column<br/>removal"]
        TlsFlags["TLS section flags<br/>t (tls), l (large), d (mbind)"]
        OsAbi["OS/ABI variations<br/>unix-gnu vs unix-linux"]
        ConstValue["32-bit LEB128 boundary values"]
    end
    
    PrepareLines --> RemoveEmpty
    RemoveEmpty --> Lowercase
    Lowercase --> ExactMatch
    ExactMatch --> HexPrecision
    HexPrecision --> Truncation
    Truncation --> ArchSpecific
    ExactMatch --> ViewColumn
    ExactMatch --> TlsFlags
    ExactMatch --> OsAbi
    ExactMatch --> ConstValue
```

**Error Handling and Debugging**: The testing framework includes comprehensive debugging support:

- `dump_output_to_temp_files()` function preserves failing test outputs for analysis
- Verbose mode provides detailed execution timing and command information
- Parallel testing mode for performance with automatic fallback to serial execution

**Test Organization Principles**:
- **Separation of concerns**: Unit tests for individual components, integration tests for tool compatibility
- **Reproducible test data**: Curated binary files with known properties
- **Defensive testing**: Special case handling for known binutils bugs and edge cases

Sources: [test/run_readelf_tests.py:145-257](), [test/utils.py:20-50]()

---

