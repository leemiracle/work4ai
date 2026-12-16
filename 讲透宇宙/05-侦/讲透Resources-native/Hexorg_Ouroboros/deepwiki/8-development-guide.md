<!-- source: DeepWiki mcp.deepwiki.com · repo Hexorg/Ouroboros · page 8 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/launch.json](.vscode/launch.json)
- [src/test.rs](src/test.rs)

</details>



This document provides comprehensive information for developers working on the Ouroboros decompiler. It covers project structure, development environment setup, debugging configuration, testing infrastructure, and contribution guidelines. 

For information about the runtime architecture and system components, see [Architecture Overview](#3). For details about individual subsystems, see [IR System](#4), [Memory Management System](#5), and [User Interface](#6).

## Development Environment Setup

### Prerequisites

The Ouroboros project is built with Rust and uses the Cargo build system. The following tools are required for development:

- Rust toolchain (latest stable)
- Cargo package manager
- Git version control
- VS Code (recommended) with Rust extensions

### Project Structure

```mermaid
graph TB
    subgraph "Root Directory"
        CARGO["Cargo.toml<br/>Package Configuration"]
        GITIGNORE[".gitignore<br/>VCS Ignore Rules"]
        
        subgraph ".vscode/"
            LAUNCH["launch.json<br/>Debug Configurations"]
        end
        
        subgraph "src/"
            MAIN["main.rs<br/>Application Entry Point"]
            LIB["lib.rs<br/>Library Root"]
            TEST["test.rs<br/>Test Data & Examples"]
            
            subgraph "Core Modules"
                MEMORY["memory.rs<br/>Memory Management"]
                IR["ir/<br/>IR System Modules"]
                UI["ui/<br/>User Interface"]
                APP["app/<br/>Application Logic"]
            end
        end
        
        subgraph "target/"
            DEBUG["debug/<br/>Development Builds"]
            RELEASE["release/<br/>Release Builds"]
        end
    end
    
    CARGO --> DEBUG
    CARGO --> RELEASE
    MAIN --> LIB
    LIB --> MEMORY
    LIB --> IR
    LIB --> UI
    LIB --> APP
    TEST --> MEMORY
    LAUNCH --> DEBUG
```

**Sources:** [.gitignore:1-2](), [.vscode/launch.json:1-45](), [src/test.rs:1-6]()

## Debugging Configuration

The project includes comprehensive VS Code debugging configurations for development workflows. The debug setup supports both executable debugging and unit test debugging.

### Debug Targets

```mermaid
graph LR
    subgraph "VS Code Debug Configurations"
        EXECUTABLE["Debug executable 'bin_ast'<br/>LLDB Debugger"]
        UNITTEST["Debug unit tests in executable 'bin_ast'<br/>LLDB Test Runner"]
    end
    
    subgraph "Cargo Build Process"
        BUILD_BIN["cargo build --bin=bin_ast<br/>Executable Build"]
        BUILD_TEST["cargo test --no-run --bin=bin_ast<br/>Test Build"]
    end
    
    subgraph "Target Filtering"
        FILTER_BIN["name: 'bin_ast'<br/>kind: 'bin'"]
        FILTER_TEST["name: 'bin_ast'<br/>kind: 'bin'"]
    end
    
    EXECUTABLE --> BUILD_BIN
    UNITTEST --> BUILD_TEST
    BUILD_BIN --> FILTER_BIN
    BUILD_TEST --> FILTER_TEST
```

### Debug Configuration Details

The debug configurations use LLDB as the debugging backend and are configured for the `bin_ast` executable target:

| Configuration | Type | Purpose | Cargo Args |
|---------------|------|---------|------------|
| `Debug executable 'bin_ast'` | lldb | Debug main executable | `build --bin=bin_ast --package=bin_ast` |
| `Debug unit tests in executable 'bin_ast'` | lldb | Debug unit tests | `test --no-run --bin=bin_ast --package=bin_ast` |

Both configurations use the workspace root directory as the working directory and support command-line arguments through the `args` array.

**Sources:** [.vscode/launch.json:7-24](), [.vscode/launch.json:25-43]()

## Testing Infrastructure

### Test Data Management

The project maintains a comprehensive test data system centered around the `test` module, which provides standardized binary samples for testing decompilation functionality.

```mermaid
graph TB
    subgraph "Test Data Constants"
        BITNESS["EXAMPLE_CODE_BITNESS: u32<br/>Value: 32"]
        RIP["EXAMPLE_CODE_RIP: u64<br/>Value: 0x4b14b0"]
        CODE["EXAMPLE_CODE: &[u8]<br/>Raw x86 Machine Code"]
    end
    
    subgraph "Test Data Usage"
        LITERAL["LiteralState<br/>Machine Code Storage"]
        DISASM["iced-x86 Disassembler<br/>Instruction Decoding"]
        IR_GEN["IR Generation<br/>lift() Functions"]
        DECOMPILE["Decompilation Pipeline<br/>End-to-End Testing"]
    end
    
    BITNESS --> DISASM
    RIP --> DISASM
    CODE --> LITERAL
    LITERAL --> DISASM
    DISASM --> IR_GEN
    IR_GEN --> DECOMPILE
```

### Test Data Specifications

The `EXAMPLE_CODE` constant contains a 774-byte sequence of x86-32 machine code that serves as the primary test input:

| Constant | Type | Value | Purpose |
|----------|------|-------|---------|
| `EXAMPLE_CODE_BITNESS` | `u32` | `32` | Specifies x86-32 architecture |
| `EXAMPLE_CODE_RIP` | `u64` | `0x4b14b0` | Initial instruction pointer |
| `EXAMPLE_CODE` | `&[u8]` | 774 bytes | Sample machine code for testing |

The test data represents a complete function with complex control flow, including conditional branches, loops, and function calls, making it suitable for testing all aspects of the decompilation pipeline.

**Sources:** [src/test.rs:2-3](), [src/test.rs:4-6]()

## Build System Integration

### Cargo Configuration

The project uses Cargo for dependency management and build orchestration. The build system integrates with multiple external crates for specialized functionality:

```mermaid
graph TB
    subgraph "Build Dependencies"
        CARGO_TOML["Cargo.toml<br/>Package Configuration"]
        
        subgraph "Core Dependencies"
            EGUI["egui<br/>GUI Framework"]
            EFRAME["eframe<br/>Application Framework"]
            ICED_X86["iced-x86<br/>x86 Disassembler"]
            PETGRAPH["petgraph<br/>Graph Data Structures"]
        end
        
        subgraph "Additional Dependencies"
            EGUI_DOCK["egui_dock<br/>Tab Management"]
            EGUI_GRAPHS["egui_graphs<br/>Graph Visualization"]
            EGUI_EXTRAS["egui_extras<br/>Extended Widgets"]
            NODIT["nodit<br/>Interval Trees"]
        end
    end
    
    subgraph "Build Targets"
        BIN_AST["bin_ast<br/>Main Executable"]
        LIB_TARGET["Library Crate<br/>Core Functionality"]
        TEST_TARGET["Test Suite<br/>Unit & Integration Tests"]
    end
    
    CARGO_TOML --> EGUI
    CARGO_TOML --> EFRAME
    CARGO_TOML --> ICED_X86
    CARGO_TOML --> PETGRAPH
    CARGO_TOML --> EGUI_DOCK
    CARGO_TOML --> EGUI_GRAPHS
    CARGO_TOML --> EGUI_EXTRAS
    CARGO_TOML --> NODIT
    
    EGUI --> BIN_AST
    EFRAME --> BIN_AST
    BIN_AST --> LIB_TARGET
    LIB_TARGET --> TEST_TARGET
```

### Build Output Management

The `.gitignore` configuration excludes build artifacts from version control:

- `/target` directory containing all Cargo build outputs
- Debug and release builds
- Intermediate compilation artifacts
- Test executables and dependencies

**Sources:** [.gitignore:1-2]()

## Development Workflow

### Local Development Process

1. **Environment Setup**: Install Rust toolchain and clone the repository
2. **Dependency Resolution**: Run `cargo build` to fetch and compile dependencies
3. **Development**: Use VS Code with the provided debug configurations
4. **Testing**: Execute unit tests using `cargo test` or the debug configuration
5. **Debugging**: Use LLDB integration for step-through debugging

### Code Organization Principles

The codebase follows a modular architecture with clear separation of concerns:

- **Core IR System**: Low-level analysis and representation (`ir/` modules)
- **Memory Management**: Central data repository (`memory.rs`)
- **User Interface**: GUI components and interaction (`ui/` modules)
- **Application Logic**: High-level application coordination (`app/` modules)

### Testing Strategy

Testing focuses on the decompilation pipeline using the provided test data:

1. **Unit Tests**: Individual component functionality
2. **Integration Tests**: End-to-end decompilation workflows  
3. **Debug Testing**: Interactive debugging of complex scenarios
4. **Performance Testing**: Memory usage and processing time validation

**Sources:** [.vscode/launch.json:1-45](), [src/test.rs:1-6]()

## Contributing Guidelines

### Code Standards

- Follow Rust naming conventions and style guidelines
- Use `cargo fmt` for consistent code formatting
- Run `cargo clippy` to identify potential issues
- Ensure all tests pass before submitting changes

### Development Best Practices

- Use the provided test data for consistent testing
- Leverage the VS Code debug configurations for development
- Document complex algorithms and data structures
- Maintain separation between UI and core analysis logic

### Submission Process

1. Create feature branches for new development
2. Use the debug configurations to validate functionality
3. Run the complete test suite to ensure compatibility
4. Submit pull requests with clear descriptions of changes

**Sources:** [.vscode/launch.json:1-45](), [.gitignore:1-2](), [src/test.rs:1-6]()

---

