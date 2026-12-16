<!-- source: DeepWiki mcp.deepwiki.com · repo WINSDK/bite · page 5 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [assets/split_source.png](assets/split_source.png)

</details>



This guide provides information for developers who want to contribute to the BiTE binary analysis tool. It covers setup, building, testing, and development best practices. For specific module details, please refer to other sections of the documentation like [Binary Analysis Core](#2) or [GUI System](#4).

## Setting Up the Development Environment

Before contributing to BiTE, you'll need to set up your development environment.

### Prerequisites

- Rust toolchain (stable version)
- Git
- Platform-specific dependencies:
  - Ubuntu/Debian: `libgtk-3-dev`
  - macOS: No additional dependencies
  - Windows: No additional dependencies

### Clone and Initial Setup

```
git clone https://github.com/WINSDK/bite.git
cd bite
```

## Building and Testing

BiTE uses Cargo, Rust's package manager and build system, for building and testing.

### Building

To build the project:

```
cargo build
```

For release builds:

```
cargo install --path .
```

### Testing

To run the test suite:

```
cargo test --workspace --lib
```

```mermaid
flowchart TD
    A["Development Workflow"]
    A --> B["Clone Repository"]
    B --> C["Install Dependencies"]
    C --> D["Build with Cargo"]
    D --> E["Run Tests"]
    E --> F["Make Changes"]
    F --> G["Run Tests Again"]
    G --> H["Submit PR"]
```

Sources: [README.md:33-36](), [.github/workflows/ci.yml:22-23](), [.github/workflows/ci.yml:82]()

### Platform-Specific Considerations

BiTE is designed to be cross-platform and can be developed on Linux, macOS, and Windows.

```mermaid
flowchart LR
    A["Platform Requirements"]
    A --> B["Linux/Ubuntu"]
    A --> C["macOS"]
    A --> D["Windows"]
    
    B --> B1["libgtk-3-dev required"]
    B --> B2["cargo build --release"]
    B --> B3["cargo test --workspace --lib"]
    
    C --> C1["No special dependencies"]
    C --> C2["cargo build --release"]
    C --> C3["cargo test --workspace --lib"]
    
    D --> D1["No special dependencies"]
    D --> D2["cargo build --release"]
    D --> D3["cargo test --workspace --lib"]
```

Sources: [.github/workflows/ci.yml:21](), [.github/workflows/ci.yml:61](), [.github/workflows/ci.yml:82](), [.github/workflows/ci.yml:96](), [.github/workflows/ci.yml:110]()

## Project Structure

BiTE is organized into a workspace with multiple crates, each responsible for different aspects of the system.

```mermaid
classDiagram
    class bite {
        Main entry point
        UI initialization
    }
    
    class binary_formats {
        ELF parser
        PE parser
        Mach-O parser
    }
    
    class debuginfo {
        DWARF parser
        PDB parser
        Symbol extraction
    }
    
    class decoders {
        x86_64 decoder
        ARM decoder
        RISC-V decoder
        MIPS decoder
    }
    
    class processor {
        Binary analysis
        Block generation
    }
    
    class ui {
        GUI components
        Panels management
        Terminal
    }
    
    bite --> binary_formats
    bite --> debuginfo
    bite --> decoders
    bite --> processor
    bite --> ui
    processor --> binary_formats
    processor --> debuginfo
    processor --> decoders
```

Sources: [README.md:17-19]()

## Building Components

The following diagram shows the main components that need to be built and their dependencies:

```mermaid
graph TD
    subgraph "Core Components"
        A["binary_formats"]
        B["debuginfo"]
        C["decoders"]
        D["processor"]
    end
    
    subgraph "UI Components"
        E["ui"]
        F["terminal"]
        G["panels"]
    end
    
    subgraph "Main Application"
        H["bite"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> H
    E --> H
    F --> E
    G --> E
```

Sources: [README.md:33-36]()

## Configuration System

BiTE allows customization of various aspects of the application through a configuration system.

### Configuration File

The configuration file controls the application's appearance and behavior, including:

- UI themes and colors
- Default panel layouts
- Architecture-specific settings
- Tokenization preferences

### Runtime Configuration

Configuration can be modified at runtime through:

1. Command line arguments
2. Terminal commands within the application
3. UI settings panels

## Logging and Progress Reporting

BiTE includes a comprehensive logging and progress reporting system to aid in development and debugging.

### Logging Levels

BiTE uses standard logging levels:

| Level | Purpose |
|-------|---------|
| ERROR | Critical issues that prevent operation |
| WARN  | Issues that don't stop operation but need attention |
| INFO  | General information about operation |
| DEBUG | Detailed information for debugging |
| TRACE | Very detailed tracing information |

### Progress Reporting

For long-running operations like large binary analysis, BiTE implements a progress reporting system:

```mermaid
sequenceDiagram
    participant OP as "Operation"
    participant PR as "ProgressReporter"
    participant UI as "UI System"
    
    OP->>PR: start(total_steps)
    PR->>UI: update_progress(0, total)
    loop For each step
        OP->>PR: step()
        PR->>UI: update_progress(current, total)
    end
    OP->>PR: complete()
    PR->>UI: update_progress(total, total)
```

## Continuous Integration

BiTE uses GitHub Actions for continuous integration to ensure code quality across multiple platforms.

```mermaid
flowchart TD
    A["GitHub Actions CI"]
    A --> B["Ubuntu Workflow"]
    A --> C["macOS Workflow"]
    A --> D["Windows Workflow"]
    
    B --> B1["Setup Rust"]
    B1 --> B2["Install Dependencies"]
    B2 --> B3["Build"]
    B3 --> B4["Test"]
    
    C --> C1["Setup Rust"]
    C1 --> C2["Build"]
    C2 --> C3["Test"]
    
    D --> D1["Setup Rust"]
    D1 --> D2["Build"]
    D2 --> D3["Test"]
```

Sources: [.github/workflows/ci.yml:1-111]()

## Contributing Guidelines

### Code Style

BiTE follows Rust's standard code style enforced by `rustfmt`. Before submitting a pull request, ensure your code is formatted:

```
cargo fmt
```

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests to ensure everything works
5. Submit a pull request

### Adding Support for New Architectures

When adding support for a new architecture:

1. Implement the `Decodable` trait for the architecture
2. Create instruction decoders and implement the `Decoded` trait
3. Add format-specific parsing if needed
4. Update the processor to detect and handle the new architecture
5. Add tests with binary samples for the architecture

```mermaid
flowchart LR
    A["New Architecture Support"]
    A --> B["Implement Decodable trait"]
    A --> C["Create instruction decoders"]
    A --> D["Implement Decoded trait"]
    A --> E["Add binary format parsing"]
    A --> F["Update processor"]
    A --> G["Add tests"]
```

Sources: [README.md:53-57]()

## Feature Development Roadmap

The project has several features planned for future implementation:

| Feature | Status | Description |
|---------|--------|-------------|
| Assembly byte patching | Planned | Edit binary instructions directly |
| Debugging frontends | Planned | Integrate with GDB, LLDB, WinDbg |
| Assembly listing lifting | In Progress | Creating labels for relative jumps |

Sources: [README.md:38-65]()

This development guide provides the foundation for contributing to BiTE. For more specific information about individual subsystems, refer to the relevant documentation sections like [Building and Testing](#5.1), [Configuration System](#5.2), or [Logging and Progress Reporting](#5.3).

---

