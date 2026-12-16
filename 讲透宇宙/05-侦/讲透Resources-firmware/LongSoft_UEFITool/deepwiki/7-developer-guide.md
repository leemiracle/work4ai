<!-- source: DeepWiki mcp.deepwiki.com · repo LongSoft/UEFITool · page 7 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [UEFITool/uefitool.cpp](UEFITool/uefitool.cpp)
- [common/ffsparser.cpp](common/ffsparser.cpp)
- [common/ffsparser.h](common/ffsparser.h)
- [common/generated/ami_nvar.cpp](common/generated/ami_nvar.cpp)
- [common/generated/ami_nvar.h](common/generated/ami_nvar.h)
- [common/ksy/ami_nvar.ksy](common/ksy/ami_nvar.ksy)
- [common/nvramparser.h](common/nvramparser.h)
- [kaitai_regenerate.sh](kaitai_regenerate.sh)

</details>



This guide provides resources for developers who want to extend or modify UEFITool. It covers the architecture, components, and best practices for development within the UEFITool codebase. For general usage information of UEFITool, see [Overview](#1). For detailed architecture information, see [Architecture](#2).

## Development Environment Setup

### Prerequisites

To develop UEFITool, you need:

- C++ compiler with C++11 support
- Qt framework (5.6+ or 6+) for the GUI application
- CMake 3.22+ or Meson for the build system
- zlib and lzma libraries for compression support
- Kaitai Struct for parser generation (when modifying binary format parsers)

### Building from Source

UEFITool can be built using either CMake or Meson:

**Using CMake:**
```bash
git clone https://github.com/LongSoft/UEFITool.git
cd UEFITool
mkdir build && cd build
cmake ..
cmake --build .
```

**Using Meson:**
```bash
git clone https://github.com/LongSoft/UEFITool.git
cd UEFITool
mkdir build-meson
meson ./build-meson
ninja -C build-meson
```

Sources: [.github/workflows/main.yml:12-272](), [CMakeLists.txt:1-8]()

## Core Architecture and Components

UEFITool follows a modular architecture with a clear separation between the parsing engine, data model, and user interface components.

### Component Architecture

```mermaid
classDiagram
    class TreeModel {
        -items
        +addItem()
        +parent()
        +type()
        +subtype()
        +info()
        +hasEmptyHeader()
        +hasEmptyBody()
        +findByBase()
    }

    class FfsParser {
        -TreeModel* model
        -FitParser* fitParser
        -NvramParser* nvramParser
        -MeParser* meParser
        -std::vector messagesVector
        +parse(UByteArray)
        +getMessages()
        +performFirstPass()
        +performSecondPass()
        +parseRawArea()
    }

    class NvramParser {
        -TreeModel* model
        -FfsParser* ffsParser
        -std::vector messagesVector
        +parseNvramVolumeBody()
        +parseNvarStore()
    }

    class MeParser {
        -TreeModel* model
        -FfsParser* ffsParser
        +parseMeRegionBody()
    }

    class FitParser {
        -TreeModel* model
        -FfsParser* ffsParser
        +getFitTable()
        +getSecurityInfo()
    }

    class UEFITool {
        -TreeModel* model
        -FfsParser* ffsParser
        -FfsFinder* ffsFinder
        -UEFIExtract* uefiFinder
        +openImageFile()
        +search()
        +hexView()
        +extract()
    }

    FfsParser --> TreeModel : populates
    FfsParser --> NvramParser : creates/uses
    FfsParser --> MeParser : creates/uses
    FfsParser --> FitParser : creates/uses
    UEFITool --> TreeModel : displays
    UEFITool --> FfsParser : uses for parsing
    NvramParser --> TreeModel : populates
    MeParser --> TreeModel : populates
    FitParser --> TreeModel : populates
```

Sources: [common/ffsparser.h:13-206](), [common/ffsparser.cpp:13-93](), [UEFITool/uefitool.cpp:13-146]()

### Data Flow Process

The data flow in UEFITool follows a consistent pattern regardless of whether the GUI or command-line tools are used:

```mermaid
flowchart TD
    subgraph "Input"
        FirmwareImage["Firmware Image File"]
    end

    subgraph "Parsing Process"
        FfsParser["FfsParser::parse()"]
        FirstPass["performFirstPass()"]
        SecondPass["performSecondPass()"]
        ParseRaw["parseRawArea()"]
        SpecializedParsers["Specialized Parsers<br>(NVRAM, ME, FIT)"]
    end

    subgraph "Data Model"
        TreeModel["TreeModel (hierarchical representation)"]
    end

    subgraph "User Interfaces"
        GUI["UEFITool GUI (tree view)"]
        CLITools["UEFIExtract/UEFIFind"]
    end

    FirmwareImage --> FfsParser
    FfsParser --> FirstPass
    FirstPass --> |"if VTF found"| SecondPass
    FirstPass --> |"raw area detection"| ParseRaw
    ParseRaw --> |"specialized content"| SpecializedParsers
    FirstPass --> TreeModel
    SecondPass --> TreeModel
    ParseRaw --> TreeModel
    SpecializedParsers --> TreeModel
    TreeModel --> GUI
    TreeModel --> CLITools
```

Sources: [common/ffsparser.cpp:80-108]()

## Extending UEFITool

### Adding New Parsers

UEFITool's architecture makes it relatively straightforward to add support for new firmware formats or components:

```mermaid
flowchart TD
    subgraph "Parser Development Process"
        CreateClass["1. Create New Parser Class"]
        DefineInterface["2. Define Parser Interface"]
        ImplementParsing["3. Implement Parsing Logic"]
        IntegrateWithFfs["4. Integrate with FfsParser"]
        UpdateUI["5. Update UI Components (if needed)"]
        TestParser["6. Test with Sample Firmware"]
    end

    CreateClass --> DefineInterface
    DefineInterface --> ImplementParsing
    ImplementParsing --> IntegrateWithFfs
    IntegrateWithFfs --> UpdateUI
    UpdateUI --> TestParser
    TestParser --> |"Issues found"| ImplementParsing
```

The typical process for adding a new parser:

1. **Create a parser class** following patterns in existing parsers (see `NvramParser`, `MeParser`, or `FitParser`)
2. **Define the parser interface** with methods like `parseXYZ()` and proper message handling
3. **Implement the parsing logic** to extract structured data from binary blobs
4. **Integrate with FfsParser** by adding instance creation and method calls
5. **Update UI components** if your parser exposes new types of data that should be displayed
6. **Test thoroughly** with various firmware samples

Sources: [common/nvramparser.h:15-69](), [common/ffsparser.cpp:43-55]()

### Using Kaitai Struct for Binary Format Parsing

UEFITool uses Kaitai Struct for some of its binary format parsing. To add or modify a Kaitai-based parser:

```mermaid
flowchart TD
    subgraph "Kaitai Parser Workflow"
        CreateKSY["1. Create/Edit .ksy Definition File"]
        RunGenerator["2. Run kaitai_regenerate.sh"]
        ModifyGenerated["3. Modify Generated Code (if needed)"]
        IntegrateParser["4. Integrate Parser with Existing Code"]
        TestParser["5. Test with Sample Firmware"]
    end

    CreateKSY --> RunGenerator
    RunGenerator --> ModifyGenerated
    ModifyGenerated --> IntegrateParser
    IntegrateParser --> TestParser
    TestParser --> |"Issues found"| CreateKSY
```

The steps for working with Kaitai Struct:

1. Create or edit a `.ksy` definition file in `common/ksy/`
2. Generate C++ code using `./kaitai_regenerate.sh`
3. Make any necessary modifications to the generated code
4. Integrate the parser with the existing codebase
5. Test thoroughly with sample firmware

Sources: [kaitai_regenerate.sh:1-67](), [common/ksy/ami_nvar.ksy:1-163](), [common/generated/ami_nvar.h:1-396](), [common/generated/ami_nvar.cpp:1-383]()

## Cross-Platform Development

UEFITool is designed to work across multiple platforms. When contributing, consider these cross-platform guidelines:

### Platform Support Matrix

| Platform | Architecture | Qt Version | Build System | CI/CD Support |
|----------|--------------|------------|--------------|---------------|
| Windows  | x86 (32-bit) | Qt 5.6.3 (static) | CMake/MSVC | Yes |
| Windows  | x64 (64-bit) | Qt 6.5.0 (static) | CMake/MSVC | Yes |
| macOS    | Universal (x86_64/ARM64) | Qt 6.5.0 (static) | CMake | Yes |
| Linux    | x64 | Qt 6.x (shared) | CMake/Meson | Yes |
| FreeBSD  | x64 | Qt 6.x (shared) | CMake | Yes |

Sources: [.github/workflows/main.yml:12-272]()

### Platform-Specific Considerations

1. **Windows Considerations**
   - Be aware of path length limitations (MAX_PATH = 260 bytes)
   - Use Qt's file dialog for file operations to handle path conventions
   - Test both 32-bit and 64-bit builds

2. **macOS Considerations**
   - Support both Intel and Apple Silicon through universal binaries
   - Follow Apple's UI guidelines when making GUI changes
   - Handle case-sensitive and case-insensitive filesystems

3. **Linux/FreeBSD Considerations**
   - Assume case-sensitive filesystems
   - Use Qt's platform-independent facilities for file operations
   - Test with both shared and static Qt builds

4. **UI Adaptations**
   - Handle both light and dark themes (see `updateUiForNewColorScheme()` in `uefitool.cpp`)
   - Use Qt's style hints to detect system appearance
   - Scale UI elements appropriately for different screen densities

Sources: [UEFITool/uefitool.cpp:174-212]()

## Best Practices for UEFITool Development

### Code Structure

- Keep platform-specific code isolated and clearly marked with `#ifdef` guards
- Follow existing code style and naming conventions
- Use message vectors for error reporting rather than direct output
- Maintain separation between parsing logic and UI code

### Debug and Troubleshooting

- Use the built-in message system for reporting issues within parsers:
  ```cpp
  msg(usprintf("%s: descriptive error message", __FUNCTION__), index);
  ```
- Check return status values (USTATUS) throughout the parsing chain
- Use Qt debugging facilities for UI issues
- When submitting pull requests, include test firmware images when possible (if they contain no proprietary code)

### Continuous Integration

UEFITool uses GitHub Actions for CI/CD. When making changes:

1. Ensure your changes build on all supported platforms
2. Consider adding tests for new functionality
3. Check that existing functionality isn't affected

## Conclusion

This guide provides an overview of UEFITool's development architecture and guidelines. The modular design allows for relatively straightforward extension of functionality through new parsers or enhanced UI features.

For specific implementation details, refer to the existing parser implementations like `FfsParser`, `NvramParser`, or the various specialized parsers in the codebase. These provide practical examples of how to integrate new parsing capabilities into the UEFITool framework.

---

