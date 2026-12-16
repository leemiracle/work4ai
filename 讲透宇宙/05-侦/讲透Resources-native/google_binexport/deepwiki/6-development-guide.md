<!-- source: DeepWiki mcp.deepwiki.com · repo google/binexport · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/BinExportDeps.cmake](cmake/BinExportDeps.cmake)
- [ida/CMakeLists.txt](ida/CMakeLists.txt)
- [version.cc.in](version.cc.in)
- [version.h](version.h)

</details>



This guide provides detailed information for developers who want to extend or modify the BinExport codebase. It covers setting up a development environment, understanding the project structure, building the system, and contributing to the project. For information about using BinExport tools, see [Overview](#1).

## Development Environment Setup

### Required Tools

To develop for BinExport, you'll need the following tools:

- **CMake** (version 3.20 or later)
- **C++ Compiler** with C++17 support (GCC, Clang, MSVC)
- **Git** for version control
- **Protocol Buffers** compiler (automatically fetched by the build system)
- **Disassembler SDKs** (optional, based on which plugins you're developing):
  - IDA Pro SDK (for IDA plugin development)
  - Binary Ninja API (for Binary Ninja plugin development)
  - Java Development Kit & Gradle (for Ghidra plugin development)

### Directory Structure

```mermaid
graph TD
    Root["Project Root"]
    CMakeFiles["cmake/ (CMake modules)"]
    IDA["ida/ (IDA Pro Plugin)"]
    BN["binaryninja/ (Binary Ninja Plugin)"]
    Java["java/ (Ghidra Plugin)"]
    Tools["tools/ (Command-line tools)"]
    Reader["reader/ (BinExport file reader)"]
    Util["util/ (Common utilities)"]
    
    Root --> CMakeFiles
    Root --> IDA
    Root --> BN
    Root --> Java
    Root --> Tools
    Root --> Reader
    Root --> Util
    Root --> CoreFiles["Core files (*.cc, *.h)"]
```

Sources: [CMakeLists.txt](), [.gitignore]()

## Build System

BinExport uses CMake as its build system. The project is structured around several key libraries and targets.

### Main Components and Dependencies

```mermaid
graph TD
    subgraph "External Dependencies"
        AbseilLib["Abseil Library"]
        ProtobufLib["Protocol Buffers"]
        GTestLib["GoogleTest (optional)"]
        IDA["IDA SDK (optional)"]
        BN["Binary Ninja API (optional)"]
    end
    
    subgraph "Core Libraries"
        Base["binexport_base (interface)"]
        Shared["binexport_shared (static)"]
        Core["binexport_core (static)"]
        Reader["binexport_reader (static)"]
    end
    
    subgraph "Plugins"
        IDAPlugin["IDA Plugin"]
        BNPlugin["Binary Ninja Plugin"]
        GhidraPlugin["Ghidra Plugin (Java)"]
    end
    
    subgraph "Tools"
        DumpTool["binexport2dump"]
    end
    
    subgraph "Tests"
        CoreTests["Core Tests"]
        ReaderTests["Reader Tests"]
        SharedTests["Shared Library Tests"]
    end
    
    AbseilLib --> Base
    ProtobufLib --> Base
    
    Base --> Shared
    Shared --> Core
    Shared --> Reader
    
    Core --> IDAPlugin
    Core --> BNPlugin
    
    Reader --> DumpTool
    
    IDA --> IDAPlugin
    BN --> BNPlugin
    
    GTestLib --> CoreTests
    GTestLib --> ReaderTests
    GTestLib --> SharedTests
    
    Core --> CoreTests
    Reader --> ReaderTests
    Shared --> SharedTests
```

Sources: [CMakeLists.txt:15-164](), [cmake/BinExportDeps.cmake:15-49]()

### Building BinExport

Common build workflow:

1. **Clone the repository**
   ```bash
   git clone https://github.com/google/binexport.git
   cd binexport
   ```

2. **Create and configure a build directory**
   ```bash
   mkdir build && cd build
   cmake -DCMAKE_BUILD_TYPE=Release ..
   ```

3. **Build the project**
   ```bash
   cmake --build . --config Release
   ```

### CMake Build Options

| Option | Description | Default |
|--------|-------------|---------|
| `BINEXPORT_ENABLE_IDAPRO` | Build the IDA Pro plugin | ON (if IDA SDK found) |
| `BINEXPORT_ENABLE_BINARYNINJA` | Build the Binary Ninja plugin | ON |
| `BINEXPORT_BUILD_TESTING` | Build tests | ON (if BUILD_TESTING is ON) |
| `BINEXPORT_BINARYNINJA_CHANNEL` | Binary Ninja channel to use | "dev" |

Example usage:
```bash
cmake -DBINEXPORT_ENABLE_IDAPRO=OFF -DBINEXPORT_BUILD_TESTING=ON ..
```

Sources: [CMakeLists.txt:30-48](), [CMakeLists.txt:87-92]()

## Core Components

BinExport's architecture is organized into several key libraries:

### Library Structure

```mermaid
classDiagram
    class binexport_base {
        <<interface>>
        Project include paths
        External library links
    }
    
    class binexport_shared {
        binexport2.proto
        util/filesystem
        util/format
        util/hash
        util/logging
        util/process
    }
    
    class binexport_core {
        address_references
        basic_block
        binexport2_writer
        call_graph
        expression
        flow_analysis
        flow_graph
        function
        instruction
        operand
    }
    
    class binexport_reader {
        reader/call_graph
        reader/flow_graph
        reader/instruction
    }
    
    binexport_base <|-- binexport_shared
    binexport_shared <|-- binexport_core
    binexport_shared <|-- binexport_reader
```

Sources: [CMakeLists.txt:94-157](), [CMakeLists.txt:220-277](), [CMakeLists.txt:290-306]()

### Key Data Structures

The system revolves around these key data structures, which are used across all disassembler plugins:

```mermaid
classDiagram
    class Instruction {
        Address address
        string mnemonic
        vector~Expression*~ operands
    }
    
    class Expression {
        Type type
        string symbol
        vector~Expression*~ children
    }
    
    class BasicBlock {
        Address entry_point
        vector~Instruction*~ instructions
    }
    
    class Function {
        Address entry_point
        string name
        vector~BasicBlock*~ basic_blocks
    }
    
    class FlowGraph {
        vector~Function*~ functions
        vector~Edge*~ edges
    }
    
    class CallGraph {
        vector~Edge*~ edges
        map~Address,Function*~ functions
    }
    
    class BinExport2Writer {
        WriteProtoBuf()
        WriteDumpFile()
        WriteStatistics()
    }
    
    BasicBlock "1" --> "*" Instruction : contains
    Function "1" --> "*" BasicBlock : contains
    FlowGraph "1" --> "*" Function : contains
    FlowGraph "1" --> "*" Edge : contains
    CallGraph "1" --> "*" Function : contains
    BinExport2Writer --> FlowGraph : writes
    BinExport2Writer --> CallGraph : writes
    Instruction --> Expression : uses
```

Sources: [CMakeLists.txt:220-263]()

## Plugin Development

BinExport supports plugins for multiple disassemblers. Each plugin implementation follows the same general pattern but interfaces with disassembler-specific APIs.

### Plugin Architecture

```mermaid
graph TD
    subgraph "Common Core"
        Core["binexport_core"]
        Shared["binexport_shared"]
        Writer["BinExport2Writer"]
    end
    
    subgraph "IDA Plugin"
        IDAPlugin["binexport_ida_plugin_name<br>(Plugin Entry Point)"]
        IDAPluginShared["binexport_plugin_shared"]
        Architectures["Architecture-specific Handlers<br>(metapc.h, arm.h, etc.)"]
    end
    
    subgraph "Binary Ninja Plugin"
        BNPlugin["binexport_bn_plugin_name<br>(Plugin Entry Point)"]
    end
    
    subgraph "Ghidra Plugin"
        GhidraPlugin["BinExport.java<br>(Ghidra Script)"]
    end
    
    Core --> Writer
    Shared --> Core
    
    Core --> IDAPluginShared
    IDAPluginShared --> IDAPlugin
    IDAPlugin --> Architectures
    
    Core --> BNPlugin
    
    Writer --> BinExportFile["BinExport File Format<br>(Protocol Buffer)"]
```

Sources: [ida/CMakeLists.txt:16-80](), [CMakeLists.txt:87-92]()

### Adding Support for a New Architecture

To add support for a new processor architecture:

1. Create a new architecture-specific handler file (similar to `ida/metapc.cc` or `ida/arm.cc`)
2. Implement the architecture-specific instruction parsing logic
3. Register the new architecture handler in the main plugin file

### Adding Support for a New Disassembler

To add support for a new disassembler:

1. Create a new directory for the disassembler-specific code
2. Implement the essential functions to:
   - Parse instructions and operands
   - Extract basic blocks and function boundaries
   - Translate disassembler-specific data structures to BinExport data structures
3. Add the new disassembler to the build system (CMakeLists.txt)

## Testing

BinExport uses GoogleTest for unit testing. The test files follow the naming pattern `*_test.cc` and are located next to the implementation files they test.

### Running Tests

```bash
cd build
ctest
# or
cmake --build . --target test
```

### Writing Tests

When adding new functionality, create matching test files. Example:

```cpp
// my_feature_test.cc
#include "third_party/zynamics/binexport/my_feature.h"
#include "gmock/gmock.h"
#include "gtest/gtest.h"

namespace security::binexport {
namespace {

TEST(MyFeatureTest, BasicFunctionality) {
  // Test code here
  EXPECT_TRUE(MyFeature().SomeMethod());
}

}  // namespace
}  // namespace security::binexport
```

Tests are automatically discovered and added to the test suite using `gtest_discover_tests()` in the CMake configuration.

Sources: [CMakeLists.txt:108-115](), [CMakeLists.txt:165-191]()

## Version Management

BinExport uses a versioning scheme where only the major version is tracked. Version information is generated at build time from templates.

```mermaid
graph LR
    VersionH["version.h<br>(Declares version variables)"]
    VersionCCIn["version.cc.in<br>(Template with placeholders)"]
    CMake["CMake<br>(Determines version values)"]
    VersionCC["version.cc<br>(Generated file with actual values)"]
    
    VersionH --> Application["Application Code<br>(Uses version constants)"]
    VersionCCIn --> CMake
    CMake --> VersionCC
    VersionCC --> Application
```

Key version constants:
- `kBinExportName`: The product name ("BinExport")
- `kBinExportRelease`: Major version number 
- `kBinExportDetailedVersion`: Detailed version with git revision and date
- `kBinExportCopyright`: Copyright string

Sources: [version.h:15-35](), [version.cc.in:15-36](), [CMakeLists.txt:68-84]()

## Contribution Workflow

When contributing to BinExport:

1. **Set up your development environment** as described above
2. **Create a branch** for your feature or bug fix
3. **Make your changes**, following the code style and patterns in the existing codebase
4. **Add tests** for any new functionality
5. **Ensure all tests pass** by running the test suite
6. **Submit a pull request** with a clear description of your changes

The project follows the Google C++ Style Guide for code formatting and style conventions.

Sources: [.gitignore:1-33](), [CMakeLists.txt:1-13]()

---

