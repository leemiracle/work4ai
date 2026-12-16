<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-emu · page 7 Development and Contributing · fetched 2026-11-16 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-APACHE.TXT](LICENSE-APACHE.TXT)
- [tests/README.md](tests/README.md)

</details>



This document provides guidance for developers who want to contribute to or extend the flare-emu framework. It covers the development environment setup, code architecture, testing procedures, and contribution guidelines.

For information about using flare-emu in your analysis workflows, see [Examples and Applications](#6). For details about the core framework implementation, see [Core Framework](#2).

## Development Environment Setup

The flare-emu framework is designed to work within existing reverse engineering environments and requires specific dependencies for development and testing.

### Prerequisites

The development environment requires:

| Component | Purpose | Integration |
|-----------|---------|-------------|
| Python 3.x | Core runtime | Required for all components |
| Unicorn Engine | Emulation backend | Core dependency for `EmuHelper` |
| IDA Pro | Analysis framework | Optional, for `IdaProAnalysisHelper` testing |
| Radare2 + r2pipe | Analysis framework | Optional, for `Radare2AnalysisHelper` testing |
| Rizin + rzpipe | Analysis framework | Optional, for `RizinAnalysisHelper` testing |

### Repository Structure

```mermaid
graph TD
    ROOT["flare-emu/"]
    ROOT --> CORE["flare_emu.py"]
    ROOT --> IDA["flare_emu_ida.py"]
    ROOT --> R2["flare_emu_radare.py"]
    ROOT --> RZ["flare_emu_rizin.py"]
    ROOT --> HOOKS["flare_emu_hooks.py"]
    ROOT --> TESTS["tests/"]
    ROOT --> EXAMPLES["rename_dynamic_imports.py"]
    ROOT --> LICENSE["LICENSE-APACHE.TXT"]
    
    TESTS --> TEST_CORE["flare_emu_test.py"]
    TESTS --> TEST_HOOKS["flare_emu_test_hooks.py"]
    TESTS --> TEST_OBJC["objc2_analyzer_test.py"]
    TESTS --> TEST_DISC["flare_emu_test_discovery.py"]
    TESTS --> TEST_README["README.md"]
    TESTS --> BINARIES["Test Binaries"]
    
    BINARIES --> MACHO["flare_emu_test_<arch>"]
    BINARIES --> PE["flare_emu_winhooks_test_x86.exe"]
    BINARIES --> OBJC_BIN["objc2_analyzer_test_<arch>"]
    BINARIES --> DISC_BIN["flare_emu_test_discovery"]
```

**Development Repository Structure**

*Sources: tests/README.md*

## Code Architecture for Contributors

Understanding the core architecture is essential for contributing effectively to flare-emu. The framework uses a modular design with clear separation between emulation logic, analysis framework integration, and hook systems.

### Core Class Hierarchy

```mermaid
graph TD
    subgraph "Core Classes"
        EmuHelper["EmuHelper"]
        AnalysisHelper["AnalysisHelper (Abstract)"]
    end
    
    subgraph "Framework Implementations"
        IdaPro["IdaProAnalysisHelper"]
        Radare2["Radare2AnalysisHelper"] 
        Rizin["RizinAnalysisHelper"]
    end
    
    subgraph "Hook System"
        HookManager["Hook Registration System"]
        BuiltinHooks["Built-in API Hooks"]
        CustomHooks["Custom Hook Interface"]
    end
    
    subgraph "Emulation APIs"
        EmulateRange["emulateRange()"]
        Iterate["iterate()"]
        IterateAllPaths["iterateAllPaths()"]
        EmulateBytes["emulateBytes()"]
        EmulateFrom["emulateFrom()"]
    end
    
    EmuHelper --> AnalysisHelper
    AnalysisHelper --> IdaPro
    AnalysisHelper --> Radare2
    AnalysisHelper --> Rizin
    
    EmuHelper --> HookManager
    HookManager --> BuiltinHooks
    HookManager --> CustomHooks
    
    EmuHelper --> EmulateRange
    EmuHelper --> Iterate
    EmuHelper --> IterateAllPaths
    EmuHelper --> EmulateBytes
    EmuHelper --> EmulateFrom
```

**Core Architecture for Extension Points**

### Key Extension Points

| Extension Point | Location | Purpose |
|----------------|----------|---------|
| `AnalysisHelper` subclasses | [flare_emu_ida.py](), [flare_emu_radare.py](), [flare_emu_rizin.py]() | Add support for new analysis frameworks |
| Hook functions | [flare_emu_hooks.py]() | Implement API emulation for new functions |
| Emulation methods | [flare_emu.py]() | Add new emulation strategies |
| Memory managers | [flare_emu.py]() | Customize memory layout and management |

*Sources: flare_emu.py, flare_emu_ida.py, flare_emu_radare.py, flare_emu_rizin.py, flare_emu_hooks.py*

## Testing Framework

The testing framework validates functionality across multiple analysis environments and binary formats. All tests must pass before contributions are accepted.

### Test Suite Organization

```mermaid
graph TD
    subgraph "Test Categories"
        BasicTests["Basic Emulation Tests"]
        HookTests["API Hook Validation"]
        DiscoveryTests["Code Discovery Tests"]
        ObjCTests["Objective-C Analysis Tests"]
    end
    
    subgraph "Test Scripts"
        BasicScript["flare_emu_test.py"]
        HookScript["flare_emu_test_hooks.py"]
        DiscScript["flare_emu_test_discovery.py"]
        ObjCScript["objc2_analyzer_test.py"]
    end
    
    subgraph "Test Binaries"
        MachOBasic["flare_emu_test_<arch>"]
        WinPE["flare_emu_winhooks_test_x86.exe"]
        MachODisc["flare_emu_test_discovery"]
        MachOObjC["objc2_analyzer_test_<arch>"]
    end
    
    BasicTests --> BasicScript
    HookTests --> HookScript
    DiscoveryTests --> DiscScript
    ObjCTests --> ObjCScript
    
    BasicScript --> MachOBasic
    HookScript --> WinPE
    DiscScript --> MachODisc
    ObjCScript --> MachOObjC
```

**Testing Framework Architecture**

### Running Tests

| Test Script | Target Binary | Purpose | Environment |
|-------------|---------------|---------|-------------|
| `flare_emu_test.py` | `flare_emu_test_<arch>` | Validate `emulateRange` and `iterate` | IDA Pro, Radare2, Rizin |
| `flare_emu_test_hooks.py` | `flare_emu_winhooks_test_x86.exe` | Validate API hook implementations | IDA Pro |
| `flare_emu_test_discovery.py` | `flare_emu_test_discovery` | Validate code discovery features | IDA Pro |
| `objc2_analyzer_test.py` | `objc2_analyzer_test_<arch>` | Validate Objective-C analysis | IDA Pro |

Test execution requires loading the appropriate binary into the target analysis framework and running the corresponding test script. The scripts output validation results and any detected errors.

*Sources: tests/README.md*

## Extension Development Patterns

### Creating Analysis Framework Adapters

To add support for a new analysis framework, implement the `AnalysisHelper` abstract interface:

```mermaid
graph LR
    subgraph "New Framework Integration"
        NewFramework["NewFrameworkAnalysisHelper"]
        Interface["AnalysisHelper Interface"]
        Methods["Required Methods"]
    end
    
    subgraph "Implementation Requirements"
        GetSegments["getSegments()"]
        GetFunctions["getFunctions()"]
        GetStrings["getStrings()"]
        Navigate["Navigation methods"]
        Symbols["Symbol resolution"]
    end
    
    Interface --> NewFramework
    NewFramework --> GetSegments
    NewFramework --> GetFunctions
    NewFramework --> GetStrings
    NewFramework --> Navigate
    NewFramework --> Symbols
```

**Analysis Framework Adapter Pattern**

### Developing Custom Hooks

Hook functions follow a standard signature pattern for integration with the emulation engine:

| Hook Component | Responsibility | Implementation |
|----------------|----------------|----------------|
| Function detection | Identify target API calls | Address-based or name-based matching |
| Parameter extraction | Read function arguments | Register and stack analysis |
| Behavior emulation | Simulate function effects | Memory operations and return values |
| State management | Track emulation state | Register and memory updates |

*Sources: flare_emu_hooks.py*

## Contributing Guidelines

### Code Standards

The flare-emu project follows these development standards:

| Standard | Requirement | Validation |
|----------|-------------|------------|
| Python compatibility | Python 3.x support | Cross-version testing |
| Framework integration | Support multiple analysis tools | IDA Pro, Radare2, Rizin testing |
| Error handling | Graceful degradation | Exception handling for missing dependencies |
| Documentation | Inline code documentation | Docstrings for public APIs |

### Contribution Process

```mermaid
flowchart TD
    subgraph "Development Workflow"
        Fork["Fork Repository"]
        Branch["Create Feature Branch"]
        Develop["Implement Changes"]
        Test["Run Test Suite"]
        Document["Update Documentation"]
        PR["Submit Pull Request"]
    end
    
    subgraph "Validation Requirements"
        TestPass["All Tests Pass"]
        CodeReview["Code Review"]
        Integration["Integration Testing"]
        Merge["Merge to Main"]
    end
    
    Fork --> Branch
    Branch --> Develop
    Develop --> Test
    Test --> Document
    Document --> PR
    
    PR --> TestPass
    TestPass --> CodeReview
    CodeReview --> Integration
    Integration --> Merge
```

**Contribution Workflow**

### Licensing Requirements

All contributions must comply with the Apache License 2.0 terms. The license grants broad permissions for use, modification, and distribution while requiring attribution and license preservation.

Key licensing requirements:
- Retain copyright notices in modified files
- Include license text with distributions
- Document significant changes
- Provide attribution for contributions

*Sources: LICENSE-APACHE.TXT*

## Testing and Validation Procedures

### Pre-submission Testing

Before submitting contributions, ensure all test suites pass:

1. **Basic Emulation Tests**: Validate core emulation functionality across supported architectures
2. **Hook System Tests**: Verify API hook implementations work correctly
3. **Integration Tests**: Confirm compatibility with all supported analysis frameworks
4. **Regression Tests**: Ensure existing functionality remains intact

### Test Environment Setup

Test execution requires specific binary configurations and framework installations. The test binaries are pre-compiled for multiple architectures and include specific test cases for validation.

Error handling during testing should account for framework-specific issues, particularly with r2pipe connectivity problems that may occur due to Radare2 version compatibility.

*Sources: tests/README.md*