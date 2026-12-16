<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/packetry · page 7 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [src/cli.rs](src/cli.rs)
- [src/main.rs](src/main.rs)
- [tests/hackrf-connect/capture.pcap](tests/hackrf-connect/capture.pcap)
- [vcpkg.json](vcpkg.json)
- [wix/main.wxs](wix/main.wxs)

</details>



This guide provides essential information for developers contributing to Packetry, covering development environment setup, build processes, testing frameworks, and deployment workflows. It focuses on the practical aspects of working with the codebase rather than end-user functionality.

For information about building and testing specifics, see [Building and Testing](#7.1). For details about the automated UI testing system, see [UI Testing Framework](#7.2). For continuous integration and deployment processes, see [CI/CD and Deployment](#7.3).

## Development Environment Overview

Packetry is built using Rust with a GTK4 frontend and requires specific system dependencies for development. The project supports cross-platform development on Linux, macOS, and Windows with different dependency management approaches for each platform.

### Development Pipeline

```mermaid
graph TB
    subgraph "Development Environment"
        Dev["Developer Workstation"]
        Rust["Rust Toolchain<br/>stable + 1.83"]
        GTK["GTK4 Dependencies"]
        Tools["Additional Tools<br/>cargo-all-features<br/>cargo-wix<br/>cargo-license"]
    end
    
    subgraph "Source Code"
        Main["src/main.rs<br/>Application Entry"]
        CLI["src/cli.rs<br/>CLI Wrapper"]
        Backend["src/backend/<br/>Hardware Abstraction"]
        UI["src/ui/<br/>GTK4 Interface"]
        Core["src/capture.rs<br/>src/decoder.rs<br/>Core Logic"]
    end
    
    subgraph "Build System"
        Cargo["Cargo.toml<br/>Package Definition"]
        Build["Built.rs<br/>Build Script"]
        Features["Feature Flags<br/>step-decoder<br/>record-ui-test<br/>fuzzer"]
        VCPKG["vcpkg.json<br/>Windows Dependencies"]
    end
    
    subgraph "Testing"
        UnitTests["Unit Tests<br/>cargo test"]
        UITests["UI Tests<br/>tests/ui/"]
        Fuzzing["Fuzzing<br/>src/fuzzer.rs"]
        HITL["Hardware Tests<br/>src/testing.rs"]
    end
    
    subgraph "CI/CD"
        GHA[".github/workflows/rust.yml<br/>GitHub Actions"]
        CrossPlatform["Linux/macOS/Windows<br/>Multiple Rust Versions"]
        Artifacts["Binary Artifacts<br/>Windows Installer"]
    end
    
    Dev --> Rust
    Dev --> GTK
    Dev --> Tools
    
    Rust --> Main
    Main --> CLI
    Main --> Backend
    Main --> UI
    Main --> Core
    
    Cargo --> Build
    Cargo --> Features
    VCPKG --> Build
    
    Core --> UnitTests
    UI --> UITests
    Core --> Fuzzing
    Backend --> HITL
    
    Build --> GHA
    GHA --> CrossPlatform
    CrossPlatform --> Artifacts
```

**Sources:** [Cargo.toml:1-160](), [src/main.rs:1-147](), [.github/workflows/rust.yml:1-217](), [vcpkg.json:1-4]()

### Core Module Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        main_rs["main.rs<br/>GTK Application Setup"]
        cli_rs["cli.rs<br/>Console Wrapper"]
        version_rs["version.rs<br/>Build Information"]
    end
    
    subgraph "User Interface"
        ui_mod["ui/mod.rs<br/>UI Controller"]
        ui_window["ui/window.rs<br/>Main Window"]
        ui_model["ui/model.rs<br/>Data Models"]
        ui_widget["ui/item_widget.rs<br/>Custom Widgets"]
    end
    
    subgraph "Core Engine"
        capture_rs["capture.rs<br/>CaptureWriter/Reader"]
        decoder_rs["decoder.rs<br/>USB Protocol Decoder"]
        item_rs["item.rs<br/>Data Item Types"]
        usb_rs["usb.rs<br/>USB Definitions"]
    end
    
    subgraph "Hardware Backends"
        backend_mod["backend/mod.rs<br/>Backend Trait"]
        cynthion_rs["backend/cynthion.rs<br/>Cynthion Implementation"]
        ice40_rs["backend/ice40usbtrace.rs<br/>iCE40 Implementation"]
    end
    
    subgraph "Storage Layer"
        database_mod["database/mod.rs<br/>Storage Primitives"]
        compact_index["database/compact_index.rs<br/>Compressed Indexes"]
        data_stream["database/data_stream.rs<br/>Typed Streams"]
        file_rs["file.rs<br/>PCAP I/O"]
    end
    
    subgraph "Testing Infrastructure"
        testing_rs["testing.rs<br/>Hardware Testing"]
        fuzzer_rs["fuzzer.rs<br/>Decoder Fuzzing"]
        ui_tests["tests/ui/<br/>UI Test Cases"]
    end
    
    main_rs --> ui_mod
    main_rs --> testing_rs
    cli_rs --> main_rs
    
    ui_mod --> ui_window
    ui_mod --> ui_model
    ui_window --> ui_widget
    ui_model --> capture_rs
    
    capture_rs --> decoder_rs
    capture_rs --> database_mod
    decoder_rs --> usb_rs
    decoder_rs --> item_rs
    
    capture_rs --> backend_mod
    backend_mod --> cynthion_rs
    backend_mod --> ice40_rs
    
    database_mod --> compact_index
    database_mod --> data_stream
    ui_mod --> file_rs
    file_rs --> database_mod
    
    decoder_rs --> fuzzer_rs
    ui_mod --> ui_tests
    backend_mod --> testing_rs
```

**Sources:** [src/main.rs:22-33](), [Cargo.toml:145-156]()

## Build System Configuration

The build system uses Cargo with platform-specific dependency management and multiple feature flags for different development and testing scenarios.

### Package Configuration

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| Main Package | Core application definition | [Cargo.toml:1-25]() |
| Build Dependencies | Build-time tools and info | [Cargo.toml:26-27]() |
| Runtime Dependencies | Core application dependencies | [Cargo.toml:29-61]() |
| Dev Dependencies | Testing and development tools | [Cargo.toml:62-72]() |
| Platform Dependencies | OS-specific requirements | [Cargo.toml:73-74]() |

### Feature Flags for Development

The project includes several feature flags specifically for development and debugging:

| Feature | Purpose | Usage |
|---------|---------|-------|
| `step-decoder` | Single-step packet debugging | TCP port 46563 for manual stepping |
| `record-ui-test` | UI test case recording | Generates `actions.json` and `output.txt` |
| `debug-region-map` | TreeListModel debugging | Prints region map changes to stdout |
| `fuzzer` | Decoder fuzzing target | Enables fuzzer example binary |

**Sources:** [Cargo.toml:80-143]()

## Development Workflow

### Local Development Setup

1. **Install Rust toolchain**: Supports stable and minimum version 1.83
2. **Install system dependencies**: GTK4 development libraries
3. **Platform-specific setup**:
   - Linux: `libgtk-4-dev build-essential`
   - macOS: `brew install gtk4`
   - Windows: vcpkg for GTK4 and dependencies

### Testing Strategy

```mermaid
graph LR
    subgraph "Test Types"
        Unit["Unit Tests<br/>cargo test"]
        UI["UI Tests<br/>Replay Framework"]
        Fuzz["Fuzzing<br/>Decoder Robustness"]
        HITL["Hardware Tests<br/>--test-cynthion"]
    end
    
    subgraph "Test Execution"
        Local["Local Development<br/>cargo test"]
        CI["CI Environment<br/>xvfb-run on Linux"]
        Manual["Manual Testing<br/>Hardware Required"]
    end
    
    subgraph "Test Data"
        Captures["Test Captures<br/>tests/*/capture.pcap"]
        Actions["UI Actions<br/>tests/ui/*/actions.json"]
        Reference["Expected Output<br/>tests/ui/*/reference.txt"]
    end
    
    Unit --> Local
    Unit --> CI
    
    UI --> Local
    UI --> CI
    UI --> Actions
    UI --> Reference
    
    Fuzz --> Local
    Fuzz --> CI
    
    HITL --> Manual
    HITL --> Captures
```

**Sources:** [.github/workflows/rust.yml:155-172](), [src/main.rs:67-69](), [tests/hackrf-connect/capture.pcap:1-6]()

### Continuous Integration Pipeline

The CI system builds and tests across multiple platforms and Rust versions:

| Stage | Linux | macOS | Windows |
|-------|-------|-------|---------|
| Build | ✓ | ✓ | ✓ |
| Test | xvfb-run | native | native |
| Fuzzing | ✓ | ✓ | ✗ |
| Installer | ✗ | ✗ | WiX MSI |

The Windows build includes additional steps for license gathering and installer generation using the WiX toolset.

**Sources:** [.github/workflows/rust.yml:53-217](), [wix/main.wxs:1-233]()

## Development Tools and Utilities

### CLI Wrapper Architecture

The project includes a CLI wrapper binary to handle console output on Windows, where GUI applications cannot normally write to the console.

```mermaid
graph LR
    subgraph "Binary Structure"
        CLI["packetry-cli<br/>Console Wrapper"]
        Main["packetry<br/>Main Application"]
    end
    
    subgraph "Windows Behavior"
        Console["Console Mode<br/>PACKETRY_ATTACH_CONSOLE"]
        GUI["GUI Mode<br/>Normal Launch"]
    end
    
    subgraph "Unix Behavior"
        Direct["Direct Execution<br/>Single Binary"]
    end
    
    CLI --> Main
    CLI --> Console
    Main --> GUI
    Direct --> Main
```

**Sources:** [src/cli.rs:1-48](), [src/main.rs:56-61]()

### Fuzzing Infrastructure

The project includes a dedicated fuzzing target for testing decoder robustness:

- **Fuzzer Binary**: Built with `cargo +nightly rustc --features fuzzer --example fuzzer`
- **Coverage**: Uses LLVM sanitizer coverage for guided fuzzing
- **Target**: Focuses on USB packet decoder logic in [src/decoder.rs]()

**Sources:** [Cargo.toml:125-143](), [.github/workflows/rust.yml:166-172]()

This development guide provides the foundation for contributing to Packetry. For detailed build instructions, testing procedures, and deployment processes, refer to the dedicated subpages linked above.

---

