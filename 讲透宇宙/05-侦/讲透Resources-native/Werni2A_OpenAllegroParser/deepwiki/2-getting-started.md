<!-- source: DeepWiki mcp.deepwiki.com · repo Werni2A/OpenAllegroParser · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [vcpkg.json](vcpkg.json)

</details>



This page provides a practical introduction to building, installing, and using OpenAllegroParser. It covers prerequisites, the typical usage workflow, and quick-start examples. For detailed information on specific topics, refer to the subsections: [Building from Source](#2.1), [Command Line Usage](#2.2), and [Python Automation Tools](#2.3).

## Purpose and Scope

This guide assumes you want to parse Cadence Allegro binary files (particularly `*.pad` padstack files) and either:
- Extract embedded ZIP archives
- Print padstack information to the terminal
- Export data to XML format (`*.pxml`)

For details on the binary parsing internals, see [Binary Parsing System](#3). For information on the data structures populated during parsing, see [Data Model](#4).

---

## Prerequisites

OpenAllegroParser requires the following components before building:

| Component | Minimum Version | Purpose |
|-----------|----------------|---------|
| C++ Compiler | C++17 support | Compilation |
| CMake | 3.5 | Build configuration |
| vcpkg | Latest | Dependency management |
| Git | Any | Repository cloning |

The following C++ libraries are automatically managed by vcpkg:

| Library | Purpose |
|---------|---------|
| Boost (program-options) | CLI argument parsing |
| fmt | String formatting |
| libzippp | ZIP archive extraction |
| Magic Enum | Enum reflection |
| Nameof | Name reflection |
| spdlog | Logging |
| TinyXML2 | XML generation |
| Catch2 | Unit testing |

**Sources:** [README.md:52-63](), [vcpkg.json:1-18](), [lib/CMakeLists.txt:1-17]()

---

## System Workflow Overview

The following diagram shows how the components work together from input to output:

```mermaid
graph LR
    subgraph Input["Input Files"]
        PadFile["*.pad<br/>Padstack Binary"]
        OtherFiles["*.brd, *.mdd, etc.<br/>Other Formats"]
    end
    
    subgraph Tools["User Tools"]
        FindParams["find_parameter_set.py<br/>Parameter Discovery"]
        CLI["OpenAllegroParser-cli<br/>Main Executable"]
        PadToPxml["pad_to_pxml.py<br/>Batch Converter"]
    end
    
    subgraph Library["libOpenAllegroParser.so"]
        Parser["Parser class<br/>Binary Reader"]
        PadFileStruct["PadFile struct<br/>Data Model"]
        XmlGen["XmlGenerator class<br/>XML Writer"]
    end
    
    subgraph Output["Output"]
        Terminal["Terminal Output<br/>--print flag"]
        ExtractedZip["Extracted Archives<br/>--extract flag"]
        XML["*.pxml Files<br/>--export flag"]
    end
    
    PadFile --> FindParams
    FindParams -->|"discovers unknownParam"| CLI
    
    PadFile --> CLI
    OtherFiles --> CLI
    
    CLI --> Parser
    Parser --> PadFileStruct
    PadFileStruct --> XmlGen
    
    CLI --> Terminal
    CLI --> ExtractedZip
    XmlGen --> XML
    
    PadToPxml -->|"automates"| CLI
```

**Sources:** [README.md:1-387]()

---

## Typical Usage Workflow

### Step 1: Build the Project

Clone the repository and build using CMake with vcpkg toolchain:

```bash
git clone https://github.com/Werni2A/OpenAllegroParser.git
cd OpenAllegroParser

# Configure with vcpkg toolchain
cmake -B build -S . -DCMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake

# Build all targets
cmake --build build
```

This produces three artifacts:
- `build/lib/libOpenAllegroParser.so` - Shared library
- `build/cli/OpenAllegroParser-cli` - Command-line tool
- `build/test/test` - Test executable

For detailed build instructions including vcpkg installation, see [Building from Source](#2.1).

**Sources:** [README.md:45-50](), [CMakeLists.txt:1-33]()

---

### Step 2: Discover Parsing Parameters (*.pad files only)

**Important:** `*.pad` files contain dynamically-sized structures that require parameter discovery before parsing. Other file formats (`*.brd`, `*.mdd`, etc.) do not require this step.

The `unknownParam` configuration structure controls how the parser interprets variable-length sections. Use `find_parameter_set.py` to brute-force the correct parameters:

```bash
# Edit script to set your file path
python3 scripts/find_parameter_set.py

# Expected output if successful:
# ---------------------------------------------
# ------- Found valid Parameter Set -----------
# ---------------------------------------------
# 
# ./build/OpenAllegroParser -i simple_example.pad --numUserLayers 5 --bool1
```

The script tests 3,060 parameter combinations (2 bools × 17 int0 values × 45 additionalStr2 values) until it finds one that allows the parser to read the file without errors.

For detailed information on why this is necessary and how the parameters affect parsing, see [Parameter Discovery System](#6).

**Sources:** [README.md:72-83]()

---

### Step 3: Parse and Process Files

Once you have valid parameters (for `*.pad` files) or directly for other formats, use the CLI:

```bash
# Print padstack information to terminal
./build/cli/OpenAllegroParser-cli -i file.pad --numUserLayers 5 --bool1 -p

# Extract embedded ZIP archives
./build/cli/OpenAllegroParser-cli -i file.pad --extract --output extracted/

# Export to XML format
./build/cli/OpenAllegroParser-cli -i file.pad --export --export-version "17.4-2019"
```

For complete documentation of all CLI flags and options, see [Command Line Usage](#2.2).

**Sources:** [README.md:335-360]()

---

## Quick Reference: CLI Flags

The following diagram maps common tasks to CLI flags:

```mermaid
graph TD
    Task{["What do you<br/>want to do?"]}
    
    Task -->|"View padstack data"| Print["Use: -p or --print"]
    Task -->|"Extract ZIP contents"| Extract["Use: -e or --extract<br/>Requires: -o output_dir"]
    Task -->|"Generate XML"| Export["Use: -x or --export<br/>Optional: --export-version"]
    Task -->|"Debug parsing"| Verbose["Use: -v or --verbose"]
    
    Print --> InputFlag["Required: -i input_file"]
    Extract --> InputFlag
    Export --> InputFlag
    Verbose --> InputFlag
    
    InputFlag --> PadOnly{["Is input a<br/>*.pad file?"]}
    
    PadOnly -->|"Yes"| Params["Required: unknownParam flags<br/>--numUserLayers N<br/>--bool1 or --bool2<br/>--int0 N<br/>--additionalStr2 N"]
    PadOnly -->|"No"| Done["Execute command"]
    
    Params --> Done
```

**Sources:** [README.md:336-351]()

---

## Example: Complete Workflow

Here is a complete example parsing a `*.pad` file created with Allegro version `17.4-2019 S019`:

```bash
# 1. Discover parameters (one-time per file structure)
python3 scripts/find_parameter_set.py
# Output: ./build/cli/OpenAllegroParser-cli -i example.pad --numUserLayers 5 --bool1

# 2. View padstack information
./build/cli/OpenAllegroParser-cli -i example.pad --numUserLayers 5 --bool1 -p
# Output shows:
#   PadFile:
#     swVersion = pad395907/8/2
#     accuracy  = 1
#     unit      = mils
#     padstackusage = THRU_PIN
#     drillmethod = ETCH
#     holeType = CIRCLE
#     [... layer definitions ...]

# 3. Extract embedded files
./build/cli/OpenAllegroParser-cli -i example.pad --numUserLayers 5 --bool1 \
    --extract --output extracted_files/
# Extracts: extracted_files/example.pad/Users/%USERNAME%/AppData/Local/Temp/...

# 4. Export to XML
./build/cli/OpenAllegroParser-cli -i example.pad --numUserLayers 5 --bool1 \
    --export --export-version "17.4-2019"
# Creates: example.pxml
```

**Sources:** [README.md:69-360]()

---

## Build Artifacts and File Locations

After building, the project structure contains:

```mermaid
graph TB
    Root["OpenAllegroParser/<br/>Repository Root"]
    
    Build["build/<br/>Build Directory"]
    Lib["build/lib/"]
    CLI["build/cli/"]
    Test["build/test/"]
    
    Scripts["scripts/<br/>Python Tools"]
    
    LibSo["libOpenAllegroParser.so<br/>Shared Library"]
    CLIExe["OpenAllegroParser-cli<br/>Executable"]
    TestExe["test<br/>Test Runner"]
    
    FindParam["find_parameter_set.py"]
    PadToPxml["pad_to_pxml.py"]
    
    Root --> Build
    Root --> Scripts
    
    Build --> Lib
    Build --> CLI
    Build --> Test
    
    Lib --> LibSo
    CLI --> CLIExe
    Test --> TestExe
    
    Scripts --> FindParam
    Scripts --> PadToPxml
```

**Sources:** [CMakeLists.txt:20-29]()

---

## Version Compatibility

OpenAllegroParser has been tested with files created using:
- **Cadence Allegro Padstack Editor**: Version `17.4-2019 S019 (3959056) [7/8/2021]`

Files from other versions may require parameter discovery or may expose parsing issues. If you encounter files that fail to parse, please report them as issues with both the `*.pad` and corresponding `*.pxml` files (if available).

**Sources:** [README.md:69-69]()

---

## Next Steps

- **[Building from Source](#2.1)**: Detailed compilation instructions including vcpkg setup
- **[Command Line Usage](#2.2)**: Complete reference for all CLI options and flags
- **[Python Automation Tools](#2.3)**: Using `find_parameter_set.py` and `pad_to_pxml.py` for batch processing

For understanding the parsing internals, see [Binary Parsing System](#3). For information on the data structures, see [Data Model](#4).

**Sources:** [README.md:1-387]()

---

