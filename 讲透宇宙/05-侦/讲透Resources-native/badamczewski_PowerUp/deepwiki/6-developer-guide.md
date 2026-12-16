<!-- source: DeepWiki mcp.deepwiki.com · repo badamczewski/PowerUp · page 6 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/PowerUp.Tests/PowerUp.Tests.csproj](src/PowerUp.Tests/PowerUp.Tests.csproj)
- [src/PowerUp.Tests/appsettings_tests.json](src/PowerUp.Tests/appsettings_tests.json)

</details>



This guide provides comprehensive information for developers who want to use or contribute to PowerUp. It covers building and running the project, adding new features, and testing procedures. For specific details about using PowerUp's features, see [Overview](#1) and [Architecture](#2).

## Development Environment Setup

Before you can build and work with PowerUp, you need to set up your development environment.

### Prerequisites

- .NET 6.0 SDK or later
- Visual Studio 2019/2022 or Visual Studio Code
- Language-specific toolchains for supported languages:
  - C# and F#: Included with the .NET SDK
  - Go: Go compiler (1.16 or later recommended)
  - Rust: Rust compiler (cargo and rustc)
  - C++: Clang compiler

### Configuration

PowerUp requires proper configuration of compiler paths. Create or modify the `appsettings.json` file with paths to language compilers on your system.

```json
{
  "DotNetCoreDirPathNet6": "C:\\Program Files\\dotnet\\shared\\Microsoft.NETCore.App\\6.*\\",
  "DotNetCoreDirPathDefault": "C:\\Program Files\\dotnet\\shared\\Microsoft.NETCore.App\\6.*\\",
  "FSharpCompilerPath": "C:\\Program Files\\dotnet\\sdk\\6.*\\FSharp\\fsc.dll",
  "GOCompilerPath": "D:\\Go\\bin",
  "RustCompilerPath": "C:\\Users\\username\\.cargo\\bin"
}
```

Sources: [src/PowerUp.Tests/appsettings_tests.json:1-16]()

## Building and Running

PowerUp can be built using standard .NET build tools. The solution consists of multiple projects that work together to provide the full functionality.

### Project Structure

The main components of PowerUp are:

```mermaid
graph TD
    subgraph "PowerUp Solution"
        Core["PowerUp.Core"]
        Watcher["PowerUp.Watcher"]
        Tests["PowerUp.Tests"]
    end
    
    Core --> Watcher
    Watcher --> CLI["Command Line Interface"]
    Tests --> Core
    Tests --> Watcher
```

### Building the Solution

To build the solution:

1. Clone the repository
2. Navigate to the repository root
3. Run the following command:

```
dotnet build
```

### Running PowerUp

After building, you can run PowerUp.Watcher to start monitoring and processing source files:

```
dotnet run --project src/PowerUp.Watcher/PowerUp.Watcher.csproj -- [commands]
```

Or using the compiled executable:

```
PowerUp.Watcher.exe [commands]
```

Example command:

```
PowerUp.Watcher.exe -cs D:\path\to\source.cs D:\path\to\output.asm D:\path\to\output.il
```

Sources: [README.md:20-32]()

## System Architecture for Developers

Understanding PowerUp's architecture is essential for developers looking to extend or modify the system.

### Command Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant Program as "Program.Main"
    participant Parser as "ConsoleParser"
    participant Watcher as "Language-Specific Watcher"
    participant Compiler as "Compiler"
    participant Decompiler as "Decompiler"
    
    User->>Program: Execute with arguments
    Program->>Parser: Parse arguments
    Parser->>Watcher: Create and configure watcher
    Watcher->>Watcher: Initialize file watching
    loop File Watch Loop
        Watcher->>Watcher: Detect file changes
        Watcher->>Compiler: Compile source
        Compiler-->>Watcher: Return compilation result
        Watcher->>Decompiler: Decompile compiled output
        Decompiler-->>Watcher: Return decompiled assembly
        Watcher->>User: Write output files
    end
```

### Core Components Structure

```mermaid
classDiagram
    class Program {
        +Main(string[] args)
    }
    
    class ConsoleParser {
        +RegisterCommand()
        +Evaluate(string[] args)
    }
    
    class ILanguageWatcher {
        <<interface>>
        +WatchFile(string, string, string)
    }
    
    class CSharpWatcher {
        +WatchFile(string, string, string)
        +DecompileToASM(string)
    }
    
    class FSharpWatcher {
        +WatchFile(string, string, string)
    }
    
    class GoWatcher {
        +WatchFile(string, string, string)
    }
    
    class RustWatcher {
        +WatchFile(string, string, string)
    }
    
    class CppWatcher {
        +WatchFile(string, string, string)
    }
    
    class JitCodeDecompiler {
        +DecompileMethod(MethodInfo)
    }
    
    class ILDecompiler {
        +Decompile(Assembly)
    }
    
    Program --> ConsoleParser
    ConsoleParser --> ILanguageWatcher
    ILanguageWatcher <|-- CSharpWatcher
    ILanguageWatcher <|-- FSharpWatcher
    ILanguageWatcher <|-- GoWatcher
    ILanguageWatcher <|-- RustWatcher
    ILanguageWatcher <|-- CppWatcher
    CSharpWatcher --> JitCodeDecompiler
    CSharpWatcher --> ILDecompiler
```

Sources: [README.md:6-14]()

## Adding New Features

PowerUp is designed to be extensible. Here are guidelines for adding new features to various parts of the system.

### Adding Support for a New Language

To add support for a new programming language:

1. Create a new watcher class that implements the language-specific logic
2. Register the watcher with the command parser
3. Implement the compilation and decompilation pipelines

```mermaid
flowchart TD
    subgraph "Adding New Language Support"
        A["Create New Language Watcher Class"]
        B["Implement WatchFile Method"]
        C["Add Compilation Logic"]
        D["Add Decompilation Logic"]
        E["Register Command in ConsoleParser"]
        F["Update Configuration Handler"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
    end
```

### Language Watcher Template

When implementing a new language watcher, follow this general structure:

1. Create a class derived from a common base or implementing the watcher interface
2. Implement methods to handle file watching, compilation, and output generation
3. Add support for comment directives and other customization options

Example implementation pattern:

```
public class NewLanguageWatcher
{
    public void WatchFile(string inputFile, string outputAsmFile, string? outputILFile = null)
    {
        // 1. Set up file watcher
        // 2. Implement compilation logic specific to the language
        // 3. Process compilation output and generate assembly output
        // 4. Write formatted output to the specified files
    }
    
    private string CompileSource(string sourceCode)
    {
        // Implement language-specific compilation
    }
    
    private string FormatAssemblyOutput(string rawAssembly)
    {
        // Apply formatting, documentation, guides, etc.
    }
}
```

### Extending the Decompilation System

To add new decompilation features:

1. Identify the appropriate decompiler component to modify
2. Implement the new analysis or visualization feature
3. Update the relevant output formatters
4. Add support for controlling the feature via attributes or comment directives

Sources: [README.md:38-66]()

## Testing PowerUp

PowerUp uses NUnit for testing. When adding new features, you should also add appropriate tests.

### Test Project Structure

The test project is organized to cover various aspects of PowerUp's functionality:

```mermaid
graph TD
    subgraph "Test Categories"
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        LanguageTests["Language-Specific Tests"]
    end
    
    subgraph "Test Components"
        CompilerTests["Compiler Tests"]
        ParserTests["Command Parser Tests"]
        WatcherTests["Watcher Tests"]
        FormatterTests["Output Formatter Tests"]
    end
    
    UnitTests --> CompilerTests
    UnitTests --> ParserTests
    IntegrationTests --> WatcherTests
    LanguageTests --> FormatterTests
```

### Running Tests

To run tests:

```
dotnet test src/PowerUp.Tests/PowerUp.Tests.csproj
```

### Adding New Tests

When adding tests for new features:

1. Create test classes in the appropriate test category
2. Use NUnit attributes (`[Test]`, `[TestCase]`, etc.) to define test methods
3. For language features, create tests that exercise the specific language watcher
4. Include tests for edge cases and error handling

### Testing Configuration

The testing project uses a separate configuration file (`appsettings_tests.json`) to avoid impacting your development setup.

Sources: [src/PowerUp.Tests/PowerUp.Tests.csproj:1-28](), [src/PowerUp.Tests/appsettings_tests.json:1-16]()

## Contributing Guidelines

PowerUp is open-source software licensed under the GNU Affero General Public License v3.0.

### Contribution Workflow

1. Fork the repository
2. Create a feature branch
3. Implement your changes with appropriate tests
4. Ensure all tests pass
5. Submit a pull request

### Code Style Guidelines

- Follow existing code style and formatting
- Use meaningful names for classes, methods, and variables
- Comment your code, especially complex logic
- Add appropriate documentation for public APIs

### Documentation

When adding new features:

1. Update the README.md if the feature is user-facing
2. Add inline documentation for APIs
3. Consider updating the wiki for significant features

Sources: [LICENSE:1-662]()

## Troubleshooting Development Issues

### Common Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Compiler not found | Incorrect path in appsettings.json | Update the compiler path to match your system |
| Decompilation errors | Unsupported language features | Check if the feature is supported or needs implementation |
| File watching not working | File permissions or path issues | Ensure paths are valid and the application has appropriate permissions |
| Output formatting issues | Missing syntax highlighter | Install the recommended x86 assembly syntax highlighter |

### Development Tools

For the best development experience:

1. Install the recommended x86 assembly syntax highlighter for your editor
2. Use a monospace font that supports the special characters used in assembly output (Cascadia Mono recommended)
3. Configure your editor to work with the output formats generated by PowerUp

Sources: [README.md:134-144]()

---

